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
PROFILE_PATH = Path('/tmp/HeptaTorch-combined-core3700-native-H-v1/native-sampled-v1/build/partition/manifest.json')
PROFILE_BYTES = PROFILE_PATH.read_bytes()
PROFILE = json.loads(PROFILE_BYTES)
SOURCE = PROFILE["runtime"]["sha256"]
IMAGE = '020fe49aa06cf8374357cb3d828c7577bcdafe72866171805f3ac4c45a857ba6'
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
    bridge_path = ROOT / "tools/current_runtime/original35_common3700_profile_v1/builder_bridge.py"
    bridge_raw = bind(bridge_path, '8e3fbdd09e7452ae04cd462f0c0d27badba9cb4d6fe93f000956db0606aedca9')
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
                and unit["object_sha256"] == {'combinedcore3700rank_00': '5901e0c1d36b131a17fda10b0ffd774012a64e1a1a115e147cb2bc8abe330555', 'combinedcore3700rank_01': 'f2eff4562a9f50aa1d8af53843022ac4faebf4824d6bb84efe856ca12505e864', 'combinedcore3700rank_02': '026a6e86ba410a78ab63d9e9ffda8e2c1b065b0d872075c83acebe5efe604a86', 'combinedcore3700rank_03': '1bb50e2d31e6f5647afc6bd033010b493716b6162d72140d92d9eafb7c47885e', 'combinedcore3700rank_04': 'b1272003fab80cb2e7d6b688a3efa7b3d1b1fbce67886336fb3d05536e826e6a', 'combinedcore3700rank_05': '81cdf29d852049deb70aadac9e9e206b824cd9e8f76bed458865ae4b6b7632c7', 'combinedcore3700rank_06': '3bcfe622dacd33575bd2427315a1eca0751a934bcc59276f45af613d1156b811', 'combinedcore3700rank_07': 'b9009e65c39b307f57582e3112919a9c341026eeb1bb6815e838e1ae3b1c5574', 'combinedcore3700rank_08': 'bb4bfeebd6f5e0e47aa9c7416a61de1c2ff4cf9e7da64d960010726818e98129', 'combinedcore3700rank_09': 'de4dac6daca528e70789135c6d6f38190a8b1f55b3cdb904556f15ecb34bdc87', 'combinedcore3700rank_10': 'a8f73990581765d6ca889df9fc49e6a6f3cab9d5958732ff0ab41731c680ed34', 'combinedcore3700rank_11': 'd125787e372f71c4ab501cddc2c858b37e83609d75ae9638e20dfc181125a256', 'combinedcore3700rank_12': 'd60f84ee2e134f43b6b6b51547947ee59a8a758fb2eea788ae08c649079a229c', 'combinedcore3700rank_13': '2c71e4c7ef47a63f1943a7b2e1aae0003bf2d94341c967c7c2748af4701f11ae', 'combinedcore3700rank_14': 'dbf2398ff6e29d6aea857e6f8f42e081f6aeefd0d61df1f184dedd387b9d5a1c', 'combinedcore3700rank_15': '96865d0ac595fd3c9f3e0e418dbe4596737c30c03f311d3d60299bf54df8236c', 'combinedcore3700rank_16': 'ac93203fad28ef371a50177c5ebfd72791299f04b8770c99208fd489e324ecc9', 'combinedcore3700rank_17': 'c3348d985a9c3f37021e40e650ad8b4de24692c4facff71b46730525dfcbdeca', 'combinedcore3700rank_18': '7d0bcbca81fc605c244e40dac52bd9b002892f2b58e5630636505ded195ff28c', 'combinedcore3700rank_19': 'a47e7c100ef350294349a15c3dc079e08b864f29ee281849ae9dbfe66f3fa855', 'combinedcore3700rank_20': '489f6e464147881ec12ef43f27948d5f44346232f521d22bb8a550a897def35c', 'combinedcore3700rank_21': 'b34231dfd46d56472691042f16bbcf3626fcb1d26718657466f7682266016444', 'combinedcore3700rank_22': '8eecc7df40b8f12d6779b405a6b10a49bf5bfd139c19540c1199a6fa15d38fd6', 'combinedcore3700rank_23': '96b7eeed0e34411eb62a017db1731d04f68ab5aff3ee28cd795a4924dad483f5', 'combinedcore3700rank_24': '2f343a42ec3b5284567f2be18572cb4bd1a4725b2b9efcedb4fdc46fd1f9daa3', 'combinedcore3700rank_25': '7be603b7ca0fe600ef83cab0bbc6557fcdfddacf027e797491144b5f54efb437', 'combinedcore3700rank_26': '784f90a9f4d1c3370c0b0d3407418d8f34276d0bab226a0ef86bbf11b03396fd', 'combinedcore3700rank_27': 'c4fd3132524fa493374614ea796e228ab3b506c95ba069e53e629d676aedf59c', 'combinedcore3700rank_28': '88f60857d4f247debb6d13ce7b1997639f3db3454f9b9b015e4071e2d4b21e23', 'combinedcore3700rank_29': 'c8f6ca331c7888dd56b9dc274a4697c054a2e53ea8dccc9491220cd8e6d66e42', 'owners': 'f3a5a9704f2cb50f95a9c1abf174dfe34b6954bf63de96a53fc330d7bf2c4727', 'rng03': 'd462d241e7c3082167b61ccb7b4e6a60eeb94c242dbb69e242fd57b822b9f2a1'}[name]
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
