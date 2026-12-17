"""Accept only exact full text shards from the already completed transport job."""
import argparse
import base64
import hashlib
import json
import os
from pathlib import Path


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def strict(raw):
    def pairs(rows):
        result = {}
        for key, value in rows:
            assert key not in result
            result[key] = value
        return result
    return json.loads(raw, object_pairs_hook=pairs)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--root', type=Path, required=True)
    ap.add_argument('--response', type=Path, required=True)
    args = ap.parse_args()
    root = args.root.resolve(strict=True)
    manifest_raw = (root/'text-manifest.json').read_bytes()
    assert len(manifest_raw) == 456598 and sha(manifest_raw) == 'c0093e251469d6399e542d281e26a0689d3301093c3ff0786ec9833585e9b7b5'
    manifest = strict(manifest_raw)
    expected = {row['path']:row for row in manifest['shards']}
    response_raw = args.response.read_bytes()
    response = strict(response_raw)
    assert response['truncated'] is False and response['encoding'] == 'utf-8'
    assert 1 <= len(response['files']) <= 2
    rows = response['files']
    assert len({row['path'] for row in rows}) == len(rows)
    tag = expected[rows[0]['path']]['tag']
    assert all(expected[row['path']]['tag'] == tag for row in rows)
    ledger_path = root/(tag+'-ledger.json')
    ledger = strict(ledger_path.read_bytes())
    partial_path = root/(tag+'.partial')
    old = partial_path.read_bytes()
    assert len(old) == ledger['durable_prefix_bytes'] and sha(old) == ledger['durable_prefix_sha256']
    index = len(ledger['text_shards'])
    offset = len(old)
    parts, accepted = [], []
    for row in rows:
        want = expected[row['path']]
        assert type(row['size']) is int and row['eof'] is True
        text = row['text'].encode('ascii')
        assert len(text) == row['size'] == want['text_bytes'] and sha(text) == row['sha256'] == want['text_sha256']
        assert row['version'] == want['text_version']
        raw = base64.b64decode(text, validate=True)
        assert base64.b64encode(raw) == text
        assert len(raw) == want['raw_bytes'] and sha(raw) == want['raw_sha256']
        assert want['index'] == index and want['offset'] == offset
        parts.append(raw)
        accepted.append(dict(want, response_file=str(args.response.resolve()), response_sha256=sha(response_raw)))
        index += 1
        offset += len(raw)
    with partial_path.open('ab') as stream:
        stream.write(b''.join(parts))
        stream.flush()
        os.fsync(stream.fileno())
    complete = partial_path.read_bytes()
    assert complete == old + b''.join(parts)
    ledger['text_shards'].extend(accepted)
    ledger['durable_prefix_bytes'] = len(complete)
    ledger['durable_prefix_sha256'] = sha(complete)
    ledger['next_text_shard'] = index
    ledger['historically_observed_beyond_current_copy_not_claimed_present'] = len(complete) < ledger['historically_observed_bytes']
    if len(complete) == ledger['archive']['bytes']:
        assert sha(complete) == ledger['archive']['sha256']
        ledger['complete'] = True
    else:
        assert len(complete) < ledger['archive']['bytes']
    encoded = (json.dumps(ledger,sort_keys=True,indent=2)+'\n').encode()
    temporary = ledger_path.with_name(ledger_path.name+'.new-%06d'%index)
    with temporary.open('xb') as stream:
        stream.write(encoded)
        stream.flush()
        os.fsync(stream.fileno())
    os.replace(temporary,ledger_path)
    fd=os.open(root,os.O_RDONLY)
    try:os.fsync(fd)
    finally:os.close(fd)
    print(json.dumps(dict(tag=tag,next_text_shard=index,verified_bytes=len(complete),
                         total_bytes=ledger['archive']['bytes'],complete=ledger['complete'])))


if __name__ == '__main__':
    main()
