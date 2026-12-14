#!/usr/bin/env python3
"""Strict independent Torch/native comparison for the frozen four217 cases.

Offline recovery revision 2; the unavailable earlier body is not claimed as a
byte-identical ancestor. This entry reads evidence and never launches a process.
"""
from pathlib import Path
import argparse
import itertools
import json
import sys
import traceback

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from reader_support import Inputs, dump, module, need, sha

READER_PINS = {
    'reader_support.py': (2671, 'e46af51fec5730f84dc72e23d8fcf71fe38f2188e065c75c35973c87417ad191'),
    'native_records.py': (11539, 'c71f5b2ac3ed8667bdaca1ec4ade242966bc7db1dc703f2684af1a1512a30780'),
    'reference_records.py': (16356, '54d05b4ddc9bbc3af0e2bce44ea768765ceecbf0ddf6495f27ee0b6af4d0316d'),
}


def strict_equal(left, right):
    if type(left) is not type(right):
        return False
    if isinstance(left, dict):
        return set(left) == set(right) and all(strict_equal(left[k], right[k]) for k in left)
    if isinstance(left, list):
        return len(left) == len(right) and all(strict_equal(a, b) for a, b in zip(left, right))
    return left == right


def contiguous(shape, strides):
    if any(size == 0 for size in shape):
        return True
    stride = 1
    for size, actual in reversed(list(zip(shape, strides))):
        if size != 1:
            if actual != stride:
                return False
            stride *= size
    return True


def snapshot(value):
    descriptor = value['descriptor']
    need(value['rank'] == len(value['shape']) == len(value['strides']) == 5
         and value['dtype'] in (5, 6) and value['width'] == 2
         and descriptor[4] in (0, 1) and descriptor[5] in (0, 44)
         and descriptor[83] in (0, 1),
         'finite original typed leaf/view/noAD descriptor mapping')
    is_view = bool(descriptor[83])
    requires_grad = descriptor[4]
    return dict(shape=value['shape'], strides=value['strides'], numel=value['numel'],
        storage_offset=value['offset'] * value['width'], storage_bytes=value['storage_bytes'],
        version=value['version'], requires_grad=requires_grad,
        is_leaf=not requires_grad or descriptor[5] == 0,
        grad_fn=None if descriptor[5] == 0 else 'AsStridedBackward0',
        physical_hex=value['physical_hex'], logical_hex=value['logical_hex'],
        contiguous=contiguous(value['shape'], value['strides']), channels_last=False,
        dtype={5: 'torch.float16', 6: 'torch.bfloat16'}[value['dtype']],
        element_width=value['width'], is_view=is_view, base_is_none=not is_view)


def tensor_key(value):
    return value['node'], value['incarnation']


def relations(roles):
    return {
        left + '--' + right: dict(
            same_tensor=tensor_key(roles[left]) == tensor_key(roles[right]),
            same_storage=roles[left]['storage'] == roles[right]['storage'],
            left_version=roles[left]['version'], right_version=roles[right]['version'])
        for left, right in itertools.combinations(sorted(roles), 2)}


def canonical_relations(rows):
    result = {}
    for name, row in rows.items():
        parts = name.split('--')
        need(len(parts) == 2 and len(set(parts)) == 2
             and set(row) == {'same_tensor', 'same_storage', 'left_version', 'right_version'},
             'complete original pairwise identity and Version record')
        left, right = parts
        if left > right:
            left, right = right, left
            row = dict(same_tensor=row['same_tensor'], same_storage=row['same_storage'],
                       left_version=row['right_version'], right_version=row['left_version'])
        key = left + '--' + right
        need(key not in result, 'one canonical record for each relationship')
        result[key] = row
    return result


def native_binding(roles):
    base = roles.get('base')
    bound = []
    if base is not None:
        descriptor = base['descriptor']
        if descriptor[45]:
            bound = sorted(name for name, value in roles.items()
                if tensor_key(value) == (descriptor[48], descriptor[49]))
            need(bool(bound), 'full actual bound gradient role exists')
    return dict(leaf_present=base is not None,
        leaf_public=base is not None and bool(base['descriptor'][25] & 0xffffffff),
        gradient_is_none=not bool(bound), gradient_roles=bound)


