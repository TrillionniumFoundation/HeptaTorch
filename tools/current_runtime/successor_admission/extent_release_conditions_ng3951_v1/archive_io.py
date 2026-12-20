#!/usr/bin/env python3
"""Shared complete-original archive decoder; no proof runner is executed by import."""
import argparse
import base64
import hashlib
import importlib.util
import json
import lzma
import os
from pathlib import Path, PurePosixPath
import stat
import subprocess
import sys
import tarfile
import time
import traceback


def need(value, message):
    if not value:
        raise ValueError('owner portable recovery: ' + message)


def enc(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()


def pin(value):
    return dict(bytes=len(value), sha256=hashlib.sha256(value).hexdigest())


def identity(s):
    return [s.st_dev, s.st_ino, s.st_mode, s.st_nlink, s.st_size, s.st_mtime_ns, s.st_ctime_ns]


def relative(name):
    p = PurePosixPath(name)
    need(name and not p.is_absolute() and '..' not in p.parts and p.as_posix() == name,
         'canonical relative package path')
    return name


def read(path):
    before = path.lstat()
    need(path.resolve(strict=True) == path and stat.S_ISREG(before.st_mode)
         and before.st_nlink == 1, 'canonical ordinary single-link file')
    value = path.read_bytes()
    need(identity(path.lstat()) == identity(before), 'complete stable read')
    return value


def save(path, value, mode=0o644):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as f:
        f.write(value)
        f.flush()
        os.fsync(f.fileno())
    path.chmod(mode)
    need(read(path) == value and stat.S_IMODE(path.stat().st_mode) == mode,
         'whole saved bytes and mode')


def load_module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def restore_archive(package, row, output):
    index_raw = read(package / relative(row['path']))
    need(pin(index_raw) == row['pin'], 'complete pinned archive index')
    index = json.loads(index_raw)
    name = relative(index['name'])
    need('/' not in name and name == row['name'], 'exact archive namespace')
    archive = output / 'transport' / (name + '.tar.xz')
    archive.parent.mkdir(parents=True, exist_ok=True)
    offset, digest = 0, hashlib.sha256()
    with archive.open('xb') as destination:
        for part in index['parts']:
            encoded = read(package / relative(part['path']))
            need(pin(encoded) == {k: part[k] for k in ('bytes', 'sha256')}
                 and encoded.endswith(b'\n') and encoded.count(b'\n') == 1
                 and part['offset'] == offset, 'complete contiguous encoded transport')
            value = base64.b64decode(encoded[:-1], validate=True)
            need(pin(value) == dict(bytes=part['raw_bytes'], sha256=part['raw_sha256'])
                 and base64.b64encode(value) + b'\n' == encoded, 'complete canonical decoded transport')
            destination.write(value)
            digest.update(value)
            offset += len(value)
        destination.flush()
        os.fsync(destination.fileno())
    archive.chmod(0o644)
    need(dict(bytes=offset, sha256=digest.hexdigest()) == index['archive'], 'complete compressed archive')
    decoder = lzma.LZMADecompressor(format=lzma.FORMAT_XZ)
    digest, length = hashlib.sha256(), 0
    with archive.open('rb') as source:
        while not decoder.eof:
            chunk = source.read(65536) if decoder.needs_input else b''
            need(chunk or not decoder.needs_input, 'complete XZ stream')
            block = decoder.decompress(chunk, max_length=1048576)
            digest.update(block)
            length += len(block)
            need(length <= index['raw_tar']['bytes'], 'closed expanded archive size')
        need(not decoder.unused_data and not source.read(1)
             and decoder.check == lzma.CHECK_CRC64, 'single complete CRC64 stream')
    need(dict(bytes=length, sha256=digest.hexdigest()) == index['raw_tar'], 'complete raw tar including padding')
    manifest_raw = read(package / relative(index['manifest_path']))
    need(pin(manifest_raw) == index['manifest'], 'complete pinned original manifest')
    manifest = json.loads(manifest_raw)
    files = manifest['files']
    need(len(files) == index['logical_files'] == manifest['logical_files']
         and sum(x['bytes'] for x in files) == index['logical_bytes'] == manifest['logical_bytes']
         and len({x['path'] for x in files}) == len(files), 'entire logical original population')
    targets = {}
    for item in files:
        relative(item['path'])
        need(item['mode'] in (0o600, 0o644, 0o700, 0o755)
             and item['bytes'] >= 0 and len(item['physical']) == 7
             and item['physical'][3] == 1, 'recorded ordinary original identity')
        targets.setdefault(item['sha256'], []).append(item)
    need(len(targets) == manifest['unique_blobs'] == index['unique_blobs'], 'complete unique CAS population')
    wanted = {'manifest.json'} | {'blobs/' + x for x in targets}
    seen, ledger = set(), []
    root = output / 'restored' / name
    root.mkdir(parents=True, exist_ok=False)
    with lzma.LZMAFile(archive) as compressed, tarfile.open(fileobj=compressed, mode='r|') as tar:
        for member in tar:
            need(member.name in wanted and member.name not in seen and member.isfile()
                 and member.mode == 0o644 and member.uid == member.gid == 0
                 and member.mtime == 0 and not member.linkname and not member.pax_headers,
                 'closed ordinary deterministic archive member')
            value = tar.extractfile(member).read()
            need(len(value) == member.size, 'complete original CAS member')
            if member.name == 'manifest.json':
                need(value == manifest_raw, 'archived manifest byte equality')
            else:
                digest = member.name[6:]
                need(hashlib.sha256(value).hexdigest() == digest, 'whole member CAS content')
                for item in targets[digest]:
                    need(pin(value) == {k: item[k] for k in ('bytes', 'sha256')}, 'every original content pin')
                    destination = root / item['path']
                    save(destination, value, item['mode'])
                    ledger.append(dict(path=item['path'], original_path=item['original_path'],
                        bytes=item['bytes'], sha256=item['sha256'], mode=item['mode'],
                        original_physical=item['physical'], restored_path=str(destination),
                        restored_physical=identity(destination.lstat()), restored_identity_is_new=True))
            seen.add(member.name)
    need(seen == wanted and len(ledger) == len(files), 'all CAS and logical originals restored')
    for item in ledger:
        path = Path(item['restored_path'])
        need(pin(read(path)) == {k: item[k] for k in ('bytes', 'sha256')}
             and identity(path.lstat()) == item['restored_physical'], 'all restored bytes modes and new identities')
    readback = json.loads(read(package / relative(index['readback_path'])))
    need(readback['status'] == 'PASS_COMPLETE_ORIGINAL_BYTES_MODES_CAS_AND_UNCHANGED_INPUTS'
         and readback['archive'] == index['archive'] and readback['manifest'] == index['manifest']
         and readback['raw_tar'] == index['raw_tar']
         and readback['logical_files'] == len(files), 'retained whole archive sealing proof')
    ledger_raw = enc(sorted(ledger, key=lambda x: x['path']))
    save(output / 'ledgers' / (name + '.json'), ledger_raw)
    return dict(name=name, status='PASS_ALL_ORIGINAL_BYTES_MODES_CAS_AND_NEW_IDENTITIES',
                archive=index['archive'], raw_tar=index['raw_tar'], manifest=index['manifest'],
                logical_files=len(files), logical_bytes=index['logical_bytes'], unique_blobs=len(targets),
                restored_root=str(root), ledger=pin(ledger_raw), original_physical_qualification_transferred=False)

