"""Maintain harness_state.json for the algorithm-engineer loop.

The state file is the single source of truth for phase progress, evidence and the
next action. Gate phases (P2/P4/P7/P8) refuse to be marked done without evidence.

Examples:
    python harness_state.py init --task-dir work/demo --task-id demo \
        --requirement "识别划船图标" --task-type detection --branch feature/pbz-boat-20261124
    python harness_state.py set --task-dir work/demo --phase P2 --status done \
        --evidence runs/R00/audit/summary.json
    python harness_state.py set --task-dir work/demo --phase P3 --status running \
        --round R02 --next "跑 mine_errors 与 round_gate"
    python harness_state.py show --task-dir work/demo
"""
import argparse
import datetime
import json
import os
import sys
import tempfile
from pathlib import Path
from task_catalog import DEFINITIONS, LEGACY_FRAME_TASKS, NON_TRAINING_TASKS, profile

PHASES = ['P0', 'P1', 'P2', 'P3', 'P4', 'P5', 'P6', 'P7', 'P8', 'P9']
PHASE_NAMES = {
    'P0': '受理与拆解', 'P1': '素材建池与ROI校准', 'P2': '数据门禁', 'P3': '训练迭代',
    'P4': '放行与导出', 'P5': '部署接入', 'P6': '构建与测试', 'P7': '真机验证',
    'P8': '提交与推送', 'P9': '交付与清理',
}
EVIDENCE_REQUIRED = {'P2', 'P4', 'P7', 'P8'}
STATUSES = ('pending', 'running', 'done', 'blocked')


def now():
    return datetime.datetime.now().astimezone().isoformat(timespec='seconds')


def state_path(task_dir):
    return Path(task_dir) / 'harness_state.json'


def load(task_dir):
    path = state_path(task_dir)
    if not path.exists():
        raise SystemExit('no harness_state.json in %s (run init first)' % task_dir)
    return json.loads(path.read_text(encoding='utf-8'))


def save(task_dir, state):
    path = state_path(task_dir)
    path.parent.mkdir(parents=True, exist_ok=True)
    state['updated_at'] = now()
    fd, tmp = tempfile.mkstemp(dir=str(path.parent), prefix='.harness_state', suffix='.tmp')
    try:
        with os.fdopen(fd, 'w', encoding='utf-8') as handle:
            json.dump(state, handle, ensure_ascii=False, indent=2)
            handle.write('\n')
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


def cmd_init(args):
    task_dir = Path(args.task_dir)
    if state_path(task_dir).exists() and not args.force:
        raise SystemExit('%s already exists (use --force to overwrite)' % state_path(task_dir))
    state = {
        'task_id': args.task_id,
        'requirement': args.requirement,
        'task_type': args.task_type,
        'task_profile': profile(args.task_type),
        'branch': args.branch or '',
        'work_root': str(task_dir),
        'created_at': now(),
        'updated_at': now(),
        'phase': 'P0',
        'phase_status': 'running',
        'round': None,
        'phases': {p: {'status': 'pending', 'evidence': []} for p in PHASES},
        'compute': {},
        'blockers': [],
        'next_action': '写 plan.md，确认任务类型与门禁阈值',
        'history': [{'at': now(), 'phase': 'P0', 'status': 'running', 'note': 'harness 初始化'}],
    }
    state['phases']['P0'] = {'status': 'running', 'evidence': []}
    save(task_dir, state)
    print('initialized %s (phase P0 受理与拆解)' % state_path(task_dir))


