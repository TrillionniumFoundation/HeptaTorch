#!/usr/bin/env python3
"""Independently check complete typed-successor source structure; functional qualification remains HOLD."""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat
import tempfile
import types


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
NAMESPACE = "tools/current_runtime/scoped_main_typed_triangle_v1/"
PARENT_NAMESPACE = "tools/current_runtime/scoped_common2778_coexist225_v1/"
HEADER = b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
SOURCE_CONTRACT_SCHEMA = "heptatorch.scoped-main-typed-triangle.source-structure-contract.v1"
CONSTRUCTOR_PROVENANCE_SCHEMA = "heptatorch.scoped-main-typed-triangle.complete-helper-provenance.v1"
SOURCE_TRANSACTIONS = 15
PARENT_NAMES = [
    ".github/workflows/hia-scoped-main2809-source.yml",
    ".github/workflows/hia-scoped-main2817-source.yml",
    "compatibility/rankn-extension-protocols.json",
    "reports/cross_family_add_v2/README.md",
    "reports/f32_factory_explicit_modes_v1/original2440.hepta",
    "reports/legacy_autograd_session_v1/original2483.hepta",
    "reports/public_leaf_canonical_handle_v1/candidate2440.hepta",
    "reports/scoped_common2778_source_recovery_v1/actual50006093153/common2778.hepta",
    "reports/scoped_common2778_source_recovery_v1/actual50006093153/root-complete-source-readback.json",
    "reports/scoped_common2778_union_v1/root-conditional-gradient-source-review.json",
    "reports/scoped_complete2487_v1/candidate2487.hepta",
    "reports/scoped_complete2487_v1/original2487.hepta",
    "tests/unified_autograd_isolation_v1/run.py",
    "tools/current_runtime/cross_family_add_v1/compose.py",
    "tools/current_runtime/cross_family_add_v1/contracts.py",
    "tools/current_runtime/cross_family_add_v1/emit.py",
    "tools/current_runtime/cross_family_add_v2/build.py",
    "tools/current_runtime/cross_family_add_v2/compose.py",
    "tools/current_runtime/cross_family_contract_v1/compose.py",
    "tools/current_runtime/cross_family_views_v1/compose.py",
    "tools/current_runtime/cross_family_views_v1/emit.py",
    "tools/current_runtime/cross_family_views_v2/compose.py",
    "tools/current_runtime/cross_family_views_v3/compose.py",
    "tools/current_runtime/integrated_is_set_to1317_v1/build_portable.py",
    "tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta",
    "tools/current_runtime/integrated_is_set_to1317_v1/partition_portable.py",
    "tools/current_runtime/integrated_is_set_to1317_v1/rng03.hepta",
    "tools/current_runtime/legacy_autograd_session_v1/compose.py",
    "tools/current_runtime/legacy_autograd_session_v1/gateways.hepta",
    "tools/current_runtime/legacy_autograd_session_v1/source-edits.json",
    "tools/current_runtime/public_leaf_canonical_handle_v1/compose.py",
    "tools/current_runtime/public_leaf_canonical_handle_v1/leaf_enable.hepta",
    "tools/current_runtime/public_leaf_canonical_handle_v1/source-edits.json",
    "tools/current_runtime/scoped_common2778_coexist225_v1/README.md",
    "tools/current_runtime/scoped_common2778_coexist225_v1/check.py",
    "tools/current_runtime/scoped_common2778_coexist225_v1/checker-edits.json",
    "tools/current_runtime/scoped_common2778_coexist225_v1/compose.py",
    "tools/current_runtime/scoped_common2778_coexist225_v1/constructor-edits.json",
    "tools/current_runtime/scoped_common2778_coexist225_v1/contract.json",
    "tools/current_runtime/scoped_common2778_coexist225_v1/descriptor-closure.json",
    "tools/current_runtime/scoped_common2778_coexist225_v1/descriptor-model.json",
    "tools/current_runtime/scoped_common2778_coexist225_v1/legacy-release-model.json",
    "tools/current_runtime/scoped_common2778_coexist225_v1/patches.hepta",
    "tools/current_runtime/scoped_common2778_coexist225_v1/release-model.json",
    "tools/current_runtime/scoped_common2778_coexist225_v1/routing-model.json",
    "tools/current_runtime/scoped_common2778_coexist225_v1/source-edits.json",
    "tools/current_runtime/scoped_common2778_coexist225_v1/source-model-state.json",
    "tools/current_runtime/scoped_common2778_coexist225_v1/source-workflow-edits.json",
    "tools/current_runtime/scoped_common2778_union_v1/README.md",
    "tools/current_runtime/scoped_common2778_union_v1/check.py",
    "tools/current_runtime/scoped_common2778_union_v1/compose.py",
    "tools/current_runtime/scoped_common2778_union_v1/constructor-edits.json",
    "tools/current_runtime/scoped_common2778_union_v1/contract.json",
    "tools/current_runtime/scoped_common2778_union_v1/model.py",
    "tools/current_runtime/scoped_common2778_union_v1/patches.hepta",
    "tools/current_runtime/scoped_common2778_union_v1/source-edits.json",
    "tools/current_runtime/scoped_complete2487_v1/compose.py",
    "tools/current_runtime/scoped_complete2487_v1/gateways.hepta",
    "tools/current_runtime/scoped_complete2487_v1/source-edits.json",
    "tools/current_runtime/scoped_legacy_session_v1/compose.py",
    "tools/current_runtime/scoped_legacy_session_v1/gateways.hepta",
    "tools/current_runtime/scoped_legacy_session_v1/source-edits.json",
    "tools/current_runtime/scoped_view_positive_depth64_v1/compose.py",
    "tools/current_runtime/scoped_view_positive_depth64_v1/patches.hepta",
    "tools/current_runtime/scoped_view_positive_depth64_v1/source-edits.json",
    "tools/current_runtime/typed_view_coexistence_v1/compose.py",
    "tools/current_runtime/typed_view_coexistence_v1/constructor-edits.json",
    "tools/current_runtime/typed_view_coexistence_v1/gateways.hepta",
    "tools/current_runtime/typed_view_coexistence_v1/protocol.json",
    "tools/current_runtime/typed_view_coexistence_v1/source-edits.json",
    "tools/current_runtime/unified_autograd_v1/gateways.hepta"
]
LOCAL_NAMES = [
    "constructor-provenance.json",
    "source-contract.json",
    "source-edits.json"
]
PARTITION_HELPER_EDITS = [
    [
        "parsed[\"functions\"] == 2817",
        "parsed[\"functions\"] == CONFIG[\"functions\"]"
    ],
    [
        "\"only the exact2817 main-aware mode225 candidate\"",
        "\"only the exact fixed typed successor candidate\""
    ],
    [
        "name=\"scoped-common2778-coexist225-source-only\",",
        "name=CONFIG[\"partition_name\"],"
    ],
    [
        "prefix=\"scoped-common2778-coexist225-source-\"",
        "prefix=\"scoped-main-typed-triangle-source-\""
    ],
    [
        "len(checked) == len(units) == 54",
        "len(checked) == len(units) == CONFIG[\"expected_units\"]"
    ],
    [
        "\"the complete unchanged original source checker and exactly54 actual source units\"",
        "\"the complete unchanged original source checker and exact actual source unit census\""
    ],
    [
        "units=records,total_units=54,",
        "units=records,total_units=CONFIG[\"expected_units\"],"
    ]
]
PINS = {
    "tools/current_runtime/legacy_autograd_session_v1/compose.py": {
        "bytes": 22562,
        "sha256": "43c8f3734c1ca9e74fa6bce63443628b96c3b11b67842fa44aaaf5120903323c"
    },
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
    "tools/current_runtime/scoped_complete2487_v1/compose.py": {
        "bytes": 34058,
        "sha256": "da10159e9583b0c8bd7af2801552592d1b897f103a0d4964f6dd2f56f1d87e29"
    },
    "tools/current_runtime/scoped_complete2487_v1/source-edits.json": {
        "bytes": 2014486,
        "sha256": "eb4b66b512b110e6bedef3e377d890d3df40ce662bad2ce5827c1e90dd4eece5"
    },
    "reports/scoped_common2778_source_recovery_v1/actual50006093153/root-complete-source-readback.json": {
        "bytes": 717710,
        "sha256": "bca4657367ae75fdda67f6ad0665cff53304a5f3a4a34713f83a033acb827f08"
    },
    "tools/current_runtime/scoped_common2778_union_v1/patches.hepta": {
        "bytes": 122617,
        "sha256": "c39c70a63ba7550e2dffe0ddc1296a47e4f4773c69a5acbc543c69629f7f1930"
    },
    "tools/current_runtime/scoped_common2778_union_v1/source-edits.json": {
        "bytes": 1339928,
        "sha256": "ddbea7c58373bfec3eb6bd401cce1b71cc0dbc5f3394c7d812e7572db00a0170"
    },
    "tools/current_runtime/scoped_common2778_union_v1/compose.py": {
        "bytes": 39301,
        "sha256": "0a4ee524825176f4f08229181989be093e8ac4346efe75d944410d600edd178f"
    },
    "tools/current_runtime/scoped_common2778_union_v1/constructor-edits.json": {
        "bytes": 70961,
        "sha256": "2ea3fa0ca950c97396f4ae24459c14d2d9db631ceb3a828245853a135b2ac4fe"
    },
    "tools/current_runtime/scoped_common2778_union_v1/model.py": {
        "bytes": 13691,
        "sha256": "a5dcf4c0dcd593fb7fdf7f67c8aca64547befc3c3d327e0376f7c9c2d87b5fbd"
    },
    "tools/current_runtime/scoped_common2778_union_v1/contract.json": {
        "bytes": 7745,
        "sha256": "9d84e34f20d2067fc9f1c8d5e4ced1e60b3bbec33cbe82acb13ffe23c38207a6"
    },
    "tools/current_runtime/scoped_common2778_union_v1/README.md": {
        "bytes": 6239,
        "sha256": "a6dabeac19d73a762779b1900cc265ffcdfcca4736d79ed91a41dc70fd500529"
    },
    "reports/scoped_common2778_union_v1/root-conditional-gradient-source-review.json": {
        "bytes": 252815,
        "sha256": "6e735bba00b483b6a86343068484b475c85aeaba9bc2952ff4ce3a3245e47907"
    },
    "tools/current_runtime/scoped_common2778_union_v1/check.py": {
        "bytes": 21211,
        "sha256": "d81d88f590226dac315a844289da87aa44983f8d771c04928b5079b261d658c4"
    },
    "tools/current_runtime/legacy_autograd_session_v1/source-edits.json": {
        "bytes": 96416,
        "sha256": "16ceac2c37761447d4c440993d7f1f7000c07db6f39eb5c0dbb146c33bdf6e7e"
    },
    "tools/current_runtime/legacy_autograd_session_v1/gateways.hepta": {
        "bytes": 9050,
        "sha256": "ae4085b805973cba1a0335d976f2be50a7c5c0d6f1322ef7f247911206ed8674"
    },
    "tools/current_runtime/unified_autograd_v1/gateways.hepta": {
        "bytes": 20427,
        "sha256": "e6e679044d2f123cb79e68c9e3e7a94c02828e71f4262f27a0ca4852333d540c"
    },
    "tests/unified_autograd_isolation_v1/run.py": {
        "bytes": 25073,
        "sha256": "e88ae70119673dafd05104bedd28f5459cd4028ed8e3903a1010bc4f40dc2d12"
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
    "reports/legacy_autograd_session_v1/original2483.hepta": {
        "bytes": 7734059,
        "sha256": "43783e6332706cbf05d57f882d552b915d7a479070c93e752041e019709b7284"
    },
    "reports/f32_factory_explicit_modes_v1/original2440.hepta": {
        "bytes": 7567571,
        "sha256": "c335cab06305999c256f3dc69bb75bcdb61d8e4cceaf84765aa754a4e7f7fc9e"
    },
    "reports/public_leaf_canonical_handle_v1/candidate2440.hepta": {
        "bytes": 7567779,
        "sha256": "56eb22d233e4d5da359a7fc218612d0d2d5c78284f4026f5c62b6185897c497e"
    },
    "tools/current_runtime/scoped_complete2487_v1/gateways.hepta": {
        "bytes": 9878,
        "sha256": "b057a2e3f440bad939bc90022da8a738b8169c43eec13f9ead5668bd7eeb7861"
    },
    "reports/scoped_complete2487_v1/original2487.hepta": {
        "bytes": 7743169,
        "sha256": "2bd388dfd441f404dcd34a5dee007242d2fb6b3c1f6417032a39d6c407b35552"
    },
    "reports/scoped_complete2487_v1/candidate2487.hepta": {
        "bytes": 7744000,
        "sha256": "b6543b6043f44b97b71e84083157fb29efaece0cbc5125161828adf0442ff304"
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
        "bytes": 35502,
        "sha256": "1eab15ba33f4a30cc92b654d9aa233c7ec293c6a013c6a6a3c05e869fd05c949"
    },
    "tools/current_runtime/typed_view_coexistence_v1/source-edits.json": {
        "bytes": 2642090,
        "sha256": "2319b8f4b99217ec744ef72d0b89c34cf7b860f90e33d7601fdd650c140b7498"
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
        "bytes": 102665,
        "sha256": "5b96013a6a866e06058d6f694c0ae22daa1e48b694e289bdf3675559beca228a"
    },
    "tools/current_runtime/scoped_common2778_coexist225_v1/README.md": {
        "bytes": 7923,
        "sha256": "d77ba3a03fbbb7a9237374e6fd2d87f5559a50581e5bd086b6049506b916a0d0"
    },
    "tools/current_runtime/scoped_common2778_coexist225_v1/compose.py": {
        "bytes": 49216,
        "sha256": "c9af34e3ed4ddba93704f1d35cc44196c084485699646b736e3f01b3a829b2cb"
    },
    "tools/current_runtime/scoped_common2778_coexist225_v1/constructor-edits.json": {
        "bytes": 138493,
        "sha256": "fbe042cbc0ecfed7c0f5f5ded7f76f4ea0ee32b59051889ecd70ce83d4dd523b"
    },
    "tools/current_runtime/scoped_common2778_coexist225_v1/contract.json": {
        "bytes": 6965,
        "sha256": "2dca6a48d4c31bba7cefb7fb75ed328aa8ea4fb952273765fd26c98574ae051f"
    },
    "tools/current_runtime/scoped_common2778_coexist225_v1/descriptor-closure.json": {
        "bytes": 2406680,
        "sha256": "2133e2198be632ec3e20a90aa2ecdb56c07e2a41d309da7cd8ce30d9b28c7888"
    },
    "tools/current_runtime/scoped_common2778_coexist225_v1/descriptor-model.json": {
        "bytes": 210770,
        "sha256": "a9176d0dcb4550a8ee8d26c8499c5d45ea66822d4a24bb03c242099030cee1ea"
    },
    "tools/current_runtime/scoped_common2778_coexist225_v1/legacy-release-model.json": {
        "bytes": 24238,
        "sha256": "0c77ce979058da1a09d98c909d28675d90f50f1b8e96237de8597f8f6e006acb"
    },
    "tools/current_runtime/scoped_common2778_coexist225_v1/patches.hepta": {
        "bytes": 83416,
        "sha256": "d2520b82721df4744dff549a22ff65fd9495627677c04dfdd765198697342547"
    },
    "tools/current_runtime/scoped_common2778_coexist225_v1/release-model.json": {
        "bytes": 1535373,
        "sha256": "d5521b2175425609ff9f62b49c75b3734a5ed87e356727e2425084363ed3ea3f"
    },
    "tools/current_runtime/scoped_common2778_coexist225_v1/routing-model.json": {
        "bytes": 58237,
        "sha256": "21f3afae693aafae0523bc4f05dd2483adf2c0c16c82517462c8d3d397d95b03"
    },
    "tools/current_runtime/scoped_common2778_coexist225_v1/source-edits.json": {
        "bytes": 1210759,
        "sha256": "117f885c61695e082c8a8b8e39fb7ab0fa6f2b551c481b14008e671ee69c9e17"
    },
    "tools/current_runtime/scoped_common2778_coexist225_v1/source-model-state.json": {
        "bytes": 4903230,
        "sha256": "73967dd17210c0be1713bbd231c577df0c3ce6c09fbe5b38d7be00383bf83855"
    },
    "tools/current_runtime/scoped_common2778_coexist225_v1/check.py": {
        "bytes": 40766,
        "sha256": "7a3bf74d1b8aeb5187cbb44aab324deafa5343d72124b9053a439370d5f02852"
    },
    "tools/current_runtime/scoped_common2778_coexist225_v1/checker-edits.json": {
        "bytes": 107524,
        "sha256": "c564476ccbcdc251614b18386ccaac2dc5c763220baa5a5ca0061a9a015406f3"
    },
    "reports/scoped_common2778_source_recovery_v1/actual50006093153/common2778.hepta": {
        "bytes": 9123451,
        "sha256": "c29ae1b2d817800d2ee8c29bdff5ddc31b60af9ae04fdc9e7e81fcb51f9818fd"
    },
    ".github/workflows/hia-scoped-main2809-source.yml": {
        "bytes": 17281,
        "sha256": "7a474f262e780568290e36d4743317e62994daa2907150d77b03c9725974488b"
    },
    ".github/workflows/hia-scoped-main2817-source.yml": {
        "bytes": 38262,
        "sha256": "5926eeaa77b574d516d5b438145e9a8ac8729ff0d3d309cdbef210365efad65b"
    },
    "tools/current_runtime/scoped_common2778_coexist225_v1/source-workflow-edits.json": {
        "bytes": 86348,
        "sha256": "2f0302cfae89a64a5d42bf2dd76eda4195cc5bf8e4209e56eb7d04c29e9b1551"
    },
    "tools/current_runtime/scoped_main_typed_triangle_v1/source-contract.json": {
        "bytes": 17159,
        "sha256": "4a16c4869bb64f70054c8716579f8016ad394dda9a267cde90d45f9d7f8ce847"
    },
    "tools/current_runtime/scoped_main_typed_triangle_v1/source-edits.json": {
        "bytes": 1159876,
        "sha256": "a101c8c2ddb08062ac91eedcc9cec5557e2b679710924ccc8bdfaf35ab693b2b"
    },
    "tools/current_runtime/scoped_main_typed_triangle_v1/constructor-provenance.json": {
        "bytes": 35824,
        "sha256": "9cdeb79934f0d7af94bc35a0b656feacf414184fb61b56e697c7f729096b3909"
    },
    "tools/current_runtime/scoped_main_typed_triangle_v1/compose.py": {
        "bytes": 34911,
        "sha256": "d0ebf3d0dec8b46de4418c7b006ce67641e304b5caeeaac3030d89325f001a1a"
    }
}

def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def identity(raw):
    need(type(raw) is bytes, "complete ordinary bytes")
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def same(raw, pin):
    need(identity(raw) == {key:pin[key] for key in ("bytes", "sha256")},
         "complete exact source bytes and digest")


def read(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and not path.is_symlink(), "regular physical source")
    raw = path.read_bytes()
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_size", "st_mode", "st_mtime_ns", "st_ctime_ns")
    need(all(getattr(before, field) == getattr(after, field) for field in fields)
         and len(raw) == before.st_size, "whole stable physical source")
    return raw


def load(path, raw, name):
    specification = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(specification)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    need(read(path) == raw, "complete loaded module source remains fixed")
    return module


def code_value(code):
    fields = ("co_argcount", "co_posonlyargcount", "co_kwonlyargcount", "co_nlocals",
              "co_stacksize", "co_flags", "co_code", "co_names", "co_varnames",
              "co_filename", "co_name", "co_qualname", "co_firstlineno", "co_linetable",
              "co_exceptiontable", "co_freevars", "co_cellvars")
    return (tuple(getattr(code, name) for name in fields),
            tuple(code_value(value) if isinstance(value, types.CodeType) else value
                  for value in code.co_consts))


def actual_code(module, path, raw):
    compiled = compile(raw, str(path), "exec", dont_inherit=True, optimize=0)
    expected = {}
    def collect(code):
        if code.co_name != "<module>":
            key = (code.co_qualname, code.co_firstlineno, code.co_name)
            expected.setdefault(key, []).append(code_value(code))
        for value in code.co_consts:
            if isinstance(value, types.CodeType):
                collect(value)
    collect(compiled)
    observed = {}
    for name, value in vars(module).items():
        if isinstance(value, types.FunctionType) and value.__module__ == module.__name__:
            observed[name] = value.__code__
        elif isinstance(value, type) and value.__module__ == module.__name__:
            for method_name, method in vars(value).items():
                if isinstance(method, (staticmethod, classmethod)):
                    method = method.__func__
                if isinstance(method, types.FunctionType):
                    observed[name+"."+method_name] = method.__code__
    tree = ast.parse(raw, filename=str(path))
    declared = []
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            declared.append(node.name)
        elif isinstance(node, ast.ClassDef):
            declared.extend(node.name+"."+method.name for method in node.body
                            if isinstance(method, (ast.FunctionDef, ast.AsyncFunctionDef)))
    need(set(observed) == set(declared), "every actual complete module/class function is accounted")
    for code in observed.values():
        key = (code.co_qualname, code.co_firstlineno, code.co_name)
        need(code_value(code) in expected.get(key, []),
             "entire actual CodeType including every nested code object equals complete physical source")
    return dict(path=str(path), source=identity(raw), actual_functions=sorted(observed),
                every_complete_actual_code_object_equal=True)


def python_source(raw, path):
    tree = ast.parse(raw, filename=str(path))
    calls = [node for node in ast.walk(tree) if isinstance(node, ast.Call)
             and isinstance(node.func, ast.Name) and node.func.id == "need"]
    need(all(len(node.args) == 2 and not node.keywords for node in calls),
         "every actual source need call has both arguments")
    return dict(path=str(path), source=identity(raw), need_calls=len(calls),
                all_need_calls_have_two_arguments=True,
                complete_top_level_definitions=[node.name for node in tree.body
                    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))])


