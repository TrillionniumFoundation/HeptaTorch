#!/usr/bin/env python3
"""Run unchanged Half47 and its full original physical reader with unique custody."""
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
HALF_WRAPPER = "4c7790ca34799060e9ceb94552ad7f45e7d1feb2c37cf303f46dcfd1985facf5"
HALF_READER = "6455b29328c9f521ca554064a775f34f241f7352e58b774ed8d251f67eb50bdb"
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def need(value, message):
    if not value:
        raise ValueError("unique-custody Half47: " + message)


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
    for name in ("prepared", "legacy-native-directory", "torch-python", "oracle-lock", "output", "strict-preparation"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--expected-preparation-sha256", required=True)
    parser.add_argument("--expected-physical-reference-sha256", required=True)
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
                  "half_unique_full_inputs", PROFILE)
    inputs = common.Inputs()
    inputs.bind(Path(__file__).resolve())
    inputs.bind(HERE / "prepare_unique_reference.py")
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
    runtime = load(runtime_path, "half_unique_original_runtime", RUNTIME)
    profile = runtime.profile(inputs.bind)
    runtime.bind_actual_build(Path(profile["build_directory"]), inputs)
    for relative, digest in (("tests/current_runtime_half_fixtures.py", HALF_WRAPPER),
                             ("tests/current_runtime_half_readback.py", HALF_READER),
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
                      "half_unique_unchanged_supervisor", SUPERVISOR)
    python = str(Path(sys.executable).resolve(strict=True))
    base_argv = [python, "-I", "-S", "-B"]
    result = dict(schema="heptatorch.successor.unique-half47-execution.v2", status="RUNNING",
        source_sha256=profile["source_sha256"], native_sha256=profile["native_sha256"],
        build_sha256=profile["build_sha256"], stages=[],
        source_preparation_sha256=args.expected_preparation_sha256,
        physical_reference_preparation_sha256=args.expected_physical_reference_sha256,
        original_reader_sha256=HALF_READER, original_unique_file_predicates_changed=False,
        original_numeric_and_owner_predicates_changed=False, original_239_entry_requests_preserved=True,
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
        # Keep the completed three fresh strict companion observations from
        # the failed native-admission attempt. Their complete producer records,
        # locators and wheel custody are re-read by the unchanged original
        # native helpers. That earlier native failure is never promoted to PASS.
        prior_run = args.strict_preparation.resolve(strict=True)
        prior_raw = inputs.bind(prior_run / "report.json")
        prior = json.loads(prior_raw)
        names = ("strict-sqrt2", "strict-semantic16", "strict-typed10")
        selected = [row for row in prior["stages"] if row["name"] in names]
        need([row["name"] for row in selected] == list(names)
             and all(successful(row["receipt"]) for row in selected)
             and prior["source_preparation_sha256"] == args.expected_preparation_sha256
             and prior["physical_reference_preparation_sha256"] == args.expected_physical_reference_sha256,
             "same exact candidate and all three actual completed companion reference stages")
        result["retained_strict_companion_preparation"] = dict(
            path=str(prior_run), report_sha256=sha(prior_raw), original_run_status=prior["status"],
            stages=[dict(name=row["name"], argv=row["argv"]) for row in selected],
            historical_native_PASS_transferred=False)
        families = []
        with args.oracle_lock.open("a+b") as lock:
            fcntl.flock(lock.fileno(), fcntl.LOCK_EX)
            for family, count in (("half_mul", 312), ("half_neg", 371),
                                  ("half_addsub", 1006), ("half_div", 1196)):
                label = family.replace("_", "-") + str(count)
                reference_output = output / "references" / label
                script = repository / "tests" / family / "reference.py"
                inputs.bind(script)
                execution = execute("reference-" + label,
                    [str(args.torch_python.absolute()), "-B", str(script),
                     "--output", str(reference_output)], 300)
                families.append(dict(root=reference_output, execution=execution))
        wrapper = load(repository / "tests/current_runtime_half_fixtures.py",
                       "half_unique_original_command_constructor", HALF_WRAPPER)
        reference = dict(source=previous / "half47-source",
                         report=previous / "references/half47/report.json")
        native = output / "native"
        command = base_argv + [str(repository / "tests/current_runtime_half_fixtures.py")]
        command += wrapper.reader_cli(repository, Path(profile["build_directory"]),
            profile["build_sha256"], reference, *families)
        command += ["--output", str(native)]
        native_execution = execute("native", command, 1200, intent=True)
        raw = inputs.bind(native / "report.json")
        observed = json.loads(raw)
        need(observed["status"] == "PASS" and observed["native_children"] == 47
             and observed["failures"] == [] and observed["native_executed"] is True,
             "all47 original native children actually passed")
        result["native_report_sha256"] = sha(raw)
        readback = output / "readback/report.json"
        execute("readback", base_argv + [str(repository / "tests/current_runtime_half_readback.py"),
            "--suite", "half47", "--repository", str(repository),
            "--build-directory", profile["build_directory"], "--directory", str(native),
            "--reader-directory", str(reference["source"]),
            "--reference-directory", str(reference["report"].parent),
            "--execution-directory", str(native_execution), "--expected-build-sha256",
            profile["build_sha256"], "--output", str(readback)], 1800)
        raw = inputs.bind(readback)
        proof = json.loads(raw)
        need(proof["status"] == "PASS_PHYSICAL_HALF47" and proof["cases"] == 47
             and proof["original_counts"] == dict(numeric=26, boundary=16, entry=1, allocation=4, children=47)
             and proof["original_entry_requests"] == 239 and proof["retained_refusals"] == 145
             and proof["original_OOM_controls"] == 4
             and proof["all_physical_inputs_unchanged"] is True
             and proof["native_executed_by_qualifier"] is proof["Torch_executed_by_qualifier"] is False,
             "complete unchanged original physical numerical and Owner replay")
        for row in physical["physical_copies"]:
            path = Path(row["destination_path"])
            need(path.lstat().st_nlink == 1, "all fixed custody files still physically unique")
            inputs.bind(path, row["sha256"])
        inputs.recheck()
        runtime.bind_actual_build(Path(profile["build_directory"]), inputs)
        result.update(status="PASS_ACTUAL_HALF47_AND_UNCHANGED_FULL_PHYSICAL_READBACK",
            cases=47, native_frames=observed["frames"], readback_checks=proof["checks"],
            readback_report_sha256=sha(raw), native_children=47,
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
