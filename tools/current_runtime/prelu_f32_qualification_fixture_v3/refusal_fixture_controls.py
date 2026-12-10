#!/usr/bin/env python3
"""Verify the complete explicit private-scalar fixture derivation; no native claim."""
import ast
import copy
import hashlib
import importlib.util
import json
from pathlib import Path


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def restore(raw, record, original):
    assert sha(raw) == record['derived_sha256'], 'whole derived file identity'
    recovered = raw
    for edit in reversed(record['edits']):
        offset = edit['after_byte_offset']
        after, before = edit['after'].encode(), edit['before'].encode()
        assert recovered[offset:offset+len(after)] == after, 'exact whole-file inverse span'
        recovered = recovered[:offset] + before + recovered[offset+len(after):]
    assert sha(original) == record['original_sha256'], 'whole original file identity'
    assert recovered == original, 'entire original file recovered byte for byte'
    return recovered


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    exec(compile(path.read_bytes(), str(path), 'exec', dont_inherit=True, optimize=0), result.__dict__)
    return result


def functions(raw):
    text = raw.decode()
    lines = text.splitlines(keepends=True)
    return {node.name: ''.join(lines[node.lineno-1:node.end_lineno]).encode()
            for node in ast.parse(text).body if isinstance(node, ast.FunctionDef)}


def expected_refusals(original, operator):
    rows = copy.deepcopy(original)
    for row in rows:
        if operator == 'glu' and row['dtype'] == 3:
            row['shape'], row['root_hex'] = [], bytes(8).hex()
        if operator == 'prelu':
            if row['input_dtype'] == 3:
                row['shape'], row['input_hex'] = [], bytes(8).hex()
            if row['weight_dtype'] == 3:
                row['weight_shape'], row['weight_hex'] = [], bytes(8).hex()
    return rows


def verify(here):
    here = Path(here)
    root = here.parents[2]
    proof = json.loads((here / 'refusal-fixture-derivation.json').read_bytes())
    assert proof['schema'] == 'heptatorch.private-scalar-refusal-fixture-derivation.v2'
    operator = proof['operator']
    assert operator in ('glu', 'prelu')
    previous = root / proof['original_directory']
    original_contract = (previous / 'source-contract.json').read_bytes()
    assert sha(original_contract) == proof['original_source_contract_sha256']
    contract = json.loads(original_contract)
    if 'binding_pin_revision' in proof:
        revision = proof['binding_pin_revision']
        restore((here / 'input-contract.json').read_bytes(), revision,
                (root / revision['original_path']).read_bytes())
        current = json.loads((here / 'input-contract.json').read_bytes())
        assert current['local_inputs']['source_controls.py'] == sha((here / 'source_controls.py').read_bytes())
    results, mutations = [], []
    for name, record in proof['files'].items():
        original, actual = (previous / name).read_bytes(), (here / name).read_bytes()
        assert contract['local_inputs'][name] == record['original_sha256']
        restore(actual, record, original)
        results.append(dict(file=name, original_sha256=sha(original), derived_sha256=sha(actual),
                            entire_original_recovered=True))
        for label, changed in [('append', actual+b'\n# unadmitted\n'), ('truncate', actual[:-1]),
                               ('one-byte', bytes([actual[0] ^ 1])+actual[1:])]:
            try:
                restore(changed, record, original)
            except AssertionError:
                mutations.append(dict(file=name, mutation=label, refused=True))
            else:
                raise AssertionError('altered fixture derivation was admitted')
    for name, record in proof['unchanged_files'].items():
        assert (here / name).read_bytes() == (previous / name).read_bytes()
        assert sha((here / name).read_bytes()) == record
    for name, record in proof['canonical_sources'].items():
        actual = (here / name).read_bytes()
        assert sha(actual) == record['sha256']
        assert actual == (root / record['original_path']).read_bytes()
    before = load(previous / 'cases.py', operator+'_original_refusal_fixture_cases')
    after = load(here / 'cases.py', operator+'_corrected_refusal_fixture_cases')
    assert before.cases() == after.cases(), 'all positive matrix input bytes remain unchanged'
    assert before.summary() == after.summary(), 'all positive, backward and rejection denominators unchanged'
    old_rows, rows = before.rejection_cases(), after.rejection_cases()
    assert rows == expected_refusals(old_rows, operator), 'only private3 scalar geometry and raw width change'
    assert len(rows) == (55 if operator == 'glu' else 57)
    differences = [dict(index=i, original=a, corrected=b)
                   for i, (a, b) in enumerate(zip(old_rows, rows)) if a != b]
    assert len(differences) == (1 if operator == 'glu' else 2)
    assert differences == proof['rejection_fixture_changes']
    assert [r['expected_status'] for r in old_rows] == [r['expected_status'] for r in rows]
    for row in rows:
        for field, shape, raw in ([('dtype', 'shape', 'root_hex')] if operator == 'glu' else
                                 [('input_dtype', 'shape', 'input_hex'), ('weight_dtype', 'weight_shape', 'weight_hex')]):
            if row[field] == 3:
                assert row[shape] == [] and len(bytes.fromhex(row[raw])) == 8
    old_fns = functions((previous / 'gate.py').read_bytes())
    new_fns = functions((here / 'gate.py').read_bytes())
    assert set(new_fns) == set(old_fns) | {'create_refusal_input'}
    assert all(new_fns[name] == raw for name, raw in old_fns.items() if name != 'execute_rejections')
    assert sha(new_fns['create_refusal_input']) == proof['fixture_constructor_function_sha256']
    return dict(status='PASS_EXPLICIT_PRIVATE3_FIXTURE_SOURCE_DERIVATION_ONLY',
                operator=operator, whole_file_inverses=results, actual_source_mutation_refusals=mutations,
                original_rejection_fixture_bytes_unchanged=False, rejection_fixture_changes=differences,
                all_positive_matrix_case_bytes_unchanged=True, all_positive_gate_functions_byte_identical=True,
                rejection_count=len(rows), rejection_statuses_unchanged=True,
                native_executed=False, numerical_qualification=False)
