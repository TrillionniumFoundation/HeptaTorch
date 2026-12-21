"""Exact single-mutbuf successor -> immutable3997 full inverse and SOURCE execution."""
import hashlib
import json
import os
from pathlib import PurePosixPath
import re
import stat
import traceback

BINDING = json.loads(r'''{"schema":"heptatorch.mse3997.single-mutbuf-exact-parent-binding.v1","parent_contract":{"blob_sha":"8d7d5971335c0e054005fbf62ee7f6c3454d1863","bytes":108409,"sha256":"7c38a722fbc7d46ac5ba07efc935e95156a8e17fd44e439699d46f109dce2d82","path":"tools/current_runtime/main3908_unified_f64_mse_reduction_v1/contract.json"},"parent_checker":{"blob_sha":"9627aaf84c3e9c1b0d7f2d25c82d66a5f00340ac","bytes":37408,"sha256":"52eed4cfcebc56be6037f03f9c86d1300faa5c5e674f4f604b3b85a728dba133","path":"tools/current_runtime/main3908_unified_f64_mse_reduction_v1/check_source.py"},"parent_interface":{"blob_sha":"798bf3cfac545eb0d38131e4f825744419c73caa","bytes":292564,"path":"tools/current_runtime/main3908_unified_f64_mse_reduction_v1/source-candidate-interface.json","sha256":"8322abc700e60f2e36a6837bcd800fb2d0197e053d8650d97000993406e82fdb"},"parent_source":{"blob_sha":"ab52500747f9ddaa8dd1948425944e32719ea153","bytes":13248291,"sha256":"534790433692001bc6732e17eda1e07dba718a182b9cad21944fdb5e40a337f5"},"parent_units":[{"blob_sha":"bd552c2a9b063d5b4f77b20571647cb2273adeb8","bytes":23515,"name":"rng03","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/rng03.hepta","sha256":"7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865"},{"blob_sha":"d70ed7c051e3b1e8cd594af82779cfb5c22a2ffb","bytes":10059,"name":"main_callforward_3908_v1_00","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_00.hepta","sha256":"c1e985157997bf755b3f062b54eece84de9ff4a77ccbbb899aa16de4f2b91994"},{"blob_sha":"dd05d4ba414449c2587827ac4593943e9e1ae7c0","bytes":1060,"name":"main_callforward_3908_v1_01","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_01.hepta","sha256":"6cba889d9e4f891da17de2bf221934fface6ff41b85cf24bea1edc0842a07654"},{"blob_sha":"c3041a7745551c39704061611afcbfc3541af085","bytes":425250,"name":"main_callforward_3908_v1_02","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_02.hepta","sha256":"6909d77fe96c77a75e7b3bee8a6d9857d293929b7688d702a968cdb08aca4f88"},{"blob_sha":"2612b2350eb63045fd5f3ef116f41a09c58e88b9","bytes":374590,"name":"main_callforward_3908_v1_03","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_03.hepta","sha256":"c31e01a30395baedd556bce291b1a0c4e657ef0434f1f4d8ba1768f0428a6173"},{"blob_sha":"f1e555bceea5cbd7fab63f843b3817e5074f18d0","bytes":852,"name":"main_callforward_3908_v1_04","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_04.hepta","sha256":"fa44a3ba9c3e5c4d0bd8e6773d5976dd387b9b96460abb231ea697db715aef46"},{"blob_sha":"8ecf04e3f405f7714b2f254c913571cb25309260","bytes":2222,"name":"main_callforward_3908_v1_05","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_05.hepta","sha256":"c6408ca9a66d0bf4bd7fb61b23094cc5528c8a310e5f49d791056718888f3608"},{"blob_sha":"1eafb3e7a9ab0c5cf45e3687ca983e3735a94b43","bytes":551647,"name":"main_callforward_3908_v1_06","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_06.hepta","sha256":"b13da00cf04e55d41e3fcd0ab4273f7b1aca1bfc7d53e4c7287974a01db1390d"},{"blob_sha":"d9b73cbee3f1b1c4e9b6fa50ae8c1eaeb559381a","bytes":2366,"name":"main_callforward_3908_v1_07","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_07.hepta","sha256":"207f5642ee6dfdb29177ec633e832a48d93b3b5a86b3fb594b940993affe3900"},{"blob_sha":"f9788b96840b0bf71fa069f4d2d140491243b030","bytes":421144,"name":"main_callforward_3908_v1_08","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_08.hepta","sha256":"b1066f2529e0679ced829279c47072c2d998fa77c07611d258b3f294a55edabe"},{"blob_sha":"b2cb5abff7701f9bb1103b1c168b717314ed97a1","bytes":11163,"name":"main_callforward_3908_v1_09","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_09.hepta","sha256":"2b36a8c16f710e6aed57b4acc85021515ff3ff41af3c239b1bda7fd66165359d"},{"blob_sha":"59df31327010c42dcf638f7310db508c8306bc86","bytes":272187,"name":"main_callforward_3908_v1_10","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_10.hepta","sha256":"9addd823261770dc6e5b8d187d184d255d3e38b5a123f1fe09f634f7df9ea769"},{"blob_sha":"1147efa2f451ddd8a18592e9654b39aa9add69e4","bytes":1176,"name":"main_callforward_3908_v1_11","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_11.hepta","sha256":"5191c2a3d23697486d59f2185ef9dc127c0928f09dee379e56940726dfe0eede"},{"blob_sha":"f61dbfd2e01541181dec4dc9e1ab542b11fea119","bytes":509580,"name":"main_callforward_3908_v1_12","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_12.hepta","sha256":"06435c9339428cc9c1fb0444992fedfef78982afe6a6d953b11bf32b4f797114"},{"blob_sha":"cce8fa20497ba7c25c60a90a70f04d82239b0721","bytes":7936,"name":"main_callforward_3908_v1_13","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_13.hepta","sha256":"6418c90107114dccff82fcd811c5f379d484b21f6914d92c244df63350d978b2"},{"blob_sha":"3200c4c8cec342e2e622210d3f55b56547113e04","bytes":704,"name":"main_callforward_3908_v1_14","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_14.hepta","sha256":"98ea6a90c32a809f46c6f4566040f215b96cba41d26bd7fded3125847bdd0af7"},{"blob_sha":"cc02ad908cda8121f513fe779e840df3e46906e6","bytes":521654,"name":"main_callforward_3908_v1_15","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_15.hepta","sha256":"b64e025b3e46dcc82e841138db6384282a23915cb9e1d0397d820459b9e493bc"},{"blob_sha":"8fef6800362871fb42c5090bd2e49c144d7c6174","bytes":90901,"name":"main_callforward_3908_v1_16","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_16.hepta","sha256":"d8b82bd90ae52dbf4c6ad28fce20e3c651ddcf698373d7a2b54cf8df58e36c92"},{"blob_sha":"4c5e1017f14cb3bb789e4626342cc21a1e7b3b0a","bytes":145104,"name":"main_callforward_3908_v1_17","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_17.hepta","sha256":"c315ac4016737bb52838c625b6dc580fe423492085e7c49983d44714ea31a02e"},{"blob_sha":"5e1b8dea6d85e4e68865b9521e6d4b5d70eca2b5","bytes":35056,"name":"main_callforward_3908_v1_18","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_18.hepta","sha256":"b6df66f1334314de74b89646574ce61260107f9810465e8478ea8a029a74e902"},{"blob_sha":"d738d0185cb374933f5d701906fea32172ed4d98","bytes":298129,"name":"main_callforward_3908_v1_61","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_61.hepta","sha256":"6696e05d74a2fe453566ebf841e229e5fb10a8057d7be289909734d3e71372c0"},{"blob_sha":"e379d36548e926a8e8f3c0240e4ae8340214d267","bytes":417944,"name":"main_callforward_3908_v1_19","path":"tools/current_runtime/main3908_unified_f64_mse_reduction_v1/units/main_callforward_3908_v1_19.hepta","sha256":"f6043bcb92af482a647f3f6931bfbd4f3f6c078a2cc7b060322a397daabfbca3"},{"blob_sha":"0661c457b36120e4fddfc354d3b23360f120b69b","bytes":90161,"name":"main_callforward_3908_v1_20","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_20.hepta","sha256":"d6ed892e28e7334ed8284e79fa0d5d286bcdf8f543ad983e4d0ba74b917681bc"},{"blob_sha":"87920d9d4204a03bd0d2ac313aaa0a9e2ae8cac2","bytes":349491,"name":"main_callforward_3908_v1_21","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_21.hepta","sha256":"6ffddc7070635883dc66b598c374233b864905768c2c487957cdf24d67b881e5"},{"blob_sha":"07e054bca011bd9ab26ff60536833fb46938c49f","bytes":134840,"name":"main_callforward_3908_v1_22","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_22.hepta","sha256":"ccf8b9fa9583d68c2784baf666bfc7441f69892c64e35389d2ed72497663a2ca"},{"blob_sha":"6e32f2f7f182d0ccd69c90e0f3807e47a8d1f0e3","bytes":294122,"name":"main_callforward_3908_v1_23","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_23.hepta","sha256":"ff1d921a14bef65dbf91b2a026d4564dd5b3bac2a78fede1fb2443c1de88aee7"},{"blob_sha":"2b58736c8d37068931cbf72d6c5b4b1cc41a4dec","bytes":198453,"name":"main_callforward_3908_v1_24","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_24.hepta","sha256":"19e1af141c8b7fea62a79fb61d5b7bc0cad5b333a5d09938b72839079af6b37e"},{"blob_sha":"8e18e3986a39171c3a2d1f13fcdc11c8dfd7a0a2","bytes":231151,"name":"main_callforward_3908_v1_25","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_25.hepta","sha256":"8c3b7adb9d42a650b82d021e58fdd08b2af717a0e624dd7c6f22e3127835808e"},{"blob_sha":"d6ba8ab81c03452aebaf473acdc3e5e90922de2f","bytes":211286,"name":"main_callforward_3908_v1_26","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_26.hepta","sha256":"16f27e20c3b25bcf0e936a563db46cff8fbca4c276b82f0ff113bba70660362d"},{"blob_sha":"fa485b9f31f83d6729682d423bcebf9449d2ec52","bytes":334383,"name":"main_callforward_3908_v1_27","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_27.hepta","sha256":"f374fbf141f793353aa93af2157846988574f205629b48755caf3b47357ff11a"},{"blob_sha":"0bf5fa446f4fb49fe902416bd4c2366d1d95cc6d","bytes":257102,"name":"main_callforward_3908_v1_28","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_28.hepta","sha256":"29d3b2da9d30abcf999970418e167a1d27de4e0f801c90a74e128f62e046bb44"},{"blob_sha":"162a0e26252980eff7217aab7be6bc4b342746a0","bytes":76249,"name":"main_callforward_3908_v1_29","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_29.hepta","sha256":"66b5904b679ea4bb91ac86352888e06376c58bd0992e946eaecc28f4f8524298"},{"blob_sha":"abdedd376b3167836239f3f2435a774bf6a789e6","bytes":235875,"name":"main_callforward_3908_v1_30","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_30.hepta","sha256":"5cd5afc30e4eb390187c262ab093173976a6d26f4796e1071bc774610d91070c"},{"blob_sha":"c6097f088decadac9e73593e30ae71bef9fa059a","bytes":8511,"name":"main_callforward_3908_v1_31","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_31.hepta","sha256":"1d07a0cb451773ab189352ff6820ee6ff4e68a97ba956c82e183dccf5ae9872e"},{"blob_sha":"aac6eb99ef50954717b7e41c39fbfeca433797dd","bytes":360340,"name":"main_callforward_3908_v1_32","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_32.hepta","sha256":"c9a9bc515de4b97628585f0ad5183764af8f79af3793324321cda26523627c58"},{"blob_sha":"f3d7bc8e98abbedc5440feb188b006ad353c0de4","bytes":386548,"name":"main_callforward_3908_v1_33","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_33.hepta","sha256":"b9aff83377f78282eaa4c21c27a4c9cdd85e05ce7dd279e2f72c540c0fd832b9"},{"blob_sha":"6919fa7dc557093da4dac649c4b99d2249a72bb9","bytes":195545,"name":"main_callforward_3908_v1_34","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_34.hepta","sha256":"2e7b63a2d1625c07e5b2fddba2e27100d714db70a0ef97e84e31892a02f746b0"},{"blob_sha":"0c034a98c18fe9eade6d3912c892104a3835f526","bytes":197037,"name":"main_callforward_3908_v1_35","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_35.hepta","sha256":"db892380de9b0bd54661aa16b6dde51149a4fd3e8b7ad6d43ea41f5308ddd466"},{"blob_sha":"b2792a72686d644bef801d6936a9552bf813f283","bytes":373632,"name":"main_callforward_3908_v1_36","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_36.hepta","sha256":"a2d13bfd191dc200210b355e5c182ce071ac7536a99abe852cc48a1358ab3261"},{"blob_sha":"e39a62d5e0f14021466e2e266e01b0cb73675f5e","bytes":24404,"name":"main_callforward_3908_v1_37","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_37.hepta","sha256":"a420016965d229e000ff046086c3304b8b1982778304f953db7998732cde5a7a"},{"blob_sha":"698fef1bb39ca4d6013cf4dd1e9f23290dab58a0","bytes":191404,"name":"main_callforward_3908_v1_38","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_38.hepta","sha256":"39ebc5bb6865669f437bfc61b6be6b118caa1b592b2249570f653f5215275a6e"},{"blob_sha":"ee7ab810e7b1d6399dda26572863caa78ade3b8e","bytes":259675,"name":"main_callforward_3908_v1_39","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_39.hepta","sha256":"ee00d7d08486d515e279a3f664a7d49a6222c85e852f605d0fba56caf3fba51e"},{"blob_sha":"79075c682dfc3af8969df0976a0ad5d017cd57c9","bytes":169471,"name":"main_callforward_3908_v1_40","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_40.hepta","sha256":"ad83a77e41b580d326613f31a898b1a9b97b9a154fcbad4648fb12a7eb861bf7"},{"blob_sha":"b01b8eeabe6d5320d4594c9ac118fe2e5be9ded3","bytes":371085,"name":"main_callforward_3908_v1_41","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_41.hepta","sha256":"a1ff912fba42ffdbd78d9ee2a5039722a2c5954f5aef5edaaa88983ab8191ec6"},{"blob_sha":"4f3ff6bd4674fd2bc6e0f1d6d9e7c56070f36344","bytes":219148,"name":"main_callforward_3908_v1_42","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_42.hepta","sha256":"90774de102b1e8665af1f618c70a6435a10b7adbb0c2845af4f58c10a94a106e"},{"blob_sha":"71535b79b073ceb4fd5b59a108ed9c9d62e26ffa","bytes":214865,"name":"main_callforward_3908_v1_43","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_43.hepta","sha256":"0c9ae43bdd4901f76641c335dd22cfbbce75e94c7baf8dc55ce414072ee5faff"},{"blob_sha":"e64c83dbc99306003bb71733b1459e3fedafd522","bytes":307660,"name":"main_callforward_3908_v1_44","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_44.hepta","sha256":"f209486e5543685511deb6d0c9ba9982983df6bda41551ccfbd46bdf8167d4ba"},{"blob_sha":"79faf215a4756db0261e8fced1a5b8ba53f9e77d","bytes":87870,"name":"main_callforward_3908_v1_45","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_45.hepta","sha256":"8e6f4e6d9eefe69b33b7add69b29f5717eb1b4918c5d69a4bb50026853d3bc0b"},{"blob_sha":"22221eb016eea41c44e7f4d242b256f4456c92d6","bytes":360484,"name":"main_callforward_3908_v1_46","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_46.hepta","sha256":"26eec74072567dc83de7a388e5bbf0da0910346bf72dee88585e4080c84d405b"},{"blob_sha":"57316c1364b98983425cb35b935842d64b68adf8","bytes":300079,"name":"main_callforward_3908_v1_47","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_47.hepta","sha256":"f41688add8f14dc8dafbc69241b6d71dfacb9e6a192c991a21aa751990b5d2b3"},{"blob_sha":"6e99bf212deba83f8d582c0072607160d86d6b4a","bytes":241387,"name":"main_callforward_3908_v1_48","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_48.hepta","sha256":"963d976660b3f5d80cb360928f3927cf4d69f427173dcb4ef6edf1d09457c8fd"},{"blob_sha":"a6c05877d9369f342e70e5437843d5cc05f584a8","bytes":373884,"name":"main_callforward_3908_v1_49","path":"tools/current_runtime/main3908_unified_f64_mse_reduction_v1/units/main_callforward_3908_v1_49.hepta","sha256":"461d109f9873bb25a5208450522b37af91fba3c60cfb856fd9a347ac8ac7726b"},{"blob_sha":"0c0bcadd49d0f30da38a1368afe1bea59370aac0","bytes":281448,"name":"main_callforward_3908_v1_50","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_50.hepta","sha256":"574035491e8d3de502d3b8a867ecc74200dd7dd15be8c070bbb917afc2a60ede"},{"blob_sha":"6c6c933b55a5c421337ba73655fec4804dd117b4","bytes":251855,"name":"main_callforward_3908_v1_51","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_51.hepta","sha256":"2f5a7abe6ac8677b52df4bfe43c7afcd0f4d81dc5b6bee7dcf06754d6eea6a3d"},{"blob_sha":"7445f83dfa07a84cfe75e5ae38877451d9135546","bytes":283933,"name":"main_callforward_3908_v1_52","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_52.hepta","sha256":"68448f15652e810347c7577162da6bcc81c3ab9469b3d1155bbf0668cae6e4e8"},{"blob_sha":"995bb5c53da89c891e2231a756278581931908f8","bytes":179161,"name":"main_callforward_3908_v1_53","path":"tools/current_runtime/main3908_unified_f64_mse_reduction_v1/units/main_callforward_3908_v1_53.hepta","sha256":"f6ae9c6b878ac3237c770914337ebfc36bba1236fd7d5a7b43f0793eb66d4370"},{"blob_sha":"1ef32b04a38373c3fe2cc40a8f2fe91a17e71e20","bytes":270875,"name":"main_callforward_3908_v1_54","path":"tools/current_runtime/main3908_unified_f64_mse_mean_v1/units/main_callforward_3908_v1_54.hepta","sha256":"8e0e8a59fc38efae5a7f129761b5f8ff0b3f13b4af2b66ef1dc09b4708128e30"},{"blob_sha":"e715ef5447cf7ea3e738bc9cbb4038831f715ed6","bytes":298832,"name":"main_callforward_3908_v1_55","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_55.hepta","sha256":"fba717a8503192e03229a459211c0942a52ce420bec201ad8d41d8dd40067f5c"},{"blob_sha":"dd3e9dfa7bfd9593c8abbaa22295ee9627c4a68d","bytes":342163,"name":"main_callforward_3908_v1_56","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_56.hepta","sha256":"867a51cfa993ee24c273061dd64ec12690ed0315cb9f1b6af89033741db81bc7"},{"blob_sha":"346b67f038779e8fcf9b7c0b1550558b12b0ccde","bytes":310949,"name":"main_callforward_3908_v1_57","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_57.hepta","sha256":"49963634f323b65e30f50438b30e9d3c7607c5f75f7f9bb9af613fa2d47138dc"},{"blob_sha":"9675fa879f4797749830fd27be28f6e8e5d37a38","bytes":224618,"name":"main_callforward_3908_v1_58","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_58.hepta","sha256":"397a38850f32b057221488aa0fdaf13a578194324ffdb71deaa990e339b32e4e"},{"blob_sha":"ad7caf09f8aebc1795cc247b554145f0b810f644","bytes":82796,"name":"main_callforward_3908_v1_59","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_59.hepta","sha256":"da2c28072574e3fcd06358674463d91f0db5bc1ce9ea57e66acfe1918b3acd2d"},{"blob_sha":"67be027278d1e5b8dbfa3b81c7caa1087ae1ce24","bytes":236075,"name":"main_callforward_3908_v1_60","path":"tools/current_runtime/main3908_unified_f64_mse_reduction_v1/units/main_callforward_3908_v1_60.hepta","sha256":"2ea8bf40533663f20846d0759f4977a2237087fe2a0756201aa77944f6d42ba4"},{"blob_sha":"e13e41741953fbf0e00f2c330bebcf660b8c57ed","bytes":26483,"name":"owners","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/owners.hepta","sha256":"09274f88c68676e369501fbd3883a1799bea857786e6a962dfb8dfb4b177cc19"}],"current_source":{"blob_sha":"c1f634b2a4cd6a09ed9e121e90d87b1124686e87","bytes":13248048,"sha256":"5e08f99b2ff3d9f6d178d4aee277f7730eb490fc3a29e00c6c6ef16783d53fa2"},"current_interface":{"path":"tools/current_runtime/main3908_unified_f64_mse_reduction_loan_v1/source-candidate-interface.json","blob_sha":"37796c233d4c62ac2fd030cb60eacdbf0b259520","bytes":292786,"sha256":"058c8e4b11611e68e9428eb592ce0b52c0960b5081de476b7983e78e5e9cb824"},"current_plan":{"blob_sha":"6c429a8b89ca49c7d4c3b3a41724bd4d19403f00","bytes":4390814,"sha256":"d6b5eae11c82b79d183c83102b22ff40f224a393d682ecad7833a3d101fd5a30"},"current_units":[{"blob_sha":"bd552c2a9b063d5b4f77b20571647cb2273adeb8","bytes":23515,"name":"rng03","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/rng03.hepta","sha256":"7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865"},{"blob_sha":"d70ed7c051e3b1e8cd594af82779cfb5c22a2ffb","bytes":10059,"name":"main_callforward_3908_v1_00","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_00.hepta","sha256":"c1e985157997bf755b3f062b54eece84de9ff4a77ccbbb899aa16de4f2b91994"},{"blob_sha":"dd05d4ba414449c2587827ac4593943e9e1ae7c0","bytes":1060,"name":"main_callforward_3908_v1_01","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_01.hepta","sha256":"6cba889d9e4f891da17de2bf221934fface6ff41b85cf24bea1edc0842a07654"},{"blob_sha":"c3041a7745551c39704061611afcbfc3541af085","bytes":425250,"name":"main_callforward_3908_v1_02","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_02.hepta","sha256":"6909d77fe96c77a75e7b3bee8a6d9857d293929b7688d702a968cdb08aca4f88"},{"blob_sha":"2612b2350eb63045fd5f3ef116f41a09c58e88b9","bytes":374590,"name":"main_callforward_3908_v1_03","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_03.hepta","sha256":"c31e01a30395baedd556bce291b1a0c4e657ef0434f1f4d8ba1768f0428a6173"},{"blob_sha":"f1e555bceea5cbd7fab63f843b3817e5074f18d0","bytes":852,"name":"main_callforward_3908_v1_04","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_04.hepta","sha256":"fa44a3ba9c3e5c4d0bd8e6773d5976dd387b9b96460abb231ea697db715aef46"},{"blob_sha":"8ecf04e3f405f7714b2f254c913571cb25309260","bytes":2222,"name":"main_callforward_3908_v1_05","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_05.hepta","sha256":"c6408ca9a66d0bf4bd7fb61b23094cc5528c8a310e5f49d791056718888f3608"},{"blob_sha":"1eafb3e7a9ab0c5cf45e3687ca983e3735a94b43","bytes":551647,"name":"main_callforward_3908_v1_06","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_06.hepta","sha256":"b13da00cf04e55d41e3fcd0ab4273f7b1aca1bfc7d53e4c7287974a01db1390d"},{"blob_sha":"d9b73cbee3f1b1c4e9b6fa50ae8c1eaeb559381a","bytes":2366,"name":"main_callforward_3908_v1_07","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_07.hepta","sha256":"207f5642ee6dfdb29177ec633e832a48d93b3b5a86b3fb594b940993affe3900"},{"blob_sha":"f9788b96840b0bf71fa069f4d2d140491243b030","bytes":421144,"name":"main_callforward_3908_v1_08","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_08.hepta","sha256":"b1066f2529e0679ced829279c47072c2d998fa77c07611d258b3f294a55edabe"},{"blob_sha":"b2cb5abff7701f9bb1103b1c168b717314ed97a1","bytes":11163,"name":"main_callforward_3908_v1_09","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_09.hepta","sha256":"2b36a8c16f710e6aed57b4acc85021515ff3ff41af3c239b1bda7fd66165359d"},{"blob_sha":"59df31327010c42dcf638f7310db508c8306bc86","bytes":272187,"name":"main_callforward_3908_v1_10","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_10.hepta","sha256":"9addd823261770dc6e5b8d187d184d255d3e38b5a123f1fe09f634f7df9ea769"},{"blob_sha":"1147efa2f451ddd8a18592e9654b39aa9add69e4","bytes":1176,"name":"main_callforward_3908_v1_11","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_11.hepta","sha256":"5191c2a3d23697486d59f2185ef9dc127c0928f09dee379e56940726dfe0eede"},{"blob_sha":"f61dbfd2e01541181dec4dc9e1ab542b11fea119","bytes":509580,"name":"main_callforward_3908_v1_12","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_12.hepta","sha256":"06435c9339428cc9c1fb0444992fedfef78982afe6a6d953b11bf32b4f797114"},{"blob_sha":"cce8fa20497ba7c25c60a90a70f04d82239b0721","bytes":7936,"name":"main_callforward_3908_v1_13","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_13.hepta","sha256":"6418c90107114dccff82fcd811c5f379d484b21f6914d92c244df63350d978b2"},{"blob_sha":"3200c4c8cec342e2e622210d3f55b56547113e04","bytes":704,"name":"main_callforward_3908_v1_14","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_14.hepta","sha256":"98ea6a90c32a809f46c6f4566040f215b96cba41d26bd7fded3125847bdd0af7"},{"blob_sha":"cc02ad908cda8121f513fe779e840df3e46906e6","bytes":521654,"name":"main_callforward_3908_v1_15","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_15.hepta","sha256":"b64e025b3e46dcc82e841138db6384282a23915cb9e1d0397d820459b9e493bc"},{"blob_sha":"8fef6800362871fb42c5090bd2e49c144d7c6174","bytes":90901,"name":"main_callforward_3908_v1_16","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_16.hepta","sha256":"d8b82bd90ae52dbf4c6ad28fce20e3c651ddcf698373d7a2b54cf8df58e36c92"},{"blob_sha":"4c5e1017f14cb3bb789e4626342cc21a1e7b3b0a","bytes":145104,"name":"main_callforward_3908_v1_17","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_17.hepta","sha256":"c315ac4016737bb52838c625b6dc580fe423492085e7c49983d44714ea31a02e"},{"blob_sha":"5e1b8dea6d85e4e68865b9521e6d4b5d70eca2b5","bytes":35056,"name":"main_callforward_3908_v1_18","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_18.hepta","sha256":"b6df66f1334314de74b89646574ce61260107f9810465e8478ea8a029a74e902"},{"blob_sha":"d738d0185cb374933f5d701906fea32172ed4d98","bytes":298129,"name":"main_callforward_3908_v1_61","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_61.hepta","sha256":"6696e05d74a2fe453566ebf841e229e5fb10a8057d7be289909734d3e71372c0"},{"blob_sha":"e379d36548e926a8e8f3c0240e4ae8340214d267","bytes":417944,"name":"main_callforward_3908_v1_19","path":"tools/current_runtime/main3908_unified_f64_mse_reduction_v1/units/main_callforward_3908_v1_19.hepta","sha256":"f6043bcb92af482a647f3f6931bfbd4f3f6c078a2cc7b060322a397daabfbca3"},{"blob_sha":"0661c457b36120e4fddfc354d3b23360f120b69b","bytes":90161,"name":"main_callforward_3908_v1_20","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_20.hepta","sha256":"d6ed892e28e7334ed8284e79fa0d5d286bcdf8f543ad983e4d0ba74b917681bc"},{"blob_sha":"87920d9d4204a03bd0d2ac313aaa0a9e2ae8cac2","bytes":349491,"name":"main_callforward_3908_v1_21","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_21.hepta","sha256":"6ffddc7070635883dc66b598c374233b864905768c2c487957cdf24d67b881e5"},{"blob_sha":"07e054bca011bd9ab26ff60536833fb46938c49f","bytes":134840,"name":"main_callforward_3908_v1_22","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_22.hepta","sha256":"ccf8b9fa9583d68c2784baf666bfc7441f69892c64e35389d2ed72497663a2ca"},{"blob_sha":"6e32f2f7f182d0ccd69c90e0f3807e47a8d1f0e3","bytes":294122,"name":"main_callforward_3908_v1_23","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_23.hepta","sha256":"ff1d921a14bef65dbf91b2a026d4564dd5b3bac2a78fede1fb2443c1de88aee7"},{"blob_sha":"2b58736c8d37068931cbf72d6c5b4b1cc41a4dec","bytes":198453,"name":"main_callforward_3908_v1_24","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_24.hepta","sha256":"19e1af141c8b7fea62a79fb61d5b7bc0cad5b333a5d09938b72839079af6b37e"},{"blob_sha":"8e18e3986a39171c3a2d1f13fcdc11c8dfd7a0a2","bytes":231151,"name":"main_callforward_3908_v1_25","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_25.hepta","sha256":"8c3b7adb9d42a650b82d021e58fdd08b2af717a0e624dd7c6f22e3127835808e"},{"blob_sha":"d6ba8ab81c03452aebaf473acdc3e5e90922de2f","bytes":211286,"name":"main_callforward_3908_v1_26","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_26.hepta","sha256":"16f27e20c3b25bcf0e936a563db46cff8fbca4c276b82f0ff113bba70660362d"},{"blob_sha":"fa485b9f31f83d6729682d423bcebf9449d2ec52","bytes":334383,"name":"main_callforward_3908_v1_27","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_27.hepta","sha256":"f374fbf141f793353aa93af2157846988574f205629b48755caf3b47357ff11a"},{"blob_sha":"0bf5fa446f4fb49fe902416bd4c2366d1d95cc6d","bytes":257102,"name":"main_callforward_3908_v1_28","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_28.hepta","sha256":"29d3b2da9d30abcf999970418e167a1d27de4e0f801c90a74e128f62e046bb44"},{"blob_sha":"162a0e26252980eff7217aab7be6bc4b342746a0","bytes":76249,"name":"main_callforward_3908_v1_29","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_29.hepta","sha256":"66b5904b679ea4bb91ac86352888e06376c58bd0992e946eaecc28f4f8524298"},{"blob_sha":"abdedd376b3167836239f3f2435a774bf6a789e6","bytes":235875,"name":"main_callforward_3908_v1_30","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_30.hepta","sha256":"5cd5afc30e4eb390187c262ab093173976a6d26f4796e1071bc774610d91070c"},{"blob_sha":"c6097f088decadac9e73593e30ae71bef9fa059a","bytes":8511,"name":"main_callforward_3908_v1_31","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_31.hepta","sha256":"1d07a0cb451773ab189352ff6820ee6ff4e68a97ba956c82e183dccf5ae9872e"},{"blob_sha":"aac6eb99ef50954717b7e41c39fbfeca433797dd","bytes":360340,"name":"main_callforward_3908_v1_32","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_32.hepta","sha256":"c9a9bc515de4b97628585f0ad5183764af8f79af3793324321cda26523627c58"},{"blob_sha":"f3d7bc8e98abbedc5440feb188b006ad353c0de4","bytes":386548,"name":"main_callforward_3908_v1_33","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_33.hepta","sha256":"b9aff83377f78282eaa4c21c27a4c9cdd85e05ce7dd279e2f72c540c0fd832b9"},{"blob_sha":"6919fa7dc557093da4dac649c4b99d2249a72bb9","bytes":195545,"name":"main_callforward_3908_v1_34","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_34.hepta","sha256":"2e7b63a2d1625c07e5b2fddba2e27100d714db70a0ef97e84e31892a02f746b0"},{"blob_sha":"0c034a98c18fe9eade6d3912c892104a3835f526","bytes":197037,"name":"main_callforward_3908_v1_35","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_35.hepta","sha256":"db892380de9b0bd54661aa16b6dde51149a4fd3e8b7ad6d43ea41f5308ddd466"},{"blob_sha":"b2792a72686d644bef801d6936a9552bf813f283","bytes":373632,"name":"main_callforward_3908_v1_36","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_36.hepta","sha256":"a2d13bfd191dc200210b355e5c182ce071ac7536a99abe852cc48a1358ab3261"},{"blob_sha":"e39a62d5e0f14021466e2e266e01b0cb73675f5e","bytes":24404,"name":"main_callforward_3908_v1_37","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_37.hepta","sha256":"a420016965d229e000ff046086c3304b8b1982778304f953db7998732cde5a7a"},{"blob_sha":"698fef1bb39ca4d6013cf4dd1e9f23290dab58a0","bytes":191404,"name":"main_callforward_3908_v1_38","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_38.hepta","sha256":"39ebc5bb6865669f437bfc61b6be6b118caa1b592b2249570f653f5215275a6e"},{"blob_sha":"ee7ab810e7b1d6399dda26572863caa78ade3b8e","bytes":259675,"name":"main_callforward_3908_v1_39","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_39.hepta","sha256":"ee00d7d08486d515e279a3f664a7d49a6222c85e852f605d0fba56caf3fba51e"},{"blob_sha":"79075c682dfc3af8969df0976a0ad5d017cd57c9","bytes":169471,"name":"main_callforward_3908_v1_40","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_40.hepta","sha256":"ad83a77e41b580d326613f31a898b1a9b97b9a154fcbad4648fb12a7eb861bf7"},{"blob_sha":"b01b8eeabe6d5320d4594c9ac118fe2e5be9ded3","bytes":371085,"name":"main_callforward_3908_v1_41","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_41.hepta","sha256":"a1ff912fba42ffdbd78d9ee2a5039722a2c5954f5aef5edaaa88983ab8191ec6"},{"blob_sha":"4f3ff6bd4674fd2bc6e0f1d6d9e7c56070f36344","bytes":219148,"name":"main_callforward_3908_v1_42","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_42.hepta","sha256":"90774de102b1e8665af1f618c70a6435a10b7adbb0c2845af4f58c10a94a106e"},{"blob_sha":"71535b79b073ceb4fd5b59a108ed9c9d62e26ffa","bytes":214865,"name":"main_callforward_3908_v1_43","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_43.hepta","sha256":"0c9ae43bdd4901f76641c335dd22cfbbce75e94c7baf8dc55ce414072ee5faff"},{"blob_sha":"e64c83dbc99306003bb71733b1459e3fedafd522","bytes":307660,"name":"main_callforward_3908_v1_44","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_44.hepta","sha256":"f209486e5543685511deb6d0c9ba9982983df6bda41551ccfbd46bdf8167d4ba"},{"blob_sha":"79faf215a4756db0261e8fced1a5b8ba53f9e77d","bytes":87870,"name":"main_callforward_3908_v1_45","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_45.hepta","sha256":"8e6f4e6d9eefe69b33b7add69b29f5717eb1b4918c5d69a4bb50026853d3bc0b"},{"blob_sha":"22221eb016eea41c44e7f4d242b256f4456c92d6","bytes":360484,"name":"main_callforward_3908_v1_46","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_46.hepta","sha256":"26eec74072567dc83de7a388e5bbf0da0910346bf72dee88585e4080c84d405b"},{"blob_sha":"57316c1364b98983425cb35b935842d64b68adf8","bytes":300079,"name":"main_callforward_3908_v1_47","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_47.hepta","sha256":"f41688add8f14dc8dafbc69241b6d71dfacb9e6a192c991a21aa751990b5d2b3"},{"blob_sha":"6e99bf212deba83f8d582c0072607160d86d6b4a","bytes":241387,"name":"main_callforward_3908_v1_48","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_48.hepta","sha256":"963d976660b3f5d80cb360928f3927cf4d69f427173dcb4ef6edf1d09457c8fd"},{"blob_sha":"c5715ca34f5a1c9723a53ef64af4e5c2a08edff3","bytes":373641,"name":"main_callforward_3908_v1_49","path":"tools/current_runtime/main3908_unified_f64_mse_reduction_loan_v1/units/main_callforward_3908_v1_49.hepta","sha256":"b05e94f6fa3ee7edbb450da0c5a4555d7fce7caf5050adc954a49f5270d53d08"},{"blob_sha":"0c0bcadd49d0f30da38a1368afe1bea59370aac0","bytes":281448,"name":"main_callforward_3908_v1_50","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_50.hepta","sha256":"574035491e8d3de502d3b8a867ecc74200dd7dd15be8c070bbb917afc2a60ede"},{"blob_sha":"6c6c933b55a5c421337ba73655fec4804dd117b4","bytes":251855,"name":"main_callforward_3908_v1_51","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_51.hepta","sha256":"2f5a7abe6ac8677b52df4bfe43c7afcd0f4d81dc5b6bee7dcf06754d6eea6a3d"},{"blob_sha":"7445f83dfa07a84cfe75e5ae38877451d9135546","bytes":283933,"name":"main_callforward_3908_v1_52","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_52.hepta","sha256":"68448f15652e810347c7577162da6bcc81c3ab9469b3d1155bbf0668cae6e4e8"},{"blob_sha":"995bb5c53da89c891e2231a756278581931908f8","bytes":179161,"name":"main_callforward_3908_v1_53","path":"tools/current_runtime/main3908_unified_f64_mse_reduction_v1/units/main_callforward_3908_v1_53.hepta","sha256":"f6ae9c6b878ac3237c770914337ebfc36bba1236fd7d5a7b43f0793eb66d4370"},{"blob_sha":"1ef32b04a38373c3fe2cc40a8f2fe91a17e71e20","bytes":270875,"name":"main_callforward_3908_v1_54","path":"tools/current_runtime/main3908_unified_f64_mse_mean_v1/units/main_callforward_3908_v1_54.hepta","sha256":"8e0e8a59fc38efae5a7f129761b5f8ff0b3f13b4af2b66ef1dc09b4708128e30"},{"blob_sha":"e715ef5447cf7ea3e738bc9cbb4038831f715ed6","bytes":298832,"name":"main_callforward_3908_v1_55","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_55.hepta","sha256":"fba717a8503192e03229a459211c0942a52ce420bec201ad8d41d8dd40067f5c"},{"blob_sha":"dd3e9dfa7bfd9593c8abbaa22295ee9627c4a68d","bytes":342163,"name":"main_callforward_3908_v1_56","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_56.hepta","sha256":"867a51cfa993ee24c273061dd64ec12690ed0315cb9f1b6af89033741db81bc7"},{"blob_sha":"346b67f038779e8fcf9b7c0b1550558b12b0ccde","bytes":310949,"name":"main_callforward_3908_v1_57","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_57.hepta","sha256":"49963634f323b65e30f50438b30e9d3c7607c5f75f7f9bb9af613fa2d47138dc"},{"blob_sha":"9675fa879f4797749830fd27be28f6e8e5d37a38","bytes":224618,"name":"main_callforward_3908_v1_58","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_58.hepta","sha256":"397a38850f32b057221488aa0fdaf13a578194324ffdb71deaa990e339b32e4e"},{"blob_sha":"ad7caf09f8aebc1795cc247b554145f0b810f644","bytes":82796,"name":"main_callforward_3908_v1_59","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_59.hepta","sha256":"da2c28072574e3fcd06358674463d91f0db5bc1ce9ea57e66acfe1918b3acd2d"},{"blob_sha":"67be027278d1e5b8dbfa3b81c7caa1087ae1ce24","bytes":236075,"name":"main_callforward_3908_v1_60","path":"tools/current_runtime/main3908_unified_f64_mse_reduction_v1/units/main_callforward_3908_v1_60.hepta","sha256":"2ea8bf40533663f20846d0759f4977a2237087fe2a0756201aa77944f6d42ba4"},{"blob_sha":"e13e41741953fbf0e00f2c330bebcf660b8c57ed","bytes":26483,"name":"owners","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/owners.hepta","sha256":"09274f88c68676e369501fbd3883a1799bea857786e6a962dfb8dfb4b177cc19"}],"component":{"blob_sha":"9651d2cceb0d7232294b5eb8da4cc951ce58a810","bytes":47132,"sha256":"39f5b0f48af0cbb84f9a5d32d7f88bd9afce380cb38510483df41e550a28484c","path":"tools/current_runtime/main3908_mse_single_mutbuf_v1/function-component.json"},"candidate":{"path":"tools/current_runtime/main3908_unified_f64_mse_reduction_loan_v1/candidate.hepta","blob_sha":"4462c20374e66ea752e5a18878a3b366e830f571","bytes":12912,"sha256":"d781d275d2b602e2e53649f1c94bc810c0e5c20d7438da3a72e1b11a0b284aa6"}}''')
EXPECTED_FUNCTIONS = json.loads(r'''[{"name":"mse_f64_v1_run","before":{"blob_sha":"784fe5ee4382e3ebf9ab37813c6fe3b46794821e","bytes":6513,"sha256":"ec6f5efd67502abbf259c04f9095542b2b24651443feafb13457046a47a3529e"},"after":{"blob_sha":"609d35efc97c92e4d596181367b079a79410e8b5","bytes":6276,"sha256":"5d20ea8952a4b3a59c2207266950684c7caf581b55ebf06821a10a53068536bb"},"before_ABI":{"parameters":["mutbuf","mutbuf","u64","u64","u64","u64","u64","u64","u64"],"results":["u64"],"effects":["read","trap","write"]},"ABI":{"parameters":["mutbuf","u64","u64","u64","u64","u64","u64","u64"],"results":["u64"],"effects":["read","trap","write"]},"normalized_ABI":{"parameters":["mutbuf","u64","u64","u64","u64","u64","u64","u64"],"results":["u64"],"effects":["read","trap","write"]},"complete_edits":[{"ordinal":0,"offset":0,"before":{"blob_sha":"595d324743d53057fb1e1675873863c9fd2bd4f4","bytes":210,"sha256":"76150b5b9efd80fbfca9a423ac2ca5d43b0c0e2888cec15372e242fd10cb30b9"},"after":{"blob_sha":"65ab0a901d7067e24321e20003474c511d501def","bytes":195,"sha256":"c676395b8f735325c3365321d44f64e9c57ba16f4bcc68b4515f3d28bda367f9"},"complete_before":{"blob_sha":"784fe5ee4382e3ebf9ab37813c6fe3b46794821e","bytes":6513,"sha256":"ec6f5efd67502abbf259c04f9095542b2b24651443feafb13457046a47a3529e"},"complete_after":{"blob_sha":"2ac5a2482dbf300ab3941e8b8843d9410b936ba6","bytes":6498,"sha256":"41ba30677f88546a3004ba35f7d37786da580ba68bc09e05cf657477bcdaec60"}},{"ordinal":1,"offset":196,"before":{"blob_sha":"cc0a2b9a8e56e5f1c5015d5570783f040ee073f9","bytes":157,"sha256":"2375085ca3f305e36a4dd89276dc8aede2ca6eedc16b35a857707a321a5e69ab"},"after":{"blob_sha":"661863e115b8ca21c9e6ffa51a3b56816d40db6a","bytes":142,"sha256":"362e6869c37536169c8a7c412e13446406d32755c77af55b400c39447f762a01"},"complete_before":{"blob_sha":"2ac5a2482dbf300ab3941e8b8843d9410b936ba6","bytes":6498,"sha256":"41ba30677f88546a3004ba35f7d37786da580ba68bc09e05cf657477bcdaec60"},"complete_after":{"blob_sha":"6dc5ddf4a553cf235165f1ab3236ffb6f0fff159","bytes":6483,"sha256":"bdd5af02d5d84202873df64489043e58fe89f1fe2adcd3a8a6955299a80d06e1"}},{"ordinal":2,"offset":339,"before":{"blob_sha":"d86d840296cd7d48c0845ceb01f2374611791d8b","bytes":115,"sha256":"08077852487a8262609ab067598d35ad5035ed16e2c22b2dee79a7fd51653947"},"after":{"blob_sha":"d7db788ad9db6dae588edc57b620933a001668ae","bytes":107,"sha256":"ebd970d43f4e09d2057ae2a0d0d4c732dc75a02f804f065d940e66c55a9d8592"},"complete_before":{"blob_sha":"6dc5ddf4a553cf235165f1ab3236ffb6f0fff159","bytes":6483,"sha256":"bdd5af02d5d84202873df64489043e58fe89f1fe2adcd3a8a6955299a80d06e1"},"complete_after":{"blob_sha":"1f61b7b1dca83b9bcaf38003de86d28fcb11d686","bytes":6475,"sha256":"bec3b8ec254f10f9781b60e1e140624cad407b38d6ed6fb5b7c191de1e888160"}},{"ordinal":3,"offset":447,"before":{"blob_sha":"1e19d1379b89a95bb6dd2d2e349991b4fb91b33b","bytes":147,"sha256":"a57ed6b043aa1cc480e39f55dab8cb269a854188f2046bc506944c993e83d0a7"},"after":{"blob_sha":"8eea924ef14a472a2e6985e5f958df2a4e10144e","bytes":133,"sha256":"ee7ce845e0e790ba2dcbc2b83517d04c412485a84a9e73f1c766a61b6798303f"},"complete_before":{"blob_sha":"1f61b7b1dca83b9bcaf38003de86d28fcb11d686","bytes":6475,"sha256":"bec3b8ec254f10f9781b60e1e140624cad407b38d6ed6fb5b7c191de1e888160"},"complete_after":{"blob_sha":"c58ab277eaa171adf49136e674a756c52cb221ff","bytes":6461,"sha256":"61721efc072f0b30e372119580926e416cb05b72db4484aaec240798737ceaea"}},{"ordinal":4,"offset":713,"before":{"blob_sha":"f78eb96198882bc51ba7673f79a32940c2a67620","bytes":156,"sha256":"99cbceaf320dc96c996d96fb73aaeecc6cfb0518839124f94b63a5ceef33f82a"},"after":{"blob_sha":"3991c854392f9dffe9b54babc3ad108c915169d8","bytes":142,"sha256":"b5f9805a9cb1fbeca754790129b4f34d84dc534a25af409154b107327afa5bd5"},"complete_before":{"blob_sha":"c58ab277eaa171adf49136e674a756c52cb221ff","bytes":6461,"sha256":"61721efc072f0b30e372119580926e416cb05b72db4484aaec240798737ceaea"},"complete_after":{"blob_sha":"e48053da59a56c1cb790c733293e53fadc03fbe3","bytes":6447,"sha256":"e11443bfd0e30a049d9f6b9c10e74ea149ec170e71851b7242073453943ba41b"}},{"ordinal":5,"offset":856,"before":{"blob_sha":"995289b75e9869a70f9e8e1764865afd0a6e7e2b","bytes":137,"sha256":"84339cb8df58621f091ca42c86c030cf69ce31982f5144b21957b9582f115d90"},"after":{"blob_sha":"b53dd678d6b17f9b8840c701628d5c3b8a36ddba","bytes":124,"sha256":"a05d47ebd69f391234845317df0b70564126147c5355cb672b05f13af8a47b74"},"complete_before":{"blob_sha":"e48053da59a56c1cb790c733293e53fadc03fbe3","bytes":6447,"sha256":"e11443bfd0e30a049d9f6b9c10e74ea149ec170e71851b7242073453943ba41b"},"complete_after":{"blob_sha":"12a63561027e4131bda57a1a5f026b338331a898","bytes":6434,"sha256":"2277ca8da2ff9aea7522dc57793a4e46f89aac71a3dfc1f1154a0f4812293fff"}},{"ordinal":6,"offset":1101,"before":{"blob_sha":"e8c8bf37fe8b756a2de118593655edd6dcd653bd","bytes":113,"sha256":"701cc51da3641ae689a5b51f79223d13b6a40af46f8cb92feeaeaacf69759030"},"after":{"blob_sha":"583983647f6f0470c3a179cac4d039cbb79afa73","bytes":107,"sha256":"ca479cfa559471c0bb98fb211bde2b0e15495841992b398f3aa1e3866c58c65c"},"complete_before":{"blob_sha":"12a63561027e4131bda57a1a5f026b338331a898","bytes":6434,"sha256":"2277ca8da2ff9aea7522dc57793a4e46f89aac71a3dfc1f1154a0f4812293fff"},"complete_after":{"blob_sha":"074f975cf15e54f8063c4f03470949dc19e29fe8","bytes":6428,"sha256":"9d9b67514789fb0d7d741a94641d95e0b55c5dd331518bcd6c482c22c6896f13"}},{"ordinal":7,"offset":1209,"before":{"blob_sha":"76f538a5474c6a8daa399c806d162cb4041b1a61","bytes":172,"sha256":"092d6d194e369681f7145798af6360196a026d79f1344ae9d5a13aacc0672721"},"after":{"blob_sha":"114a410de21e04347355cd88d0f4ab049fade1f1","bytes":157,"sha256":"d3828f562dc4589f551a7b2b8723c4ce64511eef7d5a899dbc4247a4cd8fe805"},"complete_before":{"blob_sha":"074f975cf15e54f8063c4f03470949dc19e29fe8","bytes":6428,"sha256":"9d9b67514789fb0d7d741a94641d95e0b55c5dd331518bcd6c482c22c6896f13"},"complete_after":{"blob_sha":"38b38cd9775f65143be2966d9d5f920ebc2c329b","bytes":6413,"sha256":"e7a4e704eb2ada265d134e87c1db75dede75fa1fd8b490b6d50601d686d7dc26"}},{"ordinal":8,"offset":2164,"before":{"blob_sha":"03d4114c144c04625698533d00bb52c90ee0b780","bytes":150,"sha256":"780c4dd1adb30f7d14b8a726571629e66e1a093969cfe54896248834d8ec8d5d"},"after":{"blob_sha":"f39e6169bd6c628936e10fbebdaf2f049d93cad5","bytes":142,"sha256":"dfe566f8c13148841ab46772eb37500a9dace56269b133f282759ad25bcc342f"},"complete_before":{"blob_sha":"38b38cd9775f65143be2966d9d5f920ebc2c329b","bytes":6413,"sha256":"e7a4e704eb2ada265d134e87c1db75dede75fa1fd8b490b6d50601d686d7dc26"},"complete_after":{"blob_sha":"b72c1fec9b472d9c21a3b74d136b27a483769c91","bytes":6405,"sha256":"1f28bca1090bbc7c599b528d3cd8e852e856b0c823d611c3795392cc49dbfcd4"}},{"ordinal":9,"offset":2307,"before":{"blob_sha":"9a68ebe79947e6df1f87b6cc2c047908cd6c556b","bytes":191,"sha256":"9cf577a01b55e5adfccded9c3fd95b53786e77479f2ed4c4727ca65501bd6897"},"after":{"blob_sha":"41705f9c2844b104e69709ca6bb0fc07347ad4a8","bytes":176,"sha256":"1661924205827c0f96ba9a44a386e95042a208cb8279669f1fa08d37fb998cde"},"complete_before":{"blob_sha":"b72c1fec9b472d9c21a3b74d136b27a483769c91","bytes":6405,"sha256":"1f28bca1090bbc7c599b528d3cd8e852e856b0c823d611c3795392cc49dbfcd4"},"complete_after":{"blob_sha":"62bbb3b8cb76284f3367849d5afc0baeab249e07","bytes":6390,"sha256":"1f61743fb38f188009e7af958d1bfca5a05cd127e749ca1cd705be9b6aba426e"}},{"ordinal":10,"offset":2747,"before":{"blob_sha":"03c3fd3bc81886fa4b85e1b464bad412c27e3984","bytes":53,"sha256":"5609edeeda80e123f60ae9478805141f4b2cda33b4964f262162236b43c759e5"},"after":{"blob_sha":"85ff074bf271b66aeb9d2c69e3a04a1a6c5b3707","bytes":53,"sha256":"b0fb7650e00a7c7538504e581354f1bce0572d32219bbd2b70282b4b66ca81e5"},"complete_before":{"blob_sha":"62bbb3b8cb76284f3367849d5afc0baeab249e07","bytes":6390,"sha256":"1f61743fb38f188009e7af958d1bfca5a05cd127e749ca1cd705be9b6aba426e"},"complete_after":{"blob_sha":"9294e205692ab81c09d6c7ed2e7ddbc7b7ecdf15","bytes":6390,"sha256":"de28805bdd7f1dbdb7bda75bdebb0cbf3eaf628c1d746c51f313aff60e1067fc"}},{"ordinal":11,"offset":2977,"before":{"blob_sha":"e01d12b1c112927c09eba3bd6b812ffd14042f83","bytes":160,"sha256":"acf2fe480fce2f50fa33a8305a56a1a2484e651582e8649b6c38cfc012e47fb8"},"after":{"blob_sha":"bb1e54cdea2b015e8c5ea881a16232cabbe377b9","bytes":152,"sha256":"d605be59a4076b20369ed9c58f481001c757060d4ce4835ea252771a0e59ed36"},"complete_before":{"blob_sha":"9294e205692ab81c09d6c7ed2e7ddbc7b7ecdf15","bytes":6390,"sha256":"de28805bdd7f1dbdb7bda75bdebb0cbf3eaf628c1d746c51f313aff60e1067fc"},"complete_after":{"blob_sha":"09baac74ea471feee8fdb0a828736ebe4be4072b","bytes":6382,"sha256":"dca464b3205767153c039ea09c19f6b8453cb5323c84c6f2234359b3bcc0af74"}},{"ordinal":12,"offset":3130,"before":{"blob_sha":"8eea09192cd593aa47f1ac797b32b1007f6613cb","bytes":219,"sha256":"61de31acac744074bcddd59babc040a5812c5efa3dca132c43b925874e0f1894"},"after":{"blob_sha":"a518abcff8bfd2beb1d39ecdcf31d6e3ce6a7545","bytes":203,"sha256":"98e65446c76c97360f03e88ef70f93d57d2f6c4c0925bcc047f8e45a5d45a370"},"complete_before":{"blob_sha":"09baac74ea471feee8fdb0a828736ebe4be4072b","bytes":6382,"sha256":"dca464b3205767153c039ea09c19f6b8453cb5323c84c6f2234359b3bcc0af74"},"complete_after":{"blob_sha":"1acf9fb3176003aa743141c35a1a631a47664d83","bytes":6366,"sha256":"45d170259bc43e6320eae07073a9725e6ba9b47c126f1b5d2a4399e3fe826e8c"}},{"ordinal":13,"offset":3513,"before":{"blob_sha":"30b27a7b9add5b3bfc22ee38e4cba29b2b950bc0","bytes":334,"sha256":"48c48ca8bd914323503006ba54f5e2f0665a11f0d9c5981838b3ece3fbdd5c0d"},"after":{"blob_sha":"fca0290360119168400391ffcd89f3c61434f227","bytes":316,"sha256":"1f17efff7db10b045a2d2080e47fe73be8320ee90dc387c10afabbed6232280c"},"complete_before":{"blob_sha":"1acf9fb3176003aa743141c35a1a631a47664d83","bytes":6366,"sha256":"45d170259bc43e6320eae07073a9725e6ba9b47c126f1b5d2a4399e3fe826e8c"},"complete_after":{"blob_sha":"1fc4b34944936b911157a4bf1693c9c78c27532d","bytes":6348,"sha256":"0fe5672d672d6c35f26b1975a6f24e731a646df99c28ed86806ab3d017807eb1"}},{"ordinal":14,"offset":3830,"before":{"blob_sha":"8e29935ec754c3f2e5750cb38675f6a42dc39960","bytes":232,"sha256":"90d59d5f9dff11ccc8cc5c04dadb1c2dd8097d7b402137d186b54e296288ddaa"},"after":{"blob_sha":"cf27a80b0235581d52b28c58eeb6161d73628901","bytes":215,"sha256":"412c28937f6b7e829361b5572fa7639b1ab16320b7efa637e5547f6ed41513f7"},"complete_before":{"blob_sha":"1fc4b34944936b911157a4bf1693c9c78c27532d","bytes":6348,"sha256":"0fe5672d672d6c35f26b1975a6f24e731a646df99c28ed86806ab3d017807eb1"},"complete_after":{"blob_sha":"7d400f2874c7436265ff63bb5d286da03f1f5062","bytes":6331,"sha256":"8c6d945061bbb5b4ce223d8dbecd54aae9cf50b0b3a70d4fbb326a45cf7b3ea2"}},{"ordinal":15,"offset":4195,"before":{"blob_sha":"846780bb0d8ea6aa7a703f8fc1af76b94fdd3726","bytes":192,"sha256":"3f73016cf389b58d83a32ef010d1aca00fa669396fdd51d39c80d7a35a04dab7"},"after":{"blob_sha":"624f9c3a6963a7b4e3d9c1d3b760ae9bb9d28ba7","bytes":182,"sha256":"aec80a1e51729f58fd30413320f69e6ffe8ab934a4ffd89b909e11b82011b660"},"complete_before":{"blob_sha":"7d400f2874c7436265ff63bb5d286da03f1f5062","bytes":6331,"sha256":"8c6d945061bbb5b4ce223d8dbecd54aae9cf50b0b3a70d4fbb326a45cf7b3ea2"},"complete_after":{"blob_sha":"64923edab969cc0d9ab4b0d4a5644fab35b000c3","bytes":6321,"sha256":"9a74e660c3911f3bf97879ed5abdd47d7221a7ce59e9a775ba951e7c09776b4d"}},{"ordinal":16,"offset":4378,"before":{"blob_sha":"aa37f926c28cbab7fe94b5e22c0cedde9edb232e","bytes":232,"sha256":"ca3243116270dfd15984e74f0af297fc2f3ef4c5e5d14818deaddd4b8ea9df4e"},"after":{"blob_sha":"332fa3347434ad1babb627e752c0adeacc9d9e7e","bytes":215,"sha256":"064f534b9eadff0e172157ad3c0af961ad77f2c2d98063393799fdba56db2417"},"complete_before":{"blob_sha":"64923edab969cc0d9ab4b0d4a5644fab35b000c3","bytes":6321,"sha256":"9a74e660c3911f3bf97879ed5abdd47d7221a7ce59e9a775ba951e7c09776b4d"},"complete_after":{"blob_sha":"b170e83959dd0178ae4ae5b5ca989ad0d2ac4340","bytes":6304,"sha256":"0a80c08b95636558b1a15d76a89679f53029e3d6eff44669bfb0c21926146cac"}},{"ordinal":17,"offset":5328,"before":{"blob_sha":"ee0ec6590b9a075f3b039cee5ab6af78d3f48ecd","bytes":79,"sha256":"0cc68951ec51db16501f15521f5132c44cded43db4b4ab78c53407acb3d2bbe5"},"after":{"blob_sha":"060464c485c0cd2f9a981cdef088fd032aca2905","bytes":79,"sha256":"8ca74aaf4d82b80c33551069bc4ebd88f99d928c65a7205a9d7a9fc5bbf95214"},"complete_before":{"blob_sha":"b170e83959dd0178ae4ae5b5ca989ad0d2ac4340","bytes":6304,"sha256":"0a80c08b95636558b1a15d76a89679f53029e3d6eff44669bfb0c21926146cac"},"complete_after":{"blob_sha":"6cee600f8df530a654522b9ef56fc565b05732e3","bytes":6304,"sha256":"b82cc24daece0351ddff46f8c5cae37342f4f26a1cc53cc4121b5b09a4c27af9"}},{"ordinal":18,"offset":5609,"before":{"blob_sha":"593b1bc7e7d427701cef2ae651944267b0d9286c","bytes":146,"sha256":"6989df2da29e1606063ff877587e2f6ebeae489d84f1413abeabf94fb70546e0"},"after":{"blob_sha":"f5caba870029f3afab742684e4ca1c4907f0e919","bytes":136,"sha256":"bfd8bc4dfc9ee7f17fa887b16783e0c6619b1f624e53c7560f39852ed8cc0edb"},"complete_before":{"blob_sha":"6cee600f8df530a654522b9ef56fc565b05732e3","bytes":6304,"sha256":"b82cc24daece0351ddff46f8c5cae37342f4f26a1cc53cc4121b5b09a4c27af9"},"complete_after":{"blob_sha":"350bcbd2c6e566a5cc33d3cf57b1b8dfb9a91893","bytes":6294,"sha256":"005214a7af758414706c066ddba57a0e88800d0423e29e74b0a6bab56246d84b"}},{"ordinal":19,"offset":5746,"before":{"blob_sha":"be9d17df2364cb48ffe7c2a8ac8f6fdcf3b8dd10","bytes":89,"sha256":"84ff4364c5ca1f19cece98f02e217367aa88792906686169adaefc04342e79c0"},"after":{"blob_sha":"1781b5df2a65ba7ccf85b0ca0f6308c22429457c","bytes":71,"sha256":"a3539d61d0202b12f9c0701f928a187ff5dc94832f1afa3c9deb462932c3599f"},"complete_before":{"blob_sha":"350bcbd2c6e566a5cc33d3cf57b1b8dfb9a91893","bytes":6294,"sha256":"005214a7af758414706c066ddba57a0e88800d0423e29e74b0a6bab56246d84b"},"complete_after":{"blob_sha":"09a5eff2ee4ec77a93b6edd7215ba3322b9ff0cc","bytes":6276,"sha256":"52c951083153d0adbc22c85a06ab7c253c613286918f0c09a558360fc05d2544"}},{"ordinal":20,"offset":5892,"before":{"blob_sha":"fcea67ebf367b4827e3b4a560f088db5f579a154","bytes":69,"sha256":"d10e6d3df69227d23eca0033b6ddeebf1441c5e769c06be31f5314aabcdd7215"},"after":{"blob_sha":"49709a9f57b72e5ad83c9a3acf0aead6e30d2841","bytes":69,"sha256":"a956e924fbf56add82091366000a5d03209eff207118e6994723f86c6298217f"},"complete_before":{"blob_sha":"09a5eff2ee4ec77a93b6edd7215ba3322b9ff0cc","bytes":6276,"sha256":"52c951083153d0adbc22c85a06ab7c253c613286918f0c09a558360fc05d2544"},"complete_after":{"blob_sha":"609d35efc97c92e4d596181367b079a79410e8b5","bytes":6276,"sha256":"5d20ea8952a4b3a59c2207266950684c7caf581b55ebf06821a10a53068536bb"}}],"exact_edits":21,"whole_forward":true,"whole_inverse":true},{"name":"mse_f64_v1_backward","before":{"blob_sha":"0c2420882287f7db085bb3afc84d2791dad2bd18","bytes":6641,"sha256":"b1fc8272db36f28d8d5bdbf05c21fa8aa907a738f88a976c541238875259c34d"},"after":{"blob_sha":"ac33fd49affaeeec68d0cf164c7cab9c97dc82c3","bytes":6635,"sha256":"f2efb8e42627fc4242371e73c30dfaf7ac51d3bce1cb247b858bbf000299784c"},"before_ABI":{"parameters":["mutbuf","u64","u64","u64"],"results":["u64"],"effects":["read","trap","write"]},"ABI":{"parameters":["mutbuf","u64","u64","u64"],"results":["u64"],"effects":["read","trap","write"]},"normalized_ABI":{"parameters":["mutbuf","u64","u64","u64"],"results":["u64"],"effects":["read","trap","write"]},"complete_edits":[{"ordinal":0,"offset":5325,"before":{"blob_sha":"1973945862bdd7ca1bb2ab1332f2ac2389cf64aa","bytes":131,"sha256":"e4580a79b257493221757b91f813232853d7b16aeab3c3ee8bf6daf50bbcdcff"},"after":{"blob_sha":"ec9b22e302bdbc6c1c8801d63ea540ad5d55fd16","bytes":125,"sha256":"64f6b05688aaec13640fa80e6f5f53d32a59154d7f446481dea716120630dd9b"},"complete_before":{"blob_sha":"0c2420882287f7db085bb3afc84d2791dad2bd18","bytes":6641,"sha256":"b1fc8272db36f28d8d5bdbf05c21fa8aa907a738f88a976c541238875259c34d"},"complete_after":{"blob_sha":"ac33fd49affaeeec68d0cf164c7cab9c97dc82c3","bytes":6635,"sha256":"f2efb8e42627fc4242371e73c30dfaf7ac51d3bce1cb247b858bbf000299784c"}}],"exact_edits":1,"whole_forward":true,"whole_inverse":true}]''')
REPLACEMENTS = ["mse_f64_v1_run","mse_f64_v1_backward"]
ADDITIONS = []
PARENT_CONTRACT = BINDING["parent_contract"]
PARENT_CHECKER = BINDING["parent_checker"]
PARENT_INTERFACE = BINDING["parent_interface"]
PARENT_SOURCE = BINDING["parent_source"]
COMPONENT = BINDING["component"]
CANDIDATE = BINDING["candidate"]
PROOF_SCHEMA = "heptatorch.mse3997.single-mutbuf-complete-parent-inverse.v1"
HEADER = b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
FIELDS = ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink")

