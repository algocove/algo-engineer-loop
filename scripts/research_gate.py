"""Review externally executed experiments against a frozen research contract.

No subprocess execution, training, LLM critic or automatic code rollback.
See contracts/research.md for the evidence format and trust boundary.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path
import statistics


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def finite(value, minimum=None):
    if type(value) not in (int, float) or not math.isfinite(value):
        raise ValueError('expected finite number')
    if minimum is not None and value < minimum:
        raise ValueError('number below minimum')
    return value


def positive_int(value):
    if type(value) is not int or value < 1:
        raise ValueError('expected positive integer')
    return value


def local(root, name):
    path = (root / name).resolve()
    if not path.is_relative_to(root.resolve()):
        raise ValueError('evidence path escapes experiment directory')
    return path


def artifact(root, ref):
    path = local(root, ref['path'])
    if digest(path) != ref['sha256']:
        raise ValueError('artifact hash mismatch: ' + ref['path'])
    return path


def measurements(report, policy):
    if report['split'] != 'val':
        raise ValueError('research selection must use val, never frozen test')
    if report['context'] != policy['context']:
        raise ValueError('data, evaluator, environment or budget context changed')
    expected = set(policy['validation_groups'])
    rows = {}
    for run in report['runs']:
        seed = run['seed']
        if type(seed) is not int or seed in rows:
            raise ValueError('invalid or duplicate seed')
        if set(run['scores']) != expected:
            raise ValueError('missing or unexpected validation group')
        scores = {k: finite(v) for k, v in run['scores'].items()}
        seconds = finite(run['seconds'], 0)
        if seconds > policy['max_seconds_per_run']:
            raise ValueError('experiment time budget exceeded')
        if run['budget_units'] != policy['budget_units']:
            raise ValueError('unequal completed experiment budgets')
        cost = finite(run['cost'], 0)
        rows[seed] = (scores, cost)
    if len(rows) < policy['min_repeats']:
        raise ValueError('insufficient independent repeat seeds')
    return rows


def assess(root, request, policy):
    """Invalid evidence raises; valid evidence yields keep/discard and reasons."""
    for field in ('max_trials', 'edit_budget_start', 'anneal_every', 'min_repeats'):
        positive_int(policy[field])
    if policy['min_repeats'] < 2:
        raise ValueError('at least two repeats required')
    positive_int(policy['budget_units'])
    for key in ('dataset', 'evaluator', 'environment', 'metric', 'budget_definition'):
        if not isinstance(policy['context'].get(key), str) or not policy['context'][key].strip():
            raise ValueError('missing context identifier: ' + key)
    for field in ('min_gain', 'noise_multiplier', 'max_group_drop', 'max_cost_ratio', 'max_seconds_per_run'):
        finite(policy[field], 0)
    if policy['direction'] not in ('max', 'min'):
        raise ValueError('direction must be max or min')
    groups = policy['validation_groups']
    if not isinstance(groups, list) or any(not isinstance(g, str) or not g for g in groups) or len(set(groups)) != len(groups) or len(groups) < 2:
        raise ValueError('at least two distinct validation groups required')
    if not policy['protected'] or not policy['editable']:
        raise ValueError('protected and editable file inventories required')
    for name in policy['editable']:
        local(root, name)
    if set(policy['protected']) & set(policy['editable']):
        raise ValueError('protected and editable paths overlap')
    for name, sha in policy['protected'].items():
        artifact(root, {'path': name, 'sha256': sha})
    trial = positive_int(request['trial'])
    if trial > policy['max_trials']:
        raise ValueError('total trial budget exhausted')
    history = [read(artifact(root, ref)) for ref in request['history']]
    if [h['trial'] for h in history] != list(range(1, trial)):
        raise ValueError('complete ordered trial history required')
    if any(h['contract_sha256'] != request['contract_sha256'] for h in history):
        raise ValueError('history belongs to another contract')
    hypothesis = request['hypothesis'].strip()
    if not hypothesis:
        raise ValueError('hypothesis required')
    reasons = []
    if any(h['hypothesis'].casefold() == hypothesis.casefold() for h in history):
        reasons.append('hypothesis already tested; inspect history before retrying')
    baseline_ref = policy['baseline']
    for h in history:
        if h['decision'] == 'keep':
            baseline_ref = h['candidate']
    if request['baseline'] != baseline_ref:
        raise ValueError('baseline must be current accepted incumbent')
    baseline = read(artifact(root, request['baseline']))
    candidate = read(artifact(root, request['candidate']))
    before, after = baseline['files'], candidate['files']
    if set(before) != set(policy['editable']) or set(after) != set(before):
        raise ValueError('snapshot must cover the complete editable inventory')
    # Verify candidate bytes; earlier versions are represented by recorded hashes.
    for name, sha in after.items():
        artifact(root, {'path': name, 'sha256': sha})
    changed = {name for name in before if before[name] != after[name]}
    edits = request['edits']
    if not changed or not edits or any(not e['rationale'].strip() or not e['paths'] for e in edits):
        raise ValueError('nonempty changes with edit rationale required')
    declared = {p for e in edits for p in e['paths']}
    if declared != changed:
        raise ValueError('declared edits do not match changed file snapshots')
    budget = max(1, policy['edit_budget_start'] - (trial - 1) // policy['anneal_every'])
    if len(edits) > budget:
        reasons.append('annealed independent-edit budget exceeded')
    critic = read(artifact(root, request['critic']))
    if critic['candidate_sha256'] != request['candidate']['sha256'] or not critic['reviewer'].strip() or not critic['rationale'].strip():
        raise ValueError('critic must identify candidate, reviewer and rationale')
    if critic['benchmark_specific'] is not False or critic['approved'] is not True:
        reasons.append('critic rejected candidate or found benchmark-specific logic')
    a, b = measurements(baseline, policy), measurements(candidate, policy)
    if set(a) != set(b):
        raise ValueError('repeat seeds must be paired')
    sign = 1 if policy['direction'] == 'max' else -1
    deltas = [statistics.mean(sign * (b[s][0][g] - a[s][0][g]) for g in groups) for s in a]
    gain = statistics.mean(deltas)
    noise = statistics.stdev(deltas) / math.sqrt(len(deltas))
    floor = max(policy['min_gain'], policy['noise_multiplier'] * noise)
    if gain <= floor:
        reasons.append('gain does not exceed practical and repeat-noise floors')
    group_gains = {g: statistics.mean(sign * (b[s][0][g] - a[s][0][g]) for s in a) for g in groups}
    if any(v < -policy['max_group_drop'] for v in group_gains.values()):
        reasons.append('validation group regression')
    base_cost, candidate_cost = statistics.mean(v[1] for v in a.values()), statistics.mean(v[1] for v in b.values())
    if candidate_cost > base_cost * policy['max_cost_ratio']:
        reasons.append('candidate cost exceeds allowed ratio')
    return {'schema': 1, 'trial': trial, 'contract_sha256': request['contract_sha256'],
            'hypothesis': hypothesis, 'candidate': request['candidate'], 'baseline': request['baseline'],
            'decision': 'discard' if reasons else 'keep', 'reasons': reasons,
            'edit_budget': budget, 'mean_gain': gain, 'paired_standard_error': noise,
            'required_gain_exclusive': floor, 'group_gains': group_gains,
            'baseline_cost': base_cost, 'candidate_cost': candidate_cost,
            'scope': 'validation experiment selection only; not final acceptance'}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--request', type=Path, required=True)
    p.add_argument('--contract', type=Path, required=True)
    p.add_argument('--contract-sha256', required=True, help='Frozen before any candidate is evaluated')
    p.add_argument('--output', type=Path, required=True)
    args = p.parse_args()
    try:
        if args.output.exists():
            raise ValueError('refusing to overwrite existing trial evidence')
        if digest(args.contract) != args.contract_sha256:
            raise ValueError('research contract changed')
        request = read(args.request)
        if request['contract_sha256'] != args.contract_sha256:
            raise ValueError('request contract hash mismatch')
        report = assess(args.contract.parent, request, read(args.contract))
        report['request_sha256'] = digest(args.request)
        report['tool_sha256'] = digest(Path(__file__))
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with args.output.open('x', encoding='utf-8') as f:
            json.dump(report, f, ensure_ascii=False, indent=2, allow_nan=False)
            f.write('\n')
        print(json.dumps(report, ensure_ascii=False))
        return 0 if report['decision'] == 'keep' else 2
    except (ValueError, KeyError, TypeError, OSError) as exc:
        print('Invalid research evidence: ' + str(exc))
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
