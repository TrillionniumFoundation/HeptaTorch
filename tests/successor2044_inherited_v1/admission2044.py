"""Admit the observed Bool2044 cold build for separate inherited regressions.

Original baseline files and default application are not replaced. Each case
must actually execute on this exact source and image after full admission.
"""
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import types
import sys

ROOT = Path(__file__).resolve().parents[2]
SOURCE = "7658d895045f6e1ea2b57c6814a1defffacb865be81cb7f939bc58c187ee069a"
SOURCE_BYTES = 6413558
IMAGE = "061d6502c891b1baf1e0fb7bbdf71d5bec4b58daf3d2d3bad1db3fc5dc8c9a14"
IMAGE_BYTES = 7864320
FUNCTIONS, UNITS = 2044, 37
COMPILER = "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"
LINKER = "8f3da261f5ef3924460897031a23ed1eb4d69cac9537e8da87a6cea738cf4417"

def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)



FROZEN = {
  "helper": {
    "path": "tools/ci/transpose_bool2044_cold_discovery_v1/build.py",
    "bytes": 37505,
    "sha256": "f2141b59e2d56e9fa91fb01b2fe83a0cd4b44ab42632bf9fa3cb8c9bb4ebc484",
    "git_blob_sha1": "79e939078d3f52f65a05ed34ad4150324fdb8616"
  },
  "lineage": {
    "path": "tests/successor2044_inherited_v1/lineage.py",
    "bytes": 6199,
    "sha256": "302f857d5b1fadc17ed6d7632f4469ead4ebecef27ec37e42f715f734d549632",
    "git_blob_sha1": "778a9c28ad9fb626d9c569b8fbd3f38f6e357ee1"
  },
  "artifacts": {
    "path": "tests/successor2044_inherited_v1/actual-cold117.json",
    "bytes": 17735,
    "sha256": "e08bd3dfb3b85719c584b6d95c75c32e5adb3db332fb59151b58536d7909c6a9",
    "git_blob_sha1": "dedf3b282008a12ebd3c8850b50128ae0d67afce"
  },
  "builder": {
    "path": "tools/current_runtime/linker_input32_v1/portable.py",
    "bytes": 18771,
    "sha256": "ce3a497d236630c1d819158bba6bf8831afe14c84460ae5b31382018cbc0d21a",
    "git_blob_sha1": "8c11537ed7997530e15f955215b0c0eb1ea2922f"
  }
}
ADMISSION_DETAILS = {}


def frozen(path, expected, bind):
    raw = bind(Path(path), expected["sha256"])
    value = dict(bytes=len(raw), sha256=sha(raw),
                 git_blob_sha1=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest())
    require(all(value[key] == expected[key] for key in value), "whole frozen admission input: " + str(path))
    return raw


def module(path, expected, bind, name):
    raw = frozen(path, expected, bind)
    result = types.ModuleType(name)
    result.__file__ = str(path)
    sys.modules[name] = result
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), result.__dict__)
    return result


