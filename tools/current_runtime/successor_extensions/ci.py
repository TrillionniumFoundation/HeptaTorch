#!/usr/bin/env python3
"""Run all33 matrices and all216/582/140 supplements on one complete1009 cold image."""
import argparse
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
THRESHOLD_QUALIFIER_SHA256 = "22aeebaae46e595a7a15e1d0e42928bc37dfe1cb9be3af70bfd747c25d88a7fd"
EXPECTED_CASES = {
    "cases": 9680, "backward_cases": 6952, "backward_attempts": 6952,
    "backward_refusals": 0, "forward_refusals": 1668,
    "view_backward_cases": 1660, "retained_view_gradient_cases": 1660,
    "direct_leaf_cases": 7200, "probe_cases": 7776, "shared_layout_cases": 1616,
    "no_grad_parameter_cases": 288, "parameter_words": 48, "parameter_pairs": 2304,
    "geometry_count": 101, "resource_controls": 8, "predecessor_refusals": 16,
}
EXPECTED_CONTROLS = {
    "preserved-round-opcode27": 4, "preserved-activation-selectors": 10,
    "request-local-parameter-words": 6, "forward-error-atomic-rollback": 36,
    "saved-version": 8, "retained-input-and-strided-seeds": 8,
    "released-root-retained-view": 4, "fanout-owned-contributions": 1,
    "composed-and-mutated-output": 2, "unsupported-dtype": 40,
    "noncanonical-operation-word": 4, "stale-handle": 8,
    "inherited-empty-high-offset-boundary": 2,
    "actual-allocation-refusal": 8, "predecessor-refusal": 16, "predecessor-terminal": 1,
}


