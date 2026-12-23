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

PREFIX = "continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/native/"
FIXED = json.loads(r'''{"supervisor":{"path":"tests/current_runtime_process.py","blob_sha":"d4341ebeaea9423433f92b1ea19807445a843724","bytes":9586,"sha256":"36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"},"serialization_helper":{"path":"continuation/f64_mean_avx2_order_union_v1/retention-source-v1/verify_serialized_return.py","blob_sha":"96fd4ce3c9f78230df8483436b5e2f68d5dfbf5a","bytes":680,"sha256":"cef6f01477df0aee1e399f96d3f2bf8de2c7ac6602125d1e56b05147d8debb2f"},"serialization_controls":{"path":"continuation/f64_mean_avx2_order_union_v1/retention-source-v1/serialization_controls.py","blob_sha":"dd069e2c9dc8c518561def8cd03d118f73ff29db","bytes":30796,"sha256":"1c1aead81c71c70482733da76c64b6e097b55ffe224ede811fab9006f27e96d6"},"serialization_dependencies":{"contract":{"path":"continuation/f64_mean_avx2_order_union_v1/retention-source-v1/verify_serialized_return.py","blob_sha":"96fd4ce3c9f78230df8483436b5e2f68d5dfbf5a","bytes":680,"sha256":"cef6f01477df0aee1e399f96d3f2bf8de2c7ac6602125d1e56b05147d8debb2f"},"physical_common":{"blob_sha":"e0977580621dbc7eea905ad0e0aabde87f81ce84","bytes":5097,"path":"tests/public_tensor_training_main3908_v1/common.py","sha256":"ccb6250952a74529adfa2b7683ccbd32d40509f4b017a2d14f36a5969f800ba0"},"original_typed_driver":{"blob_sha":"87a7f8f3c0b66e34cc0d78f754c80d10f5a7ed6c","bytes":65762,"path":"continuation/typed_permute_noad_v1/native-qualification-v1/run_typed_permute.py","sha256":"8590f969f29eb74a30e74fc3b29c888f6971390bbf4508179d4b823656dd1ba2"},"original_typed_runtime":{"path":"continuation/typed_permute_noad_v1/native-qualification-v1/candidate-tensors.py","blob_sha":"66988834e91365f3619018258ea90df8f03642fb","bytes":122581,"sha256":"27d98b84fd1f160a614f243742cbffd5cf7e44bb1365a608051a8d5e5fafd3f0"},"original_typed_suite":{"blob_sha":"8684405b1b38638dc2acc1e7d7df621bafbe03fa","bytes":26283,"path":"continuation/typed_permute_noad_v1/native-qualification-v1/actual_suite.py","sha256":"54c6c07748de831d38d6ece9209e57ceaafbefa4e6cc3f75eb2c99b48fca918f"},"original_mean_native_adapter":{"path":"continuation/f64_permute_gradient_layout_v1/version-native-qualification-v1/native_adapter.py","blob_sha":"d83fbddd6567070bd500fa399cae40b15b319800","bytes":17542,"sha256":"ca054d555bf0ad50439c250f83e7b394f0ff0ee774899decd615ae5ce73c6c77"},"original_typed_native_adapter":{"path":"continuation/typed_permute_noad_v1/native-qualification-v1/native_adapter.py","blob_sha":"d27acbc84a946254d4330e04ea0b862b0fa3e4ae","bytes":17524,"sha256":"4170e135343d9d6819c2c1a9baaa63296fa0de47bc463b791115c3c99e5375ec"},"original_interfaces_native_adapter":{"path":"continuation/tensor_public_interfaces_v1/native-qualification-v1/native_adapter.py","blob_sha":"effae7b2be70f5b2e9803867ebddf576a9021ca7","bytes":17521,"sha256":"3487bce43f88fd0c8e925fbfb1952045020d6965ecd8fbd263ad2214bb5ecf33"},"original_request_journal":{"path":"tools/public_tensor_training_f64_mse_reductions_v1/package/heptatorch/_module_journal.py","blob_sha":"239debce87f4813ea00963361fafb10428e016dc","bytes":10229,"sha256":"a440f5cb508ebf00d7cf8dae6d96f66c8753dc7ee57afa41f77cfd03f77eba2d"}},"serialization_control_contract":{"schema":"heptatorch.serialized-return.actual-cpython-source-controls.v1","status":"PASS_ACTUAL_CPYTHON_SERIALIZATION_SOURCE_ONLY","report":"serialization-report.json","drivers":2,"helper_positive":4,"helper_rejection":16,"original_guard":2,"progress_positive":8,"progress_rejection":2,"total":32,"compiled":12},"physical_common":{"path":"tests/public_tensor_training_main3908_v1/common.py","blob_sha":"e0977580621dbc7eea905ad0e0aabde87f81ce84","bytes":5097,"sha256":"ccb6250952a74529adfa2b7683ccbd32d40509f4b017a2d14f36a5969f800ba0"},"source_program_parent":{"path":"continuation/public_tensor_4019_reductions_union_v1/numeric-composition-v2/source_reduction_collectors.py","blob_sha":"c5b65fb9f7c4e782e5f724ad4bb59dadb65b6f32","bytes":67602,"sha256":"dd303a187b38cf0416e78ce9fd7182acad77102e7fe6bf11a02a3e148a53e61d"},"f64_source_program_parent":{"path":"continuation/public_tensor_4019_reductions_union_v1/f64-unit-pin-boundary-v1/source_public_collectors.py","blob_sha":"778113b6fcfa8e1770d65087713243beda0d65a3","bytes":92631,"sha256":"24da52c0ce70c0d9cd427bb1caff3aa813f0e46c1125809f370c090e4b21c117"},"canonical_source_fixture":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/public/fixture-input.json","blob_sha":"da99949c66272f7275b08eded74960154c2d172e","bytes":238643,"sha256":"49d0a2825f9d34a4188e0e0e9332c95bedba278bf9c60b6ca1b9a89b560d0f13"},"canonical_source_program":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/public/source_controls.py","blob_sha":"d41a2fcaf182076be1bc15493b6e7176b8992845","bytes":33512,"sha256":"de1d87930582ea5b101fbbf0dec2fb524ed2c4bc7fc6953a5a79280f80d60950"},"common_build_fixture":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/fixture-input.json","blob_sha":"3acfe5f004f2d4892a2b99f61b906941a63a6d90","bytes":145292,"sha256":"ca9ceac827aa95138d33cc772bad6e7e91d3aba4192ce3384798dca13ac83f36"},"core_ready":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/core/READY-core-and-adapter-bindings.json","blob_sha":"31b590098ce4192e35ac8ee740e12f2eb269c187","bytes":243360,"sha256":"31dca6948a1cb0284bc30be887737eba642e6d0c3cbc0a822a781e67829b0e10"},"public_ready":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/numeric/READY-public-numeric-bindings.json","blob_sha":"0baae4bb5ed1624bb228bf24b59f6baa36637efa","bytes":316976,"sha256":"a32fd47dce70a73d37c90f9231f7ea0766ee5b7524932dc35c22fc8743fb54d5"},"core_program_proof":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/core/derivation-runtime-and-admission.json","blob_sha":"996fef6164b2c4ed6bc279aa22efd3916ef21c13","bytes":466147,"sha256":"b2e47372a00cdfef753fad5257efde56a2c5c3fd048a11ab852025272847f7c0"},"core_collector_proof":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/core/derivation-original-core-collectors.json","blob_sha":"74910fc624af765be23c819696c9de624cff9fb1","bytes":732027,"sha256":"6e61e5f52f3d4a5dbaae103fb08653335f548fe08fb6392ea32e4e3f2ba0d689"},"public_collector_proof":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/numeric/derivation-public-collectors.json","blob_sha":"2e77602e6952894465df1d9c9d3045d4e8d5dcb7","bytes":405648,"sha256":"3d0cd4457e208f7afdc944ad396b3f6dd6e5345394d27733952c69edd5daf784"},"adapter_proof":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/adapters/derivation-native-adapters.json","blob_sha":"e8d303ae7482e25822bb081ac1a6adb33d24f955","bytes":79510,"sha256":"eedd3538328cde5ca4b572d2b7f3232f3f3fb9d17afe0e881af6f412edc488b8"},"terminal_provenance":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/public/terminal_provenance.py","blob_sha":"77c0e3b2a529bc942f8398365e66e690e8de9766","bytes":9688,"sha256":"3f42526052a7709b6d3eeeaca7a3bae782a805f7989726a2126bd15841c01ecc"},"numeric_bindings":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/numeric/verify_numeric_owner_bindings.py","blob_sha":"306255e675f7e4e4e59f2df2f114d2b04212a8c8","bytes":17279,"sha256":"9babe2dd06d935d3df278922501181759749f5fc792125082372282308d00ff1"},"scalar_api":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/numeric/scalar_index_api.py","blob_sha":"f9da9c97788c9adb57cc5b2c57691ee6a887c4f8","bytes":22531,"sha256":"ab47e62e367324906d92876f316f5786011fb3aaf751a31ed964317a99359101"},"scalar_api_proof":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/numeric/scalar-api-derivation.json","blob_sha":"94b4c70b784e86851efaf2cb275e4277c2470dae","bytes":81853,"sha256":"133eec0b7feafdfa30f1913d64cb5f1daf70aa1a5b1bef7ee1b54e7f65f843cb"},"owner_source":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/owners.hepta","blob_sha":"c7cc035dc34abf1015f264d3cae42cda02a1a1f2","bytes":47630,"sha256":"1be678d28bb9893a92d0b9f0b832e60481e74735a8c081e2a0a2ef885e5ad8cd"},"owner_component":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/owner-repair-component.json","blob_sha":"4452cdd92f1cfded69a1c1da724e323a0d67929c","bytes":36221,"sha256":"a0d3f53d9ebb9b08bfa49009d357f800429c0efe3ce23c4f404ad217d2f6c1f0"},"complete_unit_inputs":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/complete-64-unit-inputs.json","blob_sha":"d8aace08b061b94515fd2560d558d4342ca2f03f","bytes":152888,"sha256":"4aa0b3451818dbc48fc43474d297a2a224e0916e6944c9603af60dc736b2c3f4"},"core_mean":{"driver":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/core/run_mean_suite.py","blob_sha":"71e5ec6b0334024ffb75978ae114d90430a04937","bytes":90900,"sha256":"e562a43e9ef6f170b2b6a8b6f98ef13819643b86c3a30edc07e87a46135db634"},"fixture":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/core/mean-fixture-input.json","blob_sha":"5c9767edd7b122367a72d648af4b2302471b24ab","bytes":162179,"sha256":"d09892f843cd548812c290aab34e0aba66872562b9b5a53ebdf71778db8733c3"},"declared_files":437,"declared_python":153,"source_schema":"heptatorch.f64.mean-ad.actual-source-preflight.v1","source_status":"PASS_COMPLETE_F64_MEAN_AD_SOURCE_AND_ACTUAL_PROCESS_CALLER_ONLY","public_role":null,"fixture_derivation":null},"core_typed":{"driver":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/core/run_typed_suite.py","blob_sha":"1259d0300e929b014f5de8a91672a73cc176de97","bytes":74802,"sha256":"aaa241b03a8ae6e7b679e5d03ab0583dffeb766aa9696b2bda4c11efd1b35dd0"},"fixture":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/core/typed-fixture-input.json","blob_sha":"aa96387597bc899af98d3edfb467b60bac12d7f7","bytes":160095,"sha256":"9702c8b1f6ac1fb35087728e13790a1bd8e50ec79887528678b9edcb924025c9"},"declared_files":437,"declared_python":153,"source_schema":"heptatorch.typed-permute.noad.actual-source-preflight.v1","source_status":"PASS_COMPLETE_TYPED_PERMUTE_SOURCE_AND_ACTUAL_PROCESS_CALLER_ONLY","public_role":null,"fixture_derivation":null},"public_mean":{"driver":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/numeric/run_public_mean.py","blob_sha":"de44066f4e54edc030601395689d42d3c856fbbe","bytes":110843,"sha256":"eab678f0428ecb13d562fea6bd8f48b2003e6d9003ac23ca3f3abcb4e75c2893"},"fixture":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/numeric/mean-fixture-input.json","blob_sha":"b0f38644ff0743778416c3e602992db72df5c59e","bytes":207872,"sha256":"0011486db7965e4d7268d757315f18421afe257630346bbd0167ab6bb0480e5b"},"declared_files":572,"declared_python":227,"source_schema":"heptatorch.f64.mean-ad.actual-public-source-preflight.v1","source_status":"PASS_COMPLETE_PUBLIC_MEAN_SOURCE_AND_ACTUAL_PROCESS_CALLER_ONLY","public_role":"public_mean","fixture_derivation":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/numeric/derivation-public-mean-fixture.json","blob_sha":"af413e818dc8499d3fb2bee0ac766868766fd6b5","bytes":386698,"sha256":"7fb0ed28c1549b7826bc037b596f232c0cc5d66a2968df1a537d00f24c91d1b3"}},"public_interfaces":{"driver":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/numeric/run_public_interfaces.py","blob_sha":"6d3790ad43258639309d6b5e10296fb98076567e","bytes":100209,"sha256":"945e387ec1bd82e8ca908ed39bad07d00a6e1eea40bddeda5ece2d59bf61d14f"},"fixture":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/numeric/interfaces-fixture-input.json","blob_sha":"c598a608f7537e47ae4dc6a1085a3dff8cb992bd","bytes":193907,"sha256":"84d5be453bd6716f901566ec9b68d8a523953edc63db72a91dc33cb5cea1f25f"},"declared_files":573,"declared_python":228,"source_schema":"heptatorch.public-interfaces.actual-source-preflight.v1","source_status":"PASS_COMPLETE_SOURCE_AND_ACTUAL_PROCESS_CALLER_ONLY","public_role":"public_interfaces","fixture_derivation":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/numeric/derivation-public-interfaces-fixture.json","blob_sha":"275c1245fedd170f952b762cdfa233b9fae6f9d5","bytes":359747,"sha256":"927f0567f77c56cda484dfbfd443ad602610913fc5885b4a9faca66c0a985887"}},"f32":{"driver":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/numeric/run_f32_mean100.py","blob_sha":"adde2db01799747361f2d52fe64b1b10c27dbf11","bytes":80076,"sha256":"537e43db273f3cf2249f858132324638bbad8d563cfca4bbf3b5b8b75c606418"},"fixture":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/numeric/f32-mean-fixture-input.json","blob_sha":"68c9fc24d8badd2fab4fdf67cefd56812a66372f","bytes":198021,"sha256":"716ffadaeef11d771c2ce094360a6224a8c73e7e7c4049839d1050f10f412dfc"},"declared_files":572,"declared_python":227,"source_schema":"heptatorch.public4019-reductions-union.f32-mean100.actual-source-preflight.v1","source_status":"PASS_COMPLETE_SUM_AND_MEAN_SOURCE_AND_ACTUAL_PROCESS_CALLER_ONLY","public_role":"f32_mean100","fixture_derivation":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/numeric/derivation-f32-mean100-fixture.json","blob_sha":"0a37b07ca5e87bbda89ce7e307ef5c1592a8f1bc","bytes":367246,"sha256":"0acf78ad0b725c4a2a798c676263d8ed8358f200914fcad1a765c7e407cfeb6c"}},"arg":{"driver":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/numeric/run_arg164_scalar29.py","blob_sha":"42526356b5e1defd7314da523133e0c5ee138720","bytes":84110,"sha256":"f8d6230d321253c16ab5827cd8a22f25d5f20ba3c2c39415d241638c3b47c61e"},"fixture":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/numeric/arg-fixture-input.json","blob_sha":"90d36ad9214ac81549dcc21109843046e7cdd23f","bytes":197640,"sha256":"a1c8a05396f4cf44ff2b6f72cb633a8353d35178f80db9b333a456584694f36d"},"declared_files":571,"declared_python":227,"source_schema":"heptatorch.public4019-reductions-scalar-composition.arg164-scalar29.actual-source-preflight.v1","source_status":"PASS_COMPLETE_ARG_REDUCE_SOURCE_AND_ACTUAL_PROCESS_CALLER_ONLY","public_role":"arg164","fixture_derivation":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/numeric/derivation-arg164-fixture.json","blob_sha":"d3c2597cfac8a52acbfe736d47f853891222b99b","bytes":372688,"sha256":"89d66d77834e0cd0cb9e4e7ee7b1d5064e48262edd4c09a107c748db5b2a4ff8"}},"original_adapters":{"core_mean":{"before":{"path":"continuation/f64_permute_gradient_layout_v1/version-native-qualification-v1/native_adapter.py","blob_sha":"d83fbddd6567070bd500fa399cae40b15b319800","bytes":17542,"sha256":"ca054d555bf0ad50439c250f83e7b394f0ff0ee774899decd615ae5ce73c6c77"},"after":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/adapters/core_mean_native_adapter.py","blob_sha":"cbe8adbf834b50c460b95320268c0abf717192d2","bytes":20246,"sha256":"414b94bb551dbb20b0084626060429ac8a13dc2b9bd54df328688e19e449d3e9"},"profile":"scalar-owner-repair-original-core-suites-v1"},"core_typed":{"before":{"path":"continuation/typed_permute_noad_v1/native-qualification-v1/native_adapter.py","blob_sha":"d27acbc84a946254d4330e04ea0b862b0fa3e4ae","bytes":17524,"sha256":"4170e135343d9d6819c2c1a9baaa63296fa0de47bc463b791115c3c99e5375ec"},"after":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/adapters/core_typed_native_adapter.py","blob_sha":"2575a861b876ce4b6f2e794e716a36f9bf0945f2","bytes":20228,"sha256":"f8edd29b03a7e50c29d6ca0e30b0f0023136fc5da4ffd651ef6094626e9adfb5"},"profile":"scalar-owner-repair-original-core-suites-v1"},"public_mean":{"before":{"path":"continuation/f64_permute_gradient_layout_v1/version-native-qualification-v1/native_adapter.py","blob_sha":"d83fbddd6567070bd500fa399cae40b15b319800","bytes":17542,"sha256":"ca054d555bf0ad50439c250f83e7b394f0ff0ee774899decd615ae5ce73c6c77"},"after":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/adapters/public_mean_native_adapter.py","blob_sha":"a4dce1933e0402a28e979225665fdc6a062e5b29","bytes":20246,"sha256":"fcf3c6a35a8a93b7c0cb5a565437bfde2e3e6e6eb2c19a4ff203fcbf8b85d84c"},"profile":"public4019-scalar-owner-repair-candidate-v1"},"public_interfaces":{"before":{"path":"continuation/tensor_public_interfaces_v1/native-qualification-v1/native_adapter.py","blob_sha":"effae7b2be70f5b2e9803867ebddf576a9021ca7","bytes":17521,"sha256":"3487bce43f88fd0c8e925fbfb1952045020d6965ecd8fbd263ad2214bb5ecf33"},"after":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/adapters/public_interfaces_native_adapter.py","blob_sha":"6bb480311fa84f87d924c5e4c3fc135e465fd5e8","bytes":20225,"sha256":"bd96aac4401940a0ef434c2f3b74adfed57523e5f0cfb56aab38a848212c6fb6"},"profile":"public4019-scalar-owner-repair-candidate-v1"},"f32_mean100":{"before":{"path":"continuation/public_tensor_4019_reductions_union_v1/numeric-composition-v2/f32_mean100_native_adapter.py","blob_sha":"a06f0798bde6bee6c37d97bfaffa7af7f7b58b45","bytes":17519,"sha256":"63e0c1a4d43283b984276df3ccee2981673fa4129e1f3ad9a42a8dafed2ad5d6"},"after":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/adapters/f32_mean100_native_adapter.py","blob_sha":"b1bdf95d616db8d3642828f0e22a801bbe94ca1f","bytes":20223,"sha256":"e9d3bdeb58f75d323e319d64c79534936d402c26b1fb55c0ceefd8ca4f27d8ff"},"profile":"public4019-scalar-owner-repair-candidate-v1"},"arg164":{"before":{"path":"continuation/public_tensor_arg_reduce_v1/native-qualification-v1/native_adapter.py","blob_sha":"fc120fd5834939b428cfcbb17eaa294f695f9b9a","bytes":17520,"sha256":"6ba30181c4a36ac2a0d6e3460f78697f8902c5a72796a23160be7eb8a6eee608"},"after":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/adapters/arg164_native_adapter.py","blob_sha":"40d7f9900731536419405c19cb1ab384784eddbb","bytes":20224,"sha256":"9df8e1165bb8fddbdd4e1ad4f88b9ff68278965de4cf405a88d485ba6d0ccc5b"},"profile":"public4019-scalar-owner-repair-candidate-v1"},"scalar_index29":{"before":{"path":"continuation/public_tensor_4019_reductions_union_v1/composition-v2/scalar_index_native_adapter.py","blob_sha":"008f42204cf94744355e5af05deb2ffeb0fec775","bytes":17520,"sha256":"de86553fb4ec35c3d6314df73d8dae095ba3f54c094e63b860530ad4a3cdff03"},"after":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/adapters/scalar_index29_native_adapter.py","blob_sha":"c2627ddd62f7370c384ef5438572edc95aab08ed","bytes":20224,"sha256":"82c0ef82c9851e1fb3d915e06e7759a54b69e5b0c7b893cfbacd309f85e93eca"},"profile":"public4019-scalar-owner-repair-candidate-v1"}}}''')
COLLECTOR_ORDER = ("core_mean", "core_typed", "public_mean", "public_interfaces", "f32", "arg")
SOURCE_TIMEOUT_SECONDS = 900
SOURCE_REPORT_LIMIT = 16 * (1 << 20)


