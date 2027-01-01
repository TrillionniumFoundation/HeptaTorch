#!/usr/bin/env python3
"""Restore the complete original Mac evidence archive from immutable Git parts."""
import argparse
import base64
import hashlib
import io
import json
import lzma
from pathlib import Path, PurePosixPath
import tarfile
import zlib

TRANSPORT = {'bytes': 6891, 'sha256': 'f246036132c1332309fa900a135ab45d93ab549697e7d80571df0f5e930f2e03'}

def pin(body):
    return dict(bytes=len(body), sha256=hashlib.sha256(body).hexdigest())

def read(path, want):
    body = path.read_bytes()
    assert pin(body) == {key: want[key] for key in ('bytes', 'sha256')}, 'whole immutable input'
    return body

def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parent)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    manifest = json.loads(read(args.root / 'TRANSPORT.json', TRANSPORT))
    index = json.loads(read(args.root / 'INDEX.json', manifest['index']))
    assert manifest['part_count'] == len(manifest['parts']) == 14
    parts, offset = [], 0
    for number, row in enumerate(manifest['parts']):
        assert row['name'] == 'part-%03d.json' % number and row['index'] == number
        raw = read(args.root / 'transport' / row['name'], row)
        assert hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest() == row['sha']
        value = json.loads(raw)
        body = base64.b64decode(value['data_base64'], validate=True)
        assert base64.b64encode(body).decode() == value['data_base64']
        assert value['index'] == number and value['offset'] == row['offset'] == offset
        assert value['next_offset'] == row['next_offset'] == offset + len(body)
        assert pin(body) == value['part'] == row['decoded'] and value['archive'] == manifest['archive']
        parts.append(body)
        offset += len(body)
    archive = b''.join(parts)
    assert pin(archive) == manifest['archive'] == index['archive'] and offset == len(archive)
    decoder = lzma.LZMADecompressor()
    unpacked = decoder.decompress(archive, max_length=134217729)
    assert len(unpacked) <= 134217728 and decoder.eof and not decoder.unused_data, 'complete single XZ stream'
    expected = {row['name']: row for row in index['members']}
    assert len(expected) == index['member_count'] == 422
    seen, gzip_files, decoded_gzip_bytes = set(), 0, 0
    with tarfile.open(fileobj=io.BytesIO(unpacked), mode='r:') as container:
        for member in container:
            name = member.name
            path = PurePosixPath(name)
            assert str(path) == name and not path.is_absolute() and '..' not in path.parts
            assert member.isfile() and name not in seen and name in expected
            seen.add(name)
            body = container.extractfile(member).read()
            assert pin(body) == {key: expected[name][key] for key in ('bytes', 'sha256')}
            if name.endswith('.gz'):
                d = zlib.decompressobj(31)
                pending = body
                count = 0
                while pending:
                    block = d.decompress(pending, 65536)
                    count += len(block)
                    assert count <= 380239459
                    pending = d.unconsumed_tail
                tail = d.flush()
                count += len(tail)
                assert d.eof and not d.unused_data and not d.unconsumed_tail, 'one complete gzip CRC/ISIZE/EOF'
                gzip_files += 1
                decoded_gzip_bytes += count
    assert seen == set(expected)
    assert gzip_files == index['original_gzip_files'] == 411
    assert decoded_gzip_bytes == index['decoded_gzip_bytes'] == 380239459
    with args.output.open('xb') as out:
        out.write(archive)
    assert pin(args.output.read_bytes()) == manifest['archive']
    print(json.dumps(dict(status='PASS_COMPLETE_ORIGINAL_ARCHIVE_RESTORED_AND_READ', archive=manifest['archive'], members=len(seen), gzip_files=gzip_files, decoded_gzip_bytes=decoded_gzip_bytes, all_Git_parts_whole_read=True, complete_single_XZ=True, all_tar_members_whole_read=True, all_gzip_CRC_ISIZE_EOF=True, model_executed=False, native_executed=False, runtime_qualified=False), sort_keys=True))

if __name__ == '__main__':
    main()
