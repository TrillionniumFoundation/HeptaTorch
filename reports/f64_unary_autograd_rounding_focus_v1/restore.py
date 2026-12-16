#!/usr/bin/env python3
"""Restore and fully verify the immutable FMA focus reports and raw execution.

This reader starts neither HIA nor Torch and makes no new numerical claim.
"""
import argparse
import base64
import gzip
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import tarfile


def need(value, message):
    if not value:
        raise ValueError(message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--package', type=Path, default=Path(__file__).resolve().parent)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    root = args.package.resolve(strict=True)
    reports = json.loads((root / 'report-manifest.json').read_bytes())
    files = json.loads((root / 'focus-file-manifest.json').read_bytes())
    verification = json.loads((root / 'full-transfer-verification.json').read_bytes())
    raw_reports = base64.b64decode((root / 'complete-original-reports.json.gz.base64').read_bytes().strip(), validate=True)
    raw_focus = base64.b64decode((root / 'complete-focus-originals.tar.gz.base64').read_bytes().strip(), validate=True)
    for raw, expected in zip((raw_reports, raw_focus), verification['archives']):
        need(identity(raw) == {key: expected[key] for key in ('bytes', 'sha256')}, 'complete archive SHA')
    decoded = gzip.decompress(raw_reports)
    need(identity(decoded) == reports['decoded'], 'complete decoded report SHA')
    originals = json.loads(decoded)['originals']
    need(len(originals) == len(reports['originals']) == 9, 'all nine original reports')
    restored = []
    for index, (item, expected) in enumerate(zip(originals, reports['originals'])):
        need({k: v for k, v in item.items() if k != 'content_base64'} == expected, 'whole original identity')
        raw = base64.b64decode(item['content_base64'], validate=True)
        need(identity(raw) == {key: item[key] for key in ('bytes', 'sha256')}, 'whole original report bytes')
        json.loads(raw)
        restored.append((Path('reports') / (str(index).zfill(2) + '-' + Path(item['path']).name), raw))
    with tarfile.open(fileobj=io.BytesIO(raw_focus), mode='r:gz') as archive:
        members = archive.getmembers()
        need(len(members) == len(files['files']) == 62, 'complete focused file population')
        for member, expected in zip(members, files['files']):
            relative = PurePosixPath(member.name)
            need(member.isfile() and not relative.is_absolute() and '..' not in relative.parts,
                 'ordinary relative archive member')
            need(member.name == 'focus/' + expected['relative'] and member.mode == expected['mode'], 'original member identity')
            raw = archive.extractfile(member).read()
            need(identity(raw) == {key: expected[key] for key in ('bytes', 'sha256')}, 'whole original raw member')
            restored.append((Path(*relative.parts), raw))
    gzip.decompress(raw_focus)
    args.output.mkdir(parents=True, exist_ok=False)
    for relative, raw in restored:
        destination = args.output / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(raw)
        need(destination.read_bytes() == raw, 'complete restored bytes')
    (args.output / 'original-report-paths.json').write_text(json.dumps(reports['originals'], sort_keys=True, indent=2) + '\n')
    print(json.dumps(dict(status='PASS_COMPLETE_FMA_FOCUS_ORIGINALS_RESTORED', reports=9,
                         focused_files=62, native_executed=False, Torch_executed=False,
                         original_strict_parity_reclassified=False), sort_keys=True))


if __name__ == '__main__':
    main()