def need(value, message):
    if not value:
        raise ValueError(message)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def load(name):
    path = HERE / (name + ".py")
    spec = importlib.util.spec_from_file_location("threshold_integration_" + name, path)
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
    projection = load("project")
    watched = projection.input_inventory()
    need(args.strict_oracle_python.is_file() and args.oracle_lock is not None,
         "existing strict Torch interpreter and one shared oracle lock required")
    strict_binary = args.strict_oracle_python.resolve(strict=True)
    watched[str(strict_binary)] = sha(strict_binary)
    need(sha(RUNTIME / "parameterized_threshold_f32/qualify.py") == THRESHOLD_QUALIFIER_SHA256,
         "the complete frozen9680 threshold observer is required")
    source_snapshot = projection.snapshot_inputs(args.output, watched)
    report = dict(schema="heptatorch.canonical1009-extension-integration.v1", status="RUNNING",
        phase="inherited32", functions=projection.FUNCTIONS, full_candidate_qualified=False,
        suites=[], additional_qualifications=[], processes=[], source_inputs=watched, source_snapshot=source_snapshot,
        canonical_credit=False, full_pytorch_rewrite_complete=False)
    save(args.output / "run.json", report)
    original = load("inherited32").run(args)
    need(original["status"] == "SCOPED_PASS" and original["full_candidate_qualified"]
         and original["all_suites_same_image"] and original["all_additional_qualifications_same_image"]
         and len(original["suites"]) == 32 and original["functions"] == projection.FUNCTIONS,
         "all32 complete inherited matrices must actually pass on the1009 image")
    expected_additional = {"parameterized-leaky-broadcast-phase": 216,
        "strided-view-grad-accumulation": 582, "half-view-owner-geometry": 140}
    need({row["name"]: row["cases"] for row in original["additional_qualifications"]} == expected_additional,
         "all original216/582/140 supplementary cases remain mandatory")
    cold_path = args.output / "two-cold-admission.json"
    cold = json.loads(cold_path.read_bytes())
    need(cold["status"] == "PASS_TWO_FRESH_EXTENSION_COLD_BUILDS"
         and cold["functions"] == 1009 and cold["units"] == 21
         and cold["source_sha256"] == projection.SOURCE and cold["native_sha256"] == projection.IMAGE
         and cold["native_tool_processes"] == 44 and cold["objects_reused"] is False
         and len(cold["full_byte_comparisons"]) == 44,
         "all original matrices used two genuinely new complete canonical1009 cold builds")
    report["two_cold_complete_physical_admission_sha256"] = sha(cold_path)
    inherited_path = args.output / "inherited32.json"
    inherited_sha = sha(inherited_path)
    first, second = [args.output / label / "native" for label in ("first", "second")]
    builds = [json.loads((directory / "build.json").read_bytes()) for directory in (first, second)]
    need(all(b["status"] == "PASS_NATIVE_BUILD_ONLY" and b["functions"] == 1009 and len(b["units"]) == 21 for b in builds),
         "both complete1009 cold builds required")
    need(builds[0]["units"] == builds[1]["units"]
         and builds[0]["source_sha256"] == builds[1]["source_sha256"] == original["source_sha256"]
         and builds[0]["native_sha256"] == builds[1]["native_sha256"] == original["native_sha256"],
         "every source, object and ELF identity must match")
    need(all(row["source_sha256"] == original["source_sha256"] and row["native_sha256"] == original["native_sha256"]
             for row in original["additional_qualifications"]),
         "supplementary results must describe this actual1009 image")
    owner = json.loads((args.observer_output / "observers/half-view-owner-geometry/report.json").read_bytes())
    owner_script = HERE / "owner_observer.py"
    owner_transition = HERE / "runner-derivation.json"
    need(owner["inputs"][str(owner_script)]["sha256"] == sha(owner_script)
         and owner["inputs"][str(owner_transition)]["sha256"] == sha(owner_transition)
         and owner["source_proof"]["functions"] == 1009
         and owner["source_proof"]["whole_source_inverse_verified"]
         and owner["source_proof"]["actual_successor_function_count"] == 1009
         and owner["source_proof"]["original_source_contract_function_counts_retained"] == [927, 933],
         "the actual derived owner observer and explicit1009 one-body proof must be bound")
    owner_derivation = json.loads(owner_transition.read_bytes())
    need(owner_derivation["whole_file_inverse_verified"]
         and owner_derivation["changed_definitions"] == ["main", "readers"]
         and owner_derivation["original140_native_and_replay_predicates_preserved"],
         "all original owner numerical, reference, physical and Replay predicates remain required")
    report.update(phase="parameterized-threshold-f32", suites=original["suites"],
        additional_qualifications=original["additional_qualifications"],
        inherited32_report_sha256=inherited_sha, source_sha256=original["source_sha256"],
        native_sha256=original["native_sha256"], units=21, two_cold_builds_identical=True,
        owner_observer_derivation_sha256=sha(owner_transition))
    save(args.output / "run.json", report)
    environment = dict(os.environ, ATEN_CPU_CAPABILITY="avx2", OMP_NUM_THREADS="1",
                       MKL_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")

    def stage(name, command, oracle=False):
        argv = [str(item) for item in command]
        stdout, stderr = [args.output / "logs" / (name + suffix) for suffix in (".stdout", ".stderr")]
        print(json.dumps(dict(stage=name, status="RUNNING")), flush=True)
        started, timed_out = time.monotonic(), False
        held = args.oracle_lock.open("a+b") if oracle else None
        try:
            if held is not None:
                fcntl.flock(held.fileno(), fcntl.LOCK_EX)
            acquired = time.monotonic()
            timeout_seconds = 5400 if oracle else 1800
            with stdout.open("xb") as out, stderr.open("xb") as err:
                child = subprocess.Popen(argv, cwd=REPOSITORY, env=environment,
                    stdout=out, stderr=err, start_new_session=True)
                try:
                    child.wait(timeout=timeout_seconds)
                except subprocess.TimeoutExpired:
                    timed_out = True
                    os.killpg(child.pid, signal.SIGTERM)
                    try:
                        child.wait(timeout=5)
                    except subprocess.TimeoutExpired:
                        os.killpg(child.pid, signal.SIGKILL)
                        child.wait()
        finally:
            if held is not None:
                held.close()
        row = dict(name=name, argv=argv, exit_code=child.returncode,
            oracle_lock_used=oracle, timed_out=timed_out, timeout_seconds=timeout_seconds,
            seconds=time.monotonic() - started, lock_wait_seconds=acquired - started,
            execution_seconds=time.monotonic() - acquired, stdout_EOF=True, stderr_EOF=True,
            stdout_sha256=sha(stdout), stderr_sha256=sha(stderr))
        save(args.output / "logs" / (name + ".process.json"), row)
        report["processes"].append(row)
        save(args.output / "run.json", report)
        need(child.returncode == 0 and not timed_out,
             "threshold integration stage failed: " + name + "\n" + stderr.read_text()[-8000:])

    parent = args.prepared_runtime / "candidate/aggregate.hepta"
    predecessor = args.output / "threshold-predecessor933"
    core = [sys.executable, "-I", "-S", "-B"]
    stage("threshold-predecessor-project", [*core, RUNTIME / "parameterized_leaky_relu_integration/project.py",
        "--parent-source", parent, "--output", predecessor])
    stage("threshold-predecessor-build", [*core, RUNTIME / "build.py",
        "--manifest", predecessor / "source/manifest.json", "--source-root", predecessor / "source",
        "--compiler", args.prepared_runtime / "inputs/stack-module-compiler",
        "--linker", args.prepared_runtime / "inputs/generator-session-linker",
        "--output", predecessor / "native"])
    output = args.observer_output / "observers/parameterized-threshold-f32"
    stage("observe-parameterized-threshold-f32", [args.oracle_python, "-I", "-B", HERE / "threshold_replay.py",
        "--repository", REPOSITORY, "--parent-source", parent, "--build", first, "--second-build", second,
        "--predecessor-build", predecessor / "native", "--install-report", args.install_report,
        "--output", output], oracle=True)
    result_path = output / "report.json"
    result = json.loads(result_path.read_bytes())
    successor_path = output / "successor-report.json"
    successor = json.loads(successor_path.read_bytes())
    need(successor["status"] == "PASS_ORIGINAL9680_WITH_EMPTY_TAIL_SUCCESSOR"
         and successor["whole_file_inverse_exact"] and successor["original_matrix_and_other_assertions_preserved"]
         and successor["original_formal_failure_reclassified"] is False,
         "the two original empty-offset control slots have the explicit strictly observed successor")
    need(successor["tail_whole_file_inverse_exact"]
         and successor["cleanup_sha256"] == "6fe0f38757726e5e60f31b8cb1f4dff5079673ef9da0dd93128ea57b2af954e3",
         "the explicit page-accounting successor retains the complete failed-tail inverse")
    tail_path = output / "empty-tail/report.json"
    tail = json.loads(tail_path.read_bytes())
    need(tail["status"] == "PASS_TWO_EMPTY_TAIL_CONTROLS"
         and tail["cleanup_source_sha256"] == successor["cleanup_sha256"]
         and len(tail["descriptor_page_cleanup"]) == 4
         and all(row["status"] == "PASS_EXACT_EMPTY_OWNER_WITH_BOUND_PAGE_GROWTH"
                 and row["all_eight_owner_tables_verified"] and row["original_lifecycle_assert_results_zero"]
                 and row["old_page_bindings_exact"] and row["old_live_rows_exact"]
                 and row["nonpage_live_objects"] == row["valid_descriptors"] == 0
                 for row in tail["descriptor_page_cleanup"]),
         "all four full cleanup observations must retain exact page ownership and zero remaining objects")
    report["threshold_page_cleanup_report_sha256"] = sha(tail_path)
    report["threshold_explicit_successor_sha256"] = sha(successor_path)
    need(result["status"] == "PASS" and all(result.get(k) == v for k, v in EXPECTED_CASES.items())
         and result["source_sha256"] == report["source_sha256"]
         and result["native_sha256"] == report["native_sha256"]
         and result["native_executed"] is True and result["pytorch_executed"] is True
         and result["all_inputs_unchanged"] is True and result["two_cold_builds_verified"] is True,
         "the entire new9680 threshold matrix must pass on the same1009 image")
    need(len(result["oracle_checks"]) == 11 and all(v is True for v in result["oracle_checks"].values()),
         "all eleven locked reference identity checks required")
    control_counts = {}
    for row in result["controls"]:
        control_counts[row["name"]] = control_counts.get(row["name"], 0) + 1
    need(control_counts == result["control_counts"] == EXPECTED_CONTROLS and sum(control_counts.values()) == 158,
         "all158 threshold lifecycle, error, resource and predecessor controls required")
    need(result["expected_index_sha256"] == sha(output / "expected/index.json")
         and result["matrix_sha256"] == sha(output / "matrix.json")
         and all(sha(path) == digest for path, digest in result["input_pins"].items()),
         "all executed threshold inputs and expected frames remain unchanged")
    tail_readback = args.output / "threshold-physical-tail-readback"
    stage("read-threshold-physical-tail", [*core, HERE / "threshold_readback.py",
        "--directory", output, "--build-directory", first,
        "--stage-receipt", args.output / "logs/observe-parameterized-threshold-f32.process.json",
        "--expected-stage-receipt-sha256", sha(args.output / "logs/observe-parameterized-threshold-f32.process.json"),
        "--expected-report-sha256", sha(successor_path), "--output", tail_readback])
    physical_tail = json.loads((tail_readback / "report.json").read_bytes())
    need(physical_tail["status"] == "PASS_ALL_SAVED_EMPTY_TAIL_FRAMES_AND_PHYSICAL_OWNERS"
         and physical_tail["source_sha256"] == report["source_sha256"]
         and physical_tail["native_sha256"] == report["native_sha256"]
         and physical_tail["all_eight_live_tables_and_old_descriptor_prefix_replayed"] is True
         and len(physical_tail["descriptor_page_cleanup"]) == 4,
         "all original saved tail frames, complete physical Owners and four cleanup observations replayed")
    report["threshold_physical_tail_readback_sha256"] = sha(tail_readback / "report.json")
    report["suites"].append(dict(suite="parameterized-threshold-f32", status="SCOPED_PASS",
        cases=9680, backward_cases=6952, retained_gradient_cases=1660, forward_refusals=1668,
        runtime_controls=158, explicit_empty_tail_successor_slots=2, original_qualifier_sha256=THRESHOLD_QUALIFIER_SHA256,
        report_sha256=sha(result_path), source_sha256=report["source_sha256"], native_sha256=report["native_sha256"]))
    need(len(report["suites"]) == len({row["suite"] for row in report["suites"]}) == 33,
         "all33 distinct full matrices required")
    need(sha(inherited_path) == inherited_sha and all(sha(path) == digest for path, digest in watched.items()),
         "an inherited report or executed input changed")
    for directory, built in zip((first, second), builds):
        need(sha(directory / "runtime.hepta") == built["source_sha256"]
             and sha(directory / "heptatorch") == built["native_sha256"]
             and all(sha(directory / (unit["name"] + ".o")) == unit["object_sha256"] for unit in built["units"]),
             "an executed complete native artifact changed")
    report.update(status="SCOPED_PASS", phase="complete", full_candidate_qualified=True,
        all_suites_same_image=True, all_additional_qualifications_same_image=True, inputs_unchanged=True,
        qualification_scope="All33 finite CPU matrices and complete216 broadcast,582 view-gradient,140 owner witnesses on this exact1009 source and ELF")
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
