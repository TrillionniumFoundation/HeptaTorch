"""Read the frozen arithmetic1551 cold-build bytes without executing HIA.

``bind_build`` can read a retained copy: it binds every compiler/linker stream
to the production profile, but does not claim that copying creates a new build.
``check_cold_pair`` additionally requires the original, distinct producer input
trees and independent output files and process records. The recorded process
timings are execution evidence, not cryptographic process attestation.
"""
import hashlib
import json
import math
from pathlib import Path
import re
import stat
import struct


ROOT = Path(__file__).resolve().parents[2]
PRODUCTION = Path(__file__).resolve().parent
ACTIVE_NATIVE = None
PROFILE_SHA256 = None  # Bound in activate() from the separately frozen whole contract.
BUILDER = "tools/current_runtime/linker_input32_v1/portable.py"
BUILDER_SHA256 = "ce3a497d236630c1d819158bba6bf8831afe14c84460ae5b31382018cbc0d21a"
INSPECTOR = "tools/stack_budget/inspect_stack.py"
INSPECTOR_SHA256 = "71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92"
TOOLS = {
    "compiler": ("stack-module-compiler", "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"),
    "linker": ("stack-linker-session", "63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68"),
}
SUPPORT = {
    "rng03": "7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865",
    "owners": "eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e",
}
LIMITS = {"source_bytes": 1048576, "object_bytes": 1048576,
          "functions": 256, "blocks": 2560, "blocks_per_function": 256,
          "instructions": 8192, "parameters": 16, "results": 3,
          "objects": 64, "link_bytes": 33554432, "image_bytes": 16777216, "stack_path_bytes": 8384512,
          "stack_bytes": 8388608, "stack_reserve_bytes": 4096}
FUNCTION = re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]* entry\([^\n]*\)\n[\s\S]*?^end\n", re.M)


def need(condition, message):
    if not condition:
        raise AssertionError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def unique(items):
    result = {}
    for key, value in items:
        need(key not in result, "duplicate JSON member: " + key)
        result[key] = value
    return result


def document(raw):
    def nonfinite(value):
        raise AssertionError("nonfinite JSON value: " + value)
    return json.loads(raw, object_pairs_hook=unique, parse_constant=nonfinite)


def identity(info):
    return (info.st_dev, info.st_ino, info.st_mode, info.st_size,
            info.st_mtime_ns, info.st_ctime_ns)


def read(path):
    path = Path(path).absolute()
    before = path.lstat()
    need(path.resolve(strict=True) == path and stat.S_ISREG(before.st_mode),
         "ordinary canonical retained file: " + str(path))
    with path.open("rb") as handle:
        raw = handle.read()
    need(identity(before) == identity(path.lstat()) and len(raw) == before.st_size,
         "stable entire byte stream: " + str(path))
    return raw


class Inputs:
    def __init__(self):
        self.records = {}

    def bind(self, path, expected=None):
        path = Path(path).absolute()
        raw = read(path)
        digest = sha(raw)
        need(expected is None or digest == expected, "complete expected bytes: " + str(path))
        row = (digest, len(raw), identity(path.lstat()))
        need(self.records.setdefault(path, row) == row, "input changed after binding: " + str(path))
        return raw

    def recheck(self):
        for path, (digest, _, _) in list(self.records.items()):
            self.bind(path, digest)


def activate(repository, expected_native, expected_profile_sha256):
    global ROOT, ACTIVE_NATIVE, PROFILE_SHA256
    need(set(expected_native) == {"bytes", "sha256"} and type(expected_native["bytes"]) is int
         and 0 < expected_native["bytes"] <= LIMITS["image_bytes"]
         and re.fullmatch(r"[0-9a-f]{64}", expected_native["sha256"]) is not None,
         "explicit actual own-cold ELF identity; no inherited image pin")
    need(re.fullmatch(r"[0-9a-f]{64}", expected_profile_sha256) is not None, "explicit frozen whole profile pin")
    ROOT = Path(repository).resolve(strict=True)
    ACTIVE_NATIVE = dict(expected_native)
    PROFILE_SHA256 = expected_profile_sha256


