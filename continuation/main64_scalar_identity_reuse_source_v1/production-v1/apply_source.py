#!/usr/bin/env python3
"""Compose NLL, requires_grad, item/len and __int__ SOURCE byte successors.

Natural run/read retain22 arguments and the same explicit21-argument stage
adapter. C1/C2/C3 are derived in the same call, without extra output trees
or parent stages. The fixed original NLL and attribute proofs remain
separate from the scalar successors. Original physical96 readback, all14
limits,9-stage600-second budget and independent read requirements remain.
"""
from __future__ import annotations
import argparse
import copy
import hashlib
import importlib.util
import inspect
import json
import os
import stat
import sys
import types
from pathlib import Path

PREFIX = "continuation/main64_scalar_identity_reuse_source_v1/production-v1"
SCHEMA = "heptatorch.main64.scalar-frontend.production-input.v1"
PROFILE = "main64-nll-public-api-source-v1"
SOURCE = "tools/current_runtime/source/"
RUNTIME = "tools/current_runtime/source/runtime.hepta"
MANIFEST = "tools/current_runtime/source/manifest.json"
BUILDER = "tools/current_runtime/build.py"
LAYER = "layernorm_interface_r46_v1"
HISTORY_BASENAME = "nll-public-4400-history"
STAGE_BASENAME = "shared-ua-entry"
READ_STATUS = "PASS_COMPLETE_STOPPED_NLL_PUBLIC_API_SOURCE_READBACK"
REPORT_STATUS = "PASS_COMPLETE_NLL_PUBLIC_API_SOURCE_ONLY"
MANIFEST_SUFFIX = "-nll-public-api-v1"
TARGETS = ["classnll3410_backward_check","layernorm_dispatch_saved_failure_r46_v1","publicinspect_typed_body_v1"]
HELPERS = ["nll_saved_failure_owner32_r46_v1","nll_saved_metadata32_r46_v1","nll_saved_weight_metadata32_r46_v1"]
CHANGED_UNITS = ["scan3920v1_15","layernorm_interface_r46_v1","scan3920v1_27"]
PARENT = {"path":"continuation/main64_bn_nll_gather_affine_source_v1/production-v1/apply_source.py","blob_sha":"70a4de8992437a436473fbb04580b8385ef3e242","bytes":53265,"sha256":"bd562dc3d4f4fb63d38129fcf393580030970c42f12674550008137fb920c989"}
PARENT_INPUT = {"path":"continuation/main64_bn_nll_gather_affine_source_v1/production-v1/input.json","blob_sha":"67e25af8816efbea0dadfa3ebdf8d6d8a1870e6a","bytes":324959,"sha256":"45b860969ceca83e76a42411d54cca09a76a007b406d562e1c183e07accba6eb"}
PARENT_READY = {"path":"continuation/main64_bn_nll_gather_affine_source_v1/production-v1/READY-source.json","blob_sha":"45220a4360d1ba3adb992fa38da56f5ec2880e35","bytes":434875,"sha256":"72a231ffcec457140fe372a8c4db6abe72e300ae962eac08003e466f317e5890"}
SOURCE_ARTIFACT_READY = {"path":"continuation/main64_scalar_identity_reuse_source_v1/READY-source-artifact.json","blob_sha":"905ebc524d4bc282b5c4e5b7f5adf075bab88271","bytes":47518,"sha256":"4e1f9458f42826d49b5093653bb669e18a83d5f25d98e8601558eec1b02b620b"}
HOSTED_BINDING = {"path":"continuation/main64_scalar_identity_reuse_source_v1/complete-source-binding.json","blob_sha":"2a85d9f61a196262953a4462c1bb0063d440d0ed","bytes":262176,"sha256":"20403f4122753aeba8818de4d0fc3b8e4566f020fe29a99403386dacb1fadacd"}
PROJECTION = {"path":"continuation/main64_nll_projection_reverse_reuse_v1/candidate/nll_public_projection.py","blob_sha":"a9114f77f8009ac47a16a062829556fed78344b7","bytes":15446,"sha256":"93e9bc3e04b262596373d99b95b4b38b88450e4bfe6760cd6c49db861c5ad359"}
STRUCTURAL_AUDITOR = {"path":"continuation/main64_shared_ua_entry_source_v1/shared_component_projection.py","blob_sha":"155a9d09785d1a035b6848ba6ed0699a6f88ff61","bytes":17796,"sha256":"dbbb16effd9c91d0a64d78efa54564acef69dcc4d49450814de7929d805b4816"}
GRAPH = {"path":"continuation/main64_shared_ua_entry_source_v1/complete_source_graph.py","blob_sha":"350dfde54a95bdddbb817a5285b4515dd113643f","bytes":3031,"sha256":"d7d2ce77a8bb96f5f7b17472cbc5535690e78e61b7056d6f25331ee5c122f3cf"}
OBJECT_PROGRAM = {"path":"continuation/main64_object_layout_observation_v1/original-object-domain-v1/original_object_domain.py","blob_sha":"c2b739923def92411b07c0c3d008218b975405e5","bytes":17652,"sha256":"99ddf72d4122b0333095b09b214e3bfc154d9856cfc17b117212ac2c2ca32e30"}
OBJECT_CONTRACT = {"path":"continuation/f64_normalization_saved24_output_alias_v1/original/CONTRACT.current4211.json","blob_sha":"8adae94bd83449453d4b1a5d626de087443f9568","bytes":70548,"sha256":"fcae320c187f46bb260243b25645386998a0bd5f6fe144924f8033b075898c30"}
RETAINED_CONTRACT_INPUT = {"path":"continuation/main64_object_layout_observation_v1/cold-source-adapter-v1/input.json","blob_sha":"dce6602216b975b0682dc978911f8f1207512ecc","bytes":162504,"sha256":"938fd1337f1505a321f373ba831f8fa63cfe3c415786c3d04757333eda7b634c"}
COMPONENT = {"ready":{"path":"continuation/main64_nll_public_api_component_v1/READY-source-component.json","blob_sha":"64a7dd3d33e183f48d79ded214ac6e8335a47393","bytes":65641,"sha256":"36f83dc1c98be8534686d552f03d3f9db369df2e83badf71025b33e081d453e0"},"derivation":{"path":"continuation/main64_nll_public_api_component_v1/complete-component-derivation.json","blob_sha":"3967d6f80efacd588a521079845eaf48d9a21195","bytes":480940,"sha256":"57b3c8babd76d8626f3075ac25cd862ad99e4f1d053bb3b268eb103a69204a64"},"locators":{"path":"continuation/main64_nll_public_api_component_v1/source-locators.json","blob_sha":"f1442b871c7e13295eb6a2af4d764a8f68f226de","bytes":22120,"sha256":"a6b15ff11900d25cbb350b5256c222adb884f78f3884d35aa39915412874833d"}}
ORIGINAL_LIMITS = {"blocks":2560,"blocks_per_function":256,"functions":256,"image_bytes":16777216,"instructions":8192,"link_bytes":33554432,"object_bytes":1048576,"objects":64,"parameters":16,"results":3,"source_bytes":1048576,"stack_bytes":8388608,"stack_path_bytes":8384512,"stack_reserve_bytes":4096}
NLL_INTERMEDIATE = {"program":{"blob_sha":"7b892d6f4588bf7cd04196be91654f6a7f74a759","bytes":55482,"path":"continuation/main64_nll_projection_reverse_reuse_v1/production-v1/apply_source.py","sha256":"a249c5007bc7328c4c02e59dbe38f9e9c54fe31a9c436f370051ac47583c8327"},"input":{"blob_sha":"9df114c66600e5ee569b7eaf944848c4ee2ac043","bytes":356310,"path":"continuation/main64_nll_projection_reverse_reuse_v1/production-v1/input.json","sha256":"07179dc890365d37aed05ab2c308a253081fda6830d7a97decf73bb729c50038"},"derivation":{"path":"continuation/main64_nll_projection_reverse_reuse_v1/production-v1/complete-source-derivation.json","blob_sha":"7bf3f12bb744fb3ace6831d9563869c99144f188","bytes":1023893,"sha256":"d530740159e7430ebe6f26b17456cba59b0cf3688b6f19b64bfbe2ca6b6fe596"},"source_artifact_ready":{"path":"continuation/main64_nll_public_api_source_v1/READY-source-artifact.json","blob_sha":"6bcfff2c5f29b67ac931e00dcecbe3df9e352886","bytes":172376,"sha256":"c20784e66a9961da37da0c1fe1f58feef44b2a0653d86f72ba17bf25ce96362f"},"hosted_source_binding":{"path":"continuation/main64_nll_public_api_source_v1/complete-source-binding.json","blob_sha":"3337660e8fd90b8d4f107dafd6a839050b0fa0c9","bytes":1018874,"sha256":"e22054bb862e396734798de50f665f3c3bf773a53f54ed451bc89f7d72beb295"},"component":{"ready":{"path":"continuation/main64_nll_public_api_component_v1/READY-source-component.json","blob_sha":"64a7dd3d33e183f48d79ded214ac6e8335a47393","bytes":65641,"sha256":"36f83dc1c98be8534686d552f03d3f9db369df2e83badf71025b33e081d453e0"},"derivation":{"path":"continuation/main64_nll_public_api_component_v1/complete-component-derivation.json","blob_sha":"3967d6f80efacd588a521079845eaf48d9a21195","bytes":480940,"sha256":"57b3c8babd76d8626f3075ac25cd862ad99e4f1d053bb3b268eb103a69204a64"},"locators":{"path":"continuation/main64_nll_public_api_component_v1/source-locators.json","blob_sha":"f1442b871c7e13295eb6a2af4d764a8f68f226de","bytes":22120,"sha256":"a6b15ff11900d25cbb350b5256c222adb884f78f3884d35aa39915412874833d"}},"projection":{"path":"continuation/main64_nll_projection_reverse_reuse_v1/candidate/nll_public_projection.py","blob_sha":"a9114f77f8009ac47a16a062829556fed78344b7","bytes":15446,"sha256":"93e9bc3e04b262596373d99b95b4b38b88450e4bfe6760cd6c49db861c5ad359"}}
ATTRIBUTE_PROJECTION = {"path":"continuation/main64_requires_grad_attribute_source_v1/attribute_projection.py","blob_sha":"a90346c99820ca3c9d575aab23347d7a5ebcb53e","bytes":9863,"sha256":"668aed4af395e93d2798b9b2a459f834cbf99987782fa3a90849793e786aef0b"}
ATTRIBUTE_COMPONENT = {"ready":{"path":"continuation/main64_requires_grad_attribute_component_v1/READY-source-candidate.json","blob_sha":"8c564e278003b1e73a9d6163a3f54f1d6d77309c","bytes":28416,"sha256":"59108146051d88546d967829fc0cf9c84bc2e33260fc838875cc1676ffa3eef8"},"derivation":{"path":"continuation/main64_requires_grad_attribute_component_v1/complete-client-derivation.json","blob_sha":"5e78b84b2ebd59b69374dfe13a49107e1e711335","bytes":47066,"sha256":"085cf5685b462d5d1338d8d8881eecbf841e235ca97c200aa3de9bd6b881b54f"},"client14_manifest":{"path":"continuation/main64_requires_grad_attribute_component_v1/client14-manifest.json","blob_sha":"ad69a1279c8e48a1b534b7fc5f83e77e8ab2cf1d","bytes":19499,"sha256":"c7b08457e7089d2d70d3bc175a4c874434d11a342a07a31f9d3f8cd5b470736c"},"transform":{"path":"continuation/main64_requires_grad_attribute_component_v1/donor/TRANSFORM.py","blob_sha":"96313aa8fc35ecba3c2b80c41fa52a001771c5db","bytes":2280,"sha256":"78cb733e6cb16e43e0371bfea598168a8ebe017302fa8eb98ff9bffd2a8bc9c7"},"main_client":{"path":"continuation/main64_requires_grad_attribute_component_v1/donor/main/_tensor.py","blob_sha":"24a81537b210e01c3975fc94791b54a430dfb9bb","bytes":67232,"sha256":"a69c2d8fcf73dd513a4b5834eff07bfcad133946843645ab87ae06b56611eea5"},"candidate_tensor":{"path":"continuation/main64_requires_grad_attribute_source_v1/after/client/heptatorch/_tensor.py","blob_sha":"2b875970327f83fe0840456995d92ccc6cd1f5e8","bytes":129481,"sha256":"0369eab1b4e4dbf462860f7e9b527beb8e4688c539f9c0abc649ef3bd585448b"},"previous_client_inputs":{"path":"continuation/main64_nll_public_api_source_v1/after/CLIENT_INPUTS.json","blob_sha":"95a543319fc76eeb9bd91a6f08c9e929cb2a74e8","bytes":1650,"sha256":"e5027bcf5c828555853d2c2b1cf8774fd062f5520f5f41497a4018e29b4ebe34"},"candidate_client_inputs":{"path":"continuation/main64_requires_grad_attribute_source_v1/after/CLIENT_INPUTS.json","blob_sha":"fe33508332cc89bfb024565d68a4778f23626b21","bytes":1650,"sha256":"7a8eb591f5bb9acba356505910eb9d79f6602a9c54099878184271265325cff2"}}
NLL_CLIENT_CARRIERS = {"heptatorch/_functional.py":{"path":"continuation/main64_nll_public_api_source_v1/after/client/heptatorch/_functional.py","blob_sha":"3ef8aa3cb79ba85b4b6973024912c7c9c0b0d2e9","bytes":41515,"sha256":"e06ee1b3aa04f0a588b60cffb777f9b8b6794b727e0275c0a8254f2818ce2b4a"},"heptatorch/_tensor.py":{"path":"continuation/main64_nll_public_api_source_v1/after/client/heptatorch/_tensor.py","blob_sha":"8b680a1c27aea6b566a4209383d8f9feacdff68e","bytes":127897,"sha256":"ba4d7e1d018650ca7649cb023cfac474bfa9651a3a9e807b1fcf837a4adc6b01"},"heptatorch/nn.py":{"path":"continuation/main64_nll_public_api_source_v1/after/client/heptatorch/nn.py","blob_sha":"33b2d832c2c0c7d038e0ba2797025e3019fefc76","bytes":84360,"sha256":"b27e46f0d1ec0bf2769f0f509c773b2ba9e9b85421da18fb1c85d34a6b75068e"}}
ATTRIBUTE_INTERMEDIATE = {"program":{"path":"continuation/main64_requires_grad_attribute_source_v1/production-v1/apply_source.py","blob_sha":"39fc19e8e9b7bd74d7ec01927f6bd53311cc999e","bytes":70563,"sha256":"f4f8359e104161300dea64a835f7c94e5c90108234114982ccadad18d528bef1"},"input":{"path":"continuation/main64_requires_grad_attribute_source_v1/production-v1/input.json","blob_sha":"a6cf6de6ea78483f4f0e05fef0e3b98edb0bd13a","bytes":366338,"sha256":"27681e2537e5f12614a94d9b8a1c925e447a7dc88cf293174d39b4177046894a"},"derivation":{"path":"continuation/main64_requires_grad_attribute_source_v1/production-v1/complete-source-derivation.json","blob_sha":"198da2262cb2f85b47610a9dd602b2cb7e57fa2d","bytes":409118,"sha256":"b713b93afd409297f3b938fa870d64b9d53c0d29c43a5677fa4b2e47378222aa"},"ready":{"path":"continuation/main64_requires_grad_attribute_source_v1/production-v1/READY-source.json","blob_sha":"312d20a2a901c42d3741e1109882eaea5507f89c","bytes":44864,"sha256":"d0b7ecf031fe85ede4c844b404b82a91b8cad230933f193aa962125a36e46730"},"source_artifact_ready":{"path":"continuation/main64_requires_grad_attribute_source_v1/READY-source-artifact.json","blob_sha":"04380814fe7b66554f6cb4b87494e91d846ea54b","bytes":31827,"sha256":"708011e6d084a16ee8ce375954ebbeef701503d9ec3cfe22d40fada9e9fcad1b"},"hosted_source_binding":{"path":"continuation/main64_requires_grad_attribute_source_v1/complete-source-binding.json","blob_sha":"b032c860e67b0fd1a5d641b9d058dfc49d7ffe03","bytes":161698,"sha256":"ca16c42029670762fb9e71858a9947b054ea58bbbc34d12ecbe7316c61f25586"}}
SCALAR_PROJECTION = {"path":"continuation/main64_scalar_frontend_source_v1/input-values-identity-reuse-v1/scalar_projection.py","blob_sha":"283bb00364668f1966449532ada00359518937d2","bytes":15183,"sha256":"3d4c2a3c03bd35c3a1e4a77e4837e10db5c13ac87fbc121ae7551c6c62c69c60"}
SCALAR_COMPONENTS = {"item_len":{"ready":{"path":"continuation/main64_item_len_error_component_v1/READY-source-candidate.json","blob_sha":"0df9da99345be23733bb89d25d80d5e7e90dc692","bytes":20258,"sha256":"d1ca698091a7a68d52dcf8a3edb118e56f9a2ef839c8a7e537f1ab777dd9aa0f"},"derivation":{"manifest":{"path":"continuation/main64_item_len_error_component_v1/complete-source-derivation.complete-manifest.json","blob_sha":"e5e1306ed4d60124a2c2eda0548926270469f922","bytes":1157,"sha256":"b4efc3e97da2460b0bd5e614eedce93d82c33363fbfc0c66043d0f098e5ff52c"},"manifest_value":{"schema":"heptatorch.complete-UTF8-derivation-parts.v1","logical":{"path":"continuation/main64_item_len_error_component_v1/complete-source-derivation.json","blob_sha":"f55c83d63be8d8694de5eb23548a39ab5824362b","bytes":502768,"sha256":"afdd94599177dce8059d6bc81a1fc69439b997dad9dbcebee93e59409eb55987"},"whole_blob_created":False,"encoding":"UTF-8","part_count":2,"parts":[{"ordinal":0,"offset":0,"pin":{"path":"continuation/main64_item_len_error_component_v1/derivation-parts/0000.utf8.txt","blob_sha":"caf53a3c6bb4d6ebee7e78df8832e2a94f600ad5","bytes":400000,"sha256":"db80a91edc04f50e3ac553d5a9459d0e9071f749c222181c47ee5b242d8310b8"}},{"ordinal":1,"offset":400000,"pin":{"path":"continuation/main64_item_len_error_component_v1/derivation-parts/0001.utf8.txt","blob_sha":"f3bee0b79f2da7697435149f00efb2bc9cef7145","bytes":102768,"sha256":"c673883a68f16c119ec6d7f20b816adc29861709c095e6f2adf7b01509633e98"}}],"complete_bytes":502768},"offset_field":"offset","identity":{"blob_sha":"f55c83d63be8d8694de5eb23548a39ab5824362b","bytes":502768,"sha256":"afdd94599177dce8059d6bc81a1fc69439b997dad9dbcebee93e59409eb55987"},"parts":[{"path":"continuation/main64_item_len_error_component_v1/derivation-parts/0000.utf8.txt","blob_sha":"caf53a3c6bb4d6ebee7e78df8832e2a94f600ad5","bytes":400000,"sha256":"db80a91edc04f50e3ac553d5a9459d0e9071f749c222181c47ee5b242d8310b8"},{"path":"continuation/main64_item_len_error_component_v1/derivation-parts/0001.utf8.txt","blob_sha":"f3bee0b79f2da7697435149f00efb2bc9cef7145","bytes":102768,"sha256":"c673883a68f16c119ec6d7f20b816adc29861709c095e6f2adf7b01509633e98"}]},"client14_manifest":{"path":"continuation/main64_item_len_error_component_v1/client14-manifest.json","blob_sha":"68351c2e3e0b7e77e5e7b049cd262798a9987408","bytes":33828,"sha256":"da048d06003e4f9e10debd432a8175902375272e987a216a0e2071bd3841cf3c"},"item_donor":{"path":"continuation/main64_item_len_error_component_v1/donor/item/TRANSFORM.py","blob_sha":"2bdbccba63e410c38df2a1971a9e07bb6f358272","bytes":1551,"sha256":"f89c6c689fdcfa5ab941f335a111d5adae3a03bdd10c264f0550e74950e15ed4"},"len_donor":{"path":"continuation/main64_item_len_error_component_v1/donor/len/TRANSFORM.py","blob_sha":"3c5491cc4427d34a5d87eb9beca401f9dd00da25","bytes":878,"sha256":"c6b0a8ea8780fa5389aa01bed67e23e17cd003f1bf0348cd308b29e17b529811"},"after_tensor":{"path":"continuation/main64_item_len_error_component_v1/after/client/heptatorch/_tensor.py","blob_sha":"1eac7c2afb87e65ba44ffd483674d0885535e636","bytes":129511,"sha256":"fcc1b67043c1f1fa6b3582500e6f61fa311f9e0208e16c48b988e13cd0f0f987"}},"int":{"ready":{"path":"continuation/main64_int_scalar_component_v1/READY-source-candidate.json","blob_sha":"164a0b66e0a29fd76a8f9a552f5ab1d165323f8c","bytes":15728,"sha256":"292803750b93a59a9fa415ef2b79564c96e40def2145e58e7289545c97175ad5"},"derivation":{"manifest":{"path":"continuation/main64_int_scalar_component_v1/complete-source-derivation.complete-manifest.json","blob_sha":"1787aa95adcc7a13c0c44dd9e4b70a0790be3e75","bytes":1182,"sha256":"dee8960768c1753840c141b6512d7753b87fbc9e2fc48c964832fa4b40bf58b9"},"manifest_value":{"schema":"heptatorch.complete-UTF8-physical-parts.v1","logical_path":"continuation/main64_int_scalar_component_v1/complete-source-derivation.json","whole_identity":{"blob_sha":"fd8f34764e987c8f881faa3d811869904e466793","bytes":432279,"sha256":"658a932e42341d9d7e289986d345fda0960a1028087671ee8e4259828972c2a1"},"parts":[{"ordinal":0,"byte_offset":0,"pin":{"path":"continuation/main64_int_scalar_component_v1/derivation-parts/0000.utf8.txt","blob_sha":"bd1948bbe270f5ff6bc6a568f08fa2d3af206eee","bytes":400000,"sha256":"b45647c1cb365ef726de04f3af1c257bc930ac3f99c29297eefec76b85cbc89a"}},{"ordinal":1,"byte_offset":400000,"pin":{"path":"continuation/main64_int_scalar_component_v1/derivation-parts/0001.utf8.txt","blob_sha":"e33aef94664338ec903fb8aa0311b2b88b71dc69","bytes":32279,"sha256":"23099ae60673101259b5a6b2f48861d49451cf14a2e579f7835bbb0b74bacbab"}}],"whole_forward_join_verified":True,"partial_body_not_substituted":True,"logical_whole_blob_created":False},"offset_field":"byte_offset","identity":{"blob_sha":"fd8f34764e987c8f881faa3d811869904e466793","bytes":432279,"sha256":"658a932e42341d9d7e289986d345fda0960a1028087671ee8e4259828972c2a1"},"parts":[{"path":"continuation/main64_int_scalar_component_v1/derivation-parts/0000.utf8.txt","blob_sha":"bd1948bbe270f5ff6bc6a568f08fa2d3af206eee","bytes":400000,"sha256":"b45647c1cb365ef726de04f3af1c257bc930ac3f99c29297eefec76b85cbc89a"},{"path":"continuation/main64_int_scalar_component_v1/derivation-parts/0001.utf8.txt","blob_sha":"e33aef94664338ec903fb8aa0311b2b88b71dc69","bytes":32279,"sha256":"23099ae60673101259b5a6b2f48861d49451cf14a2e579f7835bbb0b74bacbab"}]},"client14_manifest":{"path":"continuation/main64_int_scalar_component_v1/client14-manifest.json","blob_sha":"028bdfebe7e7e8fe4609b6cf811a25913ef09d5c","bytes":18736,"sha256":"71985322feb107e8c05bcd5b064573dd63b710a229c1e114f72409166425c389"},"donor":{"path":"continuation/main64_int_scalar_component_v1/donor/TRANSFORM.py","blob_sha":"3625e76d0a00fb3cee3d1c7496d64e87b919bee4","bytes":1747,"sha256":"511bbf74c0809c515a1cca296adc46207879c1024c0fb072aaec95327cf7dbf7"},"after_tensor":{"path":"continuation/main64_int_scalar_component_v1/after/client/heptatorch/_tensor.py","blob_sha":"a677ad6eb0d08083c5121741559caab2a4431ecd","bytes":130239,"sha256":"da3da0aa7eabb4cab5f3e4a9a4a92e04d1276118484f390e7ae0755dd1b63f2a"}}}
SCALAR_BODIES = {"C2_tensor":{"path":"continuation/main64_requires_grad_attribute_source_v1/after/client/heptatorch/_tensor.py","blob_sha":"2b875970327f83fe0840456995d92ccc6cd1f5e8","bytes":129481,"sha256":"0369eab1b4e4dbf462860f7e9b527beb8e4688c539f9c0abc649ef3bd585448b"},"C3_tensor":{"path":"continuation/main64_item_len_error_component_v1/after/client/heptatorch/_tensor.py","blob_sha":"1eac7c2afb87e65ba44ffd483674d0885535e636","bytes":129511,"sha256":"fcc1b67043c1f1fa6b3582500e6f61fa311f9e0208e16c48b988e13cd0f0f987"},"C4_tensor":{"path":"continuation/main64_scalar_frontend_source_v1/after/client/heptatorch/_tensor.py","blob_sha":"a677ad6eb0d08083c5121741559caab2a4431ecd","bytes":130239,"sha256":"da3da0aa7eabb4cab5f3e4a9a4a92e04d1276118484f390e7ae0755dd1b63f2a"},"C2_inputs":{"path":"continuation/main64_requires_grad_attribute_source_v1/after/CLIENT_INPUTS.json","blob_sha":"fe33508332cc89bfb024565d68a4778f23626b21","bytes":1650,"sha256":"7a8eb591f5bb9acba356505910eb9d79f6602a9c54099878184271265325cff2"},"C3_inputs":{"path":"continuation/main64_scalar_frontend_source_v1/intermediate/item-len/CLIENT_INPUTS.json","blob_sha":"bfaee9a60948ec64c6a48a68f9b815a32a31ccc9","bytes":1650,"sha256":"ea5a6e188d0b0c6d2a35b1411a7e5cf307dbf8a783668045356c8adde3f1a8cf"},"C4_inputs":{"path":"continuation/main64_scalar_frontend_source_v1/after/CLIENT_INPUTS.json","blob_sha":"796a23dad0f86dcf805db9c6f6899b91e8ad992a","bytes":1650,"sha256":"b4b6c4cbef39bffc222caf19bec5062bed0ae3b3b4bca5bac27f4cbfafc14ccd"},"item_donor":{"path":"continuation/main64_item_len_error_component_v1/donor/item/TRANSFORM.py","blob_sha":"2bdbccba63e410c38df2a1971a9e07bb6f358272","bytes":1551,"sha256":"f89c6c689fdcfa5ab941f335a111d5adae3a03bdd10c264f0550e74950e15ed4"},"len_donor":{"path":"continuation/main64_item_len_error_component_v1/donor/len/TRANSFORM.py","blob_sha":"3c5491cc4427d34a5d87eb9beca401f9dd00da25","bytes":878,"sha256":"c6b0a8ea8780fa5389aa01bed67e23e17cd003f1bf0348cd308b29e17b529811"},"int_donor":{"path":"continuation/main64_int_scalar_component_v1/donor/TRANSFORM.py","blob_sha":"3625e76d0a00fb3cee3d1c7496d64e87b919bee4","bytes":1747,"sha256":"511bbf74c0809c515a1cca296adc46207879c1024c0fb072aaec95327cf7dbf7"}}

