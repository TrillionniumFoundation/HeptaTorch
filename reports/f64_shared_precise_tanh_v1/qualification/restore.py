#!/usr/bin/env python3
"""Restore all twelve immutable original reports and forty frozen producer files."""
import argparse
import base64
import gzip
import hashlib
import json
import lzma
from pathlib import Path

HERE = Path(__file__).resolve().parent
ARCHIVE = '421b1dd932c281f656f1b9488d0f3e4df6419ddf793608c14290eac8b2255033'
BUNDLE = '44f04bb74565a193f559dbbea7c6c95572b80432369f88bd1b62d1994dab9090'
SOURCE_BLOB = '9c0ac8408a17d1fa95883892252fe98c9dfaa39b'

def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def require(condition, message):
    if not condition:
        raise ValueError(message)

def restore(output):
    index = json.loads((HERE / 'report-index.json').read_bytes())
    require(index['schema'] == 'heptatorch.f64-shared-dd2475.complete-report-transfer.v1',
            'exact whole report index schema')
    require(index['archive']['sha256'] == ARCHIVE and index['uncompressed_bundle']['sha256'] == BUNDLE,
            'fixed whole bundle identities')
    packed = bytearray()
    for row in index['parts']:
        require(Path(row['name']).name == row['name'], 'plain transfer part filename')
        text = (HERE / row['name']).read_bytes()
        require(identity(text) == row['text'], 'whole base64 transfer part')
        raw = base64.b64decode(text.rstrip(b'\n'), validate=True)
        require(identity(raw) == row['decoded'] and row['offset'] == len(packed),
                'whole decoded part and contiguous offset')
        packed.extend(raw)
    require(identity(packed) == index['archive'], 'entire compressed original bundle')
    reader = lzma.LZMADecompressor()
    raw = reader.decompress(packed)
    require(reader.eof and not reader.unused_data, 'one complete XZ stream through EOF')
    require(identity(raw) == index['uncompressed_bundle'], 'entire original JSON bundle')
    bundle = json.loads(raw)
    require(bundle['schema'] == 'heptatorch.complete-original-report-bundle.v1'
            and len(bundle['files']) == len(index['files']) == 12, 'complete twelve original reports')
    output = Path(output).absolute()
    output.mkdir(parents=True, exist_ok=False)
    reports = output / 'reports'
    reports.mkdir()
    names, total = set(), 0
    for row, pin in zip(bundle['files'], index['files']):
        name = row['name']
        require(Path(name).name == name and name not in names, 'unique plain report name')
        names.add(name)
        data = base64.b64decode(row['base64'], validate=True)
        require(identity(data) == {key: row[key] for key in ('bytes', 'sha256')}
                == {key: pin[key] for key in ('bytes', 'sha256')}, 'all original report bytes')
        require(name == pin['name'] and row['original_path'] == pin['original_path'],
                'exact original source path record')
        json.loads(data)
        (reports / name).write_bytes(data)
        total += len(data)
    require(total == 33885502, 'complete twelve-report byte population')
    text = (HERE / index['source_payload']['name']).read_bytes()
    require(hashlib.sha1(b'blob ' + str(len(text)).encode() + b'\0' + text).hexdigest() == SOURCE_BLOB,
            'whole frozen producer payload Git identity')
    source = base64.b64decode(text.rstrip(b'\n'), validate=True)
    require(identity(source) == index['source_payload']['decoded'], 'whole frozen producer gzip')
    values = json.loads(gzip.decompress(source))
    require(len(values['files']) == 40, 'all forty frozen producer files')
    source_names = set()
    for row in values['files']:
        relative = Path(row['path'])
        require(not relative.is_absolute() and '..' not in relative.parts and str(relative) not in source_names,
                'unique safe relative frozen source')
        source_names.add(str(relative))
        data = base64.b64decode(row['base64'], validate=True)
        require(identity(data) == {key: row[key] for key in ('bytes', 'sha256')}, 'all original producer bytes')
        target = output / 'source' / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
    result = dict(status='PASS_COMPLETE_ORIGINAL_REPORT_AND_PRODUCER_RESTORATION',
                  reports=12, original_report_bytes=total, producer_files=40,
                  original_failure_records_modified=False, native_executed=False, Torch_executed=False,
                  raw_native_directories_included=False, archive=identity(packed))
    (output / 'restoration.json').write_text(json.dumps(result, sort_keys=True, indent=2) + '\n')
    return result

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(restore(args.output), sort_keys=True))

if __name__ == '__main__':
    main()
