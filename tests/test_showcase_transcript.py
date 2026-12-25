import importlib.util
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('showcase_transcript', ROOT/'scripts/showcase_transcript.py')
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class ShowcaseTranscriptTests(unittest.TestCase):
    def test_windows_and_posix_paths_are_normalized(self):
        for private_path in (r'C:\Users\fixture-user\Temp\gate.report.json',
                             '/tmp/fixture-user/gate.report.json'):
            with self.subTest(path=private_path):
                raw = json.dumps(dict(command='gate', output=private_path, passed=False))
                result = module.public_stdout(raw, 'gate', {'passed': False})
                self.assertNotIn('fixture-user', result)
                self.assertEqual(json.loads(result), dict(command='gate',
                    output='<demo-dir>/gate.report.json', passed=False))

    def test_malformed_or_unexpected_output_is_not_published(self):
        for raw in ('private diagnostic', json.dumps(dict(command='gate',
                output='private', passed=False, diagnostic='private')),
                json.dumps(dict(command='gate', output='private', passed=True))):
            with self.assertRaisesRegex(ValueError, r'^(Invalid|Unexpected) showcase CLI output$'):
                module.public_stdout(raw, 'gate', {'passed': False})

    def test_committed_evidence_has_neutral_paths_and_rejects_gate(self):
        data = json.loads((ROOT/'assets/showcase-evidence.json').read_text(encoding='utf-8'))
        for row in data['transcript']:
            name = row['command']
            raw = json.loads(row['stdout'])
            self.assertEqual(raw['output'], f'<demo-dir>/{name}.report.json')
            self.assertIs(raw['passed'], data['reports'][name].get('passed'))
        gate = next(row for row in data['transcript'] if row['command'] == 'gate')
        self.assertEqual(gate['exit_code'], 2)
        self.assertIs(data['reports']['gate']['passed'], False)
