#!/usr/bin/env python3
"""Run all32 matrices plus mandatory216,582,140 supplemental gates on one cold image."""
import argparse
from contextlib import nullcontext
import fcntl
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import time
import traceback

HERE = Path(__file__).resolve().parent
RUNTIME = HERE.parent
REPOSITORY = RUNTIME.parents[1]
EXPECTED_CASES = 9672
GENERIC_QUALIFIER_SHA256 = "5fd7d8a662cdc2529810b1f072832710a1a14b9cd468cd6ae1895b893775f92e"
OWNER_QUALIFIER_SHA256 = "b2b13f9ebfc3dbf842f3c824b108d8772f371454361805ef3331d396a7e4c095"
EXPECTED_METRICS = {'view_backward_cases': 732, 'direct_leaf_cases': 8320, 'backward_cases': 4730, 'backward_attempts': 4730, 'forward_refusals': 996, 'backward_refusals': 0, 'retained_view_gradient_cases': 732, 'slope_direct_cases': 7584, 'slope_view_cases': 384, 'slope_words': 48, 'geometry_count': 101, 'resource_controls': 8, 'predecessor_refusals': 8}
EXPECTED_CONTROLS = {'preserved-round-opcode27': 4, 'preserved-leaky-selector65537': 2, 'preserved-fixed-activations': 4, 'preserved-parameterized-hardtanh': 4, 'request-local-slope-word': 2, 'forward-error-atomic-rollback': 6, 'saved-version': 4, 'retained-input-and-strided-seeds': 4, 'fanout-owned-contributions': 1, 'composed-and-mutated-output': 2, 'unsupported-dtype': 20, 'noncanonical-operation-word': 4, 'stale-handle': 4, 'actual-allocation-refusal': 8, 'predecessor-refusal': 8, 'predecessor-terminal': 1}


