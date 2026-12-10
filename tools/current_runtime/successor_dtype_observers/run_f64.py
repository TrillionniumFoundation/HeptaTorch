#!/usr/bin/env python3
"""Run unchanged F64-48 and its full original physical reader with unique custody."""
import argparse
import ast
import fcntl
import hashlib
import json
from pathlib import Path
import stat
import sys
import traceback
import types

PROFILE = "6f29b2e1b1764748808d56d115bdda10782aff5040343f006468ae23f8d1cc55"
RUNTIME = "7f45ce3ec85d9f20297bef83711625975279bcb72768a96aa024f65000a3c5a1"
SUPERVISOR = "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
COORDINATOR = "4e12bef629d83d79ec62129ed337720593037976407264cff33d250422d002df"
F64_WRAPPER = "6f50f4f5dda6f5eb06a34e21a427713bdc4bd3d9edb90ad7de8ca63b7f812657"
F64_READER = "773497217489596aba689468a9a3748aeed2b152586c1f1d8188a4d5fc5cdec5"
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def need(value, message):
    if not value:
        raise ValueError("unique-custody F64-48: " + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def load(path, role, expected):
    raw = Path(path).read_bytes()
    need(expected is None or sha(raw) == expected, "complete helper identity: " + str(path))
    value = types.ModuleType(role)
    value.__file__ = str(path)
    sys.modules[role] = value
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value


def dump(path, value):
    with path.open("w") as stream:
        json.dump(value, stream, indent=2, sort_keys=True, allow_nan=False)
        stream.write("\n")


def successful(receipt):
    return (receipt["started"] is True and receipt["exit_code"] == 0
        and receipt["stdout_EOF"] is receipt["stderr_EOF"] is True
        and receipt["stderr_bytes"] == 0 and not receipt.get("forced_cleanup")
        and not receipt.get("timed_out") and not receipt.get("execution_error")
        and not receipt.get("cleanup_errors") and not receipt.get("running_descendants_after_cleanup"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("prepared", "legacy-native-directory", "torch-python", "oracle-lock", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--expected-preparation-sha256", required=True)
    parser.add_argument("--expected-physical-reference-sha256", required=True)
    parser.add_argument("--expected-successor-preparation-sha256", required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12),
         "isolated unoptimized CPython3.12 -I -S -B")
    prepared = args.prepared.resolve(strict=True)
    repository = prepared / "candidate"
    previous = args.legacy_native_directory.resolve(strict=True)
    output = args.output.absolute()
    need(output.resolve() == output and not output.exists(), "fresh independent physical execution")
    output.mkdir(parents=True)
    common = load(ROOT / "tools/current_runtime/successor_admission/profile.py",
                  "f64_sqrt_full_inputs", PROFILE)
    inputs = common.Inputs()
    inputs.bind(Path(__file__).resolve())
    inputs.bind(HERE / "prepare_unique_reference.py")
    contract = json.loads(inputs.bind(HERE / "f64-source-contract.json"))
    for name, digest in contract["inputs"].items():
        inputs.bind(HERE / name, digest)
    successor = json.loads(inputs.bind(prepared / "f64-successor-preparation.json",
                                      args.expected_successor_preparation_sha256))
    need(successor["status"] == "PREPARED_ALL206_AND_EXACT_ORIGINAL87_SQRT_SOURCE_ONLY"
         and successor["all206_whole_file_inverses_verified"] is True
         and successor["original87_recipe_bytes_changed"] is False
         and successor["original48_numeric_boundary_and_allocation_recipes_changed"] is False
         and successor["original_physical_unique_file_predicates_changed"] is False,
         "complete actual-source and explicit original87 successor preparation")
    base = json.loads(inputs.bind(prepared / "preparation.json", args.expected_preparation_sha256))
    physical = json.loads(inputs.bind(prepared / "unique-reference-preparation.json",
                                     args.expected_physical_reference_sha256))
    need(base["status"] == "PREPARED_ALL206_SOURCE_INVERSES_ONLY"
         and base["original_files"] == base["whole_file_inverse_files"] == 206,
         "all original observer sources retain complete inverses")
    need(physical["status"] == "PREPARED_COMPLETE_UNIQUE_FIXED_REFERENCE_INPUTS_ONLY"
         and physical["candidate"] == str(repository) and physical["files"] == 12570
         and physical["all_destination_link_counts_one"] is True
         and physical["original_unique_evidence_assertions_changed"] is False,
         "complete physical fixed-reference preparation without relaxed predicates")
    for row in physical["physical_copies"]:
        path = Path(row["destination_path"])
        raw = inputs.bind(path, row["sha256"])
        need(len(raw) == row["bytes"] and stat.S_IMODE(path.stat().st_mode) == row["mode"]
             and path.lstat().st_nlink == 1, "actual complete unique reference file")
    runtime_path = repository / "tools/current_runtime/successor_admission/runtime.py"
    runtime = load(runtime_path, "f64_sqrt_original_runtime", RUNTIME)
    profile = runtime.profile(inputs.bind)
    runtime.bind_actual_build(Path(profile["build_directory"]), inputs)
    for relative, digest in (("tests/current_runtime_f64_fixtures.py", F64_WRAPPER),
                             ("tests/current_runtime_f64_readback.py", F64_READER),
                             ("tests/qualify_current_runtime.py", COORDINATOR)):
        raw = inputs.bind(repository / relative, digest)
        runtime.restore_observer(relative, raw, inputs.bind)
    coordinator_path = repository / "tests/qualify_current_runtime.py"
    coordinator_raw = inputs.bind(coordinator_path, COORDINATOR)
    keep = {"require", "sha", "dump", "Inputs", "observer_intent", "check_observer_intent"}
    nodes = [node for node in ast.parse(coordinator_raw).body
             if isinstance(node, (ast.FunctionDef, ast.ClassDef)) and node.name in keep]
    need({node.name for node in nodes} == keep, "exact original pre-execution intent functions")
    namespace = dict(Path=Path, hashlib=hashlib, json=json, stat=stat)
    exec(compile(ast.Module(body=nodes, type_ignores=[]), str(coordinator_path), "exec",
                 dont_inherit=True, optimize=0), namespace)
    observer_inputs = namespace["Inputs"]()
    supervisor = load(repository / "tests/current_runtime_process.py",
                      "f64_sqrt_unchanged_supervisor", SUPERVISOR)
    python = str(Path(sys.executable).resolve(strict=True))
    base_argv = [python, "-I", "-S", "-B"]
    result = dict(schema="heptatorch.successor.f64-original87-sqrt-execution.v1", status="RUNNING",
        source_sha256=profile["source_sha256"], native_sha256=profile["native_sha256"],
        build_sha256=profile["build_sha256"], stages=[],
        source_preparation_sha256=args.expected_preparation_sha256,
        physical_reference_preparation_sha256=args.expected_physical_reference_sha256,
        original_reader_sha256=F64_READER, original_unique_file_predicates_changed=False,
        original48_numeric_boundary_allocation_recipes_changed=False, original_87_entry_requests_preserved=True,
        source_successor_preparation_sha256=args.expected_successor_preparation_sha256,
        original_sqrt_refusal_credited=False, explicit_sqrt_successor=True,
        old_failed_run_rewritten=False, historical_native_PASS_transferred=False,
        full_pytorch_rewrite_complete=False)

    def save():
        dump(output / "report.json", result)

    def execute(name, command, timeout, intent=False):
        directory = output / (name + "-execution")
        directory.mkdir()
        expected = None
        if intent:
            expected, intent_row = namespace["observer_intent"](command, directory, observer_inputs)
        print(json.dumps(dict(stage=name, state="starting", argv=command)), flush=True)
        receipt = supervisor.execute(command, directory, timeout, cwd=repository)
        row = dict(name=name, argv=command, receipt=receipt)
        if intent:
            namespace["check_observer_intent"](expected, receipt, directory, observer_inputs)
            row["intent"] = intent_row
        result["stages"].append(row)
        if name.startswith("reference-"):
            dump(directory / "process.json", receipt)
        save()
        need(successful(receipt), "complete original supervisor success and EOF: " + name)
        print(json.dumps(dict(stage=name, state="completed")), flush=True)
        return directory

    code = 1
    try:
        save()
        reference_stages = [
            ("strict-sqrt2", "tests/public_f64_sqrt_controls/run.py"),
            ("strict-semantic16", "tools/current_runtime/canonical927_integration/semantic_reference_runner.py"),
            ("strict-typed10", "tests/typed_relu_controls/run.py"),
            ("strict-half-view2", "tests/f64_half_controls/run.py"),
        ]
        with args.oracle_lock.open("a+b") as lock:
            fcntl.flock(lock.fileno(), fcntl.LOCK_EX)
            for name, relative in reference_stages:
                inputs.bind(repository / relative)
                execute(name, base_argv + [str(repository / relative), "--torch-python",
                    str(args.torch_python.absolute()), "--output", str(output / name)], 1200)
        families = []
        with args.oracle_lock.open("a+b") as lock:
            fcntl.flock(lock.fileno(), fcntl.LOCK_EX)
            for family, label in (("wide_neg", "wide-neg405"),
                                  ("public_f64_arithmetic", "public-f64-arithmetic2541")):
                reference_output = output / "references" / label
                script = repository / "tests" / family / "reference.py"
                inputs.bind(script)
                execution = execute("reference-" + label,
                    [str(args.torch_python.absolute()), "-B", str(script),
                     "--output", str(reference_output)], 300)
                families.append(dict(root=reference_output, execution=execution))
            # The original strict view reference requires its actual original
            # supervising run.py. Execute that complete existing gate, including
            # its 1124 cases / 1175 native sessions, before borrowing its two
            # exact view rows for the original87 recipe.
            mandatory = output / "mandatory-F64"
            execute("mandatory-F64", base_argv + [str(repository / "tests/f64_view/run.py"),
                "--build-directory", profile["build_directory"], "--expected-build-sha256",
                profile["build_sha256"], "--torch-python", str(args.torch_python.absolute()),
                "--output", str(mandatory)], 3600)
            mandatory_raw = inputs.bind(mandatory / "report.json")
            mandatory_report = json.loads(mandatory_raw)
            need(mandatory_report["status"] == "PASS_NATIVE_F64_VIEW"
                 and mandatory_report["cases"] == 1124 and mandatory_report["native_sessions"] == 1175
                 and mandatory_report["failures"] == [],
                 "all original mandatory F64 native cases and strict companion view reference")
            result["mandatory_F64_report_sha256"] = sha(mandatory_raw)
            families.append(dict(root=mandatory / "reference", execution=mandatory / "reference-execution"))
        wrapper = load(repository / "tests/current_runtime_f64_fixtures.py",
                       "f64_sqrt_original_command_constructor", F64_WRAPPER)
        reference = dict(source=previous / "f64-48-source",
                         report=previous / "references/f64-48/report.json")
        native = output / "native"
        command = base_argv + [str(repository / "tests/current_runtime_f64_fixtures.py")]
        command += wrapper.reader_cli(repository, Path(profile["build_directory"]),
            profile["build_sha256"], reference, *families)
        command += ["--output", str(native)]
        native_execution = execute("native", command, 1200, intent=True)
        raw = inputs.bind(native / "report.json")
        observed = json.loads(raw)
        need(observed["status"] == "PASS" and observed["native_children"] == 48
             and observed["failures"] == [] and observed["native_executed"] is True,
             "all48 original native children actually passed")
        result["native_report_sha256"] = sha(raw)
        readback = output / "readback/report.json"
        execute("readback", base_argv + [str(repository / "tests/current_runtime_f64_readback.py"),
            "--repository", str(repository),
            "--build-directory", profile["build_directory"], "--directory", str(native),
            "--reader-directory", str(reference["source"]),
            "--reference-directory", str(reference["report"].parent),
            "--execution-directory", str(native_execution), "--expected-build-sha256",
            profile["build_sha256"], "--output", str(readback)], 1800)
        raw = inputs.bind(readback)
        proof = json.loads(raw)
        need(proof["status"] == "PASS_PHYSICAL_F64_48" and proof["cases"] == 48
             and proof["original_counts"] == dict(numeric=33, boundary=12, entry=1, allocation=2)
             and proof["original_refusal_recipes"] == 87 and proof["retained_refusals"] == 60
             and proof["actual_sqrt_successors"] == 1 and proof["actual_numeric_successors"] == 25
             and proof["actual_view_successors"] == 2 and proof["original_OOM_controls"] == 2
             and proof["all_physical_inputs_unchanged"] is True
             and proof["native_executed_by_qualifier"] is proof["Torch_executed_by_qualifier"] is False,
             "complete unchanged original physical numerical and Owner replay")
        for row in physical["physical_copies"]:
            path = Path(row["destination_path"])
            need(path.lstat().st_nlink == 1, "all fixed custody files still physically unique")
            inputs.bind(path, row["sha256"])
        inputs.recheck()
        runtime.bind_actual_build(Path(profile["build_directory"]), inputs)
        result.update(status="PASS_ACTUAL_F64_48_WITH_SQRT_SUCCESSOR_AND_COMPLETE_PHYSICAL_READBACK",
            cases=48, native_frames=observed["frames"], readback_checks=proof["checks"],
            readback_report_sha256=sha(raw), native_children=48,
            physical_readback_imported_Torch=False, physical_readback_executed_native=False)
        code = 0
    except BaseException:
        result.update(status="FAIL", error=traceback.format_exc())
        traceback.print_exc()
    finally:
        result["inputs"] = inputs.records
        result["original_observer_intent_inputs"] = observer_inputs.records
        save()
    print(json.dumps({key:result.get(key) for key in ("status", "cases", "native_frames", "readback_checks")}), flush=True)
    return code


if __name__ == "__main__":
    raise SystemExit(main())
