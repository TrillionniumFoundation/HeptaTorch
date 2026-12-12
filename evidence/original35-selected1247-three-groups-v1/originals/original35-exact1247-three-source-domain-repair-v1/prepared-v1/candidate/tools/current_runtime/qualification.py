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
PROFILE_PATH = Path('/home/qq/heptatorch-work/20261210-96be4b2d/softmax-exact1247-recovery-unique-cold-v2/two-cold/candidate/source/manifest.json')
PROFILE_BYTES = PROFILE_PATH.read_bytes()
PROFILE = json.loads(PROFILE_BYTES)
SOURCE = PROFILE["runtime"]["sha256"]
IMAGE = 'f5a14acf6c0176af2a61c0bfa818e9d9664994180095facf8edb85c77eb8714b'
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
    require(any(Path(path).name == "build.py" and row["sha256"] == sha(builder_raw)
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
                and unit["object_sha256"] == {'owners': 'ea4ed2dd9fc82a9a7a8c058e7d75501c1f53d2de770c98ea962fdb95943d68d6', 'rng03': 'd462d241e7c3082167b61ccb7b4e6a60eeb94c242dbb69e242fd57b822b9f2a1', 'softmaxexact1247_00': 'af9d1ca0489ba3848b18ea9cca7aac976ceadb129b40d46fe25608b3799a79c1', 'softmaxexact1247_01': 'b146de68b865033c938d70e913eac7441c4504dd9b28df62d6c41dd26ee0bffa', 'softmaxexact1247_02': 'facb742b2c74ebc026296a9841eedfa30ebf7e95a920e9ac6fde4b9d9d4ba144', 'softmaxexact1247_03': '987c7b1a2627bab3ff6c67bea8ef24c9788412193167b1884eec792583c8d1ca', 'softmaxexact1247_04': 'c50b366044434fbed5ae653b834ca767958d1add395cb2e5ab5b64d9c618edfa', 'softmaxexact1247_05': '443ccaa2d531769326163f8943a55db9fd09be0823791b4ab794e665ca07cb86', 'softmaxexact1247_06': '8267502b31cc041e210d4aba3fbe479d842b4bc1b51ae42a1d23d00101858639', 'softmaxexact1247_07': 'a03359f7880583723768dadd6992960f10838c953bd847c3267860c8aad186cc', 'softmaxexact1247_08': 'fe4cea9644ee631241a999b622223c51962e1c76de3052e537ca4918c387d066', 'softmaxexact1247_09': '260aba9101ebbce9131e002a078f33405a2c150f203057a3a2b2bab86fb4304b', 'softmaxexact1247_10': '1cadade52832c695c4ddd87d7ebc1214d900fb8e430d4d7dd00ffd8f343dc932', 'softmaxexact1247_11': 'f6f491920230bc1bbf7087827b580b6009db1507ef50c7e6be3ea3acf4abec52', 'softmaxexact1247_12': 'e1aa4c2b9be47b9f5af1771a13149ad557750bb9affb91d5fab63e4ead2db7e4', 'softmaxexact1247_13': '5e3d22ca8c5d405b91e0c56a610636f65969cbf758cf130602a23a8dad3efe5a', 'softmaxexact1247_14': '190b9e99eeb109fbd2f33739a6e742867188a3e24dc56f2dfa5bbea2dc573b65', 'softmaxexact1247_15': '1e64580d0c062d55e65c78199bafcf8480d025616a75604cdf0f5d08f08fff4e', 'softmaxexact1247_16': 'e5c46b2189c85063fe721116017e43f5d154f565b8c3982ebbd45348f56e0c1d', 'softmaxexact1247_17': '0fb3300f54250e28358ef66c4c45043262c89c582fd4c7a2851c2fe7db863c11', 'softmaxexact1247_18': '6a8c0d9d7e4e52a35f1addb13d2e2b0a8e90bf2de4223c488ae3261a0d8e3fa6', 'softmaxexact1247_19': 'e86d635f475a636baa2860b7b06a07f1aee692208922d0cdf0063d0130724731', 'softmaxexact1247_20': '250c7d8dd401857b001d923fbb134546ae3e0de1070667aed7cc75261b9ba22e', 'softmaxexact1247_21': '6790dd468a573a4fb893d30a81de02ccbb10f9e43a829a3076045d03d00ac6e0', 'softmaxexact1247_22': 'af524c09e7a4aa062fb9cfc9f0e9e947c00bfc76c6830e17c122524359ec076c'}[name]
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
