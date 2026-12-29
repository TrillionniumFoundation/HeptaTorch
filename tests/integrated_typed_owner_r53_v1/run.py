#!/usr/bin/env python3
"""Run unchanged R52 typed-owner or Parameter contracts on one explicit R53 image."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import time
import traceback
import types


HERE = Path(__file__).resolve().parent
REPOSITORY = HERE.parents[1]


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def encode(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()


def write(path, value):
    raw = value if isinstance(value, bytes) else encode(value)
    with path.open("xb") as stream:
        stream.write(raw)
    need(path.read_bytes() == raw, "complete written record")


def load(path, raw):
    module = types.ModuleType("_typed_owner_frozen_" + path.parent.name)
    module.__file__ = str(path)
    exec(compile(raw, str(path), "exec"), module.__dict__)
    return module


def host_stderr(stderr, client):
    """Preserve the client's fixed ComplexHalf warning; native stderr is checked separately."""
    if not stderr:
        return "empty"
    path = client / "heptatorch/_tensor.py"
    message = ("ComplexHalf support is experimental and many operators don't support it yet. "
               "(Triggered internally at /__w/pytorch/pytorch/aten/src/ATen/EmptyTensor.cpp:54.)")
    expected = {(str(path) + ":" + str(number) + ": UserWarning: " + message
                 + "\n  _warn_storage_allocation(dtype)\n").encode()
                for number, line in enumerate(path.read_text().splitlines(), 1)
                if line.strip() == "_warn_storage_allocation(dtype)"}
    need(stderr in expected, "only the exact pinned client's existing ComplexHalf warning is allowed")
    return "original_complexhalf_compatibility_warning"


