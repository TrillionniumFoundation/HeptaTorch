#!/usr/bin/env python3
"""Verify, and optionally restore, the exact three frozen StepLR native roots.

No compiler, linker, runtime, HIA model, or Torch is executed. Original inode,
device, uid/gid and ctime observations remain historical manifest evidence.
"""
import argparse
import base64
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import resource
import signal
import stat
import struct
import time
import zipfile
import zlib

INDEX_PIN = (17101, '5e656292a4274659c11b7482d06d58980f53fb340c2ad336a1b383ea4760d22f', 'fa17952d1f4e0dd4e5f9b347bb02bd36c58c199c')
MANIFEST_PIN = (581790, '564ad4a5e411b34d3176c2085951be0f1d782f254e8fcdae1d7114fd788200d9', '3cf422b04e74ecb7950276410a3186215d53b93c')
ARCHIVE_PIN = (31587162, '740bc0b8a7c2b660c6696d0e70d34d1dec44773420551ed22c97491c6acb700d', '7b52155686f23ba3ea78aa0f2d6594ab682883a6')
ROOTS = ('compact-native-v1', 'compact-native-v2', 'compact-native-v3')


def need(ok, label):
    if not ok:
        raise ValueError(label)


def pin(data):
    return dict(bytes=len(data), sha256=hashlib.sha256(data).hexdigest(), git_blob_sha=hashlib.sha1(b'blob ' + str(len(data)).encode() + b'\0' + data).hexdigest())


def fixed(data, wanted):
    p = pin(data)
    need(tuple(p[k] for k in ('bytes', 'sha256', 'git_blob_sha')) == wanted, 'fixed whole content')
    return p


def read_regular(path):
    first = path.lstat()
    need(stat.S_ISREG(first.st_mode) and not path.is_symlink(), 'regular input')
    data = path.read_bytes()
    last = path.lstat()
    fields = ('st_dev', 'st_ino', 'st_mode', 'st_uid', 'st_gid', 'st_nlink', 'st_size', 'st_mtime_ns', 'st_ctime_ns')
    need(tuple(getattr(first, k) for k in fields) == tuple(getattr(last, k) for k in fields), 'input unchanged while reading')
    return data


def relative(name):
    p = PurePosixPath(name)
    need(type(name) is str and name == p.as_posix() and not p.is_absolute() and all(q not in ('', '.', '..') for q in p.parts), 'safe relative path')
    return p


