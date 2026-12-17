#!/usr/bin/env python3
"""Read every whole byte and metadata entry of a complete-evidence package."""
import argparse
import gzip
import hashlib
import io
import json
from pathlib import Path
import stat
import tarfile
import zipfile


def sha(data):
    return hashlib.sha256(data).hexdigest()


def read(path):
    raw = path.read_bytes()
    with zipfile.ZipFile(io.BytesIO(raw)) as outer:
        names = outer.namelist()
        assert len(names) == len(set(names)) == 3
        bases = [n for n in names if n.endswith('.tar.gz')]
        assert len(bases) == 1
        base = bases[0]
        assert set(names) == {base, base + '.manifest.jsonl.gz', base + '.verification.json'}
        assert all(i.external_attr >> 16 == stat.S_IFREG | 0o644 for i in outer.infolist())
        members = {n: outer.read(n) for n in names}
        assert outer.testzip() is None
    assert raw[-22:-18] == b'PK\x05\x06' and raw[-2:] == b'\0\0'
    verification = json.loads(members[base + '.verification.json'])
    for key, name in [('archive', base), ('manifest', base + '.manifest.jsonl.gz')]:
        assert len(members[name]) == verification[key]['bytes']
        assert sha(members[name]) == verification[key]['sha256']
    original = [json.loads(line) for line in gzip.decompress(members[base + '.manifest.jsonl.gz']).splitlines()]
    expected = {row['path']: {k: v for k, v in row.items() if k != 'path'} for row in original}
    assert len(expected) == len(original)
    decoded = gzip.decompress(members[base])
    seen = {}
    with tarfile.open(fileobj=io.BytesIO(decoded), mode='r:') as archive:
        for entry in archive:
            assert entry.name not in seen and entry.name in expected
            row = dict(mode=entry.mode)
            if entry.isfile():
                data = archive.extractfile(entry).read()
                row.update(type='file', bytes=len(data), sha256=sha(data))
                assert len(data) == entry.size
            elif entry.isdir():
                row.update(type='directory')
            elif entry.issym():
                row.update(type='symlink', target=entry.linkname)
            else:
                raise ValueError('unexpected evidence member type')
            assert row == expected[entry.name], entry.name
            seen[entry.name] = row
    assert seen == expected
    assert verification['exclusions'] == []
    assert verification['status'] == 'PASS_COMPLETE_EVIDENCE_TAR_READBACK'
    return dict(status='PASS_WHOLE_ZIP_TAR_MANIFEST_READBACK', path=str(path),
                bytes=len(raw), sha256=sha(raw), entries=len(seen),
                files=sum(r['type'] == 'file' for r in seen.values()),
                symlinks=sum(r['type'] == 'symlink' for r in seen.values()),
                original_bytes=sum(r.get('bytes', 0) for r in seen.values()),
                complete_zip_crc_eof=True, complete_gzip_crc_eof=True,
                every_inner_member_mode_and_link_target=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--archive', type=Path)
    ap.add_argument('--zip', type=Path, required=True)
    ap.add_argument('--report', type=Path, required=True)
    args = ap.parse_args()
    assert not args.report.exists()
    if args.archive:
        assert not args.zip.exists()
        with zipfile.ZipFile(args.zip, 'x', compression=zipfile.ZIP_STORED) as outer:
            for suffix in ('', '.manifest.jsonl.gz', '.verification.json'):
                path = args.archive.with_name(args.archive.name + suffix)
                info = zipfile.ZipInfo(path.name, (2026, 12, 17, 0, 0, 0))
                info.create_system = 3
                info.external_attr = (stat.S_IFREG | 0o644) << 16
                outer.writestr(info, path.read_bytes())
    report = read(args.zip)
    args.report.write_text(json.dumps(report, indent=2, sort_keys=True) + '\n')
    print(json.dumps(report, sort_keys=True))


if __name__ == '__main__':
    main()