def enforce_coverage(task_dir, state, phase, status):
    task_type = state.get('task_type')
    if task_type not in DEFINITIONS:
        raise SystemExit('Unknown task type; update the task registry before continuing')
    if task_type in NON_TRAINING_TASKS:
        return
    final = status == 'done' and phase in ('P4', 'P5', 'P6', 'P7', 'P8', 'P9')
    required = final or (phase == 'P3' and status == 'done') or (phase == 'P4' and status == 'running')
    try:
        if task_type not in LEGACY_FRAME_TASKS and ((phase == 'P3' and status == 'running') or required):
            from sample_gate import check_adapter
            check_adapter(task_dir, task_type)
        if required:
            if task_type in LEGACY_FRAME_TASKS:
                from coverage_gate import check
            else:
                from sample_gate import check
            check(task_dir, final=final)
            if final:
                from optimization import gate
                request = Path(task_dir) / 'optimization_gate.json'
                verdict = gate(json.loads(request.read_text(encoding='utf-8-sig')))
                if not verdict['passed']:
                    raise ValueError('multi-objective optimization gate failed')
    except (ValueError, KeyError, TypeError, OSError) as exc:
        raise SystemExit('Task adapter / coverage / quality gate refused: ' + str(exc))


def cmd_set(args):
    state = load(args.task_dir)
    if args.phase not in PHASES:
        raise SystemExit('unknown phase %s (use %s)' % (args.phase, '/'.join(PHASES)))
    if args.status not in STATUSES:
        raise SystemExit('unknown status %s (use %s)' % (args.status, '/'.join(STATUSES)))

    entry = state['phases'][args.phase]
    if args.evidence:
        for item in args.evidence:
            if item not in entry['evidence']:
                entry['evidence'].append(item)
    if args.status == 'done' and args.phase in EVIDENCE_REQUIRED and not entry['evidence']:
        raise SystemExit('refusing to mark %s (%s) done without --evidence'
                         % (args.phase, PHASE_NAMES[args.phase]))
    if args.status == 'blocked' and not args.blocker:
        raise SystemExit('blocked requires --blocker "现状证据/已排除原因/可选方案代价"')

    enforce_coverage(args.task_dir, state, args.phase, args.status)
    previous = state['phase']
    entry['status'] = args.status
    if args.status in ('done', 'blocked'):
        entry['finished_at'] = now()
    if args.round:
        state['round'] = args.round
        entry.setdefault('rounds', [])
        if args.round not in entry['rounds']:
            entry['rounds'].append(args.round)
    if args.server or args.gpus or args.job or args.log:
        compute = state.setdefault('compute', {})
        if args.server:
            compute['server'] = args.server
        if args.gpus:
            compute['gpus'] = [g.strip() for g in args.gpus.split(',') if g.strip()]
        if args.job:
            compute['job'] = args.job
        if args.log:
            compute['log'] = args.log

    if args.blocker:
        state['blockers'] = [b for b in state['blockers'] if b.get('phase') != args.phase]
        state['blockers'].append({'phase': args.phase, 'reason': args.blocker, 'at': now()})
    elif args.status in ('done', 'running'):
        state['blockers'] = [b for b in state['blockers'] if b.get('phase') != args.phase]

    state['phase'] = args.phase
    state['phase_status'] = args.status
    if args.next:
        state['next_action'] = args.next
    elif args.status == 'done':
        index = PHASES.index(args.phase)
        if index + 1 < len(PHASES):
            nxt = PHASES[index + 1]
            state['next_action'] = '进入 %s %s' % (nxt, PHASE_NAMES[nxt])
    state.setdefault('history', []).append({
        'at': now(), 'phase': args.phase, 'status': args.status,
        'from': previous, 'note': args.note or '',
    })
    save(args.task_dir, state)
    print('%s %s -> %s%s' % (args.phase, PHASE_NAMES[args.phase], args.status,
                             (' ; next: ' + state['next_action']) if state['next_action'] else ''))
    if state['blockers']:
        print('BLOCKED: %s' % state['blockers'][-1]['reason'])


