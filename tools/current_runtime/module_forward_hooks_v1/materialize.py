"""Materialize local eager Module hooks from complete fixed upstream sources."""
import argparse
import ast
import copy
import hashlib
import json
from pathlib import Path

UPSTREAM_MODULE = '6e1d498b3b1997725aae48fcda347149d2fa093f4f5854490268bb4af75b1b81'
UPSTREAM_HOOKS = '064ae1092e3f8ca6653a1ad56fe4b2d586303fe232ba1865505efd1be1e910c5'
BEFORE_NN = '82cb2c5053d0e4153258ab51c796614ea942330cf8f4992d0d5d48066c887c15'
REGISTRIES = ('_forward_hooks', '_forward_hooks_with_kwargs',
              '_forward_hooks_always_called', '_forward_pre_hooks',
              '_forward_pre_hooks_with_kwargs')

def pin(raw):
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}

def named(tree):
    return {node.name: node for node in tree.body
            if isinstance(node, (ast.ClassDef, ast.FunctionDef))}

def dump(node):
    return ast.dump(node, include_attributes=False)

class StripTypesDocs(ast.NodeTransformer):
    def visit_FunctionDef(self, node):
        node = self.generic_visit(node)
        node.returns = None
        node.type_comment = None
        if node.body and isinstance(node.body[0], ast.Expr) and isinstance(
                node.body[0].value, ast.Constant) and isinstance(
                node.body[0].value.value, str):
            node.body.pop(0)
        return node
    def visit_ClassDef(self, node):
        node = self.generic_visit(node)
        if node.body and isinstance(node.body[0], ast.Expr) and isinstance(
                node.body[0].value, ast.Constant) and isinstance(
                node.body[0].value.value, str):
            node.body.pop(0)
        return node
    def visit_arg(self, node):
        node.annotation = None
        node.type_comment = None
        return node
    def visit_AnnAssign(self, node):
        if node.value is None:
            return None
        return ast.copy_location(ast.Assign(
            targets=[node.target], value=node.value), node)

def normalized(node):
    return ast.fix_missing_locations(StripTypesDocs().visit(copy.deepcopy(node)))

def global_test(node):
    if isinstance(node, ast.Name):
        return node.id.startswith('_global_')
    return any(global_test(child) for child in ast.iter_child_nodes(node))

class LocalOnly(ast.NodeTransformer):
    """Delete only global hook operands from the retained forward branches."""
    def visit_BoolOp(self, node):
        node.values = [self.visit(value) for value in node.values
                       if not global_test(value)]
        assert node.values
        return node.values[0] if len(node.values) == 1 else node
    def visit_Tuple(self, node):
        node.elts = [self.visit(value) for value in node.elts
                     if not global_test(value)]
        return node

def project_call(upstream):
    result = copy.deepcopy(upstream)
    assert len(result.body) == 7
    assert isinstance(result.body[4], ast.FunctionDef)
    assert result.body[4].name == 'inner'
    assert isinstance(result.body[6], ast.Try)
    result.body[0] = ast.parse('forward_call = self.forward').body[0]
    result.body[1].test = ast.parse(
        'not (self._forward_hooks or self._forward_pre_hooks)', mode='eval').body
    inner = result.body[4]
    assert len(inner.body) == 13
    inner.body = [inner.body[i] for i in (0, 5, 8, 9, 12)]
    inner = LocalOnly().visit(inner)
    result.body[4] = inner
    handler = result.body[6].handlers[0]
    assert len(handler.body) == 3
    assert isinstance(handler.body[0], ast.For)
    assert isinstance(handler.body[1], ast.For)
    handler.body = handler.body[1:]
    result.body = result.body[:5] + [result.body[6]]
    result = normalized(result)
    for node in ast.walk(result):
        if isinstance(node, ast.Name):
            assert not node.id.startswith('_global_')
            assert node.id not in ('torch', 'BackwardHook')
        if isinstance(node, ast.Attribute):
            assert 'backward' not in node.attr
    return result

