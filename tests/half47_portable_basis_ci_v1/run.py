#!/usr/bin/env python3
"""Replay the complete Half47 source inverse using only fixed Git originals."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import stat
import subprocess
import sys
import time
import traceback

PINS = json.loads("{\"tests/half47_portable_basis_v1/verify.py\":{\"bytes\":12500,\"sha256\":\"fb256a2e0f77696748bc2ca83de6131d159ef49b85dcbca094ee2eafd393e8e4\",\"git_blob\":\"6186478d435158ca5c55515c2a0f80a50a7922cf\"},\"tests/half47_portable_basis_v1/basis-pins.json\":{\"bytes\":2937,\"sha256\":\"46d50254882228e8db14683ff1d04be90646eaec1755255a2b1e47aaba3018fd\",\"git_blob\":\"b64298a3210fe41c95bb483ca2d8447a7263118d\"},\"tests/half47_portable_basis_v1/README.md\":{\"bytes\":2254,\"sha256\":\"67b717934bd2625dcc0ab1b6bbeb5c14e9376b120de0af88f254ab0240627e86\",\"git_blob\":\"dad9a22ce6def2225c4f7fa9f5bfd46579860272\"},\"tests/half47_portable_basis_v1/source-provenance.json\":{\"bytes\":1249,\"sha256\":\"8798d7eda6c8538790b1f6fddcfa43bc356437045dddb3c061e6faa7200ed02b\",\"git_blob\":\"8d76b4a92f530be1527eeed63d89c6ef9e898837\"},\"evidence/common2662-half47-portable-source-v1/capture-report.json\":{\"bytes\":597,\"sha256\":\"7fa4e220b22b415ba1338ab46e3b6888362190229be474c9deaffbfa8a1b2b43\",\"git_blob\":\"c65f1fd0510789af2502b231f52c59af03c8c338\"},\"evidence/common2662-half47-portable-source-v1/manifest.json\":{\"bytes\":26936,\"sha256\":\"307b83d8ba193e35204c686bf6462359f2ca306a46c97bdc6cb0d4183af1c333\",\"git_blob\":\"99f022423833cfd097a9418df984b3c32dd5aec0\"},\"evidence/common2662-half47-portable-source-v1/payload.json.gz\":{\"bytes\":448898,\"sha256\":\"9a629cbcb39cb501abf1ef3f38c0994342d3fdec8b2716cb648cdf916c92d0a7\",\"git_blob\":\"c798cc2c692b10ed0a0fa73f52294b71ac7b75c0\"},\"evidence/common2662-half47-portable-source-v1/restore.py\":{\"bytes\":2557,\"sha256\":\"b17b9df523bc1a7e8a3a6b25013a84d96b6b0dc9f0528fbd0d4c11ea2de42e62\",\"git_blob\":\"2a4cd64954dd78618ab9347e4cc4213531480824\"},\"reports/common2662_half47_portable_source_v1/complete-local-restore.json\":{\"bytes\":11164,\"sha256\":\"7764029df06cb84f75a8ebbd879bece08a773eb9982802bf4be42634ee52f3de\",\"git_blob\":\"30d7201adcbc54da2c93a01f81e34a8545d5502c\"},\"reports/common2662_half47_portable_source_v1/portable-source-actual-v1-report.json\":{\"bytes\":32588,\"sha256\":\"53bf4f2c317643390b3277ba6a7c1e403195c050085ccf837c0498a80df8582e\",\"git_blob\":\"8955892b14eab38c9278cf767d3ac3a96dab176a\"},\"reports/common2662_half47_portable_source_v1/portable-source-authority-v1-receipt.json\":{\"bytes\":997,\"sha256\":\"a43c212fe2732db93ac96c9fdf350ff10aaa44093f44e21afa4053788368382c\",\"git_blob\":\"9b96b285bb42a19e4f3785e260d0adb06f4d8960\"}}")
EXPECTED = 'PASS_COMPLETE_ORIGINAL4_V2_10_V3_12_AND_V4_13_SOURCE_INVERSES'
PACKAGE = 'evidence/common2662-half47-portable-source-v1'
SOURCE = 'tests/half47_portable_basis_v1'
SCOPE = dict(native_executed=False, Torch_executed=False, whole47_qualified=False,
             original239_sequential_qualified=False, full_PyTorch_rewrite_claimed=False)

def need(value, message):
    if not value:
        raise AssertionError(message)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def dump(path, value):
    with path.open('x', encoding='utf-8') as stream:
        json.dump(value, stream, sort_keys=True, indent=2)
        stream.write('\n')

def bound(path):
    info = path.lstat()
    need(stat.S_ISREG(info.st_mode) and not path.is_symlink(), 'ordinary complete input')
    raw = path.read_bytes()
    after = path.lstat()
    identity = lambda s: [s.st_dev, s.st_ino, s.st_size, s.st_mode, s.st_mtime_ns, s.st_ctime_ns]
    need(identity(info) == identity(after) and len(raw) == after.st_size, 'stable whole input')
    return dict(**pin(raw), git_blob=hashlib.sha1(
        ('blob ' + str(len(raw)) + '\0').encode() + raw).hexdigest(),
        identity=identity(after), mode=stat.S_IMODE(after.st_mode))

def invoke(label, argv, root, records):
    started = time.time_ns()
    timed_out = False
    process = subprocess.Popen(argv, cwd=root, stdin=subprocess.DEVNULL,
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    dump(root / (label + '-started.json'), dict(pid=process.pid, argv=argv,
         cwd=str(root), started_utc_ns=started, timeout_seconds=180))
    try:
        stdout, stderr = process.communicate(timeout=180)
    except subprocess.TimeoutExpired:
        timed_out = True
        process.kill()
        stdout, stderr = process.communicate()
    (root / (label + '-stdout.bin')).write_bytes(stdout)
    (root / (label + '-stderr.bin')).write_bytes(stderr)
    record = dict(pid=process.pid, argv=argv, cwd=str(root), started_utc_ns=started,
                  elapsed_ns=time.time_ns() - started, exit_code=process.returncode,
                  stdout=pin(stdout), stderr=pin(stderr), stdout_EOF=True, stderr_EOF=True,
                  timed_out=timed_out)
    records.append(record)
    dump(root / (label + '-terminal.json'), record)
    need(not timed_out and process.returncode == 0 and stderr == b'',
         label + ': actual successful process with complete streams')
    return stdout

def scope(report):
    need(report['status'] == EXPECTED, 'complete original inverse result')
    need([report[k] for k in ('complete_v4_source_files', 'complete_original_source_files',
         'complete_predecessor_v2_files', 'complete_failed_v3_source_files')] == [13, 4, 10, 12],
         'all four complete frozen source populations')
    need(report['audit'] == dict(process_attempts=0, Torch_import_attempts=0),
         'real earliest audit has no child or Torch attempt')
    need(report['all_input_files_unchanged'] is True
         and report['explicit_verifier_derivation']['exact_whole_inverse'] is True,
         'whole byte inverse and unchanged physical sources')
    for name, value in SCOPE.items():
        need(report[name] is value, 'source-only scope: ' + name)

def work(repository, root, records):
    before = {}
    for name, wanted in sorted(PINS.items()):
        row = bound(repository / name)
        need({k: row[k] for k in wanted} == wanted, 'whole Git input pin: ' + name)
        before[name] = row
    before['tests/half47_portable_basis_ci_v1/run.py'] = bound(Path(__file__).resolve())
    dump(root / 'all-Git-inputs-before.json', before)
    argv = [sys.executable, '-I', '-S', '-B']
    restored = root / 'restored-originals'
    invoke('restore53', argv + [str(repository / PACKAGE / 'restore.py'),
           '--package', str(repository / PACKAGE), '--output', str(restored)], root, records)
    restore_report = json.loads((root / 'restored-originals-restore-report.json').read_bytes())
    need(restore_report['status'] == 'PASS_ALL_PHYSICAL_ORIGINAL_BYTES_AND_MODES'
         and restore_report['files'] == 53 and restore_report['logical_bytes'] == 684646,
         'all original physical evidence recovered')
    manifest = json.loads((repository / PACKAGE / 'manifest.json').read_bytes())
    members = manifest['members']
    wanted_paths = {row['path'] for row in members}
    actual_paths = {path.relative_to(restored).as_posix() for path in restored.rglob('*') if path.is_file()}
    need(actual_paths == wanted_paths and len(actual_paths) == 53, 'exact restored physical census')
    def verify_members():
        for row in members:
            target = restored / row['path']
            result = bound(target)
            need({k: result[k] for k in ('bytes', 'sha256', 'mode')} ==
                 {k: row[k] for k in ('bytes', 'sha256', 'mode')}, 'every original body and captured mode')
    verify_members()
    original = json.loads((restored / 'portable-source-actual-v1/report.json').read_bytes())
    scope(original)
    authority = restored / 'portable-source-authority-v1'
    terminal = json.loads((authority / 'receipt.json').read_bytes())
    need(terminal['exit_code'] == 0 and terminal['stdout_EOF'] and terminal['stderr_EOF']
         and terminal['source_unchanged'] and not terminal['forced_cleanup'],
         'original actual terminal retained as original')
    for name in ('stdout', 'stderr'):
        need(pin((authority / (name + '.bin')).read_bytes()) == terminal[name],
             'all original observed stream bytes join the retained terminal')
    need(terminal['pid'] == original['actual_process']['pid']
         and terminal['argv'][4:] == original['actual_process']['argv'],
         'original real source process identity')
    for name in ('verify.py', 'basis-pins.json', 'source-provenance.json', 'README.md'):
        need((restored / 'portable-source-v1' / name).read_bytes() ==
             (repository / SOURCE / name).read_bytes(), 'current source equals complete executed historical source')
    fresh = root / 'fresh-independent-inverse'
    output = invoke('source-inverse', argv + [str(repository / SOURCE / 'verify.py'),
                    '--basis-directory', str(restored / 'basis-v4'),
                    '--output', str(fresh)], root, records)
    report = json.loads((fresh / 'report.json').read_bytes())
    scope(report)
    need(json.loads(output)['status'] == EXPECTED
         and report['actual_process']['pid'] == records[-1]['pid'],
         'fresh process stdout/report/PID agree')
    need(Path(report['source_basis']).resolve() == (restored / 'basis-v4').resolve(),
         'new source checker used the entire restored fixed original basis')
    need(report['actual_process']['flags'] == dict(isolated=1, no_site=1, dont_write_bytecode=1, optimize=0),
         'actual isolated original verifier')
    verify_members()
    after = {name: bound(repository / name) for name in before}
    need(before == after, 'all complete Git source bodies and physical identities unchanged')
    dump(root / 'all-Git-inputs-after.json', after)
    return dict(status='PASS_ALL_53_ORIGINALS_AND_FRESH_COMPLETE_SOURCE_INVERSES',
        complete_original_files=53, complete_original_logical_bytes=684646,
        complete_v4_source_files=13, complete_original_source_files=4,
        complete_predecessor_v2_files=10, complete_failed_v3_source_files=12,
        fresh_report=pin((fresh / 'report.json').read_bytes()),
        original_report=pin((restored / 'portable-source-actual-v1/report.json').read_bytes()),
        original_terminal=terminal, fresh_audit=report['audit'], processes=records,
        full_Git_inputs_unchanged=True, all_53_original_bodies_and_modes_unchanged=True,
        **SCOPE)

def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--repository', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    root = args.output.absolute()
    root.mkdir(parents=True, exist_ok=False)
    records = []
    runner = dict(commit=os.environ.get('GITHUB_SHA'), run_id=os.environ.get('GITHUB_RUN_ID'),
        run_attempt=os.environ.get('GITHUB_RUN_ATTEMPT'), python=sys.version,
        platform=platform.platform(), executable=sys.executable, pid=os.getpid())
    dump(root / 'runner.json', runner)
    try:
        need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
             'isolated coordinator with assertions enabled')
        result = work(args.repository.resolve(strict=True), root, records)
    except BaseException as error:
        result = dict(status='FAIL', error=dict(type=type(error).__name__, message=str(error),
                      traceback=traceback.format_exc()), processes=records, **SCOPE)
    result['runner'] = runner
    dump(root / 'report.json', result)
    print(json.dumps(result, sort_keys=True), flush=True)
    return 0 if result['status'] == 'PASS_ALL_53_ORIGINALS_AND_FRESH_COMPLETE_SOURCE_INVERSES' else 1

if __name__ == '__main__':
    raise SystemExit(main())
