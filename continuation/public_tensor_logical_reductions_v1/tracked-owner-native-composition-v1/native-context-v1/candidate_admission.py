"""Admit the exact current logical/tracked Runtime only after whole same-job SOURCE.

The original two-cold object, ELF, stack, process, EOF and Owner-probe checks
remain complete. Missing explicit current context refuses before arguments.
"""
import collections
import hashlib
import json
import os
from pathlib import Path
import struct
import sys
import types

FIXED = json.loads(r'''{"base_source":{"path":"tools/current_runtime/main3908_unified_f64_mse_scalar_view44_v1/contract.json","blob_sha":"191540daad5585891282fffd02662cdc661b0a61","bytes":252799,"sha256":"8de57c1a1b4e30bb846f90b6539b247959f848c11103aa40dc98ff7fc207dd7c"},"base_native":{"path":"tools/current_runtime/main3908_unified_f64_mse_scalar_view44_native_v1/contract.json","blob_sha":"cc4d4d03dbe5f6819a106dcf1a928ae9e6e449f1","bytes":242068,"sha256":"5e0e2cbe56ef25b3b8df551092625f1a8e9505f2a1053759f9f6a7ebe5d92e51"},"base_SOURCE_snapshot":"a24b1caec67232f57cc04624359bfe0aac4e1707","candidate_component":{"path":"continuation/f64_mean_avx2_order_union_v1/export-closure-v1/complete-component.json","blob_sha":"0b16e21ffcbddcf08bb391baf3e460676bf3abdd","bytes":476708,"sha256":"e07f420217f0c092853bccb4ec323dfdb3cf02bcca16873354a48194c372b844"},"source_construction":{"path":"continuation/public_tensor_logical_reductions_v1/tracked-owner-common-v1/common/construction.json","blob_sha":"78d59f2a9b9a03a6e95f284d905db50d6fd3e00c","bytes":21913,"sha256":"f9daf3fc7659d1c8c98eafd435e87896610b9e499ffca8bee37a9e44575d70ab"},"prepare":{"path":"continuation/public_tensor_logical_reductions_v1/tracked-owner-common-v1/native-context-v1/prepare.py","blob_sha":"8d5432def833ed9340cb96e0a917c5722aea2f3c","bytes":27615,"sha256":"cc0c5c5e771dc58a2d8cc6b509f82fd42277931e7b4bdf9186868b343e0c6677"},"build":{"path":"continuation/public_tensor_logical_reductions_v1/tracked-owner-common-v1/native-context-v1/build.py","blob_sha":"a515f9a9db375daeea686235069ebb97df7e3ea7","bytes":25564,"sha256":"ee6baf67b6a89c43fa8678c665328da4d288884b5d4d04fd481da68baa1f7a08"},"runtime_base":{"path":"tools/public_tensor_training_f64_mse_reductions_v1/package/heptatorch/tensors.py","blob_sha":"62d744f943d07914be10c18de2b037db9da32a20","bytes":123475,"sha256":"40eb8aa86ff98d33844865965eb48d8f29743fb7724080ea9e1c70c6835cd6b2"},"source_spec":{"path":"tools/public_tensor_training_f64_mse_reductions_v1/package/heptatorch/profiles/training-source-spec.json","blob_sha":"01feed809f78099c72bc3e1a2440ce8825f97936","bytes":28872,"sha256":"1537fb181e09f0f3b95321210f56a342826367039fcc2e4fd169cb55dbe27dbe"},"public_contract":{"path":"tools/public_tensor_training_f64_mse_reductions_v1/contract.json","blob_sha":"efb834fdccb5c1a2dc2b74e6a41fba536025bbe6","bytes":123710,"sha256":"ac0e20b5a0ccef148c5018ac92c6f265e4f21dc6a979c5a46826c5aba985df83"},"dependencies":{"common":{"path":"tools/current_runtime/main3908_unified_f64_mse_scalar_view44_native_v1/common.py","blob_sha":"dff5f44377b2885f8fa7ec3256d3b9281aa877c7","bytes":5155,"sha256":"3f5c43d2c271a51059d29fd159d96da68ab0730be966a6c5efd3e0b68b560605"},"original_native_build":{"path":"tools/current_runtime/main3908_unified_f64_mse_scalar_view44_native_v1/build.py","blob_sha":"98a207784c950d1b7a7a4c94b298208226e9644a","bytes":18874,"sha256":"e3cd56079122f0f10642a4d3897943027d6c4176ffcabe5eba98b2a76b225efa"},"portable":{"path":"continuation/public_tensor_4019_reductions_union_v1/tracked-metadata-owner-preservation-v1/portable.py","blob_sha":"9e6bf85f59cb39ea199c29093026f06f68cda91e","bytes":18797,"sha256":"d9c38ca51f964b7e798b144303f76521425440c69448a3dd501c280951f6fb74"},"elf":{"path":"tools/current_runtime/main3908_unified_f64_mse_scalar_view44_native_v1/elf.py","blob_sha":"7b404252f59eabee931295419c75c4278f75acf4","bytes":7884,"sha256":"2c2379090d65db6bc6671ac0f607ce38e9895141daf72fb514f606a3e0b4af90"},"original_native_run":{"path":"tools/current_runtime/main3908_unified_f64_mse_scalar_view44_native_v1/run.py","blob_sha":"da1b592235d3389bb39886530365674717c8e044","bytes":19680,"sha256":"3bf3a0493dad89d421a4a9fa66c20c25359e19a29df450a2681931108947ec9f"},"observer":{"path":"tools/current_runtime/main3908_unified_f64_mse_scalar_view44_native_v1/observer.py","blob_sha":"2fa6da932ecff4e0134782bf75b88d13f0554129","bytes":4624,"sha256":"fd7153991c0453d455c222c7bf6d8fb2c517dfe2e06afa4d162d5cc66b2af76b"},"owner_client":{"blob_sha":"be3c2f608bea3971be3e0bd72a1322f5f64f2106","bytes":9780,"path":"tests/differentiable_view_native_review/owner_client.py","sha256":"dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b"},"wire":{"blob_sha":"89bae4e52991554e40824eb4abdafe2f6f9a29b7","bytes":4215,"path":"tests/differentiable_view_native_review/protocol.py","sha256":"7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9"},"memory_observer":{"blob_sha":"6415e3e76c81a65e166edeacbcdbdfbeb94e8c1e","bytes":6156,"path":"tests/rankn_tensor/observer.py","sha256":"59ef9fee5d6cede4f5a42c3bba69fd017d80c208f7037fdd6b4e4933dc244547"},"stack_inspector":{"blob_sha":"1212da145674c3dd3f2afcd319d02a38b5cf9bc6","bytes":4962,"path":"tools/stack_budget/inspect_stack.py","sha256":"71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92"},"supervisor":{"blob_sha":"d4341ebeaea9423433f92b1ea19807445a843724","bytes":9586,"path":"tests/current_runtime_process.py","sha256":"36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"},"candidate_typed_calls":{"path":"continuation/f64_mean_avx2_order_union_v1/native-qualification-v1/typed_calls.py","blob_sha":"73ecc1fbd1e38512084668c93a6cd7876a83dd65","bytes":3731,"sha256":"133ae54dbbbd3661a6753332ca3a2df334301c5a76b97b89c742dce1d9dc82c2"},"union_source_admission":{"path":"continuation/public_tensor_logical_reductions_v1/tracked-owner-common-v1/common/source_admission.py","blob_sha":"ade7a8e529233c0b48c4c8c2da988730a4647bcd","bytes":39768,"sha256":"253665b3c60212f825966bf7da146cd4a8e1d4a9c0e000c7de5e2fca40cda80a"},"original_portable":{"path":"tools/current_runtime/main3908_unified_f64_mse_scalar_view44_native_v1/portable.py","blob_sha":"2c5fc4ea5d306941ad89de7f2f9a0a95659191eb","bytes":18797,"sha256":"9182c60bff15e42343438154b2e771caff311241e57f2286b163d91f9037957d"},"candidate_probe_composer":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/probe_composer.py","blob_sha":"a5a95772cab10bf1356b0464f284416e596e7d4d","bytes":15785,"sha256":"37e0b1ad90b1e4fd51d7758ac9567407f3046ba6d8ef768591b024adda9098bf"},"owner_source_controls":{"path":"continuation/public_tensor_4019_reductions_union_v1/tracked-metadata-owner-preservation-v1/source_controls.py","blob_sha":"7402a299aa3dd76cd7d3143f1cea1d48c886e115","bytes":94432,"sha256":"6d8c944e29080056a78b65c1310922233bcf6ff1d110e4e7734bf346e3b7e3f7"}},"native_tools":{"compiler":{"bytes":729088,"sha256":"b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"},"runtime_linker":{"bytes":421888,"sha256":"083667843c5ff479e5a282c0fc5053c75257c696291a4c9baf4f2ad0de2bee89"},"session_linker":{"bytes":450560,"sha256":"63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68"}},"candidate_source":{"blob_sha":"71227ddd093529ef2ff642cb6550646218dc04dc","bytes":13396449,"sha256":"14e1d1975333f9586a18204b1ee163d6c0ea9118dc1e79870c718f92b9a2e897"},"main":{"core_functions":4019,"native_definitions":4047,"global_exports":4030,"signatures":9773,"external_declarations":5726,"all_calls":45478,"external_calls":31889,"objects":64},"probe":{"all_calls":45486,"external_calls":31896,"native_definitions":4048,"owner_probe":{"blob_sha":"ee8bb6edab410d20867a68189f5c4848b6b2ed23","bytes":52979,"sha256":"d90d8be98196cd102a720b03c51056b7543458b3665d33dc66112bf11d8cb0a1"}},"union_source_inputs":{"path":"continuation/public_tensor_logical_reductions_v1/tracked-owner-common-v1/common/source-admission-input.json","blob_sha":"1b2f78c5d97d0d062f8e3b055d766a2b73452816","bytes":7860,"sha256":"9897c031c8b22f3690085dd69e9fde7c13ed67fa96dba78bbb5385216b4583d6"},"build_fixture":{"path":"continuation/public_tensor_logical_reductions_v1/tracked-owner-common-v1/native-context-v1/fixture-input.json","blob_sha":"9bf5e25b20b6033c9e4ab3028e2883a279ee08d2","bytes":341745,"sha256":"0c9912eac936c40ad7e2d21fdea75688be1f2e82000437859fa5153e542e3376"},"parent_suites":{"mean":{"plan":{"path":"continuation/f64_mean_ad_v1/native-qualification-v1/case-plan.json","blob_sha":"25672e1bf7ee984e5742c304b9314332e6d68452","bytes":50520,"sha256":"df054336062175aa30fdd3ee8df7a6c855a9cc9c1bb403a190bfc38337ea1033"},"suite":{"path":"continuation/f64_mean_ad_v1/native-qualification-v1/suite.py","blob_sha":"a6328cca962eea610459cc7da4adf4f5d5d81a62","bytes":47754,"sha256":"5266e8357b545790aec1e26d8e7de3ea4b35a5ed4af0d6754295900cb99c2fca"},"native_adapter":{"path":"continuation/f64_permute_gradient_layout_v1/version-native-qualification-v1/native_adapter.py","blob_sha":"d83fbddd6567070bd500fa399cae40b15b319800","bytes":17542,"sha256":"ca054d555bf0ad50439c250f83e7b394f0ff0ee774899decd615ae5ce73c6c77"},"paired_cases":71,"native_only_controls":14},"typed":{"plan":{"path":"continuation/typed_permute_noad_v1/native-qualification-v1/actual-plan.json","blob_sha":"7c78876be41c0f9be3addcc0ebeb4dbb629452d1","bytes":142467,"sha256":"8da2e0dbde58e834e086f8ad6f6c6ca47b70b336daeb7c6a0cc707e2bd9df10f"},"suite":{"path":"continuation/typed_permute_noad_v1/native-qualification-v1/actual_suite.py","blob_sha":"8684405b1b38638dc2acc1e7d7df621bafbe03fa","bytes":26283,"sha256":"54c6c07748de831d38d6ece9209e57ceaafbefa4e6cc3f75eb2c99b48fca918f"},"native_adapter":{"path":"continuation/typed_permute_noad_v1/native-qualification-v1/native_adapter.py","blob_sha":"d27acbc84a946254d4330e04ea0b862b0fa3e4ae","bytes":17524,"sha256":"4170e135343d9d6819c2c1a9baaa63296fa0de47bc463b791115c3c99e5375ec"},"paired_cases":70,"native_only_controls":15}},"parent_fixtures":{"mean":{"path":"continuation/f64_mean_ad_v1/native-qualification-v1/fixture-input.json","blob_sha":"d2a9ed5fb6575077ec785264b37b015a33ec4d11","bytes":68095,"sha256":"c03f2da74e08ff08bb165291caee8164923d98468f5d6a5dd9b9d11ef773ced8"},"typed":{"path":"continuation/typed_permute_noad_v1/native-qualification-v1/fixture-input.json","blob_sha":"a3294e1e1f4d0e8da0d6fc4105470ddc09e78a0d","bytes":43162,"sha256":"c9c20aa3a4906058ce8be33416bed435b3429ad0bd6f72aa13b9468a5d732786"}},"owner_component":{"path":"continuation/public_tensor_4019_reductions_union_v1/tracked-metadata-owner-preservation-v1/owner-metadata-component.json","blob_sha":"0fff0a64173adfeb64a5fe7f42c738d2d4a2efc8","bytes":83478,"sha256":"cb53df7f677ba5c7f382ce80fc2618562503cc8e7a2131b11961f90617e53159"},"complete_unit_inputs":{"path":"continuation/public_tensor_4019_reductions_union_v1/tracked-metadata-owner-preservation-v1/complete-64-unit-inputs.json","blob_sha":"e84820628940751660b3177396da965985b38339","bytes":152908,"sha256":"e1b472cb6c6514bd6ebda7a176d177ca9848618854efcded5f0df9da891d2ac4"},"owner_source_input":{"path":"continuation/public_tensor_4019_reductions_union_v1/tracked-metadata-owner-preservation-v1/source-input.json","blob_sha":"df7cf8eca15cf682360f3ff5b2a7a6ae1a345935","bytes":66185,"sha256":"275eb341aa7a01b42a7397c2b01458a974ed67947c759e9d0e4de157bf38f8cf"},"owner_source":{"path":"continuation/public_tensor_4019_reductions_union_v1/tracked-metadata-owner-preservation-v1/owners.hepta","blob_sha":"8c60cbb880203af9ba579b31567e7e11d6b6cf5c","bytes":50575,"sha256":"232bab5da26d0868a603e5949cef32fd5aae0ad3cfc2d52c995fbdd18b5e46c7"}}''')
PUBLIC = json.loads(r'''{"parents":{"public11":{"runtime":{"path":"continuation/tensor_public_interfaces_v1/r11-combined-v1/candidate-tensors.py","blob_sha":"21ca08179396e0a2174fdbde206d47730a1606c3","bytes":126140,"sha256":"ba152853dc528804760abd287b4ece070a0e5ab201994f9034d5b91a52c79bc5"},"component":{"path":"continuation/tensor_public_interfaces_v1/r11-combined-v1/complete-combined-component.json","blob_sha":"fb51fc465d3d9aa68095e4c6d5bb6b640ef52f44","bytes":266793,"sha256":"037e4f52184f0a945352e3eb46d7b795992b3c32b6d2a0306f3b829f12bd3805"},"fixture":{"path":"continuation/tensor_public_interfaces_v1/progress-preservation-v1/fixture-input.json","blob_sha":"845a7799b7dc3f71be9077ed92e954ae85754f21","bytes":17430,"sha256":"c232fcf6d343becfa7820780601e3d84ebb35f0988975d22a30e8e8a8e411a3b"},"suite":{"path":"continuation/tensor_public_interfaces_v1/r11-combined-v1/suite.py","blob_sha":"8934f3568ec882558eeb421e92c3615e183021bd","bytes":14126,"sha256":"d1d97d78c631009223b1966286c365e63d24602c062d61f290020c0588b3c4fa"},"plan":{"path":"continuation/tensor_public_interfaces_v1/r11-combined-v1/cases.json","blob_sha":"a0bf98aeb83550f200993e0ec77015db7bbd3929","bytes":17905,"sha256":"69d64cf4321a560ae004b82cfb6526d74e42c2c95a8722c979a522ad39819725"}},"mean":{"runtime":{"path":"continuation/f64_mean_ad_v1/public-qualification-v1/candidate-tensors.py","blob_sha":"a86eb26199411210e74535c0147b818bb95ee429","bytes":139552,"sha256":"3545598a6f7a4d00b57976bb04a2689f3632056f24ecfb20e8fb29be5b986dfc"},"component":{"path":"continuation/f64_mean_ad_v1/public-qualification-v1/runtime-loading-component.json","blob_sha":"09b35b7be952ddf77c4995d9086cde77ffd2d7c3","bytes":346048,"sha256":"560b8d52670824e8e27ab5bdaa5604d082a0cdaf6bb9378afa989788b20b0c7a"},"fixture":{"path":"continuation/f64_mean_ad_v1/public-qualification-v1/fixture-input.json","blob_sha":"da98e6227f75d8f34151eb471c590d3ee918ceb4","bytes":75961,"sha256":"c8980bed9374906c0615f68b0b94649af8463a321308af4eb7366c3b9b3f6c34"},"qualifier":{"path":"continuation/f64_mean_ad_v1/public-qualification-v1/candidate_admission.py","blob_sha":"f9d0bca0f504d088750b15151d62268bae004da1","bytes":22218,"sha256":"958e02a86e469f37a54eae5be1a6b3a8f73e542daee6793c73eca8eda1ba1508"},"initializer":{"path":"continuation/f64_mean_ad_v1/public-api-v1/candidate-init.py","blob_sha":"5dc389d0a4fe82f0b5e8fd1a557107aa4d293215","bytes":462,"sha256":"8757bf10ac7adbc972513561e64f78bdfb35238afc8d03cf34715e4aeb325b73"},"public_component":{"path":"continuation/f64_mean_ad_v1/public-api-v1/complete-component.json","blob_sha":"b912116cf37921b97a2887be59a7d356c2641ddc","bytes":106303,"sha256":"43abbd778c8287b016ba8531b708b81a0ac9ce66f51615f4ef479af6ebf8ed82"},"source_controls":{"path":"continuation/f64_mean_ad_v1/public-qualification-v1/run_source_interfaces.py","blob_sha":"840b9d7d3821a8e78a546831aff8db481acbcd41","bytes":12901,"sha256":"e7fb10f84f8cde986a677092aa9e0a0d80bedb5ce04edb50d2994b17c325c4ca"},"driver":{"path":"continuation/f64_mean_ad_v1/public-qualification-v1/driver.py","blob_sha":"4e80e6d6b46d37197bbe731c7eb98d917fbfb512","bytes":95758,"sha256":"0d733e6c605bcd63fdb7646df0ec707567ad65e875043f89357400879a99b05c"},"binder":{"path":"continuation/f64_mean_ad_v1/public-api-v1/bind_public_package.py","blob_sha":"72109bc24c59b1c262ef2527a7144fb6d25c7c43","bytes":5425,"sha256":"49dce3a3c9dafa831892fea7f801cdd4bf28635565983af00da9edcc56258b7d"},"public_suite":{"path":"continuation/f64_mean_ad_v1/public-api-v1/public_suite.py","blob_sha":"9c058d0cbab01022a78bfe49ce3e295ab3172ca0","bytes":12332,"sha256":"a861d19054c2b408cb72073f25452531342d246b15a162793f074b0c2492bb47"},"public_plan":{"path":"continuation/f64_mean_ad_v1/public-api-v1/public-entry-plan.json","blob_sha":"0239e9abc9f881c08c912750fd4184d11133e42f","bytes":7408,"sha256":"b1b40e78e879b83bba527cc5244fe477f41eee449a8a3e68877843396c5e5127"},"extension":{"path":"continuation/f64_mean_ad_v1/public-api-v1/public_api_extension.py","blob_sha":"56d2c46d19b2668d4f110f25f1cf161fcbd5f80b","bytes":1828,"sha256":"fd7445a51b3e790e4702edbbc98b1935083dad158c729bc5d4852e208ce5859d"},"package_verifier":{"path":"continuation/f64_mean_ad_v1/public-qualification-v1/package_verifier.py","blob_sha":"8a91e0f81faae1a18ae827af1e9b52d1cc5b7bcc","bytes":7408,"sha256":"d53c0e2a43cd6318ee76614462f6354240cf5536360bb109e9b0067fb57b6b2b"}},"native_union":{"runtime":{"path":"continuation/f64_mean_avx2_order_union_v1/native-qualification-v1/candidate-tensors.py","blob_sha":"6e065b089fb5f65f868ed52e2e6e02adc8ce27e3","bytes":122999,"sha256":"1781d9f002f592729a583d4e8cadcc2124923bb21b87a1b0124e8bde97c0ab69"},"component":{"path":"continuation/f64_mean_avx2_order_union_v1/native-qualification-v1/runtime-loading-component.json","blob_sha":"a3300fdd54211829da848bb5515cd93511528ded","bytes":277067,"sha256":"bc9d0c2a5a32705d330977676bee74becc3e073ed372baa33558567f6fff8a08"},"qualifier":{"path":"continuation/f64_mean_avx2_order_union_v1/native-qualification-v1/candidate_admission.py","blob_sha":"cb3399140198301259e76ce566e3287f2c54f41f","bytes":28239,"sha256":"6306450356313058e6c93d64632b2f895917409bbe190794cce8be5579f7c0e3"},"build_fixture":{"path":"continuation/f64_mean_avx2_order_union_v1/native-qualification-v1/fixture-input.json","blob_sha":"cb5c886fa1777cdf312501aa805d5b3ba18d03b4","bytes":114796,"sha256":"d0b79dd4f493f5ccffbee1e7b84b15fb8deb3f005fc04981bd8b13c2e0b1d6b0"},"mean_fixture":{"path":"continuation/typed_permute_f64_mean_ad_union_v1/native-qualification-v1/mean-fixture-input.json","blob_sha":"8d78cd8680b4f13f137e63a88d95b6d599d27858","bytes":109037,"sha256":"f4553f0fbe0b87df953e23d5d5a2a928d7ee4ec2e0dd8db08dd98b0c0947d0de"},"typed_fixture":{"path":"continuation/typed_permute_f64_mean_ad_union_v1/native-qualification-v1/typed-fixture-input.json","blob_sha":"60bb3448e4ea95dd7c2713298285fe589390770c","bytes":106943,"sha256":"321ca32843c929650eb51d8ad00695070a549f0ec9aef49e0a7c10af1ce224ff"},"source_inputs":{"path":"continuation/f64_mean_avx2_order_union_v1/native-qualification-v1/source-input.json","blob_sha":"0d40370696778600a8792d6c1c7d19d5185fca64","bytes":7221,"sha256":"6b5682e7a4415b565254b49b795786128c0f90cc47480743617f7421cad38649"},"hia_component":{"path":"continuation/f64_mean_avx2_order_union_v1/complete-component.json","blob_sha":"9b27ef6457d1e30c0b701fb8028688a6c9f1c917","bytes":476648,"sha256":"882f665d179883b22104dbaba6bc3ace5a1fc3c707f4bd88a87f821085759ee0"},"construction":{"path":"continuation/f64_mean_avx2_order_union_v1/construction.json","blob_sha":"d1e807d5b6634252d7e20601705869f15e0577fb","bytes":337879,"sha256":"4f5b8e933d44bef660f75f50ab289e42443aa0592fabbfcf31fdbbfa7c02f4d4"},"actual_pipeline_source_report":{"path":"continuation/actual_collector_terminal_recovery_v1/union-pipeline-source/69991f959ba1f541baf70f0c3b25586eef7b3490/decoded-report.json","blob_sha":"17c28b5f97c18ef3b1b4373b897541fe810c9bab","bytes":34470,"sha256":"0969091efc15f6ec2987cb7cf028688e4cd1fb50481b6b2b288d1174405b7c39"}},"public4019":{"runtime":{"path":"continuation/f64_mean_avx2_order_union_v1/public-interfaces-mean-source-v1/candidate-tensors.py","blob_sha":"f9d14d00c1915fa860abac051219d46bdad2ab10","bytes":142389,"sha256":"d69208e672e05e9af98218693f93dc7e4a64036f7b80cfc7b8b35c9289f41a4e"},"component":{"path":"continuation/f64_mean_avx2_order_union_v1/public-interfaces-mean-source-v1/runtime-loading-component.json","blob_sha":"f33e96e22b735865a7523ed7d78723f09825b10e","bytes":888707,"sha256":"156312d6cbe9baf3111691eb9f9e69af55b00cd61df98838f46310032c141dce"},"fixture":{"path":"continuation/f64_mean_avx2_order_union_v1/public-interfaces-mean-source-v1/fixture-input.json","blob_sha":"c605346b9e7571178604eb13e0077167da262ee0","bytes":139026,"sha256":"ddedd70eeb59e195d185470d2482a7eabd9965c86ac18d9964fa8d213bbef595"},"qualifier":{"path":"continuation/f64_mean_avx2_order_union_v1/public-interfaces-mean-source-v1/candidate_admission.py","blob_sha":"d0bca7ccfdfbe5a6180268a52cb0c5ec172f1869","bytes":35840,"sha256":"de862b58768145dbe5dc3d67db4dde7071349cd904cdc10b95a736d9d97a6576"},"package_verifier":{"path":"continuation/f64_mean_avx2_order_union_v1/public-interfaces-mean-source-v1/package_verifier.py","blob_sha":"06bc4f93679000a45209343bd42bf2bf2bd27f63","bytes":34417,"sha256":"8e4b808fdb8587808ad12d192aa32acf41200520c4d3ccb73afcd5a429211315"},"initializer":{"path":"continuation/f64_mean_ad_v1/public-api-v1/candidate-init.py","blob_sha":"5dc389d0a4fe82f0b5e8fd1a557107aa4d293215","bytes":462,"sha256":"8757bf10ac7adbc972513561e64f78bdfb35238afc8d03cf34715e4aeb325b73"}},"f32_mean100":{"runtime":{"path":"continuation/public_tensor_f32_mean_v1/frontend-v1/candidate-tensors.py","blob_sha":"c54ca54abb6382fee1e0acb8fb797aee1e06e515","bytes":132346,"sha256":"ada2cecb7c6c31f1bae74e5a257c1b1a89fcf6ebc00af0e893f4f16227e8d95f"},"component":{"path":"continuation/public_tensor_f32_mean_v1/frontend-v1/complete-frontend-component.json","blob_sha":"9865730715a7361da21e0bd4eeb4e806621617ba","bytes":16116,"sha256":"bb3d97236a903087940d87e100331b0475767758d5141811bd0676fe4b443150"},"fixture":{"path":"continuation/public_tensor_f32_mean_v1/native-qualification-v1/fixture-input.json","blob_sha":"9dfef194e8ec90a01ac18521d8499d707fc9d16c","bytes":23744,"sha256":"e78fe9d20fb19b16234ac31c83ee4f54de1016ed9869db330e1f4ea9918cf842"},"suite":{"path":"continuation/public_tensor_f32_mean_v1/native-qualification-v1/suite.py","blob_sha":"37a56ef3a2a795ccfde5c43a00b42219a5586d1a","bytes":26698,"sha256":"42d91d5662810fe6e116afd9d00be8be71ae05fee89cd04a05b5c16bbddcb733"},"plan":{"path":"continuation/public_tensor_f32_mean_v1/native-qualification-v1/case-plan.json","blob_sha":"571b6a065ff816cd8c9be2258a74ea0c072e78ee","bytes":74242,"sha256":"2edf4516a4ca255992a7163d37cd961d804b616b9725eeaa9d4df34d05ea2e17"}},"arg164":{"runtime":{"path":"continuation/public_tensor_arg_reduce_v1/frontend-v1/candidate-tensors.py","blob_sha":"4f18439cdfa73fe66c515f8bbc8f40e2faab2519","bytes":127680,"sha256":"d0351f1e25045252fe02f263d7527bcd7e18b50456adf83c171983fe0aedbd31"},"component":{"path":"continuation/public_tensor_arg_reduce_v1/frontend-v1/complete-frontend-component.json","blob_sha":"7ee13998981e546355eec0736b3f907d61855e25","bytes":7139,"sha256":"828f624d7e77a6fedef7f9ae3238ded05831e3608af0e93e5174c19052ef0487"},"fixture":{"path":"continuation/public_tensor_arg_reduce_v1/native-qualification-v1/fixture-input.json","blob_sha":"c94123deabe9610b625b57cf9c0c8dd430336616","bytes":19042,"sha256":"8542e616d1c36510b8c782602a6a5037c906ca5669c773ccd3711be5fc6f3689"},"suite":{"path":"continuation/public_tensor_arg_reduce_v1/native-qualification-v1/actual_suite.py","blob_sha":"4c4dd0a17ee27f3f19420ddf1da594cf7b3cc9c8","bytes":23026,"sha256":"46db9fe44385c09eae9e08e019e80cb0456200adcbce932571ad08f7511e7d20"},"plan":{"path":"continuation/public_tensor_arg_reduce_v1/native-qualification-v1/actual-plan.json","blob_sha":"e6427b75a4e8769c7ff49825b47f002ac9389213","bytes":84916,"sha256":"4b48b29e5a85c9704db941b4e39453b49ef96c5ca6e0b81a015f934fb0fe4a03"}},"reductions_union":{"runtime":{"path":"continuation/public_tensor_4019_reductions_union_v1/frontend-v1/candidate-tensors.py","blob_sha":"d550ee333d3bd1d5ce040bbc74aea17b4c93149a","bytes":146633,"sha256":"120e18494170d6641ba35e327d19073e7187bef88c3c63e594414019001e35b6"},"component":{"path":"continuation/public_tensor_4019_reductions_union_v1/frontend-v1/runtime-loading-component.json","blob_sha":"1a018df1490c90ed06f8899a3d66b229527dafe3","bytes":58074,"sha256":"fc03c5ab4e304643dec0b53f0258d3c9c7546700660b0088070760214a8306b6"},"fixture":{"path":"continuation/public_tensor_4019_reductions_union_v1/frontend-v1/fixture-input.json","blob_sha":"3ff4a6eb768999aa16c6e5f2722aeb957b6f427a","bytes":160623,"sha256":"603825e9612f46c8593c632ebafe067b65f5890d8d57bb53945bcecdd42373e5"},"qualifier":{"path":"continuation/public_tensor_4019_reductions_union_v1/frontend-v1/candidate_admission.py","blob_sha":"da2fd20da8ea899a1987c767423a3b785669ae8f","bytes":39955,"sha256":"b1e401049665fc6ada68338227a35d59acb1741a13dae572cf9a2e6ae412f1b8"},"package_verifier":{"path":"continuation/public_tensor_4019_reductions_union_v1/frontend-v1/package_verifier.py","blob_sha":"77b2691d743a5855bc918ad67324841b25aaeace","bytes":36603,"sha256":"f808c5f62fe78033fada976c60bf1b17a1fad809b575461500b8f3a5d23b744b"},"source_controls":{"path":"continuation/public_tensor_4019_reductions_union_v1/frontend-v1/source_controls.py","blob_sha":"21f610f3048ba0f6919961f6bd81f30730358e72","bytes":25687,"sha256":"ca7da9e68229609a67413e462fc992e7df8d3945ef4489b7d9771b15f491b88c"},"stage_package":{"path":"continuation/public_tensor_4019_reductions_union_v1/frontend-v1/stage_public_package.py","blob_sha":"d904fdfcd238bf2473a9020f2c7db70b04f06b95","bytes":32483,"sha256":"afa28b04155611b70358b1382e62e794f4bb5bab9442faa9f10144a9a8dfa963"},"initializer":{"path":"continuation/f64_mean_ad_v1/public-api-v1/candidate-init.py","blob_sha":"5dc389d0a4fe82f0b5e8fd1a557107aa4d293215","bytes":462,"sha256":"8757bf10ac7adbc972513561e64f78bdfb35238afc8d03cf34715e4aeb325b73"}},"scalar_index":{"runtime":{"path":"continuation/public_tensor_arg_reduce_scalar_index_v1/frontend-v1/candidate-tensors.py","blob_sha":"038d380d14e033d509452f07ef8644bf1ed32226","bytes":129704,"sha256":"7efc5138ac325e52287a4b6a25eb49eaa68ff6c4250b93514bb2871049df69c1"},"component":{"path":"continuation/public_tensor_arg_reduce_scalar_index_v1/frontend-v1/complete-frontend-component.json","blob_sha":"4ea468c1ccc7bc6b7d54b9f044ed6cf7b4b8ff7a","bytes":20096,"sha256":"1a260d300f79ea90392dd30c2d3e846fcfef55e4da134bab357ff344adf36ff4"},"source_checker":{"path":"continuation/public_tensor_arg_reduce_scalar_index_v1/frontend-v1/check_source.py","blob_sha":"6b2e83545dc9ff50de456d7d7fabe4ed39c9cb06","bytes":41832,"sha256":"774355a69b0a08e9d857a6e5f6e180a7fc88df0826bfa7562907ad972e0c10e5"},"source_fixture":{"path":"continuation/public_tensor_arg_reduce_scalar_index_v1/source-qualification-v1/complete-inputs.json","blob_sha":"82094f5c7d3de2d3f354d9caf3e441e1452e1571","bytes":12859,"sha256":"ab682a6d2c908eadff132a46f9a404fbacf443dda97f6ce1409841655bb7c2dd"}},"export_closed_native_union":{"runtime":{"path":"continuation/f64_mean_avx2_order_union_v1/export-closure-v1/candidate-tensors.py","blob_sha":"e34481bb9722d5b7773d71ea15a00531b926bd80","bytes":122999,"sha256":"ae8f000ebbf0a92c7a8317d4f7ee7f6f193a247adcf6b676b8deee2da58728d8"},"component":{"path":"continuation/f64_mean_avx2_order_union_v1/export-closure-v1/runtime-loading-component.json","blob_sha":"6ea7f8c905beff491dd6e104294837ec301729ff","bytes":276696,"sha256":"7bea88779c97bcc339cd09a6987410a463bd91a5a3e554928b84f8fd71857726"},"qualifier":{"path":"continuation/f64_mean_avx2_order_union_v1/export-closure-v1/candidate_admission.py","blob_sha":"efe58fe3e7a00482d882874a86d94f3557614c9f","bytes":28239,"sha256":"4acb6712d37d4f5cd8f4c8281c7c6213f7e4d62f23f6075d8466c4f721213a2a"},"build_fixture":{"path":"continuation/f64_mean_avx2_order_union_v1/export-closure-v1/fixture-input.json","blob_sha":"d54737006eef1475f8eb9ae21c19581d671411fc","bytes":129968,"sha256":"320c6a21cb96bd5225ff559684d7cc331adcf741e3ae82d6d637853792765d5c"},"source_inputs":{"path":"continuation/f64_mean_avx2_order_union_v1/export-closure-v1/source-input.json","blob_sha":"c47b6aa20c755a6a06b95889ffe2bdc8ea86a3da","bytes":8526,"sha256":"f292a7886089f4a657f6374eebb40f0cdf3a4db04572b4cb7e910e99ce5f873b"},"hia_component":{"path":"continuation/f64_mean_avx2_order_union_v1/export-closure-v1/complete-component.json","blob_sha":"0b16e21ffcbddcf08bb391baf3e460676bf3abdd","bytes":476708,"sha256":"e07f420217f0c092853bccb4ec323dfdb3cf02bcca16873354a48194c372b844"},"construction":{"path":"continuation/f64_mean_avx2_order_union_v1/export-closure-v1/construction.json","blob_sha":"089d9b1a8dab05379b73262a33ea444ebd80582a","bytes":338149,"sha256":"060a160e29bd5fd010c167bc9a330da114734af34333b0124681140e36fb5277"},"complete_units":{"path":"continuation/f64_mean_avx2_order_union_v1/export-closure-v1/complete-64-unit-inputs.json","blob_sha":"638f87aedf5d2df45785e81ba50bb8ac40079c8b","bytes":126272,"sha256":"6f83aeb2ab553076e889dfdd56490ffb1db68199f7229f7acbbdffa05747f583"},"source_admission":{"path":"continuation/f64_mean_avx2_order_union_v1/export-closure-v1/source_admission.py","blob_sha":"3c86f200491dafcd6c4c623b9864d31b38b7ad0a","bytes":48879,"sha256":"72ceee7c6e4c458d05fe58f6230649a2145938fd9fd560c6012bdc8262611b3d"},"portable_source_controls":{"path":"continuation/f64_mean_avx2_order_union_v1/export-closure-v1/portable_source_controls.py","blob_sha":"7a22378852b351a56fcf9587a21de6dceba9ff3d","bytes":19659,"sha256":"c0658164991f39f5e6d52dbfc859e1e534b85411645ccf94546a61702028529e"},"export_closure_derivation":{"path":"continuation/f64_mean_avx2_order_union_v1/export-closure-v1/export-closure-derivation.json","blob_sha":"8379495fe66e156591045adca6c22593c0557e21","bytes":105904,"sha256":"e22b095b7f3dc0786a23755e0ea0fc3b77db4323812b11ddf3f0ce7202a064d0"}},"composition_v2":{"runtime":{"path":"continuation/public_tensor_4019_reductions_union_v1/composition-v2/candidate-tensors.py","blob_sha":"72069fe4a6b1f9e4e392382ee1c0d84294d3811c","bytes":148723,"sha256":"e2e227c36618a34e4f7d1ceac8d9544b3cba3337b21afcae51c2a3ef471d08d5"},"component":{"path":"continuation/public_tensor_4019_reductions_union_v1/composition-v2/runtime-loading-component.json","blob_sha":"6285ec26443229b18df2c99f349ecc9dbc7a8244","bytes":105278,"sha256":"e93943bb3ee72b0dbd7defc915af5d99ec9363ba6fd38dd96f0673c902c24115"},"fixture":{"path":"continuation/public_tensor_4019_reductions_union_v1/composition-v2/fixture-input.json","blob_sha":"eee4a640e24ab5da889545eaabc6ca01bc7282fd","bytes":195419,"sha256":"ba1a8cf976b21ddf5e7273fab6059c7e57ab688e721019b4bbd3941e11eb2d4e"},"package_verifier":{"path":"continuation/public_tensor_4019_reductions_union_v1/composition-v2/package_verifier.py","blob_sha":"c8650f1a2c39511992580ae71ce7a612ddef0881","bytes":56620,"sha256":"fda64cdc95c6a37a76bde34ab00e19976a9773f2d16c12ad458ab6f08f27f010"},"qualifier":{"path":"continuation/public_tensor_4019_reductions_union_v1/composition-v2/candidate_admission.py","blob_sha":"0d2c0e80d505748649120302b6c39083433e9a97","bytes":46022,"sha256":"004b74d4bc773c81bb7b77ebecffaa46e3778286cfa8bdbb5173e3ed97197899"},"initializer":{"path":"continuation/f64_mean_ad_v1/public-api-v1/candidate-init.py","blob_sha":"5dc389d0a4fe82f0b5e8fd1a557107aa4d293215","bytes":462,"sha256":"8757bf10ac7adbc972513561e64f78bdfb35238afc8d03cf34715e4aeb325b73"},"source_controls":{"path":"continuation/public_tensor_4019_reductions_union_v1/composition-v2/source_controls.py","blob_sha":"e4d9a76bb1b80bb2b1ea254fb30b5de512d05870","bytes":29915,"sha256":"589c77a18c4abe119625ed438238934c00dbca5fae2f7ecc717444a0250e446e"},"scalar_behavior_controls":{"path":"continuation/public_tensor_4019_reductions_union_v1/composition-v2/scalar_behavior_controls.py","blob_sha":"3297e1c410e059cdb8d16aaf113b84d89399d1b8","bytes":44785,"sha256":"90067259d3bff65ec109494715cbba4d5d213d6ca83792e96da0fffd80f987e9"},"stage_package":{"path":"continuation/public_tensor_4019_reductions_union_v1/composition-v2/stage_public_package.py","blob_sha":"1855f18fd415264d2473e81ca2fd7917ec481ea7","bytes":32612,"sha256":"cfca76c15484fe16bfd4185718ef63433e281d646b0ba3fd425f46d00f0d68a7"}},"integer_axis":{"runtime":{"path":"continuation/public_tensor_4019_reductions_union_v1/integer-axis-semantic-merge-v1/candidate-tensors.held.py","blob_sha":"01fac3fbfe7b377d728d27d834c80759faa73e5d","bytes":148889,"sha256":"25aa0d897cc0c3005f1ca1fff613d7f02bb13015c1262143a5765a19207ab441"},"component":{"path":"continuation/public_tensor_4019_reductions_union_v1/integer-axis-semantic-merge-v1/complete-single-method-derivation.json","blob_sha":"46d2b9b34ccf8c4d08ffc04498a672913a0b49f8","bytes":327021,"sha256":"7714837d0b427bc46b29c81c935a3ef02544585afbee2ef1f6ce499c62766bc8"},"original_runtime":{"path":"continuation/public_tensor_f32_multi_axis_mean_integer_v1/frontend-v1/candidate-tensors.py","blob_sha":"6f141daa1b309b3939400caf3ed457f0440c4fc9","bytes":137890,"sha256":"2c33a6f2d365486eb58be4dfa2148cd6edaf32a7ff329acc2e4b17aa1c6aef46"},"original_component":{"path":"continuation/public_tensor_f32_multi_axis_mean_integer_v1/frontend-v1/complete-frontend-component.json","blob_sha":"077bc66b47cae829daa66f17377d397b4e1d9044","bytes":30394,"sha256":"16c79d8c295f1eda789256ab83d5bb2e6e643d834987c25ff3420aea469c6055"},"original_delta":{"path":"continuation/public_tensor_f32_multi_axis_mean_integer_v1/frontend-v1/complete-mean-to-multi-axis-delta.json","blob_sha":"3d834942720bdeadc57fba5f9f479c5c56e13c1d","bytes":293487,"sha256":"969089dfc2ca5ccc77ff4c1320f266d33bd2c67de5bbabd2568783c70030b5cc"},"source_program":{"path":"continuation/public_tensor_4019_reductions_union_v1/integer-axis-semantic-merge-v1/source-ci-v1/check_source.py","blob_sha":"c3ebafab8bea24f769c8e22a9f1e5d89669aec35","bytes":69793,"sha256":"1443c37fc0288aa9d0850e1287a5a8a575c73a28eeadf2cc122cf7a8ed6195a3"},"source_input":{"path":"continuation/public_tensor_4019_reductions_union_v1/integer-axis-semantic-merge-v1/source-ci-v1/source-input.json","blob_sha":"debd2bff1f86de052288dc3a1dad4f1040021a06","bytes":10372,"sha256":"efc828904d7bed700af6b80928d0c0410ed5d9ff1c5a8b8b505b170d626c7832"}},"integer_canonical":{"fixture":{"path":"continuation/public_tensor_4019_reductions_union_v1/integer-axis-composition-v1/fixture-input.json","blob_sha":"986ac83095f87df0871c50be78fab6fa40981f7a","bytes":216488,"sha256":"5389d7b008b2aec577a2025d0edacff501ec304f8d6a78f0c90ae1e88b31f3c6"},"component":{"path":"continuation/public_tensor_4019_reductions_union_v1/integer-axis-composition-v1/runtime-loading-component.json","blob_sha":"42f0267fddfdf3e8f821373cb6c8695e7d947b7f","bytes":117510,"sha256":"bce8cc9476cb6fc5c2f9bd39c364d2fab65d497d074e9a8f1a4ed6cc824d89c4"},"runtime":{"path":"continuation/public_tensor_4019_reductions_union_v1/integer-axis-composition-v1/candidate-tensors.py","blob_sha":"82a272efa88d220f02aaa78b3fd11af7e495045a","bytes":148911,"sha256":"98d66e0fe8f13aa9be46ce7fbe55ff0e860d6c616c12cbf46fb597bd63d4759c"},"qualifier":{"path":"continuation/public_tensor_4019_reductions_union_v1/integer-axis-composition-v1/candidate_admission.py","blob_sha":"bc59074010943d5a261c77e83629b39202a92c52","bytes":50388,"sha256":"38be276ef638417d01721dcb97c73f4ac28482263a96dcf0345b60679d9441f0"},"package_verifier":{"path":"continuation/public_tensor_4019_reductions_union_v1/integer-axis-composition-v1/package_verifier.py","blob_sha":"4912fd75c95d7eab5c6dd8d25dbdedfa8cb76b39","bytes":74336,"sha256":"b45426dd708bb453a3076727f500e3ebe7c42070c440cc844f3977e711616809"},"source_controls":{"path":"continuation/public_tensor_4019_reductions_union_v1/integer-axis-composition-v1/source_controls.py","blob_sha":"b38f45d3c44345526e35fbbbcb02316ec5cbdc8d","bytes":30925,"sha256":"99737f59fd09e991e695e0a8cd03711ae3f236a02ca147968ac08ff4cc650d21"},"stage_package":{"path":"continuation/public_tensor_4019_reductions_union_v1/integer-axis-composition-v1/stage_public_package.py","blob_sha":"b0c967d6adce3cdc1609ded257f57476c58068e4","bytes":32673,"sha256":"aa4675bb459a1f8c60cee1f1d88db232ad6e4c18b467d1dcab48bd6a09424dcf"}},"owner_canonical":{"fixture":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/public/fixture-input.json","blob_sha":"da99949c66272f7275b08eded74960154c2d172e","bytes":238643,"sha256":"49d0a2825f9d34a4188e0e0e9332c95bedba278bf9c60b6ca1b9a89b560d0f13"},"runtime":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/public/candidate-tensors.py","blob_sha":"d61df06c0e55bb88dccfaeac6895d6ece686657c","bytes":151023,"sha256":"656d4de387237c5819cf3afe8357ca696c05ce8fad4653d58d084c426b96aea0"},"initializer":{"path":"continuation/f64_mean_ad_v1/public-api-v1/candidate-init.py","blob_sha":"5dc389d0a4fe82f0b5e8fd1a557107aa4d293215","bytes":462,"sha256":"8757bf10ac7adbc972513561e64f78bdfb35238afc8d03cf34715e4aeb325b73"},"component":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/public/runtime-loading-component.json","blob_sha":"b0a6e50dc6cbeade098cd3815a8296e526306b4c","bytes":187291,"sha256":"5390873f743ffbd590167de275fc20a740f26a5ca85506ef089c317935d9dc80"},"qualifier":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/public/candidate_admission.py","blob_sha":"fc2fe05767085abb0f715cef3af826644d7df6ff","bytes":55716,"sha256":"77cd1555f5d1c5fd94c7d6c4eb906f34b72a5eb992f1e8509c46081429cd86bc"},"package_verifier":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/public/package_verifier.py","blob_sha":"31f06d7c4faf36f966fb3b1811895607fdb14050","bytes":89658,"sha256":"d042b0b0222cbf43abac5cdfa8e8e9661bb35e9877ac5a1b296189364324af00"},"source_controls":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/public/source_controls.py","blob_sha":"d41a2fcaf182076be1bc15493b6e7176b8992845","bytes":33512,"sha256":"de1d87930582ea5b101fbbf0dec2fb524ed2c4bc7fc6953a5a79280f80d60950"},"stage_package":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/public/stage_public_package.py","blob_sha":"b796ffef3a80b4c4cea2cbcb0c51c618df17fef4","bytes":33270,"sha256":"bae2adcaf4822e8e02724fcb7012e8ac2a21d3e73333af427a0db7b2821135aa"}},"isfinite_frontend":{"component":{"path":"continuation/public_tensor_isfinite_v1/frontend-source-v1/frontend-component.json","blob_sha":"a6f73146105d5a8a4472114e87d39d1c30f5d35d","bytes":418325,"sha256":"73e1b7f03faf835b2ba74b8f4e6a1f37daf7b4952c0032ccd6c6a00e9a5a7063"},"runtime":{"path":"continuation/public_tensor_isfinite_v1/frontend-source-v1/candidate-tensors.py","blob_sha":"755b55cba2ff8c64ae0699ad0e8cf30c92dbecf2","bytes":153284,"sha256":"7b8367abd832e14502586382b8df330640200af79e28482554713db7798b10cc"},"initializer":{"path":"continuation/public_tensor_isfinite_v1/frontend-source-v1/candidate-init.py","blob_sha":"c6fc1de405597c8c26a998140bff3b793cdef3d5","bytes":484,"sha256":"f010647554e768bd9d2347593b8ce831d4c5886688535ec0e0ba7b0678b01e2d"},"source_input":{"path":"continuation/public_tensor_isfinite_v1/frontend-source-v1/source-input.json","blob_sha":"a6a3744041ce674bb4a3f2754a7cb0f5197f0778","bytes":27838,"sha256":"5e607474ec3210421ec93cb9fbb828419cace331913f0c9b74e9ab5935a64500"},"source_controls":{"path":"continuation/public_tensor_isfinite_v1/frontend-source-v1/source_controls.py","blob_sha":"1e6e55fcc7d3dc2c8212e32c84ed36b013bf13df","bytes":43726,"sha256":"0afc3073cf777d1eadb7c9f750d4ed0bddac5e28fe5d6b013ff516775a805a53"},"construction":{"path":"continuation/public_tensor_isfinite_v1/frontend-source-v1/source-construction.json","blob_sha":"1ca5ab9fdcd924fa743ae619d5b54e327db675ed","bytes":150102,"sha256":"c1972376db599a7c46f4409776f2d36a2a4a4c471455d33bf6ca0961a0b8403c"}},"isfinite_canonical":{"fixture":{"path":"continuation/public_tensor_isfinite_v1/public-admission-v1/fixture-input.json","blob_sha":"aa1a9b2ec4a0e65c380f3c24acbb07dcbf555e71","bytes":255512,"sha256":"6cb5d48004fb7546b08701eaf787536a1662a6fa74a9ba7e27a756fca795084b"},"runtime":{"path":"continuation/public_tensor_isfinite_v1/public-admission-v1/candidate-tensors.py","blob_sha":"e856718e08201fa21b4f38d182b401f40d4b76c3","bytes":154024,"sha256":"4eb36c032c226aa34cdbc8f8a3583c9994c37923c9a5ba80f352dcbb9fb46bcb"},"initializer":{"path":"continuation/public_tensor_isfinite_v1/frontend-source-v1/candidate-init.py","blob_sha":"c6fc1de405597c8c26a998140bff3b793cdef3d5","bytes":484,"sha256":"f010647554e768bd9d2347593b8ce831d4c5886688535ec0e0ba7b0678b01e2d"},"component":{"path":"continuation/public_tensor_isfinite_v1/public-admission-v1/runtime-loading-component.json","blob_sha":"1f181f127bdcb54024859f9e1d51735989267f09","bytes":479178,"sha256":"caa85bef6ec36687acb2fd96c27d35c25b3a792cc611fdd149d9ac13b4c1a127"},"qualifier":{"path":"continuation/public_tensor_isfinite_v1/public-admission-v1/candidate_admission.py","blob_sha":"a48cb8635d35bb5cdf02c65adf376633e90e965f","bytes":59557,"sha256":"68e7a9f7ed554b44fc2a3d14c51f4306083cd5bb189866410b61ef91ad65347b"},"package_verifier":{"path":"continuation/public_tensor_isfinite_v1/public-admission-v1/package_verifier.py","blob_sha":"a86f72cf2f42b97d94eb574942a8ad837e6647e0","bytes":90532,"sha256":"9afc453abea4c0f372aa08fdca5c5afb80d85fb7a053b57ff8f4500d45da9522"},"source_controls":{"path":"continuation/public_tensor_isfinite_v1/public-admission-v1/source_controls.py","blob_sha":"47f23545155308dc56a59ad8ceaf2416a7f68395","bytes":24691,"sha256":"d957163217f1c3075437d73ea5224b37eae8db7daa1dceb728b1f3db45768c2a"},"stage_package":{"path":"continuation/public_tensor_isfinite_v1/public-admission-v1/stage_public_package.py","blob_sha":"e3cce1cd8eb44df562b45873142a79a2f8049e61","bytes":33223,"sha256":"a309bde9a599ea8d0f25b0df93a48ec2c39968c7564592c4d90c29cea2047614"}},"predicate_extension":{"component":{"path":"continuation/predicate_public_extension_v1/frontend-source-v1/frontend-component.json","blob_sha":"31b19c7b1dcebe4d43efa8203081857f2f7a4c1c","bytes":452356,"sha256":"6a0464352f206c43c22bef4a993f6c8556d69f48de4e1900e249dd4f58198105"},"runtime":{"path":"continuation/predicate_public_extension_v1/frontend-source-v1/candidate-tensors.py","blob_sha":"d9096b5d7c458cc7e9c13db441972d4a5468a5ac","bytes":158288,"sha256":"2ca527d41b37d01e6855a296faaad823c6385d89028276aa41b11c76d37736af"},"initializer":{"path":"continuation/predicate_public_extension_v1/frontend-source-v1/candidate-init.py","blob_sha":"39ef1d3608116649f4e7be3365ded173a1120373","bytes":580,"sha256":"012b5a0624d6cf4e6726a5d532efa94102a9822060a19f214e021be964b2df89"},"source_controls":{"path":"continuation/predicate_public_extension_v1/frontend-source-v1/source_controls.py","blob_sha":"8ec9dbf3c25da07cd215daf524263b090a0e4c52","bytes":50142,"sha256":"49fa4cb4a9ddbd650799d74df9f99fa4e815748bba80068349df52740d3f8cab"},"source_input":{"path":"continuation/predicate_public_extension_v1/frontend-source-v1/source-input.json","blob_sha":"b0788a094beca4beedecce5bc7699ed1d57ea689","bytes":39301,"sha256":"5ff4cca0ff7be2f1ebd416dcbc165643271171ff7681aceaf3e8b145435135be"}},"logical_reductions":{"component":{"path":"continuation/public_tensor_logical_reductions_v1/frontend-source-v1/frontend-component.json","blob_sha":"a3aff9e4b3542231a82277f95423cde9fefc9918","bytes":506000,"sha256":"455c84bda7daf68beb6b13df366743b5ccd333c20f857cff40d04e74a8c1dd20"},"runtime":{"path":"continuation/public_tensor_logical_reductions_v1/tracked-owner-composition-v1/candidate-tensors.py","blob_sha":"28a63e1dd434cd2c3fe7d3d0aa6e1e60e40996eb","bytes":165090,"sha256":"13297381cd433227a750f025d563fd84303526b0711a5c6933fbd33d980ca45f"},"initializer":{"path":"continuation/public_tensor_logical_reductions_v1/frontend-source-v1/candidate-init.py","blob_sha":"3cc103f101721d45feaed153703cfb4338dfa232","bytes":635,"sha256":"6b6b1889f4195502676ffb4c743e3b0651ee9efe5a11aaaadd4e9ab62f88cb2c"},"functional":{"path":"continuation/public_tensor_logical_reductions_v1/frontend-source-v1/logical_reductions.py","blob_sha":"3bb7a3cb413921bb66eb55f21a741145fb2f0ee8","bytes":682,"sha256":"1b59ed7499e0508a90095fd0c9da5bec6fe7b7c4a59989b0a8c2edcfb6d6ca63"},"source_fixture":{"path":"continuation/public_tensor_logical_reductions_v1/tracked-owner-composition-v1/fixture-input.json","blob_sha":"10d117754c3c9583f2f5e95ee9b36ba9e80c5d44","bytes":219192,"sha256":"96b344ad817912df54e6f34726078694eddf6da81f9301e980086007a9953d57"},"source_verifier":{"path":"continuation/public_tensor_logical_reductions_v1/tracked-owner-composition-v1/package_verifier.py","blob_sha":"13eb5ab15e9ee1e1cacc4b2d15a992836734f813","bytes":27144,"sha256":"6ae9ccd68fa7cf94a8fb2bcc0c40c5e4482ae788405180498804336f73447066"}},"tracked_metadata_owner":{"owner_source":{"path":"continuation/public_tensor_4019_reductions_union_v1/tracked-metadata-owner-preservation-v1/owners.hepta","blob_sha":"8c60cbb880203af9ba579b31567e7e11d6b6cf5c","bytes":50575,"sha256":"232bab5da26d0868a603e5949cef32fd5aae0ad3cfc2d52c995fbdd18b5e46c7"},"component":{"path":"continuation/public_tensor_4019_reductions_union_v1/tracked-metadata-owner-preservation-v1/owner-metadata-component.json","blob_sha":"0fff0a64173adfeb64a5fe7f42c738d2d4a2efc8","bytes":83478,"sha256":"cb53df7f677ba5c7f382ce80fc2618562503cc8e7a2131b11961f90617e53159"},"complete_unit_inputs":{"path":"continuation/public_tensor_4019_reductions_union_v1/tracked-metadata-owner-preservation-v1/complete-64-unit-inputs.json","blob_sha":"e84820628940751660b3177396da965985b38339","bytes":152908,"sha256":"e1b472cb6c6514bd6ebda7a176d177ca9848618854efcded5f0df9da891d2ac4"},"common_fixture":{"path":"continuation/public_tensor_logical_reductions_v1/tracked-owner-common-v1/common/fixture-input.json","blob_sha":"79babd2127c337a498158810d42f389c19b1b2db","bytes":288300,"sha256":"f7dc4596bad3ab7f99daca6306f95e3afacab3352cf79993b98dbb9744402f75"},"source_admission":{"path":"continuation/public_tensor_logical_reductions_v1/tracked-owner-common-v1/common/source_admission.py","blob_sha":"7ec4ec2f6ec38ab8df986cd4f00cb6ec99e72e7f","bytes":21764,"sha256":"2ee120e255e07abb49150f611d0a50d9a92926921b59bc3d70e87735a39d0e04"}}},"initializer":{"path":"continuation/public_tensor_logical_reductions_v1/frontend-source-v1/candidate-init.py","blob_sha":"3cc103f101721d45feaed153703cfb4338dfa232","bytes":635,"sha256":"6b6b1889f4195502676ffb4c743e3b0651ee9efe5a11aaaadd4e9ab62f88cb2c"},"profile_schema":"heptatorch.public-logical.complete-native-runtime-profile.v1","package_verifier":{"path":"continuation/public_tensor_logical_reductions_v1/tracked-owner-native-composition-v1/native-context-v1/package_verifier.py","blob_sha":"e27d113478a57542278bb233ea9f1c000efd0bc8","bytes":46871,"sha256":"518ebfbea6a99ae3d9509e8e30e15fc5e7b3c8f8e6639edc9d7919f77ef0c456"}}''')
PREFIX = "continuation/public_tensor_logical_reductions_v1/tracked-owner-native-composition-v1/native-context-v1/"
CONTEXT_REQUEST = json.loads(r'''{"path":"continuation/current_job_supervised_context_v1/context_request.py","blob_sha":"2010c38663a85fdf9c8ee692094a0fe224f169cc","bytes":17831,"sha256":"c0ebdc7f039ed62469f71432d51ac7910468911285fed951790f3f21b62c7fdc"}''')


