"""Verify or restore the complete shape API execution originals."""
from pathlib import Path, PurePosixPath
import argparse, base64, hashlib, io, json, os, tarfile

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    root = Path(__file__).resolve().parent
    transport = json.loads((root / 'transport.json').read_bytes())
    index = json.loads((root / 'archive-index.json').read_bytes())
    parts = []
    for row in transport['parts']:
        path = PurePosixPath(row['path'])
        assert not path.is_absolute() and '..' not in path.parts
        raw = (root / path).read_bytes()
        assert pin(raw) == {k: row[k] for k in ('bytes', 'sha256')}
        parts.append(base64.b64decode(raw.strip(), validate=True))
    archive = b''.join(parts)
    assert pin(archive) == transport['archive'] == index['archive']
    expected = {row['path']: row for row in index['members']}
    assert len(expected) == len(index['members'])
    if args.output:
        args.output.mkdir(parents=True, exist_ok=False)
    seen = set()
    with tarfile.open(fileobj=io.BytesIO(archive), mode='r:gz') as tar:
        for member in tar:
            path = PurePosixPath(member.name)
            assert member.isfile() and member.name in expected and member.name not in seen
            assert not path.is_absolute() and '..' not in path.parts
            row = expected[member.name]
            raw = tar.extractfile(member).read()
            assert pin(raw) == {k: row[k] for k in ('bytes', 'sha256')}
            assert member.mode == row['mode']
            if args.output:
                target = args.output / path
                target.parent.mkdir(parents=True, exist_ok=True)
                with target.open('xb') as out:
                    out.write(raw)
                os.chmod(target, member.mode)
                assert target.read_bytes() == raw
            seen.add(member.name)
    assert seen == set(expected)
    print(json.dumps(dict(status='PASS_COMPLETE_ORIGINALS', files=len(seen),
                          archive=pin(archive), native_executed=False), sort_keys=True))

if __name__ == '__main__':
    main()
