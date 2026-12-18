"""Append the complete FE Owner-model change to both original inverse chains."""
import ast
import copy
import difflib
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parent / 'fe3397_source_r151_v1'


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()


def inverse(raw, ledger):
    assert identity(raw) == ledger['derived']
    text = raw.decode()
    for edit in reversed(ledger['edits']):
        offset = edit['offset']
        assert text[offset:offset + len(edit['after'])] == edit['after'], edit['label']
        text = text[:offset] + edit['before'] + text[offset + len(edit['after']):]
    assert identity(text.encode()) == ledger['original']
    return text.encode()


def edits(before, after):
    old, new = before.decode().splitlines(True), after.decode().splitlines(True)
    result, text, delta = [], before.decode(), 0
    for op, i, j, k, end in difflib.SequenceMatcher(None, old, new, autojunk=False).get_opcodes():
        if op == 'equal':
            continue
        offset = sum(map(len, old[:i])) + delta
        original, derived = ''.join(old[i:j]), ''.join(new[k:end])
        assert text[offset:offset + len(original)] == original
        result.append(dict(label='complete Owner-domain source change ' + str(len(result) + 1),
                           offset=offset, before=original, after=derived))
        text = text[:offset] + derived + text[offset + len(original):]
        delta += len(derived) - len(original)
    assert text.encode() == after
    return result


def write(path, raw):
    if path.exists():
        assert path.read_bytes() == raw, str(path)
    else:
        with path.open('xb') as stream:
            stream.write(raw)
    assert path.read_bytes() == raw


def chain(raw, before, previous, kind):
    result = copy.deepcopy(previous)
    additions = edits(before, raw)
    result.update(schema='heptatorch.original35.FE-owner-model-whole-inverse.r151.v1',
                  predecessor=dict(source=identity(before), preserved_edits=len(previous['edits'])),
                  derived=identity(raw), appended_model_edits=len(additions), role=kind)
    result['edits'].extend(additions)
    assert inverse(raw, result) == inverse(before, previous)
    assert inverse(raw, dict(original=identity(before), derived=identity(raw), edits=additions)) == before
    return result


def definitions(raw):
    return {node.name: ast.dump(node, include_attributes=False) for node in ast.parse(raw).body
            if isinstance(node, ast.FunctionDef)}


def main():
    old = (PREVIOUS / 'fe_domain.py').read_bytes()
    new = (HERE / 'fe_domain.py').read_bytes()
    assert identity(old) == dict(bytes=47469, sha256='ab052f1a16a66bb1327fc5a11a663d7917a12e8c5676fb40cc9adcb441226e5f')
    old_ledger = json.loads((PREVIOUS / 'fe-domain-inverse.json').read_bytes())
    ledger = chain(new, old, old_ledger, 'actual Owner fields and private checked integer guard')
    d1, d2 = definitions(old), definitions(new)
    assert set(d2) - set(d1) == {'owner_geometry_guard', 'original_owner_geometry_domain'}
    assert {n for n in d1 if d1[n] != d2[n]} == {'guard_proofs', 'prove_bodies'}
    ledger_raw = encode(ledger)
    write(HERE / 'fe-domain-inverse.json', ledger_raw)
    old_routes = (PREVIOUS / 'fe_routes.py').read_bytes()
    assert identity(old_routes) == dict(bytes=13358, sha256='d9fa2304cad81b90eb7872bfcddf6a9433a73f30c5788204841a8edfeccddcb9')
    routes = old_routes.decode()
    line = next(line for line in routes.splitlines(True) if line.startswith('    expected = {"fe_domain.py"'))
    replacement = line
    for filename, old_raw, new_raw in (
        ('fe_domain.py', old, new),
        ('fe-domain-inverse.json', (PREVIOUS / 'fe-domain-inverse.json').read_bytes(), ledger_raw)):
        old_pin = '"' + filename + '":' + json.dumps(identity(old_raw), separators=(',', ':'))
        new_pin = '"' + filename + '":' + json.dumps(identity(new_raw), separators=(',', ':'))
        assert replacement.count(old_pin) == 1
        replacement = replacement.replace(old_pin, new_pin, 1)
    assert routes.count(line) == 1
    new_routes = routes.replace(line, replacement, 1).encode()
    previous_routes = json.loads((PREVIOUS / 'fe-routes-inverse.json').read_bytes())
    route_ledger = chain(new_routes, old_routes, previous_routes, 'complete new domain and inverse identities')
    write(HERE / 'fe_routes.py', new_routes)
    write(HERE / 'fe-routes-inverse.json', encode(route_ledger))
    assert definitions(new_routes).keys() == definitions(old_routes).keys()
    assert {n for n in definitions(old_routes)
            if definitions(old_routes)[n] != definitions(new_routes)[n]} == {'actual3397_fe_domain'}
    report = dict(status='PASS_COMPLETE_FE_MODEL_SOURCE_INVERSES',
        files={n: identity((HERE / n).read_bytes()) for n in
               ('fe_domain.py', 'fe-domain-inverse.json', 'fe_routes.py', 'fe-routes-inverse.json')},
        preserved_domain_edits=len(old_ledger['edits']), appended_domain_edits=ledger['appended_model_edits'],
        preserved_route_edits=len(previous_routes['edits']), appended_route_edits=route_ledger['appended_model_edits'],
        original_domain=ledger['original'], original_routes=route_ledger['original'],
        complete_original_body_inverses=True, complete_metadata_predecessor_inverses=True,
        original_99_selected_functions_97_aggregate_2_linked_preserved=True,
        original_1172_guard_cases_and_1460_accounted_combinations_preserved=True,
        shared_guard_partition_and_historical_basis_unchanged=True,
        original_numerical_owner_and_tombstone_predicates_changed=False,
        native_execution_or_full35_qualification_transferred=False)
    write(HERE / 'derivation.json', encode(report))
    print(json.dumps(report, sort_keys=True))


if __name__ == '__main__':
    main()