def need(value, message):
    if not value:
        raise ValueError(message)

def identity(raw):
    need(type(raw) is bytes, "whole immutable byte string")
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def full_identity(raw):
    result = identity(raw)
    return dict(blob_sha=hashlib.sha1(
        b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest(), **result)

def unique(items):
    value = {}
    for key, item in items:
        need(key not in value, "duplicate JSON key: " + key)
        value[key] = item
    return value

def decode(raw):
    need(type(raw) is bytes, "complete JSON bytes")
    return json.loads(raw.decode("utf-8"), object_pairs_hook=unique,
                      parse_constant=lambda value: (_ for _ in ()).throw(
                          ValueError("nonfinite JSON literal: " + value)))

def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, ensure_ascii=True,
                       allow_nan=False) + "\n").encode("ascii")

def pin_identity(pin):
    need(type(pin) is dict
         and type(pin.get("bytes")) is int and pin["bytes"] >= 0
         and type(pin.get("blob_sha")) is str
         and re.fullmatch("[0-9a-f]{40}", pin["blob_sha"]) is not None
         and type(pin.get("sha256")) is str
         and re.fullmatch("[0-9a-f]{64}", pin["sha256"]) is not None,
         "complete content-addressed identity")
    return {key:pin[key] for key in ("blob_sha","bytes","sha256")}

