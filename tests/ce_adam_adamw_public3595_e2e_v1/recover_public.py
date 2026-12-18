#!/usr/bin/env python3
"""Restore all saved files and run the original public12 comparer with read paths relocated."""
import sys
AUDIT = dict(process_attempts=0, Torch_import_attempts=0)
def audit(event, args):
    if event == 'import' and args and str(args[0]).split('.')[0] == 'torch':
        AUDIT['Torch_import_attempts'] += 1
        raise RuntimeError('saved public replay cannot import Torch')
    if event in ('subprocess.Popen', 'os.system', 'os.fork', 'os.forkpty', 'os.posix_spawn', 'os.posix_spawnp') or event.startswith(('os.exec', 'os.spawn')):
        AUDIT['process_attempts'] += 1
        raise RuntimeError('saved public replay cannot launch a process')
sys.addaudithook(audit)
import argparse
import base64
import contextlib
import hashlib
import importlib.util
import io
import json
import lzma
from pathlib import Path
import stat

COMPARER = dict(bytes=38302, sha256='0460983d163d92b5a23bd13d5f5ab75beb5e8d6eeaf4181cdbd7602d66a39f50')
COMPARISON = dict(bytes=44161, sha256='ba6035f27d06954f6f734b57704bad95342a1688b5118d03809c7ca546ab8bf7')
SOURCE_MANIFEST = dict(bytes=5550, sha256='5888f13eb0bab8917c6e124b078a7f9cf7091ce0293751ed4425a7fa3a74e7b4')
NATIVE = dict(bytes=13115392, sha256='877b59840454996307adf1cce9fcbdb04907398e8de589ecf6d633ab0f56c6c7')
SOURCE = dict(bytes=11610531, sha256='44ccd9f062f180a3e9a540f9e83b04396ddf0b554a5e88e555f1431676002b15')
FENCE = dict(bytes=820, sha256='94e18250f3991c4ebd5737f38a1042f923f3af960854fa4aaa9d8c91663a7469')


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def js(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()


def ordinary(path):
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and not path.is_symlink(), 'ordinary complete saved file')
    raw = path.read_bytes()
    after = path.lstat()
    need(len(raw) == before.st_size and all(getattr(before, key) == getattr(after, key) for key in
         ('st_dev', 'st_ino', 'st_mode', 'st_nlink', 'st_size', 'st_mtime_ns', 'st_ctime_ns')), 'stable complete saved file')
    return raw


