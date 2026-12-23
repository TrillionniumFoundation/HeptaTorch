#!/usr/bin/env python3
"""Replay and execute only the two fixed public collectors' CPython SOURCE modes."""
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

PREFIX = "continuation/public_tensor_4019_reductions_union_v1/f64-unit-pin-boundary-v1/"
FIXED = json.loads(r'''{"canonical_source_fixture":{"path":"continuation/public_tensor_4019_reductions_union_v1/composition-v2/fixture-input.json","blob_sha":"eee4a640e24ab5da889545eaabc6ca01bc7282fd","bytes":195419,"sha256":"ba1a8cf976b21ddf5e7273fab6059c7e57ab688e721019b4bbd3941e11eb2d4e"},"supervisor":{"path":"tests/current_runtime_process.py","blob_sha":"d4341ebeaea9423433f92b1ea19807445a843724","bytes":9586,"sha256":"36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"},"public_join":{"path":"continuation/f64_mean_avx2_order_union_v1/public-native-qualification-v1/join_public_results.py","blob_sha":"a075bdbec4ac292f7c88ef0a1a7e125e1edc789a","bytes":63528,"sha256":"32d893af18e5dcb24c98ccda791e0fb369feab9c3d7b8aafef51c89f5f27c865"},"mean":{"fixture":{"path":"continuation/public_tensor_4019_reductions_union_v1/f64-public-composition-v2/mean-fixture-input.json","blob_sha":"b6b17937d6774456d793e82518046185bb29fc99","bytes":171143,"sha256":"b2f388b59d79657db3c432193629f587b4d08af16d84bc3d5ebd1c3b7e90f507"},"driver":{"path":"continuation/public_tensor_4019_reductions_union_v1/f64-public-composition-v2/driver.py","blob_sha":"b8bf5a0bbe14a2c2ce2656c039a9142aee938fce","bytes":108957,"sha256":"b7cd13f90be1d16257f24f17936bc9bcd7af6f93c9bcedb01832d9dfa74983be"},"derivation":{"path":"continuation/public_tensor_4019_reductions_union_v1/f64-public-composition-v2/derivation-mean-collector.json","blob_sha":"222fa30f93197f0e215559190fa11eecc41b8c8b","bytes":249369,"sha256":"dda610576e6fa2c6665cb73bbcc4daa63b391792ab6e6e95c92ce9107b47e3d3"},"parent_driver":{"path":"continuation/f64_mean_avx2_order_union_v1/public-native-qualification-v1/driver.py","blob_sha":"541787e82e4103c3467fb2c28f5e7843780e2551","bytes":108657,"sha256":"20a88f1a5d5d0bba74e8b5cb329a276aba307efb76e94ba3572b8e130cf591e2"},"parent_fixture":{"path":"continuation/f64_mean_avx2_order_union_v1/public-native-qualification-v1/mean-fixture-input.json","blob_sha":"36a9f6654586795ee47bfac8ee2c095d9007793a","bytes":139685,"sha256":"935aae03fcc959ed3e160653ea992d83fa7722d2693c4adb7fbfdb1990663a07"},"source_schema":"heptatorch.f64.mean-ad.actual-public-source-preflight.v1","source_status":"PASS_COMPLETE_PUBLIC_MEAN_SOURCE_AND_ACTUAL_PROCESS_CALLER_ONLY","fixture_derivation":{"path":"continuation/public_tensor_4019_reductions_union_v1/f64-fixture-metadata-v1/derivation-mean-fixture.json","blob_sha":"cfc8753d36a04c3ef1b86ff1b7c96c2e9ec4b683","bytes":639286,"sha256":"bbdb387c095d5085311ffef28570253924d7c56995903ab58780a6583dd6a644"},"declared_files":486,"declared_python":190,"protected_function_count":31,"fixture_literal_edits":18},"interfaces":{"fixture":{"path":"continuation/public_tensor_4019_reductions_union_v1/f64-public-composition-v2/interfaces-fixture-input.json","blob_sha":"335c1e152c2bb773542f068c270264f95711c41d","bytes":153869,"sha256":"647193d7d86ec827539e67b37c1fa45881d1abb53893f19ab3ca10814ed3b21c"},"driver":{"path":"continuation/public_tensor_4019_reductions_union_v1/f64-public-composition-v2/run_interfaces.py","blob_sha":"c56e102ca0b855c52a25f3a3fc69e63f5dc497a4","bytes":98311,"sha256":"01254cd8b587c0960c8a950248efd7a07c15271ea313e2ad3291a618988baa90"},"derivation":{"path":"continuation/public_tensor_4019_reductions_union_v1/f64-public-composition-v2/derivation-interfaces-collector.json","blob_sha":"8504156dff655643b93fd770b4f2189001b2f558","bytes":226198,"sha256":"377ba2f682f98291f658a55eb3aa49fcadc71c847491acf20122ae2e53e7b699"},"parent_driver":{"path":"continuation/f64_mean_avx2_order_union_v1/public-native-qualification-v1/run_interfaces.py","blob_sha":"e522efa127e5ba4acb4687759fb9ac917397d833","bytes":98011,"sha256":"5198893d3774163aef4c6b6a0f974db628bdb9e61c6c1106d7a799d4f620814a"},"parent_fixture":{"path":"continuation/f64_mean_avx2_order_union_v1/public-native-qualification-v1/interfaces-fixture-input.json","blob_sha":"8a2f6b38b658e9a258f75e14a0908a1368126e39","bytes":122229,"sha256":"63f75600172eaedd8edcf3f4285aa2737305012cfde5f87997608ed07b34b519"},"source_schema":"heptatorch.public-interfaces.actual-source-preflight.v1","source_status":"PASS_COMPLETE_SOURCE_AND_ACTUAL_PROCESS_CALLER_ONLY","fixture_derivation":{"path":"continuation/public_tensor_4019_reductions_union_v1/f64-fixture-metadata-v1/derivation-interfaces-fixture.json","blob_sha":"fedcddd9ab20f2951fef9d4012b108a73f392690","bytes":577001,"sha256":"050dd5e14117117ed99f70220f3d2c8974fb973624b6d582566bdafd0f94e953"},"declared_files":487,"declared_python":191,"protected_function_count":30,"fixture_literal_edits":13},"serialization_helper":{"path":"continuation/f64_mean_avx2_order_union_v1/retention-source-v1/verify_serialized_return.py","blob_sha":"96fd4ce3c9f78230df8483436b5e2f68d5dfbf5a","bytes":680,"sha256":"cef6f01477df0aee1e399f96d3f2bf8de2c7ac6602125d1e56b05147d8debb2f"},"serialization_controls":{"path":"continuation/f64_mean_avx2_order_union_v1/retention-source-v1/serialization_controls.py","blob_sha":"dd069e2c9dc8c518561def8cd03d118f73ff29db","bytes":30796,"sha256":"1c1aead81c71c70482733da76c64b6e097b55ffe224ede811fab9006f27e96d6"},"serialization_dependencies":{"contract":{"path":"continuation/f64_mean_avx2_order_union_v1/retention-source-v1/verify_serialized_return.py","blob_sha":"96fd4ce3c9f78230df8483436b5e2f68d5dfbf5a","bytes":680,"sha256":"cef6f01477df0aee1e399f96d3f2bf8de2c7ac6602125d1e56b05147d8debb2f"},"physical_common":{"blob_sha":"e0977580621dbc7eea905ad0e0aabde87f81ce84","bytes":5097,"path":"tests/public_tensor_training_main3908_v1/common.py","sha256":"ccb6250952a74529adfa2b7683ccbd32d40509f4b017a2d14f36a5969f800ba0"},"original_typed_driver":{"blob_sha":"87a7f8f3c0b66e34cc0d78f754c80d10f5a7ed6c","bytes":65762,"path":"continuation/typed_permute_noad_v1/native-qualification-v1/run_typed_permute.py","sha256":"8590f969f29eb74a30e74fc3b29c888f6971390bbf4508179d4b823656dd1ba2"},"original_typed_runtime":{"path":"continuation/typed_permute_noad_v1/native-qualification-v1/candidate-tensors.py","blob_sha":"66988834e91365f3619018258ea90df8f03642fb","bytes":122581,"sha256":"27d98b84fd1f160a614f243742cbffd5cf7e44bb1365a608051a8d5e5fafd3f0"},"original_typed_suite":{"blob_sha":"8684405b1b38638dc2acc1e7d7df621bafbe03fa","bytes":26283,"path":"continuation/typed_permute_noad_v1/native-qualification-v1/actual_suite.py","sha256":"54c6c07748de831d38d6ece9209e57ceaafbefa4e6cc3f75eb2c99b48fca918f"},"original_mean_native_adapter":{"path":"continuation/f64_permute_gradient_layout_v1/version-native-qualification-v1/native_adapter.py","blob_sha":"d83fbddd6567070bd500fa399cae40b15b319800","bytes":17542,"sha256":"ca054d555bf0ad50439c250f83e7b394f0ff0ee774899decd615ae5ce73c6c77"},"original_typed_native_adapter":{"path":"continuation/typed_permute_noad_v1/native-qualification-v1/native_adapter.py","blob_sha":"d27acbc84a946254d4330e04ea0b862b0fa3e4ae","bytes":17524,"sha256":"4170e135343d9d6819c2c1a9baaa63296fa0de47bc463b791115c3c99e5375ec"},"original_interfaces_native_adapter":{"path":"continuation/tensor_public_interfaces_v1/native-qualification-v1/native_adapter.py","blob_sha":"effae7b2be70f5b2e9803867ebddf576a9021ca7","bytes":17521,"sha256":"3487bce43f88fd0c8e925fbfb1952045020d6965ecd8fbd263ad2214bb5ecf33"},"original_request_journal":{"path":"tools/public_tensor_training_f64_mse_reductions_v1/package/heptatorch/_module_journal.py","blob_sha":"239debce87f4813ea00963361fafb10428e016dc","bytes":10229,"sha256":"a440f5cb508ebf00d7cf8dae6d96f66c8753dc7ee57afa41f77cfd03f77eba2d"}},"serialization_control_contract":{"schema":"heptatorch.serialized-return.actual-cpython-source-controls.v1","status":"PASS_ACTUAL_CPYTHON_SERIALIZATION_SOURCE_ONLY","report":"serialization-report.json","drivers":2,"helper_positive":4,"helper_rejection":16,"original_guard":2,"progress_positive":8,"progress_rejection":2,"total":32,"compiled":12},"common_build_fixture":{"path":"continuation/f64_mean_avx2_order_union_v1/export-closure-v1/fixture-input.json","blob_sha":"d54737006eef1475f8eb9ae21c19581d671411fc","bytes":129968,"sha256":"320c6a21cb96bd5225ff559684d7cc331adcf741e3ae82d6d637853792765d5c"},"ancestor_source_checker":{"path":"continuation/f64_mean_avx2_order_union_v1/public-native-qualification-v1/source_public_collectors.py","blob_sha":"d0fdde348f916b47a0b6bdcf97522d91d17e67da","bytes":58218,"sha256":"9bb7d6e7a276b544f8623add504962bfe42919be648c9064412a03e53f538285"},"ancestor_bindings":{"canonical_source_fixture":{"path":"continuation/f64_mean_avx2_order_union_v1/public-interfaces-mean-source-v1/fixture-input.json","blob_sha":"c605346b9e7571178604eb13e0077167da262ee0","bytes":139026,"sha256":"ddedd70eeb59e195d185470d2482a7eabd9965c86ac18d9964fa8d213bbef595"},"supervisor":{"path":"tests/current_runtime_process.py","blob_sha":"d4341ebeaea9423433f92b1ea19807445a843724","bytes":9586,"sha256":"36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"},"public_join":{"path":"continuation/f64_mean_avx2_order_union_v1/public-native-qualification-v1/join_public_results.py","blob_sha":"a075bdbec4ac292f7c88ef0a1a7e125e1edc789a","bytes":63528,"sha256":"32d893af18e5dcb24c98ccda791e0fb369feab9c3d7b8aafef51c89f5f27c865"},"mean":{"fixture":{"path":"continuation/f64_mean_avx2_order_union_v1/public-native-qualification-v1/mean-fixture-input.json","blob_sha":"36a9f6654586795ee47bfac8ee2c095d9007793a","bytes":139685,"sha256":"935aae03fcc959ed3e160653ea992d83fa7722d2693c4adb7fbfdb1990663a07"},"driver":{"path":"continuation/f64_mean_avx2_order_union_v1/public-native-qualification-v1/driver.py","blob_sha":"541787e82e4103c3467fb2c28f5e7843780e2551","bytes":108657,"sha256":"20a88f1a5d5d0bba74e8b5cb329a276aba307efb76e94ba3572b8e130cf591e2"},"derivation":{"path":"continuation/f64_mean_avx2_order_union_v1/public-native-qualification-v1/derivation-mean.json","blob_sha":"01915ba0d18f3190e1fdfb30cdd23076fa239c22","bytes":373501,"sha256":"0838e33f004b7a6d1b3d20f77098a4be5cc830f85f9fb6b19c0a5ae0518fc651"},"parent_driver":{"path":"continuation/f64_mean_ad_v1/public-qualification-v1/driver.py","blob_sha":"4e80e6d6b46d37197bbe731c7eb98d917fbfb512","bytes":95758,"sha256":"0d733e6c605bcd63fdb7646df0ec707567ad65e875043f89357400879a99b05c"},"parent_fixture":{"path":"continuation/f64_mean_ad_v1/public-qualification-v1/fixture-input.json","blob_sha":"da98e6227f75d8f34151eb471c590d3ee918ceb4","bytes":75961,"sha256":"c8980bed9374906c0615f68b0b94649af8463a321308af4eb7366c3b9b3f6c34"},"source_schema":"heptatorch.f64.mean-ad.actual-public-source-preflight.v1","source_status":"PASS_COMPLETE_PUBLIC_MEAN_SOURCE_AND_ACTUAL_PROCESS_CALLER_ONLY"},"interfaces":{"fixture":{"path":"continuation/f64_mean_avx2_order_union_v1/public-native-qualification-v1/interfaces-fixture-input.json","blob_sha":"8a2f6b38b658e9a258f75e14a0908a1368126e39","bytes":122229,"sha256":"63f75600172eaedd8edcf3f4285aa2737305012cfde5f87997608ed07b34b519"},"driver":{"path":"continuation/f64_mean_avx2_order_union_v1/public-native-qualification-v1/run_interfaces.py","blob_sha":"e522efa127e5ba4acb4687759fb9ac917397d833","bytes":98011,"sha256":"5198893d3774163aef4c6b6a0f974db628bdb9e61c6c1106d7a799d4f620814a"},"derivation":{"path":"continuation/f64_mean_avx2_order_union_v1/public-native-qualification-v1/derivation-interfaces.json","blob_sha":"0f3ff08ee505cf2db502f49c5b2dfc7f68ef43df","bytes":321176,"sha256":"409b65575f6b0a2a3bbff57c0f7b0c52e394b44970009c0f4bdf8018d5d091ea"},"parent_driver":{"path":"continuation/tensor_public_interfaces_v1/progress-preservation-v1/run_interfaces.py","blob_sha":"b28b42c33f48cbaeffe48cb13d69caed2bac8874","bytes":67072,"sha256":"d97ca2db7f193da22251139562e8bff8efab57aea4b97750f1ef2a4f2936e870"},"parent_fixture":{"path":"continuation/tensor_public_interfaces_v1/progress-preservation-v1/fixture-input.json","blob_sha":"845a7799b7dc3f71be9077ed92e954ae85754f21","bytes":17430,"sha256":"c232fcf6d343becfa7820780601e3d84ebb35f0988975d22a30e8e8a8e411a3b"},"source_schema":"heptatorch.public-interfaces.actual-source-preflight.v1","source_status":"PASS_COMPLETE_SOURCE_AND_ACTUAL_PROCESS_CALLER_ONLY"},"serialization_helper":{"path":"continuation/f64_mean_avx2_order_union_v1/retention-source-v1/verify_serialized_return.py","blob_sha":"96fd4ce3c9f78230df8483436b5e2f68d5dfbf5a","bytes":680,"sha256":"cef6f01477df0aee1e399f96d3f2bf8de2c7ac6602125d1e56b05147d8debb2f"},"serialization_controls":{"path":"continuation/f64_mean_avx2_order_union_v1/retention-source-v1/serialization_controls.py","blob_sha":"dd069e2c9dc8c518561def8cd03d118f73ff29db","bytes":30796,"sha256":"1c1aead81c71c70482733da76c64b6e097b55ffe224ede811fab9006f27e96d6"},"serialization_dependencies":{"contract":{"path":"continuation/f64_mean_avx2_order_union_v1/retention-source-v1/verify_serialized_return.py","blob_sha":"96fd4ce3c9f78230df8483436b5e2f68d5dfbf5a","bytes":680,"sha256":"cef6f01477df0aee1e399f96d3f2bf8de2c7ac6602125d1e56b05147d8debb2f"},"physical_common":{"blob_sha":"e0977580621dbc7eea905ad0e0aabde87f81ce84","bytes":5097,"path":"tests/public_tensor_training_main3908_v1/common.py","sha256":"ccb6250952a74529adfa2b7683ccbd32d40509f4b017a2d14f36a5969f800ba0"},"original_typed_driver":{"blob_sha":"87a7f8f3c0b66e34cc0d78f754c80d10f5a7ed6c","bytes":65762,"path":"continuation/typed_permute_noad_v1/native-qualification-v1/run_typed_permute.py","sha256":"8590f969f29eb74a30e74fc3b29c888f6971390bbf4508179d4b823656dd1ba2"},"original_typed_runtime":{"path":"continuation/typed_permute_noad_v1/native-qualification-v1/candidate-tensors.py","blob_sha":"66988834e91365f3619018258ea90df8f03642fb","bytes":122581,"sha256":"27d98b84fd1f160a614f243742cbffd5cf7e44bb1365a608051a8d5e5fafd3f0"},"original_typed_suite":{"blob_sha":"8684405b1b38638dc2acc1e7d7df621bafbe03fa","bytes":26283,"path":"continuation/typed_permute_noad_v1/native-qualification-v1/actual_suite.py","sha256":"54c6c07748de831d38d6ece9209e57ceaafbefa4e6cc3f75eb2c99b48fca918f"},"original_mean_native_adapter":{"path":"continuation/f64_permute_gradient_layout_v1/version-native-qualification-v1/native_adapter.py","blob_sha":"d83fbddd6567070bd500fa399cae40b15b319800","bytes":17542,"sha256":"ca054d555bf0ad50439c250f83e7b394f0ff0ee774899decd615ae5ce73c6c77"},"original_typed_native_adapter":{"path":"continuation/typed_permute_noad_v1/native-qualification-v1/native_adapter.py","blob_sha":"d27acbc84a946254d4330e04ea0b862b0fa3e4ae","bytes":17524,"sha256":"4170e135343d9d6819c2c1a9baaa63296fa0de47bc463b791115c3c99e5375ec"},"original_interfaces_native_adapter":{"path":"continuation/tensor_public_interfaces_v1/native-qualification-v1/native_adapter.py","blob_sha":"effae7b2be70f5b2e9803867ebddf576a9021ca7","bytes":17521,"sha256":"3487bce43f88fd0c8e925fbfb1952045020d6965ecd8fbd263ad2214bb5ecf33"},"original_request_journal":{"path":"tools/public_tensor_training_f64_mse_reductions_v1/package/heptatorch/_module_journal.py","blob_sha":"239debce87f4813ea00963361fafb10428e016dc","bytes":10229,"sha256":"a440f5cb508ebf00d7cf8dae6d96f66c8753dc7ee57afa41f77cfd03f77eba2d"}},"serialization_control_contract":{"schema":"heptatorch.serialized-return.actual-cpython-source-controls.v1","status":"PASS_ACTUAL_CPYTHON_SERIALIZATION_SOURCE_ONLY","report":"serialization-report.json","drivers":2,"helper_positive":4,"helper_rejection":16,"original_guard":2,"progress_positive":8,"progress_rejection":2,"total":32,"compiled":12}},"numeric_handoff":{"path":"continuation/public_tensor_4019_reductions_union_v1/f64-fixture-metadata-v1/READY-numeric-bindings.json","blob_sha":"6cb72852d0524800e6f8f5fe4f07e2945d1db222","bytes":145851,"sha256":"4b5559eddab95c0f0bd7092769f7673eec3d98729d549b5f06406d2b57db217a"},"current_source_verifier":{"path":"continuation/public_tensor_4019_reductions_union_v1/composition-v2/package_verifier.py","blob_sha":"c8650f1a2c39511992580ae71ce7a612ddef0881","bytes":56620,"sha256":"fda64cdc95c6a37a76bde34ab00e19976a9773f2d16c12ad458ab6f08f27f010"},"current_runtime":{"path":"continuation/public_tensor_4019_reductions_union_v1/composition-v2/candidate-tensors.py","blob_sha":"72069fe4a6b1f9e4e392382ee1c0d84294d3811c","bytes":148723,"sha256":"e2e227c36618a34e4f7d1ceac8d9544b3cba3337b21afcae51c2a3ef471d08d5"},"current_runtime_component":{"path":"continuation/public_tensor_4019_reductions_union_v1/composition-v2/runtime-loading-component.json","blob_sha":"6285ec26443229b18df2c99f349ecc9dbc7a8244","bytes":105278,"sha256":"e93943bb3ee72b0dbd7defc915af5d99ec9363ba6fd38dd96f0673c902c24115"},"current_parent_routes":["public11","public_mean","native_union","public4019","f32_mean100","arg164","reductions_union","scalar_index","export_closed_native_union"]}''')
VERIFIER_UNIT_PIN_CONTRACT = json.loads(r'''{"schema":"heptatorch.public4019-f64-verifier-unit-pin-boundary.v1","pin_fields":["path","blob_sha","bytes","sha256"],"annotation_field":"name","verifiers":[{"verifier":{"path":"continuation/public_tensor_4019_reductions_union_v1/composition-v2/package_verifier.py","blob_sha":"c8650f1a2c39511992580ae71ce7a612ddef0881","bytes":56620,"sha256":"fda64cdc95c6a37a76bde34ab00e19976a9773f2d16c12ad458ab6f08f27f010"},"manifest":{"path":"continuation/f64_mean_avx2_order_union_v1/export-closure-v1/complete-64-unit-inputs.json","blob_sha":"638f87aedf5d2df45785e81ba50bb8ac40079c8b","bytes":126272,"sha256":"6f83aeb2ab553076e889dfdd56490ffb1db68199f7229f7acbbdffa05747f583"},"argument_units":[{"name":"main_callforward_3908_v1_02","pin":{"path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_02.hepta","blob_sha":"c3041a7745551c39704061611afcbfc3541af085","bytes":425250,"sha256":"6909d77fe96c77a75e7b3bee8a6d9857d293929b7688d702a968cdb08aca4f88"}},{"name":"main_callforward_3908_v1_10","pin":{"path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_10.hepta","blob_sha":"59df31327010c42dcf638f7310db508c8306bc86","bytes":272187,"sha256":"9addd823261770dc6e5b8d187d184d255d3e38b5a123f1fe09f634f7df9ea769"}},{"name":"main_callforward_3908_v1_15","pin":{"path":"tools/current_runtime/main3908_unified_f64_mse_scalar_view44_v1/units/main_callforward_3908_v1_15.hepta","blob_sha":"63fb1037bcf59af8ee61e6c6ebe05503993d88a8","bytes":513790,"sha256":"c9fcaf8c22b43a6ea36cf22862454434877116723021d0ef1dcc45d359908f92"}},{"name":"main_callforward_3908_v1_61","pin":{"path":"tools/current_runtime/main3908_unified_f64_mse_scalar_view44_v1/units/main_callforward_3908_v1_61.hepta","blob_sha":"b440ed2149ae8a53a1269db6945494175aa8ed0f","bytes":491463,"sha256":"671169827c75873ea2505303dfde02a768bb94619a6d7396f8fb03c892a827af"}},{"name":"main_callforward_3908_v1_44","pin":{"path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_44.hepta","blob_sha":"e64c83dbc99306003bb71733b1459e3fedafd522","bytes":307660,"sha256":"f209486e5543685511deb6d0c9ba9982983df6bda41551ccfbd46bdf8167d4ba"}},{"name":"main_callforward_3908_v1_56","pin":{"path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_56.hepta","blob_sha":"dd3e9dfa7bfd9593c8abbaa22295ee9627c4a68d","bytes":342163,"sha256":"867a51cfa993ee24c273061dd64ec12690ed0315cb9f1b6af89033741db81bc7"}},{"name":"main_callforward_3908_v1_59","pin":{"path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_59.hepta","blob_sha":"ad7caf09f8aebc1795cc247b554145f0b810f644","bytes":82796,"sha256":"da2c28072574e3fcd06358674463d91f0db5bc1ce9ea57e66acfe1918b3acd2d"}}]},{"verifier":{"path":"continuation/public_tensor_4019_reductions_union_v1/frontend-v1/package_verifier.py","blob_sha":"77b2691d743a5855bc918ad67324841b25aaeace","bytes":36603,"sha256":"f808c5f62fe78033fada976c60bf1b17a1fad809b575461500b8f3a5d23b744b"},"manifest":{"path":"continuation/f64_mean_avx2_order_union_v1/complete-64-unit-inputs.json","blob_sha":"e219140fc783e1c89b7b356aa051e109cd6c9059","bytes":126218,"sha256":"974144e120981682f6401a90fbc6e77a288f833f460065405fdb682bb8412c5e"},"argument_units":[{"name":"main_callforward_3908_v1_02","pin":{"path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_02.hepta","blob_sha":"c3041a7745551c39704061611afcbfc3541af085","bytes":425250,"sha256":"6909d77fe96c77a75e7b3bee8a6d9857d293929b7688d702a968cdb08aca4f88"}},{"name":"main_callforward_3908_v1_10","pin":{"path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_10.hepta","blob_sha":"59df31327010c42dcf638f7310db508c8306bc86","bytes":272187,"sha256":"9addd823261770dc6e5b8d187d184d255d3e38b5a123f1fe09f634f7df9ea769"}},{"name":"main_callforward_3908_v1_15","pin":{"path":"tools/current_runtime/main3908_unified_f64_mse_scalar_view44_v1/units/main_callforward_3908_v1_15.hepta","blob_sha":"63fb1037bcf59af8ee61e6c6ebe05503993d88a8","bytes":513790,"sha256":"c9fcaf8c22b43a6ea36cf22862454434877116723021d0ef1dcc45d359908f92"}},{"name":"main_callforward_3908_v1_61","pin":{"path":"tools/current_runtime/main3908_unified_f64_mse_scalar_view44_v1/units/main_callforward_3908_v1_61.hepta","blob_sha":"b440ed2149ae8a53a1269db6945494175aa8ed0f","bytes":491463,"sha256":"671169827c75873ea2505303dfde02a768bb94619a6d7396f8fb03c892a827af"}},{"name":"main_callforward_3908_v1_44","pin":{"path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_44.hepta","blob_sha":"e64c83dbc99306003bb71733b1459e3fedafd522","bytes":307660,"sha256":"f209486e5543685511deb6d0c9ba9982983df6bda41551ccfbd46bdf8167d4ba"}},{"name":"main_callforward_3908_v1_56","pin":{"path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_56.hepta","blob_sha":"dd3e9dfa7bfd9593c8abbaa22295ee9627c4a68d","bytes":342163,"sha256":"867a51cfa993ee24c273061dd64ec12690ed0315cb9f1b6af89033741db81bc7"}},{"name":"main_callforward_3908_v1_59","pin":{"path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_59.hepta","blob_sha":"ad7caf09f8aebc1795cc247b554145f0b810f644","bytes":82796,"sha256":"da2c28072574e3fcd06358674463d91f0db5bc1ce9ea57e66acfe1918b3acd2d"}}]}],"allowed_names":["main_callforward_3908_v1_02","main_callforward_3908_v1_10","main_callforward_3908_v1_15","main_callforward_3908_v1_61","main_callforward_3908_v1_44","main_callforward_3908_v1_56","main_callforward_3908_v1_59"],"complete_manifest_count":2,"complete_units_per_manifest":64,"checked_candidate_base_endpoints":256,"unique_allowed_annotated_pins":7,"expected_verifier_annotated_reads":28,"positive_controls":7,"rejection_controls":43,"total_controls":50,"checked_plain_endpoints":18,"checked_annotated_endpoints":238}''')
SOURCE_TIMEOUT_SECONDS = 900
SOURCE_REPORT_LIMIT = 16 * (1 << 20)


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