def current_context(directory, bind):
    """Read this candidate's real37 cold receipts; never project them into old800."""
    cold_root = directory.parent
    require(directory.name == "native" and directory.resolve(strict=True) == directory
            and cold_root.resolve(strict=True) == cold_root, "canonical original own-cold directory")
    helper_path = ROOT / FROZEN["helper"]["path"]
    helper = module(helper_path, FROZEN["helper"], bind, "successor2044_original_cold_reader")
    builder_path = ROOT / FROZEN["builder"]["path"]
    builder = module(builder_path, FROZEN["builder"], bind, "successor2044_original_portable_builder")
    for relative, expected_pin in helper.FIXED.items():
        frozen(ROOT / relative, expected_pin, bind)
    artifacts = module(ROOT / helper.ARTIFACT_READER, helper.FIXED[helper.ARTIFACT_READER],
                       bind, "successor2044_original117_reader")
    lineage = module(ROOT / FROZEN["lineage"]["path"], FROZEN["lineage"],
                     bind, "successor2044_exact800_source_relation")
    frozen_artifacts = json.loads(frozen(ROOT / FROZEN["artifacts"]["path"], FROZEN["artifacts"], bind))
    source = bind(directory / "runtime.hepta", SOURCE)
    source_relation, _ = lineage.verify(source, bind)
    parent = frozen(ROOT / helper.PARENT, helper.PARENT_PIN, bind)
    parser_path = ROOT / helper.FIXED_BASE / "build_portable.py"
    parser = module(parser_path, helper.FIXED[helper.FIXED_BASE + "/build_portable.py"],
                    bind, "successor2044_frozen_source_parser")
    parsed, source_policy = helper.verify_source(parser, parent, source)
    support = parser.parse_source(bind(ROOT / helper.FIXED_BASE / "rng03.hepta"), unit=True)
    require(sorted(support["exports"]) == helper.EXTERNALS, "all nine unchanged external definitions")
    source_policy["external_definition_pins"] = {
        name: helper.pin(support["definitions"][name]) for name in helper.EXTERNALS}
    require(json.loads(bind(cold_root / "source-policy.json")) == source_policy,
            "complete own-cold only-dense source policy and parent inverse")
    original = json.loads(bind(cold_root / "report.json"))
    require(original["schema"] == "heptatorch.caller2044.pinned-toolchain-cold-discovery.v1"
            and original["status"] == "PASS_PINNED_TOOLCHAIN_COLD_DISCOVERY_ONLY"
            and original["phase"] == "complete" and original["repository"] == str(ROOT)
            and original["output"] == str(cold_root) and original["functions"] == FUNCTIONS
            and original["units"] == UNITS and original["compile_link_processes"] == UNITS + 1
            and original["source_sha256"] == SOURCE and original["source_bytes"] == SOURCE_BYTES
            and original["all_complete_inputs_rechecked"] is True
            and original["all_original117_artifacts_bound"] is True
            and original["future_native_gates_require_new_exact_ELF_binding"] is True,
            "the complete original fresh37 cold discovery receipt")
    require(original["limits"] == helper.PROCESS_LIMITS
            and original["initial_available_bytes"] >= helper.PROCESS_LIMITS["minimum_available_bytes"]
            and all(original[name] is False for name in
                ("toolchain_bootstrapped", "historical_runtime_executed", "result_executable_executed",
                 "Tensor_executed", "Torch_executed", "runtime_qualified",
                 "historical_numeric_qualification_transferred", "automatic_retry")),
            "original resource limits, actual capacity gate, and no borrowed runtime credit")
    request = original["argv"]
    require(len(request) == 11 and request[0] == str(helper_path)
            and len(set(request[1::2])) == 5
            and dict(zip(request[1::2], request[2::2])) == {
                "--source": original["requested_source"], "--source-sha256": SOURCE,
                "--source-bytes": str(SOURCE_BYTES), "--output": str(cold_root),
                "--repository": str(ROOT)}, "actual complete own-cold CLI")
    orig_argv = original["orig_argv"]
    require(len(orig_argv) == 15 and isinstance(orig_argv[0], str) and bool(orig_argv[0])
            and orig_argv[1:4] == ["-I", "-S", "-B"] and orig_argv[4:] == request
            and Path(original["interpreter"]).is_absolute()
            and str(Path(original["interpreter"]).resolve(strict=True)) == original["interpreter"],
            "real file argv and recorded interpreter; no synthetic invocation metadata")
    require(bind(Path(original["requested_source"]), SOURCE) == source,
            "the complete source actually supplied to this cold build")
    unit_names = ["rng03", *(helper.PROFILE + "_" + format(i, "02d") for i in range(35)), "owners"]
    expected_inputs = {
        *(str(ROOT / relative) for relative in helper.FIXED),
        str(helper_path), str(ROOT / helper.PARENT), original["requested_source"],
        str(ROOT / helper.ARCHIVE), str(cold_root / "partition/partition.json"),
        str(cold_root / "partition/manifest.json"), str(cold_root / "partition/runtime.hepta"),
        *(str(cold_root / "partition/units" / (name + ".hepta")) for name in unit_names),
    }
    require(len(expected_inputs) == 53 and set(original["bound_input_inventory"]) == expected_inputs,
            "independently specified complete53 source/cold input population")
    expected_generated = {
        str(cold_root / name) for name in
        ("source-policy.json", "source.hepta", "tools/stack-module-compiler",
         "tools/generator-session-linker32", "embedded-archive-member-manifest.json",
         "archive-census.json", "toolchain-discovery.json")}
    require(set(original["generated_input_inventory"]) == expected_generated,
            "exact seven generated source/tool/evidence entities")
    for inventory in (original["bound_input_inventory"], original["generated_input_inventory"]):
        for path, expected_record in inventory.items():
            raw, actual_record = helper.read(Path(path))
            require(actual_record == expected_record and bind(Path(path), actual_record["sha256"]) == raw,
                    "whole original content, mode, inode and version unchanged: " + path)
    tools = original["tool_copies"]
    require(set(tools) == set(helper.TOOL_PINS), "exact two actual tool copies")
    complete = helper.validate_new_build(ROOT, cold_root, source, parsed, tools, artifacts)
    require(complete == original["full_native_binding"]
            and complete["native"] == original["actual_native"]
            and complete["all117_artifacts"]["artifacts"] == frozen_artifacts["artifacts"]
            and frozen_artifacts["artifact_count"] == 117
            and dict(bytes=complete["native"]["bytes"], sha256=complete["native"]["sha256"])
                == dict(bytes=IMAGE_BYTES, sha256=IMAGE),
            "complete fresh own-cold readback equals original receipt and observed061d artifacts")
    for name, expected_pin in frozen_artifacts["artifacts"].items():
        raw = bind(directory / name, expected_pin["sha256"])
        require(len(raw) == expected_pin["bytes"], "every full actual artifact length: " + name)
    expected_stages = [
        ("partition", 60, ROOT / helper.FIXED_BASE / "partition_portable.py", [
            "--runtime", cold_root / "source.hepta", "--rng", ROOT / helper.FIXED_BASE / "rng03.hepta",
            "--owners", ROOT / helper.FIXED_BASE / "owners.hepta", "--name", helper.PROFILE,
            "--prefix", helper.PROFILE, "--output", cold_root / "partition"]),
        ("cold", 1800, builder_path, [
            "--manifest", cold_root / "partition/manifest.json", "--source-root", cold_root / "partition",
            "--compiler", cold_root / "tools/stack-module-compiler",
            "--linker", cold_root / "tools/generator-session-linker32", "--output", directory]),
    ]
    require(len(original["stages"]) == 2 and original["supervised_python_stages"] == 2,
            "both complete original partition and cold supervisor stages")
    python = original["stages"][0]["command"][0]
    require(isinstance(python, str) and Path(python).is_absolute()
            and str(Path(python).resolve(strict=True)) == original["interpreter"],
            "both actual supervised stages use the recorded cold interpreter")
    bind(Path(python).resolve(strict=True))
    for stage, (label, timeout, script, arguments) in zip(original["stages"], expected_stages):
        command = [python, "-I", "-S", "-B", str(script), *map(str, arguments)]
        require(stage["label"] == label and stage["timeout_seconds"] == timeout
                and stage["command"] == command
                and stage["original_receipt_path"] == str(cold_root / "processes" / label / "runner.json"),
                "exact original stage invocation")
        result = json.loads(bind(cold_root / "processes" / label / "runner.json"))
        actual = helper.bind_process(cold_root / "processes" / label, result, command, timeout)
        require(actual == stage["actual"], "complete actual runner receipt and stream identities")
        for stream in ("stdout", "stderr"):
            bind(cold_root / "processes" / label / ("runner." + stream),
                 result[stream + "_sha256"])
    manifest_path = cold_root / "partition/manifest.json"
    manifest_raw = bind(manifest_path)
    ADMISSION_DETAILS[str(directory)] = dict(
        schema="heptatorch.successor2044.complete-cold-admission.v1",
        status="PASS_BUILD_AND_SOURCE_ONLY", source_relation=source_relation,
        source_sha256=SOURCE, native_sha256=IMAGE, functions=FUNCTIONS, units=UNITS,
        build_report_sha256=sha(bind(directory / "build.json")),
        cold_report_sha256=sha(bind(cold_root / "report.json")),
        cold_artifact_count=117, original_input_count=53,
        native_executed=False, numeric_qualification_transferred=False,
        default_runtime_changed=False)
    return manifest_path, manifest_raw, json.loads(manifest_raw)


