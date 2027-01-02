#!/usr/bin/env python3
"""Add the native RReLU node name and correct Module repr line selection."""
import argparse
import ast
import hashlib
import json
from pathlib import Path


def pin(data):
    return dict(bytes=len(data), sha256=hashlib.sha256(data).hexdigest(),
                git_blob_sha=hashlib.sha1(b'blob ' + str(len(data)).encode() + b'\0' + data).hexdigest())


def enc(value):
    return (json.dumps(value, indent=2, sort_keys=True) + '\n').encode()


def put(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as stream:
        assert stream.write(data) == len(data)
    assert path.read_bytes() == data


REPR_OLD = '''    def __repr__(self):
        detail = self.extra_repr()
        parts = [detail] if detail else []
        for name, child in self._modules.items():
            rendered = repr(child).replace("\\n", "\\n  ")
            parts.append(f"({name}): {rendered}")
        return type(self).__name__ + ("(\\n  " + "\\n  ".join(parts) + "\\n)" if parts else "()")'''

REPR_NEW = '''    def __repr__(self):
        detail = self.extra_repr()
        extra = detail.split("\\n") if detail else []
        children = []
        for name, child in self._modules.items():
            rendered = repr(child).replace("\\n", "\\n  ")
            children.append(f"({name}): {rendered}")
        if len(extra) == 1 and not children:
            return type(self).__name__ + "(" + extra[0] + ")"
        parts = extra + children
        return type(self).__name__ + ("(\\n  " + "\\n  ".join(parts) + "\\n)" if parts else "()")'''


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--source', type=Path, required=True)
    parser.add_argument('--manifest', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    manifest_raw = args.manifest.read_bytes()
    manifest = json.loads(manifest_raw)
    assert len(manifest) == 15
    assert set(manifest) == {p.name for p in (args.source / 'heptatorch').glob('*.py')}
    args.output.mkdir(parents=True, exist_ok=False)
    rows = []
    for name, wanted in sorted(manifest.items()):
        path = args.source / 'heptatorch' / name
        original = path.read_bytes()
        assert pin(original) == wanted
        text = original.decode()
        replacements = []
        if name == 'nn.py':
            assert text.count(REPR_OLD) == 1
            replacements.append((REPR_OLD, REPR_NEW))
        if name == '_tensor.py':
            before = '_GRAD_NODE_TYPES = {'
            after = 'class RreluWithNoiseBackward0(_NativeGradNode):\n    __slots__ = ()\n\n\n' + before
            replacements.append((before, after))
            replacements.append(('    49: AccumulateGrad,\n}',
                                 '    49: AccumulateGrad,\n    52: RreluWithNoiseBackward0,\n}'))
        for before, after in replacements:
            assert text.count(before) == 1
            text = text.replace(before, after)
        inverse = text
        for before, after in reversed(replacements):
            assert inverse.count(after) == 1
            inverse = inverse.replace(after, before)
        assert inverse.encode() == original
        updated = text.encode()
        ast.parse(updated)
        put(args.output / 'client/heptatorch' / name, updated)
        assert path.read_bytes() == original
        rows.append(dict(path=name, before=pin(original), after=pin(updated),
                         replacements=replacements, complete_inverse_equal=True))
    candidate = {row['path']: row['after'] for row in rows}
    put(args.output / 'CLIENT15_MANIFEST.json', enc(candidate))
    report = dict(schema='heptatorch.rrelu.public-client-candidate.v2', status='PASS_PREPARED_SOURCE_ONLY',
                  parent_manifest=pin(manifest_raw), complete_files=15, relations=rows,
                  changed_files=['_tensor.py', 'nn.py'], public_native_tag=52, native_operation_kind=81,
                  kernel_or_tensor_arithmetic_in_Python=False, old_inputs_unchanged=True,
                  native_execution=False, fixed_Torch_reference_repeated=False)
    put(args.output / 'PREPARATION_REPORT.json', enc(report))
    print(json.dumps(dict(status=report['status'], client_files=15, changed_files=report['changed_files'])))


if __name__ == '__main__':
    main()
