#!/usr/bin/env python3
"""Bind complete original95 receiving sources without granting numerical qualification."""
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
ENTRY = ROOT / "tests/canonical_leaf2483_entry326_v1"
SOURCE = "43783e6332706cbf05d57f882d552b915d7a479070c93e752041e019709b7284"
IMAGE = "acd5a359169744d85c2456abcf98860aca0c9edf2d7c3073089ce345b85243dd"
ORIGINAL_WORKFLOW = ".github/workflows/hia-options-original95.yml"
WORKFLOW = ".github/workflows/hia-canonical-leaf2483-original95.yml"
REQUIRED_PYTHON = set(json.loads(r'''[
  "tests/canonical_leaf2483_entry326_v1/admission.py",
  "tests/canonical_leaf2483_entry326_v1/check.py",
  "tests/canonical_leaf2483_entry326_v1/qualify.py",
  "tests/canonical_leaf2483_entry326_v1/verify.py",
  "tests/canonical_leaf2483_original95_v1/build_binding.py",
  "tests/canonical_leaf2483_original95_v1/check.py",
  "tests/canonical_leaf2483_original95_v1/launch.py",
  "tests/canonical_leaf2483_original95_v1/plan.py",
  "tests/canonical_leaf2483_original95_v1/qualify.py",
  "tests/canonical_leaf2483_original95_v1/sources.py",
  "tests/canonical_leaf2483_original95_v1/typed_admission.py",
  "tests/canonical_leaf2483_original95_v1/typed_check.py",
  "tests/canonical_leaf2483_original95_v1/typed_successors.py",
  "tests/canonical_leaf2483_original95_v1/verify.py"
]'''))
SUPPORT_PINS = json.loads(r'''{
  ".github/workflows/hia-canonical-leaf2483-binary-family.yml": {
    "bytes": 128117,
    "sha256": "0c47aec82c309d089bc4d30bcfee4aae98a9ac283f53c9656a2989e7a565dad7"
  },
  ".github/workflows/hia-options-original326.yml": {
    "bytes": 18554,
    "sha256": "be25f39a7e1c8537a79154a64ee1aa26b460fdc1ae4bf131e9642e7cbacb7ed7"
  },
  ".github/workflows/hia-options-original95.yml": {
    "bytes": 20897,
    "sha256": "9a8d77dd25d5b70dc1a1c18d934ee16a10d26ccfd46fd53ecd6da2d1eab6550b"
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
  "tests/current_data_alias_v1/support.py": {
    "bytes": 8432,
    "sha256": "96d04134a5ab33763183d364fb8a5ebc28c94ace2dfbb41b530690b611ce0475"
  },
  "tests/current_runtime_f64_arithmetic_fe_owner.py": {
    "bytes": 10115,
    "sha256": "e8dca3371ac3e9a841e0ca3fcea2f096c4f1e9a101828844adcedb2c51954937"
  },
  "tests/current_runtime_f64_arithmetic_successor.py": {
    "bytes": 32706,
    "sha256": "6d9a7b5390992bbaaf2e11c09e874eec1b0b431062cd1ab35cd456298dec6af3"
  },
  "tests/current_runtime_f64_fixtures.py": {
    "bytes": 45079,
    "sha256": "16fc0df715400049a09cd38a00122d1f0eeb40c2a0fa5b74467dc281100d61b9"
  },
  "tests/current_runtime_f64_neg_successor.py": {
    "bytes": 11208,
    "sha256": "e5fec5f377bf36446b7480b9f58e82babedbf529c65d67a926960e8388f651da"
  },
  "tests/current_runtime_f64_readback.py": {
    "bytes": 43167,
    "sha256": "09473544f15e48e93c9dfcce5af0fb1edc3280dc868ad826b3c4a295ab5533e5"
  },
  "tests/current_runtime_half_addsub_successor.py": {
    "bytes": 51554,
    "sha256": "153badd8fba008f88fd87ebbf71388b90504fd5dedeb8a78c86f9a5e18298528"
  },
  "tests/current_runtime_half_div_successor.py": {
    "bytes": 17844,
    "sha256": "f31377a5aa6450e29bb7220c1af2e0bc1fa8a5405efe04b81c48e56cf7b3aeb8"
  },
  "tests/current_runtime_half_fe_owner.py": {
    "bytes": 10158,
    "sha256": "6723a7991039ae474409dbb7e482e2490af9a4d9e71117d7e5eff776fd7ed54c"
  },
  "tests/current_runtime_half_fixtures.py": {
    "bytes": 15960,
    "sha256": "4e8565e6aff2ce72ec3317b94317b078ced74a9f4952a1406c04e2032c852ac4"
  },
  "tests/current_runtime_half_mul_successor.py": {
    "bytes": 15752,
    "sha256": "47557e7730d00c374864d2e2948a511e86b47ae653034adaa0f776445fc556ad"
  },
  "tests/current_runtime_half_neg_successor.py": {
    "bytes": 13751,
    "sha256": "1d5a464ad7ff3ac56656cd361de2024ca77db3ead2e9da6687a043039a3a5b41"
  },
  "tests/current_runtime_half_readback.py": {
    "bytes": 50064,
    "sha256": "c5ce33f1f5a6a4673cf82db86579ec067224631917db3bc63b83fe39c889c80b"
  },
  "tests/current_runtime_process.py": {
    "bytes": 9586,
    "sha256": "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
  },
  "tests/dual_roll_actual_v1/binding.py": {
    "bytes": 13277,
    "sha256": "df107664a388096523992c9bdc0c9a784f412c7780e3b3addf604d0a9fe8054c"
  },
  "tests/f64_view/evidence.py": {
    "bytes": 17632,
    "sha256": "01dfce8c8b580241fb84ab2df62fa0d69343990ac4e93bde4dd29d5dd3104415"
  },
  "tests/f64_view/family_evidence.py": {
    "bytes": 19482,
    "sha256": "64e90c11c6453a17b82e23eeb5625ac9d4f38d3dbc0b01bd3d0da80bca2e50c1"
  },
  "tests/f64_view/legacy_successors.py": {
    "bytes": 34532,
    "sha256": "d07fcfcc0429161ea876a28259f6acc02a8cf2a7c1b8f2113f16a240a39b7dc0"
  },
  "tests/f64_view/native.py": {
    "bytes": 27876,
    "sha256": "8c2c49b9c12369e4cddfce12feb7ec9a0525208c9a9421174e0be831572ee0cb"
  },
  "tests/f64_view/reference.py": {
    "bytes": 17344,
    "sha256": "e956be929dba86755cd386fec67ec6456df06507079211630386fe7a237c53a7"
  },
  "tests/f64_view/run.py": {
    "bytes": 15265,
    "sha256": "663758824eecdc0ce6a1013cd723b61f5600db7020ab64fbbe99c5563e7a6217"
  },
  "tests/half_addsub/reference.py": {
    "bytes": 6676,
    "sha256": "32e026c2447610afd1f5128d827c02f8f47ae85c3bad596c9f8969224bddfdf9"
  },
  "tests/half_div/reference.py": {
    "bytes": 6390,
    "sha256": "d662b6146d7e4b5191a1130d3c567ec4ade0114ec2655f72864564e2f7e4eb66"
  },
  "tests/half_mul/reference.py": {
    "bytes": 5691,
    "sha256": "33fb836f2a1b556a3a4575f0f99d2e416b2c2ed1fdc525e9b7468001c766765b"
  },
  "tests/half_neg/reference.py": {
    "bytes": 5550,
    "sha256": "b6f7ee4cd1ec107800abb650ce0aabbd63fd7edbbbb642a2290c5ae4d178a2bf"
  },
  "tests/native_extensions_v3/cold_pair.py": {
    "bytes": 9857,
    "sha256": "4c61a53e3a53efc3733301f20a7d5a6cdbbfb10eb53d7c62c9e3e21f2d737b58"
  },
  "tests/numeric_predicates/run.py": {
    "bytes": 17681,
    "sha256": "e9fe4a7361cef25aca14c24ecd17c5413f058e5ccb3c35190d66b0be3b479991"
  },
  "tests/original35_data_alias_entry_v1/entry_integration.py": {
    "bytes": 10631,
    "sha256": "c71497930103160e62a2568521b81f37ff557b9c4a809b60474ca1a3be80de83"
  },
  "tests/original35_data_alias_successor_v1/options_build.py": {
    "bytes": 14109,
    "sha256": "239e648dbe4de75c6a8451e726557e40e00948cc6f4b651da63778e6ed2dbeee"
  },
  "tests/original35_data_alias_successor_v1/qualify.py": {
    "bytes": 16711,
    "sha256": "8147cd50b9970a3b4c13e4a582e81ee2f30c326415e5193ed242a14dbeaffe4e"
  },
  "tests/original35_data_alias_successor_v1/source_controls.py": {
    "bytes": 7077,
    "sha256": "eafaf2c01d90be5cdce0e8aaf379da16eb0afd621d0b6609b5db1539fba1ee5a"
  },
  "tests/original35_data_alias_successor_v1/successor.py": {
    "bytes": 14621,
    "sha256": "2279ef353ff102daa75a4a8d8e8295931cae9aa77060f75f472e85eed0df2048"
  },
  "tests/original35_entry326_v1/admission.py": {
    "bytes": 27398,
    "sha256": "12ceaf13833af9e5aa95d782adb4f707ea2d67f882e7fe4ed94a587bb8843c0e"
  },
  "tests/original35_entry326_v1/check.py": {
    "bytes": 13291,
    "sha256": "fc7f730a73e62c7a7b2133c2a833eb928a13646ca036678553dce611917c35f6"
  },
  "tests/original35_entry326_v1/collect.py": {
    "bytes": 12918,
    "sha256": "a42453b226ba61eedf018e473f4cdbfbc9657733378a71611ebc0f66c079c689"
  },
  "tests/original35_entry326_v1/prepare.py": {
    "bytes": 11401,
    "sha256": "d645ce047e0c65b79a9c42cecd6126fdad3f02daffeb7ed142d6707f3ae0f7d5"
  },
  "tests/original35_entry326_v1/qualify.py": {
    "bytes": 23893,
    "sha256": "8a47be3eba80218b1775359593f944c354aca385ca9d60346164bc2b0fc90492"
  },
  "tests/original35_entry326_v1/README.md": {
    "bytes": 15856,
    "sha256": "f66fcc0a470a043484bf0d483f77ae4504e719dade7fd2546ed7ac82fb04f062"
  },
  "tests/original35_entry326_v1/references.py": {
    "bytes": 8319,
    "sha256": "4e8a6bae399e29fbd6a4675ba4f66c6e03d64327a7bcce62e7517023d83e8c58"
  },
  "tests/original35_entry326_v1/verify.py": {
    "bytes": 10336,
    "sha256": "8c2e8090d37e7d2079f99c18e74334bf2c87e857b3d84c509f710d19558f4ffa"
  },
  "tests/original35_full95_v1/check.py": {
    "bytes": 7765,
    "sha256": "edf588f8087766e95c09d8f0efdda6c9be9cb1e006aaa2022990e961b22bf024"
  },
  "tests/original35_full95_v1/launch.py": {
    "bytes": 8511,
    "sha256": "b7b89fa1042913e652e78439611c23e49c2ca97a4110de6a6c754f41c6f92938"
  },
  "tests/original35_full95_v1/plan.py": {
    "bytes": 10736,
    "sha256": "4a24b3629e4548d638856c8452f8684220c3ece734d3a9dc824aaa27df19cc15"
  },
  "tests/original35_full95_v1/qualify.py": {
    "bytes": 25259,
    "sha256": "6e9a0f9fe87034fcddb881f0fc8ca7dd39ae2101e46d9bfe2292d7cdfae58816"
  },
  "tests/original35_full95_v1/README.md": {
    "bytes": 12507,
    "sha256": "0ca9bb42e5435d459c70909f907f4536687f9156eb47b61ba90e93f1063813af"
  },
  "tests/original35_full95_v1/verify.py": {
    "bytes": 14937,
    "sha256": "cee0883ed3f840d853317e5c04279cdc08ee2f22979b1c3b35d3c51a995a833f"
  },
  "tests/pinned_reference_custody.py": {
    "bytes": 52536,
    "sha256": "fa91a644b8743493ed6ed8f29da966494983cf5eed7300faa715ee4e08c7212e"
  },
  "tests/public_f64_arithmetic/reference.py": {
    "bytes": 6913,
    "sha256": "6d7972a92978f6319cb69a4ba08ad3edfa4a8ee8bfcba0143b0773728e2a1664"
  },
  "tests/public_f64_sqrt_controls/run.py": {
    "bytes": 2980,
    "sha256": "12562cb164c873a938f4e8fd3c4e5112f342a9c7b1d270939c4c909b8744b3ae"
  },
  "tests/typed_detach_options2317_v1/check.py": {
    "bytes": 10867,
    "sha256": "e3950a0d178900f566f24c41c4aee06c3b23f11114f3078c078590ba47dab252"
  },
  "tests/unified_autograd_recorded_v1/run.py": {
    "bytes": 15479,
    "sha256": "e9f701389222e79d4eca3a2b142ec18339a02e94933496f2aff806867308dc18"
  },
  "tests/wide_neg/reference.py": {
    "bytes": 5948,
    "sha256": "b40d811d0d3a030f45a8d086b6cf7df1e549cb1be778a6f7ea430346ec342ba3"
  },
  "tools/current_runtime/canonical927_integration/semantic_half47.py": {
    "bytes": 13727,
    "sha256": "e2d4635d401dec39286941444916862c936df2ab18fd0acee39debe76a91ee13"
  },
  "tools/current_runtime/canonical927_integration/semantic_reference_runner.py": {
    "bytes": 3124,
    "sha256": "2051e7480b6d16701a4bb0638c223e4bb360599d4c0cd0c60ca3140e0068b90b"
  },
  "tools/current_runtime/canonical933_admission/transition.py": {
    "bytes": 6898,
    "sha256": "db7db708330a2c886a7b6c56e6088d65e1ae6d003b9927ec88110ec035c45391"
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
  "tools/current_runtime/linker_image16_v1/native-lock.json": {
    "bytes": 1029,
    "sha256": "90d5519167fe7b80102fd1cb36024d53a926f415b8b0154754f0a9014d98ec38"
  },
  "tools/current_runtime/linker_image16_v1/portable.py": {
    "bytes": 3844,
    "sha256": "2e7ab60d526a2f201af23ab7f7ea1486c2f971b23cb75f7aeb2692219988171d"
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
  "tools/current_runtime/rankn_kernels_original35_v1/typed_detach_integration.py": {
    "bytes": 30343,
    "sha256": "14b81bb1c2221160d558d596b2e7f49944e23f8e0163f3c11779977d42d44c61"
  },
  "tools/current_runtime/rankn_kernels_original35_v1/typed_detach_successors.py": {
    "bytes": 24804,
    "sha256": "b18fd909db2745709a88b16de8da95718c6993059cabd9a50db8db67d2f17bb6"
  },
  "tools/current_runtime/successor_admission/prepare.py": {
    "bytes": 22866,
    "sha256": "7a551f2352545fe4ff94b2b31314dc14ab6f07ccb780c779f03d1b9cae5c468b"
  },
  "tools/current_runtime/successor_dtype_observers/f64_sqrt_successor.py": {
    "bytes": 17810,
    "sha256": "b75ba9b30d2615d4d5eb061ae1c1ce36812b8e08da30d8fb697e26404deb3b27"
  },
  "tools/current_runtime/typed_detach_options2317_v1/admission.py": {
    "bytes": 23408,
    "sha256": "12343c8945248e895bb8581c9939325e6109e6002ba999c5dadd4b81faecea0d"
  },
  "tools/current_runtime/typed_detach_options2317_v1/successors.py": {
    "bytes": 24813,
    "sha256": "fcb1c73183f69035a49344236ad8d241fc5989978eafc1968f3d6d783476bd11"
  },
  "tools/current_runtime/typed_empty_backward_v1/compose.py": {
    "bytes": 6785,
    "sha256": "37fd02e4d7389f1a60f153a4df9832addf996fb3d3b108ec7a68cbc3cc466d26"
  },
  "tools/current_runtime/typed_owned_options_training_v1/build.py": {
    "bytes": 893,
    "sha256": "f26bffe296e50127cb3e707b97b4910360227cbed8598b7a4e0bf327ba256412"
  },
  "tools/current_runtime/typed_owned_options_training_v1/derive.py": {
    "bytes": 4860,
    "sha256": "5c58e44659cf5c6d004e18d7fae3342c2afdf739aa5c4216562a65a87981c6e0"
  },
  "tools/current_runtime/typed_owned_sgd_captured_v1/compose.py": {
    "bytes": 8049,
    "sha256": "51ffe10644aaff331cf9d7eaefc9345650495d979e06fc1085c209e1b58e9105"
  },
  "tools/current_runtime/typed_owned_sgd_combined_v1/compose.py": {
    "bytes": 6547,
    "sha256": "d27b5d2e00a4ec257ee9841e21433a396055ef43bae1407e99c13c160495491f"
  },
  "tools/current_runtime/typed_owned_sgd_options_v1/compose.py": {
    "bytes": 9457,
    "sha256": "ccf990a6f44a8e8d3c888a0624c3f942376e3888459e12674cff08c0056e486d"
  },
  "tools/current_runtime/typed_owned_sgd_v1/compose.py": {
    "bytes": 8651,
    "sha256": "2b50371656b50df83e5010e1368ed1470f38b18f41ec590fe8b3aea84f942fb4"
  },
  "tools/current_runtime/typed_owned_sgd_weight_decay_v1/compose.py": {
    "bytes": 7345,
    "sha256": "93d54e3e263352585dc511379e7bad519781bc727f819d4b434c26342a0f32e6"
  },
  "tools/current_runtime/typed_sgd_alpha_checked_v1/compose.py": {
    "bytes": 7371,
    "sha256": "7c4ff9b9f3e3e08e6eaeb978da935afc1e6b0eca3ee073244ba98c9c73e7056c"
  },
  "tools/current_runtime/typed_sgd_ieee_v1/compose.py": {
    "bytes": 8288,
    "sha256": "51e07b4930def819fb529e52f340fa649ed87938999d679f3ad24ca39555a00f"
  },
  "tools/current_runtime/typed_sgd229_v1/compose.py": {
    "bytes": 10019,
    "sha256": "da8ac3ba6c4da770e5de533de2cc314298829de14e307aa57a54b478fcd507cf"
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
  "tools/current_runtime/typed_view_readonly_v1/compose.py": {
    "bytes": 7126,
    "sha256": "d2c998332db117d6db86b84b9bdd317068fb0aed838161ddb000b3361bb5a3a3"
  },
  "tools/stack_budget/inspect_stack.py": {
    "bytes": 4962,
    "sha256": "71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92"
  }
}''')