def admit_build(directory, bind, expected=None):
    """Validate the actual successor and retain every inherited native admission predicate."""
    directory = Path(directory).resolve(strict=True)
    bind(Path(__file__).resolve())
    PROFILE_PATH, PROFILE_BYTES, PROFILE = current_context(directory, bind)
    require(bind(PROFILE_PATH) == PROFILE_BYTES, "current source manifest changed")
    builder_path = ROOT / "tools/current_runtime/linker_input32_v1/portable.py"
    builder_raw = bind(builder_path)
    spec = importlib.util.spec_from_file_location("current_runtime_source_checks", builder_path)
    builder = importlib.util.module_from_spec(spec)
    exec(compile(builder_raw, str(builder_path), 'exec', dont_inherit=True, optimize=0), builder.__dict__)
    source, source_units, summary = builder.check_sources(PROFILE, PROFILE_PATH.parent, bind)
    raw = bind(directory / "build.json", expected)
    built = json.loads(raw)
    require(built["schema"] == "heptatorch.complete-runtime-build.v1"
            and built["status"] == "PASS_NATIVE_BUILD_ONLY", "a successful cold build is required")
    require(built["manifest_sha256"] == sha(PROFILE_BYTES), "build used another source manifest")
    require(all(built[key] == value for key, value in summary.items()), "complete source partition changed")
    require(built["source_sha256"] == SOURCE and built["native_sha256"] == IMAGE
            and built["compiler_sha256"] == COMPILER and built["linker_sha256"] == LINKER,
            "source, image or native tool identity changed")
    require(built["objects_reused"] is False and built["all_inputs_unchanged"] is True
            and built["runtime_qualified"] is False and built["full_pytorch_rewrite_complete"] is False
            and built["historical_runtime_executed"] is False
            and built["result_executable_executed"] is False and built["torch_executed"] is False
            and built["link_exit"] == 0, "cold-build provenance or scope changed")
    require(built["limits"] == builder.LIMITS and built["stack_inspector_sha256"] == builder.INSPECTOR,
            "native capacity or stack inspector changed")
    inspector_path = ROOT / "tools/stack_budget/inspect_stack.py"
    inspector_raw = bind(inspector_path, builder.INSPECTOR)
    inspector = types.ModuleType("current_runtime_fixed_stack_inspector")
    exec(compile(inspector_raw, "<fixed-stack-inspector>", "exec"), inspector.__dict__)
    require(any(Path(path) == builder_path and row["sha256"] == sha(builder_raw)
                for path, row in built["inputs"].items()), "build did not use the current builder")
    require(any(Path(path).name == "inspect_stack.py" and row["sha256"] == builder.INSPECTOR
                and row["bytes"] == len(inspector_raw)
                for path, row in built["inputs"].items()),
            "build did not bind the fixed stack inspector as an input")
    require(bind(directory / "runtime.hepta", SOURCE) == source, "built source differs from current source")
    require(bind(directory / "manifest.json") == PROFILE_BYTES, "built manifest differs from current source")
    for name, pin in (("stack-module-compiler", COMPILER), ("stack-linker-session", LINKER)):
        bind(directory / "toolchain" / name, pin)
    require(len(built["units"]) == UNITS and len(built["processes"]) == UNITS + 1,
            "incomplete compiler/linker process set")
    require([row["name"] for row in built["processes"]] ==
            [row["name"] for row in PROFILE["units"]] + ["link"], "unexpected compilation order")
    objects, views = [], []
    for (entry, unit_source, parsed), unit, process in zip(source_units, built["units"], built["processes"]):
        name = entry["name"]
        require(unit["name"] == name and unit["source_sha256"] == entry["sha256"]
                and unit["compiler_exit"] == 0 and unit["compiler_stderr_bytes"] == 0,
                "unit source or compiler result changed: " + name)
        require(bind(directory / (name + ".hepta"), entry["sha256"]) == unit_source,
                "compiled source differs from current unit: " + name)
        obj = bind(directory / (name + ".o"), unit["object_sha256"])
        require(len(obj) == unit["object_bytes"] and obj[:6] == b"\x7fELF\x02\x01"
                and struct.unpack_from("<2H", obj, 16) == (1, 62), "invalid native object: " + name)
        require(len(obj) <= builder.LIMITS["object_bytes"]
                and unit["object_sha256"] == json.loads(frozen(ROOT / FROZEN["artifacts"]["path"], FROZEN["artifacts"], bind))["artifacts"][name + ".o"]["sha256"]
                and all(unit[key] == parsed[key] for key in ("functions", "blocks", "instructions")),
                "object identity, limits or source counts changed: " + name)
        require(process["input_sha256"] == entry["sha256"] and process["input_bytes"] == len(unit_source)
                and process["stdout_sha256"] == sha(obj) and process["stdout_bytes"] == len(obj),
                "compiler input/output mismatch: " + name)
        require(bind(directory / (name + ".stderr")) == b"", "compiler stderr is not empty: " + name)
        objects.append(obj)
        views.append(inspector.inspect(unit_source, obj))
    budget = inspector.longest(views)
    require(budget["maximum_path_bytes"] <= builder.LIMITS["stack_path_bytes"]
            and built["stack"] == {k: v for k, v in budget.items() if k != "per_function_path_bytes"},
            "actual source/object native stack demand differs from build receipt")
    for process in built["processes"]:
        require(process["started"] is True and process["exit_code"] == 0
                and process["stdout_EOF"] is True and process["stderr_EOF"] is True
                and process["stderr_bytes"] == 0 and process["stderr_sha256"] == sha(b"")
                and not process.get("timed_out") and not process.get("forced_cleanup")
                and not process.get("execution_error") and not process.get("error")
                and not process.get("cleanup_errors") and not process.get("running_descendants_after_cleanup"),
                "incomplete native tool execution: " + process["name"])
    request = b"HIACGS01" + struct.pack("<3Q", UNITS, 4, 0) + b"step"
    request += b"".join(struct.pack("<Q", len(obj)) + obj for obj in objects)
    require(bind(directory / "link.request.bin") == request, "link input differs from newly compiled objects")
    image = bind(directory / "heptatorch", IMAGE)
    require(built["native_basename"] == "heptatorch" and len(image) == built["native_bytes"]
            and image[:6] == b"\x7fELF\x02\x01" and struct.unpack_from("<2H", image, 16) == (2, 62),
            "invalid current executable")
    link = built["processes"][-1]
    require(link["input_sha256"] == sha(request) and link["input_bytes"] == len(request)
            and link["stdout_sha256"] == IMAGE and link["stdout_bytes"] == len(image)
            and bind(directory / "link.stderr") == b"", "native linker input/output mismatch")
    return built