def constructor_provenance(producer, snapshots):
    document = json.loads(snapshots[NAMESPACE+"constructor-provenance.json"])
    need(document["schema"] == CONSTRUCTOR_PROVENANCE_SCHEMA
         and document["original_path"] == PARENT_NAMESPACE+"compose.py",
         "the complete fixed original constructor helper provenance")
    original, current = snapshots[PARENT_NAMESPACE+"compose.py"], snapshots[NAMESPACE+"compose.py"]
    same(original, document["original_file"])
    def definitions(raw):
        lines, result = raw.splitlines(keepends=True), {}
        def visit(node, parents):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                parents = parents+(node.name,)
                name = ".".join(parents)
                need(name not in result, "one full actual lexical Python definition")
                first = min([node.lineno]+[value.lineno for value in node.decorator_list])-1
                result[name] = b"".join(lines[first:node.end_lineno])
            for child in ast.iter_child_nodes(node):
                visit(child, parents)
        visit(ast.parse(raw), ())
        return result
    before, after = definitions(original), definitions(current)
    protected = {"need", "identity", "same", "positions", "rewrite", "load", "source_graph"}
    need(set(document["helpers"]) == protected|{"typed_scope", "partition_source"},
         "all and only the nine entire original constructor helper records")
    helper_rows = {}
    for name, row in document["helpers"].items():
        need(name in before and name in after
             and before[name] == row["original_body"].encode("ascii")
             and after[name] == row["current_body"].encode("ascii"),
             "every entire physical helper body and exact AST extent: "+name)
        same(before[name], row["original"])
        same(after[name], row["current"])
        need(row["complete_body_unchanged"] is (before[name] == after[name]),
             "every exact helper preservation flag")
        helper_rows[name] = dict(original=identity(before[name]),current=identity(after[name]),
                                 complete_body_unchanged=before[name] == after[name])
    need(all(before[name] == after[name] for name in protected),
         "all seven complete original constructor helpers are byte-identical")
    old_rule = b'b"int.sub.wrap", b"int.div.checked", b"int.mul.checked")'
    new_rule = b'b"int.sub.wrap", b"int.div.checked", b"int.mul.checked", b"int.rem.checked")'
    rule = document["typed_rule_extension"]
    need(before["typed_scope"].count(old_rule) == 1
         and before["typed_scope"].replace(old_rule, new_rule) == after["typed_scope"]
         and rule["before"].encode("ascii") == old_rule and rule["after"].encode("ascii") == new_rule
         and rule["only_one_exact_opcode_added"] is True
         and rule["all_original_type_arity_attribute_and_reachability_predicates_retained"] is True,
         "the whole original strict SSA checker adds only the one exact int.rem.checked operation")
    partition = before["partition_source"]
    for previous, replacement in PARTITION_HELPER_EDITS:
        previous, replacement = previous.encode("ascii"), replacement.encode("ascii")
        need(partition.count(previous) == 1, "one complete original partition adaptation interval")
        partition = partition.replace(previous, replacement)
    need(partition == after["partition_source"]
         and document["partition_changes_only_fixed_candidate_and_namespace"] is True
         and document["all_original_group_and_tool_limits_retained"] is True
         and document["Python_executed"] is False and document["native_executed"] is False,
         "the entire original partition body changes only fixed candidate fields and namespace")
    producer_projection = dict(ledger=identity(snapshots[NAMESPACE+"constructor-provenance.json"]),
        original_file=identity(original),complete_helpers=helper_rows,
        actual_complete_physical_helper_bodies_checked=True)
    return dict(original=identity(original),current=identity(current),
        complete_before_definitions={name:identity(raw) for name, raw in before.items()},
        complete_after_definitions={name:identity(raw) for name, raw in after.items()},
        complete_helper_records=helper_rows,
        exact_producer_provenance_projection=producer_projection,
        exact_single_opcode_extension="int.rem.checked",
        complete_partition_adaptation_intervals=len(PARTITION_HELPER_EDITS),
        all_original_source_limits_retained=True,
        compiler_executed=False,native_executed=False)


