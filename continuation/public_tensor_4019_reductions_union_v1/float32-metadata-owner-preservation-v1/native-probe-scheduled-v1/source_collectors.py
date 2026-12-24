#!/usr/bin/env python3
"""Replay the exact Owner successor sources and execute all six distinct finite SOURCE programs."""
import argparse
import ast
import copy
import hashlib
import json
import os
from pathlib import Path
import re
import signal
import stat
import sys
import traceback
import types

PREFIX = "continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/native-probe-scheduled-v1/"
FIXED = json.loads("{\"supervisor\":{\"path\":\"tests/current_runtime_process.py\",\"blob_sha\":\"d4341ebeaea9423433f92b1ea19807445a843724\",\"bytes\":9586,\"sha256\":\"36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523\"},\"serialization_helper\":{\"path\":\"continuation/f64_mean_avx2_order_union_v1/retention-source-v1/verify_serialized_return.py\",\"blob_sha\":\"96fd4ce3c9f78230df8483436b5e2f68d5dfbf5a\",\"bytes\":680,\"sha256\":\"cef6f01477df0aee1e399f96d3f2bf8de2c7ac6602125d1e56b05147d8debb2f\"},\"serialization_controls\":{\"path\":\"continuation/f64_mean_avx2_order_union_v1/retention-source-v1/serialization_controls.py\",\"blob_sha\":\"dd069e2c9dc8c518561def8cd03d118f73ff29db\",\"bytes\":30796,\"sha256\":\"1c1aead81c71c70482733da76c64b6e097b55ffe224ede811fab9006f27e96d6\"},\"serialization_dependencies\":{\"contract\":{\"path\":\"continuation/f64_mean_avx2_order_union_v1/retention-source-v1/verify_serialized_return.py\",\"blob_sha\":\"96fd4ce3c9f78230df8483436b5e2f68d5dfbf5a\",\"bytes\":680,\"sha256\":\"cef6f01477df0aee1e399f96d3f2bf8de2c7ac6602125d1e56b05147d8debb2f\"},\"physical_common\":{\"blob_sha\":\"e0977580621dbc7eea905ad0e0aabde87f81ce84\",\"bytes\":5097,\"path\":\"tests/public_tensor_training_main3908_v1/common.py\",\"sha256\":\"ccb6250952a74529adfa2b7683ccbd32d40509f4b017a2d14f36a5969f800ba0\"},\"original_typed_driver\":{\"blob_sha\":\"87a7f8f3c0b66e34cc0d78f754c80d10f5a7ed6c\",\"bytes\":65762,\"path\":\"continuation/typed_permute_noad_v1/native-qualification-v1/run_typed_permute.py\",\"sha256\":\"8590f969f29eb74a30e74fc3b29c888f6971390bbf4508179d4b823656dd1ba2\"},\"original_typed_runtime\":{\"path\":\"continuation/typed_permute_noad_v1/native-qualification-v1/candidate-tensors.py\",\"blob_sha\":\"66988834e91365f3619018258ea90df8f03642fb\",\"bytes\":122581,\"sha256\":\"27d98b84fd1f160a614f243742cbffd5cf7e44bb1365a608051a8d5e5fafd3f0\"},\"original_typed_suite\":{\"blob_sha\":\"8684405b1b38638dc2acc1e7d7df621bafbe03fa\",\"bytes\":26283,\"path\":\"continuation/typed_permute_noad_v1/native-qualification-v1/actual_suite.py\",\"sha256\":\"54c6c07748de831d38d6ece9209e57ceaafbefa4e6cc3f75eb2c99b48fca918f\"},\"original_mean_native_adapter\":{\"path\":\"continuation/f64_permute_gradient_layout_v1/version-native-qualification-v1/native_adapter.py\",\"blob_sha\":\"d83fbddd6567070bd500fa399cae40b15b319800\",\"bytes\":17542,\"sha256\":\"ca054d555bf0ad50439c250f83e7b394f0ff0ee774899decd615ae5ce73c6c77\"},\"original_typed_native_adapter\":{\"path\":\"continuation/typed_permute_noad_v1/native-qualification-v1/native_adapter.py\",\"blob_sha\":\"d27acbc84a946254d4330e04ea0b862b0fa3e4ae\",\"bytes\":17524,\"sha256\":\"4170e135343d9d6819c2c1a9baaa63296fa0de47bc463b791115c3c99e5375ec\"},\"original_interfaces_native_adapter\":{\"path\":\"continuation/tensor_public_interfaces_v1/native-qualification-v1/native_adapter.py\",\"blob_sha\":\"effae7b2be70f5b2e9803867ebddf576a9021ca7\",\"bytes\":17521,\"sha256\":\"3487bce43f88fd0c8e925fbfb1952045020d6965ecd8fbd263ad2214bb5ecf33\"},\"original_request_journal\":{\"path\":\"tools/public_tensor_training_f64_mse_reductions_v1/package/heptatorch/_module_journal.py\",\"blob_sha\":\"239debce87f4813ea00963361fafb10428e016dc\",\"bytes\":10229,\"sha256\":\"a440f5cb508ebf00d7cf8dae6d96f66c8753dc7ee57afa41f77cfd03f77eba2d\"}},\"serialization_control_contract\":{\"schema\":\"heptatorch.serialized-return.actual-cpython-source-controls.v1\",\"status\":\"PASS_ACTUAL_CPYTHON_SERIALIZATION_SOURCE_ONLY\",\"report\":\"serialization-report.json\",\"drivers\":2,\"helper_positive\":4,\"helper_rejection\":16,\"original_guard\":2,\"progress_positive\":8,\"progress_rejection\":2,\"total\":32,\"compiled\":12},\"physical_common\":{\"path\":\"tests/public_tensor_training_main3908_v1/common.py\",\"blob_sha\":\"e0977580621dbc7eea905ad0e0aabde87f81ce84\",\"bytes\":5097,\"sha256\":\"ccb6250952a74529adfa2b7683ccbd32d40509f4b017a2d14f36a5969f800ba0\"},\"source_program_parent\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/numeric-composition-v2/source_reduction_collectors.py\",\"blob_sha\":\"c5b65fb9f7c4e782e5f724ad4bb59dadb65b6f32\",\"bytes\":67602,\"sha256\":\"dd303a187b38cf0416e78ce9fd7182acad77102e7fe6bf11a02a3e148a53e61d\"},\"f64_source_program_parent\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-unit-pin-boundary-v1/source_public_collectors.py\",\"blob_sha\":\"778113b6fcfa8e1770d65087713243beda0d65a3\",\"bytes\":92631,\"sha256\":\"24da52c0ce70c0d9cd427bb1caff3aa813f0e46c1125809f370c090e4b21c117\"},\"canonical_source_fixture\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/public/fixture-input.json\",\"blob_sha\":\"8f6f73ceb7aa80bf76de396e1f35ac6a74562cb2\",\"bytes\":291020,\"sha256\":\"592053090881ff773d823deb2ff39197302994d75484d392e7744618673986ea\"},\"canonical_source_program\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/public/source_controls.py\",\"blob_sha\":\"378f0e6abafc4de9992d1cdd0535bf71f96f5f8d\",\"bytes\":34661,\"sha256\":\"647ceb8b56e2ffe507150655036e28f5f9bb0beabdd602730b5f3cd36189bbf0\"},\"common_build_fixture\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/common/fixture-input.json\",\"blob_sha\":\"99868bbebe8d719393cb3005fe2cf2d394ac6a12\",\"bytes\":202040,\"sha256\":\"e9d1e0d9e7b9e8467639246e8835db9f0f55143976de0ef0395f338730da7207\"},\"core_ready\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/native-probe-scheduled-v1/current-core-source-handoff.json\",\"blob_sha\":\"93e714840433f3ff5d04eb582f0217ef48e7f8db\",\"bytes\":9014,\"sha256\":\"e7309edc636a6aa3e06306124c6194b9c0aadd317a73d04c8f3c82a29667d733\"},\"public_ready\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/native-probe-scheduled-v1/current-public-source-handoff.json\",\"blob_sha\":\"8dce7099afe65307d7d48def89122392b4366b80\",\"bytes\":12280,\"sha256\":\"d749b3c86aabba5aef8cb9fd0fc93b3c04c7b47042596a0e3dde2c41b722489d\"},\"core_program_proof\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/native-probe-scheduled-v1/derivation-current-core-programs.json\",\"blob_sha\":\"d3b85819adc274e0731f8411faa6c1958ba1705f\",\"bytes\":789903,\"sha256\":\"21b696d599702492e6405afcb6875b9bf6284d2aae4901f3d239169bc138d603\"},\"core_collector_proof\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/native-probe-scheduled-v1/derivation-current-core-collectors.json\",\"blob_sha\":\"e93257aa3427bb7b345a89246c2d116a6ce42872\",\"bytes\":976711,\"sha256\":\"8072ac040eaa56f2c68e644f46393adc56199d33b694d4c48f51f7c73f3add98\"},\"public_collector_proof\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/native-probe-scheduled-v1/derivation-public-collectors.json\",\"blob_sha\":\"3867e4bbdae62f067ca40c4f5ebe5bad09d855ff\",\"bytes\":534303,\"sha256\":\"a879b3b606db82fcb9a010a2690a881e5990f73a32ce5de234f0f1275092d078\"},\"adapter_proof\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/adapters/derivation-native-adapters.json\",\"blob_sha\":\"22a63580fd54643eca3a247da2225f886969ceab\",\"bytes\":608637,\"sha256\":\"29f366d71d924ba3b51bc13fc7874b2aae4b7ec3a8f6fc020c0b43406e4e4ece\"},\"terminal_provenance\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/public/terminal_provenance.py\",\"blob_sha\":\"b03668cbeb6cb5cb675ffe26a10b4b533e79ff17\",\"bytes\":9817,\"sha256\":\"52a31956beac5942903a4171bc325e980585d63719ab8a3043613e8268092c7c\"},\"numeric_bindings\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/native-probe-scheduled-v1/verify_numeric_owner_bindings.py\",\"blob_sha\":\"fefcebde995eae92c3a8eeb3c466ef8d0743c5dc\",\"bytes\":67852,\"sha256\":\"b2c7f076ae93c6d9459ad3b27d3d2ec4713a7f80ee3e8f2cc275e982a5831f4b\"},\"scalar_api\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/numeric/scalar_index_api.py\",\"blob_sha\":\"58713f97c3948e809dbfac09f41503935514b789\",\"bytes\":47398,\"sha256\":\"c1dfcaa6cdabf39da3485090c11bbfa63c18192517b8027be7ff4ddb034c059d\"},\"scalar_api_proof\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/numeric/derivation-scalar-index-api.json\",\"blob_sha\":\"2d156f1f72216bc90c5421ebeac921317d16c74a\",\"bytes\":147971,\"sha256\":\"cc57b6aa0afa05aaa976ecf5278a4935102125be23d399fe9545f4f8d1ed32b0\"},\"owner_source\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/owners.hepta\",\"blob_sha\":\"00ea4f1eae4724c56de25c64774f6ed63fc43bb0\",\"bytes\":49592,\"sha256\":\"dbd819acf69733652080c4e2325fe55dbc092b511ed0c7515787ac0fb4472e7f\"},\"owner_component\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/owner-metadata-component.json\",\"blob_sha\":\"737e48f1449c8499f2ccc926f09e4f25c0234c32\",\"bytes\":62485,\"sha256\":\"352ceeb86074aaa3f61c9a3a437c37936c9aada39db26ab49c4b8128519dc984\"},\"complete_unit_inputs\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/complete-64-unit-inputs.json\",\"blob_sha\":\"746b217187595d54a2db4aa83a940e3bdd0d7f5b\",\"bytes\":153001,\"sha256\":\"75a491d369891ef756328fe4c01ca6754a40fec524ce15e86ff10475d122a8f8\"},\"core_mean\":{\"driver\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/core/run_mean_suite.py\",\"blob_sha\":\"c5ee768d505fe229e3b3c2b4b2def721250427a3\",\"bytes\":91425,\"sha256\":\"b8eb1a5515cf11a78bf04357830324c2f5504c7479d828c668cd0584176c7b2a\"},\"fixture\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/core/mean-fixture-input.json\",\"blob_sha\":\"c1555f7ceabfc0f2bafdfdea244dd26f36778895\",\"bytes\":207327,\"sha256\":\"53058b0d0cd1eea3c349fd10f63ca196be4182b4d296fde00a311ff2fdbdaa61\"},\"declared_files\":556,\"declared_python\":205,\"source_schema\":\"heptatorch.f64.mean-ad.actual-source-preflight.v1\",\"source_status\":\"PASS_COMPLETE_F64_MEAN_AD_SOURCE_AND_ACTUAL_PROCESS_CALLER_ONLY\",\"public_role\":null,\"fixture_derivation\":null},\"core_typed\":{\"driver\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/core/run_typed_suite.py\",\"blob_sha\":\"849f71210141be851ccb3f6266def2dc6f78619f\",\"bytes\":75327,\"sha256\":\"e2569d4f3cf4a68584dd8c774a7e0d0ee4a38118b9f30538be3f1dbef0276cf6\"},\"fixture\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/core/typed-fixture-input.json\",\"blob_sha\":\"10ee49e574b7cc92ef8e76d5f9eace9e17f0c4fc\",\"bytes\":205251,\"sha256\":\"c33692fcc7b2616621e50ce6e44ae7e4cedf2169eb39cffe7ffc2ade4a7215da\"},\"declared_files\":556,\"declared_python\":205,\"source_schema\":\"heptatorch.typed-permute.noad.actual-source-preflight.v1\",\"source_status\":\"PASS_COMPLETE_TYPED_PERMUTE_SOURCE_AND_ACTUAL_PROCESS_CALLER_ONLY\",\"public_role\":null,\"fixture_derivation\":null},\"public_mean\":{\"driver\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/native-probe-scheduled-v1/run_public_mean.py\",\"blob_sha\":\"2641d808e272ed45804feb49e6c6c1706a518537\",\"bytes\":111168,\"sha256\":\"94b6f66dd9da283991608f1754b8bd5b5b95ac92f7f651641f8741594ac6a091\"},\"fixture\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/native-probe-scheduled-v1/mean-fixture-input.json\",\"blob_sha\":\"4f579fef9e53f06af5d5da947975315d95ad5c12\",\"bytes\":262147,\"sha256\":\"3b2f35c6041e8c8d5d027e9aaf2dc12f5f57ea2b2ea923a77da4de167b1618a2\"},\"declared_files\":705,\"declared_python\":288,\"source_schema\":\"heptatorch.f64.mean-ad.actual-public-source-preflight.v1\",\"source_status\":\"PASS_COMPLETE_PUBLIC_MEAN_SOURCE_AND_ACTUAL_PROCESS_CALLER_ONLY\",\"public_role\":\"public_mean\",\"fixture_derivation\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/native-probe-scheduled-v1/derivation-public-mean-fixture.json\",\"blob_sha\":\"82e4e5f1c8f2e6a84d82edf938c1c0265f520be4\",\"bytes\":727793,\"sha256\":\"07e74902daac8962a0fbba197a3e7e81bd0ed894be9e135f9c09b3b1189aae48\"}},\"public_interfaces\":{\"driver\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/native-probe-scheduled-v1/run_public_interfaces.py\",\"blob_sha\":\"95b280041740e37dcedff402f23f1ded12673971\",\"bytes\":100534,\"sha256\":\"eaf6524e7b84b391691ad4b135a5429a2b30f064b222ef7b230b95a0833497a0\"},\"fixture\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/native-probe-scheduled-v1/interfaces-fixture-input.json\",\"blob_sha\":\"e9488ac0081ae1fc718dad39f53196f9e80c0aef\",\"bytes\":248176,\"sha256\":\"d6d1e627f1e09936be3d87015b38a19d5b2aaef58d3f09dab45a119715e0b6e6\"},\"declared_files\":706,\"declared_python\":289,\"source_schema\":\"heptatorch.public-interfaces.actual-source-preflight.v1\",\"source_status\":\"PASS_COMPLETE_SOURCE_AND_ACTUAL_PROCESS_CALLER_ONLY\",\"public_role\":\"public_interfaces\",\"fixture_derivation\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/native-probe-scheduled-v1/derivation-public-interfaces-fixture.json\",\"blob_sha\":\"9f3c3d57c16eb9f77d0f5ccba475179178930125\",\"bytes\":697409,\"sha256\":\"15f159b28c0b7ab0100d22b6c6d482a73223f3b0407c7fb0a7647696a0860646\"}},\"f32\":{\"driver\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/native-probe-scheduled-v1/run_f32_mean100.py\",\"blob_sha\":\"2a2603254ce18a1b9fdda561fa4dad7928275d05\",\"bytes\":80350,\"sha256\":\"8da48f71dcc7b26d0150c2104ac2d80a3bbc5328ede11ae87e466de81d4998d1\"},\"fixture\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/native-probe-scheduled-v1/f32-mean-fixture-input.json\",\"blob_sha\":\"b2a9517cef023884aad1a1b9e571b86fce0e5814\",\"bytes\":251511,\"sha256\":\"261ed674ad9883c26c545b088bd2754b246d262f856b293a0859c3cc924a110a\"},\"declared_files\":705,\"declared_python\":288,\"source_schema\":\"heptatorch.public4019-reductions-union.f32-mean100.actual-source-preflight.v1\",\"source_status\":\"PASS_COMPLETE_SUM_AND_MEAN_SOURCE_AND_ACTUAL_PROCESS_CALLER_ONLY\",\"public_role\":\"f32_mean100\",\"fixture_derivation\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/native-probe-scheduled-v1/derivation-f32-mean100-fixture.json\",\"blob_sha\":\"d2f9aac3893aad458c7072dac015edfc2986a014\",\"bytes\":704887,\"sha256\":\"70fb869ac7143202754031b3548d390bfd29cf577ed4d5305682ecd96cef3472\"}},\"arg\":{\"driver\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/native-probe-scheduled-v1/run_arg164_scalar29.py\",\"blob_sha\":\"1159ec377895cfb5426041a8de2a7a2ab1398c3a\",\"bytes\":87610,\"sha256\":\"ca4ab2abfb77e9ea316f040b36d9a231eb9bd01484661667fd520cc4a78786d0\"},\"fixture\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/native-probe-scheduled-v1/arg-fixture-input.json\",\"blob_sha\":\"f1a52172dc48e393a9f3d46f92bc5815f933d388\",\"bytes\":254073,\"sha256\":\"bb95047dbf23ad2ff031ef332d76327b12321ad295a095c8c80008b231c4c97b\"},\"declared_files\":704,\"declared_python\":288,\"source_schema\":\"heptatorch.public4019-reductions-scalar-composition.arg164-scalar29.actual-source-preflight.v1\",\"source_status\":\"PASS_COMPLETE_ARG_REDUCE_SOURCE_AND_ACTUAL_PROCESS_CALLER_ONLY\",\"public_role\":\"arg164\",\"fixture_derivation\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/native-probe-scheduled-v1/derivation-arg164-fixture.json\",\"blob_sha\":\"6fc92aef5df2b5fbea2125afd279c23629972abc\",\"bytes\":707491,\"sha256\":\"65c4078c5431a6c4b1c8c1a7de05c16d1fa940d81010e7ac1317a90261d061bb\"}},\"original_adapters\":{\"core_mean\":{\"before\":{\"path\":\"continuation/f64_permute_gradient_layout_v1/version-native-qualification-v1/native_adapter.py\",\"blob_sha\":\"d83fbddd6567070bd500fa399cae40b15b319800\",\"bytes\":17542,\"sha256\":\"ca054d555bf0ad50439c250f83e7b394f0ff0ee774899decd615ae5ce73c6c77\"},\"after\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/adapters/core_mean_native_adapter.py\",\"blob_sha\":\"62a78dde8c1ee23fb86bd94b82a9dcc40b755f06\",\"bytes\":20307,\"sha256\":\"3ee4786e6e91ce001b54656a1e7fd28ffa13dc06a38cf5368b9b999bfa292fcd\"},\"profile\":\"float32-metadata-owner-original-core-suites-v1\"},\"core_typed\":{\"before\":{\"path\":\"continuation/typed_permute_noad_v1/native-qualification-v1/native_adapter.py\",\"blob_sha\":\"d27acbc84a946254d4330e04ea0b862b0fa3e4ae\",\"bytes\":17524,\"sha256\":\"4170e135343d9d6819c2c1a9baaa63296fa0de47bc463b791115c3c99e5375ec\"},\"after\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/adapters/core_typed_native_adapter.py\",\"blob_sha\":\"a3bbe0de5a160ed8c6f442366090277724df56f1\",\"bytes\":20289,\"sha256\":\"f6589f36b1e4294d1ecd143845ae34a46162d60831dcedb2b763d4cf3bcd0109\"},\"profile\":\"float32-metadata-owner-original-core-suites-v1\"},\"public_mean\":{\"before\":{\"path\":\"continuation/f64_permute_gradient_layout_v1/version-native-qualification-v1/native_adapter.py\",\"blob_sha\":\"d83fbddd6567070bd500fa399cae40b15b319800\",\"bytes\":17542,\"sha256\":\"ca054d555bf0ad50439c250f83e7b394f0ff0ee774899decd615ae5ce73c6c77\"},\"after\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/adapters/public_mean_native_adapter.py\",\"blob_sha\":\"fcc182ec0cf0e311a1e212e1a272bb19bf6ae5c6\",\"bytes\":20307,\"sha256\":\"9039f12696e8950a9fc6ecd5e460501633c23d7d86e7e488ec3657510d46e063\"},\"profile\":\"public4019-float32-metadata-owner-candidate-v1\"},\"public_interfaces\":{\"before\":{\"path\":\"continuation/tensor_public_interfaces_v1/native-qualification-v1/native_adapter.py\",\"blob_sha\":\"effae7b2be70f5b2e9803867ebddf576a9021ca7\",\"bytes\":17521,\"sha256\":\"3487bce43f88fd0c8e925fbfb1952045020d6965ecd8fbd263ad2214bb5ecf33\"},\"after\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/adapters/public_interfaces_native_adapter.py\",\"blob_sha\":\"f0a95c7be2e45db52a9912d0de536993795a4c2d\",\"bytes\":20286,\"sha256\":\"61db3a2043163d250a90476bfd245eaf1ea239034dedebfc60cff02a8182bac1\"},\"profile\":\"public4019-float32-metadata-owner-candidate-v1\"},\"f32_mean100\":{\"before\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/numeric-composition-v2/f32_mean100_native_adapter.py\",\"blob_sha\":\"a06f0798bde6bee6c37d97bfaffa7af7f7b58b45\",\"bytes\":17519,\"sha256\":\"63e0c1a4d43283b984276df3ccee2981673fa4129e1f3ad9a42a8dafed2ad5d6\"},\"after\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/adapters/f32_mean100_native_adapter.py\",\"blob_sha\":\"a71082ffbed2527332e56b606a6f9c57b2274050\",\"bytes\":20284,\"sha256\":\"1407d7242879605242645e7cf3a03947ef3022ac8cd496152312c7a20e4b3199\"},\"profile\":\"public4019-float32-metadata-owner-candidate-v1\"},\"arg164\":{\"before\":{\"path\":\"continuation/public_tensor_arg_reduce_v1/native-qualification-v1/native_adapter.py\",\"blob_sha\":\"fc120fd5834939b428cfcbb17eaa294f695f9b9a\",\"bytes\":17520,\"sha256\":\"6ba30181c4a36ac2a0d6e3460f78697f8902c5a72796a23160be7eb8a6eee608\"},\"after\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/adapters/arg164_native_adapter.py\",\"blob_sha\":\"240b00c980f407c6b061455e9fd162159e2c15ef\",\"bytes\":20285,\"sha256\":\"65d53b09ef55e1147198d0102f761d1d75dcf72cf8a62dbed443deedfacc9c11\"},\"profile\":\"public4019-float32-metadata-owner-candidate-v1\"},\"scalar_index29\":{\"before\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/composition-v2/scalar_index_native_adapter.py\",\"blob_sha\":\"008f42204cf94744355e5af05deb2ffeb0fec775\",\"bytes\":17520,\"sha256\":\"de86553fb4ec35c3d6314df73d8dae095ba3f54c094e63b860530ad4a3cdff03\"},\"after\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/adapters/scalar_index29_native_adapter.py\",\"blob_sha\":\"5832c042f1f302dc7c99a5f820256e0cd4cc2652\",\"bytes\":20285,\"sha256\":\"ecf024f21e4209501f5073e325b3c081cc25dc17053887ffc0020240acf81093\"},\"profile\":\"public4019-float32-metadata-owner-candidate-v1\"}},\"immediate_source_program_parent\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/collector-source/source_collectors.py\",\"blob_sha\":\"c60d04c84283b7b0da9168734f24249d58cea225\",\"bytes\":102560,\"sha256\":\"d7d7060d97d337924829b04d584dbcf05f4deba35fe70df9bb2d7a1bf98cbd0e\"},\"previous_numeric_bindings\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/native-probe-scheduled-v1/verify_numeric_owner_bindings.py\",\"blob_sha\":\"0bd1bfb9373eb0f903e71a6691a0788e771a29cd\",\"bytes\":29025,\"sha256\":\"5441d022cc9f821029e81fa2a419a94d43248b739026e09c2eea61b99a61e915\"},\"scheduled_source_program_parent\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/native-probe-scheduled-v1/source_collectors.py\",\"blob_sha\":\"42dba2914c83fc812b14a9ee1af11544e9a02cde\",\"bytes\":119842,\"sha256\":\"76f46c954b12b3bdd73d487a8f7e0f35865838c79789bad379bc3ada64c5eed7\"},\"ancestral_public_source\":{\"canonical_source_program\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/public/source_controls.py\",\"blob_sha\":\"428a9709cd6ac11c926282c0b00c6414e0bb3f20\",\"bytes\":34092,\"sha256\":\"5bec1ca87d39a57c1a89d8afc2ada7524f0c95bd675c4ec6f2186fa2a68f8361\"},\"canonical_source_fixture\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/public-probe-relocations-v1/fixture-input.json\",\"blob_sha\":\"846cf790860b6b3c8423dcbc73e4741c42449689\",\"bytes\":271887,\"sha256\":\"840bd276fddf015a81942c6857da093bb965794f385e747c6f1cf1d6d2212907\"},\"terminal_provenance\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/public/terminal_provenance.py\",\"blob_sha\":\"abddc2d501e5c994bc981a8bcd72530e5c3886f7\",\"bytes\":9753,\"sha256\":\"d7822217dc918723c99a039d913a4baf61da77f297e3168fed6fdddc8144e5e0\"}}}")
ANCESTRAL_PUBLIC_FIXED = FIXED["ancestral_public_source"]
COLLECTOR_ORDER = ("core_mean", "core_typed", "public_mean", "public_interfaces", "f32", "arg")
SOURCE_TIMEOUT_SECONDS = 900
SOURCE_REPORT_LIMIT = 16 * (1 << 20)


