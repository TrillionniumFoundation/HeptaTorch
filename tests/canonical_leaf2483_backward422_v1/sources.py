#!/usr/bin/env python3
"""Check the entire backward422 receiver and every original numerical source without native execution."""
import argparse
import ast
import contextlib
import hashlib
import json
from pathlib import Path
import re
import stat
import struct
import sys
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SOURCE = "43783e6332706cbf05d57f882d552b915d7a479070c93e752041e019709b7284"
IMAGE = "acd5a359169744d85c2456abcf98860aca0c9edf2d7c3073089ce345b85243dd"
ORIGINAL_WORKFLOW = ".github/workflows/hia-canonical-leaf2483-original95.yml"
WORKFLOW = ".github/workflows/hia-canonical-leaf2483-backward422.yml"
REQUIRED_PYTHON = frozenset([
    "tests/canonical_leaf2483_backward422_v1/binding.py",
    "tests/canonical_leaf2483_backward422_v1/finite284.py",
    "tests/canonical_leaf2483_backward422_v1/family94.py",
    "tests/canonical_leaf2483_backward422_v1/native44.py",
    "tests/canonical_leaf2483_backward422_v1/native44_replay.py",
    "tests/canonical_leaf2483_backward422_v1/prepare.py",
    "tests/canonical_leaf2483_backward422_v1/qualify.py",
    "tests/canonical_leaf2483_backward422_v1/sources.py"
])
RECEIVED_FILES = frozenset([
    "tests/canonical_leaf2483_backward422_v1/family94-inputs.json",
    "tests/canonical_leaf2483_backward422_v1/family94.py",
    "tests/canonical_leaf2483_backward422_v1/finite284-inputs.json",
    "tests/canonical_leaf2483_backward422_v1/finite284.py",
    "tests/canonical_leaf2483_backward422_v1/native44-inputs.json",
    "tests/canonical_leaf2483_backward422_v1/native44.py",
    "tests/canonical_leaf2483_backward422_v1/native44_replay.py"
])
NEW_SUPPORT_FILES = frozenset([
    "tests/canonical_leaf2483_backward422_v1/binding.py",
    "tests/canonical_leaf2483_backward422_v1/prepare.py",
    "tests/canonical_leaf2483_backward422_v1/qualify.py",
    "tests/canonical_leaf2483_backward422_v1/sources.py",
    "tests/canonical_leaf2483_backward422_v1/README.md",
    "tests/canonical_leaf2483_backward422_v1/download-source.json",
    "tests/canonical_leaf2483_backward422_v1/reference-origin.json"
])
SUPPORT_PINS = {
    ".github/workflows/hia-canonical-leaf2483-original95.yml": {
        "bytes": 49155,
        "sha256": "d1b9c690055038e371d0bd27d9c61d2400a9bcaebb8cce3abb23b6bdb91fa2ce"
    },
    "compatibility/pytorch-official-wheel-members.json": {
        "bytes": 2227036,
        "sha256": "0e5377c5bd2767e35bfbcb81346dbc522ad9864e0d2d68b6a3705e0befd042f0"
    },
    "reports/f32_factory_explicit_modes_v1/original2440.hepta": {
        "bytes": 7567571,
        "sha256": "c335cab06305999c256f3dc69bb75bcdb61d8e4cceaf84765aa754a4e7f7fc9e"
    },
    "reports/f32_factory_mode_transport_v1/complete-candidate2454.hepta": {
        "bytes": 7659142,
        "sha256": "34f2f0db30150564b197f834841b85e131e6f729de03b1103ba9dd7fc0362314"
    },
    "reports/nested_options_f32_modes_union_v1/original2469.hepta": {
        "bytes": 7642280,
        "sha256": "c05114cd1435e82c330ec6dd4e074aa40c3953c8fd82096cedbda2133f4db817"
    },
    "tests/canonical_leaf2483_binary_v1/binding.py": {
        "bytes": 36510,
        "sha256": "36f4d4bae55fb1b29609e6b2f64f2941c01ed5b91064f68d3dc039797dc9af89"
    },
    "tests/current_runtime_process.py": {
        "bytes": 9586,
        "sha256": "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
    },
    "tests/dual_roll_actual_v1/binding.py": {
        "bytes": 13277,
        "sha256": "df107664a388096523992c9bdc0c9a784f412c7780e3b3addf604d0a9fe8054c"
    },
    "tests/layout_autograd_v1/run.py": {
        "bytes": 6187,
        "sha256": "cdde9606022f8c48a090c695eecf0d6a9c74baa1791e45bc339c360424cda03a"
    },
    "tests/native_extensions_v3/cold_pair.py": {
        "bytes": 9857,
        "sha256": "4c61a53e3a53efc3733301f20a7d5a6cdbbfb10eb53d7c62c9e3e21f2d737b58"
    },
    "tests/public_dtype_sysv_v1/reference.py": {
        "bytes": 25160,
        "sha256": "32dfe59f514d14982ba6b73a1d66edbfc2b8db86e5015b8f6d05aa26164712c5"
    },
    "tests/rankn_expand_v1/reference.py": {
        "bytes": 19646,
        "sha256": "37946d1ecd281a439c4e7cba8a5ad14beb0af687fb708b9416851ca28417dccd"
    },
    "tests/triangle_captured_training_v1/functional_sgd120.py": {
        "bytes": 14816,
        "sha256": "a01ca18bb54ae2de91ab5cbaac9aca8c86a85b0d380fe0a780d7bdbff892f891"
    },
    "tests/triangle_captured_training_v1/functional-sgd120-inputs.json": {
        "bytes": 3457,
        "sha256": "0d945b51b9416851e76e34b9cd895fb6d5ea9b8048b0d7f84f4e8c12cdc963e1"
    },
    "tests/triangle_integrated_backward_v1/family94-inputs.json": {
        "bytes": 6757,
        "sha256": "058f1810c0b86d2e33141df9cb7bb790f4af02d31a10b87ee579d15557efe65a"
    },
    "tests/triangle_integrated_backward_v1/family94.py": {
        "bytes": 19907,
        "sha256": "de505abfc9ed4de3acfde0d6d187ff30244bc8d62451d71aa933bff51e16f5b3"
    },
    "tests/triangle_integrated_backward_v1/finite284-inputs.json": {
        "bytes": 4439,
        "sha256": "04ec4b91b9ce1fb8ad09dc45ccbe76d1d66f6a7f197e88b1322afbb12d50eb64"
    },
    "tests/triangle_integrated_backward_v1/finite284.py": {
        "bytes": 10345,
        "sha256": "48025c53e6a650b42e2b616c7304cc21dc3d03e7511cc058213d2f43b8369765"
    },
    "tests/triangle_integrated_backward_v1/native44_replay.py": {
        "bytes": 11944,
        "sha256": "4422f2e97a6557268f858aa1fd727590e352c6ab05c1a6b28b0ac250217f173d"
    },
    "tests/triangle_integrated_backward_v1/native44-inputs.json": {
        "bytes": 14845,
        "sha256": "36bcd7f1ac88f91c610993791ce61ebedce69f52a2fd61ad3d07b959847958fa"
    },
    "tests/triangle_integrated_backward_v1/native44.py": {
        "bytes": 8569,
        "sha256": "3cbf76cdb5b679911eaa27de6e4de28ee20a7b1b1a7e1d91f810b4f35085242c"
    },
    "tests/triangle_integrated_training_v1/binding.py": {
        "bytes": 3676,
        "sha256": "f943830c6c346ad260a9973321ef26a40f999741cd8a233e276ee0bfe11028e5"
    },
    "tests/triangle_integrated_training_v1/inputs.json": {
        "bytes": 24253,
        "sha256": "525161ef7e36d246dd106fb6bb41542502dda7bbc287c0fe7982acbcd6cc2f0f"
    },
    "tests/typed_backward_branching_v1/reference.py": {
        "bytes": 4967,
        "sha256": "365ea389583ee978ee27ae04737e4ed8524dc159c29fe4178b38c065376f783e"
    },
    "tests/typed_backward_branching_v1/run.py": {
        "bytes": 21140,
        "sha256": "1ecc722f74226bdddf1dc1c5933816aeee8b17edd1138ba8a3b1f5cc88f51c58"
    },
    "tests/typed_backward_branching_v1/scenarios.py": {
        "bytes": 6741,
        "sha256": "0350ff3a08fdcff70af093e5c5391523df548b0625cd77282b104bdc8cad6db1"
    },
    "tests/typed_backward_chain_v1/cases.py": {
        "bytes": 5477,
        "sha256": "8e04dd64ee65569eca3c961ede57933a3b25ca75092169cfaa415fc654c95511"
    },
    "tests/typed_backward_chain_v1/model.py": {
        "bytes": 11333,
        "sha256": "b2f4fd370a2b9916535be493b9708cf20d3573e9dfe9eaf55d7cd7bf912db87c"
    },
    "tests/typed_backward_chain_v1/recipes.jsonl": {
        "bytes": 229042,
        "sha256": "e6c9e191e1438a80f05467418c12ff0ac973f61ac8c2d229d2b5adb8af4c5f87"
    },
    "tests/typed_backward_chain_v1/support.py": {
        "bytes": 1294,
        "sha256": "7950e938fc797263b96524828357f22808967f191aa7f5736e6a917138eb52c8"
    },
    "tests/typed_backward_ieee_v1/reference.py": {
        "bytes": 3513,
        "sha256": "2d587a7e3558579de4e983c16ff5b42ddda670bd9990f66490ee5dc46ab06ffa"
    },
    "tests/typed_backward_ieee_v1/run.py": {
        "bytes": 8193,
        "sha256": "2b9ad6a761e8382353036daaa309af6fb7eb7476a2309bb9c60061b2270d59c3"
    },
    "tests/typed_backward_ieee_v1/scenarios.py": {
        "bytes": 6003,
        "sha256": "2698e77d45afba1d9075064bab5001d5d9d1831560c5d7d84c43059e6f9c10df"
    },
    "tests/typed_backward_leaf_v1/cases.py": {
        "bytes": 4545,
        "sha256": "06c07cbdcbcf774f31678d9be776135a09ff5264fe0e5978c283922a390b7f73"
    },
    "tests/typed_backward_leaf_v1/model.py": {
        "bytes": 10371,
        "sha256": "23ff3d55efa2c927c4ea706d6a665e6792c810bf83cd2e0ae401b86ba2c8e1be"
    },
    "tests/typed_backward_leaf_v1/recipes.jsonl": {
        "bytes": 122262,
        "sha256": "18f2c22c41dbaed2f2c0a1211cd9e2d4ea959dbea5b4d603ab0601434be15612"
    },
    "tests/typed_backward_leaf_v1/support.py": {
        "bytes": 1270,
        "sha256": "d4af0ca0e6291afac38ad732a35b684bf358414d721aafe0f2908e6c35fc0b36"
    },
    "tests/typed_backward_original_finite_v1/frozen_inputs.json": {
        "bytes": 1699,
        "sha256": "54f6d23b4dda48164b9c4de532bd1231964087c7885b1b1561e0f98a91474832"
    },
    "tests/typed_backward_original_finite_v1/run.py": {
        "bytes": 27045,
        "sha256": "da94e5a653865e8ff5dd4fdb2423db57574fb035c777f445587a7be2a1f7a3a6"
    },
    "tests/typed_empty_backward_v1/run.py": {
        "bytes": 18032,
        "sha256": "13e2b7c04873307732b8d9c78019655c458ce07e7a850135f4c222860657df2d"
    },
    "tests/typed_training_v1/fresh44.py": {
        "bytes": 3678,
        "sha256": "55aa9bf52826ca20da858cb384fe184a5d11b780fc87225c0ff11217af8aff24"
    },
    "tests/typed_view_vjp_common_v1/original/arena.py": {
        "bytes": 7010,
        "sha256": "9efe7ca7aa7a99db8fd4e3799866218a1aa60ea8a81b8f8c4afcec4bd275ad45"
    },
    "tests/typed_view_vjp_common_v1/original/observer.py": {
        "bytes": 6156,
        "sha256": "59ef9fee5d6cede4f5a42c3bba69fd017d80c208f7037fdd6b4e4933dc244547"
    },
    "tests/typed_view_vjp_common_v1/original/wire/owner_client.py": {
        "bytes": 9780,
        "sha256": "dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b"
    },
    "tests/typed_view_vjp_common_v1/original/wire/protocol.py": {
        "bytes": 4215,
        "sha256": "7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9"
    },
    "tests/unified_autograd_fresh_v1/reference.py": {
        "bytes": 7996,
        "sha256": "c8147a03b38b7b262366854d355a893472b59e23c221e3687545da26724b06d0"
    },
    "tests/unified_autograd_fresh_v1/run.py": {
        "bytes": 11142,
        "sha256": "6684898f40c1bb959a350ac42d251c1fd32ff78f9e618d94eb5f37ad5c8863ac"
    },
    "tests/unified_autograd_isolation_v1/run.py": {
        "bytes": 25073,
        "sha256": "e88ae70119673dafd05104bedd28f5459cd4028ed8e3903a1010bc4f40dc2d12"
    },
    "tests/unified_autograd_recorded_v1/fixture-lock.json": {
        "bytes": 6999,
        "sha256": "7f80169a01741df61150139f66b557e82a42e86796e036e37f896209550d180a"
    },
    "tests/unified_autograd_recorded_v1/recorded_reference/installation-after.json": {
        "bytes": 1441,
        "sha256": "d105cd26799b79ceb411b9488243ef69da09f7b6a737827edc4ab582a8bf0f3b"
    },
    "tests/unified_autograd_recorded_v1/recorded_reference/installation-before.json": {
        "bytes": 1441,
        "sha256": "d105cd26799b79ceb411b9488243ef69da09f7b6a737827edc4ab582a8bf0f3b"
    },
    "tests/unified_autograd_recorded_v1/recorded_reference/processes/fixed30-view-chain218/runner.json": {
        "bytes": 1271,
        "sha256": "dff0a2b44cd34e64334a529a7b6d1044f0149228334347ea8acf1d6b82024680"
    },
    "tests/unified_autograd_recorded_v1/recorded_reference/processes/fixed30-view-chain218/runner.stderr": {
        "bytes": 585,
        "sha256": "c5bbac7c491cf1187113df8f29766937a52779f867c473119df859a15d04b8b6"
    },
    "tests/unified_autograd_recorded_v1/recorded_reference/processes/fixed30-view-chain218/runner.stdout": {
        "bytes": 257,
        "sha256": "2bea0cb8ebbbd2e0eb8c064dddcd74432665e35cecc869cb7dda0630aa8bded8"
    },
    "tests/unified_autograd_recorded_v1/recorded_reference/processes/installation-after/runner.json": {
        "bytes": 1631,
        "sha256": "a9819839e46ad9996cc363a9e7ab476148aaa161c7e7035227377a95c2fc592e"
    },
    "tests/unified_autograd_recorded_v1/recorded_reference/processes/installation-after/runner.stderr": {
        "bytes": 0,
        "sha256": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
    },
    "tests/unified_autograd_recorded_v1/recorded_reference/processes/installation-after/runner.stdout": {
        "bytes": 1381,
        "sha256": "a143f2fe7d50b43c2472a3c5e6ead6d40eb687e50eb2bdef8d26327f73d16c60"
    },
    "tests/unified_autograd_recorded_v1/recorded_reference/processes/installation-before/runner.json": {
        "bytes": 1633,
        "sha256": "8c01adc5dae35ebbbc058fc10bd541b1ca0cd7e2b2acdcaae8c7bef1b04911d8"
    },
    "tests/unified_autograd_recorded_v1/recorded_reference/processes/installation-before/runner.stderr": {
        "bytes": 0,
        "sha256": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
    },
    "tests/unified_autograd_recorded_v1/recorded_reference/processes/installation-before/runner.stdout": {
        "bytes": 1381,
        "sha256": "a143f2fe7d50b43c2472a3c5e6ead6d40eb687e50eb2bdef8d26327f73d16c60"
    },
    "tests/unified_autograd_recorded_v1/recorded_reference/processes/private-interpreter/runner.json": {
        "bytes": 1462,
        "sha256": "86e312e0ec8b3c57ca8259b66b67fb02b423aac1e497d75f038a713996ed91ec"
    },
    "tests/unified_autograd_recorded_v1/recorded_reference/processes/private-interpreter/runner.stderr": {
        "bytes": 0,
        "sha256": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
    },
    "tests/unified_autograd_recorded_v1/recorded_reference/processes/private-interpreter/runner.stdout": {
        "bytes": 50,
        "sha256": "451820e71354e660865c885ed4cb04c4a44c190cc4dba25d74ff60e109894c05"
    },
    "tests/unified_autograd_recorded_v1/recorded_reference/producer/collect.py": {
        "bytes": 8374,
        "sha256": "f64b534ba70dec577fa4b0c2838e5367d26850f27ceb4bc0bf12c7917290625e"
    },
    "tests/unified_autograd_recorded_v1/recorded_reference/producer/fixed-inputs.json": {
        "bytes": 101637,
        "sha256": "393166a31479c686efc34588c5feb28b90de2db39f71501a931ee183b07544c6"
    },
    "tests/unified_autograd_recorded_v1/recorded_reference/producer/reference_support.py": {
        "bytes": 5224,
        "sha256": "5278cf84c614073a551f52a9dd4210a1f774bf3bf061e3801965f526c199723f"
    },
    "tests/unified_autograd_recorded_v1/recorded_reference/producer/reference-observer.py": {
        "bytes": 8083,
        "sha256": "c8d457d1624faef25a29ee499ab9aef86b482ca3dd14cba845fa3054e239ce94"
    },
    "tests/unified_autograd_recorded_v1/recorded_reference/producer/reference.py": {
        "bytes": 5038,
        "sha256": "49faca151959747a4c67adef1cb43f44385951bc883c7c09f761eab9a2771565"
    },
    "tests/unified_autograd_recorded_v1/recorded_reference/reference/observations.jsonl": {
        "bytes": 1352589,
        "sha256": "4779d441a1e21d23f2a27d3641814262f525d2fd7a710386406f2a250b561a09"
    },
    "tests/unified_autograd_recorded_v1/recorded_reference/reference/observer-report.json": {
        "bytes": 10506,
        "sha256": "521208e9d2120e5ae174264397b914c4776aba0a7d72136b69fe0aae9c9e3002"
    },
    "tests/unified_autograd_recorded_v1/recorded_reference/reference/report.json": {
        "bytes": 1746,
        "sha256": "f6304560c661de27a19ca1dd2b211f05363111bb2bebd7ab967a6a162cc7c709"
    },
    "tests/unified_autograd_recorded_v1/recorded_reference/report.json": {
        "bytes": 4868,
        "sha256": "56967ff2850d9681a78c0465e5d599f0884639505badcb9870e541943a848bd5"
    },
    "tests/unified_autograd_recorded_v1/run.py": {
        "bytes": 15479,
        "sha256": "e9f701389222e79d4eca3a2b142ec18339a02e94933496f2aff806867308dc18"
    },
    "tools/archive_evidence.py": {
        "bytes": 10190,
        "sha256": "5c2228a96c9e8fb57cd5b73d983ef0b5b1c36da26293d165deac0049b8e5b796"
    },
    "tools/ci/typed_view_chain218_2077_add_v1/execution-binding-template.json": {
        "bytes": 973,
        "sha256": "fb3b13abe1e061c970a4d2f515e3047380082bfcd163f61490e759094058e134"
    },
    "tools/ci/typed_view_chain218_2077_add_v1/generate-inputs.js": {
        "bytes": 5010,
        "sha256": "05206cf765550219dfec08af632b2fb8a47675ca4734c2c21525d2462c7d1f8a"
    },
    "tools/ci/typed_view_chain218_2077_add_v1/native/admit.py": {
        "bytes": 5128,
        "sha256": "3501e4af41fc0de5988ae74604ca93563330f5a65c44a432228af8a4860720f5"
    },
    "tools/ci/typed_view_chain218_2077_add_v1/native/artifacts38.py": {
        "bytes": 4045,
        "sha256": "36780eedc928c2dca5994fad15a2fb7e074e8508d064ffadf1da1f08d2148ae1"
    },
    "tools/ci/typed_view_chain218_2077_add_v1/native/native_controls.py": {
        "bytes": 4924,
        "sha256": "fcbce1753a96a174cb2ffcce505fefbf41ec9288df00779b7790d66c9c354410"
    },
    "tools/ci/typed_view_chain218_2077_add_v1/native/native_core.py": {
        "bytes": 16292,
        "sha256": "b010fc2b92682d3d38b9e3f4ccb19f86ae7dba300444ab665936a20ec01de2f5"
    },
    "tools/ci/typed_view_chain218_2077_add_v1/native/original-audit-memory.py": {
        "bytes": 2296,
        "sha256": "826fe2e4a18cab011225aa62114c992f0ecaa2b0113da5a748b642026a165891"
    },
    "tools/ci/typed_view_chain218_2077_add_v1/native/qualify.py": {
        "bytes": 5313,
        "sha256": "47f481047d5cd94c07f609322cdea5a7a897fda5e70c2942c7844f88f8320a3a"
    },
    "tools/ci/typed_view_chain218_2077_add_v1/native/reader_support.py": {
        "bytes": 2671,
        "sha256": "e46af51fec5730f84dc72e23d8fcf71fe38f2188e065c75c35973c87417ad191"
    },
    "tools/ci/typed_view_chain218_2077_add_v1/native/reference_records.py": {
        "bytes": 20898,
        "sha256": "6dc8fe6e938bdf8d5917de7d5ccdee06588ff4b1f86889d40ee782c6578d0f8d"
    },
    "tools/ci/typed_view_chain218_2077_add_v1/native/replay.py": {
        "bytes": 11493,
        "sha256": "d230aee90d09f3e7058b5aaae45a54384a1c5f45d3870e1af9831b6b72234daa"
    },
    "tools/ci/typed_view_chain218_2077_add_v1/native/summarize_reference.py": {
        "bytes": 2446,
        "sha256": "464641785d3b5105c08a061120f33675a2ab9eed91b8e3e3df3847232252fd66"
    },
    "tools/ci/typed_view_chain218_2077_add_v1/native/support-lineage.json": {
        "bytes": 1519,
        "sha256": "9989b2244a9fcf5e01aefaccefff4599605d2fb0b25705a600b8dc7e8e4c2df0"
    },
    "tools/ci/typed_view_chain218_2077_add_v1/native/support/arena.py": {
        "bytes": 7010,
        "sha256": "9efe7ca7aa7a99db8fd4e3799866218a1aa60ea8a81b8f8c4afcec4bd275ad45"
    },
    "tools/ci/typed_view_chain218_2077_add_v1/native/support/native.py": {
        "bytes": 11299,
        "sha256": "42b85bd4d24b4e48dd90dc43ba18ef21884dfc1f6da3576a585336b96d49f883"
    },
    "tools/ci/typed_view_chain218_2077_add_v1/native/support/observer.py": {
        "bytes": 6156,
        "sha256": "59ef9fee5d6cede4f5a42c3bba69fd017d80c208f7037fdd6b4e4933dc244547"
    },
    "tools/ci/typed_view_chain218_2077_add_v1/native/support/wire/owner_client.py": {
        "bytes": 9780,
        "sha256": "dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b"
    },
    "tools/ci/typed_view_chain218_2077_add_v1/native/support/wire/protocol.py": {
        "bytes": 4215,
        "sha256": "7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9"
    },
    "tools/ci/typed_view_chain218_2077_add_v1/README.md": {
        "bytes": 1991,
        "sha256": "a8bde5eda592bfa4db5ce6efd614b2963182b671b892f7dbae46c2b400bb17eb"
    },
    "tools/ci/typed_view_chain218_2077_add_v1/reference/collect.py": {
        "bytes": 8374,
        "sha256": "f64b534ba70dec577fa4b0c2838e5367d26850f27ceb4bc0bf12c7917290625e"
    },
    "tools/ci/typed_view_chain218_2077_add_v1/reference/fixed-inputs.json": {
        "bytes": 101637,
        "sha256": "393166a31479c686efc34588c5feb28b90de2db39f71501a931ee183b07544c6"
    },
    "tools/ci/typed_view_chain218_2077_add_v1/reference/reference_support.py": {
        "bytes": 5224,
        "sha256": "5278cf84c614073a551f52a9dd4210a1f774bf3bf061e3801965f526c199723f"
    },
    "tools/ci/typed_view_chain218_2077_add_v1/reference/reference-observer.py": {
        "bytes": 8083,
        "sha256": "c8d457d1624faef25a29ee499ab9aef86b482ca3dd14cba845fa3054e239ce94"
    },
    "tools/ci/typed_view_chain218_2077_add_v1/reference/reference.py": {
        "bytes": 5038,
        "sha256": "49faca151959747a4c67adef1cb43f44385951bc883c7c09f761eab9a2771565"
    },
    "tools/ci/typed_view_chain218_2077_add_v1/source-manifest.json": {
        "bytes": 6826,
        "sha256": "93cb78902995a9bd15c3f67760cac8f310385b6f73c10bae7e268bd10d299e64"
    },
    "tools/ci/typed_view_chain218_2077_add_v1/verify_sources.py": {
        "bytes": 2430,
        "sha256": "b3f7628daa107799807043ca85dccc9f5cb90e27825cbc630914abdbd2a0b379"
    },
    "tools/compiler-profile/adapt.py": {
        "bytes": 15968,
        "sha256": "5d9d0494198bc4159d81b714f0571045333fc8ac000e33fddd69bab146a3f6f3"
    },
    "tools/compiler-profile/check_capacity.py": {
        "bytes": 13879,
        "sha256": "6f7bbb6f4fa4b9f16bfc0dcc3d285d5f3f15dd4e02c0672af7f084edcf71257f"
    },
    "tools/compiler-profile/generate_packer.py": {
        "bytes": 6867,
        "sha256": "03bdcd2dbaa730ad38252be08f140a58956362d9c2c58e042527356686f727b5"
    },
    "tools/compiler-profile/rebuild.sh": {
        "bytes": 3528,
        "sha256": "57fe7bea8386a4058352101830cb371cab2c96400cbd96712b76d8a79f469368"
    },
    "tools/current_runtime/entropy_linker/build_tool.py": {
        "bytes": 18361,
        "sha256": "929fcb38f63aa0c82f897be6a841a20dfdb99ea483742d900a9c2d5489ed51b2"
    },
    "tools/current_runtime/entropy_linker/frozen_generator_build.py": {
        "bytes": 16067,
        "sha256": "56cddf74330705c3058752f65858c0cb021ec2c3da905040dd0113ae986b2552"
    },
    "tools/current_runtime/entropy_linker/README.md": {
        "bytes": 3919,
        "sha256": "d93be558f2ece0ab200bd0f5d12e827f2c91c66b86a2714b8ed47435ee20bd54"
    },
    "tools/current_runtime/entropy_linker/source-pins.sha256": {
        "bytes": 745,
        "sha256": "8136d05cff54e4f1954f88a8faac1ad8743477f10541d792ed8099da717cdfb6"
    },
    "tools/current_runtime/entropy_linker/source/linker-authoring.txt": {
        "bytes": 56090,
        "sha256": "771160ccfdde84bec0dc8fafd16de78bf4327add86b0913644dd13d05414b831"
    },
    "tools/current_runtime/entropy_linker/source/linker.hepta": {
        "bytes": 307121,
        "sha256": "7bba866ece4f33fb6b1973e33475d868376f2b804d5ce81116cf206cfff31c34"
    },
    "tools/current_runtime/entropy_linker/source/startup-authoring.txt": {
        "bytes": 10104,
        "sha256": "977f7873828d9be1ef5f68b76b2ded236cd3d041f5445e6b4b279cd00abba366"
    },
    "tools/current_runtime/f32_factory_explicit_modes_v1/changes.hepta": {
        "bytes": 86837,
        "sha256": "6acfdee62ed171c5b9ef1684c677d12215f9be09262a32717db90041c5349d22"
    },
    "tools/current_runtime/f32_factory_explicit_modes_v1/compose.py": {
        "bytes": 32042,
        "sha256": "2b37939c63b875b545bdd1a918b0b25a74bc64b995164bce4fe69ce9806aa4a5"
    },
    "tools/current_runtime/f32_factory_explicit_modes_v1/source-edits.json": {
        "bytes": 794263,
        "sha256": "f89e90790ca2c2fa333b3de916f34944efb1036ca9991e4ada5dd16f401e03a1"
    },
    "tools/current_runtime/f32_factory_mode_transport_v1/changes.hepta": {
        "bytes": 7549,
        "sha256": "53342c1531668475e534282e46654b7930686bc9d633cbb92303ea7bf4412294"
    },
    "tools/current_runtime/f32_factory_mode_transport_v1/compose.py": {
        "bytes": 22752,
        "sha256": "0cd5d3f52382c696ab56ea0a332c44d9398a16f52e611fe4c2f76ac61aee24a8"
    },
    "tools/current_runtime/f32_factory_mode_transport_v1/source-edits.json": {
        "bytes": 272172,
        "sha256": "99e3822bcde7052e97b91311a7c7068e2b7f36959835b7cc345e65e41a71a168"
    },
    "tools/current_runtime/integrated_is_set_to1317_v1/build_portable.py": {
        "bytes": 18770,
        "sha256": "6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead"
    },
    "tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta": {
        "bytes": 19708,
        "sha256": "eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e"
    },
    "tools/current_runtime/integrated_is_set_to1317_v1/partition_portable.py": {
        "bytes": 6372,
        "sha256": "ecade981c0a02e9f4588a8491e84da01d9b8a2a674372b53a9b64461caea52de"
    },
    "tools/current_runtime/integrated_is_set_to1317_v1/rng03.hepta": {
        "bytes": 23515,
        "sha256": "7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865"
    },
    "tools/current_runtime/linker_image16_v1/build.py": {
        "bytes": 9323,
        "sha256": "5d12806ee570c31a90a4a1e28425d8279245ad9f79580a8adc94bb4b2d922d29"
    },
    "tools/current_runtime/linker_image16_v1/native-lock.json": {
        "bytes": 1029,
        "sha256": "90d5519167fe7b80102fd1cb36024d53a926f415b8b0154754f0a9014d98ec38"
    },
    "tools/current_runtime/linker_image16_v1/portable.py": {
        "bytes": 3844,
        "sha256": "2e7ab60d526a2f201af23ab7f7ea1486c2f971b23cb75f7aeb2692219988171d"
    },
    "tools/current_runtime/linker_image16_v1/source.py": {
        "bytes": 4069,
        "sha256": "399657c88437e56e56785134c3a11c0db166d0f153846253e15e5b29d9c67598"
    },
    "tools/current_runtime/linker_input32_v1/build.py": {
        "bytes": 11716,
        "sha256": "ca2cf0082d1359c74c55eae45a26e1207623e65c6c218d6cbbe393dac7c02387"
    },
    "tools/current_runtime/linker_input32_v1/portable.py": {
        "bytes": 18771,
        "sha256": "ce3a497d236630c1d819158bba6bf8831afe14c84460ae5b31382018cbc0d21a"
    },
    "tools/current_runtime/nested_options_f32_modes_union_v1/compose.py": {
        "bytes": 28603,
        "sha256": "fd7ae30ebbca60db8641cb3ed57e8da02fecc741425b5995b048fcac083af532"
    },
    "tools/current_runtime/nested_options_f32_modes_union_v1/source-edits.json": {
        "bytes": 24466,
        "sha256": "cb4c2d274596d12443c59ec3c8e478ea99d16790a4bf3047347ba5b89bb3b877"
    },
    "tools/current_runtime/nested_options_int32_public_ad_direct_ieee_compare_bitwise_v1/compose.py": {
        "bytes": 36602,
        "sha256": "cff0b44b4a5ba6d98720d3be24bb6257403e7b3c6910e7621f413d9285ee1ac9"
    },
    "tools/current_runtime/public_leaf_canonical_handle_v1/build-edits.json": {
        "bytes": 75206,
        "sha256": "4e4e891345906c6c57a7ddc039a9ae619b29244d8278b6fb0d3b984b2c196253"
    },
    "tools/current_runtime/public_leaf_canonical_handle_v1/build.py": {
        "bytes": 18237,
        "sha256": "0802d0b58b2e85844a570bd727c8cb3900f32bc4e58c203f1994be5cc9ed154a"
    },
    "tools/current_runtime/public_leaf_canonical_handle_v1/compose.py": {
        "bytes": 10773,
        "sha256": "cb35defe0d2926719255deb0699402a3430ca64e59219c03e0358da5cf600f95"
    },
    "tools/current_runtime/public_leaf_canonical_handle_v1/leaf_enable.hepta": {
        "bytes": 1590,
        "sha256": "d276b12b6394866333f1031572d235fadabfab341c527f916f9623e09fe7f4cb"
    },
    "tools/current_runtime/public_leaf_canonical_handle_v1/source-edits.json": {
        "bytes": 28465,
        "sha256": "428851e9c096d15551438f1003a7fb83f5d92b7f77d7cf9dd5d30fcefa62452c"
    },
    "tools/current_runtime/rankn_int32_bitwise_v1/command.hepta": {
        "bytes": 3782,
        "sha256": "cdb8c55bbda3a3a7717c72acdc9c2a41f2eab71b50c7844d0c6ce3e42f78d2e7"
    },
    "tools/current_runtime/rankn_int32_bitwise_v1/kernels.hepta": {
        "bytes": 11427,
        "sha256": "88fabee987446d702f5151c24e8837fc379b95570f2b7f804546868b7323cac2"
    },
    "tools/current_runtime/rankn_int32_bitwise_v1/patch.py": {
        "bytes": 29102,
        "sha256": "ffb19400dad6f6218d5efdfde704e0a5763f5db9a492d6dc710a12ab2e199ba1"
    },
    "tools/current_runtime/rankn_int32_bitwise_v1/source-edits.json": {
        "bytes": 15313,
        "sha256": "1645c1bc0a286fb0f713a77182f52f69f23934f8a7c669b4a059c3801580f2f0"
    },
    "tools/current_runtime/rankn_int32_compare_v1/command.hepta": {
        "bytes": 3778,
        "sha256": "b2f79542c62b9ad2e0b5f7dd841f652868bb41a3134cf61914ad35d656510263"
    },
    "tools/current_runtime/rankn_int32_compare_v1/kernels.hepta": {
        "bytes": 13606,
        "sha256": "fa646523bf0cac28e01161a0948c0a4a856bee47fe9b6bf31c73786be8f82097"
    },
    "tools/current_runtime/rankn_int32_compare_v1/patch.py": {
        "bytes": 22521,
        "sha256": "0beb86f328997ec2156ebe507ee422920092572d88d4456402fd15f339702c26"
    },
    "tools/current_runtime/rankn_int32_compare_v1/source-edits.json": {
        "bytes": 15155,
        "sha256": "24cbd1872d52bad87015084cc68ae572da424a6f48b53780c83d07c40451d12d"
    },
    "tools/current_runtime/rankn_toolchain/bootstrap.py": {
        "bytes": 15985,
        "sha256": "56aa4f1e61c4a33dc215ad0a6491e6a0542e1674ccb3797140f020c1c1e29ed4"
    },
    "tools/current_runtime/typed_triangle60011_direct_cfg_v1/changes.hepta": {
        "bytes": 2140,
        "sha256": "11bec758c241f16c995ba522f79d9c038410b56b891fdb7a3ed198d55234b71b"
    },
    "tools/current_runtime/typed_triangle60011_direct_cfg_v1/patch.py": {
        "bytes": 15950,
        "sha256": "6748297a0e540bd8cd8d00141213d4ae674a0e1d8412fe800be5628fc65a3a21"
    },
    "tools/current_runtime/typed_triangle60011_direct_cfg_v1/source-edits.json": {
        "bytes": 7653,
        "sha256": "550b7508a6091dca8e479421a4c90a9679b0244e8f2225504f8e3db7b159bb92"
    },
    "tools/current_runtime/typed_triangle60011_direct_ieee_v1/changes.hepta": {
        "bytes": 10847,
        "sha256": "7bb16e8dfa322eb4ec5f48ae182a63d784b3b5db89f0cb6544157771a5b5e9f0"
    },
    "tools/current_runtime/typed_triangle60011_direct_ieee_v1/kernels.hepta": {
        "bytes": 4262,
        "sha256": "4e3a675ee76def44940a63a93b6d6a392a0d9e04d731487c4839240ee78a680e"
    },
    "tools/current_runtime/typed_triangle60011_direct_ieee_v1/patch.py": {
        "bytes": 19445,
        "sha256": "c62b49c5c0166c87e908fc9eb01de5279251f3f38ccc9867307a7c4c4d6b5fe5"
    },
    "tools/current_runtime/typed_triangle60011_direct_ieee_v1/source-edits.json": {
        "bytes": 12570,
        "sha256": "1fd73488a8680f7f8b070f9251ef5cbb70433ae9dc10ef435788ca1e1917a174"
    },
    "tools/current_runtime/typed_triangle60011_direct_layout_v1/changes.hepta": {
        "bytes": 43686,
        "sha256": "36169e793b51de035f2589c15d5a144b0333d9f15070ec42e313eae0838e6e57"
    },
    "tools/current_runtime/typed_triangle60011_direct_layout_v1/kernels.hepta": {
        "bytes": 44353,
        "sha256": "b34c4a6ba5fe8ccfbe38506bac2783f24ab71fcbcc25e3652e0975c145868f95"
    },
    "tools/current_runtime/typed_triangle60011_direct_layout_v1/patch.py": {
        "bytes": 38249,
        "sha256": "0176571bd3d81c2fc9ac74348387e849b2a343994356c9dc663112637c385853"
    },
    "tools/current_runtime/typed_triangle60011_direct_layout_v1/source-edits.json": {
        "bytes": 57886,
        "sha256": "afd5a463b75798e362d9bdec69e62b2dc9bdf02c807e1a80433194a82df01c7e"
    },
    "tools/modules/build_module_compiler.py": {
        "bytes": 10377,
        "sha256": "b7e0c4c0f866b0cdae5cce1ce56bcdb316ae852223628aba2073300eec330665"
    },
    "tools/modules/build_module_linker.py": {
        "bytes": 6970,
        "sha256": "a9046f0ee8c6489abd34afc41b5dd572e7174e05d8a8998f5e4ba76f8aa9dad8"
    },
    "tools/modules/compile_link.sh": {
        "bytes": 2589,
        "sha256": "47bb135372985a82be1db2b9bff2edd59b958317f73ccefed8b5eead8b07e4aa"
    },
    "tools/modules/CONTRACT.md": {
        "bytes": 7358,
        "sha256": "e64500b9d33ba24a643ffd6f55c6390d5d8dd2bce1cc287d04d53ff85f9352d4"
    },
    "tools/modules/module_compiler_additions.txt": {
        "bytes": 4820,
        "sha256": "6f09e9302d11edd1181874af0d0113dadfe6af6e92f747f636f1899d6ad1fe53"
    },
    "tools/modules/module_linker_additions.txt": {
        "bytes": 9497,
        "sha256": "c780a60a420eeac8ccdfdd20ea345fdd280e23792b2e6b67177f5c1fc8f09890"
    },
    "tools/modules/profile.json": {
        "bytes": 4017,
        "sha256": "8b4dca0095ae6f27a461c3d8f9a5cc5eccd18afe76c90fbb7728c6c6c4073878"
    },
    "tools/modules/README.md": {
        "bytes": 10306,
        "sha256": "1b170ff6b24a9ee913e548ab8971a0b7472b686c478591eb8003e1feceeb196f"
    },
    "tools/modules/rebuild.sh": {
        "bytes": 3157,
        "sha256": "7dcda62811402195d643ec39537b424e3abc9598c3577789a136c6708617fa45"
    },
    "tools/modules/source-pins.sha256": {
        "bytes": 348,
        "sha256": "c23bc9e243c6c3ad8e6a90c63287b01ddc99baf889edf154eb2a11cebce882c4"
    },
    "tools/modules/split_runtime.py": {
        "bytes": 5730,
        "sha256": "19c4061799a2622b4db6713c8158984e2bdd2e591237354354e348f273edb3c6"
    },
    "tools/modules/tests/abi.py": {
        "bytes": 3612,
        "sha256": "c8f48e84851f80facdc85e7e66d81da6fb1d1483ff192c8477c0419a6c1c7f9e"
    },
    "tools/modules/tests/boundaries.py": {
        "bytes": 20054,
        "sha256": "392f5e5d1b8ee934a8ade5dad9ed0611b0d1773e509ff3b0dbbe322c8f4956c9"
    },
    "tools/modules/tests/capabilities.py": {
        "bytes": 10541,
        "sha256": "a7c34cec7ba45c4227b96a1e14d56c64c3175dec495993dc227bcf180648dc95"
    },
    "tools/modules/tests/contracts.py": {
        "bytes": 7476,
        "sha256": "9a53bf0b38781c12345dc0c28c39170bde3e657694ba96e5a3f519c0065f7fbe"
    },
    "tools/modules/tests/equivalence.py": {
        "bytes": 2545,
        "sha256": "20bfb6c5e8d57c0a3b474a2c38bd2e700f2b3b44805f1d17d61096a82b135c22"
    },
    "tools/modules/tests/fixtures.py": {
        "bytes": 2525,
        "sha256": "721588e0fd8ff9f4e60fa8d96047c7b461c4b2854c46217f73a5b61963966719"
    },
    "tools/modules/tests/observe_flat.py": {
        "bytes": 2292,
        "sha256": "79305c1d817bb0702b8ad0777f9bd62f82737134f4e850f9ad8d2cc990b4b0b0"
    },
    "tools/owned_modules/bootstrap_native.py": {
        "bytes": 9674,
        "sha256": "f266649202aa433e489bbbed1dc85eec65f9b838159ad9827e7209fccca48782"
    },
    "tools/owned_modules/borrowed_linker_additions.txt": {
        "bytes": 9497,
        "sha256": "c780a60a420eeac8ccdfdd20ea345fdd280e23792b2e6b67177f5c1fc8f09890"
    },
    "tools/owned_modules/build_module_compiler.py": {
        "bytes": 13438,
        "sha256": "100f30829aec80caf1b333c67e936a259ae96eb08010e4c04c80012025b0aa12"
    },
    "tools/owned_modules/build_module_linker.py": {
        "bytes": 7703,
        "sha256": "8daab2698df05ae6c9c3bf0100c832c2b828abccf848ecf4c2c3ec49420d03e7"
    },
    "tools/owned_modules/compile_link.py": {
        "bytes": 3203,
        "sha256": "2e21b6635d572f04778cb7d9b6102d4dde3f35d0e4d97be4fb3538a5b4b9aae7"
    },
    "tools/owned_modules/CONTRACT.md": {
        "bytes": 10991,
        "sha256": "738a8d8e36cd94edd9ce6c8a484741e409ff27178b977b4e085377c7942e9928"
    },
    "tools/owned_modules/module_compiler_additions.txt": {
        "bytes": 5030,
        "sha256": "2672ff04f50027c7310f9e7eb976aedbfb7db4d8d60d2d01d2b3c7e0436d4485"
    },
    "tools/owned_modules/module_linker_additions.txt": {
        "bytes": 9621,
        "sha256": "31188b3589f98b2955d7ad2522aa6c9bffbe30c71fd042fa739a695c082fad90"
    },
    "tools/owned_modules/profile.json": {
        "bytes": 10820,
        "sha256": "79eed3cb308a1a38e8312ebdcc14bc8da4cca45a6119915f51a904bdfa792eb8"
    },
    "tools/owned_modules/qualify.py": {
        "bytes": 4842,
        "sha256": "cca5879738cc9d0aac8cca159d254d57ea42d579f63471b3b44866ac911d8c48"
    },
    "tools/owned_modules/README.md": {
        "bytes": 3742,
        "sha256": "f6e9e3f7eca9d0e23333d448ac441b5fd35f0c52c86c4ebf905efd967ee1e4ac"
    },
    "tools/owned_modules/rebuild.py": {
        "bytes": 5004,
        "sha256": "e8b59c2adf7fa66e90d9d027897314c796e44b1d17ba9021fa3af395fe709e64"
    },
    "tools/owned_modules/source-pins.sha256": {
        "bytes": 1855,
        "sha256": "37e1d04630a3502dceff49d84239dd24d5a2680715ccef3c5ae09116500762cc"
    },
    "tools/owned_modules/tests/independent_flow.py": {
        "bytes": 12750,
        "sha256": "a4d02ac5caa4c13733333b233c16342803a35f82ce55c7764affe4551af336c0"
    },
    "tools/owned_modules/tests/lifecycle_probe.py": {
        "bytes": 4476,
        "sha256": "c654abf6f0d4d80c0fddf15034dd49381f055a71e5db346aaa949e65de096929"
    },
    "tools/owned_modules/tests/observe_allocator.py": {
        "bytes": 4118,
        "sha256": "4350166f2dcd17c17a5892cd7185b0d429871d62056b49e2ee0a775660e91f6f"
    },
    "tools/owned_modules/tests/owner_fixtures.py": {
        "bytes": 4010,
        "sha256": "5bdfac8cb99678337939e0a905ca5580786327fce2933fd3146cfa94280e2ffa"
    },
    "tools/owned_modules/tests/review_allocator.py": {
        "bytes": 5597,
        "sha256": "8f23a90dc2fbfeb4c6d9598ec02d673c2c0e93d79fb7e792972ee103dc3dd00c"
    },
    "tools/owned_modules/tests/review_contracts.py": {
        "bytes": 6961,
        "sha256": "44b50b4d937024af78751a6a7c9baff114b5f280a33ebc83776fca3a72da05f0"
    },
    "tools/owned_modules/tests/review_lifecycle.py": {
        "bytes": 11378,
        "sha256": "fcb8ec74a929055561356b9c91dfb0d8ee68b8add290fad378685d6c2ab63f11"
    },
    "tools/owned_modules/tests/review_release_and_startup.py": {
        "bytes": 7360,
        "sha256": "3ff2ab7c02c2e29b4adf2e7ce143243bb7d4ce63851bd091777dc36017b8b60c"
    },
    "tools/owned_modules/tests/review_runtime.py": {
        "bytes": 3926,
        "sha256": "93bedd11fa2e4997664dfc81f2253e8baa2e3ac1a57762181ecfafd041d18cbe"
    },
    "tools/owned_sessions/build_linker.py": {
        "bytes": 10437,
        "sha256": "40bc602d20aa87008b8d357d6c1fcd214bacc78a8e4998ceb565b52971f9bb5a"
    },
    "tools/owned_sessions/client.py": {
        "bytes": 9780,
        "sha256": "dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b"
    },
    "tools/owned_sessions/close_probe_wrapper.py": {
        "bytes": 3268,
        "sha256": "accd5936c6420cf9daeb270d8418ebb8941c27e5d607c2a1ac40d1bd7a598d86"
    },
    "tools/owned_sessions/compile_link.py": {
        "bytes": 3080,
        "sha256": "1183dedf16a22b3ffa91baae1a571497af879e1f3d96bc6e95756fc1cc8a492b"
    },
    "tools/owned_sessions/entry_additions.txt": {
        "bytes": 1490,
        "sha256": "bd91a7e1cfc632c527056f30129b896de71e9d00a6a380d6e27edfbe7a8869b9"
    },
    "tools/owned_sessions/fixtures/owners.hepta": {
        "bytes": 651,
        "sha256": "819581f1db83a7bc987acd14e1f7f0eff8ccc316367f9eda7dbfe4003220d719"
    },
    "tools/owned_sessions/fixtures/step.hepta": {
        "bytes": 991,
        "sha256": "6a78071ebc91270f5bb8d62535349e8b565f890fdcc1429f3ac980a0e7d016ab"
    },
    "tools/owned_sessions/link_service.py": {
        "bytes": 3474,
        "sha256": "c869ccf6bc50314a806a6eebc3682b84aa59a8c1fe926c152f3f8d463b50dbd6"
    },
    "tools/owned_sessions/native_build.py": {
        "bytes": 3303,
        "sha256": "be9561f1f7405d29dbcf247a3099cde35d76f5c1cf06a40bdd6580b8aebf4197"
    },
    "tools/owned_sessions/profile.json": {
        "bytes": 14235,
        "sha256": "c7389eeaa711491230dc047a553dbffa908ed7015b44136f1c84eb5ad0b08ce6"
    },
    "tools/owned_sessions/QUALIFICATION.md": {
        "bytes": 7541,
        "sha256": "3e61572cbc1d96ec1721887ac7e0e166e3bff545bca09eb09094ae551f824237"
    },
    "tools/owned_sessions/qualify.py": {
        "bytes": 6010,
        "sha256": "604d63e075ead34219738553e9d2ea53ba2ec9702ec6d6ef433be6941d250577"
    },
    "tools/owned_sessions/README.md": {
        "bytes": 4279,
        "sha256": "b4c9a32d02ccba9e9105b311d4928fcebf179d4886914a9c479c92e01f562ce0"
    },
    "tools/owned_sessions/rebuild.py": {
        "bytes": 4274,
        "sha256": "df2e6f0c86958b2f9a6dd728a12669be299aa8f2baf2bcc3516344e0542c3bbe"
    },
    "tools/owned_sessions/signal_wrapper.py": {
        "bytes": 4459,
        "sha256": "f3d413c8e3058a01f676c851e263c352d7e464120882625b420789aa88a0d006"
    },
    "tools/owned_sessions/source-pins.sha256": {
        "bytes": 1743,
        "sha256": "f3739c684dd1a91eebff10add33b8f63a0d65b251447f7d4e8ade9c5e5f1979f"
    },
    "tools/owned_sessions/test_real_signals.py": {
        "bytes": 9951,
        "sha256": "a7c0e0e2a539e51816227373ace45f899958a7ffc8df8738e282db2cae24e0f6"
    },
    "tools/owned_sessions/test_result_bounds.py": {
        "bytes": 6424,
        "sha256": "2d50c2e21800d249e2ff58599251ed3ad6f6c72de254cbc18b8578ec4afb72bc"
    },
    "tools/owned_sessions/test_transport.py": {
        "bytes": 11633,
        "sha256": "28c4512fdf3ff52647c37b207a5aef3c29f6b478389818b5abcdd9f2852cabc1"
    },
    "tools/owned_sessions/tests/entries.py": {
        "bytes": 8913,
        "sha256": "4f993449472a840325376e041003b01e18b0f6c4c0445c1da6f2cd1326ce3b08"
    },
    "tools/owned_sessions/wrapper-source-manifest.json": {
        "bytes": 1606,
        "sha256": "8aa26c978c4a2fdd61e9200ae1d2cd5d54fedfcc0af922dbbd98aaf4e30ee3cd"
    },
    "tools/owned_sessions/wrapper.py": {
        "bytes": 8612,
        "sha256": "ab66f4ca7308799df362a281f255709c2d3bb9ace61d97dd0edb7da0ee73438e"
    },
    "tools/stack_budget/adapt.py": {
        "bytes": 19026,
        "sha256": "34dd29a5304383d32f3626cbb058321689f3c263053c848000277ee6f7c480e4"
    },
    "tools/stack_budget/bootstrap.py": {
        "bytes": 8948,
        "sha256": "8708f964de9c8812f94485e9841dede00d52af1c17225a496da2665a2e141f2b"
    },
    "tools/stack_budget/compile_application.py": {
        "bytes": 5788,
        "sha256": "8bebdfefb81f4da1db0422564a94d2835a59a46ee62156d4452e84e15478e73d"
    },
    "tools/stack_budget/compiler_additions.txt": {
        "bytes": 1599,
        "sha256": "6f43b58822aed620208b4d7300c704ce0fe9caf6cda23218a7797076f9584f96"
    },
    "tools/stack_budget/CONTRACT.md": {
        "bytes": 10380,
        "sha256": "53d5ac741576fa47f4ae9376b6c40dbd2f1db2e61c703085740f6abef63caca2"
    },
    "tools/stack_budget/inspect_stack.py": {
        "bytes": 4962,
        "sha256": "71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92"
    },
    "tools/stack_budget/linker_additions.txt": {
        "bytes": 9373,
        "sha256": "c0820dfdf7d274e3503381b3f5524d842dcd9c6f760c7118399658bc2e335730"
    },
    "tools/stack_budget/machine_additions.txt": {
        "bytes": 10326,
        "sha256": "12fbfd3747ddfd62ddec44ed24986e9db85ae8956f4456f4dc8ccbf3918b7492"
    },
    "tools/stack_budget/profile.json": {
        "bytes": 12361,
        "sha256": "c09ea156d0c5f52c4e71ed2dd8d5457acb34339575b174fcb8ca993d633bbcd3"
    },
    "tools/stack_budget/qualify_application.py": {
        "bytes": 7018,
        "sha256": "fb08f832403e1a6402b08022c01c6562663b46a4c0421222b8b3d26bc7c3ba15"
    },
    "tools/stack_budget/qualify.py": {
        "bytes": 5170,
        "sha256": "4a1b40682311e184c770942b50e809ba0a14e4b999f62a3f93694676064f23ab"
    },
    "tools/stack_budget/README.md": {
        "bytes": 7167,
        "sha256": "91d6529ec16359983f09d92a2329973843c61c18b25c45bea78d2d45a4f01490"
    },
    "tools/stack_budget/rebuild.py": {
        "bytes": 4262,
        "sha256": "cd979a6d3116a4ba45e30b953f724c1551456dd2cb0cefbeca18b03954dd40c2"
    },
    "tools/stack_budget/source-pins.sha256": {
        "bytes": 1465,
        "sha256": "c189797c052bb9da40805de56ce970a609b760dd0699a1aee666e5d6ddb47365"
    },
    "tools/stack_budget/startup.py": {
        "bytes": 6007,
        "sha256": "89e57b1da4b00e239a456595d88d7bd9a83cfad22ff4d2584a5ea584f3cb460a"
    },
    "tools/stack_budget/test_binding.py": {
        "bytes": 15248,
        "sha256": "c70780f013bfa47a4ecb857be73ec779eb07b743e943ae3d05f127cd7a89a40f"
    },
    "tools/stack_budget/test_dirty.py": {
        "bytes": 4815,
        "sha256": "4de0cb8cd15ca7e846bba0e10927a0cf8ce4e6424c204e92f29355a47e582795"
    },
    "tools/stack_budget/test_large.py": {
        "bytes": 7138,
        "sha256": "b18bd77723d97af20ca39ca1e145bd0b4c74eed69579611b47f712083d276b5d"
    },
    "tools/stack_budget/test_stack.py": {
        "bytes": 17211,
        "sha256": "de1a0a02da7005581a45989491a22ac37f1d1028a46960ceab7fd9f62b4786e9"
    },
    "validation/native-modules.json": {
        "bytes": 348007,
        "sha256": "d50f0b3c1c54007fdb1675e6fbd984108c0dcbec281cdad872a3e2d735c2af0b"
    },
    "validation/native-owned-modules.json": {
        "bytes": 94222,
        "sha256": "e5dd2b24d0847fee3860a24a102b2106cf24a1d33caf61f40f9ec46ca6c3a7a6"
    },
    "validation/native-owned-sessions.json": {
        "bytes": 88301,
        "sha256": "022bf96822a4526207922172233c42e3419b86dfc6aa7060a9af2b49967e6fff"
    },
    "validation/native-stack-budget.json": {
        "bytes": 513199,
        "sha256": "c0c9a7742cbb17238c83179e3b97e61a4576c6e7767ecdb1f731acb7c2f356c4"
    },
    "validation/owned-module-package.sha256": {
        "bytes": 2483,
        "sha256": "71431037074b5677c34ef7f58b54eeafae5e72b1d1176beed1e0af6218affd5d"
    },
    "validation/owned-session-package.sha256": {
        "bytes": 2394,
        "sha256": "7e7bf68f3c9d6bf9252c7544f50f36e3c8e3570da4fe3259efa7f7c421cd0263"
    },
    "validation/stack-budget-package.sha256": {
        "bytes": 2013,
        "sha256": "134eabba13ff5b9edc17cb1207c1173b7bf59719c0683e175902b30676d82f8e"
    }
}


