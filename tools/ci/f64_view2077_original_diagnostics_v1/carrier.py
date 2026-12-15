#!/usr/bin/env python3
"""Lossless bounded carrier for original evidence bytes. No archived file executes."""
import argparse
import hashlib
import json
import lzma
import os
from pathlib import Path
import stat
import struct

MAGIC = b'HTF64E01'
CHUNK = 262144
MAX_HEADER = 1048576
MAX_ROLES = 512
MAX_BODY = 201326592
MAX_COMPRESSED = 67108864

def need(value, message):
    if not value:
        raise ValueError(message)

def unique(items):
    value = {}
    for key, item in items:
        need(key not in value, 'unique JSON key')
        value[key] = item
    return value

def canonical(value):
    return (json.dumps(value, sort_keys=True, ensure_ascii=True,
        separators=(',', ':'), allow_nan=False) + '\n').encode('ascii')

def physical(st):
    return (st.st_dev, st.st_ino, st.st_mode, st.st_nlink, st.st_size,
        st.st_uid, st.st_gid, st.st_mtime_ns, st.st_ctime_ns)

def exclusive(path):
    return os.fdopen(os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
        0o600), 'wb', buffering=0)

def pin(path, limit=MAX_BODY):
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and before.st_size <= limit,
        'bounded ordinary single-link carrier input')
    h = hashlib.sha256()
    total = 0
    with os.fdopen(os.open(path, os.O_RDONLY | os.O_NOFOLLOW), 'rb', buffering=0) as source:
        need(physical(os.fstat(source.fileno())) == physical(before), 'stable carrier open')
        while True:
            block = source.read(CHUNK)
            if not block:
                break
            h.update(block)
            total += len(block)
        need(physical(os.fstat(source.fileno())) == physical(before), 'stable carrier EOF')
    need(physical(path.lstat()) == physical(before) and total == before.st_size,
        'stable whole carrier input')
    return {'bytes': total, 'sha256': h.hexdigest()}

def validate_manifest(rows):
    need(type(rows) is list and 1 <= len(rows) <= MAX_ROLES, 'bounded complete role count')
    names = []
    total = 0
    for row in rows:
        need(type(row) is dict and set(row) == {'role', 'bytes', 'sha256'}, 'exact role fields')
        name = row['role']
        need(type(name) is str and 0 < len(name.encode('utf-8')) <= 4096
            and '\0' not in name and not name.startswith('/')
            and not any(x in ('', '.', '..') for x in name.split('/')), 'literal relative role')
        need(type(row['bytes']) is int and 0 <= row['bytes'] <= MAX_BODY, 'bounded role bytes')
        digest = row['sha256']
        need(type(digest) is str and len(digest) == 64
            and all(c in '0123456789abcdef' for c in digest), 'complete role SHA256')
        total += row['bytes']
        names.append(name)
    need(names == sorted(set(names)) and total <= MAX_BODY, 'unique sorted bounded roles')
    return total

def encode_roles(roles, target):
    rows = [dict(role=name, **pin(path)) for name, path in sorted(roles.items())]
    body_bytes = validate_manifest(rows)
    header = canonical(rows)
    need(len(header) <= MAX_HEADER, 'bounded complete carrier header')
    encoder = lzma.LZMACompressor(format=lzma.FORMAT_XZ, check=lzma.CHECK_CRC64, preset=1)
    h = hashlib.sha256()
    compressed = 0
    uncompressed = 0
    with exclusive(target) as destination:
        def output(raw):
            nonlocal compressed
            need(compressed + len(raw) <= MAX_COMPRESSED, 'compressed cap before write')
            destination.write(raw)
            h.update(raw)
            compressed += len(raw)
        def feed(raw):
            nonlocal uncompressed
            need(uncompressed + len(raw) <= 16 + MAX_HEADER + MAX_BODY,
                'uncompressed carrier cap before compression')
            output(encoder.compress(raw))
            uncompressed += len(raw)
        feed(MAGIC + struct.pack('<Q', len(header)))
        feed(header)
        for row in rows:
            path = roles[row['role']]
            before = physical(path.lstat())
            digest = hashlib.sha256()
            total = 0
            with os.fdopen(os.open(path, os.O_RDONLY | os.O_NOFOLLOW), 'rb', buffering=0) as source:
                need(physical(os.fstat(source.fileno())) == before, 'stable role carrier open')
                while True:
                    raw = source.read(CHUNK)
                    if not raw:
                        break
                    need(total + len(raw) <= row['bytes'], 'exact role extent before encoding')
                    digest.update(raw)
                    total += len(raw)
                    feed(raw)
                need(physical(os.fstat(source.fileno())) == before, 'stable role carrier EOF')
            need(physical(path.lstat()) == before and total == row['bytes']
                and digest.hexdigest() == row['sha256'], 'complete unchanged role carrier')
        output(encoder.flush())
        os.fsync(destination.fileno())
    need(uncompressed == 16 + len(header) + body_bytes, 'exact carrier length')
    compressed_pin = {'bytes': compressed, 'sha256': h.hexdigest()}
    need(pin(target, MAX_COMPRESSED) == compressed_pin, 'whole carrier file readback')
    return {'schema': 'heptatorch.f64.original-evidence-carrier.v1',
        'compressed': compressed_pin, 'uncompressed_bytes': uncompressed,
        'header_bytes': len(header), 'roles': rows}