def independent_rewrite(original, row):
    same(original, row["original"])
    current = original
    stages = []
    def locate(raw, token):
        need(type(token) is bytes and token, "complete nonempty independent source token")
        result, start = [], 0
        while True:
            at = raw.find(token, start)
            if at < 0:
                return result
            result.append(at)
            start = at + 1
    for index, edit in enumerate(row["edits"]):
        before, after = edit["before"].encode("ascii"), edit["after"].encode("ascii")
        need(before and after and type(edit["count"]) is int and edit["count"] > 0,
             "complete positive whole-source transaction")
        same(current, edit["input"])
        if "complete_before" in edit:
            same(before, edit["complete_before"])
        if "complete_after" in edit:
            same(after, edit["complete_after"])
        places = locate(current, before)
        need(places == edit["positions"] and len(places) == edit["count"],
             "independent complete source occurrence census and every forward offset")
        pieces, end = [], 0
        for at in places:
            need(type(at) is int and at >= end and current[at:at+len(before)] == before,
                 "independent disjoint full forward interval")
            pieces.extend((current[end:at], after))
            end = at + len(before)
        pieces.append(current[end:])
        positioned = b"".join(pieces)
        need(positioned == current.replace(before, after),
             "independent complete positioned and global forward bytes agree")
        same(positioned, edit["output"])
        inverse_places = locate(positioned, after)
        shifted = [at+i*(len(after)-len(before)) for i, at in enumerate(places)]
        need(inverse_places == shifted and len(inverse_places) == edit["count"],
             "all independent inverse positions are exactly the forward shifted positions")
        if "inverse_positions" in edit:
            need(inverse_places == edit["inverse_positions"], "every declared inverse offset")
        stages.append(dict(index=index, name=edit["name"], count=edit["count"],
            input=identity(current), output=identity(positioned),
            before=identity(before), after=identity(after),
            positions=places, inverse_positions=inverse_places))
        current = positioned
    same(current, row["current"])
    global_inverse, positioned_inverse = current, current
    for edit in reversed(row["edits"]):
        before, after = edit["before"].encode("ascii"), edit["after"].encode("ascii")
        same(global_inverse, edit["output"])
        same(positioned_inverse, edit["output"])
        places = locate(positioned_inverse, after)
        shifted = [at+i*(len(after)-len(before)) for i, at in enumerate(edit["positions"])]
        need(places == shifted and len(places) == edit["count"]
             and locate(global_inverse, after) == places,
             "all complete reverse occurrences in both independent inverse algorithms")
        for at in reversed(places):
            need(positioned_inverse[at:at+len(after)] == after,
                 "every entire positioned inverse interval")
            positioned_inverse = positioned_inverse[:at]+before+positioned_inverse[at+len(after):]
        global_inverse = global_inverse.replace(after, before)
        need(global_inverse == positioned_inverse
             and locate(positioned_inverse, before) == edit["positions"],
             "every full inverse stage and restored original position agrees")
        same(positioned_inverse, edit["input"])
    need(global_inverse == positioned_inverse == original,
         "both independent full inverses restore every original source byte")
    return current, dict(original=identity(original), current=identity(current),
        edits=len(row["edits"]), positions=sum(edit["count"] for edit in row["edits"]),
        complete_stages=stages, whole_forward=True,
        whole_position_inverse=True, whole_global_inverse=True)