def path_pin(pin):
    selected = pin_identity(pin)
    name = pin.get("path")
    need(type(name) is str and name != "" and "\\" not in name
         and not name.startswith("/") and PurePosixPath(name).as_posix() == name
         and all(part not in ("", ".", "..") for part in name.split("/")),
         "canonical repository-relative immutable source path")
    return dict(path=name, **selected)

def whole(raw, pin, label):
    need(full_identity(raw) == pin_identity(pin), "whole identity: " + label)
    return raw

def ascii_body(value, label):
    need(type(value) is str, "complete literal body: " + label)
    return value.encode("ascii")

def abi(signature):
    return dict(parameters=[item.decode("ascii") for item in signature[0]],
                results=[item.decode("ascii") for item in signature[1]],
                effects=[item.decode("ascii") for item in signature[2]])

def declared_abi(value):
    need(type(value) is dict and set(value) == {"parameters","results","effects"}
         and all(type(value[k]) is list and all(type(t) is str for t in value[k])
                 for k in ("parameters","results","effects"))
         and len(value["parameters"]) <= 16 and len(value["results"]) <= 3
         and len(value["effects"]) == len(set(value["effects"])),
         "full typed ABI with unique effects")
    return dict(parameters=value["parameters"], results=value["results"],
                effects=sorted(value["effects"]))

