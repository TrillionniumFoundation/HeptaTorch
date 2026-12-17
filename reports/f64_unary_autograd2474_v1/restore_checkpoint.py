#!/usr/bin/env python3
"""Verify and restore all47 original reports, preserving their FAIL states.

This checkpoint does not contain complete raw Owner directories or AD597 results.
"""
import argparse
import base64
import gzip
import hashlib
import json
from pathlib import Path

def main():
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    p.add_argument('--input', type=Path, default=Path(__file__).with_name('checkpoint-original-reports.json.gz.base64'))
    p.add_argument('--output', type=Path, required=True)
    a = p.parse_args(); encoded = a.input.read_bytes()
    assert encoded.endswith(b'\n') and encoded.count(b'\n') == 1
    packed = base64.b64decode(encoded[:-1], validate=True)
    assert len(packed) == 1921380 and hashlib.sha256(packed).hexdigest() == 'bb595051f46bae88e07ffa71443532be3ea7d13ff453a31c79a7890fb50642d2'
    value = json.loads(gzip.decompress(packed))
    assert set(value) == {'files'} and len(value['files']) == 47
    a.output.mkdir(parents=True, exist_ok=False)
    objects = a.output / 'objects'; objects.mkdir(); ledger = {}; total = 0
    for original, item in sorted(value['files'].items()):
        assert set(item) == {'bytes', 'sha256', 'base64'}
        raw = base64.b64decode(item['base64'], validate=True)
        assert len(raw) == item['bytes'] and hashlib.sha256(raw).hexdigest() == item['sha256']
        destination = objects / item['sha256']
        if destination.exists(): assert destination.read_bytes() == raw
        else: destination.write_bytes(raw)
        assert destination.read_bytes() == raw
        ledger[original] = dict(bytes=len(raw), sha256=item['sha256'], restored=str(destination.resolve()))
        total += len(raw)
    assert total == 9415631
    result = dict(status='PASS_ALL_47_COMPLETE_ORIGINAL_REPORTS_RESTORED', files=ledger, original_bytes=total,
        original_failures_preserved=True, original_paths_not_recreated=True, original_mode_not_recorded=True,
        raw_Owner_archive_included=False, AD597_numerical_qualification_included=False)
    (a.output / 'restoration.json').write_text(json.dumps(result, sort_keys=True, indent=2) + '\n')
    print(json.dumps(dict(status=result['status'], files=47, original_bytes=total)))

if __name__ == '__main__': main()
