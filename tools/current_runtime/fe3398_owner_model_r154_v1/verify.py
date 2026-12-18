"""Execute the complete original FE source proof on fixed8773, with bounded report IO."""
import ast
import base64
import gc
import gzip
import hashlib
import io
import json
from pathlib import Path
import re
import runpy
import sys
import time
import types

HERE = Path(__file__).resolve().parent


def need(value, message):
    if not value:
        raise ValueError('FE3398 independent execution: ' + message)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def file_pin(path):
    digest, size = hashlib.sha256(), 0
    with Path(path).open('rb') as stream:
        while chunk := stream.read(1024 * 1024):
            digest.update(chunk)
            size += len(chunk)
    return dict(bytes=size, sha256=digest.hexdigest())


def json_pin(value):
    digest, size = hashlib.sha256(), 0
    for text in json.JSONEncoder(sort_keys=True, indent=2, allow_nan=False).iterencode(value):
        raw = text.encode()
        digest.update(raw)
        size += len(raw)
    digest.update(b'\n')
    return dict(bytes=size + 1, sha256=digest.hexdigest())


def output(relative, value):
    path = HERE / 'actual-v1' / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('x', encoding='utf-8') as stream:
        json.dump(value, stream, sort_keys=True, indent=2, allow_nan=False)
        stream.write('\n')
    actual = file_pin(path)
    need(actual == json_pin(value), 'entire output readback ' + relative)
    return actual


def definitions(raw):
    return {x.name: ast.dump(x, include_attributes=False) for x in ast.parse(raw).body
            if isinstance(x, ast.FunctionDef)}


def restore(raw, ledger):
    need(pin(raw) == ledger['derived'], 'complete derived inverse input')
    text = raw.decode()
    for edit in reversed(ledger['edits']):
        offset, after = edit['offset'], edit['after']
        need(text[offset:offset + len(after)] == after, 'entire inverse stage ' + edit['label'])
        text = text[:offset] + edit['before'] + text[offset + len(after):]
    need(pin(text.encode()) == ledger['original'], 'complete historical inverse result')
    return text.encode()


def functions(raw):
    matches = list(re.finditer(rb'^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n.*?^end\n', raw, re.M | re.S))
    value = {m[1].decode(): m[0] for m in matches}
    need(len(value) == len(matches) and value, 'all unique whole source functions')
    return value


