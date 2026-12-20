"""Lossless complete SDK JSON, dictionary encoded with pinned public payloads.

Only exact base64 substrings are encoded. All other SDK characters remain.
The producer first compares restoration to the complete actual SDK string.
This reader reconstructs it and verifies every create/fetch observation.
A never-written transient raw JSON string has no claimed physical identity.
"""
import argparse
import base64
import hashlib
import json
from pathlib import Path


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def reconstruct(encoded, public_root=None):
    assert encoded['schema'] == 'heptatorch.complete-sdk.dictionary.v1'
    assert encoded['producer_full_string_roundtrip_exact'] is True
    template = encoded['template']
    assert template.isascii()
    for item in encoded['substitutions']:
        row = item['row']
        if public_root is None:
            with Path(row['source']).open('rb') as stream:
                stream.seek(row['source_offset'])
                decoded = stream.read(row['source_bytes'])
            assert len(decoded) == row['decoded_bytes']
            assert sha(decoded) == row['decoded_sha256']
            payload = base64.b64encode(decoded) + b'\n'
        else:
            relative = Path(row['path'])
            assert not relative.is_absolute() and '..' not in relative.parts
            payload = (public_root / relative).read_bytes()
        assert len(payload) == row['bytes'] and sha(payload) == row['sha256']
        assert payload.endswith(b'\n') and payload[:-1].isascii()
        token = item['token']
        assert template.count(token) == item['occurrences']
        text = payload[:-1].decode('ascii')
        assert token not in text
        template = template.replace(token, text)
    raw = template.encode('ascii')
    assert len(raw) == encoded['raw_bytes']
    observations = json.loads(raw)
    assert len(observations) == len(encoded['substitutions'])
    for observed in observations:
        row = observed['row']
        created, fetched = observed['createSDK'], observed['fetchSDK']
        assert not created.get('isError') and not fetched.get('isError')
        assert created['structuredContent']['sha'] == row['git_blob']
        content = fetched['structuredContent']['content'].encode('utf-8')
        assert len(content) == row['bytes'] and sha(content) == row['sha256']
        header = ('blob ' + str(len(content)) + '\0').encode('ascii')
        assert hashlib.sha1(header + content).hexdigest() == row['git_blob']
        local = observed['readSDK']
        assert local['exit_code'] == 0
        assert json.loads(local['output'])['text'].encode('utf-8') == content
    return raw


def main():
    p = argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument('encoded', type=Path)
    p.add_argument('--public-root', type=Path)
    p.add_argument('--verification', required=True, type=Path)
    p.add_argument('--restore', type=Path)
    a = p.parse_args()
    supplied = a.encoded.read_bytes()
    encoded = json.loads(supplied)
    raw = reconstruct(encoded, a.public_root)
    if a.restore is not None:
        with a.restore.open('xb') as stream:
            stream.write(raw)
        assert a.restore.read_bytes() == raw
    report = dict(status='PASS_COMPLETE_SDK_LOSSLESS_DICTIONARY',
                  observations=len(encoded['substitutions']),
                  encoded_bytes=len(supplied), encoded_sha256=sha(supplied),
                  reconstructed_sdk_bytes=len(raw), reconstructed_sdk_sha256=sha(raw),
                  actual_create_and_whole_fetch_rechecked=True,
                  transient_raw_string_only=True)
    with a.verification.open('x') as stream:
        stream.write(json.dumps(report, indent=2, sort_keys=True) + '\n')
    print(json.dumps(report, sort_keys=True))


if __name__ == '__main__':
    main()
