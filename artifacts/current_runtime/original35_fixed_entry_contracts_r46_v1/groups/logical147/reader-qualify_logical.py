def qualify_logical(report, build_sha, directory, inputs):
    require(report['schema'] == 'heptatorch.logical-reductions.qualification.v1'
            and report['status'] == 'PASS' and report['actual_build_sha256'] == build_sha
            and report['source_sha256'] == SOURCE and report['native_sha256'] == IMAGE,
            'logical reductions must qualify the same complete current build')
    require(report['cases'] == 147 and report['packet_controls'] == 18
            and report['allocation_controls'] == 2 and report['native_children'] == 150
            and report['native_executed'] is True and report['torch_executed'] is False
            and report['all_native_EOF'] is True and report['all_inputs_unchanged'] is True,
            'all logical cases, packet controls, real allocation failures and children are required')
    runner = report['runner']
    require(runner['started'] is True and runner['exit_code'] == 0
            and runner['stdout_EOF'] is True and runner['stderr_EOF'] is True
            and runner['stderr_bytes'] == 0 and not runner.get('timed_out')
            and not runner.get('forced_cleanup'), 'complete actual logical runner process')
    raw = inputs.bind(directory / 'native/report.json', report['native_report_sha256'])
    native = json.loads(raw)
    require(native['status'] == 'PASS' and native['cases'] == native['expected_cases'] == 147
            and len(native['rows']) == 147 and all(row['status'] == 'PASS' for row in native['rows'])
            and native['native_sha256'] == IMAGE and native['source_sha256'] == SOURCE,
            'all actual native logical comparisons')
    reference = inputs.bind(directory / 'reference.json', report['reference_sha256'])
    require(json.loads(reference)['status'] == 'OBSERVED' and report['full_pytorch_rewrite_complete'] is False
            and report['schema_closure'] is False, 'independent logical reference and finite scope')
    return dict(cases=147, frames=report['frames'], assertions=report['total_checks'],
                native_sessions=150, packet_controls=18, allocation_controls=2)
