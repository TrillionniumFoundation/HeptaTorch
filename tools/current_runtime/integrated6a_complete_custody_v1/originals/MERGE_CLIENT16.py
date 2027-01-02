#!/usr/bin/env python3
"""Combine frozen clients, retaining complete source relations and all numerical bodies."""
import argparse, ast, hashlib, json, os, stat
from pathlib import Path

MANIFESTS = {
    'optimizer': (2891, '243c6c90649b7bb26ab5c3c2b5192a5f2d7a3014ad7c2f066b33439b67f34dad'),
    'graph': (2683, '69b674be99393761f5240ea86da12f6fa0ccbfdfa0ff7cc417a588dce8260e34'),
    'rrelu': (2880, 'f45c87bcc10ee525f930595c9f889038c1bc76b56ae27821266abfe4565e00d1'),
}
NODE = b'class RreluWithNoiseBackward0(_NativeGradNode):\n    __slots__ = ()\n\n\n'
MAP = b'    52: RreluWithNoiseBackward0,\n'


def pin(raw):
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest(),
            'git_blob_sha': hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()}


def enc(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + '\n').encode()


def read(path, expected=None):
    assert not any(p.is_symlink() for p in (path, *path.parents))
    fields = lambda s: tuple(str(getattr(s, key)) for key in ('st_dev', 'st_ino', 'st_mode', 'st_nlink', 'st_size', 'st_mtime_ns', 'st_ctime_ns'))
    with path.open('rb') as stream:
        first = os.fstat(stream.fileno())
        assert stat.S_ISREG(first.st_mode) and first.st_nlink == 1
        raw = stream.read()
        assert stream.read() == b''
        final = os.fstat(stream.fileno())
    assert fields(first) == fields(final) == fields(path.lstat()) and len(raw) == first.st_size
    if expected is not None:
        assert pin(raw) == expected
    return raw, {'path': str(path), 'content': pin(raw), 'physical_fields_as_strings': fields(first)}


