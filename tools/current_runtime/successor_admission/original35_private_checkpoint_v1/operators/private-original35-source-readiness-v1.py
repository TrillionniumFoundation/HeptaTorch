#!/usr/bin/env python3
"""Run every mandatory original35/F64 source gate in the actual private1009 pool."""
import argparse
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
OUT = POOL / "original35-source-readiness-v1"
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
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--expected-private-readback-sha256", required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated complete gate coordinator")
    need(not OUT.exists(), "new durable complete rerun output")
    OUT.mkdir()
    common_raw = (HERE / "profile.py").read_bytes()
    need(sha(common_raw) == PINS["profile.py"], "unchanged full physical input reader")
    common = load(HERE / "profile.py", common_raw, "rerun_complete_input_custody")
    inputs = common.Inputs()
    inputs.bind(Path(__file__).resolve())
    private_readback_path = T / "isolated-oracle-four-pool-readback-v1/report.json"
    private_raw = inputs.bind(private_readback_path, args.expected_private_readback_sha256)
    private_proof = json.loads(private_raw)
    need(private_proof["status"] == "PASS_PRIVATE_POOLS_ALL_BYTES_AND_INODES_DISJOINT"
         and private_proof["all_original_private_bytes_modes_and_entity_censuses_replayed"] is True
         and private_proof["all_private_regular_file_inode_sets_pairwise_disjoint"] is True
         and len(private_proof["pools"]) == 4,
         "actual complete four-pool physical source and reference-input separation")
    private_rows = [row for row in private_proof["pools"] if row["path"] == str(POOL)]
    need(len(private_rows) == 1 and private_rows[0]["functions"] == 1009
         and private_rows[0]["source_sha256"] == "5bdff662d4e4b77d360f67c8e634d1c09430b42748c1a18924e31a21bb3acec7",
         "this exact actual private1009 source pool")
    private_admission = inputs.bind(POOL / "profile-admission/admission.json",
        "3ec2931a5c04235fc51576ed3f44b50659b5e11701bfaa353c75feca99099346")
    need(sha(private_admission) == private_rows[0]["admission"]["sha256"],
         "full private two-cold common admission equals the physical separation proof")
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
    result = dict(schema="heptatorch.successor.private-original35-source-readiness.v1",
        status="RUNNING", prepared=str(PREPARED), source_sha256=preparation["source_sha256"],
        native_sha256=preparation["native_sha256"], stages=[], original_groups=35,
        original_cases=16365, additional_f64_cases=1124, additional_f64_sessions=1175,
        private_pool=str(POOL), private_pool_readback_sha256=sha(private_raw),
        numerical_execution_performed=False, historical_numerical_qualification_transferred=False,
        full_pytorch_rewrite_complete=False)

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
            "--prepared", str(PREPARED), "--output", str(POOL / "preflight-light-v1.json")],
            1800, REPO)
        stage("strict-reference-input-materialization", [
            str(TORCH), "-I", "-B", str(HERE / "prepare_reference.py"),
            "--source-repository", str(ROOT), "--candidate", str(REPO),
            "--oracle-lock", str(LOCK), "--output", str(POOL / "reference-preparation-v1.json")],
            43200, ROOT)
        stage("complete-original33-source-preflight", base + [
            str(REPO / "tools/current_runtime/successor_admission/preflight_original.py"),
            "--output", str(POOL / "preflight-full-v1")], 3600, REPO)
        source_gate = POOL / "preflight-full-v1/report.json"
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
        inputs.recheck()
        result["status"] = "PASS_PRIVATE_ORIGINAL35_COMPLETE_SOURCE_READINESS_ONLY"
    except BaseException:
        failed = True
        result.update(status="FAIL_PRIVATE_ORIGINAL35_SOURCE_READINESS", error=traceback.format_exc())
    finally:
        result["inputs"] = inputs.records
        save()
        print(json.dumps(dict(status=result["status"], completed_stages=len(result["stages"]))), flush=True)
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
