import ast
import copy
import hashlib
import json
from pathlib import Path

OUTPUT = Path(__file__).resolve().parent
INPUT = OUTPUT / 'predecessor'
OLD_INVERSES = INPUT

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
    restored = text.encode()
    assert identity(restored) == ledger['original']
    return restored

def replace_line(text, before, after, label, edits):
    assert '\n' not in before and '\n' not in after and before != after
    whole_before = before + '\n'
    whole_after = after + '\n'
    assert text.splitlines().count(before) == 1, label
    offset = text.index(whole_before)
    assert offset == 0 or text[offset-1] == '\n'
    edits.append(dict(label=label, offset=offset, before=whole_before, after=whole_after))
    return text[:offset] + whole_after + text[offset + len(whole_before):]

def definitions(raw):
    return {node.name: ast.dump(node, include_attributes=False)
            for node in ast.parse(raw).body if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))}

def write(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        assert path.read_bytes() == raw, str(path)
    else:
        with path.open('xb') as stream:
            stream.write(raw)
    assert path.read_bytes() == raw

def main():
    old_domain = (INPUT / 'fe_domain.py').read_bytes()
    old_routes = (INPUT / 'fe_routes.py').read_bytes()
    assert identity(old_domain) == dict(bytes=47469, sha256='1286f73758e795d8b3d2fa7bb7a5f872c2ba588bd29efba11090d231da8a4aee')
    assert identity(old_routes) == dict(bytes=13358, sha256='b5ac89e565a2e12d15beefa11e2042a29484338d042d14c12c612dd5627ab95d')
    old_domain_inverse = (OLD_INVERSES / 'fe-domain-inverse.json').read_bytes()
    old_routes_inverse = (OLD_INVERSES / 'fe-routes-inverse.json').read_bytes()
    assert identity(old_domain_inverse) == dict(bytes=32348, sha256='12f7b62fbfc25fd60d0002419b7027145920168d25b9949f2e2fb254944602c9')
    assert identity(old_routes_inverse) == dict(bytes=4596, sha256='efa914f17ca85829747b76810e135ae06c349010f73c910bf243752a00cc8c53')
    original_domain_ledger = json.loads(old_domain_inverse)
    original_routes_ledger = json.loads(old_routes_inverse)
    original_domain = inverse(old_domain, original_domain_ledger)
    original_routes = inverse(old_routes, original_routes_ledger)

    edits = []
    domain = old_domain.decode()
    replacements = [
        ('SOURCE = "07a3ea8703cc5a7ae5b4f79a60678495544ff35cd607396d33a8f2fc12f4ebad"',
         'SOURCE = "a38b5f15071959f8b092a04730012ce0266d1ab084c535908c036c7749305569"', 'actual complete HIA source digest'),
        ('    need(type(source) is bytes and len(source) == 10930800 and sha(source) == SOURCE,',
         '    need(type(source) is bytes and len(source) == 11127081 and sha(source) == SOURCE,', 'actual complete HIA source byte length'),
        ('    need(len(actual) == 3335 and len(old) == 800 and len(linked) == 18',
         '    need(len(actual) == 3397 and len(old) == 800 and len(linked) == 18', 'actual function census; original and support census unchanged'),
        ('        actual_functions=3335, canonical_functions=800,',
         '        actual_functions=3397, canonical_functions=800,', 'actual report function census'),
        ('    return dict(schema="heptatorch.successor3335.actual-fe99-domain.r146.v1",',
         '    return dict(schema="heptatorch.successor3397.actual-fe99-domain.r151.v1",', 'actual source report identity'),
        ('         "entire fixed actual 3335 source, not a digest substituted for an inverse")',
         '         "entire fixed actual 3397 source, not a digest substituted for an inverse")', 'actual source subject description'),
        ('"""Admit the actual 3335 wrappers for the original two complete FE packets.',
         '"""Admit the actual 3397 wrappers for the original two complete FE packets.', 'actual module title'),
        ('identified canonical800 source. Actual 3335 is checked independently: 88',
         'identified canonical800 source. Actual 3397 is checked independently: 88', 'actual source explanatory label'),
    ]
    for before, after, label in replacements:
        domain = replace_line(domain, before, after, label, edits)
    domain = domain.encode()
    domain_ledger = copy.deepcopy(original_domain_ledger)
    domain_ledger['schema'] = 'heptatorch.original35.fe3397-source-retarget-whole-inverse.r151.v1'
    domain_ledger['predecessor'] = dict(source=identity(old_domain), complete_inverse=identity(old_domain_inverse), preserved_edits=len(original_domain_ledger['edits']))
    domain_ledger['edits'].extend(edits)
    domain_ledger['derived'] = identity(domain)
    domain_ledger['new_metadata_only_edits'] = len(edits)
    domain_inverse = encode(domain_ledger)
    assert inverse(domain, domain_ledger) == original_domain
    assert inverse(domain, dict(original=identity(old_domain), derived=identity(domain), edits=edits)) == old_domain
    before_defs, after_defs = definitions(old_domain), definitions(domain)
    assert set(before_defs) == set(after_defs)
    unchanged_domain = sorted(name for name in before_defs if before_defs[name] == after_defs[name])
    assert sorted(set(before_defs) - set(unchanged_domain)) == ['prove_bodies']

    routes = old_routes.decode()
    route_edits = []
    expected_line = next(line for line in routes.splitlines() if line.startswith('    expected = {"fe_domain.py"'))
    new_expected = expected_line.replace('"fe_domain.py":{"bytes":47469,"sha256":"1286f73758e795d8b3d2fa7bb7a5f872c2ba588bd29efba11090d231da8a4aee"}',
        '"fe_domain.py":{"bytes":%d,"sha256":"%s"}' % (len(domain), identity(domain)['sha256']))
    new_expected = new_expected.replace('"fe-domain-inverse.json":{"bytes":32348,"sha256":"12f7b62fbfc25fd60d0002419b7027145920168d25b9949f2e2fb254944602c9"}',
        '"fe-domain-inverse.json":{"bytes":%d,"sha256":"%s"}' % (len(domain_inverse), identity(domain_inverse)['sha256']))
    assert new_expected != expected_line
    replacements = [
        (expected_line, new_expected, 'complete actual domain and complete appended inverse identities'),
        ('def actual3335_fe_domain(source, canonical, support, contract, tombstone, names, bind):',
         'def actual3397_fe_domain(source, canonical, support, contract, tombstone, names, bind):', 'actual domain reader identity'),
        ('    module = types.ModuleType("actual3335_original99_fe_domain")',
         '    module = types.ModuleType("actual3397_original99_fe_domain")', 'actual module identity'),
        ('         and result["linked_support_functions"] == 2 and result["actual_functions"] == 3335',
         '         and result["linked_support_functions"] == 2 and result["actual_functions"] == 3397', 'actual census with original 99/97/2 and full branch predicates unchanged'),
        ('    result = actual3335_fe_domain(source, canonical, actual_support, contract, tombstone, names, bind)',
         '    result = actual3397_fe_domain(source, canonical, actual_support, contract, tombstone, names, bind)', 'actual complete wrapper invocation'),
        ('the actual 3335 wrappers require a separate complete FE domain. This is source/build',
         'the actual 3397 wrappers require a separate complete FE domain. This is source/build', 'actual source explanatory label'),
    ]
    for before, after, label in replacements:
        routes = replace_line(routes, before, after, label, route_edits)
    routes = routes.encode()
    routes_ledger = copy.deepcopy(original_routes_ledger)
    routes_ledger['schema'] = 'heptatorch.original35.actual-fe3397-route-integration-whole-inverse.r151.v1'
    routes_ledger['predecessor'] = dict(source=identity(old_routes), complete_inverse=identity(old_routes_inverse), preserved_edits=len(original_routes_ledger['edits']))
    routes_ledger['edits'].extend(route_edits)
    routes_ledger['derived'] = identity(routes)
    routes_ledger['new_metadata_only_edits'] = len(route_edits)
    routes_inverse = encode(routes_ledger)
    assert inverse(routes, routes_ledger) == original_routes
    assert inverse(routes, dict(original=identity(old_routes), derived=identity(routes), edits=route_edits)) == old_routes
    before_defs, after_defs = definitions(old_routes), definitions(routes)
    assert set(before_defs) - {'actual3335_fe_domain'} == set(after_defs) - {'actual3397_fe_domain'}
    unchanged_routes = sorted(name for name in before_defs if name in after_defs and before_defs[name] == after_defs[name])
    assert sorted(set(before_defs) - set(unchanged_routes)) == ['actual3335_fe_domain', 'actual_fe_owner_paths']

    files = {
        'fe_domain.py': domain, 'fe_routes.py': routes,
        'fe-domain-inverse.json': domain_inverse, 'fe-routes-inverse.json': routes_inverse,
        'predecessor/fe_domain.py': old_domain, 'predecessor/fe_routes.py': old_routes,
        'predecessor/fe-domain-inverse.json': old_domain_inverse,
        'predecessor/fe-routes-inverse.json': old_routes_inverse,
        'original/fe_domain_basis.py': original_domain,
        'original/fe_routes_before_integration.py': original_routes,
    }
    for name, raw in files.items():
        if name.endswith('.py'):
            compile(raw, name, 'exec', dont_inherit=True, optimize=0)
        write(OUTPUT / name, raw)
    report = dict(schema='heptatorch.original35.fe3397-metadata-derivation.r151.v1',
        status='PASS_COMPLETE_SOURCE_DERIVATION_AND_WHOLE_INVERSES_ONLY',
        actual_source=dict(bytes=11127081, sha256='a38b5f15071959f8b092a04730012ce0266d1ab084c535908c036c7749305569', functions=3397),
        domain_edits=edits, route_edits=route_edits,
        domain_complete_original_inverse=identity(original_domain),
        routes_complete_original_inverse=identity(original_routes),
        original_domain_edits_retained=len(original_domain_ledger['edits']),
        original_routes_edits_retained=len(original_routes_ledger['edits']),
        whole_unchanged_domain_definitions=unchanged_domain,
        whole_unchanged_routes_definitions=unchanged_routes,
        files={name:identity(raw) for name,raw in files.items()},
        original_99_subjects_97_aggregate_2_support_preserved=True,
        original_88_unchanged_bodies_9_wrappers_predicates_preserved=True,
        original_guard_branches_readonly_closures_and_whole_body_inverses_preserved=True,
        original_allocation_descriptor_owner_numeric_predicates_preserved=True,
        complete_predecessor_and_historical_source_inverse_exact=True,
        actual_FE_proof_executed_here=False, native_executed_here=False,
        Torch_executed_here=False, numerical_qualification_transferred=False)
    write(OUTPUT / 'derivation.json', encode(report))
    print(json.dumps({k:report[k] for k in ('schema','status','actual_source','files')}, sort_keys=True))

if __name__ == '__main__':
    main()
