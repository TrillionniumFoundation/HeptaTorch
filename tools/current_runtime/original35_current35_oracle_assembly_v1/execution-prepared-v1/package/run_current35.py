#!/usr/bin/env python3
"""Execute the unchanged current35 group after explicit complete dependency assembly."""
import argparse
import fcntl
import hashlib
import json
from pathlib import Path
import sys
import time
import traceback
import types

HERE = Path(__file__).resolve().parent
PROFILE = "6f29b2e1b1764748808d56d115bdda10782aff5040343f006468ae23f8d1cc55"
SUPERVISOR = "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
GROUPS = (
    ("bool27", 27), ("original76", 76), ("integral24", 24), ("sum_f32_17", 17),
    ("current35", 35), ("base270", 270), ("sum32", 32), ("live32", 32),
    ("logical147", 147), ("resource7", 7), ("asstrided16", 16), ("cat4", 4),
    ("metadata10", 10), ("generator131", 131), ("public_f64_logical192", 192),
    ("f64_48", 48), ("half47", 47), ("half_logical264", 264), ("half_transactions12", 12),
    ("numeric_predicates", 485), ("bf16_copy", 280), ("half_mul", 312), ("half_neg", 371),
    ("half_addsub", 1006), ("wide_neg", 405), ("half_div", 1196),
    ("public_f64_arithmetic", 2541), ("same_f64_arithmetic", 5088), ("typed_relu", 776),
    ("signbit", 97), ("typed_index_select", 866), ("indexed_f32", 331),
    ("forward_nograd", 462), ("join_forward", 414), ("spatial_forward", 344),
)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise ValueError("actual original35 execution: " + message)


def load(path, raw, role):
    module = types.ModuleType(role)
    module.__file__ = str(path)
    sys.modules[role] = module
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


def clean(receipt):
    return (receipt.get("started") is True and receipt.get("exit_code") == 0
            and receipt.get("stdout_EOF") is True and receipt.get("stderr_EOF") is True
            and receipt.get("stderr_bytes") == 0 and not receipt.get("timed_out")
            and not receipt.get("forced_cleanup") and not receipt.get("cleanup_errors")
            and not receipt.get("running_descendants_after_cleanup")
            and not receipt.get("execution_error"))


def identities(value, profile):
    need(value["source_sha256"] == profile["source_sha256"]
         and value["native_sha256"] == profile["native_sha256"]
         and value["actual_build_sha256"] == profile["build_sha256"],
         "one unchanged actual candidate source, ELF and physical build")


