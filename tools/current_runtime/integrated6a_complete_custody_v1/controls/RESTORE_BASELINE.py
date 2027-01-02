#!/usr/bin/env python3
"""Restore each original byte from the RReLU base64 ZIP carrier."""
import argparse
import base64
import hashlib
import io
import json
import zipfile
from pathlib import Path, PurePosixPath


def pin(data):
    return dict(bytes=len(data), sha256=hashlib.sha256(data).hexdigest(),
                git_blob_sha=hashlib.sha1(b'blob ' + str(len(data)).encode() + b'\0' + data).hexdigest())


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as stream:
        assert stream.write(data) == len(data)
    assert path.read_bytes() == data


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--carrier', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    report_raw = (args.carrier / 'CAPTURE_REPORT.json').read_bytes()
    report = json.loads(report_raw)
    manifest_raw = (args.carrier / 'COMPLETE_ORIGINALS.MANIFEST.json').read_bytes()
    assert pin(manifest_raw) == report['manifest']
    manifest = json.loads(manifest_raw)
    pieces = []
    for index, part in enumerate(report['parts']):
        assert part['path'] == 'originals.part-%04d.b64' % index
        encoded = (args.carrier / part['path']).read_bytes()
        assert pin(encoded) == part['content'] and encoded.endswith(b'\n')
        decoded = base64.b64decode(encoded[:-1], validate=True)
        assert len(decoded) == part['decoded_bytes']
        pieces.append(decoded)
    packed = b''.join(pieces)
    assert pin(packed) == report['zip']
    args.output.mkdir(parents=True, exist_ok=False)
    records = {item['path']: item['content'] for item in manifest['files']}
    assert len(records) == len(manifest['files']) == manifest['file_count'] == report['originals']
    total = 0
    with zipfile.ZipFile(io.BytesIO(packed)) as archive:
        expected = {'MANIFEST.json'} | {'originals/' + name for name in records}
        assert set(archive.namelist()) == expected and len(archive.namelist()) == len(expected)
        assert archive.testzip() is None and archive.read('MANIFEST.json') == manifest_raw
        for name, wanted in records.items():
            path = PurePosixPath(name)
            assert not path.is_absolute() and all(x not in ('.', '..', '') for x in path.parts)
            raw = archive.read('originals/' + name)
            assert pin(raw) == wanted
            write(args.output / 'originals' / name, raw)
            total += len(raw)
    assert total == manifest['decoded_bytes'] == report['original_bytes']
    result = dict(schema='heptatorch.rrelu.independent-carrier-restore.v1',
                  status='PASS_ALL_ORIGINAL_BYTES_RESTORED', files=len(records), bytes=total,
                  ZIP=pin(packed), source_manifest=pin(manifest_raw), source_report=pin(report_raw),
                  complete_CRC_and_member_EOF=True, native_or_Torch_executed=False,
                  original_JSON_reserialized=False)
    write(args.output / 'RESTORE_REPORT.json', (json.dumps(result, indent=2, sort_keys=True) + '\n').encode())
    print(json.dumps(result))


if __name__ == '__main__':
    main()
