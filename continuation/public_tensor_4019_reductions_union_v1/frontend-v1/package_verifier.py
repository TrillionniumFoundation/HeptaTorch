"""Verify whole public4019, original F32mean100 and original arg164 composition.

This source verifier neither loads an executable nor transfers a numerical pass.
"""
import ast
import copy
import hashlib
import json
import types

PARENTS = json.loads(r'''{"public11":{"runtime":{"path":"continuation/tensor_public_interfaces_v1/r11-combined-v1/candidate-tensors.py","blob_sha":"21ca08179396e0a2174fdbde206d47730a1606c3","bytes":126140,"sha256":"ba152853dc528804760abd287b4ece070a0e5ab201994f9034d5b91a52c79bc5"},"component":{"path":"continuation/tensor_public_interfaces_v1/r11-combined-v1/complete-combined-component.json","blob_sha":"fb51fc465d3d9aa68095e4c6d5bb6b640ef52f44","bytes":266793,"sha256":"037e4f52184f0a945352e3eb46d7b795992b3c32b6d2a0306f3b829f12bd3805"},"fixture":{"path":"continuation/tensor_public_interfaces_v1/progress-preservation-v1/fixture-input.json","blob_sha":"845a7799b7dc3f71be9077ed92e954ae85754f21","bytes":17430,"sha256":"c232fcf6d343becfa7820780601e3d84ebb35f0988975d22a30e8e8a8e411a3b"},"suite":{"path":"continuation/tensor_public_interfaces_v1/r11-combined-v1/suite.py","blob_sha":"8934f3568ec882558eeb421e92c3615e183021bd","bytes":14126,"sha256":"d1d97d78c631009223b1966286c365e63d24602c062d61f290020c0588b3c4fa"},"plan":{"path":"continuation/tensor_public_interfaces_v1/r11-combined-v1/cases.json","blob_sha":"a0bf98aeb83550f200993e0ec77015db7bbd3929","bytes":17905,"sha256":"69d64cf4321a560ae004b82cfb6526d74e42c2c95a8722c979a522ad39819725"}},"mean":{"runtime":{"path":"continuation/f64_mean_ad_v1/public-qualification-v1/candidate-tensors.py","blob_sha":"a86eb26199411210e74535c0147b818bb95ee429","bytes":139552,"sha256":"3545598a6f7a4d00b57976bb04a2689f3632056f24ecfb20e8fb29be5b986dfc"},"component":{"path":"continuation/f64_mean_ad_v1/public-qualification-v1/runtime-loading-component.json","blob_sha":"09b35b7be952ddf77c4995d9086cde77ffd2d7c3","bytes":346048,"sha256":"560b8d52670824e8e27ab5bdaa5604d082a0cdaf6bb9378afa989788b20b0c7a"},"fixture":{"path":"continuation/f64_mean_ad_v1/public-qualification-v1/fixture-input.json","blob_sha":"da98e6227f75d8f34151eb471c590d3ee918ceb4","bytes":75961,"sha256":"c8980bed9374906c0615f68b0b94649af8463a321308af4eb7366c3b9b3f6c34"},"qualifier":{"path":"continuation/f64_mean_ad_v1/public-qualification-v1/candidate_admission.py","blob_sha":"f9d0bca0f504d088750b15151d62268bae004da1","bytes":22218,"sha256":"958e02a86e469f37a54eae5be1a6b3a8f73e542daee6793c73eca8eda1ba1508"},"initializer":{"path":"continuation/f64_mean_ad_v1/public-api-v1/candidate-init.py","blob_sha":"5dc389d0a4fe82f0b5e8fd1a557107aa4d293215","bytes":462,"sha256":"8757bf10ac7adbc972513561e64f78bdfb35238afc8d03cf34715e4aeb325b73"},"public_component":{"path":"continuation/f64_mean_ad_v1/public-api-v1/complete-component.json","blob_sha":"b912116cf37921b97a2887be59a7d356c2641ddc","bytes":106303,"sha256":"43abbd778c8287b016ba8531b708b81a0ac9ce66f51615f4ef479af6ebf8ed82"},"source_controls":{"path":"continuation/f64_mean_ad_v1/public-qualification-v1/run_source_interfaces.py","blob_sha":"840b9d7d3821a8e78a546831aff8db481acbcd41","bytes":12901,"sha256":"e7fb10f84f8cde986a677092aa9e0a0d80bedb5ce04edb50d2994b17c325c4ca"},"driver":{"path":"continuation/f64_mean_ad_v1/public-qualification-v1/driver.py","blob_sha":"4e80e6d6b46d37197bbe731c7eb98d917fbfb512","bytes":95758,"sha256":"0d733e6c605bcd63fdb7646df0ec707567ad65e875043f89357400879a99b05c"},"binder":{"path":"continuation/f64_mean_ad_v1/public-api-v1/bind_public_package.py","blob_sha":"72109bc24c59b1c262ef2527a7144fb6d25c7c43","bytes":5425,"sha256":"49dce3a3c9dafa831892fea7f801cdd4bf28635565983af00da9edcc56258b7d"},"public_suite":{"path":"continuation/f64_mean_ad_v1/public-api-v1/public_suite.py","blob_sha":"9c058d0cbab01022a78bfe49ce3e295ab3172ca0","bytes":12332,"sha256":"a861d19054c2b408cb72073f25452531342d246b15a162793f074b0c2492bb47"},"public_plan":{"path":"continuation/f64_mean_ad_v1/public-api-v1/public-entry-plan.json","blob_sha":"0239e9abc9f881c08c912750fd4184d11133e42f","bytes":7408,"sha256":"b1b40e78e879b83bba527cc5244fe477f41eee449a8a3e68877843396c5e5127"},"extension":{"path":"continuation/f64_mean_ad_v1/public-api-v1/public_api_extension.py","blob_sha":"56d2c46d19b2668d4f110f25f1cf161fcbd5f80b","bytes":1828,"sha256":"fd7445a51b3e790e4702edbbc98b1935083dad158c729bc5d4852e208ce5859d"},"package_verifier":{"path":"continuation/f64_mean_ad_v1/public-qualification-v1/package_verifier.py","blob_sha":"8a91e0f81faae1a18ae827af1e9b52d1cc5b7bcc","bytes":7408,"sha256":"d53c0e2a43cd6318ee76614462f6354240cf5536360bb109e9b0067fb57b6b2b"}},"native_union":{"runtime":{"path":"continuation/f64_mean_avx2_order_union_v1/native-qualification-v1/candidate-tensors.py","blob_sha":"6e065b089fb5f65f868ed52e2e6e02adc8ce27e3","bytes":122999,"sha256":"1781d9f002f592729a583d4e8cadcc2124923bb21b87a1b0124e8bde97c0ab69"},"component":{"path":"continuation/f64_mean_avx2_order_union_v1/native-qualification-v1/runtime-loading-component.json","blob_sha":"a3300fdd54211829da848bb5515cd93511528ded","bytes":277067,"sha256":"bc9d0c2a5a32705d330977676bee74becc3e073ed372baa33558567f6fff8a08"},"qualifier":{"path":"continuation/f64_mean_avx2_order_union_v1/native-qualification-v1/candidate_admission.py","blob_sha":"cb3399140198301259e76ce566e3287f2c54f41f","bytes":28239,"sha256":"6306450356313058e6c93d64632b2f895917409bbe190794cce8be5579f7c0e3"},"build_fixture":{"path":"continuation/f64_mean_avx2_order_union_v1/native-qualification-v1/fixture-input.json","blob_sha":"cb5c886fa1777cdf312501aa805d5b3ba18d03b4","bytes":114796,"sha256":"d0b79dd4f493f5ccffbee1e7b84b15fb8deb3f005fc04981bd8b13c2e0b1d6b0"},"mean_fixture":{"path":"continuation/typed_permute_f64_mean_ad_union_v1/native-qualification-v1/mean-fixture-input.json","blob_sha":"8d78cd8680b4f13f137e63a88d95b6d599d27858","bytes":109037,"sha256":"f4553f0fbe0b87df953e23d5d5a2a928d7ee4ec2e0dd8db08dd98b0c0947d0de"},"typed_fixture":{"path":"continuation/typed_permute_f64_mean_ad_union_v1/native-qualification-v1/typed-fixture-input.json","blob_sha":"60bb3448e4ea95dd7c2713298285fe589390770c","bytes":106943,"sha256":"321ca32843c929650eb51d8ad00695070a549f0ec9aef49e0a7c10af1ce224ff"},"source_inputs":{"path":"continuation/f64_mean_avx2_order_union_v1/native-qualification-v1/source-input.json","blob_sha":"0d40370696778600a8792d6c1c7d19d5185fca64","bytes":7221,"sha256":"6b5682e7a4415b565254b49b795786128c0f90cc47480743617f7421cad38649"},"hia_component":{"path":"continuation/f64_mean_avx2_order_union_v1/complete-component.json","blob_sha":"9b27ef6457d1e30c0b701fb8028688a6c9f1c917","bytes":476648,"sha256":"882f665d179883b22104dbaba6bc3ace5a1fc3c707f4bd88a87f821085759ee0"},"construction":{"path":"continuation/f64_mean_avx2_order_union_v1/construction.json","blob_sha":"d1e807d5b6634252d7e20601705869f15e0577fb","bytes":337879,"sha256":"4f5b8e933d44bef660f75f50ab289e42443aa0592fabbfcf31fdbbfa7c02f4d4"},"actual_pipeline_source_report":{"path":"continuation/actual_collector_terminal_recovery_v1/union-pipeline-source/69991f959ba1f541baf70f0c3b25586eef7b3490/decoded-report.json","blob_sha":"17c28b5f97c18ef3b1b4373b897541fe810c9bab","bytes":34470,"sha256":"0969091efc15f6ec2987cb7cf028688e4cd1fb50481b6b2b288d1174405b7c39"}},"public4019":{"runtime":{"path":"continuation/f64_mean_avx2_order_union_v1/public-interfaces-mean-source-v1/candidate-tensors.py","blob_sha":"f9d14d00c1915fa860abac051219d46bdad2ab10","bytes":142389,"sha256":"d69208e672e05e9af98218693f93dc7e4a64036f7b80cfc7b8b35c9289f41a4e"},"component":{"path":"continuation/f64_mean_avx2_order_union_v1/public-interfaces-mean-source-v1/runtime-loading-component.json","blob_sha":"f33e96e22b735865a7523ed7d78723f09825b10e","bytes":888707,"sha256":"156312d6cbe9baf3111691eb9f9e69af55b00cd61df98838f46310032c141dce"},"fixture":{"path":"continuation/f64_mean_avx2_order_union_v1/public-interfaces-mean-source-v1/fixture-input.json","blob_sha":"c605346b9e7571178604eb13e0077167da262ee0","bytes":139026,"sha256":"ddedd70eeb59e195d185470d2482a7eabd9965c86ac18d9964fa8d213bbef595"},"qualifier":{"path":"continuation/f64_mean_avx2_order_union_v1/public-interfaces-mean-source-v1/candidate_admission.py","blob_sha":"d0bca7ccfdfbe5a6180268a52cb0c5ec172f1869","bytes":35840,"sha256":"de862b58768145dbe5dc3d67db4dde7071349cd904cdc10b95a736d9d97a6576"},"package_verifier":{"path":"continuation/f64_mean_avx2_order_union_v1/public-interfaces-mean-source-v1/package_verifier.py","blob_sha":"06bc4f93679000a45209343bd42bf2bf2bd27f63","bytes":34417,"sha256":"8e4b808fdb8587808ad12d192aa32acf41200520c4d3ccb73afcd5a429211315"},"initializer":{"path":"continuation/f64_mean_ad_v1/public-api-v1/candidate-init.py","blob_sha":"5dc389d0a4fe82f0b5e8fd1a557107aa4d293215","bytes":462,"sha256":"8757bf10ac7adbc972513561e64f78bdfb35238afc8d03cf34715e4aeb325b73"}},"f32_mean100":{"runtime":{"path":"continuation/public_tensor_f32_mean_v1/frontend-v1/candidate-tensors.py","blob_sha":"c54ca54abb6382fee1e0acb8fb797aee1e06e515","bytes":132346,"sha256":"ada2cecb7c6c31f1bae74e5a257c1b1a89fcf6ebc00af0e893f4f16227e8d95f"},"component":{"path":"continuation/public_tensor_f32_mean_v1/frontend-v1/complete-frontend-component.json","blob_sha":"9865730715a7361da21e0bd4eeb4e806621617ba","bytes":16116,"sha256":"bb3d97236a903087940d87e100331b0475767758d5141811bd0676fe4b443150"},"fixture":{"path":"continuation/public_tensor_f32_mean_v1/native-qualification-v1/fixture-input.json","blob_sha":"9dfef194e8ec90a01ac18521d8499d707fc9d16c","bytes":23744,"sha256":"e78fe9d20fb19b16234ac31c83ee4f54de1016ed9869db330e1f4ea9918cf842"},"suite":{"path":"continuation/public_tensor_f32_mean_v1/native-qualification-v1/suite.py","blob_sha":"37a56ef3a2a795ccfde5c43a00b42219a5586d1a","bytes":26698,"sha256":"42d91d5662810fe6e116afd9d00be8be71ae05fee89cd04a05b5c16bbddcb733"},"plan":{"path":"continuation/public_tensor_f32_mean_v1/native-qualification-v1/case-plan.json","blob_sha":"571b6a065ff816cd8c9be2258a74ea0c072e78ee","bytes":74242,"sha256":"2edf4516a4ca255992a7163d37cd961d804b616b9725eeaa9d4df34d05ea2e17"}},"arg164":{"runtime":{"path":"continuation/public_tensor_arg_reduce_v1/frontend-v1/candidate-tensors.py","blob_sha":"4f18439cdfa73fe66c515f8bbc8f40e2faab2519","bytes":127680,"sha256":"d0351f1e25045252fe02f263d7527bcd7e18b50456adf83c171983fe0aedbd31"},"component":{"path":"continuation/public_tensor_arg_reduce_v1/frontend-v1/complete-frontend-component.json","blob_sha":"7ee13998981e546355eec0736b3f907d61855e25","bytes":7139,"sha256":"828f624d7e77a6fedef7f9ae3238ded05831e3608af0e93e5174c19052ef0487"},"fixture":{"path":"continuation/public_tensor_arg_reduce_v1/native-qualification-v1/fixture-input.json","blob_sha":"c94123deabe9610b625b57cf9c0c8dd430336616","bytes":19042,"sha256":"8542e616d1c36510b8c782602a6a5037c906ca5669c773ccd3711be5fc6f3689"},"suite":{"path":"continuation/public_tensor_arg_reduce_v1/native-qualification-v1/actual_suite.py","blob_sha":"4c4dd0a17ee27f3f19420ddf1da594cf7b3cc9c8","bytes":23026,"sha256":"46db9fe44385c09eae9e08e019e80cb0456200adcbce932571ad08f7511e7d20"},"plan":{"path":"continuation/public_tensor_arg_reduce_v1/native-qualification-v1/actual-plan.json","blob_sha":"e6427b75a4e8769c7ff49825b47f002ac9389213","bytes":84916,"sha256":"4b48b29e5a85c9704db941b4e39453b49ef96c5ca6e0b81a015f934fb0fe4a03"}}}''')
PROFILE = json.loads(r'''{"filename":"profiles/public4019-reductions-union-runtime.json","schema":"heptatorch.public4019-reductions-union.public-isolated-runtime-profile.v1","status":"ACTUAL_CANDIDATE_BUILD_ONLY_PENDING_THIS_PUBLIC_SUITE","qualifier_filename":"_public4019_reductions_union_qualifier.py","verifier_filename":"_public4019_reductions_union_verifier.py","strict_native_union_source":{"blob_sha":"71227ddd093529ef2ff642cb6550646218dc04dc","bytes":13396449,"sha256":"14e1d1975333f9586a18204b1ee163d6c0ea9118dc1e79870c718f92b9a2e897"},"old_profile_fallback":false,"Runtime_loading_mode":"complete fixed numerical successor admission plus exact three-parent public source derivation","activation_in_this_SOURCE_batch":false}''')
ROUTES = json.loads(r'''["public11","public_mean","native_union","public4019","f32_mean100","arg164"]''')
BASE = json.loads(r'''{"path":"tools/public_tensor_training_f64_mse_reductions_v1/package/heptatorch/tensors.py","blob_sha":"62d744f943d07914be10c18de2b037db9da32a20","bytes":123475,"sha256":"40eb8aa86ff98d33844865965eb48d8f29743fb7724080ea9e1c70c6835cd6b2"}''')
CORE_SOURCE = json.loads(r'''{"blob_sha":"71227ddd093529ef2ff642cb6550646218dc04dc","bytes":13396449,"sha256":"14e1d1975333f9586a18204b1ee163d6c0ea9118dc1e79870c718f92b9a2e897"}''')
CORE_UNIT_INPUTS = json.loads(r'''{"path":"continuation/f64_mean_avx2_order_union_v1/complete-64-unit-inputs.json","blob_sha":"e219140fc783e1c89b7b356aa051e109cd6c9059","bytes":126218,"sha256":"974144e120981682f6401a90fbc6e77a288f833f460065405fdb682bb8412c5e"}''')
CORE_ARG_UNITS = json.loads(r'''[{"name":"main_callforward_3908_v1_02","pin":{"path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_02.hepta","blob_sha":"c3041a7745551c39704061611afcbfc3541af085","bytes":425250,"sha256":"6909d77fe96c77a75e7b3bee8a6d9857d293929b7688d702a968cdb08aca4f88"}},{"name":"main_callforward_3908_v1_10","pin":{"path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_10.hepta","blob_sha":"59df31327010c42dcf638f7310db508c8306bc86","bytes":272187,"sha256":"9addd823261770dc6e5b8d187d184d255d3e38b5a123f1fe09f634f7df9ea769"}},{"name":"main_callforward_3908_v1_15","pin":{"path":"tools/current_runtime/main3908_unified_f64_mse_scalar_view44_v1/units/main_callforward_3908_v1_15.hepta","blob_sha":"63fb1037bcf59af8ee61e6c6ebe05503993d88a8","bytes":513790,"sha256":"c9fcaf8c22b43a6ea36cf22862454434877116723021d0ef1dcc45d359908f92"}},{"name":"main_callforward_3908_v1_61","pin":{"path":"tools/current_runtime/main3908_unified_f64_mse_scalar_view44_v1/units/main_callforward_3908_v1_61.hepta","blob_sha":"b440ed2149ae8a53a1269db6945494175aa8ed0f","bytes":491463,"sha256":"671169827c75873ea2505303dfde02a768bb94619a6d7396f8fb03c892a827af"}},{"name":"main_callforward_3908_v1_44","pin":{"path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_44.hepta","blob_sha":"e64c83dbc99306003bb71733b1459e3fedafd522","bytes":307660,"sha256":"f209486e5543685511deb6d0c9ba9982983df6bda41551ccfbd46bdf8167d4ba"}},{"name":"main_callforward_3908_v1_56","pin":{"path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_56.hepta","blob_sha":"dd3e9dfa7bfd9593c8abbaa22295ee9627c4a68d","bytes":342163,"sha256":"867a51cfa993ee24c273061dd64ec12690ed0315cb9f1b6af89033741db81bc7"}},{"name":"main_callforward_3908_v1_59","pin":{"path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_59.hepta","blob_sha":"ad7caf09f8aebc1795cc247b554145f0b810f644","bytes":82796,"sha256":"da2c28072574e3fcd06358674463d91f0db5bc1ce9ea57e66acfe1918b3acd2d"}}]''')
QUALIFIER_PAIRS = json.loads(r'''[["independent-source-prefix","PREFIX = \"continuation/f64_mean_avx2_order_union_v1/public-interfaces-mean-source-v1/\"","PREFIX = \"continuation/public_tensor_4019_reductions_union_v1/frontend-v1/\""],["independent-profile-file","\"profiles/f64-mean-avx2-order-union-runtime.json\"","\"profiles/public4019-reductions-union-runtime.json\""],["new-source-fixture-schema","\"heptatorch.f64-mean-avx2-order-union.public-surface-fixture.v1\"","\"heptatorch.public4019-reductions-union.public-surface-fixture.v1\""],["combined-suite-label","suite_key = \"public11-and-mean\"","suite_key = \"public4019-f32mean100-and-arg164\""],["source-verifier-module-name","\"public_interfaces_mean_union_source_verifier\"","\"public4019_reductions_union_source_verifier\""],["installed-full-verifier","\"_public_interfaces_mean_union_verifier.py\"","\"_public4019_reductions_union_verifier.py\""],["installed-full-qualifier","\"_public_interfaces_mean_union_qualifier.py\"","\"_public4019_reductions_union_qualifier.py\""],["explicit-composed-admission-schema","\"heptatorch.f64-mean-avx2-order-union.complete-candidate-native-admission.v1\"","\"heptatorch.public4019-reductions-union.complete-candidate-native-admission.v1\""],["all-public-parent-fixture-provenance","for key in (\"public11\", \"mean\")","for key in (\"public11\", \"mean\", \"public4019\", \"f32_mean100\", \"arg164\")"],["complete-public-parent-routes","public_parent_routes_replayed=[\"public11\", \"public_mean\", \"native_union\"]","public_parent_routes_replayed=[\"public11\", \"public_mean\", \"native_union\", \"public4019\", \"f32_mean100\", \"arg164\"]"]]''')
F32_MEAN_PAIRS = json.loads(r'''[["preserve-full-F32-body-with-existing-multi-axis-delegation","            if type(dim) in (tuple, list):\n                raise NotImplementedError(\"native mean currently accepts one axis or None\")\n","            if type(dim) in (tuple, list):\n                return self._mean_dimensions(value, tuple(dim), keepdim)\n"],["preserve-full-F32-body-with-existing-F64-global-dispatch","            if before[\"dtype_code\"] != 0:\n                raise NotImplementedError(\"mean currently accepts native F32 tensors\")\n","            if before[\"dtype_code\"] == 4:\n                if dim is not None or keepdim:\n                    raise NotImplementedError(\n                        \"native F64 mean currently requires dim=None and keepdim=False\")\n                return self._mean_f64_global_locked(value, before)\n            if before[\"dtype_code\"] != 0:\n                raise NotImplementedError(\"mean currently accepts native F32 tensors\")\n"]]''')
F32_SUITE_PAIRS = json.loads(r'''[["explicit-expanded-domain-suite","\"\"\"Run real F32 mean cases after the complete unchanged public dim-sum suite.\"\"\"","\"\"\"Keep all original100 paired cases and four applicable lifecycle controls.\n\nThe three old unsupported-domain controls remain in the immutable parent suite.\nThis version explicitly migrates their rejection boundary for the wider4019 API.\n\"\"\""],["versioned-plan-schema","PLAN_SCHEMA = \"heptatorch.public-f32-mean.actual-cases.v1\"","PLAN_SCHEMA = \"heptatorch.public4019-reductions-union.f32-mean100.versioned-cases.v1\""],["versioned-suite-schema","SUITE_SCHEMA = \"heptatorch.public-f32-mean.actual-suite.v1\"","SUITE_SCHEMA = \"heptatorch.public4019-reductions-union.f32-mean100.versioned-suite.v1\""],["three-obsolete-refusals-explicitly-not-executed","MEAN_NATIVE_CONTROLS = [\n    \"mean-output-closed-input-live\", \"mean-input-closed-output-live\",\n    \"mean-f64-unsupported\", \"mean-tuple-unsupported\", \"mean-list-unsupported\",\n]","MEAN_NATIVE_CONTROLS = [\n    \"mean-output-closed-input-live\", \"mean-input-closed-output-live\",\n]"],["original-two-paired-cleanups-and-four-lifetime-cleanups","and plan[\"native_empty_owner_proofs_per_cold_execution\"] == 9","and plan[\"native_empty_owner_proofs_per_cold_execution\"] == 6"],["precise-active-control-label","\"original two and new five actual native controls completed\"","\"original two sum and two mean lifetime controls completed; three obsolete refusal controls are versioned separately\""],["versioned-pass-status","\"PASS_ACTUAL_PUBLIC_F32_SUM_AND_MEAN_ONLY\"","\"PASS_ACTUAL_PUBLIC4019_F32_100_PAIRED_AND_FOUR_LIFETIME_CONTROLS\""],["versioned-fail-status","\"FAIL_ACTUAL_PUBLIC_F32_SUM_AND_MEAN\"","\"FAIL_ACTUAL_PUBLIC4019_F32_100_PAIRED_AND_FOUR_LIFETIME_CONTROLS\""]]''')
F32_VERSIONED_PLAN = json.loads(r'''{"path":"continuation/public_tensor_4019_reductions_union_v1/frontend-v1/f32_mean100_versioned_plan.json","blob_sha":"a98e42c653ba983635b25da28a80faedf5a8031e","bytes":76256,"sha256":"3328a3b83ded65fdf9a1a58e348ef555f3e2794ce214780172a91d3afa8c8365"}''')
F32_VERSIONED_SUITE = json.loads(r'''{"path":"continuation/public_tensor_4019_reductions_union_v1/frontend-v1/f32_mean100_versioned_suite.py","blob_sha":"de0a8bcd8aafbc17b76956ff548240e06f45db16","bytes":26945,"sha256":"224b6182e9fec209b7728b5e093f2262c0be8e33160dfdf6fc0f9d53d6ae9025"}''')
PREFIX = "continuation/public_tensor_4019_reductions_union_v1/frontend-v1/"
SCHEMA = "heptatorch.public4019-reductions-union.complete-runtime-component.v1"