NATIVE_SOURCE_DIRECTORIES = json.loads("{\"core_mean\":\"mean\",\"core_typed\":\"typed\",\"public_mean\":\"public-collectors-source/mean\",\"public_interfaces\":\"public-collectors-source/interfaces\",\"f32\":\"reduction-collectors-source/f32\",\"arg\":\"reduction-collectors-source/arg\",\"public_source\":\"reduction-collectors-source/public-source\",\"ancestral_public_source\":\"public-probe-ancestry-source\"}")


def native_source_directory(output, label):
    need(output.name == "collector-source" and label in NATIVE_SOURCE_DIRECTORIES,
         "closed native SOURCE root and one explicitly fixed producer")
    scope = output.parent
    need(scope.resolve(strict=True) == scope and scope.is_dir(),
         "one physical native scope owns all original SOURCE output paths")
    path = scope / NATIVE_SOURCE_DIRECTORIES[label]
    need(path.is_relative_to(scope) and not path.is_symlink(),
         "original producer directory stays under the same physical native scope")
    return path


def need(condition, message):
    if not condition:
        raise ValueError("public collector SOURCE: " + message)


def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def wanted(pin):
    return {key: pin[key] for key in ("blob_sha", "bytes", "sha256")}


def decode(raw):
    def pairs(items):
        out = {}
        for key, value in items:
            need(key not in out, "duplicate JSON key " + key)
            out[key] = value
        return out
    return json.loads(raw, object_pairs_hook=pairs,
                      parse_constant=lambda text: (_ for _ in ()).throw(ValueError("nonfinite JSON " + text)))


def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")


def physical(row):
    return {name: getattr(row, name) for name in
            ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")}


def whole(path, expected=None, limit=None):
    path = Path(path)
    need(path.is_absolute() and path.resolve(strict=True) == path and not path.is_symlink(),
         "canonical regular whole file " + str(path))
    with path.open("rb") as stream:
        before = os.fstat(stream.fileno())
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "one regular source/output link")
        if expected is not None:
            need(type(expected["bytes"]) is int and before.st_size == expected["bytes"],
                 "complete declared byte count " + str(path))
        if limit is not None:
            need(before.st_size <= limit, "complete report exceeds fixed local read bound " + str(path))
        raw = stream.read(before.st_size + 1)
        need(len(raw) == before.st_size and stream.read(1) == b"", "whole EOF " + str(path))
        after = os.fstat(stream.fileno())
    need(physical(before) == physical(after) == physical(path.stat()),
         "complete physical file unchanged across read " + str(path))
    current = identity(raw)
    if expected is not None:
        need(all(current[key] == expected[key] for key in current if key in expected),
             "complete file identities " + str(path))
    return raw, dict(path=str(path), identity=current, physical=physical(after))


