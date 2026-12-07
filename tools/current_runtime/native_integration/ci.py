#!/usr/bin/env python3
"""Cold-build one HIA composition twice and require all component observers on it."""
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from contextlib import nullcontext
import fcntl
import hashlib
import json
import math
import os
from pathlib import Path
import runpy
import signal
import subprocess
import sys
import time
import traceback

HERE = Path(__file__).resolve().parent
RUNTIME = HERE.parent
REPOSITORY = HERE.parents[2]
PARENT_SOURCE = "6df4945741e60f7d750b9884b47e2a67fd95d681cbd49fe76e3e94ce4df43ebd"
PARENT_IMAGE = "efa3e7164d6ad6a78f99d8632548585c43fe127713a3d4b967b2f5b340b894d4"
RANK2_IMAGE = "2561f21a761ae9b19ccb83b1e2c646c6be4407aa2a937e7ec32a75c8867b53f2"
COMPILER = "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"
LINKER = "761a941fd7a2d53eb9b45869fcfc20e970640e9dd11d60f7c61a89812b61d74e"
BEFORE_HALF_SOURCE = "87bf0879e44c634e956284c341670b7b03817358d92b12a48eae84fe3ee539c6"
BEFORE_HALF_IMAGE = "658de2a301f319d765c94087ac2b3dac21a0bddfd634a4b6f2e048f53e8b66b7"
INHERITED = ("qualify", "mixed", "retain", "seed_layouts")
HALF_PARENTS = {
    "half-scalar": ("sign-frac", "native-sign-frac-f32-autograd", "signfracad",
                    "7ab7286bb557f281e7cd9bf4c81039e5e6abc3f3f6f6143a4917dc4ec89dba30"),
    "half-rank2": ("half-scalar", "native-half-abs-avx2", "halfabsavx2",
                   "717f2c07c983435b4cb92bbaeb52c52014a72b379d10517e3e46dd6d12d7fd33"),
    "half-transpose": ("half-rank2", "native-half-abs-rank2", "halfabsrank2", RANK2_IMAGE),
}
HALF_OPERATIONS = ("half-rounding", "half-sign", "half-square", "half-reciprocal", "half-sqrt")
SOURCE_ADMISSION_SUITES = (*HALF_OPERATIONS, "empty-f32-view")
SUITES = ("unary", *HALF_PARENTS, *INHERITED, "square", "square-seed-layouts",
          "reciprocal-autograd", "reciprocal-strided", "reciprocal-seed-layouts", *SOURCE_ADMISSION_SUITES)
FAILURE_RESERVE_BYTES = 1 << 20
MINIMUM_FREE_BYTES = 512 << 20
MINIMUM_SPLIT_NATIVE_FREE_BYTES = 256 << 20


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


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


def reserve_failure(path):
    # Allocate actual blocks before building. Rewriting these blocks can retain
    # a terminal receipt even when another task fills the shared filesystem.
    with path.open("xb") as stream:
        stream.write(b" " * FAILURE_RESERVE_BYTES)
        stream.flush()
        os.fsync(stream.fileno())


