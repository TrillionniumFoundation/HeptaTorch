"""Verify every published byte and every original archive member without execution."""
from pathlib import Path
import argparse, base64, gzip, hashlib, io, json, tarfile

PREFIX = Path('tools/current_runtime/f64_clone_dirty_view_ad_v1')

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--repository', type=Path, required=True)
    a = parser.parse_args()
    root = a.repository.resolve(strict=True)
    manifest = json.loads((root / PREFIX / 'complete-archive-publication-manifest.json').read_bytes())
    assert manifest['schema'] == 'heptatorch.clone-dirty-view.complete-archives.publication.v1'
    rows = manifest['members']
    assert len(rows) == len({r['path'] for r in rows}) == manifest['member_count']
    for row in rows:
        relative = Path(row['path'])
        assert not relative.is_absolute() and '..' not in relative.parts
        raw = (root / relative).read_bytes()
        assert pin(raw) == {k: row[k] for k in ('bytes', 'sha256')}, str(relative)
    archives = []
    for descriptor in manifest['archives']:
        location = root / descriptor['path']
        encoded = location.read_bytes()
        assert pin(encoded) == {k: descriptor[k] for k in ('bytes','sha256')}
        container = json.loads(encoded)
        def restore(kind):
            chunks = []
            for number, chunk in enumerate(container[kind]['chunks']):
                assert chunk['ordinal'] == number
                text = (location.parent / chunk['path']).read_bytes()
                assert pin(text) == chunk['encoded'] and text.endswith(b'\n')
                decoded = base64.b64decode(text[:-1], validate=True)
                assert pin(decoded) == chunk['decoded']
                chunks.append(decoded)
            raw = b''.join(chunks)
            assert pin(raw) == container[kind]['identity']
            return raw
        compressed = restore('archive')
        index_raw = restore('index')
        index = json.loads(index_raw)
        assert index['archive'] == pin(compressed)
        expected = {r['path']: r for r in index['members']}
        assert len(expected) == len(index['members']) == index['member_count']
        seen, total = set(), 0
        with tarfile.open(fileobj=io.BytesIO(compressed), mode='r:gz') as archive:
            for member in archive:
                assert member.isfile() and member.name in expected and member.name not in seen
                row = expected[member.name]
                raw = archive.extractfile(member).read()
                assert pin(raw) == {k: row[k] for k in ('bytes','sha256')}
                assert member.mode == row['mode']
                seen.add(member.name)
                total += len(raw)
        assert seen == set(expected) and total == index['original_bytes']
        with gzip.GzipFile(fileobj=io.BytesIO(compressed), mode='rb') as stream:
            while stream.read(1048576):
                pass
        archives.append(dict(name=container['name'], archive=pin(compressed),
                             original_members=len(seen), original_bytes=total))
    result = dict(status='PASS_ALL_PUBLISHED_BYTES_AND_COMPLETE_ORIGINALS',
                  publication_members=len(rows), archives=archives,
                  original_member_occurrences=sum(r['original_members'] for r in archives),
                  native_replayed=False, numerical_qualification_added=False)
    print(json.dumps(result, sort_keys=True, indent=2))

if __name__ == '__main__':
    main()
