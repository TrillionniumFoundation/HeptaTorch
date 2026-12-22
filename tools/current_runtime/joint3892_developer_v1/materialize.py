#!/usr/bin/env python3
"""Materialize the frozen Joint3892 native development inputs, without replaying history."""

import argparse
import base64
import hashlib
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

HERE = Path(__file__).resolve().parent
PACKET = HERE.with_name("abs_softplus_logsigmoid_joint_v1")
ARCHIVE = {"bytes": 37604812, "sha256": "f8b544963efb61fe722b458a4f8adade273732c2792da4524e3dbd80cb51c642"}
MANIFEST = {"bytes": 73638406, "sha256": "ba701ca892dffbff2204e03bc88efcb7ebc2597d907ce86badc917d3f355526e"}
IMAGE = {"bytes": 14442496, "sha256": "aba4bda8b84d2080da6bc8a5f1419660c4f073dab5da469b3eeafef16aea468f"}
RUNTIME = {"bytes": 12524923, "sha256": "d6ef8b87520105966c4745358956ac2eea9886f7e4094ef20343428562072dbc"}
TOOL_PINS = {
    "stack-module-compiler": {"bytes": 729088, "sha256": "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"},
    "stack-linker-session": {"bytes": 450560, "sha256": "63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68"},
}
JOINT = "/var/tmp/HeptaTorch-abs-softplus-logsigmoid-joint-v1"
SOURCE = JOINT + "/materialized-v1/candidate"
TOOLS = "/var/tmp/HeptaTorch-root-env6-axis-copy-mse-fusion-v1/fusion-cold-v1/native/toolchain"
MODULES = ("__init__.py", "_functional.py", "_functional_binary.py", "_functional_complex.py",
           "_functional_ops.py", "_functional_selection.py", "_hooks.py", "_native.py",
           "_rankn.py", "_tensor.py", "nn.py", "optim.py")
UNITS = ("rng03",) + tuple("scan3920v1_%02d" % n for n in range(29)) + ("owners",)
SOURCE_FILES = ("tools/current_runtime/build.py", "tools/stack_budget/inspect_stack.py",
                "tools/current_runtime/source/runtime.hepta", "tools/current_runtime/source/manifest.json")
SOURCE_FILES += tuple("tools/current_runtime/source/units/" + n + ".hepta" for n in UNITS)
SELECTION = {SOURCE + "/" + name: "source/" + name for name in SOURCE_FILES}
SELECTION.update({TOOLS + "/" + name: "toolchain/" + name for name in TOOL_PINS})
SELECTION.update({JOINT + "/candidate-v1/client/heptatorch/" + name: "client/heptatorch/" + name for name in MODULES})
SELECTION.update({JOINT + "/cold-v1/native/heptatorch": "native/heptatorch",
                  JOINT + "/cold-v1/native/build.json": "reference/build.json",
                  JOINT + "/candidate-v1/profile.json": "reference/client-profile.json"})


def require(condition, message):
    if not condition:
        raise ValueError(message)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, "duplicate JSON key: " + key)
        result[key] = value
    return result


def decode(raw):
    return json.loads(raw, object_pairs_hook=unique_object)


def safe(name):
    p = PurePosixPath(name)
    require(isinstance(name, str) and name and str(p) == name and not p.is_absolute()
            and "\\" not in name and all(part not in (".", "..") for part in p.parts),
            "unsafe relative path: " + repr(name))
    return name


def identity(path):
    s = path.lstat()
    require(stat.S_ISREG(s.st_mode) and s.st_nlink == 1 and not path.is_symlink(),
            "expected a single ordinary file: " + str(path))
    return (s.st_dev, s.st_ino, s.st_mode, s.st_nlink, s.st_size, s.st_mtime_ns, s.st_ctime_ns)


def read(path, expected=None):
    before = identity(path)
    raw = path.read_bytes()
    require(identity(path) == before and len(raw) == before[4], "input changed: " + str(path))
    if expected is not None:
        require(pin(raw) == {k: expected[k] for k in ("bytes", "sha256")}, "wrong input bytes: " + str(path))
    return raw


def save(path, raw, mode=0o600):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        require(stream.write(raw) == len(raw), "short write: " + str(path))
        stream.flush()
        os.fsync(stream.fileno())
    path.chmod(mode)
    require(read(path) == raw, "output readback mismatch: " + str(path))


