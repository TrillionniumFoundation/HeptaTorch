#!/usr/bin/env python3
"""Execute the actual unchanged source-inverse admission prefix on all eleven original inputs."""
import ast
import hashlib
import json
from pathlib import Path
import shutil
import types

ROOT = Path(__file__).resolve().parent

def pin(path):
    raw = path.read_bytes()
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def load(path, name):
    m = types.ModuleType(name)
    m.__file__ = str(path)
    exec(compile(path.read_bytes(), str(path), 'exec'), m.__dict__)
    return m

def prefix(module, path):
    tree = ast.parse(path.read_bytes())
    main = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'main_check')
    kept = []
    for node in main.body:
        if isinstance(node, ast.Assign) and any(isinstance(n, ast.Name) and n.id == 'coordinator' for n in node.targets):
            break
        kept.append(node)
    assert len(kept) == 8 and len(kept) < len(main.body)
    main.body = kept
    namespace = dict(module.__dict__)
    exec(compile(ast.fix_missing_locations(ast.Module(body=[main], type_ignores=[])),
                 str(path) + ':complete-original-source-prefix', 'exec'), namespace)
    return namespace['main_check'], ast.dump(main, include_attributes=False)

def inventory(root):
    return {str(p.relative_to(root)): pin(p) for p in sorted(root.rglob('*')) if p.is_file()}

def invoke(m, function, stage):
    reader = m.Reader()
    args = types.SimpleNamespace(application=stage, evidence=stage, source_root=stage)
    error = None
    try:
        function(args, {}, reader)
    except ValueError as e:
        error = str(e)
    return dict(error=error, complete_files=len(reader.inputs), inputs=reader.inputs)

def main():
    original_path, fixed_path = ROOT / 'ci_report_original.py', ROOT / 'ci_report_fixed.py'
    original = load(original_path, 'actual_original_ci_joint')
    fixed = load(fixed_path, 'actual_canonical_fixed_ci_joint')
    old_prefix, old_ast = prefix(original, original_path)
    new_prefix, new_ast = prefix(fixed, fixed_path)
    stage = ROOT / 'fixture'
    repository = stage / 'repository'
    derive = load(repository / 'tests/triangle_write_views_generator131_ci_v1/derive.py', 'actual_complete_ci_derivation')
    target = repository / 'tests/triangle_write_views_generator131_default_ci_v1'
    proof = derive.write(repository, target)
    before = inventory(stage)
    decoded = json.loads((target / 'complete-source-inverses.json').read_bytes())
    assert len(derive.PINS) == 11 and all(isinstance(v, tuple) and len(v) == 2 for v in derive.PINS.values())
    assert [k for k in proof if proof[k] != decoded[k]] == ['original_inputs']
    assert fixed.json_bytes(decoded) == fixed.json_bytes(proof)
    old = invoke(original, old_prefix, stage)
    assert old['error'] == 'every original whole-source inverse is reproduced' and old['complete_files'] == 12
    new = invoke(fixed, new_prefix, stage)
    assert new['error'] is None and new['complete_files'] == 12 and old['inputs'] == new['inputs']
    controls = []
    for name in ('changed-input-sha256', 'changed-boolean-to-integer', 'extra-proof-field'):
        private = ROOT / ('private-' + name)
        shutil.copytree(stage, private)
        path = private / 'repository/tests/triangle_write_views_generator131_default_ci_v1/complete-source-inverses.json'
        value = json.loads(path.read_bytes())
        if name == 'changed-input-sha256':
            key = next(iter(value['original_inputs']))
            old_sha = value['original_inputs'][key][1]
            value['original_inputs'][key][1] = ('0' if old_sha[0] != '0' else '1') + old_sha[1:]
        elif name == 'changed-boolean-to-integer':
            assert value['original_4035_persistent_frames_preserved'] is True
            value['original_4035_persistent_frames_preserved'] = 1
        else:
            value['unqualified_extra_field'] = True
        path.write_text(json.dumps(value, sort_keys=True, indent=2) + '\n')
        changed = [key for key, val in inventory(private).items() if before[key] != val]
        assert changed == ['repository/tests/triangle_write_views_generator131_default_ci_v1/complete-source-inverses.json']
        observed = invoke(fixed, new_prefix, private)
        assert observed['error'] == 'every original whole-source inverse is reproduced' and observed['complete_files'] == 12
        controls.append(dict(name=name, changed_files=changed, exact_rejection=observed))
    assert inventory(stage) == before
    result = dict(status='PASS_ACTUAL_ORIGINAL11_SOURCE_JSON_BOUNDARY_AND_THREE_INTEGRITY_CONTROLS',
        original_source=pin(original_path), corrected_source=pin(fixed_path),
        original_deriver=pin(repository / 'tests/triangle_write_views_generator131_ci_v1/derive.py'),
        complete_fixture_inventory=before, source_inputs=len(derive.PINS),
        original_actual_failure=old, corrected_actual_prefix=new, controls=controls,
        exact_tuple_array_serialization_boundary_only=True, all_original_fields_and_values_preserved=True,
        bool_integer_type_difference_rejected=True, all_original_inputs_unchanged=True,
        native_or_Torch_executed=False, full_joint_main_check_executed=False,
        complete_original_source_inverse_boundary_executed=True,
        prefix_original_AST_sha256=hashlib.sha256(old_ast.encode()).hexdigest(),
        prefix_corrected_AST_sha256=hashlib.sha256(new_ast.encode()).hexdigest())
    (ROOT / 'actual-json-boundary-validation.json').write_text(json.dumps(result, sort_keys=True, indent=2) + '\n')
    print(json.dumps({k:result[k] for k in ('status','source_inputs','bool_integer_type_difference_rejected',
                                          'native_or_Torch_executed','full_joint_main_check_executed')}))

if __name__ == '__main__':
    main()
