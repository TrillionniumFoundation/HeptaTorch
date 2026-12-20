#!/usr/bin/env python3
"""Run the two new direct cold builds sequentially with the frozen controls."""
import hashlib
import json
from pathlib import Path
import shutil
import stat
import subprocess
import sys
import time
import traceback

HERE = Path(__file__).resolve().parent
MANIFEST = '2a06a8219a49ebb93b2bb6bf4880e7fcfbd87dabc808d0e8d03f27c6cc6c2a2e'
SOURCE = '6c5e734a3821ffae4b55b0b5e94e83e355785accb488b55415232ec007ca1ba1'
IMAGE = '7cf5f7b088a2a97d7515bbf910b5addaa547e145ded6d74b8c84e6580c887bae'


def encoded(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + '\n').encode()


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(ok, message):
    if not ok:
        raise ValueError(message)


def physical(path):
    s = path.lstat()
    need(stat.S_ISREG(s.st_mode) and s.st_nlink == 1, 'ordinary single-link input: ' + str(path))
    return dict(device=s.st_dev, inode=s.st_ino, mode=stat.S_IMODE(s.st_mode), bytes=s.st_size,
                mtime_ns=s.st_mtime_ns, ctime_ns=s.st_ctime_ns, links=s.st_nlink)


def put(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as f:
        f.write(encoded(value))


def verify_inputs(preparation):
    for relative, row in preparation['outputs'].items():
        p = HERE / relative
        need(physical(p) == row['physical'], 'unchanged frozen physical input: ' + relative)
        raw = p.read_bytes()
        need(len(raw) == row['bytes'] and sha(raw) == row['sha256'] and physical(p) == row['physical'],
             'unchanged complete frozen bytes: ' + relative)


def main():
    need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,
         'run with -I -S -B and assertions enabled')
    out = HERE / 'receipts/cold-controller'
    out.mkdir(parents=True, exist_ok=False)
    started = time.monotonic()
    report = dict(schema='heptatorch.source33.pinned-direct-cold-controller.v1', status='RUNNING', stages=[],
                  source_sha256=SOURCE, expected_native_sha256=IMAGE, manifest_sha256=MANIFEST,
                  source33_qualified=False, original35_qualified=False, numerical_qualification_transferred=False,
                  result_executable_executed=False, Torch_executed=False, default_modified=False)
    try:
        preparation = json.loads((HERE / 'input-preparation.json').read_bytes())
        need(preparation['status'] == 'PASS_PINNED_INPUT_PREPARATION_ONLY'
             and preparation['manifest_sha256'] == MANIFEST, 'complete fixed input preparation')
        check = json.loads((HERE / 'receipts/source-check/terminal.json').read_bytes())
        checked = json.loads((HERE / 'source-check/build.json').read_bytes())
        need(check['exit_code'] == 0 and not check['timed_out'] and check['all_inputs_unchanged']
             and checked['status'] == 'SOURCE_CHECKED_NATIVE_NOT_RUN'
             and checked['manifest_sha256'] == MANIFEST and checked['source_sha256'] == SOURCE,
             'successful actual check-only with the complete pinned manifest')
        commands = json.loads((HERE / 'commands.json').read_bytes())
        py = str(Path(sys.executable).resolve(strict=True))
        for index, label in enumerate(('native-first', 'native-second')):
            verify_inputs(preparation)
            free = shutil.disk_usage(HERE).free
            need(free >= (410_000_000 if index == 0 else 330_000_000), 'free-space reserve before ' + label)
            need(not (HERE / label).exists(), 'new cold output directory only')
            command = [py, '-I', '-S', '-B', str(HERE / 'execute_command.py'),
                       '--output', str(HERE / 'receipts' / label), '--cwd', str(HERE), '--'] + commands[label]
            request = dict(command=command, cwd=str(HERE), free_before=free, time_ns=time.time_ns(),
                           controller_sha256=sha(Path(__file__).read_bytes()), objects_reused=False)
            put(out / (label + '-request.json'), request)
            print(json.dumps({'stage':label, 'state':'starting', 'free_before':free}), flush=True)
            with (out / (label + '-stdout.bin')).open('xb') as stdout, (out / (label + '-stderr.bin')).open('xb') as stderr:
                child = subprocess.Popen(command, cwd=HERE, stdout=stdout, stderr=stderr)
                put(out / (label + '-started.json'), dict(pid=child.pid, time_ns=time.time_ns()))
                code = child.wait()
            observation = dict(exit_code=code, time_ns=time.time_ns(),
                               stdout_bytes=(out / (label + '-stdout.bin')).stat().st_size,
                               stderr_bytes=(out / (label + '-stderr.bin')).stat().st_size)
            put(out / (label + '-ended.json'), observation)
            need(code == 0, 'actual cold supervisor failed: ' + label)
            terminal_raw = (HERE / 'receipts' / label / 'terminal.json').read_bytes()
            terminal = json.loads(terminal_raw)
            built_raw = (HERE / label / 'build.json').read_bytes()
            built = json.loads(built_raw)
            need(terminal['exit_code'] == 0 and not terminal['timed_out'] and terminal['all_inputs_unchanged'],
                 'complete cold supervisor terminal: ' + label)
            need(built['status'] == 'PASS_NATIVE_BUILD_ONLY' and built['source_sha256'] == SOURCE
                 and built['native_sha256'] == IMAGE and built['manifest_sha256'] == MANIFEST
                 and built['functions'] == 3748 and built['units_planned'] == 31
                 and len(built['processes']) == 32 and built['objects_reused'] is False
                 and built['result_executable_executed'] is False and built['torch_executed'] is False,
                 'complete exact source and image cold outcome: ' + label)
            verify_inputs(preparation)
            row = dict(name=label, status='PASS_NATIVE_BUILD_ONLY', build_sha256=sha(built_raw),
                       build_bytes=len(built_raw), terminal_sha256=sha(terminal_raw),
                       actual_tool_processes=len(built['processes']), native_sha256=built['native_sha256'])
            report['stages'].append(row)
            print(json.dumps(row, sort_keys=True), flush=True)
        report.update(status='PASS_TWO_SEQUENTIAL_DIRECT_COLD_BUILDS_PENDING_ORIGINAL_READER',
                      actual_tool_processes=64, all_prepared_inputs_unchanged=True,
                      elapsed_seconds=time.monotonic() - started, free_after=shutil.disk_usage(HERE).free)
        put(out / 'report.json', report)
        print(json.dumps({k:v for k,v in report.items() if k != 'stages'}, sort_keys=True), flush=True)
        return 0
    except BaseException:
        report.update(status='FAIL_PINNED_DIRECT_COLD_CONTROLLER', error=traceback.format_exc(),
                      elapsed_seconds=time.monotonic() - started, time_ns=time.time_ns())
        put(out / 'report.json', report)
        print(report['error'], file=sys.stderr, flush=True)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
