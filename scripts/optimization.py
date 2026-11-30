"""Task-neutral optimization analysis. Standard library only; no training side effects.

python scripts/optimization.py COMMAND --input request.json --output report.json
Commands: select, ablate, domain-gap, calibrate, gate, regression.
Input contracts and limitations: contracts/optimization.md.
"""
import argparse
from collections import Counter, defaultdict, deque
import hashlib
import json
import math
from pathlib import Path


def number(value, name, low=None, high=None):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError(f'{name} must be a finite number')
    if low is not None and value < low or high is not None and value > high:
        raise ValueError(f'{name} out of range')
    return value


def integer(value, name, low=1):
    number(value, name, low)
    if not isinstance(value, int):
        raise ValueError(f'{name} must be an integer')
    return value


def records(rows, labeled=False):
    if not isinstance(rows, list) or not rows:
        raise ValueError('records must be a nonempty list')
    seen = set()
    for row in rows:
        if not isinstance(row['id'], str) or not row['id'] or row['id'] in seen:
            raise ValueError('empty or duplicate sample id')
        seen.add(row['id'])
        if not isinstance(row['group'], str) or not row['group']:
            raise ValueError('group is required')
        if row['split'] not in ('train', 'val', 'test', 'monitor'):
            raise ValueError('invalid split')
        if labeled and type(row['correct']) is not bool:
            raise ValueError('correct must be a verified boolean, not a model label')
    return rows


def select(data):
    rows = records(data['records'])
    budget = integer(data['budget'], 'budget')
    excluded = set(data.get('already_selected', []))
    queues = defaultdict(list)
    for row in rows:
        if row['split'] == 'test' or row['id'] in excluded:
            continue
        confidence = number(row['confidence'], 'confidence', 0, 1)
        disagreement = number(row.get('disagreement', 0), 'disagreement', 0, 1)
        priority = (1 - confidence + disagreement) / 2
        queues[row['group']].append({'id': row['id'], 'priority': priority, 'group': row['group']})
    queues = {g: deque(sorted(q, key=lambda r: (-r['priority'], r['id']))) for g, q in queues.items()}
    chosen = []
    while queues and len(chosen) < budget:
        for group in sorted(queues):
            chosen.append(queues[group].popleft())
            if len(chosen) == budget:
                break
        queues = {g: q for g, q in queues.items() if q}
    return {'selected': chosen, 'selected_count': len(chosen), 'budget': budget,
            'budget_satisfied': len(chosen) == budget,
            'excluded_test': sum(r['split'] == 'test' for r in rows),
            'note': 'group round-robin, uncertainty ranking within group; ordering aid only, not full-pool completion'}


def flatten(config, prefix=''):
    result = {}
    for key, value in config.items():
        path = f'{prefix}.{key}' if prefix else key
        if isinstance(value, dict):
            result.update(flatten(value, path))
        else:
            result[path] = value
    return result


def ablate(data):
    baseline, candidate = data['baseline'], data['candidate']
    for field in ('dataset_sha256', 'evaluation_sha256', 'environment', 'seed'):
        if baseline[field] != candidate[field]:
            raise ValueError('incomparable experiments: ' + field)
    if baseline['split'] != 'val' or candidate['split'] != 'val':
        raise ValueError('ablation requires validation data, never test')
    a, b = flatten(baseline['config']), flatten(candidate['config'])
    missing = object()
    changed = sorted(k for k in a.keys() | b.keys() if a.get(k, missing) != b.get(k, missing))
    if len(changed) != 1 or changed[0] != data['factor']:
        raise ValueError('ablation must change exactly the declared config factor')
    if not baseline['metrics'] or baseline['metrics'].keys() != candidate['metrics'].keys():
        raise ValueError('metric sets must be nonempty and identical')
    delta = {k: number(candidate['metrics'][k], k) - number(v, k) for k, v in baseline['metrics'].items()}
    return {'factor': changed[0], 'metric_delta': delta, 'comparable': True,
            'note': 'one paired seed is not statistical significance; repeat over predeclared paired seeds'}


