"""Exact3997 ->3991 body/unit inverse and unchanged parent SOURCE execution."""
import hashlib
import json
import os
from pathlib import PurePosixPath
import re
import stat
import traceback

BINDING = json.loads(r'''{"schema":"heptatorch.f64-mse-reductions.exact3991-parent-binding.v1","component":{"blob_sha":"f60c8d7240b4991a710b3b33d199514e23ef13f6","bytes":190322,"sha256":"16e36a344b04e536e30e1634767669c7a55e803863446177b72cff875613b039","path":"tools/current_runtime/main3908_f64_mse_reduction_component_v1/complete-function-component.json"},"candidate":{"blob_sha":"63edf40ea6c34b6e1e36c7caa87309b22096132a","bytes":76264,"sha256":"21f702b762a4feb769431f00add7476c8a45d18e0f88afac0f5e69da59822573","path":"tools/current_runtime/main3908_f64_mse_reduction_component_v1/candidate.hepta"},"parent_contract":{"blob_sha":"56ecec480c1a2f30fec7bf6eee2bb917b3f8557b","bytes":88763,"sha256":"daf3dd1f0fe646bade889833a6ee2e1c58e2f65829d67c198850b2e1f4c11ce8","path":"tools/current_runtime/main3908_unified_f64_mse_mean_v1/contract_imports.json"},"parent_checker":{"blob_sha":"cfac4ae1d1baa11ed7b830ecdb4420367b2a70bd","bytes":37330,"path":"tools/current_runtime/main3908_unified_f64_mse_mean_v1/check_source_imports.py","sha256":"baf3abbcc305e4f9977e64d1c868cf03cf51f2d62d264bd85fdf102a3db22c79"},"parent_interface":{"blob_sha":"75d22450324d44630b052baf74a51b18ef81cb51","bytes":340582,"path":"tools/current_runtime/main3908_unified_f64_mse_mean_v1/source-candidate-interface.json","sha256":"aa0c739fced75feb20fd1d00053caabcd61bb14cd822f6be662dbd1e37e8a49c"},"parent_source":{"blob_sha":"259af13d518f504a7855e5f636985cde2c797f29","bytes":13219091,"sha256":"af33a965d94e5757474dcc3d7c523d9b8066f699be9efd10f6551329c08f6e54"},"current_source":{"blob_sha":"ab52500747f9ddaa8dd1948425944e32719ea153","bytes":13248291,"sha256":"534790433692001bc6732e17eda1e07dba718a182b9cad21944fdb5e40a337f5"},"current_interface":{"blob_sha":"798bf3cfac545eb0d38131e4f825744419c73caa","bytes":292564,"sha256":"8322abc700e60f2e36a6837bcd800fb2d0197e053d8650d97000993406e82fdb","path":"tools/current_runtime/main3908_unified_f64_mse_reduction_v1/source-candidate-interface.json"},"current_plan":{"blob_sha":"c1ec20511c21add70a8786e7bdf9b6967e90859e","bytes":4390762,"sha256":"cabd9faf06d7fbcb6e8ee2d4f446097fd120c0dfcbe90e7063d90d26ce9c4988"},"current_units":[{"blob_sha":"bd552c2a9b063d5b4f77b20571647cb2273adeb8","bytes":23515,"name":"rng03","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/rng03.hepta","sha256":"7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865"},{"blob_sha":"d70ed7c051e3b1e8cd594af82779cfb5c22a2ffb","bytes":10059,"name":"main_callforward_3908_v1_00","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_00.hepta","sha256":"c1e985157997bf755b3f062b54eece84de9ff4a77ccbbb899aa16de4f2b91994"},{"blob_sha":"dd05d4ba414449c2587827ac4593943e9e1ae7c0","bytes":1060,"name":"main_callforward_3908_v1_01","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_01.hepta","sha256":"6cba889d9e4f891da17de2bf221934fface6ff41b85cf24bea1edc0842a07654"},{"blob_sha":"c3041a7745551c39704061611afcbfc3541af085","bytes":425250,"name":"main_callforward_3908_v1_02","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_02.hepta","sha256":"6909d77fe96c77a75e7b3bee8a6d9857d293929b7688d702a968cdb08aca4f88"},{"blob_sha":"2612b2350eb63045fd5f3ef116f41a09c58e88b9","bytes":374590,"name":"main_callforward_3908_v1_03","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_03.hepta","sha256":"c31e01a30395baedd556bce291b1a0c4e657ef0434f1f4d8ba1768f0428a6173"},{"blob_sha":"f1e555bceea5cbd7fab63f843b3817e5074f18d0","bytes":852,"name":"main_callforward_3908_v1_04","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_04.hepta","sha256":"fa44a3ba9c3e5c4d0bd8e6773d5976dd387b9b96460abb231ea697db715aef46"},{"blob_sha":"8ecf04e3f405f7714b2f254c913571cb25309260","bytes":2222,"name":"main_callforward_3908_v1_05","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_05.hepta","sha256":"c6408ca9a66d0bf4bd7fb61b23094cc5528c8a310e5f49d791056718888f3608"},{"blob_sha":"1eafb3e7a9ab0c5cf45e3687ca983e3735a94b43","bytes":551647,"name":"main_callforward_3908_v1_06","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_06.hepta","sha256":"b13da00cf04e55d41e3fcd0ab4273f7b1aca1bfc7d53e4c7287974a01db1390d"},{"blob_sha":"d9b73cbee3f1b1c4e9b6fa50ae8c1eaeb559381a","bytes":2366,"name":"main_callforward_3908_v1_07","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_07.hepta","sha256":"207f5642ee6dfdb29177ec633e832a48d93b3b5a86b3fb594b940993affe3900"},{"blob_sha":"f9788b96840b0bf71fa069f4d2d140491243b030","bytes":421144,"name":"main_callforward_3908_v1_08","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_08.hepta","sha256":"b1066f2529e0679ced829279c47072c2d998fa77c07611d258b3f294a55edabe"},{"blob_sha":"b2cb5abff7701f9bb1103b1c168b717314ed97a1","bytes":11163,"name":"main_callforward_3908_v1_09","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_09.hepta","sha256":"2b36a8c16f710e6aed57b4acc85021515ff3ff41af3c239b1bda7fd66165359d"},{"blob_sha":"59df31327010c42dcf638f7310db508c8306bc86","bytes":272187,"name":"main_callforward_3908_v1_10","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_10.hepta","sha256":"9addd823261770dc6e5b8d187d184d255d3e38b5a123f1fe09f634f7df9ea769"},{"blob_sha":"1147efa2f451ddd8a18592e9654b39aa9add69e4","bytes":1176,"name":"main_callforward_3908_v1_11","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_11.hepta","sha256":"5191c2a3d23697486d59f2185ef9dc127c0928f09dee379e56940726dfe0eede"},{"blob_sha":"f61dbfd2e01541181dec4dc9e1ab542b11fea119","bytes":509580,"name":"main_callforward_3908_v1_12","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_12.hepta","sha256":"06435c9339428cc9c1fb0444992fedfef78982afe6a6d953b11bf32b4f797114"},{"blob_sha":"cce8fa20497ba7c25c60a90a70f04d82239b0721","bytes":7936,"name":"main_callforward_3908_v1_13","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_13.hepta","sha256":"6418c90107114dccff82fcd811c5f379d484b21f6914d92c244df63350d978b2"},{"blob_sha":"3200c4c8cec342e2e622210d3f55b56547113e04","bytes":704,"name":"main_callforward_3908_v1_14","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_14.hepta","sha256":"98ea6a90c32a809f46c6f4566040f215b96cba41d26bd7fded3125847bdd0af7"},{"blob_sha":"cc02ad908cda8121f513fe779e840df3e46906e6","bytes":521654,"name":"main_callforward_3908_v1_15","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_15.hepta","sha256":"b64e025b3e46dcc82e841138db6384282a23915cb9e1d0397d820459b9e493bc"},{"blob_sha":"8fef6800362871fb42c5090bd2e49c144d7c6174","bytes":90901,"name":"main_callforward_3908_v1_16","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_16.hepta","sha256":"d8b82bd90ae52dbf4c6ad28fce20e3c651ddcf698373d7a2b54cf8df58e36c92"},{"blob_sha":"4c5e1017f14cb3bb789e4626342cc21a1e7b3b0a","bytes":145104,"name":"main_callforward_3908_v1_17","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_17.hepta","sha256":"c315ac4016737bb52838c625b6dc580fe423492085e7c49983d44714ea31a02e"},{"blob_sha":"5e1b8dea6d85e4e68865b9521e6d4b5d70eca2b5","bytes":35056,"name":"main_callforward_3908_v1_18","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_18.hepta","sha256":"b6df66f1334314de74b89646574ce61260107f9810465e8478ea8a029a74e902"},{"blob_sha":"d738d0185cb374933f5d701906fea32172ed4d98","bytes":298129,"name":"main_callforward_3908_v1_61","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_61.hepta","sha256":"6696e05d74a2fe453566ebf841e229e5fb10a8057d7be289909734d3e71372c0"},{"name":"main_callforward_3908_v1_19","path":"tools/current_runtime/main3908_unified_f64_mse_reduction_v1/units/main_callforward_3908_v1_19.hepta","blob_sha":"e379d36548e926a8e8f3c0240e4ae8340214d267","bytes":417944,"sha256":"f6043bcb92af482a647f3f6931bfbd4f3f6c078a2cc7b060322a397daabfbca3"},{"blob_sha":"0661c457b36120e4fddfc354d3b23360f120b69b","bytes":90161,"name":"main_callforward_3908_v1_20","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_20.hepta","sha256":"d6ed892e28e7334ed8284e79fa0d5d286bcdf8f543ad983e4d0ba74b917681bc"},{"blob_sha":"87920d9d4204a03bd0d2ac313aaa0a9e2ae8cac2","bytes":349491,"name":"main_callforward_3908_v1_21","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_21.hepta","sha256":"6ffddc7070635883dc66b598c374233b864905768c2c487957cdf24d67b881e5"},{"blob_sha":"07e054bca011bd9ab26ff60536833fb46938c49f","bytes":134840,"name":"main_callforward_3908_v1_22","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_22.hepta","sha256":"ccf8b9fa9583d68c2784baf666bfc7441f69892c64e35389d2ed72497663a2ca"},{"blob_sha":"6e32f2f7f182d0ccd69c90e0f3807e47a8d1f0e3","bytes":294122,"name":"main_callforward_3908_v1_23","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_23.hepta","sha256":"ff1d921a14bef65dbf91b2a026d4564dd5b3bac2a78fede1fb2443c1de88aee7"},{"blob_sha":"2b58736c8d37068931cbf72d6c5b4b1cc41a4dec","bytes":198453,"name":"main_callforward_3908_v1_24","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_24.hepta","sha256":"19e1af141c8b7fea62a79fb61d5b7bc0cad5b333a5d09938b72839079af6b37e"},{"blob_sha":"8e18e3986a39171c3a2d1f13fcdc11c8dfd7a0a2","bytes":231151,"name":"main_callforward_3908_v1_25","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_25.hepta","sha256":"8c3b7adb9d42a650b82d021e58fdd08b2af717a0e624dd7c6f22e3127835808e"},{"blob_sha":"d6ba8ab81c03452aebaf473acdc3e5e90922de2f","bytes":211286,"name":"main_callforward_3908_v1_26","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_26.hepta","sha256":"16f27e20c3b25bcf0e936a563db46cff8fbca4c276b82f0ff113bba70660362d"},{"blob_sha":"fa485b9f31f83d6729682d423bcebf9449d2ec52","bytes":334383,"name":"main_callforward_3908_v1_27","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_27.hepta","sha256":"f374fbf141f793353aa93af2157846988574f205629b48755caf3b47357ff11a"},{"blob_sha":"0bf5fa446f4fb49fe902416bd4c2366d1d95cc6d","bytes":257102,"name":"main_callforward_3908_v1_28","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_28.hepta","sha256":"29d3b2da9d30abcf999970418e167a1d27de4e0f801c90a74e128f62e046bb44"},{"blob_sha":"162a0e26252980eff7217aab7be6bc4b342746a0","bytes":76249,"name":"main_callforward_3908_v1_29","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_29.hepta","sha256":"66b5904b679ea4bb91ac86352888e06376c58bd0992e946eaecc28f4f8524298"},{"blob_sha":"abdedd376b3167836239f3f2435a774bf6a789e6","bytes":235875,"name":"main_callforward_3908_v1_30","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_30.hepta","sha256":"5cd5afc30e4eb390187c262ab093173976a6d26f4796e1071bc774610d91070c"},{"blob_sha":"c6097f088decadac9e73593e30ae71bef9fa059a","bytes":8511,"name":"main_callforward_3908_v1_31","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_31.hepta","sha256":"1d07a0cb451773ab189352ff6820ee6ff4e68a97ba956c82e183dccf5ae9872e"},{"blob_sha":"aac6eb99ef50954717b7e41c39fbfeca433797dd","bytes":360340,"name":"main_callforward_3908_v1_32","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_32.hepta","sha256":"c9a9bc515de4b97628585f0ad5183764af8f79af3793324321cda26523627c58"},{"blob_sha":"f3d7bc8e98abbedc5440feb188b006ad353c0de4","bytes":386548,"name":"main_callforward_3908_v1_33","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_33.hepta","sha256":"b9aff83377f78282eaa4c21c27a4c9cdd85e05ce7dd279e2f72c540c0fd832b9"},{"blob_sha":"6919fa7dc557093da4dac649c4b99d2249a72bb9","bytes":195545,"name":"main_callforward_3908_v1_34","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_34.hepta","sha256":"2e7b63a2d1625c07e5b2fddba2e27100d714db70a0ef97e84e31892a02f746b0"},{"blob_sha":"0c034a98c18fe9eade6d3912c892104a3835f526","bytes":197037,"name":"main_callforward_3908_v1_35","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_35.hepta","sha256":"db892380de9b0bd54661aa16b6dde51149a4fd3e8b7ad6d43ea41f5308ddd466"},{"blob_sha":"b2792a72686d644bef801d6936a9552bf813f283","bytes":373632,"name":"main_callforward_3908_v1_36","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_36.hepta","sha256":"a2d13bfd191dc200210b355e5c182ce071ac7536a99abe852cc48a1358ab3261"},{"blob_sha":"e39a62d5e0f14021466e2e266e01b0cb73675f5e","bytes":24404,"name":"main_callforward_3908_v1_37","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_37.hepta","sha256":"a420016965d229e000ff046086c3304b8b1982778304f953db7998732cde5a7a"},{"blob_sha":"698fef1bb39ca4d6013cf4dd1e9f23290dab58a0","bytes":191404,"name":"main_callforward_3908_v1_38","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_38.hepta","sha256":"39ebc5bb6865669f437bfc61b6be6b118caa1b592b2249570f653f5215275a6e"},{"blob_sha":"ee7ab810e7b1d6399dda26572863caa78ade3b8e","bytes":259675,"name":"main_callforward_3908_v1_39","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_39.hepta","sha256":"ee00d7d08486d515e279a3f664a7d49a6222c85e852f605d0fba56caf3fba51e"},{"blob_sha":"79075c682dfc3af8969df0976a0ad5d017cd57c9","bytes":169471,"name":"main_callforward_3908_v1_40","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_40.hepta","sha256":"ad83a77e41b580d326613f31a898b1a9b97b9a154fcbad4648fb12a7eb861bf7"},{"blob_sha":"b01b8eeabe6d5320d4594c9ac118fe2e5be9ded3","bytes":371085,"name":"main_callforward_3908_v1_41","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_41.hepta","sha256":"a1ff912fba42ffdbd78d9ee2a5039722a2c5954f5aef5edaaa88983ab8191ec6"},{"blob_sha":"4f3ff6bd4674fd2bc6e0f1d6d9e7c56070f36344","bytes":219148,"name":"main_callforward_3908_v1_42","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_42.hepta","sha256":"90774de102b1e8665af1f618c70a6435a10b7adbb0c2845af4f58c10a94a106e"},{"blob_sha":"71535b79b073ceb4fd5b59a108ed9c9d62e26ffa","bytes":214865,"name":"main_callforward_3908_v1_43","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_43.hepta","sha256":"0c9ae43bdd4901f76641c335dd22cfbbce75e94c7baf8dc55ce414072ee5faff"},{"blob_sha":"e64c83dbc99306003bb71733b1459e3fedafd522","bytes":307660,"name":"main_callforward_3908_v1_44","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_44.hepta","sha256":"f209486e5543685511deb6d0c9ba9982983df6bda41551ccfbd46bdf8167d4ba"},{"blob_sha":"79faf215a4756db0261e8fced1a5b8ba53f9e77d","bytes":87870,"name":"main_callforward_3908_v1_45","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_45.hepta","sha256":"8e6f4e6d9eefe69b33b7add69b29f5717eb1b4918c5d69a4bb50026853d3bc0b"},{"blob_sha":"22221eb016eea41c44e7f4d242b256f4456c92d6","bytes":360484,"name":"main_callforward_3908_v1_46","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_46.hepta","sha256":"26eec74072567dc83de7a388e5bbf0da0910346bf72dee88585e4080c84d405b"},{"blob_sha":"57316c1364b98983425cb35b935842d64b68adf8","bytes":300079,"name":"main_callforward_3908_v1_47","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_47.hepta","sha256":"f41688add8f14dc8dafbc69241b6d71dfacb9e6a192c991a21aa751990b5d2b3"},{"blob_sha":"6e99bf212deba83f8d582c0072607160d86d6b4a","bytes":241387,"name":"main_callforward_3908_v1_48","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_48.hepta","sha256":"963d976660b3f5d80cb360928f3927cf4d69f427173dcb4ef6edf1d09457c8fd"},{"name":"main_callforward_3908_v1_49","path":"tools/current_runtime/main3908_unified_f64_mse_reduction_v1/units/main_callforward_3908_v1_49.hepta","blob_sha":"a6c05877d9369f342e70e5437843d5cc05f584a8","bytes":373884,"sha256":"461d109f9873bb25a5208450522b37af91fba3c60cfb856fd9a347ac8ac7726b"},{"blob_sha":"0c0bcadd49d0f30da38a1368afe1bea59370aac0","bytes":281448,"name":"main_callforward_3908_v1_50","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_50.hepta","sha256":"574035491e8d3de502d3b8a867ecc74200dd7dd15be8c070bbb917afc2a60ede"},{"blob_sha":"6c6c933b55a5c421337ba73655fec4804dd117b4","bytes":251855,"name":"main_callforward_3908_v1_51","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_51.hepta","sha256":"2f5a7abe6ac8677b52df4bfe43c7afcd0f4d81dc5b6bee7dcf06754d6eea6a3d"},{"blob_sha":"7445f83dfa07a84cfe75e5ae38877451d9135546","bytes":283933,"name":"main_callforward_3908_v1_52","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_52.hepta","sha256":"68448f15652e810347c7577162da6bcc81c3ab9469b3d1155bbf0668cae6e4e8"},{"name":"main_callforward_3908_v1_53","path":"tools/current_runtime/main3908_unified_f64_mse_reduction_v1/units/main_callforward_3908_v1_53.hepta","blob_sha":"995bb5c53da89c891e2231a756278581931908f8","bytes":179161,"sha256":"f6ae9c6b878ac3237c770914337ebfc36bba1236fd7d5a7b43f0793eb66d4370"},{"blob_sha":"1ef32b04a38373c3fe2cc40a8f2fe91a17e71e20","bytes":270875,"name":"main_callforward_3908_v1_54","path":"tools/current_runtime/main3908_unified_f64_mse_mean_v1/units/main_callforward_3908_v1_54.hepta","sha256":"8e0e8a59fc38efae5a7f129761b5f8ff0b3f13b4af2b66ef1dc09b4708128e30"},{"blob_sha":"e715ef5447cf7ea3e738bc9cbb4038831f715ed6","bytes":298832,"name":"main_callforward_3908_v1_55","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_55.hepta","sha256":"fba717a8503192e03229a459211c0942a52ce420bec201ad8d41d8dd40067f5c"},{"blob_sha":"dd3e9dfa7bfd9593c8abbaa22295ee9627c4a68d","bytes":342163,"name":"main_callforward_3908_v1_56","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_56.hepta","sha256":"867a51cfa993ee24c273061dd64ec12690ed0315cb9f1b6af89033741db81bc7"},{"blob_sha":"346b67f038779e8fcf9b7c0b1550558b12b0ccde","bytes":310949,"name":"main_callforward_3908_v1_57","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_57.hepta","sha256":"49963634f323b65e30f50438b30e9d3c7607c5f75f7f9bb9af613fa2d47138dc"},{"blob_sha":"9675fa879f4797749830fd27be28f6e8e5d37a38","bytes":224618,"name":"main_callforward_3908_v1_58","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_58.hepta","sha256":"397a38850f32b057221488aa0fdaf13a578194324ffdb71deaa990e339b32e4e"},{"blob_sha":"ad7caf09f8aebc1795cc247b554145f0b810f644","bytes":82796,"name":"main_callforward_3908_v1_59","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_59.hepta","sha256":"da2c28072574e3fcd06358674463d91f0db5bc1ce9ea57e66acfe1918b3acd2d"},{"name":"main_callforward_3908_v1_60","path":"tools/current_runtime/main3908_unified_f64_mse_reduction_v1/units/main_callforward_3908_v1_60.hepta","blob_sha":"67be027278d1e5b8dbfa3b81c7caa1087ae1ce24","bytes":236075,"sha256":"2ea8bf40533663f20846d0759f4977a2237087fe2a0756201aa77944f6d42ba4"},{"blob_sha":"e13e41741953fbf0e00f2c330bebcf660b8c57ed","bytes":26483,"name":"owners","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/owners.hepta","sha256":"09274f88c68676e369501fbd3883a1799bea857786e6a962dfb8dfb4b177cc19"}],"parent_units":[{"blob_sha":"bd552c2a9b063d5b4f77b20571647cb2273adeb8","bytes":23515,"name":"rng03","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/rng03.hepta","sha256":"7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865"},{"blob_sha":"d70ed7c051e3b1e8cd594af82779cfb5c22a2ffb","bytes":10059,"name":"main_callforward_3908_v1_00","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_00.hepta","sha256":"c1e985157997bf755b3f062b54eece84de9ff4a77ccbbb899aa16de4f2b91994"},{"blob_sha":"dd05d4ba414449c2587827ac4593943e9e1ae7c0","bytes":1060,"name":"main_callforward_3908_v1_01","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_01.hepta","sha256":"6cba889d9e4f891da17de2bf221934fface6ff41b85cf24bea1edc0842a07654"},{"blob_sha":"c3041a7745551c39704061611afcbfc3541af085","bytes":425250,"name":"main_callforward_3908_v1_02","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_02.hepta","sha256":"6909d77fe96c77a75e7b3bee8a6d9857d293929b7688d702a968cdb08aca4f88"},{"blob_sha":"2612b2350eb63045fd5f3ef116f41a09c58e88b9","bytes":374590,"name":"main_callforward_3908_v1_03","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_03.hepta","sha256":"c31e01a30395baedd556bce291b1a0c4e657ef0434f1f4d8ba1768f0428a6173"},{"blob_sha":"f1e555bceea5cbd7fab63f843b3817e5074f18d0","bytes":852,"name":"main_callforward_3908_v1_04","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_04.hepta","sha256":"fa44a3ba9c3e5c4d0bd8e6773d5976dd387b9b96460abb231ea697db715aef46"},{"blob_sha":"8ecf04e3f405f7714b2f254c913571cb25309260","bytes":2222,"name":"main_callforward_3908_v1_05","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_05.hepta","sha256":"c6408ca9a66d0bf4bd7fb61b23094cc5528c8a310e5f49d791056718888f3608"},{"blob_sha":"1eafb3e7a9ab0c5cf45e3687ca983e3735a94b43","bytes":551647,"name":"main_callforward_3908_v1_06","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_06.hepta","sha256":"b13da00cf04e55d41e3fcd0ab4273f7b1aca1bfc7d53e4c7287974a01db1390d"},{"blob_sha":"d9b73cbee3f1b1c4e9b6fa50ae8c1eaeb559381a","bytes":2366,"name":"main_callforward_3908_v1_07","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_07.hepta","sha256":"207f5642ee6dfdb29177ec633e832a48d93b3b5a86b3fb594b940993affe3900"},{"blob_sha":"f9788b96840b0bf71fa069f4d2d140491243b030","bytes":421144,"name":"main_callforward_3908_v1_08","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_08.hepta","sha256":"b1066f2529e0679ced829279c47072c2d998fa77c07611d258b3f294a55edabe"},{"blob_sha":"b2cb5abff7701f9bb1103b1c168b717314ed97a1","bytes":11163,"name":"main_callforward_3908_v1_09","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_09.hepta","sha256":"2b36a8c16f710e6aed57b4acc85021515ff3ff41af3c239b1bda7fd66165359d"},{"blob_sha":"59df31327010c42dcf638f7310db508c8306bc86","bytes":272187,"name":"main_callforward_3908_v1_10","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_10.hepta","sha256":"9addd823261770dc6e5b8d187d184d255d3e38b5a123f1fe09f634f7df9ea769"},{"blob_sha":"1147efa2f451ddd8a18592e9654b39aa9add69e4","bytes":1176,"name":"main_callforward_3908_v1_11","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_11.hepta","sha256":"5191c2a3d23697486d59f2185ef9dc127c0928f09dee379e56940726dfe0eede"},{"blob_sha":"f61dbfd2e01541181dec4dc9e1ab542b11fea119","bytes":509580,"name":"main_callforward_3908_v1_12","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_12.hepta","sha256":"06435c9339428cc9c1fb0444992fedfef78982afe6a6d953b11bf32b4f797114"},{"blob_sha":"cce8fa20497ba7c25c60a90a70f04d82239b0721","bytes":7936,"name":"main_callforward_3908_v1_13","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_13.hepta","sha256":"6418c90107114dccff82fcd811c5f379d484b21f6914d92c244df63350d978b2"},{"blob_sha":"3200c4c8cec342e2e622210d3f55b56547113e04","bytes":704,"name":"main_callforward_3908_v1_14","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_14.hepta","sha256":"98ea6a90c32a809f46c6f4566040f215b96cba41d26bd7fded3125847bdd0af7"},{"blob_sha":"cc02ad908cda8121f513fe779e840df3e46906e6","bytes":521654,"name":"main_callforward_3908_v1_15","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_15.hepta","sha256":"b64e025b3e46dcc82e841138db6384282a23915cb9e1d0397d820459b9e493bc"},{"blob_sha":"8fef6800362871fb42c5090bd2e49c144d7c6174","bytes":90901,"name":"main_callforward_3908_v1_16","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_16.hepta","sha256":"d8b82bd90ae52dbf4c6ad28fce20e3c651ddcf698373d7a2b54cf8df58e36c92"},{"blob_sha":"4c5e1017f14cb3bb789e4626342cc21a1e7b3b0a","bytes":145104,"name":"main_callforward_3908_v1_17","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_17.hepta","sha256":"c315ac4016737bb52838c625b6dc580fe423492085e7c49983d44714ea31a02e"},{"blob_sha":"5e1b8dea6d85e4e68865b9521e6d4b5d70eca2b5","bytes":35056,"name":"main_callforward_3908_v1_18","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_18.hepta","sha256":"b6df66f1334314de74b89646574ce61260107f9810465e8478ea8a029a74e902"},{"blob_sha":"d738d0185cb374933f5d701906fea32172ed4d98","bytes":298129,"name":"main_callforward_3908_v1_61","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_61.hepta","sha256":"6696e05d74a2fe453566ebf841e229e5fb10a8057d7be289909734d3e71372c0"},{"blob_sha":"674150eb6f19065b1e69a7929b39b59d48a78278","bytes":414616,"name":"main_callforward_3908_v1_19","path":"tools/current_runtime/main3908_unified_f64_mse_mean_v1/units/main_callforward_3908_v1_19.hepta","sha256":"641789a40f5608cd2a5a2c9c42e04aa4303c6660eb21e9a2b0824b0b7f04a753"},{"blob_sha":"0661c457b36120e4fddfc354d3b23360f120b69b","bytes":90161,"name":"main_callforward_3908_v1_20","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_20.hepta","sha256":"d6ed892e28e7334ed8284e79fa0d5d286bcdf8f543ad983e4d0ba74b917681bc"},{"blob_sha":"87920d9d4204a03bd0d2ac313aaa0a9e2ae8cac2","bytes":349491,"name":"main_callforward_3908_v1_21","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_21.hepta","sha256":"6ffddc7070635883dc66b598c374233b864905768c2c487957cdf24d67b881e5"},{"blob_sha":"07e054bca011bd9ab26ff60536833fb46938c49f","bytes":134840,"name":"main_callforward_3908_v1_22","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_22.hepta","sha256":"ccf8b9fa9583d68c2784baf666bfc7441f69892c64e35389d2ed72497663a2ca"},{"blob_sha":"6e32f2f7f182d0ccd69c90e0f3807e47a8d1f0e3","bytes":294122,"name":"main_callforward_3908_v1_23","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_23.hepta","sha256":"ff1d921a14bef65dbf91b2a026d4564dd5b3bac2a78fede1fb2443c1de88aee7"},{"blob_sha":"2b58736c8d37068931cbf72d6c5b4b1cc41a4dec","bytes":198453,"name":"main_callforward_3908_v1_24","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_24.hepta","sha256":"19e1af141c8b7fea62a79fb61d5b7bc0cad5b333a5d09938b72839079af6b37e"},{"blob_sha":"8e18e3986a39171c3a2d1f13fcdc11c8dfd7a0a2","bytes":231151,"name":"main_callforward_3908_v1_25","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_25.hepta","sha256":"8c3b7adb9d42a650b82d021e58fdd08b2af717a0e624dd7c6f22e3127835808e"},{"blob_sha":"d6ba8ab81c03452aebaf473acdc3e5e90922de2f","bytes":211286,"name":"main_callforward_3908_v1_26","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_26.hepta","sha256":"16f27e20c3b25bcf0e936a563db46cff8fbca4c276b82f0ff113bba70660362d"},{"blob_sha":"fa485b9f31f83d6729682d423bcebf9449d2ec52","bytes":334383,"name":"main_callforward_3908_v1_27","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_27.hepta","sha256":"f374fbf141f793353aa93af2157846988574f205629b48755caf3b47357ff11a"},{"blob_sha":"0bf5fa446f4fb49fe902416bd4c2366d1d95cc6d","bytes":257102,"name":"main_callforward_3908_v1_28","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_28.hepta","sha256":"29d3b2da9d30abcf999970418e167a1d27de4e0f801c90a74e128f62e046bb44"},{"blob_sha":"162a0e26252980eff7217aab7be6bc4b342746a0","bytes":76249,"name":"main_callforward_3908_v1_29","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_29.hepta","sha256":"66b5904b679ea4bb91ac86352888e06376c58bd0992e946eaecc28f4f8524298"},{"blob_sha":"abdedd376b3167836239f3f2435a774bf6a789e6","bytes":235875,"name":"main_callforward_3908_v1_30","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_30.hepta","sha256":"5cd5afc30e4eb390187c262ab093173976a6d26f4796e1071bc774610d91070c"},{"blob_sha":"c6097f088decadac9e73593e30ae71bef9fa059a","bytes":8511,"name":"main_callforward_3908_v1_31","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_31.hepta","sha256":"1d07a0cb451773ab189352ff6820ee6ff4e68a97ba956c82e183dccf5ae9872e"},{"blob_sha":"aac6eb99ef50954717b7e41c39fbfeca433797dd","bytes":360340,"name":"main_callforward_3908_v1_32","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_32.hepta","sha256":"c9a9bc515de4b97628585f0ad5183764af8f79af3793324321cda26523627c58"},{"blob_sha":"f3d7bc8e98abbedc5440feb188b006ad353c0de4","bytes":386548,"name":"main_callforward_3908_v1_33","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_33.hepta","sha256":"b9aff83377f78282eaa4c21c27a4c9cdd85e05ce7dd279e2f72c540c0fd832b9"},{"blob_sha":"6919fa7dc557093da4dac649c4b99d2249a72bb9","bytes":195545,"name":"main_callforward_3908_v1_34","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_34.hepta","sha256":"2e7b63a2d1625c07e5b2fddba2e27100d714db70a0ef97e84e31892a02f746b0"},{"blob_sha":"0c034a98c18fe9eade6d3912c892104a3835f526","bytes":197037,"name":"main_callforward_3908_v1_35","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_35.hepta","sha256":"db892380de9b0bd54661aa16b6dde51149a4fd3e8b7ad6d43ea41f5308ddd466"},{"blob_sha":"b2792a72686d644bef801d6936a9552bf813f283","bytes":373632,"name":"main_callforward_3908_v1_36","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_36.hepta","sha256":"a2d13bfd191dc200210b355e5c182ce071ac7536a99abe852cc48a1358ab3261"},{"blob_sha":"e39a62d5e0f14021466e2e266e01b0cb73675f5e","bytes":24404,"name":"main_callforward_3908_v1_37","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_37.hepta","sha256":"a420016965d229e000ff046086c3304b8b1982778304f953db7998732cde5a7a"},{"blob_sha":"698fef1bb39ca4d6013cf4dd1e9f23290dab58a0","bytes":191404,"name":"main_callforward_3908_v1_38","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_38.hepta","sha256":"39ebc5bb6865669f437bfc61b6be6b118caa1b592b2249570f653f5215275a6e"},{"blob_sha":"ee7ab810e7b1d6399dda26572863caa78ade3b8e","bytes":259675,"name":"main_callforward_3908_v1_39","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_39.hepta","sha256":"ee00d7d08486d515e279a3f664a7d49a6222c85e852f605d0fba56caf3fba51e"},{"blob_sha":"79075c682dfc3af8969df0976a0ad5d017cd57c9","bytes":169471,"name":"main_callforward_3908_v1_40","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_40.hepta","sha256":"ad83a77e41b580d326613f31a898b1a9b97b9a154fcbad4648fb12a7eb861bf7"},{"blob_sha":"b01b8eeabe6d5320d4594c9ac118fe2e5be9ded3","bytes":371085,"name":"main_callforward_3908_v1_41","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_41.hepta","sha256":"a1ff912fba42ffdbd78d9ee2a5039722a2c5954f5aef5edaaa88983ab8191ec6"},{"blob_sha":"4f3ff6bd4674fd2bc6e0f1d6d9e7c56070f36344","bytes":219148,"name":"main_callforward_3908_v1_42","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_42.hepta","sha256":"90774de102b1e8665af1f618c70a6435a10b7adbb0c2845af4f58c10a94a106e"},{"blob_sha":"71535b79b073ceb4fd5b59a108ed9c9d62e26ffa","bytes":214865,"name":"main_callforward_3908_v1_43","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_43.hepta","sha256":"0c9ae43bdd4901f76641c335dd22cfbbce75e94c7baf8dc55ce414072ee5faff"},{"blob_sha":"e64c83dbc99306003bb71733b1459e3fedafd522","bytes":307660,"name":"main_callforward_3908_v1_44","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_44.hepta","sha256":"f209486e5543685511deb6d0c9ba9982983df6bda41551ccfbd46bdf8167d4ba"},{"blob_sha":"79faf215a4756db0261e8fced1a5b8ba53f9e77d","bytes":87870,"name":"main_callforward_3908_v1_45","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_45.hepta","sha256":"8e6f4e6d9eefe69b33b7add69b29f5717eb1b4918c5d69a4bb50026853d3bc0b"},{"blob_sha":"22221eb016eea41c44e7f4d242b256f4456c92d6","bytes":360484,"name":"main_callforward_3908_v1_46","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_46.hepta","sha256":"26eec74072567dc83de7a388e5bbf0da0910346bf72dee88585e4080c84d405b"},{"blob_sha":"57316c1364b98983425cb35b935842d64b68adf8","bytes":300079,"name":"main_callforward_3908_v1_47","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_47.hepta","sha256":"f41688add8f14dc8dafbc69241b6d71dfacb9e6a192c991a21aa751990b5d2b3"},{"blob_sha":"6e99bf212deba83f8d582c0072607160d86d6b4a","bytes":241387,"name":"main_callforward_3908_v1_48","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_48.hepta","sha256":"963d976660b3f5d80cb360928f3927cf4d69f427173dcb4ef6edf1d09457c8fd"},{"blob_sha":"7039fce76d8116e24c5134e132ffb5eb75cc6d99","bytes":366975,"name":"main_callforward_3908_v1_49","path":"tools/current_runtime/main3908_unified_f64_mse_mean_v1/units/main_callforward_3908_v1_49.hepta","sha256":"05c198e9b417118d84cc8855de77f833b112e97ad30206fb4c0046543bbe0fe9"},{"blob_sha":"0c0bcadd49d0f30da38a1368afe1bea59370aac0","bytes":281448,"name":"main_callforward_3908_v1_50","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_50.hepta","sha256":"574035491e8d3de502d3b8a867ecc74200dd7dd15be8c070bbb917afc2a60ede"},{"blob_sha":"6c6c933b55a5c421337ba73655fec4804dd117b4","bytes":251855,"name":"main_callforward_3908_v1_51","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_51.hepta","sha256":"2f5a7abe6ac8677b52df4bfe43c7afcd0f4d81dc5b6bee7dcf06754d6eea6a3d"},{"blob_sha":"7445f83dfa07a84cfe75e5ae38877451d9135546","bytes":283933,"name":"main_callforward_3908_v1_52","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_52.hepta","sha256":"68448f15652e810347c7577162da6bcc81c3ab9469b3d1155bbf0668cae6e4e8"},{"blob_sha":"8eae2cda35c4be33d508eea8500bab351df22140","bytes":163987,"name":"main_callforward_3908_v1_53","path":"tools/current_runtime/main3908_unified_f64_mse_mean_v1/units/main_callforward_3908_v1_53.hepta","sha256":"1d5fbdefd4840a00d6660979d5ff824b50f4032e94a449791b4fd32fef22597c"},{"blob_sha":"1ef32b04a38373c3fe2cc40a8f2fe91a17e71e20","bytes":270875,"name":"main_callforward_3908_v1_54","path":"tools/current_runtime/main3908_unified_f64_mse_mean_v1/units/main_callforward_3908_v1_54.hepta","sha256":"8e0e8a59fc38efae5a7f129761b5f8ff0b3f13b4af2b66ef1dc09b4708128e30"},{"blob_sha":"e715ef5447cf7ea3e738bc9cbb4038831f715ed6","bytes":298832,"name":"main_callforward_3908_v1_55","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_55.hepta","sha256":"fba717a8503192e03229a459211c0942a52ce420bec201ad8d41d8dd40067f5c"},{"blob_sha":"dd3e9dfa7bfd9593c8abbaa22295ee9627c4a68d","bytes":342163,"name":"main_callforward_3908_v1_56","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_56.hepta","sha256":"867a51cfa993ee24c273061dd64ec12690ed0315cb9f1b6af89033741db81bc7"},{"blob_sha":"346b67f038779e8fcf9b7c0b1550558b12b0ccde","bytes":310949,"name":"main_callforward_3908_v1_57","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_57.hepta","sha256":"49963634f323b65e30f50438b30e9d3c7607c5f75f7f9bb9af613fa2d47138dc"},{"blob_sha":"9675fa879f4797749830fd27be28f6e8e5d37a38","bytes":224618,"name":"main_callforward_3908_v1_58","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_58.hepta","sha256":"397a38850f32b057221488aa0fdaf13a578194324ffdb71deaa990e339b32e4e"},{"blob_sha":"ad7caf09f8aebc1795cc247b554145f0b810f644","bytes":82796,"name":"main_callforward_3908_v1_59","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_59.hepta","sha256":"da2c28072574e3fcd06358674463d91f0db5bc1ce9ea57e66acfe1918b3acd2d"},{"blob_sha":"c19015d3b68ca064c52ba74ca0ff892be05fd3ee","bytes":231199,"name":"main_callforward_3908_v1_60","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_60.hepta","sha256":"76ababc45639fe4fbae3b19509f418ee8b68c9dca6b3466aab93b4a32eb208dc"},{"blob_sha":"e13e41741953fbf0e00f2c330bebcf660b8c57ed","bytes":26483,"name":"owners","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/owners.hepta","sha256":"09274f88c68676e369501fbd3883a1799bea857786e6a962dfb8dfb4b177cc19"}]}''')
EXPECTED_FUNCTIONS = json.loads(r'''[{"name":"mse_f64_v1_node_valid","before":{"blob_sha":"00f50f32918058b4d1af996a4859e77ed0d3ff4b","bytes":16188,"sha256":"565dbd2d23f4b488e636813b093cf1ea018703ecf6f8cc04493f21cd6b06784e"},"after":{"blob_sha":"a545718cf514e736578e5832860278eefdeef24c","bytes":17758,"sha256":"4ee534330a6741ffac0188e76cab2e3ff81c89f56065dc77143d53009841c04a"},"ABI":{"parameters":["mutbuf","u64"],"results":["u64"],"effects":["read","trap","write"]},"normalized_ABI":{"parameters":["mutbuf","u64"],"results":["u64"],"effects":["read","trap","write"]},"complete_edits":[{"ordinal":0,"offset":965,"before":{"blob_sha":"5fa7436faf5db0a8595bfe10f980f29aea2bfa93","bytes":28,"sha256":"567ced3b7856b8770e7bad52c0321f447bf5534fe5fd2a5715efe8e8bde81483"},"after":{"blob_sha":"b5d8505ffa7926c458c224f5ebf4334a2af59892","bytes":27,"sha256":"fc62eec6564ab10025adf5614af4066b6c23c07f4798953792129f9d061669f9"},"complete_before":{"blob_sha":"00f50f32918058b4d1af996a4859e77ed0d3ff4b","bytes":16188,"sha256":"565dbd2d23f4b488e636813b093cf1ea018703ecf6f8cc04493f21cd6b06784e"},"complete_after":{"blob_sha":"5be39c1c607c4c120eaa7ef6ee9e6496659dd47b","bytes":16187,"sha256":"16e6e864c8d7245d8126c94515c5e9662710765f9a0beb02ef3ae0716610ed38"}},{"ordinal":1,"offset":9939,"before":{"blob_sha":"45a7ed0cde4aaf5368cfacec990c3e5ceabb1e32","bytes":102,"sha256":"3ab2119cf3eb0ff2c1e02a6a9a3cf95c4770f0390b064c3372850b2641ca9003"},"after":{"blob_sha":"63304af54171da5f0ca166460c8eb5215deea7be","bytes":443,"sha256":"b89f35fd08031c5a43ba9c4a6d859000d23ffa6ca11ca3ddc535e1895d793712"},"complete_before":{"blob_sha":"5be39c1c607c4c120eaa7ef6ee9e6496659dd47b","bytes":16187,"sha256":"16e6e864c8d7245d8126c94515c5e9662710765f9a0beb02ef3ae0716610ed38"},"complete_after":{"blob_sha":"d952c44b03e348b423748b9f28c7aab14ced9508","bytes":16528,"sha256":"b741e505969e23a896bb4b9865384fb574460e45e32b0d396d31eb970cd477a8"}},{"ordinal":2,"offset":14986,"before":{"blob_sha":"de08c1d460aba701bb8716ebcbfb46dd1d412e04","bytes":77,"sha256":"61783a08f6169b43ac5d37fa56a22baa2a2462c9101d534493c2c844c709ab7a"},"after":{"blob_sha":"410203aec4e329f69c431aefe81758542691ce13","bytes":1307,"sha256":"0f503338236940c58faf71194208cda1e032b3cb0cbe3655bd5343560907853f"},"complete_before":{"blob_sha":"d952c44b03e348b423748b9f28c7aab14ced9508","bytes":16528,"sha256":"b741e505969e23a896bb4b9865384fb574460e45e32b0d396d31eb970cd477a8"},"complete_after":{"blob_sha":"a545718cf514e736578e5832860278eefdeef24c","bytes":17758,"sha256":"4ee534330a6741ffac0188e76cab2e3ff81c89f56065dc77143d53009841c04a"}}],"exact_edits":3,"whole_forward":true,"whole_inverse":true},{"name":"mse_f64_v1_apply_mse","before":{"blob_sha":"99f0072d5b5750a5c5f17bc27c9f073ec0046fe1","bytes":3137,"sha256":"ec7ccd0f24c0aec4e2bf1197ca0e60f4dfb4db0943464c71f33e9e3d98c5e22b"},"after":{"blob_sha":"6ad33a62d312c0a7ec9b9bf66c16e9bb8e5fdcae","bytes":3178,"sha256":"b1d3ad5d183bc02f091f8b6eb9cf6d6846a480ad816d74d089eddc6a53af4c6b"},"ABI":{"parameters":["mutbuf","u64","u64","u64","u64"],"results":["u64"],"effects":["read","trap","write"]},"normalized_ABI":{"parameters":["mutbuf","u64","u64","u64","u64"],"results":["u64"],"effects":["read","trap","write"]},"complete_edits":[{"ordinal":0,"offset":973,"before":{"blob_sha":"423b3e9f3741f459358c1e1047afe2cd985bd198","bytes":90,"sha256":"c5dfd6e29479acd8665b6611cbf15e7b54d834bc7c5e2e8bda9daef0500395ef"},"after":{"blob_sha":"8ae6b21eeeaeeb101a32e536a61f9a5baa3461b3","bytes":110,"sha256":"161eb87a0122599216ec74e83e21591ff0afe54b6501aedaeb565a7ea0603fe3"},"complete_before":{"blob_sha":"99f0072d5b5750a5c5f17bc27c9f073ec0046fe1","bytes":3137,"sha256":"ec7ccd0f24c0aec4e2bf1197ca0e60f4dfb4db0943464c71f33e9e3d98c5e22b"},"complete_after":{"blob_sha":"84bb76051ef8432481bcfaf98e23da7433081356","bytes":3157,"sha256":"b8b81a2aa8eadca87f025412b447ed35ddaaa57043f79d6b1157629752bdaa9d"}},{"ordinal":1,"offset":2219,"before":{"blob_sha":"624f309410aeb22fb004914f32e019d2936375d5","bytes":94,"sha256":"6d2739cf78214419233f6edd6649050cfb43f158105d1c6fe3a50d490eb34401"},"after":{"blob_sha":"a457c054c69cea555426831ccb7e02d27856a296","bytes":115,"sha256":"98335ceac1ef175b2081c64662f29c232c44e4abf36660e1c6fbaa82b676fc10"},"complete_before":{"blob_sha":"84bb76051ef8432481bcfaf98e23da7433081356","bytes":3157,"sha256":"b8b81a2aa8eadca87f025412b447ed35ddaaa57043f79d6b1157629752bdaa9d"},"complete_after":{"blob_sha":"6ad33a62d312c0a7ec9b9bf66c16e9bb8e5fdcae","bytes":3178,"sha256":"b1d3ad5d183bc02f091f8b6eb9cf6d6846a480ad816d74d089eddc6a53af4c6b"}}],"exact_edits":2,"whole_forward":true,"whole_inverse":true},{"name":"mse_f64_v1_backward","before":{"blob_sha":"7c910ea14947fd646c6063157cf3a03614e1bea4","bytes":6050,"sha256":"178d263153093452bfb7d9db813321f760531de2000c3364d5ec4129de323fce"},"after":{"blob_sha":"0c2420882287f7db085bb3afc84d2791dad2bd18","bytes":6641,"sha256":"b1fc8272db36f28d8d5bdbf05c21fa8aa907a738f88a976c541238875259c34d"},"ABI":{"parameters":["mutbuf","u64","u64","u64"],"results":["u64"],"effects":["read","trap","write"]},"normalized_ABI":{"parameters":["mutbuf","u64","u64","u64"],"results":["u64"],"effects":["read","trap","write"]},"complete_edits":[{"ordinal":0,"offset":765,"before":{"blob_sha":"f447d2c6d3b770e21fae7c02bf482c875f47d4c4","bytes":151,"sha256":"6003aeff948cf3e60734dfe046eb70f7d3f2df6d49ca8f15cb6646f258906b50"},"after":{"blob_sha":"384b497621abb889fcca14eb3b1253e7e5d79497","bytes":742,"sha256":"0a2bea8b2f50170f1222e75d927b2cf4d9594383dabbad9366277849e48a0285"},"complete_before":{"blob_sha":"7c910ea14947fd646c6063157cf3a03614e1bea4","bytes":6050,"sha256":"178d263153093452bfb7d9db813321f760531de2000c3364d5ec4129de323fce"},"complete_after":{"blob_sha":"0c2420882287f7db085bb3afc84d2791dad2bd18","bytes":6641,"sha256":"b1fc8272db36f28d8d5bdbf05c21fa8aa907a738f88a976c541238875259c34d"}}],"exact_edits":1,"whole_forward":true,"whole_inverse":true},{"name":"f64ad_node_valid","before":{"blob_sha":"cf3ccf532e2789dd5861e87aae84a15a8e09454e","bytes":20905,"sha256":"af7aa71816dc99367fcd4da1e9542d2d09c86b80690378b9ad5ee2f794c56088"},"after":{"blob_sha":"70fef466f8d9d54ea07c8084cf4662fb49628b5e","bytes":21300,"sha256":"b5476aa3c204084250b47cb04e068443fcf4925fa88409715fa99d1c5efd8b35"},"ABI":{"parameters":["mutbuf","u64"],"results":["u64"],"effects":["read","trap","write"]},"normalized_ABI":{"parameters":["mutbuf","u64"],"results":["u64"],"effects":["read","trap","write"]},"complete_edits":[{"ordinal":0,"offset":18827,"before":{"blob_sha":"ce187002cf48d8cf0fbfba573ca00c48e69dc470","bytes":74,"sha256":"a231cc787c2bad441be44e3b31ce808485da4db6fa5a3da02560bb4be86d58ba"},"after":{"blob_sha":"a7120e9d4cb929b058e2b5ea2b05dfe5d1eeeeec","bytes":469,"sha256":"ecf18b797dcaa9c40c16abfda12812bfa0e82eee02ce512b335a288f50d68585"},"complete_before":{"blob_sha":"cf3ccf532e2789dd5861e87aae84a15a8e09454e","bytes":20905,"sha256":"af7aa71816dc99367fcd4da1e9542d2d09c86b80690378b9ad5ee2f794c56088"},"complete_after":{"blob_sha":"70fef466f8d9d54ea07c8084cf4662fb49628b5e","bytes":21300,"sha256":"b5476aa3c204084250b47cb04e068443fcf4925fa88409715fa99d1c5efd8b35"}}],"exact_edits":1,"whole_forward":true,"whole_inverse":true},{"name":"state_copy60200_previous_command","before":{"blob_sha":"7fb2d5f9e592440854c3137d5e8b08c583f109e6","bytes":774,"sha256":"16bd2e6e1f17cb017aff44b7d56b8e0199efd5933f4b740c077bb6a5dd49d69f"},"after":{"blob_sha":"ca8a6b58f98b985e0589da0a28aa3ff0025f4170","bytes":787,"sha256":"5f621251c067eb48b04588e1d794162fadf2a6e7adc632bc34b59b79ee87d413"},"ABI":{"parameters":["readbuf","mutbuf","mutbuf","u64","u64","u64"],"results":["u64"],"effects":["read","trap","write"]},"normalized_ABI":{"parameters":["readbuf","mutbuf","mutbuf","u64","u64","u64"],"results":["u64"],"effects":["read","trap","write"]},"complete_edits":[{"ordinal":0,"offset":544,"before":{"blob_sha":"723dc78a3e349e4afc88e6e36b3b15eae6a5ee56","bytes":30,"sha256":"9c9d9a81f3f4a283dcad2326eea1706be23cdd0ab2759203cc980aeb2c7e8c35"},"after":{"blob_sha":"991d5c367338b927d8ae9f4ed975a6925670d766","bytes":43,"sha256":"1c2e72e29d0d098253ab9c51efe0cf45cc59d22f139127e920a995f1a62888e2"},"complete_before":{"blob_sha":"7fb2d5f9e592440854c3137d5e8b08c583f109e6","bytes":774,"sha256":"16bd2e6e1f17cb017aff44b7d56b8e0199efd5933f4b740c077bb6a5dd49d69f"},"complete_after":{"blob_sha":"ca8a6b58f98b985e0589da0a28aa3ff0025f4170","bytes":787,"sha256":"5f621251c067eb48b04588e1d794162fadf2a6e7adc632bc34b59b79ee87d413"}}],"exact_edits":1,"whole_forward":true,"whole_inverse":true},{"name":"mse_f64_reduction_v1_sum_word","before":null,"after":{"blob_sha":"fe774de02ff7f4539a25e7840537ec9b13e2330e","bytes":3298,"sha256":"ccfdab32f000db24c73ae4dfeda7d9269bbbac9859e0be2416bec1b59240682b"},"ABI":{"parameters":["mutbuf","u64","u64","u64","u64"],"results":["u64"],"effects":["read","trap","write"]},"normalized_ABI":{"parameters":["mutbuf","u64","u64","u64","u64"],"results":["u64"],"effects":["read","trap","write"]},"complete_edits":[],"exact_edits":0,"whole_forward":true,"whole_inverse":true,"placement":"main_callforward_3908_v1_19"},{"name":"mse_f64_reduction_v1_command","before":null,"after":{"blob_sha":"a7aa62ea2d129c1a4b47934aaa30f62309304faa","bytes":4355,"sha256":"1d13d5caefce20edf49397b3c72be31fead6bb77953347fa205b478c4c7806c8"},"ABI":{"parameters":["readbuf","mutbuf","mutbuf","u64","u64","u64"],"results":["u64"],"effects":["read","trap","write"]},"normalized_ABI":{"parameters":["readbuf","mutbuf","mutbuf","u64","u64","u64"],"results":["u64"],"effects":["read","trap","write"]},"complete_edits":[],"exact_edits":0,"whole_forward":true,"whole_inverse":true,"placement":"main_callforward_3908_v1_60"},{"name":"mse_f64_reduction_v1_contribution","before":null,"after":{"blob_sha":"ab779ac65d0374d63fc0fcaa735769973570aa15","bytes":4278,"sha256":"d43c02c972031ba8d392e206a51b27997b91b660322247c9eb662eb154a387b9"},"ABI":{"parameters":["mutbuf","u64","u64","u64","u64","u64"],"results":["u64"],"effects":["read","trap","write"]},"normalized_ABI":{"parameters":["mutbuf","u64","u64","u64","u64","u64"],"results":["u64"],"effects":["read","trap","write"]},"complete_edits":[],"exact_edits":0,"whole_forward":true,"whole_inverse":true,"placement":"main_callforward_3908_v1_49"},{"name":"mse_f64_reduction_v1_record","before":null,"after":{"blob_sha":"4feedbdda7dafcd020426aa023d12a756f898489","bytes":3511,"sha256":"a388a4c0a862dd7395cb5537e897fad0327d422b26c3815103ef61b99b2911ba"},"ABI":{"parameters":["mutbuf","u64","u64","u64","u64","u64"],"results":["u64"],"effects":["read","trap","write"]},"normalized_ABI":{"parameters":["mutbuf","u64","u64","u64","u64","u64"],"results":["u64"],"effects":["read","trap","write"]},"complete_edits":[],"exact_edits":0,"whole_forward":true,"whole_inverse":true,"placement":"main_callforward_3908_v1_53"},{"name":"mse_f64_reduction_v1_make","before":null,"after":{"blob_sha":"e4d746dfad01d5d04c6bd19b44c820d25009e53f","bytes":8956,"sha256":"b51aa1e6816b3c6e7d98beae183d74ea8c2c11ed358b07b7d8903370e3bbe550"},"ABI":{"parameters":["mutbuf","u64","u64","u64"],"results":["u64"],"effects":["read","trap","write"]},"normalized_ABI":{"parameters":["mutbuf","u64","u64","u64"],"results":["u64"],"effects":["read","trap","write"]},"complete_edits":[],"exact_edits":0,"whole_forward":true,"whole_inverse":true,"placement":"main_callforward_3908_v1_53"},{"name":"mse_f64_reduction_v1_tensor","before":null,"after":{"blob_sha":"f53d8cbbb446cd9f3eb857cc244848e596f48bd6","bytes":2192,"sha256":"52c22d5125af3ffbac7c2a392e56e9452fc21f563590a7218da76f14db4b4216"},"ABI":{"parameters":["mutbuf","u64","u64","u64"],"results":["u64"],"effects":["read","trap","write"]},"normalized_ABI":{"parameters":["mutbuf","u64","u64","u64"],"results":["u64"],"effects":["read","trap","write"]},"complete_edits":[],"exact_edits":0,"whole_forward":true,"whole_inverse":true,"placement":"main_callforward_3908_v1_53"}]''')
REPLACEMENTS = ["mse_f64_v1_node_valid","mse_f64_v1_apply_mse","mse_f64_v1_backward","f64ad_node_valid","state_copy60200_previous_command"]
ADDITIONS = ["mse_f64_reduction_v1_sum_word","mse_f64_reduction_v1_command","mse_f64_reduction_v1_contribution","mse_f64_reduction_v1_record","mse_f64_reduction_v1_make","mse_f64_reduction_v1_tensor"]
PARENT_CONTRACT = BINDING["parent_contract"]
PARENT_CHECKER = BINDING["parent_checker"]
PARENT_INTERFACE = BINDING["parent_interface"]
PARENT_SOURCE = BINDING["parent_source"]
COMPONENT = BINDING["component"]
CANDIDATE = BINDING["candidate"]
PROOF_SCHEMA = "heptatorch.f64-mse-reductions.complete3991-inverse.v1"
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
    value = before
    rows = []
    for ordinal, edit in enumerate(edits):
        need(type(edit) is dict and {"before","after","offset"} <= set(edit)
             and set(edit) <= {"before","after","offset","label"},
             "exact complete edit fields: " + label)
        old = ascii_body(edit["before"], label + "/old")
        new = ascii_body(edit["after"], label + "/new")
        at = edit["offset"]
        need(type(at) is int and 0 <= at <= len(value)
             and value[at:at+len(old)] == old,
             "exact forward coordinate: " + label)
        old_identity = full_identity(value)
        value = value[:at] + new + value[at+len(old):]
        rows.append(dict(ordinal=ordinal, offset=at, before=full_identity(old),
                         after=full_identity(new), complete_before=old_identity,
                         complete_after=full_identity(value)))
    need(value == after, "whole literal forward result: " + label)
    for edit in reversed(edits):
        old = ascii_body(edit["before"], label + "/inverse-old")
        new = ascii_body(edit["after"], label + "/inverse-new")
        at = edit["offset"]
        need(0 <= at <= len(value) and value[at:at+len(new)] == new,
             "exact reverse coordinate: " + label)
        value = value[:at] + old + value[at+len(new):]
    need(value == before, "complete literal inverse result: " + label)
    return rows

