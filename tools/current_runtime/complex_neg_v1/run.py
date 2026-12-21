"""Restore and reproduce bounded complex neg, including retained view failures."""
import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import platform
import signal
import stat
import subprocess
import sys
import time
import traceback

HERE = Path(__file__).resolve().parent
OLD_ROOT = '/workspace/HeptaTorch-complex-neg-native-v1'
VECTOR_ROOT = '/workspace/HeptaTorch-complex-neg-vector-native-v2'
BASE_ROOT = '/workspace/scratch/d5c0a953b5f8/HeptaTorch-conj-publication-resume-v1/source-rebuild-v1'
SOURCE = '8d3e40cb5e6920a83bfa67515ee9ffe6fb39d52cc03eb2305a4d69b4d00f02b7'
IMAGE = {'bytes': 14000128, 'sha256': '617691f0970840ea249982bb3289cc8dd2877e2c337380bcdc4d7bbb5762cbaf'}
LIMITS = {'blocks': 2560, 'blocks_per_function': 256, 'functions': 256,
          'image_bytes': 16777216, 'instructions': 8192, 'link_bytes': 33554432,
          'object_bytes': 1048576, 'objects': 64, 'parameters': 16, 'results': 3,
          'source_bytes': 1048576, 'stack_bytes': 8388608,
          'stack_path_bytes': 8384512, 'stack_reserve_bytes': 4096}


def pin(data):
    return {'bytes': len(data), 'sha256': hashlib.sha256(data).hexdigest()}