def domain_gap(data):
    rows = records(data['records'], labeled=True)
    minimum = integer(data.get('min_slice_count', 20), 'min_slice_count')
    counts, errors = defaultdict(Counter), defaultdict(Counter)
    for row in rows:
        if row['split'] != 'val' or row['domain'] not in ('real', 'synthetic'):
            raise ValueError('domain gap requires real/synthetic validation records')
        if not isinstance(row['slice'], str) or not row['slice']:
            raise ValueError('nonempty slice required')
        counts[row['domain']][row['slice']] += 1
        errors[row['domain']][row['slice']] += not row['correct']
    totals = {d: sum(counts[d].values()) for d in ('real', 'synthetic')}
    if not all(totals.values()):
        raise ValueError('both real and synthetic domains required')
    slices, tv = [], 0.0
    for name in sorted(counts['real'].keys() | counts['synthetic'].keys()):
        nr, ns = counts['real'][name], counts['synthetic'][name]
        pr, ps = nr / totals['real'], ns / totals['synthetic']
        tv += abs(pr - ps) / 2
        er = errors['real'][name] / nr if nr else None
        es = errors['synthetic'][name] / ns if ns else None
        slices.append({'slice': name, 'real_n': nr, 'synthetic_n': ns,
                       'real_error': er, 'synthetic_error': es,
                       'error_gap': er-es if er is not None and es is not None else None,
                       'real_share_minus_synthetic_share': pr-ps,
                       'insufficient_support': min(nr, ns) < minimum,
                       'action': 'add targeted synthetic coverage' if nr and (not ns or pr > ps) else 'review paired failures'})
    return {'counts': totals, 'slice_distribution_total_variation': tv, 'slices': slices,
            'note': 'categorical slice diagnostic, not a learned image-domain distance or causal proof'}


def wilson_upper(errors, n):
    if n == 0:
        return None
    z = 1.959963984540054
    p = errors / n
    return (p + z*z/(2*n) + z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))) / (1+z*z/n)


def calibrate(data):
    rows = records(data['records'], labeled=True)
    risk = number(data['max_error_rate'], 'max_error_rate', 0, 1)
    minimum = integer(data['min_accepted'], 'min_accepted')
    min_coverage = number(data['min_coverage'], 'min_coverage', 0, 1)
    bins = integer(data.get('bins', 10), 'bins')
    if any(r['split'] != 'val' for r in rows):
        raise ValueError('threshold selection is validation-only')
    histogram = defaultdict(list)
    for row in rows:
        p = number(row['confidence'], 'confidence', 0, 1)
        histogram[min(bins-1, int(p*bins))].append(row)
    reliability, ece = [], 0.0
    for index, group in sorted(histogram.items()):
        conf = sum(r['confidence'] for r in group)/len(group)
        acc = sum(r['correct'] for r in group)/len(group)
        ece += len(group)/len(rows)*abs(conf-acc)
        reliability.append({'bin': index, 'n': len(group), 'confidence': conf, 'accuracy': acc})
    # Sort once: evaluate all distinct score thresholds in O(n log n).
    groups = defaultdict(list)
    for r in rows:
        groups[r['confidence']].append(r)
    curve, n, errors = [], 0, 0
    for threshold in sorted(groups, reverse=True):
        group = groups[threshold]
        n += len(group)
        errors += sum(not r['correct'] for r in group)
        curve.append({'threshold': threshold, 'accepted': n, 'rejected': len(rows)-n,
                      'coverage': n/len(rows), 'error_rate': errors/n,
                      'wilson_upper_95': wilson_upper(errors, n)})
    feasible = [x for x in curve if x['accepted'] >= minimum and x['coverage'] >= min_coverage and x['wilson_upper_95'] <= risk]
    chosen = max(feasible, key=lambda x: x['accepted']) if feasible else None
    return {'passed': chosen is not None, 'samples': len(rows), 'ece': ece,
            'brier_correctness': sum((r['confidence']-r['correct'])**2 for r in rows)/len(rows),
            'reliability': reliability, 'risk_coverage_curve': curve, 'selected': chosen,
            'note': 'diagnoses confidence and selects rejection threshold; does not fit temperature scaling; Wilson assumes independent samples, correlated video frames need group-level confirmation'}


