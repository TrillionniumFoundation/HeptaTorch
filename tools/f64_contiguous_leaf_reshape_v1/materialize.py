"""Apply the two exact body replacements and one helper to the pinned 3951 source.

This only materializes a separate source candidate. The unchanged complete
runtime builder must cold-compile it before any numerical run.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def replace_once(raw, before, after):
    assert raw.count(before) == 1
    return raw.replace(before, after)


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--basis', type=Path, required=True)
    parser.add_argument('--patch', type=Path, default=Path(__file__).resolve().parent)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    basis_manifest_raw = (args.basis / 'manifest.json').read_bytes()
    assert sha(basis_manifest_raw) == '4883fdc2533aed20be59469e994df3fa772f1aceaab243fa073f5dc2069e71d1'
    basis_manifest = json.loads(basis_manifest_raw)
    target_manifest_raw = (args.patch / 'expected-manifest.json').read_bytes()
    assert sha(target_manifest_raw) == 'e63ac98b67b684c4459c64e254f65996a6365eeff3ef0868faa3ad921ed09052'
    target_manifest = json.loads(target_manifest_raw)
    original = (args.basis / 'runtime.hepta').read_bytes()
    assert sha(original) == '0613c882874d69b0fa83bc64a656a9805ba4eb4bf0abb9583af6735c90fab5c3'
    before = {name: (args.patch / 'bodies-before' / (name + '.hepta')).read_bytes()
              for name in ('to_command', 'shape_alias')}
    after = {name: (args.patch / 'bodies-after' / (name + '.hepta')).read_bytes() for name in before}
    helper = (args.patch / 'f64reshape_alias_v1.hepta').read_bytes()
    assert sha(helper) == 'ce6f9ad49f8d704c537cc8943ff1290908e106991221254fd0d651929595e62d'
    runtime = original
    for name in before:
        runtime = replace_once(runtime, before[name], after[name])
    runtime += helper
    assert sha(runtime) == target_manifest['runtime']['sha256']
    inverse = runtime[:-len(helper)]
    for name in before:
        inverse = replace_once(inverse, after[name], before[name])
    assert inverse == original
    headers = {m[1].decode(): m.group().split(b' entry(')[0] + b' external()\n'
               for m in re.finditer(rb'^fn ([A-Za-z_][A-Za-z_0-9]*)\([^\n]*\) -> \([^\n]*\) effects\([^\n]*\) entry\([^\n]*\)\n', runtime, re.M)}
    outputs = {'runtime.hepta': runtime, 'manifest.json': target_manifest_raw}
    assert len(basis_manifest['units']) == len(target_manifest['units']) == 31
    changed = []
    for old, target in zip(basis_manifest['units'], target_manifest['units']):
        assert old['name'] == target['name'] and old['path'] == target['path']
        raw = (args.basis / old['path']).read_bytes()
        assert sha(raw) == old['sha256']
        modified = raw
        for name in before:
            if before[name] in modified:
                modified = replace_once(modified, before[name], after[name])
        if before['shape_alias'] in raw:
            export = re.search(rb'^exports\(([^\n]*)\)\n', modified, re.M)
            assert export
            modified = replace_once(modified, export.group(), b'exports(' + export[1] + b',f64reshape_alias_v1)\n')
            modified += helper
        if modified != raw:
            declared = set(re.findall(rb'^fn ([A-Za-z_][A-Za-z_0-9]*)\(', modified, re.M))
            called = set(re.findall(rb'\{"function":"([A-Za-z_][A-Za-z_0-9]*)"\}', modified))
            missing = sorted(called - declared)
            export = re.search(rb'^exports\([^\n]*\)\n', modified, re.M)
            assert export
            imports = b''.join(headers[name.decode()] for name in missing)
            modified = modified[:export.end()] + imports + modified[export.end():]
            changed.append(old['name'])
        assert sha(modified) == target['sha256']
        outputs[target['path']] = modified
    assert changed == ['scan3920v1_26', 'scan3920v1_27']
    args.output.mkdir(parents=True, exist_ok=False)
    for name, raw in outputs.items():
        path = args.output / name
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open('xb') as stream:
            stream.write(raw)
        path.chmod(0o600)
        assert path.read_bytes() == raw
    print(json.dumps(dict(status='PASS_EXACT_CANDIDATE_SOURCE_MATERIALIZATION',
                          source_sha256=sha(runtime), files=len(outputs), changed_units=changed,
                          native_executed=False, source33_qualified=False, original35_qualified=False)))


if __name__ == '__main__':
    main()
