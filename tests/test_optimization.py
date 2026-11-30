import importlib.util
from pathlib import Path
import subprocess
import sys
import tempfile
import json
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('optimization', ROOT/'scripts/optimization.py')
opt = importlib.util.module_from_spec(spec)
spec.loader.exec_module(opt)


def row(i, **kw):
    return dict(dict(id=str(i), group='video-a', split='val', confidence=0.9,
                     correct=True, label_sha256='fixture-label'), **kw)


class OptimizationTests(unittest.TestCase):
    def test_select_excludes_test_and_previous(self):
        result=opt.select({'records':[row(1),row(2,split='test'),row(3)],'budget':2,'already_selected':['1']})
        self.assertEqual([r['id'] for r in result['selected']],['3'])
        self.assertFalse(result['budget_satisfied'])

    def test_select_diversity_and_determinism(self):
        rows=[row(1,confidence=0.1),row(2,confidence=0.2),row(3,group='video-b')]
        result=opt.select({'records':rows,'budget':2})
        self.assertEqual({r['group'] for r in result['selected']},{'video-a','video-b'})
        self.assertEqual(result,opt.select({'records':list(reversed(rows)),'budget':2}))

    def test_invalid_input(self):
        for rows in [[row(1),row(1)],[row(1,confidence=float('nan'))],[row(1,confidence=2)]]:
            with self.assertRaises(ValueError): opt.select({'records':rows,'budget':1})
        with self.assertRaises(ValueError): opt.select({'records':[row(1)],'budget':0})

    def experiment(self):
        base=dict(dataset_sha256='same',evaluation_sha256='same',environment='cpu',seed=1,split='val',config={'aug':{'blur':0}},metrics={'f1':0.8})
        candidate={**base,'config':{'aug':{'blur':0.2}},'metrics':{'f1':0.85}}
        return {'baseline':base,'candidate':candidate,'factor':'aug.blur'}

    def test_ablation_single_factor(self):
        self.assertAlmostEqual(opt.ablate(self.experiment())['metric_delta']['f1'],0.05)

    def test_ablation_rejects_confounded_or_test(self):
        for key,value in [('seed',2),('dataset_sha256','different'),('split','test'),('config',{'aug':{'blur':0.2},'batch':32})]:
            data=self.experiment(); data['candidate'][key]=value
            with self.assertRaises(ValueError): opt.ablate(data)

    def test_domain_gap_missing_slice(self):
        result=opt.domain_gap({'records':[row(1,domain='real',slice='dark'),row(2,domain='synthetic',slice='bright')]})
        self.assertEqual(result['slice_distribution_total_variation'],1)
        self.assertTrue(all(s['insufficient_support'] for s in result['slices']))
        self.assertIsNone(result['slices'][0]['error_gap'])

    def test_domain_gap_requires_both(self):
        with self.assertRaises(ValueError): opt.domain_gap({'records':[row(1,domain='real',slice='dark')]})

    def test_calibration_retains_coverage(self):
        data={'records':[row(i,confidence=0.99) for i in range(100)],'max_error_rate':0.05,'min_accepted':50,'min_coverage':0.8}
        result=opt.calibrate(data)
        self.assertTrue(result['passed'])
        self.assertEqual(result['selected']['coverage'],1)
        self.assertAlmostEqual(result['ece'],0.01)

    def test_calibration_no_false_zero_risk(self):
        data={'records':[row(i) for i in range(5)],'max_error_rate':0.01,'min_accepted':1,'min_coverage':0}
        self.assertFalse(opt.calibrate(data)['passed'])

    def test_calibration_does_not_tune_test(self):
        with self.assertRaises(ValueError): opt.calibrate({'records':[row(1,split='test')],'max_error_rate':0.1,'min_accepted':1,'min_coverage':0})

    def test_gate_conjunction_and_missing(self):
        data={'rules':{'f1':{'direction':'min','limit':0.9},'latency_ms':{'direction':'max','limit':10}},'metrics':{'f1':1,'latency_ms':11}}
        self.assertFalse(opt.gate(data)['passed'])
        del data['metrics']['latency_ms']
        self.assertFalse(opt.gate(data)['passed'])
        data['metrics']['latency_ms']=10
        self.assertTrue(opt.gate(data)['passed'])

    def test_gate_empty_nan(self):
        with self.assertRaises(ValueError): opt.gate({'rules':{},'metrics':{}})
        with self.assertRaises(ValueError): opt.gate({'rules':{'x':{'direction':'max','limit':1}},'metrics':{'x':float('inf')}})

    def test_regression_does_not_hide_bad_group(self):
        baseline=[row(1),row(2,group='video-b',correct=False)]
        candidate=[row(1,correct=False),row(2,group='video-b')]
        result=opt.regression({'baseline':baseline,'candidate':candidate,'max_accuracy_drop':0.1,'min_group_count':1})
        self.assertFalse(result['passed'])
        self.assertEqual(result['new_failures'],['1'])

    def test_regression_mismatched_ids_and_labels(self):
        for candidate in [[row(2)],[row(1,label_sha256='changed')]]:
            with self.assertRaises(ValueError): opt.regression({'baseline':[row(1)],'candidate':candidate,'max_accuracy_drop':0})

    def test_regression_small_group_is_inconclusive(self):
        self.assertFalse(opt.regression({'baseline':[row(1)],'candidate':[row(1)],'max_accuracy_drop':0})['passed'])

    def test_cli_failure_and_provenance(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'request.json'; output=Path(d)/'report.json'
            p.write_text(json.dumps({'metrics':{'latency':20},'rules':{'latency':{'direction':'max','limit':10}}}),encoding='utf-8')
            command=[sys.executable,str(ROOT/'scripts/optimization.py'),'gate','--input',str(p),'--output',str(output)]
            result=subprocess.run(command,capture_output=True)
            self.assertEqual(result.returncode,2)
            self.assertEqual(len(json.loads(output.read_text())['provenance']['input_sha256']),64)
            command[-1]=str(p)
            self.assertNotEqual(subprocess.run(command,capture_output=True).returncode,0)


if __name__ == '__main__':
    unittest.main()
