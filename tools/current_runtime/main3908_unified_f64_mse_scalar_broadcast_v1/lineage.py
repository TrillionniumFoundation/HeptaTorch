"""Exact scalar-broadcast successor -> immutable3997 loan inverse and SOURCE execution."""
import hashlib
import json
import os
from pathlib import PurePosixPath
import re
import stat
import traceback

BINDING = json.loads(r'''{"schema":"heptatorch.mse4005.scalar-broadcast-exact-parent-binding.v1","parent_contract":{"path":"tools/current_runtime/main3908_unified_f64_mse_reduction_loan_v1/contract.json","blob_sha":"8dfea38d37240d79688d702f2770c19ea4ca8fad","bytes":108965,"sha256":"82978530f0f9c79bbc56de6c115a21e4652d0155f7f5ae3449bc8bed34832703"},"parent_checker":{"path":"tools/current_runtime/main3908_unified_f64_mse_reduction_loan_v1/check_source.py","blob_sha":"9b281ff986f92e7416e6113fbb685fc7096dd829","bytes":37355,"sha256":"ddc43476223a9b82d9cb0106ff02705a3af605b214796d507f9eaad4e40a89fe"},"parent_interface":{"path":"tools/current_runtime/main3908_unified_f64_mse_reduction_loan_v1/source-candidate-interface.json","blob_sha":"37796c233d4c62ac2fd030cb60eacdbf0b259520","bytes":292786,"sha256":"058c8e4b11611e68e9428eb592ce0b52c0960b5081de476b7983e78e5e9cb824"},"parent_source":{"blob_sha":"c1f634b2a4cd6a09ed9e121e90d87b1124686e87","bytes":13248048,"sha256":"5e08f99b2ff3d9f6d178d4aee277f7730eb490fc3a29e00c6c6ef16783d53fa2"},"parent_units":[{"blob_sha":"bd552c2a9b063d5b4f77b20571647cb2273adeb8","bytes":23515,"name":"rng03","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/rng03.hepta","sha256":"7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865"},{"blob_sha":"d70ed7c051e3b1e8cd594af82779cfb5c22a2ffb","bytes":10059,"name":"main_callforward_3908_v1_00","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_00.hepta","sha256":"c1e985157997bf755b3f062b54eece84de9ff4a77ccbbb899aa16de4f2b91994"},{"blob_sha":"dd05d4ba414449c2587827ac4593943e9e1ae7c0","bytes":1060,"name":"main_callforward_3908_v1_01","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_01.hepta","sha256":"6cba889d9e4f891da17de2bf221934fface6ff41b85cf24bea1edc0842a07654"},{"blob_sha":"c3041a7745551c39704061611afcbfc3541af085","bytes":425250,"name":"main_callforward_3908_v1_02","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_02.hepta","sha256":"6909d77fe96c77a75e7b3bee8a6d9857d293929b7688d702a968cdb08aca4f88"},{"blob_sha":"2612b2350eb63045fd5f3ef116f41a09c58e88b9","bytes":374590,"name":"main_callforward_3908_v1_03","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_03.hepta","sha256":"c31e01a30395baedd556bce291b1a0c4e657ef0434f1f4d8ba1768f0428a6173"},{"blob_sha":"f1e555bceea5cbd7fab63f843b3817e5074f18d0","bytes":852,"name":"main_callforward_3908_v1_04","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_04.hepta","sha256":"fa44a3ba9c3e5c4d0bd8e6773d5976dd387b9b96460abb231ea697db715aef46"},{"blob_sha":"8ecf04e3f405f7714b2f254c913571cb25309260","bytes":2222,"name":"main_callforward_3908_v1_05","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_05.hepta","sha256":"c6408ca9a66d0bf4bd7fb61b23094cc5528c8a310e5f49d791056718888f3608"},{"blob_sha":"1eafb3e7a9ab0c5cf45e3687ca983e3735a94b43","bytes":551647,"name":"main_callforward_3908_v1_06","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_06.hepta","sha256":"b13da00cf04e55d41e3fcd0ab4273f7b1aca1bfc7d53e4c7287974a01db1390d"},{"blob_sha":"d9b73cbee3f1b1c4e9b6fa50ae8c1eaeb559381a","bytes":2366,"name":"main_callforward_3908_v1_07","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_07.hepta","sha256":"207f5642ee6dfdb29177ec633e832a48d93b3b5a86b3fb594b940993affe3900"},{"blob_sha":"f9788b96840b0bf71fa069f4d2d140491243b030","bytes":421144,"name":"main_callforward_3908_v1_08","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_08.hepta","sha256":"b1066f2529e0679ced829279c47072c2d998fa77c07611d258b3f294a55edabe"},{"blob_sha":"b2cb5abff7701f9bb1103b1c168b717314ed97a1","bytes":11163,"name":"main_callforward_3908_v1_09","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_09.hepta","sha256":"2b36a8c16f710e6aed57b4acc85021515ff3ff41af3c239b1bda7fd66165359d"},{"blob_sha":"59df31327010c42dcf638f7310db508c8306bc86","bytes":272187,"name":"main_callforward_3908_v1_10","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_10.hepta","sha256":"9addd823261770dc6e5b8d187d184d255d3e38b5a123f1fe09f634f7df9ea769"},{"blob_sha":"1147efa2f451ddd8a18592e9654b39aa9add69e4","bytes":1176,"name":"main_callforward_3908_v1_11","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_11.hepta","sha256":"5191c2a3d23697486d59f2185ef9dc127c0928f09dee379e56940726dfe0eede"},{"blob_sha":"f61dbfd2e01541181dec4dc9e1ab542b11fea119","bytes":509580,"name":"main_callforward_3908_v1_12","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_12.hepta","sha256":"06435c9339428cc9c1fb0444992fedfef78982afe6a6d953b11bf32b4f797114"},{"blob_sha":"cce8fa20497ba7c25c60a90a70f04d82239b0721","bytes":7936,"name":"main_callforward_3908_v1_13","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_13.hepta","sha256":"6418c90107114dccff82fcd811c5f379d484b21f6914d92c244df63350d978b2"},{"blob_sha":"3200c4c8cec342e2e622210d3f55b56547113e04","bytes":704,"name":"main_callforward_3908_v1_14","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_14.hepta","sha256":"98ea6a90c32a809f46c6f4566040f215b96cba41d26bd7fded3125847bdd0af7"},{"blob_sha":"cc02ad908cda8121f513fe779e840df3e46906e6","bytes":521654,"name":"main_callforward_3908_v1_15","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_15.hepta","sha256":"b64e025b3e46dcc82e841138db6384282a23915cb9e1d0397d820459b9e493bc"},{"blob_sha":"8fef6800362871fb42c5090bd2e49c144d7c6174","bytes":90901,"name":"main_callforward_3908_v1_16","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_16.hepta","sha256":"d8b82bd90ae52dbf4c6ad28fce20e3c651ddcf698373d7a2b54cf8df58e36c92"},{"blob_sha":"4c5e1017f14cb3bb789e4626342cc21a1e7b3b0a","bytes":145104,"name":"main_callforward_3908_v1_17","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_17.hepta","sha256":"c315ac4016737bb52838c625b6dc580fe423492085e7c49983d44714ea31a02e"},{"blob_sha":"5e1b8dea6d85e4e68865b9521e6d4b5d70eca2b5","bytes":35056,"name":"main_callforward_3908_v1_18","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_18.hepta","sha256":"b6df66f1334314de74b89646574ce61260107f9810465e8478ea8a029a74e902"},{"blob_sha":"d738d0185cb374933f5d701906fea32172ed4d98","bytes":298129,"name":"main_callforward_3908_v1_61","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_61.hepta","sha256":"6696e05d74a2fe453566ebf841e229e5fb10a8057d7be289909734d3e71372c0"},{"blob_sha":"e379d36548e926a8e8f3c0240e4ae8340214d267","bytes":417944,"name":"main_callforward_3908_v1_19","path":"tools/current_runtime/main3908_unified_f64_mse_reduction_v1/units/main_callforward_3908_v1_19.hepta","sha256":"f6043bcb92af482a647f3f6931bfbd4f3f6c078a2cc7b060322a397daabfbca3"},{"blob_sha":"0661c457b36120e4fddfc354d3b23360f120b69b","bytes":90161,"name":"main_callforward_3908_v1_20","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_20.hepta","sha256":"d6ed892e28e7334ed8284e79fa0d5d286bcdf8f543ad983e4d0ba74b917681bc"},{"blob_sha":"87920d9d4204a03bd0d2ac313aaa0a9e2ae8cac2","bytes":349491,"name":"main_callforward_3908_v1_21","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_21.hepta","sha256":"6ffddc7070635883dc66b598c374233b864905768c2c487957cdf24d67b881e5"},{"blob_sha":"07e054bca011bd9ab26ff60536833fb46938c49f","bytes":134840,"name":"main_callforward_3908_v1_22","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_22.hepta","sha256":"ccf8b9fa9583d68c2784baf666bfc7441f69892c64e35389d2ed72497663a2ca"},{"blob_sha":"6e32f2f7f182d0ccd69c90e0f3807e47a8d1f0e3","bytes":294122,"name":"main_callforward_3908_v1_23","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_23.hepta","sha256":"ff1d921a14bef65dbf91b2a026d4564dd5b3bac2a78fede1fb2443c1de88aee7"},{"blob_sha":"2b58736c8d37068931cbf72d6c5b4b1cc41a4dec","bytes":198453,"name":"main_callforward_3908_v1_24","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_24.hepta","sha256":"19e1af141c8b7fea62a79fb61d5b7bc0cad5b333a5d09938b72839079af6b37e"},{"blob_sha":"8e18e3986a39171c3a2d1f13fcdc11c8dfd7a0a2","bytes":231151,"name":"main_callforward_3908_v1_25","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_25.hepta","sha256":"8c3b7adb9d42a650b82d021e58fdd08b2af717a0e624dd7c6f22e3127835808e"},{"blob_sha":"d6ba8ab81c03452aebaf473acdc3e5e90922de2f","bytes":211286,"name":"main_callforward_3908_v1_26","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_26.hepta","sha256":"16f27e20c3b25bcf0e936a563db46cff8fbca4c276b82f0ff113bba70660362d"},{"blob_sha":"fa485b9f31f83d6729682d423bcebf9449d2ec52","bytes":334383,"name":"main_callforward_3908_v1_27","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_27.hepta","sha256":"f374fbf141f793353aa93af2157846988574f205629b48755caf3b47357ff11a"},{"blob_sha":"0bf5fa446f4fb49fe902416bd4c2366d1d95cc6d","bytes":257102,"name":"main_callforward_3908_v1_28","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_28.hepta","sha256":"29d3b2da9d30abcf999970418e167a1d27de4e0f801c90a74e128f62e046bb44"},{"blob_sha":"162a0e26252980eff7217aab7be6bc4b342746a0","bytes":76249,"name":"main_callforward_3908_v1_29","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_29.hepta","sha256":"66b5904b679ea4bb91ac86352888e06376c58bd0992e946eaecc28f4f8524298"},{"blob_sha":"abdedd376b3167836239f3f2435a774bf6a789e6","bytes":235875,"name":"main_callforward_3908_v1_30","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_30.hepta","sha256":"5cd5afc30e4eb390187c262ab093173976a6d26f4796e1071bc774610d91070c"},{"blob_sha":"c6097f088decadac9e73593e30ae71bef9fa059a","bytes":8511,"name":"main_callforward_3908_v1_31","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_31.hepta","sha256":"1d07a0cb451773ab189352ff6820ee6ff4e68a97ba956c82e183dccf5ae9872e"},{"blob_sha":"aac6eb99ef50954717b7e41c39fbfeca433797dd","bytes":360340,"name":"main_callforward_3908_v1_32","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_32.hepta","sha256":"c9a9bc515de4b97628585f0ad5183764af8f79af3793324321cda26523627c58"},{"blob_sha":"f3d7bc8e98abbedc5440feb188b006ad353c0de4","bytes":386548,"name":"main_callforward_3908_v1_33","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_33.hepta","sha256":"b9aff83377f78282eaa4c21c27a4c9cdd85e05ce7dd279e2f72c540c0fd832b9"},{"blob_sha":"6919fa7dc557093da4dac649c4b99d2249a72bb9","bytes":195545,"name":"main_callforward_3908_v1_34","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_34.hepta","sha256":"2e7b63a2d1625c07e5b2fddba2e27100d714db70a0ef97e84e31892a02f746b0"},{"blob_sha":"0c034a98c18fe9eade6d3912c892104a3835f526","bytes":197037,"name":"main_callforward_3908_v1_35","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_35.hepta","sha256":"db892380de9b0bd54661aa16b6dde51149a4fd3e8b7ad6d43ea41f5308ddd466"},{"blob_sha":"b2792a72686d644bef801d6936a9552bf813f283","bytes":373632,"name":"main_callforward_3908_v1_36","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_36.hepta","sha256":"a2d13bfd191dc200210b355e5c182ce071ac7536a99abe852cc48a1358ab3261"},{"blob_sha":"e39a62d5e0f14021466e2e266e01b0cb73675f5e","bytes":24404,"name":"main_callforward_3908_v1_37","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_37.hepta","sha256":"a420016965d229e000ff046086c3304b8b1982778304f953db7998732cde5a7a"},{"blob_sha":"698fef1bb39ca4d6013cf4dd1e9f23290dab58a0","bytes":191404,"name":"main_callforward_3908_v1_38","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_38.hepta","sha256":"39ebc5bb6865669f437bfc61b6be6b118caa1b592b2249570f653f5215275a6e"},{"blob_sha":"ee7ab810e7b1d6399dda26572863caa78ade3b8e","bytes":259675,"name":"main_callforward_3908_v1_39","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_39.hepta","sha256":"ee00d7d08486d515e279a3f664a7d49a6222c85e852f605d0fba56caf3fba51e"},{"blob_sha":"79075c682dfc3af8969df0976a0ad5d017cd57c9","bytes":169471,"name":"main_callforward_3908_v1_40","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_40.hepta","sha256":"ad83a77e41b580d326613f31a898b1a9b97b9a154fcbad4648fb12a7eb861bf7"},{"blob_sha":"b01b8eeabe6d5320d4594c9ac118fe2e5be9ded3","bytes":371085,"name":"main_callforward_3908_v1_41","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_41.hepta","sha256":"a1ff912fba42ffdbd78d9ee2a5039722a2c5954f5aef5edaaa88983ab8191ec6"},{"blob_sha":"4f3ff6bd4674fd2bc6e0f1d6d9e7c56070f36344","bytes":219148,"name":"main_callforward_3908_v1_42","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_42.hepta","sha256":"90774de102b1e8665af1f618c70a6435a10b7adbb0c2845af4f58c10a94a106e"},{"blob_sha":"71535b79b073ceb4fd5b59a108ed9c9d62e26ffa","bytes":214865,"name":"main_callforward_3908_v1_43","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_43.hepta","sha256":"0c9ae43bdd4901f76641c335dd22cfbbce75e94c7baf8dc55ce414072ee5faff"},{"blob_sha":"e64c83dbc99306003bb71733b1459e3fedafd522","bytes":307660,"name":"main_callforward_3908_v1_44","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_44.hepta","sha256":"f209486e5543685511deb6d0c9ba9982983df6bda41551ccfbd46bdf8167d4ba"},{"blob_sha":"79faf215a4756db0261e8fced1a5b8ba53f9e77d","bytes":87870,"name":"main_callforward_3908_v1_45","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_45.hepta","sha256":"8e6f4e6d9eefe69b33b7add69b29f5717eb1b4918c5d69a4bb50026853d3bc0b"},{"blob_sha":"22221eb016eea41c44e7f4d242b256f4456c92d6","bytes":360484,"name":"main_callforward_3908_v1_46","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_46.hepta","sha256":"26eec74072567dc83de7a388e5bbf0da0910346bf72dee88585e4080c84d405b"},{"blob_sha":"57316c1364b98983425cb35b935842d64b68adf8","bytes":300079,"name":"main_callforward_3908_v1_47","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_47.hepta","sha256":"f41688add8f14dc8dafbc69241b6d71dfacb9e6a192c991a21aa751990b5d2b3"},{"blob_sha":"6e99bf212deba83f8d582c0072607160d86d6b4a","bytes":241387,"name":"main_callforward_3908_v1_48","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_48.hepta","sha256":"963d976660b3f5d80cb360928f3927cf4d69f427173dcb4ef6edf1d09457c8fd"},{"blob_sha":"c5715ca34f5a1c9723a53ef64af4e5c2a08edff3","bytes":373641,"name":"main_callforward_3908_v1_49","path":"tools/current_runtime/main3908_unified_f64_mse_reduction_loan_v1/units/main_callforward_3908_v1_49.hepta","sha256":"b05e94f6fa3ee7edbb450da0c5a4555d7fce7caf5050adc954a49f5270d53d08"},{"blob_sha":"0c0bcadd49d0f30da38a1368afe1bea59370aac0","bytes":281448,"name":"main_callforward_3908_v1_50","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_50.hepta","sha256":"574035491e8d3de502d3b8a867ecc74200dd7dd15be8c070bbb917afc2a60ede"},{"blob_sha":"6c6c933b55a5c421337ba73655fec4804dd117b4","bytes":251855,"name":"main_callforward_3908_v1_51","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_51.hepta","sha256":"2f5a7abe6ac8677b52df4bfe43c7afcd0f4d81dc5b6bee7dcf06754d6eea6a3d"},{"blob_sha":"7445f83dfa07a84cfe75e5ae38877451d9135546","bytes":283933,"name":"main_callforward_3908_v1_52","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_52.hepta","sha256":"68448f15652e810347c7577162da6bcc81c3ab9469b3d1155bbf0668cae6e4e8"},{"blob_sha":"995bb5c53da89c891e2231a756278581931908f8","bytes":179161,"name":"main_callforward_3908_v1_53","path":"tools/current_runtime/main3908_unified_f64_mse_reduction_v1/units/main_callforward_3908_v1_53.hepta","sha256":"f6ae9c6b878ac3237c770914337ebfc36bba1236fd7d5a7b43f0793eb66d4370"},{"blob_sha":"1ef32b04a38373c3fe2cc40a8f2fe91a17e71e20","bytes":270875,"name":"main_callforward_3908_v1_54","path":"tools/current_runtime/main3908_unified_f64_mse_mean_v1/units/main_callforward_3908_v1_54.hepta","sha256":"8e0e8a59fc38efae5a7f129761b5f8ff0b3f13b4af2b66ef1dc09b4708128e30"},{"blob_sha":"e715ef5447cf7ea3e738bc9cbb4038831f715ed6","bytes":298832,"name":"main_callforward_3908_v1_55","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_55.hepta","sha256":"fba717a8503192e03229a459211c0942a52ce420bec201ad8d41d8dd40067f5c"},{"blob_sha":"dd3e9dfa7bfd9593c8abbaa22295ee9627c4a68d","bytes":342163,"name":"main_callforward_3908_v1_56","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_56.hepta","sha256":"867a51cfa993ee24c273061dd64ec12690ed0315cb9f1b6af89033741db81bc7"},{"blob_sha":"346b67f038779e8fcf9b7c0b1550558b12b0ccde","bytes":310949,"name":"main_callforward_3908_v1_57","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_57.hepta","sha256":"49963634f323b65e30f50438b30e9d3c7607c5f75f7f9bb9af613fa2d47138dc"},{"blob_sha":"9675fa879f4797749830fd27be28f6e8e5d37a38","bytes":224618,"name":"main_callforward_3908_v1_58","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_58.hepta","sha256":"397a38850f32b057221488aa0fdaf13a578194324ffdb71deaa990e339b32e4e"},{"blob_sha":"ad7caf09f8aebc1795cc247b554145f0b810f644","bytes":82796,"name":"main_callforward_3908_v1_59","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_59.hepta","sha256":"da2c28072574e3fcd06358674463d91f0db5bc1ce9ea57e66acfe1918b3acd2d"},{"blob_sha":"67be027278d1e5b8dbfa3b81c7caa1087ae1ce24","bytes":236075,"name":"main_callforward_3908_v1_60","path":"tools/current_runtime/main3908_unified_f64_mse_reduction_v1/units/main_callforward_3908_v1_60.hepta","sha256":"2ea8bf40533663f20846d0759f4977a2237087fe2a0756201aa77944f6d42ba4"},{"blob_sha":"e13e41741953fbf0e00f2c330bebcf660b8c57ed","bytes":26483,"name":"owners","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/owners.hepta","sha256":"09274f88c68676e369501fbd3883a1799bea857786e6a962dfb8dfb4b177cc19"}],"current_source":{"blob_sha":"e3d2b1f34410885eb47c383e13bbdaaafbe1c756","bytes":13271231,"sha256":"2760852b8cdb9e3382168386200c228a03265e6256bf5c84d6d8ef668a4ef97e"},"current_interface":{"path":"tools/current_runtime/main3908_unified_f64_mse_scalar_broadcast_v1/source-candidate-interface.json","blob_sha":"57583431896ee73a062cdf7bb2708b38d37de1fc","bytes":293981,"sha256":"8ed2481363c23cba5492931a5747f440b92c046f60c6d5ae28c45d75cc4dc467"},"current_plan":{"blob_sha":"70170d7e5fc3c403d186937e4711750c54ec188d","bytes":4397530,"sha256":"4d11f2344d3302c8d77a0fe01c029c404c095712a2d58cbcbccb07ed3211563b"},"current_units":[{"blob_sha":"bd552c2a9b063d5b4f77b20571647cb2273adeb8","bytes":23515,"name":"rng03","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/rng03.hepta","sha256":"7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865"},{"blob_sha":"d70ed7c051e3b1e8cd594af82779cfb5c22a2ffb","bytes":10059,"name":"main_callforward_3908_v1_00","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_00.hepta","sha256":"c1e985157997bf755b3f062b54eece84de9ff4a77ccbbb899aa16de4f2b91994"},{"blob_sha":"dd05d4ba414449c2587827ac4593943e9e1ae7c0","bytes":1060,"name":"main_callforward_3908_v1_01","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_01.hepta","sha256":"6cba889d9e4f891da17de2bf221934fface6ff41b85cf24bea1edc0842a07654"},{"blob_sha":"c3041a7745551c39704061611afcbfc3541af085","bytes":425250,"name":"main_callforward_3908_v1_02","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_02.hepta","sha256":"6909d77fe96c77a75e7b3bee8a6d9857d293929b7688d702a968cdb08aca4f88"},{"blob_sha":"2612b2350eb63045fd5f3ef116f41a09c58e88b9","bytes":374590,"name":"main_callforward_3908_v1_03","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_03.hepta","sha256":"c31e01a30395baedd556bce291b1a0c4e657ef0434f1f4d8ba1768f0428a6173"},{"blob_sha":"f1e555bceea5cbd7fab63f843b3817e5074f18d0","bytes":852,"name":"main_callforward_3908_v1_04","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_04.hepta","sha256":"fa44a3ba9c3e5c4d0bd8e6773d5976dd387b9b96460abb231ea697db715aef46"},{"blob_sha":"8ecf04e3f405f7714b2f254c913571cb25309260","bytes":2222,"name":"main_callforward_3908_v1_05","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_05.hepta","sha256":"c6408ca9a66d0bf4bd7fb61b23094cc5528c8a310e5f49d791056718888f3608"},{"blob_sha":"1eafb3e7a9ab0c5cf45e3687ca983e3735a94b43","bytes":551647,"name":"main_callforward_3908_v1_06","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_06.hepta","sha256":"b13da00cf04e55d41e3fcd0ab4273f7b1aca1bfc7d53e4c7287974a01db1390d"},{"blob_sha":"d9b73cbee3f1b1c4e9b6fa50ae8c1eaeb559381a","bytes":2366,"name":"main_callforward_3908_v1_07","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_07.hepta","sha256":"207f5642ee6dfdb29177ec633e832a48d93b3b5a86b3fb594b940993affe3900"},{"blob_sha":"f9788b96840b0bf71fa069f4d2d140491243b030","bytes":421144,"name":"main_callforward_3908_v1_08","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_08.hepta","sha256":"b1066f2529e0679ced829279c47072c2d998fa77c07611d258b3f294a55edabe"},{"blob_sha":"b2cb5abff7701f9bb1103b1c168b717314ed97a1","bytes":11163,"name":"main_callforward_3908_v1_09","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_09.hepta","sha256":"2b36a8c16f710e6aed57b4acc85021515ff3ff41af3c239b1bda7fd66165359d"},{"blob_sha":"59df31327010c42dcf638f7310db508c8306bc86","bytes":272187,"name":"main_callforward_3908_v1_10","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_10.hepta","sha256":"9addd823261770dc6e5b8d187d184d255d3e38b5a123f1fe09f634f7df9ea769"},{"blob_sha":"1147efa2f451ddd8a18592e9654b39aa9add69e4","bytes":1176,"name":"main_callforward_3908_v1_11","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_11.hepta","sha256":"5191c2a3d23697486d59f2185ef9dc127c0928f09dee379e56940726dfe0eede"},{"blob_sha":"f61dbfd2e01541181dec4dc9e1ab542b11fea119","bytes":509580,"name":"main_callforward_3908_v1_12","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_12.hepta","sha256":"06435c9339428cc9c1fb0444992fedfef78982afe6a6d953b11bf32b4f797114"},{"blob_sha":"cce8fa20497ba7c25c60a90a70f04d82239b0721","bytes":7936,"name":"main_callforward_3908_v1_13","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_13.hepta","sha256":"6418c90107114dccff82fcd811c5f379d484b21f6914d92c244df63350d978b2"},{"blob_sha":"3200c4c8cec342e2e622210d3f55b56547113e04","bytes":704,"name":"main_callforward_3908_v1_14","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_14.hepta","sha256":"98ea6a90c32a809f46c6f4566040f215b96cba41d26bd7fded3125847bdd0af7"},{"blob_sha":"cc02ad908cda8121f513fe779e840df3e46906e6","bytes":521654,"name":"main_callforward_3908_v1_15","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_15.hepta","sha256":"b64e025b3e46dcc82e841138db6384282a23915cb9e1d0397d820459b9e493bc"},{"blob_sha":"8fef6800362871fb42c5090bd2e49c144d7c6174","bytes":90901,"name":"main_callforward_3908_v1_16","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_16.hepta","sha256":"d8b82bd90ae52dbf4c6ad28fce20e3c651ddcf698373d7a2b54cf8df58e36c92"},{"blob_sha":"4c5e1017f14cb3bb789e4626342cc21a1e7b3b0a","bytes":145104,"name":"main_callforward_3908_v1_17","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_17.hepta","sha256":"c315ac4016737bb52838c625b6dc580fe423492085e7c49983d44714ea31a02e"},{"blob_sha":"5e1b8dea6d85e4e68865b9521e6d4b5d70eca2b5","bytes":35056,"name":"main_callforward_3908_v1_18","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_18.hepta","sha256":"b6df66f1334314de74b89646574ce61260107f9810465e8478ea8a029a74e902"},{"blob_sha":"d738d0185cb374933f5d701906fea32172ed4d98","bytes":298129,"name":"main_callforward_3908_v1_61","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_61.hepta","sha256":"6696e05d74a2fe453566ebf841e229e5fb10a8057d7be289909734d3e71372c0"},{"path":"tools/current_runtime/main3908_unified_f64_mse_scalar_broadcast_v1/units/main_callforward_3908_v1_19.hepta","blob_sha":"d881e9615459e52210c63aab652c5c4b542d0fef","bytes":418449,"sha256":"ba17cd833caeb7a5df74665243a1f925e11d9fda0ef754bdafca643ddf9e983d","name":"main_callforward_3908_v1_19"},{"blob_sha":"0661c457b36120e4fddfc354d3b23360f120b69b","bytes":90161,"name":"main_callforward_3908_v1_20","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_20.hepta","sha256":"d6ed892e28e7334ed8284e79fa0d5d286bcdf8f543ad983e4d0ba74b917681bc"},{"blob_sha":"87920d9d4204a03bd0d2ac313aaa0a9e2ae8cac2","bytes":349491,"name":"main_callforward_3908_v1_21","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_21.hepta","sha256":"6ffddc7070635883dc66b598c374233b864905768c2c487957cdf24d67b881e5"},{"blob_sha":"07e054bca011bd9ab26ff60536833fb46938c49f","bytes":134840,"name":"main_callforward_3908_v1_22","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_22.hepta","sha256":"ccf8b9fa9583d68c2784baf666bfc7441f69892c64e35389d2ed72497663a2ca"},{"blob_sha":"6e32f2f7f182d0ccd69c90e0f3807e47a8d1f0e3","bytes":294122,"name":"main_callforward_3908_v1_23","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_23.hepta","sha256":"ff1d921a14bef65dbf91b2a026d4564dd5b3bac2a78fede1fb2443c1de88aee7"},{"blob_sha":"2b58736c8d37068931cbf72d6c5b4b1cc41a4dec","bytes":198453,"name":"main_callforward_3908_v1_24","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_24.hepta","sha256":"19e1af141c8b7fea62a79fb61d5b7bc0cad5b333a5d09938b72839079af6b37e"},{"blob_sha":"8e18e3986a39171c3a2d1f13fcdc11c8dfd7a0a2","bytes":231151,"name":"main_callforward_3908_v1_25","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_25.hepta","sha256":"8c3b7adb9d42a650b82d021e58fdd08b2af717a0e624dd7c6f22e3127835808e"},{"blob_sha":"d6ba8ab81c03452aebaf473acdc3e5e90922de2f","bytes":211286,"name":"main_callforward_3908_v1_26","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_26.hepta","sha256":"16f27e20c3b25bcf0e936a563db46cff8fbca4c276b82f0ff113bba70660362d"},{"blob_sha":"fa485b9f31f83d6729682d423bcebf9449d2ec52","bytes":334383,"name":"main_callforward_3908_v1_27","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_27.hepta","sha256":"f374fbf141f793353aa93af2157846988574f205629b48755caf3b47357ff11a"},{"blob_sha":"0bf5fa446f4fb49fe902416bd4c2366d1d95cc6d","bytes":257102,"name":"main_callforward_3908_v1_28","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_28.hepta","sha256":"29d3b2da9d30abcf999970418e167a1d27de4e0f801c90a74e128f62e046bb44"},{"blob_sha":"162a0e26252980eff7217aab7be6bc4b342746a0","bytes":76249,"name":"main_callforward_3908_v1_29","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_29.hepta","sha256":"66b5904b679ea4bb91ac86352888e06376c58bd0992e946eaecc28f4f8524298"},{"blob_sha":"abdedd376b3167836239f3f2435a774bf6a789e6","bytes":235875,"name":"main_callforward_3908_v1_30","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_30.hepta","sha256":"5cd5afc30e4eb390187c262ab093173976a6d26f4796e1071bc774610d91070c"},{"blob_sha":"c6097f088decadac9e73593e30ae71bef9fa059a","bytes":8511,"name":"main_callforward_3908_v1_31","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_31.hepta","sha256":"1d07a0cb451773ab189352ff6820ee6ff4e68a97ba956c82e183dccf5ae9872e"},{"blob_sha":"aac6eb99ef50954717b7e41c39fbfeca433797dd","bytes":360340,"name":"main_callforward_3908_v1_32","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_32.hepta","sha256":"c9a9bc515de4b97628585f0ad5183764af8f79af3793324321cda26523627c58"},{"blob_sha":"f3d7bc8e98abbedc5440feb188b006ad353c0de4","bytes":386548,"name":"main_callforward_3908_v1_33","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_33.hepta","sha256":"b9aff83377f78282eaa4c21c27a4c9cdd85e05ce7dd279e2f72c540c0fd832b9"},{"blob_sha":"6919fa7dc557093da4dac649c4b99d2249a72bb9","bytes":195545,"name":"main_callforward_3908_v1_34","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_34.hepta","sha256":"2e7b63a2d1625c07e5b2fddba2e27100d714db70a0ef97e84e31892a02f746b0"},{"blob_sha":"0c034a98c18fe9eade6d3912c892104a3835f526","bytes":197037,"name":"main_callforward_3908_v1_35","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_35.hepta","sha256":"db892380de9b0bd54661aa16b6dde51149a4fd3e8b7ad6d43ea41f5308ddd466"},{"blob_sha":"b2792a72686d644bef801d6936a9552bf813f283","bytes":373632,"name":"main_callforward_3908_v1_36","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_36.hepta","sha256":"a2d13bfd191dc200210b355e5c182ce071ac7536a99abe852cc48a1358ab3261"},{"blob_sha":"e39a62d5e0f14021466e2e266e01b0cb73675f5e","bytes":24404,"name":"main_callforward_3908_v1_37","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_37.hepta","sha256":"a420016965d229e000ff046086c3304b8b1982778304f953db7998732cde5a7a"},{"blob_sha":"698fef1bb39ca4d6013cf4dd1e9f23290dab58a0","bytes":191404,"name":"main_callforward_3908_v1_38","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_38.hepta","sha256":"39ebc5bb6865669f437bfc61b6be6b118caa1b592b2249570f653f5215275a6e"},{"blob_sha":"ee7ab810e7b1d6399dda26572863caa78ade3b8e","bytes":259675,"name":"main_callforward_3908_v1_39","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_39.hepta","sha256":"ee00d7d08486d515e279a3f664a7d49a6222c85e852f605d0fba56caf3fba51e"},{"blob_sha":"79075c682dfc3af8969df0976a0ad5d017cd57c9","bytes":169471,"name":"main_callforward_3908_v1_40","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_40.hepta","sha256":"ad83a77e41b580d326613f31a898b1a9b97b9a154fcbad4648fb12a7eb861bf7"},{"blob_sha":"b01b8eeabe6d5320d4594c9ac118fe2e5be9ded3","bytes":371085,"name":"main_callforward_3908_v1_41","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_41.hepta","sha256":"a1ff912fba42ffdbd78d9ee2a5039722a2c5954f5aef5edaaa88983ab8191ec6"},{"blob_sha":"4f3ff6bd4674fd2bc6e0f1d6d9e7c56070f36344","bytes":219148,"name":"main_callforward_3908_v1_42","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_42.hepta","sha256":"90774de102b1e8665af1f618c70a6435a10b7adbb0c2845af4f58c10a94a106e"},{"blob_sha":"71535b79b073ceb4fd5b59a108ed9c9d62e26ffa","bytes":214865,"name":"main_callforward_3908_v1_43","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_43.hepta","sha256":"0c9ae43bdd4901f76641c335dd22cfbbce75e94c7baf8dc55ce414072ee5faff"},{"blob_sha":"e64c83dbc99306003bb71733b1459e3fedafd522","bytes":307660,"name":"main_callforward_3908_v1_44","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_44.hepta","sha256":"f209486e5543685511deb6d0c9ba9982983df6bda41551ccfbd46bdf8167d4ba"},{"blob_sha":"79faf215a4756db0261e8fced1a5b8ba53f9e77d","bytes":87870,"name":"main_callforward_3908_v1_45","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_45.hepta","sha256":"8e6f4e6d9eefe69b33b7add69b29f5717eb1b4918c5d69a4bb50026853d3bc0b"},{"blob_sha":"22221eb016eea41c44e7f4d242b256f4456c92d6","bytes":360484,"name":"main_callforward_3908_v1_46","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_46.hepta","sha256":"26eec74072567dc83de7a388e5bbf0da0910346bf72dee88585e4080c84d405b"},{"blob_sha":"57316c1364b98983425cb35b935842d64b68adf8","bytes":300079,"name":"main_callforward_3908_v1_47","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_47.hepta","sha256":"f41688add8f14dc8dafbc69241b6d71dfacb9e6a192c991a21aa751990b5d2b3"},{"blob_sha":"6e99bf212deba83f8d582c0072607160d86d6b4a","bytes":241387,"name":"main_callforward_3908_v1_48","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_48.hepta","sha256":"963d976660b3f5d80cb360928f3927cf4d69f427173dcb4ef6edf1d09457c8fd"},{"path":"tools/current_runtime/main3908_unified_f64_mse_scalar_broadcast_v1/units/main_callforward_3908_v1_49.hepta","blob_sha":"25b94158a2f2d453be1c19502e0906ed2feb340d","bytes":396404,"sha256":"22872fa12bb314bc1c46a51f74423e851862d8c2a4051e56a138907deb95de4c","name":"main_callforward_3908_v1_49"},{"blob_sha":"0c0bcadd49d0f30da38a1368afe1bea59370aac0","bytes":281448,"name":"main_callforward_3908_v1_50","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_50.hepta","sha256":"574035491e8d3de502d3b8a867ecc74200dd7dd15be8c070bbb917afc2a60ede"},{"blob_sha":"6c6c933b55a5c421337ba73655fec4804dd117b4","bytes":251855,"name":"main_callforward_3908_v1_51","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_51.hepta","sha256":"2f5a7abe6ac8677b52df4bfe43c7afcd0f4d81dc5b6bee7dcf06754d6eea6a3d"},{"blob_sha":"7445f83dfa07a84cfe75e5ae38877451d9135546","bytes":283933,"name":"main_callforward_3908_v1_52","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_52.hepta","sha256":"68448f15652e810347c7577162da6bcc81c3ab9469b3d1155bbf0668cae6e4e8"},{"path":"tools/current_runtime/main3908_unified_f64_mse_scalar_broadcast_v1/units/main_callforward_3908_v1_53.hepta","blob_sha":"6b9c2e2197b897ae40efc55b0dcb4cd2b46a85c2","bytes":179729,"sha256":"89a5c8b02601aff120cdbc01e59e5ef78bea6604b945e7c457c6462109b20f39","name":"main_callforward_3908_v1_53"},{"blob_sha":"1ef32b04a38373c3fe2cc40a8f2fe91a17e71e20","bytes":270875,"name":"main_callforward_3908_v1_54","path":"tools/current_runtime/main3908_unified_f64_mse_mean_v1/units/main_callforward_3908_v1_54.hepta","sha256":"8e0e8a59fc38efae5a7f129761b5f8ff0b3f13b4af2b66ef1dc09b4708128e30"},{"blob_sha":"e715ef5447cf7ea3e738bc9cbb4038831f715ed6","bytes":298832,"name":"main_callforward_3908_v1_55","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_55.hepta","sha256":"fba717a8503192e03229a459211c0942a52ce420bec201ad8d41d8dd40067f5c"},{"blob_sha":"dd3e9dfa7bfd9593c8abbaa22295ee9627c4a68d","bytes":342163,"name":"main_callforward_3908_v1_56","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_56.hepta","sha256":"867a51cfa993ee24c273061dd64ec12690ed0315cb9f1b6af89033741db81bc7"},{"blob_sha":"346b67f038779e8fcf9b7c0b1550558b12b0ccde","bytes":310949,"name":"main_callforward_3908_v1_57","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_57.hepta","sha256":"49963634f323b65e30f50438b30e9d3c7607c5f75f7f9bb9af613fa2d47138dc"},{"blob_sha":"9675fa879f4797749830fd27be28f6e8e5d37a38","bytes":224618,"name":"main_callforward_3908_v1_58","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_58.hepta","sha256":"397a38850f32b057221488aa0fdaf13a578194324ffdb71deaa990e339b32e4e"},{"blob_sha":"ad7caf09f8aebc1795cc247b554145f0b810f644","bytes":82796,"name":"main_callforward_3908_v1_59","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_59.hepta","sha256":"da2c28072574e3fcd06358674463d91f0db5bc1ce9ea57e66acfe1918b3acd2d"},{"blob_sha":"67be027278d1e5b8dbfa3b81c7caa1087ae1ce24","bytes":236075,"name":"main_callforward_3908_v1_60","path":"tools/current_runtime/main3908_unified_f64_mse_reduction_v1/units/main_callforward_3908_v1_60.hepta","sha256":"2ea8bf40533663f20846d0759f4977a2237087fe2a0756201aa77944f6d42ba4"},{"blob_sha":"e13e41741953fbf0e00f2c330bebcf660b8c57ed","bytes":26483,"name":"owners","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/owners.hepta","sha256":"09274f88c68676e369501fbd3883a1799bea857786e6a962dfb8dfb4b177cc19"}],"component":{"role":"component","path":"tools/current_runtime/main3908_f64_mse_scalar_broadcast_v1/complete-function-component.json","blob_sha":"9329379d80b8899d6726ed50d34a4bbfa502b95a","bytes":175658,"sha256":"eecace3242c6bd6151c5665fc2ee543ed3193d5317cefa90c1d66810382f498b"},"candidate":{"path":"tools/current_runtime/main3908_unified_f64_mse_scalar_broadcast_v1/candidate.hepta","blob_sha":"6138de217c89a0a5849950c0c1ff05a7117db464","bytes":59524,"sha256":"311300d62662c08cafc047e0720ceab5c6052656d1d14bf6415340d21d49dbc5"}}''')
EXPECTED_FUNCTIONS = json.loads(r'''[{"name":"mse_f64_v1_square_word","before":{"blob_sha":"c94f8974dbf8a900481417e8602e2df8b6d21161","bytes":476,"sha256":"4396dde29941ef35079d636fa0f13c8a1a46ee9bb080bfda892bf661473f2ca8"},"after":{"blob_sha":"4896da263fcf828924ecd9a79f866236a5f6d420","bytes":524,"sha256":"ace5d41321af2286e2b339bc02e5473f7ab73290dbdef3effda43468c97d48dc"},"before_ABI":{"parameters":["mutbuf","u64","u64","u64"],"results":["u64"],"effects":["read","trap","write"]},"ABI":{"parameters":["mutbuf","u64","u64","u64"],"results":["u64"],"effects":["read","trap","write"]},"normalized_ABI":{"parameters":["mutbuf","u64","u64","u64"],"results":["u64"],"effects":["read","trap","write"]},"complete_edits":[{"ordinal":0,"offset":157,"before":{"blob_sha":"e74fc1ae79a4d2997b520f6b82a51fe12a0dd450","bytes":49,"sha256":"74488fe0c95c5d5e5ffc0eb03bdb20b55dd9eeb921bd8604188939a34f8e2798"},"after":{"blob_sha":"224aa1fad958f2a9a9293719d1e2c1b41fd4402a","bytes":73,"sha256":"1a37196a58c4f68d77529bd1df5d783968a007901296b21c5b1d53b3b2dd5a24"},"complete_before":{"blob_sha":"c94f8974dbf8a900481417e8602e2df8b6d21161","bytes":476,"sha256":"4396dde29941ef35079d636fa0f13c8a1a46ee9bb080bfda892bf661473f2ca8"},"complete_after":{"blob_sha":"0ae338b31587a6f1463eb9b72db28ea9b39721fc","bytes":500,"sha256":"eaeadc1652d0922c60561634eb00e9b025cdc32e65ca60cc066ab76eb3eed1a7"}},{"ordinal":1,"offset":230,"before":{"blob_sha":"4b62b5740248f23dd8ce94224b4f662be8a30994","bytes":49,"sha256":"6f4f910fcd5bd2a03433e761a137840aa1145102381e98a6ba410179b46ae367"},"after":{"blob_sha":"460e9216c10c73d56c80eeda90d2561e4307a98c","bytes":73,"sha256":"d5b4a269d14e5d24bb96b03fc29427317a7a55a99a98a956b9b3b155128d6467"},"complete_before":{"blob_sha":"0ae338b31587a6f1463eb9b72db28ea9b39721fc","bytes":500,"sha256":"eaeadc1652d0922c60561634eb00e9b025cdc32e65ca60cc066ab76eb3eed1a7"},"complete_after":{"blob_sha":"4896da263fcf828924ecd9a79f866236a5f6d420","bytes":524,"sha256":"ace5d41321af2286e2b339bc02e5473f7ab73290dbdef3effda43468c97d48dc"}}],"exact_edits":2,"whole_forward":true,"whole_inverse":true},{"name":"mse_f64_v1_node_valid","before":{"blob_sha":"a545718cf514e736578e5832860278eefdeef24c","bytes":17758,"sha256":"4ee534330a6741ffac0188e76cab2e3ff81c89f56065dc77143d53009841c04a"},"after":{"blob_sha":"ad1710e859a0958809ad00814082e72e263f7e31","bytes":18081,"sha256":"3b5872ba245cd806f89f9ef6d19ab354ae4da71b8f64a33c63811df8888adbb6"},"before_ABI":{"parameters":["mutbuf","u64"],"results":["u64"],"effects":["read","trap","write"]},"ABI":{"parameters":["mutbuf","u64"],"results":["u64"],"effects":["read","trap","write"]},"normalized_ABI":{"parameters":["mutbuf","u64"],"results":["u64"],"effects":["read","trap","write"]},"complete_edits":[{"ordinal":0,"offset":12374,"before":{"blob_sha":"5e9e9eb24147efbb7570b855ed692909c1088805","bytes":88,"sha256":"30060fc5ffb46d677726a2bf0ec24a5f4ab028c957cd35afbd40af8ebc8da532"},"after":{"blob_sha":"2cb64e85fd38d2b2123cb5a3b83e40c892c8d490","bytes":103,"sha256":"ffeea541aea204004725647264d3eca0a39eaf8d58adca211727480f7fd0abb4"},"complete_before":{"blob_sha":"a545718cf514e736578e5832860278eefdeef24c","bytes":17758,"sha256":"4ee534330a6741ffac0188e76cab2e3ff81c89f56065dc77143d53009841c04a"},"complete_after":{"blob_sha":"24767b9375d4669eb9e2d0b183ee635194ea1024","bytes":17773,"sha256":"84b5ee4bf12df53b46c2b478cb0a780d587475d0ab74c3c09c3a10da8433ec11"}},{"ordinal":1,"offset":12819,"before":{"blob_sha":"2abed23e61dacaf819821f8353d7d01fd4cb5253","bytes":70,"sha256":"818e7ac4426716d60b11365745c0f1cdac18dca64e176e1cf399bcb6c8fb3af4"},"after":{"blob_sha":"d945f0b4382ef90720c6a6d439dd0e2985c7b0fc","bytes":262,"sha256":"806e6c2c0ff2334994572cb6657882637b8b385c77f0cc0a8952fa28e0ccd610"},"complete_before":{"blob_sha":"24767b9375d4669eb9e2d0b183ee635194ea1024","bytes":17773,"sha256":"84b5ee4bf12df53b46c2b478cb0a780d587475d0ab74c3c09c3a10da8433ec11"},"complete_after":{"blob_sha":"f7e7982fb761633586f4e291f6eef4882297abca","bytes":17965,"sha256":"345de726871852e82185b98e97b245beff793ee882c172aed798dc88192c3ecd"}},{"ordinal":2,"offset":16005,"before":{"blob_sha":"a5800ced9c2f9b118c13a807b1e26bd66fdf00c5","bytes":98,"sha256":"3bf44421a5a12389ddcdccdc64929c35235437406b04cd515b6e2cd83a40efec"},"after":{"blob_sha":"7fd960f4b330c06bc9a9287f734ffa0d5520ce94","bytes":214,"sha256":"4c604f542dd95335003cf8403a261747bb149b21a39a6adf5c4c7e7c190b2d11"},"complete_before":{"blob_sha":"f7e7982fb761633586f4e291f6eef4882297abca","bytes":17965,"sha256":"345de726871852e82185b98e97b245beff793ee882c172aed798dc88192c3ecd"},"complete_after":{"blob_sha":"ad1710e859a0958809ad00814082e72e263f7e31","bytes":18081,"sha256":"3b5872ba245cd806f89f9ef6d19ab354ae4da71b8f64a33c63811df8888adbb6"}}],"exact_edits":3,"whole_forward":true,"whole_inverse":true},{"name":"mse_f64_reduction_v1_contribution","before":{"blob_sha":"ab779ac65d0374d63fc0fcaa735769973570aa15","bytes":4278,"sha256":"d43c02c972031ba8d392e206a51b27997b91b660322247c9eb662eb154a387b9"},"after":{"blob_sha":"9814ce82f57a44792bba4c3cce83f56a6223d9d4","bytes":5089,"sha256":"e3a8b31ff8a84a809d3334f1efdd7f038e7fc78f1353110d836897a28025f5fe"},"before_ABI":{"parameters":["mutbuf","u64","u64","u64","u64","u64"],"results":["u64"],"effects":["read","trap","write"]},"ABI":{"parameters":["mutbuf","u64","u64","u64","u64","u64"],"results":["u64"],"effects":["read","trap","write"]},"normalized_ABI":{"parameters":["mutbuf","u64","u64","u64","u64","u64"],"results":["u64"],"effects":["read","trap","write"]},"complete_edits":[{"ordinal":0,"offset":156,"before":{"blob_sha":"a0963600d22b546e7085cfa04976e4c9f1b362be","bytes":456,"sha256":"f0148474f7613695a9dc5f9e6384c7e7cb2fa9d7f397db0821972be5a2c4e5e9"},"after":{"blob_sha":"b725772ac29c7e01a029506bf95e4cdc8ed2073b","bytes":1267,"sha256":"b29046c7469c5ba68cc006e5b7dc1c819885cd750acc1a9264c097dd6a6cb853"},"complete_before":{"blob_sha":"ab779ac65d0374d63fc0fcaa735769973570aa15","bytes":4278,"sha256":"d43c02c972031ba8d392e206a51b27997b91b660322247c9eb662eb154a387b9"},"complete_after":{"blob_sha":"9814ce82f57a44792bba4c3cce83f56a6223d9d4","bytes":5089,"sha256":"e3a8b31ff8a84a809d3334f1efdd7f038e7fc78f1353110d836897a28025f5fe"}}],"exact_edits":1,"whole_forward":true,"whole_inverse":true},{"name":"mse_f64_v1_make","before":{"blob_sha":"17d477aa396606f7294b66d92c7a8dd8a75aead8","bytes":4873,"sha256":"607d7f977a4288cfee40c97cb9d181a129675e2e8346c15465946d9e08e8ba11"},"after":{"blob_sha":"3b31a97f549a2f405bb9272c5450b27832f8e787","bytes":5000,"sha256":"f49ac6300fd54a6a4e3279e8ff7e79039ab1613e79525191dcaa77a2fac049c6"},"before_ABI":{"parameters":["mutbuf","u64","u64","u64"],"results":["u64"],"effects":["read","trap","write"]},"ABI":{"parameters":["mutbuf","u64","u64","u64"],"results":["u64"],"effects":["read","trap","write"]},"normalized_ABI":{"parameters":["mutbuf","u64","u64","u64"],"results":["u64"],"effects":["read","trap","write"]},"complete_edits":[{"ordinal":0,"offset":989,"before":{"blob_sha":"40dce1430430ddd63a8533ce4bf94c21103bf32f","bytes":87,"sha256":"919a8be44429e96dd1186405cd6190bb82be210c96116236afe77c49316e669d"},"after":{"blob_sha":"d1ada7693794e748c8759e5c26faf43ee725ce25","bytes":102,"sha256":"25bd11f3992b86c58b43ed72772c52d19bfc0eba2f4d46fd083042633dda03f2"},"complete_before":{"blob_sha":"17d477aa396606f7294b66d92c7a8dd8a75aead8","bytes":4873,"sha256":"607d7f977a4288cfee40c97cb9d181a129675e2e8346c15465946d9e08e8ba11"},"complete_after":{"blob_sha":"dcc023fd77cf9448e64a70dac0266a33313522a1","bytes":4888,"sha256":"a82be46fb86845446c8c016fb87e27a4434c7aa9339cb478884ab4d70653e6de"}},{"ordinal":1,"offset":1783,"before":{"blob_sha":"39f27d8a7ea057cf8dec3bc50240cd133911502f","bytes":57,"sha256":"0df361547da4fc29695a25ca1ac408833aece3542e47dad61599a123d04cd267"},"after":{"blob_sha":"f567e4a0bd3226c019ebbb40c0fb912a559616a0","bytes":169,"sha256":"31e673e04ae9470cbfff05073b5d19617847fd86e7519e815e4fe84700fd848f"},"complete_before":{"blob_sha":"dcc023fd77cf9448e64a70dac0266a33313522a1","bytes":4888,"sha256":"a82be46fb86845446c8c016fb87e27a4434c7aa9339cb478884ab4d70653e6de"},"complete_after":{"blob_sha":"3b31a97f549a2f405bb9272c5450b27832f8e787","bytes":5000,"sha256":"f49ac6300fd54a6a4e3279e8ff7e79039ab1613e79525191dcaa77a2fac049c6"}}],"exact_edits":2,"whole_forward":true,"whole_inverse":true},{"name":"mse_f64_reduction_v1_make","before":{"blob_sha":"e4d746dfad01d5d04c6bd19b44c820d25009e53f","bytes":8956,"sha256":"b51aa1e6816b3c6e7d98beae183d74ea8c2c11ed358b07b7d8903370e3bbe550"},"after":{"blob_sha":"1822883e2a7cb01b642ffcf15f508acf0f2e35a1","bytes":9160,"sha256":"19ad08f6d5c30c1617aadea4a5ea08c8e33eca65d823dccd9df76b3feb8f6e5f"},"before_ABI":{"parameters":["mutbuf","u64","u64","u64"],"results":["u64"],"effects":["read","trap","write"]},"ABI":{"parameters":["mutbuf","u64","u64","u64"],"results":["u64"],"effects":["read","trap","write"]},"normalized_ABI":{"parameters":["mutbuf","u64","u64","u64"],"results":["u64"],"effects":["read","trap","write"]},"complete_edits":[{"ordinal":0,"offset":1760,"before":{"blob_sha":"2c6b8ee52f2ad91ac189631528e180782454a736","bytes":95,"sha256":"83979c953cceb65b6415d5a80ed0402fb7f7cc0d14936b7e0747f333df06d4af"},"after":{"blob_sha":"379aa9b2b4451e31c392bca461d67329c8685694","bytes":110,"sha256":"cb644a56cf26602eb561291dcd91328b1f4eac400957b3d441d6d2fb2547ec17"},"complete_before":{"blob_sha":"e4d746dfad01d5d04c6bd19b44c820d25009e53f","bytes":8956,"sha256":"b51aa1e6816b3c6e7d98beae183d74ea8c2c11ed358b07b7d8903370e3bbe550"},"complete_after":{"blob_sha":"e00e953835cb359aaa8c0871a64275b52662c179","bytes":8971,"sha256":"f6bb2e7e16787b34a3d6fd03b0f3a85bd6507cc314700ee5d6c088758206d7bf"}},{"ordinal":1,"offset":2751,"before":{"blob_sha":"f68fb84a4079c6b9bfbb2aad80255cac15684e57","bytes":60,"sha256":"04caf0b1940395ba710ef2ca91a419a3f2f8a16b7b8fcb33ff67a16e25c3bb50"},"after":{"blob_sha":"d27aeff46ab862be5e790fb982bd3dd46a1ff88d","bytes":172,"sha256":"f96184eb74fe11e76dac4d25e27456752beed6b14afe6bbef4c5d1fd3c647f43"},"complete_before":{"blob_sha":"e00e953835cb359aaa8c0871a64275b52662c179","bytes":8971,"sha256":"f6bb2e7e16787b34a3d6fd03b0f3a85bd6507cc314700ee5d6c088758206d7bf"},"complete_after":{"blob_sha":"e2e63ce757860349b376662bbc45125630be50e4","bytes":9083,"sha256":"602cd6ca754c77e943662e79fcf005d7348a56a4118e74d586c3981ede8969d0"}},{"ordinal":2,"offset":3996,"before":{"blob_sha":"07eab668cf4dda6b607a713a5b76efefd1428c18","bytes":63,"sha256":"eefc17f45ae9b2e57a6bce57ed4e8b68a00d40abf71cb08cc4af0e6d2ddcf309"},"after":{"blob_sha":"8f8edf4211dec41b63a3bd744085e3c2da168097","bytes":140,"sha256":"aa57c5974b969f8f0d7a5a5abbcf954a1c3de008f9fcdb0a3f5046c272599724"},"complete_before":{"blob_sha":"e2e63ce757860349b376662bbc45125630be50e4","bytes":9083,"sha256":"602cd6ca754c77e943662e79fcf005d7348a56a4118e74d586c3981ede8969d0"},"complete_after":{"blob_sha":"1822883e2a7cb01b642ffcf15f508acf0f2e35a1","bytes":9160,"sha256":"19ad08f6d5c30c1617aadea4a5ea08c8e33eca65d823dccd9df76b3feb8f6e5f"}}],"exact_edits":3,"whole_forward":true,"whole_inverse":true},{"name":"mse_scalar_broadcast_v1_word","before":null,"after":{"blob_sha":"35ed542eb71c167416f4f448f544533477bf0009","bytes":428,"sha256":"39006ed312fce5ff0ee1cd5050ba6177c5239888c572308fba194e13c83a46d5"},"before_ABI":null,"ABI":{"parameters":["mutbuf","u64","u64"],"results":["u64"],"effects":["read","trap","write"]},"normalized_ABI":{"parameters":["mutbuf","u64","u64"],"results":["u64"],"effects":["read","trap","write"]},"complete_edits":[],"exact_edits":0,"whole_forward":true,"whole_inverse":true},{"name":"mse_scalar_broadcast_v1_shape_matches","before":null,"after":{"blob_sha":"d2e886098a237e430b9bee2ca849027ae317ce2f","bytes":889,"sha256":"a7e1462e20566d1e9ed6ace50c0c4974e87c0cf4fdb2a0a1faba9212ceb260cf"},"before_ABI":null,"ABI":{"parameters":["mutbuf","u64","u64"],"results":["u64"],"effects":["read","trap","write"]},"normalized_ABI":{"parameters":["mutbuf","u64","u64"],"results":["u64"],"effects":["read","trap","write"]},"complete_edits":[],"exact_edits":0,"whole_forward":true,"whole_inverse":true},{"name":"mse_scalar_broadcast_v1_geometry","before":null,"after":{"blob_sha":"50cb41ed505e8816ed6e4da7bb31253c2cb429bf","bytes":395,"sha256":"2dbb128b059b233edc7221f3de10b425d17e9b77ddf4d1693e7e8fc9b6690d3f"},"before_ABI":null,"ABI":{"parameters":["mutbuf","u64","u64"],"results":["u64"],"effects":["read","trap","write"]},"normalized_ABI":{"parameters":["mutbuf","u64","u64"],"results":["u64"],"effects":["read","trap","write"]},"complete_edits":[],"exact_edits":0,"whole_forward":true,"whole_inverse":true},{"name":"mse_scalar_broadcast_v1_contribution_word","before":null,"after":{"blob_sha":"27b30b3e8e63fcdabb7c6262040de4e70dac9b9f","bytes":2446,"sha256":"ef13d56fa80ff93b1375b45734230d1b7b382bed0674c3cf91d1ad7158dd0e96"},"before_ABI":null,"ABI":{"parameters":["mutbuf","u64","u64","u64","u64"],"results":["u64"],"effects":["read","trap","write"]},"normalized_ABI":{"parameters":["mutbuf","u64","u64","u64","u64"],"results":["u64"],"effects":["read","trap","write"]},"complete_edits":[],"exact_edits":0,"whole_forward":true,"whole_inverse":true},{"name":"mse_scalar_broadcast_v1_contribution","before":null,"after":{"blob_sha":"28da2528f3470922922e741c7e8b0373f0b76699","bytes":4916,"sha256":"42519509feac4cf41c97864e4cb7f23a8fe5d92f8a273a10c69b795e24bf0b71"},"before_ABI":null,"ABI":{"parameters":["mutbuf","u64","u64","u64","u64","u64"],"results":["u64"],"effects":["read","trap","write"]},"normalized_ABI":{"parameters":["mutbuf","u64","u64","u64","u64","u64"],"results":["u64"],"effects":["read","trap","write"]},"complete_edits":[],"exact_edits":0,"whole_forward":true,"whole_inverse":true},{"name":"mse_scalar_broadcast_v1_contribution_cascade","before":null,"after":{"blob_sha":"1f6fc3ed652ca5538fb8d94eff08f6578d94e41a","bytes":5925,"sha256":"a759f7b78b43ec210f9602881bbf457211d1cff16d59b245d29ee59f214daf5f"},"before_ABI":null,"ABI":{"parameters":["mutbuf","u64","u64","u64","u64","u64","u64"],"results":["u64"],"effects":["read","trap","write"]},"normalized_ABI":{"parameters":["mutbuf","u64","u64","u64","u64","u64","u64"],"results":["u64"],"effects":["read","trap","write"]},"complete_edits":[],"exact_edits":0,"whole_forward":true,"whole_inverse":true},{"name":"mse_scalar_broadcast_v1_contribution_group","before":null,"after":{"blob_sha":"218b427f2ae5b4d1018dcf9c74c5de7b534089a7","bytes":2883,"sha256":"a424a8604a1ed49a73244766ef19e026c59d7bac98e587d759365c960d4aecd7"},"before_ABI":null,"ABI":{"parameters":["mutbuf","u64","u64","u64","u64","u64","u64"],"results":["u64"],"effects":["read","trap","write"]},"normalized_ABI":{"parameters":["mutbuf","u64","u64","u64","u64","u64","u64"],"results":["u64"],"effects":["read","trap","write"]},"complete_edits":[],"exact_edits":0,"whole_forward":true,"whole_inverse":true},{"name":"mse_scalar_broadcast_v1_contribution_sum","before":null,"after":{"blob_sha":"2d2798d7b5dea0bb6f47f614437190b57035e281","bytes":3788,"sha256":"59df1a112b70176ab07040f1b9f99c62248af0b21a31b8f08f215dad0bf856ee"},"before_ABI":null,"ABI":{"parameters":["mutbuf","u64","u64","u64","u64","u64"],"results":["u64"],"effects":["read","trap","write"]},"normalized_ABI":{"parameters":["mutbuf","u64","u64","u64","u64","u64"],"results":["u64"],"effects":["read","trap","write"]},"complete_edits":[],"exact_edits":0,"whole_forward":true,"whole_inverse":true}]''')
REPLACEMENTS = ["mse_f64_v1_square_word","mse_f64_v1_node_valid","mse_f64_reduction_v1_contribution","mse_f64_v1_make","mse_f64_reduction_v1_make"]
ADDITIONS = ["mse_scalar_broadcast_v1_word","mse_scalar_broadcast_v1_shape_matches","mse_scalar_broadcast_v1_geometry","mse_scalar_broadcast_v1_contribution_word","mse_scalar_broadcast_v1_contribution","mse_scalar_broadcast_v1_contribution_cascade","mse_scalar_broadcast_v1_contribution_group","mse_scalar_broadcast_v1_contribution_sum"]
CANDIDATE_ORDER = ["mse_scalar_broadcast_v1_word","mse_scalar_broadcast_v1_shape_matches","mse_scalar_broadcast_v1_geometry","mse_scalar_broadcast_v1_contribution_word","mse_scalar_broadcast_v1_contribution_cascade","mse_scalar_broadcast_v1_contribution_group","mse_scalar_broadcast_v1_contribution_sum","mse_scalar_broadcast_v1_contribution","mse_f64_v1_square_word","mse_f64_v1_node_valid","mse_f64_reduction_v1_contribution","mse_f64_v1_make","mse_f64_reduction_v1_make"]
PARENT_CONTRACT = BINDING["parent_contract"]
PARENT_CHECKER = BINDING["parent_checker"]
PARENT_INTERFACE = BINDING["parent_interface"]
PARENT_SOURCE = BINDING["parent_source"]
COMPONENT = BINDING["component"]
CANDIDATE = BINDING["candidate"]
PROOF_SCHEMA = "heptatorch.mse4005.scalar-broadcast-complete-parent-inverse.v1"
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
        need(type(edit) is dict and set(edit) == {"label","offset","before","after",
             "before_identity","after_identity"} and type(edit["label"]) is str
             and edit["label"] and type(edit["offset"]) is int,
             "exact authored complete-line edit fields: " + label)
        old = ascii_body(edit["before"], label + "/old")
        new = ascii_body(edit["after"], label + "/new")
        need(old and new and value.count(old) == 1, "one complete literal occurrence: " + label)
        at = value.index(old)
        need(at == edit["offset"] and full_identity(old) == edit["before_identity"]
             and full_identity(new) == edit["after_identity"],
             "exact literal coordinate and both complete fragment identities")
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
    need(binding == BINDING, "entire exact scalar-broadcast successor to immutable3997 loan binding")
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

