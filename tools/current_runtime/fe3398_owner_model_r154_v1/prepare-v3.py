"""Derive only FE source identity/population metadata; retain full original inverses."""
import ast
import copy
import difflib
import gzip
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = Path('/workspace/scratch/26f138161a0c/heptatorch-root-recovery-r151')
ORIGINAL = ROOT / 'repository/tools/current_runtime/fe3397_owner_model_r151_v1'
ACTUAL = Path('/workspace/scratch/26f138161a0c/heptatorch-ng6-r151/sub-r153-shared-v2/out/aggregate.hepta')
CANONICAL = Path('/workspace/scratch/26f138161a0c/heptatorch-root-recovery-r151/resource-review/canonical800.hepta')
PREVIOUS = Path('/workspace/scratch/26f138161a0c/heptatorch-ng6-r151/int64-source-preflight-v1/aggregate.hepta')


def need(value, message):
    if not value:
        raise ValueError('FE3398 metadata derivation: ' + message)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()


def write(relative, raw):
    path = HERE / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        need(path.read_bytes() == raw, 'exact existing output ' + relative)
    else:
        with path.open('xb') as stream:
            stream.write(raw)
    need(path.read_bytes() == raw, 'complete output reread ' + relative)


def original(name, expected=None):
    raw = (ORIGINAL / name).read_bytes()
    if expected is not None:
        need(pin(raw) == expected, 'complete original ' + name)
    write('inputs/original/' + name, raw)
    return raw


def restore(raw, ledger):
    need(pin(raw) == ledger['derived'], 'derived identity')
    text = raw.decode()
    for edit in reversed(ledger['edits']):
        offset, after = edit['offset'], edit['after']
        need(text[offset:offset + len(after)] == after, 'inverse stage ' + edit['label'])
        text = text[:offset] + edit['before'] + text[offset + len(after):]
    need(pin(text.encode()) == ledger['original'], 'whole original identity')
    return text.encode()


def change(raw, changes):
    text = raw.decode()
    for before, after, count in changes:
        need(text.count(before) == count, 'exact metadata occurrence ' + before)
        text = text.replace(before, after)
    return text.encode()


def append_chain(raw, before, previous, role):
    old, new = before.decode().splitlines(True), raw.decode().splitlines(True)
    text, delta, additions = before.decode(), 0, []
    for op, i, j, k, end in difflib.SequenceMatcher(None, old, new, autojunk=False).get_opcodes():
        if op == 'equal':
            continue
        offset = sum(map(len, old[:i])) + delta
        original_text, derived_text = ''.join(old[i:j]), ''.join(new[k:end])
        need(text[offset:offset + len(original_text)] == original_text, 'whole metadata edit input')
        additions.append(dict(label='3398 source identity/population metadata ' + str(len(additions) + 1),
                              offset=offset, before=original_text, after=derived_text))
        text = text[:offset] + derived_text + text[offset + len(original_text):]
        delta += len(derived_text) - len(original_text)
    need(text.encode() == raw, 'complete forward metadata transformation')
    ledger = copy.deepcopy(previous)
    ledger.update(schema='heptatorch.FE3398.original-source-inverse.r154.v1', derived=pin(raw),
                  source_metadata_adaptation=dict(role=role, predecessor=pin(before),
                      preserved_edits=len(previous['edits']), appended_edits=len(additions)))
    ledger['edits'].extend(additions)
    need(restore(raw, ledger) == restore(before, previous), 'complete historical inverse unchanged')
    need(restore(raw, dict(original=pin(before), derived=pin(raw), edits=additions)) == before,
         'complete immediate predecessor inverse')
    return ledger, additions


def definitions(raw):
    return {node.name: ast.dump(node, include_attributes=False)
            for node in ast.parse(raw).body if isinstance(node, ast.FunctionDef)}


