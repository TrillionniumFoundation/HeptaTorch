"""Bind actual cold native build bytes and the exact two repaired HIA helpers."""
import hashlib
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[2]
PRODUCTION = ROOT / "tools/current_runtime/rankn_empty_tensor_v1"
TOOLS = {
    "compiler": ("stack-module-compiler", "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"),
    "linker": ("stack-linker-session", "761a941fd7a2d53eb9b45869fcfc20e970640e9dd11d60f7c61a89812b61d74e"),
}


def need(ok, message):
    if not ok:
        raise AssertionError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def bind_build(report_path, binary):
    report_path, binary = report_path.resolve(), binary.resolve()
    report = json.loads(report_path.read_text())
    root = report_path.parent
    need(report["schema"] == "heptatorch.complete-runtime-build.v1"
         and report["status"] == "PASS_NATIVE_BUILD_ONLY" and report["all_inputs_unchanged"] is True
         and report["objects_reused"] is False and report["link_exit"] == 0, "complete successful cold build")
    source = (root / "runtime.hepta").read_bytes()
    image = binary.read_bytes()
    need(sha(source) == report["source_sha256"] and sha(image) == report["native_sha256"]
         and len(image) == report["native_bytes"] and (root / "heptatorch").read_bytes() == image,
         "actual complete source and executed linker output")
    for name in ("rankn_wire_geometry_count", "rankn_geometry_count"):
        after = (PRODUCTION / "after" / (name + ".hepta")).read_bytes()
        need(source.count(after) == 1, "actual compiled repaired helper " + name)
    manifest_raw = (root / "manifest.json").read_bytes()
    manifest = json.loads(manifest_raw)
    need(sha(manifest_raw) == report["manifest_sha256"] and manifest["runtime"]["sha256"] == sha(source),
         "complete source manifest")
    need(report["functions"] == len(re.findall(rb"^fn ", source, re.M)) == report["complete_core_bodies_matched"],
         "complete actual function population")
    units = report["units"]
    processes = {row["name"]: row for row in report["processes"]}
    need(report["units_planned"] == len(units) == len(manifest["units"])
         and len(processes) == len(report["processes"]) == len(units) + 1,
         "one fresh process for every object and linker")
    for role, (name, digest) in TOOLS.items():
        need(report[role + "_sha256"] == digest == sha((root / "toolchain" / name).read_bytes()), "pinned native tool " + role)
    for row in processes.values():
        need(row["started"] is True and row["exit_code"] == 0 and row["stdout_EOF"] is True
             and row["stderr_EOF"] is True and row["stderr_bytes"] == 0
             and (root / (row["name"] + ".stderr")).read_bytes() == b"", "real process clean exit and EOF")
        need(not any(row.get(key) for key in ("timed_out", "forced_cleanup", "cleanup_errors", "execution_error")),
             "no partial compiler/linker execution")
    for unit, entry in zip(units, manifest["units"]):
        name = unit["name"]
        need(name == entry["name"], "manifest preserves compiled object order")
        raw, obj = (root / (name + ".hepta")).read_bytes(), (root / (name + ".o")).read_bytes()
        process = processes[name]
        need(sha(raw) == entry["sha256"] == unit["source_sha256"] == process["input_sha256"]
             and len(raw) == process["input_bytes"], "actual complete compiler input")
        need(sha(obj) == unit["object_sha256"] == process["stdout_sha256"]
             and len(obj) == unit["object_bytes"] == process["stdout_bytes"], "actual complete compiler output")
    request = (root / "link.request.bin").read_bytes()
    link = processes["link"]
    need(sha(request) == link["input_sha256"] and len(request) == link["input_bytes"]
         and sha(image) == link["stdout_sha256"] and len(image) == link["stdout_bytes"], "actual complete native link")
    return dict(report_sha256=sha(report_path.read_bytes()), source_sha256=sha(source), native_sha256=sha(image),
                manifest_sha256=sha(manifest_raw), functions=report["functions"], objects=len(units),
                complete_cold_build=True, repaired_helpers_compiled=True)