def validate_binding(binding):
    need(binding == BINDING, "entire exact3997 to3991 source ancestry binding")
    return binding

def describe_component(component, candidate_raw, builder):
    need(component["schema"] == "heptatorch.f64-mse-none-sum.complete-function-component.v1"
         and component["status"] == "SOURCE_CANDIDATE_FINITE_SSA_PASSED_NO_IMAGE_ADMISSION"
         and component["source_parent"]["source"] == PARENT_SOURCE
         and component["source_parent"]["interface"] == pin_identity(PARENT_INTERFACE)
         and [r["name"] for r in component["replacements"]] == REPLACEMENTS
         and [r["name"] for r in component["additions"]] == ADDITIONS
         and component["moves"] == []
         and all(component["qualification"][k] is False for k in (
             "actual_CPython","actual_native","actual_Torch","image_admitted",
             "old_qualification_transferred")),
         "whole five-replacement/six-addition component without inherited qualification")
    need(component["wire"] == dict(opcode=60121,version=1,format=1,
             words=["opcode","version","format","left_handle","right_handle",
                    "reduction","reserved_zero","reserved_zero"],
             reduction=dict(none=0,mean=1,sum=2),existing_F32_route_preserved=True,
             opcode16_mean_complete_body_unchanged=True)
         and component["new_node"] == dict(kind=63292,dtype=4,mode_offset=176,
             mode=dict(mean=0,none=1,sum=2),lanes_offset=168,lanes=4,serial=1,
             saved_offsets=[280,288]),
         "original mean and F32 routing; exact new F64 mode and dual-Saved layout")
    whole(candidate_raw,CANDIDATE,"complete eleven-body component corpus")
    ordered = [ascii_body(r["complete_after"],r["name"]) for r in component["replacements"]]
    ordered += [ascii_body(r["complete_body"],r["name"]) for r in component["additions"]]
    need(b"\n".join(ordered) == candidate_raw,
         "exact complete body corpus; no invented aggregate header")
    before, after, rows = {}, {}, []
    for row in component["replacements"]:
        name = row["name"]
        a,b = ascii_body(row["complete_before"],name),ascii_body(row["complete_after"],name)
        whole(a,row["before_identity"],name+"/before")
        whole(b,row["after_identity"],name+"/after")
        edits = exact_edits(a,b,row["edits"],name)
        ap,bp = builder.parse_source(HEADER+a),builder.parse_source(HEADER+b)
        need(list(ap["definitions"]) == list(bp["definitions"]) == [name]
             and abi(ap["signatures"][name]) == abi(bp["signatures"][name])
                 == declared_abi(row["ABI"])
             and row["whole_inverse_equal"] is True,
             "complete original and replacement body have the same ABI")
        before[name],after[name] = a,b
        rows.append(dict(name=name,before=full_identity(a),after=full_identity(b),
            ABI=row["ABI"],normalized_ABI=abi(bp["signatures"][name]),
            complete_edits=edits,exact_edits=len(edits),
            whole_forward=True,whole_inverse=True))
    for row in component["additions"]:
        name = row["name"]
        raw = ascii_body(row["complete_body"],name)
        whole(raw,row["identity"],name)
        parsed = builder.parse_source(HEADER+raw)
        need(list(parsed["definitions"]) == [name]
             and abi(parsed["signatures"][name]) == declared_abi(row["ABI"])
             and row["placement"] in ("main_callforward_3908_v1_19",
                 "main_callforward_3908_v1_49","main_callforward_3908_v1_53",
                 "main_callforward_3908_v1_60"), "complete new typed function and fixed home")
        after[name] = raw
        rows.append(dict(name=name,before=None,after=full_identity(raw),
            ABI=row["ABI"],normalized_ABI=abi(parsed["signatures"][name]),
            complete_edits=[],exact_edits=0,whole_forward=True,whole_inverse=True,
            placement=row["placement"]))
    need(rows == EXPECTED_FUNCTIONS and sum(r["exact_edits"] for r in rows) == 8,
         "all eleven complete bodies and all eight literal replacement edits")
    return dict(before=before,after=after,complete_functions=rows)