def save_failure(reserved, path, value):
    raw = (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()
    if len(raw) > FAILURE_RESERVE_BYTES:
        raise ValueError("failure receipt exceeds its preallocated capacity")
    with reserved.open("r+b") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
        stream.truncate(len(raw))
    os.replace(reserved, path)


def need(condition, message):
    if not condition:
        raise ValueError(message)


def run(a):
    parent = a.prepared_runtime / "candidate"
    compiler = a.prepared_runtime / "inputs/stack-module-compiler"
    linker = a.prepared_runtime / "inputs/generator-session-linker"
    watched = {str(path): sha(path) for path in HERE.iterdir() if path.is_file()}
    for path, digest in ((parent / "aggregate.hepta", PARENT_SOURCE),
                         (parent / "native/runtime.hepta", PARENT_SOURCE),
                         (parent / "native/heptatorch", PARENT_IMAGE),
                         (compiler, COMPILER), (linker, LINKER)):
        need(sha(path) == digest, "fixed preparation input differs: " + str(path))
        watched[str(path)] = digest
    environment = dict(os.environ, ATEN_CPU_CAPABILITY="avx2", OMP_NUM_THREADS="1",
                       MKL_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
    core = [sys.executable, "-I", "-S", "-B"]
    oracle = [str(a.oracle_python), "-I", "-B"]
    report = {"schema": "heptatorch.native-integration-run.v4", "status": "RUNNING", "jobs": a.jobs,
              "oracle_lock": str(a.oracle_lock) if a.oracle_lock else None,
              "minimum_free_bytes": MINIMUM_FREE_BYTES, "initial_free_bytes": a.initial_free_bytes,
              "initial_observer_free_bytes": a.initial_observer_free_bytes,
              "minimum_native_free_bytes": a.minimum_native_free_bytes,
              "minimum_observer_free_bytes": MINIMUM_FREE_BYTES,
              "separate_output_filesystems": a.separate_output_filesystems,
              "native_filesystem_device": a.native_filesystem_device,
              "observer_filesystem_device": a.observer_filesystem_device,
              "storage_budget_basis": "First complete sixteen-suite build tree measured about 227 MiB; separate observer streams permit a 256 MiB native-space floor after reserving the terminal receipt. Same-filesystem output keeps the 512 MiB floor.",
              "native_output": str(a.output), "observer_output": str(a.observer_output),
              "required_suites": list(SUITES), "stages": [], "suites": [],
              "canonical_credit": False, "full_pytorch_rewrite_complete": False}
    save(a.output / "run.json", report)

    def stage(name, command, timeout=1800, oracle_stage=False):
        argv = [str(x) for x in command]
        stdout = a.output / "logs" / (name + ".stdout")
        stderr = a.output / "logs" / (name + ".stderr")
        started = time.monotonic()
        lock_wait = 0.0
        timed_out = False
        print(json.dumps({"stage": name, "status": "RUNNING"}), flush=True)
        held = a.oracle_lock.open("a+b") if oracle_stage and a.oracle_lock else nullcontext()
        with held as lock:
            if lock is not None:
                fcntl.flock(lock.fileno(), fcntl.LOCK_EX)
                lock_wait = time.monotonic() - started
            with stdout.open("xb") as out, stderr.open("xb") as err:
                process = subprocess.Popen(argv, cwd=REPOSITORY, env=environment,
                                           stdout=out, stderr=err, start_new_session=True)
                try:
                    process.wait(timeout=timeout)
                except subprocess.TimeoutExpired:
                    timed_out = True
                    os.killpg(process.pid, signal.SIGTERM)
                    try:
                        process.wait(timeout=5)
                    except subprocess.TimeoutExpired:
                        os.killpg(process.pid, signal.SIGKILL)
                        process.wait()
        row = {"name": name, "argv": argv, "exit_code": process.returncode,
               "seconds": time.monotonic() - started, "timed_out": timed_out,
               "oracle_lock": str(a.oracle_lock) if oracle_stage and a.oracle_lock else None,
               "lock_wait_seconds": lock_wait,
               "stdout_EOF": True, "stderr_EOF": True,
               "stdout_sha256": sha(stdout), "stderr_sha256": sha(stderr)}
        save(a.output / "logs" / (name + ".process.json"), row)
        if process.returncode or timed_out:
            diagnostic = stderr.read_bytes()
            print(json.dumps({"stage": name, "status": "FAIL", "exit_code": process.returncode,
                              "stderr_sha256": row["stderr_sha256"],
                              "stderr_tail": diagnostic[-12000:].decode("utf-8", "replace")}),
                  file=sys.stderr, flush=True)
            raise RuntimeError("integration stage failed: " + name)
        return row

    def build(name, source, output):
        row = stage(name, [*core, RUNTIME / "build.py", "--manifest", source / "manifest.json",
                    "--source-root", source, "--compiler", compiler, "--linker", linker,
                    "--output", output])
        report["stages"].append(row)
        save(a.output / "run.json", report)

    first, second = a.output / "first", a.output / "second"
    for name, output in (("first", first), ("second", second)):
        argv = [*core, HERE / "project.py", "--parent-source", parent / "aggregate.hepta",
                "--output", output]
        if name == "second":
            argv += ["--expected-build", first / "native/build.json"]
        report["stages"].append(stage(name + "-projection", argv))
        build(name + "-build", output / "source", output / "native")
    predecessors = {}
    for suite, (source_name, name, prefix, digest) in HALF_PARENTS.items():
        before = a.output / (source_name + "-parent")
        before.mkdir()
        report["stages"].append(stage(source_name + "-partition", [*core, RUNTIME / "partition.py",
            "--runtime", first / "stages" / (source_name + ".hepta"), "--name", name,
            "--prefix", prefix, "--output", before / "source"]))
        build(source_name + "-build", before / "source", before / "native")
        need(sha(before / "native/heptatorch") == digest,
             "original Half predecessor ELF differs: " + source_name)
        predecessors[suite] = before
    square_parent = a.output / "unary-parent"
    square_parent.mkdir()
    report["stages"].append(stage("unary-partition", [*core, RUNTIME / "partition.py",
        "--runtime", first / "stages/unary.hepta", "--name", "native-f32-unary-strided",
        "--prefix", "unarystrided", "--output", square_parent / "source"]))
    build("unary-build", square_parent / "source", square_parent / "native")
    half_operations_parent = a.output / "before-half-operations-parent"
    half_operations_parent.mkdir()
    need(sha(first / "stages/before-half-operations.hepta") == BEFORE_HALF_SOURCE,
         "the exact common predecessor source before Half operations is required")
    report["stages"].append(stage("before-half-operations-partition", [*core, RUNTIME / "partition.py",
        "--runtime", first / "stages/before-half-operations.hepta", "--name", "integrated-unary-half-native",
        "--prefix", "integrated", "--output", half_operations_parent / "source"]))
    build("before-half-operations-build", half_operations_parent / "source", half_operations_parent / "native")
    need(sha(half_operations_parent / "native/heptatorch") == BEFORE_HALF_IMAGE,
         "the exact common predecessor ELF before Half operations is required")
    built1 = json.loads((first / "native/build.json").read_bytes())
    built2 = json.loads((second / "native/build.json").read_bytes())
    need(built1["source_sha256"] == built2["source_sha256"], "cold source identities differ")
    need(built1["native_sha256"] == built2["native_sha256"], "cold ELF identities differ")
    need(built1["units"] == built2["units"] and len(built1["units"]) == 16,
         "all sixteen cold object identities must match")
    need(built1["functions"] == built2["functions"] == 885,
         "the complete 885-function integrated native inventory is required")
    report.update(source_sha256=built1["source_sha256"], native_sha256=built1["native_sha256"],
                  functions=built1["functions"], units=len(built1["units"]),
                  two_cold_builds_identical=True)
    save(a.output / "run.json", report)

    def execute(name):
        wire_census_sha256 = None
        replay = "sign_frac_replay.py" if name == "qualify" else (
                 "half_replay.py" if name in ("half-scalar", "half-rank2") else
                 "source_replay.py" if name in SOURCE_ADMISSION_SUITES else "replay.py")
        argv = [*oracle, HERE / replay, *([] if name == "qualify" else [name]), "--build", first / "native",
                "--install-report", a.install_report, "--output", a.observer_output / name]
        if name in HALF_OPERATIONS:
            half_parent = half_operations_parent if name == "half-rounding" else parent
            argv += ["--parent", half_parent / "native/heptatorch",
                     "--parent-source", parent / "aggregate.hepta", "--second-build", second / "native"]
        elif name in HALF_PARENTS:
            source_name = HALF_PARENTS[name][0]
            argv += ["--parent", predecessors[name] / "native/heptatorch",
                     "--parent-source", first / "stages" / (source_name + ".hepta"),
                     "--second-build", second / "native"]
        else:
            argv += ["--repository", REPOSITORY, "--parent-source", parent / "aggregate.hepta"]
            if name in ("qualify", "reciprocal-autograd", "reciprocal-strided", "empty-f32-view"):
                argv += ["--parent-build", parent / "native"]
            elif name == "square":
                argv += ["--parent-build", square_parent / "native"]
        process = stage("observe-" + name, argv, oracle_stage=True)
        pass_suites = ("unary", "square", "reciprocal-strided")
        filename = "report.json" if name in (*pass_suites, "half-rounding", "empty-f32-view") else "result.json" if name in (*HALF_PARENTS, "half-sign", "half-square", "half-reciprocal", "half-sqrt") else "qualification.json"
        path = a.observer_output / name / filename
        result = json.loads(path.read_bytes())
        expected_status = "PASS" if name in pass_suites else "SCOPED_PASS"
        need(result["status"] == expected_status, "component observer failed: " + name)
        # The original retained-gradient report binds source identity inside
        # its complete source-admission object; the other observers expose it
        # at the top level. Require the actual original field in each format.
        observed_source = result["source"]["source_sha256"] if name == "retain" else result["source_sha256"]
        need(result["native_sha256"] == built1["native_sha256"] and
             observed_source == built1["source_sha256"], "observer used another native candidate: " + name)
        if name == "unary":
            need((result["cases"], result["view_backward_cases"], result["geometry_count"]) == (970, 485, 97),
                 "the complete unary matrix is required")
        elif name == "square":
            need((result["cases"], result["view_backward_cases"], result["geometry_count"]) == (194, 97, 97),
                 "the complete strided square matrix is required")
            need(result["parent_refusals"] == 176 and result["parent_successes_preserved"] == 18,
                 "all original square predecessor refusals and successes are required")
            need(len(result["controls"]) == 4,
                 "square saved-input invalidation and retained-output controls are required")
            need(result["parent_native_sha256"] == sha(square_parent / "native/heptatorch"),
                 "square observer used another actual predecessor")
        elif name == "square-seed-layouts":
            need(result["cases"] == len(result["rows"]) == 28 and
                 result["seeded_backward_rounds"] == 84 and
                 sum(len(row["rounds"]) for row in result["rows"]) == 84,
                 "the complete square incoming-gradient matrix is required")
        elif name == "reciprocal-autograd":
            need((result["autograd_cases"], result["seeded_backward_rounds"],
                  result["special_scalar_pairs"], result["graph_compositions"]) == (390, 906, 324, 30),
                 "the complete reciprocal differentiation corpus is required")
            need(result["parent_native_sha256"] == PARENT_IMAGE and
                 len(result["actual_resource_controls"]) == 1,
                 "reciprocal predecessor and actual allocation recovery controls are required")
        elif name == "reciprocal-strided":
            need((result["cases"], result["view_backward_cases"], result["geometry_count"]) == (194, 97, 97),
                 "the complete reciprocal geometry matrix is required")
            need(result["parent_native_sha256"] == PARENT_IMAGE and
                 result["parent_refusals"] == 185 and result["parent_retained_successes"] == 9,
                 "all reciprocal actual predecessor refusals and retained successes are required")
        elif name == "reciprocal-seed-layouts":
            need(result["cases"] == len(result["rows"]) == 16 and
                 result["seeded_backward_rounds"] == 48 and
                 sum(len(row["rounds"]) for row in result["rows"]) == 48,
                 "the complete reciprocal incoming-gradient matrix is required")
        elif name == "half-sign":
            need(result["case_count"] == len(result["cases"]) == 302 and result["elements"] == 668094,
                 "the complete Half sign corpus is required")
            need(result["complete_bit_patterns_per_dtype"] == 65536 and
                 all(sum(row["elements"] for row in result["cases"] if
                         row["dtype"] == dtype and row["case"] == "exhaustive-bit-patterns") == 65536
                     for dtype in (5, 6)), "all 65536 words of both Half sign dtypes are required")
            need(len(result["resource_controls"]) == 2 and len(result["retained_regressions"]) == 6 and
                 all(row["status"] == 3 and row["owner_unchanged"] and row["identical_request_recovered"]
                     for row in result["resource_controls"]),
                 "both Half sign resource recoveries and original Half regressions are required")
        elif name == "half-square":
            need((result["case_count"], result["owner_case_count"], result["scalar_tail_case_count"],
                  result["elements"], result["exact_integer_square_elements"]) ==
                 (4604, 374, 4230, 806422, 609734),
                 "the complete Half square ownership, scalar-tail and exact-integer matrix is required")
            cases, tails = result["cases"], result["scalar_tail_cases"]
            need(len(cases) == 374 and len(tails) == 4230 and
                 sum(row["elements"] for row in cases + tails) == 806422 and
                 sum(row["exact_integer_square_elements"] for row in cases + tails) == 609734,
                 "Half square case ledger differs from its observed full corpus")
            need(result["complete_bit_patterns_per_dtype"] == 65536 and
                 result["complete_scalar_tail_bit_patterns_per_dtype"] == 65536 and
                 all(sum(row["elements"] for row in cases if row["dtype"] == dtype and
                         row["case"] == "exhaustive-bit-patterns") == 65536 and
                     sum(row["elements"] for row in tails if row["dtype"] == dtype) == 65536
                     for dtype in (5, 6)),
                 "all Half square encodings must execute both vector and scalar paths")
            need(all(row["parent_status"] == 7 and all(row[key] is True for key in
                     ("fresh_storage_version", "input_unchanged", "output_survives_input_release",
                      "transaction_rollback")) for row in cases) and
                 all(row["fresh_storage_version"] and row["input_unchanged"] for row in tails),
                 "all Half square original refusals, ownership, lifetime and rollback controls are required")
            need(len(result["resource_controls"]) == 2 and
                 {row["dtype"] for row in result["resource_controls"]} == {5, 6} and
                 all(row["status"] == 3 and row["owner_unchanged"] and
                     row["identical_request_recovered"] for row in result["resource_controls"]),
                 "both actual Half square allocation failures and identical-request recoveries are required")
            need(len(result["retained_regressions"]) == 8 and len(result["controls"]) == 2 and
                 all(row["same_frame_chain"] and row["chain_changes_finite_values"] and row["stale_token"]
                     for row in result["controls"]),
                 "all Half square retained routes and same-frame compositions are required")
        elif name in ("half-reciprocal", "half-sqrt"):
            mathematical_field = ("exact_rational_reciprocal_elements" if name == "half-reciprocal"
                                  else "exact_integer_sqrt_elements")
            mathematical_elements = 609734 if name == "half-reciprocal" else 352924
            retained_count = 10 if name == "half-reciprocal" else 8
            need((result["case_count"], result["owner_case_count"], result["scalar_tail_case_count"],
                  result["elements"], result[mathematical_field]) ==
                 (4604, 374, 4230, 806422, mathematical_elements),
                 "the complete independent Half arithmetic matrix is required: " + name)
            cases, tails = result["cases"], result["scalar_tail_cases"]
            need(len(cases) == 374 and len(tails) == 4230 and
                 sum(row["elements"] for row in cases + tails) == 806422 and
                 sum(row[mathematical_field] for row in cases + tails) == mathematical_elements,
                 "Half arithmetic case ledger differs from its full observed corpus: " + name)
            need(result["complete_bit_patterns_per_dtype"] == 65536 and
                 result["complete_scalar_tail_bit_patterns_per_dtype"] == 65536 and
                 all(sum(row["elements"] for row in cases if row["dtype"] == dtype and
                         row["case"] == "exhaustive-bit-patterns") == 65536 and
                     sum(row["elements"] for row in tails if row["dtype"] == dtype) == 65536
                     for dtype in (5, 6)),
                 "all Half arithmetic encodings must execute vector and scalar paths: " + name)
            need(all(row["parent_status"] == 7 and all(row[key] is True for key in
                     ("fresh_storage_version", "input_unchanged", "output_survives_input_release",
                      "transaction_rollback")) for row in cases) and
                 all(row["fresh_storage_version"] and row["input_unchanged"] for row in tails),
                 "all original Half arithmetic refusals and ownership controls are required: " + name)
            need(len(result["resource_controls"]) == 2 and
                 {row["dtype"] for row in result["resource_controls"]} == {5, 6} and
                 all(row["status"] == 3 and row["owner_unchanged"] and row["identical_request_recovered"]
                     for row in result["resource_controls"]),
                 "both actual Half arithmetic allocation failures and recoveries are required: " + name)
            need(len(result["retained_regressions"]) == retained_count and len(result["controls"]) == 2 and
                 all(row["same_frame_chain"] and row["chain_changes_finite_values"] and row["stale_token"]
                     for row in result["controls"]),
                 "all Half arithmetic retained routes and same-frame compositions are required: " + name)
        elif name == "half-rounding":
            need(result["cases"] == 1524 and result["words"] == 836896 and
                 result["exhaustive_words_per_dtype_per_operation"] == 65536,
                 "the complete Half rounding corpus is required")
            need(result["parent_native_sha256"] == sha(half_operations_parent / "native/heptatorch"),
                 "Half rounding must replay the actual common predecessor")
            need(len(result["resource_controls"]) == 8 and len(result["unchanged_routes"]) == 48 and
                 all(row["refusal_status"] == 3 and row["owner_unchanged"] for row in result["resource_controls"]),
                 "all Half rounding resource recoveries and common predecessor routes are required")
        elif name == "empty-f32-view":
            need((result["cases"], result["required_cases"], result["empty_cases"],
                  result["view_backward_cases"], result["newly_accepted_cases"]) ==
                 (2130, 2130, 2106, 791, 846),
                 "the complete empty F32 view and preserved F64 geometry matrix is required")
            need(result["parent_native_sha256"] == PARENT_IMAGE and result["frames"] == 51113 and
                 len(result["controls"]) == 16,
                 "all original empty-view predecessor observations and protocol controls are required")
            cases = json.loads((a.observer_output / name / "cases.json").read_bytes())
            need(len(cases) == 2130 and all(row["input_unchanged"] and
                 row["root_release_and_child_recreation"] and row["transaction_rollback"] for row in cases),
                 "all empty-view alias lifetime, rollback and unchanged-input observations are required")
            need(all(cases[i]["fixture"]["name"] == "beyond-ordinary-byte-offset" and
                 cases[i]["fixture"]["offset"] == ((1 << 61), (1 << 61) + 1, (1 << 63) - 1)[i // 2]
                 for i in range(6)), "all six actual tagged empty-view offset cases are required")
        elif name == "half-transpose":
            need(result["case_count"] == len(result["cases"]) == 36 and result["words"] == 67952,
                 "the complete transpose matrix is required")
            need(result["retained"] == [[5, 128, 257], [6, 128, 257]], "transpose bounds changed")
        elif name == "half-scalar":
            need(result["case_count"] == len(result["cases"]) == 4422 and result["words"] == 395260,
                 "the complete scalar Half matrix is required")
            controls = result["resource_controls"]
            need(len(controls) == 2 and {row["dtype"] for row in controls} == {5, 6} and
                 all(0 <= row["refusal_at"] < 128 and row["replay_bytes"] == 65536 for row in controls),
                 "both original physical allocation refusal/recovery controls are required")
        elif name == "half-rank2":
            need(len(result["cases"]) == 394 and sum(math.prod(row[1]) for row in result["cases"]) == 412138,
                 "the complete rank-two Half matrix is required")
            need(len(result["retained"]) == 10 and len(result["refusals"]) == 10,
                 "rank-two retained cases and remaining refusal controls are required")
            need([row for row in result["refusals"] if row[1] == "direct-half-transpose"] ==
                 [[5, "direct-half-transpose", [3, 2]], [6, "direct-half-transpose", [3, 2]]],
                 "direct Half transpose construction must remain refused")
        if name in ("half-scalar", "half-rank2"):
            successors = result["refusal_successors"]
            shape = [1, 1] if name == "half-scalar" else [3, 2]
            need(len(successors) == 2 and {row["dtype"] for row in successors} == {5, 6} and
                 all(row["shape"] == shape and row["request"] == [3, 26] and
                     row["prior_status"] == 7 and row["candidate_status"] == 0 for row in successors),
                 "both exact prior-refusal/new-success observations are required")
            adapter = json.loads((a.observer_output / name / "observer-adapter.json").read_bytes())
            need(adapter["replacement_sites"] == 4 and
                 all(adapter[key] is True for key in ("whole_observer_inverse_verified",
                     "original_numeric_matrix_unchanged", "original_predecessor_refusals_retained")),
                 "strict Half observer adaptation is required")
        if name not in HALF_PARENTS:
            need(len(result["oracle_checks"]) == 11 and
                 all(value is True for value in result["oracle_checks"].values()), "oracle provenance differs")
        if name in SOURCE_ADMISSION_SUITES:
            adapter = json.loads((a.observer_output / name / "observer-adapter.json").read_bytes())
            need(adapter["replacement_sites"] == 1 and all(adapter[key] is True for key in
                 ("whole_observer_inverse_verified", "original_numerical_matrix_unchanged",
                  "original_ownership_and_resource_controls_unchanged", "only_source_admission_callback_added")),
                 "strict complete independent observer admission is required")
        reciprocal_successors = result.get("reciprocal_refusal_successors", [])
        if name == "qualify":
            need(len(reciprocal_successors) == 2 and
                 {row["operation"] for row in reciprocal_successors} == {"sign", "frac"},
                 "both original sign/frac reciprocal refusal successors are required")
            for row in reciprocal_successors:
                need(row["request"] == [3, 17] and row["shape"] == [2] and
                     row["prior_status"] == 5 and row["candidate_status"] == 0 and
                     row["original_control_frames"] == 2 and row["added_frames"] > 0 and
                     row["observed_control_frames"] - row["original_control_frames"] == row["added_frames"] and
                     all(row[key] is True for key in ("independent_output_ownership", "input_unchanged",
                                                      "output_survives_input_release")),
                     "invalid reciprocal successor observation")
            adapter = json.loads((a.observer_output / name / "observer-adapter.json").read_bytes())
            need(adapter["replacement_sites"] == 5 and adapter["original_reciprocal_request_instances"] == 2 and
                 all(adapter[key] is True for key in ("whole_observer_inverse_verified",
                     "original_sign_frac_numeric_matrix_unchanged", "original_predecessor_refusals_retained")),
                 "strict original sign/frac observer adaptation is required")
            census = runpy.run_path(str(HERE / "frame_census.py"), run_name="integrated_wire_census")
            checked_census = census["verify"](a.observer_output / name, result)
            need(checked_census["raw_sessions_verified"] == 14 and
                 checked_census["successor_added_frames"] ==
                 sum(row["added_frames"] for row in reciprocal_successors),
                 "the complete actual wire census must explain every added reciprocal frame")
            census_path = a.observer_output / name / "frame-census.json"
            save(census_path, checked_census)
            wire_census_sha256 = sha(census_path)
        return {"suite": name, "status": expected_status, "report_sha256": sha(path),
                "report": str(path),
                "physical_wire_census_sha256": wire_census_sha256,
                "native_sha256": result["native_sha256"], "source_sha256": observed_source,
                "frames": result.get("frames"), "process": process,
                "cases": result.get("autograd_cases") if name == "reciprocal-autograd" else
                         result.get("cases") if name in ("unary", "square", "square-seed-layouts",
                                                         "reciprocal-strided", "reciprocal-seed-layouts",
                                                         "half-rounding", "empty-f32-view") else
                         len(result["cases"]) if name == "half-rank2" else result.get("case_count"),
                "refusal_successors": len(result.get("refusal_successors", [])),
                "reciprocal_refusal_successors": len(reciprocal_successors),
                "reciprocal_successor_added_frames": sum(row["added_frames"] for row in reciprocal_successors),
                "actual_resource_controls": len(result.get("actual_resource_controls", result.get("resource_controls", [])))}

    errors = []
    with ThreadPoolExecutor(max_workers=a.jobs) as pool:
        pending = {pool.submit(execute, name): name for name in SUITES}
        for future in as_completed(pending):
            try:
                report["suites"].append(future.result())
            except BaseException as error:
                errors.append({"suite": pending[future], "error": str(error)})
            report["failures"] = errors
            save(a.output / "run.json", report)
    need(not errors and {item["suite"] for item in report["suites"]} == set(SUITES),
         "one or more mandatory integration observers failed")
    inherited = [row for row in report["suites"] if row["suite"] in INHERITED]
    successor_frames = sum(row["reciprocal_successor_added_frames"] for row in inherited)
    need(sum(row["frames"] for row in inherited) - successor_frames == 59810,
         "original inherited frame denominator changed beyond the explicit reciprocal successors")
    for path, digest in watched.items():
        need(sha(path) == digest, "integration input changed during execution: " + path)
    report.update(status="SCOPED_PASS", all_suites_same_image=True, inputs_unchanged=True,
                  source_inputs=watched, original_inherited_frames=59810,
                  observed_inherited_frames=sum(row["frames"] for row in inherited),
                  reciprocal_successor_added_frames=successor_frames,
                  unary_cases=970, half_scalar_cases=4422, half_rank2_cases=394,
                  half_transpose_cases=36, square_cases=194, square_view_backward_cases=97,
                  square_seed_layout_cases=28, square_seeded_backward_rounds=84,
                  reciprocal_autograd_cases=390, reciprocal_seeded_backward_rounds=906,
                  reciprocal_strided_cases=194, reciprocal_view_backward_cases=97,
                  reciprocal_seed_layout_cases=16, reciprocal_seed_layout_backward_rounds=48,
                  half_sign_cases=302, half_sign_elements=668094,
                  half_rounding_cases=1524, half_rounding_words=836896,
                  half_square_cases=4604, half_square_elements=806422,
                  half_square_owner_cases=374, half_square_scalar_tail_cases=4230,
                  half_square_exact_integer_elements=609734,
                  half_reciprocal_cases=4604, half_reciprocal_elements=806422,
                  half_reciprocal_exact_rational_elements=609734,
                  half_sqrt_cases=4604, half_sqrt_elements=806422,
                  half_sqrt_exact_integer_elements=352924,
                  empty_f32_view_cases=2130, empty_f32_view_backward_cases=791,
                  empty_view_prior_refusal_successors=846,
                  exact_refusal_successors=4)
    save(a.output / "run.json", report)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("prepared-runtime", "oracle-python", "install-report", "output"):
        parser.add_argument("--" + name, type=lambda value: Path(value).absolute(), required=True)
    parser.add_argument("--jobs", choices=(1, 2), type=int, default=1,
                        help="Maximum simultaneous oracle processes; one preserves headroom for full inherited matrices")
    parser.add_argument("--oracle-lock", type=lambda value: Path(value).absolute(),
                        help="Shared advisory lock held only while a Torch observer executes")
    parser.add_argument("--observer-output", type=lambda value: Path(value).absolute(),
                        help="Optional separate filesystem for full observer streams; native executables stay under output")
    a = parser.parse_args()
    need(not sys.flags.optimize, "assertions must remain enabled")
    a.output = a.output.resolve()
    if a.observer_output is not None:
        a.observer_output = a.observer_output.resolve()
    need(REPOSITORY not in a.output.parents and a.output != REPOSITORY,
         "execution output must be outside the checkout")
    a.output.mkdir(parents=True, exist_ok=False)
    if a.observer_output is None:
        a.observer_output = a.output
    need(REPOSITORY not in a.observer_output.parents and a.observer_output != REPOSITORY,
         "observer output must be outside the checkout")
    if a.observer_output != a.output:
        a.observer_output.mkdir(parents=True, exist_ok=False)
    (a.output / "logs").mkdir()
    reserved = a.output / "failure-reserve.bin"
    reserve_failure(reserved)
    try:
        filesystem = os.statvfs(a.output)
        a.initial_free_bytes = filesystem.f_bavail * filesystem.f_frsize
        observer_filesystem = os.statvfs(a.observer_output)
        a.initial_observer_free_bytes = observer_filesystem.f_bavail * observer_filesystem.f_frsize
        a.native_filesystem_device = a.output.stat().st_dev
        a.observer_filesystem_device = a.observer_output.stat().st_dev
        a.separate_output_filesystems = a.native_filesystem_device != a.observer_filesystem_device
        a.minimum_native_free_bytes = MINIMUM_SPLIT_NATIVE_FREE_BYTES if a.separate_output_filesystems else MINIMUM_FREE_BYTES
        need(a.initial_free_bytes >= a.minimum_native_free_bytes,
             "insufficient free native execution space for the actual filesystem layout")
        need(a.initial_observer_free_bytes >= MINIMUM_FREE_BYTES,
             "at least 512 MiB of free observer space is required before native integration")
        result = run(a)
        print(json.dumps({key: result[key] for key in
              ("status", "native_sha256", "source_sha256", "functions", "unary_cases", "half_transpose_cases")}), flush=True)
        reserved.unlink()
    except BaseException:
        failure = {"status": "FAIL", "traceback": traceback.format_exc(), "runtime_qualified": False}
        save_failure(reserved, a.output / "failure.json", failure)
        summary = a.output / "run.json"
        if summary.is_file():
            original = json.loads(summary.read_bytes())
            original.update(status="FAIL", runtime_qualified=False,
                            failure_sha256=sha(a.output / "failure.json"))
            try:
                save(summary, original)
            except OSError as error:
                # The preallocated terminal receipt already records failure;
                # an out-of-space summary update must preserve the last JSON.
                print("terminal failure retained; summary update failed: " + str(error), file=sys.stderr)
        raise


if __name__ == "__main__":
    main()
