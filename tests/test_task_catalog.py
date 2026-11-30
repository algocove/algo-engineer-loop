import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from scripts.task_catalog import DEFINITIONS, profile

ROOT=Path(__file__).resolve().parents[1]


class TaskTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)

    def run_state(self,*args):
        return subprocess.run([sys.executable,str(ROOT/'scripts/harness_state.py'),*args,'--task-dir',str(self.root)],capture_output=True,text=True,encoding='utf-8',errors='replace')

    def initialize(self,kind):
        result=self.run_state('init','--task-id','fixture','--requirement','test','--task-type',kind,'--force')
        self.assertEqual(result.returncode,0,result.stderr)

    def fixture(self):
        self.initialize('forecasting')
        for name in ('runner.py','eval.py','split.txt','source.txt','review.txt','weights.bin'):
            (self.root/name).write_text('fixture',encoding='utf-8')
        digest=hashlib.sha256(b'fixture').hexdigest()
        self.adapter={'task_type':'forecasting','runner':{'path':'runner.py','sha256':digest},'evaluator':{'path':'eval.py','sha256':digest},'command':['python','runner.py'],'metric_definitions':{'mae':'absolute error'},'split_audit':'split.txt'}
        self.write('adapter_contract.json',self.adapter)
        self.pool=[{'id':str(i),'group':f'block-{i}','split':'test' if i==2 else 'train','source':'source.txt'} for i in range(3)]
        self.lines('pool.jsonl',self.pool)
        rr=[{'id':str(i),'checkpoint_sha256':digest,'prediction':1,'label':1,'review':'confirmed','reviewer':'fixture','review_evidence':'review.txt'} for i in range(3)]
        self.lines('r0.jsonl',rr[:1]);self.lines('r1.jsonl',rr[:2]);self.lines('final.jsonl',rr)
        self.contract={'manifest':'pool.jsonl','manifest_sha256':hashlib.sha256((self.root/'pool.jsonl').read_bytes()).hexdigest(),'seed_count':1,'rounds':[{'checkpoint':'weights.bin','records':'r0.jsonl'},{'checkpoint':'weights.bin','records':'r1.jsonl'}],'final':{'checkpoint':'weights.bin','records':'final.jsonl'}}
        self.write('sample_coverage_contract.json',self.contract)
        self.write('optimization_gate.json',{'metrics':{'mae':0},'rules':{'mae':{'direction':'max','limit':1}}})

    def write(self,name,data):
        (self.root/name).write_text(json.dumps(data),encoding='utf-8')

    def lines(self,name,rows):
        (self.root/name).write_text(''.join(json.dumps(r)+'\n' for r in rows),encoding='utf-8')

    def test_all_types_initialize_and_disclose_no_trainer(self):
        self.assertEqual(len(DEFINITIONS),21)
        for kind in DEFINITIONS:
            with self.subTest(task_type=kind):
                self.initialize(kind)
                state=json.loads((self.root/'harness_state.json').read_text(encoding='utf-8'))
                self.assertFalse(state['task_profile']['trainer_bundled'])
                self.assertTrue(profile(kind)['metric_candidates'])

    def test_missing_adapter_blocks_training(self):
        self.initialize('classification')
        self.assertNotEqual(self.run_state('set','--phase','P3','--status','running').returncode,0)

    def test_generic_complete_passes(self):
        self.fixture()
        result=self.run_state('set','--phase','P4','--status','done','--evidence','review.txt')
        self.assertEqual(result.returncode,0,result.stderr)

    def test_changed_adapter_rejected(self):
        self.fixture();(self.root/'runner.py').write_text('changed')
        self.assertNotEqual(self.run_state('set','--phase','P3','--status','running').returncode,0)

    def test_group_leakage_rejected(self):
        self.fixture();self.pool[2]['group']=self.pool[0]['group'];self.lines('pool.jsonl',self.pool)
        self.contract['manifest_sha256']=hashlib.sha256((self.root/'pool.jsonl').read_bytes()).hexdigest();self.write('sample_coverage_contract.json',self.contract)
        self.assertNotEqual(self.run_state('set','--phase','P3','--status','done').returncode,0)

    def test_generic_incomplete_rejected(self):
        self.fixture();self.contract['rounds']=self.contract['rounds'][:1];self.write('sample_coverage_contract.json',self.contract)
        self.assertNotEqual(self.run_state('set','--phase','P3','--status','done').returncode,0)

    def test_generic_test_leakage_rejected(self):
        self.fixture()
        (self.root/'r1.jsonl').write_bytes((self.root/'final.jsonl').read_bytes())
        self.assertNotEqual(self.run_state('set','--phase','P3','--status','done').returncode,0)

    def test_generic_stale_final_rejected(self):
        self.fixture();p=self.root/'final.jsonl';p.write_text(p.read_text().replace('checkpoint_sha256": "','checkpoint_sha256": "old'))
        self.assertNotEqual(self.run_state('set','--phase','P4','--status','done','--evidence','review.txt').returncode,0)


if __name__=='__main__':unittest.main()