def cmd_show(args):
    state = load(args.task_dir)
    print('task      : %s (%s)' % (state['task_id'], state['task_type']))
    print('phase     : %s %s [%s]%s' % (state['phase'], PHASE_NAMES[state['phase']],
                                        state['phase_status'],
                                        (' round=' + state['round']) if state.get('round') else ''))
    print('branch    : %s' % state.get('branch') or '-')
    print('next      : %s' % state.get('next_action'))
    if state.get('compute'):
        print('compute   : %s' % json.dumps(state['compute'], ensure_ascii=False))
    for blocker in state.get('blockers', []):
        print('blocker   : [%s] %s' % (blocker.get('phase'), blocker.get('reason')))
    print('phases    :')
    for phase in PHASES:
        entry = state['phases'].get(phase, {})
        mark = {'done': 'OK ', 'running': '>> ', 'blocked': '!! ', 'pending': '   '}.get(entry.get('status'), '   ')
        extra = ' evidence=%d' % len(entry.get('evidence', []))
        rounds = (' rounds=%s' % ','.join(entry.get('rounds', []))) if entry.get('rounds') else ''
        print('  %s%s %-10s %s%s' % (mark, phase, PHASE_NAMES[phase], entry.get('status'), extra + rounds))


def cmd_next(args):
    state = load(args.task_dir)
    print(state.get('next_action') or '(no next action recorded)')
    if state.get('blockers'):
        for blocker in state['blockers']:
            print('BLOCKED [%s]: %s' % (blocker.get('phase'), blocker.get('reason')))
        return 1
    return 0


def cmd_check(args):
    state = load(args.task_dir)
    problems, warnings = [], []
    for phase in PHASES:
        entry = state['phases'].get(phase, {})
        if entry.get('status') == 'done' and phase in EVIDENCE_REQUIRED and not entry.get('evidence'):
            problems.append('%s marked done without evidence' % phase)
    if state.get('phase_status') == 'blocked' and not state.get('blockers'):
        problems.append('phase_status=blocked but blockers list is empty')
    if not state.get('next_action'):
        problems.append('next_action is empty')
    started = [p for p in PHASES if state['phases'].get(p, {}).get('status') in ('running', 'done')]
    if started:
        frontier = max(PHASES.index(p) for p in started)
        for phase in PHASES[:frontier]:
            if state['phases'].get(phase, {}).get('status') == 'pending':
                warnings.append('%s %s still pending while later phases started (%s)'
                                % (phase, PHASE_NAMES[phase], ', '.join(started)))
    for phase in PHASES:
        entry = state['phases'].get(phase, {})
        try:
            enforce_coverage(args.task_dir, state, phase, entry.get('status'))
        except SystemExit as exc:
            problems.append(str(exc))
    for warning in warnings:
        print('WARNING: %s' % warning)
    for problem in problems:
        print('PROBLEM: %s' % problem)
    print('check: %s' % ('FAIL' if problems else ('OK (with warnings)' if warnings else 'OK')))
    return 1 if problems else 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='command', required=True)

    p = sub.add_parser('init', help='create harness_state.json')
    p.add_argument('--task-dir', required=True)
    p.add_argument('--task-id', required=True)
    p.add_argument('--requirement', required=True)
    p.add_argument('--task-type', required=True,
                   choices=sorted(DEFINITIONS))
    p.add_argument('--branch', default='')
    p.add_argument('--force', action='store_true')
    p.set_defaults(func=cmd_init)

    p = sub.add_parser('set', help='update phase / evidence / next action')
    p.add_argument('--task-dir', required=True)
    p.add_argument('--phase', required=True)
    p.add_argument('--status', required=True)
    p.add_argument('--evidence', action='append', default=[])
    p.add_argument('--round')
    p.add_argument('--next')
    p.add_argument('--blocker')
    p.add_argument('--note', default='')
    p.add_argument('--server')
    p.add_argument('--gpus')
    p.add_argument('--job')
    p.add_argument('--log')
    p.set_defaults(func=cmd_set)

    p = sub.add_parser('show', help='print current state')
    p.add_argument('--task-dir', required=True)
    p.set_defaults(func=cmd_show)

    p = sub.add_parser('next', help='print the next action (exit 1 when blocked)')
    p.add_argument('--task-dir', required=True)
    p.set_defaults(func=cmd_next)

    p = sub.add_parser('check', help='validate the state file')
    p.add_argument('--task-dir', required=True)
    p.set_defaults(func=cmd_check)

    args = ap.parse_args()
    result = args.func(args)
    return result if isinstance(result, int) else 0


if __name__ == '__main__':
    sys.exit(main())

