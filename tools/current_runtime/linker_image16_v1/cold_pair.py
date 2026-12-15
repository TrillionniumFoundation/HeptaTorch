#!/usr/bin/env python3
"""Read every image16 tool artifact, process stream and input before comparing two cold builds."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import stat
import struct
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
COMPILER_SHA = "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"
BOOTSTRAP_LINKER_SHA = "fa3065b5dc42bfe09fd29cf773c5adc5a9296c125a6a161daecf2fa885ea160b"


def need(ok, message):
    if not ok:
        raise ValueError(message)


def signature(value):
    return tuple(getattr(value, name) for name in
                 ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns"))


def read(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode), "ordinary artifact: " + str(path))
    raw = path.read_bytes()
    need(signature(before) == signature(path.lstat()) and len(raw) == before.st_size,
         "entire artifact stable while read: " + str(path))
    return raw


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def request(obj):
    return b"HIASTKL1" + struct.pack("<3Q", 1, 2, 0) + b"f0" + struct.pack("<Q", len(obj)) + obj


def bind(directory):
    directory = Path(directory).resolve(strict=True)
    report_raw = read(directory / "build.json")
    report = json.loads(report_raw)
    lock = json.loads(read(HERE / "native-lock.json"))
    need(report["schema"] == "heptatorch.linker-image16.build.v1"
         and report["status"] == "PASS_NATIVE_IMAGE16_LINKER_BUILD_ONLY"
         and report["native_identity_locked"] is True and report["native_lock"] == lock
         and report["all_inputs_unchanged"] is True
         and report["input_bytes"] == 32 << 20 and report["application_image_limit"] == 16 << 20
         and report["workspace_bytes"] == 32 << 20 and report["stack_bytes"] == 8 << 20
         and report["complete_bootstrap_authoring_inverse"] is True
         and report["bootstrap_changed_functions"] == ["headers"]
         and report["complete_entropy_source_inverse"] is True
         and report["application_startup_unchanged"] is True,
         "entire independently pinned image16 bootstrap receipt")
    artifacts, raw_files = {}, {}
    def artifact(name):
        raw = read(directory / name)
        artifacts[name], raw_files[name] = identity(raw), raw
        return raw
    for name in ("bootstrap-authoring.txt", "bootstrap.hepta", "bootstrap-prefix.bin",
                 "bootstrap-startup-authoring.txt", "linker.hepta", "source-admission.json",
                 "generator-session-linker-image16", "derived-build.py", "build-derivation.json"):
        artifact(name)
    build = load(HERE / "build.py", "image16_complete_derivation_reader")
    derived, proof = build.derive()
    need(derived == raw_files["derived-build.py"] and proof == report["build_derivation"]
         == json.loads(raw_files["build-derivation.json"]), "complete original bootstrap inverse recomputed")
    source = build.source_helper()
    entropy = read(ROOT / "tools/current_runtime/entropy_linker/source/linker.hepta")
    expected, source_proof = source.transform(entropy)
    need(expected == raw_files["linker.hepta"] and source_proof == json.loads(raw_files["source-admission.json"])
         and source_proof["complete_source_inverse"] is True
         and source_proof["relocation_bitmap_interval"] == [16 << 20, 32 << 20]
         and source_proof["relocation_bitmap_metadata_disjoint"] is True,
         "complete44 functions and nine-constant bitmap/source inverse recomputed")
    need(report["entropy_source_sha256"] == identity(expected)["sha256"] == lock["entropy_source_sha256"]
         and report["bootstrap_source_sha256"] == artifacts["bootstrap.hepta"]["sha256"]
         and report["entropy_changes"] == source_proof["changes"], "actual complete declared source bodies")
    names = ("compile-bootstrap", "link-bootstrap", "compile-entropy", "link-entropy")
    need([row["name"] for row in report["processes"]] == list(names), "all four actual native tool processes")
    for row in report["processes"]:
        name = row["name"]
        need(row["started"] is True and row["exit_code"] == 0 and row["stdout_EOF"] is True
             and row["stderr_EOF"] is True and row["timed_out"] is False,
             "complete successful actual native process: " + name)
        for stream, prefix in (("input.bin", "stdin"), ("stdout.bin", "stdout"), ("stderr.bin", "stderr")):
            raw = artifact(name + "/" + stream)
            need(identity(raw) == dict(bytes=row[prefix + "_bytes"], sha256=row[prefix + "_sha256"]),
                 "whole original process stream: " + name + "/" + stream)
        need(raw_files[name + "/stderr.bin"] == b"", "empty actual compiler/linker stderr")
        product = name + ("/object.o" if name.startswith("compile-") else "/tool")
        raw = artifact(product)
        need(raw == raw_files[name + "/stdout.bin"] and raw[:6] == b"\x7fELF\x02\x01"
             and struct.unpack_from("<H", raw, 18)[0] == 62
             and struct.unpack_from("<H", raw, 16)[0] == (1 if name.startswith("compile-") else 2),
             "entire actual x86-64 object or tool equals original stdout")
        tool = Path(row["argv"][0])
        need(len(row["argv"]) == 1, "original native tool invocation")
        if name == "link-entropy":
            need(tool.resolve(strict=True) == directory / "link-bootstrap/tool"
                 and row["tool_sha256"] == artifacts["link-bootstrap/tool"]["sha256"], "actual local bootstrap tool")
        else:
            required = COMPILER_SHA if name.startswith("compile-") else BOOTSTRAP_LINKER_SHA
            need(row["tool_sha256"] == required == report["inputs"][str(tool)]["sha256"],
                 "actual fixed external native tool")
    need(raw_files["compile-bootstrap/input.bin"] == raw_files["bootstrap.hepta"]
         and raw_files["compile-entropy/input.bin"] == raw_files["linker.hepta"]
         and raw_files["link-bootstrap/input.bin"] == request(raw_files["compile-bootstrap/object.o"])
         and raw_files["link-entropy/input.bin"] == request(raw_files["compile-entropy/object.o"]),
         "complete compiler sources and link requests contain the actual objects")
    product = raw_files["generator-session-linker-image16"]
    need(product == raw_files["link-entropy/tool"] and identity(product) == lock["native"]
         == dict(bytes=report["native_bytes"], sha256=report["native_sha256"]),
         "new independently pinned complete native linker")
    snapshots = report["complete_input_snapshots"]
    need(set(snapshots) == set(report["inputs"]), "complete executed input snapshot census")
    for name, fact in report["inputs"].items():
        saved = snapshots[name]
        need(saved == dict(path="input-snapshots/" + fact["sha256"] + ".bin", **fact), "literal input snapshot identity")
        raw = artifact(saved["path"])
        need(raw == read(Path(name)) and identity(raw) == {k: fact[k] for k in ("bytes", "sha256")}
             and stat.S_IMODE(Path(name).stat().st_mode) == fact["mode"], "all executed input bodies unchanged")
    present = {str(path.relative_to(directory)) for path in directory.rglob("*") if path.is_file()}
    need(present == set(artifacts) | {"build.json"}, "exact entire tool artifact population")
    return dict(build_report=identity(report_raw), artifacts=artifacts,
        native=lock["native"], input_count=len(snapshots), process_count=4,
        complete_source_inverse=True, complete_bootstrap_inverse=True,
        complete_original_streams_and_inputs_read=True)


def compare(first, second):
    first, second = Path(first).resolve(strict=True), Path(second).resolve(strict=True)
    need(first != second and not os.path.samefile(first, second), "two independent cold build directories")
    left, right = bind(first), bind(second)
    need(set(left["artifacts"]) == set(right["artifacts"]), "identical full artifact census")
    compared = {}
    for name in sorted(left["artifacts"]):
        a, b = first / name, second / name
        before_a, before_b = a.stat(), b.stat()
        need((before_a.st_dev, before_a.st_ino) != (before_b.st_dev, before_b.st_ino),
             "cold artifacts do not share an inode")
        raw_a, raw_b = read(a), read(b)
        need(raw_a == raw_b and identity(raw_a) == left["artifacts"][name] == right["artifacts"][name],
             "whole actual artifact byte equality: " + name)
        need(signature(before_a) == signature(a.stat()) and signature(before_b) == signature(b.stat()),
             "stable physical cold artifacts during comparison")
        compared[name] = identity(raw_a)
    need(bind(first) == left and bind(second) == right, "complete tool builds and all original inputs unchanged")
    return dict(schema="heptatorch.linker-image16.complete-cold-pair.v1",
        status="PASS_IMAGE16_COMPLETE_COLD_TOOL_BYTE_IDENTITY", compared_files=len(compared),
        compared_artifacts=compared, native=left["native"], first=left, second=right,
        actual_artifacts_compared_byte_for_byte=True, shared_artifact_inodes_rejected=True,
        all_four_process_streams_per_build_read=True, complete_external_inputs_rechecked=True,
        json_build_receipts_independently_bound=True, tool_identity_locked=True,
        application_capacity_validated=False, application_executed=False,
        runtime_qualified=False, full_pytorch_rewrite_complete=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("first", "second", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "use Python -I -S -B with assertions enabled")
    need(not args.output.exists(), "new full cold-pair receipt")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    try:
        report = compare(args.first, args.second)
    except BaseException as error:
        args.output.write_text(json.dumps(dict(status="FAIL_IMAGE16_COMPLETE_COLD_TOOL",
            error_type=type(error).__name__, error=str(error)), sort_keys=True, indent=2) + "\n")
        raise
    args.output.write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({k: report[k] for k in ("status", "compared_files", "native", "tool_identity_locked",
         "application_capacity_validated", "application_executed")}, sort_keys=True))


if __name__ == "__main__":
    main()
