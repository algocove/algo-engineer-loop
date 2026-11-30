import copy
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SKILL = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('coverage_gate', SKILL/'scripts/coverage_gate.py')
gate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gate)


class CoverageTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        for name in ('decode.log', 'review.log', 'crop.png', 'model.pt'):
            (self.root/name).write_text('test fixture',encoding='utf-8')
        sources=[dict(source_id=s,frames=n,rois=['hud'],split=split,decode_evidence='decode.log',decode_sha256=gate.sha(self.root/'decode.log')) for s,n,split in [('a',4,'train'),('b',1,'test')]]
        self.dump('sources.jsonl',sources)
        self.ids=['a:0:hud','a:1:hud','a:2:hud','a:3:hud','b:0:hud']
        self.dump('pool.jsonl',[dict(id=k,split='test' if k.startswith('b') else 'train',crop='crop.png') for k in self.ids])
        self.records=[dict(id=k,checkpoint_sha256=gate.sha(self.root/'model.pt'),prediction=[],label=[],review='confirmed_negative',reviewer='fixture',review_evidence='review.log') for k in self.ids]
        for name,n in [('r0',1),('r1',2),('r2',4),('final',5)]:
            self.dump(name+'.jsonl',self.records[:n])
        self.contract=dict(inventory='sources.jsonl',inventory_sha256=gate.sha(self.root/'sources.jsonl'),pool='pool.jsonl',pool_sha256=gate.sha(self.root/'pool.jsonl'),seed_count=1,rounds=[dict(records=f'r{i}.jsonl',checkpoint='model.pt') for i in range(3)],final=dict(records='final.jsonl',checkpoint='model.pt'))
        self.save()

    def dump(self,name,rows):
        (self.root/name).write_text(''.join(json.dumps(x)+'\n' for x in rows),encoding='utf-8')

    def save(self):
        (self.root/'coverage_contract.json').write_text(json.dumps(self.contract),encoding='utf-8')

    def test_full_pass(self):
        self.assertEqual(gate.check(self.root,True)['final_evaluated_and_reviewed'],5)

    def test_subset_not_full(self):
        self.contract['rounds']=self.contract['rounds'][:1]; self.save()
        self.assertTrue(gate.check(self.root,partial=True)['passed'])
        with self.assertRaises(ValueError): gate.check(self.root)

    def test_non_doubling(self):
        self.dump('r1.jsonl',self.records[:1])
        with self.assertRaises(ValueError): gate.check(self.root)

    def test_missing_final(self):
        self.dump('final.jsonl',self.records[:4])
        with self.assertRaises(ValueError): gate.check(self.root,True)

    def test_duplicate(self):
        self.dump('r1.jsonl',[self.records[0]]*2)
        with self.assertRaises(ValueError): gate.check(self.root)

    def test_stale_and_unknown(self):
        for change in [dict(checkpoint_sha256='old'),dict(review='quarantine')]:
            records=copy.deepcopy(self.records); records[-1].update(change)
            self.dump('final.jsonl',records)
            with self.assertRaises(ValueError): gate.check(self.root,True)

    def test_missing_pool_frame(self):
        self.dump('pool.jsonl',[dict(id=k,split='train',crop='crop.png') for k in self.ids[:3]])
        self.contract['pool_sha256']=gate.sha(self.root/'pool.jsonl'); self.save()
        with self.assertRaises(ValueError): gate.check(self.root)

    def test_state_integration(self):
        base=[sys.executable,'-X','utf8',str(SKILL/'scripts/harness_state.py')]
        def run(*args):
            return subprocess.run(base+list(args)+['--task-dir',str(self.root)],capture_output=True,text=True,encoding='utf-8')
        self.assertEqual(run('init','--task-id','test','--requirement','fixture','--task-type','ocr').returncode,0)
        self.dump('r2.jsonl',self.records[:2])
        self.assertNotEqual(run('set','--phase','P3','--status','done').returncode,0)
        self.dump('r2.jsonl',self.records[:4])
        self.assertEqual(run('set','--phase','P3','--status','done').returncode,0)
        self.dump('final.jsonl',self.records[:4])
        self.assertNotEqual(run('set','--phase','P4','--status','done','--evidence','review.log').returncode,0)
        self.dump('final.jsonl',self.records)
        self.assertNotEqual(run('set','--phase','P4','--status','done','--evidence','review.log').returncode,0)
        request=self.root/'optimization_gate.json'
        request.write_text(json.dumps({'metrics':{'f1':0.5},'rules':{'f1':{'direction':'min','limit':0.9}}}),encoding='utf-8')
        self.assertNotEqual(run('set','--phase','P4','--status','done','--evidence','review.log').returncode,0)
        request.write_text(json.dumps({'metrics':{'f1':1},'rules':{'f1':{'direction':'min','limit':0.9}}}),encoding='utf-8')
        self.assertEqual(run('set','--phase','P4','--status','done','--evidence','review.log').returncode,0)


if __name__ == '__main__':
    unittest.main()