def gate(data):
    rules = data['rules']
    if not isinstance(rules, dict) or not rules:
        raise ValueError('nonempty rules required')
    checks = []
    for metric, rule in rules.items():
        if rule['direction'] not in ('min', 'max'):
            raise ValueError('direction must be min or max')
        limit = number(rule['limit'], metric + ' limit')
        value = data['metrics'].get(metric)
        valid = value is not None
        if valid:
            value = number(value, metric)
        passed = valid and (value >= limit if rule['direction'] == 'min' else value <= limit)
        checks.append({'metric': metric, 'value': value, 'limit': limit, 'passed': passed})
    return {'passed': all(c['passed'] for c in checks), 'checks': checks,
            'note': 'all constraints are conjunctive; missing metrics fail, no weighted score can hide a regression'}


def regression(data):
    before = records(data['baseline'], labeled=True)
    after = records(data['candidate'], labeled=True)
    a, b = {r['id']: r for r in before}, {r['id']: r for r in after}
    if a.keys() != b.keys():
        raise ValueError('paired regression must use identical sample IDs')
    if any(a[k]['group'] != b[k]['group'] or a[k]['split'] != b[k]['split'] or a[k]['label_sha256'] != b[k]['label_sha256'] for k in a):
        raise ValueError('group, split or ground truth changed')
    if any(r['split'] not in ('val', 'monitor') for r in after):
        raise ValueError('regression iteration requires val/monitor, not frozen test')
    minimum = integer(data.get('min_group_count', 20), 'min_group_count')
    max_drop = number(data['max_accuracy_drop'], 'max_accuracy_drop', 0, 1)
    groups = defaultdict(list)
    worsened, improved = [], []
    for key in sorted(a):
        groups[a[key]['group']].append(key)
        if a[key]['correct'] and not b[key]['correct']:
            worsened.append(key)
        if not a[key]['correct'] and b[key]['correct']:
            improved.append(key)
    report = []
    for group, ids in sorted(groups.items()):
        drop = sum(int(a[k]['correct'])-int(b[k]['correct']) for k in ids)/len(ids)
        report.append({'group': group, 'n': len(ids), 'accuracy_drop': drop,
                       'insufficient_support': len(ids)<minimum, 'regressed': drop > max_drop})
    trigger = any(r['regressed'] for r in report)
    enough = all(not r['insufficient_support'] for r in report)
    return {'passed': not trigger and enough, 'needs_review': trigger or not enough,
            'new_failures': worsened, 'improvements': improved, 'groups': report,
            'note': 'paired labeled regression, not unlabeled drift detection; does not launch retraining automatically'}


COMMANDS = {'select': select, 'ablate': ablate, 'domain-gap': domain_gap,
            'calibrate': calibrate, 'gate': gate, 'regression': regression}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=COMMANDS)
    parser.add_argument('--input', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    if args.input.resolve() == args.output.resolve():
        parser.error('output must not overwrite input')
    try:
        raw = args.input.read_bytes()
        result = COMMANDS[args.command](json.loads(raw.decode('utf-8-sig')))
        result['provenance'] = {'input_sha256': hashlib.sha256(raw).hexdigest(),
                                'tool_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                                'command': args.command}
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False)+'\n', encoding='utf-8')
        print(json.dumps({'command': args.command, 'output': str(args.output), 'passed': result.get('passed')}, ensure_ascii=False))
        return 2 if result.get('passed') is False else 0
    except (OSError, ValueError, TypeError, KeyError) as exc:
        print(json.dumps({'error': str(exc), 'command': args.command}, ensure_ascii=False))
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