def require(ok, message):
    if not ok:
        raise ValueError(message)



def identity(raw):
    return {"blob_sha": hashlib.sha1(b"blob " + str(len(raw)).encode()
                                    + b"\0" + raw).hexdigest(),
            "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}



def initial_read(path, pin):
    require(not path.is_symlink() and path.is_file(), "regular initial file")
    with path.open("rb") as stream:
        before = os.fstat(stream.fileno())
        raw = stream.read()
        after = os.fstat(stream.fileno())
    fields = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size",
              "st_mtime_ns", "st_ctime_ns")
    require(stat.S_ISREG(before.st_mode) and before.st_nlink == 1
            and all(getattr(before, k) == getattr(after, k)
                    == getattr(path.lstat(), k) for k in fields),
            "initial complete file remained fixed")
    require(identity(raw) == {k: pin[k] for k in ("blob_sha", "bytes", "sha256")},
            "complete fixed initial program identity")
    return raw



def module(raw, path, name):
    value = types.ModuleType(name)
    value.__file__ = str(path)
    exec(compile(raw, str(path), "exec"), value.__dict__)
    return value


def scalar_roles():
    pins = [*ATTRIBUTE_INTERMEDIATE.values(), SCALAR_PROJECTION, *SCALAR_BODIES.values()]
    for component in SCALAR_COMPONENTS.values():
        pins.extend((component["ready"], component["client14_manifest"],
                     component["derivation"]["manifest"], *component["derivation"]["parts"]))
        for name in ("item_donor", "len_donor", "donor", "after_tensor"):
            if name in component:
                pins.append(component[name])
    return pins


