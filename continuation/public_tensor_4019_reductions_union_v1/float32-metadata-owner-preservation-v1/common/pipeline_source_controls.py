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

FIXED = json.loads("{\"fixture\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/common/fixture-input.json\",\"blob_sha\":\"99868bbebe8d719393cb3005fe2cf2d394ac6a12\",\"bytes\":202040,\"sha256\":\"e9d1e0d9e7b9e8467639246e8835db9f0f55143976de0ef0395f338730da7207\"},\"prepare_proof\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/common/prepare-derivation.json\",\"blob_sha\":\"8b9fed94393fb5da759685a2a90d01c49e214657\",\"bytes\":8655,\"sha256\":\"57336b0112aa7550ea32a6ec5501e3125296133827eea6a589f3b5bc89e7c06f\"},\"build_proof\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/common/build-derivation.json\",\"blob_sha\":\"be01eaa662f7419134072ff38254db0fa126d947\",\"bytes\":11359,\"sha256\":\"3859d05b1a8078d8e32986907efbb42ee650fded79fa8741e8c361f0764cf0a3\"},\"gate_proof\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/common/gate-derivation.json\",\"blob_sha\":\"d956e21a253c427fff8671e545e17f888803961a\",\"bytes\":11768,\"sha256\":\"a3003a80f72c187cc4725a0ddfc864c67e76d25b2612e43d8eb7d16df807723a\"},\"fixture_proof\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/common/fixture-derivation.json\",\"blob_sha\":\"16be5e67eb1d368de65314f65c013e993ef476b6\",\"bytes\":344731,\"sha256\":\"84e97443f6f2bcbe9e7e5149860a222634508ad763b1cd65d62baa4ec3bf57af\"},\"portable_proof\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/portable-identity-derivation.json\",\"blob_sha\":\"12c3033da71240e29dbc9644fd0596f59847e177\",\"bytes\":4994,\"sha256\":\"9b4b53604591a45335b66a334152d4399c8c479d0af6d49644c53d6f353714fd\"},\"probe_composer_proof\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/probe-composer-derivation.json\",\"blob_sha\":\"7f9464659e1e8d7bda2acf2991952666aaa056ef\",\"bytes\":3081,\"sha256\":\"a3f34151383d85a77e38ca2038c846a38f2319ceaff84ca1a15cf59d23350fd8\"},\"source_admission_proof\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/common/source-admission-derivation.json\",\"blob_sha\":\"a8dc9ffc2fe52babeec799009c9757743f766aa1\",\"bytes\":19720,\"sha256\":\"1a3a8de952a7528ba85cb81470a43e8597e8157dca24473317dc8b51e6f2bd87\"},\"construction_proof\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/common/construction-derivation.json\",\"blob_sha\":\"6e62c5b475338d4f3678fc7dcb2ac78c5b901f07\",\"bytes\":41895,\"sha256\":\"e6f6f15b0a7a8d8f505d45839661f7c5cd68c43b89cd16f538768be9bdc855a2\"},\"source_admission_input_proof\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/common/admission-input-derivation.json\",\"blob_sha\":\"441baf0f45a934e6d9ad9442a87c702cee989e68\",\"bytes\":10002,\"sha256\":\"33e4e92a62db08684398744e5ee00df770a7d267df3fc3097615808d929d3e47\"},\"parent_pipeline_program\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/common/pipeline_source_controls.py\",\"blob_sha\":\"4f85199528adadbac7c5083d358cfa582ae2fba7\",\"bytes\":46541,\"sha256\":\"b801acda53a61d7cec5a2f975248f358a7c5625e3121931015eace345707da05\"},\"c7_predecessor\":{\"commit\":\"1d5fe93acf983924041d0cec6d8dfc7f30d3be63\",\"tree\":\"7cb64d6fc0a1c702ca90f8521786d9d92880ac6e\",\"common_fixture\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/fixture-input.json\",\"blob_sha\":\"3acfe5f004f2d4892a2b99f61b906941a63a6d90\",\"bytes\":145292,\"sha256\":\"ca9ceac827aa95138d33cc772bad6e7e91d3aba4192ce3384798dca13ac83f36\"},\"common_READY\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/READY-common-bindings.json\",\"blob_sha\":\"bb0994eee95039051456a832e22c4b3c59509081\",\"bytes\":122435,\"sha256\":\"83b6fee7c242e0a8e93ba22e4c5479b4d6eeacc4da2ed520b3870f8be1c8f61e\"},\"source_admission\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/source_admission.py\",\"blob_sha\":\"b8f27c37bec7600e9b8818d6231b1ab0879cce50\",\"bytes\":10681,\"sha256\":\"b3fe6ee3724b3d9b5c60d1ce1adc8f144ddf312882e6c5cc5d0f89c1d7941d1d\"},\"source_admission_input\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/source-admission-input.json\",\"blob_sha\":\"d16182f93599d6972fe02f96e0e5bdff366b1e22\",\"bytes\":2804,\"sha256\":\"47c60ee274ce0a303990550c32f553f284c1b56c31883c7cfdd30fde46eaad66\"},\"public_canonical_fixture\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/public/fixture-input.json\",\"blob_sha\":\"da99949c66272f7275b08eded74960154c2d172e\",\"bytes\":238643,\"sha256\":\"49d0a2825f9d34a4188e0e0e9332c95bedba278bf9c60b6ca1b9a89b560d0f13\"},\"public_Runtime\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/public/candidate-tensors.py\",\"blob_sha\":\"d61df06c0e55bb88dccfaeac6895d6ece686657c\",\"bytes\":151023,\"sha256\":\"656d4de387237c5819cf3afe8357ca696c05ce8fad4653d58d084c426b96aea0\"},\"public_qualifier\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/public/candidate_admission.py\",\"blob_sha\":\"fc2fe05767085abb0f715cef3af826644d7df6ff\",\"bytes\":55716,\"sha256\":\"77cd1555f5d1c5fd94c7d6c4eb906f34b72a5eb992f1e8509c46081429cd86bc\"},\"public_verifier\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/public/package_verifier.py\",\"blob_sha\":\"31f06d7c4faf36f966fb3b1811895607fdb14050\",\"bytes\":89658,\"sha256\":\"d042b0b0222cbf43abac5cdfa8e8e9661bb35e9877ac5a1b296189364324af00\"},\"public_profile_contract\":{\"filename\":\"profiles/public4019-scalar-owner-repair-runtime.json\",\"schema\":\"heptatorch.scalar-index-owner-repair.public-isolated-runtime-profile.v1\",\"status\":\"ACTUAL_CANDIDATE_BUILD_ONLY_PENDING_THIS_PUBLIC_SUITE\",\"qualifier_filename\":\"_public4019_scalar_owner_repair_qualifier.py\",\"verifier_filename\":\"_public4019_scalar_owner_repair_verifier.py\",\"strict_native_union_source\":{\"blob_sha\":\"71227ddd093529ef2ff642cb6550646218dc04dc\",\"bytes\":13396449,\"sha256\":\"14e1d1975333f9586a18204b1ee163d6c0ea9118dc1e79870c718f92b9a2e897\"},\"old_profile_fallback\":false,\"Runtime_loading_mode\":\"complete current integer-axis4019 and exact Owner successor admission with all eleven prior source routes and unchanged current public methods\",\"activation_in_this_SOURCE_batch\":false}},\"seven_family_binding\":{\"READY\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/native-activation-v1/READY-active-seven-native.json\",\"blob_sha\":\"1d7fd75ccbe108cc1d7abfa48ee3ad4008669cdb\",\"bytes\":13567,\"sha256\":\"42308921f42544352ed9ac311304b77d5115aa034ec75e483d766859187085d5\"},\"launcher\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/native/run_seven_collectors.sh\",\"blob_sha\":\"52b6abb10feb3c49f5177dbf30b033561e193641\",\"bytes\":28798,\"sha256\":\"c852c0c85f31703026166f0039405218ae3b72818e5e5c2481ef5abd73579b27\"},\"outer_inputs\":[{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/native/core-collector-supervision-input.json\",\"blob_sha\":\"86d0bcb1ad27f1bca8e990dafeb82ec5a890d490\",\"bytes\":2868,\"sha256\":\"411091f64299bf02d0caad1dcda64e09236264a66feb39d791f5c56fb89f67d1\"},{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/native/public-collector-supervision-input.json\",\"blob_sha\":\"cfe39f48e36eeb3755b991663cb0ad6e02cdbac7\",\"bytes\":3292,\"sha256\":\"8e20e68868f90596fd9bd923d4827ad37dd7d377602fddcdcd29215ee611bc0b\"},{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/native/reductions-collector-supervision-input.json\",\"blob_sha\":\"3a7f1b2d3d462eb6a0b0e45f588c7af08d2e7b24\",\"bytes\":3437,\"sha256\":\"bc5d525d56643b21c4244b85e322b181d3ba8330289707e0ed335414b831791e\"}],\"complete_original_collectors\":[{\"key\":\"union_mean\",\"driver\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/core/run_mean_suite.py\",\"blob_sha\":\"71e5ec6b0334024ffb75978ae114d90430a04937\",\"bytes\":90900,\"sha256\":\"e562a43e9ef6f170b2b6a8b6f98ef13819643b86c3a30edc07e87a46135db634\"},\"fixture\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/core/mean-fixture-input.json\",\"blob_sha\":\"5c9767edd7b122367a72d648af4b2302471b24ab\",\"bytes\":162179,\"sha256\":\"d09892f843cd548812c290aab34e0aba66872562b9b5a53ebdf71778db8733c3\"},\"fixture_argument\":\"--fixture-sha256\",\"fixture_path_argument\":null,\"outer_input\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/native/core-collector-supervision-input.json\",\"blob_sha\":\"86d0bcb1ad27f1bca8e990dafeb82ec5a890d490\",\"bytes\":2868,\"sha256\":\"411091f64299bf02d0caad1dcda64e09236264a66feb39d791f5c56fb89f67d1\"}},{\"key\":\"union_typed\",\"driver\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/core/run_typed_suite.py\",\"blob_sha\":\"1259d0300e929b014f5de8a91672a73cc176de97\",\"bytes\":74802,\"sha256\":\"aaa241b03a8ae6e7b679e5d03ab0583dffeb766aa9696b2bda4c11efd1b35dd0\"},\"fixture\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/core/typed-fixture-input.json\",\"blob_sha\":\"aa96387597bc899af98d3edfb467b60bac12d7f7\",\"bytes\":160095,\"sha256\":\"9702c8b1f6ac1fb35087728e13790a1bd8e50ec79887528678b9edcb924025c9\"},\"fixture_argument\":\"--fixture-sha256\",\"fixture_path_argument\":null,\"outer_input\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/native/core-collector-supervision-input.json\",\"blob_sha\":\"86d0bcb1ad27f1bca8e990dafeb82ec5a890d490\",\"bytes\":2868,\"sha256\":\"411091f64299bf02d0caad1dcda64e09236264a66feb39d791f5c56fb89f67d1\"}},{\"key\":\"f64_mean_order_union_public_mean\",\"driver\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/numeric/run_public_mean.py\",\"blob_sha\":\"de44066f4e54edc030601395689d42d3c856fbbe\",\"bytes\":110843,\"sha256\":\"eab678f0428ecb13d562fea6bd8f48b2003e6d9003ac23ca3f3abcb4e75c2893\"},\"fixture\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/numeric/mean-fixture-input.json\",\"blob_sha\":\"b0f38644ff0743778416c3e602992db72df5c59e\",\"bytes\":207872,\"sha256\":\"0011486db7965e4d7268d757315f18421afe257630346bbd0167ab6bb0480e5b\"},\"fixture_argument\":\"--fixture-sha256\",\"fixture_path_argument\":null,\"outer_input\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/native/public-collector-supervision-input.json\",\"blob_sha\":\"cfe39f48e36eeb3755b991663cb0ad6e02cdbac7\",\"bytes\":3292,\"sha256\":\"8e20e68868f90596fd9bd923d4827ad37dd7d377602fddcdcd29215ee611bc0b\"}},{\"key\":\"f64_mean_order_union_public_interfaces\",\"driver\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/numeric/run_public_interfaces.py\",\"blob_sha\":\"6d3790ad43258639309d6b5e10296fb98076567e\",\"bytes\":100209,\"sha256\":\"945e387ec1bd82e8ca908ed39bad07d00a6e1eea40bddeda5ece2d59bf61d14f\"},\"fixture\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/numeric/interfaces-fixture-input.json\",\"blob_sha\":\"c598a608f7537e47ae4dc6a1085a3dff8cb992bd\",\"bytes\":193907,\"sha256\":\"84d5be453bd6716f901566ec9b68d8a523953edc63db72a91dc33cb5cea1f25f\"},\"fixture_argument\":\"--fixture-sha256\",\"fixture_path_argument\":null,\"outer_input\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/native/public-collector-supervision-input.json\",\"blob_sha\":\"cfe39f48e36eeb3755b991663cb0ad6e02cdbac7\",\"bytes\":3292,\"sha256\":\"8e20e68868f90596fd9bd923d4827ad37dd7d377602fddcdcd29215ee611bc0b\"}},{\"key\":\"public4019_f32_mean100\",\"driver\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/numeric/run_f32_mean100.py\",\"blob_sha\":\"adde2db01799747361f2d52fe64b1b10c27dbf11\",\"bytes\":80076,\"sha256\":\"537e43db273f3cf2249f858132324638bbad8d563cfca4bbf3b5b8b75c606418\"},\"fixture\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/numeric/f32-mean-fixture-input.json\",\"blob_sha\":\"68c9fc24d8badd2fab4fdf67cefd56812a66372f\",\"bytes\":198021,\"sha256\":\"716ffadaeef11d771c2ce094360a6224a8c73e7e7c4049839d1050f10f412dfc\"},\"fixture_argument\":\"--fixture-sha256\",\"fixture_path_argument\":null,\"outer_input\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/native/reductions-collector-supervision-input.json\",\"blob_sha\":\"3a7f1b2d3d462eb6a0b0e45f588c7af08d2e7b24\",\"bytes\":3437,\"sha256\":\"bc5d525d56643b21c4244b85e322b181d3ba8330289707e0ed335414b831791e\"}},{\"key\":\"public4019_arg164_scalar29\",\"driver\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/numeric/run_arg164_scalar29.py\",\"blob_sha\":\"42526356b5e1defd7314da523133e0c5ee138720\",\"bytes\":84110,\"sha256\":\"f8d6230d321253c16ab5827cd8a22f25d5f20ba3c2c39415d241638c3b47c61e\"},\"fixture\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/numeric/arg-fixture-input.json\",\"blob_sha\":\"90d36ad9214ac81549dcc21109843046e7cdd23f\",\"bytes\":197640,\"sha256\":\"a1c8a05396f4cf44ff2b6f72cb633a8353d35178f80db9b333a456584694f36d\"},\"fixture_argument\":\"--fixture-sha256\",\"fixture_path_argument\":null,\"outer_input\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/native/reductions-collector-supervision-input.json\",\"blob_sha\":\"3a7f1b2d3d462eb6a0b0e45f588c7af08d2e7b24\",\"bytes\":3437,\"sha256\":\"bc5d525d56643b21c4244b85e322b181d3ba8330289707e0ed335414b831791e\"}}],\"complete_original_case_plan_adapter_pins\":[{\"path\":\"continuation/f64_mean_ad_v1/native-qualification-v1/case-plan.json\",\"blob_sha\":\"25672e1bf7ee984e5742c304b9314332e6d68452\",\"bytes\":50520,\"sha256\":\"df054336062175aa30fdd3ee8df7a6c855a9cc9c1bb403a190bfc38337ea1033\"},{\"path\":\"tools/public_tensor_training_f64_mse_reductions_v1/package/heptatorch/profiles/training-source-spec.json\",\"blob_sha\":\"01feed809f78099c72bc3e1a2440ce8825f97936\",\"bytes\":28872,\"sha256\":\"1537fb181e09f0f3b95321210f56a342826367039fcc2e4fd169cb55dbe27dbe\"},{\"path\":\"tools/public_tensor_training_f64_mse_reductions_v1/contract.json\",\"blob_sha\":\"efb834fdccb5c1a2dc2b74e6a41fba536025bbe6\",\"bytes\":123710,\"sha256\":\"ac0e20b5a0ccef148c5018ac92c6f265e4f21dc6a979c5a46826c5aba985df83\"},{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/adapters/core_mean_native_adapter.py\",\"blob_sha\":\"cbe8adbf834b50c460b95320268c0abf717192d2\",\"bytes\":20246,\"sha256\":\"414b94bb551dbb20b0084626060429ac8a13dc2b9bd54df328688e19e449d3e9\"},{\"path\":\"continuation/f64_mean_ad_v1/native-qualification-v1/suite.py\",\"blob_sha\":\"a6328cca962eea610459cc7da4adf4f5d5d81a62\",\"bytes\":47754,\"sha256\":\"5266e8357b545790aec1e26d8e7de3ea4b35a5ed4af0d6754295900cb99c2fca\"},{\"path\":\"continuation/f64_mean_ad_v1/native-qualification-v1/api_extension.py\",\"blob_sha\":\"e4d981133a242f05e1df0fa2af41f76d4ec5a82c\",\"bytes\":1716,\"sha256\":\"7affc0c1b4c2d2d35ff8e7d5ad16158421487589e9cc75642f00048dcde7d3dd\"},{\"path\":\"continuation/typed_permute_noad_v1/native-qualification-v1/actual-plan.json\",\"blob_sha\":\"7c78876be41c0f9be3addcc0ebeb4dbb629452d1\",\"bytes\":142467,\"sha256\":\"8da2e0dbde58e834e086f8ad6f6c6ca47b70b336daeb7c6a0cc707e2bd9df10f\"},{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/adapters/core_typed_native_adapter.py\",\"blob_sha\":\"2575a861b876ce4b6f2e794e716a36f9bf0945f2\",\"bytes\":20228,\"sha256\":\"f8edd29b03a7e50c29d6ca0e30b0f0023136fc5da4ffd651ef6094626e9adfb5\"},{\"path\":\"continuation/typed_permute_noad_v1/native-qualification-v1/actual_suite.py\",\"blob_sha\":\"8684405b1b38638dc2acc1e7d7df621bafbe03fa\",\"bytes\":26283,\"sha256\":\"54c6c07748de831d38d6ece9209e57ceaafbefa4e6cc3f75eb2c99b48fca918f\"},{\"path\":\"continuation/f64_mean_ad_v1/public-api-v1/public-entry-plan.json\",\"blob_sha\":\"0239e9abc9f881c08c912750fd4184d11133e42f\",\"bytes\":7408,\"sha256\":\"b1b40e78e879b83bba527cc5244fe477f41eee449a8a3e68877843396c5e5127\"},{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/adapters/public_mean_native_adapter.py\",\"blob_sha\":\"a4dce1933e0402a28e979225665fdc6a062e5b29\",\"bytes\":20246,\"sha256\":\"fcf3c6a35a8a93b7c0cb5a565437bfde2e3e6e6eb2c19a4ff203fcbf8b85d84c\"},{\"path\":\"continuation/f64_mean_ad_v1/public-api-v1/public_api_extension.py\",\"blob_sha\":\"56d2c46d19b2668d4f110f25f1cf161fcbd5f80b\",\"bytes\":1828,\"sha256\":\"fd7445a51b3e790e4702edbbc98b1935083dad158c729bc5d4852e208ce5859d\"},{\"path\":\"continuation/f64_mean_ad_v1/public-api-v1/public_suite.py\",\"blob_sha\":\"9c058d0cbab01022a78bfe49ce3e295ab3172ca0\",\"bytes\":12332,\"sha256\":\"a861d19054c2b408cb72073f25452531342d246b15a162793f074b0c2492bb47\"},{\"path\":\"continuation/tensor_public_interfaces_v1/r11-combined-v1/cases.json\",\"blob_sha\":\"a0bf98aeb83550f200993e0ec77015db7bbd3929\",\"bytes\":17905,\"sha256\":\"69d64cf4321a560ae004b82cfb6526d74e42c2c95a8722c979a522ad39819725\"},{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/adapters/public_interfaces_native_adapter.py\",\"blob_sha\":\"6bb480311fa84f87d924c5e4c3fc135e465fd5e8\",\"bytes\":20225,\"sha256\":\"bd96aac4401940a0ef434c2f3b74adfed57523e5f0cfb56aab38a848212c6fb6\"},{\"path\":\"continuation/tensor_public_interfaces_v1/r11-combined-v1/suite.py\",\"blob_sha\":\"8934f3568ec882558eeb421e92c3615e183021bd\",\"bytes\":14126,\"sha256\":\"d1d97d78c631009223b1966286c365e63d24602c062d61f290020c0588b3c4fa\"},{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/frontend-v1/f32_mean100_versioned_plan.json\",\"blob_sha\":\"a98e42c653ba983635b25da28a80faedf5a8031e\",\"bytes\":76256,\"sha256\":\"3328a3b83ded65fdf9a1a58e348ef555f3e2794ce214780172a91d3afa8c8365\"},{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/adapters/f32_mean100_native_adapter.py\",\"blob_sha\":\"b1bdf95d616db8d3642828f0e22a801bbe94ca1f\",\"bytes\":20223,\"sha256\":\"e9d3bdeb58f75d323e319d64c79534936d402c26b1fb55c0ceefd8ca4f27d8ff\"},{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/frontend-v1/f32_mean100_versioned_suite.py\",\"blob_sha\":\"de0a8bcd8aafbc17b76956ff548240e06f45db16\",\"bytes\":26945,\"sha256\":\"224b6182e9fec209b7728b5e093f2262c0be8e33160dfdf6fc0f9d53d6ae9025\"},{\"path\":\"continuation/public_tensor_arg_reduce_v1/native-qualification-v1/actual-plan.json\",\"blob_sha\":\"e6427b75a4e8769c7ff49825b47f002ac9389213\",\"bytes\":84916,\"sha256\":\"4b48b29e5a85c9704db941b4e39453b49ef96c5ca6e0b81a015f934fb0fe4a03\"},{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/adapters/arg164_native_adapter.py\",\"blob_sha\":\"40d7f9900731536419405c19cb1ab384784eddbb\",\"bytes\":20224,\"sha256\":\"9df8e1165bb8fddbdd4e1ad4f88b9ff68278965de4cf405a88d485ba6d0ccc5b\"},{\"path\":\"continuation/public_tensor_arg_reduce_v1/native-qualification-v1/actual_suite.py\",\"blob_sha\":\"4c4dd0a17ee27f3f19420ddf1da594cf7b3cc9c8\",\"bytes\":23026,\"sha256\":\"46db9fe44385c09eae9e08e019e80cb0456200adcbce932571ad08f7511e7d20\"},{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/adapters/scalar_index29_native_adapter.py\",\"blob_sha\":\"c2627ddd62f7370c384ef5438572edc95aab08ed\",\"bytes\":20224,\"sha256\":\"82c0ef82c9851e1fb3d915e06e7759a54b69e5b0c7b893cfbacd309f85e93eca\"}],\"numeric_scope\":{\"collector_invocations\":7,\"finite_suite_families\":7,\"native_processes\":14,\"reference_processes\":7,\"strict_comparisons\":1320,\"native_controls\":180,\"empty_Owner_proofs\":74,\"shared_cold_builds\":2,\"compiled_units_per_cold\":64,\"build_processes\":130,\"original_probe_preparations\":2,\"case_or_comparator_changes\":false,\"owner_assertions_weakened\":false},\"public_mean_call_forms\":[\"tensor\",\"functional\"],\"scalar29_inside_original_arg_Runtime\":true,\"all_original_child_seconds\":600,\"outer_limits\":{\"execution_seconds\":3600,\"cleanup_seconds\":30,\"seal_seconds\":60},\"actual_current_drivers_are_predecessor_ancestry_only\":true,\"new_runtime_and_collectors_not_admitted_by_this_common_source_package\":true},\"current_binding_proofs\":[{\"role\":\"prepare\",\"pin\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/common/prepare-derivation.json\",\"blob_sha\":\"ccc34a73813cb5db7f6854acea0c07b2390789f6\",\"bytes\":61123,\"sha256\":\"b699c9b6cc185d2cba3279271e338f48334b4e53119f53e0fe4655fa1abe0189\"},\"groups\":8},{\"role\":\"build\",\"pin\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/common/build-derivation.json\",\"blob_sha\":\"0e177baa8899b509243752635d8dc09b1dcb4bd6\",\"bytes\":47232,\"sha256\":\"1dac1d3563b8f2872ca53f416d25fe74bfb46ec15163dafaa830f1293aedccc4\"},\"groups\":7},{\"role\":\"gate\",\"pin\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/common/gate-derivation.json\",\"blob_sha\":\"7055b5d1e8526ccdd185dac96b1e76a53d75702f\",\"bytes\":42005,\"sha256\":\"8307550882c861c8d23a28490e3ec81af3798d50c7c129a6aa8ee5675233d615\"},\"groups\":9},{\"role\":\"fixture\",\"pin\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/common/fixture-derivation.json\",\"blob_sha\":\"0e4dc7ab0ac4a4c8c0268bbf997828b9ca14d8a0\",\"bytes\":897491,\"sha256\":\"2376ba7057249e44472af759113d0867d65117f9fd3abbfd10394c4cfcaba4a9\"},\"groups\":1},{\"role\":\"portable\",\"pin\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/common/portable-derivation.json\",\"blob_sha\":\"8d25feff531122393facefb0d775b7c01ea43ed5\",\"bytes\":40946,\"sha256\":\"33da4161589944ebd0627a3ea1af5e9a524d7dfb1f5c34d578393cd840e11416\"},\"groups\":1},{\"role\":\"source-admission\",\"pin\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/common/source-admission-derivation.json\",\"blob_sha\":\"dcc91ce3367f69eff2e4711730a7608eabe85fcb\",\"bytes\":51365,\"sha256\":\"f5adb474128b4cd1ae42b0b1c6b6c49cb725aa79df8bc5800f92b02a76254a70\"},\"groups\":12},{\"role\":\"construction\",\"pin\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/common/construction-derivation.json\",\"blob_sha\":\"08e383db373481363754d3cf5ed34735245dc4d7\",\"bytes\":127166,\"sha256\":\"29f6b860d28efb876d1f8ddd7e222640d37cf24303f45674b7495de7fcda9ff2\"},\"groups\":1},{\"role\":\"admission-input\",\"pin\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/common/admission-input-derivation.json\",\"blob_sha\":\"d5fab8ebc2df09e0b0348f29bf4ea39d8af31840\",\"bytes\":29644,\"sha256\":\"6a9b45794be6370120305b76faf1b0d23b28d5ed0388f0a69cb8be3cd8267e17\"},\"groups\":1}],\"predecessor_owner_input\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/source-input.json\",\"blob_sha\":\"d8936b9a927af27a507e4f8989b972cb529e5176\",\"bytes\":46727,\"sha256\":\"e770361ac1daaeb0a04ef33032157def4ed35b389ea2352a3b49b2d9cc47482b\"},\"predecessor_owner_component\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/owner-metadata-component.json\",\"blob_sha\":\"a7f3d5c089fc45af60d4e0cbee08f73a8dc2643f\",\"bytes\":44146,\"sha256\":\"66a44e4573658e7fe42e2b4001cd9bf3e18c488bc4352ce51cbd3ce77902adc1\"},\"predecessor_fixture\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/common/fixture-input.json\",\"blob_sha\":\"2fe39389649fb7aaab5e65e43f63d18ac1ecd850\",\"bytes\":190214,\"sha256\":\"4bfde5a5539d8549700745680c041fa4ef4a7fd5b65484442b8a4e2873ad2270\"}}")
PREFIX = "continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/common/"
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