def need(value, message):
    if not value:
        raise ValueError("public4019 reductions source: " + message)


def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def wanted(pin):
    return {key: pin[key] for key in ("blob_sha", "bytes", "sha256")}


def literal_edits(raw, pairs):
    result, edits = raw, []
    for role, old_text, new_text in pairs:
        old, new = old_text.encode("utf-8"), new_text.encode("utf-8")
        need(old and result.count(old) == 1, "one complete literal input: " + role)
        at = result.index(old)
        edits.append(dict(role=role, before=old_text, after=new_text,
                          offset_in_current_before_bytes=at, offset_in_current_after_bytes=at))
        result = result[:at] + new + result[at + len(old):]
    replay(raw, edits, result)
    return result, edits


def replay(before, edits, expected):
    current = before
    for edit in edits:
        old, new = edit["before"].encode("utf-8"), edit["after"].encode("utf-8")
        at = edit["offset_in_current_before_bytes"]
        need(type(at) is int and 0 <= at <= len(current)
             and at == edit["offset_in_current_after_bytes"]
             and current[at:at + len(old)] == old, "whole forward literal endpoint")
        current = current[:at] + new + current[at + len(old):]
    need(current == expected, "complete forward endpoint")
    for edit in reversed(edits):
        old, new = edit["before"].encode("utf-8"), edit["after"].encode("utf-8")
        at = edit["offset_in_current_after_bytes"]
        need(current[at:at + len(new)] == new, "whole inverse literal endpoint")
        current = current[:at] + old + current[at + len(new):]
    need(current == before, "complete inverse endpoint")
    return expected


