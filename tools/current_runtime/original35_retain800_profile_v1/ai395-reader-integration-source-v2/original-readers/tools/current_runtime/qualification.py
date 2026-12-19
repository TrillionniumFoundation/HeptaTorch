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
PROFILE_PATH = Path('/tmp/HeptaTorch-original35-retain800-ai395-fresh-pair-v1/actual-v1/native/build/partition/manifest.json')
PROFILE_BYTES = PROFILE_PATH.read_bytes()
PROFILE = json.loads(PROFILE_BYTES)
SOURCE = PROFILE["runtime"]["sha256"]
IMAGE = 'b689e489a4c3aae20161effccabfa24cea4a04051c8ef4806aba22d37489b057'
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
    bridge_path = ROOT / "tools/current_runtime/original35_retain800_profile_v1/builder_bridge.py"
    bridge_raw = bind(bridge_path, 'a68d336920ca1bae6e2caa06f9c170f48638f45fab1d42fe2f3f0c4582c8a133')
    bridge = types.ModuleType("original35_actual3395fma_full_builder_bridge")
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
                and unit["object_sha256"] == {'owners': 'f3a5a9704f2cb50f95a9c1abf174dfe34b6954bf63de96a53fc330d7bf2c4727', 'retain800v1_00': 'a3ef3ec8169702ae6ecd94a417eb607b1a4b3c556a37eca791dbecbdf3ccae17', 'retain800v1_01': '0346dc22743b03d5efaa937065338104d9efdeb59f5f02b5d51966a72ee48397', 'retain800v1_02': '2018d16aac02642533ce6fa2ebd4ec927b6da1eeb35d8e72bcba109f1b0210c4', 'retain800v1_03': '310b3c169db55c009917b87982624927bd74b0ddca63b1bb1ebd91c9d4ce1990', 'retain800v1_04': '5f49d2c9031d11fd8983f69ce7f688b016583c5ab5427406cbf2c48bcc942177', 'retain800v1_05': '80f1debb35bdf5638b66cd90e639e201ccdebc884941d28eb3c52f7db145a961', 'retain800v1_06': '81cdf29d852049deb70aadac9e9e206b824cd9e8f76bed458865ae4b6b7632c7', 'retain800v1_07': '3bcfe622dacd33575bd2427315a1eca0751a934bcc59276f45af613d1156b811', 'retain800v1_08': 'b9009e65c39b307f57582e3112919a9c341026eeb1bb6815e838e1ae3b1c5574', 'retain800v1_09': 'bb4bfeebd6f5e0e47aa9c7416a61de1c2ff4cf9e7da64d960010726818e98129', 'retain800v1_10': 'de4dac6daca528e70789135c6d6f38190a8b1f55b3cdb904556f15ecb34bdc87', 'retain800v1_11': 'a8f73990581765d6ca889df9fc49e6a6f3cab9d5958732ff0ab41731c680ed34', 'retain800v1_12': '1122063ee44c42324633b6fa9d475d4477f68fc4004426e9437b6aed50446397', 'retain800v1_13': '6af366adbe2073035df7ef597a7bc5658a1123fb36d25aaa71da69aaf170d100', 'retain800v1_14': '03f60bfb8c0c91cb6be716e38b58e14d8aae9ed4a7756419aad81624abdb2959', 'retain800v1_15': '926addca9acbf2a34906acd1370e4dc4e831f69adcd5d8c22458acb1c10e48f5', 'retain800v1_16': '31bad15d96e071b3bc31d03c1dd8cb62a78c11ea4213b8c3e3418af16993420f', 'retain800v1_17': 'fb72f4458349cf251ae346baaeea81d988c0998e677d935427c8c1f562456f57', 'retain800v1_18': '67b865f1664bd9c6a5c434c428e31d35a9bca8c475d09229af136c5f3bba6eea', 'retain800v1_19': '6b26f4bc07ad82776328ac7902f52c655ef93c3ec6a84e551a1276963c577cce', 'retain800v1_20': 'fbd1696c71c45b591a56de95b2941cf201939d904b1c51b9e4012efb51155d98', 'retain800v1_21': 'fc616db9fe4a0ca1f65cc4cc55d88f71bad1d7044089202487d23a25ef0c694d', 'retain800v1_22': '55e210fea56cbfb65e2dc25be35c7a426ba5b48437363827e600acb33f09801a', 'retain800v1_23': '5ecf929613ccebf275a387e114a49b17cc42e51ac88c2ae17552beb9590af3cd', 'retain800v1_24': '84a9b4bf9f2530c3dd0d936efe413195013c900fa2962e83426f5b62a9be63b7', 'retain800v1_25': '0c0e5aeda8cc0e860e28c6342875329c33c38561d60bffd98e6cdda6454c61a0', 'retain800v1_26': 'f7f0e63c2e16f22010df912d0d505685e42550c36e32a7e72d045bbada8a187e', 'retain800v1_27': '21306abebb8850e65995bfbf51a9ac2f34cbcae362f1c13f504baa740f4c030d', 'retain800v1_28': '25fb55d8f8fa50c810582b31c000d1d234bbbdcfb026b79d3adf01dda29acc17', 'rng03': 'd462d241e7c3082167b61ccb7b4e6a60eeb94c242dbb69e242fd57b822b9f2a1'}[name]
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