class BoundedXZ:
    def __init__(self, source):
        self.source = source
        self.decoder = lzma.LZMADecompressor(format=lzma.FORMAT_XZ, memlimit=33554432)
        self.total = 0
        self.finished = False
    def read(self, count):
        need(type(count) is int and 0 < count <= CHUNK, 'bounded decoder request')
        if self.finished:
            return b''
        pieces = []
        length = 0
        while length < count:
            if self.decoder.eof:
                need(not self.decoder.unused_data and self.source.read(1) == b'',
                    'single XZ stream and complete compressed EOF')
                self.finished = True
                break
            if self.decoder.needs_input:
                raw = self.source.read(CHUNK)
                need(raw, 'complete compressed carrier')
            else:
                raw = b''
            part = self.decoder.decompress(raw, max_length=count-length)
            need(self.total + len(part) <= 16 + MAX_HEADER + MAX_BODY,
                'decoded hard cap before append or parser')
            self.total += len(part)
            pieces.append(part)
            length += len(part)
        return b''.join(pieces)

def exact(source, size):
    need(type(size) is int and 0 <= size <= MAX_HEADER, 'bounded exact carrier extent')
    parts = []
    left = size
    while left:
        raw = source.read(min(CHUNK, left))
        need(raw and len(raw) <= left, 'complete carrier extent')
        parts.append(raw)
        left -= len(raw)
    return b''.join(parts)

def decode_roles(path, expected, output=None):
    need(pin(path, MAX_COMPRESSED) == expected, 'exact compressed carrier identity')
    before = physical(path.lstat())
    if output is not None:
        output.mkdir(mode=0o700)
    observed = []
    with os.fdopen(os.open(path, os.O_RDONLY | os.O_NOFOLLOW), 'rb', buffering=0) as source:
        need(physical(os.fstat(source.fileno())) == before, 'stable compressed open')
        stream = BoundedXZ(source)
        prefix = exact(stream, 16)
        need(prefix[:8] == MAGIC, 'fixed carrier format')
        header_size = struct.unpack('<Q', prefix[8:])[0]
        need(0 < header_size <= MAX_HEADER, 'header cap before JSON parser')
        header = exact(stream, header_size)
        rows = json.loads(header, object_pairs_hook=unique,
            parse_constant=lambda x: (_ for _ in ()).throw(ValueError('nonfinite JSON')))
        body_bytes = validate_manifest(rows)
        need(canonical(rows) == header, 'canonical complete carrier header')
        for index, row in enumerate(rows):
            name = '%04d.bin' % index
            target = exclusive(output / name) if output is not None else None
            total = 0
            digest = hashlib.sha256()
            try:
                while total < row['bytes']:
                    raw = exact(stream, min(CHUNK, row['bytes']-total))
                    total += len(raw)
                    digest.update(raw)
                    if target is not None:
                        target.write(raw)
                if target is not None:
                    os.fsync(target.fileno())
            finally:
                if target is not None:
                    target.close()
            need(total == row['bytes'] and digest.hexdigest() == row['sha256'],
                'full original role SHA256')
            observed.append(dict(row, body_file=name))
        need(stream.read(1) == b'' and stream.finished
            and stream.total == 16 + header_size + body_bytes, 'full decoded carrier EOF')
        need(physical(os.fstat(source.fileno())) == before, 'stable compressed EOF')
    need(physical(path.lstat()) == before, 'stable compressed path')
    result = {'schema': 'heptatorch.f64.original-evidence-carrier-replay.v1',
        'status': 'PASS_COMPLETE_ORIGINAL_BYTES', 'compressed': expected,
        'uncompressed_bytes': 16 + header_size + body_bytes, 'roles': observed,
        'product_execution': False}
    if output is not None:
        with exclusive(output / 'roles.json') as target:
            target.write(canonical(result))
            os.fsync(target.fileno())
    return result

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--carrier', type=Path, required=True)
    parser.add_argument('--bytes', type=int, required=True)
    parser.add_argument('--sha256', required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    result = decode_roles(args.carrier, {'bytes': args.bytes, 'sha256': args.sha256}, args.output)
    print(canonical(result).decode('ascii'), end='')

if __name__ == '__main__':
    main()
