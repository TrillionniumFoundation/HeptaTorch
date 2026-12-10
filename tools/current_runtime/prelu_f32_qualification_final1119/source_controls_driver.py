#!/usr/bin/env python3
"""Whole-file driver inverses and mutation refusal, separate from native results."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ORIGINALS = {
    'qualify.py': '7e4504a28f68d0fccb2b31df6dda8e708c226bc64d8f983ae8eedac88ffef139',
    'read_record.py': '2ff832a69ef0312b458eac6d66538d11612d11d99e0c64b54fe23dc5c07d82b6',
    'project.py': 'd082929f37fda45444f1b86381e5901a11c8e133efbd094aa6aeae570a6032d8',
    'run.py': 'b2bebc7cf9f342d2c7d45d4cd696a9134a807c77977fb5988bb13a91df3cbfb3',
}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def verify(raw, record, name):
    assert sha(raw) == record['derived_sha256'], 'complete derived executable identity'
    text = raw.decode('utf-8')
    for edit in reversed(record['edits']):
        assert len(edit['after_character_offsets']) == edit['count']
        for offset in reversed(edit['after_character_offsets']):
            assert text[offset:offset+len(edit['after'])] == edit['after'], 'exact inverse source role'
            text = text[:offset] + edit['before'] + text[offset+len(edit['after']):]
    original = (ROOT / record['original_path']).read_bytes()
    assert sha(original) == record['original_sha256'] == ORIGINALS[name]
    assert text.encode('utf-8') == original, 'full original file recovered byte-exactly'
    return original


def run(args):
    assert sys.version_info[:2] == (3, 12) and sys.flags.isolated and sys.flags.no_site
    assert sys.flags.dont_write_bytecode and not sys.flags.optimize and 'torch' not in sys.modules
    contract_raw = (HERE/'source-contract.json').read_bytes()
    assert sha(contract_raw) == args.expected_source_contract_sha256
    contract = json.loads(contract_raw)
    assert contract['local_inputs']['source_controls_driver.py'] == sha(Path(__file__).read_bytes())
    for name, digest in contract['local_inputs'].items():
        assert sha((HERE/name).read_bytes()) == digest, name
    records = json.loads((HERE/'driver-derivation.json').read_bytes())
    assert set(records) == set(ORIGINALS)
    results = []
    for name, record in records.items():
        raw = (HERE/name).read_bytes()
        original = verify(raw, record, name)
        refusals = []
        for label, altered in (('append', raw+b'\n# altered\n'), ('truncate', raw[:-1]),
                               ('one-byte', bytes([raw[0]^1])+raw[1:])):
            refused = False
            try:
                verify(altered, record, name)
            except AssertionError:
                refused = True
            assert refused, 'changed full driver must be refused'
            refusals.append(label)
        results.append(dict(file=name, original_sha256=sha(original), derived_sha256=sha(raw),
                            whole_original_bytes_recovered=True, refused=refusals))
    assert sha((HERE/'source_protocol.py').read_bytes()) == '439b443e063b09914a054f33c696bf7c5be45e5edfd37d5ce53ea07ef4791e9c'
    result = dict(status='PASS_FOUR_COMPLETE_DRIVER_INVERSES_AND_TWELVE_SOURCE_REFUSALS_ONLY',
        rows=results, source_contract_sha256=args.expected_source_contract_sha256,
        native_executed=False, Torch_executed=False, numerical_qualification_transferred=False)
    with args.output.open('x') as stream:
        stream.write(json.dumps(result, sort_keys=True, indent=2)+'\n')
    print(json.dumps(result, sort_keys=True), flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--expected-source-contract-sha256', required=True)
    run(parser.parse_args())