def main():
    started, forbidden = time.monotonic(), []
    def safe_audit(event, arguments):
        if event.startswith(('subprocess.', 'socket.')) or event in ('os.system', 'os.exec', 'os.posix_spawn', 'os.fork', 'pty.spawn'):
            forbidden.append(event)
            raise RuntimeError('pure source task forbids child or network operations: ' + event)
    sys.addaudithook(safe_audit)
    index_raw = (HERE / 'input-index.json').read_bytes()
    index = json.loads(index_raw)
    need(index['schema'] == 'heptatorch.fe3398.complete-input-index.r154.v1', 'fixed input index schema')
    original = {}
    for relative, expected in index['files'].items():
        candidate = HERE / relative
        path = candidate.resolve()
        need(path.is_relative_to(HERE) and not candidate.is_symlink(), 'frozen input within independent capsule')
        raw = path.read_bytes()
        need(pin(raw) == expected, 'entire frozen input ' + relative)
        original[relative] = raw
    need(original['verify.py'] == Path(__file__).read_bytes(), 'complete actual verifier bound')
    bindings = []
    def bind(path, expected=None):
        path = Path(path).resolve()
        need(path.is_relative_to(HERE), 'source binding stays in frozen capsule')
        relative = str(path.relative_to(HERE))
        need(relative in original, 'no unbound source dependency ' + relative)
        raw = path.read_bytes()
        need(raw == original[relative], 'complete dependency reread ' + relative)
        if expected is not None:
            need(pin(raw)['sha256'] == expected, 'original dependency SHA ' + relative)
        bindings.append(dict(path=relative, **pin(raw)))
        return raw
    archives = json.loads(bind(HERE / 'inputs/archives.json'))
    def archive_gzip(name):
        row = archives[name]
        text = bind(HERE / row['path'])
        need(pin(text) == row['transport'] and text.endswith(b'\n') and b'\n' not in text[:-1], 'complete base64 transport')
        zipped = base64.b64decode(text[:-1], validate=True)
        need(pin(zipped) == row['gzip'], 'complete gzip identity ' + name)
        digest, size = hashlib.sha256(), 0
        with gzip.GzipFile(fileobj=io.BytesIO(zipped), mode='rb') as stream:
            while chunk := stream.read(1024 * 1024):
                digest.update(chunk)
                size += len(chunk)
        need(dict(bytes=size, sha256=digest.hexdigest()) == row['raw'], 'whole raw hash, gzip CRC/ISIZE and EOF ' + name)
        return zipped
    def unpack(name):
        raw = gzip.decompress(archive_gzip(name))
        need(pin(raw) == archives[name]['raw'], 'entire source archive ' + name)
        return raw
    source, canonical, previous = unpack('actual3398'), unpack('canonical800'), unpack('previous3397')
    original_report_gzip = archive_gzip('original_report')
    with gzip.GzipFile(fileobj=io.BytesIO(original_report_gzip), mode='rb') as stream:
        old_report = json.load(io.TextIOWrapper(stream, encoding='utf-8'))
    need(old_report['actual_source_sha256'] == 'a38b5f15071959f8b092a04730012ce0266d1ab084c535908c036c7749305569'
         and old_report['actual_functions'] == 3397, 'original complete report retains predecessor identity')
    old_terminal = json.loads(bind(HERE / 'inputs/original-runner.json'))
    need(old_terminal['started'] and old_terminal['exit_code'] == 0 and old_terminal['stdout_EOF']
         and old_terminal['stderr_EOF'] and old_terminal['stderr_bytes'] == 0
         and not old_terminal['forced_cleanup'] and not old_terminal['cleanup_errors'], 'original full execution terminal')
    removed_old = {'actual_functions', 'actual_source_sha256', 'schema',
                   'source_admission_producers_before_after', 'complete_input_before_after'}
    removed_new = {'actual_functions', 'actual_source_sha256', 'schema',
                   'source_admission_producers_before_after', 'whole_original_FE_proof_source_inverse_exact'}
    old_semantic = {k:v for k,v in old_report.items() if k not in removed_old}
    old_semantic_pin = json_pin(old_semantic)
    old_top_pins = {k:json_pin(v) for k,v in old_semantic.items()}
    del old_semantic, old_report, original_report_gzip
    gc.collect()
    now, prior, canonical_functions = functions(source), functions(previous), functions(canonical)
    need((len(now), len(prior), len(canonical_functions)) == (3398, 3397, 800), 'complete source populations')
    changed = {name for name in prior if now.get(name) != prior[name]}
    added = set(now) - set(prior)
    need(changed == {'binary', 'f64binaryad_node_valid', 'f64binaryad_saved_check', 'f64binaryad_backward'}
         and added == {'f64subad_negate_seed'} and not (set(prior) - set(now)), 'whole actual3397-to3398 relation')
    relation = dict(previous_source=pin(previous), actual_source=pin(source), canonical_source=pin(canonical),
        previous_functions=3397, actual_functions=3398, canonical_functions=800,
        changed={n: dict(before=pin(prior[n]), after=pin(now[n])) for n in sorted(changed)},
        added={n:pin(now[n]) for n in sorted(added)},
        unchanged_whole_functions={n:pin(now[n]) for n in sorted(set(prior) - changed)},
        every_definition_accounted_for=True)
    relation_pin = output('complete-source-relation.json', relation)
    del now, prior, canonical_functions, relation
    inverse_checks = {}
    for module, ledger_name, original_name, changed_functions in (
        ('fe_domain.py', 'fe-domain-inverse.json', 'fe_domain_basis.py', {'prove_bodies'}),
        ('fe_routes.py', 'fe-routes-inverse.json', 'fe_routes_original.py', {'actual3397_fe_domain'})):
        before = bind(HERE / 'inputs/original' / module)
        after = bind(HERE / 'derived' / module)
        old_ledger = json.loads(bind(HERE / 'inputs/original' / ledger_name))
        ledger = json.loads(bind(HERE / 'derived' / ledger_name))
        historical = bind(HERE / 'inputs/original' / original_name)
        count = len(old_ledger['edits'])
        need(ledger['edits'][:count] == old_ledger['edits'], 'every complete original inverse edit preserved')
        extra = ledger['edits'][count:]
        need(restore(after, ledger) == historical == restore(before, old_ledger), 'whole historical inverse')
        need(restore(after, dict(original=pin(before), derived=pin(after), edits=extra)) == before,
             'whole immediate predecessor inverse')
        a, b = definitions(before), definitions(after)
        need(a.keys() == b.keys() and {n for n in a if a[n] != b[n]} == changed_functions,
             'every other whole Python semantic function unchanged')
        inverse_checks[module] = dict(original=pin(historical), predecessor=pin(before), actual=pin(after),
            historical_edits=count, appended_edits=len(extra), original_whole_inverse_exact=True,
            immediate_whole_inverse_exact=True, changed_function_names=sorted(changed_functions))
    for name in ('bounded_guard.py', 'fe_partition.py', 'fe_routes_basis.py', 'check_arithmetic.py', 'fe_domain_basis.py'):
        need(bind(HERE / 'derived' / name) == bind(HERE / 'inputs/original' / name),
             'entire original guard, partition, basis and arithmetic source unchanged')
    route_path = HERE / 'derived/fe_routes.py'
    route = types.ModuleType('independent_FE3398_original_routes')
    route.__file__ = str(route_path)
    exec(compile(bind(route_path), str(route_path), 'exec', dont_inherit=True, optimize=0), route.__dict__)
    contract = json.loads(bind(HERE / 'inputs/contracts/half_addsub_fe_owner_contract.json', route.OWNER_CONTRACT))
    tombstone = json.loads(bind(HERE / 'inputs/contracts/half_addsub_fe_tombstone_contract.json', route.TOMBSTONE_CONTRACT))
    support = bind(HERE / 'inputs/contracts/rng03.hepta')
    proof = route.actual3397_fe_domain(source, canonical, support, contract, tombstone,
                                      route.selected_names(contract, tombstone), bind)
    need(proof['actual_functions'] == 3398 and proof['actual_source_sha256'] == archives['actual3398']['raw']['sha256'],
         'actual new-source execution identity')
    proof_pin = output('complete-source-proof.json', proof)
    domain = proof['actual_FE_domain']
    expected_counts = dict(complete_guard_cases=1172, total_completed_leaves=1604,
                          original_guard_combinations_accounted_for=1460, unfinished_branches=0, discarded_branches=0)
    need({k:domain[k] for k in expected_counts} == expected_counts, 'all original cases/combinations and complete partitions')
    new_semantic = {k:v for k,v in proof.items() if k not in removed_new}
    new_semantic_pin = json_pin(new_semantic)
    new_top_pins = {k:json_pin(v) for k,v in new_semantic.items()}
    comparison = dict(original_report=archives['original_report']['raw'], actual_report=proof_pin,
        omitted_original_metadata=sorted(removed_old), omitted_actual_metadata=sorted(removed_new),
        original_semantic=old_semantic_pin, actual_semantic=new_semantic_pin,
        complete_canonical_semantic_bytes_and_sha256_equal=old_semantic_pin == new_semantic_pin,
        complete_original_fields=old_top_pins, complete_actual_fields=new_top_pins,
        changed_top_level_fields=sorted(k for k in set(old_top_pins)|set(new_top_pins) if old_top_pins.get(k)!=new_top_pins.get(k)),
        complete_original_guard_evidence_pin_equal=old_top_pins['actual_FE_domain']==new_top_pins['actual_FE_domain'],
        serialization='original Python exact integers; full sorted indented JSON; no token or item omitted',
        actual_source_proof_executed=True, predecessor_source_proof_reexecuted=False)
    comparison_pin = output('complete-original-proof-comparison.json', comparison)
    need(old_semantic_pin == new_semantic_pin and old_top_pins == new_top_pins,
         'all complete original proof contents preserved after only explicit metadata exclusions')
    old_argv = sys.argv[:]
    arithmetic_path, arithmetic_output = HERE / 'derived/check_arithmetic.py', HERE / 'actual-v1/arithmetic-boundaries.json'
    try:
        sys.argv = [str(arithmetic_path), str(arithmetic_output)]
        runpy.run_path(str(arithmetic_path), run_name='__main__')
    finally:
        sys.argv = old_argv
    arithmetic = json.loads(arithmetic_output.read_bytes())
    need(arithmetic['status'] == 'PASS_PRIVATE_GUARD_UNSIGNED_BOUNDARIES' and len(arithmetic['cases']) == 28
         and sum('returned' in r for r in arithmetic['cases']) == 16
         and sum('rejected' in r for r in arithmetic['cases']) == 12, 'complete original arithmetic positives and rejected domains')
    for relative, raw in original.items():
        need((HERE / relative).read_bytes() == raw, 'all complete inputs unchanged after proof ' + relative)
    need((HERE / 'input-index.json').read_bytes() == index_raw and not forbidden,
         'unchanged index and no child/network attempt')
    report = dict(status='PASS_FE3398_COMPLETE_ORIGINAL1172_CASES_1604_LEAVES_1460_COMBINATIONS',
        source=pin(source), canonical_source=pin(canonical), actual_functions=3398, selected_functions=99,
        aggregate_selected_functions=97, linked_support_functions=2, untouched_selected_aggregate_bodies=88,
        admitted_changed_selected_wrappers=9, counts=expected_counts,
        original_partition_guard_contracts_support_and_arithmetic_whole_bytes_unchanged=True,
        complete_actual_original_route_API_executed='actual3397_fe_domain', original_API_name_preserved=True,
        complete_historical_and_predecessor_source_inverses=inverse_checks,
        all_original_complete_proof_contents_equal_by_canonical_bytes_and_SHA256_after_explicit_metadata=True,
        complete_source_proof=proof_pin, full_original_proof_comparison=comparison_pin,
        complete_source_relation=relation_pin, arithmetic=dict(report=file_pin(arithmetic_output), positive=16, rejected=12),
        all_frozen_input_files=len(original), complete_input_before_after=index['files'],
        complete_binding_reads=bindings, elapsed_seconds=time.monotonic()-started,
        original_99_function_contract_and_source_checks_retained=True,
        original_numerical_complete_all8_Owner_and84_word_tombstone_predicates_still_required=True,
        original_full_cold_object_and_link_binding_still_required=True,
        original_family_and_Owner_domain_preconditions_still_required=True,
        frame_interior_family_invariance_proved=False,
        native_execution_performed=False, Torch_executed=False,
        numerical_qualification_transferred=False, forbidden_process_or_network_attempts=forbidden)
    report_pin = output('report.json', report)
    print(json.dumps(dict(status=report['status'], report=report_pin, counts=expected_counts,
                          arithmetic_positive=16, arithmetic_rejected=12, native_or_Torch_executed=False), sort_keys=True))


if __name__ == '__main__':
    main()