def write_new(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        raise FileExistsError(str(path))
    path.write_bytes(raw)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--inputs', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    root, out = args.inputs.resolve(), args.output.resolve()
    assert not out.exists(), 'output must be absent'
    before = (root / 'before/heptatorch/nn.py').read_bytes()
    module_raw = (root / 'upstream/module.py').read_bytes()
    hooks_raw = (root / 'upstream/hooks.py').read_bytes()
    assert pin(before)['sha256'] == BEFORE_NN
    assert pin(module_raw)['sha256'] == UPSTREAM_MODULE
    assert pin(hooks_raw)['sha256'] == UPSTREAM_HOOKS
    old = before.decode()
    upstream_methods = named(named(ast.parse(module_raw))['Module'])
    old_methods = named(named(ast.parse(old))['Module'])
    projected = {
        'register_forward_pre_hook': normalized(upstream_methods['register_forward_pre_hook']),
        'register_forward_hook': normalized(upstream_methods['register_forward_hook']),
        '_call_impl': project_call(upstream_methods['_call_impl']),
    }
    for name in projected:
        assert name not in old_methods
    handle = normalized(named(ast.parse(hooks_raw))['RemovableHandle'])
    handle_src = ('"""Weak removal handles for local Module forward hooks.\n\n'
                  'Derived from fixed PyTorch source; its license accompanies the source capsule.\n'
                  '"""\nfrom collections import OrderedDict\nimport weakref\n\n\n'
                  + ast.unparse(handle) + '\n')
    lines = old.splitlines(keepends=True)
    offsets = [0]
    for line in lines:
        offsets.append(offsets[-1] + len(line))
    init = old_methods['__init__']
    call = old_methods['__call__']
    init_end = offsets[init.end_lineno]
    call_start, call_end = offsets[call.lineno - 1], offsets[call.end_lineno]
    import_anchor = 'from ._native import ProtocolError, reference\n'
    assert old.count(import_anchor) == 1
    import_end = old.index(import_anchor) + len(import_anchor)
    new_call = '    def __call__(self, *args, **kwargs):\n        return self._call_impl(*args, **kwargs)\n'
    new_methods = '\n'.join(
        '\n'.join('    ' + line if line else '' for line in ast.unparse(node).splitlines()) + '\n'
        for node in projected.values())
    edits = [
        {'start': import_end, 'end': import_end, 'before': '',
         'after': 'from ._hooks import RemovableHandle\n', 'kind': 'handle-import'},
        {'start': init_end, 'end': init_end, 'before': '',
         'after': ''.join('        object.__setattr__(self, "' + name
                          + '", OrderedDict())\n' for name in REGISTRIES),
         'kind': 'five-local-hook-registries'},
        {'start': call_start, 'end': call_end,
         'before': old[call_start:call_end],
         'after': new_call + '\n' + new_methods,
         'kind': 'local-eager-forward-dispatch'},
    ]
    result = old
    for edit in sorted(edits, key=lambda row: row['start'], reverse=True):
        assert result[edit['start']:edit['end']] == edit['before']
        result = result[:edit['start']] + edit['after'] + result[edit['end']:]
    reverse = result
    for edit in edits:
        assert reverse.count(edit['after']) == 1
        reverse = reverse.replace(edit['after'], edit['before'], 1)
    assert reverse == old
    old_top, new_top = named(ast.parse(old)), named(ast.parse(result))
    assert old_top.keys() == new_top.keys()
    for name in old_top:
        if name != 'Module':
            assert dump(old_top[name]) == dump(new_top[name]), name
    new_methods_ast = named(new_top['Module'])
    assert set(new_methods_ast) == set(old_methods) | set(projected)
    for name, node in old_methods.items():
        if name not in ('__init__', '__call__'):
            assert dump(node) == dump(new_methods_ast[name]), name
    assert dump(ast.Module(body=new_methods_ast['__init__'].body[:-5], type_ignores=[])) == dump(
        ast.Module(body=old_methods['__init__'].body, type_ignores=[]))
    for name, node in projected.items():
        assert dump(node) == dump(new_methods_ast[name]), name
    assert dump(handle) == dump(named(ast.parse(handle_src))['RemovableHandle'])
    out.mkdir(parents=True)
    other = []
    for path in sorted((root / 'before/heptatorch').glob('*.py')):
        raw = result.encode() if path.name == 'nn.py' else path.read_bytes()
        write_new(out / 'heptatorch' / path.name, raw)
        if path.name != 'nn.py':
            other.append({'name': path.name, **pin(raw)})
    assert len(other) == 10
    write_new(out / 'heptatorch/_hooks.py', handle_src.encode())
    proof = {
        'status': 'PASS_COMPLETE_SOURCE_INVERSE_AND_DECLARED_UPSTREAM_PROJECTION',
        'before': pin(before), 'after': pin(result.encode()),
        'new_handle': pin(handle_src.encode()),
        'upstream_module': pin(module_raw), 'upstream_hooks': pin(hooks_raw),
        'exact_whole_file_reverse': True, 'edits': edits,
        'unchanged_other_ten_modules': other,
        'all_other_existing_Module_methods_and_top_level_nodes_unchanged': True,
        'registration_methods_AST_equal_after_type_doc_removal': True,
        'RemovableHandle_AST_equal_after_type_doc_removal': True,
        'call_projection': {
            'forward_call': 'self.forward (ordinary eager, no tracing)',
            'fast_path': 'local forward and pre-forward hooks only',
            'retained_inner_statements': [0, 5, 8, 9, 12],
            'global_operands': 'removed from retained local branches',
            'except_handler': 'retain local always-call loop and original raise',
            'compiler_shortcut': 'absent; no compiler execution is implemented',
        },
        'new_Torch_execution': False, 'new_native_execution': False,
        'full_rewrite_complete': False,
    }
    write_new(out / 'change.json', (json.dumps(proof, indent=2) + '\n').encode())
    print(json.dumps({'status': proof['status'], 'after': proof['after'],
                      'handle': proof['new_handle'], 'unchanged_modules': len(other)}))

if __name__ == '__main__':
    main()