def need(ok, message):
    if not ok:
        raise AssertionError("complete canonical2483 backward422 sources: " + message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def encoded(value):
    return (json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n").encode()


def load(path, raw):
    path = Path(path).resolve(strict=True)
    name = "canonical422_source_" + hashlib.sha256(str(path).encode()).hexdigest()[:20]
    value = types.ModuleType(name)
    value.__file__ = str(path)
    sys.modules[name] = value
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value


def transform(original, edits):
    """Positions are recorded after each previous literal occurrence replacement."""
    current, positions = original, []
    for edit in edits:
        before, after, count = edit["before"].encode(), edit["after"].encode(), edit["count"]
        need(before and after and before != after and type(count) is int and count > 0
             and current.count(before) == count, "whole edit multiplicity")
        cursor = 0
        for _ in range(count):
            at = current.index(before, cursor)
            positions.append([at, before.decode(), after.decode()])
            current = current[:at] + after + current[at + len(before):]
            cursor = at + len(after)
    restored = current
    for at, before, after in reversed(positions):
        before, after = before.encode(), after.encode()
        need(restored[at:at + len(after)] == after, "exact sequential occurrence inverse")
        restored = restored[:at] + before + restored[at + len(after):]
    need(restored == original, "complete original positional inverse")
    global_inverse = current
    for edit in reversed(edits):
        before, after = edit["before"].encode(), edit["after"].encode()
        need(global_inverse.count(after) == edit["count"], "whole global inverse multiplicity")
        global_inverse = global_inverse.replace(after, before)
    need(global_inverse == original, "complete original global inverse")
    return current, positions


def definition(raw, qualified):
    names = qualified.split(".")
    nodes = ast.parse(raw).body
    selected = None
    for index, name in enumerate(names):
        matches = [node for node in nodes
                   if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))
                   and node.name == name]
        need(len(matches) == 1, "one entire declared source definition: " + qualified)
        selected = matches[0]
        if index + 1 < len(names):
            nodes = selected.body
    return b"".join(raw.splitlines(keepends=True)[selected.lineno - 1:selected.end_lineno])


