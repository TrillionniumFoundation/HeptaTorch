#!/usr/bin/env python3
"""Complete content-addressed archival for conditional owner source evidence."""
import hashlib
import io
import json
import lzma
import os
from pathlib import Path, PurePosixPath
import stat
import tarfile
import time


def need(value, message):
    if not value:
        raise ValueError('owner source capsule: ' + message)


def enc(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def identity(s):
    return [s.st_dev, s.st_ino, s.st_mode, s.st_nlink, s.st_size, s.st_mtime_ns, s.st_ctime_ns]


def relative(name):
    p = PurePosixPath(name)
    need(name and not p.is_absolute() and '..' not in p.parts and p.as_posix() == name,
         'closed relative path')
    return name


def read(path):
    path = Path(path)
    need(path.is_absolute() and path.resolve(strict=True) == path, 'canonical original')
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, 'ordinary single-link original')
    raw = path.read_bytes()
    need(identity(path.lstat()) == identity(before), 'stable complete original')
    return raw, dict(original_path=str(path), **pin(raw), mode=stat.S_IMODE(before.st_mode),
                     physical=identity(before))


def save(path, raw, mode=0o644):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as f:
        f.write(raw)
        f.flush()
        os.fsync(f.fileno())
    path.chmod(mode)
    back, row = read(path)
    need(back == raw and row['mode'] == mode, 'whole saved bytes and mode')


def pack(root, output, role):
    root = Path(root).resolve(strict=True)
    output = Path(output).absolute()
    need(not output.exists() and output.resolve() == output and not output.is_relative_to(root),
         'fresh separate archive directory')
    output.mkdir(parents=True)
    started = time.monotonic()
    rows = []
    cas = {}
    for p in sorted(root.rglob('*')):
        need(not p.is_symlink(), 'no links in original closure')
        if p.is_dir():
            continue
        raw, row = read(p)
        row['path'] = relative(p.relative_to(root).as_posix())
        rows.append(row)
        cas.setdefault(row['sha256'], p)
    need(rows, 'nonempty complete original population')
    manifest = dict(schema='heptatorch.ng3951.owner-memory.complete-originals.v1', role=role,
        files=rows, logical_files=len(rows), logical_bytes=sum(r['bytes'] for r in rows),
        unique_blobs=len(cas), descriptor_kind_invariant_proved=False,
        full_source33_admission='HOLD', whole_original35_qualified=False,
        native_executed=False, numerical_expectations_modified=False)
    manifest_raw = enc(manifest)
    save(output / 'manifest.json', manifest_raw)
    archive = output / 'complete-originals.tar.xz'
    with lzma.open(archive, 'wb', format=lzma.FORMAT_XZ, check=lzma.CHECK_CRC64, preset=1) as z:
        with tarfile.open(fileobj=z, mode='w|') as tar:
            for name, raw in [('manifest.json', manifest_raw)]:
                member = tarfile.TarInfo(name)
                member.size, member.mode, member.uid, member.gid, member.mtime = len(raw), 0o644, 0, 0, 0
                tar.addfile(member, io.BytesIO(raw))
            for digest, p in sorted(cas.items()):
                raw, _ = read(p)
                need(hashlib.sha256(raw).hexdigest() == digest, 'complete original CAS at sealing')
                member = tarfile.TarInfo('blobs/' + digest)
                member.size, member.mode, member.uid, member.gid, member.mtime = len(raw), 0o644, 0, 0, 0
                tar.addfile(member, io.BytesIO(raw))
    archive.chmod(0o644)
    expected_names = {'manifest.json'} | {'blobs/' + d for d in cas}
    found = set()
    with lzma.LZMAFile(archive) as z, tarfile.open(fileobj=z, mode='r|') as tar:
        for member in tar:
            need(member.name in expected_names and member.name not in found and member.isfile()
                 and member.mode == 0o644 and member.uid == member.gid == 0,
                 'ordinary closed archive member')
            raw = tar.extractfile(member).read()
            need(len(raw) == member.size, 'complete archive member')
            if member.name == 'manifest.json':
                need(raw == manifest_raw, 'whole archived manifest')
            else:
                digest = member.name[6:]
                need(hashlib.sha256(raw).hexdigest() == digest and raw == read(cas[digest])[0],
                     'whole original/CAS/archive equality')
            found.add(member.name)
    need(found == expected_names, 'all archive members read back')
    for row in rows:
        _, current = read(row['original_path'])
        need(all(current[k] == row[k] for k in ('bytes', 'sha256', 'mode', 'physical')),
             'entire original closure physically unchanged through sealing')
    archive_raw, _ = read(archive)
    decoder = lzma.LZMADecompressor(format=lzma.FORMAT_XZ)
    raw_digest = hashlib.sha256()
    raw_bytes = 0
    first = True
    while True:
        block = decoder.decompress(archive_raw if first else b'', max_length=1048576)
        first = False
        raw_digest.update(block)
        raw_bytes += len(block)
        if decoder.eof or decoder.needs_input:
            break
    need(decoder.eof and not decoder.unused_data and decoder.check == lzma.CHECK_CRC64,
         'complete one-stream CRC64 archive including tar padding')
    proof = dict(schema='heptatorch.ng3951.owner-memory.complete-archive-readback.v1',
        status='PASS_COMPLETE_ORIGINAL_BYTES_MODES_CAS_AND_UNCHANGED_INPUTS', role=role,
        archive=pin(archive_raw), manifest=pin(manifest_raw),
        raw_tar=dict(bytes=raw_bytes, sha256=raw_digest.hexdigest()),
        logical_files=len(rows), logical_bytes=manifest['logical_bytes'], unique_blobs=len(cas),
        complete_member_readback=True, all_original_physical_identities_unchanged=True,
        native_executed=False, descriptor_kind_invariant_proved=False,
        full_source33_admission='HOLD', whole_original35_qualified=False,
        elapsed_seconds=time.monotonic() - started)
    save(output / 'readback.json', enc(proof))
    return proof