def require_full_current_owner_source(owner, fixture):
    need(owner["schema"] == "heptatorch.float32-metadata-owner-preservation.actual-source-admission.v1"
         and owner["status"] == "PASS_ACTUAL_FLOAT32_METADATA_OWNER_CPYTHON_SOURCE_ONLY"
         and owner["source_input"] == fixture["owner_source_input"]
         and owner["component"] == fixture["owner_component"]
         and owner["actual_CPython"] is True and owner["actual_HIA_compiler"] is False
         and owner["actual_native"] is False and owner["actual_Torch"] is False
         and owner["controls_requested"] is True
         and owner["full_current_SOURCE_controls_completed"] is True
         and owner["original106_and76_and10_and10_controls_reexecuted"] is True
         and owner["actual_HIA_source_control_flow_interpreted"] is True
         and owner["primary_present"] is False and owner["complete_retention_errors"] == []
         and owner["portable_rejection_control_count"] == 3
         and owner["current_source_classifier_control_count"] == 138
         and owner["current_source_classifier_positive_count"] == 27
         and owner["current_source_classifier_fallback_count"] == 111
         and len(owner["complete_portable_rejections"]) == 3
         and len(owner["complete_classifier_source_controls"]) == 138
         and owner["complete_source_input_count"] == 131
         and owner["compiled_python_input_count"] == 19
         and owner["original_Bool_I64_F64_domains_unchanged"] is True
         and owner["all_original_pointer_length_live_full_bytes_predicates_unchanged"] is True
         and owner["arithmetic_core_aggregate_changed"] is False
         and owner["C11_execution_bridge_changed"] is False
         and owner["native_failure_case_reexecuted"] is False
         and owner["native_qualification_granted"] is False,
         "complete current float32 Owner SOURCE requires every original202 and current141 controls")


