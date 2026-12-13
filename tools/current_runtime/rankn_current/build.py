#!/usr/bin/env python3
"""Compose, partition and cold-build a pinned complete rank-N HIA runtime."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[3]
CURRENT_PROFILE = "integrated1409"
PROFILES = {
    'float_classify1593': {'composer': 'tools/current_runtime/rankn_float_classify_v1/compose.py',
     'composer_sha256': '85ad8153e681a8842efb4d25ca577dc34afa32b663d2e19730aff85a811f1e35',
     'profile_file': 'tools/current_runtime/rankn_float_classify_v1/profile.json',
     'profile_sha256': 'f0dd4622d071d6caece30537f1a55d592c5cc33c785eaa28e1a21c0fa3448e12',
     'profile_schema': 'heptatorch.rankn-float-classify.profile.v1',
     'source_sha256': '838562b2bba35ca8edb3121bf182f46fb45f2bb1cfb527f76d8febf3bce1c7be',
     'manifest_sha256': '6aecea44993aa16b97c0e720edb7ff0a2a115ea6a4d64eea0f17bbc644417614',
     'native_sha256': 'bac3f5f14ad84e6f07b7bd6b9e13fc11ebca379c609d136f05d164329d1ba9e8',
     'functions': 1593,
     'units': 30,
     'name': 'rankn-float-classify1593-v1',
     'prefix': 'hiaranknfloatclassify1593',
     'last_rankn_opcode': 174,
     'rankn_opcodes': [147,
                       148,
                       149,
                       150,
                       151,
                       152,
                       153,
                       154,
                       156,
                       157,
                       158,
                       159,
                       160,
                       161,
                       162,
                       163,
                       164,
                       165,
                       166,
                       167,
                       169,
                       170,
                       171,
                       172,
                       173,
                       174],
     'admission_required_fields': {'complete_parent_inverse': True,
                                   'parent_source_sha256': '2dc59bf1f27539ee41df5dad7ac11f75fa9989a31fc12859d52249ec5e0de2ff'}},
    'float_complete1593': {'composer': 'tools/current_runtime/rankn_float_complete_v1/compose.py',
     'composer_sha256': '6db4e024c90963a619467eb8e654797d5597eaec4ecf0c6c6ac2b4c25f6fe50c',
     'profile_file': 'tools/current_runtime/rankn_float_complete_v1/profile.json',
     'profile_sha256': 'd522db81e87db3118afabe60bf26738d20712b6fe02c2312a5b50aeba23a231e',
     'profile_schema': 'heptatorch.rankn-float-complete.profile.v1',
     'source_sha256': '33b011029198fe8d4101315839be541b3e21343d5e3315472c4220249f5ce3cf',
     'manifest_sha256': '2b1680fd733800e7abe17167f866c35834db19d73ac8448445d32f5fc48752e1',
     'native_sha256': '80a620e5c8270e3d5577106617f619f1b82f5b62bce4c269c436e2833af5024c',
     'functions': 1593,
     'units': 30,
     'name': 'rankn-float-complete1593-v1',
     'prefix': 'floatcomplete1593',
     'last_rankn_opcode': 174,
     'rankn_opcodes': [147,
                       148,
                       149,
                       150,
                       151,
                       152,
                       153,
                       154,
                       156,
                       157,
                       158,
                       159,
                       160,
                       161,
                       162,
                       163,
                       164,
                       165,
                       166,
                       167,
                       169,
                       170,
                       171,
                       172,
                       173,
                       174],
     'admission_required_fields': {'complete_parent_inverse': True,
                                   'parent_source_sha256': '838562b2bba35ca8edb3121bf182f46fb45f2bb1cfb527f76d8febf3bce1c7be',
                                   'changed_parent_functions': ['rankn_wire_geometry_count',
                                                                'rankn_geometry_count'],
                                   'numeric_bodies_unchanged': True,
                                   'public_dispatchers_unchanged': True}},
    'float_compare1577': {'composer': 'tools/current_runtime/rankn_float_compare_v1/compose.py',
     'composer_sha256': 'dc0e46cc458bbbd967524695b26a5a5b43898d91fa05362f753a1079a77971be',
     'profile_file': 'tools/current_runtime/rankn_float_compare_v1/profile.json',
     'profile_sha256': 'd47e067b1e3e3c9f795b10f19516d8585d5170143180cb119f8b4ac50433e595',
     'profile_schema': 'heptatorch.rankn-float-compare.profile.v1',
     'source_sha256': '2dc59bf1f27539ee41df5dad7ac11f75fa9989a31fc12859d52249ec5e0de2ff',
     'manifest_sha256': '8d30e69a55299e972623522b8bbe7cc4b011b70ec28b1808a6cb4f3db0e55a35',
     'native_sha256': 'f9776ff7ee1967387a10853f3ad520b05d85cf2dc3564698a8d60172369619a1',
     'functions': 1577,
     'units': 30,
     'name': 'rankn-float-compare1577-v1',
     'prefix': 'hiaranknfloatcompare1577',
     'last_rankn_opcode': 172,
     'rankn_opcodes': [147,
                       148,
                       149,
                       150,
                       151,
                       152,
                       153,
                       154,
                       156,
                       157,
                       158,
                       159,
                       160,
                       161,
                       162,
                       163,
                       164,
                       165,
                       166,
                       167,
                       169,
                       170,
                       171,
                       172],
     'admission_required_fields': {'complete_parent_inverse': True,
                                   'parent_source_sha256': '38fa97a5dd2dba7c1a21335e83ea44cf404080d26265f74cc5aee04aa712fb4a'}},
    'float_core1563': {'composer': 'tools/current_runtime/rankn_float_core_v1/compose.py',
     'composer_sha256': 'e4f2deb881bbcc3575d1a5d57a284047603c721fcd62808afe858882ff546a75',
     'profile_file': 'tools/current_runtime/rankn_float_core_v1/profile.json',
     'profile_sha256': '761b73be906a9c04e29fa4c0ab2b681675cd2b53f2e25cd6f8e98b178ecedb8c',
     'profile_schema': 'heptatorch.rankn-float-core.profile.v1',
     'source_sha256': '38fa97a5dd2dba7c1a21335e83ea44cf404080d26265f74cc5aee04aa712fb4a',
     'manifest_sha256': '9f526c932f42dca73bd6ce00a9f5a7e6800c965cda9f8338d4ac4712468de89d',
     'native_sha256': '6bcea370d3864554b85322b072a75715f2cd5759f613b0600118a5bc16d8f0b6',
     'functions': 1563,
     'units': 30,
     'name': 'rankn-float-core1563-v1',
     'prefix': 'floatcore1563',
     'last_rankn_opcode': 170,
     'rankn_opcodes': [147,
                       148,
                       149,
                       150,
                       151,
                       152,
                       153,
                       154,
                       156,
                       157,
                       158,
                       159,
                       160,
                       161,
                       162,
                       163,
                       164,
                       165,
                       166,
                       167,
                       169,
                       170],
     'admission_required_fields': {'complete_parent_inverse': True,
                                   'complete_secondary_parent_inverse': True,
                                   'parent_source_sha256': '86e37c61e7fe41bc9b077451033c50aade28ecdd2e79231846ac67ac61f2f261',
                                   'secondary_source_sha256': 'e2536fd5c8c29b1628fb8b756172474d1ce9fdf8ff7b4c4e7f58e5e0ed758167'}},
    'f64_binary1539': {'composer': 'tools/current_runtime/rankn_f64_binary_v1/compose.py',
     'composer_sha256': '96edb347db5bec2d96e6b588b9fe89908071d0eb15863c5d8f23fdc8c2aef340',
     'profile_file': 'tools/current_runtime/rankn_f64_binary_v1/profile.json',
     'profile_sha256': '302dc4d09f821870c8aa86174efb7f2523974fb27ef4643cc8e2c0790d755699',
     'profile_schema': 'heptatorch.rankn-f64-binary.profile.v1',
     'source_sha256': '0b0b425326662c7b559e8c252a75629490ed045bf35917b94b32847b2e4ad62a',
     'manifest_sha256': '6cb6c1285aaf4e8dbf837e268cc4be196bfc7bd0719eb5f605042371118bc47b',
     'native_sha256': '7a9138bf1f70de997143d7e43975be56c8cc614e3d925c15d710cdd1cd2f5ecd',
     'functions': 1539,
     'units': 29,
     'name': 'rankn-f64-binary1539-v1',
     'prefix': 'hiaranknf64binary1539',
     'last_rankn_opcode': 165,
     'rankn_opcodes': [147,
                       148,
                       149,
                       150,
                       151,
                       152,
                       153,
                       154,
                       156,
                       157,
                       158,
                       159,
                       160,
                       161,
                       162,
                       163,
                       164,
                       165],
     'admission_required_fields': {'complete_parent_inverse': True,
                                   'parent_source_sha256': 'd4288cae9147bc80a25cb0329390e742210a410690ae0d8baf9c588d4f1bc593'}},
    'f32_division1531': {'composer': 'tools/current_runtime/rankn_f32_division_v1/compose.py',
     'composer_sha256': '3a43ecb7b65d6361adc7c24c36389d64b4e152974e5f9e7247202320b3d03af1',
     'profile_file': 'tools/current_runtime/rankn_f32_division_v1/profile.json',
     'profile_sha256': 'ee6e043fec82b2cf30396ab56e573e470c3fb4b6a39ab5bf21c6cf83c14bb3e5',
     'profile_schema': 'heptatorch.rankn-f32-division.profile.v1',
     'source_sha256': '570476c418378b23a945ae026f2b6e455ff39baf3c8d1a5486bbc42929cdd88c',
     'manifest_sha256': '540944eb20e1f56e4ca2e1c47c835414543ef58899e083c36daa86bc28d57b55',
     'native_sha256': '632ada0c2e7502aadcc573cb9e22968e1f183b2f13d3840894f2eb97de591b41',
     'functions': 1531,
     'units': 29,
     'name': 'rankn-f32-division1531-v1',
     'prefix': 'hiaranknf32division1531',
     'last_rankn_opcode': 167,
     'rankn_opcodes': [147,
                       148,
                       149,
                       150,
                       151,
                       152,
                       153,
                       154,
                       156,
                       157,
                       158,
                       159,
                       160,
                       161,
                       162,
                       163,
                       164,
                       167],
     'admission_required_fields': {'complete_parent_inverse': True,
                                   'parent_source_sha256': 'd4288cae9147bc80a25cb0329390e742210a410690ae0d8baf9c588d4f1bc593'}},
    'f64_division1545': {'composer': 'tools/current_runtime/rankn_f64_division_v1/compose.py',
     'composer_sha256': 'c5abcd9d68bbc383a526f063189a0b33b0fb1bd717b64493b079aa00a57a2b36',
     'profile_file': 'tools/current_runtime/rankn_f64_division_v1/profile.json',
     'profile_sha256': '699adbe8d7b0c637090ad1a04a9c723d23b3c215715aceaca11c766f238d054c',
     'profile_schema': 'heptatorch.rankn-f64-division.profile.v1',
     'source_sha256': 'a64f272ce653d54fb2248182114d5cdfeb8d0f2f75da4f8acd654c1cfa99d3c8',
     'manifest_sha256': 'ead18318e61d7e0b5f06c040cc801a1b03ebe6d6657194212ca77913783af071',
     'native_sha256': '66a3bf783f59b60dc77ff0610ed0356cda4937d7fa39595c8aee4e657af22d05',
     'functions': 1545,
     'units': 29,
     'name': 'rankn-f64-division1545-v1',
     'prefix': 'hiaranknf64division1545',
     'last_rankn_opcode': 166,
     'rankn_opcodes': [147,
                       148,
                       149,
                       150,
                       151,
                       152,
                       153,
                       154,
                       156,
                       157,
                       158,
                       159,
                       160,
                       161,
                       162,
                       163,
                       164,
                       165,
                       166],
     'admission_required_fields': {'complete_parent_inverse': True,
                                   'parent_source_sha256': '0b0b425326662c7b559e8c252a75629490ed045bf35917b94b32847b2e4ad62a'}},
    'float_arithmetic1551': {'composer': 'tools/current_runtime/rankn_float_arithmetic_v1/compose.py',
     'composer_sha256': '3ea9fcf662b508713bf0f26db57f5466484c3c5456368e0374a37ff4bd63163b',
     'profile_file': 'tools/current_runtime/rankn_float_arithmetic_v1/profile.json',
     'profile_sha256': 'b45f1a6450906aad56fea540fed4116369df2d4ccd37cb2e15b0a76dae0fad87',
     'profile_schema': 'heptatorch.rankn-float-arithmetic.profile.v1',
     'source_sha256': '86e37c61e7fe41bc9b077451033c50aade28ecdd2e79231846ac67ac61f2f261',
     'manifest_sha256': '38280d57a58e69806b0a7d75f5e30142d21aa84f787a3b4d8333e08fde204480',
     'native_sha256': '1c7f0db44579c3575b616d613c626fe72321b694294b612aac2c307ec1b9d68f',
     'functions': 1551,
     'units': 29,
     'name': 'rankn-float-arithmetic1551-v1',
     'prefix': 'arithmetic1551',
     'last_rankn_opcode': 167,
     'rankn_opcodes': [147,
                       148,
                       149,
                       150,
                       151,
                       152,
                       153,
                       154,
                       156,
                       157,
                       158,
                       159,
                       160,
                       161,
                       162,
                       163,
                       164,
                       165,
                       166,
                       167],
     'admission_required_fields': {'complete_parent_inverse': True,
                                   'complete_secondary_parent_inverse': True,
                                   'parent_source_sha256': 'a64f272ce653d54fb2248182114d5cdfeb8d0f2f75da4f8acd654c1cfa99d3c8',
                                   'secondary_source_sha256': '570476c418378b23a945ae026f2b6e455ff39baf3c8d1a5486bbc42929cdd88c'}},
    'float_unary1557': {'composer': 'tools/current_runtime/rankn_float_unary_v1/compose.py',
     'composer_sha256': 'ecee0a79b21fcf812c84553e2c583387277483591652b3c302c366542d0ec39f',
     'profile_file': 'tools/current_runtime/rankn_float_unary_v1/profile.json',
     'profile_sha256': '283c7c61a7ecbdd58d7e5af0092101c9c423e628aea064254ab066417a3a71f4',
     'profile_schema': 'heptatorch.rankn-float-unary.profile.v1',
     'source_sha256': 'e2536fd5c8c29b1628fb8b756172474d1ce9fdf8ff7b4c4e7f58e5e0ed758167',
     'manifest_sha256': '1fc2e5321f889c1203fb7aab980a9a4c9598d7b623e19fb41cf7968c8be9004e',
     'native_sha256': 'd6d70c2f7a227e8c2a1d17ea155c78cbad2267bab81331abca4258bac3f15ef1',
     'functions': 1557,
     'units': 29,
     'name': 'rankn-float-unary1557-v1',
     'prefix': 'hiaranknfloatunary1557',
     'last_rankn_opcode': 170,
     'rankn_opcodes': [147,
                       148,
                       149,
                       150,
                       151,
                       152,
                       153,
                       154,
                       156,
                       157,
                       158,
                       159,
                       160,
                       161,
                       162,
                       163,
                       164,
                       165,
                       166,
                       169,
                       170],
     'admission_required_fields': {'complete_parent_inverse': True,
                                   'parent_source_sha256': 'a64f272ce653d54fb2248182114d5cdfeb8d0f2f75da4f8acd654c1cfa99d3c8'}},
    "shape_views1498": {
        "composer": "tools/current_runtime/rankn_shape_views_v1/compose.py",
        "composer_sha256": "8d854210f13dd6bfbc04fe1d0f1cd1d41266df7e06a04d44c74d28cdf3050c32",
        "profile_file": "tools/current_runtime/rankn_shape_views_v1/profile.json",
        "profile_sha256": "e3cdbc905906574d696cb6a2658be17a347d8ef9f83dc6db54c56a3a0f88cfe8",
        "profile_schema": "heptatorch.rankn-shape-views.profile.v1",
        "source_sha256": "7213ed7333b395dbe0eb6ee52214bb535cc5823ae95435423b4d632e27f05699",
        "manifest_sha256": "ebbb3ab33421caa195da79e7ba800f595a415a1b37f6dd6ad1cd7a5399761baa",
        "native_sha256": "e01eedbe9949b8444f13354a9c688d1fc5057892eec0fb6bd110edf540f02f61",
        "functions": 1498,
        "units": 28,
        "last_rankn_opcode": 161,
        "rankn_opcodes": [
            147,
            148,
            149,
            150,
            151,
            152,
            153,
            154,
            156,
            157,
            158,
            159,
            160,
            161
        ],
        "name": "rankn-shape-views1498-v1",
        "prefix": "hiaranknshapeviews1498",
        "admission_required_fields": {
            "complete_parent_inverse": True,
            "parent_source_sha256": "0da2dedb3287db273dad5694a7856c000f8541026495960e2be2208201139048"
        }
    },
    "indexing1511": {
        "composer": "tools/current_runtime/rankn_indexing1511_v1/compose.py",
        "composer_sha256": "9f6ad0379373268944372604776c37248eb110777643d4824709e8fde0f808b2",
        "profile_file": "tools/current_runtime/rankn_indexing1511_v1/profile.json",
        "profile_sha256": "658c7e2f0d15a6b9d3348cbbacb2745c253df98f7a6405b7bab00988ac1db902",
        "profile_schema": "heptatorch.rankn-indexing1511.profile.v1",
        "source_sha256": "1d2f840e39cb0263ac3e73f4a99326d59ecdb6b41deb680801de02927ddeb459",
        "manifest_sha256": "51a7a6d4899b55cff609f587161ad073008d44687ccecb2c252e9f17bdbd9278",
        "native_sha256": "5d151d2d1c93ff5f8055dc25f52b94afa9fb7924ecbf6b58284bd58d3faa9389",
        "functions": 1511,
        "units": 29,
        "last_rankn_opcode": 163,
        "rankn_opcodes": [
            147,
            148,
            149,
            150,
            151,
            152,
            153,
            154,
            156,
            157,
            158,
            159,
            160,
            161,
            162,
            163
        ],
        "name": "rankn-indexing1511-v1",
        "prefix": "hiaranknindexing1511",
        "admission_required_fields": {
            "complete_parent_inverse": True,
            "parent_source_sha256": "26692fff33637c5adaf44337db73203de78fe0287d46ecbfd3bf6e17f919c264",
            "complete_secondary_parent_inverse": True,
            "secondary_source_sha256": "a6777a917fc3a59043aa9b2e3e1692c41fb1109a8158fa56b5b129fdc1bb188c"
        }
    },
    "f32_binary1525": {
        "composer": "tools/current_runtime/rankn_f32_binary_v1/compose.py",
        "composer_sha256": "92133ad7dabf1ad360ceac7443ef904c009f6f7c70519fa6adb8fef007958e38",
        "profile_file": "tools/current_runtime/rankn_f32_binary_v1/profile.json",
        "profile_sha256": "35bfabc8b475296ab4629896ab1be1c7f73fd528c0cd9eed0bb64d336937c354",
        "profile_schema": "heptatorch.rankn-f32-binary.profile.v1",
        "source_sha256": "d4288cae9147bc80a25cb0329390e742210a410690ae0d8baf9c588d4f1bc593",
        "manifest_sha256": "cec0f8c61a9748a91e96b95660b7a2d17738a1ad5ec2f155f9b728952ca4c3ae",
        "native_sha256": "eb641af04e5249e0816d5ff6fca2f3558613e0ff8864ba0b414e3b307386413d",
        "functions": 1525,
        "units": 29,
        "last_rankn_opcode": 164,
        "rankn_opcodes": [
            147,
            148,
            149,
            150,
            151,
            152,
            153,
            154,
            156,
            157,
            158,
            159,
            160,
            161,
            162,
            163,
            164
        ],
        "name": "rankn-f32-binary1525-v1",
        "prefix": "hiaranknf32binary1525",
        "admission_required_fields": {
            "complete_parent_inverse": True,
            "parent_source_sha256": "1d2f840e39cb0263ac3e73f4a99326d59ecdb6b41deb680801de02927ddeb459"
        }
    },
    "join1454": {
        "composer": "tools/current_runtime/rankn_join_v1/compose.py",
        "source_sha256": "e130107549cedb69aae89c352593c15426c8c621bf42cc8506f219abcb28b933",
        "native_sha256": "900ec089c4d1c1e847a24fcfde753c7ed19e209722c08b1f657289ea213f20d8",
        "functions": 1454,
        "units": 28,
        "last_rankn_opcode": 156,
        "rankn_opcodes": [
            147,
            148,
            149,
            150,
            151,
            152,
            153,
            154,
            156
        ],
        "name": "rankn-join1454-v1",
        "prefix": "rankn_join1454",
        "composer_sha256": "a8087a83c33dcf4764abd0f66e5454b37ea5852ca28da4fa3706114c121fac85"
    },
    "kernels1466": {
        "composer": "tools/current_runtime/rankn_kernels_v1/compose.py",
        "source_sha256": "d764c800fd50f693ae33e65999eb9603399e2245952535eda51eaca0240ed180",
        "native_sha256": "aecf086a4ea89c4fc0f256f60639f2b5bd610dc9bf37122f7fb0e6ecd58096c0",
        "functions": 1466,
        "units": 28,
        "last_rankn_opcode": 158,
        "rankn_opcodes": [
            147,
            148,
            149,
            150,
            151,
            152,
            153,
            154,
            156,
            157,
            158
        ],
        "name": "rankn-kernels1466-v1",
        "prefix": "rankn_kernels1466",
        "composer_sha256": "b9c5f07d669a08a235337ec1b7b2db3910fcff35658058a11c5f12ea844d7221"
    },
    "i64_unary1440": {
        "composer": "tools/current_runtime/rankn_i64_unary_v1/compose.py",
        "source_sha256": "4cd967037e59c427952d9fd0120644d0fc3e19a3e2f33126b997a9570a871c25",
        "native_sha256": "71668280df69fe3bb0c9b1408be6db2bce821d514d406c447d5110220fbcf06d",
        "functions": 1440,
        "units": 28,
        "last_rankn_opcode": 157,
        "rankn_opcodes": [
            147,
            148,
            149,
            150,
            151,
            152,
            153,
            154,
            157
        ],
        "name": "rankn-i64-unary1440-v1",
        "prefix": "rankn_i64_unary1440",
        "composer_sha256": "0a4599cc966f5701f47e226f15da1948d98b55cab8c1e48082c8a84817041a2c"
    },
    "i64_bitwise1440": {
        "composer": "tools/current_runtime/rankn_i64_bitwise_v1/compose.py",
        "source_sha256": "e286f33b179e16a626cc10be9b2267070e5006154423bf59ae510a8fd7c22b51",
        "native_sha256": "c9e398936f24edadef2f5bbee9ea9e00ff1f06fac93efd0651eeb7b3d6861fa8",
        "functions": 1440,
        "units": 28,
        "last_rankn_opcode": 158,
        "rankn_opcodes": [
            147,
            148,
            149,
            150,
            151,
            152,
            153,
            154,
            158
        ],
        "name": "rankn-i64-bitwise1440-v1",
        "prefix": "rankn_i64_bitwise1440",
        "composer_sha256": "3dfe69813b8a1299485802538666fd2e35f19ec7745534ee749efb701a6bc241"
    },
    "index_select1434": {
        "composer": "tools/current_runtime/rankn_index_select_v1/compose.py",
        "composer_sha256": "c0c4d0e5c437a8e673665073e0a9c42cba67b5467013b24baf13b70e6fc8b89f",
        "source_sha256": "277323709c31f9ae4c863d290da9820541b7dcd7f604baae357dc8c2dcc5b8b7",
        "native_sha256": "69c5f7e735139a2eaef0c27834c37f565bd31b8e555b4bc095b5ad757cdafad7",
        "functions": 1434,
        "units": 27,
        "last_rankn_opcode": 154,
        "name": "rankn-index-select1434-v1",
        "prefix": "rankn_index_select1434",
    },
    "compare1421": {
        "composer": "tools/current_runtime/rankn_i64_compare_v1/compose.py",
        "composer_sha256": "07815931315a400e27f29db611b8163870e741a3a32a17580fcb15247fb2c541",
        "source_sha256": "62a3b9733d927b96a67a3a3baf709598c0507403122547bac3a02374e8fd75e4",
        "native_sha256": "67dda91667b66ba72a978cd53efe4b65399eb941e884afbd602a5b17ce007867",
        "functions": 1421,
        "units": 27,
        "last_rankn_opcode": 153,
        "name": "rankn-i64-compare1421-v1",
        "prefix": "rankn_i64_compare1421",
    },
    "integrated1409": {
        "composer": "tools/current_runtime/rankn_i64_integrated1409_v1/compose.py",
        "composer_sha256": "4dc2d9f8ca5cbbf3316d3a66057786b8e183eae945b1d4c48a5881933ed93eae",
        "source_sha256": "5a38f4489382a3209965118c7865874550d5bd1e85ad07ab07a28a2345f8277c",
        "native_sha256": "c686ea5a2f809145c913dbbacd25f2a2c96edd39c9ccd5ac666ddb6f7e3b42a5",
        "functions": 1409,
        "units": 27,
        "last_rankn_opcode": 152,
        "name": "rankn-i64-integrated1409-v1",
        "prefix": "rankn_i64_integrated1409",
    },
}
PORTABLE = "tools/current_runtime/integrated_is_set_to1317_v1"
SOURCE_PINS = {
    PORTABLE + "/partition_portable.py": "ecade981c0a02e9f4588a8491e84da01d9b8a2a674372b53a9b64461caea52de",
    PORTABLE + "/build_portable.py": "6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead",
    PORTABLE + "/rng03.hepta": "7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865",
    PORTABLE + "/owners.hepta": "eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e",
}
TOOL_PINS = {
    "compiler": "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f",
    "linker": "761a941fd7a2d53eb9b45869fcfc20e970640e9dd11d60f7c61a89812b61d74e",
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def check_file(path, digest):
    require(path.is_file() and not path.is_symlink(), "regular input file required: " + str(path))
    require(hashlib.sha256(path.read_bytes()).hexdigest() == digest,
            "SHA-256 mismatch: " + str(path))


def run_phase(name, script, arguments, root):
    print("rankn-current: " + name, flush=True)
    result = subprocess.run([sys.executable, "-I", "-S", "-B", str(script),
                             *map(str, arguments)], cwd=root, check=False)
    require(result.returncode == 0,
            name + " failed with exit status " + str(result.returncode))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", choices=sorted(PROFILES), default=CURRENT_PROFILE,
                        help="Complete source profile (default: %(default)s).")
    parser.add_argument("--output", type=Path,
                        help="New directory; existing output directories are never reused.")
    parser.add_argument("--list-profiles", action="store_true",
                        help="Print the fixed source/build profiles without reading or creating build output.")
    parser.add_argument("--compiler", type=Path, help="Pinned stack-module-compiler executable.")
    parser.add_argument("--linker", type=Path, help="Pinned stack-linker-session executable.")
    parser.add_argument("--check-only", action="store_true",
                        help="Check complete source and partitions without invoking native tools.")
    parser.add_argument("--repo-root", type=Path, default=ROOT,
                        help="Repository root (normally inferred from this installed script).")
    args = parser.parse_args(argv)
    if args.list_profiles:
        print(json.dumps({"schema": "heptatorch.rankn-build-profiles.v1",
                          "default_profile": CURRENT_PROFILE,
                          "profiles": PROFILES, "native_executed": False}, sort_keys=True))
        return 0
    if args.output is None:
        parser.error("--output is required unless --list-profiles is selected")
    output = None
    try:
        require(not sys.flags.optimize, "run Python without -O or -OO")
        require(args.check_only or (args.compiler is not None and args.linker is not None),
                "a cold build requires both --compiler and --linker; use --check-only for source checks")
        root = args.repo_root.resolve(strict=True)
        profile = PROFILES[args.profile]
        composer = root / profile["composer"]
        pins = dict(SOURCE_PINS)
        pins[profile["composer"]] = profile["composer_sha256"]
        if "profile_file" in profile:
            pins[profile["profile_file"]] = profile["profile_sha256"]
        for relative, digest in pins.items():
            check_file(root / relative, digest)
        if "profile_file" in profile:
            frozen = json.loads((root / profile["profile_file"]).read_text())
            require(frozen["schema"] == profile["profile_schema"], "unexpected frozen profile schema")
            for field in ("composer_sha256", "source_sha256", "manifest_sha256", "native_sha256",
                          "functions", "units", "name", "prefix"):
                require(frozen[field] == profile[field], "registry differs from frozen profile: " + field)
        tools = {}
        if not args.check_only:
            for role in TOOL_PINS:
                path = getattr(args, role).resolve(strict=True)
                check_file(path, TOOL_PINS[role])
                require(os.access(path, os.X_OK), "native tool is not executable: " + str(path))
                tools[role] = path
        output = args.output.resolve()
        output.mkdir(parents=True, exist_ok=False)
        portable = root / PORTABLE
        run_phase("compose " + args.profile, composer, ["--output", output / "composed"], root)
        admission = json.loads((output / "composed/source-admission.json").read_text())
        require(admission["source_sha256"] == profile["source_sha256"]
                and admission["functions"] == profile["functions"], "unexpected complete composed source")
        for field, expected in profile.get("admission_required_fields", {}).items():
            require(type(admission.get(field)) is type(expected) and admission[field] == expected,
                    "incomplete selected profile source admission: " + field)
        check_file(output / "composed/aggregate.hepta", profile["source_sha256"])
        run_phase("partition complete source", portable / "partition_portable.py", [
            "--runtime", output / "composed/aggregate.hepta",
            "--rng", portable / "rng03.hepta", "--owners", portable / "owners.hepta",
            "--name", profile["name"], "--prefix", profile["prefix"],
            "--output", output / "source",
        ], root)
        if "manifest_sha256" in profile:
            check_file(output / "source/manifest.json", profile["manifest_sha256"])
        arguments = ["--manifest", output / "source/manifest.json",
                     "--source-root", output / "source", "--output", output / "native"]
        if args.check_only:
            arguments.append("--check-only")
        else:
            arguments.extend(["--compiler", tools["compiler"], "--linker", tools["linker"]])
        run_phase("check source" if args.check_only else "cold compile and link",
                  portable / "build_portable.py", arguments, root)
        report_path = output / "native/build.json"
        report = json.loads(report_path.read_text())
        expected_status = "SOURCE_CHECKED_NATIVE_NOT_RUN" if args.check_only else "PASS_NATIVE_BUILD_ONLY"
        require(report["status"] == expected_status and report["all_inputs_unchanged"]
                and report["objects_reused"] is False, "incomplete source/build result")
        require(report["source_sha256"] == profile["source_sha256"]
                and report["functions"] == profile["functions"]
                and report["units_planned"] == profile["units"], "unexpected complete build population")
        if "manifest_sha256" in profile:
            require(report["manifest_sha256"] == profile["manifest_sha256"], "unexpected partition manifest")
        if not args.check_only:
            require(report["native_sha256"] == profile["native_sha256"], "cold image differs from the selected profile")
            check_file(output / "native/heptatorch", profile["native_sha256"])
        if "profile_file" in profile:
            for identities in (admission["parent_inputs"], admission["inputs"]):
                for path, identity in identities.items():
                    check_file(Path(path), identity["sha256"])
        for relative, digest in pins.items():
            check_file(root / relative, digest)
        print(json.dumps({"status": expected_status, "profile": args.profile,
                          "source_sha256": report["source_sha256"],
                          "manifest_sha256": report["manifest_sha256"],
                          "native_sha256": report.get("native_sha256"),
                          "build_report": str(report_path),
                          "executable": None if args.check_only else str(output / "native/heptatorch"),
                          "runtime_qualified": False}, sort_keys=True))
        return 0
    except (OSError, ValueError, KeyError, TypeError) as error:
        print("rankn-current: " + str(error), file=sys.stderr)
        if output is not None and output.exists():
            print("rankn-current: retained output at " + str(output), file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("rankn-current: interrupted; incomplete output has been retained", file=sys.stderr)
        return 130


if __name__ == "__main__":
    raise SystemExit(main())
