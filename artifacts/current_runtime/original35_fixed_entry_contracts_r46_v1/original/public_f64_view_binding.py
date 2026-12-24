def public_f64_view_binding(directory, build, build_sha, inputs):
    """Reapply the full same-build view reader before any old gate uses its reference."""
    import types
    from f64_view.legacy_binding import StrictInputs
    directory=Path(directory).resolve(strict=True)
    path=ROOT/'tests/f64_view/run.py'
    raw=inputs.bind(path)
    runner=types.ModuleType('coordinator_current_public_f64_view')
    runner.__file__=str(path)
    exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),runner.__dict__)
    report_raw=inputs.bind(directory/'report.json')
    report=json.loads(report_raw)
    proof=runner.qualify(report,ROOT,build,build_sha,directory,StrictInputs(inputs))
    saved_raw=inputs.bind(directory/'physical-qualification.json')
    require(proof==json.loads(saved_raw) and proof['status']=='PASS_PHYSICAL_F64_VIEW'
        and proof['source_sha256']==SOURCE and proof['native_sha256']==IMAGE
        and proof['actual_build_sha256']==build_sha and proof['cases']==1124
        and proof['native_sessions']==1175 and proof['original_cases']==188
        and proof['strict_reference_qualified'] is True
        and proof['original_eleven_provenance_checks_recomputed'] is True,
        'all old view successors require this same complete native build and strict original reference')
    binding=dict(root=directory/'reference',execution=directory/'reference-execution',
        build=build,build_sha=build_sha)
    evidence=dict(status=proof['status'],original_case_denominator=188,new_gate_case_denominator=1124,
        original35_case_denominator=16365,same_build_and_strict_reference_required=True,
        source_sha256=SOURCE,native_sha256=IMAGE,actual_build_sha256=build_sha,
        native_report=dict(path=str(directory/'report.json'),bytes=len(report_raw),sha256=sha(report_raw)),
        physical_qualification=dict(path=str(directory/'physical-qualification.json'),bytes=len(saved_raw),sha256=sha(saved_raw)),
        full_physical_proof=proof)
    return binding,evidence