def unit_pin_json_binding(raw, name):
    tree = ast.parse(raw)
    matches = [node for node in tree.body if isinstance(node, ast.Assign)
               and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name)
               and node.targets[0].id == name]
    need(len(matches) == 1, "one complete fixed verifier JSON declaration " + name)
    call = matches[0].value
    need(isinstance(call, ast.Call) and isinstance(call.func, ast.Attribute)
         and isinstance(call.func.value, ast.Name) and call.func.value.id == "json"
         and call.func.attr == "loads" and len(call.args) == 1 and not call.keywords
         and isinstance(call.args[0], ast.Constant) and type(call.args[0].value) is str,
         "the original complete verifier JSON literal " + name)
    return decode(call.args[0].value.encode("utf-8"))


class FixedVerifierUnitPins:
    def __init__(self, inputs):
        self.inputs = inputs
        self.allowed, self.origins, self.annotated_reads = {}, {}, []
        self.manifests = []
        self.out_of_scope = None
        fields = set(VERIFIER_UNIT_PIN_CONTRACT["pin_fields"])
        annotated_fields = fields | {"name"}
        complete_rows, plain_endpoints, annotated_endpoints = 0, 0, 0
        for source in VERIFIER_UNIT_PIN_CONTRACT["verifiers"]:
            program = inputs.read(source["verifier"])
            need(unit_pin_json_binding(program, "CORE_UNIT_INPUTS") == source["manifest"]
                 and unit_pin_json_binding(program, "CORE_ARG_UNITS") == source["argument_units"],
                 "the complete fixed verifier binds its exact whole unit manifest and argument rows")
            U = decode(inputs.read(source["manifest"]))
            need(U["schema"] == "heptatorch.f64-mean-avx2-order-union.complete-unit-inputs.v1"
                 and type(U["complete_units"]) is list and len(U["complete_units"]) == 64,
                 "one whole fixed64-unit source manifest")
            units = {}
            shape_counts = dict(plain=0, annotated=0)
            for row in U["complete_units"]:
                need(type(row) is dict and type(row.get("name")) is str and row["name"]
                     and row["name"] not in units, "all64 manifest unit names are explicit and unique")
                units[row["name"]] = row
                complete_rows += 1
                for endpoint in ("candidate", "base"):
                    pin = row[endpoint]
                    need(type(pin) is dict and set(pin) in (fields, annotated_fields)
                         and type(pin["path"]) is str and pin["path"]
                         and type(pin["bytes"]) is int and pin["bytes"] > 0
                         and type(pin["blob_sha"]) is str
                         and re.fullmatch(r"[0-9a-f]{40}", pin["blob_sha"]) is not None
                         and type(pin["sha256"]) is str
                         and re.fullmatch(r"[0-9a-f]{64}", pin["sha256"]) is not None,
                         "the complete frozen manifest endpoint has exactly its declared identity fields")
                    if "name" in pin:
                        need(pin["name"] == row["name"], "the original annotation equals its whole manifest unit name")
                        annotated_endpoints += 1
                        shape_counts["annotated"] += 1
                        if row["name"] not in VERIFIER_UNIT_PIN_CONTRACT["allowed_names"]:
                            if self.out_of_scope is None:
                                self.out_of_scope = copy.deepcopy(pin)
                    else:
                        plain_endpoints += 1
                        shape_counts["plain"] += 1
            need(len(units) == 64
                 and [entry["name"] for entry in source["argument_units"]] ==
                     VERIFIER_UNIT_PIN_CONTRACT["allowed_names"],
                 "exact seven argument providers selected from the complete64 rows")
            selected = []
            for entry in source["argument_units"]:
                need(set(entry) == {"name", "pin"} and set(entry["pin"]) == fields,
                     "the unchanged verifier argument binding is a name and a full standard pin")
                row = units[entry["name"]]
                need(row["candidate"] == row["base"], "the full original candidate and base descriptions agree")
                for endpoint in ("candidate", "base"):
                    annotated = row[endpoint]
                    need(set(annotated) == annotated_fields and annotated["name"] == entry["name"],
                         "only the exact original name annotation is adapted")
                    standard = {key: annotated[key] for key in VERIFIER_UNIT_PIN_CONTRACT["pin_fields"]}
                    need(standard == entry["pin"], "all four standard fields equal the frozen verifier binding")
                    key = str(inputs.root / standard["path"])
                    need(key in inputs.rows and inputs.rows[key]["pin"] == standard,
                         "the same whole standard pin was already read from the complete numeric inventory")
                    prior = self.allowed.get(standard["path"])
                    need(prior is None or prior == annotated,
                         "both complete verifier manifests give exactly the same annotated description")
                    self.allowed[standard["path"]] = copy.deepcopy(annotated)
                    origin = dict(verifier=source["verifier"], manifest=source["manifest"],
                                  unit_name=row["name"], endpoint=endpoint,
                                  annotated_pin=copy.deepcopy(annotated), standard_pin=standard)
                    self.origins.setdefault(standard["path"], []).append(origin)
                    selected.append(origin)
            self.manifests.append(dict(verifier=source["verifier"], manifest=source["manifest"],
                                       complete_unit_count=len(units), endpoint_shapes=shape_counts,
                                       exact_selected_endpoints=selected))
        need(complete_rows == 128 and plain_endpoints == 18 and annotated_endpoints == 238
             and len(self.allowed) == 7 and self.out_of_scope is not None
             and all(len(origins) == 4 for origins in self.origins.values()),
             "both complete fixed manifests and all28 selected endpoint descriptions are preserved")
        self.complete_rows = complete_rows
        self.plain_endpoints = plain_endpoints
        self.annotated_endpoints = annotated_endpoints

    def read(self, pin):
        fields = set(VERIFIER_UNIT_PIN_CONTRACT["pin_fields"])
        need(type(pin) is dict and set(pin) in (fields, fields | {"name"}),
             "verifier unit pin boundary: no unknown or omitted pin fields")
        if set(pin) == fields:
            return self.inputs.read(pin)
        expected = self.allowed.get(pin["path"])
        need(expected is not None and pin == expected,
             "verifier unit pin boundary: complete annotated name/path/bytes/SHA identities equal one allowed frozen row")
        standard = {key: pin[key] for key in VERIFIER_UNIT_PIN_CONTRACT["pin_fields"]}
        raw = self.inputs.read(standard)
        key = str(self.inputs.root / standard["path"])
        need(self.inputs.rows[key]["pin"] == standard and self.inputs.raw[key] == raw
             and identity(raw) == wanted(standard),
             "the unchanged whole reader retains its original pin, physical fact, and complete bytes")
        self.annotated_reads.append(dict(
            annotated_pin=copy.deepcopy(pin), standard_pin=standard,
            original_whole_fact=copy.deepcopy(self.inputs.rows[key]["fact"]),
            complete_identity=identity(raw)))
        return raw

    def report(self, controls):
        return dict(schema="heptatorch.public4019-f64-verifier-unit-pin-boundary.actual-source.v1",
                    status="PASS_ACTUAL_FIXED_PIN_BOUNDARY_CONTROLS_PENDING_COMPLETE_VERIFIER",
                    actual_CPython=True, source_only=True, actual_native=False,
                    actual_Torch=False, actual_HIA_compiler=False, Runtime_constructed=False,
                    original_Inputs_read_unchanged=True, generic_metadata_stripping=False,
                    complete_contract=VERIFIER_UNIT_PIN_CONTRACT, complete_manifests=self.manifests,
                    complete_unit_rows=self.complete_rows,
                    plain_endpoint_count=self.plain_endpoints,
                    annotated_endpoint_count=self.annotated_endpoints,
                    allowed_annotated_pin_count=len(self.allowed),
                    positive_control_count=7, rejection_control_count=43, total_control_count=50,
                    controls=controls, complete_verifier_annotated_reads=[])

    def complete_verifier_readback(self, start):
        reads = self.annotated_reads[start:]
        counts = {path: 0 for path in self.allowed}
        for row in reads:
            annotated, standard = row["annotated_pin"], row["standard_pin"]
            need(annotated == self.allowed[standard["path"]]
                 and annotated == dict(standard, name=annotated["name"]),
                 "every actual verifier annotation retains the entire original description")
            key = str(self.inputs.root / standard["path"])
            need(self.inputs.rows[key] == dict(pin=standard, fact=row["original_whole_fact"])
                 and identity(self.inputs.raw[key]) == row["complete_identity"] == wanted(standard),
                 "every actual annotated read still shares the original complete standard input")
            counts[standard["path"]] += 1
        need(len(reads) == 28 and all(count == 4 for count in counts.values()),
             "both complete verifiers read all seven original candidate/base endpoints")
        return copy.deepcopy(reads)


