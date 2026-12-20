#!/usr/bin/env python3
"""Explicit same-workspace original3908 original35 and separate F64 execution."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import time
import traceback

HERE = Path(__file__).resolve().parent
COMMON = {"bytes":7217,"sha256":"cb8a8eab33b37107eda83df2aec06c0d250570174abb84e6accf5cfc6a3028e9"}
common_raw = (HERE / "common.py").read_bytes()
if {"bytes":len(common_raw),"sha256":hashlib.sha256(common_raw).hexdigest()} != COMMON:
    raise ValueError("complete original35 execution common source")
common_spec = importlib.util.spec_from_file_location("original35_execution_common", HERE / "common.py")
C = importlib.util.module_from_spec(common_spec)
exec(compile(common_raw, str(HERE / "common.py"), "exec", dont_inherit=True, optimize=0), C.__dict__)
NS = "tests/main3908_original35_candidate_v1"
GEN = "tools/current_runtime/main3908_generator131_v1"
CHECKER = "tools/current_runtime/main3908_original35_qualification_v1/complete-source-check.py"
PHASES = ("receipts","active-source","reference","cold","inputs",
          "generator-source","generator-prepare","f64","original35")
CONTEXT = ("GITHUB_REPOSITORY","GITHUB_SHA","GITHUB_RUN_ID","GITHUB_RUN_ATTEMPT","GITHUB_JOB",
           "GITHUB_WORKFLOW","GITHUB_WORKFLOW_REF","GITHUB_WORKFLOW_SHA")


def local(name, spec, inputs):
    return C.module(HERE / name, spec["execution_sources"][name], inputs,
                    "original35_execution_" + name.replace(".", "_"))


def checkpoint(args, name, inputs):
    path = args.output / ("phase-" + name + ".json")
    value = C.decode(inputs.bind(path))
    C.need(value["schema"] == "heptatorch.main3908.original35.execution-phase.v1"
           and value["phase"] == name and value["status"] == "PASS"
           and value["execution_contract_sha256"] == args.contract_sha256
           and value["repository"] == str(args.repository),
           "successful exact preceding phase: " + name)
    for filename, before in value["complete_input_rechecks"].items():
        raw = inputs.bind(Path(filename), before["identity"])
        C.need(inputs.rows[filename] == before, "entire preceding physical input remains unchanged")
    return value


def activated(args, spec, inputs):
    return local("activation.py", spec, inputs).activate(C, args.repository, spec, inputs)


def subprocess_runner(args, spec, inputs, invocations):
    process_path = args.repository / "tests/current_runtime_process.py"
    module = C.module(process_path, spec["fixed402_original_inputs"]["tests/current_runtime_process.py"],
                      inputs, "original35_outer_exact_process_tree")
    def invoke(name, argv, cwd, root, deadline):
        # This outer receipt does not relabel the original inner tool/application
        # ledgers or introduce an aggregate preparation deadline.
        directory = root / "invocations" / name
        directory.mkdir(parents=True, exist_ok=False)
        started = time.monotonic_ns()
        entity = Path(argv[0]).resolve(strict=True)
        inputs.bind(entity)
        record = {"name":name,"argv":[str(x) for x in argv],"cwd":str(cwd),
                  "explicit_outer_deadline_seconds":deadline,"started":False,
                  "exit_code":None,"timed_out":False,"forced_cleanup":False,
                  "error":None,"workflow_context":{key:os.environ.get(key) for key in CONTEXT},
                  "environment_inherited":True,
                  "complete_environment_claimed":False,
                  "outer_wrapper_is_not_an_original_inner_process":True}
        C.report(directory / "intent.json", record)
        child = tree = None
        try:
            with (directory / "stdout.bin").open("xb") as stdout, (directory / "stderr.bin").open("xb") as stderr:
                child = subprocess.Popen(record["argv"], cwd=cwd, stdin=subprocess.DEVNULL,
                    stdout=stdout, stderr=stderr, start_new_session=True, env=os.environ.copy())
                record.update(started=True,pid=child.pid)
                tree = module.ProcessTree(child.pid)
                while child.poll() is None:
                    tree.track()
                    if deadline is not None and (time.monotonic_ns() - started) >= deadline * 1000000000:
                        record["timed_out"] = True
                        tree.stop()
                        break
                    time.sleep(0.05)
                try:
                    record["exit_code"] = child.wait(timeout=30)
                except subprocess.TimeoutExpired:
                    record["forced_cleanup"] = True
                    tree.stop()
                    record["exit_code"] = child.wait(timeout=30)
                if tree.running():
                    record["forced_cleanup"] = True
                    tree.stop()
                    limit = time.monotonic() + 30
                    while tree.running() and time.monotonic() < limit:
                        time.sleep(0.05)
                record["remaining_owned_processes"] = tree.running()
                record["cleanup_errors"] = tree.cleanup_errors
        except BaseException:
            record["error"] = traceback.format_exc()
            if tree is not None:
                tree.stop()
            if child is not None:
                try:
                    record["exit_code"] = child.wait(timeout=30)
                except BaseException:
                    record["wait_error"] = traceback.format_exc()
            raise
        finally:
            record["elapsed_nanoseconds"] = time.monotonic_ns() - started
            for channel in ("stdout","stderr"):
                file = directory / (channel + ".bin")
                record[channel] = C.identity(inputs.bind(file)) if file.exists() else None
            record["interpreter"] = inputs.rows[str(entity)]
            record["regular_streams_closed_after_child_wait"] = record["exit_code"] is not None
            C.report(directory / "result.json", record)
            invocations.append(record)
        C.need(record["started"] is True and record["exit_code"] == 0
               and not record["timed_out"] and not record["forced_cleanup"]
               and not record["remaining_owned_processes"] and not record["cleanup_errors"]
               and record["error"] is None, "actual outer phase failed: " + name)
        return record
    return invoke


def receipts(args, spec, inputs, invoke):
    source_raw = inputs.bind(args.execution_source_report)
    source = C.decode(source_raw)
    C.need(source["schema"] == "heptatorch.main3908.original35.execution-source-preflight.v1"
           and source["status"] == "PASS_COMPLETE_EXECUTION_PACKAGE_SOURCE_ONLY"
           and source["execution_contract_sha256"] == args.contract_sha256
           and source["repository"] == str(args.repository) and source["CPython_executed"] is True
           and source["native_executed"] is False and source["Torch_executed"] is False
           and source["archive_decoded"] is False and source["error"] is None
           and source["complete_F64_proof_boundary_controls"]["status"] ==
             "PASS_COMPLETE_F64_PROOF_REPRESENTATION_CONTROLS_ONLY"
           and source["complete_Generator_composition_controls"]["status"] ==
             "PASS_EXACT_FINAL_COMPOSITION_SOURCE_BOUNDARY_ONLY"
           and source["complete_Generator_composition_controls"]["negative_control_count"] == 12
           and source["complete_Generator_composition_controls"]["actual_consumer_identity"] ==
             {key:spec["active402_package_inputs"][GEN + "/common.py"][key]
              for key in ("bytes", "sha256")}
           and source["audit_counts"] == {"process_starts":0,"Torch_imports":0,
                                           "network_connections":0,"FFI_calls":0},
           "actual complete new source check and F64 boundary controls precede every runtime phase")
    C.need(source["complete_input_rechecks"] == source["complete_inputs"],
           "complete source preflight rechecks")
    for name,row in source["complete_inputs"].items():
        inputs.bind(Path(name),row["identity"])
        C.need(inputs.rows[name] == row,"whole actual source input and unchanged seven physical fields")
    A = activated(args, spec, inputs)
    R = local("source_receipts.py", spec, inputs)
    lineage = A["complete_activation"]["complete_source_activation"]
    first = R.admit_original402(args.repository, lineage["original402_qualification"],
                                A["parent_coordinator_raw"], inputs)
    G = C.module(args.repository / GEN / "common.py",
                 A["active_coordinator"]["package_files"][GEN + "/common.py"],
                 inputs, "original35_complete_Generator_common")
    second = R.admit_Generator64(args.repository, A["active_Generator_raw"], G, inputs,
        A["active_Generator"]["actual_source_qualification"], lineage["Generator64_semantic"])
    assets_raw = inputs.bind(HERE / "runtime-inputs.json", spec["runtime_inputs"])
    assets = C.decode(assets_raw)
    C.need(assets["asset_count"] == len(assets["assets"]) == 55
           and assets["asset_bytes"] == sum(pin["bytes"] for pin in assets["assets"].values())
           and assets["archive_decoded_here"] is False, "complete additional runtime asset catalog")
    for name, pin in assets["assets"].items():
        inputs.bind(C.relative(args.repository, name), pin)
    return {"complete_original402_source_admission":first,
            "complete_Generator64_source_admission":second,
            "complete_runtime_asset_manifest":assets,
            "old402_source_success_is_not_fresh_active402_success":True,
            "native_executed":False,"Torch_executed":False}


def active_source(args, spec, inputs, invoke):
    checkpoint(args, "receipts", inputs)
    A = activated(args, spec, inputs)
    output = args.output / "active-source"
    argv = [str(Path(sys.executable).resolve(strict=True)), "-I", "-S", "-B",
            str(args.repository / CHECKER), "--repository", str(args.repository),
            "--canonical-parent", str(args.canonical_parent), "--contract-sha256",
            A["active_coordinator_identity"]["sha256"], "--output", str(output)]
    process = invoke("active402-complete-CPython", argv, args.repository, args.output, None)
    result = local("activation.py", spec, inputs).admit_fresh_active402(
        C, args.repository, output / "report.json", A, inputs)
    return {"actual_process":process, **result}


def reference(args, spec, inputs, invoke):
    checkpoint(args, "active-source", inputs)
    return local("reference.py", spec, inputs).install(
        C, args.repository, args.output / "reference-install", spec, inputs, invoke, args.reference_environment)


def cold(args, spec, inputs, invoke):
    checkpoint(args, "reference", inputs)
    public = args.repository / "tools/runtime_cli/current.py"
    inputs.bind(public, spec["fixed402_original_inputs"]["tools/runtime_cli/current.py"])
    argv = [str(Path(sys.executable).resolve(strict=True)), "-I", "-S", "-B", str(public),
            "--profile", "main3908", "--baseline-root", str(args.baseline),
            "--upstream-root", str(args.upstream), "--output", str(args.output / "native")]
    process = invoke("original-public-eight-phases", argv, args.repository, args.output, None)
    report_raw = inputs.bind(args.output / "native/public-cli.json")
    return {"actual_launcher_process":process, "complete_public_result":C.decode(report_raw),
            "complete_public_result_identity":C.identity(report_raw),
            "physical_candidate_admission_still_required":True}


def inputs_phase(args, spec, inputs, invoke):
    checkpoint(args, "cold", inputs)
    reference_state = checkpoint(args, "reference", inputs)["complete_result"]
    A = activated(args, spec, inputs)
    root = args.output / "native"
    context = {"schema":"heptatorch.original35.candidate-context.v1","profile":"main3908",
               "repository":str(args.repository),"baseline":str(args.baseline),
               "upstream":str(args.upstream),"build_root":str(root),"side":spec["application_side"],
               "python":str(Path(sys.executable).resolve(strict=True))}
    context_path = args.output / "candidate-context.json"
    C.report(context_path, context)
    provider_path = "tools/current_runtime/main3908_original35_qualification_v1/candidate.py"
    provider = C.module(args.repository / provider_path,
        A["active_coordinator"]["package_files"][provider_path], inputs, "original35_actual_candidate")
    candidate = provider.from_context(context_path, inputs.bind)
    build_raw = inputs.bind(candidate.build / "build.json")
    built = candidate.admit_build(candidate.build, C.identity(build_raw)["sha256"])
    C.need(built["source_sha256"] == spec["candidate_source"]["sha256"]
           and built["native_sha256"] == spec["candidate_image"]["sha256"]
           and built["functions"] == 3908 and len(built["units"]) == 64,
           "one real complete original3908 image and unchanged64 original objects")
    C.need(candidate.proof["complete_original_public_build_readback"]["whole_cold_products_compared"] == 132,
           "actual complete two-cold admission precedes all application invocations")
    candidate.recheck()
    old_path = list(sys.path)
    try:
        sys.path.insert(0, str(args.repository / "tests"))
        fixtures_name = "tests/current_runtime_generator_fixtures.py"
        fixtures = C.module(args.repository / fixtures_name,
            spec["fixed402_original_inputs"][fixtures_name], inputs, "original35_actual_generator_fixtures")
        original26 = fixtures.restore_original26(
            args.repository, args.output / "fixed-sources/original26", inputs)
        original_candidate = fixtures.restore_candidate(
            args.repository, args.output / "fixed-sources/candidate31", inputs)
    finally:
        sys.path[:] = old_path
    stack_root = root / "streamed-linker/toolchain/hepta-stack-budget"
    C.need(stack_root.is_dir() and stack_root.resolve(strict=True) == stack_root,
           "actual original HIASTKR1 toolchain build root, distinct from HIACGS01 launcher")
    return {"candidate_context":str(context_path),"candidate_context_identity":C.identity(inputs.bind(context_path)),
            "complete_candidate_context":context,"build_directory":str(candidate.build),
            "actual_build_identity":C.identity(build_raw),"complete_candidate_admission":candidate.proof,
            "original26":str(original26),"candidate31":str(original_candidate),"stack_build":str(stack_root),
            "torch_python":reference_state["python"],"Generator_output":str(args.output / "generator131"),
            "both_original_cold_builds_required":True,"application_side":spec["application_side"],
            "other_side_application_executed":False}


def application_context(args, inputs):
    value = checkpoint(args, "inputs", inputs)["complete_result"]
    raw = inputs.bind(Path(value["candidate_context"]), value["candidate_context_identity"])
    C.need(C.decode(raw) == value["complete_candidate_context"]
           and value["application_side"] == "a" and value["other_side_application_executed"] is False,
           "complete unchanged same-workspace explicit application context")
    return value


def generator_phase(args, spec, inputs, invoke, phase):
    C.need(phase in ("source", "prepare"), "only isolated original source and preparation phases here")
    if phase == "prepare":
        checkpoint(args, "generator-source", inputs)
    current = application_context(args, inputs)
    A = activated(args, spec, inputs)
    script = args.repository / GEN / "run.py"
    inputs.bind(script, A["active_coordinator"]["package_files"][GEN + "/run.py"])
    argv = [str(Path(sys.executable).resolve(strict=True)), "-I", "-S", "-B", str(script),
            "--phase", phase, "--repository", str(args.repository),
            "--candidate-context", current["candidate_context"], "--candidate", current["candidate31"],
            "--original-package-root", current["original26"], "--stack-build", current["stack_build"],
            "--output", current["Generator_output"], "--side", current["application_side"]]
    process = invoke("Generator-" + phase, argv, args.repository, args.output, None)
    result_path = Path(current["Generator_output"]) / ("phase-" + phase + ".json")
    raw = inputs.bind(result_path)
    result = C.decode(raw)
    C.need(result["schema"] == "heptatorch.main3908.generator131.phase.v1"
           and result["phase"] == phase and result["status"] == "PASS" and result["error"] is None
           and result["after"] == {name:True for name in result["complete_inputs"]},
           "complete original isolated Generator phase")
    for name, row in result["complete_inputs"].items():
        inputs.bind(Path(name), row["identity"])
        physical_input = inputs.rows[name]
        C.need({**physical_input, "physical":{key:str(physical_input["physical"][key])
                                             for key in C.FIELDS}} == row,
               "whole Generator phase input and exact original decimal seven-field strings")
    return {"actual_outer_process":process,"complete_original_phase_report":result,
            "whole_original_phase_report":C.identity(raw),
            "preparation9_is_not_original11_or_original71":True,
            "aggregate_preparation_deadline_invented":False,
            "original131_numerical_qualification_granted":False}


def f64(args, spec, inputs, invoke):
    checkpoint(args, "generator-prepare", inputs)
    current = application_context(args, inputs)
    A = activated(args, spec, inputs)
    build_sha = current["actual_build_identity"]["sha256"]
    output = args.output / "f64-view"
    producer = args.repository / NS / "f64_view.py"
    reader = args.repository / NS / "qualify_f64_view.py"
    for path in (producer, reader):
        inputs.bind(path, A["active_coordinator"]["package_files"][path.relative_to(args.repository).as_posix()])
    base = [str(Path(sys.executable).resolve(strict=True)), "-I", "-S", "-B"]
    produced = invoke("separate-F64-view-producer", [*base, str(producer),
        "--candidate-context", current["candidate_context"], "--build-directory", current["build_directory"],
        "--expected-build-sha256", build_sha, "--torch-python", current["torch_python"],
        "--output", str(output)], args.repository, args.output, None)
    observed = invoke("separate-F64-view-complete-reader", [*base, str(reader),
        "--candidate-context", current["candidate_context"], "--build-directory", current["build_directory"],
        "--expected-build-sha256", build_sha, "--directory", str(output),
        "--output", str(output / "physical-qualification.json")], args.repository, args.output, None)
    native_raw = inputs.bind(output / "report.json")
    physical_raw = inputs.bind(output / "physical-qualification.json")
    native, physical = C.decode(native_raw), C.decode(physical_raw)
    C.need(native["status"] == "PASS_NATIVE_F64_VIEW" and native["failures"] == []
           and native["actual_build_sha256"] == build_sha
           and physical["status"] == "PASS_PHYSICAL_F64_VIEW"
           and physical["actual_build_sha256"] == build_sha
           and physical["cases"] == 1124 and physical["native_sessions"] == 1175
           and physical["complete_raw_physical_replay"] is True
           and physical["strict_reference_qualified"] is True
           and physical["original_eleven_provenance_checks_recomputed"] is True,
           "complete separate F64 original producer and independent raw-byte reader")
    return {"actual_producer_process":produced,"actual_reader_process":observed,
            "complete_native_report_identity":C.identity(native_raw),
            "complete_physical_qualification":physical,"physical_qualification_identity":C.identity(physical_raw),
            "source_proof_boundary_fix_grants_no_unexecuted_case":True,
            "same_application_side":"a","other_side_application_executed":False}


def original35(args, spec, inputs, invoke):
    checkpoint(args, "f64", inputs)
    current = application_context(args, inputs)
    A = activated(args, spec, inputs)
    path = args.repository / NS / "qualify.py"
    inputs.bind(path, A["active_coordinator"]["package_files"][NS + "/qualify.py"])
    output = args.output / "original35"
    process = invoke("complete-original35-coordinator",
        [str(Path(sys.executable).resolve(strict=True)), "-I", "-S", "-B", str(path),
         "--candidate-context", current["candidate_context"], "--coordinator-contract-sha256",
         A["active_coordinator_identity"]["sha256"], "--build-directory", current["build_directory"],
         "--output", str(output), "--torch-python", current["torch_python"],
         "--generator-prepared-directory", current["Generator_output"],
         "--stack-build", current["stack_build"], "--f64-view-directory", str(args.output / "f64-view")],
        args.repository, args.output, None)
    raw = inputs.bind(output / "qualification.json")
    result = C.decode(raw)
    C.need(result["schema"] == "heptatorch.main3908.original35.explicit-qualification.v1"
           and result["status"] == "PASS_MAIN3908_ORIGINAL35_AND_F64_VIEW_ONLY"
           and result["required_suites"] == spec["original_group_order"]
           and result["required_cases_total"] == result["executed_cases_total"] == 16365
           and len(result["suites"]) == 35 and result["all_suites_executed"] is True
           and result["all_inputs_unchanged"] is True and result["failures"] == []
           and result["actual_build_sha256"] == current["actual_build_identity"]["sha256"],
           "all35 original ordered groups and all16365 numerical comparisons on one real image")
    C.need([row["name"] for row in result["suites"]] == spec["original_group_order"]
           and all(row["status"] == "PASS" and row["qualified"] is True
                   and row["cases"] == result["required_cases"][row["name"]]
                   for row in result["suites"]), "no original group or required denominator omitted")
    return {"actual_coordinator_process":process,"complete_qualification_identity":C.identity(raw),
            "complete_original_qualification":result,
            "original_groups":35,"original_comparisons":16365,
            "separate_F64_view_comparisons":1124,"separate_F64_view_sessions":1175,
            "same_application_side":"a","other_side_application_executed":False}


def finalize(args, spec, inputs):
    summaries, failures = [], []
    for name in PHASES:
        path = args.output / ("phase-" + name + ".json")
        if not path.is_file():
            failures.append({"phase":name,"reason":"complete phase report is missing"})
            continue
        raw = inputs.bind(path)
        row = C.decode(raw)
        C.need(row["schema"] == "heptatorch.main3908.original35.execution-phase.v1"
               and row["phase"] == name and row["execution_contract_sha256"] == args.contract_sha256
               and row["repository"] == str(args.repository), "exact phase source and repository")
        summary = {"phase":name,"identity":C.identity(raw),"status":row["status"],
                   "complete_original_error":row["error"],"outer_invocations":row["complete_outer_invocations"]}
        summaries.append(summary)
        if row["status"] != "PASS":
            failures.append({"phase":name,"reason":"original phase failed","complete_error":row["error"]})
            continue
        try:
            checkpoint(args,name,inputs)
        except BaseException:
            failures.append({"phase":name,"reason":"complete actual phase custody failed",
                             "traceback":traceback.format_exc()})
    passed = len(summaries) == len(PHASES) and not failures
    current = None
    if passed:
        current = application_context(args,inputs)
        last = checkpoint(args,"original35",inputs)["complete_result"]
        C.need(last["original_groups"] == 35 and last["original_comparisons"] == 16365
               and last["separate_F64_view_comparisons"] == 1124
               and last["separate_F64_view_sessions"] == 1175,
               "exact complete original numeric obligations")
    return {"schema":"heptatorch.main3908.original35.complete-execution-terminal.v1",
            "status":"PASS_COMPLETE_ORIGINAL3908_ORIGINAL35_AND_SEPARATE_F64_ONLY" if passed else "FAIL",
            "complete_ordered_phases":summaries,"failures":failures,
            "candidate_profile":"main3908","candidate_source":spec["candidate_source"],
            "candidate_native":spec["candidate_image"],
            "same_workspace_context":None if current is None else current["complete_candidate_context"],
            "original35_groups":35,"original_comparison_obligations":16365,
            "separate_F64_view_comparison_obligations":1124,"separate_F64_view_session_obligations":1175,
            "complete_original35_and_F64_numeric_qualified":passed,
            "both_original_cold_builds_required":True,"application_side":"a",
            "other_side_numerical_qualified":False,
            "original64_and_reversed64_object_paths_preserved":True,
            "Generator63_original_plus_one_complete_joint_object_is_separate_preparation":True,
            "Generator_preparation_process_obligations":9,
            "Generator_original_compile_obligations":11,"Generator_original_process_obligations":71,
            "Generator_original_comparison_obligations":131,
            "outer_wrapper_records_not_added_to_original_process_denominators":True,
            "canonical800_modified":False,"historical_numeric_qualification_transferred":False,
            "dptr_candidate_qualified":False,"full_project_status":"HOLD"}


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False,description=__doc__)
    parser.add_argument("--phase",choices=PHASES+("finalize",),required=True)
    for name in ("repository","baseline","upstream","canonical-parent","reference-environment","output"):
        parser.add_argument("--"+name,type=Path,required=True)
    parser.add_argument("--contract-sha256",required=True)
    parser.add_argument("--execution-source-report",type=Path,required=True)
    args = parser.parse_args()
    C.isolated()
    for name in ("repository","baseline","upstream","canonical_parent"):
        path = getattr(args,name)
        C.need(path.is_absolute() and path.resolve(strict=True) == path and path.is_dir(),
               "complete canonical existing root: "+name)
    for name in ("reference_environment","output"):
        path = getattr(args,name)
        C.need(path.is_absolute() and path.resolve() == path,
               "explicit canonical intended output: "+name)
    roots = (args.repository,args.baseline,args.upstream,args.canonical_parent,
             args.reference_environment,args.output)
    C.need(all(left != right and not left.is_relative_to(right) and not right.is_relative_to(left)
               for index,left in enumerate(roots) for right in roots[index+1:]),
           "source, baseline, upstream, private reference and output roots are disjoint")
    if args.phase == "receipts":
        C.need(not args.output.exists(), "one fresh execution root")
        args.output.mkdir(parents=True)
    elif args.phase == "finalize" and not args.output.exists():
        args.output.mkdir(parents=True)
    else:
        C.need(args.output.is_dir(), "the same preceding phase root")
    inputs, invocations = C.Inputs(), []
    result = {"schema":"heptatorch.main3908.original35.execution-phase.v1",
              "phase":args.phase,"status":"FAIL","error":None,
              "execution_contract_sha256":args.contract_sha256,
              "repository":str(args.repository),
              "workflow_context":{key:os.environ.get(key) for key in CONTEXT},
              "complete_result":None,"complete_outer_invocations":invocations,
              "complete_input_rechecks":{},"custody_error":None}
    code = 1
    try:
        unused,spec = C.contract(args.repository,args.contract_sha256,inputs)
        if args.phase == "finalize":
            terminal = finalize(args,spec,inputs)
            result["complete_result"] = terminal
            C.report(args.output / "complete-execution.json",terminal)
            C.need(terminal["status"] == "PASS_COMPLETE_ORIGINAL3908_ORIGINAL35_AND_SEPARATE_F64_ONLY",
                   "not every mandatory original phase passed")
        else:
            C.enabled(spec)
            invoke = subprocess_runner(args,spec,inputs,invocations)
            handler = {"receipts":receipts,"active-source":active_source,"reference":reference,
                       "cold":cold,"inputs":inputs_phase,"generator-source":
                       lambda a,s,i,v:generator_phase(a,s,i,v,"source"),"generator-prepare":
                       lambda a,s,i,v:generator_phase(a,s,i,v,"prepare"),
                       "f64":f64,"original35":original35}[args.phase]
            result["complete_result"] = handler(args,spec,inputs,invoke)
        result["complete_input_rechecks"] = inputs.recheck()
        result["status"],code = "PASS",0
    except BaseException:
        result["error"] = traceback.format_exc()
        print(result["error"],file=sys.stderr,flush=True)
        try:
            result["complete_input_rechecks"] = inputs.recheck()
        except BaseException:
            result["custody_error"] = traceback.format_exc()
    finally:
        result["complete_input_facts"] = inputs.rows
        result["complete_outer_invocations"] = invocations
        C.report(args.output / ("phase-"+args.phase+".json"),result)
        print(json.dumps({"phase":args.phase,"status":result["status"],
              "complete_report":"phase-"+args.phase+".json"},sort_keys=True),flush=True)
    return code


if __name__ == "__main__":
    raise SystemExit(main())