def check_replacement_abi(name, before, after):
    need(name in REPLACEMENTS and declared_abi(before) == declared_abi(after),
         "all five complete original parameter/result/effect ABIs remain unchanged")
    return True

def describe_component(component, candidate_raw, builder):
    need(component["schema"] == "heptatorch.f64-mse-scalar-broadcast.function-component.v1"
         and component["status"] == "SOURCE_CANDIDATE_NOT_INTEGRATED_OR_EXECUTED"
         and component["source_only"] is True and component["native_execution"] is False
         and component["qualification"] is None
         and path_pin(component["parent"]["source_contract"]) == path_pin(PARENT_CONTRACT)
         and component["parent"]["source"] == {k:PARENT_SOURCE[k] for k in ("bytes","sha256")}
         and [r["name"] for r in component["replacements"]] == REPLACEMENTS
         and [r["name"] for r in component["additions"]] == ADDITIONS
         and component["moves"] == []
         and component["counts"] == dict(replacements=5,additions=8,moves=0,literal_edits=11),
         "fixed five-body scalar-broadcast SOURCE successor with eight complete helpers")
    scope = component["scope"]
    need(scope["dtype"] == 4 and scope["width"] == 8 and scope["ranks"] == [0,1,2,3,4]
         and scope["contiguous"] is True and scope["lanes"] == 4
         and scope["reference_threads"] == 1 and scope["max_numel"] == 16777216
         and scope["general_nonscalar_broadcast"] is False
         and scope["python_tensor_arithmetic"] is False,
         "same finite native floating dtype/rank/contiguity and reference arithmetic")
    whole(candidate_raw,CANDIDATE,"complete thirteen-body component corpus")
    before,after,rows = {},{},[]
    for row in component["replacements"]:
        name = row["name"]
        a,b = ascii_body(row["before"],name),ascii_body(row["after"],name)
        whole(a,row["before_identity"],name+"/before")
        whole(b,row["after_identity"],name+"/after")
        edits = exact_edits(a,b,row["edits"],name)
        ap,bp = builder.parse_source(HEADER+a),builder.parse_source(HEADER+b)
        aa,ba = abi(ap["signatures"][name]),abi(bp["signatures"][name])
        need(list(ap["definitions"]) == list(bp["definitions"]) == [name]
             and aa == ba == declared_abi(row["ABI"]),
             "complete actual before/after signatures preserve every original ABI")
        check_replacement_abi(name,aa,ba)
        before[name],after[name] = a,b
        rows.append(dict(name=name,before=full_identity(a),after=full_identity(b),
            before_ABI=aa,ABI=ba,normalized_ABI=ba,complete_edits=edits,
            exact_edits=len(edits),whole_forward=True,whole_inverse=True))
    for row in component["additions"]:
        name = row["name"]
        body = whole(ascii_body(row["body"],name),row["identity"],name+"/added")
        parsed = builder.parse_source(HEADER+body)
        actual = abi(parsed["signatures"][name])
        need(name not in after and list(parsed["definitions"]) == [name]
             and actual == declared_abi(row["ABI"]),
             "one complete new definition and its actual canonical typed ABI")
        after[name] = body
        rows.append(dict(name=name,before=None,after=full_identity(body),
            before_ABI=None,ABI=actual,normalized_ABI=actual,complete_edits=[],
            exact_edits=0,whole_forward=True,whole_inverse=True))
    need(set(after) == set(CANDIDATE_ORDER) and len(after) == len(CANDIDATE_ORDER) == 13
         and b"".join(after[n] for n in CANDIDATE_ORDER) == candidate_raw,
         "exact whole authored corpus, all thirteen definitions and their fixed order")
    need(rows == EXPECTED_FUNCTIONS and sum(r["exact_edits"] for r in rows) == 11,
         "all thirteen actual bodies and eleven literal forward/inverse edits")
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
         and len(new_order) == len(set(new_order)) == 4005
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
            check_replacement_abi(name,abi(prior["signatures"][name]),abi(current["signatures"][name]))
        else:
            need(current["signatures"][name] == prior["signatures"][name],
                 "every other complete original ABI is unchanged")
        if current["definitions"][name] != prior["definitions"][name]:
            changed.append(name)
    need(set(changed) == set(REPLACEMENTS),"exact five original body replacements")
    for row in component["replacements"]:
        name,unit = row["name"],row["unit"]
        span = dict(start=row["source_range"][0],end_exclusive=row["source_range"][1])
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
             and new_homes[name] == row["unit"]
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
    need(sum(r["before"] == r["after"] for r in unit_rows) == 61,
         "three changed and61 complete unchanged units")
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
        exact_edits=11,unchanged_original_functions=3992,replaced_original_functions=5,
        new_functions=8,old_function_moves=0,complete_moves=[],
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
         and value["exact_edits"] == 11 and value["unchanged_original_functions"] == 3992
         and value["replaced_original_functions"] == 5 and value["new_functions"] == 8
         and value["old_function_moves"] == 0 and value["complete_moves"] == []
         and value["whole_parent_inverse"] is True and value["whole_forward"] is True
         and value["original_parent_executed"] is False
         and value["current_native_qualification"] == "HOLD"
         and value["actual_native"] is False and value["actual_Torch"] is False,
         "entire new inverse proof, never actual qualification")
    rows = value["complete_unit_inverses"]
    need(len(rows) == 64 and sum(r["before"] == r["after"] for r in rows) == 61,
         "complete64 inverse with exactly61 whole unchanged units")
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
    directory = output/"complete-parent3997-loan-source"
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
    attempt.update(status="PASS_UNCHANGED3997_LOAN_SOURCE_WITH_ALL_ANCESTORS",
        parent_contract=PARENT_CONTRACT,parent_source=PARENT_SOURCE,
        relative_output="complete-parent3997-loan-source/source-report.json",
        exact_parent_inverse_completed_before_original_call=True,
        original_checker_bytes_unchanged=True,
        actual_current_compiler=False,actual_current_linker=False,
        actual_current_native=False,actual_current_Torch=False,
        current_native_image=None,old_image_qualification_transferred=False)
    return attempt