def exact_edits(before, after, edits, label):
    need(type(before) is bytes and type(after) is bytes
         and type(edits) is list and len(edits) > 0, "whole ordered edit sequence")
    value, rows, coordinates = before, [], []
    for ordinal, edit in enumerate(edits):
        need(type(edit) is dict and set(edit) == {"before","after"},
             "exact authored complete-line edit fields: " + label)
        old = ascii_body(edit["before"], label + "/old")
        new = ascii_body(edit["after"], label + "/new")
        need(old and new and value.count(old) == 1, "one complete literal occurrence: " + label)
        at = value.index(old)
        before_identity = full_identity(value)
        value = value[:at] + new + value[at+len(old):]
        coordinates.append((at,old,new))
        rows.append(dict(ordinal=ordinal,offset=at,before=full_identity(old),
            after=full_identity(new),complete_before=before_identity,
            complete_after=full_identity(value)))
    need(value == after, "whole literal forward result: " + label)
    for at,old,new in reversed(coordinates):
        need(value[at:at+len(new)] == new, "exact reverse coordinate: " + label)
        value = value[:at] + old + value[at+len(new):]
    need(value == before, "complete literal inverse result: " + label)
    return rows

def validate_binding(binding):
    need(binding == BINDING, "entire exact loan successor to immutable3997 binding")
    return binding

