#!/usr/bin/env python3
"""Capture original failures and the complete minimal source repair without replay."""
import base64
import hashlib
import json
import os
from pathlib import Path
import resource
import signal
import stat
import struct
import time
import zipfile
import zlib

ROOT = Path(__file__).resolve().parent
WORK = ROOT.parent
DEST = ROOT / 'complete-delivery-v1'
PARENT = WORK / 'precision/lowprecision-rankn-sgd-v5/actual-package-v3/source/package'
TOOLS = Path('/workspace/scratch/d5c0a953b5f8/heptatorch-local-cp175/original-artifact-18382311829')
PREFIX = 'tools/current_runtime/sgd_lowprecision_v5/native-unreachable-repair-v1/'

def need(value, message):
    if not value:
        raise ValueError(message)

def pin(raw):
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest(), 'git_blob_sha': hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()}

def enc(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()

def physical(path):
    s = path.lstat()
    need(stat.S_ISREG(s.st_mode) and s.st_nlink == 1 and not any(p.is_symlink() for p in (path, *path.parents)), 'ordinary unique original file')
    return tuple(getattr(s, k) for k in ('st_dev', 'st_ino', 'st_mode', 'st_nlink', 'st_size', 'st_mtime_ns', 'st_ctime_ns'))

def read(path):
    before = physical(path)
    with path.open('rb') as stream:
        raw = stream.read()
        need(stream.read() == b'', 'complete original EOF')
    need(physical(path) == before and len(raw) == before[4], 'whole stable file')
    return raw, before

def write(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as stream:
        need(stream.write(raw) == len(raw), 'complete create-only output')
        stream.flush()
    need(read(path)[0] == raw, 'whole output readback')

def main():
    resource.setrlimit(resource.RLIMIT_CPU, (120, 120))
    resource.setrlimit(resource.RLIMIT_AS, (2147483648, 2147483648))
    signal.alarm(180)
    started, cpu = time.monotonic(), time.process_time()
    need(not DEST.exists() and not (ROOT / 'LOCAL_PAYLOADS.json').exists(), 'new complete capture identity')
    original = json.loads((ROOT / 'native015469e5-lowprecision-local-v1/cold/build.json').read_bytes())
    repaired = json.loads((ROOT / 'natived9640966-lowprecision-reachable-local-v1/cold/build.json').read_bytes())
    source = json.loads((ROOT / 'source-repair-v3/REPORT.json').read_bytes())
    need(original['status'] == 'FAIL' and len(original['processes']) == 26 and original['processes'][-1]['name'] == 'scan3920v1_24' and original['processes'][-1]['exit_code'] == 2, 'entire original26 compile refusal retained')
    need(repaired['status'] == 'FAIL' and len(repaired['processes']) == 65 and len(repaired['units']) == 64 and all(p['exit_code'] == 0 for p in repaired['processes'][:64]) and repaired['processes'][-1]['name'] == 'link' and repaired['processes'][-1]['exit_code'] == 2, 'entire repaired64 compile successes and actual linker refusal retained')
    need(all(p['stdout_EOF'] and p['stderr_EOF'] for p in original['processes'] + repaired['processes']), 'all original actual process streams complete')
    need(original['limits'] == repaired['limits'] and source['status'] == 'PASS_COMPLETE113_ORIGINAL64_UNREACHABLE_BLOCK_REPAIR', 'same original14 caps and complete source success')
    root_paths = sorted(p for p in ROOT.rglob('*') if p.is_file())
    need(all(not p.is_symlink() for p in ROOT.rglob('*')), 'no symlink member')
    parent_paths = sorted(p for p in PARENT.rglob('*') if p.is_file())
    need(len(parent_paths) == 113, 'complete frozen original015 source package')
    selected = [(p, 'root/' + p.relative_to(ROOT).as_posix()) for p in root_paths]
    selected += [(p, 'original015-package/' + p.relative_to(PARENT).as_posix()) for p in parent_paths]
    selected += [(TOOLS / 'native/result/cold/toolchain/stack-module-compiler', 'fixed-tools/stack-module-compiler'), (TOOLS / 'native/result/cold/toolchain/stack-linker-session', 'fixed-tools/stack-linker-session'), (TOOLS / 'toolchain/build/sources/candidate-linker.hepta', 'fixed-tools/candidate-linker.hepta')]
    need(len({name for p, name in selected}) == len(selected), 'all archive members unique')
    DEST.mkdir()
    archive = DEST / 'HeptaTorch_Lowprecision_Native_Repair_Complete.zip'
    rows = []
    with zipfile.ZipFile(archive, 'x', compression=zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for path, name in selected:
            raw, identity = read(path)
            z.writestr(name, raw)
            rows.append({'path': name, 'original_path': str(path), 'physical': identity, **pin(raw)})
    body = archive.read_bytes()
    with zipfile.ZipFile(archive) as z:
        need(len(z.infolist()) == len(rows) and {x.filename for x in z.infolist()} == {x['path'] for x in rows}, 'all and only complete originals')
        for row in rows:
            info = z.getinfo(row['path'])
            offset = info.header_offset
            need(body[offset:offset + 4] == b'PK\x03\x04', 'whole ZIP local header')
            name_bytes, extra_bytes = struct.unpack_from('<2H', body, offset + 26)
            start = offset + 30 + name_bytes + extra_bytes
            need(info.compress_type == zipfile.ZIP_DEFLATED, 'fixed DEFLATE encoding')
            dec = zlib.decompressobj(-15)
            raw = dec.decompress(body[start:start + info.compress_size]) + dec.flush()
            need(dec.eof and not dec.unused_data and not dec.unconsumed_tail, 'individual raw DEFLATE complete EOF')
            need(raw == z.read(row['path']) and pin(raw) == {k: row[k] for k in ('bytes', 'sha256', 'git_blob_sha')}, 'whole member SHA1 SHA256 size and CRC')
            actual, identity = read(Path(row['original_path']))
            need(actual == raw and identity == tuple(row['physical']), 'original whole file and physical identity preserved')
            row['zip_CRC32'] = info.CRC
    archive_pin = pin(body)
    index = {'schema': 'heptatorch.lowprecision-native-repair.complete-index.v1', 'archive': archive_pin, 'file_count': len(rows), 'decoded_bytes': sum(r['bytes'] for r in rows), 'all_original_CRC_SHA1_SHA256_EOF_and_physical_reads': True, 'native_compiler_linker_VM_or_Torch_executed_by_capture': False, 'files': rows}
    index_raw = enc(index)
    write(DEST / 'COMPLETE_CAPTURE_INDEX.json', index_raw)
    parts = []
    for offset in range(0, len(body), 196608):
        chunk = body[offset:offset + 196608]
        name = 'ARCHIVE_PART_%03d.json' % len(parts)
        part = {'schema': 'heptatorch.complete-archive-part.v1', 'archive': archive_pin, 'offset': offset, 'decoded': pin(chunk), 'base64': base64.b64encode(chunk).decode()}
        raw = enc(part)
        write(DEST / name, raw)
        parts.append({'path': name, 'offset': offset, 'decoded': pin(chunk), **pin(raw)})
    recovered = b''.join(base64.b64decode(json.loads((DEST / p['path']).read_bytes())['base64'], validate=True) for p in parts)
    need(recovered == body, 'whole archive carrier inverse')
    capsule = {'schema': 'heptatorch.lowprecision-native-repair.complete-capsule.v1', 'archive': archive_pin, 'complete_index': pin(index_raw), 'parts': parts, 'file_count': len(rows), 'decoded_bytes': index['decoded_bytes'], 'original015_compile_refusal': True, 'single_function_exact_repair_compiles': True, 'full113_source_gate_passes': True, 'repaired64_native_compilations_pass': True, 'repaired_actual_linker_exit_code': 2, 'repaired_executable_produced': False, 'full_PyTorch': False, 'all_original14_limits_unchanged': True, 'source_job11116': 'UNKNOWN', 'source_v1_v2_failures_preserved': True, 'source_v3_removes_added_fsync_but_preserves_closed_whole_file_readback': True, 'no_power_loss_durability_claim': True, 'archive_capture_CPU_seconds': time.process_time() - cpu, 'archive_capture_wall_seconds': time.monotonic() - started}
    write(DEST / 'CAPSULE.json', enc(capsule))
    direct = []
    for p in root_paths:
        rel = p.relative_to(ROOT).as_posix()
        if p.suffix not in ('.py', '.json', '.hepta'):
            continue
        if '/package/' in rel:
            if not rel.startswith('source-repair-v3/package/') or not (rel.endswith('PROFILE.json') or rel.endswith('/manifest.json') or rel.endswith('/runtime.hepta') or rel.endswith('/scan3920v1_24.hepta')):
                continue
        elif '/cold/' in rel and not rel.endswith('/build.json'):
            continue
        direct.append(p)
    direct += [p for p in DEST.iterdir() if p.suffix == '.json']
    payloads = [{'path': PREFIX + p.relative_to(ROOT).as_posix(), 'local_path': str(p), **pin(p.read_bytes())} for p in sorted(set(direct))]
    plan = {'schema': 'heptatorch.installable-local-payloads.v1', 'files': payloads, 'file_count': len(payloads), 'file_bytes': sum(r['bytes'] for r in payloads)}
    write(ROOT / 'LOCAL_PAYLOADS.json', enc(plan))
    signal.alarm(0)
    print(json.dumps({'status': 'PASS_COMPLETE_ORIGINAL_FAILURES_AND_SOURCE_REPAIR_CAPTURE', 'members': len(rows), 'decoded_bytes': index['decoded_bytes'], 'archive': archive_pin, 'parts': len(parts), 'payloads': len(payloads), 'payload_bytes': plan['file_bytes'], 'CPU_seconds': time.process_time() - cpu, 'wall_seconds': time.monotonic() - started}, sort_keys=True), flush=True)

if __name__ == '__main__':
    main()
