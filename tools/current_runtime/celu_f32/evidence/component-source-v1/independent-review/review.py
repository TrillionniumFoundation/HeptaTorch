#!/usr/bin/env python3
"""Independent complete-body/source-role review; no runtime qualification."""
import hashlib
import json
from pathlib import Path
import re
import stat

B = Path('/home/qq/heptatorch-work/20261210-96be4b2d')
D = B / 'HeptaTorch/tools/current_runtime/celu_f32'
O = B / 'celu-component-readonly-review-v1'


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def stable(path, pin=None):
    before = path.lstat()
    assert path.resolve(strict=True) == path and stat.S_ISREG(before.st_mode) and before.st_nlink == 1
    raw = path.read_bytes()
    after = path.lstat()
    key = lambda s: (s.st_dev, s.st_ino, s.st_mode, s.st_size, s.st_mtime_ns, s.st_ctime_ns)
    assert key(before) == key(after) and (pin is None or sha(raw) == pin)
    return raw


def functions(raw):
    starts = list(re.finditer(rb'(?m)^fn ([A-Za-z_][A-Za-z_0-9]*)[(]', raw))
    result = {}
    for i, match in enumerate(starts):
        name = match[1].decode()
        body = raw[match.start():starts[i + 1].start() if i + 1 < len(starts) else len(raw)]
        assert name not in result and body.endswith(b'end\n')
        result[name] = body
    return result