def component_abi(value):
    need(type(value) is dict and set(value) == {"parameters","results","effects","entry"}
         and value["entry"] == "start" and type(value["parameters"]) is list
         and all(type(p) is dict and set(p) == {"name","type"}
                 and type(p["name"]) is str and type(p["type"]) is str
                 for p in value["parameters"])
         and len({p["name"] for p in value["parameters"]}) == len(value["parameters"]),
         "complete authored ABI with exact parameter names and entry")
    return declared_abi(dict(parameters=[p["type"] for p in value["parameters"]],
        results=value["results"],effects=value["effects"]))

def check_private_abi(name, before, after):
    a,b = declared_abi(before),declared_abi(after)
    need(name in REPLACEMENTS, "only the two fixed replacement ABI comparisons")
    if name == "mse_f64_v1_run":
        need(a == dict(parameters=["mutbuf","mutbuf"]+["u64"]*7,
                       results=["u64"],effects=["read","trap","write"])
             and b == dict(parameters=["mutbuf"]+["u64"]*7,
                           results=a["results"],effects=a["effects"]),
             "only the redundant second private mutbuf formal is removed")
    else:
        need(a == b == dict(parameters=["mutbuf"]+["u64"]*3,
                            results=["u64"],effects=["read","trap","write"]),
             "complete public backward ABI remains unchanged")
    return True