def unit_pin_boundary_controls(boundary):
    controls = []
    inputs = boundary.inputs
    frozen_rows, frozen_raw = copy.deepcopy(inputs.rows), dict(inputs.raw)
    for path in sorted(boundary.allowed):
        annotated = copy.deepcopy(boundary.allowed[path])
        standard = {key: annotated[key] for key in VERIFIER_UNIT_PIN_CONTRACT["pin_fields"]}
        original = inputs.read(standard)
        adapted = boundary.read(annotated)
        plain = boundary.read(standard)
        need(original == adapted == plain and inputs.rows == frozen_rows and inputs.raw == frozen_raw,
             "actual annotated and plain reads retain identical full bytes and the original physical facts")
        controls.append(dict(name=annotated["name"] + "/annotated-and-plain-whole-read",
                             kind="positive", status="PASS", annotated_pin=annotated,
                             standard_pin=standard, complete_identity=identity(original)))
        mutated = []
        for field in ("name", "path", "blob_sha", "sha256", "bytes"):
            bad = copy.deepcopy(annotated)
            if field in ("blob_sha", "sha256"):
                bad[field] = ("0" if bad[field][0] != "0" else "1") + bad[field][1:]
            elif field == "bytes":
                bad[field] += 1
            else:
                bad[field] += ".wrong"
            mutated.append((field, bad))
        bad = copy.deepcopy(annotated)
        bad["unexpected_metadata"] = "not a declared annotation"
        mutated.append(("unknown-field", bad))
        for field, bad in mutated:
            before_reads = len(boundary.annotated_reads)
            try:
                boundary.read(bad)
            except ValueError as error:
                need(str(error).startswith("public collector SOURCE: verifier unit pin boundary: "),
                     "the exact boundary rejects the malformed description before any physical read")
                observed = dict(type=type(error).__qualname__, message=str(error))
            else:
                raise ValueError("malformed fixed unit pin was unexpectedly admitted: " + field)
            need(len(boundary.annotated_reads) == before_reads
                 and inputs.rows == frozen_rows and inputs.raw == frozen_raw,
                 "rejected annotations leave all original physical facts and complete bytes unchanged")
            controls.append(dict(name=annotated["name"] + "/reject-" + field,
                                 kind="rejection", status="PASS", supplied_pin=bad, observed=observed))
    before_reads = len(boundary.annotated_reads)
    try:
        boundary.read(copy.deepcopy(boundary.out_of_scope))
    except ValueError as error:
        need(str(error).startswith("public collector SOURCE: verifier unit pin boundary: "),
             "a real manifest unit outside the exact seven-provider scope is rejected")
        observed = dict(type=type(error).__qualname__, message=str(error))
    else:
        raise ValueError("an unselected annotated manifest unit was unexpectedly admitted")
    need(len(boundary.annotated_reads) == before_reads
         and inputs.rows == frozen_rows and inputs.raw == frozen_raw,
         "the scope rejection leaves every original physical input unchanged")
    controls.append(dict(name="reject-valid-manifest-unit-outside-fixed-verifier-scope",
                         kind="rejection", status="PASS",
                         supplied_pin=copy.deepcopy(boundary.out_of_scope), observed=observed))
    need(len(controls) == len({row["name"] for row in controls}) == 50
         and sum(row["kind"] == "positive" for row in controls) == 7
         and sum(row["kind"] == "rejection" for row in controls) == 43
         and all(row["status"] == "PASS" for row in controls),
         "all real fixed-pin boundary controls completed")
    return controls