def whole(original, current, item):
    need(identity(original) == item["original"] and identity(current) == item["derived"],
         "both complete source identities")
    emitted, positions = transform(original, item["edits"])
    need(emitted == current and positions == item["positions"],
         "all and only the declared whole-source edits at their original sequential positions")
    protected = {}
    for name, pin in item["protected_definitions"].items():
        before, after = definition(original, name), definition(current, name)
        need(before == after and identity(before) == pin,
             "complete original function or class retained: " + name)
        protected[name] = pin
    return dict(original=item["original"], current=item["derived"],
                edits=len(item["edits"]), positions=len(positions),
                whole_forward=True, whole_position_inverse=True, whole_global_inverse=True,
                protected_complete_definitions=protected)


def code_record(code):
    def constant(value):
        if isinstance(value, types.CodeType):
            return dict(type="code", value=code_record(value))
        if value is None:
            return dict(type="None")
        if value is Ellipsis:
            return dict(type="Ellipsis")
        if type(value) is bool:
            return dict(type="bool", value=value)
        if type(value) is int:
            return dict(type="int", decimal=str(value))
        if type(value) is float:
            return dict(type="float", IEEE754_binary64=struct.pack(">d", value).hex())
        if type(value) is complex:
            return dict(type="complex", real=struct.pack(">d", value.real).hex(),
                        imaginary=struct.pack(">d", value.imag).hex())
        if type(value) is str:
            return dict(type="str", value=value)
        if type(value) is bytes:
            return dict(type="bytes", value=value.hex())
        if type(value) is tuple:
            return dict(type="tuple", values=[constant(item) for item in value])
        if type(value) is frozenset:
            values = [constant(item) for item in value]
            return dict(type="frozenset", values=sorted(values, key=lambda item:
                json.dumps(item, sort_keys=True, separators=(",", ":"), allow_nan=False)))
        raise AssertionError(("unknown immutable source constant", type(value).__name__))
    fields = ("co_argcount", "co_posonlyargcount", "co_kwonlyargcount", "co_nlocals",
        "co_stacksize", "co_flags", "co_name", "co_qualname", "co_firstlineno", "co_filename",
        "co_names", "co_varnames", "co_freevars", "co_cellvars")
    result = {name: getattr(code, name) for name in fields}
    for name in ("co_code", "co_lnotab", "co_linetable", "co_exceptiontable"):
        result[name] = getattr(code, name).hex()
    result["co_consts"] = [constant(item) for item in code.co_consts]
    need(len(result) == 19, "every declared immutable CodeType field is represented")
    return result