def describe_component(component, candidate_raw, builder):
    need(component["schema"] == "heptatorch.mse3997.single-mutbuf-function-component.v1"
         and component["status"] == "SOURCE_COMPONENT_SINGLE_MUTBUF_ALL_CALLERS_BOUND_GRAPH_AND_NATIVE_PENDING"
         and component["source_only"] is True
         and component["parent_source_contract"] == pin_identity(PARENT_CONTRACT)
         and component["private_function"] == "mse_f64_v1_run"
         and [r["name"] for r in component["replacements"]] == REPLACEMENTS
         and component["additions"] == [] and component["moves"] == []
         and component["all_image_caller_count"] == 1
         and component["all_image_callers_use_identical_mutable_SSA"] is True
         and component["qualification"]["SOURCE_component_only"] is True
         and component["qualification"]["native_executed"] is False
         and component["qualification"]["CPython_executed"] is False,
         "exact two-body SOURCE component with the one shared mutable caller")
    whole(candidate_raw,CANDIDATE,"complete two-body component corpus")
    ordered = [ascii_body(r["complete_after"],r["name"]) for r in component["replacements"]]
    need(b"\n".join(ordered) == candidate_raw, "exact complete two-body corpus")
    before,after,rows = {},{},[]
    for row in component["replacements"]:
        name = row["name"]
        a,b = ascii_body(row["complete_before"],name),ascii_body(row["complete_after"],name)
        whole(a,row["before_identity"],name+"/before")
        whole(b,row["after_identity"],name+"/after")
        edits = exact_edits(a,b,row["edits"],name)
        ap,bp = builder.parse_source(HEADER+a),builder.parse_source(HEADER+b)
        aa,ba = abi(ap["signatures"][name]),abi(bp["signatures"][name])
        need(list(ap["definitions"]) == list(bp["definitions"]) == [name]
             and aa == component_abi(row["before_ABI"])
             and ba == component_abi(row["after_ABI"])
             and row["ABI"] == dict(before=row["before_ABI"],after=row["after_ABI"])
             and row["whole_inverse_equal"] is True,
             "complete actual before and after signatures bind authored ABIs")
        check_private_abi(name,aa,ba)
        before[name],after[name] = a,b
        rows.append(dict(name=name,before=full_identity(a),after=full_identity(b),
            before_ABI=aa,ABI=ba,normalized_ABI=ba,complete_edits=edits,
            exact_edits=len(edits),whole_forward=True,whole_inverse=True))
    need(rows == EXPECTED_FUNCTIONS and sum(r["exact_edits"] for r in rows) == 22,
         "both complete bodies and all22 literal edits, with exact ABI exception")
    return dict(before=before,after=after,complete_functions=rows)

