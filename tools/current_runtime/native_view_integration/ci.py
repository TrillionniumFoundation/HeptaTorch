#!/usr/bin/env python3
"""Cold-build 898 twice and require all nineteen inherited and eight additional observers."""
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
REPOSITORY = HERE.parents[2]
PARENT_SOURCE = "6df4945741e60f7d750b9884b47e2a67fd95d681cbd49fe76e3e94ce4df43ebd"
PARENT_IMAGE = "efa3e7164d6ad6a78f99d8632548585c43fe127713a3d4b967b2f5b340b894d4"
COMPILER = "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"
LINKER = "761a941fd7a2d53eb9b45869fcfc20e970640e9dd11d60f7c61a89812b61d74e"
ORACLE_VERSION = "2.15.0+cpu"
ORACLE_PREFLIGHT = r'''
import json
from pathlib import Path
import sys

entry = Path(sys.argv[1]).absolute()
prefix, base = Path(sys.prefix).resolve(), Path(sys.base_prefix).resolve()
checks = {"virtual_environment": prefix != base,
          "requested_environment": prefix == entry.parent.parent.resolve()}
result = {"schema": "heptatorch.native-oracle-environment.v1",
          "requested_entry": str(entry), "executable": sys.executable,
          "prefix": str(prefix), "base_prefix": str(base),
          "expected_torch_version": sys.argv[2], "checks": checks,
          "full_oracle_provenance_checks_pending": True, "runtime_qualified": False}
try:
    import torch
    torch_file = Path(torch.__file__).resolve()
    result.update(torch_file=str(torch_file), torch_version=str(torch.__version__))
    checks.update(torch_belongs_to_environment=torch_file.is_relative_to(prefix),
                  locked_torch_version=str(torch.__version__) == sys.argv[2])
except Exception as error:
    result["import_error"] = type(error).__name__ + ": " + str(error)
    checks.update(torch_belongs_to_environment=False, locked_torch_version=False)
passed = all(checks.values())
result["status"] = "PASS_ORACLE_ENVIRONMENT_ONLY" if passed else "FAIL"
print(json.dumps(result, sort_keys=True), flush=True)
if not passed:
    print("oracle environment preflight failed: " + json.dumps(result, sort_keys=True), file=sys.stderr)
sys.exit(0 if passed else 2)
'''
SUITES = ("direct-half-view", "half-view-arithmetic", "half-view-unary", "half-view-sqrt",
          "half-view-abs", "half-sigmoid", "half-tanh", "half-exp")
ORIGINAL19 = ("unary", "half-scalar", "half-rank2", "half-transpose", "qualify", "mixed",
              "retain", "seed_layouts", "square", "square-seed-layouts", "reciprocal-autograd",
              "reciprocal-strided", "reciprocal-seed-layouts", "half-rounding", "half-sign",
              "half-square", "half-reciprocal", "half-sqrt", "empty-f32-view")
CASE_COUNTS = {"direct-half-view": 1843, "half-view-arithmetic": 844, "half-view-unary": 2184,
               "half-view-sqrt": 422, "half-view-abs": 336, "half-sigmoid": 916, "half-tanh": 1120, "half-exp": 871}