def independent_typed_scope(all_bodies, names, legacy):
    FUNCTION, CALL, parameters = legacy.FUNCTION, legacy.CALL, legacy.parameters
    signatures = {}
    for name, raw in all_bodies.items():
        match = FUNCTION.fullmatch(raw)
        need(match is not None and match[1].decode() == name, "complete local function signature")
        signatures[name.encode()] = ([part[1] for part in parameters(match[2])],
                                    match[3].split(b","), match[4])
    integer = lambda value: re.fullmatch(rb"(?:u(?:8|16|32|64)|i(?:8|16|32|64)|usize|isize)", value) is not None
    proofs = []
    for name in names:
        raw = all_bodies[name]
        wanted_args, wanted_result, entry = signatures[name.encode()]
        blocks, defined = {}, set()
        for match in re.finditer(rb"^block (\w+)\(([^)]*)\)$", raw, re.M):
            need(match[1] not in blocks, "unique complete block")
            params = parameters(match[2])
            blocks[match[1]] = dict(params=params, edges=[], closed=False)
            for variable, _ in params:
                need(variable not in defined, "unique SSA block argument")
                defined.add(variable)
        need(entry in blocks and [part[1] for part in blocks[entry]["params"]] == wanted_args,
             "whole typed entry arguments")
        current, local, calls, instructions = None, {}, [], 0
        def types(args):
            values = args.split(b",") if args else []
            need(all(value in local for value in values), "all operands defined in their block")
            return [local[value] for value in values]
        def edge(target, args):
            actual = types(args)
            need(target in blocks and actual == [part[1] for part in blocks[target]["params"]],
                 "complete existing target and exact branch arity/types")
            current["edges"].append(target)
        for line in raw.splitlines():
            if line.startswith(b"fn ") or line == b"end":
                continue
            block = re.fullmatch(rb"block (\w+)\(([^)]*)\)", line)
            if block:
                need(current is None or current["closed"], "every previous block terminated")
                current = blocks[block[1]]
                local = dict(current["params"])
                continue
            need(current is not None and not current["closed"], "instruction in one live block")
            instructions += 1
            assignment = re.fullmatch(rb"  (\w+):(\w+) = ([a-z0-9_.]+)\(([^)]*)\)(?: (\{.*\}))?", line)
            if assignment:
                variable, dtype, operation, args, encoded = assignment.groups()
                need(variable not in defined, "unique complete SSA definition")
                actual = types(args)
                attributes = json.loads(encoded) if encoded else None
                valid = False
                if operation == b"const":
                    valid = (not actual and integer(dtype) and type(attributes) is dict
                             and set(attributes) == {"value"} and type(attributes["value"]) is int
                             and attributes["value"] >= 0
                             and (dtype != b"u64" or attributes["value"] < 1 << 64))
                elif operation == b"call":
                    callee = CALL.fullmatch(encoded or b"")
                    target = signatures.get(callee[1]) if callee else None
                    valid = target is not None and actual == target[0] and [dtype] == target[1]
                    if valid:
                        calls.append(callee[1].decode("ascii"))
                elif re.fullmatch(rb"compare\.(?:eq|ne|lt|le|gt|ge)", operation):
                    valid = dtype == b"bool" and len(actual) == 2 and actual[0] == actual[1] and integer(actual[0]) and attributes is None
                elif operation == b"select":
                    valid = len(actual) == 3 and actual == [b"bool", dtype, dtype] and attributes is None
                elif operation in (b"bool.and", b"bool.or"):
                    valid = dtype == b"bool" and actual == [b"bool", b"bool"] and attributes is None
                elif operation in (b"bit.and", b"bit.or", b"int.add.wrap", b"int.mul.wrap",
                                   b"int.sub.wrap", b"int.div.checked", b"int.mul.checked", b"int.rem.checked"):
                    valid = integer(dtype) and actual == [dtype, dtype] and attributes is None
                elif operation == b"buffer.len":
                    valid = dtype == b"usize" and len(actual) == 1 and actual[0] in (b"readbuf", b"mutbuf") and attributes is None
                elif operation == b"int.cast":
                    valid = integer(dtype) and len(actual) == 1 and integer(actual[0]) and attributes == {"mode": "wrap"}
                need(valid, "complete typed native operation: " + name + ": " + line.decode("ascii"))
                local[variable] = dtype
                defined.add(variable)
                continue
            branch = re.fullmatch(rb"  branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)", line)
            if branch:
                need(local.get(branch[1]) == b"bool", "defined boolean branch condition")
                edge(branch[2], branch[3])
                edge(branch[4], branch[5])
                current["closed"] = True
                continue
            jump = re.fullmatch(rb"  jump (\w+)\(([^)]*)\)", line)
            if jump:
                edge(jump[1], jump[2])
                current["closed"] = True
                continue
            result = re.fullmatch(rb"  ret\(([^)]*)\)", line)
            need(result is not None and types(result[1]) == wanted_result, "exact complete return arity/types")
            current["closed"] = True
        need(current is not None and current["closed"], "last complete block terminated")
        pending, reached = [entry], set()
        while pending:
            block = pending.pop()
            if block in reached:
                continue
            reached.add(block)
            pending.extend(blocks[block]["edges"])
        need(reached == set(blocks), "all actual source blocks reachable")
        proofs.append(dict(name=name, parameters=[v.decode() for v in wanted_args],
            results=[v.decode() for v in wanted_result], blocks=len(blocks),
            edges=sum(len(block["edges"]) for block in blocks.values()),
            instructions=instructions, ssa_definitions=len(defined), calls=calls,
            all_blocks_reachable=True, all_call_and_branch_arity_and_types=True))
    return proofs


