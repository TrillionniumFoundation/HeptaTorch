"""Complete source inverses for separate historical and assigned-protocol gates."""
import importlib
import sys
import binding as b


def edited(raw, edits, name):
    value = raw
    for before, after, count in edits:
        before, after = before.encode(), after.encode()
        b.need(value.count(before) == count and after not in value, "one complete edit: " + name)
        value = value.replace(before, after)
    inverse = value
    for before, after, count in reversed(edits):
        before, after = before.encode(), after.encode()
        b.need(inverse.count(after) == count, "whole inverse cardinality: " + name)
        inverse = inverse.replace(after, before)
    b.need(inverse == raw, "all original source bytes recovered: " + name)
    compile(value, name, "exec", dont_inherit=True, optimize=0)
    return value, dict(name=name, original=b.identity(raw), derived=b.identity(value),
        whole_original_file_inverse=True,
        edits=[dict(before=a, after=z, occurrences=n) for a, z, n in edits])


def native(profile):
    raw = b.original("tests/signbit/native.py")
    if profile == "original":
        return raw, dict(original=b.identity(raw), derived=b.identity(raw), whole_original_file_inverse=True, edits=[])
    if profile == "original127":
        return edited(raw, [("for opcode in (125, 127):", "for opcode in (127, 125):", 1)],
                      "complete_original_packet_controls_127_first")
    b.need(profile == "successor", "explicit signbit protocol profile")
    return edited(raw, [
        ("n.check('unassigned opcode remains rejected', status, 4)",
         "n.check('assigned convolution route preserves its exact malformed-request status', status, {125: 1, 127: 10}[opcode])", 1),
        ("original_unknown125_rejected=True, unknown127_rejected=True)",
         "original_unknown125_rejected=False, unknown127_rejected=False,\n"
         "                assigned125_status=1, assigned127_status=10, original_expected4_contract_preserved_separately=True)", 1),
    ], "signbit97_explicit_assigned_protocol_native")


def runner(profile, retained=False, reference_only=False):
    raw = b.original("tests/signbit/run.py")
    edits = [
        ("built=qualification.admit_build(build,inputs.bind,build_sha)",
         "built=SIGNBIT_CONTEXT.admit_build(build,inputs.bind,build_sha)", 1),
        ("combined_proof['source_sha256']==built['source_sha256']",
         "combined_proof['source_sha256']==SIGNBIT_CONTEXT.original800_sha256(inputs.bind)", 1),
    ]
    if profile == "successor":
        edits.append(("host_expected_values_computed=False,old_dispatcher_preserved=True,",
            "host_expected_values_computed=False,old_dispatcher_preserved=False,\n"
            "        explicit_assigned125_127_protocol=True,original_expected4_contract_preserved_separately=True,", 1))
    if retained:
        b.need(profile == "original", "only original expected4 failure may be retained")
        edits.extend([
            ("and report['status']=='PASS' and report['group']=='signbit'",
             "and report['status']=='FAIL' and report['group']=='signbit'", 1),
            ("and report['all_inputs_unchanged'] is True and not report['failures']",
             "and report['all_inputs_unchanged'] is True and report['failures']==['packet-controls']", 1),
            ("and saved['name']==name and saved['status']=='PASS'",
             "and saved['name']==name and saved['status']==('FAIL' if name=='packet-controls' else 'PASS')", 1),
            ("observer=native.Observer(session,wire,fixed);result=recipe(observer,*parameters);finish=session.finish()\n"
             "        require(result==saved['result'] and observer.checks==saved['checks'] and finish==saved['finish'],",
             "observer=native.Observer(session,wire,fixed)\n"
             "        result,finish=RETAINED.replay_recipe(name,recipe,observer,parameters,session,saved)\n"
             "        require(result==saved.get('result') and observer.checks==saved['checks'] and finish==saved['finish'],", 1),
            ("complete_ci_admission=not local_observed,native_executed_by_qualifier=False,",
             "complete_ci_admission=False,historical_expected4_failure_retained=True,native_executed_by_qualifier=False,", 1),
            ("additional_packet_controls=13,additional_successful_FE_transactions=6,",
             "additional_packet_controls=10,original_packet_control_target=13,additional_successful_FE_transactions=6,", 1),
            ("host_expected_values_computed=False,old_dispatcher_preserved=True,",
             "host_expected_values_computed=False,old_dispatcher_preserved=False,", 1),
        ])
    if reference_only:
        b.need(not retained and profile == "original", "reference closure uses the whole unchanged original population")
        edits.append((
            "        wire=native.load_wire(ROOT,inputs.bind);recipes=native.recipes(fixed)",
            "        SIGNBIT_REFERENCE_ONLY(report, fixed, inputs, output)\n        return 0\n"
            "        wire=native.load_wire(ROOT,inputs.bind);recipes=native.recipes(fixed)", 1))
    return edited(raw, edits, "signbit97_runner_" + profile + ("_retained_pure" if retained else "") +
                  ("_reference_only" if reference_only else ""))


def load(context, profile, retained=False, reference_only=None):
    sys.path.insert(0, str(b.ROOT / "tests"))
    package = importlib.import_module("signbit")
    native_body, native_proof = native(profile)
    selected = b.module(native_body, b.OLD / "native.py", "signbit.native")
    package.native = selected
    body, proof = runner("original" if profile == "original127" else profile, retained, reference_only is not None)
    extra = dict(SIGNBIT_CONTEXT=context)
    if reference_only is not None:
        extra["SIGNBIT_REFERENCE_ONLY"] = reference_only
    if retained:
        import retained as retained_module
        extra["RETAINED"] = retained_module
    value = b.module(body, b.OLD / "run.py", "signbit97_actual_" + profile, extra)
    b.need(value.native is selected and selected.__file__ == str(b.OLD / "native.py"),
           "the whole selected original native module is the actual original runner dependency")
    import custody as actual_custody
    complete_custody, custody_proof = actual_custody.load()
    value.evidence.custody = complete_custody
    b.need(value.evidence.custody is complete_custody, "pure reference reader uses the explicit real-entry custody")
    return value, dict(native=native_proof, runner=proof, context=b.CONTEXT_DERIVATION,
                      actual_entry_custody=custody_proof)
