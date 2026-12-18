"""Read the complete fixed current/original source archive without executing HIA."""
import argparse
import gzip
import hashlib
import json
import os
from pathlib import Path
import re


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--root', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    root = args.root.resolve(strict=True)
    archive = root / 'complete-constructor-and-FE-bodies.json.gz'
    before = archive.stat()
    compressed = archive.read_bytes()
    assert len(compressed) == 742919
    assert sha(compressed) == '03d2e1ada23dfaa5fc533f53d06ba6b1d6fa9b7295458b58f325a65f4a4d892b'
    raw = gzip.decompress(compressed)  # verifies complete DEFLATE, gzip CRC and length
    assert len(raw) == 4692002
    assert sha(raw) == '921550b748199fddf80204a2cb6d1e7f8c3a3319a49ee4810ddde1527f7918da'
    data = json.loads(raw)
    assert data['actual_source']['bytes'] == 11117679
    assert data['actual_source']['sha256'] == 'b5a45c8d53ca2ea04921664b6dd9fc2b1338662ea25311f143753ee909f02dc9'
    canonical = (root / 'canonical800.hepta').read_bytes()
    assert len(canonical) == 2664217
    assert sha(canonical) == 'aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c'
    original = {match[1].decode(): match[0] for match in re.finditer(rb'^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n.*?^end\n', canonical, re.M | re.S)}
    assert len(original) == 800
    counts = {'actual': 1006, 'historical': 122, 'linked': 18}
    checked = {}
    for namespace, count in counts.items():
        records = data[namespace]
        assert len(records) == count
        out = {}
        for name, record in records.items():
            body = record['body'].encode()
            assert len(body) == record['bytes'] and sha(body) == record['sha256']
            assert body.startswith(('fn ' + name + '(').encode()) and body.endswith(b'end\n')
            assert len(re.findall(rb'^fn ', body, re.M)) == 1
            assert sorted(set(re.findall(rb'"function":"([A-Za-z_][A-Za-z0-9_]*)"', body))) == [call.encode() for call in sorted(set(record['calls']))]
            if namespace == 'historical':
                assert original[name] == body
            out[name] = {'bytes': len(body), 'sha256': sha(body)}
        checked[namespace] = out
    shared = sorted(set(data['actual']) & set(data['linked']))
    assert shared == ['get4', 'getr', 'getw', 'put4', 'putw']
    collisions = {name: {'aggregate_sha256': data['actual'][name]['sha256'],
                         'linked_sha256': data['linked'][name]['sha256'],
                         'whole_bytes_equal': data['actual'][name]['body'] == data['linked'][name]['body']}
                  for name in shared}
    ledger_path = root / 'current1006-transfer-ledger.json'
    ledger_raw = ledger_path.read_bytes()
    ledger = json.loads(ledger_raw)
    assert len(ledger) == 12
    position = 0
    for record in ledger:
        assert record['offset'] == position
        assert record['version'] == '2050:38984801:742919:1797574631236713262:1797574631236713262'
        end = record['next_offset']
        assert 0 < end - position <= 65536 and end <= len(compressed)
        assert sha(compressed[position:end]) == record['chunk_sha256']
        assert record['eof'] == (end == len(compressed))
        position = end
    assert position == len(compressed)
    assert archive.read_bytes() == compressed
    after = archive.stat()
    fields = ('st_dev', 'st_ino', 'st_size', 'st_mode', 'st_nlink', 'st_mtime_ns', 'st_ctime_ns')
    assert all(getattr(before, field) == getattr(after, field) for field in fields)
    report = dict(schema='heptatorch.full35.complete-source-archive-readback.v1',
                  result='PASS', archive_bytes=len(compressed), archive_sha256=sha(compressed),
                  raw_bytes=len(raw), raw_sha256=sha(raw), complete_gzip_crc_verified=True,
                  archive_git_blob=hashlib.sha1(b'blob ' + str(len(compressed)).encode() + b'\0' + compressed).hexdigest(),
                  complete_namespace_counts=counts, complete_body_records_checked=sum(counts.values()),
                  historical_bodies_equal_complete_canonical800=True,
                  aggregate_and_linked_namespaces_kept_separate=True,
                  captured_namespace_name_collisions=collisions,
                  capture_excludes_aggregate_read4=True,
                  actual_source=data['actual_source'], canonical_source=data['canonical_source'],
                  transfer_ledger_sha256=sha(ledger_raw), transfer_ranges=len(ledger),
                  selected_complete_body_manifest=checked,
                  source_admission_only=True, native_execution_performed=False,
                  torch_execution_performed=False, source_gate_33_executed=False,
                  numerical_qualification_transferred=False,
                  original_33_result_preserved='20 PASS / 13 FAIL',
                  remaining_semantic_obligations=['FE97 changed-entry finite-domain proof',
                                                  'I64 op32 reachable geometry proof'])
    output = json.dumps(report, sort_keys=True, indent=2).encode() + b'\n'
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open('xb') as handle:
        handle.write(output)
        handle.flush()
        os.fsync(handle.fileno())
    assert args.output.read_bytes() == output
    print(json.dumps({'result': 'PASS', 'report': str(args.output), 'bytes': len(output),
                      'sha256': sha(output), 'body_records': sum(counts.values())}, sort_keys=True))


if __name__ == '__main__':
    main()