def live_code(module, raw, filename):
    """Check all declared live callables, preserving nested CodeTypes and decorators."""
    filename = str(Path(filename).resolve(strict=True))
    tree = ast.parse(raw, filename=filename)
    root = compile(raw, filename, "exec", dont_inherit=True, optimize=0)
    constants = {}
    def collect(code):
        for value in code.co_consts:
            if isinstance(value, types.CodeType):
                key = (value.co_qualname, value.co_firstlineno, value.co_name)
                constants.setdefault(key, []).append(value)
                collect(value)
    collect(root)
    facts, aliases = {}, {}
    def admit(actual, node, label):
        if isinstance(actual, types.MethodType):
            actual = actual.__func__
        need(isinstance(actual, types.FunctionType), "actual complete declared callable: " + label)
        decorators = getattr(node, "decorator_list", [])
        if decorators:
            need(len(decorators) == 1 and ast.unparse(decorators[0]) == "contextlib.contextmanager"
                 and hasattr(actual, "__wrapped__")
                 and actual.__code__.co_filename == contextlib.contextmanager.__code__.co_filename,
                 "only the original documented contextmanager decorator")
            actual = actual.__wrapped__
        need(isinstance(actual, types.FunctionType) and actual.__code__.co_filename == filename,
             "actual callable retains its complete physical source filename")
        key = (actual.__code__.co_qualname, actual.__code__.co_firstlineno, actual.__code__.co_name)
        need(key in constants, "one exact complete compiled callable")
        observed = code_record(actual.__code__)
        matches = [code_record(candidate) for candidate in constants[key]
                   if code_record(candidate) == observed]
        need(len(matches) == 1,
             "all19 actual code fields, constant bits and nested code fields match: " + label)
        expected = matches[0]
        facts[label] = identity(encoded(expected))
    def visit(nodes, scope, prefix=""):
        for node in nodes:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                admit(getattr(scope, node.name), node, prefix + node.name)
            elif isinstance(node, ast.ClassDef):
                current = getattr(scope, node.name)
                need(isinstance(current, type), "actual declared class remains a class")
                visit(node.body, current, prefix + node.name + ".")
            elif isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
                name = node.targets[0].id
                if isinstance(node.value, ast.Lambda):
                    admit(getattr(scope, name), node.value, prefix + name)
                elif isinstance(node.value, ast.Name) and hasattr(scope, node.value.id):
                    original = getattr(scope, node.value.id)
                    if isinstance(original, (types.FunctionType, types.MethodType)):
                        need(getattr(scope, name) is original, "complete original callable alias: " + prefix + name)
                        aliases[prefix + name] = prefix + node.value.id
            elif isinstance(node, (ast.If, ast.For, ast.AsyncFor, ast.While, ast.With, ast.AsyncWith, ast.Try, ast.TryStar)):
                visit(node.body, scope, prefix)
                visit(getattr(node, "orelse", []), scope, prefix)
                visit(getattr(node, "finalbody", []), scope, prefix)
                for handler in getattr(node, "handlers", []):
                    visit(handler.body, scope, prefix)
    visit(tree.body, module)
    need(facts, "nonempty complete declared callable population")
    return dict(source=identity(raw), callables=facts, aliases=aliases,
                all19_CodeType_fields_equal=True,
                nested_CodeTypes_and_IEEE_constant_bits_equal=True,
                actual_numerical_functions_invoked=False)

