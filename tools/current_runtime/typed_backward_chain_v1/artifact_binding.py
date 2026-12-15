#!/usr/bin/env python3
"""Compare declared extension-profile native artifacts from two distinct cold builds byte for byte.

Each build's JSON receipts are bound to its own files. Receipt bytes, paths and
timings are deliberately excluded from the cross-build reproducibility check.
This gate does not execute the runtime or transfer any earlier qualification.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import struct
import sys

COMPILER_SHA = "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"
LINKER_SHA = "8f3da261f5ef3924460897031a23ed1eb4d69cac9537e8da87a6cea738cf4417"
PROFILES = {"typed2067": (2067, "hiatback221")}
CHUNK_BYTES = 1 << 20


def need(condition, message):
    if not condition:
        raise ValueError(message)


def signature(value):
    return (value.st_dev, value.st_ino, value.st_mode, value.st_size,
            value.st_mtime_ns, value.st_ctime_ns)


def read(path):
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode), "ordinary artifact required: " + str(path))
    raw = path.read_bytes()
    need(signature(before) == signature(path.lstat()) and len(raw) == before.st_size,
         "artifact changed during read: " + str(path))
    return raw


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def compare_files(first, second):
    """Read both complete files; digest agreement alone is not the predicate."""
    left, right = first.lstat(), second.lstat()
    need(stat.S_ISREG(left.st_mode) and stat.S_ISREG(right.st_mode),
         "two ordinary independently built artifacts required")
    need((left.st_dev, left.st_ino) != (right.st_dev, right.st_ino),
         "the two cold builds must not share an artifact inode")
    need(left.st_size == right.st_size, "artifact lengths differ: " + first.name)
    digest = hashlib.sha256()
    count = 0
    with first.open("rb") as a, second.open("rb") as b:
        while True:
            x, y = a.read(CHUNK_BYTES), b.read(CHUNK_BYTES)
            need(x == y, "actual artifact bytes differ: " + first.name)
            if not x:
                break
            digest.update(x)
            count += len(x)
    need(signature(left) == signature(first.lstat())
         and signature(right) == signature(second.lstat()) and count == left.st_size,
         "complete artifact pair changed during comparison")
    return dict(bytes=count, sha256=digest.hexdigest())


def process(receipt, name, source, result, stderr):
    need(receipt["name"] == name and receipt["started"] is True
         and receipt["exit_code"] == 0 and receipt["stdout_EOF"] is True
         and receipt["stderr_EOF"] is True and not receipt.get("timed_out", False)
         and not receipt.get("execution_error"), "clean actual build process: " + name)
    for prefix, raw in (("input", source), ("stdout", result), ("stderr", stderr)):
        value = identity(raw)
        need(receipt[prefix + "_bytes"] == value["bytes"]
             and receipt[prefix + "_sha256"] == value["sha256"],
             "whole process stream binding: " + name + "/" + prefix)
    need(stderr == b"", "compiler/linker stderr must be empty: " + name)


def bind(directory, functions, prefix):
    report_raw = read(directory / "build.json")
    report = json.loads(report_raw)
    need(report["schema"] == "heptatorch.complete-runtime-build.v1"
         and report["status"] == "PASS_NATIVE_BUILD_ONLY"
         and report["functions"] == report["complete_core_bodies_matched"] == functions
         and report["units_planned"] == 37 and report["objects_reused"] is False
         and report["all_inputs_unchanged"] is True,
         "complete fresh declared-profile, 37-unit native build receipt")
    need([unit["name"] for unit in report["units"]] == ["rng03", *(f"{prefix}_{number:02d}" for number in range(35)), "owners"]
         and len(report["processes"]) == 38, "every original unit and linker process")
    artifacts = {}

    def artifact(name):
        raw = read(directory / name)
        artifacts[name] = identity(raw)
        return raw

    runtime = artifact("runtime.hepta")
    need(artifacts["runtime.hepta"]["sha256"] == report["source_sha256"]
         and len(re.findall(rb"^fn ", runtime, re.M)) == functions,
         "complete current HIA source")
    manifest = read(directory / "manifest.json")
    need(identity(manifest)["sha256"] == report["manifest_sha256"],
         "this build's complete manifest, independently of the other build")
    objects = []
    for unit, receipt in zip(report["units"], report["processes"][:-1]):
        name = unit["name"]
        source = artifact(name + ".hepta")
        obj = artifact(name + ".o")
        stderr = artifact(name + ".stderr")
        need(artifacts[name + ".hepta"]["sha256"] == unit["source_sha256"]
             and artifacts[name + ".o"] == dict(bytes=unit["object_bytes"], sha256=unit["object_sha256"])
             and unit["compiler_exit"] == unit["compiler_stderr_bytes"] == 0,
             "complete compiled unit and object: " + name)
        process(receipt, name, source, obj, stderr)
        objects.append(obj)
    request = artifact("link.request.bin")
    expected = b"HIACGS01" + struct.pack("<3Q", 37, 4, 0) + b"step"
    expected += b"".join(struct.pack("<Q", len(obj)) + obj for obj in objects)
    need(request == expected, "complete link request contains every actual object in order")
    native = artifact("heptatorch")
    stderr = artifact("link.stderr")
    need(report["native_basename"] == "heptatorch"
         and artifacts["heptatorch"] == dict(bytes=report["native_bytes"], sha256=report["native_sha256"])
         and native.startswith(b"\x7fELF") and report["link_exit"] == 0,
         "complete linked native ELF")
    process(report["processes"][-1], "link", request, native, stderr)
    for name, field, expected_sha in (
        ("stack-module-compiler", "compiler_sha256", COMPILER_SHA),
        ("stack-linker-session", "linker_sha256", LINKER_SHA),
    ):
        artifact("toolchain/" + name)
        need(artifacts["toolchain/" + name]["sha256"] == report[field] == expected_sha,
             "complete pinned native tool: " + name)
    present = {p.name for p in directory.iterdir() if p.suffix in (".hepta", ".o", ".stderr")}
    declared = {name for name in artifacts if "/" not in name and Path(name).suffix in (".hepta", ".o", ".stderr")}
    need(present == declared, "exact complete native source/object/stderr population")
    need({p.name for p in (directory / "toolchain").iterdir()}
         == {"stack-module-compiler", "stack-linker-session"}, "exact native tool population")
    return dict(build_report=identity(report_raw), manifest=identity(manifest),
        source_sha256=report["source_sha256"], native_sha256=report["native_sha256"],
        functions=functions, units=37, artifacts=artifacts)


def check(first, second, functions, prefix):
    need(first != second and not os.path.samefile(first, second), "two distinct cold build directories")
    a, b = bind(first, functions, prefix), bind(second, functions, prefix)
    need(set(a["artifacts"]) == set(b["artifacts"]), "same complete artifact population")
    compared = {}
    for name in sorted(a["artifacts"]):
        need(not name.endswith(".json"), "JSON receipts are outside the reproducibility predicate")
        value = compare_files(first / name, second / name)
        need(value == a["artifacts"][name] == b["artifacts"][name], "exact artifact receipt agreement: " + name)
        compared[name] = value
    need(bind(first, functions, prefix) == a and bind(second, functions, prefix) == b, "both complete selected build artifact sets unchanged")
    return dict(schema="heptatorch.native-extensions.cold-pair.v3",
        status="PASS_COMPLETE_NATIVE_ARTIFACT_BYTE_IDENTITY", functions=functions, units=37,
        source_sha256=a["source_sha256"], native_sha256=a["native_sha256"],
        first=dict(directory=str(first), build_report=a["build_report"], manifest=a["manifest"]),
        second=dict(directory=str(second), build_report=b["build_report"], manifest=b["manifest"]),
        compared_artifacts=compared, compared_files=len(compared),
        actual_artifacts_compared_byte_for_byte=True, shared_artifact_inodes_rejected=True,
        receipts_independently_bound=True, json_receipts_compared_for_reproducibility=False,
        complete_external_build_input_custody_rechecked=False, native_executed=False,
        runtime_qualified=False, full_pytorch_rewrite_complete=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("first", "second", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--profile", choices=tuple(PROFILES), default="typed2067")
    args = parser.parse_args()
    functions, prefix = PROFILES[args.profile]
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "isolated complete gate with assertions enabled")
    output = args.output.resolve()
    need(not output.exists(), "new cold-pair report path required")
    output.parent.mkdir(parents=True, exist_ok=True)
    try:
        result = check(args.first.resolve(strict=True), args.second.resolve(strict=True), functions, prefix)
    except Exception as error:
        output.write_text(json.dumps(dict(status="FAIL_NATIVE_ARTIFACT_BYTE_IDENTITY",
            error_type=type(error).__name__, error=str(error)), sort_keys=True, indent=2) + "\n")
        raise
    result["profile"] = args.profile
    output.write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
    print(json.dumps({key: value for key, value in result.items() if key != "compared_artifacts"}, sort_keys=True))


if __name__ == "__main__":
    main()

# BEGIN_TYPED2067_ARTIFACT_DERIVATION
ORIGINAL_READER_SHA = "4c61a53e3a53efc3733301f20a7d5a6cdbbfb10eb53d7c62c9e3e21f2d737b58"
DECLARED_EDITS = [["PROFILES = {\"integrated1952\": (1952, \"hiavjp210\")}","PROFILES = {\"typed2067\": (2067, \"hiatback221\")}",1],["report[\"units_planned\"] == 36","report[\"units_planned\"] == 37",1],["range(34)","range(35)",1],["len(report[\"processes\"]) == 37","len(report[\"processes\"]) == 38",1],["struct.pack(\"<3Q\", 36, 4, 0)","struct.pack(\"<3Q\", 37, 4, 0)",1],["units=36","units=37",2],["36-unit","37-unit",1],["default=\"integrated1952\"","default=\"typed2067\"",1]]
def basis_check(repository):
    original = read(Path(repository) / "tests/native_extensions_v3/cold_pair.py")
    need(identity(original)["sha256"] == ORIGINAL_READER_SHA, "complete frozen 36-unit artifact reader")
    own = read(Path(__file__).resolve())
    current = own.split(b"\n# BEGIN_TYPED2067_ARTIFACT_DERIVATION\n", 1)[0]
    for before, after, count in reversed(DECLARED_EDITS):
        need(current.count(after.encode()) == count, "exact declared 37-unit artifact adaptation")
        current = current.replace(after.encode(), before.encode())
    need(current == original, "whole original artifact gate inverse; all other predicates preserved")
    return dict(original=identity(original), current=identity(own), complete_inverse=True, edits=DECLARED_EDITS,
                runtime_units=35, auxiliary_units=2, total_units=37, artifacts=117)