def require_bound():
    pins = [PARENT, PARENT_INPUT, PARENT_READY, SOURCE_ARTIFACT_READY,
            HOSTED_BINDING, PROJECTION, STRUCTURAL_AUDITOR, GRAPH,
            OBJECT_PROGRAM, OBJECT_CONTRACT, RETAINED_CONTRACT_INPUT,
            COMPONENT["ready"], COMPONENT["derivation"], COMPONENT["locators"],
            NLL_INTERMEDIATE["program"], NLL_INTERMEDIATE["input"],
            NLL_INTERMEDIATE["derivation"], NLL_INTERMEDIATE["source_artifact_ready"],
            NLL_INTERMEDIATE["hosted_source_binding"], ATTRIBUTE_PROJECTION,
            *ATTRIBUTE_COMPONENT.values(), *NLL_CLIENT_CARRIERS.values(), *scalar_roles()]
    for pin in pins:
        require(type(pin) is dict and set(pin) == {"path", "blob_sha", "bytes", "sha256"}
                and len(pin["blob_sha"]) == 40 and len(pin["sha256"]) == 64
                and type(pin["bytes"]) is int and pin["bytes"] > 0,
                "actual complete parent, component and SOURCE authorities")


def bind(repository, input_path, input_sha256):
    require_bound()
    root = Path(repository).resolve(strict=True)
    path = root / PARENT["path"]
    P = module(initial_read(path, PARENT), path, "unchanged_complete_SOURCE4400_parent")
    binding4400 = P.bind(root, root / PARENT_INPUT["path"], PARENT_INPUT["sha256"])
    require(len(binding4400) == 6 and binding4400[0] == root,
            "real complete six-slot SOURCE4400 binding")
    R = binding4400[2]
    path = Path(input_path).resolve(strict=True)
    require(path == R.relative(root, PREFIX + "/input.json"), "fixed new production input")
    raw, input_fact = R.complete(path)
    require(identity(raw)["sha256"] == input_sha256, "complete actual input SHA")
    I = R.decode(raw)
    require(I["schema"] == SCHEMA and I["profile"] == PROFILE and I["execution_ready"] is True
            and R.same(I["parent_program"], PARENT) and R.same(I["parent_input"], PARENT_INPUT)
            and R.same(I["parent_ready"], PARENT_READY)
            and R.same(I["source_artifact_ready"], SOURCE_ARTIFACT_READY)
            and R.same(I["hosted_source_binding"], HOSTED_BINDING)
            and R.same(I["component"], COMPONENT) and R.same(I["projection"], PROJECTION)
            and R.same(I["structural_auditor"], STRUCTURAL_AUDITOR) and R.same(I["graph"], GRAPH)
            and R.same(I["nll_intermediate"], NLL_INTERMEDIATE)
            and R.same(I["attribute_projection"], ATTRIBUTE_PROJECTION)
            and R.same(I["attribute_component"], ATTRIBUTE_COMPONENT)
            and R.same(I["original_NLL_three_client_carriers"], NLL_CLIENT_CARRIERS)
            and R.same(I["attribute_intermediate"], ATTRIBUTE_INTERMEDIATE)
            and R.same(I["scalar_projection"], SCALAR_PROJECTION)
            and R.same(I["scalar_components"], SCALAR_COMPONENTS)
            and R.same(I["scalar_bodies"], SCALAR_BODIES),
            "explicit whole SOURCE4400 parent and new NLL authorities")
    program = R.relative(root, I["program"]["path"])
    R.complete(program, I["program"])
    require(program.resolve(strict=True) == Path(__file__).resolve(strict=True),
            "entire actually executing successor program")
    paths = [pin["path"] for pin in I["files"]]
    require(len(paths) == len(set(paths)) == I["file_count"]
            and sum(pin["bytes"] for pin in I["files"]) == I["full_file_bytes"]
            and sum(pin["path"].endswith(".py") for pin in I["files"]) == I["python_files"],
            "whole runtime inventory, byte total and Python count")
    fixed = {pin["path"]: pin for pin in I["files"]}
    for pin in binding4400[4]["files"]:
        require(pin["path"] in fixed and R.same(fixed[pin["path"]], pin),
                "every complete original4400 dependency remains exact")
    roles = [PARENT, PARENT_INPUT, PARENT_READY, SOURCE_ARTIFACT_READY, HOSTED_BINDING,
             PROJECTION, STRUCTURAL_AUDITOR, GRAPH, OBJECT_PROGRAM, OBJECT_CONTRACT,
             RETAINED_CONTRACT_INPUT, I["derivation"], COMPONENT["ready"],
             COMPONENT["derivation"], COMPONENT["locators"],
             NLL_INTERMEDIATE["program"], NLL_INTERMEDIATE["input"],
             NLL_INTERMEDIATE["derivation"], NLL_INTERMEDIATE["source_artifact_ready"],
             NLL_INTERMEDIATE["hosted_source_binding"], ATTRIBUTE_PROJECTION,
             *ATTRIBUTE_COMPONENT.values(), *NLL_CLIENT_CARRIERS.values(), *scalar_roles()]
    for pin in roles:
        require(pin["path"] in fixed and R.same(fixed[pin["path"]], pin),
                "every fixed role appears in the actual runtime")
    nll_raw, _ = R.complete(R.relative(root, NLL_INTERMEDIATE["input"]["path"]),
                            NLL_INTERMEDIATE["input"])
    nll_input = R.decode(nll_raw)
    require(R.same(nll_input["program"], NLL_INTERMEDIATE["program"])
            and R.same(nll_input["derivation"], NLL_INTERMEDIATE["derivation"])
            and R.same(nll_input["parent_program"], PARENT)
            and R.same(nll_input["parent_input"], PARENT_INPUT)
            and R.same(nll_input["source_artifact_ready"], NLL_INTERMEDIATE["source_artifact_ready"])
            and R.same(nll_input["hosted_source_binding"], NLL_INTERMEDIATE["hosted_source_binding"])
            and R.same(nll_input["component"], COMPONENT)
            and R.same(nll_input["projection"], PROJECTION),
            "whole fixed NLL input remains the independently derived intermediate authority")
    for pin in nll_input["files"]:
        require(pin["path"] in fixed and R.same(fixed[pin["path"]], pin),
                "every original NLL runtime dependency remains complete and unchanged")
    attribute_raw, _ = R.complete(R.relative(root, ATTRIBUTE_INTERMEDIATE["input"]["path"]),
                                  ATTRIBUTE_INTERMEDIATE["input"])
    attribute_input = R.decode(attribute_raw)
    require(R.same(attribute_input["program"], ATTRIBUTE_INTERMEDIATE["program"])
            and R.same(attribute_input["derivation"], ATTRIBUTE_INTERMEDIATE["derivation"])
            and R.same(attribute_input["source_artifact_ready"], ATTRIBUTE_INTERMEDIATE["source_artifact_ready"])
            and R.same(attribute_input["hosted_source_binding"], ATTRIBUTE_INTERMEDIATE["hosted_source_binding"])
            and R.same(attribute_input["parent_program"], PARENT)
            and R.same(attribute_input["parent_input"], PARENT_INPUT)
            and R.same(attribute_input["nll_intermediate"], NLL_INTERMEDIATE)
            and R.same(attribute_input["attribute_projection"], ATTRIBUTE_PROJECTION)
            and R.same(attribute_input["attribute_component"], ATTRIBUTE_COMPONENT),
            "complete original attribute input remains C2, not relabelled as C4")
    for pin in attribute_input["files"]:
        require(pin["path"] in fixed and R.same(fixed[pin["path"]], pin),
                "every original attribute runtime dependency remains exact")
    for pin in I["files"]:
        R.complete(R.relative(root, pin["path"]), pin)
    require(R.same(I["original14_limits"], ORIGINAL_LIMITS)
            and R.same(R.LIMITS, ORIGINAL_LIMITS) and len(R.LIMITS) == 14,
            "all fourteen original toolchain limits unchanged")
    require(sys.version_info[:2] == (3, 12) and sys.flags.isolated
            and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,
            "actual CPython3.12 -I -S -B with assertions enabled")
    return root, P, R, binding4400, I, input_fact


