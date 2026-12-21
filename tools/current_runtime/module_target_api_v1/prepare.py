"""Add fixed-upstream module path replacement and registration helpers."""
import ast, copy, hashlib, json, os
from pathlib import Path
D = Path(__file__).resolve().parent
BASE = Path('/workspace/HeptaTorch-root-shape-modules-v1/candidate-v5/heptatorch')
UPSTREAM = Path('/workspace/HeptaTorch-module-dict-api-v1/upstream/module.py')
NAMES = ('register_module', '_get_name', 'set_submodule')
def pin(data): return {'bytes': len(data), 'sha256': hashlib.sha256(data).hexdigest()}
def put(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as stream:
        stream.write(data); stream.flush(); os.fsync(stream.fileno())
def named(source): return {n.name: n for n in ast.parse(source).body if isinstance(n, (ast.FunctionDef, ast.ClassDef))}
def methods(node): return {n.name: n for n in node.body if isinstance(n, ast.FunctionDef)}
def dump(node): return ast.dump(node, include_attributes=False)
class BindingNames(ast.NodeTransformer):
    def visit_Attribute(self, node):
        if isinstance(node.value, ast.Attribute) and isinstance(node.value.value, ast.Name):
            if (node.value.value.id, node.value.attr, node.attr) == ('torch', 'nn', 'Module'):
                return ast.copy_location(ast.Name(id='Module', ctx=node.ctx), node)
        return self.generic_visit(node)
    def visit_AnnAssign(self, node):
        assert node.value is not None
        return ast.copy_location(ast.Assign(targets=[self.visit(node.target)], value=self.visit(node.value)), node)
def normalize(node):
    node = copy.deepcopy(node); node.returns = None
    for arg in node.args.posonlyargs + node.args.args + node.args.kwonlyargs + [node.args.vararg, node.args.kwarg]:
        if arg is not None: arg.annotation = None
    if node.body and isinstance(node.body[0], ast.Expr) and isinstance(node.body[0].value, ast.Constant) and isinstance(node.body[0].value.value, str): node.body.pop(0)
    return ast.fix_missing_locations(BindingNames().visit(node))
def main():
    old = (BASE / 'nn.py').read_bytes(); upstream = UPSTREAM.read_bytes()
    assert pin(old)['sha256'] == 'c860b75b10b1a51d27c75e0ddcca75a07c29bfe3e9a2119d8df2231736753f26'
    assert pin(upstream)['sha256'] == '6e1d498b3b1997725aae48fcda347149d2fa093f4f5854490268bb4af75b1b81'
    reference = methods(named(upstream.decode())['Module'])
    addition = ''.join(''.join('    ' + line + '\n' for line in ast.unparse(normalize(reference[name])).splitlines()) + '\n' for name in NAMES)
    marker = '    def get_submodule(self, target):'; before = old.decode(); assert before.count(marker) == 1
    alias = '    register_module = add_module\n\n'; assert before.count(alias) == 1
    after = before.replace(alias, '', 1).replace(marker, addition + marker, 1)
    assert after.replace(addition + marker, marker, 1).replace('    def __getattr__', alias + '    def __getattr__', 1) == before
    a, b = named(before), named(after); assert a.keys() == b.keys()
    for key in a:
        if key != 'Module': assert dump(a[key]) == dump(b[key]), key
    am, bm = methods(a['Module']), methods(b['Module']); assert set(bm) == set(am) | set(NAMES)
    for key in am: assert dump(am[key]) == dump(bm[key]), key
    old_members = [n for n in a['Module'].body if not (isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == 'register_module' for t in n.targets))]
    new_members = [n for n in b['Module'].body if not (isinstance(n, ast.FunctionDef) and n.name in NAMES)]
    assert [dump(n) for n in old_members] == [dump(n) for n in new_members]
    for key in NAMES: assert dump(bm[key]) == dump(normalize(reference[key])), key
    for path in sorted(BASE.glob('*.py')): put(D / 'candidate/heptatorch' / path.name, after.encode() if path.name == 'nn.py' else path.read_bytes())
    proof = {'status': 'PASS_SOURCE_MATCHED_MODULE_PATH_HELPERS', 'before': pin(old), 'after': pin(after.encode()), 'upstream': pin(upstream), 'new_method_definitions': list(NAMES), 'existing_static_register_module_alias_replaced_with_override_aware_wrapper': True, 'all_other_Module_class_body_nodes_unchanged': True, 'normalization': ['remove docstrings and type annotations', 'bind torch.nn.Module references to native-client Module'], 'new_method_AST_equal_to_normalized_fixed_upstream': True, 'complete_source_inverse': True, 'all_existing_methods_AST_unchanged': True, 'all_other_named_AST_unchanged': True, 'all_other_ten_modules_byte_identical': True, 'new_Torch_execution': False, 'new_native_execution': False, 'scope': 'ordinary acyclic Module registration and path replacement; inherited Module registration and get_submodule behavior remain the existing implementation'}
    put(D / 'change.json', (json.dumps(proof, indent=2, sort_keys=True) + '\n').encode()); put(D / 'before-nn.py', old)
    put(D / 'upstream-methods.py', ('\n\n'.join(ast.get_source_segment(upstream.decode(), reference[name]) for name in NAMES) + '\n').encode())
    print(json.dumps(proof))
if __name__ == '__main__': main()
