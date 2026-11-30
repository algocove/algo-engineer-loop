import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from scripts.demo_research import build
from scripts.research_gate import assess


class ResearchTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name) / 'demo'
        self.policy, self.request = build(self.root)

    def update_candidate(self, fn):
        p = self.root / 'candidate.json'
        data = json.loads(p.read_text())
        fn(data)
        p.write_text(json.dumps(data))
        sha = hashlib.sha256(p.read_bytes()).hexdigest()
        self.request['candidate']['sha256'] = sha
        c = self.root / 'critic.json'
        critic = json.loads(c.read_text())
        critic['candidate_sha256'] = sha
        c.write_text(json.dumps(critic))
        self.request['critic']['sha256'] = hashlib.sha256(c.read_bytes()).hexdigest()

    def check(self):
        return assess(self.root, self.request, self.policy)

    def test_gain_accepted(self):
        self.assertEqual(self.check()['decision'], 'keep')

    def test_protected_file_change(self):
        (self.root / 'evaluation.json').write_text('changed')
        with self.assertRaisesRegex(ValueError, 'hash mismatch'):
            self.check()

    def test_test_leakage(self):
        self.update_candidate(lambda r: r.update(split='test'))
        with self.assertRaisesRegex(ValueError, 'never frozen test'):
            self.check()

    def test_noise_rejected(self):
        def change(r):
            for run, score in zip(r['runs'], [0.7, 0.83, 0.93]):
                run['scores'] = {'normal': score, 'dark': score - 0.02}
        self.update_candidate(change)
        self.assertEqual(self.check()['decision'], 'discard')

    def test_group_regression(self):
        self.update_candidate(lambda r: [v['scores'].update(normal=1.0, dark=0.7) for v in r['runs']])
        self.assertIn('validation group regression', self.check()['reasons'])

    def test_cost_rejected(self):
        self.update_candidate(lambda r: [v.update(cost=20) for v in r['runs']])
        self.assertEqual(self.check()['decision'], 'discard')

    def test_invalid_budget(self):
        self.update_candidate(lambda r: r['runs'][0].update(seconds=301))
        with self.assertRaisesRegex(ValueError, 'time budget'):
            self.check()

    def test_budget_units_must_match(self):
        self.update_candidate(lambda r: r['runs'][0].update(budget_units=2000))
        with self.assertRaisesRegex(ValueError, 'unequal'):
            self.check()

    def test_missing_group(self):
        self.update_candidate(lambda r: r['runs'][0]['scores'].pop('dark'))
        with self.assertRaisesRegex(ValueError, 'validation group'):
            self.check()

    def test_repeat_seeds(self):
        self.update_candidate(lambda r: r['runs'][0].update(seed=99))
        with self.assertRaisesRegex(ValueError, 'paired'):
            self.check()

    def test_edit_declaration(self):
        self.request['edits'][0]['paths'] = ['evaluation.json']
        with self.assertRaisesRegex(ValueError, 'declared edits'):
            self.check()

    def test_history_and_incumbent(self):
        first = self.check()
        p = self.root / 'decision.json'
        p.write_text(json.dumps(first))
        self.request.update(trial=2, history=[{'path': p.name, 'sha256': hashlib.sha256(p.read_bytes()).hexdigest()}])
        with self.assertRaisesRegex(ValueError, 'incumbent'):
            self.check()

    def test_history_cannot_be_skipped(self):
        self.request['trial'] = 2
        with self.assertRaisesRegex(ValueError, 'ordered trial history'):
            self.check()

    def test_path_escape(self):
        self.request['candidate']['path'] = '../outside.json'
        with self.assertRaisesRegex(ValueError, 'escapes'):
            self.check()

    def test_critic_rejects(self):
        p = self.root / 'critic.json'
        data = json.loads(p.read_text())
        data['benchmark_specific'] = True
        p.write_text(json.dumps(data))
        self.request['critic']['sha256'] = hashlib.sha256(p.read_bytes()).hexdigest()
        self.assertEqual(self.check()['decision'], 'discard')

    def test_edit_budget_and_duplicate_hypothesis(self):
        self.policy['edit_budget_start'] = 1
        self.request['edits'] *= 2
        first = self.check()
        self.assertIn('annealed independent-edit budget exceeded', first['reasons'])
        p = self.root / 'decision.json'
        p.write_text(json.dumps(first))
        self.request.update(trial=2, history=[{'path': p.name, 'sha256': hashlib.sha256(p.read_bytes()).hexdigest()}])
        self.assertIn('hypothesis already tested; inspect history before retrying', self.check()['reasons'])

    def test_small_gain_discarded(self):
        self.update_candidate(lambda r: [v['scores'].update(normal=0.801, dark=0.781) for v in r['runs']])
        self.assertEqual(self.check()['decision'], 'discard')

    def test_trial_budget(self):
        self.request['trial'] = 13
        with self.assertRaisesRegex(ValueError, 'trial budget'):
            self.check()

    def test_nonfinite_score(self):
        self.update_candidate(lambda r: r['runs'][0]['scores'].update(normal=float('nan')))
        with self.assertRaisesRegex(ValueError, 'finite'):
            self.check()

    def test_cli_and_refuse_overwrite(self):
        script = Path(__file__).resolve().parents[1] / 'scripts/research_gate.py'
        args = [sys.executable, str(script), '--contract', str(self.root/'research_contract.json'),
                '--request', str(self.root/'request.json'), '--contract-sha256', self.request['contract_sha256'],
                '--output', str(self.root/'decision.json')]
        for expected in (0, 1):
            p = subprocess.run(args, capture_output=True, text=True)
            self.assertEqual(p.returncode, expected, p.stdout + p.stderr)


if __name__ == '__main__':
    unittest.main()
