"""Normalize structured showcase CLI output before publishing it."""
import json


def public_stdout(stdout, command, report):
    """Keep only the expected fields and omit machine-specific paths."""
    try:
        raw = json.loads(stdout)
    except (TypeError, ValueError):
        raise ValueError('Invalid showcase CLI output') from None
    if (not isinstance(raw, dict)
            or set(raw) != {'command', 'output', 'passed'}
            or raw['command'] != command
            or not isinstance(raw['output'], str)
            or raw['passed'] is not report.get('passed')):
        raise ValueError('Unexpected showcase CLI output')
    return json.dumps({
        'command': command,
        'output': f'<demo-dir>/{command}.report.json',
        'passed': raw['passed'],
    }, ensure_ascii=False) + '\n'
