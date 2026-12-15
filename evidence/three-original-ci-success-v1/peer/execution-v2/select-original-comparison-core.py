    differences, domain_observations = [], []
    fields = snapshots = relations = empty_relations = shared_errors = 0
    numeric_summary = dict(snapshots=0, elements=0, numeric_equal=0, bitwise_equal=0,
                           nan_pairs=0, signed_zero_bit_differences=0, finite_difference_overflows=0, finite_max_abs_error=0.0)
    samples = cases.cases()
    for index, (n, t) in enumerate(zip(native_rows, official)):
        sample = samples[index // 2]
        s.need(n['input'] == t['input'] == sample
               and n['input_sha256'] == t['input_sha256'] == cases.digest(sample)
               and n['release_order'] == t['release_order'] == cases.RELEASE_ORDERS[index % 2],
               'same complete original recipe and release order')
        s.need(t['operator_schema'] == public.OPERATOR_SCHEMA, 'same public operator in every lifecycle')
        if t['status'] != 'captured':
            differences.append(dict(index=index, field='actual_reference_exception', native=n['status'], reference=t))
            continue
        s.need(len(n['observations']) == len(t['observations']) == 5
               and t['snapshots'] == n['snapshots'] == 8 and t['fields'] == n['fields'] == 136,
               'all five lifecycle stages and eight complete snapshots')
        for ns, ts in zip(n['observations'], t['observations']):
            s.need(ns['stage'] == ts['stage'] and set(ns['snapshots']) == set(ts['snapshots'])
                   and set(ts['snapshots']) == set(ts['identities']), 'exact stage and live tensor population')
            for name, nv in ns['snapshots'].items():
                tv = ts['snapshots'][name]
                s.need(set(nv) == set(tv) == set(cases.FIELDS), 'all17 actual fields without normalization')
                snapshots += 1
                for field in cases.FIELDS:
                    fields += 1
                    if nv[field] != tv[field]:
                        differences.append(dict(index=index, stage=ns['stage'], tensor=name,
                                                field=field, native=nv[field], reference=tv[field]))
                numerical = numeric.compare(nv, tv)
                numeric_summary['snapshots'] += 1
                for key in ('elements', 'numeric_equal', 'bitwise_equal', 'nan_pairs', 'signed_zero_bit_differences', 'finite_difference_overflows'):
                    numeric_summary[key] += numerical[key]
                numeric_summary['finite_max_abs_error'] = max(numeric_summary['finite_max_abs_error'],
                                                               numerical['finite_max_abs_error'])
                for delta in numerical['differences']:
                    differences.append(dict(index=index, stage=ns['stage'], tensor=name,
                                            field='numeric_value', detail=delta))
            if len(ts['identities']) == 2:
                x, y = ts['identities'].values()
                s.need(set(x) == set(y) == {'python_object', 'storage_data_ptr', 'storage_bytes'},
                       'read-only public object and storage-address observations')
                relations += 1
                if x['python_object'] == y['python_object']:
                    differences.append(dict(index=index, stage=ts['stage'], field='distinct_public_objects', reference=ts['identities']))
                if x['storage_bytes'] and y['storage_bytes']:
                    if x['storage_data_ptr'] == y['storage_data_ptr']:
                        differences.append(dict(index=index, stage=ts['stage'], field='independent_nonempty_storage', reference=ts['identities']))
                else:
                    empty_relations += 1
        expected_errors = public.recipes(sample)
        s.need(len(t['errors']) == len(expected_errors), 'all ordinary public argument observations')
        unchanged_digest = cases.digest(t['observations'][3]['snapshots'])
        for observed, wanted in zip(t['errors'], expected_errors):
            s.need(observed['input'] == wanted, 'entire original public argument recipe')
            original = native_frames[index]['refuse-' + wanted['name']]
            s.need(original['observed_status'] == original['expected_status'] == wanted['native_status']
                   and original['complete_owner_unchanged'] is True,
                   'same original public refusal frame and unchanged whole native Owner')
            if not observed['live_tensors_unchanged'] or observed['live_before_sha256'] != unchanged_digest or observed['live_after_sha256'] != unchanged_digest:
                differences.append(dict(index=index, field='public_error_live_tensor_mutation', reference=observed))
            if wanted['relation'] == public.DOMAIN:
                domain_observations.append(dict(index=index, native_status=original['observed_status'],
                                                public_observation=observed, equivalence_claimed=False))
                continue
            shared_errors += 1
            if observed['status'] != 'error' or observed.get('exception_type') != wanted['expected_exception']:
                differences.append(dict(index=index, field='public_error_semantics', name=wanted['name'],
                                        native_status=original['observed_status'],
                                        expected_exception=wanted['expected_exception'], actual=observed))
            s.need(observed['status'] == 'returned' or isinstance(observed.get('message'), str),
                   'original public exception text retained verbatim')
        if not t['first_public_object_released'] or not t['all_public_objects_released']:
            differences.append(dict(index=index, field='original_public_object_release', reference=t))
    coverage = public.coverage(samples)
    complete = (fields == 19584 and snapshots == 1152 and numeric_summary['snapshots'] == 1152
                and shared_errors == coverage['shared_error_observations']
                and len(domain_observations) == coverage['rank65_domain_observations'])
    if not complete:
        differences.append(dict(field='incomplete_comparison_population', fields=fields, snapshots=snapshots,
                                shared_errors=shared_errors, rank65=len(domain_observations)))