def main():
    installation = json.loads(stable(B / 'celu-component-preflight-v1/installation.json',
        '4509bc9a3ebe034abbc8fc4d58b330f2c4c916caf6af0b1c280f2140caf67476'))
    contract_raw = stable(D / 'source-contract.json',
        'afa3814dfda353e1c3fd2036c19f08cca13ed29dbac8bc57f7a2d4ea430b8a9d')
    contract = json.loads(contract_raw)
    assert len(installation['files']) == 22
    watched = {D / 'source-contract.json': contract_raw}
    for row in installation['files']:
        path = Path(row['path'])
        raw = stable(path, row['sha256'])
        assert len(raw) == row['bytes']
        watched[path] = raw
    role_files = dict(contract['local_inputs'], **contract['kernel_files'])
    assert set(role_files) == {str(p.relative_to(D)) for p in watched if p.name != 'source-contract.json'}
    for relative, expected in role_files.items():
        assert sha(watched[D / relative]) == expected
    assert set(p for p in D.rglob('*') if p.is_file()) == set(watched)
    original = stable(B / 'integrated-activation1083/attempt-v1/sealed-v1/aggregate.hepta',
        'c17b578ffcb56e2895efc4e54c88226499d9a4ce3c2fdc5a525b8240696ff214')
    candidate = stable(B / 'celu-component-preflight-v2/sealed/aggregate.hepta',
        'd15a2c2f878d01088e3ee7152734e788509390e361527797819d253526d91cfe')
    before, after = functions(original), functions(candidate)
    assert len(before) == 1083 and len(after) == 1095
    changed = {name for name in before if before[name] != after[name]}
    added = set(after) - set(before)
    assert changed == set(contract['changed_functions']) and added == set(contract['added_functions'])
    assert len(changed) == 6 and len(added) == 12
    model = json.loads(stable(B / 'celu-native-model-v2/interpreter-admission.json',
        '42ed8bd42f33a7f8e2a703c2c6e73946caf3b5f6f40e997442a4828c9f4b64d1'))
    # This includes all65 arithmetic/layout closure bodies plus the outer entry body.
    model_roles = model['complete_body_sha256']
    assert all(sha(after[name]) == expected for name, expected in model_roles.items())
    inverses = []
    tensor = json.loads(watched[D / 'tensor-path-derivation.json'])
    for row in tensor['derivations']:
        body = watched[D / row['path']]
        assert sha(body) == row['sha256']
        for edit in reversed(row['changes']):
            current, previous = edit['after'].encode(), edit['before'].encode()
            assert body.count(current) == 1
            body = body.replace(current, previous, 1)
        expected = watched[D / ('parent-bodies/' + row['parent_function'] + '.hepta')]
        assert body == expected and body == before[row['parent_function']] and sha(body) == row['parent_sha256']
        inverses.append(dict(kind='complete-tensor-path', parent=row['parent_function'],
                             source_sha256=row['sha256'], restored_sha256=sha(body), edits=len(row['changes'])))
    exponential = json.loads(watched[D / 'positive-expm1-derivation.json'])
    for row in exponential['functions']:
        matching = [(name, raw) for name, raw in after.items() if sha(raw) == row['derived_sha256']]
        assert len(matching) == 1
        name, body = matching[0]
        for edit in reversed(row['changes']):
            current, previous = edit['after'].encode(), edit['before'].encode()
            assert body.count(current) == 1
            body = body.replace(current, previous, 1)
        expected = watched[D / ('parent-bodies/' + row['parent_function'] + '.hepta')]
        assert body == expected and body == before[row['parent_function']] and sha(body) == row['parent_sha256']
        inverses.append(dict(kind='complete-expm1-body', derived=name, parent=row['parent_function'],
                             source_sha256=row['derived_sha256'], restored_sha256=sha(body), edits=len(row['changes'])))
    # Explicitly inspect the actual local entry and the empty-safe parameter route.
    fwd = after['native_f32_celu'].decode()
    back = after['native_f32_celu_backward'].decode()
    unary = after['native_parameterized_elu_unary'].decode()
    assert '"value":65558' in unary and '"value":24' in unary
    assert '"function":"valid_f32"' in unary
    assert fwd.index('block celu_parameter_entry(') < fwd.index('block early_parameter_check(')
    assert fwd.index('native_celu_forward_inverse') < fwd.index('block loop(')
    assert back.index('native_celu_backward_inverse') < back.index('block loop(')
    assert '"value":176' in fwd and '"value":176' in back
    assert '"function":"integer_pointwise_layout"' in fwd
    assert '"function":"to_view_refresh"' in fwd
    assert '"function":"native_parameterized_leaky_phase"' in fwd
    assert '"function":"native_parameterized_leaky_phase"' in back
    assert after['history_original_partial_check_node'] == before['history_original_partial_check_node']
    assert after['gradient_apply'] == before['gradient_apply']
    bound = after['native_hardtanh_bound_convert'].decode()
    assert 'invalid_parameter:u64 = const() {"value":1}' in bound
    for path, raw in watched.items():
        assert stable(path) == raw
    report = dict(schema='heptatorch.celu-component.independent-source-review.v1',
        status='PASS_BOUNDED_COMPLETE_SOURCE_ROLE_AND_BODY_REVIEW_ONLY',
        source_sha256=sha(candidate), project_sha256=sha(watched[D / 'project.py']),
        contract_sha256=sha(contract_raw), functions=1095,
        exact_original22_source_files_preserved_across_rg_driver_fix=True,
        complete_component_files=len(watched), all23_contract_and_source_roles_match=True,
        changed_parent_functions=sorted(changed), added_functions=sorted(added),
        independently_reversed_complete_derivations=inverses,
        model_function_bodies_identical_in_full_component=len(model_roles),
        model_reachable_closure=65, checked_model_scope='arithmetic/layout and outer zero-alpha entry only',
        actual_dispatch={'command':3, 'selector':65558, 'graph':79, 'alpha_raw64_record_offset':24},
        reviewed_parameters={'zero_alpha_signs_rejected_before_allocation':True,
          'raw_F64_alpha_saved_at_existing_parameter_slot176':True,
          'forward_raw_double_reciprocal_then_checked_F32_conversion':True,
          'backward_F32_alpha_widen_then_reciprocal_and_checked_conversion':True,
          'both_conversions_outside_element_loops_including_empty':True,
          'parameter_conversion_refusal_status':1,
          'negative_NaN_sign_payload_preservation_uses_exact_passed_v2_bodies':True},
        reviewed_layout={'forward':'integer_pointwise_layout',
          'direct_incoming':'native_parameterized_elu_incoming_layout',
          'scalar_vector_phase':'native_parameterized_leaky_phase',
          'same_view_history_refreshed_before_successful_tensor_creation':True},
        saved_and_Owner_boundary={'input_saved_membership_added_for_graph79':True,
          'existing_Saved_checker_body_byte_identical':True,
          'existing_gradient_apply_body_byte_identical':True,
          'complete_actual_Saved_error_priority_and_Owner_transactions_still_require_native_gates':True},
        blocking_source_defects_found=[],
        remaining_native_gates=['unique final candidate cold pair and whole source admission',
          'all original1600 native numeric/refusal cases', 'all original12 actual Saved/overflow priorities',
          'public gradient metadata/alias and repeated backward', 'complete release and saved-free errors',
          'whole Owner atomic rollback', 'actual allocation refusal and recovery',
          'complete physical stream/Owner pure replay'],
        native_executed=False, Torch_executed=False, numerical_native_qualification_transferred=False,
        files={str(path.relative_to(D)): {'sha256':sha(raw),'bytes':len(raw)} for path,raw in watched.items()})
    output = O / 'independent-source-review.json'
    with output.open('x') as stream:
        stream.write(json.dumps(report, sort_keys=True, indent=2) + '\n')
    print(json.dumps({'report':str(output), 'sha256':sha(output.read_bytes()), **report}, sort_keys=True), flush=True)


if __name__ == '__main__':
    main()