def need(ok, message):
    if not ok:
        raise AssertionError("complete canonical2483 original95 sources: " + message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def encoded(value):
    return (json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n").encode()


def load(path, raw):
    path = Path(path).resolve(strict=True)
    name = "canonical95_source_" + hashlib.sha256(str(path).encode()).hexdigest()[:20]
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
    source = raw.decode()
    matches = list(re.finditer(r"^      - name: (.+)$", source, re.M))
    need(matches, "complete named workflow steps")
    result = {}
    for index, match in enumerate(matches):
        name = match.group(1)
        need(name not in result, "globally unique workflow step name")
        end = matches[index + 1].start() if index + 1 < len(matches) else len(source)
        result[name] = source[match.start():end].encode()
    return result


def workflow(read, expected_pins):
    ledger_raw = read(HERE / "workflow-edits.json")
    ledger = json.loads(ledger_raw)
    need(ledger["schema"] == "heptatorch.canonical2483.original95.workflow-source-inverse.v1"
         and ledger["path"] == ORIGINAL_WORKFLOW and ledger["current_path"] == WORKFLOW,
         "exact complete original and current workflow ledger")
    original = read(ROOT / ORIGINAL_WORKFLOW, ledger["original"])
    current = read(ROOT / WORKFLOW, ledger["derived"])
    emitted, positions = transform(original, ledger["edits"])
    need(emitted == current and positions == ledger["positions"],
         "entire current workflow forward and both complete inverse forms")
    old_steps = steps(original.replace(b"hia-options-original95", b"hia-canonical-leaf2483-original95"))
    new_steps = steps(current)
    need(len(steps(original)) == 19 and len(new_steps) == 22
         and current.count(b"timeout-minutes: 360") == 1,
         "all original requirements plus current source controls and two-cold construction within360 minutes")
    preserved = {}
    for name, fact in ledger["complete_preserved_steps"].items():
        need(name in old_steps and name in new_steps
             and old_steps[name] == new_steps[name] and identity(new_steps[name]) == fact,
             "whole original workflow step retained: " + name)
        preserved[name] = fact
    need(len(preserved) >= 9
         and ledger["all_original_numerical_reference_Owner_resource_and_custody_gates_retained"] is True
         and ledger["original_full95_worker_deadline_seconds"] == 18000
         and ledger["job_timeout_minutes"] == 360
         and ledger["old_numerical_qualification_transferred"] is False,
         "the original complete finite qualification and original budgets remain required")
    pairs = re.findall(r"^\s*([0-9a-f]{64}) ([^\s]+)\s*$", current.decode(), re.M)
    pins = {path: digest for digest, path in pairs}
    need(len(pins) == len(pairs) == len(expected_pins)
         and pins == {path: fact["sha256"] for path, fact in expected_pins.items()}
         and ledger["new_complete_source_pins"] == pins,
         "every whole source and source ledger has one exact literal workflow pin")
    canonical_path = ".github/workflows/hia-canonical-leaf2483-binary-family.yml"
    canonical_steps = steps(read(ROOT / canonical_path, SUPPORT_PINS[canonical_path]))
    cold_names = (
        "Reconstruct every complete original2483 source ancestor under the original source-only deadline",
        "Build the canonical-leaf2483 candidate twice with the original native deadlines",
        "Admit every full canonical-leaf2483 source and both cold images without numerical qualification",
    )
    need(set(ledger["canonical_cold_step_inverses"]) == set(cold_names),
         "every complete canonical ancestry and cold-construction step has a receiving inverse")
    cold_steps = {}
    for name in cold_names:
        item = ledger["canonical_cold_step_inverses"][name]
        need(item["protected_definitions"] == {} and name in new_steps,
             "whole canonical cold step is represented as workflow text")
        cold_steps[name] = whole(canonical_steps[name], new_steps[name], item)
    need(ledger["ancestry_source_timeout_seconds"] == 7200
         and ledger["candidate_stage_deadlines_seconds"] == [600, 600, 7200, 7200]
         and ledger["current_cold_images"] == 2 and ledger["current_native_tool_processes"] == 90,
         "original canonical ancestry and two-cold construction budgets are unchanged")
    need(current.count(b"--build \"$root/application/cold-a\"") == 2
         and b"--entry-qualification \"$root/evidence/qualification.json\"" in current
         and b"--reference \"$root/evidence/alias-reference\"" in current,
         "current full326 and full95 use one actually admitted primary image and same-run entries")
    return dict(original=ledger["original"], current=ledger["derived"],
                edits=len(ledger["edits"]), positions=len(positions),
                whole_forward=True, whole_position_inverse=True, whole_global_inverse=True,
                complete_preserved_steps=preserved, complete_literal_pins=len(pins),
                complete_canonical_cold_step_inverses=cold_steps,
                ancestry_source_timeout_seconds=7200,
                candidate_stage_deadlines_seconds=[600, 600, 7200, 7200],
                old_steps=19, current_steps=22, job_timeout_minutes=360,
                full95_worker_timeout_seconds=18000)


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
    class Custody:
        def __init__(self):
            self.rows = {}
            self.records = self.rows
        def bind(self, path, expected=None, size=None, mode=None):
            raw = read(path, expected)
            path = Path(path).resolve(strict=True)
            fact = identity(raw)
            need(size is None or fact["bytes"] == size, "whole original extent")
            need(mode is None or stat.S_IMODE(path.stat().st_mode) == mode, "whole original source mode")
            need(self.rows.setdefault(str(path), fact) == fact, "unchanged complete original input census")
            return raw
        def recheck(self):
            before = dict(self.rows)
            for path, fact in before.items():
                self.bind(path, fact)
            need(self.rows == before, "whole original custody census unchanged")
    for path, pin in SUPPORT_PINS.items():
        read(ROOT / path, pin)
    ledger_raw = read(HERE / "source-edits.json")
    ledger = json.loads(ledger_raw)
    need(ledger["schema"] == "heptatorch.canonical2483.original95.receiving-source-inverses.v1"
         and set(ledger["required_python"]) == REQUIRED_PYTHON
         and len(ledger["required_python"]) == len(REQUIRED_PYTHON) == 14
         and set(ledger["files"]) == REQUIRED_PYTHON - {HERE.relative_to(ROOT).as_posix() + "/sources.py"}
         and len(ledger["files"]) == 13
         and ledger["original_numerical_recipes_and_expected_values_unchanged"] is True
         and ledger["old_numerical_qualification_transferred"] is False,
         "complete isolated14-source receiver and all13 whole original source inverses")
    discovered = {path.relative_to(ROOT).as_posix()
                  for directory in (HERE, ENTRY) for path in directory.glob("*.py")}
    need(discovered == REQUIRED_PYTHON, "no missing or extra receiving Python producer")
    inverses = {}
    for path, item in ledger["files"].items():
        need(item["current_path"] == path, "exact receiving source locator")
        old = read(ROOT / item["path"], item["original"])
        new = read(ROOT / path, item["derived"])
        inverses[path] = whole(old, new, item)
    for path, fact in ledger["support"].items():
        read(ROOT / path, fact)
    need(set(ledger["support"]) == {HERE.relative_to(ROOT).as_posix() + "/sources.py",
                                   HERE.relative_to(ROOT).as_posix() + "/README.md"},
         "complete new guard and explanation have explicit identities without a ledger hash cycle")
    modules, callables = {}, {}
    for path in sorted(REQUIRED_PYTHON):
        raw = read(ROOT / path)
        value = load(ROOT / path, raw)
        modules[path] = value
        callables[path] = live_code(value, raw, ROOT / path)
    current = modules["tests/canonical_leaf2483_entry326_v1/admission.py"]
    runner = modules["tests/canonical_leaf2483_original95_v1/qualify.py"]
    entry = modules["tests/canonical_leaf2483_entry326_v1/qualify.py"]
    typed = modules["tests/canonical_leaf2483_original95_v1/typed_admission.py"]
    helper = modules["tests/canonical_leaf2483_original95_v1/typed_successors.py"]
    build = modules["tests/canonical_leaf2483_original95_v1/build_binding.py"]
    original_plan = load(ROOT / "tests/original35_full95_v1/plan.py",
                         read(ROOT / "tests/original35_full95_v1/plan.py"))
    original_runner = load(ROOT / "tests/original35_full95_v1/qualify.py",
                           read(ROOT / "tests/original35_full95_v1/qualify.py"))
    original_entry = load(ROOT / "tests/original35_entry326_v1/qualify.py",
                          read(ROOT / "tests/original35_entry326_v1/qualify.py"))
    need(modules["tests/canonical_leaf2483_original95_v1/plan.py"].SUBJECTS == original_plan.SUBJECTS
         and runner.COUNTS == original_runner.COUNTS == {"f64": (33, 12, 1, 2), "half": (26, 16, 1, 4)}
         and runner.CATEGORIES == original_runner.CATEGORIES
         and entry.EXPECTED == original_entry.EXPECTED == {"f64": (87, 58, 29, 1, 1), "half": (239, 141, 98, 2, 2)}
         and sum(row["children"] for row in original_plan.SUBJECTS.values()) == 95
         and sum(row["input_values"] for row in original_plan.SUBJECTS.values()) == 2706390,
         "complete original95/326 populations, category order, recipes and reference subjects")
    need(current.SOURCE == runner.SOURCE == entry.SOURCE == typed.SOURCE_SHA == helper.SOURCE == build.SOURCE_SHA == SOURCE
         and current.IMAGE == runner.IMAGE == entry.IMAGE == typed.IMAGE_SHA == helper.IMAGE == build.NATIVE_SHA == IMAGE,
         "every actual current numerical, Owner, typed and native admission selects one exact profile")
    need(read(HERE / "plan.py") == read(ROOT / "tests/original35_full95_v1/plan.py")
         and read(HERE / "check.py") == read(ROOT / "tests/original35_full95_v1/check.py"),
         "complete original matrix constructor and all26 plan controls remain byte-identical")
    custody = Custody()
    old_typed = load(ROOT / "tools/current_runtime/typed_detach_options2317_v1/admission.py",
                     read(ROOT / "tools/current_runtime/typed_detach_options2317_v1/admission.py"))
    original_typed = old_typed.source_admission(ROOT, custody)
    current_typed = typed.source_admission(ROOT, custody)
    old_refs = old_typed.reference_admission(ROOT, ROOT / old_typed.REFERENCE, custody, original_typed[0])
    new_refs = typed.reference_admission(ROOT, ROOT / typed.REFERENCE, custody, current_typed[0])
    need(old_refs == new_refs and len(new_refs) == 19
         and original_typed[1]["original_predicate_bodies"] == current_typed[1]["original_predicate_bodies"]
         and current_typed[1]["original_predicate_bodies_unchanged"] == 13
         and original_typed[2:] == current_typed[2:],
         "whole original typed source/reference admission, all13 exact predicate bodies and all19 reference files")
    integration_path = ROOT / "tests/original35_data_alias_entry_v1/entry_integration.py"
    integration = load(integration_path, read(integration_path))
    integration_proof, parents, derived = integration.verify_sources(ROOT)
    need(integration_proof["status"] == "PASS_COMPLETE_ENTRY_SOURCE_INVERSES_ONLY"
         and integration_proof["f64"]["requests"] == 87
         and integration_proof["half"]["requests"] == 239
         and integration_proof["original_recipe_code_modified"] is False,
         "complete original whole-entry aliases and parent wrapper source inverses")
    for path, pin in integration_proof["inputs"].items():
        read(path, pin)
    custody.recheck()
    expected_pins = dict(SUPPORT_PINS)
    for path, item in ledger["files"].items():
        expected_pins[path] = item["derived"]
    expected_pins.update(ledger["support"])
    expected_pins[HERE.relative_to(ROOT).as_posix() + "/source-edits.json"] = identity(ledger_raw)
    wf = workflow(read, expected_pins)
    for relative, fact in list(records.items()):
        need(identity((ROOT / relative).read_bytes()) == fact, "all complete source inputs unchanged")
    need("torch" not in sys.modules, "source admission imports no reference runtime")
    result = dict(schema="heptatorch.canonical2483.original95.complete-receiving-source-proof.v1",
        status="PASS_COMPLETE_CANONICAL2483_ORIGINAL95_RECEIVING_SOURCES_ONLY",
        source_sha256=SOURCE, expected_native_sha256=IMAGE, functions=2483, cold_units=44,
        complete_python_sources=14, complete_receiving_inverse_count=13,
        complete_source_inverses=inverses, actual_complete_callable_CodeTypes=callables,
        all19_CodeType_fields_checked=True,
        original_plan_subjects=original_plan.SUBJECTS,
        original_categories=list(runner.CATEGORIES), original_counts=runner.COUNTS,
        original_children=95, original_numeric_input_values=2706390,
        original_requests=326, original_refusals=199, explicit_successors=127,
        original_source_controls=dict(entry=52, entry_negative=33, aliases=31, aliases_negative=21,
                                      typed=44, typed_negative=34, full95=26, full95_negative=16),
        current_source_controls=dict(entry=58, entry_negative=39, typed=44, typed_negative=34,
                                     full95=26, full95_negative=16),
        complete_original_typed_source_proof=original_typed[1],
        complete_current_typed_source_proof=current_typed[1],
        complete_original_typed_reference_files=new_refs,
        complete_original_entry_source_inverses=integration_proof,
        complete_workflow_source_inverse=wf,
        files=records, all_source_inputs_unchanged=True,
        original_numerical_recipes_and_expected_values_unchanged=True,
        native_executed=False, actual_Torch_executed=False, compiler_executed=False,
        current_cold_image_admitted=False, numerical_qualification_granted=False,
        original35_qualified=False, full_pytorch_rewrite_complete=False,
        old_numerical_qualification_transferred=False)
    # The same complete proof is compared with its actual saved JSON at every gate.
    return json.loads(encoded(result))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "isolated Python -I -S -B source gate")
    result = check()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("xb") as stream:
        stream.write(encoded(result))
    print(json.dumps({key: result[key] for key in
        ("status", "complete_python_sources", "complete_receiving_inverse_count",
         "original_children", "original_numeric_input_values", "native_executed")}), flush=True)


if __name__ == "__main__":
    main()