def steps(raw):
    text = raw.decode()
    matches = list(re.finditer(r"^      - name: (.+)\n", text, re.M))
    names = [match.group(1) for match in matches]
    need(len(names) == len(set(names)) and names, "complete unique named workflow stages")
    return {match.group(1): text[match.start():matches[index + 1].start()
            if index + 1 < len(matches) else len(text)].encode()
            for index, match in enumerate(matches)}


def workflow(read, expected_pins):
    ledger = json.loads(read(HERE / "workflow-edits.json"))
    need(ledger["schema"] == "heptatorch.canonical2483.backward422.workflow-source-inverse.v1"
         and ledger["path"] == ORIGINAL_WORKFLOW and ledger["current_path"] == WORKFLOW,
         "one exact complete scheduling-template workflow and independent backward receiver")
    original = read(ROOT / ORIGINAL_WORKFLOW, ledger["original"])
    current = read(ROOT / WORKFLOW, ledger["derived"])
    emitted, positions = transform(original, ledger["edits"])
    need(emitted == current and positions == ledger["positions"],
         "entire workflow forward, sequential inverse and global inverse")
    old_steps = steps(original)
    remapped = steps(original.replace(b"hia-canonical-leaf2483-original95",
                                     b"hia-canonical-leaf2483-backward422"))
    current_steps = steps(current)
    need(len(old_steps) == 22 and len(current_steps) == 17
         and current.count(b"timeout-minutes: 360") == 1,
         "one independent complete backward422 workflow with the unchanged six-hour job boundary")
    preserved = {}
    for name, fact in ledger["complete_preserved_steps"].items():
        need(name in remapped and name in current_steps
             and remapped[name] == current_steps[name] and identity(current_steps[name]) == fact,
             "entire reused original construction or publication stage: " + name)
        preserved[name] = fact
    need(set(preserved) == {
        "Check out the pinned HIA compiler source",
        "Rebuild the pinned compiler and both required native linkers",
        "Reconstruct every complete original2483 source ancestor under the original source-only deadline",
        "Build the canonical-leaf2483 candidate twice with the original native deadlines",
        "Upload complete source build reference and replay evidence",
        "Retry a failed evidence upload once"},
        "every reusable original complete cold/toolchain and artifact-publication stage is retained")
    cold_names = (
        "Reconstruct every complete original2483 source ancestor under the original source-only deadline",
        "Build the canonical-leaf2483 candidate twice with the original native deadlines",
        "Admit every full canonical-leaf2483 source and both cold images without numerical qualification",
    )
    need(set(ledger["canonical_cold_step_inverses"]) == set(cold_names),
         "all three entire source and cold-admission stages carry full explicit inverses")
    cold = {name: whole(old_steps[name], current_steps[name],
                       ledger["canonical_cold_step_inverses"][name]) for name in cold_names}
    pairs = re.findall(r"^\s*([0-9a-f]{64}) ([^\s]+)\s*$", current.decode(), re.M)
    actual_pins = {path: digest for digest, path in pairs}
    need(len(actual_pins) == len(pairs) == len(expected_pins)
         and actual_pins == {path: fact["sha256"] for path, fact in expected_pins.items()}
         and ledger["new_complete_source_pins"] == actual_pins,
         "one complete literal pin for every original source, receiver source and full source ledger")
    checkout = current_steps["Check out every complete original and current backward source"].decode()
    sparse = checkout.split("          sparse-checkout: |\n", 1)[1]
    roots = [line.strip() for line in sparse.splitlines() if line.startswith("            ") and line.strip()]
    archive = current_steps["Preserve complete original inputs actual streams all physical records and partial failures"].decode()
    retained = re.findall(r"--include workspace/([^\s]+)", archive)
    def covered(path, locations):
        return any(path == root or path.startswith(root + "/") for root in locations)
    required_paths = set(expected_pins) | {WORKFLOW, (HERE / "workflow-edits.json").relative_to(ROOT).as_posix()}
    need(all(covered(path, roots) and covered(path, retained) for path in required_paths),
         "every complete input, workflow and inverse is present in checkout and the final archive")
    need(ledger["all_original_backward_numerical_Owner_version_error_resource_and_reference_gates_retained"] is True
         and ledger["original_child_timeout_seconds"] == 1800 and ledger["original_family_workers"] == 2
         and ledger["ancestry_source_timeout_seconds"] == 7200
         and ledger["candidate_stage_deadlines_seconds"] == [600, 600, 7200, 7200]
         and ledger["current_cold_images"] == 2 and ledger["current_native_tool_processes"] == 90
         and ledger["job_timeout_minutes"] == 360
         and ledger["original422_official_CI_success_claimed"] is False
         and ledger["scheduling_template_original95_qualification_transferred"] is False
         and ledger["old_numerical_qualification_transferred"] is False,
         "all actual backward populations and original deadlines remain required on the new image")
    need(current.count(b"--timeout 1800") == 3 and current.count(b"--workers 2") == 1
         and current.count(b'tests/canonical_leaf2483_backward422_v1/finite284.py --application') == 1
         and current.count(b'tests/canonical_leaf2483_backward422_v1/family94.py --application') == 1
         and current.count(b'tests/canonical_leaf2483_backward422_v1/native44.py --application') == 1
         and b'--reference-root "$root/prepared/references/fresh30"' in current
         and b'--reference-root "$root/prepared/references"' in current
         and b'--finite284 "$root/evidence/finite284"' in current
         and b'--family94 "$root/evidence/family94"' in current
         and b'--native44 "$root/evidence/native44"' in current
         and b'--case ' not in current and b'continue-on-error: true' in current
         and current.count(b"continue-on-error: true") == 2,
         "all three whole original CLI populations and independent full readback; only artifact upload can retry")
    return dict(original=ledger["original"], current=ledger["derived"],
        whole_forward=True, whole_position_inverse=True, whole_global_inverse=True,
        edits=len(ledger["edits"]), positions=len(positions), original_steps=22, current_steps=17,
        complete_preserved_steps=preserved, complete_canonical_cold_step_inverses=cold,
        complete_literal_pins=len(actual_pins), checkout_and_archive_paths=len(required_paths),
        original_child_timeout_seconds=1800, original_family_workers=2,
        ancestry_source_timeout_seconds=7200, candidate_stage_deadlines_seconds=[600, 600, 7200, 7200],
        job_timeout_minutes=360, historical_or_template_qualification_transferred=False)


