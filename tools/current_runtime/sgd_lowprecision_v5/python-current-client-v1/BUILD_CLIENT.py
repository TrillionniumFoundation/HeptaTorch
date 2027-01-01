#!/usr/bin/env python3
"""Route reduced-precision SGD through HIA version 5 without tensor arithmetic."""
import ast
import hashlib
import json
import os
from pathlib import Path
import stat

ROOT = Path('/workspace/library-files/heptatorch-execution-cp175')
PARENT = ROOT / 'frontend-rankn-sgd-v1/overlap-order-repair-v1/client/heptatorch'
OUT = Path(__file__).resolve().parent
EXPECTED_OPTIM = (41570, '0dca595e1fb925080ebbb40b4fb1bc2b97ec8def4c24bcc5a09f9fbd55138812')


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(body):
    return {'bytes': len(body), 'sha256': hashlib.sha256(body).hexdigest(), 'git_blob_sha': hashlib.sha1(b'blob ' + str(len(body)).encode() + b'\0' + body).hexdigest()}


def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2) + '\n').encode()


def physical(path):
    s = path.lstat()
    need(stat.S_ISREG(s.st_mode) and not path.is_symlink(), 'ordinary client source')
    return tuple(getattr(s, k) for k in ('st_dev', 'st_ino', 'st_mode', 'st_size', 'st_mtime_ns', 'st_ctime_ns'))


def write(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as stream:
        need(stream.write(raw) == len(raw), 'whole write')
        stream.flush()
        os.fsync(stream.fileno())
    need(path.read_bytes() == raw, 'whole output reread')


def main():
    target = OUT / 'client/heptatorch'
    need(not target.exists(), 'new client candidate')
    parents = {}
    for path in sorted(PARENT.glob('*.py')):
        before = physical(path)
        raw = path.read_bytes()
        need(before == physical(path) and len(raw) == before[3], 'stable complete parent')
        parents[path.name] = (path, before, raw)
    need(len(parents) == 14, 'complete client14')
    raw = parents['optim.py'][2]
    need((len(raw), pin(raw)['sha256']) == EXPECTED_OPTIM, 'fixed reviewed parent optimizer')
    before = raw.decode()
    after = before
    edits = []

    def replace(old, new):
        nonlocal after
        need(after.count(old) == 1 and new not in after, 'one exact optimizer edit')
        after = after.replace(old, new)
        edits.append({'before': old, 'after': new, 'count': 1})

    replace('version-4 native command for momentum, dampening, Nesterov, weight decay and\nmaximization.',
            'version-4 native command for F32/F64 and version 5 for Half/BFloat16,\nincluding momentum, dampening, Nesterov, weight decay and maximization.')
    replace('from ._tensor import Tensor, float32, float64',
            'from ._tensor import Tensor, float16, bfloat16, float32, float64')
    replace('Native SGD for rank-0..64 F32/F64 leaves in one TensorSession.',
            'Native SGD for rank-0..64 Half/BFloat16/F32/F64 leaves in one session.')
    replace('Groups may override the scalar options and contain both dtypes.',
            'Groups may override scalar options and mix the four floating dtypes.')
    replace('if metadata.dtype not in (float32, float64):\n                    raise TypeError("SGD currently requires native F32 or F64 parameters")',
            'if metadata.dtype not in (float16, bfloat16, float32, float64):\n                    raise TypeError("SGD requires native Half, BFloat16, F32 or F64 parameters")')
    replace('for parameter, handle, values, buffer, buffer_handle in active:\n                    rows = self._session.native.request([\n                        (61130, 4, handle, buffer_handle, payload)])',
            'for parameter, handle, values, buffer, buffer_handle in active:\n                    dtype = parameter.dtype\n                    command_version = 5 if dtype in (float16, bfloat16) else 4\n                    rows = self._session.native.request([\n                        (61130, command_version, handle, buffer_handle, payload)])')
    replace('if version != 4 or semantic_error not in (0, 611302, 611303, 611304):',
            'if version != command_version or semantic_error not in (0, 611302, 611303, 611304):')
    replace('raise RuntimeError(\n                            "value cannot be converted to type float without overflow")',
            'scalar_type = ("c10::Half" if dtype is float16 else\n                                       "c10::BFloat16" if dtype is bfloat16 else "float")\n                        raise RuntimeError(\n                            "value cannot be converted to type " + scalar_type + " without overflow")')
    replace('or any(len(parameter.metadata().shape) > 4 for parameter in group["params"])',
            'or any(len(meta.shape) > 4 or meta.dtype in (float16, bfloat16)\n                          for parameter in group["params"]\n                          for meta in (parameter.metadata(),))')
    inverse = after
    for edit in reversed(edits):
        need(inverse.count(edit['after']) == 1, 'exact reverse optimizer edit')
        inverse = inverse.replace(edit['after'], edit['before'])
    need(inverse == before, 'complete optimizer inverse')
    old_ast = ast.parse(before)
    new_ast = ast.parse(after)
    old_adam = next(node for node in old_ast.body if isinstance(node, ast.ClassDef) and node.name == 'Adam')
    new_adam = next(node for node in new_ast.body if isinstance(node, ast.ClassDef) and node.name == 'Adam')
    need(ast.get_source_segment(before, old_adam) == ast.get_source_segment(after, new_adam), 'whole Adam body byte-identical')
    outputs = []
    for name, (path, identity, body) in parents.items():
        new = after.encode() if name == 'optim.py' else body
        ast.parse(new)
        destination = target / name
        write(destination, new)
        outputs.append({'name': name, 'parent': pin(body), 'candidate': pin(new), 'whole_body_unchanged': new == body})
        need(physical(path) == identity and path.read_bytes() == body and physical(path) == identity, 'complete parent preserved')
    relation = {'schema': 'heptatorch.current-client.SGD-v5.complete-source-relation.v1', 'status': 'PASS_SOURCE_ONLY', 'parent': pin(before.encode()), 'candidate': pin(after.encode()), 'before_utf8': before, 'after_utf8': after, 'edits': edits, 'complete_forward_inverse': True, 'complete_reverse_inverse': True, 'client_files': outputs, 'other13_complete_files_unchanged': True, 'whole_Adam_body_unchanged': True, 'tensor_arithmetic_added_in_Python': False, 'version4_dtypes': [0, 4], 'version5_dtypes': [5, 6], 'semantic_errors': [611302, 611303, 611304], 'numerical_qualification': False, 'lowprecision_native_qualification': False}
    write(OUT / 'CLIENT_SOURCE_RELATION.json', encode(relation))
    print(json.dumps({'status': relation['status'], 'optim': relation['candidate'], 'files': len(outputs), 'edits': len(edits), 'other13_unchanged': True, 'Adam_unchanged': True}, sort_keys=True), flush=True)


if __name__ == '__main__':
    main()