def save(path, raw, mode=0o644):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as stream:
        stream.write(raw)
    path.chmod(mode)
    need(ordinary(path) == raw, 'whole restored file readback')


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--bundle', type=Path, required=True)
    parser.add_argument('--manifest-sha256', required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'isolated checked saved-data replay')
    need(not args.output.exists(), 'fresh replay destination')
    manifest_raw = ordinary(args.bundle / 'transport-manifest.json')
    need(pin(manifest_raw)['sha256'] == args.manifest_sha256, 'whole pinned original transport manifest')
    manifest = json.loads(manifest_raw)
    need(manifest['schema'] == 'heptatorch.ce-adam-adamw-public3595.complete-original-transport.v1' and
         manifest['comparison'] == COMPARISON and manifest['source'] == SOURCE and manifest['native'] == NATIVE and
         manifest['comparison_inputs'] == 169 and manifest['whole_inputs_unchanged'] and
         manifest['original_native_launch_historical_outcome'] == 'unknown' and
         manifest['current_process_quiescence_verified'] is False and manifest['future_original_launch_fenced'] and
         manifest['legacy_fourteen_field_Owner_qualification'] == 'OPEN', 'exact original complete public evidence scope')
    pieces = []
    names = set()
    for item in manifest['parts']:
        name = Path(item['path'])
        need(not name.is_absolute() and len(name.parts) == 1 and '..' not in name.parts and str(name) not in names,
             'one ordinary complete transport part')
        names.add(str(name))
        raw = ordinary(args.bundle / 'transfer' / name)
        need(pin(raw) == {key: item[key] for key in ('bytes', 'sha256')}, 'every complete transport part')
        pieces.append(raw)
    encoded = b''.join(pieces)
    need(pin(encoded) == manifest['base64'], 'complete joined transport encoding')
    packed = base64.b64decode(encoded, validate=True)
    need(pin(packed) == manifest['xz'], 'complete original single XZ archive')
    decoder = lzma.LZMADecompressor(format=lzma.FORMAT_XZ, memlimit=1 << 29)
    payload = decoder.decompress(packed)
    need(decoder.eof and not decoder.unused_data and pin(payload) == manifest['payload'], 'complete archive EOF, CRC and payload bytes')
    content = json.loads(payload)
    index = content['index']
    index_raw = js(index)
    need(pin(index_raw) == manifest['file_index'] and index['file_count'] == manifest['file_count'] == len(index['files']) and
         index['distinct_blobs'] == manifest['distinct_blobs'] == len(content['blobs']) and
         index['logical_bytes'] == manifest['logical_bytes'] and index['every_actual_comparison_input_fully_preserved'] and
         len(index['comparison_inputs']) == 169, 'every complete original file and comparison dependency')
    blobs = {key: base64.b64decode(value, validate=True) for key, value in content['blobs'].items()}
    need(set(blobs) == {row['sha256'] for row in index['files'].values()} and
         all(hashlib.sha256(raw).hexdigest() == key for key, raw in blobs.items()), 'all exact deduplicated original contents')
    args.output.mkdir(parents=True, exist_ok=False)
    restored = {}
    for number, (original, wanted) in enumerate(sorted(index['files'].items())):
        path = Path(original)
        need(path.is_absolute() and '..' not in path.parts, 'complete declared original absolute input path')
        raw = blobs[wanted['sha256']]
        need(pin(raw) == {key: wanted[key] for key in ('bytes', 'sha256')} and
             hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest() == wanted['git_blob_sha1'],
             'every original whole-file and Git blob identity')
        destination = args.output / 'files' / str(number).zfill(4) / path.name
        save(destination, raw, wanted['mode'])
        restored[original] = destination
    need(sum(v['bytes'] for v in index['files'].values()) == manifest['logical_bytes'], 'all original logical bytes restored')
    for original, wanted in index['comparison_inputs'].items():
        need(original in restored and pin(ordinary(restored[original])) == wanted, 'every one of 169 original comparer inputs')
    save(args.output / 'file-index.json', index_raw)
    save(args.output / 'restored-paths.json', js({key: str(value) for key, value in restored.items()}))

    def original_bytes(path):
        key = str(path)
        need(key in restored, 'saved original path must be fully archived')
        return ordinary(restored[key])

    current = Path(index['roots']['current'])
    reference = Path(index['roots']['reference'])
    jobs = Path('/home/qian-qi/.local/state/hepta-runtime-mac-worker/jobs')
    for label, row in index['durable_jobs'].items():
        directory = jobs / row['job_id']
        raw = original_bytes(directory / 'exit.json')
        terminal = json.loads(raw)
        need(pin(raw) == row['terminal'] and terminal['job_id'] == row['job_id'] and terminal['exit_code'] == 0 and
             terminal['output_complete'] and terminal['output_durable'] and not terminal['timed_out'] and
             not terminal['cancelled'] and not any(terminal['log_errors'].values()) and
             not any(terminal['log_truncated'].values()) and all(terminal['log_synced'].values()), 'all complete original durable job gates')
        for stream in ('stdout', 'stderr'):
            raw = original_bytes(directory / (stream + '.log'))
            need(len(raw) == terminal['log_bytes'][stream]['seen'] == terminal['log_bytes'][stream]['stored'],
                 'all original durable streams recovered to full EOF')
    fence_raw = original_bytes(jobs / '1a28a33a831-774e-5f6b/launch.json')
    fence = json.loads(fence_raw)
    need(pin(fence_raw) == FENCE and fence['historical_execution_outcome'] == 'unknown' and
         fence['original_request_must_not_be_replayed'] and
         fence['request_digest'] == '4e9fd3f77accaf01b06c614152f7c1e333705e4de82b7fc732eec01b76cd6c56',
         'whole immutable official future fence and retained original UNKNOWN')
    controller = json.loads(original_bytes(current / 'preservation-input-v1/controller-receipts.json'))
    need(controller['fixed_reference_reexecuted'] is False and controller['fixed_reference_durable_job_id'] is None and
         controller['original_native_unknown']['current_process_quiescence_verified'] is False,
         'the old reference job identifier and original launch quiescence are not fabricated')

    original_comparer = current / 'source/compare.py'
    comparer_raw = original_bytes(original_comparer)
    need(pin(comparer_raw) == COMPARER, 'whole unchanged original actual comparer')
    module_spec = importlib.util.spec_from_file_location('original_saved_public12_comparer', restored[str(original_comparer)])
    comparer = importlib.util.module_from_spec(module_spec)
    module_spec.loader.exec_module(comparer)

    class RelocatedPath(type(Path())):
        """Change read locations only; retain original strings, bytes and file metadata checks."""
        def saved(self):
            key = str(self)
            need(key in restored, 'comparer attempted an input absent from the complete archive: ' + key)
            return restored[key]

        def lstat(self):
            return self.saved().lstat()

        def is_symlink(self):
            return self.saved().is_symlink()

        def read_bytes(self):
            return self.saved().read_bytes()

    comparer.Path = RelocatedPath
    output = args.output / 'original-comparer-replay'
    old_argv = sys.argv
    sys.argv = [str(original_comparer), '--source', str(current / 'source'),
                '--native', str(current / 'native-observed-v2'), '--reference', str(reference),
                '--output', str(output), '--manifest-sha256', SOURCE_MANIFEST['sha256']]
    captured = io.StringIO()
    try:
        with contextlib.redirect_stdout(captured):
            result = comparer.main()
    finally:
        sys.argv = old_argv
    need(result == 0, 'entire unchanged original comparer main succeeded')
    replay_raw = ordinary(output / 'report.json')
    original_report = original_bytes(current / 'comparison-observed-v1/comparison/report.json')
    need(pin(original_report) == COMPARISON and replay_raw == original_report, 'entire original actual comparison report reproduced byte for byte')
    stdout = captured.getvalue().encode()
    need(stdout == original_bytes(current / 'comparison-observed-v1/process/runner.stdout'), 'entire original comparer stdout reproduced byte for byte')
    save(args.output / 'replayed-comparison.stdout', stdout)
    for original, wanted in index['files'].items():
        need(pin(ordinary(restored[original])) == {key: wanted[key] for key in ('bytes', 'sha256')}, 'every complete restored original unchanged after replay')
    need(AUDIT == comparer.AUDIT == dict(process_attempts=0, Torch_import_attempts=0), 'neither numerical backend executed or imported during replay')
    observed = json.loads(original_report)
    report = dict(schema='heptatorch.ce-adam-adamw-public3595.complete-original-comparer-replay.v1',
        status='PASS_COMPLETE_ORIGINAL_PUBLIC12_COMPARER_REPLAY', files_recovered=len(restored),
        distinct_blobs=len(blobs), logical_bytes=manifest['logical_bytes'], comparison_inputs_recovered=169,
        complete_transport_manifest=pin(manifest_raw), complete_file_index=pin(index_raw), complete_archive=manifest['xz'],
        original_comparer=COMPARER, original_comparison=COMPARISON, original_complete_report_byte_identical=True,
        original_complete_stdout_byte_identical=True, original_comparer_source_unchanged=True, read_path_remapping_only=True,
        every_whole_file_and_Git_blob_identity_equal=True, all_restored_inputs_unchanged=True,
        cases=12, cycles=96, counters=observed['counters'], difference_count=observed['difference_count'],
        source=SOURCE, native=NATIVE, audit=AUDIT, native_executed=False, Torch_executed=False,
        executable_files_preserved_only_as_ordinary_data=True, independent_public_qualification=True,
        current_remote_image_revalidated=False, original_launch_historical_execution_outcome='unknown',
        current_process_quiescence_verified=False, original_future_launch_fence_retained=True,
        fixed_reference_durable_job_id=None, fixed_reference_worker_process_and_full_custody_preserved=True,
        legacy_fourteen_field_Owner_qualification='OPEN', full_PyTorch_rewrite_complete=False)
    save(args.output / 'replay-report.json', js(report))
    print(json.dumps(report, sort_keys=True), flush=True)


if __name__ == '__main__':
    main()