def profile(inputs):
    need(ACTIVE_NATIVE is not None and PROFILE_SHA256 is not None, "activate exact own-cold binding first")
    value = document(inputs.bind(PRODUCTION / "profile.json", PROFILE_SHA256))
    need(value["schema"] == "heptatorch.diagonal-backward60005.successor2379.profile.v2"
         and value["functions"] == 2379 and value["units"] == 43
         and value["source_sha256"] == "1200a71398286aad743ab10b0c73f5d845669a1ccb7f92c9c317c5d06ac3d62f"
         and value["source_bytes"] == 7403374
         and value["manifest_sha256"] == "1208cb4fde69bfe00d2f42866c602a670618abaf408240fb3d5957e719a9f5d9"
         and value["complete_parent_inverse"] is True and value["native"] is None
         and value["runtime_qualified"] is False,
         "complete source-owned profile with no prefilled native qualification")
    for relative, fact in value["package"].items():
        raw = inputs.bind(PRODUCTION / relative, fact["sha256"])
        need(len(raw) == fact["bytes"], "whole source profile extent")
    for relative, fact in value["repository"].items():
        raw = inputs.bind(ROOT / relative, fact["sha256"])
        need(len(raw) == fact["bytes"], "whole original helper extent")
    value = dict(value, native_sha256=ACTIVE_NATIVE["sha256"], native_bytes=ACTIVE_NATIVE["bytes"])
    return value

def functions(raw):
    matches = list(FUNCTION.finditer(raw))
    result = {match[1].decode("ascii"): match[0] for match in matches}
    expected = len(re.findall(rb"^fn [^\n]* entry\(", raw, re.M))
    need(len(matches) == len(result) == expected, "complete unique HIA function bodies")
    return result


def clean_process(process):
    name = process["name"]
    need(process["started"] is True and type(process["exit_code"]) is int
         and process["exit_code"] == 0
         and process["stdout_EOF"] is True and process["stderr_EOF"] is True,
         name + ": actual process success and both complete EOFs")
    need(not any(process.get(key) for key in (
        "timed_out", "forced_cleanup", "cleanup_errors", "execution_error",
        "running_descendants_after_cleanup")), name + ": no failed or partial process")
    elapsed = process["elapsed_seconds"]
    need(type(elapsed) in (int, float) and math.isfinite(elapsed) and elapsed > 0,
         name + ": finite positive observed execution duration")