def insertion_edits(before, original_edits):
    current, result = before, []
    need(len(original_edits) == 2, "exact two original arg164 insertion blocks")
    for ordinal, source in enumerate(original_edits):
        need(source["before"] == "" and source["after"], "original pure arg insertion")
        need(source["anchor"] == ("    def cumsum(self, dim):\n",
                                   "    def _cumsum(self, value, dim):\n")[ordinal],
             "the two complete unchanged original arg insertion anchors")
        anchor = source["anchor"].encode("utf-8")
        need(current.count(anchor) == 1, "unique unchanged arg insertion anchor")
        at = current.index(anchor)
        row = dict(role=("Tensor.argmin-and-argmax", "Runtime._arg_reduce")[ordinal], before="", after=source["after"],
                   anchor=source["anchor"], offset_in_current_before_bytes=at,
                   offset_in_current_after_bytes=at)
        result.append(row)
        current = current[:at] + source["after"].encode("utf-8") + current[at:]
    replay(before, result, current)
    return current, result


def qualifier_derivation(parent, I):
    marker = b"PUBLIC = json.loads(r'''"
    need(parent.count(marker) == 1, "one original public qualifier binding")
    start = parent.index(marker)
    stop = parent.index(b"''')", start + len(marker)) + 4
    old_line = parent[start:stop]
    old = json.loads(old_line[len(marker):-4])
    need(old["package_verifier"] == PARENTS["public4019"]["package_verifier"]
         and old["initializer"] == PARENTS["public4019"]["initializer"]
         and old["parents"] == {key: PARENTS[key] for key in ("public11", "mean", "native_union")},
         "all original public4019 qualifier parents are exact")
    new = dict(parents=PARENTS, package_verifier=I["programs"]["package_verifier"],
               initializer=PARENTS["public4019"]["initializer"], profile_schema=PROFILE["schema"])
    line = "PUBLIC = json.loads(r'''" + json.dumps(new, separators=(",", ":")) + "''')"
    return literal_edits(parent, [("complete-new-source-owned-public-bindings", old_line.decode(), line)]
                         + QUALIFIER_PAIRS)


