def qualify_resource7(report, build_sha, directory, inputs):
    expected = {
        'r4': ['entry_guards_and_relative_tokens', 'saved_scalar_and_temporary_lifetime',
               'result_allocation_oom_recovery'],
        'backward': ['backward_private_preserve_allocation_oom_recovery'],
        'r3': ['tail_release_reuse', 'preserve_capacity_oom_recovery', 'tail_then_saved_error_prefix'],
    }
    require(report['schema'] == 'heptatorch.current800.resource7.v1'
            and report['status'] == 'PASS_CURRENT_RESOURCE7'
            and report['actual_build_sha256'] == build_sha
            and report['source_sha256'] == SOURCE and report['native_sha256'] == IMAGE
            and report['functions'] == FUNCTIONS and report['units'] == UNITS,
            'resource7 must qualify the same complete actual cold build')
    require(report['selected_suites'] == list(expected) and report['required_cases'] == expected
            and report['required_case_count'] == report['cases'] == 7
            and report['prepare_only'] is False and report['failures'] == []
            and report['native_executed'] is True and report['all_inputs_unchanged'] is True
            and report['Torch_executed'] is False and report['compiler_executed'] is False,
            'all seven original resource recipes must actually execute')
    require(report['old_pass_transferred'] is False and report['schema_closure'] is False
            and report['full_pytorch_rewrite_complete'] is False,
            'finite resource controls do not close a whole schema or project')
    require([row['suite'] for row in report['suites']] == list(expected), 'all three resource readers')
    helper_path = ROOT / 'tools/current_runtime/fusion_resource_transition.py'
    inputs.bind(helper_path, FUSION_RESOURCE_SHA)
    helper_spec = importlib.util.spec_from_file_location('qualified800_resource_source_paths', helper_path)
    helper = importlib.util.module_from_spec(helper_spec)
    helper_spec.loader.exec_module(helper)
    canonical, actual_current_inverse = current_admission.canonical_source(inputs.bind)
    historical_source_paths = helper.prove(canonical, inputs.bind)
    expected_source_paths = current_admission.resource_original_domain(inputs.bind)
    require(expected_source_paths['canonical800_source_paths'] == historical_source_paths
            and actual_current_inverse == report['actual_current_source_inverse'],
            'actual successor resource paths and complete canonical800 inverse agree with the executed report')
    frames = checks = children = restored_limits = 0
    for row in report['suites']:
        name = row['suite']
        folder = directory / name
        runner = row['process']
        require(row['status'] == 'PASS' and row['case_names'] == expected[name]
                and runner['started'] is True and runner['exit_code'] == 0
                and runner['stdout_EOF'] is True and runner['stderr_EOF'] is True
                and runner['stderr_bytes'] == 0 and not runner.get('timed_out')
                and not runner.get('forced_cleanup') and not runner.get('execution_error')
                and not runner.get('error') and not runner.get('cleanup_errors')
                and not runner.get('running_descendants_after_cleanup'), 'complete actual resource worker')
        for stream in ('stdout', 'stderr'):
            raw = inputs.bind(folder / ('runner.' + stream), runner[stream + '_sha256'])
            require(len(raw) == runner[stream + '_bytes'], 'complete original resource worker stream')
        actual = json.loads(inputs.bind(folder / 'actual/report.json', row['report_sha256']))
        proof = json.loads(inputs.bind(folder / 'adaptation/source-bindings.json'))
        require(proof['fusion_source_path_proof'] == expected_source_paths,
                'outer independent actual800 resource path proof differs')
        require(actual['status'] == 'PASS' and actual['native_executed'] is True
                and actual['source_sha256'] == SOURCE and actual['native_sha256'] == IMAGE
                and actual['all_inputs_unchanged'] is True
                and actual['case_count'] == actual['passed'] == row['cases'] == len(expected[name])
                and [case['name'] for case in actual['cases']] == expected[name], 'all original resource cases')
        require(proof['actual_build_sha256'] == build_sha and proof['source_sha256'] == SOURCE
                and proof['native_sha256'] == IMAGE and proof['functions'] == FUNCTIONS
                and proof['units'] == UNITS and proof['all_original_inputs_unchanged'] is True
                and proof['whole_file_inverse_exact'] is True and proof['original_pass_transferred'] is False
                and proof['numeric_expectations_modified'] is False
                and proof['resource_thresholds_modified'] is False
                and proof['owner_equations_modified'] is False, 'exact resource source and allocation obligations')
        transports = row['native_transports']
        require([item['case'] for item in transports] == expected[name], 'one native child per original recipe')
        for case, transport in zip(actual['cases'], transports):
            # The fixed original OwnerSession.finish requires waitpid exit 0,
            # then reads both output and error streams and asserts literal EOF.
            # Only after these checks does the original case set EOF_exit_code.
            require(case['status'] == 'PASS' and case['EOF_exit_code'] == transport['exit_code'] == 0,
                    'original native finish and both EOF checks must succeed')
            child = folder / 'actual' / case['name'] / 'transport'
            ledger = json.loads(inputs.bind(child / 'transport.json'))
            require(ledger['executable_sha256'] == IMAGE and ledger['exit_code'] == 0
                    and ledger['responses_before_stdin_eof'] is True
                    and ledger['frames'] == len(ledger['rows']) == case['frames_before_EOF'] == transport['frames'],
                    'actual native resource frame ledger')
            inputs.bind(child / 'requests.frames.bin', transport['requests_sha256'])
            inputs.bind(child / 'responses.frames.bin', transport['responses_sha256'])
            if 'oom' in case['name']:
                require(case['original_limit_restored'] is True, 'actual process allocation limit restored')
                restored_limits += 1
            children += 1
        require(row['frames'] == actual['frames_before_EOF'] and row['checks'] == actual['checks'],
                'original resource reader totals')
        frames += row['frames']
        checks += row['checks']
    require(children == 7 and restored_limits == 3 and report['frames'] == frames and report['checks'] == checks,
            'complete resource comparisons and all three actual limit recoveries')
    return dict(cases=7, frames=frames, assertions=checks, native_sessions=7,
                worker_sessions=3, allocation_controls=3)