def _bind_build(report_path, binary):
    report_path, binary = Path(report_path).absolute(), Path(binary).absolute()
    inputs = Inputs()
    fixed = profile(inputs)
    raw_report = inputs.bind(report_path)
    report = document(raw_report)
    root = report_path.parent
    need(report_path.name == "build.json", "original complete build receipt name")
    need(report["schema"] == "heptatorch.complete-runtime-build.v1"
         and report["status"] == "PASS_NATIVE_BUILD_ONLY"
         and report["profile"] == fixed["name"], "complete fixed native build receipt")
    for field in ("source_sha256", "native_sha256", "manifest_sha256", "functions", "native_bytes"):
        need(report[field] == fixed[field], "fixed production identity: " + field)
    need(report["all_inputs_unchanged"] is True and report["objects_reused"] is False
         and type(report["link_exit"]) is int and report["link_exit"] == 0,
         "cold compilation with stable inputs and no reused objects")
    need(all(report[key] is False for key in (
        "historical_runtime_executed", "result_executable_executed", "torch_executed",
        "runtime_qualified", "full_pytorch_rewrite_complete")), "build-only scope remains explicit")
    need(report["limits"] == LIMITS and report["stack_inspector_sha256"] == INSPECTOR_SHA256,
         "original compiler, linker and stack budgets")
    derivation = report["linker_image16_derivation"]
    need(derivation["complete_original_source_inverse"] is True
         and derivation["selected_linker_sha256"] == TOOLS["linker"][1]
         and derivation["selected_image_bytes"] == LIMITS["image_bytes"]
         and derivation["unchanged_input_bytes"] == LIMITS["link_bytes"]
         and derivation["unchanged_stack_bytes"] == LIMITS["stack_bytes"], "original image16 complete derivation")
    stack = report["stack"]
    need(type(stack["maximum_path_bytes"]) is int and 0 < stack["maximum_path_bytes"] <= LIMITS["stack_path_bytes"]
         and stack["reserved_helper_and_startup_bytes"] == LIMITS["stack_reserve_bytes"]
         and stack["required_stack_bytes"] == stack["maximum_path_bytes"] + LIMITS["stack_reserve_bytes"],
         "original complete stack-path budget and reserve")
    need(report["complete_core_bodies_matched"] == fixed["functions"]
         and report["units_planned"] == len(report["units"]) == fixed["units"],
         "complete function and object population")
    runtime = inputs.bind(root / "runtime.hepta", fixed["source_sha256"])
    need(len(runtime) == fixed["source_bytes"], "complete actual HIA byte extent")
    core = functions(runtime)
    need(len(core) == fixed["functions"] and len(core) == len(re.findall(rb"^fn ", runtime, re.M)),
         "all unique complete actual core functions")
    manifest = document(inputs.bind(root / "manifest.json", fixed["manifest_sha256"]))
    need(manifest["schema"] == "heptatorch.complete-runtime-source.v1"
         and manifest["name"] == fixed["name"] and manifest["runtime"]["path"] == "runtime.hepta"
         and manifest["runtime"]["sha256"] == fixed["source_sha256"], "fixed complete source manifest")
    counts = dict(functions=len(core), blocks=len(re.findall(rb"^block ", runtime, re.M)),
                  instructions=runtime.count(b" = "))
    need(all(manifest["runtime"][key] == report[key] == value for key, value in counts.items()),
         "actual aggregate function, block and instruction counts")
    image = inputs.bind(binary, fixed["native_sha256"])
    need(len(image) == fixed["native_bytes"] and report["native_basename"] == "heptatorch"
         and inputs.bind(root / "heptatorch", fixed["native_sha256"]) == image,
         "supplied executable equals the complete original linker stdout")
    need(image[:6] == b"\x7fELF\x02\x01" and struct.unpack_from("<H", image, 16)[0] == 2
         and struct.unpack_from("<H", image, 18)[0] == 62, "actual x86-64 executable")
    for role, (name, digest) in TOOLS.items():
        need(report[role + "_sha256"] == digest, "fixed tool identity: " + role)
        inputs.bind(root / "toolchain" / name, digest)
    process_rows = report["processes"]
    processes = {row["name"]: row for row in process_rows}
    entries = {row["name"]: row for row in manifest["units"]}
    names = [row["name"] for row in report["units"]]
    need(len(process_rows) == len(processes) == fixed["units"] + 1
         and len(names) == len(set(names)) == len(entries) == len(manifest["units"]) == fixed["units"],
         "one unique process per object and linker, no duplicate units")
    need(names == [row["name"] for row in manifest["units"]]
         and [row["name"] for row in process_rows] == names + ["link"]
         and names[0] == "rng03" and names[-1] == "owners", "complete original compile/link order")
    for row in process_rows:
        clean_process(row)
        stderr = inputs.bind(root / (row["name"] + ".stderr"))
        need(stderr == b"" and row["stderr_bytes"] == 0 and row["stderr_sha256"] == sha(stderr),
             row["name"] + ": complete original stderr")
    objects, covered = [], set()
    for unit in report["units"]:
        name = unit["name"]
        need(re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", name) is not None
             and entries[name]["path"] == "units/" + name + ".hepta", "ordinary exact unit path")
        source = inputs.bind(root / (name + ".hepta"), entries[name]["sha256"])
        obj = inputs.bind(root / (name + ".o"), unit["object_sha256"])
        process = processes[name]
        need(unit["compiler_exit"] == unit["compiler_stderr_bytes"] == 0
             and sha(source) == unit["source_sha256"] == process["input_sha256"]
             and len(source) == process["input_bytes"], name + ": entire original compiler stdin")
        need(sha(obj) == process["stdout_sha256"]
             and len(obj) == unit["object_bytes"] == process["stdout_bytes"],
             name + ": entire original compiler stdout")
        need(64 <= len(obj) <= LIMITS["object_bytes"] and obj[:6] == b"\x7fELF\x02\x01"
             and struct.unpack_from("<H", obj, 16)[0] == 1
             and struct.unpack_from("<H", obj, 18)[0] == 62, name + ": complete relocatable x86-64 object")
        bodies = functions(source)
        need(unit["functions"] == len(bodies)
             and unit["blocks"] == len(re.findall(rb"^block ", source, re.M))
             and unit["instructions"] == source.count(b" = "), name + ": actual source counts")
        if name in SUPPORT:
            need(sha(source) == SUPPORT[name], "fixed complete support source: " + name)
        else:
            need(not covered.intersection(bodies) and all(core.get(key) == body for key, body in bodies.items()),
                 name + ": entire core bodies match aggregate exactly once")
            covered.update(bodies)
        objects.append(obj)
    need(covered == set(core), "every actual core function belongs to one compiled unit")
    request = b"HIACGS01" + struct.pack("<3Q", fixed["units"], 4, 0) + b"step"
    request += b"".join(struct.pack("<Q", len(obj)) + obj for obj in objects)
    retained_request = inputs.bind(root / "link.request.bin")
    need(retained_request == request and len(request) <= LIMITS["link_bytes"],
         "literal linker stdin contains every actual object in the original order")
    link = processes["link"]
    need(link["input_sha256"] == sha(request) and link["input_bytes"] == len(request)
         and link["stdout_sha256"] == fixed["native_sha256"]
         and link["stdout_bytes"] == len(image), "complete original linker stdin/stdout")
    inputs.recheck()
    result = dict(report_path=str(report_path), report_sha256=sha(raw_report),
                  profile_sha256=PROFILE_SHA256, composer_sha256=fixed["composer_sha256"],
                  source_sha256=fixed["source_sha256"], manifest_sha256=fixed["manifest_sha256"],
                  native_sha256=fixed["native_sha256"], functions=fixed["functions"],
                  objects=fixed["units"], compiler_sha256=report["compiler_sha256"],
                  linker_sha256=report["linker_sha256"], cold_build=True,
                  source_bound_build_bytes_verified=True, runtime_qualified=False,
                  new_compilation_performed_by_reader=False)
    return result, report, fixed, inputs


