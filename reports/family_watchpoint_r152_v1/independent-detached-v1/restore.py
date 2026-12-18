#!/usr/bin/env python3
"""Restore all35 original files from the complete pinned transport records."""
import argparse
import base64
import gzip
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent


def need(value, message):
    if not value:
        raise ValueError('complete observation restore: ' + message)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def decode(raw):
    def pairs(items):
        out = {}
        for key, value in items:
            need(key not in out, 'duplicate JSON key')
            out[key] = value
        return out
    def constant(value):
        raise ValueError('non-finite JSON constant: ' + value)
    return json.loads(raw.decode('utf-8', errors='strict'), object_pairs_hook=pairs, parse_constant=constant)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,
         'isolated assertion-enabled data restoration')
    output = args.output
    need(output.is_absolute() and output.resolve() == output and not output.exists()
         and not output.is_relative_to(HERE), 'fresh canonical destination outside inputs')
    manifest_raw = (HERE / 'full-archive-recovery.json').read_bytes()
    need(pin(manifest_raw) == dict(bytes=6065,
        sha256='70df4c3497302660e97f2750f6a4187faba73ef653f1fa0469bfaecd13077820'), 'whole original manifest')
    manifest = decode(manifest_raw)
    parts = [
        ('archive-part-00000.json', 0, 65536, 'c6bf644eaaeea5a93a8f4587b2a69392c990e333e39b297a29bb6988688f262b'),
        ('archive-part-65536.json', 65536, 28229, 'bbc479b075147aeabac92acd76a2dcfaf61adc7676262bbb329a35bb78b22f12'),
    ]
    blocks, transport = [], {}
    for name, offset, size, checksum in parts:
        raw = (HERE / 'transport' / name).read_bytes()
        transport[name] = pin(raw)
        response = decode(raw)
        need(response.get('isError') is False, 'original transport succeeded')
        texts = [row['text'] for row in response['content'] if row['type'] == 'text']
        need(len(texts) == 1, 'one complete original response')
        row = decode(texts[0].encode())
        need(row['offset'] == offset and row['next_offset'] == offset + size and row['size'] == 93765
             and row['version'] == '2067:16515297:93765:1797587563581120029:1797587563581120029'
             and row['eof'] is (offset + size == 93765), 'contiguous complete same-version chunks')
        data = base64.b64decode(row['data_base64'], validate=True)
        need(pin(data) == dict(bytes=size, sha256=checksum) and row['chunk_sha256'] == checksum,
             'independent whole chunk identity')
        blocks.append(data)
    compressed = b''.join(blocks)
    need(pin(compressed) == dict(bytes=93765,
        sha256='a60188b26619a59e60bfc3efd17fbbae8fb9c473cda2b10cbd5980a276627560'), 'whole gzip identity')
    raw = gzip.decompress(compressed)
    need(pin(raw) == dict(bytes=6058049,
        sha256='d7098d12687e406612ee89451d622970c0a8b46d23997b7cb39e5c07f540fdea'), 'whole original archive identity')
    archive = decode(raw)
    need(archive['schema'] == 'heptatorch.complete-detached-trace-byte-archive.r152.v1'
         and archive['original_control_status'] == 'FAIL_PRESERVED'
         and archive['original_finish_completed'] is False
         and archive['original_directory'] == manifest['original_directory'], 'original failure and exact source prefix')
    expected = {row['path']: {key: row[key] for key in ('bytes', 'sha256')} for row in manifest['files']}
    need(len(expected) == len(manifest['files']) == 35 and set(archive['files']) == set(expected),
         'complete original file census')
    decoded = {}
    for relative, row in archive['files'].items():
        path = Path(relative)
        need(not path.is_absolute() and path.as_posix() == relative and '\x00' not in relative
             and all(part not in ('', '.', '..') for part in path.parts), 'confined exact file path')
        need(set(row) == {'bytes', 'sha256', 'base64'}, 'complete file record')
        content = base64.b64decode(row['base64'], validate=True)
        need(pin(content) == expected[relative] == {key: row[key] for key in ('bytes', 'sha256')},
             'whole original file content')
        decoded[relative] = content
    need(sum(map(len, decoded.values())) == 4539776, 'all original bytes present')
    output.mkdir(parents=True, exist_ok=False)
    for relative, content in sorted(decoded.items()):
        path = output / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open('xb') as stream:
            stream.write(content)
        need(path.read_bytes() == content, 'complete restored original file readback')
    result = dict(status='PASS_COMPLETE_ORIGINAL_DETACHED_OBSERVATION_RESTORE', files=35,
        complete_original_bytes=4539776, archive=pin(raw), gzip=pin(compressed),
        original_directory=archive['original_directory'], manifest=pin(manifest_raw), transport_inputs=transport,
        original_control_status='FAIL_PRESERVED', original_finish_completed=False,
        native_or_Torch_executed=False, original35_qualified=False, full_pytorch_rewrite_complete=False)
    result_raw = (json.dumps(result, sort_keys=True, indent=2) + '\n').encode()
    (output / 'restore-report.json').write_bytes(result_raw)
    need((output / 'restore-report.json').read_bytes() == result_raw, 'whole restoration report')
    print(json.dumps(result, sort_keys=True), flush=True)


if __name__ == '__main__':
    main()
