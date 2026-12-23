#!/usr/bin/env python3
"""Run exact common Owner-successor source admission before any compiler or native process."""
import argparse
import copy
import hashlib
import json
import os
from pathlib import Path
import stat
import sys
import traceback
import types

FIXED = json.loads("{\"fixture\":{\"path\":\"continuation/public_tensor_logical_reductions_v1/tracked-owner-common-v1/common/fixture-input.json\",\"blob_sha\":\"64d06245b0631e65261186798d712f3e088920f3\",\"bytes\":288300,\"sha256\":\"4c3beecbb3b404d9e6c2059e6e7a021d54e274aab9262c0938c5726192e1caf5\"},\"prepare_proof\":{\"path\":\"continuation/public_tensor_logical_reductions_v1/tracked-owner-common-v1/common/prepare-derivation.json\",\"blob_sha\":\"997bcd43e58dfede6a064e97bdad98e1ae30f73e\",\"bytes\":7688,\"sha256\":\"302a1adb554ddfca8da0d1a5bca5eed6385485da3c6e90d439680f2dcc780fbf\"},\"build_proof\":{\"path\":\"continuation/public_tensor_logical_reductions_v1/tracked-owner-common-v1/common/build-derivation.json\",\"blob_sha\":\"4da42957908ed569b38b7d80786bc37bc02befd1\",\"bytes\":11780,\"sha256\":\"52eba7b06aa2bc7a1df013671d9cd250a4dce871b5469dd58e747f969384a0e0\"},\"gate_proof\":{\"path\":\"continuation/public_tensor_logical_reductions_v1/tracked-owner-common-v1/common/gate-derivation.json\",\"blob_sha\":\"ab9e1efcda24cf29c390221c99919031f796a81d\",\"bytes\":10414,\"sha256\":\"0008f8b187a905ca3446395f7133c66635f257e6e9bdaee0b451c1d2e3d1ccf3\"},\"fixture_proof\":{\"path\":\"continuation/public_tensor_logical_reductions_v1/tracked-owner-common-v1/common/fixture-derivation.json\",\"blob_sha\":\"e19fcd5278208d52bb1c5f8d6115452dbb141ab3\",\"bytes\":136795,\"sha256\":\"6da019e56a5a35348db977eba30c2e94e59c9cf0cd30357076bf66774bede999\"},\"portable_proof\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/tracked-metadata-owner-preservation-v1/portable-identity-derivation.json\",\"blob_sha\":\"1cb4315eef2c876ae4ce5434a0a103058bf80c88\",\"bytes\":5323,\"sha256\":\"625c01dbfbd36267ad70a8a26d8c3ef636e891d5f6aeb0496a4d83e1a7cb7496\"},\"probe_composer_proof\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/probe-composer-derivation.json\",\"blob_sha\":\"7f9464659e1e8d7bda2acf2991952666aaa056ef\",\"bytes\":3081,\"sha256\":\"a3f34151383d85a77e38ca2038c846a38f2319ceaff84ca1a15cf59d23350fd8\"},\"source_admission_proof\":{\"path\":\"continuation/public_tensor_logical_reductions_v1/tracked-owner-common-v1/common/source-admission-derivation.json\",\"blob_sha\":\"56871e8365a3be810a88e84291e73c90a515bb73\",\"bytes\":51212,\"sha256\":\"69a5c5e6cae49fe56bfbf5c64e3cae183af0b147426c16913bb1106909112e93\"},\"construction_proof\":{\"path\":\"continuation/public_tensor_logical_reductions_v1/tracked-owner-common-v1/common/construction-derivation.json\",\"blob_sha\":\"3604c636ef477cc8c6224b7cbd32a3ac63c60bf8\",\"bytes\":12407,\"sha256\":\"ed6145fedf01e413ce308ddcd758a844288df986586795c6cf627fa821bb80ce\"},\"source_admission_input_proof\":{\"path\":\"continuation/public_tensor_logical_reductions_v1/tracked-owner-common-v1/common/source-admission-input-derivation.json\",\"blob_sha\":\"71ee8bfeeedb05ee8dc7267f556fa7acda8f5a60\",\"bytes\":14483,\"sha256\":\"4d8ae4bb731aac3c44e5e62ecb7b0cf6b0af360b494f63fbd398acb2ff95cf1e\"},\"parent_pipeline_program\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/common/pipeline_source_controls.py\",\"blob_sha\":\"4f85199528adadbac7c5083d358cfa582ae2fba7\",\"bytes\":46541,\"sha256\":\"b801acda53a61d7cec5a2f975248f358a7c5625e3121931015eace345707da05\"},\"c7_predecessor\":{\"commit\":\"1d5fe93acf983924041d0cec6d8dfc7f30d3be63\",\"tree\":\"7cb64d6fc0a1c702ca90f8521786d9d92880ac6e\",\"common_fixture\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/fixture-input.json\",\"blob_sha\":\"3acfe5f004f2d4892a2b99f61b906941a63a6d90\",\"bytes\":145292,\"sha256\":\"ca9ceac827aa95138d33cc772bad6e7e91d3aba4192ce3384798dca13ac83f36\"},\"common_READY\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/READY-common-bindings.json\",\"blob_sha\":\"bb0994eee95039051456a832e22c4b3c59509081\",\"bytes\":122435,\"sha256\":\"83b6fee7c242e0a8e93ba22e4c5479b4d6eeacc4da2ed520b3870f8be1c8f61e\"},\"source_admission\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/source_admission.py\",\"blob_sha\":\"b8f27c37bec7600e9b8818d6231b1ab0879cce50\",\"bytes\":10681,\"sha256\":\"b3fe6ee3724b3d9b5c60d1ce1adc8f144ddf312882e6c5cc5d0f89c1d7941d1d\"},\"source_admission_input\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/source-admission-input.json\",\"blob_sha\":\"d16182f93599d6972fe02f96e0e5bdff366b1e22\",\"bytes\":2804,\"sha256\":\"47c60ee274ce0a303990550c32f553f284c1b56c31883c7cfdd30fde46eaad66\"},\"public_canonical_fixture\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/public/fixture-input.json\",\"blob_sha\":\"da99949c66272f7275b08eded74960154c2d172e\",\"bytes\":238643,\"sha256\":\"49d0a2825f9d34a4188e0e0e9332c95bedba278bf9c60b6ca1b9a89b560d0f13\"},\"public_Runtime\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/public/candidate-tensors.py\",\"blob_sha\":\"d61df06c0e55bb88dccfaeac6895d6ece686657c\",\"bytes\":151023,\"sha256\":\"656d4de387237c5819cf3afe8357ca696c05ce8fad4653d58d084c426b96aea0\"},\"public_qualifier\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/public/candidate_admission.py\",\"blob_sha\":\"fc2fe05767085abb0f715cef3af826644d7df6ff\",\"bytes\":55716,\"sha256\":\"77cd1555f5d1c5fd94c7d6c4eb906f34b72a5eb992f1e8509c46081429cd86bc\"},\"public_verifier\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/public/package_verifier.py\",\"blob_sha\":\"31f06d7c4faf36f966fb3b1811895607fdb14050\",\"bytes\":89658,\"sha256\":\"d042b0b0222cbf43abac5cdfa8e8e9661bb35e9877ac5a1b296189364324af00\"},\"public_profile_contract\":{\"filename\":\"profiles/public4019-scalar-owner-repair-runtime.json\",\"schema\":\"heptatorch.scalar-index-owner-repair.public-isolated-runtime-profile.v1\",\"status\":\"ACTUAL_CANDIDATE_BUILD_ONLY_PENDING_THIS_PUBLIC_SUITE\",\"qualifier_filename\":\"_public4019_scalar_owner_repair_qualifier.py\",\"verifier_filename\":\"_public4019_scalar_owner_repair_verifier.py\",\"strict_native_union_source\":{\"blob_sha\":\"71227ddd093529ef2ff642cb6550646218dc04dc\",\"bytes\":13396449,\"sha256\":\"14e1d1975333f9586a18204b1ee163d6c0ea9118dc1e79870c718f92b9a2e897\"},\"old_profile_fallback\":false,\"Runtime_loading_mode\":\"complete current integer-axis4019 and exact Owner successor admission with all eleven prior source routes and unchanged current public methods\",\"activation_in_this_SOURCE_batch\":false}},\"seven_family_binding\":{\"READY\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/native-activation-v1/READY-active-seven-native.json\",\"blob_sha\":\"1d7fd75ccbe108cc1d7abfa48ee3ad4008669cdb\",\"bytes\":13567,\"sha256\":\"42308921f42544352ed9ac311304b77d5115aa034ec75e483d766859187085d5\"},\"launcher\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/native/run_seven_collectors.sh\",\"blob_sha\":\"52b6abb10feb3c49f5177dbf30b033561e193641\",\"bytes\":28798,\"sha256\":\"c852c0c85f31703026166f0039405218ae3b72818e5e5c2481ef5abd73579b27\"},\"outer_inputs\":[{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/native/core-collector-supervision-input.json\",\"blob_sha\":\"86d0bcb1ad27f1bca8e990dafeb82ec5a890d490\",\"bytes\":2868,\"sha256\":\"411091f64299bf02d0caad1dcda64e09236264a66feb39d791f5c56fb89f67d1\"},{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/native/public-collector-supervision-input.json\",\"blob_sha\":\"cfe39f48e36eeb3755b991663cb0ad6e02cdbac7\",\"bytes\":3292,\"sha256\":\"8e20e68868f90596fd9bd923d4827ad37dd7d377602fddcdcd29215ee611bc0b\"},{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/native/reductions-collector-supervision-input.json\",\"blob_sha\":\"3a7f1b2d3d462eb6a0b0e45f588c7af08d2e7b24\",\"bytes\":3437,\"sha256\":\"bc5d525d56643b21c4244b85e322b181d3ba8330289707e0ed335414b831791e\"}],\"complete_original_collectors\":[{\"key\":\"union_mean\",\"driver\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/core/run_mean_suite.py\",\"blob_sha\":\"71e5ec6b0334024ffb75978ae114d90430a04937\",\"bytes\":90900,\"sha256\":\"e562a43e9ef6f170b2b6a8b6f98ef13819643b86c3a30edc07e87a46135db634\"},\"fixture\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/core/mean-fixture-input.json\",\"blob_sha\":\"5c9767edd7b122367a72d648af4b2302471b24ab\",\"bytes\":162179,\"sha256\":\"d09892f843cd548812c290aab34e0aba66872562b9b5a53ebdf71778db8733c3\"},\"fixture_argument\":\"--fixture-sha256\",\"fixture_path_argument\":null,\"outer_input\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/native/core-collector-supervision-input.json\",\"blob_sha\":\"86d0bcb1ad27f1bca8e990dafeb82ec5a890d490\",\"bytes\":2868,\"sha256\":\"411091f64299bf02d0caad1dcda64e09236264a66feb39d791f5c56fb89f67d1\"}},{\"key\":\"union_typed\",\"driver\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/core/run_typed_suite.py\",\"blob_sha\":\"1259d0300e929b014f5de8a91672a73cc176de97\",\"bytes\":74802,\"sha256\":\"aaa241b03a8ae6e7b679e5d03ab0583dffeb766aa9696b2bda4c11efd1b35dd0\"},\"fixture\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/core/typed-fixture-input.json\",\"blob_sha\":\"aa96387597bc899af98d3edfb467b60bac12d7f7\",\"bytes\":160095,\"sha256\":\"9702c8b1f6ac1fb35087728e13790a1bd8e50ec79887528678b9edcb924025c9\"},\"fixture_argument\":\"--fixture-sha256\",\"fixture_path_argument\":null,\"outer_input\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/native/core-collector-supervision-input.json\",\"blob_sha\":\"86d0bcb1ad27f1bca8e990dafeb82ec5a890d490\",\"bytes\":2868,\"sha256\":\"411091f64299bf02d0caad1dcda64e09236264a66feb39d791f5c56fb89f67d1\"}},{\"key\":\"f64_mean_order_union_public_mean\",\"driver\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/numeric/run_public_mean.py\",\"blob_sha\":\"de44066f4e54edc030601395689d42d3c856fbbe\",\"bytes\":110843,\"sha256\":\"eab678f0428ecb13d562fea6bd8f48b2003e6d9003ac23ca3f3abcb4e75c2893\"},\"fixture\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/numeric/mean-fixture-input.json\",\"blob_sha\":\"b0f38644ff0743778416c3e602992db72df5c59e\",\"bytes\":207872,\"sha256\":\"0011486db7965e4d7268d757315f18421afe257630346bbd0167ab6bb0480e5b\"},\"fixture_argument\":\"--fixture-sha256\",\"fixture_path_argument\":null,\"outer_input\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/native/public-collector-supervision-input.json\",\"blob_sha\":\"cfe39f48e36eeb3755b991663cb0ad6e02cdbac7\",\"bytes\":3292,\"sha256\":\"8e20e68868f90596fd9bd923d4827ad37dd7d377602fddcdcd29215ee611bc0b\"}},{\"key\":\"f64_mean_order_union_public_interfaces\",\"driver\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/numeric/run_public_interfaces.py\",\"blob_sha\":\"6d3790ad43258639309d6b5e10296fb98076567e\",\"bytes\":100209,\"sha256\":\"945e387ec1bd82e8ca908ed39bad07d00a6e1eea40bddeda5ece2d59bf61d14f\"},\"fixture\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/numeric/interfaces-fixture-input.json\",\"blob_sha\":\"c598a608f7537e47ae4dc6a1085a3dff8cb992bd\",\"bytes\":193907,\"sha256\":\"84d5be453bd6716f901566ec9b68d8a523953edc63db72a91dc33cb5cea1f25f\"},\"fixture_argument\":\"--fixture-sha256\",\"fixture_path_argument\":null,\"outer_input\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/native/public-collector-supervision-input.json\",\"blob_sha\":\"cfe39f48e36eeb3755b991663cb0ad6e02cdbac7\",\"bytes\":3292,\"sha256\":\"8e20e68868f90596fd9bd923d4827ad37dd7d377602fddcdcd29215ee611bc0b\"}},{\"key\":\"public4019_f32_mean100\",\"driver\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/numeric/run_f32_mean100.py\",\"blob_sha\":\"adde2db01799747361f2d52fe64b1b10c27dbf11\",\"bytes\":80076,\"sha256\":\"537e43db273f3cf2249f858132324638bbad8d563cfca4bbf3b5b8b75c606418\"},\"fixture\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/numeric/f32-mean-fixture-input.json\",\"blob_sha\":\"68c9fc24d8badd2fab4fdf67cefd56812a66372f\",\"bytes\":198021,\"sha256\":\"716ffadaeef11d771c2ce094360a6224a8c73e7e7c4049839d1050f10f412dfc\"},\"fixture_argument\":\"--fixture-sha256\",\"fixture_path_argument\":null,\"outer_input\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/native/reductions-collector-supervision-input.json\",\"blob_sha\":\"3a7f1b2d3d462eb6a0b0e45f588c7af08d2e7b24\",\"bytes\":3437,\"sha256\":\"bc5d525d56643b21c4244b85e322b181d3ba8330289707e0ed335414b831791e\"}},{\"key\":\"public4019_arg164_scalar29\",\"driver\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/numeric/run_arg164_scalar29.py\",\"blob_sha\":\"42526356b5e1defd7314da523133e0c5ee138720\",\"bytes\":84110,\"sha256\":\"f8d6230d321253c16ab5827cd8a22f25d5f20ba3c2c39415d241638c3b47c61e\"},\"fixture\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/numeric/arg-fixture-input.json\",\"blob_sha\":\"90d36ad9214ac81549dcc21109843046e7cdd23f\",\"bytes\":197640,\"sha256\":\"a1c8a05396f4cf44ff2b6f72cb633a8353d35178f80db9b333a456584694f36d\"},\"fixture_argument\":\"--fixture-sha256\",\"fixture_path_argument\":null,\"outer_input\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/native/reductions-collector-supervision-input.json\",\"blob_sha\":\"3a7f1b2d3d462eb6a0b0e45f588c7af08d2e7b24\",\"bytes\":3437,\"sha256\":\"bc5d525d56643b21c4244b85e322b181d3ba8330289707e0ed335414b831791e\"}}],\"complete_original_case_plan_adapter_pins\":[{\"path\":\"continuation/f64_mean_ad_v1/native-qualification-v1/case-plan.json\",\"blob_sha\":\"25672e1bf7ee984e5742c304b9314332e6d68452\",\"bytes\":50520,\"sha256\":\"df054336062175aa30fdd3ee8df7a6c855a9cc9c1bb403a190bfc38337ea1033\"},{\"path\":\"tools/public_tensor_training_f64_mse_reductions_v1/package/heptatorch/profiles/training-source-spec.json\",\"blob_sha\":\"01feed809f78099c72bc3e1a2440ce8825f97936\",\"bytes\":28872,\"sha256\":\"1537fb181e09f0f3b95321210f56a342826367039fcc2e4fd169cb55dbe27dbe\"},{\"path\":\"tools/public_tensor_training_f64_mse_reductions_v1/contract.json\",\"blob_sha\":\"efb834fdccb5c1a2dc2b74e6a41fba536025bbe6\",\"bytes\":123710,\"sha256\":\"ac0e20b5a0ccef148c5018ac92c6f265e4f21dc6a979c5a46826c5aba985df83\"},{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/adapters/core_mean_native_adapter.py\",\"blob_sha\":\"cbe8adbf834b50c460b95320268c0abf717192d2\",\"bytes\":20246,\"sha256\":\"414b94bb551dbb20b0084626060429ac8a13dc2b9bd54df328688e19e449d3e9\"},{\"path\":\"continuation/f64_mean_ad_v1/native-qualification-v1/suite.py\",\"blob_sha\":\"a6328cca962eea610459cc7da4adf4f5d5d81a62\",\"bytes\":47754,\"sha256\":\"5266e8357b545790aec1e26d8e7de3ea4b35a5ed4af0d6754295900cb99c2fca\"},{\"path\":\"continuation/f64_mean_ad_v1/native-qualification-v1/api_extension.py\",\"blob_sha\":\"e4d981133a242f05e1df0fa2af41f76d4ec5a82c\",\"bytes\":1716,\"sha256\":\"7affc0c1b4c2d2d35ff8e7d5ad16158421487589e9cc75642f00048dcde7d3dd\"},{\"path\":\"continuation/typed_permute_noad_v1/native-qualification-v1/actual-plan.json\",\"blob_sha\":\"7c78876be41c0f9be3addcc0ebeb4dbb629452d1\",\"bytes\":142467,\"sha256\":\"8da2e0dbde58e834e086f8ad6f6c6ca47b70b336daeb7c6a0cc707e2bd9df10f\"},{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/adapters/core_typed_native_adapter.py\",\"blob_sha\":\"2575a861b876ce4b6f2e794e716a36f9bf0945f2\",\"bytes\":20228,\"sha256\":\"f8edd29b03a7e50c29d6ca0e30b0f0023136fc5da4ffd651ef6094626e9adfb5\"},{\"path\":\"continuation/typed_permute_noad_v1/native-qualification-v1/actual_suite.py\",\"blob_sha\":\"8684405b1b38638dc2acc1e7d7df621bafbe03fa\",\"bytes\":26283,\"sha256\":\"54c6c07748de831d38d6ece9209e57ceaafbefa4e6cc3f75eb2c99b48fca918f\"},{\"path\":\"continuation/f64_mean_ad_v1/public-api-v1/public-entry-plan.json\",\"blob_sha\":\"0239e9abc9f881c08c912750fd4184d11133e42f\",\"bytes\":7408,\"sha256\":\"b1b40e78e879b83bba527cc5244fe477f41eee449a8a3e68877843396c5e5127\"},{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/adapters/public_mean_native_adapter.py\",\"blob_sha\":\"a4dce1933e0402a28e979225665fdc6a062e5b29\",\"bytes\":20246,\"sha256\":\"fcf3c6a35a8a93b7c0cb5a565437bfde2e3e6e6eb2c19a4ff203fcbf8b85d84c\"},{\"path\":\"continuation/f64_mean_ad_v1/public-api-v1/public_api_extension.py\",\"blob_sha\":\"56d2c46d19b2668d4f110f25f1cf161fcbd5f80b\",\"bytes\":1828,\"sha256\":\"fd7445a51b3e790e4702edbbc98b1935083dad158c729bc5d4852e208ce5859d\"},{\"path\":\"continuation/f64_mean_ad_v1/public-api-v1/public_suite.py\",\"blob_sha\":\"9c058d0cbab01022a78bfe49ce3e295ab3172ca0\",\"bytes\":12332,\"sha256\":\"a861d19054c2b408cb72073f25452531342d246b15a162793f074b0c2492bb47\"},{\"path\":\"continuation/tensor_public_interfaces_v1/r11-combined-v1/cases.json\",\"blob_sha\":\"a0bf98aeb83550f200993e0ec77015db7bbd3929\",\"bytes\":17905,\"sha256\":\"69d64cf4321a560ae004b82cfb6526d74e42c2c95a8722c979a522ad39819725\"},{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/adapters/public_interfaces_native_adapter.py\",\"blob_sha\":\"6bb480311fa84f87d924c5e4c3fc135e465fd5e8\",\"bytes\":20225,\"sha256\":\"bd96aac4401940a0ef434c2f3b74adfed57523e5f0cfb56aab38a848212c6fb6\"},{\"path\":\"continuation/tensor_public_interfaces_v1/r11-combined-v1/suite.py\",\"blob_sha\":\"8934f3568ec882558eeb421e92c3615e183021bd\",\"bytes\":14126,\"sha256\":\"d1d97d78c631009223b1966286c365e63d24602c062d61f290020c0588b3c4fa\"},{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/frontend-v1/f32_mean100_versioned_plan.json\",\"blob_sha\":\"a98e42c653ba983635b25da28a80faedf5a8031e\",\"bytes\":76256,\"sha256\":\"3328a3b83ded65fdf9a1a58e348ef555f3e2794ce214780172a91d3afa8c8365\"},{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/adapters/f32_mean100_native_adapter.py\",\"blob_sha\":\"b1bdf95d616db8d3642828f0e22a801bbe94ca1f\",\"bytes\":20223,\"sha256\":\"e9d3bdeb58f75d323e319d64c79534936d402c26b1fb55c0ceefd8ca4f27d8ff\"},{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/frontend-v1/f32_mean100_versioned_suite.py\",\"blob_sha\":\"de0a8bcd8aafbc17b76956ff548240e06f45db16\",\"bytes\":26945,\"sha256\":\"224b6182e9fec209b7728b5e093f2262c0be8e33160dfdf6fc0f9d53d6ae9025\"},{\"path\":\"continuation/public_tensor_arg_reduce_v1/native-qualification-v1/actual-plan.json\",\"blob_sha\":\"e6427b75a4e8769c7ff49825b47f002ac9389213\",\"bytes\":84916,\"sha256\":\"4b48b29e5a85c9704db941b4e39453b49ef96c5ca6e0b81a015f934fb0fe4a03\"},{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/adapters/arg164_native_adapter.py\",\"blob_sha\":\"40d7f9900731536419405c19cb1ab384784eddbb\",\"bytes\":20224,\"sha256\":\"9df8e1165bb8fddbdd4e1ad4f88b9ff68278965de4cf405a88d485ba6d0ccc5b\"},{\"path\":\"continuation/public_tensor_arg_reduce_v1/native-qualification-v1/actual_suite.py\",\"blob_sha\":\"4c4dd0a17ee27f3f19420ddf1da594cf7b3cc9c8\",\"bytes\":23026,\"sha256\":\"46db9fe44385c09eae9e08e019e80cb0456200adcbce932571ad08f7511e7d20\"},{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/adapters/scalar_index29_native_adapter.py\",\"blob_sha\":\"c2627ddd62f7370c384ef5438572edc95aab08ed\",\"bytes\":20224,\"sha256\":\"82c0ef82c9851e1fb3d915e06e7759a54b69e5b0c7b893cfbacd309f85e93eca\"}],\"numeric_scope\":{\"collector_invocations\":7,\"finite_suite_families\":7,\"native_processes\":14,\"reference_processes\":7,\"strict_comparisons\":1320,\"native_controls\":180,\"empty_Owner_proofs\":74,\"shared_cold_builds\":2,\"compiled_units_per_cold\":64,\"build_processes\":130,\"original_probe_preparations\":2,\"case_or_comparator_changes\":false,\"owner_assertions_weakened\":false},\"public_mean_call_forms\":[\"tensor\",\"functional\"],\"scalar29_inside_original_arg_Runtime\":true,\"all_original_child_seconds\":600,\"outer_limits\":{\"execution_seconds\":3600,\"cleanup_seconds\":30,\"seal_seconds\":60},\"actual_current_drivers_are_predecessor_ancestry_only\":true,\"new_runtime_and_collectors_not_admitted_by_this_common_source_package\":true},\"logical_source_program\":{\"path\":\"continuation/public_tensor_logical_reductions_v1/tracked-owner-composition-v1/source_controls.py\",\"blob_sha\":\"06a9da4686db49517d9ce571e3a87d8b4a034703\",\"bytes\":62605,\"sha256\":\"012d254ab23d7edfe3d77daa7fb6d0e8cd4bd8da4019ca469c3942d0dab0a2b5\"},\"logical_source_input\":{\"path\":\"continuation/public_tensor_logical_reductions_v1/tracked-owner-composition-v1/fixture-input.json\",\"blob_sha\":\"10d117754c3c9583f2f5e95ee9b36ba9e80c5d44\",\"bytes\":219192,\"sha256\":\"96b344ad817912df54e6f34726078694eddf6da81f9301e980086007a9953d57\"},\"tracked_source_input\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/tracked-metadata-owner-preservation-v1/source-input.json\",\"blob_sha\":\"df7cf8eca15cf682360f3ff5b2a7a6ae1a345935\",\"bytes\":66185,\"sha256\":\"275eb341aa7a01b42a7397c2b01458a974ed67947c759e9d0e4de157bf38f8cf\"},\"logical_finite_READY\":{\"path\":\"continuation/public_tensor_logical_reductions_v1/native-qualification-v1/READY-source-first.json\",\"blob_sha\":\"f58a6b0771f7ad73c1e26e34117666d42f4cdaf5\",\"bytes\":64002,\"sha256\":\"de71e530a1a704029cec2795cd7d83b53056b356dc44c08ada75419091b4cc54\"},\"logical_finite_binding\":{\"path\":\"continuation/public_tensor_logical_reductions_v1/native-qualification-v1/binding_contract.py\",\"blob_sha\":\"d95d64ea43e8a04eb3193202f43403d5cafb60e0\",\"bytes\":6107,\"sha256\":\"885603fa5317977515d4c2d2370803b67af5c3f60e47c53061ad2f98116da49b\"},\"held_reason\":\"HELD: tracked Owner common preparation and native build require reviewed activation bound to complete current SOURCE gates; Runtime admission and numerical qualification remain separate\",\"prior_logical_SOURCE_gate\":{\"path\":\"continuation/actual_collector_terminal_recovery_v1/logical-tracked-report-json-repair-source/3223a65c25a477a7e7369b398bdb614fba6d974b/actual-source-gate.json\",\"blob_sha\":\"f8492dd79749d865d8e99d9b5c4a4cb7c4520b91\",\"bytes\":1876,\"sha256\":\"a5d0d85247693562d5a88e3029f207624621ab102e7df3802dbc7cbc39fd5c0b\"}}")
PREFIX = "continuation/public_tensor_logical_reductions_v1/tracked-owner-common-v1/common/"
PIN_FIELDS = ("path", "blob_sha", "bytes", "sha256")