def independent_source_graph(definitions, roots, legacy, support):
    ordered = {name:[target.decode("ascii") for target in legacy.CALL.findall(body)]
               for name,body in definitions.items()}
    external = sorted({target for targets in ordered.values() for target in targets if target not in definitions})
    expected = sorted(support["exports"])
    need(expected == ["cg_putw", "rng_next", "rng_next64", "rng_restore", "rng_seed",
                      "rng_unit32", "rng_unit64", "round_bf16", "round_f16"]
         and all(name in support["definitions"] for name in expected),
         "all nine locally defined exports of the complete fixed RNG support module")
    need(external == expected, "only the nine existing exact support imports")
    active,done = set(),set()
    def visit(name):
        if name in external:
            return
        need(name in definitions and name not in active, "complete acyclic named-call dependency")
        if name in done:
            return
        active.add(name)
        for target in sorted(set(ordered[name])):
            visit(target)
        active.remove(name)
        done.add(name)
    for name in definitions:
        visit(name)
    reverse = {name:[] for name in definitions}
    for name,targets in ordered.items():
        for target in set(targets):
            if target in reverse:
                reverse[target].append(name)
    todo,closure = list(roots),set()
    while todo:
        name = todo.pop()
        if name in closure or name in external:
            continue
        need(name in definitions, "complete local scoped dependency")
        closure.add(name)
        todo.extend(ordered[name])
    return dict(functions=len(definitions),
        complete_function_identities={name:identity(body) for name,body in definitions.items()},
        all_ordered_named_calls=ordered, all_complete_reverse_callers=reverse,
        named_call_occurrences=sum(map(len,ordered.values())),
        complete_external_callees=external, no_recursive_named_components=True,
        scoped_roots=list(roots),
        complete_scoped_closure={name:identity(definitions[name]) for name in sorted(closure)},
        complete_scoped_dependency_count=len(closure))


