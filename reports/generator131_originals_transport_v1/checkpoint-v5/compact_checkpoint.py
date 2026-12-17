#!/usr/bin/env python3
"""Represent captured transport JSON without storing duplicate base64 payloads.

Every replacement is replayed and compared against the entire original JSON
byte string before this file writes its compact checkpoint. No remote job or
numeric operation is executed. Original response files remain unchanged.
"""
import base64
import gzip
import hashlib
import json
import os
from pathlib import Path


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                git_sha1=hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest())


def main():
    root = Path('/dev/shm/heptatorch-original131-transport-c10d-v5')
    original = root / 'checkpoint-001'
    output = root / 'checkpoint-001-compact'
    output.mkdir(exist_ok=False)
    manifest = json.loads((original / 'checkpoint.json').read_bytes())
    wanted = {}
    prefix = {}
    for tag, archive in manifest['archives'].items():
        with (root / (tag + '.partial')).open('rb') as stream:
            prefix[tag] = stream.read(archive['verified_prefix_bytes'])
        assert pin(prefix[tag])['sha256'] == archive['verified_prefix_sha256']
        ledger = json.loads((original / (tag + '-ledger.json')).read_bytes())
        for row in ledger['text_shards']:
            wanted[row['path']] = row
    receipts = {}
    for source in sorted({row['response_file'] for row in wanted.values()}):
        path = Path(source)
        raw = path.read_bytes()
        value = json.loads(raw)
        template = raw
        replacements = []
        for file in value['files']:
            row = wanted[file['path']]
            assert file['eof'] is True and file['size'] == row['text_bytes']
            assert file['sha256'] == row['text_sha256'] and file['version'] == row['text_version']
            text = file['text'].encode('ascii')
            payload = base64.b64decode(text, validate=True)
            assert base64.b64encode(payload) == text and pin(payload)['sha256'] == row['raw_sha256']
            assert payload == prefix[row['tag']][row['offset']:row['offset'] + row['raw_bytes']]
            assert raw.count(text) == 1
            marker = ('<<HEPTATORCH_EXACT_BASE64_' + row['tag'] + '_' + str(row['index']) + '>>').encode()
            assert marker not in raw
            template = template.replace(text, marker, 1)
            replacements.append(dict(marker=marker.decode(), tag=row['tag'], index=row['index'],
                offset=row['offset'], raw_bytes=row['raw_bytes'], raw_sha256=row['raw_sha256'],
                text_bytes=len(text), text_sha256=pin(text)['sha256']))
        restored = template
        for item in replacements:
            payload = prefix[item['tag']][item['offset']:item['offset'] + item['raw_bytes']]
            restored = restored.replace(item['marker'].encode(), base64.b64encode(payload), 1)
        assert restored == raw and path.read_bytes() == raw
        receipts[path.name] = dict(original=pin(raw), template_base64=base64.b64encode(template).decode(),
                                   replacements=replacements, whole_original_byte_inverse=True)
    for path in sorted((root / 'errors').glob('*.json')):
        raw = path.read_bytes()
        receipts['errors/' + path.name] = dict(original=pin(raw),
            template_base64=base64.b64encode(raw).decode(), replacements=[], whole_original_byte_inverse=True)
    published = {}
    def save(name, raw):
        path = output / name
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open('xb') as stream:
            stream.write(raw)
            stream.flush()
            os.fsync(stream.fileno())
        path.chmod(0o644)
        assert path.read_bytes() == raw
        published[name] = pin(raw)
    for name, expected in manifest['files'].items():
        if name == 'complete-raw-transport-receipts.json.gz':
            continue
        raw = (original / name).read_bytes()
        assert pin(raw) == expected
        save(name, raw)
    save('lossless-original-response-templates.json.gz', gzip.compress(
        (json.dumps(receipts, sort_keys=True, indent=2) + '\n').encode(), mtime=0))
    save('compact_checkpoint.py', Path(__file__).read_bytes())
    report = dict(manifest,
        schema='heptatorch.original131.lossless-transport-compact-checkpoint.v5',
        original_transport_receipts=len(receipts), complete_original_receipt_bytes=sum(
            v['original']['bytes'] for v in receipts.values()),
        whole_original_receipts_reconstructed_and_compared=True,
        compression_relation='Only canonical base64 payload text is substituted by exact original archive spans; every original JSON byte is reconstructed and compared.',
        original_receipts_retained_locally=True,
        files=published)
    save('checkpoint.json', (json.dumps(report, sort_keys=True, indent=2) + '\n').encode())
    print(json.dumps(dict(status='PASS_LOSSLESS_PARTIAL_TRANSPORT_CHECKPOINT_ONLY',
        directory=str(output), files=len(published), total_bytes=sum(v['bytes'] for v in published.values()),
        original_receipts=len(receipts), complete_archives_qualified=False,
        prefixes={tag:a['verified_prefix_bytes'] for tag,a in report['archives'].items()})))


if __name__ == '__main__':
    main()