def need(ok, label):
    if not ok:
        raise ValueError(label)


def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def wanted(pin):
    return {key: pin[key] for key in ("blob_sha", "bytes", "sha256")}


def decode(raw):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            need(key not in result, "unique complete JSON field")
            result[key] = value
        return result
    return json.loads(raw, object_pairs_hook=unique,
                      parse_constant=lambda value: (_ for _ in ()).throw(ValueError(value)))


def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def physical(path, maximum):
    path = Path(path).absolute()
    need(path.resolve(strict=True) == path and path.is_file() and not path.is_symlink(),
         "canonical complete regular source file")
    with path.open("rb") as stream:
        before = os.fstat(stream.fileno())
        need(stat.S_ISREG(before.st_mode) and 0 <= before.st_size <= maximum,
             "bounded whole physical source file")
        raw = stream.read(maximum + 1)
        need(stream.read(1) == b"" and len(raw) == before.st_size, "complete source file EOF")
        after = os.fstat(stream.fileno())
    fields = ("st_dev", "st_ino", "st_size", "st_mtime_ns", "st_ctime_ns")
    need(all(getattr(before, key) == getattr(after, key) for key in fields),
         "physical source file unchanged during whole read")
    return raw, dict(path=str(path), identity=identity(raw),
                     physical={key: getattr(after, key) for key in fields})