def native_edges(roles):
    base = roles.get('base')
    result = {}
    for name in ('view1', 'view2'):
        if name not in roles:
            continue
        descriptor = roles[name]['descriptor']
        actual_base = (descriptor[80], descriptor[81])
        matches = base is not None and actual_base == tensor_key(base)
        result[name] = dict(has_base=bool(descriptor[83]),
                            base_is_leaf=matches, base_impl_is_leaf=matches)
    return result


def compare(native, reference, plan):
    cases = native['cases']
    need(len(cases) == len(reference) == len(plan['cases']) == 4,
         'all four original cases on both sides')
    fields = plan['compared_snapshot_fields']
    need(len(fields) == len(set(fields)) == 17, 'all17 fields, no exclusions')
    differences, details, versions = [], [], []
    counts = dict(cases=4, successful_reference_cases=0, compared_checkpoints=0,
                  compared_snapshots=0, compared_fields=0, shape_refusal_controls=0)

    def equal(path, left, right):
        result = strict_equal(left, right)
        if not result:
            differences.append(dict(path=path, native=left, reference=right))
        return result

    for index, (case, observed, recipe) in enumerate(zip(cases, reference, plan['cases'])):
        need((case['dtype'], case['order']) ==
             (observed['dtype'], observed['order']) == (recipe['dtype'], recipe['order'])
             and observed['case_id'] == recipe['case_id'] == index,
             'original dtype/order pairing without case substitution')
        equal([index, 'reference_status'], 'ok', observed['status'])
        if observed['status'] == 'ok':
            counts['successful_reference_cases'] += 1
        native_rows = {row['label']: row for row in case['snapshots']}
        need(len(native_rows) == len(case['snapshots']), 'unique original native snapshot labels')
        common_native = [row['label'] for row in case['snapshots']
                         if row['label'] not in recipe['native_only_checkpoints']]
        need(common_native == recipe['common_checkpoints']
             and set(native_rows) == set(recipe['common_checkpoints'] + recipe['native_only_checkpoints']),
             'all native common checkpoints and both native-only controls retained')
        reference_rows = {row['label']: row for row in observed['timeline']}
        need(len(reference_rows) == len(observed['timeline']), 'unique actual reference checkpoint labels')
        equal([index, 'complete_reference_checkpoints'],
              recipe['common_checkpoints'], [row['label'] for row in observed['timeline']])
        tensor_map, reverse_tensor, storage_map, reverse_storage = {}, {}, {}, {}
        identity_rows, checkpoint_rows = [], []

        def bind(kind, key, actual, forward, reverse, label, role):
            if key in forward:
                equal([index, label, role, kind, 'stable-forward'], forward[key], actual)
            else:
                forward[key] = actual
            if actual in reverse:
                equal([index, label, role, kind, 'injective-reverse'],
                      list(reverse[actual]) if isinstance(reverse[actual], tuple) else reverse[actual],
                      list(key) if isinstance(key, tuple) else key)
            else:
                reverse[actual] = key

        for label in recipe['common_checkpoints']:
            if label not in reference_rows:
                continue
            nrow, rrow = native_rows[label], reference_rows[label]
            roles = nrow['roles']
            need(set(roles) == set(recipe['expected_snapshot_roles'][label]),
                 'original native role census matches the full frozen plan')
            same_roles = equal([index, label, 'roles'], sorted(roles), sorted(rrow['snapshots']))
            if not same_roles:
                continue
            mapped = {name: snapshot(value) for name, value in roles.items()}
            for role in sorted(roles):
                left, right = mapped[role], rrow['snapshots'][role]
                need(set(left) == set(right) == set(fields), 'whole17-field record schema')
                for field in fields:
                    equal([index, label, role, field], left[field], right[field])
                    counts['compared_fields'] += 1
                counts['compared_snapshots'] += 1
                ident = rrow['tensor_identities'][role]
                bind('TensorImpl', tensor_key(roles[role]), ident['tensor_impl'],
                     tensor_map, reverse_tensor, label, role)
                bind('StorageImpl', roles[role]['storage'], ident['storage_impl'],
                     storage_map, reverse_storage, label, role)
                identity_rows.append(dict(label=label, role=role,
                    native_tensor=list(tensor_key(roles[role])), native_storage=roles[role]['storage'],
                    actual_Torch_tensor_impl=ident['tensor_impl'],
                    actual_Torch_storage_impl=ident['storage_impl'],
                    actual_Torch_python_id=ident['python_id']))
            nr = relations(roles)
            rr = canonical_relations(rrow['relations'])
            equal([index, label, 'complete_pairwise_relations'], nr, rr)
            public_counts = {name: value['descriptor'][25] & 0xffffffff for name, value in roles.items()}
            equal([index, label, 'explicit_public_role_counts'], public_counts, rrow['public_counts'])
            equal([index, label, 'leaf_gradient_binding'], native_binding(roles), rrow['leaf_binding'])
            equal([index, label, 'complete_view_base_edges'], native_edges(roles), rrow['view_edges'])
            checkpoint_rows.append(dict(label=label, native=mapped, reference=rrow['snapshots'],
                native_relations=nr, reference_relations=rr,
                native_public_counts=public_counts, reference_public_counts=rrow['public_counts'],
                native_leaf_binding=native_binding(roles), reference_leaf_binding=rrow['leaf_binding'],
                native_view_edges=native_edges(roles), reference_view_edges=rrow['view_edges'],
                actual_Torch_weak_liveness=rrow['weak_liveness']))
            counts['compared_checkpoints'] += 1
            for grad in ('oldgrad', 'newgrad'):
                if grad in roles:
                    versions.append(dict(case_id=index, label=label, role=grad,
                        native=mapped[grad]['version'], actual_Torch=rrow['snapshots'][grad]['version'],
                        directly_equal=strict_equal(mapped[grad]['version'], rrow['snapshots'][grad]['version'])))
        controls = observed['controls']
        equal([index, 'shape_refusal_control_count'], 1, len(controls))
        if len(controls) == 1:
            control = controls[0]
            need(control['label'] == 'seed-shape-original-refusal',
                 'the original independently observed malformed-shape operation')
            failure = control['exception']
            equal([index, 'shape_refusal_exception_type'], 'RuntimeError',
                  None if failure is None else failure.get('type'))
            message = '' if failure is None else failure.get('message', '')
            equal([index, 'shape_refusal_reason'], True, all(part in message for part in
                ('Mismatch in shape', 'grad_output[0]', 'output[0]',
                 '[1, 1, 2, 1, 2]', '[2, 1, 2, 1, 2]')))
            equal([index, 'shape_refusal_has_original_traceback'], True,
                  isinstance(failure, dict) and bool(failure.get('traceback')))
            equal([index, 'shape_refusal_full_snapshots'],
                  control['snapshots_before'], control['snapshots_after'])
            equal([index, 'shape_refusal_full_identities'],
                  control['identities_before'], control['identities_after'])
            equal([index, 'shape_refusal_original_snapshot_flag'], True,
                  control['actual_snapshots_unchanged'])
            equal([index, 'shape_refusal_original_identity_flag'], True,
                  control['actual_identities_unchanged'])
            counts['shape_refusal_controls'] += 1
        final_refs = observed['final_weak_liveness']
        if observed['status'] == 'ok':
            need(set(final_refs) == {'base', 'seed', 'view1', 'view2', 'oldgrad', 'badseed',
                                    'newgrad', 'newgrad_second', 'newgrad_republished'},
                 'all nine actually observed public Python wrapper roles retained')
        equal([index, 'all_observed_Python_wrappers_released'],
              {name: False for name in final_refs}, final_refs)
        equal([index, 'native_final_live_roles'], {}, case['snapshots'][-1]['roles'])
        details.append(dict(case_id=index, dtype=recipe['dtype'], order=recipe['order'],
            reference_status=observed['status'], reference_error=observed.get('error'),
            checkpoints=checkpoint_rows, complete_identity_pairs=identity_rows,
            original_reference_controls=controls, final_actual_Torch_weak_liveness=final_refs,
            native_only_checkpoints=recipe['native_only_checkpoints'],
            TensorImpl_identity_compared_separately_from_Python_wrapper_identity=True))
    expected = dict(cases=4, successful_reference_cases=4,
        compared_checkpoints=plan['expected_common_checkpoints'],
        compared_snapshots=plan['expected_common_snapshots'],
        compared_fields=17 * plan['expected_common_snapshots'], shape_refusal_controls=4)
    need(expected['compared_checkpoints'] == 98 and expected['compared_snapshots'] == 466
         and expected['compared_fields'] == 7922, 'original full common denominator')
    equal(['complete_comparison_denominator'], expected, counts)
    return dict(schema='heptatorch.typed-autograd217.independent-comparison.v2',
        status='PASS_INDEPENDENT_TORCH_COMPARISON' if not differences else 'FAIL_INDEPENDENT_TORCH_COMPARISON',
        counts=counts, expected_counts=expected, differences=differences, cases=details,
        complete_gradient_Version_pairs=versions,
        Version_policy='direct_actual_equality_no_offset_no_replacement_no_exclusion',
        original17_fields=fields, native_protocol_controls_compared_to_Torch=False,
        native_protocol_controls_retained_by_complete_gate_replay=True,
        public_counts_mean_explicit_observed_API_roles_not_Python_internal_refcounts=True,
        Python_weak_liveness_not_equated_with_native_private_Tensor_lifetime=True,
        general_DAG_qualified=False, reader_native_executed=False, reader_Torch_executed=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('native', 'gate', 'build', 'reference', 'repository', 'output'):
        parser.add_argument('--' + name, type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'isolated read-only record comparison')
    output = args.output.resolve()
    protected = (args.native, args.build, args.reference, args.gate.parent, HERE)
    need(not output.exists() and all(not output.is_relative_to(path.resolve(strict=True))
                                    for path in protected),
         'independent fresh output outside every original evidence/source root')
    output.mkdir(parents=True, exist_ok=False)
    inputs = Inputs()
    try:
        for name, (size, digest) in READER_PINS.items():
            inputs.read(HERE / name, dict(bytes=size, sha256=digest))
        inputs.read(Path(__file__).resolve())
        native_reader = module(HERE / 'native_records.py', 'recovered217_native_record_reader',
                               READER_PINS['native_records.py'][1], inputs)
        reference_reader = module(HERE / 'reference_records.py', 'recovered217_reference_record_reader',
                                  READER_PINS['reference_records.py'][1], inputs)
        native, native_proof = native_reader.read_all(args.native, args.gate, args.build, inputs)
        actual_reference, reference_proof = reference_reader.read_all(args.reference, args.repository, inputs)
        plan = inputs.json(HERE / 'fixed-four-plan.json')
        result = compare(native, actual_reference, plan)
        need('torch' not in sys.modules, 'pure comparison imported no Torch runtime')
        ledger = inputs.recheck()
        result.update(native_record_proof=native_proof, reference_record_proof=reference_proof,
                      all_input_bodies_and_metadata_rechecked=True, complete_input_files=len(ledger),
                      recovered_reader_revision=2,
                      previous_unpersisted_reader_static_result_not_inherited=True)
        dump(output / 'input-ledger.json', ledger)
        dump(output / 'report.json', result)
        print(json.dumps(dict(status=result['status'], counts=result['counts'],
            differences=len(result['differences']), native_executed=False, Torch_executed=False),
            sort_keys=True), flush=True)
        return 0 if result['status'] == 'PASS_INDEPENDENT_TORCH_COMPARISON' else 1
    except BaseException as error:
        failure = dict(status='FAIL_RECORD_BINDING_OR_REPLAY', error_type=type(error).__name__,
            error=str(error), traceback=traceback.format_exc(), native_executed=False,
            Torch_executed=False, automatic_retry=False,
            all_original_evidence_preserved=True, inputs_recorded_before_failure=inputs.rows)
        try:
            inputs.recheck()
            failure['inputs_rechecked_after_failure'] = True
        except BaseException as recheck_error:
            failure['input_recheck_failure'] = dict(type=type(recheck_error).__name__,
                error=str(recheck_error), traceback=traceback.format_exc())
        dump(output / 'failure.json', failure)
        raise


if __name__ == '__main__':
    raise SystemExit(main())