def bind_build(report_path, binary):
    """Bind a complete retained build; a copy is not another compilation."""
    return _bind_build(report_path, binary)[0]


def _original_inputs(root, report, fixed, inputs):
    source = root.parent / "partition"
    need(root.name == "native" and source.resolve(strict=True) == source,
         "original standalone native/source build layout required for a cold pair")
    manifest = document(inputs.bind(source / "manifest.json", fixed["manifest_sha256"]))
    expected = {source / "manifest.json": fixed["manifest_sha256"],
                source / "runtime.hepta": fixed["source_sha256"]}
    expected.update({source / row["path"]: row["sha256"] for row in manifest["units"]})
    recorded = report["inputs"]
    need(len(recorded) == fixed["units"] + 8 and set(map(str, expected)) <= set(recorded),
         "original producer manifest/runtime/partition paths, not a restored receipt")
    for path, digest in expected.items():
        need(recorded[str(path)]["sha256"] == digest, "producer input matches source profile")
    remaining = [path for path in recorded if Path(path) not in expected]
    required_other = {BUILDER_SHA256, INSPECTOR_SHA256, *(row[1] for row in TOOLS.values()),
                      "2e7ab60d526a2f201af23ab7f7ea1486c2f971b23cb75f7aeb2692219988171d", "90d5519167fe7b80102fd1cb36024d53a926f415b8b0154754f0a9014d98ec38"}
    need(len(remaining) == 6 and {recorded[path]["sha256"] for path in remaining} == required_other,
         "complete original builder, image16 wrapper/lock, inspector and two native tool inputs")
    for spelling, row in recorded.items():
        path = Path(spelling)
        need(path.is_absolute(), "original absolute producer input")
        raw = inputs.bind(path, row["sha256"])
        need(len(raw) == row["bytes"], "all complete original producer inputs remain present")
    return source


