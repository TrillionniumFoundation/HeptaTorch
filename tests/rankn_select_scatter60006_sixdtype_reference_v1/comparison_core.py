"""Strict original356 comparison; candidate-domain controls never become error parity."""


def compare(native, official, native_frames, fixtures, public, numeric, records, report, need):
    counts = records.validate(official, report, fixtures, public, need)
    population = public.population(fixtures)
    need(len(native) == len(official) == len(native_frames) == 356, 'complete original356 populations')
    differences, domain_observations, releases = [], [], []
    fields = snapshots = relations = relation_values = shared_errors = 0
    numeric_summary = dict(snapshots=0, elements=0, numeric_equal=0, bitwise_equal=0,
                           nan_pairs=0, signed_zero_bit_differences=0,
                           finite_difference_overflows=0, finite_max_abs_error=0.0)

    def error_check(index, observed, wanted, frame, live):
        nonlocal shared_errors
        need(frame['observed_status'] == frame['expected_status'] == wanted['native_status']
             and frame['complete_owner_unchanged'] is True,
             'exact original public-refusal frame and full native Owner rollback')
        if (not observed['live_tensors_unchanged'] or
            observed['live_before']['snapshots'] != live['snapshots'] or
            observed['live_before']['relations'] != live['relations'] or
            observed['live_after']['snapshots'] != live['snapshots'] or
            observed['live_after']['relations'] != live['relations']):
            differences.append(dict(index=index, field='public_call_live_tensor_mutation', reference=observed))
        if observed['status'] == 'returned' and not observed['returned_public_object_released']:
            differences.append(dict(index=index, field='observed_returned_output_not_released', reference=observed))
        if wanted['relation'] == public.DOMAIN:
            domain_observations.append(dict(index=index, native_status=frame['observed_status'],
                                            public_observation=observed, equivalence_claimed=False))
            return
        shared_errors += 1
        if observed['status'] != 'error' or observed.get('exception_type') != wanted['expected_exception']:
            differences.append(dict(index=index, field='public_error_semantics', name=wanted['name'],
                                    native_status=frame['observed_status'],
                                    expected_exception=wanted['expected_exception'], actual=observed))

    for index, (n, t, (control, sample, order)) in enumerate(zip(native, official, population)):
        need(n['input'] == t['input'] == sample and n['input_sha256'] == t['input_sha256'] == fixtures.digest(sample)
             and n['release_order'] == t['release_order'] == order and n['control'] is t['control'] is control,
             'entire original recipe and each independent release order')
        if t['status'] != 'captured':
            differences.append(dict(index=index, field='actual_reference_lifecycle_exception', reference=t))
            continue
        need([s['stage'] for s in n['observations']] == [s['stage'] for s in t['observations']]
             == public.stages(sample, order, control), 'whole original checkpoint order')
        for ns, ts in zip(n['observations'], t['observations']):
            need(set(ns['snapshots']) == set(ts['snapshots']), 'all live roles at every actual checkpoint')
            for name, nv in ns['snapshots'].items():
                tv = ts['snapshots'][name]
                need(set(nv) == set(tv) == set(fixtures.FIELDS), 'all17 actual fields compared literally')
                snapshots += 1
                for field in fixtures.FIELDS:
                    fields += 1
                    if nv[field] != tv[field]:
                        differences.append(dict(index=index, case=sample['id'], control=control, stage=ns['stage'],
                                                tensor=name, field=field, native=nv[field], reference=tv[field]))
                value = numeric.compare(nv, tv)
                numeric_summary['snapshots'] += 1
                for key in ('elements', 'numeric_equal', 'bitwise_equal', 'nan_pairs',
                            'signed_zero_bit_differences', 'finite_difference_overflows'):
                    numeric_summary[key] += value[key]
                numeric_summary['finite_max_abs_error'] = max(numeric_summary['finite_max_abs_error'], value['finite_max_abs_error'])
                for delta in value['differences']:
                    differences.append(dict(index=index, case=sample['id'], stage=ns['stage'], tensor=name,
                                            field='numeric_value', detail=delta))
            pairs = {(r['left'], r['right']): r for r in ts['relations']}
            need(len(pairs) == len(ts['relations']) == len(ns['relations']), 'each ordered relation occurs exactly once')
            for nr in ns['relations']:
                key = nr['left'], nr['right']
                need(key in pairs, 'same ordered public tensor pair')
                tr = pairs[key]
                relations += 1
                for field in ('same_tensor', 'same_storage', 'left_version', 'right_version'):
                    relation_values += 1
                    if nr[field] != tr[field]:
                        differences.append(dict(index=index, case=sample['id'], stage=ns['stage'], pair=list(key),
                                                field=field, native=nr[field], reference=tr[field]))
        if control:
            error_check(index, t['control_observation'], public.control(sample),
                        native_frames[index]['public-domain-or-argument-refusal'], t['observations'][1])
        else:
            for observed, wanted in zip(t['errors'], public.recipes(fixtures, sample)):
                error_check(index, observed, wanted, native_frames[index]['refuse-' + wanted['name']], t['observations'][4])
        releases.append(dict(index=index, case=sample['id'], release_order=order, observations=t['releases'],
                             all_public_objects_released=t['all_public_objects_released'],
                             intermediate_wrapper_identity_equivalence_claimed=False))
        if not t['all_public_objects_released']:
            differences.append(dict(index=index, field='final_public_object_release', reference=t['releases']))
    coverage = public.coverage(fixtures)
    complete = (snapshots == 4284 and fields == 72828 and relations == 5912 and relation_values == 23648
                and numeric_summary['snapshots'] == 4284 and counts['captured'] == 356
                and shared_errors == coverage['shared_public_error_observations'] == 2388
                and len(domain_observations) == coverage['outside_candidate_domain_observations'] == 48)
    if not complete:
        differences.append(dict(field='incomplete_comparison_population', snapshots=snapshots, fields=fields,
                                relations=relations, relation_values=relation_values, shared_errors=shared_errors,
                                domain_observations=len(domain_observations), captured=counts['captured']))
    return dict(status='PASS_FINITE_STRICT17_NUMERIC_PUBLIC_REFERENCE_COMPARISON' if complete and not differences
                else 'FAIL_STRICT_REFERENCE_COMPARISON', complete=complete,
                accepted_recipes=130, accepted_lifecycles=260, separate_control_recipes=48,
                separate_control_lifecycles=96, lifecycles=356, snapshots=snapshots, fields=fields,
                relations=relations, relation_values=relation_values, expected_fields=72828,
                shared_public_error_comparisons=shared_errors, outside_candidate_domain=domain_observations,
                public_argument_coverage=coverage, actual_public_releases=releases, numeric_comparison=numeric_summary,
                differences=differences, captured_population=counts, Version_exceptions=0,
                byte_normalization=False, numeric_tolerance=0, private_fault_or_descriptor_injection=False,
                native_executed=False, Torch_executed=False, original_process_rerun=False,
                automatic_AD_qualified=False, whole_declaration_qualified=False)
