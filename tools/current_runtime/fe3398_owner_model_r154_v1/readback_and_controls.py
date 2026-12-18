"""Read the completed FE proof, account for actual body identities, run original28 controls."""
import base64
import gc
import gzip
import hashlib
import io
import json
from pathlib import Path
import runpy
import sys
import types

HERE = Path(__file__).resolve().parent
PROOF = dict(bytes=100930197, sha256='56a1f9baa3147fcdad58365128a20f86fea51af35493ddf5bf769b309422afbc')
ORIGINAL = dict(bytes=100931190, sha256='b5d1d30e82479f7c778c0a245ccdb6ec66848184ef9c44921e534729fc8a3094')
SOURCE = '8773b0a310d93b889d211ac871583e132dc277cfba90f57913161d573ce5204d'
TARGET = 'f64binaryad_node_valid'


def need(value, message):
    if not value:
        raise ValueError('completed FE3398 evidence readback: ' + message)


def main():
    forbidden = []
    def guard(event, args):
        if event.startswith(('subprocess.', 'socket.')) or event in ('os.system', 'os.exec', 'os.posix_spawn', 'os.fork', 'pty.spawn'):
            forbidden.append(event)
            raise RuntimeError('readback forbids child, native, Torch or network operations: ' + event)
    sys.addaudithook(guard)
    verify_raw = (HERE / 'verify.py').read_bytes()
    need(hashlib.sha256(verify_raw).hexdigest() == '2eb300fb998f9e71cab4d586e8ddaf03fa80e853f5dcd8074ae2813b276fa6ff', 'whole actual first verifier')
    v = types.ModuleType('complete_first_FE_verifier_for_readback')
    v.__file__ = str(HERE / 'verify.py')
    exec(compile(verify_raw, v.__file__, 'exec', dont_inherit=True, optimize=0), v.__dict__)
    index_raw = (HERE / 'input-index.json').read_bytes()
    need(v.pin(index_raw) == dict(bytes=6112, sha256='32177e6c0df830b8c20790f170c287cd09e5253ca7cd01765f5b7f20d35c5b13'), 'whole originally frozen input census')
    index = json.loads(index_raw)
    for relative, expected in index['files'].items():
        need(v.file_pin(HERE / relative) == expected, 'complete unchanged execution input ' + relative)
    archives = json.loads((HERE / 'inputs/archives.json').read_bytes())
    def compressed(name):
        row = archives[name]
        text = (HERE / row['path']).read_bytes()
        need(v.pin(text) == row['transport'] and text.endswith(b'\n'), 'complete transport ' + name)
        zipped = base64.b64decode(text[:-1], validate=True)
        need(v.pin(zipped) == row['gzip'], 'complete gzip identity ' + name)
        digest, size = hashlib.sha256(), 0
        with gzip.GzipFile(fileobj=io.BytesIO(zipped), mode='rb') as stream:
            while chunk := stream.read(1048576):
                digest.update(chunk)
                size += len(chunk)
        need(dict(bytes=size, sha256=digest.hexdigest()) == row['raw'], 'complete raw hash/CRC/EOF ' + name)
        return zipped
    source = gzip.decompress(compressed('actual3398'))
    previous = gzip.decompress(compressed('previous3397'))
    need(v.pin(source) == dict(bytes=11133315, sha256=SOURCE), 'whole actual8773 source')
    need(v.pin(previous) == dict(bytes=11127081, sha256='a38b5f15071959f8b092a04730012ce0266d1ab084c535908c036c7749305569'), 'whole actual predecessor source')
    actual_body, original_body = v.functions(source)[TARGET], v.functions(previous)[TARGET]
    actual_pin, original_pin = v.pin(actual_body), v.pin(original_body)
    need(actual_pin['sha256'] == '442337b2569909803ffd4cb1d3d86c59f1b9fa19ba26316022942574a65a05cf'
         and original_pin['sha256'] == '9caf966b2a8304d9f2f9b6e1c0cef766584cb827038d10bc438d14bc73e1bbec', 'both complete actual source-body identities')
    old_gzip = compressed('original_report')
    need(archives['original_report']['raw'] == ORIGINAL, 'whole original complete report identity')
    with gzip.GzipFile(fileobj=io.BytesIO(old_gzip), mode='rb') as stream:
        old = json.load(io.TextIOWrapper(stream, encoding='utf-8'))
    need(old['actual_source_sha256'] == v.pin(previous)['sha256'] and old['actual_functions'] == 3397,
         'original report remains attributed to its actual source')
    excluded_old = {'actual_functions', 'actual_source_sha256', 'schema',
                    'source_admission_producers_before_after', 'complete_input_before_after'}
    excluded_actual = {'actual_functions', 'actual_source_sha256', 'schema',
                       'source_admission_producers_before_after', 'whole_original_FE_proof_source_inverse_exact'}
    old_view = {k:x for k,x in old.items() if k not in excluded_old}
    original_semantic = v.json_pin(old_view)
    original_paths = []
    def originals(node, path=()):
        if isinstance(node, dict):
            if 'actual_body_sha256' in node and TARGET in node['actual_body_sha256']:
                need(node['actual_body_sha256'][TARGET] == original_pin['sha256'], 'exact historical evidence body hash')
                original_paths.append(path + ('actual_body_sha256', TARGET))
            for k, child in node.items():
                originals(child, path + (k,))
        elif isinstance(node, list):
            for i, child in enumerate(node):
                originals(child, path + (i,))
    originals(old['actual_FE_domain'], ('actual_FE_domain',))
    del old_view, old, old_gzip
    gc.collect()
    proof_path = HERE / 'actual-v1/complete-source-proof.json'
    need(v.file_pin(proof_path) == PROOF, 'whole completed new-source proof')
    with proof_path.open(encoding='utf-8') as stream:
        actual = json.load(stream)
    need(actual['actual_source_sha256'] == SOURCE and actual['actual_functions'] == 3398
         and actual['whole_original_FE_proof_source_inverse_exact'] is True,
         'complete original route really returned its actual source and full inverse')
    need(actual['selected_functions'] == 99 and actual['aggregate_functions'] == 97
         and actual['linked_support_functions'] == 2 and len(actual['unchanged_actual_body_sha256']) == 88
         and len(actual['changed_actual_body_identities']) == 9, 'entire original99 function population')
    expected = dict(complete_guard_cases=1172, total_completed_leaves=1604,
                    original_guard_combinations_accounted_for=1460, unfinished_branches=0, discarded_branches=0)
    domain = actual['actual_FE_domain']
    need({k:domain[k] for k in expected} == expected and len(domain['complete_guard_proofs']) == 1172,
         'all original guard cases, complete leaves and combinations')
    replacements, addresses = [], []
    def project(node, path=()):
        if isinstance(node, dict):
            if 'actual_body_sha256' in node and TARGET in node['actual_body_sha256']:
                mapping = node['actual_body_sha256']
                need(mapping[TARGET] == actual_pin['sha256'], 'actual guard evidence binds full new body')
                address = path + ('actual_body_sha256', TARGET)
                addresses.append(address)
                replacements.append((mapping, dict(path=list(address), field='actual_body_sha256', function=TARGET,
                    original_source_body=original_pin, actual_source_body=actual_pin)))
                mapping[TARGET] = original_pin['sha256']
            for k, child in node.items():
                project(child, path + (k,))
        elif isinstance(node, list):
            for i, child in enumerate(node):
                project(child, path + (i,))
    project(domain, ('actual_FE_domain',))
    need(addresses == original_paths and len(addresses) == 720, 'all and only720 matching source-identity evidence paths')
    actual_view = {k:x for k,x in actual.items() if k not in excluded_actual}
    projected_semantic = v.json_pin(actual_view)
    need(projected_semantic == original_semantic,
         'every other full evidence field, guard decision, path and return remains equal')
    for mapping, record in replacements:
        mapping[TARGET] = actual_pin['sha256']
    need(v.json_pin(actual) == PROOF and v.file_pin(proof_path) == PROOF,
         'complete actual report remains unchanged with every new body identity')
    out = HERE / 'readback-v1'
    out.mkdir(exist_ok=False)
    def save(name, value):
        path = out / name
        with path.open('x', encoding='utf-8') as stream:
            json.dump(value, stream, sort_keys=True, indent=2, allow_nan=False)
            stream.write('\n')
        result = v.file_pin(path)
        need(result == v.json_pin(value), 'whole readback output ' + name)
        return result
    mapping_pin = save('complete720-source-identity-records.json', [record for mapping,record in replacements])
    comparison_pin = save('complete-original-comparison.json', dict(
        status='PASS_COMPLETE_FE_EVIDENCE_WITH_EXACT_ACTUAL_SOURCE_IDENTITY_MAPPING',
        original_report=ORIGINAL, actual_report=PROOF, original_semantic=original_semantic,
        projected_actual_semantic=projected_semantic, records=mapping_pin, mapped_identity_fields=720,
        original_excluded_top_metadata=sorted(excluded_old), actual_excluded_top_metadata=sorted(excluded_actual),
        all_other_complete_evidence_fields_equal=True, actual_raw_report_modified=False,
        mapping_only_in_comparison_view=True, actual_source_bodies_substituted=False,
        original_first_comparator_failure_preserved=True))
    old_argv = sys.argv[:]
    arithmetic_path, arithmetic_output = HERE / 'derived/check_arithmetic.py', out / 'arithmetic-boundaries.json'
    need(v.file_pin(arithmetic_path) == dict(bytes=2717,sha256='3140a5c8f661836bec32cc13b8ab32bca5c5adc5222619395a368af180f7bd56'), 'full original arithmetic program')
    try:
        sys.argv = [str(arithmetic_path), str(arithmetic_output)]
        runpy.run_path(str(arithmetic_path), run_name='__main__')
    finally:
        sys.argv = old_argv
    arithmetic = json.loads(arithmetic_output.read_bytes())
    need(arithmetic['status'] == 'PASS_PRIVATE_GUARD_UNSIGNED_BOUNDARIES' and len(arithmetic['cases']) == 28
         and sum('returned' in row for row in arithmetic['cases']) == 16
         and sum('rejected' in row for row in arithmetic['cases']) == 12, 'all16 original boundaries and12 rejection controls')
    for relative, expected_pin in index['files'].items():
        need(v.file_pin(HERE / relative) == expected_pin, 'all complete frozen inputs unchanged ' + relative)
    need(v.file_pin(proof_path) == PROOF and not forbidden, 'actual proof unchanged and no native/Torch/network attempt')
    report = dict(status='PASS_FE3398_ORIGINAL1172_1604_1460_AND28_CONTROLS',
        actual_source=v.pin(source), previous_source=v.pin(previous), actual_complete_proof=PROOF,
        counts=expected, selected_functions=99, aggregate_functions=97, linked_support_functions=2,
        original_arithmetic=dict(report=v.file_pin(arithmetic_output), positive=16, rejected=12),
        complete_source_identity_comparison=comparison_pin, complete720_identity_records=mapping_pin,
        all_guard_expectations_budgets_and_semantic_outputs_unchanged=True,
        all_complete_inverses_still_required_and_original_route_executed=True,
        first_execution=dict(session=44041,actual_exit_code=1,original_FE_route_completed=True,
            failure='additional report comparator required old body SHA for720 new-source evidence fields',
            report_and_failure_preserved=True),
        this_execution='complete data readback plus original28 arithmetic controls; no FE rerun',
        original_numerical_all8_Owner_84word_tombstone_and_cold_bindings_still_required=True,
        original_family_and_Owner_domain_preconditions_still_required=True,
        frame_interior_family_invariance_proved=False,
        native_execution_performed=False,Torch_executed=False,numerical_qualification_transferred=False,
        forbidden_process_or_network_attempts=forbidden)
    report_pin = save('report.json', report)
    print(json.dumps(dict(status=report['status'],report=report_pin,counts=expected,
        source_identity_records=720,arithmetic_positive=16,arithmetic_rejected=12),sort_keys=True))


if __name__ == '__main__':
    main()