def check_cold_pair(first, second):
    """Admit two independent original build directories, never archive copies.

    These legacy inner receipts have no PID or nonce. Distinct producer paths,
    owned physical outputs and separate per-process observations are required;
    this reader does not turn those observations into process attestation.
    """
    roots = [Path(path).absolute() for path in (first, second)]
    roots = [path.parent if path.name == "build.json" else path for path in roots]
    need(roots[0] != roots[1] and not roots[0].is_relative_to(roots[1])
         and not roots[1].is_relative_to(roots[0]), "two disjoint original cold build directories")
    for root in roots:
        need(root.is_dir() and root.resolve(strict=True) == root,
             "canonical original cold build directory, not a symlink alias")
    bound = [_bind_build(root / "build.json", root / "heptatorch") for root in roots]
    sources = [_original_inputs(root, row[1], row[2], row[3]) for root, row in zip(roots, bound)]
    need(sources[0] != sources[1] and sources[0].stat().st_ino != sources[1].stat().st_ino,
         "two distinct actual compiler source trees")
    left, right = bound[0][1], bound[1][1]
    need(left["units"] == right["units"] and left["stack"] == right["stack"],
         "all complete object/source populations and actual stack result reproduce")
    need(bound[0][0]["report_sha256"] != bound[1][0]["report_sha256"]
         and all(a != b for a, b in zip(left["processes"], right["processes"], strict=True)),
         "separate original observations for every compiler and linker execution")
    names = [row["name"] for row in left["units"]]
    equal_files = ["runtime.hepta", "manifest.json", "heptatorch", "link.request.bin", "link.stderr"]
    equal_files += [name + suffix for name in names for suffix in (".hepta", ".o", ".stderr")]
    equal_files += ["toolchain/" + value[0] for value in TOOLS.values()]
    physical = set()
    for relative in equal_files + ["build.json"]:
        pair = []
        for root, row in zip(roots, bound):
            path = root / relative
            info = path.lstat()
            key = (info.st_dev, info.st_ino)
            need(stat.S_ISREG(info.st_mode) and info.st_nlink == 1 and key not in physical,
                 "independent uniquely owned cold output: " + str(path))
            physical.add(key)
            pair.append(row[3].bind(path))
        if relative != "build.json":
            need(pair[0] == pair[1], "complete cold output bytes reproduce: " + relative)
    for row in bound:
        row[3].recheck()
    return dict(status="PASS_TWO_ORIGINAL_COLD_BUILDS", builds=[row[0] for row in bound],
                functions=bound[0][2]["functions"], objects=bound[0][2]["units"],
                byte_identical_files=len(equal_files), separate_process_records=len(left["processes"]),
                original_source_directories=list(map(str, sources)), objects_reused=False,
                copied_or_restored_receipts_accepted_as_second_build=False,
                execution_evidence="original producer inputs, independent outputs and separate process observations",
                cryptographic_process_attestation=False, runtime_qualified=False,
                full_pytorch_rewrite_complete=False)
