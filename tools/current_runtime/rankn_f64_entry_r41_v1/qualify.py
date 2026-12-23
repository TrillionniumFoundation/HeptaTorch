"""Run the unchanged rank-N 32-case and 8-case native qualification drivers."""
import argparse
import copy
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import signal
import stat
import subprocess
import sys
import time


DRIVERS = {
    "original32": {
        "source": "new32/source.py",
        "request": "new32/request-input.json",
        "source_key": "driver_source",
        "source_sha256": "665fbea0b5f06275018ebfc0c9764d340f1bdf5cb70a0000d8de4544d02276ba",
        "request_sha256": "5451a0ce0937d7a2aaafa572ace3a24c0126ea2772c445e41e6c33d9db52b316",
        "output": "native32",
    },
    "multiview8": {
        "source": "new8/source.py",
        "request": "new8/request.json",
        "source_key": "script",
        "source_sha256": "e2d5a0ad93737c0f6fd9242cde55a4241ff909f1583e7948c79f7b36f5327b25",
        "request_sha256": "93fe3cd48e6ae0e1331af7f3d3bdd0f6f5da0de8e6c8d46970aecf9567540f15",
        "output": "multiview8",
    },
}
FIXTURE_SHA256 = "45870410b748886ec58a817609b8f51021007e63af2413fc3dac1b83db81c650"
REFERENCE_SHA256 = "f489ce37421847c56354d439236ecd483ab1cd38e0e0d620bfb600c769e6c3d1"
FIELDS = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_uid", "st_gid",
          "st_size", "st_mtime_ns", "st_ctime_ns")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def json_bytes(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def file_state(info):
    return {field: str(getattr(info, field)) for field in FIELDS}


def read(path, expected_sha256=None):
    require(path.is_absolute(), "input paths must be absolute")
    require(not any(part.is_symlink() for part in (path, *path.parents)),
            "input path must not contain a symbolic link: " + str(path))
    descriptor = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
    try:
        first = os.fstat(descriptor)
        require(stat.S_ISREG(first.st_mode) and first.st_nlink == 1,
                "input must be a regular single-link file: " + str(path))
        with os.fdopen(descriptor, "rb", closefd=False) as stream:
            raw = stream.read()
        last = os.fstat(descriptor)
        require(file_state(first) == file_state(last) and len(raw) == last.st_size,
                "input changed during full read: " + str(path))
    finally:
        os.close(descriptor)
    identity = {"path": str(path), **pin(raw), "physical": file_state(last)}
    if expected_sha256 is not None:
        require(identity["sha256"] == expected_sha256, "fixed input mismatch: " + str(path))
    return raw, identity


def put(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        require(stream.write(raw) == len(raw), "incomplete file write")
        stream.flush()
        os.fsync(stream.fileno())
    saved, identity = read(path)
    require(saved == raw, "written bytes differ from requested content")
    return identity


def run_driver(repository, output, script, cfg):
    output.mkdir(parents=True, exist_ok=False)
    request = json_bytes(cfg)
    put(output / "request.json", request)
    command = [sys.executable, "-I", "-S", "-B", str(script)]
    started = time.monotonic()
    record = {
        "argv": command, "cwd": str(repository), "timeout_seconds": 1200,
        "started_utc": datetime.now(timezone.utc).isoformat(),
        "started": False, "timed_out": False, "exit_code": None,
        "stdin": pin(request), "driver": read(script)[1],
    }
    with (output / "stdout.bin").open("xb") as stdout, (output / "stderr.bin").open("xb") as stderr:
        try:
            child = subprocess.Popen(command, cwd=repository, stdin=subprocess.PIPE,
                                     stdout=stdout, stderr=stderr, start_new_session=True)
        except OSError as error:
            record["launch_error"] = {"type": type(error).__name__, "message": str(error)}
        else:
            record["started"] = True
            try:
                child.communicate(request, timeout=record["timeout_seconds"])
            except subprocess.TimeoutExpired:
                record["timed_out"] = True
                os.killpg(child.pid, signal.SIGKILL)
                child.communicate(timeout=30)
            except BaseException:
                if child.poll() is None:
                    os.killpg(child.pid, signal.SIGKILL)
                child.communicate(timeout=30)
                raise
            record["exit_code"] = child.returncode
            record["process_stopped"] = child.poll() is not None
    record["elapsed_seconds"] = time.monotonic() - started
    record["stdout"] = read(output / "stdout.bin")[1]
    record["stderr"] = read(output / "stderr.bin")[1]
    record["driver_after"] = read(script)[1]
    record["driver_unchanged"] = record["driver"] == record["driver_after"]
    put(output / "terminal.json", json_bytes(record))
    return record


def report_or_error(path):
    try:
        raw, identity = read(path)
        report = json.loads(raw)
        require(isinstance(report, dict), "report must be an object")
        return report, identity, None
    except (OSError, ValueError) as error:
        return {}, None, {"type": type(error).__name__, "message": str(error)}


def main():
    require(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
            "run with unoptimized Python -I -S -B")
    parser = argparse.ArgumentParser(allow_abbrev=False, description=__doc__)
    for argument in ("repository", "client", "native", "capacity-evidence", "reference-evidence", "output"):
        parser.add_argument("--" + argument, type=Path, required=True)
    args = parser.parse_args()
    for name, path in vars(args).items():
        require(path.is_absolute(), "--" + name.replace("_", "-") + " must be absolute")
        require(not any(part.is_symlink() for part in (path, *path.parents)),
                "symbolic-link argument rejected: " + str(path))
    require(not args.output.exists(), "output directory must be absent")
    watched = {}

    def checked(path, sha256=None):
        raw, identity = read(path, sha256)
        watched[str(path)] = identity
        return raw, identity

    sources, requests = {}, {}
    for name, spec in DRIVERS.items():
        sources[name], _ = checked(args.capacity_evidence / spec["source"], spec["source_sha256"])
        raw, _ = checked(args.capacity_evidence / spec["request"], spec["request_sha256"])
        requests[name] = json.loads(raw)
        require(requests[name][spec["source_key"]].encode("ascii") == sources[name],
                "embedded driver must equal the complete original source")
    expected_modules = set(requests["original32"]["profile"]["modules"])
    require(len(expected_modules) == 13 and
            expected_modules == set(requests["multiview8"]["profile"]["modules"]),
            "original drivers must have matching thirteen-module profiles")
    require(args.client.is_dir() and {path.name for path in args.client.iterdir()} == expected_modules,
            "client must contain exactly the original thirteen module names")
    modules = {}
    for name in sorted(expected_modules):
        raw, _ = checked(args.client / name)
        modules[name] = pin(raw)
    products = {}
    for key, name in (("build", "build.json"), ("image", "heptatorch"),
                      ("manifest", "manifest.json"), ("runtime", "runtime.hepta")):
        raw, products[key] = checked(args.native / name)
        if key == "build":
            build = json.loads(raw)
    require(build.get("status") == "PASS_NATIVE_BUILD_ONLY" and build.get("link_exit") == 0,
            "native input must be a successful complete cold-build result")
    require(build.get("native_basename") == "heptatorch" and
            build.get("native_sha256") == products["image"]["sha256"] and
            build.get("native_bytes") == products["image"]["bytes"],
            "build.json does not identify the actual complete native image")
    require(build.get("source_sha256") == products["runtime"]["sha256"] and
            build.get("manifest_sha256") == products["manifest"]["sha256"],
            "build.json source or manifest identity differs from actual files")
    require(build.get("objects_reused") is False and build.get("all_inputs_unchanged") is True,
            "cold build must use fresh objects and unchanged inputs")
    fixture = args.repository / "tools/current_runtime/rankn_strided_public_ad_r40_v1/frozen32"
    fixture_raw, fixture_index = checked(fixture / "FIXTURE_INPUTS.json", FIXTURE_SHA256)
    for item in json.loads(fixture_raw)["files"]:
        relative = Path(item["path"])
        require(not relative.is_absolute() and ".." not in relative.parts, "invalid fixture member path")
        raw, _ = checked(fixture / relative, item["sha256"])
        require(len(raw) == item["bytes"], "fixture member byte extent changed")
    reference_path = args.reference_evidence / "reference32-case-results.jsonl"
    _, reference = checked(reference_path, REFERENCE_SHA256)
    args.output.mkdir(parents=True, exist_ok=False)
    os.chmod(args.output, 0o700)
    client_index = put(args.output / "CLIENT_INPUTS.json", json_bytes(modules))
    profile = {"client": str(args.client), "client_index": client_index,
               "modules": modules, "products": products}
    put(args.output / "profile.json", json_bytes(profile))
    processes = {}
    for name, spec in DRIVERS.items():
        script = args.output / "drivers" / (name + ".py")
        put(script, sources[name])
        cfg = copy.deepcopy(requests[name])
        cfg["profile"] = profile
        cfg["output"] = str(args.output / spec["output"])
        if name == "original32":
            cfg["fixture"] = str(fixture)
            cfg["fixture_index"] = fixture_index
            cfg["reference"] = reference
        require(cfg[spec["source_key"]].encode("ascii") == sources[name],
                "driver source changed while rebinding paths")
        processes[name] = run_driver(args.repository, args.output / "processes" / name, script, cfg)
    report32, pin32, error32 = report_or_error(args.output / "native32/report.json")
    report8, pin8, error8 = report_or_error(args.output / "multiview8/report.json")
    unchanged = all(read(Path(path))[1] == identity for path, identity in watched.items())
    complete = (error32 is None and error8 is None and report32.get("cases") == 32 and
                report8.get("cases") == 8 and unchanged and
                all(record["exit_code"] in (0, 2) and not record["timed_out"] and
                    record["driver_unchanged"] for record in processes.values()))
    passed = (complete and report32.get("passed") == 32 and report32.get("lifetime_passed") == 32 and
              report32.get("all_wire_equal") is True and report8.get("passed") == 8 and
              report8.get("all_wire_replay_equal") is True and
              all(record["exit_code"] == 0 for record in processes.values()))
    summary = {
        "schema": "heptatorch.rankn-f64-native-qualification.r41.v1",
        "status": "PASS" if passed else "DIFFERENCES_PRESERVED" if complete else "EXECUTION_FAILED",
        "passed32": report32.get("passed"), "semantic32": report32.get("semantic_equal"),
        "lifetime32": report32.get("lifetime_passed"), "all_wire_equal32": report32.get("all_wire_equal"),
        "passed8": report8.get("passed"), "all_wire_equal8": report8.get("all_wire_replay_equal"),
        "native32_report": pin32, "multiview8_report": pin8,
        "report_errors": {"original32": error32, "multiview8": error8},
        "processes": processes, "profile": profile, "input_files": watched,
        "all_inputs_unchanged": unchanged, "drivers_changed": False,
        "fixture_changed": False, "reference_changed": False,
        "torch_executed": False, "whole_pytorch_rewrite_complete": False,
    }
    put(args.output / "qualification.json", json_bytes(summary))
    print(json.dumps({key: summary[key] for key in
                      ("status", "passed32", "semantic32", "lifetime32", "all_wire_equal32",
                       "passed8", "all_wire_equal8", "all_inputs_unchanged")}, sort_keys=True))
    return 0 if passed else 2 if complete else 1


if __name__ == "__main__":
    raise SystemExit(main())
