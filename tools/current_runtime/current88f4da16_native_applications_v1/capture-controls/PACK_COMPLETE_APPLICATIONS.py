#!/usr/bin/env python3
"""Preserve all original native 48-case and low-precision 12-case records."""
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

WORK = Path('/workspace/library-files/heptatorch-execution-cp175')
ROOT = Path(__file__).resolve().parent
DEST = ROOT / 'complete-delivery-v1'
PREFIX = 'tools/current_runtime/current88f4da16_native_applications_v1/'
IMAGE_SHA = 'f221ad192bc40b4372f731dad5306c2da67ff8ae4a36e8b14a7226d83dc87665'

def need(value, message):
    if not value:
        raise ValueError(message)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(), git_blob_sha=hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest())

def enc(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()

def physical(path):
    s = path.lstat()
    need(stat.S_ISREG(s.st_mode) and not path.is_symlink(), 'ordinary original file')
    return tuple(getattr(s, k) for k in ('st_dev', 'st_ino', 'st_mode', 'st_size', 'st_mtime_ns', 'st_ctime_ns'))

def put(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as stream:
        need(stream.write(raw) == len(raw), 'full output write')
        stream.flush()
    need(path.read_bytes() == raw, 'whole output readback')

def main():
    started, cpu = time.monotonic(), time.process_time()
    resource.setrlimit(resource.RLIMIT_CPU, (30, 30))
    resource.setrlimit(resource.RLIMIT_AS, (512 << 20, 512 << 20))
    signal.alarm(60)
    need(not DEST.exists() and not (ROOT / 'LOCAL_PAYLOADS.json').exists(), 'new complete application capture')
    sources = {}
    for relative in ('native88f4-post-build-v1', 'native88f4-overlap12-v1'):
        directory = WORK / relative
        need(all(not p.is_symlink() for p in directory.rglob('*')), 'no original symlinks')
        for path in sorted(p for p in directory.rglob('*') if p.is_file()):
            name = relative + '/' + path.relative_to(directory).as_posix()
            need(name not in sources, 'unique original member')
            sources[name] = path
    basis = [
        ('native-lowprecision-overlap12-v1/CHECK_NATIVE_OVERLAP12.py', 'basis/ORIGINAL_LOWP_OVERLAP12_WORKER.py'),
        ('frontend-lowprecision-public20-v1/CHECK_PUBLIC_FIXTURES.py', 'basis/FIXED_PUBLIC_FIXTURE_HELPERS.py'),
        ('frontend-lowprecision-sgd-v5/CHECK_NATIVE_API48.py', 'basis/ORIGINAL_NATIVE48_WORKER.py'),
        ('frontend-rankn-sgd-v1/CASES.json', 'basis/ORIGINAL_CASES48.json'),
        ('frontend-rankn-sgd-v1/actual-torch48-v1/result/REPORT.json', 'basis/FIXED_TORCH48_REPORT.json'),
        ('precision/lowprecision-rankn-sgd-v5/overlap-plan-v1/PREDECLARED_CASES.json', 'basis/ORIGINAL_LOWP_OVERLAP12_CASES.json'),
        ('precision/lowprecision-rankn-sgd-v5/actual-overlap-reference-v1/result/REPORT.json', 'basis/FIXED_TORCH_LOWP_OVERLAP12_REPORT.json'),
        ('source/native88f4da16-materialized-layout-local-v1/REPORT.json', 'basis/ORIGINAL_NATIVE65_REPORT.json'),
        ('source/native88f4da16-materialized-layout-local-v1/cold/build.json', 'basis/ORIGINAL_NATIVE65_BUILD.json'),
        ('source/materialized-layout-on-control-flow-v1/actual-v1/package/PROFILE.json', 'basis/ORIGINAL_COMPLETE_SOURCE_PROFILE.json'),
    ]
    clients = sorted((WORK / 'frontend-lowprecision-sgd-v5/client/heptatorch').glob('*.py'))
    need(len(clients) == 14, 'all fourteen original client files')
    basis += [(str(p.relative_to(WORK)), 'basis/client/heptatorch/' + p.name) for p in clients]
    for path, name in basis:
        need(name not in sources, 'unique full basis member')
        sources[name] = WORK / path
    for path in sorted(p for p in ROOT.iterdir() if p.is_file()):
        name = 'capture-controls/' + path.name
        need(name not in sources, 'unique capture control')
        sources[name] = path
    report48_raw = (WORK / 'native88f4-post-build-v1/actual-native48-v1/result/REPORT.json').read_bytes()
    report12_raw = (WORK / 'native88f4-overlap12-v1/actual-v1/result/REPORT.json').read_bytes()
    need(pin(report48_raw)['sha256'] == '56036797661646ca718492f7ed1d1a184f2c5596c787b2b1463c89c755456d60', 'complete actual48 report')
    need(pin(report12_raw)['sha256'] == 'c79b62060e1578ab96f72b48bed1eda7a2a79f053ee29f1c989d5c2dffe365a6', 'complete actual12 report')
    report48, report12 = json.loads(report48_raw), json.loads(report12_raw)
    need(report48['status'] == 'PASS_ALL48_REAL_NATIVE_RANKN_SGD_API_CASES' and report48['completed_cases'] == 48 and report48['frames'] == 5640 and report48['version4_frames'] == 88, 'actual original-type regression population')
    need(report12['status'] == 'PASS_ALL12_REAL_NATIVE_LOWP_OVERLAP_LIFECYCLES' and report12['completed_cases'] == report12['passed_cases'] == 12 and report12['frames'] == 2104 and report12['version5_semantic_errors'] == 24, 'actual low-precision overlap population')
    oracle_raw = (WORK / 'frontend-rankn-sgd-v1/actual-torch48-v1/result/REPORT.json').read_bytes()
    need((len(oracle_raw), pin(oracle_raw)['sha256']) == (52664, 'adbb11129b676ac0a9f20889ac7e22ad28612fd7dc9e7bcbf2f4512a545ddb27'), 'complete preserved actual Torch48')
    oracle = json.loads(oracle_raw)
    need(oracle['Torch_executed'] and oracle['completed_cases'] == 48 and len(oracle['rows']) == len(report48['cases']) == 48, 'independent original reference population')
    comparisons = []
    for actual, expected in zip(report48['cases'], oracle['rows']):
        need(actual['case'] == expected['case'] and actual['input'] == expected['input'] and actual['status'] == expected['status'] == 'PASS', 'entire exact case and status')
        need(len(actual['snapshots']) == len(expected['snapshots']) == 2, 'both complete observed steps')
        for got, wanted in zip(actual['snapshots'], expected['snapshots']):
            need(got['step'] == wanted['step'], 'same fixed step')
            for field in ('parameter_bytes_hex', 'gradient_bytes_hex', 'momentum_bytes_hex'):
                need(type(got[field]) is type(wanted[field]) and got[field] == wanted[field], 'complete fixed Torch data field')
                comparisons.append(dict(case=actual['case'], step=got['step'], field=field, exact=True))
    need(len(comparisons) == 288, 'all 288 whole original reference fields')
    reference_join = dict(schema='heptatorch.current88f4da16.actual48-fixed-Torch48.readback.v1', status='PASS_ALL288_COMPLETE_FIELDS', native_capture=pin(report48_raw), fixed_original_Torch_capture=pin(oracle_raw), comparisons=comparisons, native_or_Torch_reexecuted=False)
    join_raw = enc(reference_join)
    put(ROOT / 'FIXED_TORCH48_COMPLETE_COMPARISON.json', join_raw)
    sources['capture-controls/FIXED_TORCH48_COMPLETE_COMPARISON.json'] = ROOT / 'FIXED_TORCH48_COMPLETE_COMPARISON.json'
    DEST.mkdir()
    archive = DEST / 'HeptaTorch_88f4da16_Native60_Complete.zip'
    rows = []
    with zipfile.ZipFile(archive, 'x', compression=zipfile.ZIP_DEFLATED, compresslevel=6) as target:
        for name, path in sorted(sources.items()):
            before = physical(path)
            raw = path.read_bytes()
            need(physical(path) == before and len(raw) == before[3], 'whole stable original')
            target.writestr(name, raw)
            rows.append(dict(path=name, original_path=str(path), physical=before, **pin(raw)))
    body = archive.read_bytes()
    with zipfile.ZipFile(archive) as target:
        need(len(target.infolist()) == len(rows) and {x.filename for x in target.infolist()} == {x['path'] for x in rows}, 'exact full member set')
        for row in rows:
            info = target.getinfo(row['path'])
            offset = info.header_offset
            need(body[offset:offset + 4] == b'PK\x03\x04', 'complete ZIP local header')
            name_size, extra_size = struct.unpack_from('<2H', body, offset + 26)
            data_offset = offset + 30 + name_size + extra_size
            need(info.compress_type == zipfile.ZIP_DEFLATED, 'fixed raw DEFLATE method')
            decoder = zlib.decompressobj(-15)
            raw = decoder.decompress(body[data_offset:data_offset + info.compress_size]) + decoder.flush()
            need(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail, 'full DEFLATE EOF')
            need(raw == target.read(row['path']) and pin(raw) == {k: row[k] for k in ('bytes', 'sha256', 'git_blob_sha')}, 'complete CRC and content identity')
            original = Path(row['original_path'])
            need(physical(original) == tuple(row['physical']) and original.read_bytes() == raw and physical(original) == tuple(row['physical']), 'whole original physical identity retained')
            row['zip_CRC32'] = info.CRC
    archive_pin = pin(body)
    index = dict(schema='heptatorch.current88f4da16.native60.complete-capture.v1', archive=archive_pin, file_count=len(rows), decoded_bytes=sum(row['bytes'] for row in rows), all_original_CRC_SHA1_SHA256_EOF_and_physical_reads=True, native_or_Torch_executed_by_packer=False, files=rows)
    index_raw = enc(index)
    put(DEST / 'COMPLETE_CAPTURE_INDEX.json', index_raw)
    parts = []
    for offset in range(0, len(body), 196608):
        chunk = body[offset:offset + 196608]
        name = 'ARCHIVE_PART_%03d.json' % len(parts)
        raw = enc(dict(schema='heptatorch.complete-archive-part.v1', archive=archive_pin, offset=offset, decoded=pin(chunk), base64=base64.b64encode(chunk).decode()))
        put(DEST / name, raw)
        parts.append(dict(path=name, offset=offset, decoded=pin(chunk), **pin(raw)))
    need(b''.join(base64.b64decode(json.loads((DEST / p['path']).read_bytes())['base64'], validate=True) for p in parts) == body, 'all carrier bytes recover the original complete archive')
    capsule = dict(schema='heptatorch.current88f4da16.native60.complete-capsule.v1', archive=archive_pin, complete_index=pin(index_raw), parts=parts, file_count=len(rows), decoded_bytes=index['decoded_bytes'], actual_native_sessions=60, actual_native_frames=7744, original_type_cases=48, original_type_version4_updates=88, fixed_Torch48_complete_fields=288, lowprecision_overlap_cases=12, lowprecision_version5_semantic_errors=24, lowprecision_public53_commands=36, image=dict(bytes=16769024, sha256=IMAGE_SHA), image_and_native64_objects_preserved_by_separate_original_native65_capsule=True, client14_and_both_cases_and_fixed_references_preserved_here=True, full_PyTorch=False, aggregate_cgroup_qualification=False)
    put(DEST / 'CAPSULE.json', enc(capsule))
    payloads = []
    for row in rows:
        if Path(row['path']).suffix in ('.py', '.json') and '/result/case-' not in row['path']:
            payloads.append(dict(path=PREFIX + row['path'], local_path=row['original_path'], **{k: row[k] for k in ('bytes', 'sha256', 'git_blob_sha')}))
    for path in sorted(p for p in DEST.iterdir() if p.suffix == '.json'):
        payloads.append(dict(path=PREFIX + 'complete-delivery-v1/' + path.name, local_path=str(path), **pin(path.read_bytes())))
    need(len({x['path'] for x in payloads}) == len(payloads), 'unique complete installation paths')
    plan = dict(schema='heptatorch.installable-local-payloads.v1', files=payloads, file_count=len(payloads), file_bytes=sum(row['bytes'] for row in payloads))
    put(ROOT / 'LOCAL_PAYLOADS.json', enc(plan))
    print(json.dumps(dict(status='PASS_COMPLETE_NATIVE60_CAPTURE', members=len(rows), decoded_bytes=index['decoded_bytes'], archive=archive_pin, parts=len(parts), payloads=len(payloads), payload_bytes=plan['file_bytes'], CPU_seconds=time.process_time() - cpu, wall_seconds=time.monotonic() - started), sort_keys=True), flush=True)

if __name__ == '__main__':
    main()