def services(P, binding4400):
    require(len(binding4400) == 6 and len(binding4400[3]) == 6,
            "actual SOURCE4400 and shared-UA bindings")
    return P.services(binding4400[1], binding4400[3])


def pin_occurs(value, pin, R):
    if type(value) is dict:
        if all(k in value for k in ("blob_sha", "bytes", "sha256")):
            if all(value[k] == pin[k] for k in ("blob_sha", "bytes", "sha256")):
                return True
        return any(pin_occurs(v, pin, R) for v in value.values())
    if type(value) is list:
        return any(pin_occurs(v, pin, R) for v in value)
    return False


def fixed_logical(take, R, descriptor):
    if "whole" in descriptor:
        raw = take(descriptor["whole"])
    else:
        manifest = R.decode(take(descriptor["parts_manifest"]))
        require(manifest["schema"] == "heptatorch.complete-utf8-parts.v1"
                and R.same(manifest["original"], descriptor["identity"])
                and R.same(manifest["parts"], descriptor["parts"]),
                "entire physical parts manifest matches the logical authority")
        pieces, offset = [], 0
        for ordinal, row in enumerate(descriptor["parts"]):
            require(row["ordinal"] == ordinal and row["byte_offset"] == offset,
                    "complete ordered logical byte coverage")
            part = take(row["pin"])
            require(len(part) == row["pin"]["bytes"], "whole physical part length")
            pieces.append(part)
            offset += len(part)
        raw = b"".join(pieces)
        require(offset == len(raw) == descriptor["identity"]["bytes"],
                "no missing, duplicated or trailing logical bytes")
    require(R.same(identity(raw), descriptor["identity"]), "all logical three identities")
    return raw


def read_components(root, A, R, I, D, facts):
    fixed = {pin["path"]: pin for pin in I["files"]}

    def take(pin):
        require(pin["path"] in fixed and R.same(fixed[pin["path"]], pin),
                "every whole authority is in the actual runtime")
        return A.fixed(root, R, pin, facts)

    ready = R.decode(take(COMPONENT["ready"]))
    CD = R.decode(take(COMPONENT["derivation"]))
    require(pin_occurs(ready, COMPONENT["derivation"], R)
            and R.same(CD["fixed_current_source_input"], PARENT_INPUT)
            and R.same(CD["original_fourteen_limits"], ORIGINAL_LIMITS)
            and CD["original_case_population_changed"] is False,
            "exact existing component and unchanged original case/limit domains")
    for pin in CD["original_sources"].values():
        take(pin)
    for pin in D["component"]["artifacts"].values():
        take(pin)
    K = A.module(take(PROJECTION), root / PROJECTION["path"],
                 "complete_NLL_public_API_forward_inverse")
    T = A.module(take(STRUCTURAL_AUDITOR), root / STRUCTURAL_AUDITOR["path"],
                 "unchanged_complete_HIA_SSA_edge_auditor")
    G = A.module(take(GRAPH), root / GRAPH["path"],
                 "unchanged_complete_unpruned_source_graph")
    return CD, K, T, G, take


def construct_nll_intermediate(root, P, R, binding4400, I, recovery_output, source_output,
              client_output, adamw_output, fourteen_output, conv_output,
              remaining_output, parameters_output, pool_output, dropout_output,
              gather_output, pure_shrink_output, batchnorm_output, closed_round_output,
              parent4400_output):
    HOSTED_BINDING = NLL_INTERMEDIATE["hosted_source_binding"]
    SOURCE_ARTIFACT_READY = NLL_INTERMEDIATE["source_artifact_ready"]
    previous = (recovery_output, source_output, client_output, adamw_output, fourteen_output,
                conv_output, remaining_output, parameters_output, pool_output, dropout_output,
                gather_output, pure_shrink_output, batchnorm_output, closed_round_output)
    parent = P.read_stage(*binding4400, *previous, parent4400_output)
    require(parent["status"] == P.READ_STATUS and parent["profile"] == P.PROFILE
            and parent["public_source_merge_complete"] is True
            and parent["qualification_transferred"] is False,
            "original complete SOURCE4400 stage reader runs first")
    A, C = services(P, binding4400)
    facts = {}
    D = R.decode(A.fixed(root, R, I["derivation"], facts))
    SD = R.decode(A.fixed(root, R, HOSTED_BINDING, facts))
    SR = R.decode(A.fixed(root, R, SOURCE_ARTIFACT_READY, facts))
    PD = R.decode(A.fixed(root, R, D["parent_derivation"], facts))
    require(D["profile"] == PROFILE and R.same(D["parent_program"], PARENT)
            and R.same(D["parent_input"], PARENT_INPUT) and R.same(D["parent_ready"], PARENT_READY)
            and R.same(D["hosted_source_binding"], HOSTED_BINDING)
            and R.same(D["source_artifact_ready"], SOURCE_ARTIFACT_READY)
            and R.same(D["parent_derivation"], binding4400[4]["derivation"])
            and R.same(SD["parent"]["program"], PARENT)
            and R.same(SD["parent"]["input"], PARENT_INPUT)
            and R.same(SD["parent"]["ready"], PARENT_READY)
            and R.same(SD["parent"]["derivation"], D["parent_derivation"]),
            "entire original parent and independently constructed SOURCE bindings")
    expected_keys = sorted(set(SD) - {"schema", "status",
                                     "production_SOURCE_program", "production_input"})
    require(D["retained_hosted_binding_keys"] == expected_keys,
            "all complete hosted binding fields retained")
    for key in expected_keys:
        require(R.same(D[key], SD[key]), "entire fixed SOURCE field " + key)
    require(SR["status"] == "PASS_COMPLETE_HOSTED_SOURCE_CONSTRUCTION_ONLY"
            and SR["source_artifact_complete"] is True and SR["execution_ready"] is False
            and R.same(SR["complete_source_binding"], HOSTED_BINDING)
            and R.same(SR["after_runtime"], D["after_runtime"])
            and R.same(SR["after_counts"], D["after_counts"])
            and R.same(SR["source82"], D["source82_after"])
            and R.same(SR["client14"], D["client14_after"])
            and R.same(SR["original14_limits"], ORIGINAL_LIMITS),
            "complete pure-source artifact is exact and gives no execution qualification")
    require(R.same(PD["source82_after"], D["source82_before"])
            and R.same(PD["client14"], D["client14_before"])
            and R.same(PD["after_runtime"], D["before_runtime"])
            and R.same(PD["after_counts"], D["before_counts"])
            and R.same(parent["report"]["value"]["source_runtime"], D["before_runtime"])
            and R.same(parent["report"]["value"]["whole_client14"], D["client14_before"])
            and R.same(binding4400[4]["client14"], D["client14_before"]),
            "whole original4400 source and old14 remain actual historical authorities")
    before = A.whole_tree(R, parent4400_output / "source82", D["source82_before"])
    old_client = A.whole_tree(R, parent4400_output / "client14", D["client14_before"])
    require(len(before) == 82 and len(old_client) == 14
            and set(before) == set(D["source82_after"])
            and set(old_client) == set(D["client14_after"]),
            "complete actual before/after source and client domains")
    require(R.same(I["source_runtime"], D["after_runtime"])
            and R.same(I["source_counts"], D["after_counts"])
            and R.same(I["source82"], D["source82_after"])
            and R.same(I["client14"], D["client14_after"])
            and R.same(D["client14"], D["client14_after"])
            and R.same(D["original14_limits"], ORIGINAL_LIMITS)
            and D["manifest_name_suffix"] == MANIFEST_SUFFIX,
            "actual input, component successor and all original limits agree")
    B = A.module(before[BUILDER], parent4400_output / "source82" / BUILDER,
                 "NLL_unchanged_original_builder")
    require(R.same(B.LIMITS, ORIGINAL_LIMITS), "entire original builder limits")
    CD, K, T, G, take = read_components(root, A, R, I, D, facts)
    F = R.decode(fixed_logical(take, R, D["complete_finding"]))
    require(F["status"] == "PASS_COMPLETE_HOSTED_SOURCE_CONSTRUCTION_ONLY"
            and F["profile"] == PROFILE and F["qualification_transferred"] is False,
            "whole hosted finding with explicit source-only scope")
    for key in ("source82_before", "source82_after", "client14_before", "client14_after",
                "before_counts", "after_counts", "module_plan", "changed_functions",
                "added_functions", "source_deltas", "current_complete_callers",
                "full_logical_call_edge_changes", "original_object_domain_before",
                "original_object_domain_after"):
        require(R.same(F[key], D[key]), "whole original finding field " + key)
    after, client, projection = K.project_components(
        B, R, before, old_client, CD, take, identity, MANIFEST_SUFFIX)
    def canonical_operations(rows, unit):
        fields = ("kind", "path", "before", "after", "body", "name") if unit else (
            "kind", "before", "after", "body")
        return [{key: row[key] for key in fields if key in row} for row in rows]
    require(R.same(canonical_operations(projection["whole_unit_operations"], True),
                   canonical_operations(F["complete_forward_and_inverse"]["unit_edits"], True))
            and R.same(canonical_operations(projection["whole_aggregate_operations"], False),
                       canonical_operations(F["complete_forward_and_inverse"]["aggregate_edits"], False)),
            "all complete native forward operations match independent whole construction")
    require(R.same({n: identity(raw) for n, raw in after.items()}, D["source82_after"])
            and R.same({n: identity(raw) for n, raw in client.items()}, D["client14_after"])
            and sorted(n for n in before if before[n] != after[n]) == D["changed_source_paths"]
            and sum(before[n] == after[n] for n in before) == 73
            and sorted(n for n in old_client if old_client[n] != client[n]) == D["changed_clients"]
            and sum(old_client[n] == client[n] for n in old_client) == 11,
            "every whole successor identity with exactly nine source and three current client changes")
    require(set(D["candidate_carriers"]) == set(D["changed_source_paths"]),
            "complete nine-path candidate domain")
    for name, carrier in D["candidate_carriers"].items():
        require(R.same(carrier["identity"], D["source82_after"][name])
                and fixed_logical(take, R, carrier) == after[name],
                "whole fixed candidate carrier equals recomputed current bytes")
    for row in F["complete_forward_and_inverse"]["source82_client_whole_replacements"]:
        require(before[row["source_path"]] == row["before_source82_body"].encode("utf-8")
                and after[row["source_path"]] == row["after_body"].encode("utf-8")
                and after[row["source_path"]] == client[row["current_client_path"]],
                "full original13 and current14 replacement endpoints remain separate")
    retained = R.decode(take(RETAINED_CONTRACT_INPUT))
    require(R.same(D["retained68"]["input"], RETAINED_CONTRACT_INPUT)
            and retained["retained_commit"] == D["retained68"]["commit"]
            and retained["retained_tree"] == D["retained68"]["tree"]
            and R.same(retained["retained_files"], D["retained68"]["files"])
            and len(retained["retained_files"]) == 68
            and R.same(retained["limits"], ORIGINAL_LIMITS),
            "entire original retained68 descriptors and cold limits unchanged")
    return before, after, client, D, PD, (CD, K, T, G, take, F), parent, facts, projection