def check(inputs=None):
    need(__debug__ and not sys.flags.optimize, "complete unoptimized source predicates")
    records, blobs = {}, {}
    def read(path, expected=None):
        path = Path(path).resolve(strict=True)
        need(path.is_relative_to(ROOT) and not path.is_symlink(), "ordinary complete repository source")
        before = path.lstat()
        need(stat.S_ISREG(before.st_mode), "whole ordinary source file")
        raw = path.read_bytes()
        after = path.lstat()
        fields = ("st_dev", "st_ino", "st_size", "st_mode", "st_nlink", "st_mtime_ns", "st_ctime_ns")
        need(all(getattr(before, key) == getattr(after, key) for key in fields), "stable whole source read")
        fact = identity(raw)
        if isinstance(expected, str):
            expected = dict(sha256=expected)
        need(expected is None or all(fact[key] == value for key, value in expected.items()),
             "complete frozen source identity: " + str(path.relative_to(ROOT)))
        relative = path.relative_to(ROOT).as_posix()
        need(records.setdefault(relative, fact) == fact, "unchanged complete repeated source")
        blobs[relative] = raw
        if path.suffix == ".py":
            ast.parse(raw, filename=str(path))
            compile(raw, str(path), "exec", dont_inherit=True, optimize=0)
        if inputs is not None:
            inputs.read(path, fact)
        return raw
    for path, pin in SUPPORT_PINS.items():
        read(ROOT / path, pin)
    ledger_raw = read(HERE / "source-edits.json")
    ledger = json.loads(ledger_raw)
    need(ledger["schema"] == "heptatorch.canonical2483.backward422.receiving-source-inverses.v1"
         and set(ledger["required_python"]) == REQUIRED_PYTHON and len(REQUIRED_PYTHON) == 8
         and set(ledger["files"]) == RECEIVED_FILES and len(RECEIVED_FILES) == 7
         and set(ledger["support"]) == NEW_SUPPORT_FILES and len(NEW_SUPPORT_FILES) == 7
         and ledger["complete_existing_source_pins"] == SUPPORT_PINS
         and ledger["original_numerical_recipes_and_expected_values_unchanged"] is True
         and ledger["old_numerical_qualification_transferred"] is False,
         "entire isolated eight-module receiver, seven whole original inverses and seven new support files")
    discovered = {path.relative_to(ROOT).as_posix() for path in HERE.glob("*.py")}
    need(discovered == REQUIRED_PYTHON, "no missing or extra receiving Python producer")
    inverses = {}
    for path, item in ledger["files"].items():
        need(item["current_path"] == path, "exact full receiving source locator")
        inverses[path] = whole(read(ROOT / item["path"], item["original"]),
                               read(ROOT / path, item["derived"]), item)
    for path, fact in ledger["support"].items():
        read(ROOT / path, fact)
    modules, callables = {}, {}
    for path in sorted(REQUIRED_PYTHON):
        raw = read(ROOT / path)
        module = load(ROOT / path, raw)
        modules[Path(path).name] = module
        callables[path] = live_code(module, raw, ROOT / path)
    binding, prepare = modules["binding.py"], modules["prepare.py"]
    need(binding.SOURCE == dict(bytes=7734059, sha256=SOURCE)
         and binding.NATIVE == dict(bytes=9396224, sha256=IMAGE)
         and binding.CANONICAL_PIN == SUPPORT_PINS[binding.CANONICAL]
         and binding.PHYSICAL_PIN == SUPPORT_PINS[binding.PHYSICAL],
         "actual current source/native identity and unchanged complete canonical admission boundary")
    original_rows, reference_rows, lock_pins = prepare.inventories()
    need(len(original_rows) == 79 and len(reference_rows) == 23
         and ledger["original_input_files"] == original_rows
         and ledger["historical_actual_reference_files"] == reference_rows
         and all(SUPPORT_PINS[path] == pin for path, pin in original_rows.items()),
         "every original numerical producer, fixture and historical actual reference retained")
    lock_checks = {}
    for name in prepare.LOCKS:
        current_path = HERE / (name + "-inputs.json")
        original_path = ROOT / "tests/triangle_integrated_backward_v1" / (name + "-inputs.json")
        old, current = json.loads(read(original_path)), json.loads(read(current_path))
        unchanged = set(old) - {"schema", "source_sha256", "native_sha256", "qualification_sources"}
        need(set(old) == set(current) and all(current[key] == old[key] for key in unchanged)
             and current["source_sha256"] == SOURCE and current["native_sha256"] == IMAGE
             and current["original_source_edits"] == 0
             and current["qualification_sources"] == dict(old["qualification_sources"], **{
                 binding.CANONICAL: binding.CANONICAL_PIN,
                 binding.PHYSICAL: binding.PHYSICAL_PIN,
                 (HERE / "binding.py").relative_to(ROOT).as_posix(): identity(read(HERE / "binding.py"))}),
             "all and only the explicit image-admission additions to each whole original input lock")
        lock_checks[name] = dict(source=lock_pins[name], original_inputs=len(current["original_sources"]),
            historical_actual_reference_files=len(current.get("actual_reference_files", {})),
            unchanged_fields=sorted(unchanged), original_source_edits=0)
    original_family = load(ROOT / "tests/triangle_integrated_backward_v1/family94.py",
                          read(ROOT / "tests/triangle_integrated_backward_v1/family94.py"))
    need(modules["family94.py"].GATES == original_family.GATES
         and list(original_family.GATES) == ["branching12", "ieee52", "isolation8", "interleaving6", "empty16"]
         and [row[4] for row in original_family.GATES.values()] == [12, 52, 8, 6, 16],
         "all five original family gates, statuses, interfaces and populations remain complete")
    for name in ("finite284.py", "family94.py", "native44.py"):
        raw = read(HERE / name)
        need(raw.count(b'parser.add_argument("--timeout", type=int, default=1800)') == 1,
             "original complete numerical-child deadline remains1800 seconds")
    need(read(HERE / "family94.py").count(b'parser.add_argument("--workers", type=int, default=2)') == 1,
         "original two-worker family scheduling remains unchanged")
    finite_path = ROOT / "tests/typed_backward_original_finite_v1/run.py"
    finite = load(finite_path, read(finite_path))
    frozen, original_inventory = finite.frozen(ROOT)
    finite_counts, original_callable_sources = {}, {}
    for kind, total, supported in (("leaf", 136, 120), ("chain", 148, 132)):
        cases, model, rows = frozen[kind]
        raw = read(ROOT / "tests" / ("typed_backward_" + kind + "_v1") / "recipes.jsonl")
        need(len(rows) == total and rows == [json.loads(line) for line in raw.splitlines()]
             and sum(row["implementation_domain"] == "supported" for row in rows) == supported
             and [row["index"] for row in rows] == list(range(total))
             and [row["index"] for row in rows if row["refusal"] in ("nan_seed", "infinite_seed")]
                 == finite.MIGRATIONS[kind],
             "whole original recipe constructor, ordered population and declared nonfinite migrations")
        finite_counts[kind] = dict(cases=total, original_finite=supported,
                                  explicit_nonfinite_migrations=4, retained_refusals=total-supported-4)
        for label, module in (("cases.py", cases), ("model.py", model)):
            path = ROOT / "tests" / ("typed_backward_" + kind + "_v1") / label
            original_callable_sources[path.relative_to(ROOT).as_posix()] = live_code(module, read(path), path)
    need(finite_counts == json.loads(read(HERE / "finite284-inputs.json"))["expected_counts"],
         "all original136+148 numerical success, refusal and nonfinite populations")
    for relative, fact in original_inventory.items():
        raw = read(ROOT / "tests" / relative)
        need(dict(**identity(raw), git_blob_sha1=hashlib.sha1(
             b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()) == fact,
             "whole original eight-file SHA256 and Git-blob recipe/model inventory")

    download_item = json.loads(read(HERE / "download-source.json"))
    old_download = read(ROOT / download_item["path"], download_item["original"])
    derived_download, download_positions = transform(old_download, download_item["edits"])
    need(len(download_item["edits"]) == 1 and len(download_item["protected_definitions"]) == 18
         and download_positions == download_item["positions"],
         "only one whole artifact-constant substitution in the complete original downloader")
    need(set(ledger["virtual_sources"]) == {"download", "physical", "native44"}
         and ledger["virtual_sources"]["download"] == download_item,
         "all three complete original virtual reader/admission sources have explicit inverses")
    download_inverse = whole(old_download, derived_download, download_item)
    download_module, download_source, downloader_proof = prepare.downloader()
    need(download_source == derived_download and download_module.ARTIFACT == prepare.ARTIFACT,
         "the preparation code uses exactly the complete original download-only body")
    historical_origin = prepare.historical_origin()
    need(historical_origin["artifact"] == prepare.ARTIFACT
         and historical_origin["original_capture_success"] is True,
         "the original complete official reference success and archive are retained as historical data")

    replay_path = ROOT / "tools/ci/typed_view_chain218_2077_add_v1/native/replay.py"
    old_replay_wrapper = ROOT / "tests/triangle_integrated_backward_v1/native44_replay.py"
    old_replay = load(old_replay_wrapper, read(old_replay_wrapper))
    original_derived, original_replay_proof = old_replay.derive(replay_path)
    current_derived, current_replay_proof = modules["native44_replay.py"].derive(replay_path)
    need(original_derived == current_derived and original_replay_proof == current_replay_proof
         and current_replay_proof["complete_original_inverse"] is True
         and current_replay_proof["original_comparison_and_replay_body_edits"] == 0
         and current_replay_proof["original_math_owner_wire_lifetime_predicates_unchanged"] is True,
         "whole original native44 replay source and exact original preparation boundary are retained")

    native44_whole_inverse = whole(read(replay_path), current_derived, ledger["virtual_sources"]["native44"])

    physical_path = ROOT / binding.PHYSICAL
    physical_raw = read(physical_path, binding.PHYSICAL_PIN)
    before = ('LINKER_SHA = "' + binding.OLD_LINKER + '"').encode()
    after = ('LINKER_SHA = "' + binding.IMAGE16 + '"').encode()
    need(physical_raw.count(before) == 1 and after not in physical_raw, "one original physical-reader tool constant")
    physical_derived = physical_raw.replace(before, after, 1)
    need(physical_derived.count(after) == 1 and physical_derived.replace(after, before, 1) == physical_raw,
         "every original physical-reader source byte recovers from the one declared tool-identity substitution")
    old_physical = load(physical_path, physical_raw)
    current_physical = load(physical_path, physical_derived)
    physical_functions = {}
    for node in ast.parse(physical_raw).body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            name = node.name
            need(definition(physical_raw, name) == definition(physical_derived, name)
                 and code_record(getattr(old_physical, name).__code__) ==
                     code_record(getattr(current_physical, name).__code__),
                 "every entire original physical-reader function and all19 CodeType fields unchanged: " + name)
            physical_functions[name] = identity(definition(physical_raw, name))
    need(physical_functions and current_physical.LINKER_SHA == binding.IMAGE16,
         "the full unchanged original physical reader selects the independently bound image16 linker")
    physical_whole_inverse = whole(physical_raw, physical_derived, ledger["virtual_sources"]["physical"])
    expected_pins = dict(SUPPORT_PINS)
    expected_pins.update({path: item["derived"] for path, item in ledger["files"].items()})
    expected_pins.update(ledger["support"])
    expected_pins[(HERE / "source-edits.json").relative_to(ROOT).as_posix()] = identity(ledger_raw)
    wf = workflow(read, expected_pins)
    for relative, pin in list(records.items()):
        need(identity((ROOT / relative).read_bytes()) == pin, "every complete original and receiving source unchanged")
    need("torch" not in sys.modules, "source admission imports no reference runtime")
    result = dict(schema="heptatorch.canonical2483.backward422.complete-receiving-source-proof.v1",
        status="PASS_COMPLETE_CANONICAL2483_BACKWARD422_RECEIVING_SOURCES_ONLY",
        source_sha256=SOURCE, expected_native_sha256=IMAGE, functions=2483, cold_units=44,
        complete_python_sources=8, complete_receiving_inverse_count=7,
        complete_source_inverses=inverses, actual_complete_callable_CodeTypes=callables,
        original_recipe_callable_CodeTypes=original_callable_sources, all19_CodeType_fields_checked=True,
        complete_original_input_locks=lock_checks, original_source_files=79, historical_reference_files=23,
        original_primary_cases=422, original_finite_counts=finite_counts,
        original_family_gates=original_family.GATES,
        original_native44_counts=dict(supported_lifetimes=26, native_domain_refusal_children=4, native_control_children=14),
        original_extra_empty_refusal_sessions=2, expected_actual_native_sessions=424,
        original_child_timeout_seconds=1800, original_family_workers=2,
        complete_original_reference_download_inverse=download_inverse,
        complete_download_module=downloader_proof, complete_historical_reference_origin=historical_origin,
        complete_original_native44_replay_inverse=current_replay_proof,
        complete_original_native44_whole_source_inverse=native44_whole_inverse,
        complete_original_physical_whole_source_inverse=physical_whole_inverse,
        complete_original_physical_reader_inverse=dict(original=identity(physical_raw), derived=identity(physical_derived),
            before=before.decode(), after=after.decode(), count=1, protected_functions=physical_functions,
            whole_original_source_inverse=True, all19_CodeType_fields_equal=True),
        complete_workflow_source_inverse=wf, files=records, all_source_inputs_unchanged=True,
        original_numerical_recipes_and_expected_values_unchanged=True,
        original_isolation_and_refusal_expectations_unchanged=True, original_OPEN_obligations_unchanged=True,
        original422_official_CI_success_claimed=False,
        native_executed=False, actual_Torch_executed=False, compiler_executed=False,
        current_cold_image_admitted=False, numerical_qualification_granted=False,
        general_autograd_qualified=False, full_pytorch_rewrite_complete=False,
        old_numerical_qualification_transferred=False)
    return json.loads(encoded(result))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = check()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        json.dump(result, stream, sort_keys=True, indent=2, allow_nan=False)
        stream.write("\n")
    print(json.dumps({key: result[key] for key in ("status", "complete_python_sources",
        "complete_receiving_inverse_count", "original_source_files", "historical_reference_files",
        "original_primary_cases", "native_executed", "actual_Torch_executed")}, sort_keys=True))


if __name__ == "__main__":
    main()
