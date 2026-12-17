def require(condition, rule):
    if not condition:
        raise ValueError(rule)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def historical_reader(repository, inputs):
    directory = Path('/data/heptatorch-26f138-unified-sqrt-l9-2662-candidate01/source/tests/unified_sqrt_l9_historical51_v4')
    def load(name, path):
        inputs.bind(path)
        spec = importlib.util.spec_from_file_location(name, path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module
    profile = load('current_runtime_historical_profile', directory / 'profile.py')
    previous = sys.modules.get('profile')
    sys.modules['profile'] = profile
    try:
        return load('current_runtime_historical_report_reader', directory / 'run.py')
    finally:
        if previous is None:
            del sys.modules['profile']
        else:
            sys.modules['profile'] = previous

def complete_exit(receipt, expected_exit=0):
    require(receipt['started'] is True and receipt['exit_code'] == expected_exit
            and receipt['stdout_EOF'] is True and receipt['stderr_EOF'] is True
            and not receipt.get('forced_cleanup')
            and not receipt.get('timed_out') and not receipt.get('cleanup_errors')
            and not receipt.get('execution_error') and not receipt.get('error'),
            'complete actual runner exit and both stream EOFs')

def complete_runner(receipt, expected_exit=0):
    complete_exit(receipt, expected_exit)
    require(receipt['stderr_bytes'] == 0, 'actual runner stderr must be empty')

def qualify_f32(report, repository, build, build_sha, directory, inputs):
    require(report['schema'] == 'heptatorch.current-fusion.f32.v1'
            and report['status'] == 'PASS' and report['error'] is None,
            'new F32 comparison report must actually pass')
    require(report['source_sha256'] == SOURCE and report['native_sha256'] == IMAGE
            and report['reference_sha256'] == F32_REFERENCE
            and report['inputs'][str(build / 'build.json')]['sha256'] == build_sha,
            'new F32 source, image, actual build and frozen reference bindings')
    require(report['native_executed'] is True and report['Torch_executed'] is False
            and report['inputs_unchanged'] is True and report['build_functions'] == FUNCTIONS
            and report['cold_units'] == UNITS, 'new F32 actual execution and input custody')
    require(report['expected_cases'] == report['passed'] == 17 and report['failed'] == 0
            and [len(report[key]) for key in ('cases', 'axis_controls', 'dtype_controls',
                                            'entry_controls', 'allocation_controls')] == [17, 4, 7, 1, 2],
            'all seventeen cases and every control group are mandatory')
    require(report['expected_axis_controls'] == 4 and report['expected_dtype_controls'] == 7
            and report['expected_entry_checks'] == 10 and report['expected_allocation_controls'] == 2,
            'new F32 control denominator unchanged')
    rows = sum((report[key] for key in ('cases', 'axis_controls', 'dtype_controls',
                                      'entry_controls', 'allocation_controls')), [])
    require(len(rows) == 31 and report['children'] == 33 and
            all(row['status'] == 'PASS' and row['error'] is None and row['exit_code'] == 0
                and row['frames'] > 0 and row['checks']
                and all(check['passed'] is True for check in row['checks']) for row in rows),
            'all thirty-one successful current-contract sessions and original assertions must pass')
    original_row, extension_row = report['original_report'], report['extension_report']
    require(original_row['path'] == 'original/report.json' and extension_row['path'] == 'extension/report.json',
            'original F32 refusal results and new accepted controls remain separate')
    original_raw = inputs.bind(directory / original_row['path'], original_row['sha256'])
    extension_raw = inputs.bind(directory / extension_row['path'], extension_row['sha256'])
    require(len(original_raw) == original_row['bytes'] and len(extension_raw) == extension_row['bytes'],
            'complete original and extended F32 reports')
    original, extension = json.loads(original_raw), json.loads(extension_raw)
    require(original['status'] == 'FAIL' and original['error'] is None
            and original['children'] == 31 and original['passed'] == 17 and original['failed'] == 0
            and report['original_report_status'] == 'FAIL_RETAINED'
            and report['original_dtype_failed_indices'] == [5, 6]
            and report['original_dtype_controls'] == original['dtype_controls']
            and all(report[key] == original[key] for key in ('cases', 'axis_controls', 'entry_controls', 'allocation_controls')),
            'all original comparisons and the exact two old refusal failures are retained')
    require(extension['schema'] == 'heptatorch.bool-dtype-extension.native.v1'
            and extension['status'] == 'PASS' and extension['children'] == len(extension['cases']) == 2
            and extension['inputs_unchanged'] is True and extension['native_executed'] is True
            and extension['source_sha256'] == SOURCE and extension['native_sha256'] == IMAGE
            and extension['actual_build_sha256'] == build_sha
            and extension['reference']['actual_torch_cases'] == 2
            and extension['reference']['report_sha256'] == '7b38959d3e052a0105c0a5e17fe9688dc8bcda975501b388a805f35599a1537c'
            and report['new_Bool_dtype_reference'] == extension['reference']
            and report['dtype_controls'] == original['dtype_controls'][:5] + extension['cases'],
            'both new successes use their independently observed exact recipes and same image')
    for row in original['dtype_controls'][5:]:
        failed = [check for check in row['checks'] if check['passed'] is not True]
        require(row['status'] == 'FAIL' and row['exit_code'] == 0
                and row['error']['type'] == 'AssertionError' and 'EOF_failure' not in row['error']
                and failed == [dict(label='documented-current-dtype-boundary', actual=0, expected=7, passed=False)]
                and len(row['operations']) == 1
                and row['operations'][0]['normalized_status'] == row['operations'][0]['frame_status'] == 0,
                'only the original unsupported-dtype expectation changed')
    complete_runner(report['original_runner'], expected_exit=1)
    for stream in ('stdout', 'stderr'):
        raw = inputs.bind(directory / ('runner.' + stream), report['original_runner'][stream + '_sha256'])
        require(len(raw) == report['original_runner'][stream + '_bytes'], 'complete original worker streams')
    require(report['frames'] == original['frames'] + extension['frames']
            and report['frames'] == sum(row['frames'] for row in rows)
                + sum(row['frames'] for row in original['dtype_controls'][5:]),
            'every original success/failure frame and both new native control sessions')
    require([row['name'] for row in report['axis_controls']] ==
            ['duplicate_normalized_axis', 'positive_axis_out_of_range', 'negative_axis_out_of_range',
             'scalar_axis_out_of_range'], 'four original axis error cases')
    require([row['name'] for row in report['dtype_controls']] ==
            ['Bool_explicit_Bool', 'I64_explicit_Bool', 'Bool_explicit_F32', 'I64_explicit_F32',
             'F32_explicit_I64', 'F32_explicit_Bool', 'wrapped_F64_explicit_Bool'], 'all seven current dtype controls')
    require([row['operations'][0]['normalized_status'] for row in report['dtype_controls']]
            == [0, 0, 0, 0, 7, 0, 0], 'six independently observed successes and one preserved refusal')
    operations = report['entry_controls'][0]['operations']
    require([row['label'] for row in operations] ==
            ['invalid_public_capability', 'invalid_keepdim', 'unsupported_dtype_code',
             'reserved_word_six', 'reserved_word_seven', 'truncated_axis_payload',
             'None_nonzero_payload', 'empty_axes_nonzero_payload', 'axis_payload_before_payload_region',
             'stale-public-capability'] and [row['normalized_status'] for row in operations]
            == [1, 7, 7, 7, 7, 2, 7, 7, 2, 1], 'all ten entry/capability assertions')
    for stage, row in zip(('cast-storage', 'result-storage-after-cast'), report['allocation_controls']):
        require(row['name'] == 'integral-F32-' + stage + '-OOM-full-rollback-and-recovery',
                'two distinct actual allocation failure stages')
        operations = row['operations']
        witness = 'cast-only108-allocation-failure' if stage == 'cast-storage' else 'cast-only108-under-same-limit'
        require([op['label'] for op in operations] ==
                [witness, 'sum115-' + stage + '-allocation-failure', 'same-sum115-after-resource-recovery']
                and [op['normalized_status'] for op in operations]
                == ([3, 3, 0] if stage == 'cast-storage' else [0, 3, 0]),
                'actual cast witness, exact sum failure, and same-command recovery')
    cat_transition = report['source_transition']
    cat_path = Path(repository) / 'tools/current_runtime/cat_source_transition.py'
    cat_raw = inputs.bind(cat_path)
    cat_spec = importlib.util.spec_from_file_location('qualified_current_cat_source_transition', cat_path)
    cat = importlib.util.module_from_spec(cat_spec)
    cat_spec.loader.exec_module(cat)
    outer_path = Path(repository) / 'tools/current_runtime/fusion_source_transition.py'
    inputs.bind(outer_path, 'f6367a2fba18703e9d807f250e18d503c717969454369754166ee510640c7a40')
    outer_spec = importlib.util.spec_from_file_location('qualified_current800_source_transition', outer_path)
    outer = importlib.util.module_from_spec(outer_spec)
    outer_spec.loader.exec_module(outer)
    canonical, actual_current_inverse = current_source_binding.restore_canonical(inputs.bind(Path(build) / 'runtime.hepta', SOURCE), inputs.bind)
    historical700, outer_proof = outer.restore_source(canonical, inputs.bind)
    require(FUNCTIONS == 2662 and UNITS == 51 and sha(historical700) == cat.SOURCE == outer.PARENT_SOURCE,
            'actual800 profile and exact historical700 source subject')
    restored, cat_proof = cat.restore_source(historical700, inputs.bind)
    require(cat_transition['schema'] == 'heptatorch.current800-cat.source-proof.v1'
            and cat_transition['source_sha256'] == SOURCE
            and cat_transition['parent_source_sha256'] == cat.PARENT_SOURCE == sha(restored)
            and cat_transition['whole_inverse_exact'] is True
            and cat_transition['cat_transition'] == cat_proof
            and cat_transition['outer_source_inverse'] == outer_proof
            and cat_transition['actual_functions'] == 2662 and cat_transition['historical_functions'] == 700
            and cat_transition['actual_current_source_inverse'] == actual_current_inverse
            and cat_transition['historical_count_binding_separated'] is True
            and cat_transition['original_source_proofs_modified'] is False
            and cat_transition['runtime_qualification_transferred'] is False,
            'exact complete three-function cat inverse before all original source proofs')
    fusion = cat_transition['logical_fusion']
    require(fusion['schema'] == 'heptatorch.current-logical-fusion.source-proof.v1'
            and fusion['whole_inverse_exact'] is True and fusion['source_sha256'] == cat.PARENT_SOURCE
            and fusion['current_functions'] == 700 and fusion['original_functions'] == 701
            and fusion['unchanged_functions'] == 689
            and fusion['modified_functions'] == ['entry', 'sb_sum_bool', 'si_dispatch_sum', 'si_plan', 'to_command']
            and fusion['added_functions'] == ['logical_axis_mask', 'logical_dispatch', 'logical_plan',
                                             'logical_reduce', 'logical_truth', 'reduction_plan']
            and fusion['removed_functions'] == ['growth_capacity', 'init', 'integer_view_end',
                'integer_view_root_valid', 'mark_concat', 'to_as_strided_direct_copy', 'to_view_root_valid']
            and fusion['pr38_source_reconstructed_sha256'] == fusion['parent_source_sha256']
                == '82360ce87dae6f9a004ef50be4f991b6f83905a83f4b17ca8d6634827b7bd313'
            and fusion['original_FAIL_reports_modified'] is False
            and fusion['runtime_qualification_transferred'] is False,
            'exact whole-current-source inverse preserves every PR38 numerical and cat fix')
    transition = fusion['pr38_to_baseline']
    require(transition['whole_inverse_exact'] is True and transition['unchanged_functions'] == 696
            and transition['modified_functions'] == ['incoming_describe_cat', 'sd_loop2d', 'sd_vector_inner', 'si_dispatch_sum']
            and transition['added_functions'] == ['sf_sum_f32']
            and transition['current_to_avx2']['whole_inverse_exact'] is True
            and transition['current_to_avx2']['unchanged_functions'] == 700
            and transition['current_to_avx2']['modified_functions'] == ['incoming_describe_cat']
            and transition['current_to_avx2']['original_success_return_preserved'] is True
            and transition['current_to_avx2']['shared_cache_and_inplace_guards_unchanged'] is True,
            'complete exact cat-source inverse with the original success and resource guards')
    previous = transition['avx2_to_700']
    require(previous['whole_inverse_exact'] is True and previous['unchanged_functions'] == 697
            and previous['current_to_first701']['modified_constants'] == 6
            and previous['current_to_first701']['whole_inverse_exact'] is True
            and previous['first701_to_700']['whole_inverse_exact'] is True
            and previous['first701_to_700']['unchanged_functions'] == 699
            and previous['reader_identity_transition']['current_to_avx2']['reader_whole_inverse_exact'] is True
            and previous['reader_identity_transition']['avx2_to_first701']['reader_whole_inverse_exact'] is True
            and previous['reader_identity_transition']['physical_input_records_modified'] is False,
            'all three source-inverse layers and complete original reader comparisons')
    require(transition['original_first701_failure_modified'] is False
            and transition['original_avx2_original270_failure_modified'] is False
            and transition['runtime_qualification_transferred'] is False,
            'all prior failures remain unchanged and no earlier PASS transfers')
    require(report['historical_Bool7_changed_indices'] == [2, 3, 5, 6]
            and report['original_Bool7_unchanged_all_pass'] is False
            and report['original700_or_original_controls_modified'] is False
            and report['schema_closure'] is False and report['full_project_status'] == 'HOLD',
            'new contract qualification must not relabel historical results or whole project')
    transports = historical_reader(repository, inputs).native_transports(directory, 33)
    require(transports['frames'] == report['frames'], 'all F32 raw frames and double EOFs')
    return dict(cases=17, native_sessions=33, frames=report['frames'], axis_controls=4,
                dtype_controls=7, entry_controls=10, allocation_controls=2,
                original_dtype_failures_retained=True, independently_observed_Bool_extensions=2)