NATIVE_SOURCE_DIRECTORIES = json.loads(r'''{"core_mean":"mean","core_typed":"typed","public_mean":"public-collectors-source/mean","public_interfaces":"public-collectors-source/interfaces","f32":"reduction-collectors-source/f32","arg":"reduction-collectors-source/arg","public_source":"reduction-collectors-source/public-source"}''')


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
    need(declared["schema"] == "heptatorch.scalar-index-owner-repair.seven-collector-source-input.v1"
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
    for key in ("core_ready", "public_ready"):
        ready = decode(inputs.read(FIXED[key]))
        for row in ready["files"]:
            need(row["before"] is None, "new isolated source publication only")
            add(row["after"])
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
    routes = []
    expected_core = {
        "runtime": fixtures["core_mean"]["programs"]["runtime_candidate"],
        "qualifier": fixtures["core_mean"]["programs"]["qualifier"],
        "runtime-component": fixtures["core_mean"]["runtime_loading_component"],
    }
    need([row["role"] for row in proofs["core_program_proof"]["routes"]] ==
         ["runtime", "qualifier", "runtime-component"], "closed three core loading/provenance routes")
    for row in proofs["core_program_proof"]["routes"]:
        routes.append(dict(group="core-program", role=row["role"],
                           **exact_route(inputs, row, row["before"], expected_core[row["role"]])))
    core_outputs = {
        "mean-driver": FIXED["core_mean"]["driver"], "mean-fixture": FIXED["core_mean"]["fixture"],
        "typed-driver": FIXED["core_typed"]["driver"], "typed-fixture": FIXED["core_typed"]["fixture"],
    }
    need([row["role"] for row in proofs["core_collector_proof"]["routes"]] ==
         ["mean-driver", "mean-fixture", "typed-driver", "typed-fixture"],
         "both complete original core driver/fixture routes")
    preserved = {}
    for row in proofs["core_collector_proof"]["routes"]:
        routes.append(dict(group="core-collector", role=row["role"],
                           **exact_route(inputs, row, row["before"], core_outputs[row["role"]])))
        if row["role"].endswith("-driver"):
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
                           **exact_route(inputs, D, fixtures[label]["owner_predecessor_numeric_fixture"],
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
    need(len(helper) == 2586 and identity(helper) == adapter_proof["complete_shared_helper_identity"]
         and inputs.read(FIXED["terminal_provenance"]).count(helper) == 1,
         "the exact full shared provenance function")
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
             and inputs.read(fixed["after"]).count(helper) == 1,
             "nine actual original methods and all declared class boundaries remain exact")
    A = proofs["scalar_api_proof"]
    before, after = A["before"]["pin"], A["after"]["pin"]
    need(after == FIXED["scalar_api"] and inputs.read(before) == A["before"]["source"].encode("utf-8")
         and inputs.read(after) == A["after"]["source"].encode("utf-8"),
         "complete scalar API endpoints")
    converted = dict(before=before, after=after, whole_forward_inverse=A["whole_forward_inverse"],
        edits=[dict(role=row["role"], before=row["before"], after=row["after"],
                    offset_in_current_before_bytes=row["offset_bytes"],
                    offset_in_current_after_bytes=row["offset_bytes"]) for row in A["edits"]])
    routes.append(dict(group="scalar-api", role="scalar29",
                       **exact_route(inputs, converted, before, after)))
    binding = source_module(inputs, FIXED["numeric_bindings"], "owner_numeric_complete_binding_source")
    verified = {}
    for label in ("public_mean", "public_interfaces", "f32", "arg"):
        verified[label] = binding.verify(fixtures[label], inputs.read, FIXED[label]["public_role"])
    need(len(routes) == 23, "all23 whole program, fixture, adapter and scalar source routes")
    report["complete_literal_routes"] = routes
    report["complete_definition_preservation"] = preserved
    report["complete_numeric_binding_routes"] = verified
    report["compiled_python"] = compiled
    report["complete_declared_input_count"] = len(expected)
    report["complete_inputs_before_execution"] = inputs.recheck()
    return fixtures


def run_adapter_and_binding_controls(inputs, root, output, fixtures):
    base = source_module(inputs, FIXED["physical_common"], "owner_source_original_physical_common")
    expected = {key: FIXED[key] for key in ("owner_source", "owner_component", "complete_unit_inputs")}
    def sample(profile):
        schema = ("heptatorch.scalar-index-owner-repair.complete-core-candidate-native-admission.v1"
                  if profile == "scalar-owner-repair-original-core-suites-v1"
                  else "heptatorch.scalar-index-owner-repair.complete-public-native-admission.v1")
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
    report = dict(schema="heptatorch.scalar-index-owner-repair.actual-adapter-source-controls.v1",
                  status="PASS_ACTUAL_ADAPTER_AND_BINDING_SOURCE_CONTROLS_ONLY",
                  actual_CPython=True, actual_original_modules_imported=imports,
                  adapter_control_count=21, adapter_positive_count=7, adapter_rejection_count=14,
                  complete_adapter_controls=rows, fixture_control_count=16,
                  fixture_positive_count=4, fixture_rejection_count=12,
                  complete_fixture_controls=fixture_rows, explicit_source_dictionary_fixtures=True,
                  actual_native=False, actual_Torch=False, actual_HIA_compiler=False,
                  Runtime_constructed=False, Owner_constructed=False, numerical_qualification_claimed=False)
    path = output / "adapter-binding-controls.json"
    fact = write(path, report)
    saved, again = whole(path, fact["identity"], SOURCE_REPORT_LIMIT)
    need(again == fact and saved == encode(report) and encode(decode(saved)) == saved,
         "complete real-file source controls retained and reread")
    return dict(file=fact, adapter_controls=21, fixture_controls=16,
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
        need(value["schema"] == "heptatorch.scalar-index-owner-repair.public-source-controls.v1"
             and value["status"] == "PASS_SOURCE_IMPORT_CONTROLS_ONLY"
             and value["actual_CPython"] is True and value["primary_present"] is False
             and value["complete_fixture_identity"] == wanted(FIXED["canonical_source_fixture"])
             and value["complete_source_inputs"] == expected
             and value["complete_unique_input_paths"] == len(expected) == 552
             and {item["source"]["path"]: wanted(item["source"]) for item in value["complete_compiled_inputs"]} ==
                 {name: pin for name, pin in expected.items() if name.endswith(".py")}
             and len(value["complete_compiled_inputs"]) == 215
             and value["all_programs_fully_compiled"] is True
             and value["source_rejection_control_count"] == len(value["complete_negative_controls"]) == 13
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
             and terminal["schema"] == "heptatorch.scalar-index-owner-repair.terminal-provenance-source-controls.v1"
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
             "each original SOURCE producer directory is fresh before all seven processes")
    need(len(args.self_sha256) == 64 and all(c in "0123456789abcdef" for c in args.self_sha256),
         "complete caller-bound source checker SHA256")
    report = dict(schema="heptatorch.scalar-index-owner-repair.seven-collector-source.v1",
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
        checkpoint = dict(schema="heptatorch.scalar-index-owner-repair.collector-source-replay.v1",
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
        report["actual_SOURCE_processes"] = 7
        report["original_boundary_controls_by_collector"] = {label: 32 for label in COLLECTOR_ORDER}
        report["original_method_SOURCE_controls"] = dict(core_mean_Prepared=13, core_typed=26, public_mean_Prepared=13,
                                                          public_mean_imports=5, f32_sum=23, f32_mean=49, arg=46)
        report["actual_original_supervisor_smoke_processes"] = 6
        report["canonical_public_SOURCE_counts"] = dict(files=552, compiled=215, imports=5,
                                                        classes=44, refusals=13, component_mutations=5,
                                                        scalar_behavior=75, terminal_provenance=14)
        report["originalF32_three_domain_refusals_claimed_passed"] = False
        report["numeric_Runtime_or_Tensor_constructed"] = False
        report["status"] = "PASS_ACTUAL_OWNER_SUCCESSOR_SEVEN_COLLECTOR_SOURCE_ONLY"
    except BaseException as error:
        primary = error
        report["status"] = "FAIL_OWNER_SUCCESSOR_SEVEN_COLLECTOR_SOURCE"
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
            report["status"] = "FAIL_OWNER_SUCCESSOR_SEVEN_COLLECTOR_SOURCE"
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
                          actual_SOURCE_processes=7, compiled_Python=len(report["compiled_python"]),
                          serialization_total_controls=report["serialization_total_controls"],
                          original_boundary_controls_by_collector=report["original_boundary_controls_by_collector"],
                          original_method_SOURCE_controls=report["original_method_SOURCE_controls"]),
                     sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