def need(condition, message):
    if not condition:
        raise ValueError(message)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def save(path, value):
    temporary = path.with_name(path.name + ".pending")
    try:
        with temporary.open("x") as stream:
            stream.write(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
    except BaseException:
        temporary.unlink(missing_ok=True)
        raise


def load_projection():
    spec = importlib.util.spec_from_file_location("native_view_ci_projection", HERE / "project.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def load_inherited_ci():
    spec = importlib.util.spec_from_file_location("native_view_inherited_ci", HERE / "inherited_ci.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def load_storage():
    spec = importlib.util.spec_from_file_location("native_view_storage", HERE / "storage.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def validate_report(name, report, source, image):
    need(report["status"] == "SCOPED_PASS", "complete additional observer failed: " + name)
    need(report["source_sha256"] == source and report["native_sha256"] == image,
         "additional observer used another candidate: " + name)
    need(len(report["oracle_checks"]) == 11 and all(v is True for v in report["oracle_checks"].values()),
         "all eleven independent oracle provenance checks are required: " + name)
    count = report["cases"] if name == "direct-half-view" else report["case_count"]
    need(count == CASE_COUNTS[name], "the entire additional case corpus is required: " + name)
    if name == "direct-half-view":
        need(report["required_cases"] == 1843 and report["newly_accepted_half_cases"] == 1600 and
             report["exhaustive_cases"] == 4 and report["view_backward_cases"] == 81 and
             report["parent_native_sha256"] == PARENT_IMAGE and len(report["controls"]) == 34 and
             len(report["resource_controls"]) == 2 and
             all(r["identical_request_recovered"] and r["owner_unchanged_at_failure"]
                 for r in report["resource_controls"]),
             "all direct-view predecessor, mutation and allocation controls are required")
    else:
        need(len(report["cases"]) == count and
             sum(row["elements"] for row in report["cases"]) == report["elements"],
             "additional observer case ledger differs: " + name)
        sizes = {"half-view-arithmetic": (4, 4, 12), "half-view-unary": (6, 6, 9),
                 "half-view-sqrt": (2, 2, 6), "half-view-abs": (2, 2, 7),
                 "half-sigmoid": (2, 2, 7), "half-tanh": (2, 2, 7), "half-exp": (2, 2, 7)}[name]
        need(tuple(len(report[k]) for k in ("mutation_controls", "resource_controls", "transports")) == sizes,
             "all original mutation, resource and terminal controls are required: " + name)
        if name in ("half-view-arithmetic", "half-view-sqrt"):
            need(all(r["status"] == 3 and r["owner_unchanged"] and r["identical_request_recovered"]
                     for r in report["resource_controls"]), "actual allocation recovery missing: " + name)
        else:
            need(report["different_cases"] == 0 and not report["minimal"] and
                 report["two_cold_builds_identical"] and len(report["non_half_fallbacks"]) == 2,
                 "complete numerical corpus, cold builds and original other-dtype routes are required: " + name)
        if name in ("half-view-abs", "half-sigmoid", "half-tanh", "half-exp"):
            accepted = 12 if name == "half-view-abs" else 0
            need(report["legacy_case_count"] == len(report["legacy_cases"]) == 72 and
                 report["legacy_accepted"] == accepted and report["legacy_refused"] == 72 - accepted and
                 len(report["budget_controls"]) == 2,
                 "actual original predecessor behavior and all bounded controls are required: " + name)
        if name == "half-view-unary":
            need(set(report["operations"]) == {5, 6, 19, 20, 21, 22, 27},
                 "all seven Half unary routes are required")
        if name in ("half-sigmoid", "half-tanh", "half-exp"):
            expected_elements = {"half-sigmoid": 970686, "half-tanh": 977418, "half-exp": 969201}[name]
            census = report["actual_input_encoding_census"]
            need(report["elements"] == expected_elements and report["mathematical_reference_checked"] >= 900000 and
                 all(all(row.values()) for row in report["mathematical_self_checks"].values()),
                 "complete independent mathematical activation reference is required: " + name)
            need(len(census) == 6 and all(row["each_encoding_once"] and row["unique_encodings"] == 65536
                                        for row in census), "complete actual encoding census is required: " + name)
            paths = {"all-encodings-vector", "all-encodings-scalar", "all-encodings-31-element-tails"}
            for dtype in (5, 6):
                rows = [row for row in report["cases"] if row["dtype"] == dtype]
                need({r["geometry"]["name"] for r in rows if r["geometry"]["name"] in paths} == paths,
                     "missing exhaustive activation path")
                for path in ("all-encodings-vector", "all-encodings-scalar"):
                    selected = [r for r in rows if r["geometry"]["name"] == path]
                    need(sum(r["elements"] for r in selected) == 65536 and
                         {r["geometry"]["all_words_start"] for r in selected} == {0, 32768},
                         "incomplete full-encoding activation path")
                tails = [r for r in rows if r["geometry"]["name"] == "all-encodings-31-element-tails"]
                need(len(tails) == 1 and tails[0]["elements"] == 65565 and
                     tails[0]["geometry"]["strides"] == [32, 1], "incomplete activation scalar-tail path")
    return count


def run(args):
    projection = load_projection()
    need(tuple(projection.load("native_integration/ci.py").SUITES) == ORIGINAL19,
         "the inherited nineteen required observers must remain explicitly recorded")
    parent = args.prepared_runtime / "candidate"
    compiler = args.prepared_runtime / "inputs/stack-module-compiler"
    linker = args.prepared_runtime / "inputs/generator-session-linker"
    fixed = ((parent / "aggregate.hepta", PARENT_SOURCE), (parent / "native/runtime.hepta", PARENT_SOURCE),
             (parent / "native/heptatorch", PARENT_IMAGE), (compiler, COMPILER), (linker, LINKER))
    watched = {str(path): sha(path) for path in HERE.iterdir() if path.is_file()}
    for path, digest in fixed:
        need(sha(path) == digest, "fixed preparation input differs: " + str(path))
        watched[str(path)] = digest
    watched[str(args.install_report)] = sha(args.install_report)
    for relative, digest in projection.pins().items():
        projection.pinned(relative)
        watched[str(RUNTIME / relative)] = digest
    report = {"schema": "heptatorch.native-view-integration-run.v1", "status": "RUNNING",
              "required_suites": list(ORIGINAL19 + SUITES), "phase": "oracle-preflight",
              "required_additional_suites": list(SUITES), "original19_required_suites": list(ORIGINAL19),
              "original19_qualification_pending": True, "full_candidate_qualified": False,
              "source_inputs": watched, "processes": [], "suites": [],
              "native_output": str(args.output), "observer_output": str(args.observer_output),
              "jobs": args.jobs, "initial_free_bytes": args.initial_free_bytes,
              "initial_observer_free_bytes": args.initial_observer_free_bytes,
              "storage_preflight_sha256": sha(args.output / "storage-preflight.json"),
              "minimum_native_free_bytes": args.minimum_native_free_bytes,
              "minimum_observer_free_bytes": args.minimum_observer_free_bytes,
              "separate_output_filesystems": args.separate_output_filesystems,
              "oracle_lock": str(args.oracle_lock) if args.oracle_lock else None,
              "canonical_credit": False, "full_pytorch_rewrite_complete": False}
    save(args.output / "run.json", report)
    env = dict(os.environ, ATEN_CPU_CAPABILITY="avx2", OMP_NUM_THREADS="1",
               MKL_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
    core = [sys.executable, "-I", "-S", "-B"]

    def stage(name, command, oracle=False, json_output=None):
        save(args.output / "logs" / (name + ".storage.json"),
             load_storage().check(args.output, args.observer_output, stage=name))
        argv = [str(value) for value in command]
        stdout, stderr = [args.output / "logs" / (name + suffix) for suffix in (".stdout", ".stderr")]
        print(json.dumps({"stage": name, "status": "RUNNING"}), flush=True)
        started, timed_out = time.monotonic(), False
        lock = args.oracle_lock.open("a+b") if oracle and args.oracle_lock else nullcontext()
        with lock as held:
            if held is not None:
                fcntl.flock(held.fileno(), fcntl.LOCK_EX)
            with stdout.open("xb") as out, stderr.open("xb") as err:
                child = subprocess.Popen(argv, cwd=REPOSITORY, env=env, stdout=out, stderr=err,
                                         start_new_session=True)
                try:
                    child.wait(timeout=1800)
                except subprocess.TimeoutExpired:
                    timed_out = True
                    os.killpg(child.pid, signal.SIGTERM)
                    try:
                        child.wait(timeout=5)
                    except subprocess.TimeoutExpired:
                        os.killpg(child.pid, signal.SIGKILL)
                        child.wait()
        row = {"name": name, "argv": argv, "exit_code": child.returncode,
               "seconds": time.monotonic() - started, "timed_out": timed_out,
               "stdout_EOF": True, "stderr_EOF": True,
               "stdout_sha256": sha(stdout), "stderr_sha256": sha(stderr)}
        save(args.output / "logs" / (name + ".process.json"), row)
        report["processes"].append(row)
        save(args.output / "run.json", report)
        if json_output is not None:
            # Keep the environment diagnosis even when the child exits with a
            # refusal status; the process receipt has already been persisted.
            save(json_output, json.loads(stdout.read_bytes()))
        need(child.returncode == 0 and not timed_out,
             "native view integration stage failed: " + name + "\n" + stderr.read_text()[-8000:])

    def build(name, directory):
        stage(name, [*core, RUNTIME / "build.py", "--manifest", directory / "source/manifest.json",
                     "--source-root", directory / "source", "--compiler", compiler,
                     "--linker", linker, "--output", directory / "native"])

    preflight_path = args.output / "oracle-preflight.json"
    stage("storage-controls", [*core, HERE / "storage_controls.py", "--output",
                               args.output / "storage-controls.json"])
    stage("oracle-preflight", [args.oracle_python, "-I", "-B", "-c", ORACLE_PREFLIGHT,
                              args.oracle_python, ORACLE_VERSION], oracle=True, json_output=preflight_path)
    preflight = json.loads(preflight_path.read_bytes())
    need(preflight["status"] == "PASS_ORACLE_ENVIRONMENT_ONLY" and
         preflight["torch_version"] == ORACLE_VERSION and len(preflight["checks"]) == 4 and
         all(value is True for value in preflight["checks"].values()),
         "the requested virtual environment and its locked Torch installation are required")
    report.update(oracle_preflight_sha256=sha(preflight_path), phase="source-controls")
    save(args.output / "run.json", report)
    stage("source-controls", [*core, HERE / "source_controls.py", "--parent-source", parent / "aggregate.hepta",
                              "--output", args.output / "source-controls.json"])
    report["phase"] = "inherited19"
    save(args.output / "run.json", report)
    # This executes the complete pinned original coordinator with a verified
    # whole-file inverse. It builds both candidates and every original parent,
    # then runs all nineteen original numerical matrices on this new image.
    inherited = load_inherited_ci().run(args)
    first, second = args.output / "first", args.output / "second"
    builds = [json.loads((directory / "native/build.json").read_bytes()) for directory in (first, second)]
    need(all(b["status"] == "PASS_NATIVE_BUILD_ONLY" and b["functions"] == 898 and len(b["units"]) == 17
             for b in builds), "both cold builds must contain the entire 898-function candidate")
    need(builds[0]["source_sha256"] == builds[1]["source_sha256"] and
         builds[0]["native_sha256"] == builds[1]["native_sha256"] and builds[0]["units"] == builds[1]["units"],
         "complete source, all seventeen objects and ELF must match across cold builds")
    need(inherited["status"] == "SCOPED_PASS" and not inherited["original19_qualification_pending"] and
         inherited["all_suites_same_image"] and inherited["original_inherited_frames"] == 59810 and
         len(inherited["suites"]) == 19 and {row["suite"] for row in inherited["suites"]} == set(ORIGINAL19) and
         inherited["source_sha256"] == builds[0]["source_sha256"] and
         inherited["native_sha256"] == builds[0]["native_sha256"] and
         all(row["source_sha256"] == builds[0]["source_sha256"] and
             row["native_sha256"] == builds[0]["native_sha256"] for row in inherited["suites"]),
         "all nineteen actual original observers must qualify this exact shared image")
    inherited_path = args.output / "inherited19.json"
    inherited_digest = sha(inherited_path)
    report["suites"].extend(inherited["suites"])
    report.update(source_sha256=builds[0]["source_sha256"], native_sha256=builds[0]["native_sha256"],
                  functions=898, units=17, two_cold_builds_identical=True, phase="additional8",
                  inherited19_report_sha256=inherited_digest, original19_qualification_pending=False,
                  original_inherited_frames=inherited["original_inherited_frames"],
                  observed_inherited_frames=inherited["observed_inherited_frames"],
                  legacy_refusal_successors=10)
    save(args.output / "run.json", report)
    for name in ("abs", "activation"):
        directory = args.output / (name + "-predecessor")
        stage(name + "-predecessor-projection", [*core, HERE / "project.py", "--parent-source",
              parent / "aggregate.hepta", "--predecessor", name, "--output", directory])
        build(name + "-predecessor-build", directory)
    for name in SUITES:
        output = args.observer_output / "observers" / name
        argv = [args.oracle_python, "-I", "-B", HERE / "replay.py", name,
                "--parent-source", parent / "aggregate.hepta", "--build", first / "native",
                "--install-report", args.install_report, "--output", output]
        if name == "direct-half-view":
            argv += ["--repository", REPOSITORY, "--parent-build", parent / "native"]
        else:
            argv += ["--second-build", second / "native"]
            if name in ("half-view-arithmetic", "half-view-sqrt"):
                argv += ["--parent", parent / "native/heptatorch"]
            elif name in ("half-view-abs", "half-sigmoid", "half-tanh", "half-exp"):
                old = "abs" if name == "half-view-abs" else "activation"
                argv += ["--predecessor-build", args.output / (old + "-predecessor/native")]
        stage("observe-" + name, argv, oracle=True)
        path = output / ("report.json" if name == "direct-half-view" else "result.json")
        result = json.loads(path.read_bytes())
        count = validate_report(name, result, report["source_sha256"], report["native_sha256"])
        adapter = json.loads((output / "observer-adapter.json").read_bytes())
        need(adapter["replacement_sites"] == (1 if name == "direct-half-view" else 2) and
             adapter["whole_observer_inverse_verified"] and
             adapter["required_units"] == 17 and adapter["only_source_and_complete_object_admission_changed"] and
             adapter["original_numeric_ownership_resource_and_predecessor_checks_unchanged"],
             "the full unchanged independent observer is required: " + name)
        report["suites"].append({"suite": name, "status": "SCOPED_PASS", "cases": count,
                                "report_sha256": sha(path), "source_sha256": result["source_sha256"],
                                "native_sha256": result["native_sha256"],
                                "observer_adapter_sha256": sha(output / "observer-adapter.json")})
        save(args.output / "run.json", report)
    need(len(report["suites"]) == 27 and {row["suite"] for row in report["suites"]} == set(ORIGINAL19 + SUITES),
         "all twenty-seven observers are required on the same cold-built image")
    need(sha(inherited_path) == inherited_digest, "completed inherited nineteen-suite qualification changed")
    need(all(sha(path) == digest for path, digest in watched.items()), "executed input changed during qualification")
    for directory, built in zip((first, second), builds):
        need(sha(directory / "native/runtime.hepta") == built["source_sha256"] and
             sha(directory / "native/heptatorch") == built["native_sha256"] and
             all(sha(directory / "native" / (unit["name"] + ".o")) == unit["object_sha256"]
                 for unit in built["units"]), "cold-built native output changed")
    report.update(status="SCOPED_PASS", phase="complete", all_suites_same_image=True,
                  all_additional_suites_same_image=True, original19_qualification_pending=False,
                  full_candidate_qualified=True, additional_cases=sum(CASE_COUNTS.values()),
                  inputs_unchanged=True,
                  qualification_scope="All 27 declared finite component matrices on this exact shared source and ELF")
    save(args.output / "run.json", report)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("prepared-runtime", "install-report", "output"):
        parser.add_argument("--" + name, type=lambda x: Path(x).resolve(), required=True)
    # Resolving bin/python follows the virtualenv symlink to the system binary
    # and discards its environment selection. Preserve the requested entry.
    parser.add_argument("--oracle-python", type=lambda x: Path(x).absolute(), required=True)
    parser.add_argument("--jobs", choices=(1, 2), type=int, default=1,
                        help="Maximum simultaneous inherited Torch observers")
    parser.add_argument("--oracle-lock", type=lambda x: Path(x).absolute())
    parser.add_argument("--observer-output", type=lambda x: Path(x).resolve(),
                        help="Optional separate directory for complete original observer streams")
    args = parser.parse_args()
    need(not sys.flags.optimize and args.output != REPOSITORY and REPOSITORY not in args.output.parents,
         "unoptimized Python and a new output outside the checkout are required")
    args.output.mkdir(parents=True, exist_ok=False)
    if args.observer_output is None:
        args.observer_output = args.output
    need(args.observer_output != REPOSITORY and REPOSITORY not in args.observer_output.parents,
         "observer output must be outside the checkout")
    if args.observer_output != args.output:
        args.observer_output.mkdir(parents=True, exist_ok=False)
    (args.output / "logs").mkdir()
    (args.observer_output / "observers").mkdir()
    reserved = args.output / "failure-reserve.bin"
    with reserved.open("xb") as stream:
        stream.write(b" " * (1 << 20))
        stream.flush()
        os.fsync(stream.fileno())
    try:
        filesystem = os.statvfs(args.output)
        observer_filesystem = os.statvfs(args.observer_output)
        args.initial_free_bytes = filesystem.f_bavail * filesystem.f_frsize
        args.initial_observer_free_bytes = observer_filesystem.f_bavail * observer_filesystem.f_frsize
        args.native_filesystem_device = args.output.stat().st_dev
        args.observer_filesystem_device = args.observer_output.stat().st_dev
        args.separate_output_filesystems = args.native_filesystem_device != args.observer_filesystem_device
        storage = load_storage().check(args.output, args.observer_output, stage="entry", entry=True)
        args.minimum_native_free_bytes = storage["native_required_bytes"]
        args.minimum_observer_free_bytes = storage["observer_required_bytes"]
        save(args.output / "storage-preflight.json", storage)
        report = run(args)
        reserved.unlink()
        print(json.dumps({key: report[key] for key in
                         ("status", "functions", "additional_cases", "native_sha256",
                          "original19_qualification_pending", "full_candidate_qualified")}))
    except BaseException:
        summary = args.output / "run.json"
        report = json.loads(summary.read_bytes()) if summary.is_file() else {}
        failure = {"status": "FAIL", "traceback": traceback.format_exc(), "full_candidate_qualified": False,
                   "original19_qualification_pending": report.get("original19_qualification_pending", True)}
        raw = (json.dumps(failure, indent=2, sort_keys=True) + "\n").encode()
        need(len(raw) <= 1 << 20, "terminal failure exceeds reserved capacity")
        with reserved.open("r+b") as stream:
            stream.write(raw)
            stream.truncate(len(raw))
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(reserved, args.output / "failure.json")
        if summary.is_file():
            report.update(status="FAIL", full_candidate_qualified=False,
                          failure_sha256=sha(args.output / "failure.json"))
            try:
                save(summary, report)
            except OSError:
                pass  # The separately reserved terminal failure is already durable.
        raise


if __name__ == "__main__":
    main()