def load_parent(binding, bind, source_module):
    validate_binding(binding)
    raw = whole(bind(PARENT_CONTRACT),PARENT_CONTRACT,"immutable3997 source contract")
    parent = decode(raw)
    original = source_module(PARENT_CHECKER,"loan_unchanged3997_source_checker")
    original.validate_contract(parent)
    need(parent["complete_source_identity"] == PARENT_SOURCE
         and parent["source_interface"] == PARENT_INTERFACE
         and parent["complete_units"] == BINDING["parent_units"],
         "whole original3997 source, interface and physical units")
    builder = source_module(parent["original_builder"],"loan_original_builder")
    storage = original.decode(bind(parent["complete_plan_manifest"]))
    plan_raw = original.read_saved_parts(storage,parent["complete_plan_identity"],7,
                                        parent["complete_plan_logical_path"],bind)
    plan = original.decode(plan_raw)
    unit_by_path = {p["path"]:p for p in parent["complete_units"]}
    raws = {}
    def parent_bind(pin):
        value = bind(pin)
        if pin.get("path") in unit_by_path:
            fixed = unit_by_path[pin["path"]]
            need(path_pin(pin) == path_pin(fixed),"exact parent physical unit identity")
            raws[fixed["name"]] = value
        return value
    aggregate,reconstruction = original.reconstruct_current_aggregate(
        parent,plan,builder,parent_bind)
    whole(aggregate,PARENT_SOURCE,"whole original3997 reconstructed aggregate")
    need(len(raws) == 64,"all64 original physical units read")
    units = [(p,whole(raws[p["name"]],p,p["name"]),
              builder.parse_source(raws[p["name"]],unit=True))
             for p in parent["complete_units"]]
    return dict(contract=parent,checker=original,builder=builder,plan=plan,
        plan_raw=plan_raw,plan_storage=storage,raw=aggregate,
        parsed=builder.parse_source(aggregate),units=units,reconstruction=reconstruction)

def unit_table(pins, units, builder, label):
    need(type(units) is list and len(units) == len(pins) == 64,
         "complete unit input sequence: " + label)
    result, homes, bodies = {}, {}, {}
    for pin, item in zip(pins, units):
        entry, raw, _ = item
        name = pin["name"]
        need(entry["name"] == name, "exact physical unit order: " + label)
        whole(raw, pin, label + "/" + name)
        parsed = builder.parse_source(raw, unit=True)
        need(name not in result, "duplicate unit: " + label)
        if name in builder.SUPPORT:
            need(hashlib.sha256(raw).hexdigest() == builder.SUPPORT[name],
                 "original complete support body: " + name)
        else:
            need(set(parsed["exports"]) == set(parsed["definitions"]),
                 "every core function remains exported: " + name)
            for function, body in parsed["definitions"].items():
                need(function not in homes, "one complete core definition: " + function)
                homes[function], bodies[function] = name, body
        suffix = b"".join(parsed["definitions"].values())
        need(suffix and raw.endswith(suffix), "complete unit envelope followed by all bodies")
        prefix = raw[:-len(suffix)]
        result[name] = dict(pin=pin, raw=raw, parsed=parsed, prefix=prefix)
    return result, homes, bodies

def complete_inverse(binding, parent_context, component_raw, candidate_raw,
                     current_raw, current_plan_raw, current_units):
    validate_binding(binding)
    component = decode(whole(component_raw,COMPONENT,"complete function component"))
    builder = parent_context["builder"]
    details = describe_component(component,candidate_raw,builder)
    whole(current_raw,binding["current_source"],"whole3997 aggregate")
    whole(current_plan_raw,binding["current_plan"],"whole3997 plan")
    plan,current = decode(current_plan_raw),builder.parse_source(current_raw)
    parent,prior = parent_context["contract"],parent_context["parsed"]
    parent_raw = whole(parent_context["raw"],PARENT_SOURCE,"whole original3997 aggregate")
    old_units,old_homes,old_bodies = unit_table(
        parent["complete_units"],parent_context["units"],builder,"parent")
    new_units,new_homes,new_bodies = unit_table(
        binding["current_units"],current_units,builder,"current")
    before,after = details["before"],details["after"]
    old_order,new_order = list(prior["definitions"]),list(current["definitions"])
    need(len(old_order) == len(set(old_order)) == 3997
         and len(new_order) == len(set(new_order)) == 3997
         and set(old_order).isdisjoint(ADDITIONS)
         and set(new_order) == set(old_order)|set(ADDITIONS)
         and old_bodies == prior["definitions"] and new_bodies == current["definitions"]
         and old_order == parent_context["plan"]["whole_current_aggregate_definition_order"]
         and new_order == plan["whole_current_aggregate_definition_order"]
         and old_homes == parent_context["plan"]["placements"]
         and new_homes == plan["placements"],"complete aggregate/plan/unit population")
    changed = []
    for name in old_order:
        need(current["definitions"][name] == after.get(name,prior["definitions"][name])
             and new_homes[name] == old_homes[name],
             "every original complete body/ABI/home except exact replacements")
        if name in REPLACEMENTS:
            check_private_abi(name,abi(prior["signatures"][name]),abi(current["signatures"][name]))
        else:
            need(current["signatures"][name] == prior["signatures"][name],
                 "every other complete original ABI is unchanged")
        if current["definitions"][name] != prior["definitions"][name]:
            changed.append(name)
    need(set(changed) == set(REPLACEMENTS),"exact two original body replacements")
    for row in component["replacements"]:
        name,unit = row["name"],row["unit_name"]
        span = dict(start=row["offset"],end_exclusive=row["end"])
        need(prior["definitions"][name] == before[name]
             and old_homes[name] == new_homes[name] == unit
             and path_pin(row["source_unit"]) == path_pin(old_units[unit]["pin"])
             and type(span["start"]) is int and type(span["end_exclusive"]) is int
             and 0 <= span["start"] < span["end_exclusive"] <= len(old_units[unit]["raw"])
             and old_units[unit]["raw"][span["start"]:span["end_exclusive"]] == before[name],
             "full original provider, exact byte range and unchanged replacement home")
    for row in component["additions"]:
        name = row["name"]
        need(current["definitions"][name] == after[name]
             and new_homes[name] == row["placement"]
             and abi(current["signatures"][name]) == declared_abi(row["ABI"]),
             "whole added body and typed ABI at its declared actual provider")
    restored = {name:before.get(name,current["definitions"][name]) for name in old_order}
    reversed_raw = HEADER+b"".join(restored[name] for name in old_order)
    need(reversed_raw == parent_raw and full_identity(reversed_raw) == PARENT_SOURCE,
         "complete exact inverse to original3997 aggregate")
    forward = dict(restored); forward.update(after)
    need(HEADER+b"".join(forward[name] for name in new_order) == current_raw,
         "complete aggregate forward result")
    unit_rows = []
    for pin in parent["complete_units"]:
        name = pin["name"]
        a,b = old_units[name],new_units[name]
        if name in builder.SUPPORT:
            need(a["raw"] == b["raw"],"all original private support and Owner bytes")
            reverse_unit,forward_unit = a["raw"],b["raw"]
        else:
            reverse_unit = a["prefix"]+b"".join(restored[n] for n in a["parsed"]["definitions"])
            forward_unit = b["prefix"]+b"".join(forward[n] for n in b["parsed"]["definitions"])
        need(reverse_unit == a["raw"] and forward_unit == b["raw"],
             "whole unit envelope/definition-order forward and inverse")
        unit_rows.append(dict(name=name,before=full_identity(a["raw"]),after=full_identity(b["raw"]),
            before_envelope=full_identity(a["prefix"]),after_envelope=full_identity(b["prefix"]),
            before_definition_order=list(a["parsed"]["definitions"]),
            after_definition_order=list(b["parsed"]["definitions"]),
            whole_forward=True,whole_inverse=True))
    need(sum(r["before"] == r["after"] for r in unit_rows) == 63,
         "one changed and63 complete unchanged units")
    def target_population(table):
        declarations,callers = [],[]
        for name,unit in table.items():
            parsed = unit["parsed"]
            if "mse_f64_v1_run" in parsed["imports"]:
                declarations.append(name)
            for caller,body in parsed["definitions"].items():
                calls = builder.CALL.findall(body)
                if b"mse_f64_v1_run" in calls:
                    callers.append((name,caller,calls.count(b"mse_f64_v1_run")))
        need(declarations == [] and callers == [
            ("main_callforward_3908_v1_49","mse_f64_v1_backward",1)],
            "all64 original and successor units have zero imported private ABIs and one actual caller")
    target_population(old_units); target_population(new_units)
    return dict(schema=PROOF_SCHEMA,component=COMPONENT,candidate=CANDIDATE,
        parent_contract=PARENT_CONTRACT,parent_checker=PARENT_CHECKER,
        parent_interface=PARENT_INTERFACE,parent_source=PARENT_SOURCE,
        current_source=full_identity(current_raw),current_plan=full_identity(current_plan_raw),
        complete_functions=details["complete_functions"],complete_unit_inverses=unit_rows,
        exact_edits=22,unchanged_original_functions=3995,replaced_original_functions=2,
        new_functions=0,old_function_moves=0,complete_moves=[],
        whole_parent_inverse=True,whole_forward=True,original_parent_executed=False,
        current_native_qualification="HOLD",actual_native=False,actual_Torch=False)

