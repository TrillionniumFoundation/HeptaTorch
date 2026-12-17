#!/usr/bin/env python3
"""Build the complete2487 parent and explicit2492 successor twice under every original native limit."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import signal
import stat
import subprocess
import sys
import time
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PINS = {
    "tools/current_runtime/integrated_is_set_to1317_v1/partition_portable.py": {
        "bytes": 6372,
        "sha256": "ecade981c0a02e9f4588a8491e84da01d9b8a2a674372b53a9b64461caea52de"
    },
    "tools/current_runtime/integrated_is_set_to1317_v1/build_portable.py": {
        "bytes": 18770,
        "sha256": "6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead"
    },
    "tools/current_runtime/integrated_is_set_to1317_v1/rng03.hepta": {
        "bytes": 23515,
        "sha256": "7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865"
    },
    "tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta": {
        "bytes": 19708,
        "sha256": "eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e"
    },
    "tools/current_runtime/linker_input32_v1/portable.py": {
        "bytes": 18771,
        "sha256": "ce3a497d236630c1d819158bba6bf8831afe14c84460ae5b31382018cbc0d21a"
    },
    "tools/current_runtime/linker_image16_v1/portable.py": {
        "bytes": 3844,
        "sha256": "2e7ab60d526a2f201af23ab7f7ea1486c2f971b23cb75f7aeb2692219988171d"
    },
    "tools/current_runtime/linker_image16_v1/native-lock.json": {
        "bytes": 1029,
        "sha256": "90d5519167fe7b80102fd1cb36024d53a926f415b8b0154754f0a9014d98ec38"
    },
    "tools/stack_budget/inspect_stack.py": {
        "bytes": 4962,
        "sha256": "71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92"
    },
    "tools/current_runtime/public_leaf_canonical_handle_v1/compose.py": {
        "bytes": 10773,
        "sha256": "cb35defe0d2926719255deb0699402a3430ca64e59219c03e0358da5cf600f95"
    },
    "tools/current_runtime/public_leaf_canonical_handle_v1/source-edits.json": {
        "bytes": 28465,
        "sha256": "428851e9c096d15551438f1003a7fb83f5d92b7f77d7cf9dd5d30fcefa62452c"
    },
    "tools/current_runtime/public_leaf_canonical_handle_v1/leaf_enable.hepta": {
        "bytes": 1590,
        "sha256": "d276b12b6394866333f1031572d235fadabfab341c527f916f9623e09fe7f4cb"
    },
    "tools/current_runtime/scoped_view_positive_depth64_v1/compose.py": {
        "bytes": 13327,
        "sha256": "0bfeb3580f93ad2c6180631702caef5a6f0bfdb2089a8b83e1c777bcaaa4c615"
    },
    "tools/current_runtime/scoped_view_positive_depth64_v1/source-edits.json": {
        "bytes": 867253,
        "sha256": "b14e5218f07985c6cd8df3a9db003efb8d91c567111a13eb7c71875495b33320"
    },
    "tools/current_runtime/scoped_view_positive_depth64_v1/patches.hepta": {
        "bytes": 14248,
        "sha256": "0d386c1ebd8df90bea5002e9bcd2e46157da96df69740cb2d40100e9afddb65f"
    },
    "tools/current_runtime/scoped_view_positive_depth64_v1/constructor-edits.json": {
        "bytes": 26448,
        "sha256": "cc54aee6c063dc94d048c47e62cf502cb5731054a093ab47c6e284c2d083b355"
    },
    "reports/f32_factory_explicit_modes_v1/original2440.hepta": {
        "bytes": 7567571,
        "sha256": "c335cab06305999c256f3dc69bb75bcdb61d8e4cceaf84765aa754a4e7f7fc9e"
    },
    "reports/public_leaf_canonical_handle_v1/candidate2440.hepta": {
        "bytes": 7567779,
        "sha256": "56eb22d233e4d5da359a7fc218612d0d2d5c78284f4026f5c62b6185897c497e"
    },
    "reports/scoped_view_positive_depth64_v1/candidate2440.hepta": {
        "bytes": 7567782,
        "sha256": "4218262ea9225cb826701e5bf736248c499c3d7bdab8d1811aa1de465ef6ffb8"
    },
    "tools/current_runtime/legacy_autograd_session_v1/compose.py": {
        "bytes": 22562,
        "sha256": "43c8f3734c1ca9e74fa6bce63443628b96c3b11b67842fa44aaaf5120903323c"
    },
    "tools/current_runtime/legacy_autograd_session_v1/gateways.hepta": {
        "bytes": 9050,
        "sha256": "ae4085b805973cba1a0335d976f2be50a7c5c0d6f1322ef7f247911206ed8674"
    },
    "tools/current_runtime/unified_autograd_v1/gateways.hepta": {
        "bytes": 20427,
        "sha256": "e6e679044d2f123cb79e68c9e3e7a94c02828e71f4262f27a0ca4852333d540c"
    },
    "tools/current_runtime/scoped_legacy_session_v1/compose.py": {
        "bytes": 14312,
        "sha256": "ec22565a215090a672ddd8f15dcd62cca547ab719286b62ae95d15b8525e95c4"
    },
    "tools/current_runtime/scoped_legacy_session_v1/source-edits.json": {
        "bytes": 965760,
        "sha256": "d42deb04add54d3bca7461255b2dea53ff8f9ae5b24055212b43ec428dc1db90"
    },
    "tools/current_runtime/scoped_legacy_session_v1/gateways.hepta": {
        "bytes": 9872,
        "sha256": "17849e67b49d189b8a7a192153d5b34cf9bdaae01e40a4288f80cd1d847a7450"
    },
    "reports/scoped_legacy_session_v1/parent2444.hepta": {
        "bytes": 7577708,
        "sha256": "e28312eed4dbc3e74cd26e588a2b888f4419be8066e5f2fdd160776efd38b335"
    },
    "reports/scoped_legacy_session_v1/candidate2444.hepta": {
        "bytes": 7577711,
        "sha256": "865e1749b336e74e6284ffd3d663448406c8d7d76809a197e843e53874b62422"
    },
    "tools/current_runtime/legacy_autograd_session_v1/source-edits.json": {
        "bytes": 96416,
        "sha256": "16ceac2c37761447d4c440993d7f1f7000c07db6f39eb5c0dbb146c33bdf6e7e"
    },
    "tests/unified_autograd_isolation_v1/run.py": {
        "bytes": 25073,
        "sha256": "e88ae70119673dafd05104bedd28f5459cd4028ed8e3903a1010bc4f40dc2d12"
    },
    "reports/legacy_autograd_session_v1/original2483.hepta": {
        "bytes": 7734059,
        "sha256": "43783e6332706cbf05d57f882d552b915d7a479070c93e752041e019709b7284"
    },
    "tools/current_runtime/scoped_complete2487_v1/compose.py": {
        "bytes": 34058,
        "sha256": "da10159e9583b0c8bd7af2801552592d1b897f103a0d4964f6dd2f56f1d87e29"
    },
    "tools/current_runtime/scoped_complete2487_v1/source-edits.json": {
        "bytes": 2014486,
        "sha256": "eb4b66b512b110e6bedef3e377d890d3df40ce662bad2ce5827c1e90dd4eece5"
    },
    "tools/current_runtime/scoped_complete2487_v1/gateways.hepta": {
        "bytes": 9878,
        "sha256": "b057a2e3f440bad939bc90022da8a738b8169c43eec13f9ead5668bd7eeb7861"
    },
    "tools/current_runtime/scoped_complete2487_v1/constructor-edits.json": {
        "bytes": 59492,
        "sha256": "6ea84ba3d7731f3189bcdda78dd07314b350c7559cd54ce4e165e89dc03f6794"
    },
    "reports/scoped_complete2487_v1/parent2487.hepta": {
        "bytes": 7743997,
        "sha256": "a1ecae31e33faca0edbc76ae2b54387c36ba1f007e372f7ab8aabd20e299cffc"
    },
    "reports/scoped_complete2487_v1/candidate2487.hepta": {
        "bytes": 7744000,
        "sha256": "b6543b6043f44b97b71e84083157fb29efaece0cbc5125161828adf0442ff304"
    },
    "reports/scoped_complete2487_v1/original2487.hepta": {
        "bytes": 7743169,
        "sha256": "2bd388dfd441f404dcd34a5dee007242d2fb6b3c1f6417032a39d6c407b35552"
    },
    "tools/current_runtime/cross_family_contract_v1/compose.py": {
        "bytes": 8934,
        "sha256": "3e745400badf488cd0d254dd3825d8f648ac83c42ecd17bb2b42445c77cbb39c"
    },
    "tools/current_runtime/cross_family_views_v1/compose.py": {
        "bytes": 8192,
        "sha256": "7cbab8f54fce74bcc37683d8bfa6eb9c896aa998ba8ff73c8283d60b797ce750"
    },
    "tools/current_runtime/cross_family_views_v2/compose.py": {
        "bytes": 6351,
        "sha256": "aebbdc5d5a79764127e999f8c44522d8f4a190ff050ea74fbfe10ff1e2c8c418"
    },
    "tools/current_runtime/cross_family_views_v3/compose.py": {
        "bytes": 5763,
        "sha256": "9228a0596bb93f2e75cbf9f1987cbddc39768b50194d8116899073e33adb5fbf"
    },
    "tools/current_runtime/cross_family_add_v1/compose.py": {
        "bytes": 8939,
        "sha256": "f1fd58d5edbdebf420142d4a777e981afa51f503120a07dec936e74edb47ccaf"
    },
    "tools/current_runtime/cross_family_add_v2/compose.py": {
        "bytes": 5253,
        "sha256": "b1de57d02145aa33114fb0c4658a55a7928e28bc24da1b462e7716e0112d88ee"
    },
    "tools/current_runtime/cross_family_add_v2/build.py": {
        "bytes": 4213,
        "sha256": "824c3a6eee219b6223d73a85802153d19452a9af0b3d5525f6952454d5b67a41"
    },
    "tools/current_runtime/cross_family_add_v1/emit.py": {
        "bytes": 12291,
        "sha256": "bd0127ac2cabdaa3be7118900d8b30cb2b0681425c5b365fbab279e0d9a9c025"
    },
    "tools/current_runtime/cross_family_add_v1/contracts.py": {
        "bytes": 3886,
        "sha256": "a82d9ad8eb6ef2f5de55f1aaed2716374d6cf37c92cca5010d3a569db6c2df82"
    },
    "tools/current_runtime/cross_family_views_v1/emit.py": {
        "bytes": 18150,
        "sha256": "9f8a7a5526762a40236d7ca7fcc18b4acb9417a8ea57a8c1edd1469c180d7dfb"
    },
    "reports/cross_family_add_v2/README.md": {
        "bytes": 4477,
        "sha256": "0c69200a8ba74c28ca962e7c51168f89942ee635cbc9ec05579e7c2a7685065d"
    },
    "compatibility/rankn-extension-protocols.json": {
        "bytes": 21021,
        "sha256": "e3daaf191cdbee65ac0783f27b67be5159f6c49d235f8185b34628c3c8c792e4"
    },
    "tools/current_runtime/typed_view_coexistence_v1/compose.py": {
        "bytes": 35561,
        "sha256": "6e846b2ba9feb5be71ac904fb16d9cd8d0f89190a61f14717357d9ff6a342563"
    },
    "tools/current_runtime/typed_view_coexistence_v1/source-edits.json": {
        "bytes": 2642090,
        "sha256": "17a431240354a283faf4200f3798c11aa16ab7402e8e7c18bc75150fefec13b2"
    },
    "tools/current_runtime/typed_view_coexistence_v1/gateways.hepta": {
        "bytes": 20534,
        "sha256": "75c027b3d22cfbf96ef8c48ae9f1dd010d6cbd25a2604b79d9b80030fefead1e"
    },
    "tools/current_runtime/typed_view_coexistence_v1/protocol.json": {
        "bytes": 142292,
        "sha256": "c490729a2c30ed52506b43395aea9a0166d770647453f798063a5e689bf2c6fc"
    },
    "tools/current_runtime/typed_view_coexistence_v1/constructor-edits.json": {
        "bytes": 102727,
        "sha256": "7f209dfb949cbb553ee01d9b747cd3df8f553454f4584f200ed8a6fffa34fcb8"
    },
    "tools/current_runtime/typed_view_coexistence_v1/README.md": {
        "bytes": 6414,
        "sha256": "96b674b65d92d09ccbfec5ae69b01bf1bfec41bc82f032d8d38d9b2e173e6d27"
    },
    "reports/explicit_legacy_coexist2492_v1/source-model.json": {
        "bytes": 36091,
        "sha256": "c1e918c69670c19d5b509528472566f1cc20592638f69beee0856b8b4f418690"
    },
    "reports/explicit_legacy_coexist2492_v1/candidate2492.hepta": {
        "bytes": 7757912,
        "sha256": "af6ddda6f3773eb80327f56ac06f56ff83d754f3b84e3f3c63bfc887a30762fd"
    }
}
PARENT = {"bytes":7744000,"sha256":"b6543b6043f44b97b71e84083157fb29efaece0cbc5125161828adf0442ff304"}
CURRENT = {"bytes":7757912,"sha256":"af6ddda6f3773eb80327f56ac06f56ff83d754f3b84e3f3c63bfc887a30762fd"}
BASE_PARENT = {"bytes":7743169,"sha256":"2bd388dfd441f404dcd34a5dee007242d2fb6b3c1f6417032a39d6c407b35552"}
COMPILER = "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"
LINKER = "63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68"
PREFIX = "typed_view_coexistence2492"
PROFILE = "typed-view-coexistence2492-v1"
SOURCES = {"2492": {"parent": PARENT, "candidate": CURRENT}}


def need(ok, message):
    if not ok:
        raise ValueError(message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def read(path):
    need(path.is_file() and not path.is_symlink(), "regular nonsymlink input: " + str(path))
    before = path.stat()
    raw = path.read_bytes()
    after = path.stat()
    fields = ("st_dev", "st_ino", "st_size", "st_mtime_ns", "st_ctime_ns")
    need(all(getattr(before, key) == getattr(after, key) for key in fields),
         "complete stable input read: " + str(path))
    return raw


def write_json(path, value):
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n")
    temporary.replace(path)


def historical_scoped_source_proof(proof):
    original_expected = PINS["reports/scoped_legacy_session_v1/parent2444.hepta"]
    candidate_expected = PINS["reports/scoped_legacy_session_v1/candidate2444.hepta"]
    BASE_PARENT = PINS["reports/public_leaf_canonical_handle_v1/candidate2440.hepta"]
    functions = 2444
    need(proof["source"] == candidate_expected and proof["original_source"] == original_expected
         and proof["base_parent"] == BASE_PARENT,
         "entire frozen scoped2444 ancestry identifies its original and guarded pair")
    need(proof["functions"] == functions == 2444
         and proof["original_parent_functions"] == 2440
         and proof["status"] == "SOURCE_ONLY_SCOPED_SESSION_FAMILIES_DERIVED"
         and proof["schema"] == "heptatorch.scoped-legacy-session.paired-source.v1"
         and proof["profile"] == "scoped_legacy_session_2444"
         and proof["complete_source_ledger"] == PINS["tools/current_runtime/scoped_legacy_session_v1/source-edits.json"]
         and proof["complete_replacement"] == PINS["tools/current_runtime/scoped_legacy_session_v1/gateways.hepta"]
         and proof["changed_scope_functions"] == [
             "cross217220_canonical","cross217220_view_meta","cross217220_attach217",
             "cross217220_create220","cross217220_gradient_canonical"]
         and proof["unchanged_function_count"] == len(proof["complete_unchanged_functions"]) == 2439
         and proof["allowed_committed_families"] == [0,217,220,223]
         and proof["transaction_family_word_offset"] == 4088
         and all(proof[key] is True for key in (
             "whole_forward","whole_position_inverse","whole_global_inverse",
             "complete_gateway_source_inverse","complete_historical_gateway_derivation",
             "legacy_version1_only","explicit_v2_v3_routes_unchanged",
             "all_original_numerical_and_owner_inputs_unchanged","transaction_preflight_restored",
             "successful_effect_commit_and_failure_rollback_preserved"))
         and all(proof[key] is False for key in (
             "Owner_layout_changed","Owner_header_fields_added","function_arity_changed",
             "command_format_or_version_changed","expected_status_or_raw_response_rewritten",
             "compiler_executed","native_executed","Torch_executed","old_qualification_transferred",
             "runtime_qualified","full_pytorch_rewrite_complete")),
         "both complete guarded sources, full prior boundaries, all wrapper inverses and honest exact scope")
    prior = proof["complete_prior_scope_proof"]
    need(prior["schema"] == "heptatorch.scoped-view-positive-depth64.source-admission.v1"
         and prior["status"] == "SOURCE_ONLY_SCOPED_POSITIVE_DEPTH64_DERIVED"
         and prior["original_source"] == BASE_PARENT and prior["source"] == proof["base_candidate"]
         and prior["functions"] == 2440 and prior["unchanged_function_count"] == 2435
         and len(prior["local_edits"]) == len(prior["whole_source_edits"]) == 5
         and len(prior["complete_unchanged_functions"]) == 2435
         and len(prior["complete_scope_dependencies"]) == 225
         and len(prior["complete_reverse_callers"]) == 500
         and all(prior[key] is True for key in ("whole_forward","whole_position_inverse",
             "whole_global_inverse","original_call_graph_unchanged",
             "complete_original3104_inputs_unchanged","old88_parent_depth9_refusals_preserved",
             "original_empty_scoped_view_refusal_preserved","legacy218_depth8_unchanged"))
         and all(prior[key] is False for key in ("Owner_layout_changed","Owner_header_fields_added",
             "function_arity_changed","command_format_or_version_changed","host_response_projection_used",
             "transaction_or_post_sync_changed","compiler_executed","native_executed","Torch_executed",
             "saved_failure_cause_confirmed","previous_qualification_transferred","runtime_qualified",
             "old88_depth9_refusals_apply_to_successor")),
         "every complete original five-literal depth constructor predicate remains required")
    for side, expected in (("parent",original_expected),("candidate",candidate_expected)):
        wrapped = proof["complete_wrap_profiles"][side]
        need(wrapped["current"] == expected and wrapped["functions"] == 2444
             and wrapped["complete_original_functions"] == 2440
             and wrapped["complete_unchanged_functions"] == 2437
             and set(wrapped["complete_original_aliases"]) == {"entry","command","state_header"}
             and set(wrapped["complete_gateways"]) ==
                 {"entry","command","state_header","scope2440_frame_family"}
             and len(wrapped["complete_typed_SSA"]) == 4
             and wrapped["whole_forward"] is wrapped["whole_position_inverse"] is
                 wrapped["whole_global_inverse"] is True
             and wrapped["undeclared_native_dependencies_added"] is False,
             "each original complete source, all three full aliases and all typed guarded entries")
    return proof


def historical_legacy_source_proof(proof):
    original_expected = PINS["reports/legacy_autograd_session_v1/original2483.hepta"]
    need(proof["source"] == BASE_PARENT and proof["original_source"] == original_expected,
         "entire complete2487 base remains the exact original legacy-session derivation")
    need(proof["functions"] == 2487 and proof["unchanged_function_count"] == 2480
         and proof["status"] == "PASS_COMPLETE_LEGACY_SESSION_SOURCE_ONLY"
         and proof["schema"] == "heptatorch.canonical2483.legacy-autograd-session.source-admission.v1"
         and proof["profile"] == "legacy-autograd-session2487-v1"
         and proof["complete_source_ledger"] == PINS["tools/current_runtime/legacy_autograd_session_v1/source-edits.json"]
         and proof["complete_gateways"] == PINS["tools/current_runtime/legacy_autograd_session_v1/gateways.hepta"]
         and len(proof["complete_unchanged_functions"]) == 2480
         and len(proof["complete_original_body_aliases"]) == 3
         and len(proof["typed_gateway_bodies"]) == 4
         and proof["changed_functions"] == ["entry", "command", "state_header"]
         and proof["appended_functions"] == ["legacy2483_frame_family", "legacy2483_previous_entry",
             "legacy2483_previous_command", "legacy2483_previous_state_header"]
         and proof["legacy_version"] == 1 and proof["legacy_selector_offset"] == 4088
         and proof["legacy_committed_values"] == [0, 217, 220]
         and all(proof[key] is True for key in ("full_forward", "full_position_inverse",
             "full_global_inverse", "new_version_and_explicit_mixed_routes_excluded"))
         and all(proof[key] is False for key in ("numeric_and_current_dispatch_bodies_changed",
             "allocator_and_Owner_transaction_bodies_changed", "old_tests_or_expected_errors_changed",
             "original_failure_reclassified", "native_compiler_executed", "native_executed", "Torch_executed",
             "previous_qualification_transferred", "backward422_qualified",
             "current_new_routes_regression_qualified", "public_acceptance_promoted")),
         "both complete sources, all four whole edits/inverses, version boundary and unchanged native contracts")
    leaf = proof["original_canonical_leaf_source_admission"]
    need(leaf["source"] == original_expected and leaf["functions"] == 2483
         and leaf["original_source"] == dict(bytes=7733851,
             sha256="d745b998427b33386b01593388d62e1063370975f150283bf915ff4e4cc85cb0")
         and leaf["unchanged_function_count"] == 2482
         and leaf["status"] == "SOURCE_ONLY_CANONICAL_LEAF_HANDLE_DERIVED"
         and leaf["schema"] == "heptatorch.public-leaf-canonical-handle.source-admission.v1"
         and leaf["profile"] == "public_leaf_canonical_handle_2483"
         and leaf["complete_source_ledger"] == PINS["tools/current_runtime/public_leaf_canonical_handle_v1/source-edits.json"]
         and leaf["complete_replacement"] == PINS["tools/current_runtime/public_leaf_canonical_handle_v1/leaf_enable.hepta"]
         and len(leaf["local_edits"]) == 3 and len(leaf["whole_source_edits"]) == 1
         and len(leaf["complete_unchanged_functions"]) == 2482
         and len(leaf["complete_leaf_dependencies"]) == 28
         and list(leaf["complete_direct_callers"]) == ["u1524_rankn_leaf_command"]
         and all(leaf[key] is True for key in ("whole_forward", "whole_position_inverse",
             "whole_global_inverse", "original_validation_and_requires_grad_write_preserved"))
         and all(leaf[key] is False for key in ("Owner_layout_changed", "Owner_header_fields_added",
             "function_arity_changed", "command_format_or_version_changed", "host_response_projection_used",
             "transaction_or_post_sync_changed", "compiler_executed", "native_executed", "Torch_executed",
             "saved_failure_cause_confirmed", "previous_qualification_transferred", "runtime_qualified")),
         "whole original canonical leaf constructor and every original complete source predicate retained")
    return proof


def historical_complete2487_source_proof(proof):
    original_expected = PINS["reports/scoped_complete2487_v1/parent2487.hepta"]
    candidate_expected = PINS["reports/scoped_complete2487_v1/candidate2487.hepta"]
    candidate = read(ROOT/"reports/scoped_complete2487_v1/candidate2487.hepta")
    archived_parent = read(ROOT/"reports/scoped_complete2487_v1/parent2487.hepta")
    parent = ROOT/"reports/scoped_complete2487_v1/original2487.hepta"
    source,selected,functions = candidate,candidate_expected,2487
    need(identity(candidate) == candidate_expected and identity(archived_parent) == original_expected
         and read(ROOT / "reports/scoped_complete2487_v1/original2487.hepta") == read(parent)
         and identity(read(parent)) == BASE_PARENT and identity(source) == selected
         and proof["source"] == candidate_expected and proof["original_source"] == original_expected
         and proof["base_parent"] == BASE_PARENT and proof["source_sha256"] == candidate_expected["sha256"]
         and proof["functions"] == proof["original_parent_functions"] == functions == 2487
         and proof["status"] == "SOURCE_ONLY_COMPLETE2487_SCOPED_SESSION_FAMILIES_AND_POSITIVE64_DERIVED"
         and proof["schema"] == "heptatorch.scoped-complete2487.paired-source.v1"
         and proof["profile"] == "scoped_complete2487"
         and proof["complete_source_ledger"] == PINS["tools/current_runtime/scoped_complete2487_v1/source-edits.json"]
         and proof["complete_replacement"] == PINS["tools/current_runtime/scoped_complete2487_v1/gateways.hepta"]
         and proof["changed_gateway_functions"] == ["command","state_header","legacy2483_frame_family"]
         and proof["changed_scope_functions"] == [
             "cross217220_canonical","cross217220_view_meta","cross217220_attach217",
             "cross217220_create220","cross217220_gradient_canonical"]
         and proof["unchanged_function_count"] == len(proof["complete_unchanged_functions"]) == 2482
         and set(proof["complete_profiles"]) == {"parent","candidate"}
         and set(proof["complete_typed_SSA"]) == {"parent","candidate"}
         and all(len(proof["complete_typed_SSA"][side]) == 9 for side in ("parent","candidate"))
         and all(proof[key] is True for key in (
             "whole_forward","whole_position_inverse","whole_global_inverse","source_only"))
         and all(proof[key] is False for key in (
             "compiler_executed","native_executed","Torch_executed",
             "old_qualification_transferred","runtime_qualified","full_pytorch_rewrite_complete"))
         and proof["public_qualification"] == "HOLD",
         "both complete2487 sources, unchanged entry aliases, exact three/five function sets and whole inverses")
    historical_scoped_source_proof(proof["complete_prior_scoped2444_source_admission"])
    historical_legacy_source_proof(proof["complete_prior_legacy_source_admission"])
    for relative,fact in proof["complete_support"].items():
        need(relative in PINS and fact == PINS[relative] and identity(read(ROOT/relative)) == fact,
             "every complete historical source-constructor input retains its exact physical pin")
    return proof


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("parent", "compiler", "linker", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--side", choices=("parent", "candidate"), required=True)
    parser.add_argument("--profile", choices=("2492",), required=True)
    args = parser.parse_args()
    original_expected = SOURCES[args.profile]["parent"]
    candidate_expected = SOURCES[args.profile]["candidate"]
    selected = original_expected if args.side == "parent" else candidate_expected
    functions = 2487 if args.side == "parent" else 2492
    profile = PROFILE
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "complete host invocation requires -I -S -B and assertions")
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12),
         "fixed CPython3.12 host")
    output = args.output.absolute()
    need(output == output.resolve() and not output.exists(), "fresh canonical output directory")
    parent, compiler, linker = (path.resolve(strict=True) for path in
                                (args.parent, args.compiler, args.linker))
    output.mkdir(parents=True, exist_ok=False)
    (output / "processes").mkdir()
    (output / "inputs").mkdir()
    inputs, snapshots, processes = {}, {}, []
    report = dict(schema="heptatorch.typed-view-coexistence.cold-build.v1", status="FAIL",
        profile=profile, selected_parent_profile=args.profile, processes=processes,
        compiler_sha256=COMPILER, linker_sha256=LINKER,
        source=selected, original_source=original_expected, candidate_source=candidate_expected,
        side=args.side, functions=functions, parent_functions=2487,
        full_pytorch_rewrite_complete=False, public_qualification="HOLD",
        native_runtime_executed=False, actual_Torch_executed=False,
        historical_runtime_or_objects_reused=False, numerical_qualification_transferred=False)
    report_path = output / "candidate.json"

    def save():
        write_json(report_path, report)

    def bind(path, expected=None):
        raw = read(path)
        fact = identity(raw)
        need(expected is None or fact == expected, "complete input identity: " + str(path))
        need(path not in inputs or inputs[path] == raw, "bound complete input changed")
        inputs[path] = raw
        relative = "inputs/" + fact["sha256"] + ".bin"
        target = output / relative
        if target.exists():
            need(read(target) == raw, "whole duplicate snapshot")
        else:
            target.write_bytes(raw)
            target.chmod(0o400)
        snapshots[str(path)] = dict(path=relative, mode=stat.S_IMODE(path.stat().st_mode), **fact)
        return raw

    def execute(label, argv, timeout):
        destination = output / "processes" / label
        destination.mkdir(exist_ok=False)
        row = dict(label=label, argv=list(map(str, argv)), cwd=str(ROOT),
                   timeout_seconds=timeout, started=False, stdout_EOF=False, stderr_EOF=False)
        processes.append(row)
        save()
        started = time.monotonic_ns()
        process = None
        stdout, stderr = b"", b""
        try:
            process = subprocess.Popen(row["argv"], cwd=ROOT, stdin=subprocess.DEVNULL,
                stdout=subprocess.PIPE, stderr=subprocess.PIPE, start_new_session=True)
            row.update(started=True, pid=process.pid)
            try:
                stdout, stderr = process.communicate(timeout=timeout)
                row["timed_out"] = False
            except subprocess.TimeoutExpired:
                row["timed_out"] = True
                os.killpg(process.pid, signal.SIGKILL)
                stdout, stderr = process.communicate()
            row.update(exit_code=process.returncode, stdout_EOF=True, stderr_EOF=True)
        finally:
            row.update(elapsed_ns=time.monotonic_ns() - started,
                       stdout=identity(stdout), stderr=identity(stderr))
            (destination / "stdout.bin").write_bytes(stdout)
            (destination / "stderr.bin").write_bytes(stderr)
            write_json(destination / "process.json", row)
            save()
        need(row.get("exit_code") == 0 and not row.get("timed_out") and not stderr,
             "complete supervised build stage: " + label)
        print(json.dumps(dict(stage=label, status="PASS_COMPLETE_BUILD_PROCESS",
                              elapsed_ns=row["elapsed_ns"]), sort_keys=True), flush=True)

    try:
        bind(Path(__file__).resolve())
        bind(Path(sys.executable).resolve())
        for relative, expected in PINS.items():
            bind(ROOT / relative, expected)
        bind(parent, PARENT)
        compiler_raw, linker_raw = bind(compiler), bind(linker)
        need(identity(compiler_raw)["sha256"] == COMPILER and identity(linker_raw)["sha256"] == LINKER,
             "same exact native compiler and independent image16 linker")
        common = [sys.executable, "-I", "-S", "-B"]
        execute("compose", [*common, HERE / "compose.py", "--profile", args.profile,
            "--source", parent, "--output", output / "composed"], 600)
        candidate = read(output / "composed/aggregate.hepta")
        archived_parent = read(output / "composed/parent.hepta")
        source_path = output / "composed" / ("parent.hepta" if args.side == "parent" else "aggregate.hepta")
        source = read(source_path)
        proof_raw = read(output / "composed/source-admission.json")
        proof = json.loads(proof_raw)
        need(identity(candidate) == candidate_expected and identity(archived_parent) == original_expected
             and archived_parent == read(parent) and identity(read(parent)) == PARENT
             and identity(source) == selected
             and proof["source"] == candidate_expected and proof["original_source"] == original_expected
             and proof["base_parent"] == BASE_PARENT and proof["source_sha256"] == candidate_expected["sha256"]
             and proof["functions"] == 2492 and proof["original_parent_functions"] == 2487
             and proof["status"] == "SOURCE_ONLY_EXPLICIT_TYPED_VIEW_COEXISTENCE2492_DERIVED"
             and proof["schema"] == "heptatorch.typed-view-coexistence.paired-source.v1"
             and proof["profile"] == "typed_view_coexistence2492"
             and proof["complete_source_ledger"] == PINS["tools/current_runtime/typed_view_coexistence_v1/source-edits.json"]
             and proof["complete_replacement"] == PINS["tools/current_runtime/typed_view_coexistence_v1/gateways.hepta"]
             and proof["complete_protocol"] == PINS["tools/current_runtime/typed_view_coexistence_v1/protocol.json"]
             and proof["activation_record"] == [60028,1,1,225,0,0,0,0]
             and proof["explicit_session_scope"] == "typed-view-coexistence-v1"
             and all(proof[key] is True for key in (
                 "whole_forward","whole_position_inverse","whole_global_inverse","source_only",
                 "activation_frames_are_additional","historical_mixed_Add224_allocation_preserved",
                 "mode225_allocation_is_image_scoped","main2778_is_not_this_source_parent",
                 "complete_original3104_inputs_and_case_program_unchanged",
                 "per_descriptor_metadata_gradient_and_release_bodies_unchanged",
                 "full_original_Owner_step_unchanged","original_stack_limits_preserved"))
             and all(proof[key] is False for key in (
                 "Owner_layout_changed","Owner_header_fields_added","existing_function_arity_changed",
                 "original_command_format_or_version_changed","expected_status_or_raw_response_rewritten",
                 "compiler_executed","native_executed","Torch_executed","old_qualification_transferred",
                 "runtime_qualified","native_stack_and_Owner_rollback_qualified","full_pytorch_rewrite_complete"))
             and proof["public_qualification"] == "HOLD",
             "both complete parent2487 and explicit2492 sources, exact activation and whole original contracts")
        derivation = proof["complete_source_derivation"]
        need(derivation["original"] == original_expected and derivation["current"] == candidate_expected
             and derivation["functions"] == 2492 and derivation["original_functions"] == 2487
             and derivation["changed_functions"] == ["entry","command","state_header"]
             and derivation["appended_functions"] == ["coexist60028_fresh","coexist60028_record",
                 "coexist60028_frame_scope","coexist60028_command","coexist60028_emit_response"]
             and derivation["complete_unchanged_functions"] ==
                 len(derivation["complete_unchanged_body_identities"]) == 2484
             and set(derivation["complete_original_aliases"]) == {
                 "legacy2483_previous_entry","legacy2483_previous_command","legacy2483_previous_state_header"}
             and len(proof["complete_typed_SSA"]) == len(derivation["complete_typed_SSA"]) == 8
             and proof["complete_typed_SSA"] == derivation["complete_typed_SSA"]
             and all(derivation[key] is True for key in
                 ("whole_forward","whole_position_inverse","whole_global_inverse","every_original_signature_unchanged"))
             and derivation["nested_wrapper_added"] is False,
             "all2484 full original bodies, all three aliases and eight complete typed source graphs")
        historical_complete2487_source_proof(proof["complete_prior_scoped2487_source_admission"])
        for relative, fact in proof["complete_support"].items():
            need(relative in PINS and fact == PINS[relative]
                 and identity(read(ROOT / relative)) == fact,
                 "every entire source-constructor dependency is a fixed whole cold input")
        for name in ("compose.py","source-edits.json","gateways.hepta","protocol.json"):
            relative = "tools/current_runtime/typed_view_coexistence_v1/" + name
            need(proof["producer"][name] == PINS[relative]
                 and read(output / "composed/producer" / name) == read(ROOT / relative),
                 "every complete actual explicit2492 source producer retained without substitution")
        execute("partition", [*common,
            ROOT / "tools/current_runtime/integrated_is_set_to1317_v1/partition_portable.py",
            "--runtime", source_path,
            "--rng", ROOT / "tools/current_runtime/integrated_is_set_to1317_v1/rng03.hepta",
            "--owners", ROOT / "tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta",
            "--name", profile, "--prefix", PREFIX, "--output", output / "source"], 600)
        manifest_raw = read(output / "source/manifest.json")
        manifest = json.loads(manifest_raw)
        need(len(manifest["units"]) == 44 and manifest["runtime"]["sha256"] == selected["sha256"],
             "all44 complete independently compiled source units")
        cold, objects, images = [], [], []
        for label in ("cold-a", "cold-b"):
            execute(label, [*common, ROOT / "tools/current_runtime/linker_image16_v1/portable.py",
                "--manifest", output / "source/manifest.json", "--source-root", output / "source",
                "--compiler", compiler, "--linker", linker, "--output", output / label], 7200)
            raw = read(output / label / "build.json")
            actual = json.loads(raw)
            need(actual["schema"] == "heptatorch.complete-runtime-build.v1"
                 and actual["status"] == "PASS_NATIVE_BUILD_ONLY"
                 and actual["all_inputs_unchanged"] is True
                 and actual["objects_reused"] is False
                 and actual["result_executable_executed"] is False
                 and actual["functions"] == functions and actual["units_planned"] == 44
                 and actual["source_sha256"] == selected["sha256"]
                 and actual["compiler_sha256"] == COMPILER and actual["linker_sha256"] == LINKER
                 and actual["link_exit"] == 0 and len(actual["units"]) == 44
                 and len(actual["processes"]) == 45
                 and all(row["exit_code"] == 0 and row["stdout_EOF"] is True
                         and row["stderr_EOF"] is True and row["stderr_bytes"] == 0
                         and not row.get("timed_out", False) for row in actual["processes"]),
                 "all44 complete cold compiles plus native link preserve every original process gate")
            image = read(output / label / "heptatorch")
            need(identity(image) == dict(bytes=actual["native_bytes"], sha256=actual["native_sha256"])
                 and stat.S_IMODE((output / label / "heptatorch").stat().st_mode) == 0o500,
                 "actual entire native image and original executable mode")
            complete_objects = []
            for entry, unit in zip(manifest["units"], actual["units"]):
                raw_source = read(output / "source" / entry["path"])
                obj = read(output / label / (entry["name"] + ".o"))
                need(entry["name"] == unit["name"] and identity(raw_source)["sha256"] ==
                     entry["sha256"] == unit["source_sha256"]
                     and identity(obj) == dict(bytes=unit["object_bytes"], sha256=unit["object_sha256"]),
                     "every actual complete source and native object")
                complete_objects.append(obj)
            objects.append(complete_objects)
            images.append(image)
            cold.append(actual)
            report.setdefault("cold_builds", []).append(dict(label=label, report=identity(raw),
                source_sha256=actual["source_sha256"], native=identity(image),
                units=actual["units"], stack=actual["stack"], limits=actual["limits"]))
            save()
        need(objects[0] == objects[1] and images[0] == images[1]
             and cold[0]["units"] == cold[1]["units"] and cold[0]["stack"] == cold[1]["stack"]
             and cold[0]["limits"] == cold[1]["limits"],
             "all44 whole objects, both whole native images and complete stack records reproduce")
        need(read(output / "source/manifest.json") == manifest_raw
             and read(output / "composed/source-admission.json") == proof_raw
             and read(source_path) == source
             and read(output / "composed/aggregate.hepta") == candidate
             and read(output / "composed/parent.hepta") == archived_parent,
             "complete source and admission outputs unchanged after both cold builds")
        for path, raw in inputs.items():
            need(read(path) == raw and read(output / snapshots[str(path)]["path"]) == raw,
                 "every whole input and snapshot unchanged")
        report.update(status="PASS_COMPLETE_EXPLICIT2492_SIDE_TWO_COLD_BUILDS_ONLY",
            all_inputs_unchanged=True, complete_inputs=snapshots, complete_source_admission=identity(proof_raw),
            manifest=identity(manifest_raw), native=identity(images[0]), complete_object_count=44,
            complete_objects_and_native_reproduced=True, native_tool_processes=90,
            complete_original_portable_source_object_stack_and_process_predicates_executed=True,
            selected_source_path=str(source_path), complete_source_proof=proof,
            saved_failure_cause_confirmed=False, runtime_qualified=False)
    except BaseException:
        report["traceback"] = traceback.format_exc()
        raise
    finally:
        report["complete_inputs"] = snapshots
        save()
    print(json.dumps({key: report[key] for key in
        ("status", "functions", "native", "complete_object_count", "native_tool_processes",
         "side", "runtime_qualified", "public_qualification")}, sort_keys=True))


if __name__ == "__main__":
    main()
