#!/usr/bin/env python3
"""Run a phase with the unchanged frozen process supervisor and preserve its terminal."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import sys

def save(path, value):
    raw = (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()
    with path.open('xb') as stream:
        stream.write(raw)
    path.chmod(0o644)
    assert path.read_bytes() == raw

def main():
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
    os.umask(0o022)
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--supervisor', type=Path, required=True)
    parser.add_argument('--control', type=Path, required=True)
    parser.add_argument('--cwd', type=Path, required=True)
    parser.add_argument('argv', nargs=argparse.REMAINDER)
    args = parser.parse_args()
    command = args.argv[1:] if args.argv[:1] == ['--'] else args.argv
    assert command
    raw = args.supervisor.read_bytes()
    assert len(raw) == 9586 and hashlib.sha256(raw).hexdigest() == '36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'
    spec = importlib.util.spec_from_file_location('original_complete_process_supervisor', args.supervisor)
    supervisor = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = supervisor
    spec.loader.exec_module(supervisor)
    args.control.mkdir(parents=True, exist_ok=False)
    save(args.control / 'request-intent.json', dict(argv=command, cwd=str(args.cwd), timeout_seconds=1200,
         original_supervisor=dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())))
    terminal = supervisor.execute(command, args.control, 1200, cwd=args.cwd, mirror_stderr=False)
    save(args.control / 'terminal.json', terminal)
    assert args.supervisor.read_bytes() == raw
    print(json.dumps(dict(status='ORIGINAL_PHASE_TERMINAL', terminal=terminal), sort_keys=True), flush=True)
    assert terminal['started'] and terminal['exit_code'] == 0 and terminal['stdout_EOF'] and terminal['stderr_EOF'] and terminal['stderr_bytes'] == 0
    assert not any(terminal.get(key) for key in ('timed_out', 'execution_error', 'forced_cleanup',
                  'cleanup_errors', 'terminated_process_groups', 'running_descendants_after_cleanup'))

if __name__ == '__main__':
    main()
