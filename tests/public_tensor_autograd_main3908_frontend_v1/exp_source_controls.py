"""Exercise actual Exp source parsers and pending admission without a native process."""
import copy
from types import SimpleNamespace
import traceback


def run_controls(c, root, native, package, contract, spec, inputs, guard):
    c.need(contract["native_execution_enabled"] is False and contract["native"] is None,
           "source controls cannot enable the pending Exp image")
    namespace = root / "tools/public_tensor_autograd_main3908_frontend_v1"
    extension_raw, extension_fact = c.whole(namespace / "exp-extension.json",
        contract["exp_extension"]["source_extension"])
    inputs[extension_fact["path"]] = extension_fact
    extension = c.decode(extension_raw)
    item = spec["helper_sources"]["current"]
    cli = c.module(package / "heptatorch" / item["path"],
        "public_autograd3908_exp_pending_admission", item["identity"])
    profile = cli.catalog()["profiles"]["main3908-exp"]
    c.need(profile["source"] == contract["source"] and profile["native"] is None
           and profile["native_execution_enabled"] is False,
           "the entire actual bundled private profile is pending")
    controls = []

    def accept(name, operation):
        result = operation()
        controls.append(dict(name=name, status="PASS_COMPLETE_SOURCE_ACCEPTANCE",
            complete_result=result, native_executed=False))
        return result

    def reject(name, operation, reason):
        try:
            operation()
        except ValueError as error:
            c.need(reason in str(error), "the exact actual source refusal branch: " + name)
            controls.append(dict(name=name, status="PASS_EXPECTED_SOURCE_REFUSAL",
                exception=type(error).__name__, message=str(error),
                complete_traceback=traceback.format_exc(), native_executed=False))
        else:
            raise AssertionError("source control unexpectedly accepted: " + name)

    file_reads = []
    original_read_file = cli.read_file

    def no_build_file_read(*args, **kwargs):
        file_reads.append(dict(arguments=[str(v) for v in args],
                               keywords={k: str(v) for k, v in kwargs.items()}))
        raise AssertionError("pending Exp admission reached an actual build file")
    cli.read_file = no_build_file_read
    try:
        reason = "new Exp runtime requires its complete actual source and independent native image qualification"
        reject("pending_exp_direct_admission", lambda: cli.require_exp_activation(profile), reason)
        reject("pending_exp_build_refused_before_any_path_read",
               lambda: cli.check_inputs(SimpleNamespace(profile=profile)), reason)
        reject("pending_exp_saved_build_refused_before_any_path_read",
               lambda: cli.verify_completed(SimpleNamespace(profile=profile, output=None)), reason)
        wrong = copy.deepcopy(profile)
        wrong["native"] = extension["historical_native"]
        wrong["native_evidence_run"] = 50545500536
        wrong["native_execution_enabled"] = True
        wrong["old_image_qualification_transferred"] = True
        reject("historical_3908_image_does_not_activate_exp",
               lambda: cli.require_exp_activation(wrong), reason)
    finally:
        cli.read_file = original_read_file
    c.need(file_reads == [] and cli.read_file is original_read_file,
           "all pending image refusals precede any actual build file or process")

    unit_row = next(row for row in extension["complete_current_unit_bindings"]
                    if row["name"] == "main_callforward_3908_v1_19")
    unit_raw, unit_fact = c.whole(native / unit_row["path"], unit_row["identity"])
    inputs[unit_fact["path"]] = unit_fact
    parsed = guard.complete_unit(c, unit_raw, unit_row)
    expf = parsed["definitions"]["expf"]
    c.need(expf["body"] == extension["complete_new_expf"]
           and expf["calls"] == ["ltf", "ltf", "widen32", "trans64_2448_exp", "narrow64"],
           "actual full new unit and complete expf direct-call order")
    accept("complete_actual_exp_unit_parser", lambda: dict(source=unit_fact,
        definitions=list(parsed["definitions"]), imports=parsed["imports"],
        exports=parsed["exports"], complete_expf=expf))
    header = expf["body"].split("\n", 1)[0] + "\n"
    accept("complete_actual_expf_header", lambda: guard.header_abi(c, header, "expf"))
    reject("external_declaration_is_not_a_function_body",
           lambda: guard.header_abi(c, header.replace("entry(b0)", "external()"), "expf"),
           "complete typed HIA header")
    reject("different_complete_function_name",
           lambda: guard.header_abi(c, header, "different_expf"),
           "complete typed HIA header")
    reject("trailing_unparsed_unit_bytes",
           lambda: guard.complete_unit(c, unit_raw + b"x\n", unit_row),
           "no unparsed HIA bytes")
    reject("CRLF_is_not_the_exact_source_grammar",
           lambda: guard.complete_unit(c, unit_raw.replace(b"\n", b"\r\n"), unit_row),
           "complete original module header")
    duplicate_name = next(iter(parsed["imports"]))
    interface = parsed["imports"][duplicate_name]
    parameters = ",".join("p" + str(i) + ":" + v for i, v in enumerate(interface[0]))
    declaration = ("fn " + duplicate_name + "(" + parameters + ") -> ("
                   + ",".join(interface[1]) + ") effects(" + ",".join(interface[2]) + ") external()\n")
    reject("duplicate_complete_declaration",
           lambda: guard.complete_unit(c, unit_raw + declaration.encode("ascii"), unit_row),
           "unique declaration or definition in whole unit")
    c.need(len(controls) == 11
           and sum(row["status"] == "PASS_COMPLETE_SOURCE_ACCEPTANCE" for row in controls) == 2
           and sum(row["status"] == "PASS_EXPECTED_SOURCE_REFUSAL" for row in controls) == 9,
           "two exact parser acceptances and nine specific pending/source refusals")
    return dict(schema="heptatorch.public.exp-source-controls.v1",
        status="PASS_ACTUAL_CPYTHON_SOURCE_PARSERS_AND_PENDING_ADMISSION_ONLY",
        complete_controls=controls, complete_control_count=len(controls),
        complete_current_profile=profile, complete_extension_identity=c.identity(extension_raw),
        complete_source_unit=unit_fact, complete_unexpected_build_reads=file_reads,
        original_getw11_controls_retained=True, original_Abs_callee4_controls_retained=True,
        original_Abs_selected221_49_acceptances_and8_refusals_retained=True,
        actual_CPython_source_predicates_executed=True, actual_native_executed=False,
        actual_Torch_executed=False, actual_numeric_qualification=False,
        synthetic_native_success_report_created=False, native_execution_enabled=False,
        current_runtime_image=None, old_image_qualification_transferred=False)