def load_parent(binding, bind, source_module):
    validate_binding(binding)
    raw = whole(bind(PARENT_CONTRACT),PARENT_CONTRACT,"immutable3991 source contract")
    parent = decode(raw)
    original = source_module(PARENT_CHECKER,"reduction_unchanged3991_source_checker")
    original.validate_contract(parent)
    need(parent["complete_source_identity"] == PARENT_SOURCE
         and parent["source_interface"] == PARENT_INTERFACE
         and parent["complete_units"] == BINDING["parent_units"],
         "whole original3991 source, interface and physical units")
    builder = source_module(parent["original_builder"],"reduction_original_builder")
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
    whole(aggregate,PARENT_SOURCE,"whole original3991 reconstructed aggregate")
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
    parent_raw = whole(parent_context["raw"],PARENT_SOURCE,"whole3991 aggregate")
    old_units,old_homes,old_bodies = unit_table(
        parent["complete_units"],parent_context["units"],builder,"parent")
    new_units,new_homes,new_bodies = unit_table(
        binding["current_units"],current_units,builder,"current")
    before,after = details["before"],details["after"]
    old_order,new_order = list(prior["definitions"]),list(current["definitions"])
    need(len(old_order) == len(set(old_order)) == 3991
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
             and current["signatures"][name] == prior["signatures"][name]
             and new_homes[name] == old_homes[name],
             "every original complete body/ABI/home except exact replacements")
        if current["definitions"][name] != prior["definitions"][name]:
            changed.append(name)
    need(set(changed) == set(REPLACEMENTS),"exact five original body replacements")
    for row in component["replacements"]:
        name,unit = row["name"],row["source"]["name"]
        span = row["range"]
        need(prior["definitions"][name] == before[name]
             and old_homes[name] == new_homes[name] == unit
             and path_pin(row["source"]) == path_pin(old_units[unit]["pin"])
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
         "complete exact inverse to original3991 aggregate")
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
    need(sum(r["before"] == r["after"] for r in unit_rows) == 60,
         "exact four changed and sixty whole unchanged units")
    return dict(schema=PROOF_SCHEMA,component=COMPONENT,candidate=CANDIDATE,
        parent_contract=PARENT_CONTRACT,parent_checker=PARENT_CHECKER,
        parent_interface=PARENT_INTERFACE,parent_source=PARENT_SOURCE,
        current_source=full_identity(current_raw),current_plan=full_identity(current_plan_raw),
        complete_functions=details["complete_functions"],complete_unit_inverses=unit_rows,
        exact_edits=8,unchanged_original_functions=3986,replaced_original_functions=5,
        new_functions=6,old_function_moves=0,complete_moves=[],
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
         and value["exact_edits"] == 8 and value["unchanged_original_functions"] == 3986
         and value["replaced_original_functions"] == 5 and value["new_functions"] == 6
         and value["old_function_moves"] == 0 and value["complete_moves"] == []
         and value["whole_parent_inverse"] is True and value["whole_forward"] is True
         and value["original_parent_executed"] is False
         and value["current_native_qualification"] == "HOLD"
         and value["actual_native"] is False and value["actual_Torch"] is False,
         "entire new inverse proof, never actual qualification")
    rows = value["complete_unit_inverses"]
    need(len(rows) == 64 and sum(r["before"] == r["after"] for r in rows) == 60,
         "complete64 inverse with exactly60 whole unchanged units")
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
    whole(bind(PARENT_CHECKER),PARENT_CHECKER,"whole unchanged executed3991 checker")
    whole(bind(PARENT_CONTRACT),PARENT_CONTRACT,"whole unchanged executed3991 contract")
    directory = output/"complete-parent3991-source"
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
    attempt.update(status="PASS_UNCHANGED3991_SOURCE_WITH_ALL_ANCESTORS",
        parent_contract=PARENT_CONTRACT,parent_source=PARENT_SOURCE,
        relative_output="complete-parent3991-source/source-report.json",
        exact_parent_inverse_completed_before_original_call=True,
        original_checker_bytes_unchanged=True,
        actual_current_compiler=False,actual_current_linker=False,
        actual_current_native=False,actual_current_Torch=False,
        current_native_image=None,old_image_qualification_transferred=False)
    return attempt