def enc(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()


def put(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as f:
        f.write(data); f.flush(); os.fsync(f.fileno())


def physical(path):
    s = path.lstat()
    assert stat.S_ISREG(s.st_mode) and not path.is_symlink() and s.st_nlink == 1, str(path)
    return [s.st_dev, s.st_ino, s.st_mode, s.st_nlink, s.st_size, s.st_mtime_ns, s.st_ctime_ns]


def file_record(path):
    before = physical(path)
    data = path.read_bytes()
    assert before == physical(path)
    return {'physical': before, **pin(data), 'mode': stat.S_IMODE(before[2])}


def read_json(path):
    return json.loads(path.read_bytes())


def snapshot(root):
    result = {}
    for path in sorted(root.rglob('*')):
        if path.is_dir():
            assert not path.is_symlink()
            continue
        result[path.relative_to(root).as_posix()] = file_record(path)
    return result


def stage(out, stages, name, command, expected_exit=0, timeout=300):
    folder = out / 'processes' / name
    folder.mkdir(parents=True, exist_ok=False)
    command = [str(x) for x in command]
    request = {'command': command, 'cwd': str(out), 'timeout_seconds': timeout, 'expected_exit': expected_exit}
    put(folder / 'request.json', enc(request))
    start = time.monotonic()
    child = subprocess.Popen(command, cwd=out, stdout=subprocess.PIPE, stderr=subprocess.PIPE, start_new_session=True)
    timed_out = False
    try:
        stdout, stderr = child.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        timed_out = True
        os.killpg(child.pid, signal.SIGKILL)
        stdout, stderr = child.communicate()
    assert child.poll() is not None
    put(folder / 'stdout.bin', stdout); put(folder / 'stderr.bin', stderr)
    terminal = {'exit_code': child.returncode, 'timed_out': timed_out, 'stdout_eof': True,
                'stderr_eof': True, 'process_stopped': True, 'child_pid': child.pid,
                'elapsed_seconds': time.monotonic() - start, 'stdout': pin(stdout), 'stderr': pin(stderr)}
    put(folder / 'terminal.json', enc(terminal))
    stages.append({'name': name, 'request': request, 'terminal': terminal})
    assert not timed_out and child.returncode == expected_exit, (name, terminal, expected_exit)
    if expected_exit == 0:
        assert not stderr, (name, 'successful stage emitted stderr')
    print(json.dumps({'phase': name, 'exit_code': child.returncode, 'expected_exit': expected_exit,
                      'seconds': terminal['elapsed_seconds']}), flush=True)


def validate_public_manifest():
    manifest_path = HERE / 'manifest.json'
    manifest_record = file_record(manifest_path)
    manifest = read_json(manifest_path)
    assert manifest['schema'] == 'heptatorch.complex-neg.publication.v1'
    rows = manifest['files']; names = [row['path'] for row in rows]
    assert len(names) == len(set(names)) and 'manifest.json' not in names
    present = {p.relative_to(HERE).as_posix() for p in HERE.rglob('*') if p.is_file()}
    assert present == set(names) | {'manifest.json'}
    records = {'manifest.json': manifest_record}
    for row in rows:
        relative = PurePosixPath(row['path'])
        assert not relative.is_absolute() and relative.as_posix() == row['path']
        assert all(part not in ('', '.', '..') for part in relative.parts)
        actual = file_record(HERE / relative)
        assert {k: actual[k] for k in ('bytes', 'sha256')} == {k: row[k] for k in ('bytes', 'sha256')}
        assert row['git_mode'] == ('100755' if actual['mode'] & 0o111 else '100644')
        records[row['path']] = actual
    assert manifest['final_source_sha256'] == SOURCE and manifest['final_image'] == IMAGE
    assert manifest['original_limits'] == LIMITS
    assert manifest['results']['original44'] == {'passed': 44, 'cases': 44}
    assert manifest['results']['expanded64'] == {'passed': 46, 'cases': 64, 'view_admission_failures': 18}
    return manifest, records


def whole_derivation(before, after, data, single_capture=False):
    assert pin(before) == data['before'] and pin(after) == data['after']
    changes = [{'before': data['before_text'], 'after': data['after_text']}] if single_capture else data['changes']
    forward = before.decode()
    for change in changes:
        count = change.get('occurrences', 1)
        assert forward.count(change['before']) == count
        forward = forward.replace(change['before'], change['after'])
    assert forward.encode() == after
    inverse = after.decode()
    for change in reversed(changes):
        count = change.get('occurrences', 1)
        assert inverse.count(change['after']) == count
        inverse = inverse.replace(change['after'], change['before'])
    assert inverse.encode() == before
    return {'before': pin(before), 'after': pin(after), 'changes': len(changes), 'whole_forward_and_inverse': True}


def compare_sources(actual, recorded):
    manifest = read_json(actual / 'manifest.json')
    assert len(manifest['units']) == 31
    names = ['manifest.json', 'runtime.hepta'] + [row['path'] for row in manifest['units']]
    assert len(names) == len(set(names)) == 33
    rows = []
    for name in names:
        a = file_record(actual / name); b = file_record(recorded / name)
        assert {k: a[k] for k in ('bytes', 'sha256', 'mode')} == {k: b[k] for k in ('bytes', 'sha256', 'mode')}, name
        assert (actual / name).read_bytes() == (recorded / name).read_bytes()
        rows.append({'path': name, **{k: a[k] for k in ('bytes', 'sha256', 'mode')}})
    assert {p.relative_to(actual).as_posix() for p in actual.rglob('*') if p.is_file()} == set(names)
    return rows


def check_control(folder, exit_code):
    request = read_json(folder / 'request.json')
    terminal = read_json(folder / 'terminal.json')
    assert terminal['exit_code'] == exit_code and not terminal['timed_out']
    if 'stdout_EOF' in terminal:
        assert set(terminal) == {'elapsed_seconds', 'exit_code', 'stderr', 'stderr_EOF',
                                 'stdout', 'stdout_EOF', 'timed_out'}
        assert terminal['stdout_EOF'] and terminal['stderr_EOF']
    else:
        assert terminal['stdout_eof'] and terminal['stderr_eof'] and terminal['process_stopped']
    for stream in ('stdout', 'stderr'):
        assert pin((folder / (stream + '.bin')).read_bytes()) == terminal[stream]
    return {'request': request, 'terminal': terminal}


def sdk_value(path):
    value = read_json(path)
    assert not value.get('isError')
    return value.get('structuredContent') or json.loads(''.join(x.get('text', '') for x in value['content'] if x['type'] == 'text'))


def verify_remote_terminal(start, status, streams):
    assert start['job']['id'] == status['job_id'] == streams['job_id']
    assert start['launch']['ok'] and not start['reused']
    assert status['state'] == 'succeeded' and status['exit_code'] == 0
    assert not status['automatic_retry'] and not status['cancelled'] and not status['timed_out']
    assert status['output_complete'] and status['output_durable'] and status['terminal_publication_confirmed']
    actual = {}
    for stream in ('stdout', 'stderr'):
        row = streams[stream]; data = bytes.fromhex(row['bytes_hex'])
        assert row['eof'] and row['offset'] == 0 and row['size'] == row['next_offset'] == len(data)
        assert status['log_bytes'][stream]['seen'] == status['log_bytes'][stream]['stored'] == len(data)
        assert status['log_synced'][stream] and not status['log_truncated'][stream] and not status['log_errors'][stream]
        actual[stream] = pin(data)
    assert actual['stderr']['bytes'] == 0
    return actual


def verify_reference_jobs(root):
    ledger = read_json(root / 'complete-controller-ledger.json')
    assert ledger['status'] == 'PASS' and ledger['all_stdout_and_stderr_complete'] and ledger['no_unknown_jobs']
    assert ledger['no_repeated_oracle_capture']
    assert pin((root / 'complete-originals.tar.xz').read_bytes()) == ledger['archive']
    jobs = []
    assert [j['kind'] for j in ledger['jobs']] == ['bootstrap', 'actual', 'archive']
    for expected in ledger['jobs']:
        kind = expected['kind']
        start = sdk_value(root / 'transport' / (kind + '-start.json'))
        status = sdk_value(root / 'transport' / (kind + '-status.json'))
        streams = sdk_value(root / 'transport' / (kind + '-streams.json'))
        assert start['job']['id'] == expected['job_id']
        assert start['job']['idempotency_key'] == expected['idempotency_key']
        observed = verify_remote_terminal(start, status, streams)
        assert observed == expected['streams']
        if kind == 'actual':
            stdout = json.loads(bytes.fromhex(streams['stdout']['bytes_hex']))
            assert {k: stdout['report'][k] for k in ('bytes', 'sha256')} == pin((root / 'restored-originals/actual-v1/report.json').read_bytes())
        jobs.append({'kind': kind, 'job_id': expected['job_id'], 'exit_code': 0,
                     'complete_durable_streams': True, 'streams': observed})
    return jobs


def stable_report(data):
    return {k: v for k, v in data.items() if k != 'elapsed_seconds'}


def compare_saved_reader(new, old, expected_passed, expected_exit):
    report = read_json(new / 'report.json'); recorded = read_json(old / 'report.json')
    assert stable_report(report) == stable_report(recorded)
    for name in ('comparisons.json', 'wire.json'):
        assert (new / name).read_bytes() == (old / name).read_bytes(), name
    assert report['positive_passed'] == expected_passed
    assert report['status'] == ('PASS' if expected_exit == 0 else 'FAIL_DIFFERENTIAL')
    assert report['complete_streams_consumed'] and report['all_reader_inputs_unchanged']
    return stable_report(report)


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--cold-build', action='store_true', help='Compile all 31 units again with the unchanged tools and limits')
    parser.add_argument('--run-native', action='store_true', help='Capture the unchanged 44 and 64 populations again, including the 18 view rejections')
    args = parser.parse_args()
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
    out = args.output.resolve()
    assert not out.is_relative_to(HERE) and out != HERE
    out.mkdir(parents=True, exist_ok=False)
    stages = []; started = time.monotonic()
    python = [sys.executable, '-I', '-S', '-B']
    try:
        manifest, public_before = validate_public_manifest()
        put(out / 'public-inputs-before.json', enc(public_before))
        restore_code = ('import importlib.util,json,sys;from pathlib import Path;'
                        's=importlib.util.spec_from_file_location("frozen_recovery",sys.argv[1]);'
                        'm=importlib.util.module_from_spec(s);s.loader.exec_module(m);'
                        'print(json.dumps(m.recover(Path(sys.argv[2]),Path(sys.argv[3]))),flush=True)')
        for name in ('archive', 'vector-archive'):
            stage(out, stages, 'restore-' + name,
                  python + ['-c', restore_code, HERE / 'recover.py', HERE / name, out / ('restored-' + name)], timeout=300)
        old_recovery = out / 'restored-archive'; new_recovery = out / 'restored-vector-archive'
        session = old_recovery / 'originals/session'; vector = new_recovery / 'originals/session'
        review = new_recovery / 'originals/independent-review'
        old_restore = read_json(old_recovery / 'report.json'); new_restore = read_json(new_recovery / 'report.json')
        assert old_restore['logical_files'] == 1993 and old_restore['logical_bytes'] == 210858087
        assert new_restore['logical_files'] == 1479 and new_restore['logical_bytes'] == 142701726
        assert old_restore['status'] == new_restore['status'] == 'PASS_COMPLETE_ORIGINALS_RESTORED'
        acceptance = read_json(review / 'root-acceptance.json')
        assert acceptance['status'] == 'PASS_SCOPED_NEG_WITH_EXPLICIT_VIEW_BLOCKER'
        assert acceptance['frozen_files'] == 1224 and acceptance['frozen_bytes'] == 133099733
        assert acceptance['whole_runtime_inverse'] and acceptance['whole_unit_inverse']
        archived_rows = {r['path'][8:]: r for r in read_json(new_recovery / 'manifest.json')['files'] if r['path'].startswith('session/')}
        assert set(archived_rows) == {r['path'] for r in acceptance['files']}
        for row in acceptance['files']:
            archived = archived_rows[row['path']]
            assert {k: row[k] for k in ('bytes', 'sha256')} == {k: archived[k] for k in ('bytes', 'sha256')}
            assert row['physical'] == archived['original_physical']
        restored_before = {'base': snapshot(old_recovery / 'originals'), 'extension': snapshot(new_recovery / 'originals')}
        put(out / 'restored-inputs-before.json', enc(restored_before))
        stage(out, stages, 'failed-entry-custody', python + [HERE / 'source/verify_entry_failure.py',
              '--capsule', HERE / 'development/entry-v1', '--base-objects', old_recovery / 'objects',
              '--extension-objects', new_recovery / 'objects', '--output', out / 'failed-entry-custody'])
        derivations = {}
        derivations['numpy_to_torch_reader'] = whole_derivation(
            (HERE / 'source/verify.py').read_bytes(), (HERE / 'source/verify_torch.py').read_bytes(),
            read_json(review / 'torch-reader-v2-source/derivation.json'))
        derivations['torch_reader_v2_to_v3'] = whole_derivation(
            (HERE / 'source/verify_torch.py').read_bytes(), (HERE / 'source/verify_torch_v3.py').read_bytes(),
            read_json(review / 'torch-reader-v3-source/derivation.json'))
        derivations['capture_reference_label_only'] = whole_derivation(
            (HERE / 'source/capture.py').read_bytes(), (HERE / 'source/capture_torch_reference.py').read_bytes(),
            read_json(review / 'torch-reader-v3-source/capture-derivation.json'), single_capture=True)
        derivations['build_identity_v1_to_v2'] = whole_derivation(
            (session / 'source/verify_build_products.py').read_bytes(), (vector / 'source/verify_build_products.py').read_bytes(),
            read_json(vector / 'source/build-reader-derivation.json'))
        derivations['vector_build_path_remap'] = whole_derivation(
            (vector / 'source/verify_build_products.py').read_bytes(), (HERE / 'source/verify_vector_build_restored.py').read_bytes(),
            read_json(HERE / 'source/vector-product-reader-remap.json'))
        derivations['baseline_build_identity'] = whole_derivation(
            (HERE / 'source/verify_build_products_restored.py').read_bytes(), (HERE / 'source/verify_baseline_build_restored.py').read_bytes(),
            read_json(HERE / 'source/baseline-product-reader-derivation.json'))
        for name in ('wire_reader.py', 'verify_torch_v3.py', 'capture_torch_reference.py'):
            assert (HERE / 'source' / name).read_bytes() == (vector / 'source' / name).read_bytes()
        put(out / 'reader-whole-inverses.json', enc(derivations))
        stage(out, stages, 'recover-cd465-basis', python + [HERE / 'source/recover_basis.py', '--session', session, '--output', out / 'basis'], timeout=120)
        stage(out, stages, 'materialize-neg-v1', python + [HERE / 'source/materialize.py', '--basis', out / 'basis/candidate',
              '--toolchain', out / 'basis/toolchain', '--helpers', HERE / 'hia', '--output', out / 'source-v1'], timeout=120)
        stage(out, stages, 'materialize-neg-v2', python + [vector / 'source/materialize.py', '--basis', out / 'source-v1/candidate',
              '--toolchain', out / 'source-v1/toolchain', '--helpers', vector / 'hia',
              '--derivation', vector / 'source/forward-derivation.json', '--output', out / 'source-v2'], timeout=120)
        sources = {
            'v1': compare_sources(out / 'source-v1/candidate/tools/current_runtime/source', session / 'materialized-v1/candidate/tools/current_runtime/source'),
            'v2': compare_sources(out / 'source-v2/candidate/tools/current_runtime/source', vector / 'materialized-v1/candidate/tools/current_runtime/source'),
        }
        source_report = read_json(out / 'source-v2/source-report.json')
        assert source_report['status'] == 'PASS_COMPLETE_SOURCE_INVERSE'
        assert source_report['limits'] == LIMITS and source_report['runtime']['sha256'] == SOURCE
        assert source_report['unchanged_old_functions'] == 3777 and source_report['unchanged_complete_units'] == 30
        assert source_report['external_calls_after'] == 31808 < source_report['external_calls_limit'] == 32768
        assert source_report['whole_runtime_inverse'] and source_report['whole_unit_inverse'] and source_report['whole_manifest_inverse']
        assert not source_report['source33_qualified'] and not source_report['original35_qualified']
        put(out / 'complete-source-products.json', enc(sources))
        stage(out, stages, 'rebuild-eleven-bindings', python + [HERE / 'source/materialize_bindings.py',
              '--baseline', session / 'transport-baseline-v1/bindings/python/heptatorch',
              '--candidate', HERE / 'bindings/python/heptatorch', '--delta', HERE / 'source', '--output', out / 'bindings'], timeout=120)
        bindings = out / 'bindings/bindings/python/heptatorch'
        assert len(list(bindings.glob('*.py'))) == 11
        for p in sorted(bindings.glob('*.py')):
            assert p.read_bytes() == (HERE / 'bindings/python/heptatorch' / p.name).read_bytes()
        build_gates = [
            ('baseline', HERE / 'source/verify_baseline_build_restored.py', session / 'baseline-cold-v1/native', BASE_ROOT, out / 'basis'),
            ('v1', HERE / 'source/verify_build_products_restored.py', session / 'candidate-cold-v1/native', OLD_ROOT, session),
            ('v2', HERE / 'source/verify_vector_build_restored.py', vector / 'cold-v1/native', VECTOR_ROOT, vector),
        ]
        build_reports = {}
        for label, reader, native, original, restored in build_gates:
            stage(out, stages, 'products-' + label, python + [reader, '--native', native,
                  '--input-remap', original, restored, '--output', out / ('products-' + label)], timeout=300)
            build_reports[label] = read_json(out / ('products-' + label) / 'report.json')
            assert build_reports[label]['product_count'] == 66 and build_reports[label]['process_count'] == 32
            assert build_reports[label]['entire_link_request_reconstructed']
            assert read_json(native / 'build.json')['limits'] == LIMITS
        references = {'torch44': verify_reference_jobs(review / 'torch44'),
                      'torch64': verify_reference_jobs(review / 'torch64')}
        cpu = review / 'torch-cpu-environment'
        cpu_streams = sdk_value(cpu / 'actual-streams.json')
        cpu_terminal = verify_remote_terminal(sdk_value(cpu / 'actual-start.json'), sdk_value(cpu / 'actual-status.json'), cpu_streams)
        cpu_stdout = json.loads(bytes.fromhex(cpu_streams['stdout']['bytes_hex']))
        assert {k: cpu_stdout['report'][k] for k in ('bytes', 'sha256')} == pin((cpu / 'report.json').read_bytes())
        references['cpu_environment'] = {'terminal': cpu_terminal, 'report': pin((cpu / 'report.json').read_bytes()),
                                         'captured_after_original44': True, 'historical44_cpu_identity_inferred': False}
        put(out / 'reference-process-custody.json', enc(references))
        torch44 = review / 'torch44/restored-originals/actual-v1/report.json'
        torch64 = review / 'torch64/restored-originals/actual-v1/report.json'
        historical_controls = {
            'numpy-baseline': check_control(session / 'baseline-reader-control-v1', 0),
            'numpy-candidate': check_control(session / 'candidate-reader-control-v1', 1),
            'torch28': check_control(review / 'torch28-failure-control', 1),
            'new44': check_control(vector / 'compare44-control-v1', 0),
            'new64': check_control(vector / 'compare64-control-v1', 1),
        }
        put(out / 'original-comparison-terminals.json', enc(historical_controls))
        replay_results = {}
        for label, capture, saved, passed in (
            ('numpy-baseline', session / 'baseline-capture-v1', session / 'baseline-comparison-v1', 0),
            ('numpy-candidate', session / 'candidate-capture-v1', session / 'candidate-comparison-v1', 40),
        ):
            destination = out / ('replay-' + label)
            stage(out, stages, 'replay-' + label, python + [HERE / 'source/verify.py', '--frozen', session / 'frozen-v1',
                  '--capture', capture, '--output', destination], expected_exit=1)
            replay_results[label] = compare_saved_reader(destination, saved, passed, 1)
        torch_replays = [
            ('torch28', HERE / 'source/verify_torch.py', session / 'frozen-v1', session / 'candidate-capture-v1', torch44,
             HERE / 'source/torch-policy.json', review / 'torch28-failure', 28, 1),
            ('torch44', HERE / 'source/verify_torch_v3.py', session / 'frozen-v1', vector / 'capture44-v1', torch44,
             vector / 'source/torch-policy44-v3.json', vector / 'compare44-v1', 44, 0),
            ('torch64', HERE / 'source/verify_torch_v3.py', vector / 'frozen-vector64-v1', vector / 'capture64-v1', torch64,
             vector / 'source/torch-policy64-v3.json', vector / 'compare64-v1', 46, 1),
        ]
        for label, reader, frozen, capture, oracle, policy, saved, passed, exit_code in torch_replays:
            destination = out / ('replay-' + label)
            stage(out, stages, 'replay-' + label, python + [reader, '--frozen', frozen, '--capture', capture,
                  '--torch-report', oracle, '--policy', policy, '--output', destination], expected_exit=exit_code)
            replay_results[label] = compare_saved_reader(destination, saved, passed, exit_code)
        stage(out, stages, 'locate-view-failures', python + [vector / 'source/report_view_blockers.py',
              '--capture', vector / 'capture64-v1', '--frozen', vector / 'frozen-vector64-v1',
              '--comparison', out / 'replay-torch64', '--output', out / 'view-failures'])
        blockers = read_json(out / 'view-failures/report.json')
        saved_blockers = read_json(vector / 'view-blocker-v1/report.json')
        assert {k: v for k, v in blockers.items() if k != 'inputs'} == {k: v for k, v in saved_blockers.items() if k != 'inputs'}
        assert blockers['blocked_cases'] == 18 and blockers['blocked_opcodes'] == {'111': 12, '159': 6}
        assert all(not row['negative_command_submitted'] for row in blockers['details'])
        image = vector / 'cold-v1/native/heptatorch'
        if args.cold_build or args.run_native:
            assert sys.platform == 'linux' and platform.machine() in ('x86_64', 'amd64')
        if args.cold_build:
            candidate = out / 'source-v2/candidate'; source = candidate / 'tools/current_runtime/source'
            native = out / 'fresh-cold/native'
            stage(out, stages, 'fresh-cold', python + [candidate / 'tools/current_runtime/build.py', '--manifest', source / 'manifest.json',
                  '--source-root', source, '--compiler', out / 'source-v2/toolchain/stack-module-compiler',
                  '--linker', out / 'source-v2/toolchain/stack-linker-session', '--output', native], timeout=1200)
            stage(out, stages, 'fresh-cold-products', python + [HERE / 'source/verify_vector_build_restored.py',
                  '--native', native, '--output', out / 'fresh-cold-products'], timeout=300)
            fresh = read_json(out / 'fresh-cold-products/report.json')
            assert read_json(native / 'build.json')['limits'] == LIMITS
            assert fresh['product_count'] == 66 and fresh['process_count'] == 32
            expected = build_reports['v2']['products']
            for name in expected:
                if name != 'build.json':
                    assert fresh['products'][name] == expected[name]
                    assert (native / name).read_bytes() == (vector / 'cold-v1/native' / name).read_bytes()
            assert (native / 'link.request.bin').read_bytes() == (vector / 'cold-v1/native/link.request.bin').read_bytes()
            image = native / 'heptatorch'
        fresh_results = {}
        if args.run_native:
            assert pin(image.read_bytes()) == IMAGE
            for count, frozen, oracle, saved, passed, exit_code in (
                (44, session / 'frozen-v1', torch44, vector / 'compare44-v1', 44, 0),
                (64, vector / 'frozen-vector64-v1', torch64, vector / 'compare64-v1', 46, 1),
            ):
                label = str(count); capture = out / ('fresh-capture-' + label); comparison = out / ('fresh-compare-' + label)
                stage(out, stages, 'fresh-capture-' + label, python + [HERE / 'source/capture_torch_reference.py',
                      '--bindings', bindings, '--image', image, '--image-sha256', IMAGE['sha256'],
                      '--frozen', frozen, '--output', capture], timeout=300)
                stage(out, stages, 'fresh-compare-' + label, python + [HERE / 'source/verify_torch_v3.py',
                      '--frozen', frozen, '--capture', capture, '--torch-report', oracle,
                      '--policy', vector / ('source/torch-policy' + label + '-v3.json'), '--output', comparison], expected_exit=exit_code)
                actual = read_json(comparison / 'report.json'); expected = read_json(saved / 'report.json')
                assert stable_report(actual) == stable_report(expected) and actual['positive_passed'] == passed
                assert (comparison / 'comparisons.json').read_bytes() == (saved / 'comparisons.json').read_bytes()
                fresh_results[label] = stable_report(actual)
            stage(out, stages, 'fresh-view-failures', python + [vector / 'source/report_view_blockers.py',
                  '--capture', out / 'fresh-capture-64', '--frozen', vector / 'frozen-vector64-v1',
                  '--comparison', out / 'fresh-compare-64', '--output', out / 'fresh-view-failures'])
            fresh_blockers = read_json(out / 'fresh-view-failures/report.json')
            assert {k: v for k, v in fresh_blockers.items() if k != 'inputs'} == {k: v for k, v in saved_blockers.items() if k != 'inputs'}
        public_after = {name: file_record(HERE / name) for name in public_before}
        restored_after = {'base': snapshot(old_recovery / 'originals'), 'extension': snapshot(new_recovery / 'originals')}
        assert public_before == public_after and restored_before == restored_after
        put(out / 'public-inputs-after.json', enc(public_after))
        put(out / 'restored-inputs-after.json', enc(restored_after))
        report = {
            'schema': 'heptatorch.complex-neg.public-reproduction.v1',
            'status': 'PASS_BOUNDED_NEG_AND_EXACT_REPRODUCTION_OF_OPEN_VIEW_FAILURES',
            'bounded_neg_original44': 'PASS', 'expanded64': '46_PASS_18_VIEW_ADMISSION_FAILURES',
            'expanded64_all_passed': False, 'complex_view_admission': 'OPEN',
            'capsules_restored': 2, 'originals': old_restore['logical_files'] + new_restore['logical_files'],
            'original_bytes': old_restore['logical_bytes'] + new_restore['logical_bytes'],
            'historical_physical_identity_transferred': False,
            'whole_source_chain': ['cd465', '855975', '8d3e40'], 'final_source_sha256': SOURCE, 'final_image': IMAGE,
            'all_three_builds_complete_products_verified': {'builds': 3, 'products_each': 66, 'tool_processes_each': 32},
            'original_limits': LIMITS, 'reader_derivations': derivations,
            'historical_and_current_readers': replay_results, 'view_failures': blockers['details'],
            'fresh_native_results': fresh_results, 'new_compiler_execution': args.cold_build,
            'new_native_execution': args.run_native, 'new_Torch_capture': False,
            'all_public_and_restored_inputs_unchanged': True, 'phases': stages,
            'failed_public_entry_v1_complete_custody_verified': True,
            'complete_installed_reference_distribution_qualified': False,
            'source33_qualified': False, 'original35_qualified': False, 'default_promoted': False,
            'full_rewrite_complete': False, 'elapsed_seconds': time.monotonic() - started,
        }
        put(out / 'report.json', enc(report))
        print(json.dumps({'status': report['status'], 'originals': report['originals'],
                          'original44': '44/44', 'expanded64': '46/64; 18 preserved view failures',
                          'phases': len(stages), 'report': pin(enc(report))}), flush=True)
    except BaseException as error:
        put(out / 'failure.json', enc({'status': 'FAIL_PUBLIC_REPRODUCTION', 'exception': type(error).__name__,
                                     'message': str(error), 'traceback': traceback.format_exc(), 'completed_phases': stages,
                                     'elapsed_seconds': time.monotonic() - started}))
        raise


if __name__ == '__main__':
    main()
