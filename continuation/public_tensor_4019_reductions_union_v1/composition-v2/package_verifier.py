"""Verify whole public4019, original F32mean100 and original arg164 composition.

This source verifier neither loads an executable nor transfers a numerical pass.
"""
import ast
import copy
import hashlib
import json
import types

PARENTS = json.loads(r'''{"public11":{"runtime":{"path":"continuation/tensor_public_interfaces_v1/r11-combined-v1/candidate-tensors.py","blob_sha":"21ca08179396e0a2174fdbde206d47730a1606c3","bytes":126140,"sha256":"ba152853dc528804760abd287b4ece070a0e5ab201994f9034d5b91a52c79bc5"},"component":{"path":"continuation/tensor_public_interfaces_v1/r11-combined-v1/complete-combined-component.json","blob_sha":"fb51fc465d3d9aa68095e4c6d5bb6b640ef52f44","bytes":266793,"sha256":"037e4f52184f0a945352e3eb46d7b795992b3c32b6d2a0306f3b829f12bd3805"},"fixture":{"path":"continuation/tensor_public_interfaces_v1/progress-preservation-v1/fixture-input.json","blob_sha":"845a7799b7dc3f71be9077ed92e954ae85754f21","bytes":17430,"sha256":"c232fcf6d343becfa7820780601e3d84ebb35f0988975d22a30e8e8a8e411a3b"},"suite":{"path":"continuation/tensor_public_interfaces_v1/r11-combined-v1/suite.py","blob_sha":"8934f3568ec882558eeb421e92c3615e183021bd","bytes":14126,"sha256":"d1d97d78c631009223b1966286c365e63d24602c062d61f290020c0588b3c4fa"},"plan":{"path":"continuation/tensor_public_interfaces_v1/r11-combined-v1/cases.json","blob_sha":"a0bf98aeb83550f200993e0ec77015db7bbd3929","bytes":17905,"sha256":"69d64cf4321a560ae004b82cfb6526d74e42c2c95a8722c979a522ad39819725"}},"mean":{"runtime":{"path":"continuation/f64_mean_ad_v1/public-qualification-v1/candidate-tensors.py","blob_sha":"a86eb26199411210e74535c0147b818bb95ee429","bytes":139552,"sha256":"3545598a6f7a4d00b57976bb04a2689f3632056f24ecfb20e8fb29be5b986dfc"},"component":{"path":"continuation/f64_mean_ad_v1/public-qualification-v1/runtime-loading-component.json","blob_sha":"09b35b7be952ddf77c4995d9086cde77ffd2d7c3","bytes":346048,"sha256":"560b8d52670824e8e27ab5bdaa5604d082a0cdaf6bb9378afa989788b20b0c7a"},"fixture":{"path":"continuation/f64_mean_ad_v1/public-qualification-v1/fixture-input.json","blob_sha":"da98e6227f75d8f34151eb471c590d3ee918ceb4","bytes":75961,"sha256":"c8980bed9374906c0615f68b0b94649af8463a321308af4eb7366c3b9b3f6c34"},"qualifier":{"path":"continuation/f64_mean_ad_v1/public-qualification-v1/candidate_admission.py","blob_sha":"f9d0bca0f504d088750b15151d62268bae004da1","bytes":22218,"sha256":"958e02a86e469f37a54eae5be1a6b3a8f73e542daee6793c73eca8eda1ba1508"},"initializer":{"path":"continuation/f64_mean_ad_v1/public-api-v1/candidate-init.py","blob_sha":"5dc389d0a4fe82f0b5e8fd1a557107aa4d293215","bytes":462,"sha256":"8757bf10ac7adbc972513561e64f78bdfb35238afc8d03cf34715e4aeb325b73"},"public_component":{"path":"continuation/f64_mean_ad_v1/public-api-v1/complete-component.json","blob_sha":"b912116cf37921b97a2887be59a7d356c2641ddc","bytes":106303,"sha256":"43abbd778c8287b016ba8531b708b81a0ac9ce66f51615f4ef479af6ebf8ed82"},"source_controls":{"path":"continuation/f64_mean_ad_v1/public-qualification-v1/run_source_interfaces.py","blob_sha":"840b9d7d3821a8e78a546831aff8db481acbcd41","bytes":12901,"sha256":"e7fb10f84f8cde986a677092aa9e0a0d80bedb5ce04edb50d2994b17c325c4ca"},"driver":{"path":"continuation/f64_mean_ad_v1/public-qualification-v1/driver.py","blob_sha":"4e80e6d6b46d37197bbe731c7eb98d917fbfb512","bytes":95758,"sha256":"0d733e6c605bcd63fdb7646df0ec707567ad65e875043f89357400879a99b05c"},"binder":{"path":"continuation/f64_mean_ad_v1/public-api-v1/bind_public_package.py","blob_sha":"72109bc24c59b1c262ef2527a7144fb6d25c7c43","bytes":5425,"sha256":"49dce3a3c9dafa831892fea7f801cdd4bf28635565983af00da9edcc56258b7d"},"public_suite":{"path":"continuation/f64_mean_ad_v1/public-api-v1/public_suite.py","blob_sha":"9c058d0cbab01022a78bfe49ce3e295ab3172ca0","bytes":12332,"sha256":"a861d19054c2b408cb72073f25452531342d246b15a162793f074b0c2492bb47"},"public_plan":{"path":"continuation/f64_mean_ad_v1/public-api-v1/public-entry-plan.json","blob_sha":"0239e9abc9f881c08c912750fd4184d11133e42f","bytes":7408,"sha256":"b1b40e78e879b83bba527cc5244fe477f41eee449a8a3e68877843396c5e5127"},"extension":{"path":"continuation/f64_mean_ad_v1/public-api-v1/public_api_extension.py","blob_sha":"56d2c46d19b2668d4f110f25f1cf161fcbd5f80b","bytes":1828,"sha256":"fd7445a51b3e790e4702edbbc98b1935083dad158c729bc5d4852e208ce5859d"},"package_verifier":{"path":"continuation/f64_mean_ad_v1/public-qualification-v1/package_verifier.py","blob_sha":"8a91e0f81faae1a18ae827af1e9b52d1cc5b7bcc","bytes":7408,"sha256":"d53c0e2a43cd6318ee76614462f6354240cf5536360bb109e9b0067fb57b6b2b"}},"native_union":{"runtime":{"path":"continuation/f64_mean_avx2_order_union_v1/native-qualification-v1/candidate-tensors.py","blob_sha":"6e065b089fb5f65f868ed52e2e6e02adc8ce27e3","bytes":122999,"sha256":"1781d9f002f592729a583d4e8cadcc2124923bb21b87a1b0124e8bde97c0ab69"},"component":{"path":"continuation/f64_mean_avx2_order_union_v1/native-qualification-v1/runtime-loading-component.json","blob_sha":"a3300fdd54211829da848bb5515cd93511528ded","bytes":277067,"sha256":"bc9d0c2a5a32705d330977676bee74becc3e073ed372baa33558567f6fff8a08"},"qualifier":{"path":"continuation/f64_mean_avx2_order_union_v1/native-qualification-v1/candidate_admission.py","blob_sha":"cb3399140198301259e76ce566e3287f2c54f41f","bytes":28239,"sha256":"6306450356313058e6c93d64632b2f895917409bbe190794cce8be5579f7c0e3"},"build_fixture":{"path":"continuation/f64_mean_avx2_order_union_v1/native-qualification-v1/fixture-input.json","blob_sha":"cb5c886fa1777cdf312501aa805d5b3ba18d03b4","bytes":114796,"sha256":"d0b79dd4f493f5ccffbee1e7b84b15fb8deb3f005fc04981bd8b13c2e0b1d6b0"},"mean_fixture":{"path":"continuation/typed_permute_f64_mean_ad_union_v1/native-qualification-v1/mean-fixture-input.json","blob_sha":"8d78cd8680b4f13f137e63a88d95b6d599d27858","bytes":109037,"sha256":"f4553f0fbe0b87df953e23d5d5a2a928d7ee4ec2e0dd8db08dd98b0c0947d0de"},"typed_fixture":{"path":"continuation/typed_permute_f64_mean_ad_union_v1/native-qualification-v1/typed-fixture-input.json","blob_sha":"60bb3448e4ea95dd7c2713298285fe589390770c","bytes":106943,"sha256":"321ca32843c929650eb51d8ad00695070a549f0ec9aef49e0a7c10af1ce224ff"},"source_inputs":{"path":"continuation/f64_mean_avx2_order_union_v1/native-qualification-v1/source-input.json","blob_sha":"0d40370696778600a8792d6c1c7d19d5185fca64","bytes":7221,"sha256":"6b5682e7a4415b565254b49b795786128c0f90cc47480743617f7421cad38649"},"hia_component":{"path":"continuation/f64_mean_avx2_order_union_v1/complete-component.json","blob_sha":"9b27ef6457d1e30c0b701fb8028688a6c9f1c917","bytes":476648,"sha256":"882f665d179883b22104dbaba6bc3ace5a1fc3c707f4bd88a87f821085759ee0"},"construction":{"path":"continuation/f64_mean_avx2_order_union_v1/construction.json","blob_sha":"d1e807d5b6634252d7e20601705869f15e0577fb","bytes":337879,"sha256":"4f5b8e933d44bef660f75f50ab289e42443aa0592fabbfcf31fdbbfa7c02f4d4"},"actual_pipeline_source_report":{"path":"continuation/actual_collector_terminal_recovery_v1/union-pipeline-source/69991f959ba1f541baf70f0c3b25586eef7b3490/decoded-report.json","blob_sha":"17c28b5f97c18ef3b1b4373b897541fe810c9bab","bytes":34470,"sha256":"0969091efc15f6ec2987cb7cf028688e4cd1fb50481b6b2b288d1174405b7c39"}},"public4019":{"runtime":{"path":"continuation/f64_mean_avx2_order_union_v1/public-interfaces-mean-source-v1/candidate-tensors.py","blob_sha":"f9d14d00c1915fa860abac051219d46bdad2ab10","bytes":142389,"sha256":"d69208e672e05e9af98218693f93dc7e4a64036f7b80cfc7b8b35c9289f41a4e"},"component":{"path":"continuation/f64_mean_avx2_order_union_v1/public-interfaces-mean-source-v1/runtime-loading-component.json","blob_sha":"f33e96e22b735865a7523ed7d78723f09825b10e","bytes":888707,"sha256":"156312d6cbe9baf3111691eb9f9e69af55b00cd61df98838f46310032c141dce"},"fixture":{"path":"continuation/f64_mean_avx2_order_union_v1/public-interfaces-mean-source-v1/fixture-input.json","blob_sha":"c605346b9e7571178604eb13e0077167da262ee0","bytes":139026,"sha256":"ddedd70eeb59e195d185470d2482a7eabd9965c86ac18d9964fa8d213bbef595"},"qualifier":{"path":"continuation/f64_mean_avx2_order_union_v1/public-interfaces-mean-source-v1/candidate_admission.py","blob_sha":"d0bca7ccfdfbe5a6180268a52cb0c5ec172f1869","bytes":35840,"sha256":"de862b58768145dbe5dc3d67db4dde7071349cd904cdc10b95a736d9d97a6576"},"package_verifier":{"path":"continuation/f64_mean_avx2_order_union_v1/public-interfaces-mean-source-v1/package_verifier.py","blob_sha":"06bc4f93679000a45209343bd42bf2bf2bd27f63","bytes":34417,"sha256":"8e4b808fdb8587808ad12d192aa32acf41200520c4d3ccb73afcd5a429211315"},"initializer":{"path":"continuation/f64_mean_ad_v1/public-api-v1/candidate-init.py","blob_sha":"5dc389d0a4fe82f0b5e8fd1a557107aa4d293215","bytes":462,"sha256":"8757bf10ac7adbc972513561e64f78bdfb35238afc8d03cf34715e4aeb325b73"}},"f32_mean100":{"runtime":{"path":"continuation/public_tensor_f32_mean_v1/frontend-v1/candidate-tensors.py","blob_sha":"c54ca54abb6382fee1e0acb8fb797aee1e06e515","bytes":132346,"sha256":"ada2cecb7c6c31f1bae74e5a257c1b1a89fcf6ebc00af0e893f4f16227e8d95f"},"component":{"path":"continuation/public_tensor_f32_mean_v1/frontend-v1/complete-frontend-component.json","blob_sha":"9865730715a7361da21e0bd4eeb4e806621617ba","bytes":16116,"sha256":"bb3d97236a903087940d87e100331b0475767758d5141811bd0676fe4b443150"},"fixture":{"path":"continuation/public_tensor_f32_mean_v1/native-qualification-v1/fixture-input.json","blob_sha":"9dfef194e8ec90a01ac18521d8499d707fc9d16c","bytes":23744,"sha256":"e78fe9d20fb19b16234ac31c83ee4f54de1016ed9869db330e1f4ea9918cf842"},"suite":{"path":"continuation/public_tensor_f32_mean_v1/native-qualification-v1/suite.py","blob_sha":"37a56ef3a2a795ccfde5c43a00b42219a5586d1a","bytes":26698,"sha256":"42d91d5662810fe6e116afd9d00be8be71ae05fee89cd04a05b5c16bbddcb733"},"plan":{"path":"continuation/public_tensor_f32_mean_v1/native-qualification-v1/case-plan.json","blob_sha":"571b6a065ff816cd8c9be2258a74ea0c072e78ee","bytes":74242,"sha256":"2edf4516a4ca255992a7163d37cd961d804b616b9725eeaa9d4df34d05ea2e17"}},"arg164":{"runtime":{"path":"continuation/public_tensor_arg_reduce_v1/frontend-v1/candidate-tensors.py","blob_sha":"4f18439cdfa73fe66c515f8bbc8f40e2faab2519","bytes":127680,"sha256":"d0351f1e25045252fe02f263d7527bcd7e18b50456adf83c171983fe0aedbd31"},"component":{"path":"continuation/public_tensor_arg_reduce_v1/frontend-v1/complete-frontend-component.json","blob_sha":"7ee13998981e546355eec0736b3f907d61855e25","bytes":7139,"sha256":"828f624d7e77a6fedef7f9ae3238ded05831e3608af0e93e5174c19052ef0487"},"fixture":{"path":"continuation/public_tensor_arg_reduce_v1/native-qualification-v1/fixture-input.json","blob_sha":"c94123deabe9610b625b57cf9c0c8dd430336616","bytes":19042,"sha256":"8542e616d1c36510b8c782602a6a5037c906ca5669c773ccd3711be5fc6f3689"},"suite":{"path":"continuation/public_tensor_arg_reduce_v1/native-qualification-v1/actual_suite.py","blob_sha":"4c4dd0a17ee27f3f19420ddf1da594cf7b3cc9c8","bytes":23026,"sha256":"46db9fe44385c09eae9e08e019e80cb0456200adcbce932571ad08f7511e7d20"},"plan":{"path":"continuation/public_tensor_arg_reduce_v1/native-qualification-v1/actual-plan.json","blob_sha":"e6427b75a4e8769c7ff49825b47f002ac9389213","bytes":84916,"sha256":"4b48b29e5a85c9704db941b4e39453b49ef96c5ca6e0b81a015f934fb0fe4a03"}},"reductions_union":{"runtime":{"path":"continuation/public_tensor_4019_reductions_union_v1/frontend-v1/candidate-tensors.py","blob_sha":"d550ee333d3bd1d5ce040bbc74aea17b4c93149a","bytes":146633,"sha256":"120e18494170d6641ba35e327d19073e7187bef88c3c63e594414019001e35b6"},"component":{"path":"continuation/public_tensor_4019_reductions_union_v1/frontend-v1/runtime-loading-component.json","blob_sha":"1a018df1490c90ed06f8899a3d66b229527dafe3","bytes":58074,"sha256":"fc03c5ab4e304643dec0b53f0258d3c9c7546700660b0088070760214a8306b6"},"fixture":{"path":"continuation/public_tensor_4019_reductions_union_v1/frontend-v1/fixture-input.json","blob_sha":"3ff4a6eb768999aa16c6e5f2722aeb957b6f427a","bytes":160623,"sha256":"603825e9612f46c8593c632ebafe067b65f5890d8d57bb53945bcecdd42373e5"},"qualifier":{"path":"continuation/public_tensor_4019_reductions_union_v1/frontend-v1/candidate_admission.py","blob_sha":"da2fd20da8ea899a1987c767423a3b785669ae8f","bytes":39955,"sha256":"b1e401049665fc6ada68338227a35d59acb1741a13dae572cf9a2e6ae412f1b8"},"package_verifier":{"path":"continuation/public_tensor_4019_reductions_union_v1/frontend-v1/package_verifier.py","blob_sha":"77b2691d743a5855bc918ad67324841b25aaeace","bytes":36603,"sha256":"f808c5f62fe78033fada976c60bf1b17a1fad809b575461500b8f3a5d23b744b"},"source_controls":{"path":"continuation/public_tensor_4019_reductions_union_v1/frontend-v1/source_controls.py","blob_sha":"21f610f3048ba0f6919961f6bd81f30730358e72","bytes":25687,"sha256":"ca7da9e68229609a67413e462fc992e7df8d3945ef4489b7d9771b15f491b88c"},"stage_package":{"path":"continuation/public_tensor_4019_reductions_union_v1/frontend-v1/stage_public_package.py","blob_sha":"d904fdfcd238bf2473a9020f2c7db70b04f06b95","bytes":32483,"sha256":"afa28b04155611b70358b1382e62e794f4bb5bab9442faa9f10144a9a8dfa963"},"initializer":{"path":"continuation/f64_mean_ad_v1/public-api-v1/candidate-init.py","blob_sha":"5dc389d0a4fe82f0b5e8fd1a557107aa4d293215","bytes":462,"sha256":"8757bf10ac7adbc972513561e64f78bdfb35238afc8d03cf34715e4aeb325b73"}},"scalar_index":{"runtime":{"path":"continuation/public_tensor_arg_reduce_scalar_index_v1/frontend-v1/candidate-tensors.py","blob_sha":"038d380d14e033d509452f07ef8644bf1ed32226","bytes":129704,"sha256":"7efc5138ac325e52287a4b6a25eb49eaa68ff6c4250b93514bb2871049df69c1"},"component":{"path":"continuation/public_tensor_arg_reduce_scalar_index_v1/frontend-v1/complete-frontend-component.json","blob_sha":"4ea468c1ccc7bc6b7d54b9f044ed6cf7b4b8ff7a","bytes":20096,"sha256":"1a260d300f79ea90392dd30c2d3e846fcfef55e4da134bab357ff344adf36ff4"},"source_checker":{"path":"continuation/public_tensor_arg_reduce_scalar_index_v1/frontend-v1/check_source.py","blob_sha":"6b2e83545dc9ff50de456d7d7fabe4ed39c9cb06","bytes":41832,"sha256":"774355a69b0a08e9d857a6e5f6e180a7fc88df0826bfa7562907ad972e0c10e5"},"source_fixture":{"path":"continuation/public_tensor_arg_reduce_scalar_index_v1/source-qualification-v1/complete-inputs.json","blob_sha":"82094f5c7d3de2d3f354d9caf3e441e1452e1571","bytes":12859,"sha256":"ab682a6d2c908eadff132a46f9a404fbacf443dda97f6ce1409841655bb7c2dd"}},"export_closed_native_union":{"runtime":{"path":"continuation/f64_mean_avx2_order_union_v1/export-closure-v1/candidate-tensors.py","blob_sha":"e34481bb9722d5b7773d71ea15a00531b926bd80","bytes":122999,"sha256":"ae8f000ebbf0a92c7a8317d4f7ee7f6f193a247adcf6b676b8deee2da58728d8"},"component":{"path":"continuation/f64_mean_avx2_order_union_v1/export-closure-v1/runtime-loading-component.json","blob_sha":"6ea7f8c905beff491dd6e104294837ec301729ff","bytes":276696,"sha256":"7bea88779c97bcc339cd09a6987410a463bd91a5a3e554928b84f8fd71857726"},"qualifier":{"path":"continuation/f64_mean_avx2_order_union_v1/export-closure-v1/candidate_admission.py","blob_sha":"efe58fe3e7a00482d882874a86d94f3557614c9f","bytes":28239,"sha256":"4acb6712d37d4f5cd8f4c8281c7c6213f7e4d62f23f6075d8466c4f721213a2a"},"build_fixture":{"path":"continuation/f64_mean_avx2_order_union_v1/export-closure-v1/fixture-input.json","blob_sha":"d54737006eef1475f8eb9ae21c19581d671411fc","bytes":129968,"sha256":"320c6a21cb96bd5225ff559684d7cc331adcf741e3ae82d6d637853792765d5c"},"source_inputs":{"path":"continuation/f64_mean_avx2_order_union_v1/export-closure-v1/source-input.json","blob_sha":"c47b6aa20c755a6a06b95889ffe2bdc8ea86a3da","bytes":8526,"sha256":"f292a7886089f4a657f6374eebb40f0cdf3a4db04572b4cb7e910e99ce5f873b"},"hia_component":{"path":"continuation/f64_mean_avx2_order_union_v1/export-closure-v1/complete-component.json","blob_sha":"0b16e21ffcbddcf08bb391baf3e460676bf3abdd","bytes":476708,"sha256":"e07f420217f0c092853bccb4ec323dfdb3cf02bcca16873354a48194c372b844"},"construction":{"path":"continuation/f64_mean_avx2_order_union_v1/export-closure-v1/construction.json","blob_sha":"089d9b1a8dab05379b73262a33ea444ebd80582a","bytes":338149,"sha256":"060a160e29bd5fd010c167bc9a330da114734af34333b0124681140e36fb5277"},"complete_units":{"path":"continuation/f64_mean_avx2_order_union_v1/export-closure-v1/complete-64-unit-inputs.json","blob_sha":"638f87aedf5d2df45785e81ba50bb8ac40079c8b","bytes":126272,"sha256":"6f83aeb2ab553076e889dfdd56490ffb1db68199f7229f7acbbdffa05747f583"},"source_admission":{"path":"continuation/f64_mean_avx2_order_union_v1/export-closure-v1/source_admission.py","blob_sha":"3c86f200491dafcd6c4c623b9864d31b38b7ad0a","bytes":48879,"sha256":"72ceee7c6e4c458d05fe58f6230649a2145938fd9fd560c6012bdc8262611b3d"},"portable_source_controls":{"path":"continuation/f64_mean_avx2_order_union_v1/export-closure-v1/portable_source_controls.py","blob_sha":"7a22378852b351a56fcf9587a21de6dceba9ff3d","bytes":19659,"sha256":"c0658164991f39f5e6d52dbfc859e1e534b85411645ccf94546a61702028529e"},"export_closure_derivation":{"path":"continuation/f64_mean_avx2_order_union_v1/export-closure-v1/export-closure-derivation.json","blob_sha":"8379495fe66e156591045adca6c22593c0557e21","bytes":105904,"sha256":"e22b095b7f3dc0786a23755e0ea0fc3b77db4323812b11ddf3f0ce7202a064d0"}}}''')
PROFILE = json.loads(r'''{"filename":"profiles/public4019-reductions-union-runtime.json","schema":"heptatorch.public4019-reductions-union.public-isolated-runtime-profile.v1","status":"ACTUAL_CANDIDATE_BUILD_ONLY_PENDING_THIS_PUBLIC_SUITE","qualifier_filename":"_public4019_reductions_union_qualifier.py","verifier_filename":"_public4019_reductions_union_verifier.py","strict_native_union_source":{"blob_sha":"71227ddd093529ef2ff642cb6550646218dc04dc","bytes":13396449,"sha256":"14e1d1975333f9586a18204b1ee163d6c0ea9118dc1e79870c718f92b9a2e897"},"old_profile_fallback":false,"Runtime_loading_mode":"complete fixed export-closed 4019 admission with all original public routes and three scalar-index insertions","activation_in_this_SOURCE_batch":false}''')
ROUTES = json.loads(r'''["public11","public_mean","native_union","public4019","f32_mean100","arg164","reductions_union","scalar_index","export_closed_native_union"]''')
BASE = json.loads(r'''{"path":"tools/public_tensor_training_f64_mse_reductions_v1/package/heptatorch/tensors.py","blob_sha":"62d744f943d07914be10c18de2b037db9da32a20","bytes":123475,"sha256":"40eb8aa86ff98d33844865965eb48d8f29743fb7724080ea9e1c70c6835cd6b2"}''')
CORE_SOURCE = json.loads(r'''{"blob_sha":"71227ddd093529ef2ff642cb6550646218dc04dc","bytes":13396449,"sha256":"14e1d1975333f9586a18204b1ee163d6c0ea9118dc1e79870c718f92b9a2e897"}''')
CORE_UNIT_INPUTS = json.loads(r'''{"path":"continuation/f64_mean_avx2_order_union_v1/export-closure-v1/complete-64-unit-inputs.json","blob_sha":"638f87aedf5d2df45785e81ba50bb8ac40079c8b","bytes":126272,"sha256":"6f83aeb2ab553076e889dfdd56490ffb1db68199f7229f7acbbdffa05747f583"}''')
CORE_ARG_UNITS = json.loads(r'''[{"name":"main_callforward_3908_v1_02","pin":{"path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_02.hepta","blob_sha":"c3041a7745551c39704061611afcbfc3541af085","bytes":425250,"sha256":"6909d77fe96c77a75e7b3bee8a6d9857d293929b7688d702a968cdb08aca4f88"}},{"name":"main_callforward_3908_v1_10","pin":{"path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_10.hepta","blob_sha":"59df31327010c42dcf638f7310db508c8306bc86","bytes":272187,"sha256":"9addd823261770dc6e5b8d187d184d255d3e38b5a123f1fe09f634f7df9ea769"}},{"name":"main_callforward_3908_v1_15","pin":{"path":"tools/current_runtime/main3908_unified_f64_mse_scalar_view44_v1/units/main_callforward_3908_v1_15.hepta","blob_sha":"63fb1037bcf59af8ee61e6c6ebe05503993d88a8","bytes":513790,"sha256":"c9fcaf8c22b43a6ea36cf22862454434877116723021d0ef1dcc45d359908f92"}},{"name":"main_callforward_3908_v1_61","pin":{"path":"tools/current_runtime/main3908_unified_f64_mse_scalar_view44_v1/units/main_callforward_3908_v1_61.hepta","blob_sha":"b440ed2149ae8a53a1269db6945494175aa8ed0f","bytes":491463,"sha256":"671169827c75873ea2505303dfde02a768bb94619a6d7396f8fb03c892a827af"}},{"name":"main_callforward_3908_v1_44","pin":{"path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_44.hepta","blob_sha":"e64c83dbc99306003bb71733b1459e3fedafd522","bytes":307660,"sha256":"f209486e5543685511deb6d0c9ba9982983df6bda41551ccfbd46bdf8167d4ba"}},{"name":"main_callforward_3908_v1_56","pin":{"path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_56.hepta","blob_sha":"dd3e9dfa7bfd9593c8abbaa22295ee9627c4a68d","bytes":342163,"sha256":"867a51cfa993ee24c273061dd64ec12690ed0315cb9f1b6af89033741db81bc7"}},{"name":"main_callforward_3908_v1_59","pin":{"path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_59.hepta","blob_sha":"ad7caf09f8aebc1795cc247b554145f0b810f644","bytes":82796,"sha256":"da2c28072574e3fcd06358674463d91f0db5bc1ce9ea57e66acfe1918b3acd2d"}}]''')
QUALIFIER_PAIRS = json.loads(r'''[["independent-source-prefix","PREFIX = \"continuation/public_tensor_4019_reductions_union_v1/frontend-v1/\"","PREFIX = \"continuation/public_tensor_4019_reductions_union_v1/composition-v2/\""],["current-finite-suite-label","suite_key = \"public4019-f32mean100-and-arg164\"","suite_key = \"public4019-f32mean100-arg164-scalar29-export-closed\""],["complete-public-source-fixture-ancestry","for key in (\"public11\", \"mean\", \"public4019\", \"f32_mean100\", \"arg164\")","for key in (\"public11\", \"mean\", \"public4019\", \"f32_mean100\", \"arg164\", \"reductions_union\")"],["all-nine-complete-source-routes","public_parent_routes_replayed=[\"public11\", \"public_mean\", \"native_union\", \"public4019\", \"f32_mean100\", \"arg164\"]","public_parent_routes_replayed=[\"public11\", \"public_mean\", \"native_union\", \"public4019\", \"f32_mean100\", \"arg164\", \"reductions_union\", \"scalar_index\", \"export_closed_native_union\"]"]]''')
F32_MEAN_PAIRS = json.loads(r'''[["preserve-full-F32-body-with-existing-multi-axis-delegation","            if type(dim) in (tuple, list):\n                raise NotImplementedError(\"native mean currently accepts one axis or None\")\n","            if type(dim) in (tuple, list):\n                return self._mean_dimensions(value, tuple(dim), keepdim)\n"],["preserve-full-F32-body-with-existing-F64-global-dispatch","            if before[\"dtype_code\"] != 0:\n                raise NotImplementedError(\"mean currently accepts native F32 tensors\")\n","            if before[\"dtype_code\"] == 4:\n                if dim is not None or keepdim:\n                    raise NotImplementedError(\n                        \"native F64 mean currently requires dim=None and keepdim=False\")\n                return self._mean_f64_global_locked(value, before)\n            if before[\"dtype_code\"] != 0:\n                raise NotImplementedError(\"mean currently accepts native F32 tensors\")\n"]]''')
F32_SUITE_PAIRS = json.loads(r'''[["explicit-expanded-domain-suite","\"\"\"Run real F32 mean cases after the complete unchanged public dim-sum suite.\"\"\"","\"\"\"Keep all original100 paired cases and four applicable lifecycle controls.\n\nThe three old unsupported-domain controls remain in the immutable parent suite.\nThis version explicitly migrates their rejection boundary for the wider4019 API.\n\"\"\""],["versioned-plan-schema","PLAN_SCHEMA = \"heptatorch.public-f32-mean.actual-cases.v1\"","PLAN_SCHEMA = \"heptatorch.public4019-reductions-union.f32-mean100.versioned-cases.v1\""],["versioned-suite-schema","SUITE_SCHEMA = \"heptatorch.public-f32-mean.actual-suite.v1\"","SUITE_SCHEMA = \"heptatorch.public4019-reductions-union.f32-mean100.versioned-suite.v1\""],["three-obsolete-refusals-explicitly-not-executed","MEAN_NATIVE_CONTROLS = [\n    \"mean-output-closed-input-live\", \"mean-input-closed-output-live\",\n    \"mean-f64-unsupported\", \"mean-tuple-unsupported\", \"mean-list-unsupported\",\n]","MEAN_NATIVE_CONTROLS = [\n    \"mean-output-closed-input-live\", \"mean-input-closed-output-live\",\n]"],["original-two-paired-cleanups-and-four-lifetime-cleanups","and plan[\"native_empty_owner_proofs_per_cold_execution\"] == 9","and plan[\"native_empty_owner_proofs_per_cold_execution\"] == 6"],["precise-active-control-label","\"original two and new five actual native controls completed\"","\"original two sum and two mean lifetime controls completed; three obsolete refusal controls are versioned separately\""],["versioned-pass-status","\"PASS_ACTUAL_PUBLIC_F32_SUM_AND_MEAN_ONLY\"","\"PASS_ACTUAL_PUBLIC4019_F32_100_PAIRED_AND_FOUR_LIFETIME_CONTROLS\""],["versioned-fail-status","\"FAIL_ACTUAL_PUBLIC_F32_SUM_AND_MEAN\"","\"FAIL_ACTUAL_PUBLIC4019_F32_100_PAIRED_AND_FOUR_LIFETIME_CONTROLS\""]]''')
F32_VERSIONED_PLAN = json.loads(r'''{"path":"continuation/public_tensor_4019_reductions_union_v1/frontend-v1/f32_mean100_versioned_plan.json","blob_sha":"a98e42c653ba983635b25da28a80faedf5a8031e","bytes":76256,"sha256":"3328a3b83ded65fdf9a1a58e348ef555f3e2794ce214780172a91d3afa8c8365"}''')
F32_VERSIONED_SUITE = json.loads(r'''{"path":"continuation/public_tensor_4019_reductions_union_v1/frontend-v1/f32_mean100_versioned_suite.py","blob_sha":"de0a8bcd8aafbc17b76956ff548240e06f45db16","bytes":26945,"sha256":"224b6182e9fec209b7728b5e093f2262c0be8e33160dfdf6fc0f9d53d6ae9025"}''')
PREFIX = "continuation/public_tensor_4019_reductions_union_v1/composition-v2/"
SCHEMA = "heptatorch.public4019-reductions-union.complete-runtime-component.v2"