def archive(name, source, expected=None):
    import base64
    import io
    if source.stat().st_size < 64 * 1024 * 1024:
        raw = source.read_bytes()
        raw_pin = pin(raw)
        zipped = gzip.compress(raw, compresslevel=9, mtime=0)
        need(gzip.decompress(zipped) == raw, 'whole gzip inverse ' + name)
    else:
        digest, size, stream = hashlib.sha256(), 0, io.BytesIO()
        with source.open('rb') as original_stream, gzip.GzipFile(fileobj=stream, mode='wb', filename='', compresslevel=9, mtime=0) as compressor:
            while chunk := original_stream.read(1024 * 1024):
                digest.update(chunk)
                size += len(chunk)
                compressor.write(chunk)
        raw_pin, zipped = dict(bytes=size, sha256=digest.hexdigest()), stream.getvalue()
        compared = 0
        with source.open('rb') as original_stream, gzip.GzipFile(fileobj=io.BytesIO(zipped), mode='rb') as restored:
            while chunk := restored.read(1024 * 1024):
                need(original_stream.read(len(chunk)) == chunk, 'complete bounded gzip inverse ' + name)
                compared += len(chunk)
            need(not original_stream.read(1) and compared == size, 'whole archive source EOF ' + name)
    if expected is not None:
        need(raw_pin == expected, 'complete archive input ' + name)
    text = base64.b64encode(zipped) + b'\n'
    relative = 'inputs/archive/' + name + '.gz.b64'
    write(relative, text)
    return dict(path=relative, original_path=str(source), raw=raw_pin, gzip=pin(zipped), transport=pin(text))