def stream_fact(path):
    path = Path(path)
    need(path.is_absolute() and path.resolve(strict=True) == path and not path.is_symlink(),
         "canonical complete original process stream")
    with path.open("rb") as stream:
        before = os.fstat(stream.fileno())
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "regular original process stream")
        sha256 = hashlib.sha256()
        sha1 = hashlib.sha1(b"blob " + str(before.st_size).encode("ascii") + b"\0")
        count = 0
        while True:
            block = stream.read(1 << 20)
            if not block:
                break
            sha256.update(block)
            sha1.update(block)
            count += len(block)
        after = os.fstat(stream.fileno())
    need(count == before.st_size and physical(before) == physical(after) == physical(path.stat()),
         "whole original stream read to stable EOF")
    return dict(path=str(path), identity=dict(blob_sha=sha1.hexdigest(), bytes=count,
                sha256=sha256.hexdigest()), physical=physical(after))


def write(path, value):
    raw = encode(value)
    with Path(path).open("xb") as stream:
        stream.write(raw)
    saved, fact = whole(path, identity(raw))
    need(saved == raw and decode(saved) == value, "complete saved report readback")
    return fact


def error_record(error):
    return dict(module=type(error).__module__, type=type(error).__qualname__, message=str(error),
                traceback="".join(traceback.format_exception(error)),
                notes=list(getattr(error, "__notes__", ())))


class SourceInterrupted(BaseException):
    pass


def interrupt(signum, frame):
    raise SourceInterrupted("received signal " + str(signum))


class Inputs:
    def __init__(self, root):
        self.root, self.rows, self.raw = root, {}, {}

    def read(self, pin):
        rel = Path(pin["path"])
        need(not rel.is_absolute() and rel.as_posix() == pin["path"]
             and ".." not in rel.parts and "." not in rel.parts,
             "exact source-owned relative input")
        path = self.root / rel
        raw, fact = whole(path, pin)
        key = str(path)
        if key in self.rows:
            need(self.rows[key] == dict(pin=pin, fact=fact) and self.raw[key] == raw,
                 "every repeated complete input pin and physical identity agree")
        else:
            self.rows[key] = dict(pin=pin, fact=fact)
            self.raw[key] = raw
        return raw

    def recheck(self):
        for key, row in self.rows.items():
            raw, fact = whole(Path(key), row["pin"])
            need(fact == row["fact"] and raw == self.raw[key], "all complete source inputs remain unchanged")
        return copy.deepcopy(self.rows)


def replay_route(inputs, route, expected_parent, expected_output):
    need(route["parent"] == expected_parent and route["output"] == expected_output,
         "exact whole parent and successor program roles")
    before = inputs.read(expected_parent)
    after = inputs.read(expected_output)
    edits = route["ordered_literal_edits"]
    need(type(edits) is list and edits, "complete nonempty ordered literal derivation")
    current = before
    for edit in edits:
        offset, old, new = edit["offset"], edit["before"].encode("utf-8"), edit["after"].encode("utf-8")
        need(type(offset) is int and offset >= 0 and current[offset:offset+len(old)] == old,
             "whole literal forward at the declared byte offset")
        current = current[:offset] + new + current[offset+len(old):]
    need(current == after, "entire derived file matches the current physical output")
    for edit in reversed(edits):
        offset, old, new = edit["offset"], edit["before"].encode("utf-8"), edit["after"].encode("utf-8")
        need(current[offset:offset+len(new)] == new, "whole literal inverse at the declared byte offset")
        current = current[:offset] + old + current[offset+len(new):]
    need(current == before, "entire original parent restored")
    return dict(parent=expected_parent, output=expected_output, literal_edits=len(edits),
                complete_forward_equal=True, complete_inverse_equal=True)


def definitions(raw):
    matches = list(re.finditer(rb"(?m)^(?:def|class) ([A-Za-z_][A-Za-z_0-9]*)\b", raw))
    parsed = ast.parse(raw)
    names = [node.name for node in parsed.body if isinstance(node, (ast.FunctionDef, ast.ClassDef))]
    need([m.group(1).decode("ascii") for m in matches] == names
         and len(set(names)) == len(names), "actual top-level Python definition boundaries")
    return {name: raw[matches[index].start():matches[index+1].start() if index+1 < len(matches) else len(raw)]
            for index, name in enumerate(names)}


def segment(raw, start, end):
    first = raw.index(start)
    need(raw.find(start, first+len(start)) == -1, "one whole original comparison start")
    last = raw.index(end, first+len(start))
    return raw[first:last]


def original_process(receipt, command, directory):
    need(receipt["argv"] == command and receipt["timeout_seconds"] == SOURCE_TIMEOUT_SECONDS
         and receipt["started"] is True and receipt["exit_code"] == 0
         and receipt["stdout_EOF"] is True and receipt["stderr_EOF"] is True
         and receipt["forced_cleanup"] is False and receipt.get("timed_out", False) is False
         and "execution_error" not in receipt and receipt["cleanup_errors"] == []
         and receipt["running_descendants_after_cleanup"] == [],
         "actual original supervisor completed the SOURCE child and cleaned all owned processes")
    runner_raw, runner_fact = whole(directory / "runner.json", limit=SOURCE_REPORT_LIMIT)
    need(decode(runner_raw) == receipt, "complete saved original supervisor receipt")
    streams = {}
    for role in ("stdout", "stderr"):
        fact = stream_fact(directory / ("runner." + role))
        need(fact["identity"]["bytes"] == receipt[role + "_bytes"]
             and fact["identity"]["sha256"] == receipt[role + "_sha256"],
             "complete unchanged original SOURCE process stream " + role)
        streams[role] = fact
    need(streams["stderr"]["identity"]["bytes"] == 0, "successful actual SOURCE child has empty stderr")
    return dict(receipt_file=runner_fact, complete_streams=streams)


def fixed_pins(value):
    if isinstance(value, dict):
        if all(key in value for key in ("path", "blob_sha", "bytes", "sha256")):
            yield {key: value[key] for key in ("path", "blob_sha", "bytes", "sha256")}
        else:
            for child in value.values():
                yield from fixed_pins(child)
    elif isinstance(value, list):
        for child in value:
            yield from fixed_pins(child)


def source_module(inputs, pin, name):
    raw = inputs.read(pin)
    module = types.ModuleType(name)
    module.__file__ = str(inputs.root / pin["path"])
    exec(compile(raw, module.__file__, "exec", dont_inherit=True, optimize=0), module.__dict__)
    need(inputs.read(pin) == raw, "complete imported SOURCE helper unchanged")
    return module


def exact_route(inputs, row, before, after):
    need(row["before"] == before and row["after"] == after
         and row["whole_forward_inverse"] is True,
         "complete frozen literal endpoints")
    current = inputs.read(before)
    expected = inputs.read(after)
    converted = []
    for edit in row["edits"]:
        offset = edit["offset_in_current_before_bytes"]
        old, new = edit["before"].encode("utf-8"), edit["after"].encode("utf-8")
        need(type(offset) is int and offset >= 0 and edit["offset_in_current_after_bytes"] == offset
             and old != new and current.count(old) == 1 and current[offset:offset+len(old)] == old,
             "unique complete source edit before original replay")
        current = current[:offset] + new + current[offset+len(old):]
        converted.append(dict(offset=offset, before=edit["before"], after=edit["after"]))
    need(current == expected, "entire independently composed source endpoint")
    return replay_route(inputs, dict(parent=before, output=after, ordered_literal_edits=converted),
                        before, after)


def method_sources(raw, class_name):
    lines = raw.splitlines(keepends=True)
    parsed = ast.parse(raw)
    classes = [node for node in parsed.body if isinstance(node, ast.ClassDef) and node.name == class_name]
    need(len(classes) == 1, "one real declared " + class_name)
    methods = [node for node in classes[0].body if isinstance(node, ast.FunctionDef)]
    need(len({node.name for node in methods}) == len(methods), "unique actual class methods")
    return {node.name: b"".join(lines[node.lineno-1:node.end_lineno]) for node in methods}


def preserved_definitions(inputs, before, after, allowed):
    left, right = definitions(inputs.read(before)), definitions(inputs.read(after))
    need(list(left) == list(right), "whole original Python definition roster remains intact")
    changed = [name for name in left if left[name] != right[name]]
    need(set(changed) == set(allowed), "only the explicit source/profile/admission definition regions changed")
    kept = {name: identity(body) for name, body in left.items() if name not in allowed}
    need(all(left[name] == right[name] for name in kept), "every other complete Python definition remains exact")
    return dict(changed=changed, complete_unchanged_definitions=kept)


