"""Generic coverage ledger for image, text, audio, sequence and query units.

Not a substitute for modality-specific split checks or ground-truth review.
"""
import json
from pathlib import Path
from coverage_gate import sha


def check(task_dir, final=False):
    root=Path(task_dir)
    def file(name):
        p=root/name
        if not p.is_file():raise ValueError('missing artifact: '+str(p))
        return p
    def rows(name):
        values=[json.loads(x) for x in file(name).read_text(encoding='utf-8-sig').splitlines() if x.strip()]
        result={}
        for row in values:
            if not isinstance(row['id'],str) or not row['id'] or row['id'] in result:raise ValueError('invalid/duplicate ID')
            result[row['id']]=row
        return result
    c=json.loads(file('sample_coverage_contract.json').read_text(encoding='utf-8-sig'))
    if sha(file(c['manifest']))!=c['manifest_sha256']:raise ValueError('manifest hash changed')
    pool=rows(c['manifest'])
    if not pool:raise ValueError('empty pool')
    groups={}
    for r in pool.values():
        if r['split'] not in ('train','val','test') or not r['group']:raise ValueError('invalid split/group')
        if groups.setdefault(r['group'],r['split'])!=r['split']:raise ValueError('group leakage')
        file(r['source'])
    dev={k for k,v in pool.items() if v['split']!='test'}
    if not dev:raise ValueError('empty development pool')
    seed=c['seed_count']
    if type(seed) is not int or seed<=0:raise ValueError('invalid seed count')
    def validate_records(info,expected=None):
        rr=rows(info['records'])
        checkpoint=sha(file(info['checkpoint']))
        if expected is not None and set(rr)!=expected:raise ValueError('incomplete final pool')
        if not set(rr)<=set(pool):raise ValueError('unknown IDs')
        for record in rr.values():
            if record['checkpoint_sha256']!=checkpoint:raise ValueError('stale prediction')
            if 'prediction' not in record or 'label' not in record:raise ValueError('missing prediction/label')
            if record['review'] not in ('confirmed','corrected','confirmed_negative') or not record['reviewer']:raise ValueError('unresolved review')
            file(record['review_evidence'])
        return set(rr)
    previous=set()
    for info in c['rounds']:
        current=validate_records(info)
        required=min(len(dev),2*len(previous) if previous else seed)
        if not previous<=current or not current<=dev or len(current)<required:raise ValueError('growth failure or test leakage')
        previous=current
    if previous!=dev:raise ValueError('development pool incomplete')
    if final:validate_records(c['final'],set(pool))
    return {'passed':True,'total_units':len(pool),'development_units':len(dev),'final':final}


def check_adapter(task_dir, task_type):
    root=Path(task_dir)
    c=json.loads((root/'adapter_contract.json').read_text(encoding='utf-8-sig'))
    if c['task_type']!=task_type:raise ValueError('adapter task mismatch')
    for name in ('runner','evaluator'):
        p=root/c[name]['path']
        if not p.is_file() or sha(p)!=c[name]['sha256']:raise ValueError('adapter missing or changed: '+name)
    if not c['command'] or not c['metric_definitions'] or not c['split_audit']:
        raise ValueError('missing execution/metric/split definition')
    if not (root/c['split_audit']).is_file():raise ValueError('missing modality-specific split audit')