CURRENT_NATIVE_FIXED = json.loads(r'''{"base_source":{"path":"tools/current_runtime/main3908_unified_f64_mse_scalar_view44_v1/contract.json","blob_sha":"191540daad5585891282fffd02662cdc661b0a61","bytes":252799,"sha256":"8de57c1a1b4e30bb846f90b6539b247959f848c11103aa40dc98ff7fc207dd7c"},"base_native":{"path":"tools/current_runtime/main3908_unified_f64_mse_scalar_view44_native_v1/contract.json","blob_sha":"cc4d4d03dbe5f6819a106dcf1a928ae9e6e449f1","bytes":242068,"sha256":"5e0e2cbe56ef25b3b8df551092625f1a8e9505f2a1053759f9f6a7ebe5d92e51"},"base_SOURCE_snapshot":"a24b1caec67232f57cc04624359bfe0aac4e1707","candidate_component":{"path":"continuation/f64_mean_avx2_order_union_v1/export-closure-v1/complete-component.json","blob_sha":"0b16e21ffcbddcf08bb391baf3e460676bf3abdd","bytes":476708,"sha256":"e07f420217f0c092853bccb4ec323dfdb3cf02bcca16873354a48194c372b844"},"source_construction":{"path":"continuation/f64_mean_avx2_order_union_v1/export-closure-v1/construction.json","blob_sha":"089d9b1a8dab05379b73262a33ea444ebd80582a","bytes":338149,"sha256":"060a160e29bd5fd010c167bc9a330da114734af34333b0124681140e36fb5277"},"prepare":{"path":"continuation/f64_mean_avx2_order_union_v1/export-closure-v1/prepare.py","blob_sha":"b0b23431edf58fd4ccb71e8a827787c56f4c0074","bytes":22466,"sha256":"ec9203671be1f95d8d6a822bada2971a9de3ba1a18c807b4897260a87b4ec700"},"build":{"path":"continuation/f64_mean_avx2_order_union_v1/export-closure-v1/build.py","blob_sha":"f5f581f1c36f6ad0bc9d8f0d9e2dfb596e406990","bytes":19176,"sha256":"e7b571a79178a9148723aa68f9d1446fb4037108038b976f1ca8b4028f461087"},"runtime_base":{"path":"tools/public_tensor_training_f64_mse_reductions_v1/package/heptatorch/tensors.py","blob_sha":"62d744f943d07914be10c18de2b037db9da32a20","bytes":123475,"sha256":"40eb8aa86ff98d33844865965eb48d8f29743fb7724080ea9e1c70c6835cd6b2"},"source_spec":{"path":"tools/public_tensor_training_f64_mse_reductions_v1/package/heptatorch/profiles/training-source-spec.json","blob_sha":"01feed809f78099c72bc3e1a2440ce8825f97936","bytes":28872,"sha256":"1537fb181e09f0f3b95321210f56a342826367039fcc2e4fd169cb55dbe27dbe"},"public_contract":{"path":"tools/public_tensor_training_f64_mse_reductions_v1/contract.json","blob_sha":"efb834fdccb5c1a2dc2b74e6a41fba536025bbe6","bytes":123710,"sha256":"ac0e20b5a0ccef148c5018ac92c6f265e4f21dc6a979c5a46826c5aba985df83"},"dependencies":{"common":{"path":"tools/current_runtime/main3908_unified_f64_mse_scalar_view44_native_v1/common.py","blob_sha":"dff5f44377b2885f8fa7ec3256d3b9281aa877c7","bytes":5155,"sha256":"3f5c43d2c271a51059d29fd159d96da68ab0730be966a6c5efd3e0b68b560605"},"original_native_build":{"path":"tools/current_runtime/main3908_unified_f64_mse_scalar_view44_native_v1/build.py","blob_sha":"98a207784c950d1b7a7a4c94b298208226e9644a","bytes":18874,"sha256":"e3cd56079122f0f10642a4d3897943027d6c4176ffcabe5eba98b2a76b225efa"},"portable":{"path":"tools/current_runtime/main3908_unified_f64_mse_scalar_view44_native_v1/portable.py","blob_sha":"2c5fc4ea5d306941ad89de7f2f9a0a95659191eb","bytes":18797,"sha256":"9182c60bff15e42343438154b2e771caff311241e57f2286b163d91f9037957d"},"elf":{"path":"tools/current_runtime/main3908_unified_f64_mse_scalar_view44_native_v1/elf.py","blob_sha":"7b404252f59eabee931295419c75c4278f75acf4","bytes":7884,"sha256":"2c2379090d65db6bc6671ac0f607ce38e9895141daf72fb514f606a3e0b4af90"},"original_native_run":{"path":"tools/current_runtime/main3908_unified_f64_mse_scalar_view44_native_v1/run.py","blob_sha":"da1b592235d3389bb39886530365674717c8e044","bytes":19680,"sha256":"3bf3a0493dad89d421a4a9fa66c20c25359e19a29df450a2681931108947ec9f"},"observer":{"path":"tools/current_runtime/main3908_unified_f64_mse_scalar_view44_native_v1/observer.py","blob_sha":"2fa6da932ecff4e0134782bf75b88d13f0554129","bytes":4624,"sha256":"fd7153991c0453d455c222c7bf6d8fb2c517dfe2e06afa4d162d5cc66b2af76b"},"owner_client":{"blob_sha":"be3c2f608bea3971be3e0bd72a1322f5f64f2106","bytes":9780,"path":"tests/differentiable_view_native_review/owner_client.py","sha256":"dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b"},"wire":{"blob_sha":"89bae4e52991554e40824eb4abdafe2f6f9a29b7","bytes":4215,"path":"tests/differentiable_view_native_review/protocol.py","sha256":"7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9"},"memory_observer":{"blob_sha":"6415e3e76c81a65e166edeacbcdbdfbeb94e8c1e","bytes":6156,"path":"tests/rankn_tensor/observer.py","sha256":"59ef9fee5d6cede4f5a42c3bba69fd017d80c208f7037fdd6b4e4933dc244547"},"stack_inspector":{"blob_sha":"1212da145674c3dd3f2afcd319d02a38b5cf9bc6","bytes":4962,"path":"tools/stack_budget/inspect_stack.py","sha256":"71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92"},"supervisor":{"blob_sha":"d4341ebeaea9423433f92b1ea19807445a843724","bytes":9586,"path":"tests/current_runtime_process.py","sha256":"36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"},"candidate_typed_calls":{"path":"continuation/f64_mean_avx2_order_union_v1/native-qualification-v1/typed_calls.py","blob_sha":"73ecc1fbd1e38512084668c93a6cd7876a83dd65","bytes":3731,"sha256":"133ae54dbbbd3661a6753332ca3a2df334301c5a76b97b89c742dce1d9dc82c2"},"union_source_admission":{"path":"continuation/f64_mean_avx2_order_union_v1/export-closure-v1/source_admission.py","blob_sha":"3c86f200491dafcd6c4c623b9864d31b38b7ad0a","bytes":48879,"sha256":"72ceee7c6e4c458d05fe58f6230649a2145938fd9fd560c6012bdc8262611b3d"}},"native_tools":{"compiler":{"bytes":729088,"sha256":"b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"},"runtime_linker":{"bytes":421888,"sha256":"083667843c5ff479e5a282c0fc5053c75257c696291a4c9baf4f2ad0de2bee89"},"session_linker":{"bytes":450560,"sha256":"63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68"}},"candidate_source":{"blob_sha":"71227ddd093529ef2ff642cb6550646218dc04dc","bytes":13396449,"sha256":"14e1d1975333f9586a18204b1ee163d6c0ea9118dc1e79870c718f92b9a2e897"},"main":{"core_functions":4019,"native_definitions":4047,"global_exports":4030,"signatures":9771,"external_declarations":5724,"all_calls":45456,"external_calls":31867,"objects":64},"probe":{"all_calls":45464,"external_calls":31874,"native_definitions":4048,"owner_probe":{"blob_sha":"d644a804b8fbf269936b80ca5a434d4832ca6135","bytes":28887,"sha256":"871ca32819110c51542ae339976ca52d6bbc335303ab0d2f7141acdff55a869d"}},"union_source_inputs":{"path":"continuation/f64_mean_avx2_order_union_v1/export-closure-v1/source-input.json","blob_sha":"c47b6aa20c755a6a06b95889ffe2bdc8ea86a3da","bytes":8526,"sha256":"f292a7886089f4a657f6374eebb40f0cdf3a4db04572b4cb7e910e99ce5f873b"},"build_fixture":{"path":"continuation/f64_mean_avx2_order_union_v1/export-closure-v1/fixture-input.json","blob_sha":"d54737006eef1475f8eb9ae21c19581d671411fc","bytes":129968,"sha256":"320c6a21cb96bd5225ff559684d7cc331adcf741e3ae82d6d637853792765d5c"},"parent_suites":{"mean":{"plan":{"path":"continuation/f64_mean_ad_v1/native-qualification-v1/case-plan.json","blob_sha":"25672e1bf7ee984e5742c304b9314332e6d68452","bytes":50520,"sha256":"df054336062175aa30fdd3ee8df7a6c855a9cc9c1bb403a190bfc38337ea1033"},"suite":{"path":"continuation/f64_mean_ad_v1/native-qualification-v1/suite.py","blob_sha":"a6328cca962eea610459cc7da4adf4f5d5d81a62","bytes":47754,"sha256":"5266e8357b545790aec1e26d8e7de3ea4b35a5ed4af0d6754295900cb99c2fca"},"native_adapter":{"path":"continuation/f64_permute_gradient_layout_v1/version-native-qualification-v1/native_adapter.py","blob_sha":"d83fbddd6567070bd500fa399cae40b15b319800","bytes":17542,"sha256":"ca054d555bf0ad50439c250f83e7b394f0ff0ee774899decd615ae5ce73c6c77"},"paired_cases":71,"native_only_controls":14},"typed":{"plan":{"path":"continuation/typed_permute_noad_v1/native-qualification-v1/actual-plan.json","blob_sha":"7c78876be41c0f9be3addcc0ebeb4dbb629452d1","bytes":142467,"sha256":"8da2e0dbde58e834e086f8ad6f6c6ca47b70b336daeb7c6a0cc707e2bd9df10f"},"suite":{"path":"continuation/typed_permute_noad_v1/native-qualification-v1/actual_suite.py","blob_sha":"8684405b1b38638dc2acc1e7d7df621bafbe03fa","bytes":26283,"sha256":"54c6c07748de831d38d6ece9209e57ceaafbefa4e6cc3f75eb2c99b48fca918f"},"native_adapter":{"path":"continuation/typed_permute_noad_v1/native-qualification-v1/native_adapter.py","blob_sha":"d27acbc84a946254d4330e04ea0b862b0fa3e4ae","bytes":17524,"sha256":"4170e135343d9d6819c2c1a9baaa63296fa0de47bc463b791115c3c99e5375ec"},"paired_cases":70,"native_only_controls":15}},"parent_fixtures":{"mean":{"path":"continuation/f64_mean_ad_v1/native-qualification-v1/fixture-input.json","blob_sha":"d2a9ed5fb6575077ec785264b37b015a33ec4d11","bytes":68095,"sha256":"c03f2da74e08ff08bb165291caee8164923d98468f5d6a5dd9b9d11ef773ced8"},"typed":{"path":"continuation/typed_permute_noad_v1/native-qualification-v1/fixture-input.json","blob_sha":"a3294e1e1f4d0e8da0d6fc4105470ddc09e78a0d","bytes":43162,"sha256":"c9c20aa3a4906058ce8be33416bed435b3429ad0bd6f72aa13b9468a5d732786"}}}''')
SCALAR_COMPONENT = json.loads(r'''{"path":"continuation/public_tensor_4019_reductions_union_v1/composition-v2/scalar-index-component.json","blob_sha":"a9b98409a780fd5f7f0a70d990464f96e1117d3f","bytes":20452,"sha256":"a106000a08b013bed9697dcff122df9dc3ff8a7842244399099c13ef43fb735e"}''')
INTERMEDIATE_RUNTIME = json.loads(r'''{"path":"continuation/public_tensor_4019_reductions_union_v1/composition-v2/intermediate-tensors.py","blob_sha":"653c0a2c54781c975bf9a1d23c5ff1bd2902956e","bytes":148657,"sha256":"1a385de13f68fb47fb53fc33ae5652f23f8804a16f2018792258a108268c2d5f"}''')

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