def preflight(inputs, report):
    ancestor_pin = FIXED["ancestor_source_checker"]
    ancestor_raw = inputs.read(ancestor_pin)
    ancestor = types.ModuleType("complete_original_public_collectors_source_checker")
    ancestor.__file__ = str(inputs.root / ancestor_pin["path"])
    exec(compile(ancestor_raw, ancestor.__file__, "exec", dont_inherit=True, optimize=0),
         ancestor.__dict__)
    need(ancestor.FIXED == FIXED["ancestor_bindings"],
         "exact whole original SOURCE checker and its unchanged parent bindings")
    ancestor_inputs = ancestor.Inputs(inputs.root)
    ancestor_inputs.read(ancestor_pin)
    ancestor_report = {}
    ancestor.preflight(ancestor_inputs, ancestor_report)
    ancestor_rows = ancestor_inputs.recheck()
    for row in ancestor_rows.values():
        inputs.read(row["pin"])
    need(len(ancestor_report["compiled_python"]) == 155,
         "unchanged original whole SOURCE preflight actually compiled all155 parent programs")
    report["complete_original_source_parent_replay"] = dict(
        source_checker=ancestor_pin, current_invocation_actual_CPython=True,
        actual_native=False, actual_Torch=False, actual_HIA_compiler=False,
        historical_PASS_transferred=False, original_preflight_report=ancestor_report,
        complete_original_inputs=ancestor_rows)

    handoff = decode(inputs.read(FIXED["numeric_handoff"]))
    need(handoff["status"] ==
         "COMPLETE_LITERAL_DERIVATIONS_READY_FOR_ACTUAL_COLLECTOR_SOURCE_NATIVE_HELD"
         and handoff["canonical_SOURCE_fixture"] == FIXED["canonical_source_fixture"]
         and handoff["common_build_fixture"] == FIXED["common_build_fixture"]
         and handoff["same_two_cold_build_required"] is True
         and handoff["no_second_public_build_required"] is True
         and handoff["actual_CPython"] is False and handoff["actual_native"] is False
         and handoff["actual_Torch"] is False
         and handoff["source_or_numeric_gate_skipped"] is False
         and handoff["numerical_qualification_granted"] is False,
         "the complete current handoff declares source and native qualification still pending")
    need(len(handoff["files"]) == 8 and handoff["complete_joint_input_count"] == 489
         and len(handoff["complete_joint_physical_input_inventory"]) == 489,
         "all eight current physical outputs and their complete joint input inventory")
    for declared in handoff["files"]:
        inputs.read({key: declared[key] for key in ("path", "blob_sha", "bytes", "sha256")})
    for declared in handoff["complete_joint_physical_input_inventory"]:
        inputs.read(declared)

    fixtures = {}
    report["driver_derivations"] = {}
    for label in ("mean", "interfaces"):
        fixed = FIXED[label]
        I = decode(inputs.read(fixed["fixture"]))
        parent = decode(inputs.read(fixed["parent_fixture"]))
        need(I["programs"]["driver"] == fixed["driver"]
             and I["public_source_fixture"] == FIXED["canonical_source_fixture"]
             and I["original_roles"]["process"] == FIXED["supervisor"],
             "exact current collector, canonical SOURCE, and unchanged original supervisor")
        need(len(I["files"]) == fixed["declared_files"]
             and len({p["path"] for p in I["files"]}) == fixed["declared_files"]
             and len([p for p in I["files"] if p["path"].endswith(".py")]) == fixed["declared_python"],
             "every complete declared source and Python file for the current " + label)
        need(I["actual_CPython"] is False and I["actual_native"] is False
             and I["actual_Torch"] is False and I["full_PyTorch_qualification"] is False,
             "the immutable current input fixture remains a pending declaration")
        for source_pin in I["files"]:
            inputs.read(source_pin)
        for role in ("paired_cases", "native_only_controls", "per_child_timeout_seconds",
                     "actual_reference_processes_planned", "actual_native_Runtime_processes_planned",
                     "full_comparisons_planned"):
            need(I[role] == parent[role], "unchanged original finite declaration " + label + "/" + role)
        for role in ("suite", "native_adapter"):
            need(I["programs"][role] == parent["programs"][role],
                 "complete unchanged original actual suite and native adapter")
        need(I["plan"] == parent["plan"], "complete unchanged original case plan")

        for kind, proof_pin, old_pin, new_pin, count in (
                ("collector", fixed["derivation"], fixed["parent_driver"], fixed["driver"], 11),
                ("fixture", fixed["fixture_derivation"], fixed["parent_fixture"], fixed["fixture"],
                 fixed["fixture_literal_edits"])):
            D = decode(inputs.read(proof_pin))
            need(D["schema"] == "heptatorch.root-public-f64-original-numeric-composition-derivation.v2"
                 and D["canonical_SOURCE_fixture"] == FIXED["canonical_source_fixture"]
                 and D["current_build_fixture"] == FIXED["common_build_fixture"]
                 and {key: D["before"][key] for key in ("path", "blob_sha", "bytes", "sha256")} == old_pin
                 and {key: D["after"][key] for key in ("path", "blob_sha", "bytes", "sha256")} == new_pin
                 and D["whole_forward_inverse"] is True
                 and D["actual_CPython"] is False and D["actual_HIA_compiler"] is False
                 and D["actual_native"] is False and D["actual_Torch"] is False
                 and D["old_failed_run_reclassified"] is False
                 and D["full_PyTorch_qualification"] is False,
                 "exact complete current derivation endpoints and limited source declaration")
            need(D["before"]["complete_source"].encode("utf-8") == inputs.read(old_pin)
                 and D["after"]["complete_source"].encode("utf-8") == inputs.read(new_pin),
                 "both complete literal endpoint bodies match their whole immutable source files")
            edits = D["ordered_literal_edits"]
            need(len(edits) == count, "every current ordered complete literal derivation edit")
            route = dict(parent=old_pin, output=new_pin, ordered_literal_edits=[
                dict(offset=e["offset_bytes"], before=e["before"], after=e["after"]) for e in edits])
            receipt = replay_route(inputs, route, old_pin, new_pin)
            receipt["proof"] = proof_pin
            if kind == "collector":
                before, after = inputs.read(old_pin), inputs.read(new_pin)
                old_defs, new_defs = definitions(before), definitions(after)
                rows = D["complete_preserved_function_regions"]
                need(len(rows) == fixed["protected_function_count"]
                     and len({row["name"] for row in rows}) == len(rows),
                     "all original complete protected collector definition regions")
                for row in rows:
                    name = row["name"]
                    need(old_defs[name] == new_defs[name]
                         and identity(old_defs[name]) == row["before"] == row["after"],
                         "the complete original function region remains byte-identical: " + name)
                for name in ("child", "collect"):
                    need(old_defs[name] == new_defs[name],
                         "entire original native/reference child and numerical collector are retained")
                need(D["original_numeric_comparators_preserved"] is True
                     and D["original_native_child_preserved"] is True
                     and D["original_reference_child_preserved"] is True
                     and D["original_process_supervision_preserved"] is True,
                     "all exact original comparators, children and process supervision remain")
                receipt["protected_complete_function_regions"] = len(rows)
                receipt["whole_original_child"] = identity(old_defs["child"])
                receipt["whole_original_collector"] = identity(old_defs["collect"])
                report["driver_derivations"][label] = receipt
            else:
                unchanged = [name for name in parent if name in I and parent[name] == I[name]]
                need(unchanged == D["unchanged_original_field_names"]
                     and D["all_original_suite_programs_unchanged"] is True
                     and D["all_original_comparison_population_fields_unchanged"] is True,
                     "the whole numeric fixture inverse retains every original suite and comparison population")
                report[label + "_fixture_derivation"] = receipt
        fixtures[label] = I

    mean, interfaces = fixtures["mean"], fixtures["interfaces"]
    need(mean["call_forms"] == ["tensor", "functional"] and mean["paired_cases"] == 75
         and mean["native_only_controls"] == 24 and mean["complete_public_comparisons_planned"] == 300
         and mean["complete_public_native_controls_planned"] == 96
         and mean["complete_public_empty_Owner_proofs_planned"] == 4
         and len(mean["programs"]) == 15, "complete original public mean population")
    need(interfaces["paired_cases"] == 76 and interfaces["native_only_controls"] == 2
         and interfaces["full_comparisons_planned"] == 152
         and interfaces["complete_empty_Owner_proofs_planned"] == 6
         and len(interfaces["programs"]) == 8, "complete original public11 population")
    need(mean["candidate"] == interfaces["candidate"] == FIXED["current_runtime"]
         and mean["runtime_loading_component"] == interfaces["runtime_loading_component"] ==
             FIXED["current_runtime_component"]
         and mean["common_build_fixture"] == interfaces["common_build_fixture"] ==
             FIXED["common_build_fixture"],
         "both current collectors require the same complete public Runtime and corrected two-cold build")
    canonical = decode(inputs.read(FIXED["canonical_source_fixture"]))
    need(canonical["schema"] == "heptatorch.public4019-reductions-union.public-surface-fixture.v1"
         and canonical["actual_native"] is False and canonical["actual_Torch"] is False
         and canonical["build_fixture"] == FIXED["common_build_fixture"],
         "the one current canonical source-only fixture is separate from both numerical fixtures")
    verifier_pin = FIXED["current_source_verifier"]
    verifier = types.ModuleType("complete_current_public_composition_verifier")
    verifier.__file__ = str(inputs.root / verifier_pin["path"])
    exec(compile(inputs.read(verifier_pin), verifier.__file__, "exec",
                 dont_inherit=True, optimize=0), verifier.__dict__)
    boundary = FixedVerifierUnitPins(inputs)
    controls = unit_pin_boundary_controls(boundary)
    report["verifier_unit_pin_boundary"] = boundary.report(controls)
    start = len(boundary.annotated_reads)
    component, original, runtime = verifier.verify(canonical, boundary.read)
    report["verifier_unit_pin_boundary"]["complete_verifier_annotated_reads"] = (
        boundary.complete_verifier_readback(start))
    report["verifier_unit_pin_boundary"]["status"] = "PASS_ACTUAL_COMPLETE_VERIFIER_WITH_EXACT_FIXED_PIN_BOUNDARY"
    need(component == decode(inputs.read(FIXED["current_runtime_component"]))
         and runtime == inputs.read(FIXED["current_runtime"])
         and canonical["source_control_contract"]["whole_parent_route_roles"] ==
             FIXED["current_parent_routes"]
         and canonical["profile_contract"]["old_profile_fallback"] is False,
         "actual current source verifier replays every strict parent and final loader binding")
    report["complete_current_public_source_verifier"] = dict(
        program=verifier_pin, fixture=FIXED["canonical_source_fixture"],
        component=FIXED["current_runtime_component"], runtime=FIXED["current_runtime"],
        complete_parent_routes=FIXED["current_parent_routes"],
        actual_CPython=True, Runtime_constructed=False, actual_native=False,
        actual_HIA_compiler=False, actual_Torch=False)
    inputs.read(FIXED["public_join"])
    report["original_public_join_compile_only"] = FIXED["public_join"]
    inputs.read(FIXED["serialization_controls"])
    inputs.read(FIXED["serialization_helper"])
    for source_pin in FIXED["serialization_dependencies"].values():
        inputs.read(source_pin)
    need("torch" not in sys.modules, "SOURCE parent never imports Torch")
    report["compiled_python"] = []
    for path, row in sorted(inputs.rows.items()):
        if path.endswith(".py"):
            compile(inputs.raw[path], path, "exec", dont_inherit=True, optimize=0)
            report["compiled_python"].append(row["pin"])
    need(len(report["compiled_python"]) == 196,
         "all196 complete current and original declared Python programs are compiled")
    report["source_declarations"] = dict(
        mean=dict(files=486, Python_files=190, program_roles=15, paired_per_cold=75,
                  native_controls_per_cold=24, call_forms=["tensor", "functional"]),
        interfaces=dict(files=487, Python_files=191, program_roles=8,
                        paired_per_cold=76, native_controls_per_cold=2))
    report["complete_inputs_before_execution"] = inputs.recheck()
    return fixtures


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
    if label == "mean":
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
             and len(imported["complete_compiled_programs"]) == 15,
             "all15 original declared mean program roles compiled before real imports")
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
                       compiled_mean_program_roles=15, complete_public_import_report_file=import_fact)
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


