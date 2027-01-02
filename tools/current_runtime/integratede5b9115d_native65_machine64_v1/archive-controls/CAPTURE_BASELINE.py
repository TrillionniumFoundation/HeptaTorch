#!/usr/bin/env python3
"""Capture complete original RReLU execution bytes and verify a full inverse."""
import argparse
import base64
import hashlib
import io
import json
import stat
import zipfile
from pathlib import Path


def pin(data):
    return dict(bytes=len(data), sha256=hashlib.sha256(data).hexdigest(),
                git_blob_sha=hashlib.sha1(b'blob ' + str(len(data)).encode() + b'\0' + data).hexdigest())


def enc(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + '\n').encode()


def physical(path):
    observed = path.lstat()
    assert stat.S_ISREG(observed.st_mode) and not path.is_symlink()
    return {key: str(getattr(observed, key)) for key in
            ('st_dev', 'st_ino', 'st_mode', 'st_nlink', 'st_size', 'st_mtime_ns', 'st_ctime_ns')}


def put(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as stream:
        assert stream.write(data) == len(data)
    assert path.read_bytes() == data


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--source', type=Path, required=True)
    parser.add_argument('--selection', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    selection_raw = args.selection.read_bytes()
    selected = json.loads(selection_raw)
    records = []
    data_by_name = {}
    for name, expected in selected.items():
        path = args.source / name
        assert not name.startswith('/') and '..' not in Path(name).parts
        before = physical(path)
        data = path.read_bytes()
        assert physical(path) == before and pin(data) == expected
        data_by_name[name] = data
        records.append(dict(path=name, content=pin(data), physical_decimal_strings=before))
    manifest = dict(schema='heptatorch.rrelu.complete-originals.v1', files=records,
                    file_count=len(records), decoded_bytes=sum(len(x) for x in data_by_name.values()),
                    selection=pin(selection_raw), source_execution_repeated=False,
                    original_JSON_reserialized=False)
    manifest_raw = enc(manifest)
    put(args.output / 'COMPLETE_ORIGINALS.MANIFEST.json', manifest_raw)
    with zipfile.ZipFile(args.output / 'COMPLETE_ORIGINALS.zip', 'x', compression=zipfile.ZIP_DEFLATED,
                         compresslevel=9, strict_timestamps=True) as archive:
        for name, data in sorted({'MANIFEST.json': manifest_raw,
                                 **{'originals/' + k: v for k, v in data_by_name.items()}}.items()):
            info = zipfile.ZipInfo(name, date_time=(2020, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = (stat.S_IFREG | 0o644) << 16
            archive.writestr(info, data, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
    raw = (args.output / 'COMPLETE_ORIGINALS.zip').read_bytes()
    parts = []
    width = 196608
    for offset in range(0, len(raw), width):
        name = 'originals.part-%04d.b64' % len(parts)
        body = base64.b64encode(raw[offset:offset + width]) + b'\n'
        put(args.output / name, body)
        parts.append(dict(path=name, content=pin(body), decoded_bytes=min(width, len(raw) - offset)))
    joined = b''.join(base64.b64decode((args.output / part['path']).read_bytes().strip(), validate=True)
                      for part in parts)
    assert joined == raw
    decoded = 0
    with zipfile.ZipFile(io.BytesIO(joined)) as archive:
        assert archive.testzip() is None
        assert set(archive.namelist()) == {'MANIFEST.json'} | {'originals/' + n for n in selected}
        assert len(archive.namelist()) == len(selected) + 1
        assert archive.read('MANIFEST.json') == manifest_raw
        for name, expected in selected.items():
            data = archive.read('originals/' + name)
            assert pin(data) == expected and data == data_by_name[name]
            decoded += len(data)
    for item in records:
        path = args.source / item['path']
        assert physical(path) == item['physical_decimal_strings']
        assert pin(path.read_bytes()) == item['content']
    report = dict(schema='heptatorch.rrelu.complete-capture.v1', status='PASS_COMPLETE_CAPTURE_AND_FULL_INVERSE',
                  originals=len(records), original_bytes=decoded, members=len(records) + 1,
                  zip=pin(raw), manifest=pin(manifest_raw), parts=parts, all_originals_unchanged=True,
                  full_CRC_and_member_byte_readback=True, new_native_or_Torch_execution=False,
                  original_JSON_reserialized=False)
    put(args.output / 'CAPTURE_REPORT.json', enc(report))
    print(json.dumps(dict(status=report['status'], originals=len(records), original_bytes=decoded,
                          zip_bytes=len(raw), parts=len(parts))))


if __name__ == '__main__':
    main()
