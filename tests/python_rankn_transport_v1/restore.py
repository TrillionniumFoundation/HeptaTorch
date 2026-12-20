"""Restore every original client record, without executing archived code."""
from pathlib import Path, PurePosixPath
import argparse, base64, hashlib, io, json, os, tarfile, zlib
ROOT = Path(__file__).resolve().parent

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--index', type=Path, default=ROOT/'evidence/actual-cold-v1/archive-index.json')
    parser.add_argument('--index-sha256', required=True)
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    raw_index = args.index.read_bytes()
    assert pin(raw_index)['sha256'] == args.index_sha256
    index = json.loads(raw_index)
    assert index['schema'] == 'heptatorch.python.rankn.complete-records.v1'
    compressed = bytearray()
    for part in index['parts']:
        name = PurePosixPath(part['path'])
        assert len(name.parts) == 1 and name.name not in ('', '.', '..')
        raw = (args.index.parent/name).read_bytes()
        assert pin(raw) == {k:part[k] for k in ('bytes', 'sha256')}
        compressed.extend(base64.b64decode(raw.rstrip(b'\n'), validate=True))
    assert pin(compressed) == index['archive']
    decoder = zlib.decompressobj(31)
    raw_tar = decoder.decompress(compressed) + decoder.flush()
    assert decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail
    if args.output is not None:
        args.output.mkdir(parents=True, exist_ok=False)
    paths, whole_bytes = set(), 0
    with tarfile.open(fileobj=io.BytesIO(raw_tar), mode='r:') as tf:
        for member, expected in zip(tf, index['members'], strict=True):
            name = PurePosixPath(member.name)
            assert not name.is_absolute() and '..' not in name.parts and name.parts
            assert member.name == expected['path'] and member.isfile() and member.mode == expected['mode']
            assert member.name not in paths
            raw = tf.extractfile(member).read()
            assert pin(raw) == {k:expected[k] for k in ('bytes', 'sha256')}
            if args.output is not None:
                target = args.output.joinpath(*name.parts)
                target.parent.mkdir(parents=True, exist_ok=True)
                with target.open('xb') as f:
                    f.write(raw)
                os.chmod(target, member.mode)
                assert pin(target.read_bytes()) == pin(raw)
                assert target.stat().st_mode & 0o7777 == member.mode
            paths.add(member.name)
            whole_bytes += len(raw)
    assert len(paths) == index['original_members'] and whole_bytes == index['original_bytes']
    result = dict(status='PASS_COMPLETE_CLIENT_ORIGINALS', files=len(paths), bytes=whole_bytes,
                  complete_gzip_crc_eof=True, all_modes_verified=True,
                  archive=index['archive'], index=pin(raw_index),
                  written_and_whole_readback=args.output is not None,
                  archived_code_executed=False, original_physical_qualification_transferred=False)
    if args.output is not None:
        (args.output/'restoration.json').write_text(json.dumps(result, sort_keys=True, indent=2)+'\n')
    print(json.dumps(result, sort_keys=True))

if __name__ == '__main__':
    main()
