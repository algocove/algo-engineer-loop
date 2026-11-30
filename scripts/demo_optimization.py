"""Exercise all six commands using constructed fixtures, NOT real model results."""
import argparse
import json
from pathlib import Path
import subprocess
import sys


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output-dir', type=Path, default=Path('work/optimization-demo'))
    args = p.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    rows = [dict(id=str(i), group=f'video-{i%4}', split='val', confidence=0.99,
                 correct=True, label_sha256='fixture-not-real-ground-truth') for i in range(100)]
    base = dict(dataset_sha256='fixture-dataset', evaluation_sha256='fixture-evaluation',
                environment='fixture-cpu', seed=7, split='val',
                config={'augmentation': {'blur': 0.0}}, metrics={'f1': 0.9})
    requests = {
        'select': {'records': rows, 'budget': 12, 'already_selected': ['0', '1']},
        'ablate': {'baseline': base, 'candidate': {**base, 'config': {'augmentation': {'blur': 0.1}}, 'metrics': {'f1': 0.92}}, 'factor': 'augmentation.blur'},
        'domain-gap': {'records': [{**r, 'domain': 'real' if i<50 else 'synthetic', 'slice': 'dark' if i%2 else 'bright'} for i,r in enumerate(rows)]},
        'calibrate': {'records': rows, 'max_error_rate': 0.05, 'min_accepted': 50, 'min_coverage': 0.8},
        'gate': {'metrics': {'f1': 0.92, 'latency_p95_ms': 4.0, 'rejection_rate': 0.01}, 'rules': {'f1': {'direction': 'min', 'limit': 0.9}, 'latency_p95_ms': {'direction': 'max', 'limit': 5.0}, 'rejection_rate': {'direction': 'max', 'limit': 0.05}}},
        'regression': {'baseline': rows, 'candidate': rows, 'max_accuracy_drop': 0.01, 'min_group_count': 20},
    }
    for name in requests:
        if any((args.output_dir/f'{name}.{kind}.json').exists() for kind in ('request', 'report')):
            raise SystemExit('Use a fresh output directory; demo will not overwrite files')
    for name, data in requests.items():
        request = args.output_dir / f'{name}.request.json'
        report = args.output_dir / f'{name}.report.json'
        request.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')
        subprocess.run([sys.executable, str(Path(__file__).with_name('optimization.py')), name,
                        '--input', str(request), '--output', str(report)], check=True)
    print('Completed six fixture analyses. These numbers are not model benchmarks.')


if __name__ == '__main__':
    main()