def construct_attribute_intermediate(root, P, R, binding4400, I, recovery_output, source_output,
              client_output, adamw_output, fourteen_output, conv_output,
              remaining_output, parameters_output, pool_output, dropout_output,
              gather_output, pure_shrink_output, batchnorm_output, closed_round_output,
              parent4400_output):
    SOURCE_ARTIFACT_READY = ATTRIBUTE_INTERMEDIATE["source_artifact_ready"]
    HOSTED_BINDING = ATTRIBUTE_INTERMEDIATE["hosted_source_binding"]
    A, C = services(P, binding4400)
    binding_facts = {}
    nll_input = R.decode(A.fixed(root, R, NLL_INTERMEDIATE["input"], binding_facts))
    require(R.same(nll_input["program"], NLL_INTERMEDIATE["program"])
            and R.same(nll_input["derivation"], NLL_INTERMEDIATE["derivation"])
            and R.same(nll_input["parent_program"], PARENT)
            and R.same(nll_input["parent_input"], PARENT_INPUT)
            and R.same(nll_input["component"], COMPONENT)
            and R.same(nll_input["projection"], PROJECTION),
            "fresh complete original NLL input before the same-call intermediate construction")
    before, intermediate, intermediate_clients, D, PD, components, parent, facts, nll_projection = (
        construct_nll_intermediate(
            root, P, R, binding4400, nll_input, recovery_output, source_output,
            client_output, adamw_output, fourteen_output, conv_output, remaining_output,
            parameters_output, pool_output, dropout_output, gather_output,
            pure_shrink_output, batchnorm_output, closed_round_output, parent4400_output))
    facts.update(binding_facts)
    fixed = {pin["path"]: pin for pin in I["files"]}

    def take(pin):
        require(pin["path"] in fixed and R.same(fixed[pin["path"]], pin),
                "each new attribute authority is an exact member of the complete runtime")
        return A.fixed(root, R, pin, facts)

    SD = R.decode(take(HOSTED_BINDING))
    SR = R.decode(take(SOURCE_ARTIFACT_READY))
    AD = R.decode(take(I["derivation"]))
    attribute_ready = R.decode(take(ATTRIBUTE_COMPONENT["ready"]))
    attribute_derivation = R.decode(take(ATTRIBUTE_COMPONENT["derivation"]))
    attribute_manifest = R.decode(take(ATTRIBUTE_COMPONENT["client14_manifest"]))
    require(SD["schema"] == "heptatorch.main64.requires-grad-attribute.source-binding.v1"
            and SD["status"] == "BOUND_CLIENT_ONLY_SOURCE_NOT_EXECUTED"
            and SD["qualification_transferred"] is False
            and R.same(SD["original_nll"], NLL_INTERMEDIATE)
            and R.same(SD["projection"], ATTRIBUTE_PROJECTION)
            and R.same(SD["attribute_component"], ATTRIBUTE_COMPONENT)
            and R.same(SD["original_NLL_three_client_carriers"], NLL_CLIENT_CARRIERS)
            and R.same(SD["source82_before"], D["source82_after"])
            and R.same(SD["client14_before"], D["client14_after"])
            and R.same(SD["source82_after"], I["source82"])
            and R.same(SD["client14_after"], I["client14"])
            and R.same(SD["source_runtime"], D["after_runtime"])
            and R.same(SD["before_counts"], D["after_counts"])
            and R.same(SD["after_counts"], D["after_counts"])
            and R.same(SD["original14_limits"], ORIGINAL_LIMITS),
            "explicit original NLL intermediate and final attribute domains")
    require(AD["schema"] == "heptatorch.main64.requires-grad-attribute.production-derivation.v1"
            and R.same(AD["program"], I["program"])
            and R.same(AD["nll_intermediate"], NLL_INTERMEDIATE)
            and R.same(AD["hosted_source_binding"], HOSTED_BINDING)
            and R.same(AD["source_artifact_ready"], SOURCE_ARTIFACT_READY)
            and R.same(AD["attribute_projection"], ATTRIBUTE_PROJECTION)
            and R.same(AD["attribute_component"], ATTRIBUTE_COMPONENT)
            and R.same(AD["source82_before"], SD["source82_before"])
            and R.same(AD["source82_after"], SD["source82_after"])
            and R.same(AD["client14_before"], SD["client14_before"])
            and R.same(AD["client14_after"], SD["client14_after"])
            and R.same(AD["source13_before"], SD["source13_before"])
            and R.same(AD["source13_after"], SD["source13_after"])
            and R.same(AD["after_runtime"], D["after_runtime"])
            and R.same(AD["after_counts"], D["after_counts"])
            and R.same(AD["original14_limits"], ORIGINAL_LIMITS),
            "whole new production derivation binds exact intermediate and final SOURCE values")
    require(SR["status"] == "BOUND_COMPLETE_CLIENT_ONLY_SOURCE_NOT_EXECUTED"
            and SR["source_artifact_bindings_complete"] is True
            and SR["execution_ready"] is False
            and R.same(SR["complete_source_binding"], HOSTED_BINDING)
            and R.same(SR["source82"], I["source82"])
            and R.same(SR["client14"], I["client14"])
            and R.same(SR["after_runtime"], I["source_runtime"])
            and R.same(SR["after_counts"], I["source_counts"])
            and R.same(SR["original14_limits"], ORIGINAL_LIMITS)
            and pin_occurs(attribute_ready, ATTRIBUTE_COMPONENT["derivation"], R)
            and pin_occurs(attribute_ready, ATTRIBUTE_COMPONENT["client14_manifest"], R),
            "complete fixed source bindings carry no Python, native or numerical qualification")
    projector = A.module(take(ATTRIBUTE_PROJECTION), root / ATTRIBUTE_PROJECTION["path"],
                         "fixed_requires_grad_attribute_projection")
    transformer = A.module(take(ATTRIBUTE_COMPONENT["transform"]),
                           root / ATTRIBUTE_COMPONENT["transform"]["path"],
                           "unchanged_main_requires_grad_attribute_transform")
    bodies = {
        "nll_clients": {name: take(pin) for name, pin in NLL_CLIENT_CARRIERS.items()},
        "main_client": take(ATTRIBUTE_COMPONENT["main_client"]),
        "after_tensor": take(ATTRIBUTE_COMPONENT["candidate_tensor"]),
        "before_inputs": take(ATTRIBUTE_COMPONENT["previous_client_inputs"]),
        "after_inputs": take(ATTRIBUTE_COMPONENT["candidate_client_inputs"]),
    }
    after, client, attribute_projection = projector.project_attribute(
        R, intermediate, intermediate_clients, components[0], SD,
        attribute_derivation, attribute_manifest, transformer, bodies, identity)
    require(R.same({name: identity(raw) for name, raw in after.items()}, I["source82"])
            and R.same({name: identity(raw) for name, raw in client.items()}, I["client14"])
            and R.same(I["source_runtime"], D["after_runtime"])
            and R.same(I["source_counts"], D["after_counts"])
            and sorted(name for name in before if before[name] != after[name])
                == D["changed_source_paths"]
            and sum(before[name] == after[name] for name in before) == 73
            and sorted(name for name in I["client14"]
                       if not R.same(I["client14"][name], D["client14_before"][name]))
                == D["changed_clients"],
            "same original4400 nine-source/three-client domain with the explicit attribute successor")
    projection = {"original_NLL": nll_projection,
                  "requires_grad_attribute": attribute_projection}
    return before, after, client, D, PD, components, parent, facts, projection