def save_json(path, value):
    save(path, (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode())


def assemble(packet, output):
    """Decode all original transport parts and bind the complete compressed archive."""
    transport_raw = read(packet / "transport.json")
    transport = decode(transport_raw)
    require(transport["schema"] == "heptatorch.abs-softplus-logsigmoid-joint.self-contained-transport.v1"
            and transport["archive"] == ARCHIVE and transport["manifest"] == MANIFEST,
            "wrong frozen Joint3892 packet")
    require(len(transport["parts"]) == 836, "wrong original part count")
    digest, size, seen = hashlib.sha256(), 0, set()
    with output.open("xb") as stream:
        for row in transport["parts"]:
            name = safe(row["path"])
            require(name not in seen, "duplicate transport part")
            seen.add(name)
            raw = read(packet / name, row)
            require(raw.endswith(b"\n") and b"\n" not in raw[:-1], "invalid base64 envelope")
            decoded = base64.b64decode(raw[:-1], validate=True)
            require(pin(decoded) == {"bytes": row["decoded_bytes"], "sha256": row["decoded_sha256"]},
                    "wrong decoded part: " + name)
            require(stream.write(decoded) == len(decoded), "short archive write")
            digest.update(decoded)
            size += len(decoded)
        stream.flush()
        os.fsync(stream.fileno())
    require({"bytes": size, "sha256": digest.hexdigest()} == ARCHIVE, "wrong complete archive")
    require(read(packet / "transport.json") == transport_raw, "transport changed during restoration")


def select_rows(manifest, selection, expected_files, expected_bytes):
    require(manifest["schema"] == "heptatorch.abs-softplus-logsigmoid-joint.scientific-base.v1"
            and manifest["private_sdk_included"] is False, "wrong scientific manifest")
    rows = manifest["files"]
    require(len(rows) == expected_files and sum(row["bytes"] for row in rows) == expected_bytes,
            "wrong scientific inventory")
    found, originals, paths, atoms = {}, set(), set(), {}
    for row in rows:
        source = row["source"]
        path = safe(row["path"])
        require(isinstance(source, str) and source.startswith("/")
                and path == "originals/" + source.lstrip("/")
                and source not in originals and path not in paths, "duplicate or unsafe scientific source")
        require(type(row["bytes"]) is int and row["bytes"] >= 0
                and isinstance(row["sha256"], str) and re.fullmatch("[0-9a-f]{64}", row["sha256"])
                and type(row["mode"]) is int and 0 <= row["mode"] <= 0o777,
                "invalid scientific metadata")
        originals.add(source)
        paths.add(path)
        require(row["sha256"] not in atoms or atoms[row["sha256"]] == row["bytes"], "conflicting atom size")
        atoms[row["sha256"]] = row["bytes"]
        if source in selection:
            destination = safe(selection[source])
            found[source] = {"source": source, "path": destination,
                             **{k: row[k] for k in ("bytes", "sha256", "mode")}}
    require(set(found) == set(selection), "missing requested development inputs: " + repr(sorted(set(selection) - set(found))))
    require(len({row["path"] for row in found.values()}) == len(found), "duplicate development output path")
    return found, atoms


def extract(archive_path, output, selection=SELECTION, manifest_pin=MANIFEST,
            expected_files=96765, expected_bytes=2237663503):
    """Read the archive in order; write only selected atoms and their distinct destinations."""
    before = identity(archive_path)
    found, atoms, selected_atoms, seen, written = None, None, {}, set(), set()
    with tarfile.open(archive_path, "r|xz") as archive:
        for member in archive:
            name = safe(member.name)
            require(member.isfile() and name not in seen, "duplicate or non-file archive member")
            seen.add(name)
            if name == "manifest.json":
                require(len(seen) == 1 and member.size == manifest_pin["bytes"], "manifest must be the first member")
                raw = archive.extractfile(member).read()
                require(pin(raw) == manifest_pin, "wrong original manifest")
                found, atoms = select_rows(decode(raw), selection, expected_files, expected_bytes)
                for row in found.values():
                    selected_atoms.setdefault(row["sha256"], []).append(row)
            elif name == "source-observations.json":
                require(found is not None and len(seen) == 2, "wrong observation member order")
            else:
                require(found is not None and "source-observations.json" in seen
                        and name.startswith("atoms/") and re.fullmatch("[0-9a-f]{64}", name[6:]),
                        "unexpected scientific archive member")
                digest = name[6:]
                require(digest in atoms and member.size == atoms[digest], "wrong scientific atom size")
                if digest in selected_atoms:
                    raw = archive.extractfile(member).read()
                    require(pin(raw) == {"bytes": atoms[digest], "sha256": digest}, "wrong selected atom")
                    for row in selected_atoms[digest]:
                        save(output / row["path"], raw, row["mode"])
                        written.add(row["source"])
    require(found is not None and written == set(selection), "incomplete selected extraction")
    require(seen == {"manifest.json", "source-observations.json"} | {"atoms/" + s for s in atoms},
            "incomplete scientific archive namespace")
    require(identity(archive_path) == before, "archive changed during extraction")
    for row in found.values():
        read(output / row["path"], row)
    return list(found.values())


def check_workspace(output):
    source = output / "source/tools/current_runtime/source"
    manifest = decode(read(source / "manifest.json"))
    require(manifest["runtime"]["sha256"] == RUNTIME["sha256"]
            and manifest["runtime"]["functions"] == 3847
            and tuple(row["name"] for row in manifest["units"]) == UNITS, "wrong complete HIA source")
    read(source / "runtime.hepta", RUNTIME)
    for row in manifest["units"]:
        raw = read(source / safe(row["path"]))
        require(pin(raw)["sha256"] == row["sha256"], "wrong HIA compilation unit")
    read(output / "native/heptatorch", IMAGE)
    for name, expected in TOOL_PINS.items():
        read(output / "toolchain" / name, expected)
    build = decode(read(output / "reference/build.json"))
    require(build["status"] == "PASS_NATIVE_BUILD_ONLY" and build["native_sha256"] == IMAGE["sha256"]
            and build["source_sha256"] == RUNTIME["sha256"] and len(build["processes"]) == 32,
            "wrong original native build")
    return build


def rebuild(output, timeout):
    """Execute all 31 native compiles and the native link with the unchanged frozen builder."""
    reference = check_workspace(output)
    source = output / "source/tools/current_runtime/source"
    argv = [sys.executable, "-I", "-S", "-B", str(output / "source/tools/current_runtime/build.py"),
            "--manifest", str(source / "manifest.json"), "--source-root", str(source),
            "--compiler", str(output / "toolchain/stack-module-compiler"),
            "--linker", str(output / "toolchain/stack-linker-session"),
            "--output", str(output / "cold")]
    save_json(output / "cold-request.json", {"argv": argv, "timeout_seconds": timeout})
    started = time.monotonic()
    process = subprocess.Popen(argv, cwd=output, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                               start_new_session=True,
                               env={"PATH": os.defpath, "LC_ALL": "C", "PYTHONNOUSERSITE": "1"})
    try:
        stdout, stderr = process.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        # The compiler/linker inherit this process group. Stop the complete
        # build on timeout before draining and preserving its original streams.
        os.killpg(process.pid, signal.SIGKILL)
        stdout, stderr = process.communicate()
        save(output / "cold.stdout", stdout)
        save(output / "cold.stderr", stderr)
        save_json(output / "cold-terminal.json", {"status": "TIMEOUT", "timeout_seconds": timeout,
                                                  "exit_code": process.returncode, "process_group_killed": True})
        raise
    save(output / "cold.stdout", stdout)
    save(output / "cold.stderr", stderr)
    save_json(output / "cold-terminal.json", {"exit_code": process.returncode, "seconds": time.monotonic() - started})
    require(process.returncode == 0 and not stderr, "frozen native builder failed; complete streams retained")
    built = decode(read(output / "cold/build.json"))
    read(output / "cold/heptatorch", IMAGE)
    require(built["status"] == "PASS_NATIVE_BUILD_ONLY" and built["limits"] == reference["limits"]
            and built["source_sha256"] == reference["source_sha256"]
            and len(built["processes"]) == 32 and built["objects_reused"] is False,
            "incomplete native cold build")
    expected = {row["name"]: row for row in reference["units"]}
    require({row["name"] for row in built["units"]} == set(expected), "changed native unit set")
    for row in built["units"]:
        old = expected[row["name"]]
        require(all(row[key] == old[key] for key in ("source_sha256", "object_sha256", "object_bytes")),
                "cold native object differs: " + row["name"])
        read(output / "cold" / (row["name"] + ".o"), {"bytes": old["object_bytes"], "sha256": old["object_sha256"]})
    return {"status": "PASS_FRESH_NATIVE_BUILD", "native_processes": 32, "objects_compared": 31,
            "image": IMAGE, "native_image_executed": False, "torch_executed": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--packet", type=Path, default=PACKET)
    parser.add_argument("--archive", type=Path, help="Existing original scientific-atoms.tar.xz; its full bytes are verified.")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--build", action="store_true", help="Execute the frozen native compiler and linker after materialization.")
    parser.add_argument("--timeout", type=int, default=600)
    args = parser.parse_args()
    require(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
            "run with python3 -I -S -B")
    require(args.timeout > 0, "timeout must be positive")
    output = args.output.absolute()
    output.mkdir(parents=True, exist_ok=False)
    started = time.monotonic()
    archive_path = args.archive.absolute() if args.archive else output / "scientific-atoms.tar.xz"
    if args.archive is None:
        assemble(args.packet.resolve(strict=True), archive_path)
    read(archive_path, ARCHIVE)
    rows = extract(archive_path, output)
    read(archive_path, ARCHIVE)
    check_workspace(output)
    report = {"schema": "heptatorch.joint3892.developer-workspace.v1", "status": "PASS_SELECTED_DEVELOPMENT_INPUTS",
              "archive": ARCHIVE, "original_manifest": MANIFEST, "files": rows,
              "materialized_files": len(rows), "materialized_bytes": sum(row["bytes"] for row in rows),
              "source_functions": 3847, "compilation_units": 31, "native_image": IMAGE,
              "historical_scientific_files": 96765, "historical_scientific_bytes": 2237663503,
              "historical_replay_executed": False, "historical_identity_claimed": False,
              "numerical_qualification_transferred": False, "default_runtime_changed": False,
              "full_pytorch_rewrite_complete": False}
    if args.build:
        report["cold_build"] = rebuild(output, args.timeout)
    for row in rows:
        read(output / row["path"], row)
    report["seconds"] = time.monotonic() - started
    save_json(output / "report.json", report)
    print(json.dumps({k: report[k] for k in ("status", "materialized_files", "materialized_bytes", "seconds")}), flush=True)


if __name__ == "__main__":
    main()
