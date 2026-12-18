#!/usr/bin/env python3
"""Archive all actual public12 comparison inputs as ordinary immutable file bytes."""
import sys
AUDIT = dict(process_attempts=0, Torch_import_attempts=0)
def audit(event, args):
    if event == 'import' and args and str(args[0]).split('.')[0] == 'torch':
        AUDIT['Torch_import_attempts'] += 1
        raise RuntimeError('saved evidence collector cannot import Torch')
    if event in ('subprocess.Popen', 'os.system', 'os.fork', 'os.forkpty', 'os.posix_spawn', 'os.posix_spawnp') or event.startswith(('os.exec', 'os.spawn')):
        AUDIT['process_attempts'] += 1
        raise RuntimeError('saved evidence collector cannot launch a process')
sys.addaudithook(audit)
import argparse
import base64
import hashlib
import json
import lzma
from pathlib import Path
import stat

ROOT = Path('/tmp/HeptaTorch-ce-adam-adamw-public3595-H-v1')
REFERENCE = Path('/tmp/HeptaTorch-ce-owned-optimizer-e2e12-fixed-reference-H-v2/actual')
BUILD = Path('/tmp/HeptaTorch-weighted-rmsprop3595-saved-native-H-v2/native-sampled-v1')
JOBS = Path('/home/qian-qi/.local/state/hepta-runtime-mac-worker/jobs')
COMPARISON = dict(bytes=44161, sha256='ba6035f27d06954f6f734b57704bad95342a1688b5118d03809c7ca546ab8bf7')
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


