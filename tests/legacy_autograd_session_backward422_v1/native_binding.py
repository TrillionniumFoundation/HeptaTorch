#!/usr/bin/env python3
"""Admit the complete original canonical cold pair and both newly repaired legacy-session cold builds."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import stat
import struct
import sys
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PROFILE = "legacy-autograd-session2487-v1"
PREFIX = "hialegacysession"
FUNCTIONS = 2487
CURRENT = dict(bytes=7743169, sha256="2bd388dfd441f404dcd34a5dee007242d2fb6b3c1f6417032a39d6c407b35552")
ORIGINAL_CANONICAL = dict(bytes=7734059, sha256="43783e6332706cbf05d57f882d552b915d7a479070c93e752041e019709b7284")
ORIGINAL_NATIVE = dict(bytes=9396224, sha256="acd5a359169744d85c2456abcf98860aca0c9edf2d7c3073089ce345b85243dd")
CANONICAL_BINDING = "tests/canonical_leaf2483_binary_v1/binding.py"
ORIGINAL2483 = dict(bytes=7733851, sha256="d745b998427b33386b01593388d62e1063370975f150283bf915ff4e4cc85cb0")
PARENT2469 = dict(bytes=7642280, sha256="c05114cd1435e82c330ec6dd4e074aa40c3953c8fd82096cedbda2133f4db817")
DONOR2454 = dict(bytes=7659142, sha256="34f2f0db30150564b197f834841b85e131e6f729de03b1103ba9dd7fc0362314")
COMMON2440 = dict(bytes=7567571, sha256="c335cab06305999c256f3dc69bb75bcdb61d8e4cceaf84765aa754a4e7f7fc9e")
COMPILER = "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"
LINKER = "63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68"
UNION = "tools/current_runtime/nested_options_f32_modes_union_v1/compose.py"
CANONICAL = "tools/current_runtime/legacy_autograd_session_v1/compose.py"
BUILDER = "tools/current_runtime/legacy_autograd_session_v1/build.py"
PARENT_BINDING = "tests/dual_roll_actual_v1/binding.py"
ANCESTRY_PATHS = {
    "parent": "reports/nested_options_f32_modes_union_v1/original2469.hepta",
    "donor": "reports/f32_factory_mode_transport_v1/complete-candidate2454.hepta",
    "common": "reports/f32_factory_explicit_modes_v1/original2440.hepta",
    "rng": "tools/current_runtime/integrated_is_set_to1317_v1/rng03.hepta",
    "owners": "tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta",
}
PINS = {
    "tools/current_runtime/nested_options_f32_modes_union_v1/compose.py": {
        "bytes": 28603,
        "sha256": "fd7ae30ebbca60db8641cb3ed57e8da02fecc741425b5995b048fcac083af532"
    },
    "tools/current_runtime/nested_options_f32_modes_union_v1/source-edits.json": {
        "bytes": 24466,
        "sha256": "cb4c2d274596d12443c59ec3c8e478ea99d16790a4bf3047347ba5b89bb3b877"
    },
    "tools/current_runtime/public_leaf_canonical_handle_v1/source-edits.json": {
        "bytes": 28465,
        "sha256": "428851e9c096d15551438f1003a7fb83f5d92b7f77d7cf9dd5d30fcefa62452c"
    },
    "tools/current_runtime/public_leaf_canonical_handle_v1/leaf_enable.hepta": {
        "bytes": 1590,
        "sha256": "d276b12b6394866333f1031572d235fadabfab341c527f916f9623e09fe7f4cb"
    },
    "tools/current_runtime/integrated_is_set_to1317_v1/partition_portable.py": {
        "bytes": 6372,
        "sha256": "ecade981c0a02e9f4588a8491e84da01d9b8a2a674372b53a9b64461caea52de"
    },
    "tools/current_runtime/linker_image16_v1/portable.py": {
        "bytes": 3844,
        "sha256": "2e7ab60d526a2f201af23ab7f7ea1486c2f971b23cb75f7aeb2692219988171d"
    },
    "tools/stack_budget/inspect_stack.py": {
        "bytes": 4962,
        "sha256": "71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92"
    },
    "tests/dual_roll_actual_v1/binding.py": {
        "bytes": 13277,
        "sha256": "df107664a388096523992c9bdc0c9a784f412c7780e3b3addf604d0a9fe8054c"
    },
    "tests/native_extensions_v3/cold_pair.py": {
        "bytes": 9857,
        "sha256": "4c61a53e3a53efc3733301f20a7d5a6cdbbfb10eb53d7c62c9e3e21f2d737b58"
    },
    "tools/current_runtime/public_leaf_canonical_handle_v1/compose.py": {
        "bytes": 10773,
        "sha256": "cb35defe0d2926719255deb0699402a3430ca64e59219c03e0358da5cf600f95"
    },
    "tools/current_runtime/public_leaf_canonical_handle_v1/build.py": {
        "bytes": 18237,
        "sha256": "0802d0b58b2e85844a570bd727c8cb3900f32bc4e58c203f1994be5cc9ed154a"
    },
    "tools/current_runtime/nested_options_int32_public_ad_direct_ieee_compare_bitwise_v1/compose.py": {
        "bytes": 36602,
        "sha256": "cff0b44b4a5ba6d98720d3be24bb6257403e7b3c6910e7621f413d9285ee1ac9"
    },
    "tools/current_runtime/f32_factory_explicit_modes_v1/compose.py": {
        "bytes": 32042,
        "sha256": "2b37939c63b875b545bdd1a918b0b25a74bc64b995164bce4fe69ce9806aa4a5"
    },
    "tools/current_runtime/f32_factory_mode_transport_v1/compose.py": {
        "bytes": 22752,
        "sha256": "0cd5d3f52382c696ab56ea0a332c44d9398a16f52e611fe4c2f76ac61aee24a8"
    },
    "tools/current_runtime/f32_factory_mode_transport_v1/source-edits.json": {
        "bytes": 272172,
        "sha256": "99e3822bcde7052e97b91311a7c7068e2b7f36959835b7cc345e65e41a71a168"
    },
    "reports/f32_factory_mode_transport_v1/complete-candidate2454.hepta": {
        "bytes": 7659142,
        "sha256": "34f2f0db30150564b197f834841b85e131e6f729de03b1103ba9dd7fc0362314"
    },
    "reports/f32_factory_explicit_modes_v1/original2440.hepta": {
        "bytes": 7567571,
        "sha256": "c335cab06305999c256f3dc69bb75bcdb61d8e4cceaf84765aa754a4e7f7fc9e"
    },
    "tools/current_runtime/typed_triangle60011_direct_layout_v1/patch.py": {
        "bytes": 38249,
        "sha256": "0176571bd3d81c2fc9ac74348387e849b2a343994356c9dc663112637c385853"
    },
    "tools/current_runtime/typed_triangle60011_direct_layout_v1/source-edits.json": {
        "bytes": 57886,
        "sha256": "afd5a463b75798e362d9bdec69e62b2dc9bdf02c807e1a80433194a82df01c7e"
    },
    "tools/current_runtime/typed_triangle60011_direct_layout_v1/kernels.hepta": {
        "bytes": 44353,
        "sha256": "b34c4a6ba5fe8ccfbe38506bac2783f24ab71fcbcc25e3652e0975c145868f95"
    },
    "tools/current_runtime/typed_triangle60011_direct_layout_v1/changes.hepta": {
        "bytes": 43686,
        "sha256": "36169e793b51de035f2589c15d5a144b0333d9f15070ec42e313eae0838e6e57"
    },
    "tools/current_runtime/typed_triangle60011_direct_cfg_v1/patch.py": {
        "bytes": 15950,
        "sha256": "6748297a0e540bd8cd8d00141213d4ae674a0e1d8412fe800be5628fc65a3a21"
    },
    "tools/current_runtime/typed_triangle60011_direct_cfg_v1/source-edits.json": {
        "bytes": 7653,
        "sha256": "550b7508a6091dca8e479421a4c90a9679b0244e8f2225504f8e3db7b159bb92"
    },
    "tools/current_runtime/typed_triangle60011_direct_cfg_v1/changes.hepta": {
        "bytes": 2140,
        "sha256": "11bec758c241f16c995ba522f79d9c038410b56b891fdb7a3ed198d55234b71b"
    },
    "tools/current_runtime/typed_triangle60011_direct_ieee_v1/patch.py": {
        "bytes": 19445,
        "sha256": "c62b49c5c0166c87e908fc9eb01de5279251f3f38ccc9867307a7c4c4d6b5fe5"
    },
    "tools/current_runtime/typed_triangle60011_direct_ieee_v1/source-edits.json": {
        "bytes": 12570,
        "sha256": "1fd73488a8680f7f8b070f9251ef5cbb70433ae9dc10ef435788ca1e1917a174"
    },
    "tools/current_runtime/typed_triangle60011_direct_ieee_v1/kernels.hepta": {
        "bytes": 4262,
        "sha256": "4e3a675ee76def44940a63a93b6d6a392a0d9e04d731487c4839240ee78a680e"
    },
    "tools/current_runtime/typed_triangle60011_direct_ieee_v1/changes.hepta": {
        "bytes": 10847,
        "sha256": "7bb16e8dfa322eb4ec5f48ae182a63d784b3b5db89f0cb6544157771a5b5e9f0"
    },
    "tools/current_runtime/rankn_int32_compare_v1/patch.py": {
        "bytes": 22521,
        "sha256": "0beb86f328997ec2156ebe507ee422920092572d88d4456402fd15f339702c26"
    },
    "tools/current_runtime/rankn_int32_compare_v1/source-edits.json": {
        "bytes": 15155,
        "sha256": "24cbd1872d52bad87015084cc68ae572da424a6f48b53780c83d07c40451d12d"
    },
    "tools/current_runtime/rankn_int32_compare_v1/kernels.hepta": {
        "bytes": 13606,
        "sha256": "fa646523bf0cac28e01161a0948c0a4a856bee47fe9b6bf31c73786be8f82097"
    },
    "tools/current_runtime/rankn_int32_compare_v1/command.hepta": {
        "bytes": 3778,
        "sha256": "b2f79542c62b9ad2e0b5f7dd841f652868bb41a3134cf61914ad35d656510263"
    },
    "tools/current_runtime/rankn_int32_bitwise_v1/patch.py": {
        "bytes": 29102,
        "sha256": "ffb19400dad6f6218d5efdfde704e0a5763f5db9a492d6dc710a12ab2e199ba1"
    },
    "tools/current_runtime/rankn_int32_bitwise_v1/source-edits.json": {
        "bytes": 15313,
        "sha256": "1645c1bc0a286fb0f713a77182f52f69f23934f8a7c669b4a059c3801580f2f0"
    },
    "tools/current_runtime/rankn_int32_bitwise_v1/kernels.hepta": {
        "bytes": 11427,
        "sha256": "88fabee987446d702f5151c24e8837fc379b95570f2b7f804546868b7323cac2"
    },
    "tools/current_runtime/rankn_int32_bitwise_v1/command.hepta": {
        "bytes": 3782,
        "sha256": "cdb8c55bbda3a3a7717c72acdc9c2a41f2eab71b50c7844d0c6ce3e42f78d2e7"
    },
    "tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta": {
        "bytes": 19708,
        "sha256": "eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e"
    },
    "tools/current_runtime/integrated_is_set_to1317_v1/rng03.hepta": {
        "bytes": 23515,
        "sha256": "7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865"
    },
    "tools/current_runtime/f32_factory_mode_transport_v1/changes.hepta": {
        "bytes": 7549,
        "sha256": "53342c1531668475e534282e46654b7930686bc9d633cbb92303ea7bf4412294"
    },
    "tools/current_runtime/f32_factory_explicit_modes_v1/changes.hepta": {
        "bytes": 86837,
        "sha256": "6acfdee62ed171c5b9ef1684c677d12215f9be09262a32717db90041c5349d22"
    },
    "tools/current_runtime/f32_factory_explicit_modes_v1/source-edits.json": {
        "bytes": 794263,
        "sha256": "f89e90790ca2c2fa333b3de916f34944efb1036ca9991e4ada5dd16f401e03a1"
    },
    "tools/current_runtime/integrated_is_set_to1317_v1/build_portable.py": {
        "bytes": 18770,
        "sha256": "6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead"
    },
    "tests/canonical_leaf2483_binary_v1/binding.py": {
        "bytes": 36510,
        "sha256": "36f4d4bae55fb1b29609e6b2f64f2941c01ed5b91064f68d3dc039797dc9af89"
    },
    "tools/current_runtime/legacy_autograd_session_v1/gateways.hepta": {
        "bytes": 9050,
        "sha256": "ae4085b805973cba1a0335d976f2be50a7c5c0d6f1322ef7f247911206ed8674"
    },
    "tools/current_runtime/legacy_autograd_session_v1/source-edits.json": {
        "bytes": 96416,
        "sha256": "16ceac2c37761447d4c440993d7f1f7000c07db6f39eb5c0dbb146c33bdf6e7e"
    },
    "tools/current_runtime/legacy_autograd_session_v1/compose.py": {
        "bytes": 22562,
        "sha256": "43c8f3734c1ca9e74fa6bce63443628b96c3b11b67842fa44aaaf5120903323c"
    },
    "tools/current_runtime/legacy_autograd_session_v1/README.md": {
        "bytes": 9142,
        "sha256": "71d000aa287b549fcbeec858f66674180ff11e9584f36b9073fa6651e079b1e3"
    },
    "tools/current_runtime/legacy_autograd_session_v1/contract.json": {
        "bytes": 11936,
        "sha256": "b7e41f65eacbfa99f686c19ba097df7f04ca5b2d594b9679312984a61951de3c"
    },
    "tools/current_runtime/legacy_autograd_session_v1/build.py": {
        "bytes": 20357,
        "sha256": "ad6650d649283373ddc9dc092514ffbbf9477a46ccbe91d03378bc3078a530b0"
    },
    "tools/current_runtime/linker_input32_v1/portable.py": {
        "bytes": 18771,
        "sha256": "ce3a497d236630c1d819158bba6bf8831afe14c84460ae5b31382018cbc0d21a"
    },
    "tools/current_runtime/linker_image16_v1/native-lock.json": {
        "bytes": 1029,
        "sha256": "90d5519167fe7b80102fd1cb36024d53a926f415b8b0154754f0a9014d98ec38"
    },
    "tools/current_runtime/unified_autograd_v1/gateways.hepta": {
        "bytes": 20427,
        "sha256": "e6e679044d2f123cb79e68c9e3e7a94c02828e71f4262f27a0ca4852333d540c"
    },
    "tests/unified_autograd_isolation_v1/run.py": {
        "bytes": 25073,
        "sha256": "e88ae70119673dafd05104bedd28f5459cd4028ed8e3903a1010bc4f40dc2d12"
    }
}


def need(ok, message):
    if not ok:
        raise ValueError(message)



def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())



def read(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "ordinary complete single-link file")
    raw = path.read_bytes()
    state = lambda s: (s.st_dev, s.st_ino, s.st_mode, s.st_size, s.st_mtime_ns, s.st_ctime_ns, s.st_nlink)
    need(state(before) == state(path.lstat()) and len(raw) == before.st_size, "stable complete file")
    return raw



def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value



class Inputs:
    def __init__(self):
        self.records = {}

    def read(self, path, expected=None):
        path = Path(path).resolve(strict=True)
        raw = read(path)
        fact = identity(raw)
        need(expected is None or all(fact[key] == expected[key] for key in expected if key in fact),
             "whole expected input")
        need(str(path) not in self.records or self.records[str(path)] == fact, "input identity changed")
        self.records[str(path)] = fact
        return raw

    def json(self, path, expected=None):
        return json.loads(self.read(path, expected))

    def recheck(self):
        old = dict(self.records)
        for path, fact in old.items():
            self.read(path, fact)
        need(self.records == old, "whole input population unchanged")
        return old



def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def fixed(relative, name):
    path = ROOT / relative
    raw = read(path)
    need(identity(raw) == PINS[relative], "every complete fixed admission module: " + relative)
    module = load(path, name)
    need(read(path) == raw, "complete module unchanged through import")
    return module


partitioner = fixed("tools/current_runtime/integrated_is_set_to1317_v1/partition_portable.py",
                    "canonical2483_binary_complete_partitioner")
portable_wrapper = fixed("tools/current_runtime/linker_image16_v1/portable.py",
                         "canonical2483_binary_complete_native_builder")
inspector = fixed("tools/stack_budget/inspect_stack.py", "canonical2483_binary_original_stack_reader")


def source_binding(application, inputs):
    constructor = fixed(CANONICAL, "legacy_session2487_complete_source_constructor")
    original_application = application.parent / "application"
    source_parent = original_application / "composed/aggregate.hepta"
    parent = inputs.read(source_parent, ORIGINAL_CANONICAL)
    source, proof = constructor.compose(parent)
    proof.update(parent_path=str(source_parent.resolve(strict=True)),
        complete_parent_copy="parent2483.hepta", complete_candidate_copy="aggregate.hepta",
        producer={name: identity(inputs.read(ROOT / "tools/current_runtime/legacy_autograd_session_v1" / name,
                     PINS["tools/current_runtime/legacy_autograd_session_v1/" + name]))
                  for name in ("compose.py", "source-edits.json", "gateways.hepta")})
    actual = inputs.json(application / "composed/source-admission.json")
    need(identity(source) == CURRENT
         and inputs.read(application / "composed/parent2483.hepta") == parent
         and inputs.read(application / "composed/aggregate.hepta") == source
         and canonical(actual) == canonical(proof),
         "complete repaired source, exact whole original source and every actual constructor field")
    need(proof["schema"] == "heptatorch.canonical2483.legacy-autograd-session.source-admission.v1"
         and proof["status"] == "PASS_COMPLETE_LEGACY_SESSION_SOURCE_ONLY" and proof["profile"] == PROFILE
         and proof["functions"] == FUNCTIONS and proof["unchanged_function_count"] == 2480
         and proof["source"] == CURRENT and proof["original_source"] == ORIGINAL_CANONICAL
         and len(proof["complete_unchanged_functions"]) == 2480
         and len(proof["complete_original_body_aliases"]) == 3
         and len(proof["typed_gateway_bodies"]) == 4
         and proof["changed_functions"] == ["entry", "command", "state_header"]
         and proof["appended_functions"] == ["legacy2483_frame_family", "legacy2483_previous_entry",
             "legacy2483_previous_command", "legacy2483_previous_state_header"]
         and proof["legacy_version"] == 1 and proof["legacy_selector_offset"] == 4088
         and proof["legacy_committed_values"] == [0, 217, 220]
         and proof["complete_source_ledger"] == PINS["tools/current_runtime/legacy_autograd_session_v1/source-edits.json"]
         and proof["complete_gateways"] == PINS["tools/current_runtime/legacy_autograd_session_v1/gateways.hepta"]
         and proof["original_failed_run"] == 49930625347
         and all(proof[key] is True for key in (
             "full_forward", "full_position_inverse", "full_global_inverse",
             "new_version_and_explicit_mixed_routes_excluded"))
         and all(proof[key] is False for key in (
             "numeric_and_current_dispatch_bodies_changed", "allocator_and_Owner_transaction_bodies_changed",
             "old_tests_or_expected_errors_changed", "original_failure_reclassified",
             "native_compiler_executed", "native_executed", "Torch_executed",
             "previous_qualification_transferred", "backward422_qualified",
             "current_new_routes_regression_qualified", "public_acceptance_promoted")),
         "full version-one selection correction and unchanged current arithmetic, Owner and explicit newer routes")
    ancestry = proof["original_canonical_leaf_source_admission"]
    need(ancestry["source"] == ORIGINAL_CANONICAL and ancestry["functions"] == 2483
         and ancestry["original_source"] == ORIGINAL2483
         and ancestry["status"] == "SOURCE_ONLY_CANONICAL_LEAF_HANDLE_DERIVED"
         and ancestry["whole_forward"] and ancestry["whole_position_inverse"] and ancestry["whole_global_inverse"],
         "whole original canonical constructor is independently rerun inside the additive source correction")
    for relative, fact in proof["complete_support_sources"].items():
        inputs.read(ROOT / relative, fact)
    for name, fact in proof["producer"].items():
        need(inputs.read(application / "composed/producer" / name, fact)
             == inputs.read(ROOT / "tools/current_runtime/legacy_autograd_session_v1" / name, fact),
             "entire archived repaired source constructor and its immutable inputs")
    raw = {name: inputs.read(ROOT / ANCESTRY_PATHS[name], PINS[ANCESTRY_PATHS[name]])
           for name in ("rng", "owners")}
    units = partitioner.partition(source, raw["rng"], raw["owners"], PREFIX)
    parsed = partitioner.build.parse_source(source)
    manifest = dict(schema="heptatorch.complete-runtime-source.v1", name=PROFILE,
        runtime=dict(path="runtime.hepta", sha256=identity(source)["sha256"],
                     **{key: parsed[key] for key in ("functions", "blocks", "instructions")}),
        units=[dict(name=name, path="units/" + name + ".hepta", sha256=identity(value)["sha256"])
               for name, value in units])
    need(len(units) == 44 and parsed["functions"] == FUNCTIONS
         and inputs.read(application / "source/runtime.hepta") == source
         and inputs.read(application / "source/manifest.json") == partitioner.build.json_bytes(manifest),
         "every actual current source unit and the entire fresh canonical manifest are independently regenerated")
    for entry, (name, value) in zip(manifest["units"], units):
        need(entry["name"] == name and inputs.read(application / "source" / entry["path"]) == value,
             "every whole current HIA unit is exactly the original deterministic partition result")
    return source, ancestry, proof, manifest, units


def cold_binding(application, label, source, manifest, units, inputs):
    directory = application / label
    raw = inputs.read(directory / "build.json")
    report = json.loads(raw)
    implementation, portable_source, portable_proof = portable_wrapper.module()
    need(report["schema"] == "heptatorch.complete-runtime-build.v1"
         and report["status"] == "PASS_NATIVE_BUILD_ONLY" and report["profile"] == PROFILE
         and report["functions"] == FUNCTIONS and report["units_planned"] == 44
         and report["source_sha256"] == CURRENT["sha256"]
         and report["compiler_sha256"] == COMPILER and report["linker_sha256"] == LINKER
         and report["limits"] == implementation.LIMITS
         and report["linker_image16_derivation"] == portable_proof
         and report["objects_reused"] is False and report["all_inputs_unchanged"] is True
         and report["historical_runtime_executed"] is report["result_executable_executed"] is False
         and report["torch_executed"] is report["runtime_qualified"] is False
         and report["full_pytorch_rewrite_complete"] is False and report["link_exit"] == 0,
         "entire current cold-build status, native tools, source scope and original fixed limits")
    runtime, checked, summary = implementation.check_sources(manifest, application / "source", inputs.read)
    need(runtime == source and all(report[key] == value for key, value in summary.items()),
         "all complete original portable source/module/call-graph predicates reexecuted")
    need(inputs.read(directory / "runtime.hepta") == source
         and inputs.read(directory / "manifest.json") == partitioner.build.json_bytes(manifest),
         "whole per-cold source and manifest snapshots")
    for path, expected in report["inputs"].items():
        inputs.read(Path(path), expected)
    for name, expected in (("stack-module-compiler", COMPILER), ("stack-linker-session", LINKER)):
        tool = directory / "toolchain" / name
        need(identity(inputs.read(tool))["sha256"] == expected and stat.S_IMODE(tool.stat().st_mode) == 0o500,
             "whole fixed executable native tool snapshot")
    need(len(report["units"]) == 44 and len(report["processes"]) == 45,
         "exact44 compiler plus1 linker processes")
    object_bytes, views = [], []
    for entry, expected_unit, (name, raw_source), (_, checked_source, parsed) in zip(
            manifest["units"], report["units"], units, checked):
        need(name == entry["name"] == expected_unit["name"] and raw_source == checked_source,
             "complete original unit order")
        need(inputs.read(directory / (name + ".hepta")) == raw_source,
             "whole cold input source copy")
        obj = inputs.read(directory / (name + ".o"))
        need(identity(obj) == dict(bytes=expected_unit["object_bytes"],
                                  sha256=expected_unit["object_sha256"])
             and expected_unit == dict(name=name, source_sha256=identity(raw_source)["sha256"],
                 object_sha256=identity(obj)["sha256"], object_bytes=len(obj),
                 functions=parsed["functions"], blocks=parsed["blocks"], instructions=parsed["instructions"],
                 compiler_exit=0, compiler_stderr_bytes=0)
             and len(obj) <= implementation.LIMITS["object_bytes"]
             and obj[:6] == b"\x7fELF\x02\x01" and struct.unpack_from("<H", obj, 16)[0] == 1
             and struct.unpack_from("<H", obj, 18)[0] == 62,
             "every complete native object and all original parsed source/unit fields")
        object_bytes.append(obj)
        views.append(inspector.inspect(raw_source, obj))
    budget = inspector.longest(views)
    need(budget["maximum_path_bytes"] <= implementation.LIMITS["stack_path_bytes"]
         and report["stack"] == {key: value for key, value in budget.items() if key != "per_function_path_bytes"}
         and report["stack_inspector_sha256"] == PINS["tools/stack_budget/inspect_stack.py"]["sha256"],
         "complete actual native stack proof reexecuted with the original stack inspector")
    request = b"HIACGS01" + struct.pack("<3Q", len(object_bytes), 4, 0) + b"step"
    request += b"".join(struct.pack("<Q", len(obj)) + obj for obj in object_bytes)
    need(inputs.read(directory / "link.request.bin") == request
         and len(request) <= implementation.LIMITS["link_bytes"], "entire actual native link input")
    image = inputs.read(directory / "heptatorch")
    need(identity(image) == dict(bytes=report["native_bytes"], sha256=report["native_sha256"])
         and stat.S_IMODE((directory / "heptatorch").stat().st_mode) == 0o500
         and len(image) <= implementation.LIMITS["image_bytes"]
         and image[:6] == b"\x7fELF\x02\x01" and struct.unpack_from("<H", image, 16)[0] == 2
         and struct.unpack_from("<H", image, 18)[0] == 62,
         "whole actual x86-64 executable and exact original mode")
    process_names = [name for name, _ in units] + ["link"]
    payloads = [raw_source for _, raw_source in units] + [request]
    products = object_bytes + [image]
    for row, name, payload, product in zip(report["processes"], process_names, payloads, products):
        need(row["name"] == name and row["started"] is True
             and row["exit_code"] == 0 and row["stdout_EOF"] is row["stderr_EOF"] is True
             and not row.get("timed_out", False)
             and row["input_bytes"] == len(payload) and row["input_sha256"] == identity(payload)["sha256"]
             and row["stdout_bytes"] == len(product) and row["stdout_sha256"] == identity(product)["sha256"]
             and row["stderr_bytes"] == 0 and row["stderr_sha256"] == identity(b"")["sha256"]
             and inputs.read(directory / (name + ".stderr")) == b"",
             "every actual compiler/linker input, output, EOF and failure predicate")
    return dict(label=label, report=identity(raw), source_sha256=report["source_sha256"],
        native=identity(image), units=report["units"], stack=report["stack"], limits=report["limits"],
        original_complete_portable_source_identity=identity(portable_source),
        original_complete_portable_derivation=portable_proof), object_bytes, image


def admit_application(application, inputs):
    application = Path(application).resolve(strict=True)
    need(application.is_dir() and not application.is_symlink(), "ordinary complete candidate directory")
    inputs.read(Path(__file__))
    for path, fact in PINS.items():
        inputs.read(ROOT / path, fact)
    original_binding = fixed(CANONICAL_BINDING, "legacy_session_whole_original_canonical_binding")
    original_application = application.parent / "application"
    need(original_application != application and original_application.is_dir(),
         "distinct complete original canonical and newly repaired application directories")
    original_current, original_inverse, original_binary, original_cold = original_binding.admit_application(
        original_application, inputs)
    need(original_current["source_sha256"] == original_cold["source_sha256"] == ORIGINAL_CANONICAL["sha256"]
         and original_current["artifacts"]["heptatorch"] == ORIGINAL_NATIVE
         and original_current["native_sha256"] == original_cold["native_sha256"] == ORIGINAL_NATIVE["sha256"]
         and original_current["functions"] == 2483 and original_current["units"] == 44
         and original_cold["compared_files"] == 138
         and original_cold["actual_artifacts_compared_byte_for_byte"]
         and original_cold["shared_artifact_inodes_rejected"] and original_cold["receipts_independently_bound"]
         and original_inverse["every_original_artifact_and_cold_predicate_reexecuted"] is True
         and original_inverse["every_complete_native_object_and_ELF_recompared"] is True
         and original_inverse["original_numerical_qualification_transferred"] is False,
         "the entire unchanged original canonical source and two-cold admission executes without numerical transfer")
    parent_binding = fixed(PARENT_BINDING, "canonical2483_binary_original_artifact_reader")
    builder = fixed(BUILDER, "canonical2483_binary_complete_actual_cold_builder")
    candidate_raw = inputs.read(application / "candidate.json")
    candidate = json.loads(candidate_raw)
    need(candidate["schema"] == "heptatorch.legacy-autograd-session.cold-build.v1"
         and candidate["status"] == "PASS_COMPLETE_LEGACY_SESSION_SIDE_TWO_COLD_BUILDS_ONLY"
         and candidate["profile"] == PROFILE and candidate["selected_parent_profile"] == "canonical2483"
         and candidate["side"] == "candidate" and candidate["functions"] == FUNCTIONS and candidate["parent_functions"] == 2483
         and candidate["source"] == candidate["candidate_source"] == CURRENT
         and candidate["original_source"] == ORIGINAL_CANONICAL
         and candidate["complete_object_count"] == 44 and candidate["native_tool_processes"] == 90
         and candidate["compiler_sha256"] == COMPILER and candidate["linker_sha256"] == LINKER
         and candidate["all_inputs_unchanged"] is True
         and candidate["complete_objects_and_native_reproduced"] is True
         and candidate["complete_original_portable_source_object_stack_and_process_predicates_executed"] is True
         and candidate["public_qualification"] == "HOLD"
         and all(candidate[key] is False for key in (
             "native_runtime_executed", "actual_Torch_executed", "historical_runtime_or_objects_reused",
             "numerical_qualification_transferred", "saved_failure_cause_confirmed",
             "runtime_qualified", "full_pytorch_rewrite_complete")),
         "entire actual canonical-leaf2483 source and both fresh original-budget cold builds")
    source, ancestry, proof, manifest, units = source_binding(application, inputs)
    need(candidate["complete_source_proof"] == proof
         and candidate["complete_source_admission"] ==
             identity(inputs.read(application / "composed/source-admission.json"))
         and candidate["manifest"] == identity(inputs.read(application / "source/manifest.json"))
         and candidate["selected_source_path"] == str(application / "composed/aggregate.hepta"),
         "every candidate source field equals the complete reexecuted actual constructor")
    cold_rows, all_objects, all_images = [], [], []
    for label in ("cold-a", "cold-b"):
        row, objects, image = cold_binding(application, label, source, manifest, units, inputs)
        cold_rows.append(row)
        all_objects.append(objects)
        all_images.append(image)
    need(all_objects[0] == all_objects[1] and all_images[0] == all_images[1]
         and candidate["native"] == identity(all_images[0])
         and candidate["cold_builds"] == [
             {key: row[key] for key in ("label", "report", "source_sha256", "native", "units", "stack", "limits")}
             for row in cold_rows],
         "all whole native objects, both full ELF images and every exact original cold report field")
    gate, artifact_inverse = parent_binding.reader(len(units), inputs)
    first, second = application / "cold-a", application / "cold-b"
    cold = gate.check(first, second, FUNCTIONS, PREFIX)
    current = gate.bind(first, FUNCTIONS, PREFIX)
    need(cold["compared_files"] == 3 * len(units) + 6
         and cold["source_sha256"] == current["source_sha256"] == CURRENT["sha256"]
         and cold["native_sha256"] == current["native_sha256"] == candidate["native"]["sha256"]
         and current["artifacts"]["heptatorch"] == candidate["native"]
         and cold["actual_artifacts_compared_byte_for_byte"]
         and cold["shared_artifact_inodes_rejected"] and cold["receipts_independently_bound"],
         "all original complete artifact stream, distinct-inode and two-cold byte-identity predicates execute")
    for directory in (first, second):
        actual = gate.bind(directory, FUNCTIONS, PREFIX)
        inputs.read(directory / "build.json", actual["build_report"])
        inputs.read(directory / "manifest.json", actual["manifest"])
        for name, fact in actual["artifacts"].items():
            inputs.read(directory / name, fact)
    snapshots = candidate["complete_inputs"]
    need(isinstance(snapshots, dict) and snapshots,
         "the entire actual cold builder input/snapshot census")
    for path, fact in snapshots.items():
        target = Path(path)
        need(target == target.resolve(strict=True), "the original build input path remains canonical")
        raw = inputs.read(target, {key: fact[key] for key in ("bytes", "sha256")})
        snapshot = application / fact["path"]
        need(snapshot.resolve(strict=True).is_relative_to(application / "inputs")
             and inputs.read(snapshot) == raw
             and stat.S_IMODE(snapshot.stat().st_mode) == 0o400
             and stat.S_IMODE(target.stat().st_mode) == fact["mode"],
             "all complete original build inputs and every independent immutable snapshot retain bytes and modes")
    source_parent = original_application / "composed/aggregate.hepta"
    need(str(source_parent) in snapshots
         and all(str((ROOT / path).resolve(strict=True)) in snapshots for path in builder.PINS)
         and str((ROOT / BUILDER).resolve(strict=True)) in snapshots,
         "every whole native build source and actual builder is bound by the original input census")
    processes = candidate["processes"]
    need(len(processes) == 4 and [row["label"] for row in processes] == ["compose", "partition", "cold-a", "cold-b"],
         "all four complete source/partition/native build process receipts")
    host = processes[0]["argv"][0]
    need(str(Path(host).resolve(strict=True)) in snapshots,
         "the exact builder's host interpreter has complete byte custody")
    common = [host, "-I", "-S", "-B"]
    tool_paths = {
        "compiler": str((first / "toolchain/stack-module-compiler").resolve(strict=True)),
        "linker": str((first / "toolchain/stack-linker-session").resolve(strict=True)),
    }
    expected = [
        ("compose", [*common, str(ROOT / CANONICAL), "--source", str(source_parent),
                     "--output", str(application / "composed")], 600),
        ("partition", [*common, str(ROOT / "tools/current_runtime/integrated_is_set_to1317_v1/partition_portable.py"),
            "--runtime", str(application / "composed/aggregate.hepta"),
            "--rng", str(ROOT / ANCESTRY_PATHS["rng"]), "--owners", str(ROOT / ANCESTRY_PATHS["owners"]),
            "--name", PROFILE, "--prefix", PREFIX, "--output", str(application / "source")], 600),
    ]
    for label in ("cold-a", "cold-b"):
        row = processes[len(expected)]
        need(len(row["argv"]) == 15 and row["argv"][:5] ==
             [*common, str(ROOT / "tools/current_runtime/linker_image16_v1/portable.py")],
             "exact complete original image16 invocation")
        compiler, linker = Path(row["argv"][10]), Path(row["argv"][12])
        need(str(compiler) in snapshots and str(linker) in snapshots
             and identity(inputs.read(compiler))["sha256"] == COMPILER
             and identity(inputs.read(linker))["sha256"] == LINKER
             and inputs.read(compiler) == inputs.read(first / "toolchain/stack-module-compiler")
             and inputs.read(linker) == inputs.read(first / "toolchain/stack-linker-session"),
             "both original complete compile-link invocations use the same pinned native tools")
        expected.append((label, [*common, str(ROOT / "tools/current_runtime/linker_image16_v1/portable.py"),
            "--manifest", str(application / "source/manifest.json"), "--source-root", str(application / "source"),
            "--compiler", str(compiler), "--linker", str(linker), "--output", str(application / label)], 7200))
    for row, (label, command, timeout) in zip(processes, expected):
        directory = application / "processes" / label
        need(row == inputs.json(directory / "process.json")
             and row["label"] == label and row["argv"] == command and row["cwd"] == str(ROOT)
             and row["timeout_seconds"] == timeout and row["started"] is True
             and row["exit_code"] == 0 and row["stdout_EOF"] is row["stderr_EOF"] is True
             and row["timed_out"] is False and type(row["pid"]) is int and row["pid"] > 0
             and type(row["elapsed_ns"]) is int and row["elapsed_ns"] >= 0,
             "every actual original source/compiler supervision field and unchanged native deadline")
        inputs.read(directory / "stdout.bin", row["stdout"])
        need(inputs.read(directory / "stderr.bin", row["stderr"]) == b"",
             "entire original successful stage stream and empty stderr")
    need(inputs.read(application / "candidate.json") == candidate_raw,
         "complete actual source and two-cold candidate unchanged throughout admission")
    inverse = dict(schema="heptatorch.legacy-autograd-session.complete-four-cold-admission.v1",
        original_application=str(original_application), original_binary=str(original_binary),
        complete_original_canonical_build=original_current,
        complete_original_canonical_admission_inverse=original_inverse,
        complete_original_canonical_cold_pair=original_cold,
        complete_original2483_ancestry=original_inverse["complete_original2483_ancestry"],
        complete_original_canonical_leaf_source=ancestry, complete_legacy_session_source=proof,
        original_cold_images=2, repaired_cold_images=2, complete_cold_images=4,
        original_native_tool_processes=90, repaired_native_tool_processes=90,
        complete_native_tool_processes=180,
        original_native_identity=ORIGINAL_NATIVE, repaired_native_identity=candidate["native"],
        original_failure_reclassified=False, original_failed_run=49930625347,
        new_version_and_explicit_mixed_routes_preserved=True,
        all_original_numeric_Owner_error_resource_predicates_preserved=True,
        complete_current_candidate=identity(candidate_raw),
        complete_original_artifact_reader_inverse=artifact_inverse,
        complete_original_cold_reports=cold_rows,
        complete_original_supervised_build_processes=processes,
        complete_current_build_inputs=snapshots,
        every_original_artifact_and_cold_predicate_reexecuted=True,
        every_complete_native_object_and_ELF_recompared=True,
        all_newer_IEEE_typed_compare_bitwise_and_F32_source_bodies_preserved=True,
        original_numerical_qualification_transferred=False,
        native_executed=False, actual_Torch_executed=False, runtime_qualified=False)
    return current, inverse, first / "heptatorch", cold


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--application", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "asserted isolated complete source and cold readback")
    inputs = Inputs()
    current, inverse, binary, cold = admit_application(args.application, inputs)
    result = dict(schema="heptatorch.legacy-autograd-session.native-cold-admission.v1",
        status="PASS_COMPLETE_LEGACY_SESSION_NATIVE_COLD_SOURCE_ADMISSION",
        profile=PROFILE, functions=FUNCTIONS, complete_current_build=current,
        source_and_reader_inverse=inverse, cold_pair=cold,
        source_sha256=current["source_sha256"], native=current["artifacts"]["heptatorch"],
        binary=str(binary), complete_inputs=inputs.recheck(),
        native_executed=False, actual_Torch_executed=False, runtime_qualified=False)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        json.dump(result, stream, sort_keys=True, indent=2, allow_nan=False)
        stream.write("\n")
    print(json.dumps({key: result[key] for key in (
        "status", "profile", "functions", "source_sha256", "native",
        "native_executed", "actual_Torch_executed")}, sort_keys=True))


if __name__ == "__main__":
    main()