def preflight(inputs, report, declared, self_pin):
    need(declared["schema"] == "heptatorch.float32-metadata-owner-preservation.seven-collector-source-input.v1"
         and declared["status"] == "PENDING_ACTUAL_CPYTHON_SOURCE_ONLY"
         and declared["program"] == self_pin and declared["fixed"] == FIXED
         and declared["actual_native"] is False and declared["actual_Torch"] is False
         and declared["actual_HIA_compiler"] is False and declared["full_PyTorch_qualification"] is False,
         "closed exact SOURCE input and no numerical qualification")
    pool = {}
    def add(pin):
        need(type(pin) is dict and set(pin) == {"path", "blob_sha", "bytes", "sha256"},
             "complete physical four-field source pin")
        old = pool.get(pin["path"])
        need(old is None or old == pin, "all declared roles agree on the same full physical input")
        pool[pin["path"]] = pin
    for pin in fixed_pins(FIXED):
        add(pin)
    ancestral_fixture = decode(inputs.read(ANCESTRAL_PUBLIC_FIXED["canonical_source_fixture"]))
    need(len(ancestral_fixture["files"]) == 624
         and len({pin["path"] for pin in ancestral_fixture["files"]}) == 624,
         "independent complete retained F64 public SOURCE fixture")
    for pin in ancestral_fixture["files"]:
        add(pin)
    fixtures = {}
    for label in COLLECTOR_ORDER:
        fixed = FIXED[label]
        I = decode(inputs.read(fixed["fixture"]))
        need(I["programs"]["driver"] == fixed["driver"]
             and len(I["files"]) == fixed["declared_files"]
             and len({row["path"] for row in I["files"]}) == len(I["files"])
             and I["candidate_installation_admitted"] is False
             and I["actual_native"] is False and I["actual_Torch"] is False
             and I["full_PyTorch_qualification"] is False,
             "complete distinct pending collector fixture " + label)
        fixtures[label] = I
        for pin in I["files"]:
            add(pin)
    for key, pin_field, expected_schema, count in (
            ("core_ready", "pin", "heptatorch.float32-metadata-owner-preservation.core-and-seven-adapter-bindings.v1", 18),
            ("public_ready", "after", "heptatorch.float32-metadata-owner-preservation.public-numeric-bindings-ready.v1", 17)):
        ready = decode(inputs.read(FIXED[key]))
        need(ready["schema"] == expected_schema and len(ready["files"]) == count,
             "complete explicitly versioned current handoff schema and population")
        for row in ready["files"]:
            need(set(row) == {"role", "before", pin_field} and row["before"] is None,
                 "exact current handoff pin field and new isolated source publication only")
            add(row[pin_field])
    proof_keys = ("core_program_proof", "core_collector_proof", "public_collector_proof",
                  "adapter_proof", "scalar_api_proof")
    proofs = {key: decode(inputs.read(FIXED[key])) for key in proof_keys}
    for key, proof in proofs.items():
        for pin in fixed_pins(proof):
            add(pin)
    for label in ("public_mean", "public_interfaces", "f32", "arg"):
        proof = decode(inputs.read(FIXED[label]["fixture_derivation"]))
        for pin in fixed_pins(proof):
            add(pin)
    add(self_pin)
    expected = [pool[path] for path in sorted(pool)]
    need(declared["files"] == expected and declared["complete_input_count"] == len(expected),
         "the entire SOURCE inventory is derived from all six fixtures and fixed complete proofs")
    for pin in expected:
        inputs.read(pin)
    compiled = []
    for pin in expected:
        if pin["path"].endswith(".py"):
            compile(inputs.read(pin), pin["path"], "exec", dont_inherit=True, optimize=0)
            compiled.append(pin)
    need(len(compiled) == declared["complete_python_count"], "every full declared Python source compiled")
    source_parent = inputs.read(FIXED["source_program_parent"])
    own = inputs.read(self_pin)
    for name in ("need", "identity", "wanted", "decode", "encode", "physical", "whole",
                 "stream_fact", "write", "error_record", "SourceInterrupted", "interrupt",
                 "Inputs", "replay_route", "definitions", "segment", "original_process",
                 "fixed_pins", "source_module"):
        need(definitions(source_parent)[name] == definitions(own)[name],
             "complete original source custody utility " + name)
    immediate_parent = inputs.read(FIXED["immediate_source_program_parent"])
    for name in ("need", "identity", "wanted", "decode", "encode", "physical", "whole",
                 "stream_fact", "write", "error_record", "SourceInterrupted", "interrupt",
                 "Inputs", "replay_route", "definitions", "segment", "original_process",
                 "fixed_pins", "source_module", "exact_route", "method_sources",
                 "preserved_definitions", "validate_source_report",
                 "run_serialization_controls", "execute_source"):
        previous_region = definitions(immediate_parent)[name]
        current_region = definitions(own)[name]
        if name == "execute_source":
            layout_edits = (
                (b"def execute_source(label, fixture, root, output, supervisor):\n    directory = output / label\n    directory.mkdir()\n", b"def execute_source(label, fixture, root, output, supervisor):\n    directory = native_source_directory(output, label)\n    directory.mkdir(parents=True)\n"),
                (b"str(output / \"public-source/controls/source-controls-report.json\")", b"str(native_source_directory(output, \"public_source\") / \"controls/source-controls-report.json\")"),
            )
            for before, after in layout_edits:
                need(previous_region.count(before) == 1,
                     "one exact original SOURCE-directory literal in the complete retained execution body")
                previous_region = previous_region.replace(before, after, 1)
        need(previous_region == current_region,
             "whole immediate SOURCE body with only the two explicit native-directory literals " + name)
    scheduled_parent = inputs.read(FIXED["scheduled_source_program_parent"])
    for name in ["need","identity","wanted","decode","encode","physical","whole","stream_fact","write","error_record","SourceInterrupted","interrupt","Inputs","replay_route","definitions","segment","original_process","fixed_pins","source_module","exact_route","method_sources","preserved_definitions","run_original_adapter_edit_annotation_controls","validate_source_report","run_serialization_controls","execute_source"]:
        need(definitions(scheduled_parent)[name] == definitions(own)[name],
             "entire immediately preceding scheduled SOURCE definition " + name)
    routes = []
    def current_core_route(row):
        need(set(row) == {"role", "before", "after", "ordered_literal_edits",
                         "complete_forward_equal", "complete_inverse_equal", "literal_count"}
             and row["complete_forward_equal"] is True and row["complete_inverse_equal"] is True
             and type(row["literal_count"]) is int
             and row["literal_count"] == len(row["ordered_literal_edits"]),
             "complete fixed current core route retains both endpoint checks and every literal")
        return dict(before=row["before"], after=row["after"], edits=row["ordered_literal_edits"],
                    whole_forward_inverse=True)
    expected_core = {
        "core_runtime": fixtures["core_mean"]["programs"]["runtime_candidate"],
        "core_qualifier": fixtures["core_mean"]["programs"]["qualifier"],
        "core_component": fixtures["core_mean"]["runtime_loading_component"],
    }
    need([row["role"] for row in proofs["core_program_proof"]["routes"]] ==
         ["core_runtime", "core_qualifier", "core_component"], "closed three core loading/provenance routes")
    for row in proofs["core_program_proof"]["routes"]:
        routes.append(dict(group="core-program", role=row["role"],
                           **exact_route(inputs, current_core_route(row), row["before"], expected_core[row["role"]])))
    core_outputs = {
        "core_mean_driver": FIXED["core_mean"]["driver"], "core_mean_fixture": FIXED["core_mean"]["fixture"],
        "core_typed_driver": FIXED["core_typed"]["driver"], "core_typed_fixture": FIXED["core_typed"]["fixture"],
    }
    need([row["role"] for row in proofs["core_collector_proof"]["routes"]] ==
         ["core_mean_driver", "core_typed_driver", "core_mean_fixture", "core_typed_fixture"],
         "both complete original core driver/fixture routes")
    preserved = {}
    for row in proofs["core_collector_proof"]["routes"]:
        routes.append(dict(group="core-collector", role=row["role"],
                           **exact_route(inputs, current_core_route(row), row["before"], core_outputs[row["role"]])))
        if row["role"].endswith("_driver"):
            preserved[row["role"]] = preserved_definitions(inputs, row["before"], row["after"],
                {"load_fixture", "verify_component", "stage_candidate", "load_candidate"})
    public_rows = proofs["public_collector_proof"]["rows"]
    need([row["role"] for row in public_rows] ==
         ["public_mean", "public_interfaces", "f32_mean100", "arg164"], "all four complete public drivers")
    labels = {"public_mean": "public_mean", "public_interfaces": "public_interfaces",
              "f32_mean100": "f32", "arg164": "arg"}
    for row in public_rows:
        label = labels[row["role"]]
        routes.append(dict(group="public-driver", role=label,
                           **exact_route(inputs, row, row["before"], FIXED[label]["driver"])))
        allowed = ({"load_fixture", "public_source_inputs", "actual_candidate_binding",
                    "stage_candidate", "load_candidate"} if label in ("public_mean", "public_interfaces")
                   else {"load_fixture", "public_source_inputs", "require_public_source_report", "child", "collect"})
        preserved[label] = preserved_definitions(inputs, row["before"], row["after"], allowed)
        D = decode(inputs.read(FIXED[label]["fixture_derivation"]))
        routes.append(dict(group="public-fixture", role=label,
                           **exact_route(inputs, D, fixtures[label]["owner_immediate_predecessor_numeric_fixture"],
                                         FIXED[label]["fixture"])))
        parent = decode(inputs.read(D["before"]))
        unchanged = [name for name in parent if name in fixtures[label] and parent[name] == fixtures[label][name]]
        need(unchanged == D["unchanged_original_field_names"]
             and set(parent) <= set(fixtures[label]),
             "complete unchanged JSON-value fields include every dictionary-order-independent match")
        for name in ("plan", "paired_cases", "native_only_controls", "fixed_reference"):
            need(parent[name] == fixtures[label][name], "whole unchanged original finite numerical field " + name)
        need(parent["programs"]["suite"] == fixtures[label]["programs"]["suite"],
             "entire original numerical suite and comparator source")
    adapter_proof = proofs["adapter_proof"]
    need(len(adapter_proof["rows"]) == 7
         and {row["role"] for row in adapter_proof["rows"]} == set(FIXED["original_adapters"]),
         "all seven whole native adapter routes")
    helper = adapter_proof["complete_shared_helper"].encode("utf-8")
    region = adapter_proof["complete_shared_helper_region"].encode("utf-8")
    separator = adapter_proof["complete_shared_helper_separator"].encode("utf-8")
    need(len(helper) == 2644 and identity(helper) == adapter_proof["complete_shared_helper_identity"]
         and separator == b"\n" and len(region) == 2645 and region == helper + separator
         and identity(separator) == adapter_proof["complete_shared_helper_separator_identity"]
         and identity(region) == adapter_proof["complete_shared_helper_region_identity"]
         and definitions(inputs.read(FIXED["terminal_provenance"]))["verify_owner_successor_provenance"] == region,
         "the exact full shared provenance body plus one fixed separator byte without normalization")
    for row in adapter_proof["rows"]:
        fixed = FIXED["original_adapters"][row["role"]]
        need(row["profile"] == fixed["profile"], "fixed public/core profile for each actual adapter")
        routes.append(dict(group="adapter", role=row["role"],
                           **exact_route(inputs, row, fixed["before"], fixed["after"])))
        left = method_sources(inputs.read(fixed["before"]), "NativeAPI")
        right = method_sources(inputs.read(fixed["after"]), "NativeAPI")
        need(list(left) == list(right) and len(left) == 10
             and [name for name in left if left[name] != right[name]] == ["verify_after_close"]
             and sum(left[name] == right[name] for name in left) == 9
             and inputs.read(fixed["after"]).count(helper) == 1
             and definitions(inputs.read(fixed["after"]))["verify_owner_successor_provenance"] == region,
             "nine actual original methods and all declared class boundaries remain exact")
    A = proofs["scalar_api_proof"]
    before, after = A["before"], A["after"]
    need(after == FIXED["scalar_api"]
         and inputs.read(before) == A["complete_before_source"].encode("utf-8")
         and inputs.read(after) == A["complete_after_source"].encode("utf-8")
         and A["original_fixed"] == source_module(inputs, before, "retained_F64_scalar_api_for_current_route").FIXED
         and A["current_source_entry"] == "source_check_current(read, self_pin)"
         and A["current_load_entry"] == "load_current(repository, base, self_pin)"
         and A["actual_CPython"] is False and A["actual_native"] is False,
         "complete fixed original and current scalar endpoints with separately named entries")
    converted = dict(before=before, after=after, whole_forward_inverse=True,
                     edits=A["ordered_literal_edits"])
    routes.append(dict(group="scalar-api", role="scalar29",
                       **exact_route(inputs, converted, before, after)))
    B = proofs["public_collector_proof"]["numeric_binding_verifier_route"]
    routes.append(dict(group="numeric-binding", role="all-four-current-fixtures",
                       **exact_route(inputs, B, FIXED["previous_numeric_bindings"], FIXED["numeric_bindings"])))
    for name in ("need", "identity", "wanted", "read_fixed", "route"):
        need(definitions(inputs.read(FIXED["previous_numeric_bindings"]))[name] ==
             definitions(inputs.read(FIXED["numeric_bindings"]))[name],
             "entire original numerical binding custody utility " + name)
    binding = source_module(inputs, FIXED["numeric_bindings"], "owner_numeric_complete_binding_source")
    verified = {}
    for label in ("public_mean", "public_interfaces", "f32", "arg"):
        verified[label] = binding.verify(fixtures[label], inputs.read, FIXED[label]["public_role"])
    need(len(routes) == 24, "all24 whole program, fixture, adapter, scalar and binding source routes")
    report["complete_literal_routes"] = routes
    report["complete_definition_preservation"] = preserved
    report["complete_numeric_binding_routes"] = verified
    report["compiled_python"] = compiled
    report["complete_declared_input_count"] = len(expected)
    report["complete_inputs_before_execution"] = inputs.recheck()
    return fixtures


def run_original_adapter_edit_annotation_controls(inputs, verifier):
    api = source_module(inputs, FIXED["scalar_api"], "actual_scalar_API_annotation_controls")
    helper_name = "exact_original_adapter_edit_annotations"
    verifier_body = definitions(inputs.read(FIXED["numeric_bindings"]))[helper_name]
    api_body = definitions(inputs.read(FIXED["scalar_api"]))[helper_name]
    need(verifier_body == api_body and len(verifier_body) == 2091,
         "both actual complete modules contain the same fixed annotation helper")
    need(verifier.verify.__globals__[helper_name] is verifier.exact_original_adapter_edit_annotations
         and api.source_check.__globals__[helper_name] is api.exact_original_adapter_edit_annotations,
         "both actual source entry points resolve their imported annotation helper")
    prior_pin = verifier.FIXED["previous_adapter_derivation"]
    current_pin = verifier.FIXED["adapter_derivation"]
    prior = decode(inputs.read(prior_pin))
    current = decode(inputs.read(current_pin))
    need(current["parent_adapter_derivation"] == prior_pin
         and api.FIXED["previous_owner_adapter_derivation"] == prior_pin
         and api.FIXED["owner_adapter_derivation"] == current_pin,
         "both source implementations bind the same complete original and cumulative adapter proofs")
    roles = ("public_mean", "public_interfaces", "f32_mean100", "arg164", "scalar_index29")
    need(set(verifier.ADAPTERS) == set(roles), "exact five public and scalar adapter roles")
    pairs, rows = {}, []
    for role in roles:
        left = [row for row in prior["rows"] if row["role"] == role]
        right = [row for row in current["rows"] if row["role"] == role]
        need(len(left) == len(right) == 1
             and right[0]["original_three_edit_route_retained"] == left[0],
             "one complete unmodified parent row for each controlled role")
        pairs[role] = (left[0]["edits"], right[0]["edits"][:3])
    for implementation, module in (("numeric_binding", verifier), ("scalar_api", api)):
        fn = getattr(module, helper_name)
        need(fn.__globals__ is module.__dict__,
             "actual imported complete annotation checker, without replacement")
        for role in roles:
            original, annotated = pairs[role]
            need(fn(original, annotated) is True,
                 "actual original annotation positive " + implementation + "/" + role)
            rows.append(dict(name=implementation + "/" + role + "/exact-five-plus-two-fields",
                             helper_role=implementation, role=role, status="PASS",
                             expected_acceptance=True, original_derivation=prior_pin,
                             cumulative_derivation=current_pin, original_edit_count=3,
                             cumulative_edit_count=3, complete_original_row_equal=True))
        original, annotated = pairs["public_mean"]
        altered_literal = annotated[1]["before"] + " "
        cases = (
            ("unexpected-original-field", (("original", (0, "unbound_annotation"), True),)),
            ("unexpected-cumulative-field", (("cumulative", (0, "unbound_annotation"), True),)),
            ("wrong-before-identity", (("cumulative", (0, "before_identity", "sha256"), "0" * 64),)),
            ("wrong-after-identity", (("cumulative", (0, "after_identity", "bytes"),
                                      annotated[0]["after_identity"]["bytes"] + 1),)),
            ("changed-original-offset", (("cumulative", (0, "offset_in_current_before_bytes"),
                                          annotated[0]["offset_in_current_before_bytes"] + 1),)),
            ("changed-literal-with-consistent-new-identity",
             (("cumulative", (1, "before"), altered_literal),
              ("cumulative", (1, "before_identity"), identity(altered_literal.encode("utf-8"))))),
        )
        for name, changes in cases:
            actual_original, actual_cumulative = copy.deepcopy(original), copy.deepcopy(annotated)
            mutations = []
            for side, path, after in changes:
                target = actual_original if side == "original" else actual_cumulative
                for key in path[:-1]:
                    target = target[key]
                present = path[-1] in target
                before = copy.deepcopy(target[path[-1]]) if present else None
                target[path[-1]] = copy.deepcopy(after)
                mutations.append(dict(side=side, path=list(path), before_present=present,
                                      before=before, after=copy.deepcopy(after)))
            try:
                fn(actual_original, actual_cumulative)
            except ValueError as error:
                rows.append(dict(name=implementation + "/" + name, helper_role=implementation,
                                 role="public_mean", status="PASS", expected_acceptance=False,
                                 original_derivation=prior_pin, cumulative_derivation=current_pin,
                                 complete_mutations=mutations,
                                 refusal=dict(type=type(error).__name__, message=str(error))))
            else:
                raise ValueError("invalid original adapter edit annotation accepted: " + implementation + "/" + name)
    scalar = api.source_check(inputs.read, FIXED["scalar_api"])
    need(scalar["schema"] == "heptatorch.f64-metadata-owner-preservation.scalar-api-source-route.v1"
         and scalar["status"] == "PASS_COMPLETE_SOURCE_ROUTE_ONLY"
         and scalar["integration"] == FIXED["scalar_api"]
         and scalar["complete_fixed_inputs"] == api.FIXED
         and scalar["full_adapter_forward_inverse"] is True
         and scalar["original_count_only_route_full_forward_inverse"] is True
         and scalar["previous_owner_provenance_route_full_forward_inverse"] is True
         and scalar["immediate_F64_owner_route_full_forward_inverse"] is True
         and scalar["original_164_adapter_changed"] is False
         and scalar["retained_scalar_adapter_only_empty_count_changed"] is True
         and scalar["scalar_adapter_only_empty_count_changed"] is False
         and (scalar["paired_cases"], scalar["native_controls"], scalar["native_empty_proofs"]) == (29, 3, 4)
         and scalar["actual_native"] is False and scalar["actual_Torch"] is False
         and scalar["numerical_qualification_claimed"] is False,
         "actual entire scalar API source_check executes its unchanged plans and complete source routes")
    rows.append(dict(name="scalar_api/complete-source-check", helper_role="scalar_api_complete_source",
                     role="scalar_index29", status="PASS", expected_acceptance=True,
                     original_derivation=prior_pin, cumulative_derivation=current_pin,
                     integration=FIXED["scalar_api"], full_source_check_executed=True))
    need(len(rows) == len({row["name"] for row in rows}) == 23
         and sum(row["expected_acceptance"] for row in rows) == 11
         and sum(row["helper_role"] == "numeric_binding" for row in rows) == 11
         and sum(row["helper_role"] == "scalar_api" for row in rows) == 11,
         "both real helpers retain five positives/six refusals and the complete API source positive")
    return dict(schema="heptatorch.f64-metadata-owner-preservation.original-edit-annotation-source-controls.v1",
                status="PASS_ACTUAL_ORIGINAL_EDIT_ANNOTATION_SOURCE_CONTROLS_ONLY",
                helper_source=FIXED["numeric_bindings"], scalar_API_source=FIXED["scalar_api"],
                helper=helper_name, identical_complete_helper_definition=identity(verifier_body),
                original_derivation=prior_pin, cumulative_derivation=current_pin,
                controls=rows, control_count=23, positive_count=11, rejection_count=12,
                numeric_helper_controls=11, scalar_API_helper_controls=11, complete_scalar_API_controls=1,
                complete_scalar_API_source_route=scalar, actual_complete_scalar_API_source_check=True,
                actual_CPython=True, actual_complete_fixed_proofs_read=True,
                explicit_source_dictionary_mutations=True, actual_native=False, actual_Torch=False,
                actual_HIA_compiler=False, Runtime_constructed=False, Owner_constructed=False,
                numerical_qualification_claimed=False)