def main():
    a = argparse.ArgumentParser()
    a.add_argument('--frozen', required=True, type=Path)
    a.add_argument('--report', required=True, type=Path)
    a.add_argument('--output', type=Path)
    args = a.parse_args()
    resource.setrlimit(resource.RLIMIT_CPU, (60, 60))
    resource.setrlimit(resource.RLIMIT_AS, (536870912, 536870912))
    resource.setrlimit(resource.RLIMIT_FSIZE, (67108864, 67108864))
    signal.alarm(90)
    start, cpu = time.monotonic(), time.process_time()
    need(args.frozen.is_absolute() and args.report.is_absolute() and not args.report.exists(), 'explicit fresh report')
    ib = read_regular(args.frozen / 'INDEX.json')
    fixed(ib, INDEX_PIN)
    index = json.loads(ib)
    mb = read_regular(args.frozen / 'MANIFEST.json')
    fixed(mb, MANIFEST_PIN)
    manifest = json.loads(mb)
    need(manifest['roots'] == list(ROOTS), 'all three roots')
    rows = manifest['entities']
    need(len(rows) == manifest['complete_original_files'] == 931, 'all 931 entities')
    need(sum(r['content']['bytes'] for r in rows) == manifest['complete_original_bytes'] == 337812818, 'whole original byte population')
    by_body, names = {}, set()
    for row in rows:
        p = relative(row['path'])
        need(p.parts[0] in ROOTS and row['path'] not in names, 'exact unique original paths')
        names.add(row['path'])
        content = row['content']
        need(type(content['bytes']) is int and 0 <= content['bytes'] <= 67108864, 'individual file bound')
        need(row['body'] == 'bodies/' + content['sha256'], 'whole body reference')
        physical = row['physical_decimal']
        need(len(physical) == 9 and all(type(s) is str and str(int(s)) == s for s in physical), 'exact decimal historical identity')
        need(stat.S_ISREG(int(physical[2])) and int(physical[6]) == content['bytes'], 'original mode and bytes')
        if row['body'] in by_body:
            need(by_body[row['body']]['content'] == content, 'interned full content tuple')
        else:
            by_body[row['body']] = dict(content=content, roles=[])
        by_body[row['body']]['roles'].append(row)
    need(len(by_body) == manifest['unique_body_count'] == 236, 'whole unique body population')
    need(sum(v['content']['bytes'] for v in by_body.values()) == manifest['unique_body_bytes'] == 166700971, 'whole unique byte population')
    need(len(index['parts']) == 31, 'all 31 transport pages')
    joined = bytearray()
    for n, row in enumerate(index['parts']):
        name = 'parts/part-%04d.json' % n
        need(row['path'] == name and row['index'] == n and row['offset'] == len(joined), 'ordered exact transport')
        pb = read_regular(args.frozen / name)
        need(pin(pb) == row['content'], 'whole page identity')
        part = json.loads(pb)
        need(part['schema'] == 'heptatorch.lossless-base64-transport.v1' and part['index'] == n and part['offset'] == len(joined), 'page internal identity')
        decoded = base64.b64decode(part['base64'], validate=True)
        need(pin(decoded) == part['decoded'] == row['decoded'], 'whole decoded page identity')
        joined.extend(decoded)
    raw = bytes(joined)
    del joined
    ap = fixed(raw, ARCHIVE_PIN)
    need(ap == index['archive'], 'original archive join')
    need(raw[-22:-18] == b'PK\x05\x06', 'exact final EOCD')
    end = struct.unpack_from('<4s4H2LH', raw, len(raw) - 22)
    need(end[1:3] == (0, 0) and end[3] == end[4] == 237 and end[7] == 0, 'single disk whole central directory')
    central_bytes, central_at = end[5], end[6]
    need(central_at + central_bytes == len(raw) - 22, 'no trailing archive material')
    decoded_pins, ordered = {}, []
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        infos = z.infolist()
        need(len(infos) == 237 and len(set(z.namelist())) == 237, 'all 237 ZIP members')
        need(set(z.namelist()) == set(by_body) | {'MANIFEST.json'}, 'exact member names')
        need(z.start_dir == central_at, 'whole ZIP central location')
        previous_end = 0
        for info in infos:
            off = info.header_offset
            need(off == previous_end, 'contiguous original local members')
            header = struct.unpack_from('<4s5H3L2H', raw, off)
            need(header[0] == b'PK\x03\x04' and header[2] == 0 and header[3] == zipfile.ZIP_DEFLATED, 'unambiguous deflate member')
            need(header[6:9] == (info.CRC, info.compress_size, info.file_size), 'local central sizes and CRC')
            nl, el = header[9:11]
            need(el == 0 and raw[off + 30:off + 30 + nl].decode('utf-8') == info.filename, 'exact local name')
            at = off + 30 + nl + el
            previous_end = at + info.compress_size
            need(previous_end <= central_at and info.file_size <= 67108864, 'member extent and bound')
            d = zlib.decompressobj(-15)
            body = d.decompress(raw[at:previous_end], info.file_size + 1) + d.flush()
            need(d.eof and not d.unused_data and not d.unconsumed_tail, 'raw DEFLATE exact EOF')
            need(len(body) == info.file_size and (zlib.crc32(body) & 0xffffffff) == info.CRC, 'whole member CRC and size')
            need(z.read(info) == body, 'independent ZIP reader agreement')
            bp = pin(body)
            if info.filename == 'MANIFEST.json':
                need(body == mb, 'whole original manifest equality')
            else:
                need(bp == by_body[info.filename]['content'], 'whole member SHA256 and Git')
            decoded_pins[info.filename] = bp
            ordered.append(info.filename)
        need(previous_end == central_at, 'all local data consumed')
        need(all(decoded_pins[r['body']] == r['content'] for r in rows), 'complete 931 entity logical reconstruction')
        written = 0
        if args.output is not None:
            need(args.output.is_absolute() and not args.output.exists(), 'fresh absolute restoration root')
            args.output.mkdir(parents=False, mode=0o700)
            fs = os.statvfs(args.output)
            need(fs.f_bavail * fs.f_frsize >= manifest['complete_original_bytes'] + 16777216, 'space for full reconstruction')
            for name, body_roles in by_body.items():
                body = z.read(name)
                need(pin(body) == body_roles['content'], 'restoration reread')
                for row in body_roles['roles']:
                    target = args.output.joinpath(*relative(row['path']).parts)
                    target.parent.mkdir(parents=True, exist_ok=True)
                    with target.open('xb') as f:
                        need(f.write(body) == len(body), 'complete restored write')
                    os.chmod(target, int(row['physical_decimal'][2]) & 0o777)
                    mt = int(row['physical_decimal'][7])
                    os.utime(target, ns=(mt, mt))
                    need(pin(read_regular(target)) == row['content'], 'complete restored body readback')
                    need(target.stat().st_mtime_ns == mt and (target.stat().st_mode & 0o777) == (int(row['physical_decimal'][2]) & 0o777), 'restored mode and mtime')
                    written += 1
            need(written == 931, 'all restored entities')
    elapsed, used = time.monotonic() - start, time.process_time() - cpu
    need(elapsed <= 90 and used <= 60, 'original custody reader envelope')
    report = dict(schema='heptatorch.complete-three-native-custody.restore.v1', status='PASS', archive=ap, index=pin(ib), manifest=pin(mb), transport_pages=31, ZIP_members=237, unique_body_count=236, unique_body_bytes=166700971, complete_original_files=931, complete_original_bytes=337812818, all_local_central_CRC_raw_DEFLATE_EOF_SHA256_Git_pass=True, all_931_original_logical_entities_reconstructed=True, filesystem_restoration_requested=args.output is not None, filesystem_restored_files=written, physical_identities_are_historical_only=True, new_native_VM_Torch_execution=False, hard_resource_qualification=False, limits=dict(CPU=60, alarm=90, AS=536870912, largest_output_file=67108864), CPU_seconds=used, wall_seconds=elapsed)
    rb = (json.dumps(report, indent=2, sort_keys=True, allow_nan=False) + '\n').encode()
    args.report.parent.mkdir(parents=True, exist_ok=True)
    with args.report.open('xb') as f:
        need(f.write(rb) == len(rb), 'whole report write')
    need(args.report.read_bytes() == rb, 'whole report readback')
    print(json.dumps(report, sort_keys=True), flush=True)


if __name__ == '__main__':
    main()
