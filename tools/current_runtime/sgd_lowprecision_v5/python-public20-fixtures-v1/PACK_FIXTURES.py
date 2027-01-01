#!/usr/bin/env python3
"""Retain complete source, controls and actual client regression streams."""
import base64
import hashlib
import json
import os
from pathlib import Path
import stat
import struct
import zipfile
import zlib

ROOT = Path(__file__).resolve().parent
WORK = ROOT.parent
DEST = ROOT / 'complete-delivery-v1'
PREFIX = 'tools/current_runtime/sgd_lowprecision_v5/python-public20-fixtures-v1/'


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest(), 'git_blob_sha': hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()}


def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()


def physical(path):
    s = path.lstat()
    need(stat.S_ISREG(s.st_mode) and not path.is_symlink(), 'ordinary original')
    return tuple(getattr(s, k) for k in ('st_dev', 'st_ino', 'st_mode', 'st_size', 'st_mtime_ns', 'st_ctime_ns'))


def write(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as stream:
        need(stream.write(raw) == len(raw), 'whole write')
        stream.flush()
        os.fsync(stream.fileno())
    need(path.read_bytes() == raw, 'whole output readback')


def main():
    need(not DEST.exists(), 'new complete client capsule')
    basis = [('precision/lowprecision-rankn-sgd-v5/public-plan-v1/PREDECLARED_CASES.json', 'basis/CASES.json'), ('precision/lowprecision-rankn-sgd-v5/actual-public-reference-v1/result/REPORT.json', 'basis/FIXED_TORCH20_REPORT.json'), ('frontend-lowprecision-sgd-v5/RUN_NATIVE_API_ONCE.py', 'basis/RUN_NATIVE_API_ONCE.py')]
    clients = sorted((WORK / 'frontend-lowprecision-sgd-v5/client/heptatorch').glob('*.py'))
    need(len(clients) == 14, 'complete fixed client14')
    basis += [(str(p.relative_to(WORK)), 'basis/client/heptatorch/' + p.name) for p in clients]
    for source, name in basis:
        path = WORK / source
        identity = physical(path)
        raw = path.read_bytes()
        need(physical(path) == identity, 'stable complete basis')
        write(ROOT / name, raw)
        need(path.read_bytes() == raw and physical(path) == identity, 'basis unchanged')
    paths = sorted(p for p in ROOT.rglob('*') if p.is_file())
    need(all(not p.is_symlink() for p in ROOT.rglob('*')), 'no symlink source')
    DEST.mkdir()
    archive = DEST / 'HeptaTorch_Lowprecision_Public20_Fixtures_Complete.zip'
    rows = []
    with zipfile.ZipFile(archive, 'x', compression=zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for path in paths:
            identity = physical(path)
            raw = path.read_bytes()
            need(physical(path) == identity and len(raw) == identity[3], 'whole stable original')
            name = path.relative_to(ROOT).as_posix()
            z.writestr(name, raw)
            rows.append({'path': name, **pin(raw), 'physical': identity})
    body = archive.read_bytes()
    with zipfile.ZipFile(archive) as z:
        need(len(z.infolist()) == len(rows) and {x.filename for x in z.infolist()} == {x['path'] for x in rows}, 'exact complete member set')
        for row in rows:
            info = z.getinfo(row['path'])
            offset = info.header_offset
            need(body[offset:offset + 4] == b'PK\x03\x04', 'complete ZIP member header')
            name_bytes, extra_bytes = struct.unpack_from('<2H', body, offset + 26)
            data_offset = offset + 30 + name_bytes + extra_bytes
            need(info.compress_type == zipfile.ZIP_DEFLATED, 'one fixed compression method')
            dec = zlib.decompressobj(-15)
            raw = dec.decompress(body[data_offset:data_offset + info.compress_size]) + dec.flush()
            need(dec.eof and not dec.unused_data and not dec.unconsumed_tail, 'complete DEFLATE EOF')
            need(raw == z.read(row['path']) and pin(raw) == {k: row[k] for k in ('bytes', 'sha256', 'git_blob_sha')}, 'whole decoded member and CRC identity')
            path = ROOT / row['path']
            need(physical(path) == tuple(row['physical']) and path.read_bytes() == raw and physical(path) == tuple(row['physical']), 'final original identity')
            row['zip_CRC32'] = info.CRC
    archive_pin = pin(body)
    index = {'schema': 'heptatorch.lowprecision-public20-fixtures.complete-capture.v1', 'archive': archive_pin, 'file_count': len(rows), 'decoded_bytes': sum(r['bytes'] for r in rows), 'all_original_CRC_SHA1_SHA256_EOF_and_physical_reads': True, 'native_or_Torch_executed_by_packer': False, 'files': rows}
    index_raw = encode(index)
    write(DEST / 'COMPLETE_CAPTURE_INDEX.json', index_raw)
    parts = []
    for offset in range(0, len(body), 196608):
        chunk = body[offset:offset + 196608]
        name = 'ARCHIVE_PART_%03d.json' % len(parts)
        part = {'schema': 'heptatorch.complete-archive-part.v1', 'archive': archive_pin, 'offset': offset, 'decoded': pin(chunk), 'base64': base64.b64encode(chunk).decode()}
        raw = encode(part)
        write(DEST / name, raw)
        parts.append({'path': name, 'offset': offset, 'decoded': pin(chunk), **pin(raw)})
    recovered = b''.join(base64.b64decode(json.loads((DEST / p['path']).read_bytes())['base64'], validate=True) for p in parts)
    need(recovered == body, 'all archive part bytes inverted')
    report = json.loads((ROOT / 'actual-v1/result/REPORT.json').read_bytes())
    need(report['status'] == 'PASS_ALL20_REAL_NATIVE_LOWP_PUBLIC_FIXTURES' and report['completed_cases'] == report['passed_cases'] == 20 and report['frames'] == 1192 and report['SGD_executed'] is False, 'fixed actual low-precision public20 fixtures')
    capsule = {'schema': 'heptatorch.lowprecision-public20-fixtures.complete-capsule.v1', 'archive': archive_pin, 'complete_index': pin(index_raw), 'parts': parts, 'file_count': len(rows), 'decoded_bytes': index['decoded_bytes'], 'client14_source_available_directly': True, 'actual_native_cases': 20, 'actual_native_frames': 1192, 'public53_commands': 20, 'SGD_commands': 0, 'real_native_image_sha256': '1741fec39d4ac9152d1028b6b699f7900d1039b2a563a262ac37abb073c1136c', 'lowprecision_native_fixture_executed': True, 'lowprecision_SGD_executed': False, 'full_PyTorch': False}
    write(DEST / 'CAPSULE.json', encode(capsule))
    direct = [p for p in paths if p.suffix in ('.py', '.json') and not p.relative_to(ROOT).as_posix().startswith('actual-v1/result/case-')]
    direct += [p for p in DEST.iterdir() if p.suffix == '.json']
    payloads = [{'path': PREFIX + p.relative_to(ROOT).as_posix(), 'local_path': str(p), **pin(p.read_bytes())} for p in sorted(set(direct))]
    plan = {'schema': 'heptatorch.installable-local-payloads.v1', 'files': payloads, 'file_count': len(payloads), 'file_bytes': sum(r['bytes'] for r in payloads)}
    write(ROOT / 'LOCAL_PAYLOADS.json', encode(plan))
    print(json.dumps({'status': 'PASS_COMPLETE_CAPTURE', 'members': len(rows), 'decoded_bytes': index['decoded_bytes'], 'archive': archive_pin, 'parts': len(parts), 'payloads': len(payloads), 'payload_bytes': plan['file_bytes']}, sort_keys=True), flush=True)


if __name__ == '__main__':
    main()