def need(ok, message):
    if not ok:
        raise ValueError("F64 mean reduction-order union candidate admission: " + message)


def whole(raw):
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def wanted(pin):
    return {key:pin[key] for key in ("blob_sha", "bytes", "sha256")}


def canonical(path, directory=False):
    path = Path(path).absolute()
    need(path.resolve(strict=True) == path and not path.is_symlink()
         and (path.is_dir() if directory else path.is_file()), "canonical complete input")
    return path


def _complete_logical_tracked_native_admit(build, repository, side, package, dtype_runtime, *, canonical_source_context=None):
    if canonical_source_context is None:
        raise RuntimeError(HELD_REASON)
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and __debug__ and side in ("a", "b"), "original isolated CPython and cold side")
    root, build, package = canonical(repository, True), canonical(build, True), canonical(package, True)
    need(type(canonical_source_context) is dict and set(canonical_source_context) ==
         {"schema", "execution_input", "supervised_context"}
         and canonical_source_context["schema"] == "heptatorch.public-logical.current-native-context.v1",
         "closed actual current context without an environment mapping")
    request_path = root / CONTEXT_REQUEST["path"]
    request_raw = request_path.read_bytes()
    need(whole(request_raw) == wanted(CONTEXT_REQUEST), "whole fixed current context request program")
    request = types.ModuleType("actual_native_runtime_parent_context_request")
    request.__file__ = str(request_path)
    exec(compile(request_raw, str(request_path), "exec", dont_inherit=True, optimize=0), request.__dict__)
    context_proof = request.verify_request(canonical_source_context["supervised_context"])
    need(context_proof["role"] == "native-" + side,
         "only the actual explicitly supervised cold child can enter native Runtime admission")
    workspace = Path(context_proof["context"]["GITHUB_WORKSPACE"])
    canonical_root = canonical(workspace / ".canonical-source", True)
    need(root == canonical(workspace / ".native-active", True)
         and canonical_root != root, "separate immutable canonical SOURCE and actual native roots")
    common_path = root / FIXED["dependencies"]["common"]["path"]
    common_raw = common_path.read_bytes()
    need(whole(common_raw) == wanted(FIXED["dependencies"]["common"]), "entire original native custody source")
    C = types.ModuleType("f64_mean_ad_candidate_custody")
    C.__file__ = str(common_path)
    exec(compile(common_raw, str(common_path), "exec", dont_inherit=True, optimize=0), C.__dict__)
    inputs = C.Inputs()
    inputs.bind(common_path, FIXED["dependencies"]["common"])
    need(inputs.bind(request_path, CONTEXT_REQUEST) == request_raw,
         "whole actual current request source under original physical custody")
    def bind(pin):
        value = inputs.bind(C.relative(canonical_root, pin["path"]), pin)
        need(whole(value) == wanted(pin), "whole fixed Git/source identity " + pin["path"])
        return value
    def module(pin, name):
        bind(pin)
        return inputs.module(C.relative(root, pin["path"]), pin, name)
    profile_raw = inputs.bind(package / "profiles/public4019-logical-complete-owner-runtime.json")
    profile = C.decode(profile_raw)
    need(set(profile) == {"schema", "status", "fixture", "native_repository", "build",
                          "source_directory", "base_source_directory", "original_native_contract",
                          "active_native_sha256", "dtype_runtime_directories", "source", "native",
                          "complete_build_report", "old_image_qualification_transferred", "canonical_source_context"}
         and profile["schema"] == PUBLIC["profile_schema"]
         and profile["status"] == "ACTUAL_CANDIDATE_BUILD_ONLY_PENDING_THIS_PUBLIC_SUITE"
         and profile["native_repository"] == str(root) and profile["build"] == str(build)
         and profile["source"] == FIXED["candidate_source"]
         and profile["old_image_qualification_transferred"] is False
         and profile["canonical_source_context"] == canonical_source_context,
         "closed explicit candidate-only runtime profile")
    need(profile["fixture"]["path"] == PREFIX + "fixture-input.json",
         "one explicit source-owned public union fixture; no prior image profile")
    fixture_raw = bind(profile["fixture"])
    I = C.decode(fixture_raw)
    need(I["schema"] == "heptatorch.public-logical.complete-native-canonical-fixture.v1"
         and I["status"] == "PENDING_ACTUAL_SOURCE_AND_NATIVE"
         and I["base_SOURCE_snapshot"] == FIXED["base_SOURCE_snapshot"]
         and I["parents"] == PUBLIC["parents"]
         and I["programs"]["package_verifier"] == PUBLIC["package_verifier"]
         and I["programs"]["initializer"] == PUBLIC["initializer"]
         and I["build_fixture"] == FIXED["build_fixture"]
         and I["union_source_inputs"] == FIXED["union_source_inputs"],
         "both complete public parents and the exact shared union build")
    for family in PUBLIC["parents"].values():
        for pin in family.values():
            bind(pin)
    for suite_key in ("mean", "typed"):
        bind(FIXED["parent_fixtures"][suite_key])
        for role in ("plan", "suite", "native_adapter"):
            bind(FIXED["parent_suites"][suite_key][role])
    suite_key = "public-any-all-eight-original-finite-populations"
    build_fixture_raw = bind(FIXED["build_fixture"])
    build_I = C.decode(build_fixture_raw)
    need(build_I["schema"] == "heptatorch.public-logical-reductions.tracked-common.native-fixture-input.v1"
         and build_I["status"] == "PENDING_ACTUAL_SOURCE_AND_NATIVE"
         and build_I["candidate_component"] == FIXED["candidate_component"]
         and build_I["source_construction"] == FIXED["source_construction"]
         and build_I["union_source_inputs"] == FIXED["union_source_inputs"]
         and build_I["owner_component"] == I["owner_component"] == FIXED["owner_component"]
         and build_I["complete_unit_inputs"] == I["complete_core_unit_inputs"] == FIXED["complete_unit_inputs"]
         and build_I["owner_source_input"] == I["owner_source_input"] == FIXED["owner_source_input"],
         "the common build is explicitly the union source, with both parent routes")
    for key in ("base_source", "base_native", "candidate_component", "source_construction",
                "runtime_base", "source_spec", "public_contract", "native_tools"):
        need(I[key] == FIXED[key], "exact source-owned candidate role " + key)
    for role in ("prepare", "build"):
        need(I["native_build_programs"][role] == FIXED[role], "fixed complete candidate native producer " + role)
        bind(FIXED[role])
    for role, pin in FIXED["dependencies"].items():
        need(I["dependencies"][role] == pin, "fixed original complete dependency " + role)
        bind(pin)
    helper_raw = inputs.bind(Path(__file__).resolve(strict=True), I["programs"]["qualifier"])
    need(whole(helper_raw) == wanted(I["programs"]["qualifier"]), "this whole candidate qualifier")
    runtime_raw = inputs.bind(package / "tensors.py", I["programs"]["runtime_candidate"])
    verifier = module(PUBLIC["package_verifier"], "public4019_reductions_union_source_verifier")
    runtime_component, original_runtime, verified_runtime = verifier.verify(I, bind)
    activation = verifier.require_current_activation(canonical_source_context, canonical_root, I, bind)
    need(activation["canonical_fixture"] == profile["fixture"]
         and activation["context"]["roots"]["native"] == str(root)
         and activation["context"]["roots"]["canonical"] == str(canonical_root)
         and activation["current_common_build"]["build_root"] == str(build)
         and activation["reference_child_only"] is False,
         "complete exact current source and build activation before Runtime admission")
    activation_files = [activation["execution_input"]]
    activation_files += [activation["canonical_source"][key] for key in (
        "complete_original_report","complete_original_consumer_protocol","complete_original_postgate",
        "original_source_exit","original_gate_exit")]
    activation_files += list(activation["canonical_source"]["complete_streams"].values())
    activation_files += [activation["current_common_build"][key] for key in (
        "complete_outer_gate","complete_child_result","original_native_contract","active_native_contract")]
    for fact in activation_files:
        inputs.bind(canonical(fact["path"]), fact["identity"])
    need(verified_runtime == runtime_raw
         and whole(runtime_raw) == wanted(I["programs"]["runtime_candidate"])
         and runtime_component["full_parent_routes"] is True,
         "complete public11 and mean composition with the exact strict union loader")
    need(inputs.bind(package / "_public4019_logical_complete_owner_verifier.py",
                     PUBLIC["package_verifier"]) == bind(PUBLIC["package_verifier"])
         and inputs.bind(package / "_public4019_logical_complete_owner_qualifier.py",
                         I["programs"]["qualifier"]) == helper_raw,
         "whole installed verifier and qualifier are the fixed source-owned modules")
    spec_raw = inputs.bind(package / "profiles/training-source-spec.json", FIXED["source_spec"])
    need(whole(spec_raw) == wanted(FIXED["source_spec"]), "original helper/spec identity retained separately")
    base_spec = C.decode(spec_raw)
    P = C.decode(bind(FIXED["public_contract"]))
    for rel, pin in P["installed_package"].items():
        original = bind(pin)
        target = package.parent / rel
        if rel == "heptatorch/tensors.py":
            need(inputs.bind(target, I["programs"]["runtime_candidate"]) == runtime_raw,
                 "whole public runtime matches the reconstructed three-parent candidate")
        elif rel == "heptatorch/__init__.py":
            need(inputs.bind(target, PUBLIC["initializer"]) == bind(PUBLIC["initializer"]),
                 "complete corrected mean initializer and actual public exports")
        else:
            need(inputs.bind(target, pin) == original, "all other original package bytes unchanged")
    source = canonical(profile["source_directory"], True)
    base_source = canonical(profile["base_source_directory"], True)
    original_native_path = canonical(profile["original_native_contract"])
    original_native_raw = inputs.bind(original_native_path, FIXED["base_native"])
    need(whole(original_native_raw) == wanted(FIXED["base_native"]), "whole original preactivation contract")
    original_native = C.decode(original_native_raw)
    active_native = C.contract(profile["active_native_sha256"], inputs)
    changed = {"native_execution_enabled", "status", "actual_source_qualification"}
    need({k:v for k,v in active_native.items() if k not in changed}
         == {k:v for k,v in original_native.items() if k not in changed}
         and active_native["source_contract"] == FIXED["base_source"]
         and active_native["tools"] == FIXED["native_tools"],
         "baseline activation only changes the original three SOURCE fields")
    builder = module(FIXED["build"], "f64_mean_ad_fixed_actual_build")
    build_authorization = builder.bind_current_build_authorization(build_I, build_fixture_raw, inputs,
        supervised_context=canonical_source_context["supervised_context"])
    need(build_authorization == activation["current_common_build"]["authorization"],
         "same complete actual common build authorization, never a supplied summary")
    spec, B, source_admission = builder.admit_candidate(
        build_I, build_fixture_raw, source, base_source, active_native, inputs)
    need(spec["candidate_source"] == FIXED["candidate_source"]
         and source_admission["native_qualification_granted"] is False
         and source_admission["union_component"] == FIXED["candidate_component"]
         and source_admission["union_source_inputs"] == FIXED["union_source_inputs"]
         and type(source_admission["complete_union_parent_SOURCE"]) is dict
         and source_admission["schema"] == "heptatorch.public-logical-reductions.tracked-common.actual-source-admission.v1"
         and source_admission["exact_owner_successor_verified"] is True
         and source_admission["original_Owner_unchanged"] is False
         and source_admission["owner_component"] == FIXED["owner_component"]
         and source_admission["complete_unit_inputs"] == FIXED["complete_unit_inputs"]
         and source_admission["owner_source_input"] == FIXED["owner_source_input"],
         "current complete candidate SOURCE admission grants no inherited image")
    expected = C.decode(bind(FIXED["source_construction"]))
    need(expected["candidate_source"] == FIXED["candidate_source"]
         and expected["main"] == FIXED["main"] and expected["probe"] == FIXED["probe"],
         "whole reconstructed4019/4047 graph and exact counts")
    build_raw = inputs.bind(build / "build/result.json", profile["complete_build_report"])
    report = C.decode(build_raw)
    need(report["schema"] == "heptatorch.public-logical-reductions.tracked-common.actual-build.v1"
         and report["status"] == "PASS_LOGICAL_TRACKED_COMMON_OWNER_TWO_COLD_AND_ORIGINAL_PROBE_PREPARATION"
         and report["fixture_input"] == C.identity(build_fixture_raw)
         and report["source_qualification"] == source_admission
         and report["current_build_source_authorization"] == build_authorization
         and report["candidate_source"] == FIXED["candidate_source"]
         and report["source_directory"] == str(source)
         and report["native_application_executed"] is False
         and report["historical_native_qualification_transferred"] is False
         and report["original_production_owners_unchanged"] is False
         and report["exact_owner_successor_verified"] is True
         and report["owner_component"] == FIXED["owner_component"]
         and report["all63_predecessor_non_owner_units_unchanged"] is True
         and report["actual_cold_processes"] == 130
         and report["error"] is None and len(report["cold"]) == 2
         and report["complete_inputs_after"] == report["complete_inputs"],
         "complete actual two-cold build terminal and no application claim")
    for path, fact in report["complete_inputs"].items():
        inputs.bind(canonical(path), fact["identity"])
        need(inputs.rows[path] == fact, "all original build inputs still physically identical")
    inspector = module(FIXED["dependencies"]["stack_inspector"], "f64_mean_ad_original_stack")
    elf = module(FIXED["dependencies"]["elf"], "f64_mean_ad_original_ELF")
    audits, object_sets, process_groups = [], [], []
    for index, cold in enumerate(("a", "b")):
        directory = build / "build/cold" / cold
        audit, objects, units = builder.inspect_build(B, inspector, elf, spec, source, directory, inputs)
        need(audit == report["cold"][index], "entire recomputed actual64 object/ELF/stack audit")
        cold_report = C.decode(inputs.bind(directory / "build.json"))
        need(cold_report["objects_reused"] is False
             and cold_report["historical_runtime_executed"] is False
             and cold_report["result_executable_executed"] is False
             and cold_report["runtime_qualified"] is False
             and cold_report["torch_executed"] is False
             and len(cold_report["processes"]) == 65,
             "all original cold process scope flags")
        process_rows = []
        for n, record in enumerate(cold_report["processes"]):
            label = units[n][0]["name"] if n < 64 else "link"
            need(record["name"] == label and record["started"] is True
                 and record["exit_code"] == 0 and record["stdout_EOF"] is True
                 and record["stderr_EOF"] is True and not record.get("timed_out")
                 and "error" not in record,
                 "every actual compiler/linker terminal succeeded without timeout")
            output_path = directory / (label + ".o" if n < 64 else "heptatorch")
            stdout = inputs.bind(output_path, {"bytes":record["stdout_bytes"],
                                               "sha256":record["stdout_sha256"]})
            stderr = inputs.bind(directory / (label + ".stderr"),
                                 {"bytes":record["stderr_bytes"], "sha256":record["stderr_sha256"]})
            payload = units[n][1] if n < 64 else inputs.bind(directory / "link.request.bin")
            need(stderr == b"" and C.identity(payload) ==
                 {"bytes":record["input_bytes"], "sha256":record["input_sha256"]},
                 "whole actual native input/output streams and original empty stderr")
            process_rows.append(dict(record=record, stdout=C.identity(stdout), stderr=C.identity(stderr)))
        for role, filename in (("compiler", "stack-module-compiler"), ("session_linker", "stack-linker-session")):
            inputs.bind(directory / "toolchain" / filename, FIXED["native_tools"][role])
        audits.append(audit); object_sets.append(objects); process_groups.append(process_rows)
    need(object_sets[0] == object_sets[1] and audits[0]["image"] == audits[1]["image"]
         == report["image"] == profile["native"], "both actual64 object sets and fresh executable images equal")
    joint = inputs.bind(source / "qualification/owners_probe.hepta", spec["owners_probe"])
    parsed = B.parse_source(joint, unit=True)
    probe_object = inputs.bind(build / "build/owners_probe.o", report["private_probe"]["object"])
    external = collections.Counter(name.decode("ascii")
        for body in parsed["definitions"].values() for name in B.CALL.findall(body)
        if name.decode("ascii") in parsed["imports"])
    probe_elf = elf.audit_object(probe_object, parsed, external)
    probe_stack = inspector.inspect(joint, probe_object)
    probe_budget = inspector.longest([row["stack"] for row in audits[0]["complete_objects"][:-1]] + [probe_stack])
    relocations = sum(row["ELF"]["actual_relocation_count"]
                      for row in audits[0]["complete_objects"][:-1]) + probe_elf["actual_relocation_count"]
    private = report["private_probe"]
    probe_image = inputs.bind(build / "build/entry-probe", private["image"])
    need(private["source"] == C.identity(joint) and private["ELF"] == probe_elf
         and private["stack"] == probe_budget and private["actual_relocations"] == relocations == 31896
         and relocations < 32768 and probe_budget["maximum_path_bytes"] <= 8384512
         and probe_budget["required_stack_bytes"] <= 8388608
         and probe_budget["reserved_helper_and_startup_bytes"] == 4096
         and probe_image[:6] == b"\x7fELF\x02\x01" and len(probe_image) <= 16777216
         and struct.unpack_from("<H", probe_image, 16)[0] == 2,
         "complete original Owner probe object/ELF/stack and separate new executable")
    probe_rows = report["private_probe_preparation_processes"]
    need(len(probe_rows) == 2, "two exact original Owner preparation processes")
    for row, label, role in zip(probe_rows, ("01-compile-original-owner-probe", "02-link-original-owner-probe"),
                               ("compiler", "runtime_linker")):
        directory = build / "build/probe-preparation" / label
        saved = C.decode(inputs.bind(directory / "terminal.json"))
        request = inputs.bind(directory / "request.bin", row["input"])
        stdout = inputs.bind(directory / "stdout.bin", row["stdout"])
        stderr = inputs.bind(directory / "stderr.bin", row["stderr"])
        need(saved == row and row["name"] == label and row["tool"] == FIXED["native_tools"][role]
             and row["environment"] == {"PATH": ""} and row["deadline_seconds"] == 120
             and row["started"] is True and row["exit_code"] == 0
             and row["stdout_EOF"] is True and row["stderr_EOF"] is True
             and not row.get("timed_out") and "error" not in row and stderr == b"",
             "complete original Owner compiler/linker process and full streams")
        if role == "compiler":
            need(request == joint and stdout == probe_object, "whole original probe compile byte association")
        else:
            objects = object_sets[0][:-1] + [probe_object]
            expected_request = b"HIASTKR1" + struct.pack("<3Q", 64, 5, 0) + b"probe"
            expected_request += b"".join(struct.pack("<Q", len(obj)) + obj for obj in objects)
            need(request == expected_request and stdout == probe_image,
                 "whole original owned-entry link packet and image")
    need(len(profile["dtype_runtime_directories"]) == 2
         and canonical(dtype_runtime, True) == canonical(
             profile["dtype_runtime_directories"][0 if side == "a" else 1], True),
         "explicit independent original qualified dtype cold side")
    need(builder.bind_current_build_authorization(build_I, build_fixture_raw, inputs,
        supervised_context=canonical_source_context["supervised_context"]) == build_authorization
         and verifier.require_current_activation(canonical_source_context, canonical_root, I, bind) == activation,
         "whole current source and actual common authorization unchanged after all original native checks")
    need(request.verify_request(canonical_source_context["supervised_context"]) == context_proof,
         "complete actual native child context unchanged after all original native checks")
    after = inputs.recheck()
    need(after == inputs.rows, "all complete candidate loading inputs physically unchanged")
    source_pair = {key:FIXED["candidate_source"][key] for key in ("bytes", "sha256")}
    proof = dict(schema="heptatorch.public-logical.complete-public-native-admission.v1",
        status="PASS_ACTUAL_CANDIDATE_BUILD_ONLY_PENDING_PUBLIC_EXECUTION",
        source=source_pair, native=audits[0]["image"], cold_side=side,
        fixture=profile["fixture"], build_fixture=FIXED["build_fixture"],
        suite_key=suite_key, parent_public_fixtures={key: PUBLIC["parents"][key]["fixture"]
                                                    for key in ("public11", "mean", "public4019", "f32_mean100", "arg164", "reductions_union", "composition_v2", "integer_canonical", "owner_canonical", "isfinite_canonical")},
        original_native_suite_fixtures=FIXED["parent_fixtures"],
        union_component=FIXED["candidate_component"], union_source_inputs=FIXED["union_source_inputs"],
        source_construction=FIXED["source_construction"],
        complete_candidate_SOURCE_admission=source_admission,
        complete_gate_report=C.identity(build_raw), complete_cold_audits=audits,
        complete_compiler_linker_processes=process_groups,
        complete_original_Owner_probe=private,
        actual_ELF_relocation_rows_per_cold=31889, all_source_call_sites=45478,
        original_strict_global_relocation_limit=32768,
        original_Owner_source_unchanged=False, exact_owner_successor_verified=True,
        owner_component=FIXED["owner_component"], owner_source=FIXED["owner_source"],
        complete_unit_inputs=FIXED["complete_unit_inputs"], all63_predecessor_non_owner_units_unchanged=True,
        original_Session_source_unchanged=True,
        original_EventJournal_source_unchanged=True,
        Tensor_operations_unchanged=False, Runtime_loading_layer_derived=True,
        public_surface_exactly_composed=True,
        public_parent_routes_replayed=["public11", "public_mean", "native_union", "public4019", "f32_mean100", "arg164", "reductions_union", "scalar_index", "export_closed_native_union", "composition_v2", "integer_axis", "integer_canonical", "isfinite", "predicate_extension", "logical_reductions", "tracked_metadata_owner"],
        public_runtime_component=I["runtime_loading_component"],
        predicate_frontend_component=I["predicate_frontend_component"],
        predicate_parent_fixture=I["predicate_parent_fixture"],
        predicate_extension_application_qualified=False,
        logical_frontend_component=I["logical_frontend_component"],
        logical_parent_fixture=I["logical_parent_fixture"],
        logical_frontend_source_relation_verified=True, tracked_owner_source_relation_verified=True,
        logical_application_qualified=False, tracked_metadata_source=FIXED["owner_source"],
        whole_public_refusal_owner_scope=I["whole_public_refusal_owner_scope"],
        isfinite_frontend_component=I["isfinite_frontend_component"],
        current_parent_fixture=I["current_parent_fixture"],
        current_HIA_units_changed=True, isfinite_application_qualified=False,
        Module_application_qualified=False, Optimizer_application_qualified=False,
        Training_application_qualified=False, mean_application_qualified=False,
        actual_Torch=False, actual_native_application=False,
        old_image_qualification_transferred=False, complete_inputs_after=after,
        canonical_source_activation=activation, current_build_source_authorization=build_authorization,
        complete_actual_initial_parent_context=context_proof,
        complete_immutable_canonical_repository=str(canonical_root),
        complete_actual_native_repository=str(root))
    return dict(proof=proof, source=source_pair, native=audits[0]["image"])


HELD_REASON = "HELD: current logical/tracked canonical SOURCE, whole reports, two-cold build and native admission are required"
SOURCE_PROFILE_SCHEMA = "heptatorch.public-logical.complete-native-runtime-profile.v1"
SOURCE_PROFILE_STATUS = "HELD_EXPLICIT_COMPOSITION_PENDING_CURRENT_SOURCE_BUILD_AND_ADMISSION"


def admit(build, repository, side, package, dtype_runtime, *, canonical_source_context=None):
    """Require the explicit same-job context before the unchanged complete native checks."""
    if canonical_source_context is None:
        raise RuntimeError(HELD_REASON)
    return _complete_logical_tracked_native_admit(build, repository, side, package, dtype_runtime,
        canonical_source_context=canonical_source_context)
