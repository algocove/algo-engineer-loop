"""Check unique real frame/ROI coverage, cumulative doubling and final review.

All paths in coverage_contract.json are relative to the task directory.
This validates evidence consistency, not the truth of a human annotation.
"""
import argparse
import hashlib
import json
from pathlib import Path


def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()


def check(task_dir, final=False, partial=False):
    root = Path(task_dir)
    def file(name):
        p = root / name
        if not p.is_file():
            raise ValueError('Missing evidence: ' + str(p))
        return p
    def rows(name):
        return [json.loads(x) for x in file(name).read_text(encoding='utf-8-sig').splitlines() if x.strip()]
    def indexed(name):
        result = {}
        for row in rows(name):
            key = row['id']
            if key in result:
                raise ValueError('Duplicate sample ID: ' + str(key))
            result[key] = row
        return result
    c = json.loads(file('coverage_contract.json').read_text(encoding='utf-8-sig'))
    if sha(file(c['inventory'])) != c['inventory_sha256']:
        raise ValueError('Source inventory hash changed')
    if sha(file(c['pool'])) != c['pool_sha256']:
        raise ValueError('Frozen pool hash changed')
    pool = indexed(c['pool'])
    expected, sources = set(), set()
    for s in rows(c['inventory']):
        if s['source_id'] in sources or s['split'] not in ('train', 'val', 'test'):
            raise ValueError('Duplicate source or invalid split')
        sources.add(s['source_id'])
        if not isinstance(s['frames'], int) or s['frames'] <= 0 or not s['rois'] or len(set(s['rois'])) != len(s['rois']):
            raise ValueError('Invalid frame count/ROIs')
        if sha(file(s['decode_evidence'])) != s['decode_sha256']:
            raise ValueError('Decode evidence hash mismatch')
        for i in range(s['frames']):
            for roi in s['rois']:
                key = f"{s['source_id']}:{i}:{roi}"
                expected.add(key)
                if key not in pool or pool[key]['split'] != s['split']:
                    raise ValueError('Missing frame-slot or split drift: ' + key)
    if set(pool) != expected or not expected:
        raise ValueError('Pool differs from source frame x ROI inventory')
    dev = {k for k, v in pool.items() if v['split'] != 'test'}
    if not dev:
        raise ValueError('Empty development pool')
    def verify(record, checkpoint):
        if record.get('checkpoint_sha256') != checkpoint or 'prediction' not in record:
            raise ValueError('Missing/stale prediction: ' + record['id'])
        if record.get('review') not in ('confirmed', 'corrected', 'confirmed_negative'):
            raise ValueError('Unresolved/silver-only review: ' + record['id'])
        if 'label' not in record or not record.get('reviewer'):
            raise ValueError('Missing label/reviewer: ' + record['id'])
        file(record['review_evidence'])
        file(pool[record['id']]['crop'])
    previous = set()
    if not isinstance(c['seed_count'], int) or c['seed_count'] <= 0:
        raise ValueError('Invalid seed_count')
    counts = []
    for round_info in c['rounds']:
        records = indexed(round_info['records'])
        current = set(records)
        required = min(len(dev), 2 * len(previous) if previous else c['seed_count'])
        if not previous <= current or not current <= dev or len(current) < required:
            raise ValueError(f'Round growth failure: {len(current)} unique; required >= {required}; no removal/test leakage allowed')
        checkpoint = sha(file(round_info['checkpoint']))
        for record in records.values():
            verify(record, checkpoint)
        previous = current
        counts.append(len(current))
    if not partial and previous != dev:
        raise ValueError(f'Development coverage incomplete: {len(previous)}/{len(dev)}')
    final_count = 0
    if final:
        records = indexed(c['final']['records'])
        if set(records) != expected:
            raise ValueError(f'Final full-pool coverage incomplete: {len(records)}/{len(expected)}')
        checkpoint = sha(file(c['final']['checkpoint']))
        for record in records.values():
            verify(record, checkpoint)
        final_count = len(records)
    return {'passed': True, 'total_frame_slots': len(expected), 'development': len(dev),
            'blind_test': len(expected - dev), 'round_unique_counts': counts,
            'final_evaluated_and_reviewed': final_count,
            'scope': 'final' if final else 'development',
            'contract_sha256': sha(file('coverage_contract.json'))}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--task-dir', required=True)
    p.add_argument('--final', action='store_true')
    p.add_argument('--partial', action='store_true', help='validate completed expansion rounds, not full completion')
    a = p.parse_args()
    try:
        if a.final and a.partial:
            raise ValueError('--final and --partial are mutually exclusive')
        result = check(a.task_dir, a.final, a.partial)
    except (ValueError, KeyError, TypeError, OSError) as e:
        print(json.dumps({'passed': False, 'error': str(e)}, ensure_ascii=False))
        return 1
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
