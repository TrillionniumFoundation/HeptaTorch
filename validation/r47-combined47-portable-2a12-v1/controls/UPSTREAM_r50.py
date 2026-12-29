#!/usr/bin/env python3
"""Restore the portable r50 source package and cold-build its native HIA image.

The source package contains source82/, client14/, and canonical-client14/.
Numerical execution and compatibility qualification remain separate commands.
"""

import argparse
import collections
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import re
import signal
import stat
import subprocess
import sys
import tarfile
import time


REPOSITORY = Path(__file__).resolve().parents[2]
SCHEMA = "heptatorch.current96-r50.source.v1"
GROUP_COUNTS = {"source82": 82, "client14": 14, "canonical-client14": 14}
BUILDER_SHA256 = "7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"
LIMITS = {"source_bytes": 1048576, "object_bytes": 1048576,
          "functions": 256, "blocks": 2560, "blocks_per_function": 256,
          "instructions": 8192, "parameters": 16, "results": 3,
          "objects": 64, "link_bytes": 33554432, "image_bytes": 16777216,
          "stack_path_bytes": 8384512, "stack_bytes": 8388608,
          "stack_reserve_bytes": 4096}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def identity(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, "duplicate JSON key: " + key)
        result[key] = value
    return result


def parse(raw):
    return json.loads(raw, object_pairs_hook=unique_object)


def clean(path):
    path = Path(os.path.abspath(path))
    require(not any(p.is_symlink() for p in (path, *path.parents)),
            "symlinked path refused: " + str(path))
    return path


def read_regular(path):
    path = clean(path)
    with path.open("rb") as stream:
        before = os.fstat(stream.fileno())
        require(stat.S_ISREG(before.st_mode), "regular file required: " + str(path))
        raw = stream.read()
        after = os.fstat(stream.fileno())
    current = path.stat()
    fields = ("st_dev", "st_ino", "st_size", "st_mtime_ns", "st_ctime_ns")
    require(all(getattr(before, k) == getattr(after, k) == getattr(current, k)
                for k in fields), "file changed during read: " + str(path))
    return raw


def validate_pin(pin):
    require(isinstance(pin, dict) and set(pin) == {"bytes", "sha256"},
            "identity must contain bytes and sha256")
    require(type(pin["bytes"]) is int and pin["bytes"] >= 0,
            "invalid byte length")
    require(isinstance(pin["sha256"], str)
            and re.fullmatch(r"[0-9a-f]{64}", pin["sha256"]), "invalid SHA-256")


def relative_name(name):
    require(isinstance(name, str) and name and "\\" not in name and "\0" not in name,
            "invalid source member path")
    path = PurePosixPath(name)
    require(not path.is_absolute() and str(path) == name and ".." not in path.parts
            and len(path.parts) >= 2 and path.parts[0] in GROUP_COUNTS,
            "unsafe or unknown source member path: " + name)
    return path


def load_package(package):
    index_raw = read_regular(package / "SOURCE_INDEX.json")
    index = parse(index_raw)
    require(isinstance(index, dict) and {"schema", "archive", "files"} <= set(index)
            and set(index) <= {"schema", "archive", "files", "native"},
            "invalid source index fields")
    require(index["schema"] == SCHEMA, "unsupported source index schema")
    archive_pin = index["archive"]
    require(isinstance(archive_pin, dict)
            and set(archive_pin) == {"path", "bytes", "sha256"}
            and archive_pin["path"] == "SOURCE.tar.xz", "invalid source archive identity")
    validate_pin({k: archive_pin[k] for k in ("bytes", "sha256")})
    files = index["files"]
    require(isinstance(files, dict), "source member index required")
    counts = collections.Counter()
    for name, pin in files.items():
        counts[relative_name(name).parts[0]] += 1
        validate_pin(pin)
    require(dict(counts) == GROUP_COUNTS, "expected exactly 82 + 14 + 14 source files")
    if "native" in index:
        validate_pin(index["native"])
    archive_raw = read_regular(package / archive_pin["path"])
    require(identity(archive_raw) == {k: archive_pin[k] for k in ("bytes", "sha256")},
            "source archive identity mismatch")
    payloads = {}
    with tarfile.open(fileobj=io.BytesIO(archive_raw), mode="r:xz") as archive:
        for member in archive:
            relative_name(member.name)
            require(member.name not in payloads, "duplicate archive member: " + member.name)
            require(member.isfile() and not member.sparse,
                    "ordinary source files required: " + member.name)
            require(member.name in files, "unlisted archive member: " + member.name)
            require(member.size == files[member.name]["bytes"],
                    "archive member size mismatch: " + member.name)
            stream = archive.extractfile(member)
            require(stream is not None, "unreadable archive member: " + member.name)
            with stream:
                raw = stream.read()
            require(identity(raw) == files[member.name],
                    "source member identity mismatch: " + member.name)
            payloads[member.name] = raw
    require(set(payloads) == set(files), "incomplete source archive")
    return index, index_raw, archive_raw, payloads


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n")


