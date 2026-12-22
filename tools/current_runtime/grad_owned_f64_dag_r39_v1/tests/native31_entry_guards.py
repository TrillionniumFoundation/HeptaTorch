#!/usr/bin/env python3
"""Exercise native31 entry refusals in an isolated copy of its public inputs."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import sys
import types

HOME_REL = "tools/current_runtime/grad_owned_f64_dag_r39_v1"

def require(value, message):
    if not value:
        raise ValueError(message)

def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()

def write(path, raw, replace=False):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".guard-pending") if replace else path
    with temporary.open("xb") as handle:
        os.fchmod(handle.fileno(), 0o600)
        require(handle.write(raw) == len(raw), "short guard write")
        handle.flush()
        os.fsync(handle.fileno())
    if replace:
        os.replace(temporary, path)
    require(path.read_bytes() == raw, "guard readback differs")

def load(path, raw, name):
    module = types.ModuleType(name)
    module.__file__ = str(path)
    exec(compile(raw, str(path), "exec"), module.__dict__)
    return module

def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}

def main():
    require(not sys.flags.optimize, "guard driver requires ordinary Python")
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--repository", type=Path, required=True)
    parser.add_argument("--completed-check", type=Path, required=True)
    parser.add_argument("--archive", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    repo, completed, archive, output = [Path(os.path.abspath(value)) for value in
        (args.repository, args.completed_check, args.archive, args.output)]
    require(not output.exists() and output.parent.is_dir(), "fresh guard output required")
    require(repo not in output.parents and output != repo, "guard output must be outside repository")
    home = repo / HOME_REL
    entry_raw = (home / "check.py").read_bytes()
    index_raw = (home / "CHECK_INPUTS.json").read_bytes()
    index = json.loads(index_raw)
    rows = {row["path"]: row for row in index["files"]}
    require(len(rows) == len(index["files"]) == 102, "complete 102-file index required")
    require(pin(entry_raw) == {key: rows[HOME_REL + "/check.py"][key] for key in ("bytes", "sha256")},
            "guard entry is not indexed")
    checker = load(home / "check.py", entry_raw, "guard_native31_entry")
    builder, original, bodies = checker.public_inputs(repo, home)
    checker.read(archive, builder.ARCHIVE)
    completed_raw, completed_state = checker.read(completed / "report.json")
    completed_report = checker.parse(completed_raw)
    require(completed_report["status"] == "PASS_GRAD_OWNED_F64_DAG_BUILD_AND_NATIVE31"
            and completed_report["native_sessions"] == 31
            and completed_report["native_frames"] == 729
            and completed_report["native_commands"] == 869, "actual passing native31 run required")
    supervisor = load(home / "process_supervisor.py", bodies[HOME_REL + "/process_supervisor.py"],
                      "guard_owned_supervisor")
    output.mkdir(mode=0o700)
    copy_repo = output / "repository"
    copy_repo.mkdir(mode=0o700)
    copy_home = copy_repo / HOME_REL
    for relative, raw in bodies.items():
        write(copy_repo / relative, raw)
    write(copy_home / "CHECK_INPUTS.json", index_raw)
    cases = []
    report = {"schema": "heptatorch.grad-owned-native31-entry-guards.r39.v1",
              "status": "RUNNING", "repository": str(repo), "completed_check": str(completed),
              "completed_report": completed_state, "indexed_input_files": 102,
              "cases": cases, "native_compilation_performed_by_guard_driver": False,
              "torch_executed": False, "automatic_retry": False}
    write(output / "report.json", encode(report))
    try:
        def bad_entry(name, expected, *, optimized=False, changed=None,
                      reindex=False, existing=False, bad_archive=False):
            case_dir = output / "cases" / name
            case_dir.mkdir(parents=True, mode=0o700)
            destination = case_dir / "unexpected-output"
            sentinel = None
            if existing:
                destination.mkdir(mode=0o700)
                sentinel = destination / "retained.txt"
                write(sentinel, b"guard-existing-output-must-survive\n")
                sentinel_before = checker.read(sentinel)[1]
            original_body = None
            if changed is not None:
                original_body = bodies[changed]
                altered = original_body + b"\n# deliberate isolated guard change\n"
                write(copy_repo / changed, altered, replace=True)
                if reindex:
                    altered_index = checker.parse(index_raw)
                    for row in altered_index["files"]:
                        if row["path"] == changed:
                            row.update(pin(altered))
                    write(copy_home / "CHECK_INPUTS.json", encode(altered_index), replace=True)
            chosen_archive = archive
            if bad_archive:
                chosen_archive = case_dir / "bad-archive.tar.xz"
                write(chosen_archive, b"deliberately-not-the-frozen-scientific-archive\n")
            argv = [sys.executable, "-I", "-S", "-B"]
            if optimized:
                argv.append("-O")
            argv.extend([str(copy_home / "check.py"), "--output", str(destination),
                         "--archive", str(chosen_archive), "--timeout", "10"])
            write(case_dir / "request.json", encode({"argv": argv, "timeout_seconds": 10,
                  "automatic_retry": False, "expected_error": expected}))
            try:
                with (case_dir / "stdout.bin").open("xb") as stdout, \
                     (case_dir / "stderr.bin").open("xb") as stderr:
                    os.fchmod(stdout.fileno(), 0o600)
                    os.fchmod(stderr.fileno(), 0o600)
                    receipt = supervisor.supervise(argv, stdout, stderr, 10)
                    stdout.flush()
                    stderr.flush()
                    os.fsync(stdout.fileno())
                    os.fsync(stderr.fileno())
                write(case_dir / "supervision.json", encode(receipt))
                out_raw, out_state = checker.read(case_dir / "stdout.bin")
                err_raw, err_state = checker.read(case_dir / "stderr.bin")
                require(receipt["started"] is True and type(receipt["exit_code"]) is int
                        and receipt["exit_code"] == 1 and receipt["status"] == "FAIL",
                        "negative entry did not reject: " + name)
                require(receipt["timed_out"] is False and receipt["interrupted"] is False
                        and receipt["cleanup_complete"] is True
                        and receipt["all_owned_children_reaped"] is True
                        and receipt["all_child_stream_descriptors_closed"] is True
                        and receipt["supervisor_reaped"] is True
                        and receipt["supervisor_exit_code"] == 0
                        and receipt["remaining"] == [] and receipt["automatic_retry"] is False,
                        "negative entry cleanup incomplete: " + name)
                require(len(receipt["processes"]) == 1 and receipt["processes"][0]["reaped"] is True,
                        "negative entry unexpectedly launched descendants: " + name)
                require(out_raw == b"" and expected in err_raw.decode("utf-8"),
                        "negative entry rejected for an unexpected reason: " + name)
                if existing:
                    require(sorted(p.name for p in destination.iterdir()) == ["retained.txt"]
                            and checker.read(sentinel)[1] == sentinel_before,
                            "existing output changed")
                else:
                    require(not destination.exists(), "negative entry wrote output: " + name)
                cases.append({"name": name, "status": "PASS", "exit_code": receipt["exit_code"],
                              "expected_error": expected, "rejected_before_output": not existing,
                              "existing_output_preserved": existing, "stdout": out_state,
                              "stderr": err_state, "supervision": str(case_dir / "supervision.json"),
                              "all_owned_children_reaped": True})
            finally:
                if changed is not None:
                    write(copy_repo / changed, original_body, replace=True)
                if reindex:
                    write(copy_home / "CHECK_INPUTS.json", index_raw, replace=True)
            write(output / "report.json", encode(report), replace=True)

        bad_entry("optimized-python", "optimized Python is unsupported", optimized=True)
        bad_entry("existing-output", "output must be absent", existing=True)
        bad_entry("changed-owned-client", "file content differs",
                  changed=HOME_REL + "/companion/owned/heptatorch/_tensor.py")
        bad_entry("changed-saved-reader-with-updated-index", "fixed saved-reader executable differs",
                  changed=HOME_REL + "/verify_saved.py", reindex=True)
        bad_entry("changed-supervisor-with-updated-index", "fixed phase supervisor differs",
                  changed=HOME_REL + "/process_supervisor.py", reindex=True)
        bad_entry("wrong-archive", "file content differs", bad_archive=True)

        for name, client, probe_set, count, frames, commands in checker.GROUPS:
            actual_raw, actual_state = checker.read(completed / "runs" / name / "report.json")
            saved_raw, saved_state = checker.read(completed / "saved/records" / name / "report.json")
            actual = checker.parse(actual_raw)
            baseline = checker.parse(saved_raw)
            for target in ("actual", "baseline"):
                for field, wrong in (("status", "FAIL"), ("schema", "wrong-schema")):
                    label = name + "-" + target + "-" + field
                    folder = output / "record-guards" / label
                    actual_copy = checker.parse(actual_raw)
                    baseline_copy = checker.parse(saved_raw)
                    (actual_copy if target == "actual" else baseline_copy)[field] = wrong
                    write(folder / "actual/report.json", encode(actual_copy))
                    write(folder / "saved/records" / name / "report.json", encode(baseline_copy))
                    try:
                        checker.compare_group(folder / "actual", folder / "saved", name,
                            count, frames, commands, lambda path: None, actual["native_image"], {})
                    except ValueError as error:
                        require("completed fixed probe schema and status required" in str(error),
                                "record guard rejected for a different reason")
                        cases.append({"name": label, "status": "PASS", "error": str(error),
                                      "actual_report_source": actual_state,
                                      "baseline_report_source": saved_state})
                    else:
                        raise ValueError("failed or wrong-schema report was accepted")

        for label, body, expected in (
                ("duplicate-json-key", b'{"a":1,"a":2}', "duplicate JSON key"),
                ("nonfinite-json", b'{"a":NaN}', "nonfinite JSON constant")):
            try:
                checker.parse(body)
            except ValueError as error:
                require(expected in str(error), "strict JSON guard rejected for a different reason")
                cases.append({"name": label, "status": "PASS", "error": str(error)})
            else:
                raise ValueError("strict JSON guard accepted malformed input")
        for label, left, right in (
                ("boolean-is-not-integer", 1, True), ("integer-is-not-float", 1, 1.0)):
            try:
                checker.exact(left, right)
            except ValueError as error:
                require("semantic type differs" in str(error), "type guard rejected for a different reason")
                cases.append({"name": label, "status": "PASS", "error": str(error)})
            else:
                raise ValueError("semantic comparator accepted a different type")

        checker.unchanged(original)
        require(checker.read(completed / "report.json")[1] == completed_state,
                "completed check report changed")
        for relative, raw in bodies.items():
            require(checker.read(copy_repo / relative)[0] == raw, "guard copy was not restored")
        require(checker.read(copy_home / "CHECK_INPUTS.json")[0] == index_raw, "guard index not restored")
        require(len(cases) == 22, "complete 22 guard population required")
        report.update(status="PASS_NATIVE31_ENTRY_GUARDS", passed_cases=len(cases),
                      source_repository_unchanged=True, isolated_copy_restored=True)
    except BaseException as error:
        report.update(status="FAIL", error=str(error), error_type=type(error).__name__)
        write(output / "report.json", encode(report), replace=True)
        raise
    write(output / "report.json", encode(report), replace=True)
    print(json.dumps({"status": report["status"], "passed_cases": len(cases),
                      "report": {"path": str(output / "report.json"),
                                 **pin((output / "report.json").read_bytes())}}, sort_keys=True))

if __name__ == "__main__":
    main()
