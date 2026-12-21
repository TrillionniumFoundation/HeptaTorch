"""A one-file, whole-AST-reversible Python transpose-property increment."""
import ast
import difflib
import hashlib
import json
from pathlib import Path
D = Path(__file__).resolve().parents[1]
B = D / 'baseline/heptatorch'
O = D / 'candidate-v1/heptatorch'
O.mkdir(parents=True, exist_ok=False)
def pin(raw): return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}
def enc(v): return (json.dumps(v, sort_keys=True, indent=2) + '\n').encode()
properties = (D / 'source/Tensor-properties.py').read_bytes()
helper = (D / 'source/warning-helper.py').read_bytes()
rows = []
for p in sorted(B.glob('*.py')):
    before = p.read_bytes()
    after = before
    if p.name == '_tensor.py':
        assert before.count(b'import weakref\n') == 1
        assert before.count(b'    def t(self):\n') == 1
        assert before.count(b'_REDUCTION_UNSPECIFIED = object()\n') == 1
        error_old = b'raise ValueError("t() accepts tensors with at most two dimensions")'
        error_new = b'raise RuntimeError(f"t() expects a tensor with <= 2 dimensions, but self is {rank}D")'
        assert before.count(error_old) == 1
        after = before.replace(b'import weakref\n', b'import weakref\nimport warnings\n', 1)
        after = after.replace(b'_REDUCTION_UNSPECIFIED = object()\n', helper + b'_REDUCTION_UNSPECIFIED = object()\n', 1)
        after = after.replace(b'    def t(self):\n', properties + b'    def t(self):\n', 1)
        after = after.replace(error_old, error_new, 1)
        inverse = after.replace(error_new, error_old, 1).replace(properties, b'', 1).replace(helper, b'', 1).replace(b'import weakref\nimport warnings\n', b'import weakref\n', 1)
        assert inverse == before
        old_tree, new_tree = ast.parse(before), ast.parse(after)
        reduced = ast.parse(after)
        reduced.body = [n for n in reduced.body if not (
            isinstance(n, ast.Import) and [a.name for a in n.names] == ['warnings']
            or isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id in {'_TRANSPOSE_WARNED', '_TRANSPOSE_WARNING_LOCK'} for t in n.targets)
            or isinstance(n, ast.FunctionDef) and n.name == '_warn_transpose_once')]
        oc = next(n for n in old_tree.body if isinstance(n, ast.ClassDef) and n.name == 'Tensor')
        nc = next(n for n in reduced.body if isinstance(n, ast.ClassDef) and n.name == 'Tensor')
        assert not any(isinstance(n, ast.FunctionDef) and n.name in {'T', 'mT'} for n in oc.body)
        additions = [n for n in nc.body if isinstance(n, ast.FunctionDef) and n.name in {'T', 'mT'}]
        assert len(additions) == 2 and all(len(n.decorator_list) == 1 and isinstance(n.decorator_list[0], ast.Name) and n.decorator_list[0].id == 'property' for n in additions)
        old_t = next(n for n in oc.body if isinstance(n, ast.FunctionDef) and n.name == 't')
        nc.body = [old_t if isinstance(n, ast.FunctionDef) and n.name == 't' else n for n in nc.body if n not in additions]
        assert ast.dump(old_tree, include_attributes=False) == ast.dump(reduced, include_attributes=False)
        delta = D / 'delta'; delta.mkdir(exist_ok=True)
        (delta / '_tensor.py.before').write_bytes(before)
        (delta / '_tensor.py.after').write_bytes(after)
        (delta / 'production.patch').write_text(''.join(difflib.unified_diff(before.decode().splitlines(True), after.decode().splitlines(True), fromfile='_tensor.py.before', tofile='_tensor.py.after')))
    else:
        assert after == before
    (O / p.name).write_bytes(after)
    rows.append({'name': p.name, 'before': pin(before), 'after': pin(after), 'whole_inverse': True})
assert len(rows) == 12
report = {'status': 'PASS_ONE_FILE_TRANSPOSE_PROPERTIES_FULL_INVERSE', 'modules': rows,
          'only_existing_method_changed': 'Tensor.t: RuntimeError and upstream rank message',
          'new_properties': ['Tensor.T', 'Tensor.mT'],
          'warning_helper': 'Three independently once-per-module warning sites; serialized by a lock; emitted before native view dispatch.',
          'all_other_existing_AST_identical': True, 'functional_t_transpose_unchanged': True,
          'nn_hooks_unchanged': True, 'native_changed': False, 'default_changed': False,
          'source33': False, 'original35': False}
(D / 'delta/report.json').write_bytes(enc(report))
profile = json.loads((D / 'baseline-v2-profile.json').read_bytes())
profile['variant'] = 'candidate-v1'
profile['bindings'] = str(O)
profile['modules'] = {p.name: pin(p.read_bytes()) for p in sorted(O.glob('*.py'))}
(D / 'candidate-v1-profile.json').write_bytes(enc(profile))
print(json.dumps({'status': report['status'], 'changed': next(r for r in rows if r['name'] == '_tensor.py'), 'modules': len(rows)}, sort_keys=True))
