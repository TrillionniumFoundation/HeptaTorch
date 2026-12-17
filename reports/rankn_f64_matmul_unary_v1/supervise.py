#!/usr/bin/env python3
"""Keep a complete exact-process-tree terminal for a fixed native probe."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    for name in ['source', 'build', 'identity', 'output']:
        parser.add_argument('--' + name, type=Path, required=True)
    args = parser.parse_args()
    path = args.source / 'observer-basis/process.py'
    raw = path.read_bytes()
    assert len(raw) == 9586
    assert hashlib.sha256(raw).hexdigest() == '36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'
    spec = importlib.util.spec_from_file_location('whole_original_process_supervisor', path)
    process = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(process)
    args.output.mkdir(parents=True, exist_ok=False)
    directory = args.output / 'process'
    directory.mkdir()
    command = [sys.executable, '-I', '-S', '-B', str(args.source / 'probe.py'),
        '--build', str(args.build), '--identity', str(args.identity),
        '--output', str(args.output / 'actual')]
    (args.output / 'request.json').write_text(json.dumps(dict(argv=command,
        cwd=str(args.source), timeout_seconds=1800), sort_keys=True, indent=2) + '\n')
    receipt = process.execute(command, directory, 1800, cwd=args.source)
    (args.output / 'terminal.json').write_text(json.dumps(receipt, sort_keys=True, indent=2) + '\n')
    assert receipt['stdout_EOF'] and receipt['stderr_EOF']
    assert not receipt.get('timed_out') and not receipt.get('running_descendants_after_cleanup')
    assert path.read_bytes() == raw
    print(json.dumps(dict(status='TERMINAL_FULL_EOF', exit_code=receipt['exit_code'],
        stdout_bytes=receipt['stdout_bytes'], stderr_bytes=receipt['stderr_bytes'])), flush=True)
    return receipt['exit_code']

if __name__ == '__main__':
    raise SystemExit(main())
