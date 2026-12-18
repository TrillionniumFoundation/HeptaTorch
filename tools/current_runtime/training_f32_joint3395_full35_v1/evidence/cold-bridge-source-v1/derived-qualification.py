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
PROFILE_PATH = Path('/tmp/HeptaTorch-training-f32-joint3395-paired-H-v1/build/partition/manifest.json')
PROFILE_BYTES = PROFILE_PATH.read_bytes()
PROFILE = json.loads(PROFILE_BYTES)
SOURCE = PROFILE["runtime"]["sha256"]
IMAGE = '7addbce8a9aab618099a6296349b13db87f8b352fec634f57cddbac648b90d52'
FUNCTIONS = PROFILE["runtime"]["functions"]
UNITS = len(PROFILE["units"])
COMPILER = "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"
LINKER = "63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68"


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
    builder_path = ROOT / "tools/current_runtime/build.py"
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
    bridge_path = ROOT / "tools/current_runtime/training_f32_joint3395_full35_v1/builder_bridge.py"
    bridge_raw = bind(bridge_path, '1aa9cc76ccc476b327ad7f24c1d9ea5a30e83253d1af1c0b653a088842dab678')
    bridge = types.ModuleType("original35_actual3395_full_builder_bridge")
    bridge.__file__ = str(bridge_path)
    exec(compile(bridge_raw, str(bridge_path), "exec", dont_inherit=True, optimize=0), bridge.__dict__)
    bridge.admit_builder(built, builder_raw, bind)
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
                and unit["object_sha256"] == {'joint3395_00': '351141ce128ac04244533e0c8570b12d12752fa8dc9e5abf1be9791c9c4f641b', 'joint3395_01': '20f3b536cd6e314d02a072952f815b8ac2b5a882781a7de3375f819f3ffb2bde', 'joint3395_02': 'ec54a2d499405d1cbb59675e7b3af28a151d8d2711dd24adb6f0763e9e4dc4c1', 'joint3395_03': '00388c143afeb66d30edbb9ddf3ebd605a5da70413165c647eddde56ad79ad54', 'joint3395_04': '249c406d2975d5a31232faed0d3e579c52a22844d485f4491eda30e993994af4', 'joint3395_05': '1dcdf01f6c1560db171697b3e21e189cfe4bc5543130d7e77934bd37a19d4f68', 'joint3395_06': 'b2b84eb764a54300345a9ef16500aa289f3c5d7c4fbab1ca2e6aefcfd6ba3484', 'joint3395_07': '49ce240cf791e3a07f75b70cfea187d5f91e6e0a1189c4280a1af4332461c0df', 'joint3395_08': 'c747baffa910f40212879994cfb6aa5a74904642616e24e78e60877fbd063ac1', 'joint3395_09': '3b03f1051dd44097cc5a70ad18c01ba0dcb0b79b119c8b33952d86da97d026df', 'joint3395_10': 'a8fc87e2ac9f15ceb6462b7ce7c850c3fb93b17dc80d7b08bbaac3914af65838', 'joint3395_11': '044d7208d08778d9e8b8d74cbff0de3f74e6699880b2f7b209257fc52e9a27ca', 'joint3395_12': '4542d827dbc4a54f42054a4515b2a3f7b4f7e8ace3d3b28daf538673a2c532fb', 'joint3395_13': 'ef7095212f95372a34f656e1bfd92fd362181d00d52ab75a5599c71c3849308f', 'joint3395_14': '63650efd83cb13d029de54fa3b87d526ee92be16ff005546ec6f43fe46e99355', 'joint3395_15': '9ce0ac3c2d9843a523f84e4ed0f1f2ae11734d6633b7bc6767ab3096bc91a8f0', 'joint3395_16': 'b9c0f7df7da400eebccd92c1b0ba519b74b366ad38660fd68a7ff5350c115f8e', 'joint3395_17': 'b626d93ce911ef3466f3c97fa518df20fb3972bae7b69bff82656e98af180012', 'joint3395_18': '9d89e3ba96f8037e575204a0770cdc49b58fcd182289b01b4c33fe00316dde85', 'joint3395_19': '7508ffb7b7608aaf5d92e5d24443fd9ec10dde4c0bc2b139d117702c05dda6ca', 'joint3395_20': '4817cbfd8531766c99f79bf67c452e3cf155c70ecac3310749dce13959c955b0', 'joint3395_21': '75e290c6b2458f15ebc6dc5899bd6b4ac750094ce77efe9bbfe70a1ff8b31a96', 'joint3395_22': '262566a387e32628341ea27f6eaffa686eba6b293241dc7cd605f47b1f4bf4ce', 'joint3395_23': '41efbaf32f6261c38f182d8e557d8d5905020526be2d91349280cba5f1ef0d9f', 'joint3395_24': '8d139f8c9dcf2d983e40595a61d52edf24b8316f2baeb513ef6b03208602bd5d', 'joint3395_25': '49d2e48498bf291881eac9d1140d8b1947185e55d025b9eefbffa676391cc025', 'joint3395_26': 'b8cbd5db25155102f08ac6c16f7ab212a34c74e72f60aa5225c2d5166f72acf1', 'owners': 'f3a5a9704f2cb50f95a9c1abf174dfe34b6954bf63de96a53fc330d7bf2c4727', 'rng03': 'd462d241e7c3082167b61ccb7b4e6a60eeb94c242dbb69e242fd57b822b9f2a1'}[name]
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