def independent_partition(source, partitioner, inputs, expected, config):
    rng = inputs[ROOT/"tools/current_runtime/integrated_is_set_to1317_v1/rng03.hepta"]
    owners = inputs[ROOT/"tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta"]
    units = partitioner.partition(source, rng, owners, config["partition_prefix"])
    parsed = partitioner.build.parse_source(source)
    need(parsed["functions"] == config["functions"], "the complete configured typed successor function census")
    manifest = dict(schema="heptatorch.complete-runtime-source.v1",
        name=config["partition_name"],
        runtime=dict(path="runtime.hepta",sha256=identity(source)["sha256"],
                     **{key:parsed[key] for key in ("functions","blocks","instructions")}),
        units=[dict(name=name,path="units/"+name+".hepta",sha256=identity(raw)["sha256"])
               for name,raw in units])
    with tempfile.TemporaryDirectory(prefix="scoped-main-typed-triangle-check-") as directory:
        root = Path(directory)
        contents = {root/"runtime.hepta":source}
        contents.update({root/"units"/(name+".hepta"):raw for name,raw in units})
        def bind(path, expected_sha256):
            need(path in contents, "only complete actual in-memory partition bytes")
            raw = contents[path]
            need(identity(raw)["sha256"] == expected_sha256, "every complete original source-check bind")
            return raw
        actual, checked, summary = partitioner.build.check_sources(manifest, root, bind)
    need(actual == source and len(checked) == len(units) == config["expected_units"]
         and summary["functions"] == parsed["functions"],
         "the complete unchanged original source checker and every configured actual source unit")
    records = []
    for entry,raw,part in checked:
        need(part["functions"] == len(part["definitions"]), "full unit definition census")
        records.append(dict(name=entry["name"],source=identity(raw),
            definitions=list(part["definitions"]),imports=sorted(part["imports"]),
            blocks=part["blocks"],instructions=part["instructions"]))
    core = records[1:-1]
    need(all(row["instructions"] <= 3600 and row["blocks"] <= 1000
             and len(row["definitions"]) <= 65 for row in core),
         "unchanged original aggregate grouping limits3600/1000/65")
    observed = dict(source=identity(source),functions=parsed["functions"],units=records,total_units=config["expected_units"],
        maximum_core_instructions=max(row["instructions"] for row in core),
        maximum_core_blocks=max(row["blocks"] for row in core),
        maximum_core_functions=max(len(row["definitions"]) for row in core),
        original_group_limits=dict(instructions=3600,blocks=1000,functions=65),
        native_executed=False)
    need(observed == expected, "every full independent source partition byte and field agrees")
    return dict(**observed, complete_manifest=manifest,
        complete_original_source_check=summary,
        original_limits=dict(partitioner.build.LIMITS),
        compiler_executed=False, objects_produced=False, runtime_qualified=False)


def typed_successor_source(parent_source, candidate, producer, snapshots, legacy, partitioner):
    config = producer.CONFIG
    ledger = json.loads(snapshots[NAMESPACE+"source-edits.json"])
    same(parent_source, config["parent_source"])
    same(candidate, config["candidate_source"])
    need(ledger["schema"] == "heptatorch.scoped-main-typed-triangle.complete-source-inverse.v1"
         and ledger["original"] == config["parent_source"]
         and ledger["current"] == config["candidate_source"]
         and ledger["parent_functions"] == config["parent_functions"]
         and ledger["functions"] == config["functions"]
         and ledger["parent_source_gate_required_in_full"] is True
         and ledger["complete_original_operator_replays_qualified"] is False
         and ledger["native_executed"] is False and ledger["compiler_executed"] is False
         and ledger["public_qualification"] == "HOLD",
         "complete pinned typed-successor source ledger with no transferred functional qualification")
    changed, added = ledger["changed_names"], ledger["added_names"]
    need(type(changed) is list and type(added) is list
         and len(changed) == len(set(changed)) and len(added) == len(set(added))
         and not set(changed).intersection(added),
         "all distinct complete changed and added function names")
    expected_changed = config["changed_functions"]
    expected_added = config["added_functions"]
    need(changed == expected_changed and added == expected_added
         and len(changed)+len(added) == config["strict_affected_functions"]
         and len(ledger["edits"]) == SOURCE_TRANSACTIONS,
         "the exact configured complete changed/added population and whole-source transactions")
    original = legacy.units(parent_source, producer.HEADER, config["parent_functions"])
    rebuilt, inverse = independent_rewrite(parent_source, ledger)
    need(rebuilt == candidate, "independent full positioned construction equals the actual producer candidate")
    current = legacy.units(candidate, producer.HEADER, config["functions"])
    need(list(current)[:config["parent_functions"]] == list(original)
         and list(current)[config["parent_functions"]:] == added
         and not set(original)-set(current)
         and set(current)-set(original) == set(added),
         "all original function order and exactly the declared appended full definitions")
    actual_changed = [name for name in original if original[name] != current[name]]
    need(set(actual_changed) == set(changed)
         and set(ledger["complete_changed_functions"]) == set(changed)
         and set(ledger["complete_added_functions"]) == set(added),
         "complete source difference has no omitted or unrelated functions")
    for name in changed:
        record = ledger["complete_changed_functions"][name]
        need(original[name] == record["before"].encode("ascii")
             and current[name] == record["after"].encode("ascii"),
             "whole exact before and after function body: "+name)
        same(original[name], record["before_identity"])
        same(current[name], record["after_identity"])
    for name in added:
        record = ledger["complete_added_functions"][name]
        need(current[name] == record["body"].encode("ascii"), "whole exact appended function: "+name)
        same(current[name], record)
    untouched = {name:identity(raw) for name, raw in original.items() if name not in changed}
    need(len(untouched) == config["untouched_parent_functions"]
         and untouched == ledger["unchanged_original_functions"]
         and all(current[name] == original[name] for name in untouched),
         "every complete untouched parent body is physically byte-identical")
    before, after = partitioner.build.parse_source(parent_source), partitioner.build.parse_source(candidate)
    need(before["definitions"] == original and after["definitions"] == current
         and all(before["signatures"][name] == after["signatures"][name] for name in original),
         "all complete original parameter types, return types and effect signatures remain exact")
    typed = independent_typed_scope(current, changed+added, legacy)
    need(typed == ledger["complete_typed_SSA"]
         and typed == producer.typed_scope(current, changed+added, legacy)
         and len(typed) == config["strict_affected_functions"],
         "every full independently recomputed SSA field including all terminators and call operands")
    support = partitioner.build.parse_source(
        snapshots["tools/current_runtime/integrated_is_set_to1317_v1/rng03.hepta"], unit=True)
    roots = list(dict.fromkeys(["entry", "command"]+changed+added))
    graph = independent_source_graph(current, roots, legacy, support)
    need(graph["named_call_occurrences"] == ledger["complete_call_count"] ==
             config["expected_complete_call_count"]
         and graph["complete_external_callees"] == ledger["complete_external_callees"] ==
             config["expected_complete_external_callees"]
         and ledger["all_functions_acyclic"] is True,
         "all complete calls, exact nine external exports and the entire acyclic call graph")
    inputs = {ROOT/relative:raw for relative, raw in snapshots.items()}
    partition = independent_partition(candidate, partitioner, inputs,
                                      ledger["complete_partition"], config)
    aliases = {}
    for name in added:
        if name.startswith("main_tt_previous_"):
            old_name = name[len("main_tt_previous_"):]
            need(old_name in original
                 and current[name] == original[old_name].replace(
                     ("fn "+old_name+"(").encode("ascii"), ("fn "+name+"(").encode("ascii"), 1),
                 "complete original helper alias differs only in its definition name")
            aliases[name] = dict(original_name=old_name, original=identity(original[old_name]),
                                 current=identity(current[name]),definition_name_only=True)
    abi = []
    for name in original:
        previous, actual = legacy.FUNCTION.fullmatch(original[name]), legacy.FUNCTION.fullmatch(current[name])
        need(previous is not None and actual is not None, "complete original/current ABI body")
        if name in changed:
            effects = re.search(rb" effects\(([^)]*)\)", current[name].splitlines()[0])[1]
            abi.append(dict(name=name, parameters=[value[1].decode("ascii") for value in legacy.parameters(actual[2])],
                results=actual[3].decode("ascii").split(","),effects=effects.decode("ascii").split(","),
                parameter_spelling_changed=previous[2] != actual[2]))
    expected_producer_inverse = dict(original=identity(parent_source),current=identity(candidate),
        complete_stages=[{key:row[key] for key in ("name", "count", "input", "output", "positions", "inverse_positions")}
                         for row in inverse["complete_stages"]],
        changed_functions=changed,added_functions=added,complete_unchanged_original_functions=untouched,
        complete_changed_type_and_effect_ABI=abi,whole_forward_position_and_global_inverse=True)
    return dict(source=identity(candidate), parent_source=identity(parent_source),
        exact_producer_inverse_projection=expected_producer_inverse,
        complete_source_inverse=inverse, complete_typed_SSA=typed,
        complete_current_call_graph=graph, complete_partition=partition,
        complete_unchanged_parent_functions=untouched,
        original_function_type_effect_ABIs_preserved=config["parent_functions"],
        complete_changed_functions={name:dict(before=identity(original[name]),after=identity(current[name]))
                                    for name in changed},
        complete_added_functions={name:identity(current[name]) for name in added},
        complete_original_body_aliases=aliases,
        parameter_spelling_preservation_claimed=False,
        source_only=True, compiler_executed=False, native_executed=False,
        functional_models_complete=False, functional_qualification=False,
        runtime_qualified=False, public_qualification="HOLD")