def construct(root, P, R, binding4400, I, recovery_output, source_output,
              client_output, adamw_output, fourteen_output, conv_output,
              remaining_output, parameters_output, pool_output, dropout_output,
              gather_output, pure_shrink_output, batchnorm_output, closed_round_output,
              parent4400_output):
    A, C = services(P, binding4400)
    facts = {}
    fixed = {pin["path"]: pin for pin in I["files"]}

    def take(pin):
        require(pin["path"] in fixed and R.same(fixed[pin["path"]], pin),
                "every scalar SOURCE authority belongs to the exact runtime")
        return A.fixed(root, R, pin, facts)

    attribute_input = R.decode(take(ATTRIBUTE_INTERMEDIATE["input"]))
    require(R.same(attribute_input["program"], ATTRIBUTE_INTERMEDIATE["program"])
            and R.same(attribute_input["derivation"], ATTRIBUTE_INTERMEDIATE["derivation"])
            and R.same(attribute_input["source_artifact_ready"], ATTRIBUTE_INTERMEDIATE["source_artifact_ready"])
            and R.same(attribute_input["hosted_source_binding"], ATTRIBUTE_INTERMEDIATE["hosted_source_binding"])
            and R.same(attribute_input["nll_intermediate"], NLL_INTERMEDIATE)
            and R.same(attribute_input["attribute_projection"], ATTRIBUTE_PROJECTION)
            and R.same(attribute_input["attribute_component"], ATTRIBUTE_COMPONENT),
            "fresh whole original C2 input with original NLL and attribute authorities")
    before, source2, clients2, D, PD, components, parent, original_facts, projection = (
        construct_attribute_intermediate(
            root, P, R, binding4400, attribute_input, recovery_output, source_output,
            client_output, adamw_output, fourteen_output, conv_output, remaining_output,
            parameters_output, pool_output, dropout_output, gather_output,
            pure_shrink_output, batchnorm_output, closed_round_output, parent4400_output))
    facts.update(original_facts)
    SD = R.decode(take(HOSTED_BINDING))
    SR = R.decode(take(SOURCE_ARTIFACT_READY))
    FD = R.decode(take(I["derivation"]))
    require(SD["schema"] == "heptatorch.main64.scalar-frontend.source-binding.v1"
            and SD["status"] == "BOUND_CLIENT_ONLY_SOURCE_NOT_EXECUTED"
            and SD["qualification_transferred"] is False
            and R.same(SD["attribute_intermediate"], ATTRIBUTE_INTERMEDIATE)
            and R.same(SD["original_nll"], NLL_INTERMEDIATE)
            and R.same(SD["attribute_projection"], ATTRIBUTE_PROJECTION)
            and R.same(SD["attribute_component"], ATTRIBUTE_COMPONENT)
            and R.same(SD["scalar_projection"], SCALAR_PROJECTION)
            and R.same(SD["scalar_components"], SCALAR_COMPONENTS)
            and R.same(SD["scalar_bodies"], SCALAR_BODIES)
            and R.same(SD["domains"]["C2"]["source82"], attribute_input["source82"])
            and R.same(SD["domains"]["C2"]["client14"], attribute_input["client14"])
            and R.same(SD["source82_before"], attribute_input["source82"])
            and R.same(SD["client14_before"], attribute_input["client14"])
            and R.same(SD["source82_after"], I["source82"])
            and R.same(SD["client14_after"], I["client14"])
            and R.same(SD["domains"]["C4"]["source82"], I["source82"])
            and R.same(SD["domains"]["C4"]["client14"], I["client14"])
            and R.same(SD["source_runtime"], D["after_runtime"])
            and R.same(SD["before_counts"], D["after_counts"])
            and R.same(SD["after_counts"], D["after_counts"])
            and R.same(SD["original14_limits"], ORIGINAL_LIMITS),
            "complete C2/C3/C4 domains follow the unchanged NLL and attribute intermediate")
    require(FD["schema"] == "heptatorch.main64.scalar-frontend.production-derivation.v1"
            and R.same(FD["program"], I["program"])
            and R.same(FD["attribute_intermediate"], ATTRIBUTE_INTERMEDIATE)
            and R.same(FD["nll_intermediate"], NLL_INTERMEDIATE)
            and R.same(FD["hosted_source_binding"], HOSTED_BINDING)
            and R.same(FD["source_artifact_ready"], SOURCE_ARTIFACT_READY)
            and R.same(FD["scalar_projection"], SCALAR_PROJECTION)
            and R.same(FD["scalar_components"], SCALAR_COMPONENTS)
            and R.same(FD["domains"], SD["domains"])
            and R.same(FD["source82_before"], SD["source82_before"])
            and R.same(FD["source82_after"], I["source82"])
            and R.same(FD["client14_before"], SD["client14_before"])
            and R.same(FD["client14_after"], I["client14"])
            and R.same(FD["source13_before"], SD["source13_before"])
            and R.same(FD["source13_after"], SD["source13_after"])
            and R.same(FD["after_runtime"], D["after_runtime"])
            and R.same(FD["after_counts"], D["after_counts"])
            and R.same(FD["original14_limits"], ORIGINAL_LIMITS),
            "whole new derivation fixes each intermediate separately and final C4")
    require(SR["status"] == "BOUND_COMPLETE_CLIENT_ONLY_SOURCE_NOT_EXECUTED"
            and SR["source_artifact_bindings_complete"] is True
            and SR["execution_ready"] is False
            and R.same(SR["complete_source_binding"], HOSTED_BINDING)
            and R.same(SR["attribute_intermediate"], ATTRIBUTE_INTERMEDIATE)
            and R.same(SR["scalar_projection"], SCALAR_PROJECTION)
            and R.same(SR["scalar_components"], SCALAR_COMPONENTS)
            and R.same(SR["source82"], I["source82"])
            and R.same(SR["client14"], I["client14"])
            and R.same(SR["after_runtime"], I["source_runtime"])
            and R.same(SR["after_counts"], I["source_counts"])
            and R.same(SR["original14_limits"], ORIGINAL_LIMITS),
            "complete SOURCE artifact binding without transferred runtime qualification")
    projector = A.module(take(SCALAR_PROJECTION), root / SCALAR_PROJECTION["path"],
                         "fixed_same_call_scalar_frontend_projection")
    documents, manifests = {}, {}
    for name, component in SCALAR_COMPONENTS.items():
        ready = R.decode(take(component["ready"]))
        require(pin_occurs(ready, component["derivation"]["manifest"], R)
                and pin_occurs(ready, component["client14_manifest"], R),
                "each fixed component READY binds its complete manifest and parts carrier")
        documents[name] = projector.component_document(take, R, component["derivation"], identity)
        manifests[name] = R.decode(take(component["client14_manifest"]))
    bodies = {name: take(pin) for name, pin in SCALAR_BODIES.items()}
    after, client, scalar_proofs = projector.project_scalar(
        R, source2, clients2, SD, documents["item_len"], manifests["item_len"],
        documents["int"], manifests["int"], bodies, identity)
    require(R.same({name: identity(raw) for name, raw in after.items()}, I["source82"])
            and R.same({name: identity(raw) for name, raw in client.items()}, I["client14"])
            and R.same(I["source_runtime"], D["after_runtime"])
            and R.same(I["source_counts"], D["after_counts"])
            and sorted(name for name in before if before[name] != after[name])
                == D["changed_source_paths"]
            and sum(before[name] == after[name] for name in before) == 73
            and sorted(name for name in I["client14"]
                       if not R.same(I["client14"][name], D["client14_before"][name]))
                == D["changed_clients"],
            "unchanged original4400 nine-source/three-client change domain through final C4")
    projection = dict(projection)
    projection["item_len"] = scalar_proofs["item_len"]
    projection["int"] = scalar_proofs["int"]
    projection["scalar_frontend"] = {
        "schema": "heptatorch.main64.scalar-frontend.same-call-succession.v1",
        "original_NLL_C1_client14": D["client14_after"],
        "requires_grad_C2_client14": SD["domains"]["C2"]["client14"],
        "item_len_C3_client14": SD["domains"]["C3"]["client14"],
        "int_C4_client14": SD["domains"]["C4"]["client14"],
        "C2_SOURCE13": SD["domains"]["C2"]["source13"],
        "C3_SOURCE13": SD["domains"]["C3"]["source13"],
        "C4_SOURCE13": SD["domains"]["C4"]["source13"],
        "whole_C4_to_C2_inverse": True, "all_original_NLL_and_attribute_checks_preserved": True,
        "same_call_intermediates": True, "extra_intermediate_output_tree": False,
        "new_parent_stage_or_run": False, "qualification_transferred": False,
    }
    return before, after, client, D, PD, components, parent, facts, projection


def complete_callers(B, units, targets):
    result = {name: {} for name in targets}
    logical = {}
    for unit, _, parsed in units:
        for caller, body in parsed["definitions"].items():
            counts = {}
            for raw_target in B.CALL.findall(body):
                target = raw_target.decode("ascii")
                logical.setdefault(target, set()).add(unit["name"] + "::" + caller)
                if target in result:
                    counts[target] = counts.get(target, 0) + 1
            function_identity = None
            for target, count in counts.items():
                sig = parsed["signatures"][caller]
                if function_identity is None:
                    function_identity = identity(body)
                result[target][unit["name"] + "::" + caller] = {
                    "function": function_identity.copy(), "call_count": count,
                    "typed_ABI": [[t.decode("ascii") for t in sig[0]],
                                  [t.decode("ascii") for t in sig[1]],
                                  sorted(t.decode("ascii") for t in sig[2])]}
    return result, logical