def run_serialization_controls(inputs, root, output):
    pin = FIXED["serialization_controls"]
    module = types.ModuleType("public_collectors_actual_serialization_SOURCE_controls")
    module.__file__ = str(root / pin["path"])
    exec(compile(inputs.read(pin), module.__file__, "exec", dont_inherit=True, optimize=0), module.__dict__)
    need(module.FIXED == FIXED["serialization_dependencies"]
         and module.SCHEMA == "heptatorch.serialized-return.actual-cpython-source-controls.v1"
         and module.STATUS == "PASS_ACTUAL_CPYTHON_SERIALIZATION_SOURCE_ONLY"
         and module.REPORT_NAME == "serialization-report.json",
         "the fixed complete shared serialization-control program and dependencies")
    drivers = {label: FIXED[label]["driver"] for label in ("mean", "interfaces")}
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


def execute_source(label, fixture, root, output, supervisor):
    directory = output / label
    directory.mkdir()
    process = directory / "source-process"
    process.mkdir()
    target = directory / "source-preflight"
    fixed = FIXED[label]
    command = [str(Path(sys.executable).resolve(strict=True)), "-I", "-S", "-B",
               str(root / fixed["driver"]["path"]), "source", "--repository", str(root),
               "--fixture-sha256", fixed["fixture"]["sha256"], "--output", str(target)]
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
    args = parser.parse_args()
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and __debug__
         and sys.platform == "linux", "actual isolated unoptimized Linux CPython3.12 SOURCE")
    root, output = args.repository.absolute(), args.output.absolute()
    need(root.resolve(strict=True) == root == Path.cwd().resolve(strict=True)
         and root == Path(__file__).resolve(strict=True).parents[3],
         "exact fixed source checkout and current working directory")
    need(output.resolve(strict=True) == output and output.is_dir()
         and not output.is_relative_to(root)
         and {path.name for path in output.iterdir()} <= {"checker.stdout", "checker.stderr"},
         "fresh separate canonical SOURCE output with only its complete outer streams")
    need(len(args.self_sha256) == 64 and all(c in "0123456789abcdef" for c in args.self_sha256),
         "complete caller-bound source checker SHA256")
    report = dict(schema="heptatorch.public4019-reductions-scalar-composition.public-collectors-source.v2",
                  status="ENTERED", actual_CPython=True, source_only=True,
                  actual_native=False, actual_Torch=False, actual_HIA_compiler=False,
                  numerical_tensor_math_performed=False, numerical_modes_invoked=False,
                  full_PyTorch_qualification=False, source_only_qualification_transferred=False,
                  collectors=[], complete_retention_errors=[], primary_present=False,
                  all_serialization_controls_passed=False)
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
        fixtures = preflight(inputs, report)
        report["complete_original_source_parent_replay_file"] = write(
            output / "original-parent-source-replay.json",
            report.pop("complete_original_source_parent_replay"))
        checkpoint = dict(schema="heptatorch.public-collectors.complete-source-replay.v1",
                          status="PASS_ACTUAL_CPYTHON_WHOLE_LITERAL_REPLAY_AND_COMPILE_ONLY",
                          actual_CPython=True, actual_native=False, actual_Torch=False,
                          driver_derivations=report["driver_derivations"],
                          interfaces_fixture_derivation=report["interfaces_fixture_derivation"],
                          mean_fixture_derivation=report["mean_fixture_derivation"],
                          current_source_verifier=report["complete_current_public_source_verifier"],
                          compiled_python=report["compiled_python"],
                          complete_inputs=report.pop("complete_inputs_before_execution"))
        report["complete_source_replay_file"] = write(output / "source-replay.json", checkpoint)
        report["serialization_control_output"] = str(output / "serialization-controls")
        serialization = run_serialization_controls(inputs, root, output)
        report["complete_serialization_controls"] = serialization
        report["all_serialization_controls_passed"] = True
        report["serialization_driver_count"] = serialization["actual_driver_count"]
        report["serialization_helper_positive_controls"] = serialization["helper_positive_control_count"]
        report["serialization_helper_rejection_controls"] = serialization["helper_rejection_control_count"]
        report["serialization_original_guard_controls"] = serialization["original_guard_control_count"]
        report["serialization_progress_positive_controls"] = serialization["actual_progress_positive_control_count"]
        report["serialization_progress_rejection_controls"] = serialization["actual_progress_rejection_control_count"]
        report["serialization_total_controls"] = serialization["total_control_count"]
        report["serialization_compiled_python"] = serialization["complete_python_compile_count"]
        source = inputs.read(FIXED["supervisor"])
        supervisor = types.ModuleType("original_public_collector_SOURCE_supervisor")
        supervisor.__file__ = str(root / FIXED["supervisor"]["path"])
        exec(compile(source, supervisor.__file__, "exec", dont_inherit=True, optimize=0), supervisor.__dict__)
        failures = []
        for label in ("mean", "interfaces"):
            row, error = execute_source(label, fixtures[label], root, output, supervisor)
            report["collectors"].append(row)
            if error is not None:
                failures.append(error)
                if isinstance(error, SourceInterrupted):
                    raise error
        if failures:
            raise failures[0]
        need(len(report["collectors"]) == 2
             and all(row["status"] == "PASS_ACTUAL_FIXED_COLLECTOR_SOURCE_ONLY" for row in report["collectors"]),
             "both distinct original actual SOURCE modes passed")
        report["actual_SOURCE_processes"] = 2
        report["original_boundary_controls_by_collector"] = dict(mean=32, interfaces=32)
        report["original_Prepared_mean_controls"] = 13
        report["actual_mean_package_import_controls"] = 5
        report["actual_original_supervisor_smoke_processes"] = 2
        report["status"] = "PASS_ACTUAL_TWO_PUBLIC_COLLECTORS_CPYTHON_SOURCE_ONLY"
    except BaseException as error:
        primary = error
        report["status"] = "FAIL_PUBLIC_COLLECTORS_CPYTHON_SOURCE"
        report["complete_primary"] = error_record(error)
    finally:
        try:
            after = inputs.recheck()
            report["complete_input_readback_file"] = write(output / "complete-input-readback.json",
                dict(schema="heptatorch.public-collectors.complete-source-input-readback.v1",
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
            report["status"] = "FAIL_PUBLIC_COLLECTORS_CPYTHON_SOURCE"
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
                          actual_SOURCE_processes=2, compiled_Python=196,
                          serialization_total_controls=report["serialization_total_controls"],
                          mean_boundary_controls=32, interfaces_boundary_controls=32,
                          mean_Prepared_controls=13, mean_public_import_controls=5), sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