def read(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and not path.is_symlink(), 'ordinary whole evidence file ' + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    need(len(raw) == before.st_size and all(getattr(before, key) == getattr(after, key) for key in
         ('st_dev', 'st_ino', 'st_mode', 'st_nlink', 'st_size', 'st_mtime_ns', 'st_ctime_ns')), 'stable complete evidence file')
    return raw, stat.S_IMODE(after.st_mode)


def save(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as stream:
        stream.write(raw)
    need(read(path)[0] == raw, 'whole newly archived file readback')


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--controller-receipts-sha256', required=True)
    parser.add_argument('--reference-job')
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'isolated checked saved evidence collector')
    need(not args.output.exists(), 'fresh evidence output')
    raw, _ = read(ROOT / 'comparison-observed-v1/comparison/report.json')
    need(pin(raw) == COMPARISON, 'whole original actual strict public join')
    comparison = json.loads(raw)
    expected_counts = dict(exact_float32_words=4243, exact_float64_step_words=0, exact_i64_words=48,
        field_comparisons=12528, float32_words=4944, replayed_frames=4110, replayed_snapshots=1044,
        snapshots=1044, within_frozen_tolerance_words=701)
    need(comparison['status'] == 'PASS_CE_ADAM_ADAMW12_PUBLIC_FIELDS_AND_COMPLETE_TRAFFIC' and
         comparison['difference_count'] == 0 and not comparison['differences'] and
         comparison['cases'] == 12 and comparison['cycles'] == 96 and comparison['counters'] == expected_counts and
         comparison['source'] == SOURCE and comparison['native'] == NATIVE and len(comparison['inputs']) == 169 and
         comparison['audit'] == AUDIT and not comparison['process_memory_accessed'] and
         comparison['legacy_fourteen_field_Owner_qualification'] == 'OPEN', 'all actual public12 qualification fields')
    files = {}
    blobs = {}

    def add(path, expected=None):
        path = Path(path)
        original = str(path)
        raw, mode = read(path)
        identity = pin(raw)
        if expected is not None:
            need(identity == {key: expected[key] for key in ('bytes', 'sha256')}, 'entire original comparison input ' + original)
        record = dict(**identity, mode=mode,
            git_blob_sha1=hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest())
        if original in files:
            need(files[original] == record, 'one unchanged original path identity')
        else:
            files[original] = record
        if identity['sha256'] in blobs:
            need(blobs[identity['sha256']] == raw, 'deduplication is exact content equality')
        else:
            blobs[identity['sha256']] = raw
        return raw

    for path, expected in comparison['inputs'].items():
        add(path, expected)
    for directory in ('source', 'source-stage-input-v1', 'native-observed-v2', 'comparison-input-v1',
                      'comparison-observed-v1', 'preservation-input-v1'):
        for path in sorted((ROOT / directory).rglob('*')):
            need(not path.is_symlink(), 'no symlink in complete declared evidence roots')
            if path.is_file():
                add(path)
    for name in ('source-proof.json', 'source-stage-report.json'):
        add(ROOT / name)
    for path in sorted(REFERENCE.rglob('*')):
        need(not path.is_symlink(), 'ordinary original reference evidence tree')
        if path.is_file():
            add(path)
    # Preserve every paired build JSON record and both complete process streams.
    # Unit object files are represented by their original 100-product manifests;
    # both actual ELF files and both complete runtime sources are already inputs.
    for path in sorted(BUILD.rglob('*')):
        if path.is_file() and (path.suffix in ('.json', '.stdout', '.stderr') or path.name in ('runner.stdout', 'runner.stderr')):
            add(path)
    add(BUILD / 'build/source/aggregate.hepta', SOURCE)
    control = add(ROOT / 'preservation-input-v1/controller-receipts.json')
    need(pin(control)['sha256'] == args.controller_receipts_sha256, 'complete original controller SDK receipts')
    records = json.loads(control)
    need(records['fixed_reference_reexecuted'] is False and records['original_native_unknown']['historical_execution_outcome'] == 'unknown' and
         records['original_native_unknown']['current_process_quiescence_verified'] is False,
         'original UNKNOWN and bounded future fence retain their actual meaning')
    jobs = dict(build='1a289e2d0f8-774e-5c84', runtime_source='1a289e143a9-774e-5c73',
                observer_source='1a28a2dc98e-774e-5f34', native='1a28a379d81-774e-5f88', comparison='1a28a395969-774e-5fa0')
    if args.reference_job:
        jobs['fixed_reference'] = args.reference_job
    durable = {}
    for label, job in jobs.items():
        directory = JOBS / job
        terminal_raw = add(directory / 'exit.json')
        terminal = json.loads(terminal_raw)
        need(terminal['job_id'] == job and terminal['exit_code'] == 0 and terminal['output_complete'] and terminal['output_durable'] and
             not terminal['timed_out'] and not terminal['cancelled'] and not any(terminal['log_errors'].values()) and
             not any(terminal['log_truncated'].values()) and all(terminal['log_synced'].values()), 'complete successful original durable job')
        for name in ('exit.witness.json', 'launch.json', 'request.json', 'stdout.log', 'stderr.log'):
            raw = add(directory / name)
            if name.endswith('.log'):
                stream = name.split('.')[0]
                need(len(raw) == terminal['log_bytes'][stream]['seen'] == terminal['log_bytes'][stream]['stored'],
                     'every original durable stream byte')
        durable[label] = dict(job_id=job, terminal=pin(terminal_raw))
    fence_raw = add(JOBS / '1a28a33a831-774e-5f6b/launch.json', FENCE)
    fence = json.loads(fence_raw)
    need(fence['historical_execution_outcome'] == 'unknown' and fence['original_request_must_not_be_replayed'] and
         fence['request_digest'] == '4e9fd3f77accaf01b06c614152f7c1e333705e4de82b7fc732eec01b76cd6c56',
         'complete official immutable future fence for the original UNKNOWN launch')
    for original, expected in files.items():
        raw, mode = read(original)
        need(pin(raw) == {key: expected[key] for key in ('bytes', 'sha256')} and mode == expected['mode'],
             'every complete original file unchanged after capture')
    need(AUDIT == dict(process_attempts=0, Torch_import_attempts=0), 'collector executes neither numerical backend')
    index = dict(schema='heptatorch.ce-adam-adamw-public3595.complete-original-files.v1', files=files,
        file_count=len(files), distinct_blobs=len(blobs), logical_bytes=sum(v['bytes'] for v in files.values()),
        unique_bytes=sum(len(v) for v in blobs.values()), comparison_inputs=comparison['inputs'],
        every_actual_comparison_input_fully_preserved=True, comparison=COMPARISON, counters=expected_counts,
        roots=dict(current=str(ROOT), reference=str(REFERENCE), build=str(BUILD)), durable_jobs=durable,
        source=SOURCE, native=NATIVE, whole_inputs_unchanged=True, audit=AUDIT, native_executed=False, Torch_executed=False,
        original_launch_historical_execution_outcome='unknown', current_process_quiescence_verified=False,
        future_original_launch_fenced=True, original_request_must_not_be_replayed=True, fence=FENCE,
        legacy_fourteen_field_Owner_qualification='OPEN', full_PyTorch_rewrite_complete=False)
    index_raw = js(index)
    payload = js(dict(index=index, blobs={key: base64.b64encode(value).decode('ascii') for key, value in blobs.items()}))
    packed = lzma.compress(payload, format=lzma.FORMAT_XZ, check=lzma.CHECK_CRC64, preset=6)
    need(lzma.decompress(packed) == payload, 'whole lossless archive compression readback')
    encoded = base64.b64encode(packed)
    args.output.mkdir(parents=True, exist_ok=False)
    save(args.output / 'file-index.json', index_raw)
    save(args.output / 'complete-originals.xz', packed)
    parts = []
    for start in range(0, len(encoded), 60000):
        name = 'part-' + str(start // 60000).zfill(3) + '.base64'
        raw = encoded[start:start + 60000]
        save(args.output / 'transfer' / name, raw)
        parts.append(dict(path=name, **pin(raw)))
    manifest = dict(schema='heptatorch.ce-adam-adamw-public3595.complete-original-transport.v1',
        file_index=pin(index_raw), payload=pin(payload), xz=pin(packed), base64=pin(encoded), parts=parts,
        file_count=len(files), distinct_blobs=len(blobs), logical_bytes=index['logical_bytes'],
        comparison_inputs=169, comparison=COMPARISON, source=SOURCE, native=NATIVE,
        whole_inputs_unchanged=True, original_native_launch_historical_outcome='unknown',
        current_process_quiescence_verified=False, future_original_launch_fenced=True,
        legacy_fourteen_field_Owner_qualification='OPEN', native_executed=False, Torch_executed=False)
    save(args.output / 'transport-manifest.json', js(manifest))
    print(json.dumps(dict(status='PASS_COMPLETE_PUBLIC12_ORIGINAL_FILE_COLLECTION', file_count=len(files),
        distinct_blobs=len(blobs), comparison_inputs=169, logical_bytes=index['logical_bytes'],
        transport_manifest=pin(js(manifest)), xz=pin(packed), parts=len(parts), audit=AUDIT)), flush=True)


if __name__ == '__main__':
    main()