def main():
    for name in ('README.md', 'derive.py', 'check_arithmetic.py', 'derivation.json',
                 'bounded_guard.py', 'fe_partition.py', 'fe_routes_basis.py'):
        original(name)
    old_domain = original('fe_domain.py', dict(bytes=54286, sha256='3da7ba0364953d3ff69cb39b2d8e6d3451ba21a4f4f34c81a14aba5f8728532d'))
    old_routes = original('fe_routes.py', dict(bytes=13358, sha256='a8ecb8141bbc5c596aa02f040fc801ace1af33b148755ac38efc622aad158ffd'))
    old_domain_inverse = original('fe-domain-inverse.json', dict(bytes=44764, sha256='5864e306b5986d08dbeb4bb8137aeeb1caf3a1697102a6ed22689a095aebf802'))
    old_routes_inverse = original('fe-routes-inverse.json', dict(bytes=9641, sha256='01363d8441decabf175ea53c97ad7f925c050d2dadd6afbc6f2046c02521bd09'))
    domain_original = restore(old_domain, json.loads(old_domain_inverse))
    routes_original = restore(old_routes, json.loads(old_routes_inverse))
    external_basis = ROOT / 'repository/tools/current_runtime/fe3397_source_r151_v1/original/fe_domain_basis.py'
    need(external_basis.read_bytes() == domain_original, 'whole independently stored historical FE basis')
    write('inputs/original/fe_domain_basis.py', domain_original)
    write('inputs/original/fe_routes_original.py', routes_original)
    changes = [
        ('a38b5f15071959f8b092a04730012ce0266d1ab084c535908c036c7749305569',
         '8773b0a310d93b889d211ac871583e132dc277cfba90f57913161d573ce5204d', 1),
        ('len(source) == 11127081', 'len(source) == 11133315', 1),
        ('len(actual) == 3397', 'len(actual) == 3398', 1),
        ('actual_functions=3397', 'actual_functions=3398', 1),
        ('actual 3397', 'actual 3398', 2),
        ('Actual 3397', 'Actual 3398', 1),
        ('heptatorch.successor3397.actual-fe99-domain.r151.v1',
         'heptatorch.successor3398.actual-fe99-domain.r154.v1', 1),
    ]
    domain = change(old_domain, changes)
    d0, d1 = definitions(old_domain), definitions(domain)
    need(d0.keys() == d1.keys() and {n for n in d0 if d0[n] != d1[n]} == {'prove_bodies'},
         'only source identity and census in prove_bodies; every semantic helper whole body unchanged')
    inverse, added = append_chain(domain, old_domain, json.loads(old_domain_inverse), 'source identity and complete3398 census')
    inverse_raw = encoded(inverse)
    routes_text = old_routes.decode()
    line = next(x for x in routes_text.splitlines(True) if x.startswith('    expected = {"fe_domain.py"'))
    replacement = line
    for name, old, new in (('fe_domain.py', old_domain, domain),
                           ('fe-domain-inverse.json', old_domain_inverse, inverse_raw)):
        original_pin = '"' + name + '":' + json.dumps(pin(old), separators=(',', ':'))
        new_pin = '"' + name + '":' + json.dumps(pin(new), separators=(',', ':'))
        need(replacement.count(original_pin) == 1, 'complete previous route dependency ' + name)
        replacement = replacement.replace(original_pin, new_pin, 1)
    routes = change(old_routes, [(line, replacement, 1),
        ('result["actual_functions"] == 3397', 'result["actual_functions"] == 3398', 1),
        ('the actual 3397 wrappers', 'the actual 3398 wrappers', 1)])
    r0, r1 = definitions(old_routes), definitions(routes)
    need(r0.keys() == r1.keys() and {n for n in r0 if r0[n] != r1[n]} == {'actual3397_fe_domain'},
         'only actual API metadata changes; original cold/Owner/support consumer whole body unchanged')
    route_inverse, route_added = append_chain(routes, old_routes, json.loads(old_routes_inverse),
                                             'complete FE domain dependency pins and3398 census')
    for name, raw in (('fe_domain.py', domain), ('fe-domain-inverse.json', inverse_raw),
                      ('fe_routes.py', routes), ('fe-routes-inverse.json', encoded(route_inverse))):
        write('derived/' + name, raw)
    for name in ('fe_domain_basis.py', 'bounded_guard.py', 'fe_partition.py', 'fe_routes_basis.py', 'check_arithmetic.py'):
        write('derived/' + name, (HERE / 'inputs/original' / name).read_bytes())
    for name, expected in (
        ('half_addsub_fe_owner_contract.json', dict(bytes=13253, sha256='1539f3026a33fd692f691891ac9a63fc2b4f74c87311332b6657daf5ee9d7e54')),
        ('half_addsub_fe_tombstone_contract.json', dict(bytes=23576, sha256='5175934e9ffd6cf02c165d4dd9efb86f857a3d99afc371e805888dcd169a8262')),
        ('rng03.hepta', dict(bytes=23515, sha256='7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865'))):
        raw = (ROOT / 'resource-review' / name).read_bytes()
        need(pin(raw) == expected, 'whole fixed contract or support ' + name)
        write('inputs/contracts/' + name, raw)
    archives = {
        'actual3398': archive('actual3398', ACTUAL, dict(bytes=11133315, sha256='8773b0a310d93b889d211ac871583e132dc277cfba90f57913161d573ce5204d')),
        'previous3397': archive('previous3397', PREVIOUS, dict(bytes=11127081, sha256='a38b5f15071959f8b092a04730012ce0266d1ab084c535908c036c7749305569')),
        'canonical800': archive('canonical800', CANONICAL, dict(bytes=2664217, sha256='aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c')),
        'original_report': archive('original-complete-report', ROOT / 'fe-owner-model-v2/complete/report.json'),
    }
    write('inputs/archives.json', encoded(archives))
    write('inputs/original-runner.json', (ROOT / 'fe-owner-model-v2/complete/runner.json').read_bytes())
    report = dict(status='PASS_FE3398_IDENTITY_AND_POPULATION_ONLY_DERIVATION',
        files={name: pin((HERE / 'derived' / name).read_bytes()) for name in (
            'fe_domain.py', 'fe-domain-inverse.json', 'fe_routes.py', 'fe-routes-inverse.json')},
        original_source=archives['previous3397']['raw'], actual_source=archives['actual3398']['raw'],
        full_historical_domain_inverse_exact=True, full_historical_route_inverse_exact=True,
        full_immediate_predecessor_inverses_exact=True,
        preserved_domain_edits=len(json.loads(old_domain_inverse)['edits']), appended_domain_metadata_edits=len(added),
        preserved_route_edits=len(json.loads(old_routes_inverse)['edits']), appended_route_metadata_edits=len(route_added),
        domain_changes=changes, route_metadata_edits=route_added,
        changed_domain_definitions=['prove_bodies'], changed_route_definitions=['actual3397_fe_domain'],
        actual_fe_owner_paths_whole_body_unchanged=True, api_names_and_signatures_unchanged=True,
        original_partition_guard_basis_contract_support_and_arithmetic_bytes_unchanged=True,
        original_guard_predicates_budgets_and_readers_changed=False,
        original_runtime_numerical_owner_and_tombstone_requirements_retained=True,
        source_proof_executed=False, native_or_Torch_executed=False)
    write('derivation.json', encoded(report))
    print(json.dumps(dict(status=report['status'], files=report['files'], archives={k:v['raw'] for k,v in archives.items()}), sort_keys=True))


if __name__ == '__main__':
    main()