def run_adapter_and_binding_controls(inputs, root, output, fixtures):
    base = source_module(inputs, FIXED["physical_common"], "owner_source_original_physical_common")
    expected = {key: FIXED[key] for key in ("owner_source", "owner_component", "complete_unit_inputs")}
    def sample(profile):
        schema = ("heptatorch.float32-metadata-owner-preservation.complete-core-candidate-native-admission.v1"
                  if profile == "float32-metadata-owner-original-core-suites-v1"
                  else "heptatorch.float32-metadata-owner-preservation.complete-public-native-admission.v1")
        proof = dict(schema=schema, status="PASS_ACTUAL_CANDIDATE_BUILD_ONLY_PENDING_PUBLIC_EXECUTION",
                     original_Owner_source_unchanged=False, exact_owner_successor_verified=True,
                     all63_predecessor_non_owner_units_unchanged=True, **copy.deepcopy(expected))
        terminal = dict(owner_successor_profile=profile, original_Owner_source_unchanged=False,
                        complete_original_build_readback=copy.deepcopy(proof),
                        owner_successor_source=copy.deepcopy(expected["owner_source"]),
                        owner_successor_component=copy.deepcopy(expected["owner_component"]),
                        owner_successor_complete_units=copy.deepcopy(expected["complete_unit_inputs"]))
        return terminal, proof
    rows, imports = [], []
    for role, fixed in FIXED["original_adapters"].items():
        module = source_module(inputs, fixed["after"], "actual_owner_source_adapter_" + role)
        fn = module.verify_owner_successor_provenance
        need(module.NativeAPI.verify_after_close.__globals__ is module.__dict__
             and module.NativeAPI.verify_after_close.__globals__["verify_owner_successor_provenance"] is fn,
             "the actual original readback method resolves this exact imported helper")
        imports.append(dict(role=role, source=fixed["after"], complete_module_imported=True))
        for kind in ("exact-current-profile-and-pins", "old-profile-rejected", "wrong-Owner-pin-rejected"):
            terminal, proof = sample(fixed["profile"])
            profile = fixed["profile"]
            if kind == "old-profile-rejected":
                profile = "public4019-reductions-union-candidate-v1"
            if kind == "wrong-Owner-pin-rejected":
                terminal["owner_successor_source"]["sha256"] = "0" * 64
            observed = None
            try:
                returned = fn(base, terminal, proof, profile)
            except ValueError as error:
                observed = dict(type=type(error).__name__, message=str(error))
            need((observed is None and returned is True) if kind == "exact-current-profile-and-pins"
                 else observed is not None,
                 "actual fixed adapter provenance control " + role + "/" + kind)
            rows.append(dict(role=role, case=kind, status="PASS", profile=profile,
                             complete_terminal_fixture=terminal, complete_proof_fixture=proof,
                             expected_acceptance=kind == "exact-current-profile-and-pins", refusal=observed))
    verifier = source_module(inputs, FIXED["numeric_bindings"], "actual_numeric_Owner_binding_controls")
    annotation_controls = run_original_adapter_edit_annotation_controls(inputs, verifier)
    fixture_rows = []
    for label in ("public_mean", "public_interfaces", "f32", "arg"):
        original = fixtures[label]
        role = FIXED[label]["public_role"]
        positive = verifier.verify(original, inputs.read, role)
        need(positive["status"] == "PASS_COMPLETE_SOURCE_BINDINGS_ONLY"
             and positive["actual_native"] is False and positive["actual_Torch"] is False,
             "actual complete finite binding positive")
        fixture_rows.append(dict(collector=label, case="exact-fixture", status="PASS",
                                 positive=positive, expected_acceptance=True))
        changes = (
            ("old-adapter-rejected", ("programs", "native_adapter"), original["owner_adapter_parent"]),
            ("wrong-Owner-pin-rejected", ("owner_source", "sha256"), "0" * 64),
            ("old-profile-rejected", ("profile_contract", "filename"), "profiles/training-runtime.json"),
        )
        for name, path, new in changes:
            changed = copy.deepcopy(original)
            previous = copy.deepcopy(changed[path[0]][path[1]])
            changed[path[0]][path[1]] = copy.deepcopy(new)
            try:
                verifier.verify(changed, inputs.read, role)
            except ValueError as error:
                fixture_rows.append(dict(collector=label, case=name, status="PASS", expected_acceptance=False,
                    original_fixture=FIXED[label]["fixture"],
                    complete_mutation=dict(path=list(path), before=previous, after=new),
                    refusal=dict(type=type(error).__name__, message=str(error))))
            else:
                raise ValueError("invalid current Owner numerical fixture accepted: " + label + "/" + name)
    need(len(imports) == 7 and len(rows) == 21 and len(fixture_rows) == 16
         and sum(row["expected_acceptance"] for row in rows) == 7
         and sum(row["expected_acceptance"] for row in fixture_rows) == 4,
         "seven actual module positives/fourteen refusals and four finite-binding positives/twelve refusals")
    report = dict(schema="heptatorch.float32-metadata-owner-preservation.actual-adapter-source-controls.v1",
                  status="PASS_ACTUAL_ADAPTER_AND_BINDING_SOURCE_CONTROLS_ONLY",
                  actual_CPython=True, actual_original_modules_imported=imports,
                  adapter_control_count=21, adapter_positive_count=7, adapter_rejection_count=14,
                  complete_adapter_controls=rows, fixture_control_count=16,
                  fixture_positive_count=4, fixture_rejection_count=12,
                  complete_fixture_controls=fixture_rows, explicit_source_dictionary_fixtures=True,
                  complete_original_adapter_edit_annotation_controls=annotation_controls,
                  actual_native=False, actual_Torch=False, actual_HIA_compiler=False,
                  Runtime_constructed=False, Owner_constructed=False, numerical_qualification_claimed=False)
    path = output / "adapter-binding-controls.json"
    fact = write(path, report)
    saved, again = whole(path, fact["identity"], SOURCE_REPORT_LIMIT)
    need(again == fact and saved == encode(report) and encode(decode(saved)) == saved,
         "complete real-file source controls retained and reread")
    return dict(file=fact, adapter_controls=21, fixture_controls=16,
                original_adapter_edit_annotation_controls=23,
                complete_imported_adapters=imports, actual_native=False, actual_Torch=False)


def validate_source_report(label, fixture, output):
    raw, fact = whole(output / "source-report.json", limit=SOURCE_REPORT_LIMIT)
    value = decode(raw)
    fixed = FIXED[label]
    need(value["schema"] == fixed["source_schema"] and value["status"] == fixed["source_status"]
         and value["fixture"] == fixed["fixture"] and value["actual_CPython"] is True
         and value["actual_native"] is False and value["actual_Torch"] is False,
         "actual complete original SOURCE report and no numerical execution")
    expected = [row for row in fixture["files"] if row["path"].endswith(".py")]
    need(value["compiled"] == expected and len(expected) == fixed["declared_python"]
         and value["controlled_process_fixtures"] == 32
         and value["actual_supervised_smoke_processes"] == 1,
         "all declared current Python inputs and the unchanged original SOURCE process populations")
    boundary = value["complete_boundary_source_controls"]["value"]
    boundary_raw, boundary_fact = whole(output / "boundary-source-controls/report.json", limit=SOURCE_REPORT_LIMIT)
    need(decode(boundary_raw) == boundary
         and boundary["schema"] == "heptatorch.private-reference.explicit-cache.source-controls.v2"
         and boundary["status"] == "PASS32_CONTROLLED_PROCESS_REAL_FILE_IO_SOURCE_ONLY"
         and boundary["actual_CPython"] is True and boundary["actual_Torch"] is False
         and boundary["actual_native"] is False and boundary["actual_process_started"] is False
         and boundary["controlled_process_fixtures"] is True and boundary["real_file_IO"] is True
         and boundary["numeric_qualification"] is False and boundary["retention_errors"] == []
         and boundary["case_count"] == boundary["successful_cases"] == 32
         and boundary["positive_cases"] == 2 and boundary["expected_refusals"] == 30
         and len(boundary["cases"]) == len(boundary["case_files"]) == 32
         and all(row["passed"] is True and row["actual_Torch"] is False
                 and row["actual_native"] is False for row in boundary["cases"]),
         "all original32 controlled SOURCE cases including30 actual refusals")
    smoke_raw, smoke_fact = whole(output / "process-writer-reader-smoke/runner.json", limit=SOURCE_REPORT_LIMIT)
    smoke = decode(smoke_raw)
    need(smoke == value["complete_smoke_process"]
         and smoke["started"] is True and smoke["exit_code"] == 0
         and smoke["timeout_seconds"] == 600 and smoke["stdout_EOF"] is True
         and smoke["stderr_EOF"] is True and smoke["forced_cleanup"] is False
         and smoke.get("timed_out", False) is False and "execution_error" not in smoke
         and smoke["cleanup_errors"] == [] and smoke["running_descendants_after_cleanup"] == []
         and smoke["stdout_bytes"] == smoke["stderr_bytes"] == 0,
         "the separate real original supervisor SOURCE smoke completed cleanly")
    for role in ("stdout", "stderr"):
        stream = stream_fact(output / "process-writer-reader-smoke" / ("runner." + role))
        need(stream["identity"]["bytes"] == 0
             and stream["identity"]["sha256"] == smoke[role + "_sha256"],
             "whole empty original SOURCE smoke stream")
    summary = dict(original_source_report_file=fact, complete_boundary_report_file=boundary_fact,
                   original_supervised_smoke_file=smoke_fact, compiled_Python_files=fixed["declared_python"],
                   boundary_controlled_cases=32, boundary_positive_cases=2,
                   boundary_expected_refusals=30, actual_supervised_smoke_processes=1,
                   actual_CPython=True, actual_native=False, actual_Torch=False,
                   numerical_qualification=False)
    need(value["complete_boundary_source_controls"]["fact"]["path"] == str(output / "boundary-source-controls/report.json"),
         "the original returned boundary report has the exact local source path")
    need(all(boundary_fact["identity"][key] == number for key, number in
             value["complete_boundary_source_controls"]["fact"]["identity"].items()),
         "the complete returned boundary report identities match the whole local file")
    for row, pin in zip(boundary["cases"], boundary["case_files"], strict=True):
        path = Path(pin["path"])
        path.relative_to(output / "boundary-source-controls")
        saved, unused = whole(path, pin, SOURCE_REPORT_LIMIT)
        need(decode(saved) == row, "every complete original boundary case file equals the saved return")
    if label in ("f32", "arg"):
        public_raw, public_fact = whole(output.parent.parent / "public-source/controls/source-controls-report.json",
                                        limit=SOURCE_REPORT_LIMIT)
        retained_public = value["complete_composed_public_SOURCE"]
        need(decode(public_raw) == retained_public["value"]
             and retained_public["fact"]["path"] == public_fact["path"]
             and retained_public["fact"]["physical"] == public_fact["physical"]
             and all(public_fact["identity"][key] == item for key, item in retained_public["fact"]["identity"].items()),
             "same complete fresh public package SOURCE report was admitted by this actual driver")
        group_specs = ([("dim_sum", 23, "dim-sum-source-controls", "dim-sum-source-process"),
                        ("mean", 49, "mean-source-controls", "mean-source-process")]
                       if label == "f32" else
                       [("arg_reduce", 46, "arg-reduce-source-controls", "arg-reduce-source-process")])
        groups = {}
        for name, count, subdir, process_dir in group_specs:
            record = value["complete_" + name + "_source_controls"]
            saved, actual = whole(output / subdir / "source-report.json", limit=SOURCE_REPORT_LIMIT)
            controlled = decode(saved)
            need(controlled == record["value"] and record["fact"]["path"] == actual["path"]
                 and record["fact"]["physical"] == actual["physical"]
                 and all(actual["identity"][key] == item for key, item in record["fact"]["identity"].items())
                 and controlled["status"] == "PASS_SOURCE_CONTROLS"
                 and value[name + "_SOURCE_controls"] == count
                 and len(controlled["checks"]) == len({row["name"] for row in controlled["checks"]}) == count
                 and all(row["status"] == "PASS" for row in controlled["checks"])
                 and controlled["CPython_source_compiled"] is True
                 and controlled["call_recorder_is_explicit_fixture"] is True
                 and all(controlled[key] is False for key in ("numerical_tensor_math_performed",
                                                              "native_executed", "Torch_executed",
                                                              "HIA_compiler_executed"))
                 and "failure" not in controlled,
                 "complete original finite method SOURCE controls for " + name)
            process_raw, process_fact = whole(output / process_dir / "runner.json", limit=SOURCE_REPORT_LIMIT)
            process_value = decode(process_raw)
            need(process_value == value["complete_" + name + "_source_process"]
                 and process_value["timeout_seconds"] == 600 and process_value["started"] is True
                 and process_value["exit_code"] == 0 and process_value["stdout_EOF"] is True
                 and process_value["stderr_EOF"] is True and process_value["forced_cleanup"] is False
                 and process_value.get("timed_out", False) is False and "execution_error" not in process_value
                 and process_value["cleanup_errors"] == [] and process_value["running_descendants_after_cleanup"] == [],
                 "complete original supervised600-second source execution for " + name)
            streams = {}
            for role in ("stdout", "stderr"):
                stream = stream_fact(output / process_dir / ("runner." + role))
                need(stream["identity"]["bytes"] == process_value[role + "_bytes"]
                     and stream["identity"]["sha256"] == process_value[role + "_sha256"],
                     "all whole original method SOURCE output bytes remain retained")
                streams[role] = stream
            need(streams["stderr"]["identity"]["bytes"] == 0, "successful original method SOURCE has empty stderr")
            groups[name] = dict(complete_control_report=actual, control_count=count,
                               complete_process_receipt=process_fact, complete_process_streams=streams)
        for path, record in value["complete_original_inputs_after"].items():
            unused, actual = whole(Path(path), record["identity"])
            need(actual["path"] == record["path"] and actual["physical"] == record["physical"]
                 and all(actual["identity"][key] == item for key, item in record["identity"].items()),
                 "the actual driver's entire original source input population remains unchanged")
        summary["complete_original_method_source_groups"] = groups
        summary["complete_current_public_SOURCE"] = public_fact
        need("error" not in value and "complete_primary" not in value, "no hidden SOURCE primary error")
        need(whole(output / "source-report.json", fact["identity"])[1] == fact,
             "entire original SOURCE report remains unchanged through independent readback")
        return summary


    if label in ("public_mean", "public_interfaces"):
        if label == "public_mean":
            need(value["primary_present"] is False and value["complete_retention_errors"] == []
                 and value["original_Prepared_SOURCE_controls"] == 13,
                 "complete successful original mean SOURCE retention and13 Prepared controls")
            controls = value["complete_original_source_controls"]
            need(controls["classification"] == "NON_NATIVE" and controls["complete"] is True
                 and controls["passed"] is True and controls["cases"] == 13
                 and controls["native_executed"] is False and controls["Torch_executed"] is False,
                 "all13 complete original NON_NATIVE Prepared controls")
            imported = value["complete_public_source_interfaces"]
            import_raw, import_fact = whole(
                output / "public-source-interfaces/source-interface-report.json", limit=SOURCE_REPORT_LIMIT)
            need(decode(import_raw) == imported
                 and imported["schema"] == "heptatorch.f64.mean-ad.public-import-source-controls.v1"
                 and imported["status"] == "PASS_ACTUAL_CPYTHON_PUBLIC_IMPORT_INTERFACES"
                 and imported["actual_CPython"] is True and imported["actual_native"] is False
                 and imported["actual_Torch"] is False and imported["actual_HIA_compiler"] is False
                 and imported["primary_present"] is False and imported["complete_retention_errors"] == []
                 and imported["numerical_qualification_claimed"] is False
                 and imported["manual_package_export_alias_assigned"] is False
                 and imported["copied_original_nn_and_optimizer_sources_unchanged"] is True,
                 "complete actual real-package import report is SOURCE only")
            need(imported["complete_compiled_programs"] ==
                 [dict(role=role, source=pin) for role, pin in fixture["programs"].items()]
                 and len(imported["complete_compiled_programs"]) == 17,
                 "all17 complete current mean roles compile before the same five actual imports")
            labels = ["complete-public-import-a", "complete-public-import-b",
                      "wrong-complete-initializer-identity", "missing-original-optimizer-bridge",
                      "occupied-real-package-namespace"]
            cases = imported["controlled_cases"]
            need([row["name"] for row in cases] == labels and len(cases) == 5
                 and all(row["status"] == "PASS" and row["all_actual_candidate_namespaces_removed"] is True
                         and row["complete_before_sys_path"] == row["complete_after_sys_path"] for row in cases),
                 "five original actual import/rejection/namespace-cleanup controls")
            need(all(row["binding"]["complete_initializer_executed"] is True
                     and row["binding"]["original_absolute_imports_executed"] is True
                     and row["actual_call_form_interfaces"] == ["tensor", "functional"] for row in cases[:2]),
                 "both positive actual whole-package imports retain both public call forms")
            need([row["expected_error"]["type"] for row in cases[2:]] ==
                 ["ValueError", "ModuleNotFoundError", "ValueError"],
                 "all three original actual import-boundary refusals")
            summary.update(original_Prepared_SOURCE_controls=13, actual_public_import_controls=5,
                           compiled_mean_program_roles=17, complete_public_import_report_file=import_fact)
        else:
            need(value["actual_HIA_compiler"] is False
                 and value["source_only_qualification_transferred"] is False
                 and "error" not in value and "complete_public_source_interfaces" not in value
                 and "original_Prepared_SOURCE_controls" not in value,
                 "interfaces SOURCE has its own32 controls and no transferred mean controls")
            summary.update(original_Prepared_SOURCE_controls=0, actual_public_import_controls=0)
        need("error" not in value and "complete_primary" not in value, "no hidden SOURCE primary error")
        need(whole(output / "source-report.json", fact["identity"])[1] == fact,
             "entire original SOURCE report remains unchanged through independent readback")
        return summary


    if label == "core_mean":
        need(value["primary_present"] is False and value["complete_retention_errors"] == []
             and value["original_Prepared_SOURCE_controls"] == 13,
             "complete original mean SOURCE retention and13 Prepared controls")
        controls = value["complete_original_source_controls"]
        need(controls["classification"] == "NON_NATIVE" and controls["complete"] is True
             and controls["passed"] is True and controls["cases"] == 13
             and controls["native_executed"] is False and controls["Torch_executed"] is False,
             "all13 complete original NON_NATIVE Prepared controls")
        summary["original_Prepared_SOURCE_controls"] = 13
    elif label == "core_typed":
        record = value["complete_typed_permute_source_controls"]
        saved, actual = whole(output / "typed-permute-source-controls/source-report.json",
                              limit=SOURCE_REPORT_LIMIT)
        controlled = decode(saved)
        need(controlled == record["value"] and record["fact"]["path"] == actual["path"]
             and record["fact"]["physical"] == actual["physical"]
             and all(actual["identity"][key] == item for key, item in record["fact"]["identity"].items())
             and value["typed_permute_SOURCE_controls"] == 26,
             "complete original typed SOURCE return and saved file")
        need(controlled["schema"]=="heptatorch.typed-permute-noad.source-controls.v1"
             and controlled["status"]=="PASS_SOURCE_CONTROLS"
             and len(controlled["checks"])==26
             and len({row["name"] for row in controlled["checks"]})==26
             and all(row["status"]=="PASS" for row in controlled["checks"])
             and controlled["positive_controls"]==8 and controlled["negative_controls"]==18
             and controlled["complete_functions_examined"]==260
             and controlled["new_guard_rows"]==36
             and controlled["CPython_source_compiled"] is True
             and controlled["original_parser_structure_ssa_executed"] is True
             and controlled["actual_suite_compiled_only"] is True
             and controlled["actual_suite_executed"] is False
             and controlled["HIA_execution"] is False
             and controlled["numerical_tensor_math_performed"] is False
             and controlled["native_executed"] is False
             and controlled["HIA_compiler_executed"] is False
             and controlled["Torch_executed"] is False
             and "complete_failure" not in controlled,
             "actual fixed26 parser/structure/SSA controls without numerical execution")
        directory = output / "typed-permute-source-process"
        process_raw, process_fact = whole(directory / "runner.json", limit=SOURCE_REPORT_LIMIT)
        process = decode(process_raw)
        need(process == value["complete_typed_permute_source_process"]
             and value["actual_typed_permute_source_control_processes"] == 1
             and process["timeout_seconds"] == 600 and process["started"] is True
             and process["exit_code"] == 0 and process["stdout_EOF"] is True and process["stderr_EOF"] is True
             and process["forced_cleanup"] is False and process.get("timed_out", False) is False
             and "execution_error" not in process and process["cleanup_errors"] == []
             and process["running_descendants_after_cleanup"] == [],
             "whole original supervised typed SOURCE execution")
        streams = {}
        for role in ("stdout", "stderr"):
            stream = stream_fact(directory / ("runner." + role))
            need(stream["identity"]["bytes"] == process[role + "_bytes"]
                 and stream["identity"]["sha256"] == process[role + "_sha256"],
                 "complete typed SOURCE output bytes remain retained")
            streams[role] = stream
        need(streams["stderr"]["identity"]["bytes"] == 0, "successful typed SOURCE has empty stderr")
        summary["complete_original_typed_controls"] = dict(report=actual, process=process_fact,
                                                           streams=streams, controls=26, positive=8, negative=18)
    else:
        raise ValueError("undeclared source collector")
    for path, record in value["complete_original_inputs_after"].items():
        unused, actual = whole(Path(path), record["identity"])
        need(actual["path"] == record["path"] and actual["physical"] == record["physical"]
             and all(actual["identity"][key] == item for key, item in record["identity"].items()),
             "the actual driver's entire original source input population remains unchanged")
    need("error" not in value and "complete_primary" not in value
         and value.get("primary_present", False) is False and value.get("complete_retention_errors", []) == [],
         "no hidden SOURCE primary or retention error")
    need(whole(output / "source-report.json", fact["identity"])[1] == fact,
         "entire original SOURCE report remains unchanged through independent readback")
    return summary


