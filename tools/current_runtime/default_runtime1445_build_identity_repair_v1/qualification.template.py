"""Bind runtime tests to the one published source and its actual cold build.

Runtime tests keep their independent expected values. This module only checks
source partitions, native tool identities, objects, link input and process EOFs.
"""

import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import types


ROOT = Path(__file__).resolve().parents[2]
PROFILE_PATH = Path('/home/qq/heptatorch-work/20261210-96be4b2d/rankn152-singleton-copy1445-draft-v1/source-v1/partition/manifest.json')
PROFILE_BYTES = PROFILE_PATH.read_bytes()
PROFILE = json.loads(PROFILE_BYTES)
SOURCE = PROFILE["runtime"]["sha256"]
IMAGE = 'd346f0159c5be0b326bbc4a8ef9143f21caf40df87a2e2a22adc022f6271a78c'
FUNCTIONS = PROFILE["runtime"]["functions"]
UNITS = len(PROFILE["units"])
COMPILER = "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"
LINKER = "761a941fd7a2d53eb9b45869fcfc20e970640e9dd11d60f7c61a89812b61d74e"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def admit_build(directory, bind, expected=None):
    """Validate a complete build against the current checked-in manifest."""
    directory = Path(directory).resolve()
    bind(Path(__file__).resolve())
    require(bind(PROFILE_PATH) == PROFILE_BYTES, "current source manifest changed")
    builder_path = Path("/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_rankn_unified1396_v2/build_portable.py")
    builder_raw = bind(builder_path, "6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead")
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
                and row["bytes"] == len(builder_raw)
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
                and unit["object_sha256"] == {'owners': '958a245f6336a43e30bf3eb98e42a8e59c529c113c15aad4377fb0606a0c16a8', 'rankn152_singleton1445_00': '2c2aa66b424f7dba14f0b14477c1f06c02e0a3c3304a7f343faa08dcd9cfbd5b', 'rankn152_singleton1445_01': 'dfcf109346be8077470f8c6f96e00561ff051bf17dd5ce8d128fcbec540ce072', 'rankn152_singleton1445_02': 'd3e56a81ef831003e7218633238398fe46be0777c7b5f4335f0a9f7107b79bc6', 'rankn152_singleton1445_03': 'f276637f2042bfe74f34bdfb17b982be68d7ce8c9d8938369051843c618b26c6', 'rankn152_singleton1445_04': '92b89f1517d256e93587ab92b45e2411e1547f2f7634f7d13d798b7176ff68ca', 'rankn152_singleton1445_05': '9efcc88bd545c22e414465117e0a83fc7e9b642b5ac10923fb4435c5753c3d01', 'rankn152_singleton1445_06': '37319f08ef06c666862b96c03ea7b0f05230610b738b5f505a32d99459c99bd7', 'rankn152_singleton1445_07': 'a7e4ae36fc033ab981676c7a2cf5dac315a0927801e1600597739fa2376a89aa', 'rankn152_singleton1445_08': 'ab5b6ef674f87218e10c341b575d443c6043bef61525dc7a98d90264811326bf', 'rankn152_singleton1445_09': '905c67cd30f21510928dc540ccd8d36ef14e36e065153214997d31915c94b289', 'rankn152_singleton1445_10': '25cbe26ddc28ac0aabc0362fcebb6300662617fa561bb32c987f3fe2d4575c39', 'rankn152_singleton1445_11': '1b359019cbab81631f94b984efa0ec6f1714785021eeb3cf4017b9be02deb4a1', 'rankn152_singleton1445_12': '7f160f236d17e512269079920fa5f971b0f0d83735a0c9eaa87d49e0463b45f2', 'rankn152_singleton1445_13': 'feb946533b2d6c958843816c44784b14779283acf583499d8d12704675086bc2', 'rankn152_singleton1445_14': 'dfaeb2568a3713bb1cc0d5fb62bdc8bab4d0c702993f97aa126b0f742f8ce4f2', 'rankn152_singleton1445_15': 'ecf884471ded490e8af7398118d2ebe4a38077588f88a1fd2dd1b5ce033ce84c', 'rankn152_singleton1445_16': '1eb86a41815ad820308925c060bf41d275ba548f3ce55a09a16ab3166e3fd2d8', 'rankn152_singleton1445_17': '445d311264728dd3c0efda2d35c774b9d59a33ef2703c19cdaee27e4babf5443', 'rankn152_singleton1445_18': 'cf7b94167f4360a948e5cea06bd4f54b1a5a5460885c0312ec90bae75274dc1e', 'rankn152_singleton1445_19': '91d1392b880899b7c81a1c287a3f3c4812de95c24d84c7f9b866618b3c4add24', 'rankn152_singleton1445_20': '408c8b5c3549224e323462c095697e4b740a7beb1295dfe26f48c0ec1cc0285b', 'rankn152_singleton1445_21': 'eca88c8d8ec6a3e690c8ab55390f70075d73e470169eab0e32e6f9b1387cdfa1', 'rankn152_singleton1445_22': '7706e0e260c1656306d1203b28ac102d12441bc540a330e337200ee93f38f982', 'rankn152_singleton1445_23': '92ab76c5cb60fbdb32ad9c4621ec43629d42477ce033e551140411723a3bd609', 'rankn152_singleton1445_24': '5abcbf6fe15b7d54936502d7925dd727ac2fa5a18e18c4c7de4eca2a7fda38b6', 'rankn152_singleton1445_25': 'f287c076607db4a754d12515159f5492ae88e8229158458fed67e8aed7aaf883', 'rng03': 'd462d241e7c3082167b61ccb7b4e6a60eeb94c242dbb69e242fd57b822b9f2a1'}[name]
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