def validate_current_source_report(value, binding, original, parent, bind):
    validate_inverse_proof(value["complete_immediate_component_inverse"],binding)
    need(value["schema"] == "heptatorch.mse4005.scalar-broadcast-actual-python-source.v1"
         and value["status"] == "PASS_COMPLETE_MSE_SCALAR_BROADCAST_SOURCE_ONLY"
         and value["source"] == {k:binding["current_source"][k] for k in ("bytes","sha256")}
         and value["source_interface"] == binding["current_interface"],
         "one exact4005 SOURCE report")
    prior = value["complete_parent3997_loan_source"]
    original.validate_complete_source_report(prior["complete_report"],parent,bind)
    raw = original.encode(prior["complete_report"])
    need(identity(raw) == prior["complete_report_identity"]
         and full_identity(raw) == prior["complete_report_git_identity"]
         and prior["original_checker"] == prior["executed_checker"] == PARENT_CHECKER
         and prior["parent_contract"] == PARENT_CONTRACT and prior["parent_source"] == PARENT_SOURCE
         and prior["relative_output"] == "complete-parent3997-loan-source/source-report.json"
         and prior["status"] == "PASS_UNCHANGED3997_LOAN_SOURCE_WITH_ALL_ANCESTORS"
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
        ("complete_inputs","complete_inputs_after","complete_parent3997_loan_source"),"new4005-scalar-broadcast")
    compare_report_inputs(left,right,"new4005-scalar-broadcast")
    a,b = left["complete_parent3997_loan_source"],right["complete_parent3997_loan_source"]
    compare_fields(a,b,
        ("complete_report","complete_report_identity","complete_report_git_identity"),"parent3997")
    inherited = original.compare_complete_source_reports(
        a["complete_report"],b["complete_report"],parent,bind)
    need(inherited == dict(whole_current_SOURCE_reports_compared=True,
        whole_parent3997_SOURCE_reports_compared=True,
        whole_parent3991_SOURCE_reports_compared=True,
        whole_parent3963_SOURCE_reports_compared=True,
        whole_parent3960_and3940_SOURCE_reports_compared=True,
        excluded_only_per_run_physical_fields_and_derived_report_identities=True,
        all_source_identities_and_predicates_preserved=True,
        current_native_qualification="HOLD",old_image_qualification_transferred=False),
        "unchanged full3997 and all ancestor SOURCE comparisons")
    return dict(whole_current_SOURCE_reports_compared=True,
        whole_parent3997_loan_SOURCE_reports_compared=True,
        whole_parent3997_SOURCE_reports_compared=True,
        whole_parent3991_SOURCE_reports_compared=True,
        whole_parent3963_SOURCE_reports_compared=True,
        whole_parent3960_and3940_SOURCE_reports_compared=True,
        excluded_only_per_run_physical_fields_and_derived_report_identities=True,
        all_source_identities_and_predicates_preserved=True,
        current_native_qualification="HOLD",old_image_qualification_transferred=False)