def run_serialization_controls(inputs, root, output, labels):
    pin = FIXED["serialization_controls"]
    module = types.ModuleType("public_collectors_actual_serialization_SOURCE_controls")
    module.__file__ = str(root / pin["path"])
    exec(compile(inputs.read(pin), module.__file__, "exec", dont_inherit=True, optimize=0), module.__dict__)
    need(module.FIXED == FIXED["serialization_dependencies"]
         and module.SCHEMA == "heptatorch.serialized-return.actual-cpython-source-controls.v1"
         and module.STATUS == "PASS_ACTUAL_CPYTHON_SERIALIZATION_SOURCE_ONLY"
         and module.REPORT_NAME == "serialization-report.json",
         "the fixed complete shared serialization-control program and dependencies")
    drivers = {label: FIXED[label]["driver"] for label in labels}
    directory = output / "serialization-controls"
    returned = module.run(root, drivers, directory)
    expected = encode(returned)
    saved, fact = whole(directory / "serialization-report.json", limit=SOURCE_REPORT_LIMIT)
    value = decode(saved)
    need(saved == expected and encode(value) == expected and encode(returned) == expected,
         "complete actual serialization report retained in its original JSON byte form")
    again, actual = whole(directory / "serialization-report.json", fact["identity"], SOURCE_REPORT_LIMIT)
    need(again == saved and actual == fact, "whole serialization report remains physically unchanged")
    need(value["schema"] == module.SCHEMA and value["status"] == module.STATUS
         and value["actual_CPython"] is True and value["actual_original_file_IO"] is True
         and value["actual_HIA_compiler"] is False and value["actual_native"] is False
         and value["actual_Torch"] is False and value["Tensor_methods_simulated"] is False
         and value["native_objects_constructed"] is False
         and value["full_PyTorch_qualification"] is False
         and value["old_image_qualification_transferred"] is False
         and value["historical_native_run_reclassified"] is False
         and value["historical_first_predicate_recorded"] is False,
         "actual file-retention controls have no native or historical qualification claim")
    need(value["immutable_dependencies"] == FIXED["serialization_dependencies"]
         and value["executing_module"] == wanted(pin)
         and value["actual_driver_count"] == 2 and set(value["helpers"]) == set(drivers)
         and value["helper_positive_control_count"] == 4
         and value["helper_rejection_control_count"] == 16
         and value["original_guard_control_count"] == 2,
         "both current drivers and every original positive/negative helper control")
    all_pins = [pin, *FIXED["serialization_dependencies"].values(), *drivers.values()]
    compiled = {str(root / row["path"]): wanted(row) for row in all_pins}
    need(value["complete_python_compile_count"] == len(compiled)
         and value["complete_compiled_python"] == compiled
         and set(value["whole_physical_inputs"]) == set(compiled),
         "every complete source was compiled and retained by the shared controls")
    for path, observed in value["whole_physical_inputs"].items():
        bound = inputs.rows[path]["fact"]
        need(observed["path"] == bound["path"] and observed["physical"] == bound["physical"]
             and observed["identity"] == {key: bound["identity"][key] for key in ("bytes", "sha256")},
             "every actual control source read matches the independently bound complete input")

    def check_file(record, within):
        path = Path(record["path"])
        path.relative_to(within)
        full, current = whole(path, record["identity"], SOURCE_REPORT_LIMIT)
        need(current["path"] == record["path"] and current["physical"] == record["physical"]
             and {key: current["identity"][key] for key in ("bytes", "sha256")} == record["identity"],
             "each complete actual control file remains physically identical")
        return full

    names = ["plain-json-positive", "tuple-metadata-positive", "same-bytes-replaced-file",
             "substituted-saved-value", "noncanonical-saved-bytes", "altered-decoded-projection",
             "returned-mutated-after-write", "expected-not-bytes", "saved-not-bytes",
             "duplicate-JSON-field"]
    messages = [None, None, module.PHYSICAL_MESSAGE, module.BYTES_MESSAGE, module.BYTES_MESSAGE,
                module.DECODE_MESSAGE, module.MUTATION_MESSAGE, module.TYPE_MESSAGE,
                module.TYPE_MESSAGE, "duplicate JSON field"]
    for label, helper in value["helpers"].items():
        need(helper["driver"] == drivers[label]
             and helper["entire_helper"] == wanted(FIXED["serialization_helper"])
             and helper["actual_helper_executed"] is True and helper["status"] == "PASS"
             and helper["native_objects_constructed"] is False
             and helper["positive_control_count"] == 2 and helper["rejection_control_count"] == 8
             and [row["name"] for row in helper["cases"]] == names,
             "the complete actual helper and every fixed case for " + label)
        for row, message in zip(helper["cases"], messages, strict=True):
            need(row["status"] == "PASS" and row["actual_original_file_IO"] is True
                 and row["native_objects_constructed"] is False
                 and row["expected_rejection_message"] == message,
                 "each actual file-IO control retains its original classification")
            observed = check_file(row["actual_physical_fact"], directory / label)
            if row["saved_argument"]["type"] == "bytes":
                record = row["saved_argument"]
                need(identity(observed) == record["identity"]
                     and module.base64.b64decode(record["complete_base64"], validate=True) == observed,
                     "every saved bytes argument is the complete actual retained control file")
            if message is None:
                need(row["rejection"] is None, "both positive serialization controls returned")
            else:
                need(row["rejection"]["type"] == "ValueError"
                     and message in row["rejection"]["message"],
                     "each negative control rejected at its fixed independent predicate")
    original = value["original_guard_controls"]
    need([row["name"] for row in original] ==
         ["original-plain-json-guard", "original-tuple-json-guard"]
         and value["controlled_original_first_predicate"] is True
         and value["controlled_original_tuple_second_predicate"] is False,
         "the complete original guard has two explicit source-only observations")
    for index, row in enumerate(original):
        need(row["status"] == "PASS" and row["actual_original_function_executed"] is True
             and row["original_file"] == str(root / FIXED["serialization_dependencies"]["original_typed_driver"]["path"])
             and row["original_first_predicate"] is True
             and row["original_second_predicate"] is (index == 0)
             and row["controlled_tuple_metadata"] is (index == 1)
             and row["historical_native_run_reclassified"] is False
             and row["historical_first_predicate_recorded"] is False
             and row["actual_native_or_Tensor_objects"] is False,
             "controlled original guard results never reclassify the historical native run")
        observed = check_file(row["actual_fact"], directory / row["name"])
        need(identity(observed) == row["saved"]
             and module.base64.b64decode(row["complete_saved_base64"], validate=True) == observed,
             "complete original guard source-control bytes are retained")
    progress_names = ["original-reference-ProgressAPI-initial",
                      "original-reference-ProgressAPI-atomic-replacement",
                      "original-native-file-writer-initial",
                      "original-native-file-writer-atomic-replacement",
                      "actual-request-event-encoder-is-not-progress"]
    need(value["actual_progress_positive_control_count"] == 8
         and value["actual_progress_rejection_control_count"] == 2
         and value["total_control_count"] == 32 and len(compiled) == 12,
         "all eight actual progress writer successes and both actual event-format refusals")
    for label, helper in value["helpers"].items():
        need(helper["actual_progress_positive_control_count"] == 4
             and helper["actual_progress_rejection_control_count"] == 1
             and [row["name"] for row in helper["original_progress_cases"]] == progress_names,
             "every original writer initial/replacement and event-format case for " + label)
        for index, row in enumerate(helper["original_progress_cases"]):
            need(row["status"] == "PASS" and row["actual_original_file_IO"] is True
                 and row["expected"]["type"] == row["saved_argument"]["type"] == "bytes",
                 "complete actual progress control bytes and classification")
            expected_bytes = module.base64.b64decode(row["expected"]["complete_base64"], validate=True)
            saved_bytes = module.base64.b64decode(row["saved_argument"]["complete_base64"], validate=True)
            need(identity(expected_bytes) == row["expected"]["identity"]
                 and identity(saved_bytes) == row["saved_argument"]["identity"]
                 and encode(row["returned_complete_JSON_projection"]) == expected_bytes,
                 "the complete frozen bytes and saved projection survive progress replacement")
            if index < 4:
                need(row["actual_original_writer_executed"] is True
                     and row["native_adapter_instance_constructed"] is False
                     and row["native_Runtime_or_Tensor_constructed"] is False
                     and row["rejection"] is None and saved_bytes == expected_bytes
                     and row["actual_physical_fact"] == row["original_physical_fact"]
                     and row["first_write"] is (index in (0, 2))
                     and row["previous_progress_checked"] is (index == 3),
                     "actual original writer bytes pass the same complete serialization helper")
                if index < 2:
                    need(row["original_writer"]["driver"] == str(root / drivers[label]["path"]),
                         "the actual current driver's complete original ProgressAPI was executed")
                else:
                    providers = row["original_writer"]["all_equivalent_original_providers"]
                    roles = ("original_mean_native_adapter", "original_typed_native_adapter",
                             "original_interfaces_native_adapter")
                    need(set(providers) == set(roles)
                         and all(providers[role]["source"] == FIXED["serialization_dependencies"][role]
                                 and providers[role]["entire_method"] == row["original_writer"]["complete_method"]
                                 for role in roles)
                         and row["original_writer"]["executed_source"] ==
                             str(root / FIXED["serialization_dependencies"]["original_mean_native_adapter"]["path"]),
                         "all three complete original native writer providers are bound")
                if index in (1, 3):
                    observed = check_file(row["actual_physical_fact"], directory / label / "original-progress")
                    need(observed == saved_bytes, "the complete final atomic progress replacement is unchanged")
                else:
                    # The original writer intentionally replaced this path later.
                    need(row["actual_physical_fact"]["identity"] ==
                         {key: identity(saved_bytes)[key] for key in ("bytes", "sha256")},
                         "initial progress bytes remain complete in the report after actual replacement")
            else:
                need(row["actual_original_encode_executed"] is True
                     and row["original_request_journal_file_created"] is False
                     and row["native_objects_constructed"] is False
                     and row["original_writer"] == FIXED["serialization_dependencies"]["original_request_journal"]
                     and row["rejection"]["type"] == "ValueError"
                     and module.BYTES_MESSAGE in row["rejection"]["message"]
                     and saved_bytes != expected_bytes and encode(decode(saved_bytes)) == expected_bytes,
                     "actual compact event formatting is rejected as complete suite progress")
                observed = check_file(row["actual_physical_fact"], directory / label / "original-progress")
                need(observed == saved_bytes, "complete rejected event-format bytes remain retained")

    need("torch" not in sys.modules, "serialization controls never imported Torch")
    return dict(program=pin, immutable_dependencies=FIXED["serialization_dependencies"],
                complete_report_file=fact, actual_CPython=True, actual_original_file_IO=True,
                actual_native=False, actual_Torch=False, actual_HIA_compiler=False,
                historical_native_run_reclassified=False, actual_driver_count=2,
                helper_positive_control_count=4, helper_rejection_control_count=16,
                original_guard_control_count=2, total_control_count=value["total_control_count"],
                complete_python_compile_count=len(compiled), fixed_case_names=names,
                actual_progress_positive_control_count=8, actual_progress_rejection_control_count=2,
                progress_case_names=progress_names)


