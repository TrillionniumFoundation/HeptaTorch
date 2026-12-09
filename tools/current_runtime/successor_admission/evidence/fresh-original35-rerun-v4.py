#!/usr/bin/env python3
"""Run the complete prepared source gates, fresh F64, and all original35 groups."""
import hashlib
import json
from pathlib import Path
import sys
import time
import traceback
import types

T = Path("/home/qq/heptatorch-work/20261209-4aeb")
ROOT = T / "HeptaTorch"
HERE = ROOT / "tools/current_runtime/successor_admission"
PREPARED = T / "successor-original35-prepared-v9"
REPO = PREPARED / "candidate"
OUT = T / "successor-original35-rerun-v4"
TORCH = Path("/home/qq/heptatorch-cbbf7222-20261208/strict-oracle-v1/bin/python")
LOCK = T / "strict-oracle.lock"
PINS = {
    "profile.py":"6f29b2e1b1764748808d56d115bdda10782aff5040343f006468ae23f8d1cc55",
    "preflight.py":"1141b952816048d3ad6e3e758e08dc5e4ef4969040a4284f06b019307cb48364",
    "prepare_reference.py":"4142a0e5394c0d4004d19e173dd46b4732c8e4d634f42d390b66bcc5808e2a32",
    "run_f64.py":"36ac8b582f9f361060e2506c15fa643538b37de70d2722625a9b7da8612dc4c5",
    "run_original35_scoped.py":"8abe2f2e7bc1fc03dee634128d2a8a3bad754758ce9270521f1ddb7303a398d1",
    "prepare_portable_census_v3.py":"fe6d49f3ec5c8aef0282e3d44aaaf385ba2baf33d42e3a0dd37434678b953a29",
    "coordinator_sources_v3.py":"c83acc6a1d84673e67a89bd514fcaec342668e68c96baf76e7da4bcd4df1b452",
    "spatial_census.py":"3e44d3119ceb49ffa6447cd34264849ae7ed7e6007f633aff46afa93cf53c3f4",
}
SUPERVISOR = "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise ValueError("fresh complete original35 rerun: " + message)