def replay(before, after, edits):
    raw = before
    for edit in edits:
        left, right = edit["before"].encode(), edit["after"].encode()
        at = edit["offset_in_current_before_bytes"]
        need(type(at) is int and at >= 0 and raw[at:at + len(left)] == left
             and raw.count(left) == 1, "complete unique forward literal")
        raw = raw[:at] + right + raw[at + len(left):]
    need(raw == after, "entire forward program endpoint")
    for edit in reversed(edits):
        left, right = edit["before"].encode(), edit["after"].encode()
        at = edit["offset_in_current_after_bytes"]
        need(type(at) is int and at >= 0 and raw[at:at + len(right)] == right,
             "complete inverse literal")
        raw = raw[:at] + left + raw[at + len(right):]
    need(raw == before, "entire inverse original endpoint")



def verify_predecessor_families(fixture, read):
    predecessor = fixture["c7_executed_predecessor"]
    binding = fixture["original_seven_family_binding"]
    need(predecessor == FIXED["c7_predecessor"]
         and binding == FIXED["seven_family_binding"],
         "exact executed c7 Runtime/build and all original seven-family bindings")
    common = decode(read(predecessor["common_fixture"]))
    canonical = decode(read(predecessor["public_canonical_fixture"]))
    need(common["schema"] == "heptatorch.scalar-index-owner-repair.native-fixture-input.v1"
         and common["owner_repair_contract"]["candidate_owner"]
             == fixture["owner_repair_contract"]["exact_c7_predecessor_owner"]
         and canonical["programs"]["runtime_candidate"] == predecessor["public_Runtime"]
         and canonical["programs"]["qualifier"] == predecessor["public_qualifier"]
         and canonical["programs"]["package_verifier"] == predecessor["public_verifier"]
         and canonical["profile_contract"] == predecessor["public_profile_contract"],
         "whole original c7 canonical Runtime and strict single-profile source endpoints")
    for role in ("public_Runtime", "public_qualifier", "public_verifier", "common_READY",
                 "source_admission", "source_admission_input"):
        read(predecessor[role])
    ready = decode(read(binding["READY"]))
    need(binding["numeric_scope"] == ready["numeric_scope"]
         and binding["numeric_scope"] == dict(
             collector_invocations=7, finite_suite_families=7, native_processes=14,
             reference_processes=7, strict_comparisons=1320, native_controls=180,
             empty_Owner_proofs=74, shared_cold_builds=2, compiled_units_per_cold=64,
             build_processes=130, original_probe_preparations=2,
             case_or_comparator_changes=False, owner_assertions_weakened=False)
         and binding["public_mean_call_forms"] == ["tensor", "functional"]
         and binding["scalar29_inside_original_arg_Runtime"] is True
         and binding["all_original_child_seconds"] == 600
         and binding["outer_limits"] == dict(execution_seconds=3600,cleanup_seconds=30,seal_seconds=60)
         and binding["actual_current_drivers_are_predecessor_ancestry_only"] is True
         and binding["new_runtime_and_collectors_not_admitted_by_this_common_source_package"] is True,
         "unaltered seven-call source scope without transferring predecessor numerical qualification")
    read(binding["launcher"])
    collected = []
    for pin in binding["outer_inputs"]:
        outer = decode(read(pin))
        need(outer["limits"] == binding["outer_limits"], "complete original bounded outer budgets")
        read(outer["wrapper"])
        read(outer["original_process"])
        for row in outer["collectors"]:
            collected.append(dict(row, outer_input=pin))
    need(collected == binding["complete_original_collectors"] and len(collected) == 6,
         "six whole original drivers retain seven invocations and the separate scalar family")
    expected = ((71,14),(70,15),(75,24),(76,2),(100,4),(164,4))
    rows = []
    for index, row in enumerate(collected):
        original = decode(read(row["fixture"]))
        read(row["driver"])
        need(original["programs"]["driver"] == row["driver"]
             and original["build_fixture"] == predecessor["common_fixture"]
             and original["owner_source"] == common["owner_repair_contract"]["candidate_owner"]
             and original["owner_component"] == common["owner_component"]
             and original["complete_unit_inputs"] == common["complete_unit_inputs"]
             and original["per_child_timeout_seconds"] == 600
             and (original["paired_cases"], original["native_only_controls"]) == expected[index],
             "every original complete suite/driver/c7 build/Owner binding and600-second child budget")
        if index == 2:
            need(original["call_forms"] == ["tensor", "functional"],
                 "both entire original F64 public call forms remain separate")
        if index == 5:
            scalar = original["scalar_index"]
            need(scalar["paired_cases"] == 29 and scalar["native_controls"] == 3
                 and scalar["empty_Owner_proofs"] == 4
                 and scalar["original_164_suite_replaced"] is False
                 and scalar["original_164_comparator_replaced"] is False
                 and scalar["same_admitted_Runtime_required"] is True
                 and scalar["separate_native_readback_after_same_Runtime_close"] is True,
                 "original164 plus the unchanged29 hook and independent Owner scopes")
        rows.append(dict(key=row["key"],driver=row["driver"],fixture=row["fixture"],
                         original_pairs=original["paired_cases"],
                         original_controls=original["native_only_controls"],
                         child_seconds=original["per_child_timeout_seconds"]))
    for pin in binding["complete_original_case_plan_adapter_pins"]:
        read(pin)
    return dict(status="PASS_COMPLETE_PREDECESSOR_SEVEN_FAMILY_SOURCE_BINDING_ONLY",
                executed_predecessor=predecessor,complete_original_collectors=rows,
                numeric_scope=binding["numeric_scope"],actual_native=False,actual_Torch=False,
                new_Runtime_or_suite_admitted=False,old_failure_reclassified=False)


