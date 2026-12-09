#!/usr/bin/env python3
"""Run complete fresh F64 and original35 after proven private-source readiness."""
import hashlib
import json
from pathlib import Path
import sys
import time
import traceback
import types

T = Path("/home/qq/heptatorch-work/20261209-4aeb")
POOL = T / "isolated-original35-1009-v1"
ROOT = POOL / "HeptaTorch"
HERE = ROOT / "tools/current_runtime/successor_admission"
PREPARED = POOL / "original35-prepared-v1"
REPO = PREPARED / "candidate"
OUT = POOL / "original35-numeric-chain-v1"
TORCH = POOL / "oracle/bin/python"
LOCK = POOL / "strict-oracle.lock"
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
    result = dict(schema="heptatorch.successor.private-original35-complete-numeric-chain.v1",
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
        readiness_path = POOL / "original35-source-readiness-v1/report.json"
        readiness_raw = inputs.bind(readiness_path, "8c0248ea542e918a7421dc3c559a05b66c4363c5a32abe313545b6c540704033")
        readiness = json.loads(readiness_raw)
        need(readiness["status"] == "PASS_PRIVATE_ORIGINAL35_COMPLETE_SOURCE_READINESS_ONLY"
             and readiness["numerical_execution_performed"] is False
             and readiness["prepared"] == str(PREPARED)
             and readiness["private_pool"] == str(POOL)
             and readiness["source_sha256"] == preparation["source_sha256"]
             and readiness["native_sha256"] == preparation["native_sha256"]
             and [x["name"] for x in readiness["stages"]] == [
                 "light-source-preflight", "strict-reference-input-materialization",
                 "complete-original33-source-preflight"]
             and all(runner.clean(x["receipt"]) for x in readiness["stages"]),
             "actual private preparation and all three complete source-stage receipts")
        for path, expected in readiness["inputs"].items():
            current = inputs.bind(Path(path), expected["sha256"])
            need(len(current) == expected["bytes"]
                 and inputs.records[path]["mode"] == expected["mode"],
                 "all complete private readiness input bytes and modes")
        for item in readiness["stages"]:
            actual = json.loads(inputs.bind(Path(item["directory"]) / "process.json", item["process_sha256"]))
            need(actual == item["receipt"], "complete actual source-stage process receipts")
        proof_path = T / "original35-private-replacement-v1/quiescence.json"
        proof_raw = inputs.bind(proof_path, "dd279864bd4221a5eb8e991e2c096f960865d85449748ac7984bc91527ea5bb4")
        proof = json.loads(proof_raw)
        control_raw = inputs.bind(proof_path.parent / "cancel-control.json",
                                  "9c1fb2a9fb3a4cc3b68ab4e2bdc20eef22e5d3eb098308b65c12bb2ac069bed4")
        control = json.loads(control_raw)
        need(proof["status"] == "PASS_CANCELLED_SOURCE_ONLY_WAITER_AND_ALL_OLD_PROCESS_IDENTITIES_QUIESCENT"
             and proof["old_job_id"] == control["terminal"]["job_id"] == "1a25af1b79b-e37d-2314b"
             and proof["cancel_control_sha256"] == sha(control_raw)
             and proof["private_source_readiness_report_sha256"] == sha(readiness_raw)
             and proof["all_old_process_identities_not_live"] is True
             and proof["old_reference_waiter_removed"] is True
             and proof["old_numerical_case_execution_started"] is False
             and proof["old_run_numerically_qualified"] is False
             and proof["new_numeric_execution_performed"] is False
             and control["terminal"]["state"] == "cancelled"
             and control["terminal"]["cancelled"] is True
             and control["terminal"]["exit_code"] == -15
             and control["terminal"]["output_complete"] is True
             and control["terminal"]["output_durable"] is True,
             "actual owned old waiter cancellation and whole process-identity quiescence")
        for old in proof["old_process_identities"]:
            need(old["original_identity_live"] is False, "old identity was quiescent")
            path = Path("/proc") / str(old["pid"]) / "stat"
            try:
                fields = path.read_text().rsplit(")", 1)[1].split()
                need(int(fields[19]) != old["original_start_ticks"] or fields[0] in ("Z", "X"),
                     "old exact process identity remains quiescent")
            except FileNotFoundError:
                pass
        result.update(private_pool=str(POOL), torch_python=str(TORCH), oracle_lock=str(LOCK),
            source_readiness_sha256=sha(readiness_raw), old_waiter_quiescence_sha256=sha(proof_raw),
            old_run_numerical_qualification_transferred=False)
        source_gate = POOL / "preflight-full-v1/report.json"
        source_raw = inputs.bind(source_gate, "dc78c6d2f7eb21471aae3e4457a8ea8646a20b0d4fafc58896c0c222c43514ce")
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
        f64_directory = POOL / "F64-v1"
        stage("complete-F64-1124-and-1175-physical-replay", base + [
            str(HERE / "run_f64.py"), "--prepared", str(PREPARED), "--source-gate", str(source_gate),
            "--expected-source-gate-sha256", sha(source_raw), "--torch-python", str(TORCH),
            "--oracle-lock", str(LOCK), "--output", str(f64_directory)], 43200, ROOT)
        f64_raw = inputs.bind(f64_directory / "report.json")
        need(json.loads(f64_raw)["status"] == "PASS_ACTUAL_ORIGINAL_F64_VIEW_AND_COMPLETE_PHYSICAL_REPLAY",
             "fresh complete F64 production and raw replay actually passed")
        result["f64_execution_sha256"] = sha(f64_raw)
        actual35 = POOL / "original35-execution-v1"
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
    raise SystemExit(main())