def execute_public_source(inputs, root, output, supervisor):
    directory = native_source_directory(output, "public_source")
    directory.mkdir(parents=True)
    process = directory / "source-process"
    process.mkdir()
    target = directory / "controls"
    command = [str(Path(sys.executable).resolve(strict=True)), "-I", "-S", "-B",
               str(root / FIXED["canonical_source_program"]["path"]), "--repository", str(root),
               "--fixture", str(root / FIXED["canonical_source_fixture"]["path"]),
               "--fixture-sha256", FIXED["canonical_source_fixture"]["sha256"], "--output", str(target)]
    row = dict(status="ENTERED", program=FIXED["canonical_source_program"],
               fixture=FIXED["canonical_source_fixture"], argv=command,
               actual_native=False, actual_Torch=False, actual_HIA_compiler=False,
               complete_retention_errors=[])
    primary = None
    try:
        row["intent_file"] = write(process / "source-intent.json",
            dict(argv=command, cwd=str(root), timeout_seconds=SOURCE_TIMEOUT_SECONDS,
                 mode="source", numerical_modes_invoked=False))
        receipt = supervisor.execute(command, process, SOURCE_TIMEOUT_SECONDS, cwd=root, mirror_stderr=False)
        row["original_supervisor_receipt"] = receipt
        row["complete_original_process"] = original_process(receipt, command, process)
        saved, fact = whole(target / "source-controls-report.json", limit=SOURCE_REPORT_LIMIT)
        value = decode(saved)
        S = decode(inputs.read(FIXED["canonical_source_fixture"]))
        expected = {pin["path"]: wanted(pin) for pin in S["files"]}
        need(value["schema"] == "heptatorch.float32-metadata-owner-preservation.public-source-controls.v1"
             and value["status"] == "PASS_SOURCE_IMPORT_CONTROLS_ONLY"
             and value["actual_CPython"] is True and value["primary_present"] is False
             and value["complete_fixture_identity"] == wanted(FIXED["canonical_source_fixture"])
             and value["complete_source_inputs"] == expected
             and value["complete_unique_input_paths"] == len(expected) == 656
             and {item["source"]["path"]: wanted(item["source"]) for item in value["complete_compiled_inputs"]} ==
                 {name: pin for name, pin in expected.items() if name.endswith(".py")}
             and len(value["complete_compiled_inputs"]) == 260
             and value["all_programs_fully_compiled"] is True
             and value["source_rejection_control_count"] == len(value["complete_negative_controls"]) == 17
             and all(item["status"] == "REJECTED" for item in value["complete_negative_controls"])
             and value["original_full_package_import_controls"] == 5
             and value["actual_class_source_checks"] == 44
             and value["scalar_behavior_source_controls"] == 75
             and value["original_scalar_behavior_groups"] == 46
             and value["additional_scalar_behavior_groups"] == 29
             and value["actual_staging_source_path_read"]["status"] == "PASS"
             and value["complete_cleanup_errors"] == value["complete_retention_errors"] == []
             and all(value[key] is False for key in ("actual_native", "actual_Torch", "actual_HIA_compiler",
                 "Runtime_instantiated", "Tensor_operations_executed", "original_comparator_executed",
                 "numerical_qualification_claimed", "manual_package_exports_assigned")),
             "fresh complete current public package SOURCE before either numerical collector")
        behavior_raw, behavior_fact = whole(target / "scalar-behavior/source-report.json", limit=SOURCE_REPORT_LIMIT)
        behavior = decode(behavior_raw)
        claimed = value["complete_scalar_behavior_report"]
        need(claimed["fact"]["path"] == behavior_fact["path"]
             and claimed["fact"]["physical"] == behavior_fact["physical"]
             and all(behavior_fact["identity"][key] == item for key, item in claimed["fact"]["identity"].items())
             and claimed["complete_utf8_identity"] == identity(behavior_raw)
             and behavior["status"] == "PASS_SOURCE_CONTROLS"
             and len(behavior["checks"]) == len({item["name"] for item in behavior["checks"]}) == 75
             and all(item["status"] == "PASS" for item in behavior["checks"]),
             "whole actual75 final-Runtime source method controls stay independently retained")
        imported = value["complete_original_five_control_report"]
        need(imported["status"] == "PASS_ACTUAL_CPYTHON_PUBLIC_IMPORT_INTERFACES"
             and len(imported["controlled_cases"]) == 5
             and all(item["status"] == "PASS" for item in imported["controlled_cases"]),
             "all five original complete package import controls remain successful")
        terminal_raw, terminal_fact = whole(
            target / "terminal-owner-provenance/source-report.json", limit=SOURCE_REPORT_LIMIT)
        terminal = decode(terminal_raw)
        record = value["complete_terminal_owner_provenance_report"]
        need(record["fact"]["path"] == terminal_fact["path"]
             and record["fact"]["physical"] == terminal_fact["physical"]
             and all(terminal_fact["identity"][key] == item for key, item in record["fact"]["identity"].items())
             and record["complete_utf8_identity"] == identity(terminal_raw)
             and record["program"] == FIXED["terminal_provenance"]
             and record["control_count"] == value["terminal_owner_provenance_source_controls"] == 14
             and record["positive_count"] == 2 and record["rejection_count"] == 12
             and terminal["schema"] == "heptatorch.float32-metadata-owner-preservation.terminal-provenance-source-controls.v1"
             and terminal["status"] == "PASS_ACTUAL_TERMINAL_PROVENANCE_SOURCE_ONLY"
             and terminal["control_count"] == len(terminal["controls"]) == 14
             and terminal["positive_count"] == 2 and terminal["rejection_count"] == 12
             and terminal["actual_CPython"] is True and terminal["explicit_source_dictionary_fixtures"] is True
             and all(item["status"] == "PASS" for item in terminal["controls"])
             and all(terminal[key] is False for key in
                     ("actual_Runtime_constructed", "actual_Owner_constructed", "actual_native",
                      "actual_HIA_compiler", "actual_Torch", "numerical_qualification_claimed",
                      "original_Owner_predicates_modified"))
             and len(value["controlled_source_mutations"]) == 5,
             "all14 exact source provenance controls and all five real component mutations")
        row["complete_terminal_provenance_report_file"] = terminal_fact
        row["terminal_provenance_controls"] = 14
        row["complete_report_file"] = fact
        row["complete_scalar_behavior_report_file"] = behavior_fact
        row["status"] = "PASS_ACTUAL_CURRENT_PUBLIC_SOURCE_ONLY"
    except BaseException as error:
        primary = error
        row["status"] = "FAIL_ACTUAL_CURRENT_PUBLIC_SOURCE"
        row["complete_primary"] = error_record(error)
    finally:
        retained = {}
        for name, path in (("receipt", process / "runner.json"), ("stdout", process / "runner.stdout"),
                           ("stderr", process / "runner.stderr"),
                           ("source_report", target / "source-controls-report.json"),
                           ("scalar_behavior_report", target / "scalar-behavior/source-report.json"),
                           ("terminal_provenance_report", target / "terminal-owner-provenance/source-report.json")):
            try:
                retained[name] = (dict(complete_file=stream_fact(path)) if os.path.lexists(path)
                                  else dict(path=str(path), observed_absent=True))
            except BaseException as error:
                row["complete_retention_errors"].append(dict(role=name, complete_error=error_record(error)))
                if primary is None:
                    primary = error
        row["complete_original_outputs_after_stop"] = retained
        if row["complete_retention_errors"]:
            row["status"] = "FAIL_ACTUAL_CURRENT_PUBLIC_SOURCE"
        try:
            write(directory / "source-verification.json", row)
        except BaseException as error:
            if primary is None:
                primary = error
    return row, primary


def execute_ancestral_public_source(inputs, root, output, supervisor):
    directory = native_source_directory(output, "ancestral_public_source")
    directory.mkdir(parents=True)
    process = directory / "source-process"
    process.mkdir()
    target = directory / "controls"
    command = [str(Path(sys.executable).resolve(strict=True)), "-I", "-S", "-B",
               str(root / ANCESTRAL_PUBLIC_FIXED["canonical_source_program"]["path"]), "--repository", str(root),
               "--fixture", str(root / ANCESTRAL_PUBLIC_FIXED["canonical_source_fixture"]["path"]),
               "--fixture-sha256", ANCESTRAL_PUBLIC_FIXED["canonical_source_fixture"]["sha256"], "--output", str(target)]
    row = dict(status="ENTERED", program=ANCESTRAL_PUBLIC_FIXED["canonical_source_program"],
               fixture=ANCESTRAL_PUBLIC_FIXED["canonical_source_fixture"], argv=command,
               actual_native=False, actual_Torch=False, actual_HIA_compiler=False,
               complete_retention_errors=[])
    primary = None
    try:
        row["intent_file"] = write(process / "source-intent.json",
            dict(argv=command, cwd=str(root), timeout_seconds=SOURCE_TIMEOUT_SECONDS,
                 mode="source", numerical_modes_invoked=False))
        receipt = supervisor.execute(command, process, SOURCE_TIMEOUT_SECONDS, cwd=root, mirror_stderr=False)
        row["original_supervisor_receipt"] = receipt
        row["complete_original_process"] = original_process(receipt, command, process)
        saved, fact = whole(target / "source-controls-report.json", limit=SOURCE_REPORT_LIMIT)
        value = decode(saved)
        S = decode(inputs.read(ANCESTRAL_PUBLIC_FIXED["canonical_source_fixture"]))
        expected = {pin["path"]: wanted(pin) for pin in S["files"]}
        need(value["schema"] == "heptatorch.f64-metadata-owner-preservation.public-source-controls.v1"
             and value["status"] == "PASS_SOURCE_IMPORT_CONTROLS_ONLY"
             and value["actual_CPython"] is True and value["primary_present"] is False
             and value["complete_fixture_identity"] == wanted(ANCESTRAL_PUBLIC_FIXED["canonical_source_fixture"])
             and value["complete_source_inputs"] == expected
             and value["complete_unique_input_paths"] == len(expected) == 624
             and {item["source"]["path"]: wanted(item["source"]) for item in value["complete_compiled_inputs"]} ==
                 {name: pin for name, pin in expected.items() if name.endswith(".py")}
             and len(value["complete_compiled_inputs"]) == 246
             and value["all_programs_fully_compiled"] is True
             and value["source_rejection_control_count"] == len(value["complete_negative_controls"]) == 15
             and all(item["status"] == "REJECTED" for item in value["complete_negative_controls"])
             and value["original_full_package_import_controls"] == 5
             and value["actual_class_source_checks"] == 44
             and value["scalar_behavior_source_controls"] == 75
             and value["original_scalar_behavior_groups"] == 46
             and value["additional_scalar_behavior_groups"] == 29
             and value["actual_staging_source_path_read"]["status"] == "PASS"
             and value["complete_cleanup_errors"] == value["complete_retention_errors"] == []
             and all(value[key] is False for key in ("actual_native", "actual_Torch", "actual_HIA_compiler",
                 "Runtime_instantiated", "Tensor_operations_executed", "original_comparator_executed",
                 "numerical_qualification_claimed", "manual_package_exports_assigned")),
             "fresh complete current public package SOURCE before either numerical collector")
        behavior_raw, behavior_fact = whole(target / "scalar-behavior/source-report.json", limit=SOURCE_REPORT_LIMIT)
        behavior = decode(behavior_raw)
        claimed = value["complete_scalar_behavior_report"]
        need(claimed["fact"]["path"] == behavior_fact["path"]
             and claimed["fact"]["physical"] == behavior_fact["physical"]
             and all(behavior_fact["identity"][key] == item for key, item in claimed["fact"]["identity"].items())
             and claimed["complete_utf8_identity"] == identity(behavior_raw)
             and behavior["status"] == "PASS_SOURCE_CONTROLS"
             and len(behavior["checks"]) == len({item["name"] for item in behavior["checks"]}) == 75
             and all(item["status"] == "PASS" for item in behavior["checks"]),
             "whole actual75 final-Runtime source method controls stay independently retained")
        imported = value["complete_original_five_control_report"]
        need(imported["status"] == "PASS_ACTUAL_CPYTHON_PUBLIC_IMPORT_INTERFACES"
             and len(imported["controlled_cases"]) == 5
             and all(item["status"] == "PASS" for item in imported["controlled_cases"]),
             "all five original complete package import controls remain successful")
        terminal_raw, terminal_fact = whole(
            target / "terminal-owner-provenance/source-report.json", limit=SOURCE_REPORT_LIMIT)
        terminal = decode(terminal_raw)
        record = value["complete_terminal_owner_provenance_report"]
        need(record["fact"]["path"] == terminal_fact["path"]
             and record["fact"]["physical"] == terminal_fact["physical"]
             and all(terminal_fact["identity"][key] == item for key, item in record["fact"]["identity"].items())
             and record["complete_utf8_identity"] == identity(terminal_raw)
             and record["program"] == ANCESTRAL_PUBLIC_FIXED["terminal_provenance"]
             and record["control_count"] == value["terminal_owner_provenance_source_controls"] == 14
             and record["positive_count"] == 2 and record["rejection_count"] == 12
             and terminal["schema"] == "heptatorch.f64-metadata-owner-preservation.terminal-provenance-source-controls.v1"
             and terminal["status"] == "PASS_ACTUAL_TERMINAL_PROVENANCE_SOURCE_ONLY"
             and terminal["control_count"] == len(terminal["controls"]) == 14
             and terminal["positive_count"] == 2 and terminal["rejection_count"] == 12
             and terminal["actual_CPython"] is True and terminal["explicit_source_dictionary_fixtures"] is True
             and all(item["status"] == "PASS" for item in terminal["controls"])
             and all(terminal[key] is False for key in
                     ("actual_Runtime_constructed", "actual_Owner_constructed", "actual_native",
                      "actual_HIA_compiler", "actual_Torch", "numerical_qualification_claimed",
                      "original_Owner_predicates_modified"))
             and len(value["controlled_source_mutations"]) == 5,
             "all14 exact source provenance controls and all five real component mutations")
        row["complete_terminal_provenance_report_file"] = terminal_fact
        row["terminal_provenance_controls"] = 14
        row["complete_report_file"] = fact
        row["complete_scalar_behavior_report_file"] = behavior_fact
        row["status"] = "PASS_ACTUAL_ANCESTRAL_PUBLIC_SOURCE_ONLY"
    except BaseException as error:
        primary = error
        row["status"] = "FAIL_ACTUAL_ANCESTRAL_PUBLIC_SOURCE"
        row["complete_primary"] = error_record(error)
    finally:
        retained = {}
        for name, path in (("receipt", process / "runner.json"), ("stdout", process / "runner.stdout"),
                           ("stderr", process / "runner.stderr"),
                           ("source_report", target / "source-controls-report.json"),
                           ("scalar_behavior_report", target / "scalar-behavior/source-report.json"),
                           ("terminal_provenance_report", target / "terminal-owner-provenance/source-report.json")):
            try:
                retained[name] = (dict(complete_file=stream_fact(path)) if os.path.lexists(path)
                                  else dict(path=str(path), observed_absent=True))
            except BaseException as error:
                row["complete_retention_errors"].append(dict(role=name, complete_error=error_record(error)))
                if primary is None:
                    primary = error
        row["complete_original_outputs_after_stop"] = retained
        if row["complete_retention_errors"]:
            row["status"] = "FAIL_ACTUAL_ANCESTRAL_PUBLIC_SOURCE"
        try:
            write(directory / "source-verification.json", row)
        except BaseException as error:
            if primary is None:
                primary = error
    return row, primary