def run(root, input_pin, owner_report_path, output):
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and __debug__,
         "actual isolated CPython3.12 execution")
    root = Path(root).resolve(strict=True)
    raw, unused = physical(root / input_pin["path"], 1 << 20)
    need(identity(raw) == wanted(input_pin), "whole pipeline-input identity")
    I = decode(raw)
    need(I["schema"] == "heptatorch.float32-metadata-owner-preservation.pipeline-source-input.v1"
         and I["fixed"] == FIXED, "exact current Owner pipeline source declaration")
    registry, facts, raws = {}, {}, {}
    for pin in I["files"]:
        need(type(pin) is dict and set(pin) == set(PIN_FIELDS), "exact physical registry pin")
        need(pin["path"] not in registry, "one source registry row per path")
        registry[pin["path"]] = pin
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
    need(fixture["schema"] == "heptatorch.float32-metadata-owner-preservation.native-fixture-input.v1"
         and fixture["status"] == "PENDING_ACTUAL_SOURCE_AND_NATIVE",
         "new explicit native fixture remains unqualified")
    need(all(registry.get(pin["path"]) == pin for pin in fixture["files"]),
         "all complete native fixture inputs are in the actual SOURCE checkout")
    predecessor_fixture = decode(read(FIXED["predecessor_fixture"]))
    need(fixture["files"][:len(predecessor_fixture["files"])] == predecessor_fixture["files"],
         "whole original483-file fixture prefix retained in current506 inputs")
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
    need([row["complete_literal_edits"] for row in routes] == [9, 12, 10, 15, 1, 1, 10, 10, 4],
         "all72 complete predecessor program/fixture/Owner binding literals")
    current_routes = []
    for item in FIXED["current_binding_proofs"]:
        proof = decode(read(item["pin"]))
        before, after = read(proof["before"]), read(proof["after"])
        replay(before, after, proof["ordered_literal_edits"])
        need(len(proof["ordered_literal_edits"]) == item["groups"],
             "exact complete current binding route literal population")
        current_routes.append(dict(role=item["role"], before=proof["before"], after=proof["after"],
            complete_literal_edits=item["groups"], whole_forward=identity(after), whole_inverse=identity(before)))
    need([row["complete_literal_edits"] for row in current_routes] == [8, 7, 9, 1, 1, 12, 1, 1],
         "all40 current common/portable full forward and inverse literals")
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
            family_controls.append(dict(name=label,status="REJECTED",complete_error=str(error)))
        else:
            raise ValueError("changed original seven-family contract accepted")
    need(len(family_controls) == 3, "all three exact source-only preservation controls")
    loaded = []
    def module(pin, label):
        raw = read(pin)
        value = types.ModuleType(label)
        value.__file__ = str(root / pin["path"])
        exec(compile(raw, value.__file__, "exec", dont_inherit=True, optimize=0), value.__dict__)
        loaded.append(pin)
        return value
    prepare = module(fixture["programs"]["prepare"], "owner_pipeline_actual_prepare")
    build = module(fixture["programs"]["build"], "owner_pipeline_actual_build")
    gate = module(fixture["programs"]["gate"], "owner_pipeline_actual_outer_gate")
    admission = module(fixture["dependencies"]["union_source_admission"], "owner_pipeline_actual_source_admission")
    portable = module(fixture["dependencies"]["portable"], "owner_pipeline_actual_portable")
    composer = module(fixture["dependencies"]["candidate_probe_composer"], "owner_pipeline_actual_probe_composer")
    owner_program = module(fixture["dependencies"]["owner_source_controls"], "owner_pipeline_actual_source_controls")
    need(len(loaded) == 7 and all(value.ROOT == root for value in (prepare, build)),
         "all seven complete helper imports and their actual repository roots")
    need(gate.PREFIX == PREFIX and PREFIX + "fixture-input.json" == FIXED["fixture"]["path"],
         "actual gate file-open prefix points at this exact successor fixture")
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
    owner_report_path = Path(owner_report_path).absolute()
    need(owner_report_path.parent == output.parent / "owner-controls"
         and owner_report_path.name == "source-report.json", "same-job fresh owner SOURCE output path")
    owner_raw, owner_fact = physical(owner_report_path, 1 << 24)
    current_owner = decode(owner_raw)
    require_full_current_owner_source(current_owner, fixture)
    predecessor_path = owner_report_path.parent / "predecessor-source" / "source-report.json"
    predecessor_raw, predecessor_fact = physical(predecessor_path, 1 << 24)
    owner = current_owner["complete_original_SOURCE_report"]
    need(encode(owner) == predecessor_raw
         and current_owner["complete_original_SOURCE_report_file"] ==
             dict(path=str(predecessor_path), **identity(predecessor_raw)),
         "whole same-job original SOURCE body equals current complete embedded predecessor")
    need(owner["schema"] == "heptatorch.f64-metadata-owner-preservation.actual-source-admission.v1"
         and owner["status"] == "PASS_ACTUAL_F64_METADATA_OWNER_CPYTHON_SOURCE_ONLY"
         and owner["source_input"] == FIXED["predecessor_owner_input"]
         and owner["component"] == FIXED["predecessor_owner_component"]
         and owner["actual_CPython"] is True and owner["actual_HIA_compiler"] is False
         and owner["actual_native"] is False and owner["actual_Torch"] is False
         and owner["primary_present"] is False and owner["complete_retention_errors"] == []
         and owner["portable_rejection_control_count"] == 10
         and owner["source_classifier_control_count"] == 106
         and owner["source_classifier_positive_count"] == 15
         and owner["source_classifier_fallback_count"] == 91
         and owner["predecessor_source_classifier_control_count"] == 76
         and owner["current_predecessor_complete_inverse_verified"] is True
         and owner["original_Bool_I64_domain_unchanged"] is True
         and owner["changed_source_language"] == "HIA"
         and owner["changed_compilation_unit"] == "owners"
         and owner["arithmetic_core_aggregate_changed"] is False
         and owner["C11_execution_bridge_changed"] is False
         and owner["native_failure_case_reexecuted"] is False
         and owner["original_plan_pin_boundary_control_count"] == 10
         and owner["complete_source_input_count"] == 115,
         "whole fresh actual F64 metadata SOURCE:76 predecessor and126 successor controls")
    for row in owner["complete_source_inputs"]:
        pin = row["pin"]
        read(pin)
        need(facts[pin["path"]]["physical"] == row["physical"],
             "actual prior Owner SOURCE ran against these exact same physical checkout files")
    for row in current_owner["complete_source_inputs"]:
        pin = row["pin"]
        read(pin)
        need(facts[pin["path"]]["physical"] == row["physical"],
             "all131 current float32 SOURCE files have the same complete physical custody")
    route_report = admission.verify_union(root, fixture["union_source_inputs"])
    need(route_report["schema"] == "heptatorch.float32-metadata-owner-preservation.actual-parent-source-admission.v1"
         and route_report["status"] == "PASS_ACTUAL_CPYTHON_SOURCE_ONLY"
         and route_report["candidate_owner_component"] == fixture["owner_component"]
         and route_report["source_construction"] == fixture["source_construction"]
         and route_report["exact_owner_successor_verified"] is True
         and route_report["original_Owner_unchanged"] is False
         and route_report["all63_non_owner_units_unchanged"] is True
         and route_report["whole_four_parent_inverses_and_owner_inverse_verified"] is True
         and route_report["exact_c7_predecessor_verified"] is True
         and route_report["exact_F64_metadata_domain_successor_verified"] is True
         and len(route_report["complete_c7_to_metadata_unit_routes"]) == 64
         and route_report["exact_F64_predecessor_verified"] is True
         and route_report["exact_float32_metadata_domain_successor_verified"] is True
         and len(route_report["complete_f64_to_float32_unit_routes"]) == 64
         and len(route_report["whole_parent_routes"]) == 256
         and len(route_report["complete_current_owner_routes"]) == 64
         and route_report["main"]["all_calls"] == 45478
         and route_report["main"]["external_calls"] == 31889,
         "actual independent complete original four-parent plus exact Owner admission")
    for declared in route_report["complete_input_pins"]:
        need(declared["path"] in registry
             and all(registry[declared["path"]][key] == declared[key] for key in PIN_FIELDS),
             "every unchanged parent-reader input is in the complete physical registry")
    for row in route_report["complete_owner_source_admission"]["complete_source_inputs"]:
        need(facts[row["pin"]["path"]]["physical"] == row["physical"],
             "independent full Owner admission used the same complete original files")
    partial = route_report["complete_owner_source_admission"]
    need(partial["status"] == "PASS_COMPLETE_FLOAT32_OWNER_SOURCE_GRAPH_READBACK_ONLY"
         and partial["controls_requested"] is False
         and partial["full_current_SOURCE_controls_completed"] is False
         and partial["current_source_classifier_control_count"] == 0
         and partial["portable_rejection_control_count"] == 0,
         "real independent current graph verifier returned no full-control qualification")
    mode_controls = []
    try:
        require_full_current_owner_source(partial, fixture)
    except ValueError as error:
        need(str(error) == "complete current float32 Owner SOURCE requires every original202 and current141 controls",
             "exact actual graph-only report rejected at the full SOURCE boundary")
        mode_controls.append(dict(name="actual-False-mode-cannot-satisfy-full-SOURCE", status="REJECTED",
            complete_error=str(error), complete_report_role="complete-source-readmission.json/complete_owner_source_admission",
            complete_report_identity=identity(encode(partial))))
    else:
        raise ValueError("actual graph-only result admitted as complete SOURCE controls")
    need(len(mode_controls) == 1, "one real cross-mode full-source rejection")

    wrong = dict(fixture["union_source_inputs"], sha256="0" * 64)
    try:
        admission.verify_union(root, wrong)
    except ValueError as error:
        need(str(error) == "all three whole successor input identities",
             "exact source-admission input SHA rejection")
        controls.append(dict(name="actual-source-admission-rejects-wrong-input-SHA",
                             status="REJECTED", exception_type=type(error).__name__, complete_error=str(error)))
    else:
        raise ValueError("successor admission accepted a wrong source-input SHA")
    need(len(controls) == 2, "both real unchanged-boundary input rejections")
    saved = {}
    for name, value in (("complete-source-readmission.json", route_report),
                        ("complete-code-fixture-routes.json", routes + current_routes),
                        ("complete-seven-family-ancestry.json", family_binding)):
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
    need(physical(owner_report_path, 1 << 24) == (owner_raw, owner_fact),
         "whole prior fresh Owner SOURCE report remains unchanged")
    need(physical(predecessor_path, 1 << 24) == (predecessor_raw, predecessor_fact),
         "whole original same-job predecessor SOURCE report remains unchanged")
    return dict(schema="heptatorch.float32-metadata-owner-preservation.actual-pipeline-source.v1",
        status="PASS_ACTUAL_FLOAT32_METADATA_OWNER_PIPELINE_SOURCE_ONLY",
        pipeline_input=input_pin, fixture=FIXED["fixture"], complete_inputs=I["files"],
        complete_physical_readbacks=[facts[path] for path in sorted(facts)],
        complete_input_count=len(facts), complete_compiled_python=compiled,
        compiled_python_count=len(compiled), complete_imported_helpers=loaded,
        actual_imported_helper_count=len(loaded), complete_literal_routes=routes + current_routes,
        complete_original_literal_routes=routes, complete_current_binding_routes=current_routes,
        complete_gate_fixed_fixture=gate_fact, actual_gate_prefix=gate.PREFIX,
        complete_input_rejection_controls=controls, input_rejection_control_count=len(controls),
        complete_fresh_owner_source_report=owner_fact,
        complete_source_readmission_outputs=saved,
        complete_parent_routes=256, changed_owner_parent_routes=4,
        complete_current_owner_routes=64, unchanged_units=63,
        main=dict(all_calls=45478,external_calls=31889,definitions=4047,exports=4030),
        probe=dict(all_calls=45486,external_calls=31896,definitions=4048),
        same_job_original_owner_source_controls=202,
        same_job_current_float32_owner_source_controls=141, same_job_all_owner_source_controls=343,
        exact_F64_to_float32_Owner_routes=64,
        complete_current_mode_rejection_controls=mode_controls, current_mode_rejection_count=len(mode_controls),
        complete_original_owner_source_report=predecessor_fact,
        same_job_c7_classifier_controls=76, same_job_metadata_successor_controls=126,
        complete_predecessor_seven_family_source_binding=family_binding,
        complete_family_binding_rejections=family_controls, family_binding_rejection_count=3,
        complete_source_coordinator_derivation=I["program_derivation"],
        exact_c7_to_F64_Owner_routes=64, HIA_support_unit_changed=True,
        C11_execution_bridge_changed=False, arithmetic_4019_core_aggregate_changed=False,
        complete_baseline_SOURCE_admission_code_preserved=True,
        exact_versioned_Owner_and_probe_support_guards=True,
        original_compiler_linker_ELF_stack_limits_preserved=True,
        source_method_replies_are_explicit_fixtures=True,
        actual_CPython=True,actual_HIA_compiler=False,actual_native=False,actual_Torch=False,
        numerical_qualification_transferred=False,full_PyTorch_qualification=False,
        primary_present=False,complete_retention_errors=[])


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--repository", required=True)
    parser.add_argument("--input", required=True)
    parser.add_argument("--input-sha256", required=True)
    parser.add_argument("--owner-source-report", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    root = Path(args.repository).resolve(strict=True)
    out = Path(args.output).absolute()
    need(out == out.resolve() and not out.exists(), "fresh pipeline SOURCE output directory")
    out.mkdir(parents=True)
    report = dict(schema="heptatorch.float32-metadata-owner-preservation.actual-pipeline-source.v1",
        status="FAIL", actual_CPython=True,actual_HIA_compiler=False,actual_native=False,actual_Torch=False,
        primary_present=False,complete_retention_errors=[])
    primary = None
    try:
        raw, unused = physical(root / args.input, 1 << 20)
        need(identity(raw)["sha256"] == args.input_sha256, "whole caller pipeline-input SHA")
        pin = dict(path=args.input, **identity(raw))
        report = run(root, pin, args.owner_source_report, out)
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
            need(physical(path, 1 << 26)[0] == raw, "whole pipeline SOURCE terminal readback")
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