def validate_inverse_proof(value, binding):
    validate_binding(binding)
    need(value["schema"] == PROOF_SCHEMA and value["component"] == COMPONENT
         and value["candidate"] == CANDIDATE and value["parent_contract"] == PARENT_CONTRACT
         and value["parent_checker"] == PARENT_CHECKER and value["parent_interface"] == PARENT_INTERFACE
         and value["parent_source"] == PARENT_SOURCE
         and value["current_source"] == binding["current_source"]
         and value["current_plan"] == binding["current_plan"]
         and value["complete_functions"] == EXPECTED_FUNCTIONS
         and value["exact_edits"] == 22 and value["unchanged_original_functions"] == 3995
         and value["replaced_original_functions"] == 2 and value["new_functions"] == 0
         and value["old_function_moves"] == 0 and value["complete_moves"] == []
         and value["whole_parent_inverse"] is True and value["whole_forward"] is True
         and value["original_parent_executed"] is False
         and value["current_native_qualification"] == "HOLD"
         and value["actual_native"] is False and value["actual_Torch"] is False,
         "entire new inverse proof, never actual qualification")
    rows = value["complete_unit_inverses"]
    need(len(rows) == 64 and sum(r["before"] == r["after"] for r in rows) == 63,
         "complete64 inverse with exactly63 whole unchanged units")
    for row,old,new in zip(rows,binding["parent_units"],binding["current_units"]):
        need(row["name"] == old["name"] == new["name"]
             and row["before"] == pin_identity(old) and row["after"] == pin_identity(new)
             and row["whole_forward"] is True and row["whole_inverse"] is True
             and len(row["before_definition_order"]) == len(set(row["before_definition_order"]))
             and len(row["after_definition_order"]) == len(set(row["after_definition_order"])),
             "each whole before/after unit and exact definition inventory")
        pin_identity(row["before_envelope"]); pin_identity(row["after_envelope"])
    return True

def stable_report(path):
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and not path.is_symlink(),
         "whole original parent regular report")
    with path.open("rb") as stream:
        opened = os.fstat(stream.fileno())
        need(all(getattr(before,k) == getattr(opened,k) for k in FIELDS),
             "original parent report open identity")
        raw = stream.read()
        after = os.fstat(stream.fileno())
    final = path.lstat()
    need(len(raw) == before.st_size
         and all(getattr(before,k) == getattr(after,k) == getattr(final,k) for k in FIELDS),
         "complete original parent report through EOF")
    return raw

def execute_parent(binding, parent_context, inverse, output, bind, relative, attempt):
    validate_inverse_proof(inverse,binding)
    need(type(attempt) is dict and not attempt,"one complete parent execution capture")
    original,parent = parent_context["checker"],parent_context["contract"]
    whole(parent_context["raw"],PARENT_SOURCE,"inverse parent before original call")
    whole(bind(PARENT_CHECKER),PARENT_CHECKER,"whole unchanged executed3997 checker")
    whole(bind(PARENT_CONTRACT),PARENT_CONTRACT,"whole unchanged executed3997 contract")
    directory = output/"complete-parent3997-source"
    directory.mkdir(parents=True,exist_ok=False)
    attempt.update(status="ENTERED_ONCE",original_checker=PARENT_CHECKER,
        executed_checker=PARENT_CHECKER,exact_parent_inverse_completed=True,
        actual_native=False,actual_Torch=False)
    try:
        returned = original.run(directory)
    except BaseException as primary:
        attempt["status"] = "ORIGINAL_PARENT_RAISED"
        attempt["original_exception"] = dict(module=type(primary).__module__,
            name=type(primary).__qualname__,representation=repr(primary),
            complete_traceback=traceback.format_exc())
        try:
            raw = stable_report(directory/"source-report.json")
            attempt["complete_original_failure_report_utf8"] = raw.decode("utf-8")
            attempt["complete_original_failure_report_identity"] = full_identity(raw)
        except BaseException as secondary:
            attempt["report_capture_secondary"] = dict(module=type(secondary).__module__,
                name=type(secondary).__qualname__,representation=repr(secondary),
                complete_traceback=traceback.format_exc())
        raise
    attempt["complete_original_return"] = returned
    raw = stable_report(directory/"source-report.json")
    attempt["complete_report_identity"],attempt["complete_report_git_identity"] = identity(raw),full_identity(raw)
    try:
        report = original.decode(raw)
    except BaseException:
        attempt["complete_unparsed_original_report_hex"] = raw.hex()
        raise
    attempt["complete_report"] = report
    if original.encode(report) != raw:
        attempt["complete_noncanonical_original_report_utf8"] = raw.decode("utf-8")
    need(returned is None and original.encode(report) == raw,
         "None return and complete saved report captured before validation")
    original.validate_complete_source_report(report,parent,bind)
    for name,row in report["complete_inputs"].items():
        actual = bind(dict(path=name,**row["identity"]))
        need(identity(actual) == row["identity"]
             and {k:getattr(relative(name).lstat(),k) for k in FIELDS} == row["physical"],
             "whole parent and every ancestor input remains physically unchanged")
    attempt.update(status="PASS_UNCHANGED3997_SOURCE_WITH_ALL_ANCESTORS",
        parent_contract=PARENT_CONTRACT,parent_source=PARENT_SOURCE,
        relative_output="complete-parent3997-source/source-report.json",
        exact_parent_inverse_completed_before_original_call=True,
        original_checker_bytes_unchanged=True,
        actual_current_compiler=False,actual_current_linker=False,
        actual_current_native=False,actual_current_Torch=False,
        current_native_image=None,old_image_qualification_transferred=False)
    return attempt

def validate_current_source_report(value, binding, original, parent, bind):
    validate_inverse_proof(value["complete_immediate_component_inverse"],binding)
    need(value["schema"] == "heptatorch.mse3997.single-mutbuf-actual-python-source.v1"
         and value["status"] == "PASS_COMPLETE_MSE_SINGLE_MUTBUF_SOURCE_ONLY"
         and value["source"] == {k:binding["current_source"][k] for k in ("bytes","sha256")}
         and value["source_interface"] == binding["current_interface"],
         "one exact3997 SOURCE report")
    prior = value["complete_parent3997_source"]
    original.validate_complete_source_report(prior["complete_report"],parent,bind)
    raw = original.encode(prior["complete_report"])
    need(identity(raw) == prior["complete_report_identity"]
         and full_identity(raw) == prior["complete_report_git_identity"]
         and prior["original_checker"] == prior["executed_checker"] == PARENT_CHECKER
         and prior["parent_contract"] == PARENT_CONTRACT and prior["parent_source"] == PARENT_SOURCE
         and prior["relative_output"] == "complete-parent3997-source/source-report.json"
         and prior["status"] == "PASS_UNCHANGED3997_SOURCE_WITH_ALL_ANCESTORS"
         and prior["complete_original_return"] is None
         and prior["exact_parent_inverse_completed"] is True
         and prior["exact_parent_inverse_completed_before_original_call"] is True
         and prior["original_checker_bytes_unchanged"] is True
         and all(prior[k] is False for k in ("actual_native","actual_Torch",
             "actual_current_compiler","actual_current_linker","actual_current_native",
             "actual_current_Torch","old_image_qualification_transferred"))
         and prior["current_native_image"] is None,
         "whole unchanged3997 report and all prior3991/3963/3960/3940 execution retained")
    need(value["actual_CPython_SOURCE"] is True
         and all(value[k] is False for k in ("actual_compiler","actual_linker",
             "actual_native","actual_Torch","actual_qualification_inherited"))
         and value["native_image"] is None and value["actual_native_qualification"] == "HOLD"
         and value["complete_inputs_after"] == value["complete_inputs"],
         "new SOURCE execution alone does not grant native or numerical qualification")

def compare_input_maps(left, right, label):
    need(type(left) is dict and type(right) is dict and set(left) == set(right),
         "same complete input population across SOURCE executions: " + label)
    for name in left:
        a, b = left[name], right[name]
        need(type(a) is dict and type(b) is dict
             and set(a) == set(b) == {"identity","physical"}
             and a["identity"] == b["identity"]
             and set(a["identity"]) == {"bytes","sha256"}
             and type(a["identity"]["bytes"]) is int and a["identity"]["bytes"] >= 0
             and type(a["identity"]["sha256"]) is str
             and re.fullmatch("[0-9a-f]{64}", a["identity"]["sha256"]) is not None
             and set(a["physical"]) == set(b["physical"]) == set(FIELDS)
             and all(type(row[k]) is int for row in (a["physical"],b["physical"]) for k in FIELDS),
             "whole input bytes and complete seven-field custody preserved: " + name)

def compare_fields(left, right, ignored, label):
    need(type(left) is dict and type(right) is dict and set(left) == set(right)
         and set(ignored) <= set(left), "whole report fields retained: " + label)
    for name in left:
        if name not in ignored:
            need(left[name] == right[name], "whole report association: " + label + "/" + name)

def compare_report_inputs(left, right, label):
    need(left["complete_inputs_after"] == left["complete_inputs"]
         and right["complete_inputs_after"] == right["complete_inputs"],
         "each complete input remains physically stable within its own run")
    for key in ("complete_inputs","complete_inputs_after"):
        compare_input_maps(left[key], right[key], label + "/" + key)

def compare_complete_source_reports(left, right, binding, original, parent, bind):
    validate_current_source_report(left,binding,original,parent,bind)
    validate_current_source_report(right,binding,original,parent,bind)
    compare_fields(left,right,
        ("complete_inputs","complete_inputs_after","complete_parent3997_source"),"new3997-loan")
    compare_report_inputs(left,right,"new3997-loan")
    a,b = left["complete_parent3997_source"],right["complete_parent3997_source"]
    compare_fields(a,b,
        ("complete_report","complete_report_identity","complete_report_git_identity"),"parent3997")
    inherited = original.compare_complete_source_reports(
        a["complete_report"],b["complete_report"],parent,bind)
    need(inherited == dict(whole_current_SOURCE_reports_compared=True,
        whole_parent3991_SOURCE_reports_compared=True,
        whole_parent3963_SOURCE_reports_compared=True,
        whole_parent3960_and3940_SOURCE_reports_compared=True,
        excluded_only_per_run_physical_fields_and_derived_report_identities=True,
        all_source_identities_and_predicates_preserved=True,
        current_native_qualification="HOLD",old_image_qualification_transferred=False),
        "unchanged full3997 and all ancestor SOURCE comparisons")
    return dict(whole_current_SOURCE_reports_compared=True,
        whole_parent3997_SOURCE_reports_compared=True,
        whole_parent3991_SOURCE_reports_compared=True,
        whole_parent3963_SOURCE_reports_compared=True,
        whole_parent3960_and3940_SOURCE_reports_compared=True,
        excluded_only_per_run_physical_fields_and_derived_report_identities=True,
        all_source_identities_and_predicates_preserved=True,
        current_native_qualification="HOLD",old_image_qualification_transferred=False)