def need(ok, message):
    if not ok:
        raise ValueError(message)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def load(name):
    path = HERE / (name + ".py")
    spec = importlib.util.spec_from_file_location("leaky_integration_" + name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def save(path, value):
    temporary = path.with_name(path.name + ".pending")
    try:
        with temporary.open("x") as stream:
            stream.write(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
    except BaseException:
        temporary.unlink(missing_ok=True)
        raise


def run(args):
    need(isinstance(EXPECTED_CASES, int) and EXPECTED_CASES > 0
         and EXPECTED_METRICS and EXPECTED_CONTROLS,
         "the complete parameterized LeakyReLU observer inventory must be finalized before execution")
    projection = load("project")
    watched = projection.input_inventory()
    need(args.strict_oracle_python.is_file(), "the existing strict pinned Torch interpreter is required")
    need(args.oracle_lock is not None, "one shared outer oracle lock is required")
    strict_oracle_binary = args.strict_oracle_python.resolve(strict=True)
    watched[str(strict_oracle_binary)] = sha(strict_oracle_binary)
    need(sha(RUNTIME / "strided_view_grad_accumulation/qualify.py") == GENERIC_QUALIFIER_SHA256
         and sha(RUNTIME / "half_view_owner_audit/geometry_v2/qualify.py") == OWNER_QUALIFIER_SHA256,
         "the unchanged complete582 and140 observers are required")
    report = {"schema": "heptatorch.parameterized-leaky-relu-integration.v1", "status": "RUNNING",
              "phase": "inherited31", "functions": projection.FUNCTIONS,
              "full_candidate_qualified": False, "suites": [], "additional_qualifications": [], "processes": [],
              "source_inputs": watched, "canonical_credit": False,
              "full_pytorch_rewrite_complete": False}
    save(args.output / "run.json", report)
    original = load("inherited31").run(args)
    need(original["status"] == "SCOPED_PASS" and original["full_candidate_qualified"]
         and original["all_suites_same_image"] and len(original["suites"]) == 31
         and original["functions"] == projection.FUNCTIONS,
         "all31 inherited matrices must actually pass on the complete new image")
    inherited_path = args.output / "inherited31.json"
    inherited_sha = sha(inherited_path)
    first, second = [args.output / name / "native" for name in ("first", "second")]
    builds = [json.loads((directory / "build.json").read_bytes()) for directory in (first, second)]
    need(all(b["functions"] == projection.FUNCTIONS and len(b["units"]) == 17
             and b["status"] == "PASS_NATIVE_BUILD_ONLY" for b in builds),
         "both complete native builds are required")
    need(builds[0]["units"] == builds[1]["units"]
         and builds[0]["source_sha256"] == builds[1]["source_sha256"] == original["source_sha256"]
         and builds[0]["native_sha256"] == builds[1]["native_sha256"] == original["native_sha256"],
         "all object, source and ELF identities must match")
    report.update(phase="parameterized-leaky-relu-f32", suites=original["suites"],
                  inherited31_report_sha256=inherited_sha, units=17,
                  source_sha256=original["source_sha256"], native_sha256=original["native_sha256"],
                  two_cold_builds_identical=True)
    save(args.output / "run.json", report)
    environment = dict(os.environ, ATEN_CPU_CAPABILITY="avx2", OMP_NUM_THREADS="1",
                       MKL_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")

    def stage(name, command, oracle=False):
        argv = [str(item) for item in command]
        stdout, stderr = [args.output / "logs" / (name + suffix) for suffix in (".stdout", ".stderr")]
        print(json.dumps({"stage": name, "status": "RUNNING"}), flush=True)
        started, timed_out = time.monotonic(), False
        lock = args.oracle_lock.open("a+b") if oracle and args.oracle_lock else nullcontext()
        with lock as held:
            if held is not None:
                fcntl.flock(held.fileno(), fcntl.LOCK_EX)
            with stdout.open("xb") as out, stderr.open("xb") as err:
                child = subprocess.Popen(argv, cwd=REPOSITORY, env=environment, stdout=out,
                                         stderr=err, start_new_session=True)
                try:
                    timeout_seconds = 3600 if name == "observe-parameterized-leaky-relu-f32" else 1800
                    child.wait(timeout=timeout_seconds)
                except subprocess.TimeoutExpired:
                    timed_out = True
                    os.killpg(child.pid, signal.SIGTERM)
                    try:
                        child.wait(timeout=5)
                    except subprocess.TimeoutExpired:
                        os.killpg(child.pid, signal.SIGKILL)
                        child.wait()
        row = {"name": name, "argv": argv, "exit_code": child.returncode,
               "oracle_lock_used": bool(oracle and args.oracle_lock),
               "timed_out": timed_out, "timeout_seconds": timeout_seconds, "seconds": time.monotonic() - started,
               "stdout_EOF": True, "stderr_EOF": True,
               "stdout_sha256": sha(stdout), "stderr_sha256": sha(stderr)}
        save(args.output / "logs" / (name + ".process.json"), row)
        report["processes"].append(row)
        save(args.output / "run.json", report)
        need(child.returncode == 0 and not timed_out,
             "parameterized LeakyReLU integration stage failed: " + name + "\n" + stderr.read_text()[-8000:])

    core = [sys.executable, "-I", "-S", "-B"]
    parent = args.prepared_runtime / "candidate/aggregate.hepta"
    predecessor = args.output / "leaky-predecessor927"
    stage("leaky-predecessor-project", [*core, RUNTIME / "parameterized_hardtanh_f32/project.py",
          "--parent-source", parent, "--output", predecessor])
    stage("leaky-predecessor-build", [*core, RUNTIME / "build.py", "--manifest", predecessor / "source/manifest.json",
          "--source-root", predecessor / "source", "--compiler", args.prepared_runtime / "inputs/stack-module-compiler",
          "--linker", args.prepared_runtime / "inputs/generator-session-linker", "--output", predecessor / "native"])
    output = args.observer_output / "observers/parameterized-leaky-relu-f32"
    stage("observe-parameterized-leaky-relu-f32", [args.oracle_python, "-I", "-B",
          HERE / "leaky_replay.py", "--repository", REPOSITORY,
          "--parent-source", parent, "--build", first, "--second-build", second,
          "--predecessor-build", predecessor / "native", "--install-report", args.install_report,
          "--output", output], oracle=True)
    result_path = output / "report.json"
    result = json.loads(result_path.read_bytes())
    need(result["status"] == "PASS" and result["cases"] == EXPECTED_CASES
         and all(result.get(key) == value for key, value in EXPECTED_METRICS.items())
         and result["source_sha256"] == report["source_sha256"]
         and result["native_sha256"] == report["native_sha256"]
         and result["native_executed"] and result["pytorch_executed"] and result["all_inputs_unchanged"],
         "the complete parameterized LeakyReLU matrix must pass on the shared new image")
    need(len(result["oracle_checks"]) == 11 and all(v is True for v in result["oracle_checks"].values()),
         "all eleven locked oracle identity checks are required")
    control_counts = {}
    for row in result["controls"]:
        control_counts[row["name"]] = control_counts.get(row["name"], 0) + 1
    need(control_counts == EXPECTED_CONTROLS and result["control_counts"] == EXPECTED_CONTROLS,
         "all fixed parameterized LeakyReLU protocol, preserved-operation, ownership and allocation controls are required")
    report["suites"].append({"suite": "parameterized-leaky-relu-f32", "status": "SCOPED_PASS",
                            "cases": result["cases"], "source_sha256": report["source_sha256"],
                            "native_sha256": report["native_sha256"], "report_sha256": sha(result_path)})
    broadcast_output = args.observer_output / "observers/parameterized-leaky-broadcast-phase"
    stage("observe-parameterized-leaky-broadcast-phase", [args.oracle_python, "-I", "-B",
          HERE / "broadcast_replay.py", "--repository", REPOSITORY,
          "--parent-source", parent, "--build", first, "--second-build", second,
          "--install-report", args.install_report, "--output", broadcast_output], oracle=True)
    broadcast_path = broadcast_output / "report.json"
    broadcast = json.loads(broadcast_path.read_bytes())
    need(broadcast["schema"] == "heptatorch.parameterized-leaky-relu-broadcast-qualification.v1"
         and broadcast["status"] == "PASS" and broadcast["cases"] == 216
         and broadcast["backward_cases"] == 216 and broadcast["retained_gradient_cases"] == 216
         and broadcast["expected_frames"] == 1080
         and broadcast["standard_component_cases_replaced"] is False
         and broadcast["source_sha256"] == report["source_sha256"]
         and broadcast["native_sha256"] == report["native_sha256"]
         and broadcast["native_executed"] is True and broadcast["pytorch_executed"] is True
         and broadcast["all_inputs_unchanged"] is True,
         "the separate complete216-case broadcast witness must pass on the shared image")
    need(set(broadcast["oracle_checks"]) == set(result["oracle_checks"])
         and len(broadcast["oracle_checks"]) == 11
         and all(value is True for value in broadcast["oracle_checks"].values()),
         "all eleven locked reference checks are required for the broadcast witness")
    need(broadcast["cases_sha256"] == sha(broadcast_output / "cases.json")
         and broadcast["expected_index_sha256"] == sha(broadcast_output / "expected/index.json")
         and all(sha(Path(path)) == digest for path, digest in broadcast["source_inputs"].items()),
         "the complete broadcast cases, expected frames and source inputs must remain unchanged")
    report["additional_qualifications"].append({
        "name": "parameterized-leaky-broadcast-phase", "status": "PASS", "cases": 216,
        "backward_cases": 216, "retained_gradient_cases": 216, "expected_frames": 1080,
        "report_sha256": sha(broadcast_path), "source_sha256": report["source_sha256"],
        "native_sha256": report["native_sha256"], "standard_component_cases_replaced": False})
    generic_output = args.observer_output / "observers/strided-view-grad-accumulation"
    stage("observe-strided-view-grad-accumulation", [args.oracle_python, "-I", "-B",
          HERE / "generic_replay.py", "--repository", REPOSITORY,
          "--parent-source", parent, "--build", first, "--second-build", second,
          "--install-report", args.install_report, "--output", generic_output], oracle=True)
    generic_path = generic_output / "report.json"
    generic = json.loads(generic_path.read_bytes())
    need(generic["schema"] == "heptatorch.strided-view-gradient-qualification.v1"
         and generic["status"] == "PASS"
         and generic["cases"] == generic["backward_cases"] == generic["retained_gradient_cases"] == 582
         and generic["expected_frames"] == 4074
         and generic["source_sha256"] == report["source_sha256"]
         and generic["native_sha256"] == report["native_sha256"]
         and generic["native_executed"] is True and generic["pytorch_executed"] is True
         and generic["all_inputs_unchanged"] is True
         and generic["new_leaky_relu_operator_used"] is False,
         "the unchanged complete582 direct-view-gradient matrix must pass on the shared image")
    need(set(generic["oracle_checks"]) == set(result["oracle_checks"])
         and all(value is True for value in generic["oracle_checks"].values())
         and generic["oracle"] == {"version": "2.15.0+cpu",
             "git": "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e", "cpu": "AVX2", "threads": 1},
         "all eleven checks and the exact AVX2 reference are required for generic gradients")
    need(generic["matrix_sha256"] == sha(generic_output / "matrix.json")
         and generic["cases_sha256"] == sha(generic_output / "cases.json")
         and generic["frames_index_sha256"] == sha(generic_output / "frames/index.json")
         and len(json.loads((generic_output / "matrix.json").read_bytes())) == 582
         and len(json.loads((generic_output / "cases.json").read_bytes())) == 582
         and len(json.loads((generic_output / "frames/index.json").read_bytes())) == 4074
         and all(sha(Path(path)) == digest for path, digest in generic["source_inputs"].items()),
         "all generic cases, frame indices and actual source inputs must remain unchanged")
    need(generic["terminal_counts"]["valid_descriptors"] == 0
         and all(generic["terminal_counts"]["live_objects"][index] == 0 for index in (0, 2, 3, 6)),
         "the generic gate must release every public tensor and owned gradient")
    generic_overlay = json.loads((generic_output / "source-admission-overlay.json").read_bytes())
    need(generic_overlay["original_qualifier_sha256"] == GENERIC_QUALIFIER_SHA256
         and generic_overlay["original_qualifier_bytes_unchanged"] is True
         and generic_overlay["existing_run_callback_api_preserved"] is True
         and generic_overlay["only_existing_source_admission_callback_supplied"] is True
         and generic_overlay["comparison_predicates_replaced"] is False,
         "only the original generic observer's existing source-admission callback may change")
    report["additional_qualifications"].append({
        "name": "strided-view-grad-accumulation", "status": "PASS", "cases": 582,
        "backward_cases": 582, "retained_gradient_cases": 582, "expected_frames": 4074,
        "original326_preserved": True, "appended_cases": [144, 16, 96],
        "original_qualifier_sha256": GENERIC_QUALIFIER_SHA256,
        "report_sha256": sha(generic_path), "source_sha256": report["source_sha256"],
        "native_sha256": report["native_sha256"], "standard_component_cases_replaced": False})
    owner_parent = args.output / "owner-parent-source.hepta"
    owner_parent_raw = projection.view_gradient_fix().apply_extension(
        projection.component().project(parent.read_bytes()))
    with owner_parent.open("xb") as stream:
        stream.write(owner_parent_raw)
    owner_parent_sha = hashlib.sha256(owner_parent_raw).hexdigest()
    need(owner_parent_sha == projection.verify(parent.read_bytes(),
         (first / "runtime.hepta").read_bytes())["gradient_fixed_source_sha256"],
         "the actual owner parent must be the LeakyReLU plus generic-gradient intermediate source")
    owner_output = args.observer_output / "observers/half-view-owner-geometry"
    stage("observe-half-view-owner-geometry", [sys.executable, "-I", "-B",
          RUNTIME / "half_view_owner_audit/geometry_v2/qualify.py",
          "--build-directory", first, "--expected-build-sha256", sha(first / "build.json"),
          "--expected-source-sha256", report["source_sha256"],
          "--expected-native-sha256", report["native_sha256"],
          "--parent-source", owner_parent, "--expected-parent-sha256", owner_parent_sha,
          "--torch-python", args.strict_oracle_python, "--output", owner_output], oracle=True)
    owner_path = owner_output / "report.json"
    owner = json.loads(owner_path.read_bytes())
    need(owner["schema"] == "heptatorch.half-view-owner.native.v1"
         and owner["status"] == "PASS_HALF_VIEW_OWNER_FIX_ONLY"
         and owner["legal_cases"] == 40 and owner["fault_controls"] == 96
         and owner["rollback_controls"] == 4 and owner["native_sessions"] == 140
         and len(owner["results"]) == 140 and owner["failures"] == []
         and all(row["status"] == "PASS" and row["original_native_process_observed"] is True
                 for row in owner["results"]),
         "all unchanged40 legal,96 owner faults and4 rollback sessions must pass")
    need(owner["source_sha256"] == report["source_sha256"]
         and owner["native_sha256"] == report["native_sha256"]
         and owner["actual_build_sha256"] == sha(first / "build.json")
         and owner["functions"] == projection.FUNCTIONS and owner["native_objects"] == 17
         and owner["native_executed"] is True and owner["Torch_executed"] is True
         and owner["strict_reference_qualified"] is True
         and owner["complete_raw_physical_replay"] is True
         and owner["all_inputs_unchanged"] is True
         and owner["original927_failed_run_rewritten"] is False,
         "the complete physical owner replay and strict Torch custody must bind the shared image")
    need(sha(owner_parent) == owner_parent_sha
         and all(sha(Path(path)) == record["sha256"] for path, record in owner["inputs"].items()),
         "every actual owner source, reference, native frame and physical read must remain unchanged")
    report["additional_qualifications"].append({
        "name": "half-view-owner-geometry", "status": "PASS_HALF_VIEW_OWNER_FIX_ONLY",
        "cases": 140, "legal_cases": 40, "fault_controls": 96, "rollback_controls": 4,
        "complete_raw_physical_replay": True, "strict_reference_qualified": True,
        "original_qualifier_sha256": OWNER_QUALIFIER_SHA256,
        "parent_source_sha256": owner_parent_sha, "actual_build_sha256": sha(first / "build.json"),
        "report_sha256": sha(owner_path), "source_sha256": report["source_sha256"],
        "native_sha256": report["native_sha256"], "standard_component_cases_replaced": False})
    need({row["name"] for row in report["additional_qualifications"]} ==
         {"parameterized-leaky-broadcast-phase", "strided-view-grad-accumulation", "half-view-owner-geometry"}
         and len(report["additional_qualifications"]) == 3
         and all(row["source_sha256"] == report["source_sha256"]
                 and row["native_sha256"] == report["native_sha256"]
                 for row in report["additional_qualifications"]),
         "all three mandatory supplemental qualifications must use the same exact source and ELF")
    need(len(report["suites"]) == len({row["suite"] for row in report["suites"]}) == 32,
         "all32 distinct complete matrices are required")
    need(sha(inherited_path) == inherited_sha and all(sha(path) == digest for path, digest in watched.items()),
         "an inherited report or executed source input changed")
    for directory, built in zip((first, second), builds):
        need(sha(directory / "runtime.hepta") == built["source_sha256"]
             and sha(directory / "heptatorch") == built["native_sha256"]
             and all(sha(directory / (unit["name"] + ".o")) == unit["object_sha256"] for unit in built["units"]),
             "an executed application artifact changed")
    report.update(status="SCOPED_PASS", phase="complete", full_candidate_qualified=True,
                  all_suites_same_image=True, all_additional_qualifications_same_image=True, inputs_unchanged=True,
                  qualification_scope="All32 declared finite CPU matrices plus the complete216 broadcast,582 generic-gradient and140 owner witnesses on this exact source and ELF")
    save(args.output / "run.json", report)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("prepared-runtime", "install-report", "output"):
        parser.add_argument("--" + name, type=lambda value: Path(value).resolve(), required=True)
    parser.add_argument("--oracle-python", type=lambda value: Path(value).absolute(), required=True)
    parser.add_argument("--strict-oracle-python", type=lambda value: Path(value).absolute(), required=True)
    parser.add_argument("--observer-output", type=lambda value: Path(value).resolve())
    parser.add_argument("--oracle-lock", type=lambda value: Path(value).absolute(), required=True)
    parser.add_argument("--jobs", choices=(1, 2), type=int, default=1)
    args = parser.parse_args()
    need(not sys.flags.optimize and not args.output.is_relative_to(REPOSITORY),
         "unoptimized Python and a new output outside the checkout are required")
    args.output.mkdir(parents=True, exist_ok=False)
    args.observer_output = args.observer_output or args.output
    need(not args.observer_output.is_relative_to(REPOSITORY), "observer output must be outside the checkout")
    if args.observer_output != args.output:
        args.observer_output.mkdir(parents=True, exist_ok=False)
    (args.output / "logs").mkdir()
    (args.observer_output / "observers").mkdir()
    reserve = args.output / "failure-reserve.bin"
    with reserve.open("xb") as stream:
        stream.write(b" " * (1 << 20))
        stream.flush()
        os.fsync(stream.fileno())
    try:
        native, observer = [os.statvfs(path) for path in (args.output, args.observer_output)]
        args.initial_free_bytes = native.f_bavail * native.f_frsize
        args.initial_observer_free_bytes = observer.f_bavail * observer.f_frsize
        args.native_filesystem_device = args.output.stat().st_dev
        args.observer_filesystem_device = args.observer_output.stat().st_dev
        args.separate_output_filesystems = args.native_filesystem_device != args.observer_filesystem_device
        args.minimum_native_free_bytes = 512 << 20
        need(args.initial_free_bytes >= args.minimum_native_free_bytes
             and args.initial_observer_free_bytes >= 512 << 20, "at least512 MiB free per execution filesystem required")
        result = run(args)
        reserve.unlink()
        print(json.dumps({key: result[key] for key in
                          ("status", "functions", "units", "native_sha256", "full_candidate_qualified")}))
    except BaseException:
        raw = (json.dumps({"status": "FAIL", "traceback": traceback.format_exc(),
                           "full_candidate_qualified": False}, indent=2, sort_keys=True) + "\n").encode()
        need(len(raw) <= 1 << 20, "failure exceeds reserved capacity")
        with reserve.open("r+b") as stream:
            stream.write(raw)
            stream.truncate(len(raw))
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(reserve, args.output / "failure.json")
        path = args.output / "run.json"
        if path.is_file():
            value = json.loads(path.read_bytes())
            value.update(status="FAIL", full_candidate_qualified=False, failure_sha256=sha(args.output / "failure.json"))
            try:
                save(path, value)
            except OSError:
                pass
        raise


if __name__ == "__main__":
    main()
