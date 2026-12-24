"""Portable source reconstruction and exact cold build of the published HIA image."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import stat
import struct
import subprocess
import sys
import time
import traceback

def require(ok, message):
    if not ok:
        raise AssertionError(message)

def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}

def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()

def read(path, expected=None):
    path = Path(path).absolute()
    require(not any(p.is_symlink() for p in (path, *path.parents)), "symlink input")
    before = path.stat()
    require(stat.S_ISREG(before.st_mode), "regular input")
    raw = path.read_bytes()
    after = path.stat()
    fields = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")
    require(all(getattr(before, k) == getattr(after, k) for k in fields), "input changed")
    require(len(raw) == before.st_size, "complete input")
    if expected is not None:
        require(pin(raw) == {k: expected[k] for k in ("bytes", "sha256")}, "pin: " + str(path))
    return raw

def write(path, raw):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        require(stream.write(raw) == len(raw), "complete output")
        stream.flush()
        os.fsync(stream.fileno())
    require(read(path) == raw, "output readback")
    return {"path": str(path), **pin(raw)}

def members(root):
    result = []
    for path in Path(root).rglob("*"):
        require(not path.is_symlink(), "symlink member")
        if path.is_file():
            result.append(path.relative_to(root).as_posix())
    return sorted(result)

def execute(name, argv, output):
    started = time.monotonic()
    try:
        process = subprocess.run(argv, capture_output=True, timeout=1200, env={"PATH": ""})
    except subprocess.TimeoutExpired as error:
        write(output / (name + ".stdout"), error.stdout or b"")
        write(output / (name + ".stderr"), error.stderr or b"")
        write(output / (name + ".json"), encode({
            "argv": argv, "exit_code": None, "timed_out": True,
            "stdout_EOF": False, "stderr_EOF": False,
            "seconds": time.monotonic() - started,
        }))
        raise
    record = {
        "argv": argv, "exit_code": process.returncode,
        "seconds": time.monotonic() - started,
        "stdout": write(output / (name + ".stdout"), process.stdout),
        "stderr": write(output / (name + ".stderr"), process.stderr),
        "stdout_EOF": True, "stderr_EOF": True,
    }
    write(output / (name + ".json"), encode(record))
    require(process.returncode == 0, name + " failed; see full process streams")
    return record

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repository", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--lock-sha256", required=True)
    args = parser.parse_args()
    lock_path = Path(__file__).absolute().with_name("LOCK.json")
    lock_raw = read(lock_path)
    require(pin(lock_raw)["sha256"] == args.lock_sha256, "workflow lock identity")
    lock = json.loads(lock_raw)
    require(lock["schema"] == "heptatorch.hardswish.portable-cold-ci.r46.v1", "lock schema")
    repository = Path(args.repository).absolute()
    scope = Path(lock["source_scope"])
    require(not scope.is_absolute() and ".." not in scope.parts, "relative source scope")
    source = repository / scope
    require(members(source) == sorted(lock["files"]), "complete published namespace")
    for name, expected in lock["files"].items():
        read(source / name, expected)
        require(bool((source / name).stat().st_mode & 0o111) ==
                (expected["mode"] == "100755"), "Git executable mode")
    output = Path(args.output).absolute()
    require(not output.exists() and not any(p.is_symlink() for p in output.parents), "fresh output")
    output.mkdir(parents=True)
    try:
        package = output / "source-package"
        rebuilt = output / "reconstructed"
        restore = execute("restore", [sys.executable, "-I", "-S", "-B",
                          str(source / "restore_source.py"), "--output", str(package)], output)

        spec = json.loads(read(source / "SOURCE_BUNDLE.json", lock["files"]["SOURCE_BUNDLE.json"]))
        require(members(package) == sorted(spec["files"]), "complete restored source")
        for name, expected in spec["files"].items():
            read(package / name, expected)
            require(stat.S_IMODE((package / name).stat().st_mode) == expected["mode"], "restored mode")
        build_process = execute("rebuild", [sys.executable, "-I", "-S", "-B",
                                str(package / "REBUILD_SOURCE.py"), "--output",
                                str(rebuilt), "--build-native"], output)
        reconstruction_raw = read(rebuilt / "RECONSTRUCTION.json")
        reconstruction = json.loads(reconstruction_raw)
        require(reconstruction["status"] == "PASS_COMPLETE_SOURCE_RECONSTRUCTION_ONLY", "reconstruction")
        require(reconstruction["source_files"] == 82 and reconstruction["client_files"] == 14, "full source")
        require(reconstruction["complete80_parent_inverse"] and
                reconstruction["complete14_client_inverse"], "complete parent inverse")
        require(set(reconstruction["donor_inverses"]) == {"base", "numeric", "cast"}, "donor membership")
        for record in [*reconstruction["donor_inverses"].values(),
                       reconstruction["previous_composition_inverse"]]:
            require(record["complete_source_inverse"] and record["complete_client_inverse"], "full inverse")
        cold = rebuilt / "cold"
        raw_build = read(cold / "build.json")
        build = json.loads(raw_build)
        require(build["status"] == "PASS_NATIVE_BUILD_ONLY" and
                build["functions"] == build["complete_core_bodies_matched"] == 4328, "complete build")
        require(build["limits"] == lock["limits"] and not build["objects_reused"], "fixed cold limits")
        require(len(build["units"]) == 64 and len(build["processes"]) == 65, "all cold processes")
        processes = {p["name"]: p for p in build["processes"]}
        require(len(processes) == 65, "unique process names")
        objects = []
        relocations = 0

        for unit in build["units"]:
            name = unit["name"]
            obj = read(cold / (name + ".o"), {"bytes": unit["object_bytes"], "sha256": unit["object_sha256"]})
            source_bytes = read(cold / (name + ".hepta"))
            process = processes[name]
            require(process["started"] and process["exit_code"] == 0 and
                    process["stdout_EOF"] and process["stderr_EOF"], "complete compiler")
            require(process["stderr_bytes"] == 0 and read(cold / (name + ".stderr")) == b"", "compiler stderr")
            require(pin(obj) == {"bytes": process["stdout_bytes"], "sha256": process["stdout_sha256"]},
                    "compiler output binding")
            require(pin(source_bytes) == {"bytes": process["input_bytes"], "sha256": process["input_sha256"]},
                    "compiler input binding")
            offset = struct.unpack_from("<Q", obj, 40)[0]
            entry_size, count = struct.unpack_from("<HH", obj, 58)
            for index in range(count):
                section = struct.unpack_from("<IIQQQQIIQQ", obj, offset + index * entry_size)
                if section[1] == 4:
                    require(section[9] == 24 and section[5] % 24 == 0, "ELF relocation entries")
                    relocations += section[5] // 24
            objects.append(obj)
        require(relocations == 23820, "all external calls")
        request = b"HIACGS01" + struct.pack("<3Q", 64, 4, 0) + b"step"
        request += b"".join(struct.pack("<Q", len(obj)) + obj for obj in objects)
        require(read(cold / "link.request.bin") == request, "complete link request")
        native = read(cold / "heptatorch", lock["native"])
        link = processes["link"]
        require(link["started"] and link["exit_code"] == 0 and link["stdout_EOF"] and
                link["stderr_EOF"] and link["stderr_bytes"] == 0 and
                read(cold / "link.stderr") == b"", "complete linker")
        require(pin(request) == {"bytes": link["input_bytes"], "sha256": link["input_sha256"]},
                "link input binding")
        require(pin(native) == {"bytes": link["stdout_bytes"], "sha256": link["stdout_sha256"]},
                "link output binding")

        report = {
            "schema": lock["schema"],
            "status": "PASS_PORTABLE_SOURCE_AND_COLD_BUILD_ONLY",
            "source_publication": lock["source_publication"],
            "namespace_files": len(lock["files"]),
            "archive": spec["archive"],
            "restored_files": len(spec["files"]),
            "source_files": 82, "client_files": 14, "functions": 4328,
            "units": 64, "cold_processes": 65, "external_calls": relocations,
            "native": pin(native), "limits": lock["limits"],
            "reconstruction": pin(reconstruction_raw), "build": pin(raw_build),
            "restore_process": restore, "build_process": build_process,
            "complete_parent_and_donor_and_previous_inverses": True,
            "old_physical_identity_claimed": False,
            "behavioral_qualification_executed": False,
            "default_runtime_promoted": False,
            "full_pytorch_rewrite_complete": False,
        }
        result = write(output / "REPORT.json", encode(report))
        print(json.dumps({"status": report["status"], "report": result, "native": pin(native)}))
    except BaseException as error:
        failure = {"status": "FAIL_PORTABLE_SOURCE_OR_BUILD", "error": type(error).__name__,
                   "message": str(error), "traceback": traceback.format_exc()}
        write(output / "FAILURE.json", encode(failure))
        raise

if __name__ == "__main__":
    main()