def put(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as stream:
        assert stream.write(raw) == len(raw)
        stream.flush()
        os.fsync(stream.fileno())
    assert read(path)[0] == raw


def methods(raw):
    found = {}
    def visit(body, prefix=''):
        for node in body:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                key = prefix + node.name
                if not isinstance(node, ast.ClassDef):
                    found[key] = ast.dump(node, include_attributes=False)
                visit(node.body, key + '.')
    visit(ast.parse(raw).body)
    return found


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    for role in MANIFESTS:
        parser.add_argument('--' + role, type=Path, required=True)
        parser.add_argument('--' + role + '-manifest', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    assert not args.output.exists()
    args.output.mkdir(parents=True)
    sources, observed, manifest_pins = {}, {}, {}
    for role, wanted in MANIFESTS.items():
        root, path = getattr(args, role), getattr(args, role + '_manifest')
        raw, version = read(path)
        assert (len(raw), hashlib.sha256(raw).hexdigest()) == wanted
        manifest = json.loads(raw)
        assert set(manifest) == {p.relative_to(root).as_posix() for p in root.rglob('*') if p.is_file()}
        observed[str(path)] = (raw, version)
        manifest_pins[role] = version
        sources[role] = {}
        for name, content in sorted(manifest.items()):
            assert not Path(name).is_absolute() and '..' not in Path(name).parts
            body, version = read(root / name, content)
            ast.parse(body)
            observed[str(root / name)] = (body, version)
            sources[role][name] = body
    opt, graph, rrelu = (sources[n] for n in ('optimizer', 'graph', 'rrelu'))
    assert len(opt) == 15 and len(graph) == 14 and len(rrelu) == 15
    assert graph['optim.py'] == rrelu['optim.py']
    for name in set(opt) & set(graph):
        if name not in {'__init__.py', '_functional.py', '_tensor.py'}:
            assert opt[name] == graph[name]
    for name in set(opt) & set(rrelu):
        if name not in {'_functional.py', '_tensor.py', 'nn.py'}:
            assert opt[name] == rrelu[name]
    base = opt['_tensor.py']
    assert base.count(b'_GRAD_NODE_TYPES = {') == 1
    reference = base.replace(b'_GRAD_NODE_TYPES = {', NODE + b'_GRAD_NODE_TYPES = {')
    assert reference.count(b'    49: AccumulateGrad,\n}') == 1
    reference = reference.replace(b'    49: AccumulateGrad,\n}', b'    49: AccumulateGrad,\n' + MAP + b'}')
    assert reference == rrelu['_tensor.py']
    tensor = graph['_tensor.py']
    assert tensor.count(b'_GRAD_NODE_TYPES = {') == 1 and tensor.count(b'    51: StackBackward0,\n}') == 1
    tensor = tensor.replace(b'_GRAD_NODE_TYPES = {', NODE + b'_GRAD_NODE_TYPES = {')
    tensor = tensor.replace(b'    51: StackBackward0,\n}', b'    51: StackBackward0,\n' + MAP + b'}')
    assert tensor.count(NODE) == tensor.count(MAP) == 1
    assert tensor.replace(NODE, b'').replace(MAP, b'') == graph['_tensor.py']
    assert methods(tensor) == methods(graph['_tensor.py'])
    original_methods, graph_methods = methods(base), methods(graph['_tensor.py'])
    assert set(original_methods) == set(graph_methods)
    changed_methods = [n for n in original_methods if original_methods[n] != graph_methods[n]]
    assert changed_methods == ['_native_owned_grad_node']
    functional = opt['_functional.py']
    assert graph['_functional.py'].startswith(functional) and rrelu['_functional.py'].startswith(functional)
    join_suffix, activation_suffix = graph['_functional.py'][len(functional):], rrelu['_functional.py'][len(functional):]
    assert join_suffix and activation_suffix == b'\n\nfrom ._activation_rrelu import rrelu\n'
    combined = functional + join_suffix + activation_suffix
    assert combined[:-len(activation_suffix)] == graph['_functional.py']
    assert functional + combined[len(functional) + len(join_suffix):] == rrelu['_functional.py']
    assert graph['__init__.py'].startswith(opt['__init__.py'])
    data = dict(opt)
    data.update({'__init__.py': graph['__init__.py'], '_functional.py': combined, '_tensor.py': tensor,
                 'nn.py': rrelu['nn.py'], '_activation_rrelu.py': rrelu['_activation_rrelu.py']})
    assert len(data) == 16 and 'optim.py' not in data
    changed = sorted(n for n in opt if data[n] != opt[n])
    assert changed == ['__init__.py', '_functional.py', '_tensor.py', 'nn.py']
    for name, body in sorted(data.items()):
        ast.parse(body)
        put(args.output / 'client/heptatorch' / name, body)
    manifest = {n: pin(b) for n, b in sorted(data.items())}
    put(args.output / 'CLIENT16_MANIFEST.json', enc(manifest))
    for path, (raw, version) in observed.items():
        final, after = read(Path(path))
        assert final == raw and after == version
    relation = {'schema': 'heptatorch.integrated.client16.whole-relations.v1', 'status': 'PASS_SOURCE_ONLY',
        'parent_manifests': manifest_pins, 'complete_input_files': len(observed),
        'all_input_versions_unchanged': True, 'client_files': 16, 'unchanged_optimizer_client_files': 11,
        'optimizer_package_and_scheduler_bytes_unchanged': True, 'numerical_code_added': False,
        'variable_parent_method_preserved': changed_methods[0], 'all_other_tensor_methods_unchanged': True,
        'RReLU_node_addition_inverse_equal': True, 'functional_suffix_inverses_equal': True,
        'complete_modified_sources': {n: {'optimizer_before': opt[n].decode(), 'after': data[n].decode(),
            'graph_parent': graph[n].decode(), 'rrelu_parent': rrelu[n].decode()} for n in changed},
        'new_activation_source': data['_activation_rrelu.py'].decode(), 'complete_outputs': manifest}
    put(args.output / 'COMPLETE_CLIENT_RELATION.json', enc(relation))
    print(json.dumps({'status': relation['status'], 'files': 16, 'changed': changed,
                      'manifest': pin(enc(manifest)), 'relation': pin(enc(relation))}, sort_keys=True))


if __name__ == '__main__':
    main()