def verify_preserved_logical_plans(fixture, read):
    fixed = fixture["original_logical_finite"]
    ready = decode(read(FIXED["logical_finite_READY"]))
    need(fixed["READY"] == FIXED["logical_finite_READY"]
         and fixed["complete_plans"] == ready["complete_plans"]
         and fixed["numeric_scope"] == ready["numeric_scope"]
         and fixed["current_source_candidate_does_not_activate_original_fixtures"] is True
         and fixed["all_original_whole_Owner_EOF_comparators_unchanged"] is True,
         "complete original logical finite population remains unchanged and HELD")
    scope = fixed["numeric_scope"]
    need(scope["numeric_collectors"] == 8
         and scope["retained_recipe_calls_per_cold"] == 768
         and scope["separately_labeled_parser_calls_per_cold"] == 72
         and scope["total_calls_per_cold"] == 840
         and scope["two_native_reference_comparisons_if_later_executed"] == 1680
         and scope["native_cold_comparisons_if_later_executed"] == 840
         and scope["native_processes_if_later_executed"] == 16
         and scope["reference_processes_if_later_executed"] == 8
         and scope["original_child_timeout_seconds"] == 600
         and scope["actual_native_calls"] == scope["actual_Torch_calls"] == 0
         and scope["native_workflow_present"] is False
         and scope["admitted_composition"] is None
         and scope["whole_public_refusal_Owner_equality_required"] is True
         and scope["tracked_refusal_cases_retained"] is True,
         "all original finite counts, strict public refusal and600-second limits are retained")
    expected_order = [operation + "/" + family for operation in ("any", "all")
                      for family in ("logical147", "public_f64_192", "half264", "public_parser")]
    need([row["key"] for row in fixed["complete_plans"]] == expected_order,
         "all eight original plans in exact original order")
    absent = ("composition", "public_source_fixture", "candidate", "component",
              "runtime_loading_component", "common_build_fixture", "build_fixture",
              "source_construction", "union_source_inputs", "complete_core_unit_inputs",
              "owner_source", "owner_component", "tracked_metadata_source", "profile_contract",
              "public_contract", "values_source", "public_binding")
    rows = []
    for declared in fixed["complete_plans"]:
        plan_raw, source_raw = read(declared["plan"]), read(declared["fixture"])
        plan, source = decode(plan_raw), decode(source_raw)
        need(plan["schema"] == "heptatorch.public-logical.finite-plan.v1"
             and plan["status"] == "HELD_PENDING_EXPLICIT_CANONICAL_PROFILE_AND_TRACKED_REFUSAL_OWNER_BINDING"
             and source["schema"] == "heptatorch.public-logical.finite-native-input.v1"
             and source["status"] == "HELD_PENDING_CANONICAL_PROFILE_AND_TRACKED_REFUSAL_BINDING"
             and source["plan"] == declared["plan"]
             and all(source[field] is None for field in absent)
             and plan["activation_profile"] is None,
             "the complete original plan and fixture keep every native activation field absent")
        need(plan["operation"] == source["operation"] == declared["operation"]
             and plan["opcode"] == source["opcode"] == declared["opcode"]
             and plan["family"] == source["family"] == declared["family"]
             and plan["call_forms"] == ["tensor", "functional"]
             and plan["public_recipe_count"] == source["original_public_recipes"] == declared["recipes"]
             and len(plan["exact_recipe_names"]) == declared["recipes"]
             and plan["paired_case_count"] == source["paired_cases_per_child"]
                 == len(plan["expected_case_names"]) == declared["calls_per_child"]
             and plan["native_reference_comparisons"] == source["native_reference_comparisons"]
                 == declared["native_reference_comparisons_if_executed"]
             and plan["native_cold_consistency_checks"] == source["native_cold_consistency_checks"]
                 == declared["native_cold_comparisons_if_executed"]
             and plan["native_empty_Owner_checks_per_child"] == source["native_empty_Owner_checks_per_child"]
                 == declared["empty_Owner_proofs_per_native_child_if_executed"]
             and plan["child_timeout_seconds"] == source["child_timeout_seconds"] == 600
             and plan["native_children"] == source["native_children"] == 2
             and plan["reference_children"] == source["reference_children"] == 1
             and plan["whole_public_refusal_owner_equality_required"] is True
             and plan["tracked_refusal_rows_may_not_be_omitted"] is True,
             "entire retained finite plan names, methods, counts, strict Owner and deadlines")
        for field in ("canonical_installation_modified", "old_image_qualification_transferred",
                      "original485_qualification_transferred", "old_ATen_qualification_transferred",
                      "full_domain_qualification", "actual_CPython", "actual_HIA_compiler",
                      "actual_native", "actual_Torch", "numerical_qualification_claimed",
                      "source_predictions_used_as_oracle"):
            need(source[field] is False, "original finite fixture cannot gain qualification: " + field)
        rows.append(dict(key=declared["key"], complete_plan=declared["plan"],
            complete_fixture=declared["fixture"], complete_plan_identity=identity(plan_raw),
            complete_fixture_identity=identity(source_raw), recipes=declared["recipes"],
            exact_recipe_names=plan["exact_recipe_names"], expected_case_names=plan["expected_case_names"],
            calls_per_child=declared["calls_per_child"], absent_native_fields=list(absent),
            actual_native=False, actual_Torch=False))
    program_rows = {row["role"]: row["after"] for row in ready["payloads"]
                    if row["role"] in ("case_contract", "binding_contract", "actual_suite",
                                       "native_adapter", "stopped_output_verifier", "driver", "emitter")}
    need(len(program_rows) == len(fixed["complete_programs"]) == 7
         and {row["role"]: row["pin"] for row in fixed["complete_programs"]} == program_rows,
         "all seven complete original finite program bodies remain the same")
    for row in fixed["complete_programs"]:
        read(row["pin"])
    need(sum(row["calls_per_child"] for row in rows) == 840,
         "all original finite calls remain represented")
    return dict(READY=FIXED["logical_finite_READY"], complete_plans=rows,
        complete_programs=fixed["complete_programs"], numeric_scope=scope,
        original_complete_text_files_read=True, original_binary_bodies_read=False,
        original_native_fixtures_modified=False, current_composition_admitted=False,
        actual_native=False, actual_Torch=False)


