#!/usr/bin/env python3
"""Derive the incoming-counter successor builder by three complete constant edits."""
import argparse
import hashlib
import json
from pathlib import Path

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def dump(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()

def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--basis-build', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    basis = args.basis_build.read_bytes()
    assert pin(basis) == dict(bytes=6835, sha256='cb9503b2cfc919ed3314e4f5a542028c549e66d613dafc00fbeff8856f163c6a')
    pairs = [
        (b'SOURCE=dict(bytes=12572609,sha256="e8565547c6ae0882adf74c865305c7ab6d21f9072569f7046d54ce0ede906323")',
         b'SOURCE=dict(bytes=12576479,sha256="59845fcaf77e9e1577d073106f699ef53fd3014a963938d713d8aed438c40dec")'),
        (b'PROJECTION_LOCK=dict(bytes=2889,sha256="ce9c7e1a07ddec2c76938a8e411bae20f69f79ef32130e3d2d674e635687bf25")',
         b'PROJECTION_LOCK=dict(bytes=2889,sha256="8d13ac2cbea9993c80e0f601d2afb78adc29f7d22e1e6851fddf7c1c3f8c2600")'),
        (b'heptatorch.joint3837-retain800.paired-native.v1',
         b'heptatorch.joint3838-retain800.paired-native.v1'),
    ]
    current = basis
    for before, after in pairs:
        assert current.count(before) == 1
        current = current.replace(before, after, 1)
    restored = current
    for before, after in reversed(pairs):
        assert restored.count(after) == 1
        restored = restored.replace(after, before, 1)
    assert restored == basis
    compile(current, 'joint3838_original_paired_build', 'exec')
    files = {'basis-build.py': basis, 'build.py': current}
    files['build-inverse.json'] = dump(dict(
        schema='heptatorch.joint3838.whole-native-builder-inverse.v1',
        original=pin(basis), derived=pin(current),
        changes=[dict(before=a.decode(), after=b.decode(), count=1) for a, b in pairs],
        unchanged_original31_units=True, unchanged_original66_products_per_side=True,
        unchanged_original1200_phase_seconds=True, unchanged_original16MiB_image_limit=True,
        all_original_builder_statements_preserved=True, native_build_pending=True,
        native_numerical_qualification_granted=False))
    files['source-lock.json'] = dump(dict(schema='heptatorch.joint3838.native-builder-source.v1',
        files=[dict(path=name, **pin(raw), mode=0o644) for name, raw in sorted(files.items())]))
    args.output.mkdir(parents=True, exist_ok=False)
    for name, raw in files.items():
        path = args.output / name
        with path.open('xb') as stream:
            stream.write(raw)
        path.chmod(0o644)
        assert path.read_bytes() == raw
    assert args.basis_build.read_bytes() == basis
    print(json.dumps(dict(status='PASS_EXACT_THREE_CONSTANT_BUILDER_DERIVATION',
                          source=pin(current), source_lock=pin(files['source-lock.json']),
                          files=len(files), native_executed=False), sort_keys=True))

if __name__ == '__main__':
    main()
