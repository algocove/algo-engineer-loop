"""Create a self-contained, constructed research-gate example; never train a model."""
import argparse
import hashlib
import json
from pathlib import Path


def build(root):
    root.mkdir(parents=True, exist_ok=False)

    def write(name, value):
        path = root / name
        path.write_text(json.dumps(value, indent=2), encoding='utf-8')
        return {'path': name, 'sha256': hashlib.sha256(path.read_bytes()).hexdigest()}

    protected = write('evaluation.json', {'metric': 'accuracy', 'groups': ['normal', 'dark']})
    code = write('recipe.json', {'brightness_mix': 0.3})
    context = {'dataset': 'fixture-v1', 'evaluator': protected['sha256'],
               'environment': 'constructed-no-hardware', 'metric': 'accuracy',
               'budget_definition': '1000 training steps; elapsed includes validation'}

    def report(score, sha):
        return {'split': 'val', 'context': context, 'files': {'recipe.json': sha},
                'runs': [{'seed': s, 'scores': {'normal': score, 'dark': score - 0.02},
                          'cost': 10, 'seconds': 60, 'budget_units': 1000} for s in (1, 2, 3)]}

    baseline = write('baseline.json', report(0.8, hashlib.sha256(b'previous recipe').hexdigest()))
    candidate = write('candidate.json', report(0.84, code['sha256']))
    policy = {'direction': 'max', 'validation_groups': ['normal', 'dark'],
              'min_repeats': 3, 'max_trials': 12, 'edit_budget_start': 3, 'anneal_every': 4,
              'min_gain': 0.005, 'noise_multiplier': 2, 'max_group_drop': 0.005,
              'max_cost_ratio': 1.1, 'max_seconds_per_run': 300, 'budget_units': 1000,
              'context': context, 'protected': {protected['path']: protected['sha256']},
              'editable': ['recipe.json'], 'baseline': baseline}
    contract = write('research_contract.json', policy)
    critic = write('critic.json', {'candidate_sha256': candidate['sha256'],
                                  'reviewer': 'constructed-demo', 'approved': True,
                                  'benchmark_specific': False, 'rationale': 'Fixture only; not a real review.'})
    request = {'contract_sha256': contract['sha256'], 'trial': 1, 'history': [],
               'hypothesis': 'Increase dark-scene mix to reduce validation errors',
               'edits': [{'paths': ['recipe.json'], 'rationale': 'One synthesis mixture change'}],
               'baseline': baseline, 'candidate': candidate, 'critic': critic}
    write('request.json', request)
    return policy, request


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output-dir', type=Path, default=Path('work/research-demo'))
    a = p.parse_args()
    _, request = build(a.output_dir)
    print('CONSTRUCTED FIXTURE: no model trained; no measured model performance.')
    print(f'python scripts/research_gate.py --request "{a.output_dir}/request.json" '
          f'--contract "{a.output_dir}/research_contract.json" '
          f'--contract-sha256 {request["contract_sha256"]} --output "{a.output_dir}/decision.json"')
