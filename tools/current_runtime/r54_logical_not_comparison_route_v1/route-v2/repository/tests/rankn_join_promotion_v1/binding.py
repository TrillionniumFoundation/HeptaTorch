"""Bind complete HIA source, every native object and actual compiler/linker streams."""
import hashlib
import importlib.util
import json
from pathlib import Path
import stat
import struct

ROOT = Path(__file__).resolve().parents[2]
STANDALONE_SOURCE = "4cc03fdc2dd21a015ca80a6366467d813e09cf7b16f66fb6df39d3e31a91d34f"
COMPILER = "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"
LINKERS = {"8f3da261f5ef3924460897031a23ed1eb4d69cac9537e8da87a6cea738cf4417",
           "63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68"}


def need(condition, message):
    if not condition:
        raise AssertionError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def read(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode), "ordinary complete build file: " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns")
    need(len(raw) == before.st_size and all(getattr(before, field) == getattr(after, field) for field in fields),
         "stable complete build file: " + str(path))
    return raw


def bind(report_path, binary, source_sha256):
    report_path, binary = Path(report_path).resolve(), Path(binary).resolve()
    raw_report = read(report_path)
    report = json.loads(raw_report)
    root = report_path.parent
    need(report["schema"] == "heptatorch.complete-runtime-build.v1"
         and report["status"] == "PASS_NATIVE_BUILD_ONLY", "successful complete native build")
    need(report["objects_reused"] is False and report["all_inputs_unchanged"] is True
         and report["link_exit"] == 0, "fresh actual native compiler/linker sequence")
    runtime, image, manifest_raw = read(root / "runtime.hepta"), read(binary), read(root / "manifest.json")
    need(sha(runtime) == report["source_sha256"] == source_sha256, "explicit complete candidate source")
    need(sha(image) == report["native_sha256"] and len(image) == report["native_bytes"]
         and image == read(root / "heptatorch"), "executed image equals actual linker output")
    need(sha(manifest_raw) == report["manifest_sha256"], "complete source partition manifest")
    manifest = json.loads(manifest_raw)
    compose_path = ROOT / "tools/current_runtime/rankn_join_promotion_v1/compose.py"
    spec = importlib.util.spec_from_file_location("join_promotion_bind_compose", compose_path)
    composer = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(composer)
    functions = composer.functions(runtime)
    need(len(functions) == report["functions"] == report["complete_core_bodies_matched"], "every core function")
    kernels = composer.functions(read(compose_path.with_name("kernels.hepta")))
    for name, body in kernels.items():
        need(functions.get(name) == body, "exact join promotion kernel present: " + name)
    need(functions["rankn_join_tensor"] == read(compose_path.with_name("rankn_join_tensor.hepta")),
         "whole public mixed-dtype admission and forwarding body")
    original = read(ROOT / "tools/current_runtime/rankn_join_v1/added/rankn_join_tensor.hepta")
    need(functions["rankn_join_promoted_original_tensor"] == original.replace(
         b"fn rankn_join_tensor(", b"fn rankn_join_promoted_original_tensor(", 1),
         "entire same-dtype native implementation preserved")
    need(report["compiler_sha256"] == COMPILER and report["linker_sha256"] in LINKERS,
         "pinned supported native toolchain")
    for name, expected in (("stack-module-compiler", COMPILER), ("stack-linker-session", report["linker_sha256"])):
        need(sha(read(root / "toolchain" / name)) == expected, "exact native tool snapshot")
    units = manifest["units"]
    processes = {row["name"]: row for row in report["processes"]}
    need(len(units) == len(report["units"]) == report["units_planned"]
         and len(processes) == len(report["processes"]) == len(units) + 1,
         "all unique native compile/link processes")
    need([row["name"] for row in units] == [row["name"] for row in report["units"]]
         and set(processes) == {row["name"] for row in units} | {"link"}, "complete ordered object inventory")
    for name, process in processes.items():
        need(process["started"] is process["stdout_EOF"] is process["stderr_EOF"] is True
             and process["exit_code"] == 0 and not process.get("timed_out", False), "actual successful process: " + name)
        stderr = read(root / (name + ".stderr"))
        need(stderr == b"" and process["stderr_bytes"] == 0 and process["stderr_sha256"] == sha(stderr),
             "complete empty compiler/linker stderr")
    objects = []
    for unit, result in zip(units, report["units"]):
        name, process = unit["name"], processes[unit["name"]]
        source, obj = read(root / (name + ".hepta")), read(root / (name + ".o"))
        need(sha(source) == unit["sha256"] == result["source_sha256"] == process["input_sha256"]
             and len(source) == process["input_bytes"], "complete native compiler input")
        need(sha(obj) == result["object_sha256"] == process["stdout_sha256"]
             and len(obj) == result["object_bytes"] == process["stdout_bytes"], "complete native object output")
        objects.append(obj)
    expected_link = b"HIACGS01" + struct.pack("<3Q", len(objects), 4, 0) + b"step"
    expected_link += b"".join(struct.pack("<Q", len(obj)) + obj for obj in objects)
    link_request, link = read(root / "link.request.bin"), processes["link"]
    need(link_request == expected_link and sha(link_request) == link["input_sha256"]
         and len(link_request) == link["input_bytes"], "whole linker input contains every real object in order")
    need(link["stdout_sha256"] == sha(image) and link["stdout_bytes"] == len(image), "whole native linker output")
    need(read(report_path) == raw_report, "original build report unchanged")
    return dict(report_path=str(report_path), report_sha256=sha(raw_report), native_sha256=sha(image),
                source_sha256=source_sha256, manifest_sha256=sha(manifest_raw), functions=len(functions),
                objects=len(units), compiler_sha256=COMPILER, linker_sha256=report["linker_sha256"],
                cold_build=True)