def check(main_source, donor_source):
    need(__debug__, "assertions enabled for the complete original source and partition gates")
    snapshots = {}
    for relative, pin in PINS.items():
        raw = read(ROOT/relative)
        same(raw, pin)
        snapshots[relative] = raw
    own_path = Path(__file__).resolve()
    own_raw = read(own_path)
    config = json.loads(snapshots[NAMESPACE+"source-contract.json"])
    need(config["schema"] == SOURCE_CONTRACT_SCHEMA
         and config["source_only"] is True and config["compiler_executed"] is False
         and config["native_executed"] is False and config["functional_models_complete"] is False
         and config["functional_qualification"] is False and config["public_qualification"] == "HOLD"
         and config["full_original_parent_gate_required"] is True
         and config["parent_independent_constructor_proof_must_equal_every_parent_gate_field"] is True
         and config["exact_only_new_typed_opcode"] == "int.rem.checked"
         and config["original_group_limits"] == dict(instructions=3600,blocks=1000,functions=65),
         "the exact complete configured source-only successor contract and unchanged limits")
    producer_path = ROOT/(NAMESPACE+"compose.py")
    producer = load(producer_path, snapshots[NAMESPACE+"compose.py"],
                    "independently_checked_typed_triangle_producer")
    expected_support = {relative:PINS[relative] for relative in PARENT_NAMES}
    expected_local = {name:PINS[NAMESPACE+name] for name in LOCAL_NAMES}
    need(producer.ROOT == ROOT and producer.HERE == HERE
         and producer.HEADER == HEADER and producer.CONFIG == config
         and producer.SUPPORT == expected_support and producer.LOCAL_INPUTS == expected_local
         and config["parent_fixed_inputs"] == expected_support
         and producer.CONFIG_PIN == expected_local["source-contract.json"]
         and producer.PARTITION_PREFIX == config["partition_prefix"],
         "all actual producer roots, header, configuration and complete fixed/local input identities")
    actual_objects = [actual_code(producer, producer_path, snapshots[NAMESPACE+"compose.py"])]
    provenance = constructor_provenance(producer, snapshots)
    parent_checker_path = ROOT/(PARENT_NAMESPACE+"check.py")
    parent_checker = load(parent_checker_path, snapshots[PARENT_NAMESPACE+"check.py"],
                          "independent_complete_fa36_parent_checker")
    need(parent_checker.PINS == {key:expected_support[key] for key in parent_checker.PINS},
         "all full original fa36 checker input identities remain fixed")
    parent_check = parent_checker.check(main_source, donor_source)
    need(parent_check["schema"] == "heptatorch.scoped-common2778-coexist225.source-check.v1"
         and parent_check["status"] == "PASS_COMPLETE_MAIN2778_UA225_SOURCE_GATE_ONLY"
         and parent_check["functions"] == config["parent_functions"]
         and parent_check["source"] == config["parent_source"]
         and parent_check["source_only"] is True
         and parent_check["compiler_executed"] is False
         and parent_check["native_executed"] is False
         and parent_check["runtime_qualified"] is False
         and parent_check["public_qualification"] == "HOLD",
         "the entire original fa36 source gate executes independently before the successor")
    parent_producer_path = ROOT/(PARENT_NAMESPACE+"compose.py")
    parent_producer = load(parent_producer_path, snapshots[PARENT_NAMESPACE+"compose.py"],
                           "independent_complete_fa36_parent_producer")
    need(parent_producer.SUPPORT == {key:expected_support[key] for key in parent_producer.SUPPORT},
         "all original parent constructor dependencies remain fixed")
    parent_source, parent_proof = parent_producer.compose(main_source, donor_source)
    same(parent_source, config["parent_source"])
    need(parent_proof == parent_check["complete_source_admission"],
         "the entire independently repeated original constructor proof equals the original checker proof")
    parent_inverse_rows = []
    for name in ("constructor-edits.json", "checker-edits.json", "source-workflow-edits.json"):
        row = json.loads(snapshots[PARENT_NAMESPACE+name])
        original, current = snapshots[row["original_path"]], snapshots[row["current_path"]]
        need(original == row["original_text"].encode("ascii"), "complete physical parent inverse origin")
        restored, inverse_result = independent_rewrite(original, row)
        need(restored == current, "every complete original parent source/workflow inverse")
        stages = [{key:item[key] for key in ("name", "count", "input", "output", "positions", "inverse_positions")}
                  for item in inverse_result["complete_stages"]]
        parent_inverse_rows.append(dict(ledger=identity(snapshots[PARENT_NAMESPACE+name]),
            original_path=row["original_path"],current_path=row["current_path"],
            original=identity(original),current=identity(current),complete_stages=stages,
            whole_forward_position_and_global_inverse=True))
    candidate, source = producer.compose(main_source, donor_source)
    same(candidate, config["candidate_source"])
    need(source["schema"] == "heptatorch.scoped-main-typed-triangle.source-admission.v1"
         and source["status"] == "PASS_COMPLETE_TYPED_SUCCESSOR_SOURCE_STRUCTURE_ONLY"
         and source["profile"] == "scoped-main-typed-triangle-source-only"
         and source["functions"] == config["functions"]
         and source["original_source"] == identity(main_source)
         and source["donor_source"] == identity(donor_source)
         and source["parent_source"] == identity(parent_source)
         and source["source"] == identity(candidate)
         and source["complete_parent_source_gate"] == parent_check
         and source["complete_parent_source_and_workflow_inverses"] == parent_inverse_rows
         and source["complete_helper_provenance"] == provenance["exact_producer_provenance_projection"]
         and source["candidate_functional_status"] == config["known_functional_review_status"]
         and source["old_runtime_qualification_transferred"] is False
         and source["native_stack_or_object_limits_qualified"] is False
         and source["source_only"] is True and source["compiler_executed"] is False
         and source["native_executed"] is False and source["runtime_qualified"] is False
         and source["functional_models_complete"] is False
         and source["functional_qualification"] is False
         and source["public_qualification"] == "HOLD",
         "exact complete source admission with no new functional or native qualification")
    legacy_relative = "tools/current_runtime/legacy_autograd_session_v1/compose.py"
    partition_relative = "tools/current_runtime/integrated_is_set_to1317_v1/partition_portable.py"
    build_relative = "tools/current_runtime/integrated_is_set_to1317_v1/build_portable.py"
    legacy = load(ROOT/legacy_relative, snapshots[legacy_relative], "independent_typed_triangle_legacy_parser")
    partitioner = load(ROOT/partition_relative, snapshots[partition_relative],
                       "independent_typed_triangle_original_partitioner")
    independent = typed_successor_source(parent_source, candidate, producer, snapshots, legacy, partitioner)
    need(source["complete_source_inverse"] == independent["exact_producer_inverse_projection"]
         and source["complete_typed_SSA"] == independent["complete_typed_SSA"]
         and source["complete_current_call_graph"] == independent["complete_current_call_graph"]
         and source["complete_partition"]["current"] == independent["complete_partition"]
         and source["complete_partition"]["original"] ==
             parent_check["complete_source_admission"]["complete_partition"]["current"],
         "all complete independently recomputed SSA, graph and original/current partition fields")
    modules = [(parent_checker, parent_checker_path, snapshots[PARENT_NAMESPACE+"check.py"]),
               (parent_producer, parent_producer_path, snapshots[PARENT_NAMESPACE+"compose.py"]),
               (legacy, ROOT/legacy_relative, snapshots[legacy_relative]),
               (partitioner, ROOT/partition_relative, snapshots[partition_relative]),
               (partitioner.build, ROOT/build_relative, snapshots[build_relative])]
    actual_objects.extend(actual_code(module, path, raw) for module, path, raw in modules)
    actual_objects.append(actual_code(producer, producer_path, snapshots[NAMESPACE+"compose.py"]))
    actual_objects.append(actual_code(types.SimpleNamespace(**globals()), own_path, own_raw))
    by_path = {}
    for row in actual_objects:
        need(row["path"] not in by_path or by_path[row["path"]] == row,
             "actual module code remains exact before and after source construction")
        by_path[row["path"]] = row
    reported_code = source["actual_module_code"]
    need(type(reported_code) is dict and reported_code == by_path[str(producer_path)],
         "every producer-reported actual CodeType is independently checked against full physical source")
    minimum_inputs = {str(ROOT/relative) for relative in PARENT_NAMES}
    minimum_inputs.update(str(HERE/name) for name in LOCAL_NAMES)
    minimum_inputs.add(str(producer_path))
    complete_inputs = {str(ROOT/relative):identity(raw) for relative, raw in snapshots.items()}
    need(type(source["inputs"]) is dict and minimum_inputs == set(complete_inputs)
         and source["inputs"] == complete_inputs,
         "all required producer inputs and every reported full physical input identity close exactly")
    python_rows = [python_source(raw, ROOT/relative) for relative, raw in snapshots.items()
                   if relative.startswith(NAMESPACE) and relative.endswith(".py")]
    python_rows.append(python_source(own_raw, own_path))
    need(producer.CONFIG == config and producer.SUPPORT == expected_support
         and producer.LOCAL_INPUTS == expected_local,
         "all actual producer source bindings remain unchanged after execution")
    for relative, raw in snapshots.items():
        need(read(ROOT/relative) == raw, "every entire physical source-gate input remains unchanged")
    need(read(own_path) == own_raw, "the complete running independent checker source remains unchanged")
    return dict(schema="heptatorch.scoped-main-typed-triangle.source-check.v1",
        status="PASS_COMPLETE_TYPED_SUCCESSOR_SOURCE_GATE_ONLY",
        profile=source["profile"],functions=config["functions"],
        original_source=identity(main_source),donor_source=identity(donor_source),
        parent_source=identity(parent_source),source=identity(candidate),
        complete_source_admission=source,complete_independent_source_checks=independent,
        complete_constructor_provenance=provenance,complete_parent_source_gate=parent_check,
        complete_parent_source_and_workflow_inverses=parent_inverse_rows,
        complete_parent_constructor_admission=parent_proof,
        complete_actual_module_code=list(by_path.values()),
        complete_Python_source_checks=python_rows,
        entire_original_parent_source_gate_executed=True,
        entire_original_parent_constructor_proof_equal=True,
        complete_inputs=complete_inputs,
        actual_checker=dict(path=str(own_path),source=identity(own_raw)),
        source_only=True,compiler_executed=False,native_executed=False,
        runtime_qualified=False,functional_models_complete=False,
        functional_qualification=False,public_qualification="HOLD",
        old_numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--main", type=Path, required=True)
    parser.add_argument("--donor", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    main_path, donor_path = args.main.resolve(strict=True), args.donor.resolve(strict=True)
    main_raw, donor_raw = read(main_path), read(donor_path)
    proof = check(main_raw, donor_raw)
    need(read(main_path) == main_raw and read(donor_path) == donor_raw,
         "both complete original aggregate inputs remain unchanged throughout the independent gate")
    proof["input_paths"] = dict(main=str(main_path), donor=str(donor_path))
    output = args.output.resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("x", encoding="utf-8") as stream:
        stream.write(json.dumps(proof, sort_keys=True, indent=2)+"\n")
    print(json.dumps({key:proof[key] for key in (
        "status", "functions", "original_source", "donor_source", "parent_source", "source",
        "source_only", "runtime_qualified", "functional_models_complete",
        "functional_qualification", "public_qualification")}, sort_keys=True))


if __name__ == "__main__":
    main()