def validate_current_source_report(value, binding, original, parent, bind):
    validate_inverse_proof(value["complete_immediate_component_inverse"],binding)
    need(value["schema"] == "heptatorch.f64-mse-reductions.actual-python-source.v1"
         and value["status"] == "PASS_COMPLETE_F64_MSE_REDUCTIONS_SOURCE_ONLY"
         and value["source"] == {k:binding["current_source"][k] for k in ("bytes","sha256")}
         and value["source_interface"] == binding["current_interface"],
         "one exact3997 SOURCE report")
    prior = value["complete_parent3991_source"]
    original.validate_complete_source_report(prior["complete_report"],parent,bind)
    raw = original.encode(prior["complete_report"])
    need(identity(raw) == prior["complete_report_identity"]
         and full_identity(raw) == prior["complete_report_git_identity"]
         and prior["original_checker"] == prior["executed_checker"] == PARENT_CHECKER
         and prior["parent_contract"] == PARENT_CONTRACT and prior["parent_source"] == PARENT_SOURCE
         and prior["relative_output"] == "complete-parent3991-source/source-report.json"
         and prior["status"] == "PASS_UNCHANGED3991_SOURCE_WITH_ALL_ANCESTORS"
         and prior["complete_original_return"] is None
         and prior["exact_parent_inverse_completed"] is True
         and prior["exact_parent_inverse_completed_before_original_call"] is True
         and prior["original_checker_bytes_unchanged"] is True
         and all(prior[k] is False for k in ("actual_native","actual_Torch",
             "actual_current_compiler","actual_current_linker","actual_current_native",
             "actual_current_Torch","old_image_qualification_transferred"))
         and prior["current_native_image"] is None,
         "whole unchanged3991 report and all prior3963/3960/3940 execution retained")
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
        ("complete_inputs","complete_inputs_after","complete_parent3991_source"),"new3997")
    compare_report_inputs(left,right,"new3997")
    a,b = left["complete_parent3991_source"],right["complete_parent3991_source"]
    compare_fields(a,b,
        ("complete_report","complete_report_identity","complete_report_git_identity"),"parent3991")
    inherited = original.compare_complete_source_reports(
        a["complete_report"],b["complete_report"],parent,bind)
    need(inherited == dict(whole_current_SOURCE_reports_compared=True,
        whole_parent3963_SOURCE_reports_compared=True,
        whole_parent3960_and3940_SOURCE_reports_compared=True,
        excluded_only_per_run_physical_fields_and_derived_report_identities=True,
        all_source_identities_and_predicates_preserved=True,
        current_native_qualification="HOLD",old_image_qualification_transferred=False),
        "unchanged full3991 and all ancestor SOURCE comparisons")
    return dict(whole_current_SOURCE_reports_compared=True,
        whole_parent3991_SOURCE_reports_compared=True,
        whole_parent3963_SOURCE_reports_compared=True,
        whole_parent3960_and3940_SOURCE_reports_compared=True,
        excluded_only_per_run_physical_fields_and_derived_report_identities=True,
        all_source_identities_and_predicates_preserved=True,
        current_native_qualification="HOLD",old_image_qualification_transferred=False)
