"""Pick idle GPUs across the bastion-authorized training servers.

Queries each host through the JumpServer bastion (read-only `nvidia-smi`), then
ranks hosts by fully idle GPUs. A GPU counts as free when utilization < 5% and
used memory < 2048 MiB. Disk usage above 90% is flagged, because most training
jobs fail on a full root filesystem before they fail on compute.

Requires: paramiko (use the interpreter verified for jumpserver-connect).
Examples:
    python pick_gpu.py                 # table
    python pick_gpu.py --json          # machine readable
    python pick_gpu.py --min-free 4    # only hosts with >= 4 idle GPUs
"""
import argparse
import base64
import hashlib
import json
import re
import time
from pathlib import Path

import paramiko

ANSI = re.compile(r'\x1b\[[0-?]*[ -/]*[@-~]|\x1b\][^\x07]*(?:\x07|\x1b\\)')
SKILL_ROOT = Path(__file__).resolve().parents[1]
FREE_UTIL = 5.0
FREE_MEM_MIB = 2048.0

QUERY = (
    "echo '###GPU'; "
    "nvidia-smi --query-gpu=index,name,utilization.gpu,memory.used,memory.total,temperature.gpu "
    "--format=csv,noheader,nounits 2>&1; "
    "echo '###META'; uptime | sed 's/^ *//'; free -g | sed -n 2p; nproc; df -h / | tail -1"
)


def default_credentials():
    candidates = [
        Path.home() / '.dsh' / 'skills' / 'jumpserver-connect' / 'credentials.json',
        Path.home() / '.codex' / 'skills' / 'jumpserver-connect' / 'credentials.json',
        Path.home() / '.agents' / 'skills' / 'jumpserver-connect' / 'credentials.json',
    ]
    for path in candidates:
        if path.exists():
            return path
    raise SystemExit('credentials.json not found; pass --credentials')


def receive_until(channel, pattern, timeout):
    received = ''
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if channel.recv_ready():
            raw = channel.recv(65536)
            if not raw:
                raise RuntimeError('connection closed')
            received += raw.decode('utf-8', errors='replace')
            cleaned = ANSI.sub('', received).replace('\r', '')
            if re.search(pattern, cleaned, re.M):
                return cleaned
        elif channel.closed or channel.exit_status_ready():
            raise RuntimeError('channel closed')
        time.sleep(0.05)
    raise TimeoutError('no response: ' + ANSI.sub('', received)[-500:])


class Session:
    def __init__(self, config, timeout=30.0):
        self.config = config
        self.timeout = timeout
        self.client = None
        self.channel = None
        self.asset = None

    def open(self, asset):
        self.close()
        config = self.config
        client = paramiko.SSHClient()

        class PinnedHostKey(paramiko.MissingHostKeyPolicy):
            def missing_host_key(self, client, hostname, key):
                fingerprint = 'SHA256:' + base64.b64encode(
                    hashlib.sha256(key.asbytes()).digest()).decode().rstrip('=')
                if fingerprint != config['host_key_sha256']:
                    raise paramiko.SSHException('JumpServer host key changed: ' + fingerprint)

        client.set_missing_host_key_policy(PinnedHostKey())
        client.connect(config['host'], port=config['port'], username=config['username'],
                       password=config['password'], timeout=10, auth_timeout=15, banner_timeout=10,
                       look_for_keys=False, allow_agent=False)
        channel = client.invoke_shell(width=200, height=50)
        receive_until(channel, r'Opt>\s*', self.timeout)
        channel.sendall('/' + asset + '\n')
        listing = receive_until(channel, r'\[Host\]>\s*', self.timeout)
        rows = []
        for line in listing.splitlines():
            parts = [p.strip() for p in line.split('|')]
            if len(parts) >= 3 and parts[0].isdigit() and parts[2] == asset:
                rows.append(parts)
        if len(rows) != 1:
            raise RuntimeError('expected exactly one asset for %s' % asset)
        channel.sendall(rows[0][0] + '\n')
        try:
            receive_until(channel, r'^[^\n]*@[^\n]*[#$]\s*$', self.timeout)
        except Exception as exc:
            if '未发现账号' in str(exc):
                raise RuntimeError('JumpServer 未给该资产授权账号') from None
            raise
        self.client, self.channel, self.asset = client, channel, asset

    def run(self, script):
        marker = '__PICK_%d__' % int(time.time() * 1000)
        self.channel.sendall('bash -lc %s; pick_rc=$?; printf "\\n%s%%s\\n" "$pick_rc"\n'
                             % (_quote(script), marker))
        out = receive_until(self.channel, r'^' + re.escape(marker) + r'(-?\d+)\s*$', self.timeout)
        code = int(re.search(r'^' + re.escape(marker) + r'(-?\d+)\s*$', out, re.M).group(1))
        return out.split('bash -lc', 1)[-1], code

    def close(self):
        for handle in (self.channel, self.client):
            try:
                if handle:
                    handle.close()
            except Exception:
                pass
        self.client = self.channel = self.asset = None


def _quote(text):
    return "'" + text.replace("'", "'\\''") + "'"


