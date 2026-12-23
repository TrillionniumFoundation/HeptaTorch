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
PROFILE_PATH = Path('/home/qq/HeptaTorch-work/r40-original35-joint-admission-resume3-v1/f64-root64-native-fix-resume4-v1/frozen-v6/candidate/tools/current_runtime/source/manifest.json')
PROFILE_BYTES = PROFILE_PATH.read_bytes()
PROFILE = json.loads(PROFILE_BYTES)
SOURCE = PROFILE["runtime"]["sha256"]
IMAGE = 'f84698a4747b14eaf27291c12f3149c23e3e27489748063d542fc14ab6236d31'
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
                and unit["object_sha256"] == {'rng03': 'd462d241e7c3082167b61ccb7b4e6a60eeb94c242dbb69e242fd57b822b9f2a1', 'scan3920v1_00': '93b093b17d0fe59d183a2e78e14fbb00aa5666326f24515eaf9b0ec709494a79', 'scan3920v1_01': '62d9a60906b7140303326185a659a01aa6e73b345f1ce191d9a48157b1d5ebfd', 'scan3920v1_02': 'dacf633557f850564fd6ba8e9a9a4a99ce34b3146b0316a7a797a648d79c3878', 'scan3920v1_03': '21d71d0a139d4446592763fb7ed7b6159da832626a8dea75bdfee254f96a1e16', 'scan3920v1_04': '50f4a63167ddb3c1df8b19b98343c66e8c504036a13cf4e78332ec8c0797a99f', 'scan3920v1_05': 'c0623a91a2e31819d987d54e62c6594d3fdf246fe2aa1346f3ae1d2e98de32f7', 'scan3920v1_06': 'aabc5d1975a7dd567aa044a121c310c3b0bee6c6e1d2b7fcfa914680c370d0f7', 'scan3920v1_07': 'fd138e6ec39cc6c04d312df37dbdb1edd77a4afe9dc5c426f9879c7db202fac4', 'scan3920v1_08': 'fbe14ca863a3d83bc92ade5788726e07dcaee3c0f2f7756a38884d752d2e4de7', 'scan3920v1_09': '38a9be5ce2df37d8a119906e1778bf3b8747024e726094708405c7ae4e05d9eb', 'scan3920v1_10': '820441bb9619d47ee8e48410f656f54db721f359896542c5a7c1f7be79d06c9f', 'scan3920v1_11': 'a815c394879212794305e61c2f24f2ef2ed23bee40ed8e949d142ea44c586157', 'scan3920v1_12': 'b241ea0954cacf284d3af29c429d98795dcdfa771ae60244497ea47edb28f9ba', 'scan3920v1_13': '30962f775ed1a965c3c276139c3ffecb0fe8842281d933b1a71c198b0751a853', 'scan3920v1_14': '84d4834d0fb77a4a4a28a5fb7e2b82f49abf5a96edb39ec7896aa0da5327f54e', 'scan3920v1_15': '6b13fb6cece2d3649e77ca4ce2cdffe76c96a726a2403f7ff095edfcf3788004', 'scan3920v1_16': '632dab26aaf27075d723c531fff2e2631a8bb2265a484245a8da4ce57c054c70', 'scan3920v1_17': 'd098baaede5dfc4d2eeea34a48c85ea29b88f9a95466c0ff4ecbeb125d4f4b9b', 'scan3920v1_18': 'dfad5e2c5ac6a317e29caee9dc94a518f9466e091481df64972c57def1fc1a2a', 'scan3920v1_19': '272bb4756cb96e9d1f619f3c8e0c2073d4264030386c49962262451a8ae09184', 'scan3920v1_20': '2c3f4165fee28b6ea5e7ee49f10463c5577bcb49b4381e2a32ac4fbb30329818', 'scan3920v1_21': 'c03f1c640608f669802e11649349ad10cd6c796df2c5d4d2ce4d329a7a0a6145', 'scan3920v1_22': '44e2f3aebfa654308b39218ceac8d7a15161e8cdb801e03fd87941dd2747d5a5', 'scan3920v1_23': '7dc77ac22476b425f74cb992ae9729789e7fb2a02e884838fafe4793950cfcc6', 'scan3920v1_24': '82e4c3543e9193aea8b626d60c83b3499c6dbc56c758a40e0ba6cc4814eaf1a6', 'scan3920v1_25': 'a24f90bfe45ae4f55d651ad74c0c6638c1ab100c376cb6ded0e67210a1afd515', 'scan3920v1_26': 'd5b0e5457467e9b58cf9986908429d61b98958a7719c8465d8d408412b007454', 'scan3920v1_27': '49053835ac66e58743d05d27e634d2e08ec1c59fd4675f323e3509f5433b87f2', 'scan3920v1_28': '69c0ffbf3f6a15b9b3139d75de1679deccf588743786ef39a71dca1842373294', 'silu_inplace_f32_forward_v1': 'bc98d16f1ea43ded8d571756d2b29e10a4789292e3a625144588d1dd43a9e187', 'resize_inplace_storage_v1': '9f1751bf863b632159fe7f8f230d12d70572d6670b7c859d139e65c4233edd2b', 'f64_bcast_union_r38_v1': '5fc6b022855372edc8ac1b2a535b7c5f611042924970ecfdd09d32d3b72ee9da', 'f64_view_dag_low_v1': '8b4c23f1423d3a53bd92114f933a661d7aaf31530684b3853c3dbd3fffb4f688', 'alpha_f64_partition_r39_v1': 'c507c1932cd92e89fea366c859fc288ddf1f13b30bbcea7baa500a41d5c63901', 'alpha_view_partition_r40_v1': '70297a33445d8c0e572ce7fd75afdc198f7145ef7873354a4eb642ff9d70fb48', 'alpha_view_partition_r40_v1_extra_1': '8adaff950ad01fa84d6154e0e80c09f047273d3a5991f6840f2e858fd55b8bd4', 'f32_f64_fill_joint_partition_r40_v1': '9ca9a32eb347a1d50a363f904ce2ef5c45600a2730134de201cfc35f5badc160', 'f32_f64_fill_joint_partition_r40_v1_extra_1': '813a07726d57c24c92efe258c9d649c0a6bd0743d86e6f9338a0d478c2412079', 'integration3941_partition_r40_v1': '12cd079d8c6f45a7edeb6eb1baaadd0ce08ff72045d66cdda7f036f9bd0800be', 'numeric_capacity_partition_r40_v1': 'd02d77e6032785add32a22f20e2b378f006c356dc2016ed5276c45ee55b5227a', 'owners': 'f3a5a9704f2cb50f95a9c1abf174dfe34b6954bf63de96a53fc330d7bf2c4727'}[name]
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