def execute_source(label, fixture, root, output, supervisor):
    directory = native_source_directory(output, label)
    directory.mkdir(parents=True)
    process = directory / "source-process"
    process.mkdir()
    target = directory / "source-preflight"
    fixed = FIXED[label]
    command = [str(Path(sys.executable).resolve(strict=True)), "-I", "-S", "-B",
               str(root / fixed["driver"]["path"]), "source", "--repository", str(root),
               "--fixture-sha256", fixed["fixture"]["sha256"], "--output", str(target)]
    if label in ("f32", "arg"):
        command += ["--public-source-report", str(native_source_directory(output, "public_source") / "controls/source-controls-report.json")]
    row = dict(collector=label, status="ENTERED", driver=fixed["driver"], fixture=fixed["fixture"],
               argv=command, source_only=True, actual_native=False, actual_Torch=False,
               source_timeout_seconds=SOURCE_TIMEOUT_SECONDS, complete_retention_errors=[])
    primary = None
    try:
        row["intent_file"] = write(process / "source-intent.json",
            dict(argv=command, cwd=str(root), timeout_seconds=SOURCE_TIMEOUT_SECONDS,
                 mode="source", numerical_modes_invoked=False))
        receipt = supervisor.execute(command, process, SOURCE_TIMEOUT_SECONDS, cwd=root, mirror_stderr=False)
        row["original_supervisor_receipt"] = receipt
        row["complete_original_process"] = original_process(receipt, command, process)
        row["actual_source_validation"] = validate_source_report(label, fixture, target)
        row["status"] = "PASS_ACTUAL_FIXED_COLLECTOR_SOURCE_ONLY"
    except BaseException as error:
        primary = error
        row["status"] = "FAIL_ACTUAL_FIXED_COLLECTOR_SOURCE"
        row["complete_primary"] = error_record(error)
    finally:
        retained = {}
        for role, path in (("runner", process / "runner.json"), ("stdout", process / "runner.stdout"),
                           ("stderr", process / "runner.stderr"),
                           ("source_report", target / "source-report.json")):
            try:
                if not os.path.lexists(path):
                    retained[role] = dict(path=str(path), observed_absent=True)
                else:
                    retained[role] = dict(observed_absent=False, complete_file=stream_fact(path))
            except BaseException as error:
                row["complete_retention_errors"].append(dict(role=role, complete_error=error_record(error)))
                if primary is None:
                    primary = error
                else:
                    primary.add_note("SOURCE original output retention also failed: " + repr(error))
        row["complete_original_outputs_after_stop"] = retained
        if row["complete_retention_errors"]:
            row["status"] = "FAIL_ACTUAL_FIXED_COLLECTOR_SOURCE"
        try:
            row["verification_file"] = write(directory / "source-verification.json", row)
        except BaseException as error:
            if primary is None:
                primary = error
            else:
                primary.add_note("SOURCE verification retention also failed: " + repr(error))
            row["status"] = "FAIL_ACTUAL_FIXED_COLLECTOR_SOURCE"
            row["complete_retention_errors"].append(dict(role="verification_file", complete_error=error_record(error)))
    return row, primary


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--repository", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--self-sha256", required=True)
    parser.add_argument("--native-scope", type=Path, required=True)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--input-sha256", required=True)
    args = parser.parse_args()
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and __debug__
         and sys.platform == "linux", "actual isolated unoptimized Linux CPython3.12 SOURCE")
    root, output = args.repository.absolute(), args.output.absolute()
    need(root.resolve(strict=True) == root == Path.cwd().resolve(strict=True)
         and root == Path(__file__).resolve(strict=True).parents[4],
         "exact fixed source checkout and current working directory")
    need(output.resolve(strict=True) == output and output.is_dir()
         and not output.is_relative_to(root)
         and {path.name for path in output.iterdir()} <= {"checker.stdout", "checker.stderr"},
         "fresh separate canonical SOURCE output with only its complete outer streams")
    native_scope = args.native_scope.absolute()
    need(native_scope.resolve(strict=True) == native_scope == output.parent
         and output.name == "collector-source" and not native_scope.is_relative_to(root),
         "explicit native scope equals the one fresh coordinator parent")
    for label in NATIVE_SOURCE_DIRECTORIES:
        need(not os.path.lexists(native_source_directory(output, label)),
             "each current and independently retained ancestral SOURCE directory is fresh before all eight processes")
    need(len(args.self_sha256) == 64 and all(c in "0123456789abcdef" for c in args.self_sha256),
         "complete caller-bound source checker SHA256")
    report = dict(schema="heptatorch.float32-metadata-owner-preservation.seven-collector-source.v1",
                  status="ENTERED", actual_CPython=True, source_only=True,
                  actual_native=False, actual_Torch=False, actual_HIA_compiler=False,
                  numerical_tensor_math_performed=False, numerical_modes_invoked=False,
                  full_PyTorch_qualification=False, source_only_qualification_transferred=False,
                  collectors=[], complete_retention_errors=[], primary_present=False,
                  all_serialization_controls_passed=False,
                  native_output_layout=dict(scope=str(native_scope), coordinator=str(output),
                      directories={label: str(native_source_directory(output, label))
                                   for label in NATIVE_SOURCE_DIRECTORIES},
                      original_collector_source_paths_preserved=True,
                      SOURCE_reports_copied_or_relocated=False))
    inputs = Inputs(root)
    primary = None
    handlers = {sig: signal.getsignal(sig) for sig in (signal.SIGTERM, signal.SIGINT)}
    for sig in handlers:
        signal.signal(sig, interrupt)
    try:
        self_path = Path(__file__).resolve(strict=True)
        self_raw, self_fact = whole(self_path)
        need(self_fact["identity"]["sha256"] == args.self_sha256,
             "whole current source checker equals the workflow-fixed program")
        self_pin = dict(path=self_path.relative_to(root).as_posix(), **identity(self_raw))
        inputs.read(self_pin)
        report["source_checker"] = self_pin
        input_path = args.input.absolute()
        need(input_path == root / PREFIX / "source-input.json",
             "the one fixed current source input path")
        input_raw, input_fact = whole(input_path)
        need(input_fact["identity"]["sha256"] == args.input_sha256,
             "complete workflow-bound source input identity")
        input_pin = dict(path=input_path.relative_to(root).as_posix(), **identity(input_raw))
        declared = decode(inputs.read(input_pin))
        report["source_input"] = input_pin
        fixtures = preflight(inputs, report, declared, self_pin)
        checkpoint = dict(schema="heptatorch.float32-metadata-owner-preservation.collector-source-replay.v1",
                          status="PASS_ACTUAL_CPYTHON_WHOLE_LITERAL_REPLAY_AND_COMPILE_ONLY",
                          actual_CPython=True, actual_native=False, actual_Torch=False,
                          complete_literal_routes=report["complete_literal_routes"],
                          complete_definition_preservation=report["complete_definition_preservation"],
                          complete_numeric_binding_routes=report["complete_numeric_binding_routes"],
                          compiled_python=report["compiled_python"],
                          complete_inputs=report.pop("complete_inputs_before_execution"))
        report["complete_source_replay_file"] = write(output / "source-replay.json", checkpoint)
        report["complete_adapter_and_binding_controls"] = run_adapter_and_binding_controls(
            inputs, root, output, fixtures)
        report["complete_serialization_controls"] = []
        for name, labels in (("core", ("core_mean", "core_typed")),
                             ("public", ("public_mean", "public_interfaces")),
                             ("reductions", ("f32", "arg"))):
            directory = output / "serialization-groups" / name
            directory.mkdir(parents=True)
            serialization = run_serialization_controls(inputs, root, directory, labels)
            report["complete_serialization_controls"].append(dict(group=name, labels=list(labels), **serialization))
        need(len(report["complete_serialization_controls"]) == 3
             and all(row["total_control_count"] == 32 for row in report["complete_serialization_controls"]),
             "all three complete original32 actual file-retention control groups")
        report["all_serialization_controls_passed"] = True
        report["serialization_total_controls"] = sum(row["total_control_count"]
            for row in report["complete_serialization_controls"])
        report["serialization_compiled_python"] = [row["complete_python_compile_count"]
            for row in report["complete_serialization_controls"]]
        supervisor = source_module(inputs, FIXED["supervisor"], "original_reduction_SOURCE_supervisor")
        ancestral_public, error = execute_ancestral_public_source(inputs, root, output, supervisor)
        report["complete_ancestral_public_SOURCE"] = ancestral_public
        if error is not None:
            raise error
        public, error = execute_public_source(inputs, root, output, supervisor)
        report["complete_public_SOURCE"] = public
        if error is not None:
            raise error
        failures = []
        for label in COLLECTOR_ORDER:
            row, error = execute_source(label, fixtures[label], root, output, supervisor)
            report["collectors"].append(row)
            if error is not None:
                failures.append(error)
                if isinstance(error, SourceInterrupted):
                    raise error
        if failures:
            raise failures[0]
        need(len(report["collectors"]) == 6
             and all(row["status"] == "PASS_ACTUAL_FIXED_COLLECTOR_SOURCE_ONLY" for row in report["collectors"]),
             "all six distinct original finite SOURCE programs passed")
        report["actual_SOURCE_processes"] = 8
        report["current_SOURCE_processes"] = 7
        report["ancestral_public_SOURCE_processes"] = 1
        report["original_boundary_controls_by_collector"] = {label: 32 for label in COLLECTOR_ORDER}
        report["original_method_SOURCE_controls"] = dict(core_mean_Prepared=13, core_typed=26, public_mean_Prepared=13,
                                                          public_mean_imports=5, f32_sum=23, f32_mean=49, arg=46)
        report["actual_original_supervisor_smoke_processes"] = 6
        report["canonical_public_SOURCE_counts"] = dict(files=656, compiled=260, imports=5,
                                                        classes=44, refusals=17, component_mutations=5,
                                                        scalar_behavior=75, terminal_provenance=14)
        report["originalF32_three_domain_refusals_claimed_passed"] = False
        report["numeric_Runtime_or_Tensor_constructed"] = False
        report["status"] = "PASS_ACTUAL_FLOAT32_METADATA_OWNER_SEVEN_COLLECTOR_SOURCE_ONLY"
    except BaseException as error:
        primary = error
        report["status"] = "FAIL_FLOAT32_METADATA_OWNER_SEVEN_COLLECTOR_SOURCE"
        report["complete_primary"] = error_record(error)
    finally:
        try:
            after = inputs.recheck()
            report["complete_input_readback_file"] = write(output / "complete-input-readback.json",
                dict(schema="heptatorch.reduction-collectors.complete-source-input-readback.v1",
                     complete_inputs=after, actual_native=False, actual_Torch=False))
            report["all_complete_source_inputs_unchanged"] = True
        except BaseException as error:
            report["complete_retention_errors"].append(dict(role="source_input_readback",
                                                           complete_error=error_record(error)))
            if primary is None:
                primary = error
            else:
                primary.add_note("whole SOURCE input readback also failed: " + repr(error))
        report["primary_present"] = primary is not None
        if primary is not None or report["complete_retention_errors"]:
            report["status"] = "FAIL_FLOAT32_METADATA_OWNER_SEVEN_COLLECTOR_SOURCE"
        try:
            write(output / "checked-source-report.json", report)
        except BaseException as error:
            if primary is None:
                primary = error
            else:
                primary.add_note("complete final SOURCE report retention also failed: " + repr(error))
            print(json.dumps(dict(final_report_error=error_record(error)), sort_keys=True), file=sys.stderr, flush=True)
        for sig, handler in handlers.items():
            signal.signal(sig, handler)
    if primary is not None:
        raise primary
    print(json.dumps(dict(status=report["status"], source_only=True, actual_CPython=True,
                          actual_native=False, actual_Torch=False, actual_HIA_compiler=False,
                          actual_SOURCE_processes=8, current_SOURCE_processes=7,
                          ancestral_public_SOURCE_processes=1, compiled_Python=len(report["compiled_python"]),
                          serialization_total_controls=report["serialization_total_controls"],
                          original_boundary_controls_by_collector=report["original_boundary_controls_by_collector"],
                          original_method_SOURCE_controls=report["original_method_SOURCE_controls"]),
                     sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