def verify_native_entry_guards(fixture, read, modules):
    rows = []
    for role in ("prepare", "build", "gate"):
        pin = fixture["programs"][role]
        raw = read(pin)
        namespace = {"__name__": "__main__", "__builtins__": {"RuntimeError": RuntimeError}}
        try:
            exec(compile(raw, pin["path"], "exec", dont_inherit=True, optimize=0), namespace)
        except RuntimeError as error:
            need(str(error) == FIXED["held_reason"]
                 and namespace["HELD_REASON"] == FIXED["held_reason"]
                 and not any(name in namespace for name in ("HERE", "ROOT", "NATIVE", "C", "argparse", "Path")),
                 "complete script rejects before imports, path discovery, file reads or argument parsing")
            rows.append(dict(name=role + "-script-HELD-before-imports-and-files", status="PASS",
                complete_program=pin, expected_error=str(error),
                complete_traceback="".join(traceback.format_exception(error)),
                supplied_builtin_names=["RuntimeError"], actual_native=False))
        else:
            raise ValueError("HELD script executed past its complete early guard")
    accesses = []
    class Poison:
        def __getattribute__(self, name):
            accesses.append(name)
            raise AssertionError("HELD entry inspected a resource or argument")
        def __bool__(self):
            accesses.append("bool")
            raise AssertionError("HELD entry inspected argument truth")
        def __fspath__(self):
            accesses.append("fspath")
            raise AssertionError("HELD entry inspected an argument path")
    poison = Poison()
    entries = [("prepare", "main", 0), ("build", "main", 0), ("gate", "main", 0),
               ("build", "admit_candidate", 6), ("build", "native", 6)]
    for role, name, count in entries:
        module = modules[role]
        saved = {key: module.__dict__[key] for key in
                 ("argparse", "Path", "sys", "os", "subprocess", "C", "ROOT", "HERE", "NATIVE")
                 if key in module.__dict__}
        function = module.__dict__[name]
        try:
            module.__dict__.update({key: poison for key in saved})
            try:
                function(*([poison] * count))
            except RuntimeError as error:
                need(str(error) == FIXED["held_reason"] and not accesses,
                     "the whole callable rejects before inspecting arguments or resource globals")
                rows.append(dict(name=role + "." + name + "-HELD-before-arguments-and-resources",
                    status="PASS", complete_program=fixture["programs"][role],
                    expected_error=str(error), complete_traceback="".join(traceback.format_exception(error)),
                    inspected_resource_or_argument_count=0, actual_native=False))
            else:
                raise ValueError("HELD callable entered its retained implementation")
        finally:
            module.__dict__.update(saved)
    need(len(rows) == 8 and not accesses, "all three script and five callable HELD guards")
    return rows