def read_run(directory, spec, plan, source_files, native, frozen):
    files = {p.relative_to(directory).as_posix(): p.read_bytes()
             for p in directory.rglob("*") if p.is_file()}
    report = json.loads(files["report.json"])
    need(files["plan.json"] == encode(plan) and pin(files["plan.json"]) == spec["plan"],
         "complete original unchanged population")
    need(report["runner"] == frozen["files"][spec["runner"]]
         and report["native"] == native and report["sources"] == source_files
         and report["all_inputs_unchanged"] is True, "actual runner, client, image and input custody")
    need([row["case"] for row in report["cases"]] == plan
         and report["total"] == spec["cases"], "exact ordered case census")
    reader_path = REPOSITORY / spec["reader"]
    reader_raw = reader_path.read_bytes()
    need(pin(reader_raw) == frozen["files"][spec["reader"]], "original unchanged wire reader")
    reader = load(reader_path, reader_raw)
    inspect = reader.inspect if spec["cases"] == 38 else reader.inspect_session
    frames, checks = 0, []
    for row in report["cases"]:
        name = row["case"]["name"]
        need(json.loads(files[name + ".json"]) == row, "individual case equals aggregate")
        count = inspect(files, name, row, native)
        frames += count
        checks.append({"case": name, "status": row["status"], "frames": count})
    passed = sum(row["status"] == "PASS" for row in report["cases"])
    need(passed == report["passed"] and frames == report["frames"], "actual pass and frame counts")
    need((report["status"] == "PASS") == (passed == spec["cases"]), "failures are retained")
    return {"status": report["status"], "passed": passed, "total": spec["cases"],
            "frames": frames, "report": pin(files["report.json"]), "plan": spec["plan"],
            "reader": pin(reader_raw), "complete_wire_readback": True, "cases": checks}


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--candidate", type=Path, required=True)
    parser.add_argument("--source-index", type=Path, required=True)
    parser.add_argument("--source-index-sha256", required=True)
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--expected-sha256", required=True)
    parser.add_argument("--suite", choices=("typed38", "parameter33"), required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--label", required=True)
    args = parser.parse_args()
    need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,
         "use unoptimized Python -I -S -B")
    candidate, index_path, binary, output = (p.resolve() for p in
        (args.candidate, args.source_index, args.binary, args.output))
    need(not output.exists() and not output.is_relative_to(candidate), "fresh output outside candidate")
    frozen_raw, plans_raw = (HERE / "FROZEN_INPUTS.json").read_bytes(), (HERE / "FIXED_PLANS.json").read_bytes()
    frozen, plans = json.loads(frozen_raw), json.loads(plans_raw)
    spec, plan = frozen["suites"][args.suite], plans[args.suite]
    need(len(plan) == spec["cases"] and pin(encode(plan)) == spec["plan"], "fixed complete original plan")
    index_raw = index_path.read_bytes()
    need(pin(index_raw)["sha256"] == args.source_index_sha256, "explicit complete source index pin")
    index = json.loads(index_raw)
    need(len(index["files"]) == 110 and index["unit_count"] == 64 and len(index["limits"]) == 14,
         "complete source/client population and original limits")
    found = {p.relative_to(candidate).as_posix() for p in candidate.rglob("*") if p.is_file()}
    need(found == set(index["files"]), "exact complete candidate tree")
    bound = {candidate / name: identity for name, identity in index["files"].items()}
    bound.update({REPOSITORY / name: identity for name, identity in frozen["files"].items()})
    native = pin(binary.read_bytes())
    need(native["sha256"] == args.expected_sha256, "explicit selected native image")
    bound.update({index_path: pin(index_raw), binary: native, HERE / "FROZEN_INPUTS.json": pin(frozen_raw),
                  HERE / "FIXED_PLANS.json": pin(plans_raw), Path(__file__).resolve(): pin(Path(__file__).read_bytes())})
    need(all(pin(path.read_bytes()) == identity for path, identity in bound.items()), "all selected inputs pinned")
    output.mkdir(parents=True)
    for name in ("run.py", "FROZEN_INPUTS.json", "FIXED_PLANS.json"):
        write(output / ("CONTROLLER-" + name), (HERE / name).read_bytes())
    write(output / "SOURCE_INDEX.original.json", index_raw)
    write(output / "INPUTS.json", {str(p): identity for p, identity in bound.items()})
    records, checks = [], []
    for role in frozen["roles"]:
        command = [sys.executable, "-I", "-S", "-B", str(REPOSITORY / spec["runner"]),
                   "--client", str(candidate / role), "--binary", str(binary),
                   "--expected-sha256", native["sha256"], "--output", str(output / role)]
        if args.suite == "parameter33":
            command += ["--label", args.label + "-" + role]
        record = {"role": role, "argv": command, "environment": {}, "timed_out": False,
                  "wall_limit_seconds": 600, "started_ns": time.time_ns()}
        try:
            need(all(pin(path.read_bytes()) == identity for path, identity in bound.items()),
                 "all inputs unchanged before each suite")
            process = subprocess.Popen(command, env={}, stdin=subprocess.DEVNULL,
                                       stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                       start_new_session=True)
            record["pid"] = process.pid
            try:
                stdout, stderr = process.communicate(timeout=600)
            except subprocess.TimeoutExpired:
                record["timed_out"] = True
                os.killpg(process.pid, signal.SIGKILL)
                stdout, stderr = process.communicate(timeout=10)
            except BaseException:
                os.killpg(process.pid, signal.SIGKILL)
                process.communicate(timeout=10)
                raise
            write(output / (role + ".stdout"), stdout)
            write(output / (role + ".stderr"), stderr)
            record.update(exit_code=process.returncode, stdout_EOF=True, stderr_EOF=True,
                          stdout=pin(stdout), stderr=pin(stderr))
            role_files = {Path(name).name: identity for name, identity in index["files"].items()
                          if name.startswith(role + "/")}
            need(len(role_files) == 14, "all fourteen executed client sources")
            checked = read_run(output / role, spec, plan, role_files, native, frozen)
            record["host_stderr_kind"] = host_stderr(stderr, candidate / role)
            need(not record["timed_out"]
                 and process.returncode == (0 if checked["status"] == "PASS" else 1),
                 "actual suite exit agrees with unchanged controller outcome")
            checks.append({"role": role, **checked})
        except BaseException as error:
            if isinstance(error, subprocess.TimeoutExpired):
                record["timed_out"] = True
                write(output / (role + ".stdout"), error.stdout or b"")
                write(output / (role + ".stderr"), error.stderr or b"")
            record["error"] = traceback.format_exc()
            checks.append({"role": role, "status": "FAIL_EXECUTION_OR_READBACK", "error": repr(error)})
        record["finished_ns"] = time.time_ns()
        records.append(record)
        print(json.dumps({"role": role, **{k: checks[-1].get(k) for k in ("status", "passed", "total", "frames")}}), flush=True)
    unchanged = all(pin(path.read_bytes()) == identity for path, identity in bound.items())
    success = unchanged and all(row["status"] == "PASS" for row in checks)
    report = {"schema": "heptatorch.integrated-typed-owner.native.r53.v1", "status": "PASS" if success else "FAIL",
              "suite": args.suite, "label": args.label, "native": native, "source_index": pin(index_raw),
              "cases_per_role": spec["cases"], "roles": checks, "processes": records,
              "all_inputs_unchanged": unchanged, "runner": pin(Path(__file__).read_bytes()),
              "frozen_inputs": pin(frozen_raw), "full_pytorch_rewrite_complete": False}
    write(output / "REPORT.json", report)
    print(json.dumps({"status": report["status"], "suite": args.suite, "all_inputs_unchanged": unchanged}), flush=True)
    return 0 if success else 1


if __name__ == "__main__":
    raise SystemExit(main())