def verify_source_maps(R, B, before, after, D, PD, components, old_state, new_state):
    old_raw, old_units, old_summary, old_external = old_state
    new_raw, new_units, new_summary, new_external = new_state
    CD, K, T, G, take, F = components
    for summary, external, expected in ((old_summary, old_external, D["before_counts"]),
                                       (new_summary, new_external, D["after_counts"])):
        require(all(summary[k] == expected[k] for k in ("functions", "blocks", "instructions"))
                and summary["units_planned"] == expected["units"] == 64
                and external == expected["external_calls"],
                "both whole source counts including every support-unit call")
    require(old_summary["functions"] == 4400 and new_summary["functions"] == 4403
            and R.same(identity(old_raw), D["before_runtime"])
            and R.same(identity(new_raw), D["after_runtime"]), "actual SOURCE4400 to4403 identities")
    old, new = B.parse_source(old_raw), B.parse_source(new_raw)
    old_owners = {n: u["name"] for u, _, p in old_units
                  if u["name"] not in B.SUPPORT for n in p["definitions"]}
    new_owners = {n: u["name"] for u, _, p in new_units
                  if u["name"] not in B.SUPPORT for n in p["definitions"]}
    require(new_owners == dict(old_owners, **{n: LAYER for n in HELPERS})
            and list(new["definitions"]) == list(old["definitions"]) + HELPERS
            and set(new["signatures"]) == set(old["signatures"]) | set(HELPERS),
            "all original owners/order and only three new internal definitions")
    for name, body in old["definitions"].items():
        following = new["definitions"][name]
        require(old["signatures"][name] == new["signatures"][name]
                and body.split(b"\n", 1)[0] == following.split(b"\n", 1)[0]
                and ((body != following) == (name in TARGETS)),
                "every original ABI/effect header and all4397 other whole bodies")
    require([r["name"] for r in D["changed_functions"]] == TARGETS
            and [r["name"] for r in D["added_functions"]] == HELPERS,
            "fixed three original changes and three ordered helpers")
    for row in D["changed_functions"]:
        name, sig = row["name"], old["signatures"][row["name"]]
        abi = [[t.decode("ascii") for t in sig[0]], [t.decode("ascii") for t in sig[1]],
               sorted(t.decode("ascii") for t in sig[2])]
        require(row["owner"] == old_owners[name] == new_owners[name]
                and row["source_path"] == SOURCE + "units/" + row["owner"] + ".hepta"
                and R.same(identity(old["definitions"][name]), row["before"])
                and R.same(identity(new["definitions"][name]), row["after"])
                and R.same(abi, row["original_ABI"]) and R.same(abi, row["current_ABI"]),
                "every whole changed function, physical owner and exact ABI")
    for row in D["added_functions"]:
        name, sig = row["name"], new["signatures"][row["name"]]
        abi = [[t.decode("ascii") for t in sig[0]], [t.decode("ascii") for t in sig[1]],
               sorted(t.decode("ascii") for t in sig[2])]
        require(row["owner"] == LAYER and row["source_path"] == SOURCE + "units/" + LAYER + ".hepta"
                and R.same(identity(new["definitions"][name]), row["identity"])
                and R.same(abi, row["ABI"]), "every full new helper and actual typed ABI")
    for row in PD["changed_functions"] + PD["added_functions"]:
        name = row["name"]
        expected = row["after"] if "after" in row else row["identity"]
        require(name not in TARGETS + HELPERS
                and old["definitions"][name] == new["definitions"][name]
                and R.same(identity(new["definitions"][name]), expected),
                "all original4400 four-component functions remain exact")

    old_map = {u["name"]: (u, raw, p) for u, raw, p in old_units}
    new_map = {u["name"]: (u, raw, p) for u, raw, p in new_units}
    require(list(old_map) == list(new_map) and len(old_map) == 64, "all64 original unit names/order")
    import_rows = CD["import_additions"]
    import_names = [r["name"] for r in import_rows]
    import_abi = {row["name"]: new_map[row["owner"]][2]["signatures"][row["name"]]
                  for row in import_rows}
    records, changed = [], []
    for name, (_, body, parsed) in old_map.items():
        unit, following, current = new_map[name]
        additions = HELPERS if name == LAYER else []
        added_imports = import_names if name == LAYER else []
        require(list(current["definitions"]) == list(parsed["definitions"]) + additions
                and current["exports"] == parsed["exports"] + additions
                and list(current["imports"]) == list(parsed["imports"]) + added_imports,
                "entire old unit definition/export/import order and fixed additions")
        for symbol, sig in parsed["signatures"].items():
            require(current["signatures"][symbol] == sig, "all original unit ABI/effect declarations")
        for symbol in added_imports:
            require(symbol not in parsed["signatures"]
                    and current["imports"][symbol] == import_abi[symbol],
                    "new import binds actual complete provider ABI")
        for symbol in HELPERS:
            require(symbol not in parsed["signatures"] and symbol not in parsed["exports"]
                    and all(v != symbol.encode("ascii") for fn in parsed["definitions"].values()
                            for v in B.CALL.findall(fn)),
                    "all64 original definitions/imports/exports/calls collision domain")
        require((body != following) == (name in CHANGED_UNITS),
                "exact three changed whole units and61 preserved")
        if body != following:
            changed.append(name)
        external = sum(target.decode("ascii") in current["imports"]
                       for fn in current["definitions"].values() for target in B.CALL.findall(fn))
        records.append({
            "name": name, "path": unit["path"], "identity": identity(following),
            "counts": {"functions": len(current["definitions"]),
                       "signatures": len(current["signatures"]), "imports": len(current["imports"]),
                       "blocks": current["blocks"], "instructions": current["instructions"],
                       "source_bytes": len(following)}, "external_calls": external})
    require(sorted(changed) == sorted(D["changed_units"]) and len(changed) == 3
            and R.same(records, D["module_plan"]["units"])
            and R.same(new_summary["module_dependencies"], D["module_plan"]["dependencies"]),
            "entire64 records and complete module graph match actual physical source")
    expected_dependencies = copy.deepcopy(old_summary["module_dependencies"])
    expected_dependencies[LAYER] = sorted(set(expected_dependencies[LAYER])
                                         | {row["owner"] for row in import_rows})
    require(R.same(expected_dependencies, new_summary["module_dependencies"]),
            "only the declared import providers may extend the old module dependencies")
    manifest = R.decode(after[MANIFEST])
    done, layers = set(), []
    dependencies = new_summary["module_dependencies"]
    while len(done) < 64:
        row = [u["name"] for u in manifest["units"]
               if u["name"] not in done and set(dependencies[u["name"]]) <= done]
        require(row, "complete module graph is acyclic")
        layers.append(row)
        done.update(row)
    require(R.same(layers, D["module_plan"]["topological_layers"]),
            "all actual complete module topological layers")

    tracked = TARGETS + HELPERS
    actual_before, logical_before = complete_callers(B, old_units, tracked)
    actual_after, logical_after = complete_callers(B, new_units, tracked)
    require(R.same(actual_before, F["current_complete_callers"]["before"])
            and R.same(actual_after, F["current_complete_callers"]["after"]),
            "every complete current caller, multiplicity and actual typed ABI")
    for row in D["added_functions"]:
        require(not logical_before.get(row["name"])
                and R.same(actual_after[row["name"]], row["complete_callers"]),
                "new-helper complete caller domain and no earlier collision")
    edge_changes = {}
    for name in sorted(set(logical_before) | set(logical_after)):
        earlier = sorted(logical_before.get(name, ()))
        following = sorted(logical_after.get(name, ()))
        if earlier != following:
            edge_changes[name] = {"before": earlier, "after": following,
                                 "added": sorted(set(following) - set(earlier)),
                                 "removed": sorted(set(earlier) - set(following))}
    require(R.same(edge_changes, F["full_logical_call_edge_changes"]),
            "all logical caller changes without pruning unrelated targets")
    for units, expected in ((old_units, old_external), (new_units, new_external)):
        counted = sum(target.decode("ascii") in p["imports"] for _, _, p in units
                      for body in p["definitions"].values() for target in B.CALL.findall(body))
        require(counted == expected, "all64 external calls including support units")
        require(all(target.decode("ascii") != caller for _, _, p in units
                    for caller, body in p["definitions"].items() for target in B.CALL.findall(body)),
                "all complete functions have no direct self-call before graph comparison")
    deltas = {
        "runtime_bytes": len(new_raw) - len(old_raw),
        "functions": new_summary["functions"] - old_summary["functions"],
        "blocks": new_summary["blocks"] - old_summary["blocks"],
        "instructions": new_summary["instructions"] - old_summary["instructions"],
        "external_calls": new_external - old_external,
        "call_instructions": sum(len(B.CALL.findall(body)) for body in new["definitions"].values())
                             - sum(len(B.CALL.findall(body)) for body in old["definitions"].values())}
    require(R.same(deltas, D["source_deltas"]), "all actual whole-source deltas")

    structural = {"before": {}, "after": {}}
    for label, mapping in (("before", old_map), ("after", new_map)):
        for owner in CHANGED_UNITS:
            parsed = T.parse_unit(mapping[owner][1].decode("ascii"))
            for name in tracked:
                if name in parsed["definitions"]:
                    structural[label][name] = T.audit_function(
                        parsed["definitions"][name], parsed["signatures"], R.decode)
    require(set(structural["before"]) == set(TARGETS)
            and set(structural["after"]) == set(tracked),
            "complete original/current SSA, edge and call checks for all six functions")
    return {
        "source_summary": new_summary, "external_calls": new_external, "source_deltas": deltas,
        "actual_all64_before_callers": actual_before, "actual_all64_after_callers": actual_after,
        "complete_caller_edge_changes": edge_changes,
        "selected_full_SSA_edge_call_checks": structural,
        "all4400_original_ABIs_and_owners_preserved": True,
        "all4397_other_runtime_bodies_unchanged": True, "all61_other_whole_units_unchanged": True,
        "new_internal_HIA_definitions_and_exports": HELPERS,
        "complete_new_import_provider_ABIs_verified": import_names,
        "whole82_inverse_and_current14_gate_completed": True,
        "complete_original4400_stage_read_before_transform": True,
        "all_ancestor_capsule_scope_and_effect_gates_retained_in_original_parent": True,
        "new_component_whole_forward_inverse_recomputed": True,
        "original_new_component_scope_or_opaque_engines_executed": False,
        "compiler_implicit_ownership_qualification": False,
        "original14_limits": ORIGINAL_LIMITS,
        "actual_machine_code_size_or_stack_not_inferred": True}


def verify_global_authorities(root, A, R, B, I, D, components,
                              before, after, old_state, new_state, facts):
    CD, K, T, G, take, F = components
    inspector_pin = D["original_authorities"]["stack_inspector"]
    inspector = take(inspector_pin)
    require(inspector == before["tools/stack_budget/inspect_stack.py"]
            == after["tools/stack_budget/inspect_stack.py"],
            "unchanged entire physical stack inspector and direct-self edge rule")
    graphs = {}
    for label, state in (("before", old_state), ("after", new_state)):
        pin = D["complete_static_call_graphs"][label]
        expected = R.decode(fixed_logical(take, R, pin))
        actual = G.complete_graph(B, state[1])
        require(R.same(actual, expected)
                and actual["node_count"] == len(actual["complete_acyclic_topological_resolution"])
                and actual["mode_specialization_used_for_graph"] is False
                and actual["compiled_frames_or_stack_bytes_supplied"] is False,
                "complete all-branch graph and acyclic resolution recomputed")
        graphs[label] = {
            "whole_graph": pin, "canonical_complete_graph_identity": identity(R.encode(actual)),
            "node_count": actual["node_count"], "edge_count": actual["edge_count"],
            "all_graph_values_compared": True, "acyclic": True,
            "direct_self_call_exclusion_matches_original_inspector": True,
            "mode_specialization_used_for_graph": False,
            "actual_physical_object_inspect_and_longest_still_required": True}
    O = A.module(take(OBJECT_PROGRAM), root / OBJECT_PROGRAM["path"],
                 "unchanged_pure_original52_object_domain")
    contract = R.decode(take(OBJECT_CONTRACT))
    require(R.same(contract["limits"], ORIGINAL_LIMITS), "original complete object-domain limits")
    domains = {}
    for label, source in (("before", before), ("after", after)):
        actual = O.derive_domain(contract, {n: identity(raw) for n, raw in source.items()},
                                 R.decode(source[MANIFEST]))
        require(R.same(actual, D["original_object_domain_" + label])
                and actual["counts"]["original_units"] == 52
                and actual["counts"]["current_units"] == 64
                and actual["all_eligible_original_object_gates_retained"] is True
                and actual["qualification_transferred"] is False,
                "complete original52 partition from actual whole source82")
        domains[label] = actual
    require(domains["after"]["counts"]["unchanged_original_objects"] == 22
            and domains["after"]["counts"]["changed_original_units"] == 30
            and domains["after"]["counts"]["new_units"] == 12
            and domains["after"]["counts"]["without_original_object_equality"] == 42,
            "actual NLL successor object domain without reusing changed original objects")
    return {"complete_source_graphs": graphs, "original_object_domains": domains,
            "source82_whole_read_before_domain_derivation": True,
            "separate_O_physical_admission_executed": False,
            "compiled_stack_metadata_or_maximum_path_measured": False,
            "fresh_two_cold_required": True, "qualification_transferred": False}


def import_complete_nll_client(R, output, expected):
    package = output / "client14/heptatorch"
    prefix = "_heptatorch_main64_nll_public_source_only"
    require(not any(n == prefix or n.startswith(prefix + ".") for n in sys.modules),
            "fresh isolated SOURCE module namespace")
    spec = importlib.util.spec_from_file_location(
        prefix, package / "__init__.py", submodule_search_locations=[str(package)])
    require(spec is not None and spec.loader is not None,
            "complete private package import specification")
    value = importlib.util.module_from_spec(spec)
    sys.modules[prefix] = value
    try:
        spec.loader.exec_module(value)
        for name, pin in expected.items():
            suffix = name[len("heptatorch/"):-3]
            logical = prefix if suffix == "__init__" else prefix + "." + suffix
            loaded = sys.modules.get(logical)
            require(loaded is not None and Path(loaded.__file__).resolve(strict=True)
                    == R.relative(output / "client14", name).resolve(strict=True),
                    "each complete14 module loaded from fixed output")
            raw, _ = R.complete(Path(loaded.__file__).resolve(strict=True))
            require(R.same(identity(raw), pin), "each imported whole module identity")
        require(sys.modules.get(prefix + ".nn.functional") is value._functional
                and value.nn.functional is value._functional,
                "original nn.functional module alias")
        expected_modules = {prefix if n == "heptatorch/__init__.py" else
                            prefix + "." + n[len("heptatorch/"):-3]
                            for n in expected}
        expected_modules.add(prefix + ".nn.functional")
        actual_modules = {n for n in sys.modules
                          if n == prefix or n.startswith(prefix + ".")}
        require(actual_modules == expected_modules, "complete14 plus original alias")
        signature = inspect.signature(value.Tensor.backward)
        require(signature.parameters["retain_graph"].default is None
                and signature.parameters["inputs"].default is None
                and value.Tensor.__hash__ is object.__hash__,
                "existing backward entry and Tensor identity hash")
        for name in ("pow", "heaviside", "floor_divide", "bitwise_left_shift",
                     "eq", "sign"):
            require(callable(getattr(value, name)), "existing integer public entry")
        for name in ("Conv2d", "LayerNorm", "PReLU", "Hardtanh",
                     "LeakyReLU", "Threshold"):
            require(issubclass(getattr(value.nn, name), value.nn.Module),
                    "preserved main public layer")
        require(issubclass(value.nn.NLLLoss, value.nn.Module)
                and value.nn.NLLLoss.__module__ == prefix + ".nn"
                and callable(value.nn.functional.nll_loss)
                and value.nn.functional.nll_loss is value._functional.nll_loss
                and "NLLLoss" in value.nn.__all__,
                "actual same-import NLLLoss and functional.nll_loss public entries")
        require(value.optim.Adam.__module__ == prefix + ".optim"
                and value.optim.SGD.__module__ == prefix + ".optim",
                "preserved complete main and current optimizers")
        return {"complete_modules": sorted(n.replace(prefix, "heptatorch", 1)
                                            for n in actual_modules),
                "root_exports": list(value.__all__),
                "nn_exports": list(value.nn.__all__),
                "optim_exports": list(value.optim.__all__),
                "backward_signature": str(signature),
                "NLLLoss_Module_subclass_and_export": True,
                "nll_loss_functional_alias_callable": True,
                "nll_loss_signature": str(inspect.signature(value._functional.nll_loss)),
                "Tensor_identity_hash_preserved": True,
                "numerical_operations_executed": False,
                "native_process_started": False}
    finally:
        for name in list(sys.modules):
            if name == prefix or name.startswith(prefix + "."):
                del sys.modules[name]