def run(root, input_pin, owner_report_path, logical_report_path, output):
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and __debug__,
         "actual isolated CPython3.12 execution")
    root = Path(root).resolve(strict=True)
    raw, unused = physical(root / input_pin["path"], 1 << 20)
    need(identity(raw) == wanted(input_pin), "whole pipeline-input identity")
    I = decode(raw)
    need(I["schema"] == "heptatorch.public-logical-reductions.tracked-common.pipeline-source-input.v1"
         and I["fixed"] == FIXED, "exact current tracked common SOURCE declaration")
    registry, facts, raws = {}, {}, {}
    for pin in I["files"]:
        need(type(pin) is dict and set(pin) == set(PIN_FIELDS), "exact physical registry pin")
        need(pin["path"] not in registry, "one source registry row per path")
        registry[pin["path"]] = pin
    need(len(registry) == I["complete_fixed_file_count"]
         and sum(path.endswith(".py") for path in registry) == I["complete_fixed_Python_file_count"],
         "the complete fixed source and Python populations are declared")
    def read(pin):
        need(type(pin) is dict and set(pin) == set(PIN_FIELDS)
             and registry.get(pin["path"]) == pin, "exact bound source input")
        rel = Path(pin["path"])
        need(not rel.is_absolute() and rel.as_posix() == pin["path"]
             and all(part not in (".", "..", "") for part in rel.parts), "normalized source path")
        raw, fact = physical(root / rel, 3 << 20)
        need(identity(raw) == wanted(pin), "all three complete fixed source identities")
        need(pin["path"] not in facts or facts[pin["path"]] == fact,
             "every repeated source read is physically unchanged")
        facts[pin["path"]], raws[pin["path"]] = fact, raw
        return raw
    compiled = []
    for pin in I["files"]:
        raw = read(pin)
        if pin["path"].endswith(".py"):
            compile(raw, pin["path"], "exec", dont_inherit=True, optimize=0)
            compiled.append(pin)
    need(I["program"] in I["files"] and root / I["program"]["path"] == Path(__file__).resolve(strict=True),
         "entire actual executing pipeline coordinator is declared")
    fixture_raw = read(FIXED["fixture"])
    fixture = decode(fixture_raw)
    need(fixture["schema"] == "heptatorch.public-logical-reductions.tracked-common.native-fixture-input.v1"
         and fixture["status"] == "HELD_SOURCE_ONLY_NO_REVIEWED_CURRENT_BUILD_ACTIVATION"
         and fixture["source_only"] is True and fixture["native_execution_enabled"] is False
         and fixture["logical_SOURCE_fixture"] == FIXED["logical_source_input"]
         and fixture["logical_SOURCE_program"] == FIXED["logical_source_program"]
         and fixture["held_entry_contract"]["reason"] == FIXED["held_reason"],
         "one explicit complete SOURCE-only common fixture and original closed native entry points")
    for field in ("actual_logical_composition_SOURCE_gate", "actual_tracked_common_SOURCE_gate",
                  "actual_tracked_common_build", "actual_native_admission",
                  "actual_current_native_suite_binding", "numerical_bundle"):
        need(fixture[field] is None, "absent common activation evidence remains absent: " + field)
    need(all(registry.get(pin["path"]) == pin for pin in fixture["files"]),
         "all complete common fixture inputs are in the actual SOURCE checkout")
    prior_gate = decode(read(FIXED["prior_logical_SOURCE_gate"]))
    need(prior_gate["schema"] == "heptatorch.actual-source-gate.v1"
         and prior_gate["status"] == "PASS_ACTUAL_LOGICAL_TRACKED_SOURCE_JSON_BOUNDARY_REPAIR_SOURCE_ONLY"
         and prior_gate["run"] == 51446512745 and prior_gate["job"] == 158976921256
         and prior_gate["head"] == "3223a65c25a477a7e7369b398bdb614fba6d974b"
         and prior_gate["source_prerequisite_met"] is True
         and prior_gate["whole_boundary_controls"] == 7
         and prior_gate["root_whole_main_or_tracked_report"] is False
         and prior_gate["source_only"] is prior_gate["actual_CPython"] is True
         and prior_gate["actual_native"] is prior_gate["actual_Torch"] is prior_gate["actual_HIA_compiler"] is False
         and prior_gate["native_activation_by_this_gate"] is False
         and prior_gate["prior_failure_reclassified"] is False
         and prior_gate["numerical_qualification_granted"] is prior_gate["full_PyTorch_qualification"] is False,
         "the exact prior repaired SOURCE gate retains its INDEX scope and grants no native activation")
    routes = []
    for role in ("prepare_proof", "build_proof", "gate_proof", "fixture_proof",
                 "portable_proof", "probe_composer_proof", "source_admission_proof",
                 "construction_proof", "source_admission_input_proof"):
        proof = decode(read(FIXED[role]))
        before, after = read(proof["before"]), read(proof["after"])
        replay(before, after, proof["ordered_literal_edits"])
        routes.append(dict(role=role, before=proof["before"], after=proof["after"],
                           complete_literal_edits=len(proof["ordered_literal_edits"]),
                           whole_forward=identity(after), whole_inverse=identity(before)))
    need([row["complete_literal_edits"] for row in routes] == [5, 10, 8, 20, 1, 1, 9, 6, 3],
         "all63 complete parent program, fixture, support and exact-descriptor binding literals")
    own_route = decode(read(I["program_derivation"]))
    need(own_route["before"] == FIXED["parent_pipeline_program"]
         and own_route["after"] == I["program"], "whole exact coordinator ancestry")
    replay(read(own_route["before"]), read(own_route["after"]), own_route["ordered_literal_edits"])
    family_binding = verify_predecessor_families(fixture, read)
    family_controls = []
    for label in ("missing-original-driver", "changed600-second-budget", "omitted-functional-mean"):
        changed = copy.deepcopy(fixture)
        scope = changed["original_seven_family_binding"]
        if label == "missing-original-driver":
            scope["complete_original_collectors"].pop()
        elif label == "changed600-second-budget":
            scope["all_original_child_seconds"] = 601
        else:
            scope["public_mean_call_forms"] = ["tensor"]
        try:
            verify_predecessor_families(changed, read)
        except ValueError as error:
            need(str(error) == "exact executed c7 Runtime/build and all original seven-family bindings",
                 "specific complete predecessor family-binding refusal")
            family_controls.append(dict(name=label, status="REJECTED", complete_error=str(error)))
        else:
            raise ValueError("changed original seven-family contract accepted")
    need(len(family_controls) == 3, "all three exact source-only preservation controls")
    logical_plans = verify_preserved_logical_plans(fixture, read)
    loaded = []
    def module(pin, label):
        raw = read(pin)
        value = types.ModuleType(label)
        value.__file__ = str(root / pin["path"])
        exec(compile(raw, value.__file__, "exec", dont_inherit=True, optimize=0), value.__dict__)
        loaded.append(pin)
        return value
    prepare = module(fixture["programs"]["prepare"], "tracked_common_actual_prepare")
    build = module(fixture["programs"]["build"], "tracked_common_actual_build")
    gate = module(fixture["programs"]["gate"], "tracked_common_actual_outer_gate")
    admission = module(fixture["dependencies"]["union_source_admission"], "tracked_common_actual_source_admission")
    portable = module(fixture["dependencies"]["portable"], "tracked_common_actual_portable")
    composer = module(fixture["dependencies"]["candidate_probe_composer"], "tracked_common_actual_probe_composer")
    owner_program = module(fixture["dependencies"]["owner_source_controls"], "tracked_common_actual_owner_source")
    logical_source = module(FIXED["logical_source_program"], "tracked_common_complete_logical_source_consumer")
    finite_binding = module(FIXED["logical_finite_binding"], "tracked_common_original_logical_finite_binding")
    need(len(loaded) == 9 and all(value.ROOT == root for value in (prepare, build)),
         "all nine complete helper imports and their actual repository roots")
    need(gate.PREFIX == PREFIX and PREFIX + "fixture-input.json" == FIXED["fixture"]["path"],
         "actual gate file-open prefix points at this exact successor fixture")
    entry_guards = verify_native_entry_guards(fixture, read,
                                             {"prepare": prepare, "build": build, "gate": gate})
    finite_rejections = []
    for name, value, expected in (
            ("original-logical-native-binding-rejects-absent-composition", None,
             "no canonical/profile/native composition is admitted"),
            ("original-logical-native-binding-rejects-placeholder-composition", {},
             "one explicitly versioned complete public logical profile")):
        try:
            finite_binding.require_composition(value)
        except ValueError as error:
            need(expected in str(error), "exact complete original finite binding refusal")
            finite_rejections.append(dict(name=name, status="REJECTED", complete_error=str(error),
                complete_traceback="".join(traceback.format_exception(error))))
        else:
            raise ValueError("original finite binding accepted an absent or placeholder composition")
    need(len(finite_rejections) == 2 and finite_binding.ADMITTED_COMPOSITION is None,
         "both complete original logical composition refusals remain closed")
    gate_raw, gate_fact = gate.fixed(root, FIXED["fixture"])
    need(gate_raw == fixture_raw and gate.decode(gate_raw) == fixture,
         "original gate fixed/decode functions really read the new complete fixture")
    controls = []
    wrong = dict(FIXED["fixture"], sha256="0" * 64)
    try:
        gate.fixed(root, wrong)
    except AssertionError as error:
        need("whole source three identities" in str(error), "exact original wrong-hash gate rejection")
        controls.append(dict(name="actual-gate-fixed-rejects-wrong-complete-fixture-SHA",
                             status="REJECTED", exception_type=type(error).__name__, complete_error=str(error)))
    else:
        raise ValueError("actual gate accepted a wrong fixture SHA")
    logical_report_path, owner_report_path = Path(logical_report_path).absolute(), Path(owner_report_path).absolute()
    logical_output = output.parent / "logical-controls"
    need(logical_report_path == logical_output / "source-report.json"
         and owner_report_path == logical_output / "tracked-owner-source/source-report.json",
         "same-job fresh complete logical and nested tracked SOURCE output paths")
    logical_raw, logical_fact = physical(logical_report_path, 1 << 24)
    logical_report = decode(logical_raw)
    logical_input = decode(read(FIXED["logical_source_input"]))
    need(logical_report["complete_input_identity"] == wanted(FIXED["logical_source_input"])
         and logical_input["programs"]["source_controls"] == FIXED["logical_source_program"],
         "the complete fresh logical report binds the current repaired source program and fixture")
    logical_source.validate_complete_report(logical_report, logical_input, read, logical_output)
    same_raw, logical_physical_fact = logical_source.whole(logical_report_path,
                                                          identity(logical_raw), 1 << 24)
    need(same_raw == logical_raw, "complete cross-helper logical report bytes")
    fresh_gate_raw, fresh_gate_fact = logical_source.whole(logical_output / "gate-summary.json",
                                                          limit=1 << 24)
    fresh_gate = logical_source.decode(fresh_gate_raw)
    need(fresh_gate["status"] == logical_source.PASS_STATUS
         and fresh_gate["complete_report"] == logical_physical_fact
         and fresh_gate["report_json_boundary_controls"] == 7
         and fresh_gate["report_json_boundary_report"] == logical_report["report_json_boundary_report"]
         and fresh_gate["method_report_tuple_field_count"] == logical_report["method_report_tuple_field_count"]
         and fresh_gate["whole_same_job_main_and_tracked_reports_read"] is True
         and fresh_gate["current_constructor_and_qualifier_are_HELD"] is True
         and fresh_gate["actual_native"] is fresh_gate["actual_Torch"] is False
         and fresh_gate["native_qualification_granted"] is False,
         "the current strict logical final report gate and observed tuple boundary also pass in this same job")
    for pin in logical_input["files"]:
        read(pin)
        bound = logical_report["complete_fixed_inputs_before"][str(root / pin["path"])]
        unused, current = logical_source.whole(root / pin["path"], pin)
        need(bound["pin"] == pin and bound["fact"] == current
             and logical_report["complete_fixed_inputs_after"][str(root / pin["path"])] == bound,
             "all complete logical inputs are these exact current physical checkout files")
    owner_raw, owner_fact = physical(owner_report_path, 1 << 24)
    owner = decode(owner_raw)
    tracked_input = decode(read(FIXED["tracked_source_input"]))
    owner_summary = logical_source.validate_tracked_report(owner, tracked_input)
    unused, owner_physical_fact = logical_source.whole(owner_report_path, identity(owner_raw), 1 << 24)
    need(owner_physical_fact == logical_report["fresh_tracked_owner_source"]["complete_report"]
         and owner_summary == logical_report["fresh_tracked_owner_source"]["complete_summary"]
         and owner_summary["current_classifier_controls"] == 277
         and owner_summary["current_preserve_controls"] == 97
         and owner_summary["current_commit_controls"] == 180
         and owner_summary["original_parent_classifier_controls"] == [76, 106, 193]
         and owner_summary["portable_rejections"] == 14
         and owner_summary["plan_pin_controls"] == 10 and owner_summary["selector_controls"] == 3,
         "the entire same-job tracked SOURCE report passes the complete current independent consumer")
    for row in owner["complete_source_inputs"]:
        pin = row["pin"]
        read(pin)
        need(facts[pin["path"]]["physical"] == row["physical"],
             "actual prior tracked SOURCE ran against these exact same physical checkout files")
    descriptor_controls = admission.source_descriptor_controls(read)
    need(descriptor_controls["status"] == "PASS_ACTUAL_FIXED_DESCRIPTOR_BOUNDARY_SOURCE_ONLY"
         and descriptor_controls["control_count"] == len(descriptor_controls["controls"]) == 12
         and descriptor_controls["positive_full_descriptor_cases"] == 73
         and descriptor_controls["original_four_field_refusals"] == 73
         and descriptor_controls["changed_descriptor_refusals_before_delegation"] == 569
         and descriptor_controls["canonical_unknown_identity_refusals"] == 4
         and descriptor_controls["total_refusal_cases"] == 646
         and descriptor_controls["exact_canonical_delegations"] == 150
         and [row["name"] for row in descriptor_controls["controls"]]
             == list(admission.ANCESTOR_DESCRIPTOR_CONTROL_NAMES)
         and all(row["status"] == "PASS" for row in descriptor_controls["controls"])
         and descriptor_controls["actual_CPython"] is descriptor_controls["actual_file_IO"] is True
         and descriptor_controls["actual_HIA_compiler"] is descriptor_controls["actual_native"]
             is descriptor_controls["actual_Torch"] is descriptor_controls["numerical_qualification"] is False,
         "all actual fixed-descriptor controls precede the complete parent admission")
    descriptor_raw = encode(descriptor_controls)
    need(len(descriptor_raw) <= 1 << 26, "whole bounded descriptor-control report")
    descriptor_path = output / "complete-ancestor-descriptor-controls.json"
    with descriptor_path.open("xb") as stream:
        need(stream.write(descriptor_raw) == len(descriptor_raw), "complete descriptor-control report write")
        stream.flush()
        os.fsync(stream.fileno())
    descriptor_saved, descriptor_control_fact = physical(descriptor_path, 1 << 26)
    need(descriptor_saved == descriptor_raw and decode(descriptor_saved) == descriptor_controls,
         "whole descriptor-control byte and value readback before parent admission")
    route_report = admission.verify_union(root, fixture["union_source_inputs"], read)
    descriptor_readback = route_report["exact_ancestor_descriptor_readback"]
    need(descriptor_readback["all_fixed_decorated_paths_read"] is True
         and descriptor_readback["actual_distinct_decorated_paths"] == 73
         and descriptor_readback["actual_decorated_request_count"] >= 73,
         "the complete original parent chain really consumes every fixed decorated source")
    for key in ("schema", "source_containers", "selected_consumer_positions",
                "decorated_descriptor_occurrences", "canonical_descriptor_occurrences",
                "unique_full_descriptors", "distinct_physical_paths", "duplicate_aliases",
                "occurrences_by_container", "bindings", "source_descriptor_bytes_changed",
                "unknown_metadata_accepted", "original_four_field_reader_changed"):
        need(descriptor_readback[key] == descriptor_controls["complete_inventory"][key],
             "actual original-chain descriptors are the complete tested full-object allowlist")
    for row in descriptor_readback["bindings"]:
        canonical = row["canonical_pin"]
        need(registry.get(canonical["path"]) == canonical,
             "each original complete descriptor reaches one exact unchanged physical registry input")
        same = read(canonical)
        need(identity(same) == wanted(canonical),
             "every consumed original decorated source is completely rechecked after parent admission")
    need(route_report["schema"] == "heptatorch.public-logical-reductions.tracked-common-parent-source-admission.v1"
         and route_report["status"] == "PASS_ACTUAL_CPYTHON_SOURCE_ONLY"
         and route_report["candidate_owner_component"] == fixture["owner_component"]
         and route_report["source_construction"] == fixture["source_construction"]
         and route_report["exact_owner_successor_verified"] is True
         and route_report["original_Owner_unchanged"] is False
         and route_report["all63_non_owner_units_unchanged"] is True
         and route_report["whole_four_parent_inverses_and_owner_inverse_verified"] is True
         and route_report["exact_c7_predecessor_verified"] is True
         and route_report["exact_F64_metadata_domain_successor_verified"] is True
         and route_report["exact_F64_predecessor_verified"] is True
         and route_report["exact_tracked_metadata_successor_verified"] is True
         and len(route_report["complete_c7_to_metadata_unit_routes"]) == 64
         and len(route_report["complete_F64_to_tracked_unit_routes"]) == 64
         and len(route_report["whole_parent_routes"]) == 256
         and len(route_report["complete_current_owner_routes"]) == 64
         and route_report["main"]["all_calls"] == 45478
         and route_report["main"]["external_calls"] == 31889
         and route_report["logical_source_fixture"] == FIXED["logical_source_input"]
         and route_report["logical_report_boundary_source"] == FIXED["logical_source_program"]
         and route_report["complete_tracked_owner_probe_source"] == fixture["complete_owner_probe_file"]
         and route_report["current_native_constructor_enabled"] is False
         and route_report["current_native_image"] is None
         and route_report["current_actual_ELF_relocation_rows"] is None
         and route_report["current_native_admission"] is None,
         "complete four-parent, c7, F64, tracked and repaired logical common source readmission")
    for declared in route_report["complete_input_pins"]:
        need(declared["path"] in registry
             and all(registry[declared["path"]][key] == declared[key] for key in PIN_FIELDS),
             "every parent and successor reader input is in the complete physical registry")
    for row in route_report["complete_owner_source_admission"]["complete_source_inputs"]:
        need(facts[row["pin"]["path"]]["physical"] == row["physical"],
             "independent full tracked Owner admission used the same complete original files")
    wrong = dict(fixture["union_source_inputs"], sha256="0" * 64)
    try:
        admission.verify_union(root, wrong, read)
    except ValueError as error:
        need(str(error) == "all three whole successor input identities",
             "exact source-admission input SHA rejection")
        controls.append(dict(name="actual-source-admission-rejects-wrong-input-SHA",
                             status="REJECTED", exception_type=type(error).__name__, complete_error=str(error)))
    else:
        raise ValueError("successor admission accepted a wrong source-input SHA")
    need(len(controls) == 2, "both real unchanged-boundary input rejections")
    saved = {"complete-ancestor-descriptor-controls.json": descriptor_control_fact}
    supplemental = (
        ("complete-source-readmission.json", route_report),
        ("complete-code-fixture-routes.json", routes),
        ("complete-seven-family-ancestry.json", family_binding),
        ("complete-original-logical-finite-binding.json", logical_plans),
        ("complete-native-entry-guards.json", dict(controls=entry_guards, count=8, actual_native=False)),
        ("complete-common-source-refusals.json", dict(input_controls=controls,
             original_family_controls=family_controls, original_logical_binding_controls=finite_rejections,
             input_count=2, family_count=3, logical_binding_count=2, actual_native=False)))
    for name, value in supplemental:
        raw = encode(value)
        need(len(raw) <= 1 << 26, "whole bounded supplemental source report")
        path = output / name
        with path.open("xb") as stream:
            need(stream.write(raw) == len(raw), "complete source supplemental write")
            stream.flush()
            os.fsync(stream.fileno())
        reread, fact = physical(path, 1 << 26)
        need(reread == raw, "whole original supplemental readback")
        saved[name] = fact
    before_facts = copy.deepcopy(facts)
    for pin in I["files"]:
        read(pin)
    need(facts == before_facts and len(facts) == len(registry),
         "all complete inputs unchanged after actual source execution")
    need(physical(owner_report_path, 1 << 24) == (owner_raw, owner_fact)
         and physical(logical_report_path, 1 << 24) == (logical_raw, logical_fact)
         and logical_source.whole(logical_output / "gate-summary.json", limit=1 << 24)
             == (fresh_gate_raw, fresh_gate_fact),
         "complete fresh logical, tracked and final gate files remain unchanged")
    logical_source.validate_complete_report(logical_report, logical_input, read, logical_output)
    return dict(schema="heptatorch.public-logical-reductions.tracked-common.actual-pipeline-source.v1",
        status="PASS_ACTUAL_LOGICAL_TRACKED_COMMON_PIPELINE_SOURCE_ONLY",
        pipeline_input=input_pin, fixture=FIXED["fixture"], complete_inputs=I["files"],
        prior_logical_SOURCE_gate=FIXED["prior_logical_SOURCE_gate"],
        prior_gate_root_whole_report_scope=False, fresh_same_job_full_report_consumer_required=True,
        complete_physical_readbacks=[facts[path] for path in sorted(facts)],
        complete_input_count=len(facts), complete_compiled_python=compiled,
        compiled_python_count=len(compiled), complete_imported_helpers=loaded,
        actual_imported_helper_count=len(loaded), complete_literal_routes=routes,
        complete_gate_fixed_fixture=gate_fact, actual_gate_prefix=gate.PREFIX,
        complete_input_rejection_controls=controls, input_rejection_control_count=len(controls),
        complete_fresh_owner_source_report=owner_fact, complete_fresh_owner_source_summary=owner_summary,
        complete_fresh_logical_source_report=logical_fact, complete_fresh_logical_final_gate=fresh_gate_fact,
        complete_fresh_logical_final_gate_value=fresh_gate,
        complete_source_readmission_outputs=saved,
        complete_ancestor_descriptor_controls=descriptor_controls,
        complete_ancestor_descriptor_readback=descriptor_readback,
        descriptor_control_count=12, descriptor_positive_cases=73, descriptor_refusal_cases=646,
        descriptor_allowlist_occurrences=358, descriptor_distinct_physical_paths=73,
        all_descriptor_boundary_controls_passed=True,
        complete_parent_routes=256, changed_owner_parent_routes=4,
        complete_current_owner_routes=64, exact_F64_to_tracked_routes=64, unchanged_units=63,
        main=dict(all_calls=45478,external_calls=31889,definitions=4047,exports=4030),
        probe=dict(all_calls=45486,external_calls=31896,definitions=4048),
        same_job_original_parent_classifier_controls=[76,106,193],
        same_job_tracked_classifier_controls=277, same_job_tracked_preserve_controls=97,
        same_job_tracked_commit_controls=180, same_job_portable_rejections=14,
        same_job_plan_pin_controls=10, same_job_selector_controls=3,
        same_job_logical_method_controls=322, same_job_logical_composition_controls=18,
        same_job_report_json_boundary_controls=7,
        complete_predecessor_seven_family_source_binding=family_binding,
        complete_family_binding_rejections=family_controls, family_binding_rejection_count=3,
        complete_original_logical_finite_binding=logical_plans,
        complete_original_logical_binding_rejections=finite_rejections, logical_binding_rejection_count=2,
        complete_native_entry_guard_controls=entry_guards, native_entry_guard_control_count=8,
        all_fifteen_boundary_refusals_passed=True, native_entrypoints_remain_HELD=True,
        complete_source_coordinator_derivation=I["program_derivation"],
        exact_c7_to_F64_Owner_routes=64, HIA_support_unit_changed=True,
        C11_execution_bridge_changed=False, arithmetic_4019_core_aggregate_changed=False,
        complete_baseline_SOURCE_admission_code_preserved=True,
        exact_versioned_Owner_and_probe_support_guards=True,
        original_compiler_linker_ELF_stack_limits_preserved=True,
        source_method_replies_are_explicit_fixtures=True,
        current_Runtime_constructor_and_qualifier_remain_HELD=True,
        actual_CPython=True,actual_HIA_compiler=False,actual_native=False,actual_Torch=False,
        numerical_qualification_transferred=False,full_PyTorch_qualification=False,
        primary_present=False,complete_retention_errors=[])


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--repository", required=True)
    parser.add_argument("--input", required=True)
    parser.add_argument("--input-sha256", required=True)
    parser.add_argument("--owner-source-report", required=True)
    parser.add_argument("--logical-source-report", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    root = Path(args.repository).resolve(strict=True)
    out = Path(args.output).absolute()
    need(out == out.resolve() and not out.exists(), "fresh pipeline SOURCE output directory")
    out.mkdir(parents=True)
    report = dict(schema="heptatorch.public-logical-reductions.tracked-common.actual-pipeline-source.v1",
        status="FAIL", actual_CPython=True,actual_HIA_compiler=False,actual_native=False,actual_Torch=False,
        primary_present=False,complete_retention_errors=[])
    primary = None
    try:
        raw, unused = physical(root / args.input, 1 << 20)
        need(identity(raw)["sha256"] == args.input_sha256, "whole caller pipeline-input SHA")
        pin = dict(path=args.input, **identity(raw))
        report = run(root, pin, args.owner_source_report, args.logical_source_report, out)
    except BaseException as error:
        primary = error
        report["primary_present"] = True
        report["complete_failure"] = traceback.format_exc()
        raise
    finally:
        try:
            raw = encode(report)
            path = out / "source-report.json"
            with path.open("xb") as stream:
                need(stream.write(raw) == len(raw), "complete pipeline SOURCE terminal write")
                stream.flush()
                os.fsync(stream.fileno())
            reread, report_fact = physical(path, 1 << 26)
            need(reread == raw, "whole pipeline SOURCE terminal readback")
            if primary is None and report["status"] == "PASS_ACTUAL_LOGICAL_TRACKED_COMMON_PIPELINE_SOURCE_ONLY":
                need(report["primary_present"] is False and report["complete_retention_errors"] == []
                     and report["all_fifteen_boundary_refusals_passed"] is True
                     and report["native_entrypoints_remain_HELD"] is True

                     and report["all_descriptor_boundary_controls_passed"] is True,
                     "complete successful common SOURCE and exact-descriptor controls before the final saved gate")
                final_gate = dict(schema="heptatorch.public-logical-reductions.tracked-common.source-gate.v1",
                    status=report["status"], complete_report=report_fact, pipeline_input=pin,
                    complete_inputs=report["complete_input_count"],
                    compiled_Python=report["compiled_python_count"],
                    complete_imported_helpers=9, code_fixture_routes=9,
                    complete_code_fixture_literal_edits=63,
                    descriptor_control_count=12, descriptor_positive_cases=73, descriptor_refusal_cases=646,
                    descriptor_allowlist_occurrences=358, descriptor_distinct_physical_paths=73,
                    all_descriptor_boundary_controls_passed=True,
                    complete_ancestor_descriptor_controls=report["complete_source_readmission_outputs"]
                        ["complete-ancestor-descriptor-controls.json"],
                    complete_four_parent_routes=256, complete_F64_to_tracked_routes=64,
                    tracked_source_controls=277, tracked_preserve_controls=97,
                    tracked_commit_controls=180, original_classifier_controls=[76,106,193],
                    portable_rejections=14, plan_pin_controls=10, selector_controls=3,
                    logical_method_controls=322, logical_composition_controls=18,
                    logical_report_boundary_controls=7, native_entry_guard_controls=8,
                    input_rejections=2, original_family_rejections=3,
                    original_logical_binding_rejections=2,
                    original_logical_plans=8, original_logical_calls_per_cold=840,
                    prior_logical_SOURCE_gate=FIXED["prior_logical_SOURCE_gate"],
                    prior_gate_root_whole_main_or_tracked_report=False,
                    complete_fresh_logical_source_report=report["complete_fresh_logical_source_report"],
                    complete_fresh_logical_final_gate=report["complete_fresh_logical_final_gate"],
                    complete_fresh_owner_source_report=report["complete_fresh_owner_source_report"],
                    whole_same_job_logical_and_tracked_reports_read=True,
                    source_only=True, actual_CPython=True, actual_HIA_compiler=False,
                    actual_native=False, actual_Torch=False, native_entrypoints_remain_HELD=True,
                    current_Runtime_and_qualifier_remain_HELD=True,
                    native_qualification_granted=False, full_PyTorch_qualification=False)
                gate_raw = encode(final_gate)
                gate_path = out / "source-gate.json"
                with gate_path.open("xb") as stream:
                    need(stream.write(gate_raw) == len(gate_raw), "complete final common SOURCE gate write")
                    stream.flush()
                    os.fsync(stream.fileno())
                gate_saved, unused = physical(gate_path, 1 << 20)
                need(gate_saved == gate_raw and decode(gate_saved) == final_gate,
                     "entire final common SOURCE gate byte and value readback")
            print(json.dumps(dict(status=report["status"], complete_report=identity(raw),
                                  actual_CPython=True,actual_HIA_compiler=False,
                                  actual_native=False,actual_Torch=False),sort_keys=True))
        except BaseException as error:
            if primary is not None:
                primary.add_note("complete pipeline SOURCE retention also failed: " + repr(error))
            else:
                raise


if __name__ == "__main__":
    main()
