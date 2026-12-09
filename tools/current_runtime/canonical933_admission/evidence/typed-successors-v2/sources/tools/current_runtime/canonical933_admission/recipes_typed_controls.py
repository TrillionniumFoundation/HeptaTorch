"""Exact whole-file derivation for ten explicit typed-unary control successes."""
import ast
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CONTRACT_PATH = ROOT / 'tests/typed_relu_controls/source-contract.json'
CONTRACT_SHA256 = '67e6309cc472bdd60228d5c877f6e33a3622d0eecef60c0afec102e2b1b5c95d'
sha = lambda raw: hashlib.sha256(raw).hexdigest()

def need(value, message):
    if not value:
        raise ValueError(message)

def functions(raw):
    lines = raw.splitlines(keepends=True)
    return {node.name: b''.join(lines[node.lineno-1:node.end_lineno]) for node in ast.parse(raw).body
        if isinstance(node, (ast.FunctionDef, ast.ClassDef, ast.AsyncFunctionDef))}

def contract():
    raw = CONTRACT_PATH.read_bytes()
    value = json.loads(raw)
    need(sha(raw) == CONTRACT_SHA256
        and value['schema'] == 'heptatorch.canonical933.typed-unary-control-source-contract.v1'
        and set(value['files']) == {'tests/typed_relu/run.py'}
        and value['replacement_sites'] == sum(len(row['replacements']) for row in value['files'].values()) == 6
        and value['original_numeric_cases'] == 776 and value['original_protocol_control_positions'] == 90
        and value['explicit_successors'] == 10
        and value['per_successor_census'] == dict(frames=10, owner_reads=5, mapping_reads=0),
        'exact original matrix, explicit successes and frozen physical denominator')
    for name, row in value['runtime_inputs'].items():
        body = (CONTRACT_PATH.parent / name).read_bytes()
        need(len(body) == row['bytes'] and sha(body) == row['sha256'], 'complete declared control helper: ' + name)
    return raw, value

def apply(relative, source_bytes):
    need(type(source_bytes) is bytes, 'complete actual metadata-and-semantic-derived source')
    relative = Path(relative).as_posix()
    raw, policy = contract()
    row = policy['files'].get(relative)
    proof = dict(schema='heptatorch.canonical933.typed-unary-control-source-derivation.v1',
        path=relative, status='SOURCE_DERIVATION_ONLY_NATIVE_NOT_RUN', input_sha256=sha(source_bytes),
        contract_sha256=sha(raw), native_execution_performed=False, original_numeric_cases_changed=False,
        original_numeric_expected_values_changed=False, original_wire_requests_changed=False,
        original_reference_matrices_trimmed=False)
    if row is None:
        return source_bytes, dict(proof, applied=False, derived_sha256=sha(source_bytes),
            unique_replacement_sites=[], affected_functions=[], whole_file_inverse_exact=True)
    before = functions(source_bytes)
    for name, pin in row['functions'].items():
        need(name in before, 'complete original observer function')
        if not pin['metadata_may_change_outside_exact_fragments']:
            need(len(before[name]) == pin['original_bytes'] and sha(before[name]) == pin['original_sha256'],
                'entire prior control comparator remains exact')
    current = source_bytes
    for site in row['replacements']:
        old, new = site['before'].encode(), site['after'].encode()
        need(current.count(old) == site['expected_count'] == 1 and old in before[site['function']]
            and new not in current, 'unique original control/reference fragment')
        current = current.replace(old, new, 1)
    restored = current
    for site in reversed(row['replacements']):
        old, new = site['before'].encode(), site['after'].encode()
        need(restored.count(new) == 1, 'unique complete successor inverse fragment')
        restored = restored.replace(new, old, 1)
    need(restored == source_bytes, 'every prior physical observer byte restored')
    after = functions(current)
    need(list(before) == list(after), 'all original definitions and ordering retained')
    changed = [name for name in before if before[name] != after[name]]
    need(set(changed) == set(row['functions']), 'only the declared four observer functions change')
    for name in changed:
        wanted = before[name]
        for site in row['replacements']:
            if site['function'] == name:
                wanted = wanted.replace(site['before'].encode(), site['after'].encode(), 1)
        need(wanted == after[name], 'every unlisted function byte remains exact')
    compile(current, relative, 'exec')
    return current, dict(proof, applied=True, derived_sha256=sha(current), unique_replacement_sites=row['replacements'],
        affected_functions=changed, actual_function_before_sha256={name: sha(before[name]) for name in changed},
        actual_function_after_sha256={name: sha(after[name]) for name in changed}, whole_file_inverse_exact=True,
        original_function_contract=row['functions'], original_numeric_cases=776,
        original_protocol_control_positions=90, explicit_successors=10,
        old_unary_refusals_all_passed=False, full_project_status='HOLD')

def restore(relative, derived_bytes):
    _, policy = contract()
    row = policy['files'].get(Path(relative).as_posix())
    previous = derived_bytes
    if row is not None:
        for site in reversed(row['replacements']):
            old, new = site['before'].encode(), site['after'].encode()
            need(previous.count(new) == 1, 'one complete inverse fragment')
            previous = previous.replace(new, old, 1)
    current, proof = apply(relative, previous)
    need(current == derived_bytes, 'whole-file forward/inverse round trip')
    return previous, proof