def calculate(root, P, R, binding4400, I, input_fact, recovery_output, source_output,
              client_output, adamw_output, fourteen_output, conv_output,
              remaining_output, parameters_output, pool_output, dropout_output,
              gather_output, pure_shrink_output, batchnorm_output, closed_round_output,
              parent4400_output, output):
    before, after, client, D, PD, components, parent, facts, projection = construct(
        root, P, R, binding4400, I, recovery_output, source_output, client_output,
        adamw_output, fourteen_output, conv_output, remaining_output, parameters_output,
        pool_output, dropout_output, gather_output, pure_shrink_output,
        batchnorm_output, closed_round_output, parent4400_output)
    A, C = services(P, binding4400)
    files = {**{("source82", n): raw for n, raw in after.items()},
             **{("client14", n): raw for n, raw in client.items()}}
    expected = sorted(domain + "/" + name for domain, name in files)
    require(R.inventory(output) in (expected, sorted(expected + ["REPORT.json"])),
            "exact96 complete final products and one report; no hidden parent subtree")
    outputs = []
    for (domain, name), body in sorted(files.items()):
        raw, fact = R.complete(R.relative(output, domain + "/" + name))
        require(raw == body, "every complete physical successor file equals derived bytes")
        outputs.append(fact)
    B = A.module(after[BUILDER], output / "source82" / BUILDER,
                 "NLL_complete_original_builder")
    require(before[BUILDER] == after[BUILDER]
            and R.same(B.LIMITS, ORIGINAL_LIMITS) and len(B.LIMITS) == 14,
            "whole unchanged original builder and all fourteen limits")
    prior = A.check_sources(B, R, parent4400_output / "source82", before)
    candidate = A.check_sources(B, R, output / "source82", after)
    proof = verify_source_maps(R, B, before, after, D, PD, components, prior, candidate)
    global_proof = verify_global_authorities(
        root, A, R, B, I, D, components, before, after, prior, candidate, facts)
    for name, raw in client.items():
        compile(raw, name, "exec")
    imports = import_complete_nll_client(R, output, I["client14"])
    require(type(imports) is dict,
            "complete new14 source import with all original checks and explicit NLL entries")
    return {
        "schema": "heptatorch.main64.scalar-frontend.production-report.v1",
        "status": REPORT_STATUS, "profile": PROFILE,
        "input": input_fact, "derivation": I["derivation"],
        "source_artifact_ready": SOURCE_ARTIFACT_READY, "hosted_source_binding": HOSTED_BINDING,
        "parent4400_output": str(parent4400_output),
        "parent_complete4400_source_readback": parent,
        "complete_parent_history_preserved": True,
        "source_runtime": D["after_runtime"], "source_checks": proof,
        "complete_component_projection": projection["original_NLL"],
        "requires_grad_attribute_projection": projection["requires_grad_attribute"],
        "item_len_projection": projection["item_len"],
        "int_scalar_projection": projection["int"],
        "scalar_frontend_succession": projection["scalar_frontend"],
        "original_NLL_source_derivation": NLL_INTERMEDIATE["derivation"],
        "original_NLL_intermediate_client14": D["client14_after"],
        "original_NLL_intermediate_is_derived_not_an_extra_output_tree": True,
        "complete_global_source_authorities": global_proof,
        "source82_count": 82, "source82_changed": 9, "source82_unchanged": 73,
        "whole_client14": I["client14"], "client14_count": 14,
        "historical_client14": D["client14_before"], "client14_changed": 3, "client14_unchanged": 11,
        "all14_clients_whole_unchanged": False,
        "source13_and_current14_remain_separate": True, "actual_python_source_import": imports,
        "fixed_input_facts": [facts[k] for k in sorted(facts)], "output_facts": outputs,
        "retained68_descriptors_preserved": D["retained68"],
        "retained68_physical_checkout_read_in_this_SOURCE": False,
        "original_retained68_and_tool_physical_read_required_before_cold": True,
        "public_source_merge_complete": True, "cold_build_executed": False,
        "native_executed": False, "Torch_executed": False,
        "numerical_qualification": False, "compatibility_qualification": False,
        "qualification_transferred": False,
        "new_component_scope_or_opaque_engines_executed": False,
        "compiler_implicit_ownership_qualification": False,
        "component_template_savings_are_not_image_or_stack_measurements": True,
        "source_units_are_not_image_link_qualification": True, "refs_written": False}


def read_source(root, P, R, binding4400, I, input_fact, recovery_output, source_output,
                client_output, adamw_output, fourteen_output, conv_output,
                remaining_output, parameters_output, pool_output, dropout_output,
                gather_output, pure_shrink_output, batchnorm_output, closed_round_output,
                parent4400_output, output):
    raw, fact = R.complete(output / "REPORT.json")
    value = calculate(root, P, R, binding4400, I, input_fact, recovery_output,
                      source_output, client_output, adamw_output, fourteen_output,
                      conv_output, remaining_output, parameters_output, pool_output,
                      dropout_output, gather_output, pure_shrink_output,
                      batchnorm_output, closed_round_output, parent4400_output, output)
    require(raw == R.encode(value) and R.same(R.decode(raw), value),
            "whole independently recomputed report bytes and complete JSON value")
    return {"status": READ_STATUS, "report": {"fact": fact, "value": value},
            "profile": PROFILE, "public_source_merge_complete": True,
            "native_executed": False, "Torch_executed": False,
            "numerical_qualification": False, "compatibility_qualification": False,
            "qualification_transferred": False}


def run_source(root, P, R, binding4400, I, input_fact, recovery_output, source_output,
               client_output, adamw_output, fourteen_output, conv_output,
               remaining_output, parameters_output, pool_output, dropout_output,
               gather_output, pure_shrink_output, batchnorm_output, closed_round_output,
               parent4400_output, output):
    require(not output.exists() and not output.is_symlink()
            and all(base != output and base not in output.parents and output not in base.parents
                    for base in (root, recovery_output, source_output, client_output,
                                 adamw_output, fourteen_output, conv_output, remaining_output,
                                 parameters_output, pool_output, dropout_output, gather_output,
                                 pure_shrink_output, batchnorm_output, closed_round_output,
                                 parent4400_output)),
            "fresh independent final output outside every retained parent root")
    _, source, client, _, _, _, _, _, _ = construct(
        root, P, R, binding4400, I, recovery_output, source_output, client_output,
        adamw_output, fourteen_output, conv_output, remaining_output, parameters_output,
        pool_output, dropout_output, gather_output, pure_shrink_output,
        batchnorm_output, closed_round_output, parent4400_output)
    output.mkdir(parents=True)
    for domain, values in (("source82", source), ("client14", client)):
        for name, raw in sorted(values.items()):
            R.write_new(R.relative(output, domain + "/" + name), raw)
    value = calculate(root, P, R, binding4400, I, input_fact, recovery_output,
                      source_output, client_output, adamw_output, fourteen_output,
                      conv_output, remaining_output, parameters_output, pool_output,
                      dropout_output, gather_output, pure_shrink_output,
                      batchnorm_output, closed_round_output, parent4400_output, output)
    R.write_new(output / "REPORT.json", R.encode(value))
    return read_source(root, P, R, binding4400, I, input_fact, recovery_output,
                       source_output, client_output, adamw_output, fourteen_output,
                       conv_output, remaining_output, parameters_output, pool_output,
                       dropout_output, gather_output, pure_shrink_output,
                       batchnorm_output, closed_round_output, parent4400_output, output)


def stage_history(root, previous, output, creating):
    require(len(previous) == 14 and output.name == STAGE_BASENAME
            and output == output.resolve() and not output.is_symlink(),
            "actual final stage root and all fourteen previous directories")
    container = output.parent / HISTORY_BASENAME
    history = container / STAGE_BASENAME
    require(container.parent == output.parent and history.parent == container
            and history == history.resolve() and container == container.resolve()
            and not history.is_symlink() and not container.is_symlink()
            and all(base != container and base not in container.parents and container not in base.parents
                    for base in (root, output, *previous)),
            "disjoint parent container preserves both4400 and its4397 historical outputs")
    if creating:
        require(not container.exists() and not history.exists() and not output.exists(),
                "fresh parent history container and final output")
    else:
        require(container.is_dir() and history.is_dir() and output.is_dir(),
                "read-only stage requires the complete preserved parent histories")
    return history


def run_stage(root, P, R, binding4400, I, input_fact, recovery_output, source_output,
              client_output, adamw_output, fourteen_output, conv_output,
              remaining_output, parameters_output, pool_output, dropout_output,
              gather_output, pure_shrink_output, batchnorm_output, closed_round_output, output):
    previous = (recovery_output, source_output, client_output, adamw_output, fourteen_output,
                conv_output, remaining_output, parameters_output, pool_output, dropout_output,
                gather_output, pure_shrink_output, batchnorm_output, closed_round_output)
    history = stage_history(root, previous, output, True)
    saved_parent = P.run_stage(*binding4400, *previous, history)
    independently_read_parent = P.read_stage(*binding4400, *previous, history)
    require(R.same(saved_parent, independently_read_parent)
            and independently_read_parent["status"]
                == P.READ_STATUS,
            "entire original parent run equals its real independent read before new projection")
    del saved_parent, independently_read_parent
    return run_source(root, P, R, binding4400, I, input_fact, *previous, history, output)


def read_stage(root, P, R, binding4400, I, input_fact, recovery_output, source_output,
               client_output, adamw_output, fourteen_output, conv_output,
               remaining_output, parameters_output, pool_output, dropout_output,
               gather_output, pure_shrink_output, batchnorm_output, closed_round_output, output):
    previous = (recovery_output, source_output, client_output, adamw_output, fourteen_output,
                conv_output, remaining_output, parameters_output, pool_output, dropout_output,
                gather_output, pure_shrink_output, batchnorm_output, closed_round_output)
    history = stage_history(root, previous, output, False)
    # The natural reader invokes the unchanged complete P70 stage reader; no run or repair.
    return read_source(root, P, R, binding4400, I, input_fact, *previous, history, output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("repository", "input", "input-sha256", "recovery-output",
                 "source-output", "client-output", "adamw-output", "fourteen-output",
                 "conv-output", "remaining-output", "parameters-output", "pool-output",
                 "dropout-output", "gather-output", "pure-shrink-output",
                 "batchnorm-output", "closed-round-output", "output"):
        parser.add_argument("--" + name, required=True)
    parser.add_argument("--mode", choices=("run", "read"), required=True)
    args = parser.parse_args()
    bound = bind(args.repository, args.input, args.input_sha256)
    previous = [Path(getattr(args, name)).resolve(strict=True)
                for name in ("recovery_output", "source_output", "client_output",
                             "adamw_output", "fourteen_output", "conv_output",
                             "remaining_output", "parameters_output", "pool_output",
                             "dropout_output", "gather_output", "pure_shrink_output",
                             "batchnorm_output", "closed_round_output")]
    output = Path(args.output).resolve()
    result = (run_stage if args.mode == "run" else read_stage)(*bound, *previous, output)
    sys.stdout.buffer.write(bound[2].encode(result))


if __name__ == "__main__":
    main()
