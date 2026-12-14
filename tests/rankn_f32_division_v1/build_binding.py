"""Bind the exact native f32-division1531 source, manifest, tools and all cold streams.

This is a pure archive reader. It does not compile or execute the candidate.
"""
import hashlib
import json
from pathlib import Path
import re
import stat
import struct

SOURCE = "570476c418378b23a945ae026f2b6e455ff39baf3c8d1a5486bbc42929cdd88c"
IMAGE = "632ada0c2e7502aadcc573cb9e22968e1f183b2f13d3840894f2eb97de591b41"
MANIFEST = "540944eb20e1f56e4ca2e1c47c835414543ef58899e083c36daa86bc28d57b55"
FUNCTIONS = 1531
UNITS = 29
TOOLS = {
    "compiler": ("stack-module-compiler", "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"),
    "linker": ("stack-linker-session", "761a941fd7a2d53eb9b45869fcfc20e970640e9dd11d60f7c61a89812b61d74e"),
}


def need(ok, message):
    if not ok:
        raise AssertionError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def read(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode), (str(path), "regular complete retained file"))
    raw = path.read_bytes()
    after = path.lstat()
    identity = lambda s: (s.st_dev, s.st_ino, s.st_mode, s.st_size, s.st_mtime_ns, s.st_ctime_ns)
    need(identity(before) == identity(after) and len(raw) == before.st_size,
         (str(path), "stable entire byte stream"))
    return raw


def bind_build(report_path, binary):
    """Verify every recorded compiler stdin/stdout/stderr and linker input/output."""
    report_path, binary = Path(report_path), Path(binary)
    raw_report = read(report_path)
    report = json.loads(raw_report)
    root = report_path.parent
    need(report["schema"] == "heptatorch.complete-runtime-build.v1"
         and report["status"] == "PASS_NATIVE_BUILD_ONLY", "complete native build receipt")
    need(report["source_sha256"] == SOURCE and report["native_sha256"] == IMAGE
         and report["manifest_sha256"] == MANIFEST, "fixed complete source, linked image and source manifest")
    need(report["all_inputs_unchanged"] is True and report["objects_reused"] is False
         and report["link_exit"] == 0, "cold compilation without reused objects")
    need(report["functions"] == report["complete_core_bodies_matched"] == FUNCTIONS
         and report["units_planned"] == len(report["units"]) == UNITS,
         "complete 1531 core functions and 29 compiler units")
    runtime = read(root / "runtime.hepta")
    need(sha(runtime) == SOURCE and len(runtime) == 4897189, "complete actual HIA aggregate")
    names = re.findall(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\(", runtime, re.M)
    need(len(names) == len(set(names)) == FUNCTIONS, "complete unique actual core function population")
    manifest_raw = read(root / "manifest.json")
    need(sha(manifest_raw) == MANIFEST, "independently pinned partition manifest")
    manifest = json.loads(manifest_raw)
    need(manifest["runtime"]["sha256"] == SOURCE and manifest["name"] == "rankn-f32-division1531-v1",
         "manifest binds this complete independent profile")
    image = read(binary)
    need(sha(image) == IMAGE and len(image) == report["native_bytes"] == 6275072,
         "exact image supplied for native execution")
    need(report["native_basename"] == "heptatorch" and read(root / "heptatorch") == image,
         "retained linker stdout is the same complete image")
    for role, (name, digest) in TOOLS.items():
        need(report[role + "_sha256"] == sha(read(root / "toolchain" / name)) == digest,
             (role, "exact executed native toolchain bytes"))
    processes = {process["name"]: process for process in report["processes"]}
    manifest_units = {unit["name"]: unit for unit in manifest["units"]}
    unit_names = [unit["name"] for unit in report["units"]]
    need(len(processes) == len(report["processes"]) == UNITS + 1
         and len(unit_names) == len(set(unit_names)) == len(manifest_units) == UNITS,
         "one unique real process for each object and the linker")
    need(unit_names == [unit["name"] for unit in manifest["units"]]
         and set(processes) == set(unit_names) | {"link"}, "complete manifest order and process names")
    for process in processes.values():
        need(process["started"] is True and process["exit_code"] == 0
             and process["stdout_EOF"] is True and process["stderr_EOF"] is True,
             (process["name"], "real process completed with both EOFs"))
        stderr = read(root / (process["name"] + ".stderr"))
        need(stderr == b"" and process["stderr_bytes"] == len(stderr)
             and process["stderr_sha256"] == sha(stderr),
             (process["name"], "complete original empty stderr stream"))
    objects = []
    for unit in report["units"]:
        name = unit["name"]
        source = read(root / (name + ".hepta"))
        obj = read(root / (name + ".o"))
        process = processes[name]
        need(unit["compiler_exit"] == unit["compiler_stderr_bytes"] == 0,
             (name, "successful actual compiler process"))
        need(sha(source) == unit["source_sha256"] == manifest_units[name]["sha256"]
             == process["input_sha256"] and len(source) == process["input_bytes"],
             (name, "entire compiler stdin equals the pinned source partition"))
        need(sha(obj) == unit["object_sha256"] == process["stdout_sha256"]
             and len(obj) == unit["object_bytes"] == process["stdout_bytes"],
             (name, "entire compiler stdout equals its retained native object"))
        objects.append(obj)
    exact_link_request = b"HIACGS01" + struct.pack("<3Q", UNITS, 4, 0) + b"step"
    exact_link_request += b"".join(struct.pack("<Q", len(obj)) + obj for obj in objects)
    link_request = read(root / "link.request.bin")
    link = processes["link"]
    need(link_request == exact_link_request, "literal linker request includes all 29 actual objects in manifest order")
    need(sha(link_request) == link["input_sha256"] and len(link_request) == link["input_bytes"]
         and link["stdout_sha256"] == IMAGE and link["stdout_bytes"] == len(image),
         "entire linker stdin/stdout bound to the exact native image")
    need(read(report_path) == raw_report, "build receipt stable throughout full binding")
    return dict(report_path=str(report_path), report_sha256=sha(raw_report),
                source_sha256=SOURCE, manifest_sha256=MANIFEST, functions=FUNCTIONS,
                objects=UNITS, compiler_sha256=report["compiler_sha256"],
                linker_sha256=report["linker_sha256"], native_sha256=IMAGE, cold_build=True)