def json_binding(raw, name):
    marker = name.encode("ascii") + b" = json.loads(r'''"
    need(raw.count(marker) == 1, "one complete fixed JSON binding " + name)
    begin = raw.index(marker)
    end = raw.index(b"''')", begin + len(marker)) + 4
    return raw[begin:end], json.loads(raw[begin + len(marker):end - 4])


def complete_module(raw, pin, name):
    module = types.ModuleType(name)
    module.__file__ = pin["path"]
    exec(compile(raw, module.__file__, "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


def normalized_edits(rows):
    return [dict(row, offset_in_current_after_bytes=row["offset_in_current_before_bytes"])
            for row in rows]


def qualifier_derivation(parent, I):
    fixed_line, old_fixed = json_binding(parent, "FIXED")
    public_line, old_public = json_binding(parent, "PUBLIC")
    original_families = ("public11", "mean", "native_union", "public4019", "f32_mean100", "arg164")
    need(old_fixed["candidate_component"] == PARENTS["native_union"]["hia_component"]
         and old_fixed["build_fixture"] == PARENTS["native_union"]["build_fixture"]
         and old_public["parents"] == {key: PARENTS[key] for key in original_families}
         and old_public["package_verifier"] == PARENTS["reductions_union"]["package_verifier"]
         and old_public["initializer"] == PARENTS["reductions_union"]["initializer"],
         "whole original reductions-only admission and all six immutable source parents")
    public = dict(parents=PARENTS, package_verifier=I["programs"]["package_verifier"],
                  initializer=PARENTS["reductions_union"]["initializer"],
                  profile_schema=PROFILE["schema"])
    fixed_text = "FIXED = json.loads(r'''" + json.dumps(CURRENT_NATIVE_FIXED, separators=(",", ":")) + "''')"
    public_text = "PUBLIC = json.loads(r'''" + json.dumps(public, separators=(",", ":")) + "''')"
    return literal_edits(parent, [
        ("complete-export-closed-native-bindings", fixed_line.decode("ascii"), fixed_text),
        ("complete-source-owned-public-bindings", public_line.decode("ascii"), public_text),
    ] + QUALIFIER_PAIRS)


def loader_pairs(qualifier):
    old = PARENTS["reductions_union"]["qualifier"]
    def compact(pin):
        return json.dumps({key: pin[key] for key in ("bytes", "sha256")}, separators=(",", ":"))
    return [
        ("whole-current-qualifier-identity", compact(old), compact(qualifier)),
        ("all-nine-complete-source-parent-routes",
         'self._proof["public_parent_routes_replayed"] == '
         '["public11", "public_mean", "native_union", "public4019", "f32_mean100", "arg164"]',
         'self._proof["public_parent_routes_replayed"] == ' + json.dumps(ROUTES)),
    ]


def verify(I, read):
    need(I["schema"] == "heptatorch.public4019-reductions-union.public-surface-fixture.v1"
         and I["status"] == "PENDING_ACTUAL_SOURCE_AND_NATIVE"
         and I["parents"] == PARENTS and I["runtime_base"] == BASE
         and I["profile_contract"] == PROFILE,
         "exact scalar composition fixture, all source parents, and strict corrected profile")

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
    parent_I = json.loads(fixed(PARENTS["reductions_union"]["fixture"]))
    parent = complete_module(fixed(PARENTS["reductions_union"]["package_verifier"]),
                             PARENTS["reductions_union"]["package_verifier"],
                             "complete_unchanged_reductions_union_source_verifier")
    parent_component, original, reductions = parent.verify(parent_I, fixed)
    need(original == fixed(BASE) and reductions == fixed(PARENTS["reductions_union"]["runtime"])
         and parent_component == json.loads(fixed(PARENTS["reductions_union"]["component"]))
         and parent_component["full_parent_routes"] is True,
         "unchanged verifier replays every complete public11, mean, F32mean100, arg164 and native ancestor")

    native_parent = PARENTS["export_closed_native_union"]
    core_I = json.loads(fixed(native_parent["build_fixture"]))
    unused, core_fixed = json_binding(fixed(native_parent["qualifier"]), "FIXED")
    need(core_fixed == CURRENT_NATIVE_FIXED and core_fixed["main"]["global_exports"] == 4030
         and core_fixed["candidate_source"] == CORE_SOURCE
         and core_fixed["build_fixture"] == native_parent["build_fixture"]
         and core_fixed["candidate_component"] == native_parent["hia_component"]
         and core_fixed["source_construction"] == native_parent["construction"]
         and core_fixed["union_source_inputs"] == native_parent["source_inputs"],
         "exact complete core-export-closed native admission; no previous failed source fallback")
    for role in ("base_source", "base_native", "candidate_component", "source_construction",
                 "union_source_inputs", "source_spec", "public_contract", "native_tools", "dependencies"):
        need(I[role] == core_I[role], "complete current source and native custody role " + role)
    need(I["build_fixture"] == I["common_build_fixture"] == native_parent["build_fixture"]
         and I["complete_core_unit_inputs"] == CORE_UNIT_INPUTS == native_parent["complete_units"],
         "one exact current build, source input, component and complete64-unit roster")
    for role in ("prepare", "build", "gate"):
        need(I["programs"][role] == core_I["programs"][role], "complete current producer " + role)
    for role in ("initializer", "bind_public_package", "original_mean_driver", "original_mean_source_controls"):
        need(I["programs"][role] == parent_I["programs"][role], "unchanged whole original import role " + role)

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
         and component["complete_core_unit_inputs"] == CORE_UNIT_INPUTS
         and initializer == fixed(PARENTS["reductions_union"]["initializer"]),
         "whole final runtime, verifier, qualifier and complete actual initializer")
    need(I["scalar_index_component"] == SCALAR_COMPONENT
         and I["intermediate_runtime"] == INTERMEDIATE_RUNTIME
         and component["scalar_index_component"] == SCALAR_COMPONENT
         and component["intermediate_runtime"] == INTERMEDIATE_RUNTIME,
         "whole peer-owned pure scalar insertion component and intermediate")

    scalar_component = json.loads(fixed(SCALAR_COMPONENT))
    intermediate = fixed(INTERMEDIATE_RUNTIME)
    scalar_original_component = json.loads(fixed(PARENTS["scalar_index"]["component"]))
    scalar_original = fixed(PARENTS["scalar_index"]["runtime"])
    need(scalar_original_component["before"] == BASE
         and scalar_original_component["after"] == PARENTS["scalar_index"]["runtime"]
         and scalar_original_component["parent"]["candidate"] == PARENTS["arg164"]["runtime"],
         "complete original scalar-index canonical and arg164 endpoints")
    replay(original, normalized_edits(scalar_original_component["edits"]), scalar_original)
    replay(fixed(PARENTS["arg164"]["runtime"]),
           normalized_edits(scalar_original_component["parent"]["edits"]), scalar_original)
    need(scalar_component["before"] == PARENTS["reductions_union"]["runtime"]
         and scalar_component["after"] == INTERMEDIATE_RUNTIME
         and scalar_component["parent_fixture"] == PARENTS["reductions_union"]["fixture"]
         and scalar_component["parent_component"] == PARENTS["reductions_union"]["component"]
         and scalar_component["scalar_source_parent"] == PARENTS["scalar_index"],
         "exact unchanged reduction parent and complete original scalar source ancestry")
    scalar_edits = normalized_edits(scalar_component["edits"])
    original_scalar_edits = scalar_original_component["parent"]["edits"]
    need(len(scalar_edits) == len(original_scalar_edits) == 3,
         "only the three previously authored scalar insertions")
    current = reductions
    for authored, previous in zip(scalar_edits, original_scalar_edits):
        anchor = authored["anchor"].encode("utf-8")
        need(authored["kind"] == previous["kind"] == "insert"
             and authored["before"] == previous["before"] == ""
             and authored["after"] == previous["after"]
             and current.count(anchor) == 1
             and current.index(anchor) == authored["offset_in_current_before_bytes"],
             "whole previous scalar body at its exact unique complete anchor")
        at = authored["offset_in_current_before_bytes"]
        current = current[:at] + authored["after"].encode("utf-8") + current[at:]
    need(current == intermediate, "complete pure three-insertion intermediate")
    replay(reductions, scalar_edits, intermediate)
    actual, load_edits = literal_edits(intermediate, loader_pairs(I["programs"]["qualifier"]))
    need(actual == candidate and component["scalar_insertions"] == scalar_edits
         and component["loader_edits"] == load_edits
         and component["loader_literal_edits"] == [
             dict(old=before, new=after) for unused, before, after in loader_pairs(I["programs"]["qualifier"])],
         "whole final candidate contains only the original three insertions and explicit loader identities")
    replay(reductions, scalar_edits + load_edits, candidate)
    need(component["arg_insertions"] == parent_component["arg_insertions"]
         and component["preserved_parent_routes"] == parent_component["routes"]
         and component["existing_F32_mean_dispatch_derivation"]
             == parent_component["existing_F32_mean_dispatch_derivation"]
         and component["f32_suite_derivation"] == parent_component["f32_suite_derivation"],
         "all complete baseline arg and F32 mean derivations remain unchanged and independently recoverable")
    need(component["later_bool_parser_fix_included"] is False
         and component["scalar_Tensor_index_extension_included"] is True,
         "explicit scalar extension with the later-bool parser repair still excluded")

    expected_qualifier, qualifier_edits = qualifier_derivation(
        fixed(PARENTS["reductions_union"]["qualifier"]), I)
    need(qualifier == expected_qualifier and component["qualifier_derivation"] == qualifier_edits,
         "whole original public admission with exact current source/profile identity propagation")
    parsers = complete_module(fixed(PARENTS["public4019"]["package_verifier"]),
                              PARENTS["public4019"]["package_verifier"],
                              "unchanged_complete_public_declaration_parser")
    old_load, new_load = parsers.load_body(reductions), parsers.load_body(candidate)
    need(parsers.load_body(intermediate) == old_load
         and literal_edits(old_load, loader_pairs(I["programs"]["qualifier"]))[0] == new_load
         and I["source_control_contract"]["loader_parent"] == "reductions_union"
         and I["source_control_contract"]["loader_literal_edits"] == component["loader_literal_edits"],
         "exact entire single strict loader with no historical profile fallback")
    protected_begin = b'    source = canonical(profile["source_directory"], True)\n'
    protected_end = b'    proof = dict('
    old_q = fixed(PARENTS["reductions_union"]["qualifier"])
    old_span = old_q[old_q.index(protected_begin):old_q.index(protected_end)]
    new_span = qualifier[qualifier.index(protected_begin):qualifier.index(protected_end)]
    need(old_span == new_span and component["complete_native_admission_body"] == identity(old_span),
         "whole SOURCE/two-cold64-object/ELF/stack/130-process/Owner readback body preserved")

    native_component = json.loads(fixed(native_parent["component"]))
    native_runtime = fixed(native_parent["runtime"])
    need(native_component["before"]["pin"] == BASE
         and native_component["before"]["source"].encode("utf-8") == original
         and native_component["after"]["pin"] == native_parent["runtime"]
         and native_component["after"]["source"].encode("utf-8") == native_runtime
         and native_component["qualifier"] == native_parent["qualifier"]
         and native_component["numerical_source_component"] == native_parent["hia_component"]
         and native_component["source_construction"] == native_parent["construction"]
         and native_component["union_source_inputs"] == native_parent["source_inputs"]
         and native_component["changed_methods"] == ["Runtime._load"],
         "whole corrected native loader route to the same complete canonical parent")
    native_edit = native_component["edit"]
    replay(original, [dict(role="complete-native-loader", before=native_edit["before"],
                           after=native_edit["after"],
                           offset_in_current_before_bytes=native_edit["offset"],
                           offset_in_current_after_bytes=native_edit["offset"])], native_runtime)

    previous_methods = parsers.declarations(reductions)
    methods = parsers.declarations(candidate)
    scalar_methods = parsers.declarations(scalar_original)
    arg_methods = parsers.declarations(fixed(PARENTS["arg164"]["runtime"]))
    added = {"Tensor.__index__", "Runtime._index"}
    need(set(methods) == set(previous_methods) | added and not (set(previous_methods) & added),
         "exactly two scalar read methods added to the same complete public Runtime")
    for name, body in previous_methods.items():
        if name not in ("Runtime._load", "Runtime._arg_reduce"):
            need(methods[name] == body, "whole prior declaration remains unchanged " + name)
    for name in ("Tensor.__index__", "Runtime._index", "Runtime._arg_reduce"):
        need(methods[name] == scalar_methods[name], "complete original scalar method " + name)
    for name in ("Tensor.argmin", "Tensor.argmax"):
        need(methods[name] == arg_methods[name], "whole original public arg entry " + name)
    need(methods["Runtime._mean_dimensions"] == previous_methods["Runtime._mean_dimensions"]
         and b"if any(type(axis) is not int for axis in dimensions):" in methods["Runtime._mean_dimensions"],
         "known later-bool parser boundary retained rather than borrowing unfinished qualification")

    U = json.loads(fixed(CORE_UNIT_INPUTS))
    units = {row["name"]: row for row in U["complete_units"]}
    need(len(units) == 64, "one complete corrected64-unit4019 image")
    for entry in CORE_ARG_UNITS:
        row = units[entry["name"]]
        need(row["candidate"] == row["base"]
             and wanted(row["candidate"]) == wanted(entry["pin"])
             and row["candidate"]["path"] == entry["pin"]["path"]
             and row["candidate"]["name"] == entry["name"]
             and fixed(row["candidate"]) == fixed(row["base"]),
             "existing opcode60017 provider is whole-byte unchanged " + entry["name"])
    need(component["core_arg_provider_units"] == CORE_ARG_UNITS,
         "same existing arg kernel providers; no second image or new native numerical operator")
    for role in ("f32_versioned_plan", "original_arg_plan"):
        need(I[role] == parent_I[role], "whole existing finite plan " + role)
    for role in ("f32_versioned_suite", "original_arg_suite"):
        need(I["programs"][role] == parent_I["programs"][role],
             "whole existing finite comparator suite " + role)
    need(component["f32_versioned_plan"] == I["f32_versioned_plan"]
         and component["f32_versioned_suite"] == I["programs"]["f32_versioned_suite"],
         "all100 original paired cases and only the four applicable versioned F32 lifetime controls")

    expected_routes = [
        dict(role="reductions_union", start=PARENTS["reductions_union"]["runtime"],
             finish=I["programs"]["runtime_candidate"],
             steps=["whole-original-reductions-verifier", "three-original-scalar-insertions",
                    "two-exact-loader-literals"]),
        dict(role="scalar_index", start=PARENTS["scalar_index"]["runtime"],
             finish=I["programs"]["runtime_candidate"],
             steps=["whole-original-scalar-to-canonical-inverse", "whole-original-reductions-verifier",
                    "three-original-scalar-insertions", "two-exact-loader-literals"]),
        dict(role="export_closed_native_union", start=native_parent["runtime"],
             finish=I["programs"]["runtime_candidate"],
             steps=["whole-corrected-native-loader-to-canonical-inverse",
                    "whole-original-reductions-verifier", "three-original-scalar-insertions",
                    "two-exact-loader-literals"]),
    ]
    need(component["routes"] == expected_routes and component["full_parent_routes"] is True
         and component["whole_parent_route_roles"] == ROUTES
         and component["complete_original_arg_methods_byte_equal"] is False
         and component["complete_original_arg_methods_preserved_except_scalar_dimension_preparse"] is True
         and component["complete_reductions_methods_except_loader_and_arg_reduce_byte_equal"] is True
         and component["original_Owner_Session_EventJournal_unchanged"] is True,
         "three full new routes preserve every old parent and identify the one arg preparse insertion")
    for name in ("canonical_installation_modified", "old_image_qualification_transferred",
                 "actual_CPython", "actual_native", "actual_Torch", "full_PyTorch_qualification"):
        need(component[name] is False and I[name] is False, "explicit pending scope " + name)
    return component, original, candidate