def parse(body):
    gpus, meta, section = [], {}, None
    for raw in body.splitlines():
        line = raw.strip()
        if line == '###GPU':
            section = 'gpu'
            continue
        if line == '###META':
            section = 'meta'
            continue
        if not line or line.startswith('__PICK_'):
            continue
        if section == 'gpu':
            parts = [p.strip() for p in line.split(',')]
            if len(parts) >= 5 and parts[0].isdigit():
                def num(text):
                    try:
                        return float(text)
                    except ValueError:
                        return None
                gpus.append({'index': int(parts[0]), 'name': parts[1], 'util': num(parts[2]),
                             'mem_used': num(parts[3]), 'mem_total': num(parts[4]),
                             'temp': num(parts[5]) if len(parts) > 5 else None})
        elif section == 'meta':
            if 'load average' in line:
                meta['load1'] = line.split('load average:')[-1].split(',')[0].strip()
            elif 'Mem:' in line:
                cols = line.split()
                if len(cols) >= 4:
                    meta['mem_total_gb'] = cols[1]
                    meta['mem_avail_gb'] = cols[-1]
            elif re.fullmatch(r'\d+', line):
                meta['cores'] = int(line)
            elif line.startswith('/dev/'):
                cols = line.split()
                if len(cols) >= 5:
                    meta['disk_use_pct'] = cols[4]
    return gpus, meta


def summarize(host, gpus, meta):
    free = [g for g in gpus if (g['util'] or 0) < FREE_UTIL and (g['mem_used'] or 0) < FREE_MEM_MIB]
    total_free_vram = sum((g['mem_total'] or 0) - (g['mem_used'] or 0) for g in gpus)
    disk = meta.get('disk_use_pct', '?')
    try:
        disk_full = float(str(disk).rstrip('%')) >= 90.0
    except ValueError:
        disk_full = False
    return {
        'host': host['ip'], 'label': host.get('label', host['ip']),
        'gpus_total': len(gpus), 'gpus_free': len(free),
        'free_indexes': [g['index'] for g in free],
        'free_vram_gb': round(total_free_vram / 1024.0),
        'load1': meta.get('load1'), 'cores': meta.get('cores'),
        'mem_avail_gb': meta.get('mem_avail_gb'), 'disk_use_pct': disk,
        'disk_warning': disk_full,
        'busy': ['#%d:%d%%/%.1fGB' % (g['index'], int(g['util'] or 0), (g['mem_used'] or 0) / 1024.0)
                 for g in gpus if g not in free],
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--hosts', type=Path, default=SKILL_ROOT / 'hosts.json')
    ap.add_argument('--credentials', type=Path, default=None)
    ap.add_argument('--min-free', type=int, default=1, help='only report hosts with at least N idle GPUs')
    ap.add_argument('--top', type=int, default=0, help='limit rows (0 = all)')
    ap.add_argument('--json', action='store_true')
    args = ap.parse_args()

    hosts = json.loads(args.hosts.read_text(encoding='utf-8-sig'))
    credentials = args.credentials or default_credentials()
    config = json.loads(Path(credentials).read_text(encoding='utf-8-sig'))

    session = Session(config)
    results, errors = [], []
    try:
        for host in hosts:
            try:
                session.open(host['ip'])
                body, code = session.run(QUERY)
                if code != 0:
                    raise RuntimeError('remote exit %s' % code)
                gpus, meta = parse(body)
                if not gpus:
                    raise RuntimeError('no GPU rows (host may have no NVIDIA driver)')
                results.append(summarize(host, gpus, meta))
            except Exception as exc:
                errors.append({'host': host['ip'], 'label': host.get('label', host['ip']),
                               'error': '%s: %s' % (type(exc).__name__, exc)})
    finally:
        session.close()

    results.sort(key=lambda item: (-item['gpus_free'], item['disk_warning'], -item['free_vram_gb']))
    candidates = [r for r in results if r['gpus_free'] >= args.min_free]
    if args.top:
        results = results[:args.top]

    if args.json:
        print(json.dumps({'candidates': candidates, 'all': results, 'errors': errors},
                         ensure_ascii=False, indent=2))
    else:
        if candidates:
            print('可立即使用的机器（按空闲卡数排序）：')
            for item in candidates:
                warn = '  [磁盘 %s 偏高，先确认空间]' % item['disk_use_pct'] if item['disk_warning'] else ''
                print('  %-24s 空闲卡 %d/%d %s  空闲显存 %d GB  load %s/%s 核  内存余 %s GB%s'
                      % (item['label'], item['gpus_free'], item['gpus_total'],
                         item['free_indexes'], item['free_vram_gb'], item['load1'],
                         item['cores'], item['mem_avail_gb'], warn))
        else:
            print('没有满足 --min-free %d 的机器' % args.min_free)
        busy = [r for r in results if r['gpus_free'] < args.min_free]
        if busy:
            print('其余已授权机器：')
            for item in busy:
                print('  %-24s 空闲卡 %d/%d  占用情况 %s'
                      % (item['label'], item['gpus_free'], item['gpus_total'], ' '.join(item['busy'])))
        for item in errors:
            print('  取数失败 %-20s %s' % (item['label'], item['error']))

    return 2 if errors and not results else 0


if __name__ == '__main__':
    raise SystemExit(main())