def verify_result(value, profile):
    need(len(GROUPS) == 35 and sum(count for _, count in GROUPS) == 16365,
         "fixed original denominator")
    identities(value, profile)
    need(value["schema"] == "heptatorch.current-runtime.qualification.v1"
         and value["status"] == "PASS_CURRENT_RUNTIME_FOCUSED"
         and value["functions"] == profile["functions"] and value["units"] == profile["units"],
         "complete current-source qualification")
    need(value["required_suites"] == [name for name, _ in GROUPS]
         and value["required_cases"] == dict(GROUPS)
         and value["required_cases_total"] == value["executed_cases_total"] == 16365,
         "all original groups and their exact individual case denominators")
    rows = value["suites"]
    need([row["name"] for row in rows] == [name for name, _ in GROUPS],
         "complete original group order")
    for row, (name, count) in zip(rows, GROUPS):
        need(row["status"] == "PASS" and row["qualified"] is True and row["cases"] == count
             and clean(row["runner"]), "complete original suite, raw process and census: " + name)
    need(value["all_suites_executed"] is True and value["all_inputs_unchanged"] is True
         and value["input_recheck_errors"] == [] and value["failures"] == []
         and value["full_pytorch_rewrite_complete"] is False and value["schema_closure"] is False
         and value["full_project_status"] == "HOLD", "complete custody and finite qualification scope")
    view = value["mandatory_public_f64_view"]
    identities(view, profile)
    need(view["status"] == "PASS_PHYSICAL_F64_VIEW"
         and view["original_case_denominator"] == 188 and view["new_gate_case_denominator"] == 1124
         and view["original35_case_denominator"] == 16365
         and view["same_build_and_strict_reference_required"] is True,
         "all original35 groups remain gated by the same complete F64 physical replay")
    return dict(groups=35, cases=16365, mandatory_F64_cases=1124, mandatory_F64_sessions=1175)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prepared", type=Path, required=True)
    parser.add_argument("--source-gate", type=Path, required=True)
    parser.add_argument("--expected-source-gate-sha256", required=True)
    parser.add_argument("--f64-execution-report", type=Path, required=True)
    parser.add_argument("--expected-f64-execution-sha256", required=True)
    parser.add_argument("--tool-build", type=Path, required=True)
    parser.add_argument("--expected-tool-build-sha256", required=True)
    parser.add_argument("--stack-build", type=Path, required=True)
    parser.add_argument("--torch-python", type=Path, required=True)
    parser.add_argument("--oracle-lock", type=Path, required=True)
    parser.add_argument("--assembly-report", type=Path, required=True)
    parser.add_argument("--expected-assembly-report-sha256", required=True)
    parser.add_argument("--assembly-source-gate", type=Path, required=True)
    parser.add_argument("--expected-assembly-source-gate-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated -I -S -B coordinator")
    raw = (HERE / "profile.py").read_bytes()
    need(sha(raw) == PROFILE, "unchanged public physical input reader")
    common = load(HERE / "profile.py", raw, "successor_original35_actual_inputs")
    inputs = common.Inputs()
    inputs.bind(HERE / "profile.py", PROFILE)
    inputs.bind(Path(__file__).resolve())
    prepared = args.prepared.resolve(strict=True)
    repository = prepared / "candidate"
    runtime_path = repository / "tools/current_runtime/successor_admission/runtime.py"
    runtime = load(runtime_path, inputs.bind(runtime_path), "successor_original35_actual_source_runtime")
    profile = runtime.profile(inputs.bind)
    build = Path(profile["build_directory"])
    runtime.bind_actual_build(build, inputs)
    gate = json.loads(inputs.bind(args.source_gate.resolve(strict=True), args.expected_source_gate_sha256))
    need(gate["status"] == "PASS_SOURCE_ADMISSION_ONLY" and len(gate["stages"]) == 33
         and not gate["failures"] and gate["source_sha256"] == profile["source_sha256"]
         and gate["native_sha256"] == profile["native_sha256"]
         and gate["original_group_count"] == 35 and gate["original_case_count"] == 16365
         and gate["mandatory_f64_cases"] == 1124 and gate["mandatory_f64_sessions"] == 1175,
         "all unchanged original source gates on this actual image")
    newgate_raw = inputs.bind(args.assembly_source_gate.resolve(strict=True), args.expected_assembly_source_gate_sha256)
    newgate = json.loads(newgate_raw)
    need(newgate["status"] == "PASS_SOURCE_ADMISSION_ONLY" and len(newgate["stages"]) == 33
         and newgate["failures"] == [] and newgate["source_sha256"] == profile["source_sha256"]
         and newgate["native_sha256"] == profile["native_sha256"]
         and newgate["original_group_count"] == 35 and newgate["original_case_count"] == 16365
         and newgate["mandatory_f64_cases"] == 1124 and newgate["mandatory_f64_sessions"] == 1175,
         "all unchanged original33 predicates actually passed on the new assembly")
    assembly_raw = inputs.bind(args.assembly_report.resolve(strict=True), args.expected_assembly_report_sha256)
    assembly = json.loads(assembly_raw)
    need(assembly["schema"] == "heptatorch.current35.complete-oracle-dependency-integration.v1"
         and assembly["status"] == "PASS_ALL206_COMPLETE_INVERSES_AND_COPIED_ORIGINAL_REFERENCE_INPUTS_ONLY"
         and assembly["candidate"] == str(repository) and len(assembly["derived_files"]) == 18840
         and assembly["source_sha256"] == profile["source_sha256"] and assembly["native_sha256"] == profile["native_sha256"]
         and assembly["all206_original_files_verified"] is True and assembly["actual_original_runtime_inverses_executed"] == 52
         and assembly["unchanged_original_files"] == 154 and assembly["all52_derivation_bytes_unchanged"] is True
         and len(assembly["complete_six_oracle_source_binding"]) == 6 and len(assembly["added_oracle_helpers"]) == 3
         and assembly["explicit_changed_observers"] == [],
         "complete new physical18840 assembly without any observer or reference change")
    basis_integrate = HERE / "basis-integrate.py"
    copier = load(basis_integrate, inputs.bind(basis_integrate, "1094dd8fe0f2b4f638917905145e40602d62322b8dd926afdb4a4e0dde1953a3"), "current35_original_complete_file_reader")
    need(copier.catalog(repository) == assembly["derived_files"], "every complete new candidate byte and mode")
    candidate_physical = {rel: copier.identity(repository / rel) for rel in assembly["derived_files"]}
    copied_raw = inputs.bind(args.assembly_report.parent / "copied-original-reference-snapshots.json",
                             assembly["new_reference_copy_proof"]["sha256"])
    copied = json.loads(copied_raw)
    need(len(copied_raw) == assembly["new_reference_copy_proof"]["bytes"] and len(copied["files"]) == 12567,
         "whole new independent reference snapshot proof")
    for rel, row in copied["files"].items():
        need(candidate_physical["build/pytorch-reference-installed/" + rel] == row["candidate"]["physical"],
             "all12567 current snapshot physical identities remain exact")
    f64 = json.loads(inputs.bind(args.f64_execution_report.resolve(strict=True),
                                args.expected_f64_execution_sha256))
    need(f64["status"] == "PASS_ACTUAL_ORIGINAL_F64_VIEW_AND_COMPLETE_PHYSICAL_REPLAY"
         and f64["cases"] == 1124 and f64["native_sessions"] == 1175
         and f64["source_sha256"] == profile["source_sha256"]
         and f64["native_sha256"] == profile["native_sha256"]
         and f64["build_sha256"] == profile["build_sha256"]
         and f64["source_gate_sha256"] == args.expected_source_gate_sha256
         and f64["historical_numerical_qualification_transferred"] is False
         and [r["name"] for r in f64["stages"]] ==
             ["strict-two-control-reference", "native-process", "physical-readback"]
         and all(clean(r["receipt"]) for r in f64["stages"]),
         "fresh complete F64 execution and physical reader precede original35")
    f64_directory = Path(f64["native_directory"])
    actual = json.loads(inputs.bind(f64_directory / "report.json"))
    physical = json.loads(inputs.bind(f64_directory / "physical-qualification.json"))
    identities(actual, profile)
    identities(physical, profile)
    need(actual["status"] == "PASS_NATIVE_F64_VIEW" and actual["cases"] == 1124
         and actual["native_sessions"] == 1175 and actual["failures"] == []
         and physical["status"] == "PASS_PHYSICAL_F64_VIEW" and physical["cases"] == 1124
         and physical["native_sessions"] == 1175 and physical["complete_raw_physical_replay"] is True,
         "complete original F64 producer and independent raw physical reader")
    tool_build = args.tool_build.resolve(strict=True)
    inputs.bind(tool_build / "build.json", args.expected_tool_build_sha256)
    supervisor_path = repository / "tests/current_runtime_process.py"
    supervisor = load(supervisor_path, inputs.bind(supervisor_path, SUPERVISOR),
                      "successor_original35_original_process_supervisor")
    output = args.output.absolute()
    need(output.resolve() == output and not output.exists(), "new physical original35 execution directory")
    output.mkdir(parents=True)
    core = [sys.executable, "-I", "-S", "-B"]
    native = output / "native"
    result = dict(schema="heptatorch.current35.complete-oracle-assembly-execution.v1", status="RUNNING",
                  source_sha256=profile["source_sha256"], native_sha256=profile["native_sha256"],
                  build_sha256=profile["build_sha256"], source_gate_sha256=args.expected_source_gate_sha256,
                  f64_execution_sha256=args.expected_f64_execution_sha256,
                  native_directory=str(native), stages=[], selected_group="current35", selected_cases=35, original_full_group_count=35, original_full_case_count=16365,
                  fresh_assembly_report_sha256=args.expected_assembly_report_sha256,
                  fresh_original33_report_sha256=args.expected_assembly_source_gate_sha256,
                  preceding_F64_is_original_same_image_execution=True, all_original35_groups_executed=False,
                  mandatory_F64_cases=1124, mandatory_F64_sessions=1175,
                  original_per_group_deadlines_unchanged=True,
                  historical_numerical_qualification_transferred=False, full_pytorch_rewrite_complete=False)

    def save():
        (output / "report.json").write_text(json.dumps(result, indent=2, sort_keys=True, allow_nan=False) + "\n")

    def stage(name, command, timeout):
        directory = output / name
        directory.mkdir()
        print(json.dumps(dict(stage=name, state="starting", argv=command)), flush=True)
        if name == "complete-original35":
            receipt = supervisor.execute(command, directory, timeout, cwd=repository, mirror_stderr=False)
        else:
            with args.oracle_lock.open("a+b") as oracle_lock:
                print(json.dumps(dict(stage=name, state="waiting-for-shared-oracle-lock")), flush=True)
                fcntl.flock(oracle_lock.fileno(), fcntl.LOCK_EX)
                receipt = supervisor.execute(command, directory, timeout, cwd=repository, mirror_stderr=False)
        receipt_path = directory / "process.json"
        with receipt_path.open("x") as stream:
            stream.write(json.dumps(receipt, indent=2, sort_keys=True, allow_nan=False) + "\n")
        result["stages"].append(dict(name=name, argv=command, process_directory=str(directory),
                                    process_sha256=sha(inputs.bind(receipt_path)), receipt=receipt))
        save()
        need(clean(receipt), "complete unchanged-supervisor stage: " + name)
        print(json.dumps(dict(stage=name, state="completed", exit_code=receipt["exit_code"])), flush=True)

    failed = False
    try:
        save()
        sys.path.insert(0, str(repository / "tests"))
        qualifier_path = repository / "tests/qualify_current_runtime.py"
        qualifier = load(qualifier_path, inputs.bind(qualifier_path, "ec3554a5bfcbeb0269083c9851390a0c682773651d242ba21f26420576be2c9d"),
                         "current35_unchanged_full_group_coordinator")
        admission_raw = inputs.bind(repository / "tests/current_runtime_admission.py",
                                    "d644fd4aae67a3f5cbd2980ac19eb85d7320a04f5c7dd6dc2de0826a8bbbea87")
        entry_raw = inputs.bind(repository / "tests/current_runtime35.py",
                               "87f4572e795e688ac18804a9622bfee271a2af3e50e05efd77a5e051a9415b03")
        need(qualifier.SUITE_TIMEOUT_SECONDS["current35"] == 1800, "exact original current35 group deadline")
        command = qualifier.runner_command("current35", build, profile["build_sha256"], native,
                                           None, inputs, args.torch_python.absolute())
        expected = [*core, str(repository / "tests/current_runtime35.py"),
                    "--build-directory", str(build), "--expected-build-sha256", profile["build_sha256"],
                    "--torch-python", str(args.torch_python.absolute()), "--output", str(native)]
        need(command == expected, "unchanged complete original current35 argv")
        stage("oracle-loader-preparation", core + [str(HERE / "source_loader.py"),
              "--candidate", str(repository), "--build-directory", str(build),
              "--expected-build-sha256", profile["build_sha256"], "--output", str(output / "loader-only")], 730)
        loader = json.loads(inputs.bind(output / "loader-only" / "pure-loader-audit.json"))
        need(loader["status"] == "PASS_COMPLETE_ORIGINAL_ORACLE_LOADER_ONLY" and loader["audit"] == dict(
             process_attempts=0, Torch_import_attempts=0) and loader["expected_cases"] == 35,
             "whole original35 loader and exact six fixed sources without native or Torch")
        stage("complete-current35", command, qualifier.SUITE_TIMEOUT_SECONDS["current35"])
        raw = inputs.bind(native / "report.json")
        result["qualification_sha256"] = sha(raw)
        value = json.loads(raw)
        result["census"] = qualifier.qualify_current35(value, profile["build_sha256"], native, inputs)
        need(result["census"] == dict(cases=35, frames=6344, compared_values=2590274,
                                      positive_controls=4, negative_controls=18, actual_Torch_reference=True,
                                      preserved_explicit_state_version_differences=283), "entire original35 case census unchanged")
        need(copier.catalog(repository) == assembly["derived_files"] and
             {rel: copier.identity(repository / rel) for rel in assembly["derived_files"]} == candidate_physical,
             "whole candidate bytes/modes/physical identities unchanged after actual35")
        (output / "complete-candidate-physical-inputs.json").write_text(json.dumps(
            dict(files=candidate_physical,whole_bytes_and_modes=assembly["derived_files"],
                 every_original_candidate_input_unchanged=True), sort_keys=True, indent=2) + "\n")
        runtime.bind_actual_build(build, inputs)
        inputs.recheck()
        result["status"] = "PASS_ACTUAL_CURRENT35_COMPLETE_ORACLE_ASSEMBLY"
    except BaseException:
        failed = True
        result.update(status="FAIL_ACTUAL_CURRENT35_ASSEMBLY_CHAIN", error=traceback.format_exc())
        qualification = native / "report.json"
        if qualification.is_file():
            try:
                raw = inputs.bind(qualification)
                partial = json.loads(raw)
                result["qualification_sha256"] = sha(raw)
                result["failed_qualification_diagnostics"] = {
                    key: partial.get(key) for key in (
                        "status", "cases", "frames", "compared_values",
                        "all_inputs_unchanged", "input_recheck_errors", "failures")
                }
            except Exception:
                result["failed_qualification_read_error"] = traceback.format_exc()
    finally:
        result["inputs"] = inputs.records
        save()
        print(json.dumps(dict(status=result["status"], stages=len(result["stages"]),
                              qualification_sha256=result.get("qualification_sha256"))), flush=True)
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