def loader_pairs(qualifier):
    old = PARENTS["public4019"]["qualifier"]
    def compact(pin):
        return json.dumps({key: pin[key] for key in ("bytes", "sha256")}, separators=(",", ":"))
    return [
        ("whole-new-qualifier-identity", compact(old), compact(qualifier)),
        ("new-qualifier-file", '"_public_interfaces_mean_union_qualifier.py"',
         json.dumps(PROFILE["qualifier_filename"])),
        ("new-qualifier-module-name", '"heptatorch_public_interfaces_mean_union_candidate_admission"',
         '"heptatorch_public4019_reductions_union_candidate_admission"'),
        ("new-exact-admission-schema",
         '"heptatorch.f64-mean-avx2-order-union.complete-candidate-native-admission.v1"',
         '"heptatorch.public4019-reductions-union.complete-candidate-native-admission.v1"'),
        ("all-complete-public-parent-routes",
         'self._proof["public_parent_routes_replayed"] == ["public11", "public_mean", "native_union"]',
         'self._proof["public_parent_routes_replayed"] == ' + json.dumps(ROUTES)),
    ]


def verify(I, read):
    need(I["schema"] == "heptatorch.public4019-reductions-union.public-surface-fixture.v1"
         and I["status"] == "PENDING_ACTUAL_SOURCE_AND_NATIVE"
         and I["parents"] == PARENTS and I["runtime_base"] == BASE
         and I["profile_contract"] == PROFILE, "exact combined fixture, parents and strict profile")
    def fixed(pin):
        need(type(pin) is dict and type(pin.get("path")) is str and pin["path"]
             and not pin["path"].startswith("/") and ".." not in pin["path"].split("/"),
             "one explicit repository source path")
        raw = read(pin)
        need(type(raw) is bytes and identity(raw) == wanted(pin), "whole source identity " + pin["path"])
        return raw

    for family in PARENTS.values():
        for pin in family.values():
            fixed(pin)
    parent_I = json.loads(fixed(PARENTS["public4019"]["fixture"]))
    parent_program = fixed(PARENTS["public4019"]["package_verifier"])
    parent = types.ModuleType("public4019_complete_original_source_verifier")
    parent.__file__ = PARENTS["public4019"]["package_verifier"]["path"]
    exec(compile(parent_program, parent.__file__, "exec", dont_inherit=True, optimize=0), parent.__dict__)
    parent_component, original, public4019 = parent.verify(parent_I, fixed)
    need(original == fixed(BASE) and public4019 == fixed(PARENTS["public4019"]["runtime"])
         and parent_component["full_parent_routes"] is True,
         "complete prior public11, mean and native-union routes replayed by their unchanged verifier")
    for role in ("base_source", "base_native", "candidate_component", "source_construction",
                 "union_source_inputs", "build_fixture", "common_build_fixture", "source_spec",
                 "public_contract", "native_tools", "dependencies"):
        need(I[role] == parent_I[role], "same exact4019 core and original custody role " + role)
    for role in ("prepare", "build", "gate", "initializer", "bind_public_package",
                 "original_mean_driver", "original_mean_source_controls"):
        need(I["programs"][role] == parent_I["programs"][role], "unchanged original producer/import role " + role)

    component = json.loads(fixed(I["runtime_loading_component"]))
    candidate = fixed(I["programs"]["runtime_candidate"])
    qualifier = fixed(I["programs"]["qualifier"])
    initializer = fixed(I["programs"]["initializer"])
    need(component["schema"] == SCHEMA and component["parents"] == PARENTS
         and component["candidate"] == I["programs"]["runtime_candidate"]
         and component["qualifier"] == I["programs"]["qualifier"]
         and component["package_verifier"] == I["programs"]["package_verifier"]
         and component["initializer"] == I["programs"]["initializer"]
         and I["candidate"] == I["programs"]["runtime_candidate"]
         and I["component"] == I["runtime_loading_component"]
         and component["native_HIA_source"] == CORE_SOURCE
         and initializer == fixed(PARENTS["public4019"]["initializer"]),
         "whole independent runtime, qualifier, verifier and complete original initializer")

    f32, arg = fixed(PARENTS["f32_mean100"]["runtime"]), fixed(PARENTS["arg164"]["runtime"])
    f32_component = json.loads(fixed(PARENTS["f32_mean100"]["component"]))
    arg_component = json.loads(fixed(PARENTS["arg164"]["component"]))
    need(f32_component["canonical_before"] == BASE
         and f32_component["candidate_after"] == PARENTS["f32_mean100"]["runtime"]
         and len(f32_component["edits"]) == 4
         and arg_component["before"] == BASE
         and arg_component["after"] == PARENTS["arg164"]["runtime"]
         and len(arg_component["edits"]) == 2,
         "complete original F32mean100 and arg164 endpoints")
    replay(original, f32_component["edits"], f32)
    replay(original, [dict(row, offset_in_current_after_bytes=row["offset_in_current_before_bytes"])
                      for row in arg_component["edits"]], arg)
    inserted, arg_edits = insertion_edits(public4019, arg_component["edits"])
    actual, load_edits = literal_edits(inserted, loader_pairs(I["programs"]["qualifier"]))
    need(actual == candidate and component["arg_insertions"] == arg_edits
         and component["loader_edits"] == load_edits
         and component["loader_literal_edits"] == [
             dict(old=before, new=after) for unused, before, after in loader_pairs(I["programs"]["qualifier"])],
         "whole candidate is exactly two old arg blocks and explicit strict-loader rebinding")
    replay(public4019, arg_edits + load_edits, candidate)
    expected_qualifier, qualifier_edits = qualifier_derivation(
        fixed(PARENTS["public4019"]["qualifier"]), I)
    need(qualifier == expected_qualifier and component["qualifier_derivation"] == qualifier_edits,
         "whole original native admission retained with only explicit source/profile/proof bindings")
    old_load, new_load = parent.load_body(public4019), parent.load_body(candidate)
    need(literal_edits(old_load, loader_pairs(I["programs"]["qualifier"]))[0] == new_load,
         "exact whole strict loader; no old-profile fallback")
    protected_begin = b'    source = canonical(profile["source_directory"], True)\n'
    protected_end = b'    proof = dict('
    old_q = fixed(PARENTS["public4019"]["qualifier"])
    old_span = old_q[old_q.index(protected_begin):old_q.index(protected_end)]
    new_span = qualifier[qualifier.index(protected_begin):qualifier.index(protected_end)]
    need(old_span == new_span and component["complete_native_admission_body"] == identity(old_span),
         "whole SOURCE/two-cold64-object/ELF/stack/130-process/Owner readback body preserved")

    previous_methods = parent.declarations(public4019)
    methods, arg_methods, f32_methods = map(parent.declarations, (candidate, arg, f32))
    added = {"Tensor.argmin", "Tensor.argmax", "Runtime._arg_reduce"}
    need(set(methods) == set(previous_methods) | added and not (set(previous_methods) & added),
         "exactly the original three arg methods added, with no scalar-index extension")
    for name, raw in previous_methods.items():
        if name != "Runtime._load":
            need(methods[name] == raw, "complete public4019 declaration preserved " + name)
    for name in added:
        need(methods[name] == arg_methods[name], "complete original arg164 declaration " + name)
    for name in ("Tensor.sum", "Runtime._sum"):
        need(methods[name] == f32_methods[name], "whole original F32 sum method " + name)
    f32_mean, f32_mean_edits = literal_edits(f32_methods["Runtime._mean"], F32_MEAN_PAIRS)
    need(f32_mean == methods["Runtime._mean"]
         and component["existing_F32_mean_dispatch_derivation"] == f32_mean_edits,
         "original full F32 mean operation retains its exact existing F64/multi-axis dispatch")
    need(methods["Runtime._mean_dimensions"] == previous_methods["Runtime._mean_dimensions"]
         and b"if any(type(axis) is not int for axis in dimensions):" in methods["Runtime._mean_dimensions"]
         and component["later_bool_parser_fix_included"] is False,
         "the known later-bool parser boundary stays explicit pending its separate actual SOURCE closure")

    U = json.loads(fixed(CORE_UNIT_INPUTS))
    rows = {row["name"]: row for row in U["complete_units"]}
    need(len(rows) == 64 and I["complete_core_unit_inputs"] == CORE_UNIT_INPUTS,
         "one unchanged complete64-unit4019 image")
    for entry in CORE_ARG_UNITS:
        row = rows[entry["name"]]
        need(row["candidate"] == row["base"]
             and wanted(row["candidate"]) == wanted(entry["pin"])
             and row["candidate"]["path"] == entry["pin"]["path"]
             and row["candidate"]["name"] == entry["name"]
             and fixed(row["candidate"]) == fixed(row["base"]),
             "existing opcode60017 provider unit is whole-byte unchanged " + entry["name"])
    need(component["core_arg_provider_units"] == CORE_ARG_UNITS,
         "exact existing arg family providers; no second image or new native operator")

    need(I["f32_versioned_plan"] == F32_VERSIONED_PLAN
         and I["programs"]["f32_versioned_suite"] == F32_VERSIONED_SUITE,
         "exact versioned plan and whole suite endpoints")
    original_plan = json.loads(fixed(PARENTS["f32_mean100"]["plan"]))
    plan = json.loads(fixed(I["f32_versioned_plan"]))
    suite = fixed(I["programs"]["f32_versioned_suite"])
    expected_suite, suite_edits = literal_edits(fixed(PARENTS["f32_mean100"]["suite"]), F32_SUITE_PAIRS)
    need(suite == expected_suite and component["f32_suite_derivation"] == suite_edits
         and plan["paired_cases"] == original_plan["paired_cases"]
         and plan["retained_sum"] == original_plan["retained_sum"]
         and plan["paired_case_count"] == 100
         and plan["native_only_controls"] == original_plan["native_only_controls"][:4]
         and plan["native_empty_owner_proofs_per_cold_execution"] == 6,
         "all original100 paired cases/comparators and four applicable lifecycle controls")
    migration = plan["versioned_control_migration"]
    retired = ["mean-f64-unsupported", "mean-tuple-unsupported", "mean-list-unsupported"]
    need(migration["original_plan"] == PARENTS["f32_mean100"]["plan"]
         and migration["original_suite"] == PARENTS["f32_mean100"]["suite"]
         and migration["original_controls"] == original_plan["native_only_controls"]
         and migration["active_controls"] == plan["native_only_controls"]
         and [row["name"] for row in migration["retired_rejection_controls"]] == retired
         and all(row["claimed_pass"] is False for row in migration["retired_rejection_controls"])
         and migration["original_seven_control_suite_reexecuted"] is False
         and migration["old_success_transferred"] is False,
         "three old refusal controls are explicit versioned boundary migrations, never old-suite PASS")
    arg_plan = json.loads(fixed(PARENTS["arg164"]["plan"]))
    need(arg_plan["paired_case_count"] == len(arg_plan["paired_cases"]) == 164
         and len(arg_plan["native_only_controls"]) == 4
         and I["original_arg_plan"] == PARENTS["arg164"]["plan"]
         and I["programs"]["original_arg_suite"] == PARENTS["arg164"]["suite"],
         "whole original arg164 suite and four controls remain directly callable")

    route_names = ["public4019", "f32_mean100", "arg164"]
    need([row["role"] for row in component["routes"]] == route_names
         and all(row["finish"] == I["programs"]["runtime_candidate"] for row in component["routes"])
         and [row["start"] for row in component["routes"]] == [
             PARENTS[name]["runtime"] for name in route_names]
         and component["full_parent_routes"] is True
         and component["complete_original_arg_methods_byte_equal"] is True
         and component["complete_public4019_methods_except_loader_byte_equal"] is True,
         "three complete parent source routes with whole reversible endpoints")
    for name in ("canonical_installation_modified", "old_image_qualification_transferred",
                 "actual_CPython", "actual_native", "actual_Torch", "full_PyTorch_qualification"):
        need(component[name] is False and I[name] is False, "explicit pending scope " + name)
    return component, original, candidate