def load(path, raw, role):
    module = types.ModuleType(role)
    module.__file__ = str(path)
    sys.modules[role] = module
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated complete gate coordinator")
    need(not OUT.exists(), "new durable complete rerun output")
    OUT.mkdir()
    common_raw = (HERE / "profile.py").read_bytes()
    need(sha(common_raw) == PINS["profile.py"], "unchanged full physical input reader")
    common = load(HERE / "profile.py", common_raw, "rerun_complete_input_custody")
    inputs = common.Inputs()
    inputs.bind(Path(__file__).resolve())
    for name, digest in PINS.items():
        inputs.bind(HERE / name, digest)
    preparation = json.loads(inputs.bind(PREPARED / "preparation.json"))
    need(preparation["status"] == "PREPARED_ALL206_SOURCE_INVERSES_ONLY"
         and preparation["functions"] == 1009 and preparation["units"] == 21
         and preparation["original_groups"] == 35 and preparation["original_cases"] == 16365
         and preparation["additional_f64_cases"] == 1124 and preparation["additional_f64_sessions"] == 1175
         and preparation["fixed_validation_files"] == 2829
         and preparation["fixed_validation_bytes"] == 708963896
         and preparation["resource_attempt_count_fixed"] is False
         and preparation["source_sha256"] == "5bdff662d4e4b77d360f67c8e634d1c09430b42748c1a18924e31a21bb3acec7"
         and preparation["native_sha256"] == "5e8d7b44f4d7599c2c25ef60edde94ea4aec1042580a392be5e0c2ba132added",
         "complete fresh actual1009 source, physical pair, fixed inputs and unchanged denominators")
    coordination = json.loads(inputs.bind(PREPARED / "coordinator-source-derivations.json", preparation["coordinator_source_derivations_sha256"]))
    need(coordination["native_build_reader_profile_identity_unchanged"] is True
         and coordination["native_build_reader_sha256"] == sha(inputs.bind(REPO / "tools/current_runtime/qualification.py"))
         and coordination["derived_coordinator_sha256"] == sha(inputs.bind(REPO / "tests/qualify_current_runtime.py"))
         and coordination["native_build_reader_sha256"] != coordination["derived_coordinator_sha256"],
         "distinct complete native-reader and coordinator source identities")
    supervisor_path = REPO / "tests/current_runtime_process.py"
    supervisor = load(supervisor_path, inputs.bind(supervisor_path, SUPERVISOR), "rerun_original_process_supervisor")
    runner = load(HERE / "run_original35_scoped.py",
                  inputs.bind(HERE / "run_original35_scoped.py", PINS["run_original35_scoped.py"]),
                  "rerun_unchanged_original35_final_verifier")
    base = [sys.executable, "-I", "-S", "-B"]
    result = dict(schema="heptatorch.successor.complete-original35-fresh-rerun.v1",
        status="RUNNING", prepared=str(PREPARED), source_sha256=preparation["source_sha256"],
        native_sha256=preparation["native_sha256"], stages=[], original_groups=35,
        original_cases=16365, additional_f64_cases=1124, additional_f64_sessions=1175,
        historical_numerical_qualification_transferred=False, full_pytorch_rewrite_complete=False)

    def save():
        (OUT / "report.json").write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")

    def stage(name, argv, timeout, cwd):
        directory = OUT / name
        directory.mkdir()
        print(json.dumps(dict(stage=name, state="starting", argv=argv)), flush=True)
        receipt = supervisor.execute(argv, directory, timeout, cwd=cwd, mirror_stderr=False)
        path = directory / "process.json"
        with path.open("x") as stream:
            stream.write(json.dumps(receipt, sort_keys=True, indent=2) + "\n")
        result["stages"].append(dict(name=name, argv=argv, receipt=receipt,
            process_sha256=sha(inputs.bind(path)), directory=str(directory)))
        save()
        need(runner.clean(receipt), "complete original supervisor receipt: " + name)
        print(json.dumps(dict(stage=name, state="completed", exit_code=receipt["exit_code"])), flush=True)

    failed = False
    try:
        save()
        stage("light-source-preflight", base + [str(HERE / "preflight.py"),
            "--prepared", str(PREPARED), "--output", str(T / "successor-original35-preflight-light-v9.json")],
            1800, REPO)
        stage("strict-reference-input-materialization", [
            str(TORCH), "-I", "-B", str(HERE / "prepare_reference.py"),
            "--source-repository", str(ROOT), "--candidate", str(REPO),
            "--oracle-lock", str(LOCK), "--output", str(T / "successor-reference-preparation-v9.json")],
            43200, ROOT)
        stage("complete-original33-source-preflight", base + [
            str(REPO / "tools/current_runtime/successor_admission/preflight_original.py"),
            "--output", str(T / "successor-original35-preflight-full-v9")], 3600, REPO)
        source_gate = T / "successor-original35-preflight-full-v9/report.json"
        source_raw = inputs.bind(source_gate)
        source = json.loads(source_raw)
        need(source["status"] == "PASS_SOURCE_ADMISSION_ONLY" and len(source["stages"]) == 33 and not source["failures"],
             "all complete original source gates")
        result["source_gate_sha256"] = sha(source_raw)
        controls_path = T / "successor-spatial-census-controls-v2/report.json"
        controls_raw = inputs.bind(controls_path, "9d5bdc0cf863d8c9e24305688be65effbb20babcdc802464647931a83f31682d")
        controls = json.loads(controls_raw)
        need(controls["status"] == "PASS_COMPLETE_SPATIAL_CENSUS_AND_RAW_CONTROLS"
             and controls["controls"] == controls["rejected"] == 45
             and controls["cases"] == 344 and controls["native_sessions"] == 347
             and controls["full_original_raw_physical_replay"] is True
             and controls["original_reference_custody_replayed"] is True
             and controls["resource_attempt_count_fixed"] is False
             and controls["native_executed"] is False and controls["Torch_executed"] is False,
             "actual complete spatial physical replay and corruption controls before numerical rerun")
        result["spatial_census_controls_sha256"] = sha(controls_raw)
        save()
        f64_directory = T / "successor-original-F64-v4"
        stage("complete-F64-1124-and-1175-physical-replay", base + [
            str(HERE / "run_f64.py"), "--prepared", str(PREPARED), "--source-gate", str(source_gate),
            "--expected-source-gate-sha256", sha(source_raw), "--torch-python", str(TORCH),
            "--oracle-lock", str(LOCK), "--output", str(f64_directory)], 43200, ROOT)
        f64_raw = inputs.bind(f64_directory / "report.json")
        need(json.loads(f64_raw)["status"] == "PASS_ACTUAL_ORIGINAL_F64_VIEW_AND_COMPLETE_PHYSICAL_REPLAY",
             "fresh complete F64 production and raw replay actually passed")
        result["f64_execution_sha256"] = sha(f64_raw)
        actual35 = T / "successor-original35-execution-v4"
        stage("all-original35-16365-cases", base + [
            str(HERE / "run_original35_scoped.py"),
            "--prepared", str(PREPARED), "--source-gate", str(source_gate),
            "--expected-source-gate-sha256", sha(source_raw),
            "--f64-execution-report", str(f64_directory / "report.json"),
            "--expected-f64-execution-sha256", sha(f64_raw),
            "--tool-build", str(T / "successor-original35-entropy-tools-v1"),
            "--expected-tool-build-sha256", "9e6bbc97e6358d54e4e9e860bb9952e0379555cc10c4509deb93443f885e9208",
            "--stack-build", "/home/qq/heptatorch-cbbf7222-20261208/generator-prerequisites-v1/stack-build",
            "--torch-python", str(TORCH), "--oracle-lock", str(LOCK),
            "--output", str(actual35)], 57600, ROOT)
        raw = inputs.bind(actual35 / "report.json")
        need(json.loads(raw)["status"] == "PASS_ACTUAL_ORIGINAL35_COMPLETE_PHYSICAL_QUALIFICATION",
             "all original groups, complete case denominator and mandatory F64 actually passed")
        result["original35_execution_sha256"] = sha(raw)
        inputs.recheck()
        result["status"] = "PASS_ACTUAL_FRESH_ORIGINAL35_AND_F64_COMPLETE"
    except BaseException:
        failed = True
        result.update(status="FAIL_ACTUAL_FRESH_COMPLETE_ORIGINAL35_CHAIN", error=traceback.format_exc())
    finally:
        result["inputs"] = inputs.records
        save()
        print(json.dumps(dict(status=result["status"], completed_stages=len(result["stages"]))), flush=True)
    return 1 if failed else 0


if __name__ == "__main__":
    import subprocess
    command = [sys.executable, "-I", "-S", "-B", str(HERE / "prepare_portable_census_v3.py"),
        "--admission", str(T / "successor-original35-admission-v1/admission.json"),
        "--expected-admission-sha256", "104a965ec0969b12fc7b6c47d554468116a3db222bb203aeacfba8591af9d869",
        "--validation-source", str(T / "fixed-validation-inputs-v1"), "--output", str(PREPARED)]
    print(json.dumps(dict(stage="complete-source-and-fixed-fixture-preparation", argv=command)), flush=True)
    code = subprocess.run(command, cwd=ROOT).returncode
    if code:
        raise SystemExit(code)
    raise SystemExit(main())
