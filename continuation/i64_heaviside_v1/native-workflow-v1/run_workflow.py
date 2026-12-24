#!/usr/bin/env python3
"""Actual same-job joint source, cold builds, fixed references and original183 plus Heaviside52."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import traceback
import types

SUPPORT = {"path":"continuation/i64_heaviside_v1/native-workflow-v1/workflow_support.py","blob_sha":"5819c6a9d41956b2bed6d250324cccbbd4dbc53e","bytes":66056,"sha256":"4aa2947a80057e855b7f53fba3ba406ffffefa4d648e236b37852b9be26aea69"}


def load_support(root):
    path = root / SUPPORT["path"]
    raw = path.read_bytes()
    actual = dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
                  bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())
    if actual != {key: SUPPORT[key] for key in actual}:
        raise ValueError("whole fixed workflow support")
    value = types.ModuleType("heaviside_complete_workflow_support")
    value.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("mode", choices=("source", "native"))
    for name in ("repository", "input", "input-sha256", "retained-root", "scope"):
        parser.add_argument("--" + name, required=True)
    args = parser.parse_args()
    root, retained, scope = (Path(getattr(args, name)).absolute()
                              for name in ("repository", "retained_root", "scope"))
    B = load_support(root)
    A, custody, S, R, root, W, I, E, compiled = B.load_inputs(root, args.input, args.input_sha256)
    B.require(Path(__file__).absolute() == root / W["programs"]["runner"]["path"],
              "fixed actual workflow controller")
    context, exe = B.context(A, custody, S, root, retained, scope, W, args.mode, fresh=True)
    context_pin = A.put(scope / "current-job.json", A.encode(context), mode=0o444)
    report = dict(schema="heptatorch.i64-heaviside.actual-workflow.v1",
        status="RUNNING", mode=args.mode, actual_context=context, context_record=context_pin,
        complete_compiled_python=compiled, phase_intents={}, phases={}, primary=None, retention_error=None,
        complete_same_job_SOURCE=False, complete_same_job_two_cold=False,
        complete_fixed_references=False, complete_original183_and_heaviside52=False,
        actual_CPython_SOURCE=True, actual_HIA_compilation=False, actual_HIA=False, actual_Torch=False,
        physical_relocation_verification=False, native_numeric_qualification=False,
        original_divrem_population=dict(cases=50, actions=183),
        new_heaviside_population=dict(cases=52, actions=52),
        source_semantics_commit=E["source_semantics_commit"],
        actual_oracle_build_commit=E["actual_oracle_build_commit"],
        source_target_equals_oracle_build=False, public_heaviside_API_qualification=False,
        bool_clone_numeric_qualification=False, full_PyTorch_qualification=False)
    active, exit_code = None, 1

    def go(name, argv, seconds, *, base_environment=False, shell=False):
        nonlocal active
        active = name
        B.require(W["deadlines_seconds"][name] == seconds, "fixed original phase deadline")
        directory = scope / ({"execution_source": "execution-source-process",
                             "original_reference": "original-reference-process",
                             "heaviside_reference": "heaviside-reference-process",
                             "native_pair": "native-pair-process"}.get(name, name + "-process"))
        intent = dict(argv=argv, seconds=seconds, directory=str(directory),
                      base_environment=base_environment, shell=shell, empty_stderr=not shell)
        intent_pin = B.put_report(A, scope / "phase-intents" / (name + ".json"), A.encode(intent))
        report["phase_intents"][name] = dict(value=intent, pin=intent_pin)
        result = B.run_phase(A, custody, S, R, W, root, argv, directory, seconds,
                             base_environment=base_environment, shell=shell, empty_stderr=not shell)
        report["phases"][name] = A.decode(A.encode(result))
        active = None
        return result

    try:
        argv = [str(exe), "-I", "-S", "-B", str(root / W["recovery_programs"]["recover"]["path"]),
            "--repository", str(root), "--input", str(root / W["recovery_input"]["path"]),
            "--input-sha256", W["recovery_input"]["sha256"], "--retained-root", str(retained),
            "--output", str(scope / "recovered")]
        go("recovery", argv, 2040)
        recovery = A.decode(A.encode(B.recovered_source(A, custody, R, scope)))
        report["complete_original_recovery"] = recovery
        argv = [str(exe), "-I", "-S", "-B", str(root / W["core_program"]["path"]),
            "--repository", str(root), "--input", str(root / W["core_input"]["path"]),
            "--input-sha256", W["core_input"]["sha256"],
            "--source", str(scope / "recovered/source70"),
            "--client", str(scope / "recovered/hardsigmoid-client14"), "--output", str(scope / "repair")]
        go("apply", argv, 600)
        source = A.decode(A.encode(B.read_source(A, custody, R, root, scope, W, I)))
        source_pin = B.put_report(A, scope / "complete-source-readback.json", A.encode(source))
        report["complete_source_readback"] = source_pin
        report["source_report_boundary_controls"] = source["complete_report_boundary_controls"]
        argv = [str(exe), "-I", "-S", "-B", str(root / W["programs"]["phase"]["path"]), "source",
            "--repository", str(root), "--input", str(root / B.PREFIX / "workflow-input.json"),
            "--input-sha256", args.input_sha256, "--output", str(scope / "source-gates")]
        go("execution_source", argv, 600, base_environment=True)
        gates = A.decode(A.encode(B.read_execution_source(A, custody, R, root, E, scope / "source-gates")))
        B.require(A.same(A.decode(custody.read(scope / "execution-source-process/runner.stdout", limit=64 << 20)),
            dict(status=gates["complete_report"]["value"]["status"], report=gates["complete_report"]["fact"])),
            "whole actual execution SOURCE stdout and complete report")
        report["complete_execution_SOURCE_readback"] = B.put_report(
            A, scope / "complete-execution-source-readback.json", A.encode(gates))
        report["complete_same_job_SOURCE"] = True
        cold = None
        references = {}
        reference_readbacks = {}
        pair = None
        if args.mode == "native":
            report["actual_HIA_compilation"] = None
            argv = [str(exe), "-I", "-S", "-B", str(root / W["programs"]["cold"]["path"]), "run",
                "--repository", str(root), "--input", str(root / W["cold_input"]["path"]),
                "--input-sha256", W["cold_input"]["sha256"], "--repair", str(scope / "repair"),
                "--compiler", str(scope / "recovered/toolchain/stack-module-compiler"),
                "--linker", str(scope / "recovered/toolchain/stack-linker-session"),
                "--output", str(scope / "two-cold")]
            go("cold", argv, 2040)
            cold = A.decode(A.encode(B.read_cold(A, custody, R, root, scope, W, I, exe)))
            cold_pin = B.put_report(A, scope / "complete-cold-readback.json", A.encode(cold))
            report["complete_cold_readback"] = cold_pin
            report["complete_same_job_two_cold"] = True
            report["actual_HIA_compilation"] = True
            report["physical_relocation_verification"] = True
            report["actual_Torch"] = None
            argv = ["/bin/bash", str(root / E["programs"]["prepare_reference"]["path"]),
                    str(root), str(scope / "private-reference")]
            go("prepare", argv, 2040, shell=True)
            for family, role, inp in (
                ("original", "original_reference_parent", W["execution_input"]),
                ("heaviside", "heaviside_reference", E["inputs"]["reference"])):
                report["actual_Torch"] = None if report["actual_Torch"] is False else report["actual_Torch"]
                argv = [str(exe), "-I", "-S", "-B", str(root / E["programs"][role]["path"]), "run",
                    "--repository", str(root), "--input", str(root / inp["path"]),
                    "--input-sha256", inp["sha256"], "--reference-root", str(scope / "private-reference"),
                    "--output", str(scope / (family + "-reference"))]
                go(family + "_reference", argv, 2040)
                value = A.decode(A.encode(B.read_reference(A, custody, R, root, E, scope, family)))
                reference_readbacks[family] = value
                references[family] = value["complete_reference"]
                report["complete_" + family + "_reference_readback"] = B.put_report(
                    A, scope / ("complete-" + family + "-reference-readback.json"), A.encode(value))
                report["actual_Torch"] = True
            report["complete_fixed_references"] = True
            B.require(A.same(B.read_source(A, custody, R, root, scope, W, I), source)
                      and A.same(B.read_cold(A, custody, R, root, scope, W, I, exe), cold),
                      "whole SOURCE and both fresh cold builds independently reverified immediately before native")
            binary = cold["complete_cold_builds"][0]["products"]["heptatorch"]
            request = dict(schema="heptatorch.i64-heaviside.same-job-native-request.v1",
                actual_context=context, workflow_input=dict(path=B.PREFIX + "workflow-input.json",
                    **A.identity(custody.read(root / B.PREFIX / "workflow-input.json"))),
                source_readback=source_pin, cold_readback=cold_pin, binary=binary, references=references)
            request_pin = B.put_report(A, scope / "native-admission-request.json", A.encode(request), mode=0o444)
            report["native_admission_request"] = request_pin
            report["actual_HIA"] = None
            argv = [str(exe), "-I", "-S", "-B", str(root / W["programs"]["phase"]["path"]), "pair",
                "--repository", str(root), "--input", str(root / B.PREFIX / "workflow-input.json"),
                "--input-sha256", args.input_sha256, "--output", str(scope / "native-pair"),
                "--scope", str(scope), "--retained-root", str(retained),
                "--request", request_pin["path"], "--request-sha256", request_pin["sha256"]]
            go("native_pair", argv, 2040)
            pair = A.decode(A.encode(B.read_pair(A, custody, R, root, scope, W, E, binary, references)))
            report["complete_native_readback"] = B.put_report(
                A, scope / "complete-native-readback.json", A.encode(pair))
            report["actual_HIA"] = True

        planned = (["recovery", "apply", "execution_source"] if args.mode == "source" else
                   ["recovery", "apply", "execution_source", "cold", "prepare",
                    "original_reference", "heaviside_reference", "native_pair"])
        B.require(list(report["phases"]) == planned
                  and list(report["phase_intents"]) == planned
                  and W["phase_order"][args.mode] == planned, "all and only complete original intended phases")
        stopped = {}
        for name in planned:
            intent_row, phase = report["phase_intents"][name], report["phases"][name]
            intent = intent_row["value"]
            B.require(custody.read(Path(intent_row["pin"]["path"]), intent_row["pin"]) == A.encode(intent),
                      "complete original before-spawn phase intent")
            current = R.stopped(A, custody, S, Path(intent["directory"]), intent["argv"],
                intent["seconds"], phase["value"], {0}, intent["empty_stderr"])
            B.require(A.same(current, phase), "whole original process receipt, both EOF streams and cleanup")
            if intent["base_environment"]:
                directory = Path(intent["directory"])
                B.require(custody.read(directory / "parent-mirror.stdout", limit=64 << 20)
                    == custody.read(directory / "runner.stdout", limit=64 << 20),
                    "complete original BASE3 mirrored stdout re-read")
            stopped[name] = current
        B.require(A.same(B.recovered_source(A, custody, R, scope), recovery)
                  and A.same(B.read_source(A, custody, R, root, scope, W, I), source)
                  and A.same(B.read_execution_source(A, custody, R, root, E, scope / "source-gates"), gates),
                  "whole original recovery, final SOURCE and every execution SOURCE result repeated unchanged")
        if args.mode == "native":
            B.require(A.same(B.read_cold(A, custody, R, root, scope, W, I, exe), cold),
                      "all106 stopped tool processes,112 full products and48 unchanged original objects repeated")
            for family in ("original", "heaviside"):
                B.require(A.same(B.read_reference(A, custody, R, root, E, scope, family),
                                 reference_readbacks[family]),
                          "all retained original reference observations, private custody and complete streams reread")
            again = B.read_pair(A, custody, R, root, scope, W, E, binary, references)
            B.require(A.same(again, pair)
                      and A.same(pair["complete_phase"]["value"]["parent_admission"]["source_JSON_identity"],
                                 A.identity(A.encode(source)))
                      and A.same(pair["complete_phase"]["value"]["parent_admission"]["cold_JSON_identity"],
                                 A.identity(A.encode(cold))),
                      "both entire native families and exact before/after current admission identities")
            report["complete_original183_and_heaviside52"] = True
            report["native_numeric_qualification"] = True
            report["observed_same_job_native"] = binary
        report["complete_stopped_SOURCE_and_cold"] = B.put_report(
            A, scope / "complete-stopped-source-and-cold.json", A.encode(dict(
                schema="heptatorch.i64-heaviside.complete-stopped-workflow.v1", mode=args.mode,
                complete_phases=stopped, complete_source_readback=source_pin,
                complete_source_readback_identity=A.identity(A.encode(source)),
                complete_execution_SOURCE_readback=report["complete_execution_SOURCE_readback"],
                complete_execution_SOURCE_identity=A.identity(A.encode(gates)),
                complete_cold_readback=report.get("complete_cold_readback"),
                complete_cold_readback_identity=None if cold is None else A.identity(A.encode(cold)),
                complete_reference_readback_identities={
                    name:A.identity(A.encode(value)) for name,value in reference_readbacks.items()},
                complete_native_readback_identity=None if pair is None else A.identity(A.encode(pair)),
                all_original_source_and_process_gates_retained=True,
                actual_CPython_SOURCE=True, actual_HIA_compilation=args.mode == "native",
                actual_HIA=args.mode == "native", actual_Torch=args.mode == "native",
                limited_original183_and_heaviside52_qualification=args.mode == "native",
                full_PyTorch_qualification=False)))
        report["complete_source_population"] = dict(
            source_files=70, recovered_client_modules=14, derived_client_modules=14,
            selected_original_recovery_files=86, aggregate_functions=4211, aggregate_blocks=43201,
            aggregate_instructions=198508, changed_aggregate_functions=7,
            support_functions=10, changed_support_functions=1, external_source_call_sites=22177,
            changed_object_source_units=4, unchanged_object_source_units=48)
        report["status"] = ("PASS_ACTUAL_JOINT_HEAVISIDE_SOURCE_ONLY" if args.mode == "source"
                            else "PASS_ACTUAL_JOINT_HEAVISIDE_ORIGINAL183_AND_NEW52_NATIVE")
        exit_code = 0
    except BaseException as error:
        report.update(status="FAIL_ACTUAL_JOINT_HEAVISIDE_WORKFLOW_PRESERVED",
            failed_phase=active, native_numeric_qualification=False,
            complete_original183_and_heaviside52=False,
            primary=dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc()))
    finally:
        try:
            custody.stable()
            report["complete_input_custody"] = A.decode(A.encode(custody.files))
            report["all_bound_bytes_and_nine_fields_unchanged"] = True
        except BaseException as error:
            report.update(status="FAIL_ACTUAL_JOINT_HEAVISIDE_CUSTODY_PRESERVED",
                retention_error=dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc()),
                complete_same_job_SOURCE=False, complete_same_job_two_cold=False,
                complete_original183_and_heaviside52=False, native_numeric_qualification=False)
            exit_code = 1
        pin = B.put_report(A, scope / "workflow-report.json", A.encode(report))
        summary = dict(schema="heptatorch.i64-heaviside.workflow-summary.v1",
            status=report["status"], mode=args.mode, report=pin, failed_phase=report.get("failed_phase"),
            primary=report["primary"], retention_error=report["retention_error"],
            complete_same_job_SOURCE=report["complete_same_job_SOURCE"],
            source_report_boundary_controls=report.get("source_report_boundary_controls"),
            complete_same_job_two_cold=report["complete_same_job_two_cold"],
            complete_fixed_references=report["complete_fixed_references"],
            complete_original183_and_heaviside52=report["complete_original183_and_heaviside52"],
            observed_same_job_native=report.get("observed_same_job_native"),
            original_divrem_population=report["original_divrem_population"],
            new_heaviside_population=report["new_heaviside_population"],
            actual_CPython_SOURCE=True, actual_HIA_compilation=report["actual_HIA_compilation"],
            actual_HIA=report["actual_HIA"], actual_Torch=report["actual_Torch"],
            native_numeric_qualification=report["native_numeric_qualification"],
            physical_relocation_verification=report["physical_relocation_verification"],
            public_heaviside_API_qualification=False, bool_clone_numeric_qualification=False,
            full_PyTorch_qualification=False)
        B.put_report(A, scope / "workflow-summary.json", A.encode(summary))
        print(json.dumps(summary, sort_keys=True, allow_nan=False), flush=True)
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