def run_stage(command, label, output, report):
    import resource

    def limit_address_space():
        resource.setrlimit(resource.RLIMIT_AS, (4294967296, 4294967296))

    record = {"name": label, "command": command, "environment": {},
              "wall_limit_seconds": 600, "address_space_limit_bytes": 4294967296,
              "exit_code": None, "timed_out": False}
    report["processes"].append(record)
    started = time.monotonic()
    with (output / (label + ".stdout")).open("xb") as stdout, \
            (output / (label + ".stderr")).open("xb") as stderr:
        process = subprocess.Popen(command, cwd=REPOSITORY, env={},
                                   stdin=subprocess.DEVNULL, stdout=stdout, stderr=stderr,
                                   preexec_fn=limit_address_space, start_new_session=True)
        try:
            process.wait(timeout=600)
        except subprocess.TimeoutExpired:
            record["timed_out"] = True
            os.killpg(process.pid, signal.SIGKILL)
            process.wait()
        record["exit_code"] = process.returncode
    record["elapsed_seconds"] = time.monotonic() - started
    for stream in ("stdout", "stderr"):
        path = output / (label + "." + stream)
        record[stream] = {"path": str(path), **identity(read_regular(path))}
    require(record["exit_code"] == 0 and not record["timed_out"],
            label + " failed; see " + str(output / (label + ".stderr")))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--package", type=Path, default=REPOSITORY / "runtime/current96_r50")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--source-only", action="store_true")
    parser.add_argument("--compiler", type=Path)
    parser.add_argument("--linker", type=Path)
    args = parser.parse_args(argv)
    report = {"schema": "heptatorch.current96-r50.entry.v1", "status": "PREPARING",
              "processes": [], "original_cgroup_qualification": False,
              "runtime_qualified": False, "full_pytorch_rewrite_complete": False}
    output = None
    try:
        require(sys.version_info >= (3, 12) and not sys.flags.optimize,
                "use Python 3.12 or newer with assertions enabled")
        require(bool(args.compiler) == bool(args.linker), "supply both compiler and linker")
        require(not args.source_only or not args.compiler,
                "compiler/linker options require a native build")
        require(args.source_only or sys.platform == "linux", "native build requires Linux")
        package, target = clean(args.package), clean(args.output)
        require(not target.exists() and target != package and package not in target.parents,
                "output must be fresh and outside the source package")
        index, index_raw, archive_raw, payloads = load_package(package)
        target.mkdir(parents=True, exist_ok=False)
        output = target
        candidate = output / "candidate"
        for name, raw in payloads.items():
            path = candidate / name
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("xb") as stream:
                stream.write(raw)
        (output / "SOURCE_INDEX.json").write_bytes(index_raw)
        report.update(status="PASS_SOURCE_RESTORE", source_index=identity(index_raw),
                      source_archive=identity(archive_raw), source_files=len(payloads),
                      groups=GROUP_COUNTS, assembly=str(candidate))
        if not args.source_only:
            compiler, linker = args.compiler, args.linker
            if compiler is None:
                restore = REPOSITORY / "tools/current_runtime/sgd_lowrank_owned_joint_r43_v1/public/restore_tools.py"
                run_stage([sys.executable, "-I", "-S", "-B", str(restore),
                           "--repository", str(REPOSITORY), "--output", str(output / "toolchain")],
                          "restore-tools", output, report)
                compiler = output / "toolchain/stack-module-compiler"
                linker = output / "toolchain/stack-linker-session"
            source82 = candidate / "source82"
            builder = source82 / "tools/current_runtime/build.py"
            require(identity(read_regular(builder))["sha256"] == BUILDER_SHA256,
                    "original cold builder identity mismatch")
            source = source82 / "tools/current_runtime/source"
            native = output / "native"
            run_stage([sys.executable, "-I", "-S", "-B", str(builder),
                       "--source-root", str(source), "--manifest", str(source / "manifest.json"),
                       "--compiler", str(clean(compiler)), "--linker", str(clean(linker)),
                       "--output", str(native)], "cold-build", output, report)
            build_raw = read_regular(native / "build.json")
            build = parse(build_raw)
            require(build["status"] == "PASS_NATIVE_BUILD_ONLY" and build["limits"] == LIMITS
                    and build["objects_reused"] is False and build["all_inputs_unchanged"] is True,
                    "cold build did not preserve its original contract")
            require(len(build["units"]) == 64 and len(build["processes"]) == 65
                    and build["processes"][-1]["name"] == "link", "incomplete 64 + 1 cold build")
            require(all(p["exit_code"] == 0 and p["stdout_EOF"] and p["stderr_EOF"]
                        and p["stderr_bytes"] == 0 for p in build["processes"]),
                    "incomplete or failed native child process")
            image = identity(read_regular(native / "heptatorch"))
            require(image == {"bytes": build["native_bytes"], "sha256": build["native_sha256"]},
                    "native image differs from the cold build record")
            if "native" in index:
                require(image == index["native"], "native image differs from the package expectation")
            report.update(status="PASS_NATIVE_BUILD_ONLY", native={"path": str(native / "heptatorch"), **image},
                          build_record={"path": str(native / "build.json"), **identity(build_raw)},
                          compiler_processes=64, linker_processes=1, limits=LIMITS,
                          image_headroom_bytes=LIMITS["image_bytes"] - image["bytes"])
        for name, pin in index["files"].items():
            require(identity(read_regular(candidate / name)) == pin, "restored source changed: " + name)
        require(read_regular(package / "SOURCE_INDEX.json") == index_raw
                and read_regular(package / "SOURCE.tar.xz") == archive_raw, "source package changed")
        report["all110_source_files_rechecked"] = True
        write_json(output / "REPORT.json", report)
        print(json.dumps({"status": report["status"], "assembly": str(candidate),
                          "native": report.get("native"), "report": str(output / "REPORT.json")}, sort_keys=True))
        return 0
    except Exception as error:
        report.update(status="FAIL", error={"type": type(error).__name__, "message": str(error)})
        if output is not None:
            try:
                write_json(output / "REPORT.json", report)
            except OSError as record_error:
                report["report_write_error"] = str(record_error)
        print(json.dumps({"status": "FAIL", "error": str(error)}, sort_keys=True), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
