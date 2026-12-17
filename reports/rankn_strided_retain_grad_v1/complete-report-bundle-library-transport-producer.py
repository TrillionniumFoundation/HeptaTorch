#!/usr/bin/env python3
"""Verify all version-pinned transport chunks and recover the exact report bundle."""
import hashlib
import json
from pathlib import Path
import stat
import zlib

ROOT = Path(__file__).resolve().parent
SIZE = 27328201
PACKED_SHA = '0a56781eba7587592fb17d7095afbb0a5eb99e930dae1b33b3b7f3e1b4e06ddc'
RAW_SIZE = 36101176
RAW_SHA = '59853f89b2b3703898a60a88f980f35b6426718344806d962babe9cfb7507bd0'
VERSION = '2067:43726433:27328201:1797434605623121215:1797434605623121215'
NAME = 'HeptaTorch_Retained2478_Complete_Reports_20261215.json'


def fact(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def main():
    part = ROOT / 'transfer.gz.part'
    before = part.lstat()
    assert stat.S_ISREG(before.st_mode) and not part.is_symlink() and before.st_nlink == 1
    packed = part.read_bytes()
    assert fact(packed) == dict(bytes=SIZE, sha256=PACKED_SHA)
    n = (SIZE + 65535) // 65536
    expected = {'chunk-%04d.json' % i for i in range(n)}
    assert {p.name for p in (ROOT / 'chunks').iterdir()} == expected
    receipts = {}
    for i in range(n):
        path = ROOT / 'chunks' / ('chunk-%04d.json' % i)
        assert path.is_file() and not path.is_symlink()
        raw = path.read_bytes()
        row = json.loads(raw)
        offset = i * 65536
        chunk = packed[offset:min(offset + 65536, SIZE)]
        assert row == dict(index=i, offset=offset, version=VERSION, **fact(chunk))
        receipts[path.name] = fact(raw)
    decoder = zlib.decompressobj(31)
    raw = decoder.decompress(packed, RAW_SIZE + 1) + decoder.flush()
    assert decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail
    assert fact(raw) == dict(bytes=RAW_SIZE, sha256=RAW_SHA)
    target = ROOT / NAME
    with target.open('xb') as stream:
        stream.write(raw)
    assert target.read_bytes() == raw and part.read_bytes() == packed
    after = part.lstat()
    assert (before.st_dev, before.st_ino, before.st_size, before.st_mtime_ns, before.st_ctime_ns) == (
        after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns, after.st_ctime_ns)
    value = dict(status='PASS_COMPLETE_VERSION_PINNED_417_CHUNKS_AND_ORIGINAL_REPORT_BUNDLE',
        original_remote='/data/heptatorch-26f138-recovery/native_gap/retained2478-complete-report-bundle-xz-v1/bundle.json',
        compressed_transport=fact(packed), original_bundle=fact(raw), destination=str(target),
        remote_transport_version=VERSION, complete_chunks=n, chunk_receipts=receipts,
        complete_gzip_crc_and_eof=True, Library_saved=False)
    with (ROOT / 'transport-verification.json').open('x') as stream:
        json.dump(value, stream, sort_keys=True, indent=2)
        stream.write('\n')
    print(json.dumps({key: value[key] for key in ('status', 'destination', 'original_bundle', 'complete_chunks')}))


if __name__ == '__main__':
    main()
