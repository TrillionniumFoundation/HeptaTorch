"""View44, Saved6, subtraction and exact forward/Parameter repairs -> immutable scalar SOURCE."""
import hashlib
import json
import os
from pathlib import PurePosixPath
import re
import stat
import traceback

BINDING = json.loads(r'''{"authored_component":{"blob_sha":"e092e560ae71b3f69c3926116b01edfa9c4dbcd7","bytes":48869,"path":"tools/current_runtime/main3908_f64_view44_v1/function-component-inline.json","sha256":"ce3c45cabfc5c679fa481c22aec7df6b70d3dba388771727682cada6a582d767"},"candidate":{"blob_sha":"1118dfea1a06e5b870b406ad3b4dc35070f50b06","bytes":5525,"path":"tools/current_runtime/main3908_f64_view44_v1/view.hepta","sha256":"d2f04ce130f04863a18f57e6a6276855c8088d6bc108660556284af2d5fb0330"},"component":{"path":"tools/current_runtime/main3908_unified_f64_mse_scalar_view44_v1/placement-component.json","blob_sha":"bc62822ad5abf41f3f0f69b2e79321cec4ffe0b8","bytes":730976,"sha256":"57a8488d71befd31f42d75302180a57c1ca148585e1f19ce8e62269460ae4100"},"current_interface":{"path":"tools/current_runtime/main3908_unified_f64_mse_scalar_view44_v1/source-candidate-interface.json","blob_sha":"00b01e88d16e0c9968c73a6c5b9a785853e6b047","bytes":349857,"sha256":"072e3e6ff9a940d605b9af780b6ab0aa6bc62b6b560fdcb1872910566b1488ba"},"current_plan":{"blob_sha":"4e78fa3dc8d51996c1b5aab0a794506dc9e86e9a","bytes":4520925,"sha256":"01de86b43af0563da1568518813117396418c08fdabd43549e0c317777b478d7"},"current_source":{"blob_sha":"8d6d776cac037f34fbb1779e14d72327b9851269","bytes":13317010,"sha256":"043936f96e8d901c14ff51b41d58b2e48cb4324e645de6340304836133e7d8bb"},"current_units":[{"blob_sha":"bd552c2a9b063d5b4f77b20571647cb2273adeb8","bytes":23515,"name":"rng03","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/rng03.hepta","sha256":"7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865"},{"blob_sha":"d70ed7c051e3b1e8cd594af82779cfb5c22a2ffb","bytes":10059,"name":"main_callforward_3908_v1_00","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_00.hepta","sha256":"c1e985157997bf755b3f062b54eece84de9ff4a77ccbbb899aa16de4f2b91994"},{"blob_sha":"dd05d4ba414449c2587827ac4593943e9e1ae7c0","bytes":1060,"name":"main_callforward_3908_v1_01","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_01.hepta","sha256":"6cba889d9e4f891da17de2bf221934fface6ff41b85cf24bea1edc0842a07654"},{"blob_sha":"c3041a7745551c39704061611afcbfc3541af085","bytes":425250,"name":"main_callforward_3908_v1_02","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_02.hepta","sha256":"6909d77fe96c77a75e7b3bee8a6d9857d293929b7688d702a968cdb08aca4f88"},{"blob_sha":"2612b2350eb63045fd5f3ef116f41a09c58e88b9","bytes":374590,"name":"main_callforward_3908_v1_03","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_03.hepta","sha256":"c31e01a30395baedd556bce291b1a0c4e657ef0434f1f4d8ba1768f0428a6173"},{"blob_sha":"f1e555bceea5cbd7fab63f843b3817e5074f18d0","bytes":852,"name":"main_callforward_3908_v1_04","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_04.hepta","sha256":"fa44a3ba9c3e5c4d0bd8e6773d5976dd387b9b96460abb231ea697db715aef46"},{"blob_sha":"8ecf04e3f405f7714b2f254c913571cb25309260","bytes":2222,"name":"main_callforward_3908_v1_05","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_05.hepta","sha256":"c6408ca9a66d0bf4bd7fb61b23094cc5528c8a310e5f49d791056718888f3608"},{"blob_sha":"1eafb3e7a9ab0c5cf45e3687ca983e3735a94b43","bytes":551647,"name":"main_callforward_3908_v1_06","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_06.hepta","sha256":"b13da00cf04e55d41e3fcd0ab4273f7b1aca1bfc7d53e4c7287974a01db1390d"},{"blob_sha":"d9b73cbee3f1b1c4e9b6fa50ae8c1eaeb559381a","bytes":2366,"name":"main_callforward_3908_v1_07","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_07.hepta","sha256":"207f5642ee6dfdb29177ec633e832a48d93b3b5a86b3fb594b940993affe3900"},{"blob_sha":"f9788b96840b0bf71fa069f4d2d140491243b030","bytes":421144,"name":"main_callforward_3908_v1_08","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_08.hepta","sha256":"b1066f2529e0679ced829279c47072c2d998fa77c07611d258b3f294a55edabe"},{"blob_sha":"b2cb5abff7701f9bb1103b1c168b717314ed97a1","bytes":11163,"name":"main_callforward_3908_v1_09","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_09.hepta","sha256":"2b36a8c16f710e6aed57b4acc85021515ff3ff41af3c239b1bda7fd66165359d"},{"blob_sha":"59df31327010c42dcf638f7310db508c8306bc86","bytes":272187,"name":"main_callforward_3908_v1_10","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_10.hepta","sha256":"9addd823261770dc6e5b8d187d184d255d3e38b5a123f1fe09f634f7df9ea769"},{"blob_sha":"1147efa2f451ddd8a18592e9654b39aa9add69e4","bytes":1176,"name":"main_callforward_3908_v1_11","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_11.hepta","sha256":"5191c2a3d23697486d59f2185ef9dc127c0928f09dee379e56940726dfe0eede"},{"blob_sha":"f61dbfd2e01541181dec4dc9e1ab542b11fea119","bytes":509580,"name":"main_callforward_3908_v1_12","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_12.hepta","sha256":"06435c9339428cc9c1fb0444992fedfef78982afe6a6d953b11bf32b4f797114"},{"blob_sha":"cce8fa20497ba7c25c60a90a70f04d82239b0721","bytes":7936,"name":"main_callforward_3908_v1_13","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_13.hepta","sha256":"6418c90107114dccff82fcd811c5f379d484b21f6914d92c244df63350d978b2"},{"blob_sha":"3200c4c8cec342e2e622210d3f55b56547113e04","bytes":704,"name":"main_callforward_3908_v1_14","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_14.hepta","sha256":"98ea6a90c32a809f46c6f4566040f215b96cba41d26bd7fded3125847bdd0af7"},{"blob_sha":"cc02ad908cda8121f513fe779e840df3e46906e6","bytes":521654,"name":"main_callforward_3908_v1_15","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_15.hepta","sha256":"b64e025b3e46dcc82e841138db6384282a23915cb9e1d0397d820459b9e493bc"},{"blob_sha":"8fef6800362871fb42c5090bd2e49c144d7c6174","bytes":90901,"name":"main_callforward_3908_v1_16","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_16.hepta","sha256":"d8b82bd90ae52dbf4c6ad28fce20e3c651ddcf698373d7a2b54cf8df58e36c92"},{"blob_sha":"4c5e1017f14cb3bb789e4626342cc21a1e7b3b0a","bytes":145104,"name":"main_callforward_3908_v1_17","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_17.hepta","sha256":"c315ac4016737bb52838c625b6dc580fe423492085e7c49983d44714ea31a02e"},{"blob_sha":"5e1b8dea6d85e4e68865b9521e6d4b5d70eca2b5","bytes":35056,"name":"main_callforward_3908_v1_18","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_18.hepta","sha256":"b6df66f1334314de74b89646574ce61260107f9810465e8478ea8a029a74e902"},{"blob_sha":"d738d0185cb374933f5d701906fea32172ed4d98","bytes":298129,"name":"main_callforward_3908_v1_61","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_61.hepta","sha256":"6696e05d74a2fe453566ebf841e229e5fb10a8057d7be289909734d3e71372c0"},{"blob_sha":"d881e9615459e52210c63aab652c5c4b542d0fef","bytes":418449,"name":"main_callforward_3908_v1_19","path":"tools/current_runtime/main3908_unified_f64_mse_scalar_broadcast_v1/units/main_callforward_3908_v1_19.hepta","sha256":"ba17cd833caeb7a5df74665243a1f925e11d9fda0ef754bdafca643ddf9e983d"},{"blob_sha":"0661c457b36120e4fddfc354d3b23360f120b69b","bytes":90161,"name":"main_callforward_3908_v1_20","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_20.hepta","sha256":"d6ed892e28e7334ed8284e79fa0d5d286bcdf8f543ad983e4d0ba74b917681bc"},{"blob_sha":"87920d9d4204a03bd0d2ac313aaa0a9e2ae8cac2","bytes":349491,"name":"main_callforward_3908_v1_21","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_21.hepta","sha256":"6ffddc7070635883dc66b598c374233b864905768c2c487957cdf24d67b881e5"},{"blob_sha":"07e054bca011bd9ab26ff60536833fb46938c49f","bytes":134840,"name":"main_callforward_3908_v1_22","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_22.hepta","sha256":"ccf8b9fa9583d68c2784baf666bfc7441f69892c64e35389d2ed72497663a2ca"},{"blob_sha":"6e32f2f7f182d0ccd69c90e0f3807e47a8d1f0e3","bytes":294122,"name":"main_callforward_3908_v1_23","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_23.hepta","sha256":"ff1d921a14bef65dbf91b2a026d4564dd5b3bac2a78fede1fb2443c1de88aee7"},{"blob_sha":"2b58736c8d37068931cbf72d6c5b4b1cc41a4dec","bytes":198453,"name":"main_callforward_3908_v1_24","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_24.hepta","sha256":"19e1af141c8b7fea62a79fb61d5b7bc0cad5b333a5d09938b72839079af6b37e"},{"blob_sha":"8e18e3986a39171c3a2d1f13fcdc11c8dfd7a0a2","bytes":231151,"name":"main_callforward_3908_v1_25","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_25.hepta","sha256":"8c3b7adb9d42a650b82d021e58fdd08b2af717a0e624dd7c6f22e3127835808e"},{"blob_sha":"d6ba8ab81c03452aebaf473acdc3e5e90922de2f","bytes":211286,"name":"main_callforward_3908_v1_26","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_26.hepta","sha256":"16f27e20c3b25bcf0e936a563db46cff8fbca4c276b82f0ff113bba70660362d"},{"blob_sha":"fa485b9f31f83d6729682d423bcebf9449d2ec52","bytes":334383,"name":"main_callforward_3908_v1_27","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_27.hepta","sha256":"f374fbf141f793353aa93af2157846988574f205629b48755caf3b47357ff11a"},{"blob_sha":"0bf5fa446f4fb49fe902416bd4c2366d1d95cc6d","bytes":257102,"name":"main_callforward_3908_v1_28","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_28.hepta","sha256":"29d3b2da9d30abcf999970418e167a1d27de4e0f801c90a74e128f62e046bb44"},{"blob_sha":"162a0e26252980eff7217aab7be6bc4b342746a0","bytes":76249,"name":"main_callforward_3908_v1_29","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_29.hepta","sha256":"66b5904b679ea4bb91ac86352888e06376c58bd0992e946eaecc28f4f8524298"},{"blob_sha":"abdedd376b3167836239f3f2435a774bf6a789e6","bytes":235875,"name":"main_callforward_3908_v1_30","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_30.hepta","sha256":"5cd5afc30e4eb390187c262ab093173976a6d26f4796e1071bc774610d91070c"},{"blob_sha":"c6097f088decadac9e73593e30ae71bef9fa059a","bytes":8511,"name":"main_callforward_3908_v1_31","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_31.hepta","sha256":"1d07a0cb451773ab189352ff6820ee6ff4e68a97ba956c82e183dccf5ae9872e"},{"blob_sha":"aac6eb99ef50954717b7e41c39fbfeca433797dd","bytes":360340,"name":"main_callforward_3908_v1_32","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_32.hepta","sha256":"c9a9bc515de4b97628585f0ad5183764af8f79af3793324321cda26523627c58"},{"blob_sha":"570024564821d76ef70afbfa314aa580ac8dd464","bytes":386857,"name":"main_callforward_3908_v1_33","path":"tools/current_runtime/main3908_unified_f64_mse_scalar_view44_v1/units/main_callforward_3908_v1_33.hepta","sha256":"ff78c8943d03b619320b963c0fe222e59debef3864c037b173242c07d6dcf623"},{"blob_sha":"6919fa7dc557093da4dac649c4b99d2249a72bb9","bytes":195545,"name":"main_callforward_3908_v1_34","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_34.hepta","sha256":"2e7b63a2d1625c07e5b2fddba2e27100d714db70a0ef97e84e31892a02f746b0"},{"blob_sha":"0c034a98c18fe9eade6d3912c892104a3835f526","bytes":197037,"name":"main_callforward_3908_v1_35","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_35.hepta","sha256":"db892380de9b0bd54661aa16b6dde51149a4fd3e8b7ad6d43ea41f5308ddd466"},{"blob_sha":"b2792a72686d644bef801d6936a9552bf813f283","bytes":373632,"name":"main_callforward_3908_v1_36","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_36.hepta","sha256":"a2d13bfd191dc200210b355e5c182ce071ac7536a99abe852cc48a1358ab3261"},{"blob_sha":"e39a62d5e0f14021466e2e266e01b0cb73675f5e","bytes":24404,"name":"main_callforward_3908_v1_37","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_37.hepta","sha256":"a420016965d229e000ff046086c3304b8b1982778304f953db7998732cde5a7a"},{"blob_sha":"698fef1bb39ca4d6013cf4dd1e9f23290dab58a0","bytes":191404,"name":"main_callforward_3908_v1_38","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_38.hepta","sha256":"39ebc5bb6865669f437bfc61b6be6b118caa1b592b2249570f653f5215275a6e"},{"blob_sha":"ee7ab810e7b1d6399dda26572863caa78ade3b8e","bytes":259675,"name":"main_callforward_3908_v1_39","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_39.hepta","sha256":"ee00d7d08486d515e279a3f664a7d49a6222c85e852f605d0fba56caf3fba51e"},{"blob_sha":"79075c682dfc3af8969df0976a0ad5d017cd57c9","bytes":169471,"name":"main_callforward_3908_v1_40","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_40.hepta","sha256":"ad83a77e41b580d326613f31a898b1a9b97b9a154fcbad4648fb12a7eb861bf7"},{"blob_sha":"b01b8eeabe6d5320d4594c9ac118fe2e5be9ded3","bytes":371085,"name":"main_callforward_3908_v1_41","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_41.hepta","sha256":"a1ff912fba42ffdbd78d9ee2a5039722a2c5954f5aef5edaaa88983ab8191ec6"},{"blob_sha":"4f3ff6bd4674fd2bc6e0f1d6d9e7c56070f36344","bytes":219148,"name":"main_callforward_3908_v1_42","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_42.hepta","sha256":"90774de102b1e8665af1f618c70a6435a10b7adbb0c2845af4f58c10a94a106e"},{"blob_sha":"71535b79b073ceb4fd5b59a108ed9c9d62e26ffa","bytes":214865,"name":"main_callforward_3908_v1_43","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_43.hepta","sha256":"0c9ae43bdd4901f76641c335dd22cfbbce75e94c7baf8dc55ce414072ee5faff"},{"blob_sha":"e64c83dbc99306003bb71733b1459e3fedafd522","bytes":307660,"name":"main_callforward_3908_v1_44","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_44.hepta","sha256":"f209486e5543685511deb6d0c9ba9982983df6bda41551ccfbd46bdf8167d4ba"},{"blob_sha":"79faf215a4756db0261e8fced1a5b8ba53f9e77d","bytes":87870,"name":"main_callforward_3908_v1_45","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_45.hepta","sha256":"8e6f4e6d9eefe69b33b7add69b29f5717eb1b4918c5d69a4bb50026853d3bc0b"},{"blob_sha":"22221eb016eea41c44e7f4d242b256f4456c92d6","bytes":360484,"name":"main_callforward_3908_v1_46","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_46.hepta","sha256":"26eec74072567dc83de7a388e5bbf0da0910346bf72dee88585e4080c84d405b"},{"blob_sha":"57316c1364b98983425cb35b935842d64b68adf8","bytes":300079,"name":"main_callforward_3908_v1_47","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_47.hepta","sha256":"f41688add8f14dc8dafbc69241b6d71dfacb9e6a192c991a21aa751990b5d2b3"},{"blob_sha":"37739cd593f75ed791ed84a9afad17db77cd4b02","bytes":252031,"name":"main_callforward_3908_v1_48","path":"tools/current_runtime/main3908_unified_f64_mse_scalar_view44_v1/units/main_callforward_3908_v1_48.hepta","sha256":"19d3c0b3ad49d763b6e7a5ffdde91f08a0421e35b12a3164a87cbd25f3a30f22"},{"blob_sha":"4b21e35efd833291a9e968778b6d22254892e056","bytes":409851,"name":"main_callforward_3908_v1_49","path":"tools/current_runtime/main3908_unified_f64_mse_scalar_view44_v1/units/main_callforward_3908_v1_49.hepta","sha256":"789f2a8b08380efb2411458acd1e69e2409470bf46a55a0ba197babcca796d35"},{"blob_sha":"a9a7819efe06009bc45b08f3cc63db4a24ccedf0","bytes":280685,"name":"main_callforward_3908_v1_50","path":"tools/current_runtime/main3908_unified_f64_mse_scalar_view44_v1/units/main_callforward_3908_v1_50.hepta","sha256":"3620da51829c129070df7c43b455120b3858dc117898fd95e093a0e9f8d3e73c"},{"blob_sha":"c0dcd4a01fa6c5cdf84f2c1d80cfc93b9b2b413c","bytes":256878,"name":"main_callforward_3908_v1_51","path":"tools/current_runtime/main3908_unified_f64_mse_scalar_view44_v1/units/main_callforward_3908_v1_51.hepta","sha256":"70391813c408a3db1f35df73f8103498da26cc7c3c995c0434fb9d469e2fb55a"},{"blob_sha":"bc0d6966ae485cc012a6249b4089c8397d5d8212","bytes":287371,"name":"main_callforward_3908_v1_52","path":"tools/current_runtime/main3908_unified_f64_mse_scalar_view44_v1/units/main_callforward_3908_v1_52.hepta","sha256":"3762269b1b1529b634c60bb185d6920b0a22c3d3e2d7bbd4b3e0bee0028bdf46"},{"blob_sha":"6b9c2e2197b897ae40efc55b0dcb4cd2b46a85c2","bytes":179729,"name":"main_callforward_3908_v1_53","path":"tools/current_runtime/main3908_unified_f64_mse_scalar_broadcast_v1/units/main_callforward_3908_v1_53.hepta","sha256":"89a5c8b02601aff120cdbc01e59e5ef78bea6604b945e7c457c6462109b20f39"},{"blob_sha":"1ef32b04a38373c3fe2cc40a8f2fe91a17e71e20","bytes":270875,"name":"main_callforward_3908_v1_54","path":"tools/current_runtime/main3908_unified_f64_mse_mean_v1/units/main_callforward_3908_v1_54.hepta","sha256":"8e0e8a59fc38efae5a7f129761b5f8ff0b3f13b4af2b66ef1dc09b4708128e30"},{"blob_sha":"e715ef5447cf7ea3e738bc9cbb4038831f715ed6","bytes":298832,"name":"main_callforward_3908_v1_55","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_55.hepta","sha256":"fba717a8503192e03229a459211c0942a52ce420bec201ad8d41d8dd40067f5c"},{"blob_sha":"dd3e9dfa7bfd9593c8abbaa22295ee9627c4a68d","bytes":342163,"name":"main_callforward_3908_v1_56","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_56.hepta","sha256":"867a51cfa993ee24c273061dd64ec12690ed0315cb9f1b6af89033741db81bc7"},{"blob_sha":"b385e3ce29e0f83b0d4d20e2bb7f508ae612fe62","bytes":326710,"name":"main_callforward_3908_v1_57","path":"tools/current_runtime/main3908_unified_f64_mse_scalar_view44_v1/units/main_callforward_3908_v1_57.hepta","sha256":"654b286699668a2e882eca2fc1527e97e8af6b0eee2d2d2a56a018a30c0724c2"},{"blob_sha":"9675fa879f4797749830fd27be28f6e8e5d37a38","bytes":224618,"name":"main_callforward_3908_v1_58","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_58.hepta","sha256":"397a38850f32b057221488aa0fdaf13a578194324ffdb71deaa990e339b32e4e"},{"blob_sha":"ad7caf09f8aebc1795cc247b554145f0b810f644","bytes":82796,"name":"main_callforward_3908_v1_59","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_59.hepta","sha256":"da2c28072574e3fcd06358674463d91f0db5bc1ce9ea57e66acfe1918b3acd2d"},{"blob_sha":"67be027278d1e5b8dbfa3b81c7caa1087ae1ce24","bytes":236075,"name":"main_callforward_3908_v1_60","path":"tools/current_runtime/main3908_unified_f64_mse_reduction_v1/units/main_callforward_3908_v1_60.hepta","sha256":"2ea8bf40533663f20846d0759f4977a2237087fe2a0756201aa77944f6d42ba4"},{"blob_sha":"e13e41741953fbf0e00f2c330bebcf660b8c57ed","bytes":26483,"name":"owners","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/owners.hepta","sha256":"09274f88c68676e369501fbd3883a1799bea857786e6a962dfb8dfb4b177cc19"}],"parent_checker":{"blob_sha":"a14939e5731bd6e8bde9555529e4bd327db7ae59","bytes":37278,"path":"tools/current_runtime/main3908_unified_f64_mse_scalar_broadcast_v1/check_source.py","sha256":"53ed0b5ae6afc723d3bd0ec60e92fa46c1c8f5fea1d7d822eb7a1c28e64b1d59"},"parent_contract":{"blob_sha":"e5677da5c4abe9898a10f1e7f991efa25e0a5744","bytes":112920,"path":"tools/current_runtime/main3908_unified_f64_mse_scalar_broadcast_v1/contract.json","sha256":"32783d334f5c03d186c902e1858aaed27f8c0b7bcdf9fa99a2554b352f0bf8bc"},"parent_interface":{"blob_sha":"57583431896ee73a062cdf7bb2708b38d37de1fc","bytes":293981,"path":"tools/current_runtime/main3908_unified_f64_mse_scalar_broadcast_v1/source-candidate-interface.json","sha256":"8ed2481363c23cba5492931a5747f440b92c046f60c6d5ae28c45d75cc4dc467"},"parent_source":{"blob_sha":"e3d2b1f34410885eb47c383e13bbdaaafbe1c756","bytes":13271231,"sha256":"2760852b8cdb9e3382168386200c228a03265e6256bf5c84d6d8ef668a4ef97e"},"parent_units":[{"blob_sha":"bd552c2a9b063d5b4f77b20571647cb2273adeb8","bytes":23515,"name":"rng03","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/rng03.hepta","sha256":"7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865"},{"blob_sha":"d70ed7c051e3b1e8cd594af82779cfb5c22a2ffb","bytes":10059,"name":"main_callforward_3908_v1_00","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_00.hepta","sha256":"c1e985157997bf755b3f062b54eece84de9ff4a77ccbbb899aa16de4f2b91994"},{"blob_sha":"dd05d4ba414449c2587827ac4593943e9e1ae7c0","bytes":1060,"name":"main_callforward_3908_v1_01","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_01.hepta","sha256":"6cba889d9e4f891da17de2bf221934fface6ff41b85cf24bea1edc0842a07654"},{"blob_sha":"c3041a7745551c39704061611afcbfc3541af085","bytes":425250,"name":"main_callforward_3908_v1_02","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_02.hepta","sha256":"6909d77fe96c77a75e7b3bee8a6d9857d293929b7688d702a968cdb08aca4f88"},{"blob_sha":"2612b2350eb63045fd5f3ef116f41a09c58e88b9","bytes":374590,"name":"main_callforward_3908_v1_03","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_03.hepta","sha256":"c31e01a30395baedd556bce291b1a0c4e657ef0434f1f4d8ba1768f0428a6173"},{"blob_sha":"f1e555bceea5cbd7fab63f843b3817e5074f18d0","bytes":852,"name":"main_callforward_3908_v1_04","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_04.hepta","sha256":"fa44a3ba9c3e5c4d0bd8e6773d5976dd387b9b96460abb231ea697db715aef46"},{"blob_sha":"8ecf04e3f405f7714b2f254c913571cb25309260","bytes":2222,"name":"main_callforward_3908_v1_05","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_05.hepta","sha256":"c6408ca9a66d0bf4bd7fb61b23094cc5528c8a310e5f49d791056718888f3608"},{"blob_sha":"1eafb3e7a9ab0c5cf45e3687ca983e3735a94b43","bytes":551647,"name":"main_callforward_3908_v1_06","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_06.hepta","sha256":"b13da00cf04e55d41e3fcd0ab4273f7b1aca1bfc7d53e4c7287974a01db1390d"},{"blob_sha":"d9b73cbee3f1b1c4e9b6fa50ae8c1eaeb559381a","bytes":2366,"name":"main_callforward_3908_v1_07","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_07.hepta","sha256":"207f5642ee6dfdb29177ec633e832a48d93b3b5a86b3fb594b940993affe3900"},{"blob_sha":"f9788b96840b0bf71fa069f4d2d140491243b030","bytes":421144,"name":"main_callforward_3908_v1_08","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_08.hepta","sha256":"b1066f2529e0679ced829279c47072c2d998fa77c07611d258b3f294a55edabe"},{"blob_sha":"b2cb5abff7701f9bb1103b1c168b717314ed97a1","bytes":11163,"name":"main_callforward_3908_v1_09","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_09.hepta","sha256":"2b36a8c16f710e6aed57b4acc85021515ff3ff41af3c239b1bda7fd66165359d"},{"blob_sha":"59df31327010c42dcf638f7310db508c8306bc86","bytes":272187,"name":"main_callforward_3908_v1_10","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_10.hepta","sha256":"9addd823261770dc6e5b8d187d184d255d3e38b5a123f1fe09f634f7df9ea769"},{"blob_sha":"1147efa2f451ddd8a18592e9654b39aa9add69e4","bytes":1176,"name":"main_callforward_3908_v1_11","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_11.hepta","sha256":"5191c2a3d23697486d59f2185ef9dc127c0928f09dee379e56940726dfe0eede"},{"blob_sha":"f61dbfd2e01541181dec4dc9e1ab542b11fea119","bytes":509580,"name":"main_callforward_3908_v1_12","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_12.hepta","sha256":"06435c9339428cc9c1fb0444992fedfef78982afe6a6d953b11bf32b4f797114"},{"blob_sha":"cce8fa20497ba7c25c60a90a70f04d82239b0721","bytes":7936,"name":"main_callforward_3908_v1_13","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_13.hepta","sha256":"6418c90107114dccff82fcd811c5f379d484b21f6914d92c244df63350d978b2"},{"blob_sha":"3200c4c8cec342e2e622210d3f55b56547113e04","bytes":704,"name":"main_callforward_3908_v1_14","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_14.hepta","sha256":"98ea6a90c32a809f46c6f4566040f215b96cba41d26bd7fded3125847bdd0af7"},{"blob_sha":"cc02ad908cda8121f513fe779e840df3e46906e6","bytes":521654,"name":"main_callforward_3908_v1_15","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_15.hepta","sha256":"b64e025b3e46dcc82e841138db6384282a23915cb9e1d0397d820459b9e493bc"},{"blob_sha":"8fef6800362871fb42c5090bd2e49c144d7c6174","bytes":90901,"name":"main_callforward_3908_v1_16","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_16.hepta","sha256":"d8b82bd90ae52dbf4c6ad28fce20e3c651ddcf698373d7a2b54cf8df58e36c92"},{"blob_sha":"4c5e1017f14cb3bb789e4626342cc21a1e7b3b0a","bytes":145104,"name":"main_callforward_3908_v1_17","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_17.hepta","sha256":"c315ac4016737bb52838c625b6dc580fe423492085e7c49983d44714ea31a02e"},{"blob_sha":"5e1b8dea6d85e4e68865b9521e6d4b5d70eca2b5","bytes":35056,"name":"main_callforward_3908_v1_18","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_18.hepta","sha256":"b6df66f1334314de74b89646574ce61260107f9810465e8478ea8a029a74e902"},{"blob_sha":"d738d0185cb374933f5d701906fea32172ed4d98","bytes":298129,"name":"main_callforward_3908_v1_61","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_61.hepta","sha256":"6696e05d74a2fe453566ebf841e229e5fb10a8057d7be289909734d3e71372c0"},{"blob_sha":"d881e9615459e52210c63aab652c5c4b542d0fef","bytes":418449,"name":"main_callforward_3908_v1_19","path":"tools/current_runtime/main3908_unified_f64_mse_scalar_broadcast_v1/units/main_callforward_3908_v1_19.hepta","sha256":"ba17cd833caeb7a5df74665243a1f925e11d9fda0ef754bdafca643ddf9e983d"},{"blob_sha":"0661c457b36120e4fddfc354d3b23360f120b69b","bytes":90161,"name":"main_callforward_3908_v1_20","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_20.hepta","sha256":"d6ed892e28e7334ed8284e79fa0d5d286bcdf8f543ad983e4d0ba74b917681bc"},{"blob_sha":"87920d9d4204a03bd0d2ac313aaa0a9e2ae8cac2","bytes":349491,"name":"main_callforward_3908_v1_21","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_21.hepta","sha256":"6ffddc7070635883dc66b598c374233b864905768c2c487957cdf24d67b881e5"},{"blob_sha":"07e054bca011bd9ab26ff60536833fb46938c49f","bytes":134840,"name":"main_callforward_3908_v1_22","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_22.hepta","sha256":"ccf8b9fa9583d68c2784baf666bfc7441f69892c64e35389d2ed72497663a2ca"},{"blob_sha":"6e32f2f7f182d0ccd69c90e0f3807e47a8d1f0e3","bytes":294122,"name":"main_callforward_3908_v1_23","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_23.hepta","sha256":"ff1d921a14bef65dbf91b2a026d4564dd5b3bac2a78fede1fb2443c1de88aee7"},{"blob_sha":"2b58736c8d37068931cbf72d6c5b4b1cc41a4dec","bytes":198453,"name":"main_callforward_3908_v1_24","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_24.hepta","sha256":"19e1af141c8b7fea62a79fb61d5b7bc0cad5b333a5d09938b72839079af6b37e"},{"blob_sha":"8e18e3986a39171c3a2d1f13fcdc11c8dfd7a0a2","bytes":231151,"name":"main_callforward_3908_v1_25","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_25.hepta","sha256":"8c3b7adb9d42a650b82d021e58fdd08b2af717a0e624dd7c6f22e3127835808e"},{"blob_sha":"d6ba8ab81c03452aebaf473acdc3e5e90922de2f","bytes":211286,"name":"main_callforward_3908_v1_26","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_26.hepta","sha256":"16f27e20c3b25bcf0e936a563db46cff8fbca4c276b82f0ff113bba70660362d"},{"blob_sha":"fa485b9f31f83d6729682d423bcebf9449d2ec52","bytes":334383,"name":"main_callforward_3908_v1_27","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_27.hepta","sha256":"f374fbf141f793353aa93af2157846988574f205629b48755caf3b47357ff11a"},{"blob_sha":"0bf5fa446f4fb49fe902416bd4c2366d1d95cc6d","bytes":257102,"name":"main_callforward_3908_v1_28","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_28.hepta","sha256":"29d3b2da9d30abcf999970418e167a1d27de4e0f801c90a74e128f62e046bb44"},{"blob_sha":"162a0e26252980eff7217aab7be6bc4b342746a0","bytes":76249,"name":"main_callforward_3908_v1_29","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_29.hepta","sha256":"66b5904b679ea4bb91ac86352888e06376c58bd0992e946eaecc28f4f8524298"},{"blob_sha":"abdedd376b3167836239f3f2435a774bf6a789e6","bytes":235875,"name":"main_callforward_3908_v1_30","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_30.hepta","sha256":"5cd5afc30e4eb390187c262ab093173976a6d26f4796e1071bc774610d91070c"},{"blob_sha":"c6097f088decadac9e73593e30ae71bef9fa059a","bytes":8511,"name":"main_callforward_3908_v1_31","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_31.hepta","sha256":"1d07a0cb451773ab189352ff6820ee6ff4e68a97ba956c82e183dccf5ae9872e"},{"blob_sha":"aac6eb99ef50954717b7e41c39fbfeca433797dd","bytes":360340,"name":"main_callforward_3908_v1_32","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_32.hepta","sha256":"c9a9bc515de4b97628585f0ad5183764af8f79af3793324321cda26523627c58"},{"blob_sha":"f3d7bc8e98abbedc5440feb188b006ad353c0de4","bytes":386548,"name":"main_callforward_3908_v1_33","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_33.hepta","sha256":"b9aff83377f78282eaa4c21c27a4c9cdd85e05ce7dd279e2f72c540c0fd832b9"},{"blob_sha":"6919fa7dc557093da4dac649c4b99d2249a72bb9","bytes":195545,"name":"main_callforward_3908_v1_34","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_34.hepta","sha256":"2e7b63a2d1625c07e5b2fddba2e27100d714db70a0ef97e84e31892a02f746b0"},{"blob_sha":"0c034a98c18fe9eade6d3912c892104a3835f526","bytes":197037,"name":"main_callforward_3908_v1_35","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_35.hepta","sha256":"db892380de9b0bd54661aa16b6dde51149a4fd3e8b7ad6d43ea41f5308ddd466"},{"blob_sha":"b2792a72686d644bef801d6936a9552bf813f283","bytes":373632,"name":"main_callforward_3908_v1_36","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_36.hepta","sha256":"a2d13bfd191dc200210b355e5c182ce071ac7536a99abe852cc48a1358ab3261"},{"blob_sha":"e39a62d5e0f14021466e2e266e01b0cb73675f5e","bytes":24404,"name":"main_callforward_3908_v1_37","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_37.hepta","sha256":"a420016965d229e000ff046086c3304b8b1982778304f953db7998732cde5a7a"},{"blob_sha":"698fef1bb39ca4d6013cf4dd1e9f23290dab58a0","bytes":191404,"name":"main_callforward_3908_v1_38","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_38.hepta","sha256":"39ebc5bb6865669f437bfc61b6be6b118caa1b592b2249570f653f5215275a6e"},{"blob_sha":"ee7ab810e7b1d6399dda26572863caa78ade3b8e","bytes":259675,"name":"main_callforward_3908_v1_39","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_39.hepta","sha256":"ee00d7d08486d515e279a3f664a7d49a6222c85e852f605d0fba56caf3fba51e"},{"blob_sha":"79075c682dfc3af8969df0976a0ad5d017cd57c9","bytes":169471,"name":"main_callforward_3908_v1_40","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_40.hepta","sha256":"ad83a77e41b580d326613f31a898b1a9b97b9a154fcbad4648fb12a7eb861bf7"},{"blob_sha":"b01b8eeabe6d5320d4594c9ac118fe2e5be9ded3","bytes":371085,"name":"main_callforward_3908_v1_41","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_41.hepta","sha256":"a1ff912fba42ffdbd78d9ee2a5039722a2c5954f5aef5edaaa88983ab8191ec6"},{"blob_sha":"4f3ff6bd4674fd2bc6e0f1d6d9e7c56070f36344","bytes":219148,"name":"main_callforward_3908_v1_42","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_42.hepta","sha256":"90774de102b1e8665af1f618c70a6435a10b7adbb0c2845af4f58c10a94a106e"},{"blob_sha":"71535b79b073ceb4fd5b59a108ed9c9d62e26ffa","bytes":214865,"name":"main_callforward_3908_v1_43","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_43.hepta","sha256":"0c9ae43bdd4901f76641c335dd22cfbbce75e94c7baf8dc55ce414072ee5faff"},{"blob_sha":"e64c83dbc99306003bb71733b1459e3fedafd522","bytes":307660,"name":"main_callforward_3908_v1_44","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_44.hepta","sha256":"f209486e5543685511deb6d0c9ba9982983df6bda41551ccfbd46bdf8167d4ba"},{"blob_sha":"79faf215a4756db0261e8fced1a5b8ba53f9e77d","bytes":87870,"name":"main_callforward_3908_v1_45","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_45.hepta","sha256":"8e6f4e6d9eefe69b33b7add69b29f5717eb1b4918c5d69a4bb50026853d3bc0b"},{"blob_sha":"22221eb016eea41c44e7f4d242b256f4456c92d6","bytes":360484,"name":"main_callforward_3908_v1_46","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_46.hepta","sha256":"26eec74072567dc83de7a388e5bbf0da0910346bf72dee88585e4080c84d405b"},{"blob_sha":"57316c1364b98983425cb35b935842d64b68adf8","bytes":300079,"name":"main_callforward_3908_v1_47","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_47.hepta","sha256":"f41688add8f14dc8dafbc69241b6d71dfacb9e6a192c991a21aa751990b5d2b3"},{"blob_sha":"6e99bf212deba83f8d582c0072607160d86d6b4a","bytes":241387,"name":"main_callforward_3908_v1_48","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_48.hepta","sha256":"963d976660b3f5d80cb360928f3927cf4d69f427173dcb4ef6edf1d09457c8fd"},{"blob_sha":"25b94158a2f2d453be1c19502e0906ed2feb340d","bytes":396404,"name":"main_callforward_3908_v1_49","path":"tools/current_runtime/main3908_unified_f64_mse_scalar_broadcast_v1/units/main_callforward_3908_v1_49.hepta","sha256":"22872fa12bb314bc1c46a51f74423e851862d8c2a4051e56a138907deb95de4c"},{"blob_sha":"0c0bcadd49d0f30da38a1368afe1bea59370aac0","bytes":281448,"name":"main_callforward_3908_v1_50","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_50.hepta","sha256":"574035491e8d3de502d3b8a867ecc74200dd7dd15be8c070bbb917afc2a60ede"},{"blob_sha":"6c6c933b55a5c421337ba73655fec4804dd117b4","bytes":251855,"name":"main_callforward_3908_v1_51","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_51.hepta","sha256":"2f5a7abe6ac8677b52df4bfe43c7afcd0f4d81dc5b6bee7dcf06754d6eea6a3d"},{"blob_sha":"7445f83dfa07a84cfe75e5ae38877451d9135546","bytes":283933,"name":"main_callforward_3908_v1_52","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_52.hepta","sha256":"68448f15652e810347c7577162da6bcc81c3ab9469b3d1155bbf0668cae6e4e8"},{"blob_sha":"6b9c2e2197b897ae40efc55b0dcb4cd2b46a85c2","bytes":179729,"name":"main_callforward_3908_v1_53","path":"tools/current_runtime/main3908_unified_f64_mse_scalar_broadcast_v1/units/main_callforward_3908_v1_53.hepta","sha256":"89a5c8b02601aff120cdbc01e59e5ef78bea6604b945e7c457c6462109b20f39"},{"blob_sha":"1ef32b04a38373c3fe2cc40a8f2fe91a17e71e20","bytes":270875,"name":"main_callforward_3908_v1_54","path":"tools/current_runtime/main3908_unified_f64_mse_mean_v1/units/main_callforward_3908_v1_54.hepta","sha256":"8e0e8a59fc38efae5a7f129761b5f8ff0b3f13b4af2b66ef1dc09b4708128e30"},{"blob_sha":"e715ef5447cf7ea3e738bc9cbb4038831f715ed6","bytes":298832,"name":"main_callforward_3908_v1_55","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_55.hepta","sha256":"fba717a8503192e03229a459211c0942a52ce420bec201ad8d41d8dd40067f5c"},{"blob_sha":"dd3e9dfa7bfd9593c8abbaa22295ee9627c4a68d","bytes":342163,"name":"main_callforward_3908_v1_56","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_56.hepta","sha256":"867a51cfa993ee24c273061dd64ec12690ed0315cb9f1b6af89033741db81bc7"},{"blob_sha":"346b67f038779e8fcf9b7c0b1550558b12b0ccde","bytes":310949,"name":"main_callforward_3908_v1_57","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_57.hepta","sha256":"49963634f323b65e30f50438b30e9d3c7607c5f75f7f9bb9af613fa2d47138dc"},{"blob_sha":"9675fa879f4797749830fd27be28f6e8e5d37a38","bytes":224618,"name":"main_callforward_3908_v1_58","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_58.hepta","sha256":"397a38850f32b057221488aa0fdaf13a578194324ffdb71deaa990e339b32e4e"},{"blob_sha":"ad7caf09f8aebc1795cc247b554145f0b810f644","bytes":82796,"name":"main_callforward_3908_v1_59","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_59.hepta","sha256":"da2c28072574e3fcd06358674463d91f0db5bc1ce9ea57e66acfe1918b3acd2d"},{"blob_sha":"67be027278d1e5b8dbfa3b81c7caa1087ae1ce24","bytes":236075,"name":"main_callforward_3908_v1_60","path":"tools/current_runtime/main3908_unified_f64_mse_reduction_v1/units/main_callforward_3908_v1_60.hepta","sha256":"2ea8bf40533663f20846d0759f4977a2237087fe2a0756201aa77944f6d42ba4"},{"blob_sha":"e13e41741953fbf0e00f2c330bebcf660b8c57ed","bytes":26483,"name":"owners","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/owners.hepta","sha256":"09274f88c68676e369501fbd3883a1799bea857786e6a962dfb8dfb4b177cc19"}],"schema":"heptatorch.mse4005.scalar-view44-exact-parent-binding.v1"}''')
EXPECTED_FUNCTIONS = json.loads(r'''[{"name":"view","before":{"blob_sha":"0369ed8adb6c19c2bb0aef4e8fd5a45c9e633650","bytes":2196,"sha256":"bd33f4c76af44eb036ddb8a0dfb170aeef159ffc1e54c91435c7b93903a3a295"},"after":{"blob_sha":"1118dfea1a06e5b870b406ad3b4dc35070f50b06","bytes":5525,"sha256":"d2f04ce130f04863a18f57e6a6276855c8088d6bc108660556284af2d5fb0330"},"before_ABI":{"parameters":["mutbuf","u64","u64","u64"],"results":["u64"],"effects":["read","trap","write"]},"ABI":{"parameters":["mutbuf","u64","u64","u64"],"results":["u64"],"effects":["read","trap","write"]},"normalized_ABI":{"parameters":["mutbuf","u64","u64","u64"],"results":["u64"],"effects":["read","trap","write"]},"complete_edits":[{"ordinal":0,"offset":493,"before":{"blob_sha":"4cb384c5e4fc930e6651b333a55dcd181998533c","bytes":41,"sha256":"01126c9f0e33d37ac807e9f959f158a661ff33b5cf2a5b417eeb8760b0733ea0"},"after":{"blob_sha":"c755b8b5b04d18ceffdcfd9265941a1b0c76e3fe","bytes":55,"sha256":"3ca3bb2d0d150fbe4711f769acc873f8ced1631cb24aa2aa12e5e24ba6fb3c22"},"complete_before":{"blob_sha":"0369ed8adb6c19c2bb0aef4e8fd5a45c9e633650","bytes":2196,"sha256":"bd33f4c76af44eb036ddb8a0dfb170aeef159ffc1e54c91435c7b93903a3a295"},"complete_after":{"blob_sha":"7fccd336a7e36670c8332174f8def154226ed980","bytes":2210,"sha256":"df694ee4d6ac648cc47d9c8e50d41a1079370a8f018583f10174431b7d53a025"}},{"ordinal":1,"offset":660,"before":{"blob_sha":"e638c1b2a86440b41a7a9f9784ba06d2d1c0e97a","bytes":45,"sha256":"abfbb339db3da4c157fd8dbf5c44867fab0daa0d569232120392480ff84ccf80"},"after":{"blob_sha":"6e1649c6bba15c68bdcf872cce3f716533935b50","bytes":3360,"sha256":"f86556b1aef01d3f3fb44c5fed6f64046eeb3707de65d33584d3631b2f8e7bd7"},"complete_before":{"blob_sha":"7fccd336a7e36670c8332174f8def154226ed980","bytes":2210,"sha256":"df694ee4d6ac648cc47d9c8e50d41a1079370a8f018583f10174431b7d53a025"},"complete_after":{"blob_sha":"1118dfea1a06e5b870b406ad3b4dc35070f50b06","bytes":5525,"sha256":"d2f04ce130f04863a18f57e6a6276855c8088d6bc108660556284af2d5fb0330"}}],"exact_edits":2,"whole_forward":true,"whole_inverse":true},{"name":"saved6prefix_v1_prepare","before":{"blob_sha":"3d12218bf4a14adefcc30bced0126d3f789c64ca","bytes":2761,"sha256":"d3f37696d6afaa8edfbbdaf6ad9eb6c360ec7e9fc043fe6f4251efa89a11fbb0"},"after":{"blob_sha":"dffa8e80de162e8b34333a2f486fde60107e2f61","bytes":17968,"sha256":"aac70e871b282db753886fef30108b228b595acb0ce75228c0f58e5c4ae695aa"},"before_ABI":{"parameters":["readbuf","mutbuf","u64"],"results":["u64"],"effects":["read","trap","write"]},"ABI":{"parameters":["readbuf","mutbuf","u64"],"results":["u64"],"effects":["read","trap","write"]},"normalized_ABI":{"parameters":["readbuf","mutbuf","u64"],"results":["u64"],"effects":["read","trap","write"]},"complete_edits":[{"ordinal":0,"offset":0,"before":{"blob_sha":"527c332e019007284aeacd7106df0cb431ecc24e","bytes":107,"sha256":"c1128684f894c14ecec6cbfaf302db299ea5c5b8e464ef995294e63ee8844550"},"after":{"blob_sha":"2147efa8f237036598b93e1791f77099fbcd05b9","bytes":15314,"sha256":"64021a2ba46e8ee8fe8be4d571033b262aaa0c690e75a008a872b125622c2be4"},"complete_before":{"blob_sha":"3d12218bf4a14adefcc30bced0126d3f789c64ca","bytes":2761,"sha256":"d3f37696d6afaa8edfbbdaf6ad9eb6c360ec7e9fc043fe6f4251efa89a11fbb0"},"complete_after":{"blob_sha":"dffa8e80de162e8b34333a2f486fde60107e2f61","bytes":17968,"sha256":"aac70e871b282db753886fef30108b228b595acb0ce75228c0f58e5c4ae695aa"}}],"exact_edits":1,"whole_forward":true,"whole_inverse":true},{"name":"binary","before":{"blob_sha":"66fceaa06cc7fca2bc8f94fd6cd14d86aa82922b","bytes":5072,"sha256":"83c45a87643cab185ad379a64bedd675be2c744b2839b3017b16154708fdcb6d"},"after":{"blob_sha":"450dad1e0438865c6400ecc1f9b5d13459ffbb58","bytes":8397,"sha256":"b3f84d9422eae15a281468ff82d69cf6aa371d1a83cf16858b18260861055c12"},"before_ABI":{"parameters":["mutbuf","u64","u64","u64"],"results":["u64"],"effects":["read","trap","write"]},"ABI":{"parameters":["mutbuf","u64","u64","u64"],"results":["u64"],"effects":["read","trap","write"]},"normalized_ABI":{"parameters":["mutbuf","u64","u64","u64"],"results":["u64"],"effects":["read","trap","write"]},"complete_edits":[{"ordinal":0,"offset":1069,"before":{"blob_sha":"2fbee5b14c34b4aefdbe0627ead467dff43c1f5f","bytes":30,"sha256":"20cc473b629fe12a711b6f17e08e5d8c73b74108c6f6ec15f8ec0e994486cfaa"},"after":{"blob_sha":"888cc64fccd783d94e9d760deb05637fccdef4f9","bytes":186,"sha256":"b77e73c51e9f0d1ea098050db08d9e5125c3d5cda8cdd9a8adaa5dd5cb8f47e2"},"complete_before":{"blob_sha":"66fceaa06cc7fca2bc8f94fd6cd14d86aa82922b","bytes":5072,"sha256":"83c45a87643cab185ad379a64bedd675be2c744b2839b3017b16154708fdcb6d"},"complete_after":{"blob_sha":"ea7171baebb8dd4d4a8c8a66468e7b9e39cf99d1","bytes":5228,"sha256":"59de9709ad379f6086013490bc288b20bc28b89af82e30ee5befd537281148c3"}},{"ordinal":1,"offset":3526,"before":{"blob_sha":"9901da45f1ae3a69308e2e8ee1f8fa44f6ac46ca","bytes":79,"sha256":"4890b1b999f7e8d758e6b4318f343b950f28f83944afce468b629c3051552598"},"after":{"blob_sha":"84c5b0c6890712f072e8a05ad96aa7690d321d3d","bytes":79,"sha256":"5ab23f42b9acec62dbf3a441d3a9d4dcdf150e6497633a586961daa6c48a33aa"},"complete_before":{"blob_sha":"ea7171baebb8dd4d4a8c8a66468e7b9e39cf99d1","bytes":5228,"sha256":"59de9709ad379f6086013490bc288b20bc28b89af82e30ee5befd537281148c3"},"complete_after":{"blob_sha":"5c13be5e99b5f83d5615603f0f3b137786581617","bytes":5228,"sha256":"9e69fc09676e7f46cb61cff4285718cf4b2a332169a93aad1861d2c7be8b4027"}},{"ordinal":2,"offset":2101,"before":{"blob_sha":"5c9f7ec3bca484fcb5d3d1ef4efa8ab617ca09d1","bytes":121,"sha256":"e2792436249299033cef2e20ac3e84b69d7b52e4da95782f037c12b296b004e6"},"after":{"blob_sha":"d10517f24ff57445b23b73edcc59bf88b7d9502b","bytes":137,"sha256":"c9da3874100284e3ed5a138dbf2d5f3e90fa6696fe2bddee9c306d6d35473365"},"complete_before":{"blob_sha":"5c13be5e99b5f83d5615603f0f3b137786581617","bytes":5228,"sha256":"9e69fc09676e7f46cb61cff4285718cf4b2a332169a93aad1861d2c7be8b4027"},"complete_after":{"blob_sha":"1b9192889578290a3358f54f904bad3cb477c5c2","bytes":5244,"sha256":"89698d7454075fcd2774c2719d7806149c7c1aaedeb58c02addadd08fc46df5f"}},{"ordinal":3,"offset":4959,"before":{"blob_sha":"3315ca85692e5ced12f5dd667eb5476f1e7b0a9f","bytes":94,"sha256":"e556c5ee4285c7f69fb66a0741f37ee54f3b4b3b0da097aadfeb31f10c17db64"},"after":{"blob_sha":"f4988f0b7a5462e23206425f56340ae32b2d974d","bytes":3247,"sha256":"63b317831ffc109b1baf8ebe129cd4618610188fc7a2adb2d0285df5844fa6e1"},"complete_before":{"blob_sha":"1b9192889578290a3358f54f904bad3cb477c5c2","bytes":5244,"sha256":"89698d7454075fcd2774c2719d7806149c7c1aaedeb58c02addadd08fc46df5f"},"complete_after":{"blob_sha":"450dad1e0438865c6400ecc1f9b5d13459ffbb58","bytes":8397,"sha256":"b3f84d9422eae15a281468ff82d69cf6aa371d1a83cf16858b18260861055c12"}}],"exact_edits":4,"whole_forward":true,"whole_inverse":true},{"name":"f64binaryad_node_valid","before":{"blob_sha":"5359f8a080ca9b99a92a3ba2171ffdc09f114a9c","bytes":16267,"sha256":"5b50d53e4e5418c57e9504be8a09b47bc457420015eddc77fb7e2da157d244ab"},"after":{"blob_sha":"b26365917f0617e1356b650ab614e489ff7d1b53","bytes":20189,"sha256":"894d9c3fdfad6f7038c8bccc0ad406766b4766f12618b4e70f50d49584213045"},"before_ABI":{"parameters":["mutbuf","u64"],"results":["u64"],"effects":["read","trap","write"]},"ABI":{"parameters":["mutbuf","u64"],"results":["u64"],"effects":["read","trap","write"]},"normalized_ABI":{"parameters":["mutbuf","u64"],"results":["u64"],"effects":["read","trap","write"]},"complete_edits":[{"ordinal":0,"offset":9085,"before":{"blob_sha":"d00f3c014c1dbfeaca57051ac2d3016e8c8522a4","bytes":33,"sha256":"ada323c036227bd79ea4a3296f1191ece06c1a0a2997384f71839b416d8e99d7"},"after":{"blob_sha":"830d9fac5d9fd1951c83c424cfd6a8b45a63a680","bytes":179,"sha256":"954903faa5e591f1495a17a4550c22a67a59d3fbc48f7a5dba60ef595f263646"},"complete_before":{"blob_sha":"5359f8a080ca9b99a92a3ba2171ffdc09f114a9c","bytes":16267,"sha256":"5b50d53e4e5418c57e9504be8a09b47bc457420015eddc77fb7e2da157d244ab"},"complete_after":{"blob_sha":"f6f2951f6ffc8f75172705b4e7bb755774536909","bytes":16413,"sha256":"4333c637b0e6f016feb51d4be90fd26e79dc4fd6db92e6d5167352a7d6ae0c05"}},{"ordinal":1,"offset":14859,"before":{"blob_sha":"5b49f9e2e70ab6ef660516435e55d540ebc6ffca","bytes":73,"sha256":"89019ea92155c5b39eca20fd410284e6b4ad59b70041d5cdbb6d248312eb472f"},"after":{"blob_sha":"eb20f70b60b6c15f3c31bbec3f76d92602b452f0","bytes":73,"sha256":"e4e251b541deca2744a9a7f9dcfb6c4b95f47d22f88083f2436434cb6bc34b40"},"complete_before":{"blob_sha":"f6f2951f6ffc8f75172705b4e7bb755774536909","bytes":16413,"sha256":"4333c637b0e6f016feb51d4be90fd26e79dc4fd6db92e6d5167352a7d6ae0c05"},"complete_after":{"blob_sha":"f86e7e0caf8399c0690941f04ca3c14a0605c1b3","bytes":16413,"sha256":"fe3120c390dd77c8045eb0340107882d1c3a75ba2b006592ed64fa2243732523"}},{"ordinal":2,"offset":10914,"before":{"blob_sha":"19d51be2d5f8d936703d2c23a7d36f352e289278","bytes":68,"sha256":"3688d443c4666324432616b209686059e71878a54fdd2157058c94e10dfd3249"},"after":{"blob_sha":"641b2dba52f4338ecbae91fb8f71c22cbacaeabe","bytes":536,"sha256":"51ac10eb7ce70da3ce4861a4bf130f1aa6aa560b5f47346864cc6b94be2a0d6a"},"complete_before":{"blob_sha":"f86e7e0caf8399c0690941f04ca3c14a0605c1b3","bytes":16413,"sha256":"fe3120c390dd77c8045eb0340107882d1c3a75ba2b006592ed64fa2243732523"},"complete_after":{"blob_sha":"6d142eb82e44bd89f96b3d9a86238d86ac8811b8","bytes":16881,"sha256":"b3726ab70c709beee77a329eb723cb083a0852d73aa5de22685db942346d1fad"}},{"ordinal":3,"offset":12110,"before":{"blob_sha":"f7f5f766186887c5be02fa54f6e4f6fd154647b4","bytes":644,"sha256":"fad9fc0079cc7cfeac35c4a1d207961259e4f5f602541954dc559f048651b4f9"},"after":{"blob_sha":"960fcdfba86ab4886685a56ff548c4af7ab141bd","bytes":3952,"sha256":"cfa2d04f31d1f256dc7244cf5db7a5b7b7a16da3e6a0fb2517d334319f97edaf"},"complete_before":{"blob_sha":"6d142eb82e44bd89f96b3d9a86238d86ac8811b8","bytes":16881,"sha256":"b3726ab70c709beee77a329eb723cb083a0852d73aa5de22685db942346d1fad"},"complete_after":{"blob_sha":"b26365917f0617e1356b650ab614e489ff7d1b53","bytes":20189,"sha256":"894d9c3fdfad6f7038c8bccc0ad406766b4766f12618b4e70f50d49584213045"}}],"exact_edits":4,"whole_forward":true,"whole_inverse":true},{"name":"f64binaryad_saved_check","before":{"blob_sha":"3bfc4d27d4281961bfdb6962265649ea094e7716","bytes":1885,"sha256":"7e21df5a49248078e2f8a96d6ca3524c1fa8b355c2002d2ff93313b296b1225f"},"after":{"blob_sha":"9a185a2ae5a8578b024ada2d51a74408ac44ec91","bytes":1885,"sha256":"a0a6224a1205f1663f780eaddccad891000917c1b69531c02b4c1d4774bb0098"},"before_ABI":{"parameters":["mutbuf","u64"],"results":["u64"],"effects":["read","trap","write"]},"ABI":{"parameters":["mutbuf","u64"],"results":["u64"],"effects":["read","trap","write"]},"normalized_ABI":{"parameters":["mutbuf","u64"],"results":["u64"],"effects":["read","trap","write"]},"complete_edits":[{"ordinal":0,"offset":554,"before":{"blob_sha":"23b2c1db0fed552c1667fcd6abfb21d1a60d0927","bytes":61,"sha256":"b406378c13422b081668c2879ad3b43e9e7ddc05677bb02e3dfa1660bbe855ce"},"after":{"blob_sha":"19b80c6c132abaf0f8b3c11600930257aabd7a74","bytes":61,"sha256":"32f09b32a2e0a9f8b005e0b8c4242842058471163f1ef9c8baf7e5208246362a"},"complete_before":{"blob_sha":"3bfc4d27d4281961bfdb6962265649ea094e7716","bytes":1885,"sha256":"7e21df5a49248078e2f8a96d6ca3524c1fa8b355c2002d2ff93313b296b1225f"},"complete_after":{"blob_sha":"9a185a2ae5a8578b024ada2d51a74408ac44ec91","bytes":1885,"sha256":"a0a6224a1205f1663f780eaddccad891000917c1b69531c02b4c1d4774bb0098"}}],"exact_edits":1,"whole_forward":true,"whole_inverse":true},{"name":"f64binaryad_backward","before":{"blob_sha":"04d39f52e4b22e17bab20d2adfb1d906b6be1e50","bytes":9178,"sha256":"a75ee6183f0c6eb32db5be487d2f914a368c96c52cc5cd923226eec99d888b3f"},"after":{"blob_sha":"f2c15501ac41f7b2d2c26d8404c92b0b8e172571","bytes":15626,"sha256":"73cc3506ef838f3664a510e942ae20caeb368fb0a60a6b6ed616944c56fa52f0"},"before_ABI":{"parameters":["mutbuf","u64","u64","u64"],"results":["u64"],"effects":["read","trap","write"]},"ABI":{"parameters":["mutbuf","u64","u64","u64"],"results":["u64"],"effects":["read","trap","write"]},"normalized_ABI":{"parameters":["mutbuf","u64","u64","u64"],"results":["u64"],"effects":["read","trap","write"]},"complete_edits":[{"ordinal":0,"offset":3568,"before":{"blob_sha":"f4e7f1e7231acee40113431c9242c4049aaaac06","bytes":170,"sha256":"147fd400e4b92337efae37628162c32c757716110e99984cb4ca26383cb53571"},"after":{"blob_sha":"03c3cbf87c2ae349002e07565122b49459d4d538","bytes":176,"sha256":"3e312df75751177f8d6eb117ee924ee3ebda7e3c011ed1a24692e1525a2ab7e1"},"complete_before":{"blob_sha":"04d39f52e4b22e17bab20d2adfb1d906b6be1e50","bytes":9178,"sha256":"a75ee6183f0c6eb32db5be487d2f914a368c96c52cc5cd923226eec99d888b3f"},"complete_after":{"blob_sha":"8d784b7ad99845a02223d124b93a21608fc4df08","bytes":9184,"sha256":"36c55397e449250dcb6b77d82650294826a3fbb1f3957dde216bab73cd164b03"}},{"ordinal":1,"offset":5215,"before":{"blob_sha":"8670f9347cfff877dd1df9b20e07a8deaa971491","bytes":131,"sha256":"31e61a128a53b49cb4c497d22797b2168105d92b2169de4a4a6de2b80e2f0bd7"},"after":{"blob_sha":"42f27438afff8f49c116de4b8a9d615158288729","bytes":5177,"sha256":"fa1e27b346fa09505a9797c581b19ebbea9d32125c274b1a5db9bb7134323411"},"complete_before":{"blob_sha":"8d784b7ad99845a02223d124b93a21608fc4df08","bytes":9184,"sha256":"36c55397e449250dcb6b77d82650294826a3fbb1f3957dde216bab73cd164b03"},"complete_after":{"blob_sha":"6c6b33aac0f42fa170eecc949dc66e4d7b66368d","bytes":14230,"sha256":"0112e7dddf4ee838490b28f5c44147498f9454fdfd84c2f0621ec7e960dab86e"}},{"ordinal":2,"offset":5484,"before":{"blob_sha":"70165a8b6c6e529c36736c9235ca6dc2584b2bd0","bytes":242,"sha256":"c2acdd8494ca535e35bd4fde594f739bfeffac9bd0968a1c3eb52db54c78e487"},"after":{"blob_sha":"99dec359e5be5bcbb14b0f18f849966c47bca424","bytes":247,"sha256":"c3bba556fc54e0d6dbd7a4114dd7cea860492f35495ce3a3c044b3e07f87cf17"},"complete_before":{"blob_sha":"6c6b33aac0f42fa170eecc949dc66e4d7b66368d","bytes":14230,"sha256":"0112e7dddf4ee838490b28f5c44147498f9454fdfd84c2f0621ec7e960dab86e"},"complete_after":{"blob_sha":"05a4e1a7cccbc5a7c6a3e03695d3399b00a56952","bytes":14235,"sha256":"b151065752053cc9f5ac77eddc711bfcb5974f5299778ceed5673722f82d88c4"}},{"ordinal":3,"offset":5731,"before":{"blob_sha":"4cdee3ddf5aec8d1c6ead47d582f9d1045ac7037","bytes":131,"sha256":"41b3cc23e5f32cc74c14cb731f1891c57462acae6ddca54bdae27bd012106704"},"after":{"blob_sha":"a1f4150f7675384a9c9cbd15850ab89ea1dd022c","bytes":960,"sha256":"bd8ffa3df5714e5f1c7c6d153640a64bbb135089335da32d32b973f7a60c3391"},"complete_before":{"blob_sha":"05a4e1a7cccbc5a7c6a3e03695d3399b00a56952","bytes":14235,"sha256":"b151065752053cc9f5ac77eddc711bfcb5974f5299778ceed5673722f82d88c4"},"complete_after":{"blob_sha":"3bd7a3794273c07c9fb9a04557b7b93371df01d2","bytes":15064,"sha256":"f2aa0fb88d9eee572f407d53994472baf80927b914436cf47895961c2dbb6e00"}},{"ordinal":4,"offset":9610,"before":{"blob_sha":"b9d1208db8aedc752c61b2ca4d802bc26ab43cd2","bytes":453,"sha256":"7bea0de3cce7aa629fd53b2bde9392784cd305dde8c2d830fa0b205a7862f6df"},"after":{"blob_sha":"995622457b3d1beb47a3ea07926effae15a9e31b","bytes":1015,"sha256":"d4b72ebe32f89c0b92c19ba5e03b671f01c860f77f476ae061127dcada1d6369"},"complete_before":{"blob_sha":"3bd7a3794273c07c9fb9a04557b7b93371df01d2","bytes":15064,"sha256":"f2aa0fb88d9eee572f407d53994472baf80927b914436cf47895961c2dbb6e00"},"complete_after":{"blob_sha":"f2c15501ac41f7b2d2c26d8404c92b0b8e172571","bytes":15626,"sha256":"73cc3506ef838f3664a510e942ae20caeb368fb0a60a6b6ed616944c56fa52f0"}}],"exact_edits":5,"whole_forward":true,"whole_inverse":true},{"name":"unifiedhalf2876_previous_command_argument","before":{"blob_sha":"a4c1f44526800af5369bb84b285829c68dd520d8","bytes":4423,"sha256":"75732dd77c418e5a7c320faa9b1c1d80aa2d2694888ef7804b04bd5fb2ed29cd"},"after":{"blob_sha":"204742c1add0e1c6373463d01ad7714d620a4256","bytes":5731,"sha256":"4e1f4cdaf722747f6ec4aa73258d6b276fb4b82044de080ea3ab72243ac09dd1"},"before_ABI":{"parameters":["mutbuf","u64","u64","u64"],"results":["u64"],"effects":["read","trap","write"]},"ABI":{"parameters":["mutbuf","u64","u64","u64"],"results":["u64"],"effects":["read","trap","write"]},"normalized_ABI":{"parameters":["mutbuf","u64","u64","u64"],"results":["u64"],"effects":["read","trap","write"]},"complete_edits":[{"ordinal":0,"offset":3421,"before":{"blob_sha":"8ee61f0b9d5c6e9fa4e6d3122bdd9ca702a43796","bytes":144,"sha256":"30ff53e880b601bdf7a393da7b116207edb42b4fc04c8760d43fab7e5c46f76d"},"after":{"blob_sha":"6cc38f30df107e402e538d48857efcb18089471c","bytes":1452,"sha256":"78919053b0c02cb39677b6bcc023ac17125c998cc1e1f9623657f603531bbcf9"},"complete_before":{"blob_sha":"a4c1f44526800af5369bb84b285829c68dd520d8","bytes":4423,"sha256":"75732dd77c418e5a7c320faa9b1c1d80aa2d2694888ef7804b04bd5fb2ed29cd"},"complete_after":{"blob_sha":"204742c1add0e1c6373463d01ad7714d620a4256","bytes":5731,"sha256":"4e1f4cdaf722747f6ec4aa73258d6b276fb4b82044de080ea3ab72243ac09dd1"}}],"exact_edits":1,"whole_forward":true,"whole_inverse":true},{"name":"rankndetach3227_previous_detach","before":{"blob_sha":"d600a49ddf8584d8a08034ea4cc87e409f95f16b","bytes":2174,"sha256":"d6abb7ddd77e9bae4428720bda739d1d232d07657d521e8c4fcf1d1110eb5fb1"},"after":{"blob_sha":"7c7a26f8609f75245e0cc98daa27664d14d9e7e5","bytes":2483,"sha256":"2cad3b6dff16e2c46c18063f7d3e8cb77fbd0597238cf864a3bb514a202c8183"},"before_ABI":{"parameters":["mutbuf","u64"],"results":["u64"],"effects":["read","trap","write"]},"ABI":{"parameters":["mutbuf","u64"],"results":["u64"],"effects":["read","trap","write"]},"normalized_ABI":{"parameters":["mutbuf","u64"],"results":["u64"],"effects":["read","trap","write"]},"complete_edits":[{"ordinal":0,"offset":1179,"before":{"blob_sha":"f9b0ae7a3c72e75a58608035a6fa7aa8a5fdf4d1","bytes":50,"sha256":"4c8e23b6831f4a76199ce4ce272b900001fc5a50dcdc45808fc319c077f952c4"},"after":{"blob_sha":"6a8621d7ae56831f1e0693f4fd2eb2cb62af0131","bytes":359,"sha256":"61cafa999fe4c65e07537c48e15cf5de426114ae4abc028b90412ed2ac4e6620"},"complete_before":{"blob_sha":"d600a49ddf8584d8a08034ea4cc87e409f95f16b","bytes":2174,"sha256":"d6abb7ddd77e9bae4428720bda739d1d232d07657d521e8c4fcf1d1110eb5fb1"},"complete_after":{"blob_sha":"7c7a26f8609f75245e0cc98daa27664d14d9e7e5","bytes":2483,"sha256":"2cad3b6dff16e2c46c18063f7d3e8cb77fbd0597238cf864a3bb514a202c8183"}}],"exact_edits":1,"whole_forward":true,"whole_inverse":true},{"name":"mse_f64_v1_operand_valid","before":{"blob_sha":"16c55f564dadb311a604f2aeba9b125e774b29dc","bytes":2538,"sha256":"51f8c47429c65557d4e31a4b040be9cf88183b6c7a7dddb7608ee3d2b505d738"},"after":{"blob_sha":"422c65a0cd95c7763b1a86a5c3475d95d817e0cf","bytes":3048,"sha256":"611e60039ec08788540e8bbb85f444856bbb761dab30e0abad7d5b800bacb842"},"before_ABI":{"parameters":["mutbuf","u64"],"results":["u64"],"effects":["read","trap","write"]},"ABI":{"parameters":["mutbuf","u64"],"results":["u64"],"effects":["read","trap","write"]},"normalized_ABI":{"parameters":["mutbuf","u64"],"results":["u64"],"effects":["read","trap","write"]},"complete_edits":[{"ordinal":0,"offset":1630,"before":{"blob_sha":"a892b7f1a959f477f50d4566bfa4ce8a0304c345","bytes":85,"sha256":"45fc3eb6c962d9a6c4c1f976e3011b4cc22488e7abbf2367c45de17b02015565"},"after":{"blob_sha":"853abfdff2aea46ce171bd518f263d0399804738","bytes":87,"sha256":"1cf0688688974f6bea5020074baf4dbe7c9735956f5133e5270320ede521dd50"},"complete_before":{"blob_sha":"16c55f564dadb311a604f2aeba9b125e774b29dc","bytes":2538,"sha256":"51f8c47429c65557d4e31a4b040be9cf88183b6c7a7dddb7608ee3d2b505d738"},"complete_after":{"blob_sha":"13f6faee27a42a44efa1d576be1c1fc8cf069c0f","bytes":2540,"sha256":"6df61b3246ebbdabe641581d407dbea7e4e5e612ed43bf3b58a973f8ef8f8a15"}},{"ordinal":1,"offset":1876,"before":{"blob_sha":"e078f67ae2138612dddc77601b6422ed6c6e7e45","bytes":70,"sha256":"51978b916114d2a10ec29d01720c1d1de45b6bcc321102e62f4095069a561155"},"after":{"blob_sha":"dac60fa62738fb668023dd4f47c7ceb8e5440e7b","bytes":578,"sha256":"fbbe24282066f2c59b2ba1ba180a72500a3bcb2f15f865c75179bcf4a85174fe"},"complete_before":{"blob_sha":"13f6faee27a42a44efa1d576be1c1fc8cf069c0f","bytes":2540,"sha256":"6df61b3246ebbdabe641581d407dbea7e4e5e612ed43bf3b58a973f8ef8f8a15"},"complete_after":{"blob_sha":"422c65a0cd95c7763b1a86a5c3475d95d817e0cf","bytes":3048,"sha256":"611e60039ec08788540e8bbb85f444856bbb761dab30e0abad7d5b800bacb842"}}],"exact_edits":2,"whole_forward":true,"whole_inverse":true},{"name":"mse_f64_v1_check","before":{"blob_sha":"76c43cc0fba454bc9227b10825c12538c4d6723a","bytes":5548,"sha256":"67f16d5576fc3378b0f647a1b2bb384fce700e9b2b4c849f9abe2a4c95d596ff"},"after":{"blob_sha":"6c7b18d12194b65acb0cb3c4266eeca0ea557f5c","bytes":6075,"sha256":"f6fd0254873199be195beabb7f84a7ccd383e7bd1a22520c59bb7a710999ac5c"},"before_ABI":{"parameters":["mutbuf","u64","u64"],"results":["u64"],"effects":["read","trap","write"]},"ABI":{"parameters":["mutbuf","u64","u64"],"results":["u64"],"effects":["read","trap","write"]},"normalized_ABI":{"parameters":["mutbuf","u64","u64"],"results":["u64"],"effects":["read","trap","write"]},"complete_edits":[{"ordinal":0,"offset":2740,"before":{"blob_sha":"bd6be747d363eb3e45f84d462fbe62b3d7ff94fa","bytes":104,"sha256":"0bed6c0802873310b392e70ed2e71b9adf3547106ddbb6535faabe6c127bdc03"},"after":{"blob_sha":"507f88d06830de62456b33f06f2b4df96ab9a292","bytes":108,"sha256":"e8333709fc70ff14318b76f1bbf637c372d47326f8c0a6ccf96f9bac6b3adef1"},"complete_before":{"blob_sha":"76c43cc0fba454bc9227b10825c12538c4d6723a","bytes":5548,"sha256":"67f16d5576fc3378b0f647a1b2bb384fce700e9b2b4c849f9abe2a4c95d596ff"},"complete_after":{"blob_sha":"6a862c74993b3f577668f16e1ada6daaeaef5f7c","bytes":5552,"sha256":"1a6915a874bf0193f9ffca3025a20e630bc86fba08a0454cc2f5dec123273c9c"}},{"ordinal":1,"offset":3477,"before":{"blob_sha":"73e9e230cada6661553debaf2d3bfed19d807e6b","bytes":75,"sha256":"b8814d5d33ed2b3061333aa9e9ece4f3adfa6144f5f000348e9bdba2d5d011c0"},"after":{"blob_sha":"d631c7536a8f673ecfeceaa5002b06dc6fe894c7","bytes":598,"sha256":"d1db93fac93f2471f1194af711eb7ca5d23f972e122f5420abadab6678069d39"},"complete_before":{"blob_sha":"6a862c74993b3f577668f16e1ada6daaeaef5f7c","bytes":5552,"sha256":"1a6915a874bf0193f9ffca3025a20e630bc86fba08a0454cc2f5dec123273c9c"},"complete_after":{"blob_sha":"6c7b18d12194b65acb0cb3c4266eeca0ea557f5c","bytes":6075,"sha256":"f6fd0254873199be195beabb7f84a7ccd383e7bd1a22520c59bb7a710999ac5c"}}],"exact_edits":2,"whole_forward":true,"whole_inverse":true},{"name":"mse_f64_v1_edges","before":{"blob_sha":"a0e6eaa2f337628cbdc7af592b1887281b342e1d","bytes":3793,"sha256":"c2a6317c8a10964a21c749c13e85d21f6c3183eafeb07b45765635a8eff01857"},"after":{"blob_sha":"ab8bae9e4c6cd45fa85a4559194c6eb10bcaae6e","bytes":4084,"sha256":"cd19917ee9bf83396544d113a360992941ae9cbed51eb09ef61058962b83e0a8"},"before_ABI":{"parameters":["mutbuf","u64","u64","u64","u64"],"results":["u64"],"effects":["read","trap","write"]},"ABI":{"parameters":["mutbuf","u64","u64","u64","u64"],"results":["u64"],"effects":["read","trap","write"]},"normalized_ABI":{"parameters":["mutbuf","u64","u64","u64","u64"],"results":["u64"],"effects":["read","trap","write"]},"complete_edits":[{"ordinal":0,"offset":874,"before":{"blob_sha":"cf9404bddf791b7d831a1ed59b4d89da7d2463fe","bytes":30,"sha256":"200997ea7a0976dab2908db30534d27c1123689be07d8353a535151b478c122e"},"after":{"blob_sha":"f31ff4c5651c1e2a4fb980b4a98ab22962f6c01b","bytes":321,"sha256":"fadb23ca08907adda837c95a1563cdc95d7e50c14f7fe99c5b295fea16f4b900"},"complete_before":{"blob_sha":"a0e6eaa2f337628cbdc7af592b1887281b342e1d","bytes":3793,"sha256":"c2a6317c8a10964a21c749c13e85d21f6c3183eafeb07b45765635a8eff01857"},"complete_after":{"blob_sha":"ab8bae9e4c6cd45fa85a4559194c6eb10bcaae6e","bytes":4084,"sha256":"cd19917ee9bf83396544d113a360992941ae9cbed51eb09ef61058962b83e0a8"}}],"exact_edits":1,"whole_forward":true,"whole_inverse":true},{"name":"mse_f64_v1_apply","before":{"blob_sha":"24ba3d30baceda483c8eaf851862d951543a201e","bytes":4883,"sha256":"f868276988c538fad81f8e58aba996228a2d9e0d1214ed8e58363757a9839373"},"after":{"blob_sha":"d559b4cfdfba5e2be33faceffde1a58922dec25a","bytes":15486,"sha256":"2952711b1df49ea2f0e8603cb5c15fbdad944eff7bf0fefbe38d6e78860cb54c"},"before_ABI":{"parameters":["mutbuf","u64","u64","u64","u64"],"results":["u64"],"effects":["read","trap","write"]},"ABI":{"parameters":["mutbuf","u64","u64","u64","u64"],"results":["u64"],"effects":["read","trap","write"]},"normalized_ABI":{"parameters":["mutbuf","u64","u64","u64","u64"],"results":["u64"],"effects":["read","trap","write"]},"complete_edits":[{"ordinal":0,"offset":3252,"before":{"blob_sha":"fe52fc8b885288fff893b0d850fc06d410bc6c52","bytes":178,"sha256":"cf306fc16618054a92ef8579f370f1b8425eb4f5098101631677491861ec9186"},"after":{"blob_sha":"944f85a7dfdc3567a5fc5cb54d17e771de2a30c6","bytes":183,"sha256":"e4b896ef022062b0790212a29660aced0226721025921acb1fde3b814b989777"},"complete_before":{"blob_sha":"24ba3d30baceda483c8eaf851862d951543a201e","bytes":4883,"sha256":"f868276988c538fad81f8e58aba996228a2d9e0d1214ed8e58363757a9839373"},"complete_after":{"blob_sha":"c13f2a89caa29b96bf308e629f3bd1c1f2422a1d","bytes":4888,"sha256":"14ab3698f9b773e2ae47fa23339336e76bd55ea9d72563c885cb130a114c7a50"}},{"ordinal":1,"offset":3738,"before":{"blob_sha":"1bd4b38341768079dd278056cc1ddcefaa34f10f","bytes":112,"sha256":"7fd19562b15d85d0649765f2c655ad8c5554b8f4eec597cbc01aee2927c3661d"},"after":{"blob_sha":"b5760ccf64c9e0489beeef6bda7dd958b2169c5b","bytes":10710,"sha256":"2191a84fefa85e377ed3fcb4e342c193fe86d8c966e410d52e9429c72a4c39f5"},"complete_before":{"blob_sha":"c13f2a89caa29b96bf308e629f3bd1c1f2422a1d","bytes":4888,"sha256":"14ab3698f9b773e2ae47fa23339336e76bd55ea9d72563c885cb130a114c7a50"},"complete_after":{"blob_sha":"d559b4cfdfba5e2be33faceffde1a58922dec25a","bytes":15486,"sha256":"2952711b1df49ea2f0e8603cb5c15fbdad944eff7bf0fefbe38d6e78860cb54c"}}],"exact_edits":2,"whole_forward":true,"whole_inverse":true}]''')
EXPECTED_MOVES = json.loads(r'''[{"name":"tosgd_try_previous_drop","from_unit":"main_callforward_3908_v1_50","to_unit":"main_callforward_3908_v1_51","identity":{"blob_sha":"8daff36d6d3ed12b07040a5a8b24184dfa510f8d","bytes":4236,"sha256":"7df031a83f7b06083ba03391a8f432e22c688cb86203a40d873e7f90a809a655"},"ABI":{"parameters":["mutbuf","u64"],"results":["u64"],"effects":["read","trap","write"]}}]''')
COMPONENT_NORMALIZED = json.loads(r'''{"bytes":730976,"sha256":"ee3c038b86ba0d1fae8155cb484f1dc331e6d274631e9e49fe0e93cb703ec992"}''')
ORIGINAL_COMPONENT_NORMALIZED = {"bytes":55113,"sha256":"3e1c2add02c9af18b6162863bf5e541914618f264ccffa69a1347bb47fd4fe96"}
PRIOR_CORRECTIVE_COMPONENT_NORMALIZED = json.loads(r'''{"bytes":479469,"sha256":"b3fd573b8369d9137feabd1b110213c13c4683c634123ed1eb0404a50b8277da"}''')
FORWARD_PARAMETER_SOURCES = json.loads(r'''[{"path":"tools/current_runtime/main3908_f64_forward_admission_v1/function-component.json","blob_sha":"95bb5f2c629934001e0b211c5141eb719bf6c2c6","bytes":21275,"sha256":"ac54ba07737a70813e76a8c1aac91384e561b6c641cab9b1c593886110b243c6"},{"path":"tools/current_runtime/main3908_f64_parameter_detach_v1/component.json","blob_sha":"c77120546975275c0c7d690701a4b2e2bc748a6d","bytes":10828,"sha256":"233f9a36127498badfec1536caaf03dcb719dd8959b849e07f6a4478946f337d"}]''')
FORWARD_PARAMETER_REVISION = json.loads(r'''{"schema":"heptatorch.view44.forward16-17-parameter-detach.corrective-revision.v1","published_parent_commit":"a375aac656b46d61963e5279f89e0b099be7c804","current_published_source_contract":{"path":"tools/current_runtime/main3908_unified_f64_mse_scalar_view44_v1/contract.json","blob_sha":"e50be32a84dd75cee475de34595d56c002b41570","bytes":119398,"sha256":"603abbc79deaa42f108fd714490d157b71c544eb3627af83418918bb8f7f3097"},"current_published_source":{"blob_sha":"d13bb0efb7b5e3e7c910795cba57de65d7520fdd","bytes":13295121,"sha256":"32d62e075787f2f4e51efe96f52c4bbbd2e50def5be72ac94f3985581a1349d5"},"current_published_source_interface":{"blob_sha":"50e7b1717b8eb94af5e700f507246676395f319f","bytes":297862,"path":"tools/current_runtime/main3908_unified_f64_mse_scalar_view44_v1/source-candidate-interface.json","sha256":"ba4d9fa8353a37cac711a702c615c08d96b18ff5f39566c76311ab89387bba17"},"current_published_units":[{"blob_sha":"bd552c2a9b063d5b4f77b20571647cb2273adeb8","bytes":23515,"name":"rng03","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/rng03.hepta","sha256":"7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865"},{"blob_sha":"d70ed7c051e3b1e8cd594af82779cfb5c22a2ffb","bytes":10059,"name":"main_callforward_3908_v1_00","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_00.hepta","sha256":"c1e985157997bf755b3f062b54eece84de9ff4a77ccbbb899aa16de4f2b91994"},{"blob_sha":"dd05d4ba414449c2587827ac4593943e9e1ae7c0","bytes":1060,"name":"main_callforward_3908_v1_01","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_01.hepta","sha256":"6cba889d9e4f891da17de2bf221934fface6ff41b85cf24bea1edc0842a07654"},{"blob_sha":"c3041a7745551c39704061611afcbfc3541af085","bytes":425250,"name":"main_callforward_3908_v1_02","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_02.hepta","sha256":"6909d77fe96c77a75e7b3bee8a6d9857d293929b7688d702a968cdb08aca4f88"},{"blob_sha":"2612b2350eb63045fd5f3ef116f41a09c58e88b9","bytes":374590,"name":"main_callforward_3908_v1_03","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_03.hepta","sha256":"c31e01a30395baedd556bce291b1a0c4e657ef0434f1f4d8ba1768f0428a6173"},{"blob_sha":"f1e555bceea5cbd7fab63f843b3817e5074f18d0","bytes":852,"name":"main_callforward_3908_v1_04","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_04.hepta","sha256":"fa44a3ba9c3e5c4d0bd8e6773d5976dd387b9b96460abb231ea697db715aef46"},{"blob_sha":"8ecf04e3f405f7714b2f254c913571cb25309260","bytes":2222,"name":"main_callforward_3908_v1_05","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_05.hepta","sha256":"c6408ca9a66d0bf4bd7fb61b23094cc5528c8a310e5f49d791056718888f3608"},{"blob_sha":"1eafb3e7a9ab0c5cf45e3687ca983e3735a94b43","bytes":551647,"name":"main_callforward_3908_v1_06","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_06.hepta","sha256":"b13da00cf04e55d41e3fcd0ab4273f7b1aca1bfc7d53e4c7287974a01db1390d"},{"blob_sha":"d9b73cbee3f1b1c4e9b6fa50ae8c1eaeb559381a","bytes":2366,"name":"main_callforward_3908_v1_07","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_07.hepta","sha256":"207f5642ee6dfdb29177ec633e832a48d93b3b5a86b3fb594b940993affe3900"},{"blob_sha":"f9788b96840b0bf71fa069f4d2d140491243b030","bytes":421144,"name":"main_callforward_3908_v1_08","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_08.hepta","sha256":"b1066f2529e0679ced829279c47072c2d998fa77c07611d258b3f294a55edabe"},{"blob_sha":"b2cb5abff7701f9bb1103b1c168b717314ed97a1","bytes":11163,"name":"main_callforward_3908_v1_09","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_09.hepta","sha256":"2b36a8c16f710e6aed57b4acc85021515ff3ff41af3c239b1bda7fd66165359d"},{"blob_sha":"59df31327010c42dcf638f7310db508c8306bc86","bytes":272187,"name":"main_callforward_3908_v1_10","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_10.hepta","sha256":"9addd823261770dc6e5b8d187d184d255d3e38b5a123f1fe09f634f7df9ea769"},{"blob_sha":"1147efa2f451ddd8a18592e9654b39aa9add69e4","bytes":1176,"name":"main_callforward_3908_v1_11","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_11.hepta","sha256":"5191c2a3d23697486d59f2185ef9dc127c0928f09dee379e56940726dfe0eede"},{"blob_sha":"f61dbfd2e01541181dec4dc9e1ab542b11fea119","bytes":509580,"name":"main_callforward_3908_v1_12","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_12.hepta","sha256":"06435c9339428cc9c1fb0444992fedfef78982afe6a6d953b11bf32b4f797114"},{"blob_sha":"cce8fa20497ba7c25c60a90a70f04d82239b0721","bytes":7936,"name":"main_callforward_3908_v1_13","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_13.hepta","sha256":"6418c90107114dccff82fcd811c5f379d484b21f6914d92c244df63350d978b2"},{"blob_sha":"3200c4c8cec342e2e622210d3f55b56547113e04","bytes":704,"name":"main_callforward_3908_v1_14","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_14.hepta","sha256":"98ea6a90c32a809f46c6f4566040f215b96cba41d26bd7fded3125847bdd0af7"},{"blob_sha":"cc02ad908cda8121f513fe779e840df3e46906e6","bytes":521654,"name":"main_callforward_3908_v1_15","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_15.hepta","sha256":"b64e025b3e46dcc82e841138db6384282a23915cb9e1d0397d820459b9e493bc"},{"blob_sha":"8fef6800362871fb42c5090bd2e49c144d7c6174","bytes":90901,"name":"main_callforward_3908_v1_16","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_16.hepta","sha256":"d8b82bd90ae52dbf4c6ad28fce20e3c651ddcf698373d7a2b54cf8df58e36c92"},{"blob_sha":"4c5e1017f14cb3bb789e4626342cc21a1e7b3b0a","bytes":145104,"name":"main_callforward_3908_v1_17","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_17.hepta","sha256":"c315ac4016737bb52838c625b6dc580fe423492085e7c49983d44714ea31a02e"},{"blob_sha":"5e1b8dea6d85e4e68865b9521e6d4b5d70eca2b5","bytes":35056,"name":"main_callforward_3908_v1_18","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_18.hepta","sha256":"b6df66f1334314de74b89646574ce61260107f9810465e8478ea8a029a74e902"},{"blob_sha":"d738d0185cb374933f5d701906fea32172ed4d98","bytes":298129,"name":"main_callforward_3908_v1_61","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_61.hepta","sha256":"6696e05d74a2fe453566ebf841e229e5fb10a8057d7be289909734d3e71372c0"},{"blob_sha":"d881e9615459e52210c63aab652c5c4b542d0fef","bytes":418449,"name":"main_callforward_3908_v1_19","path":"tools/current_runtime/main3908_unified_f64_mse_scalar_broadcast_v1/units/main_callforward_3908_v1_19.hepta","sha256":"ba17cd833caeb7a5df74665243a1f925e11d9fda0ef754bdafca643ddf9e983d"},{"blob_sha":"0661c457b36120e4fddfc354d3b23360f120b69b","bytes":90161,"name":"main_callforward_3908_v1_20","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_20.hepta","sha256":"d6ed892e28e7334ed8284e79fa0d5d286bcdf8f543ad983e4d0ba74b917681bc"},{"blob_sha":"87920d9d4204a03bd0d2ac313aaa0a9e2ae8cac2","bytes":349491,"name":"main_callforward_3908_v1_21","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_21.hepta","sha256":"6ffddc7070635883dc66b598c374233b864905768c2c487957cdf24d67b881e5"},{"blob_sha":"07e054bca011bd9ab26ff60536833fb46938c49f","bytes":134840,"name":"main_callforward_3908_v1_22","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_22.hepta","sha256":"ccf8b9fa9583d68c2784baf666bfc7441f69892c64e35389d2ed72497663a2ca"},{"blob_sha":"6e32f2f7f182d0ccd69c90e0f3807e47a8d1f0e3","bytes":294122,"name":"main_callforward_3908_v1_23","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_23.hepta","sha256":"ff1d921a14bef65dbf91b2a026d4564dd5b3bac2a78fede1fb2443c1de88aee7"},{"blob_sha":"2b58736c8d37068931cbf72d6c5b4b1cc41a4dec","bytes":198453,"name":"main_callforward_3908_v1_24","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_24.hepta","sha256":"19e1af141c8b7fea62a79fb61d5b7bc0cad5b333a5d09938b72839079af6b37e"},{"blob_sha":"8e18e3986a39171c3a2d1f13fcdc11c8dfd7a0a2","bytes":231151,"name":"main_callforward_3908_v1_25","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_25.hepta","sha256":"8c3b7adb9d42a650b82d021e58fdd08b2af717a0e624dd7c6f22e3127835808e"},{"blob_sha":"d6ba8ab81c03452aebaf473acdc3e5e90922de2f","bytes":211286,"name":"main_callforward_3908_v1_26","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_26.hepta","sha256":"16f27e20c3b25bcf0e936a563db46cff8fbca4c276b82f0ff113bba70660362d"},{"blob_sha":"fa485b9f31f83d6729682d423bcebf9449d2ec52","bytes":334383,"name":"main_callforward_3908_v1_27","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_27.hepta","sha256":"f374fbf141f793353aa93af2157846988574f205629b48755caf3b47357ff11a"},{"blob_sha":"0bf5fa446f4fb49fe902416bd4c2366d1d95cc6d","bytes":257102,"name":"main_callforward_3908_v1_28","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_28.hepta","sha256":"29d3b2da9d30abcf999970418e167a1d27de4e0f801c90a74e128f62e046bb44"},{"blob_sha":"162a0e26252980eff7217aab7be6bc4b342746a0","bytes":76249,"name":"main_callforward_3908_v1_29","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_29.hepta","sha256":"66b5904b679ea4bb91ac86352888e06376c58bd0992e946eaecc28f4f8524298"},{"blob_sha":"abdedd376b3167836239f3f2435a774bf6a789e6","bytes":235875,"name":"main_callforward_3908_v1_30","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_30.hepta","sha256":"5cd5afc30e4eb390187c262ab093173976a6d26f4796e1071bc774610d91070c"},{"blob_sha":"c6097f088decadac9e73593e30ae71bef9fa059a","bytes":8511,"name":"main_callforward_3908_v1_31","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_31.hepta","sha256":"1d07a0cb451773ab189352ff6820ee6ff4e68a97ba956c82e183dccf5ae9872e"},{"blob_sha":"aac6eb99ef50954717b7e41c39fbfeca433797dd","bytes":360340,"name":"main_callforward_3908_v1_32","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_32.hepta","sha256":"c9a9bc515de4b97628585f0ad5183764af8f79af3793324321cda26523627c58"},{"blob_sha":"f3d7bc8e98abbedc5440feb188b006ad353c0de4","bytes":386548,"name":"main_callforward_3908_v1_33","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_33.hepta","sha256":"b9aff83377f78282eaa4c21c27a4c9cdd85e05ce7dd279e2f72c540c0fd832b9"},{"blob_sha":"6919fa7dc557093da4dac649c4b99d2249a72bb9","bytes":195545,"name":"main_callforward_3908_v1_34","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_34.hepta","sha256":"2e7b63a2d1625c07e5b2fddba2e27100d714db70a0ef97e84e31892a02f746b0"},{"blob_sha":"0c034a98c18fe9eade6d3912c892104a3835f526","bytes":197037,"name":"main_callforward_3908_v1_35","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_35.hepta","sha256":"db892380de9b0bd54661aa16b6dde51149a4fd3e8b7ad6d43ea41f5308ddd466"},{"blob_sha":"b2792a72686d644bef801d6936a9552bf813f283","bytes":373632,"name":"main_callforward_3908_v1_36","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_36.hepta","sha256":"a2d13bfd191dc200210b355e5c182ce071ac7536a99abe852cc48a1358ab3261"},{"blob_sha":"e39a62d5e0f14021466e2e266e01b0cb73675f5e","bytes":24404,"name":"main_callforward_3908_v1_37","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_37.hepta","sha256":"a420016965d229e000ff046086c3304b8b1982778304f953db7998732cde5a7a"},{"blob_sha":"698fef1bb39ca4d6013cf4dd1e9f23290dab58a0","bytes":191404,"name":"main_callforward_3908_v1_38","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_38.hepta","sha256":"39ebc5bb6865669f437bfc61b6be6b118caa1b592b2249570f653f5215275a6e"},{"blob_sha":"ee7ab810e7b1d6399dda26572863caa78ade3b8e","bytes":259675,"name":"main_callforward_3908_v1_39","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_39.hepta","sha256":"ee00d7d08486d515e279a3f664a7d49a6222c85e852f605d0fba56caf3fba51e"},{"blob_sha":"79075c682dfc3af8969df0976a0ad5d017cd57c9","bytes":169471,"name":"main_callforward_3908_v1_40","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_40.hepta","sha256":"ad83a77e41b580d326613f31a898b1a9b97b9a154fcbad4648fb12a7eb861bf7"},{"blob_sha":"b01b8eeabe6d5320d4594c9ac118fe2e5be9ded3","bytes":371085,"name":"main_callforward_3908_v1_41","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_41.hepta","sha256":"a1ff912fba42ffdbd78d9ee2a5039722a2c5954f5aef5edaaa88983ab8191ec6"},{"blob_sha":"4f3ff6bd4674fd2bc6e0f1d6d9e7c56070f36344","bytes":219148,"name":"main_callforward_3908_v1_42","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_42.hepta","sha256":"90774de102b1e8665af1f618c70a6435a10b7adbb0c2845af4f58c10a94a106e"},{"blob_sha":"71535b79b073ceb4fd5b59a108ed9c9d62e26ffa","bytes":214865,"name":"main_callforward_3908_v1_43","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_43.hepta","sha256":"0c9ae43bdd4901f76641c335dd22cfbbce75e94c7baf8dc55ce414072ee5faff"},{"blob_sha":"e64c83dbc99306003bb71733b1459e3fedafd522","bytes":307660,"name":"main_callforward_3908_v1_44","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_44.hepta","sha256":"f209486e5543685511deb6d0c9ba9982983df6bda41551ccfbd46bdf8167d4ba"},{"blob_sha":"79faf215a4756db0261e8fced1a5b8ba53f9e77d","bytes":87870,"name":"main_callforward_3908_v1_45","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_45.hepta","sha256":"8e6f4e6d9eefe69b33b7add69b29f5717eb1b4918c5d69a4bb50026853d3bc0b"},{"blob_sha":"22221eb016eea41c44e7f4d242b256f4456c92d6","bytes":360484,"name":"main_callforward_3908_v1_46","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_46.hepta","sha256":"26eec74072567dc83de7a388e5bbf0da0910346bf72dee88585e4080c84d405b"},{"blob_sha":"57316c1364b98983425cb35b935842d64b68adf8","bytes":300079,"name":"main_callforward_3908_v1_47","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_47.hepta","sha256":"f41688add8f14dc8dafbc69241b6d71dfacb9e6a192c991a21aa751990b5d2b3"},{"blob_sha":"34cfe1282e3a303fee77afaefae812a3bde7b896","bytes":246742,"name":"main_callforward_3908_v1_48","path":"tools/current_runtime/main3908_unified_f64_mse_scalar_view44_v1/units/main_callforward_3908_v1_48.hepta","sha256":"979c7033b29393c38522e1745f1391a4ee4b7a6d8d5f377992d2a1652cd7baf7"},{"blob_sha":"25b94158a2f2d453be1c19502e0906ed2feb340d","bytes":396404,"name":"main_callforward_3908_v1_49","path":"tools/current_runtime/main3908_unified_f64_mse_scalar_broadcast_v1/units/main_callforward_3908_v1_49.hepta","sha256":"22872fa12bb314bc1c46a51f74423e851862d8c2a4051e56a138907deb95de4c"},{"blob_sha":"a9a7819efe06009bc45b08f3cc63db4a24ccedf0","bytes":280685,"name":"main_callforward_3908_v1_50","path":"tools/current_runtime/main3908_unified_f64_mse_scalar_view44_v1/units/main_callforward_3908_v1_50.hepta","sha256":"3620da51829c129070df7c43b455120b3858dc117898fd95e093a0e9f8d3e73c"},{"blob_sha":"c0dcd4a01fa6c5cdf84f2c1d80cfc93b9b2b413c","bytes":256878,"name":"main_callforward_3908_v1_51","path":"tools/current_runtime/main3908_unified_f64_mse_scalar_view44_v1/units/main_callforward_3908_v1_51.hepta","sha256":"70391813c408a3db1f35df73f8103498da26cc7c3c995c0434fb9d469e2fb55a"},{"blob_sha":"506e51289f8d67aaf4ff402a473209d84b15c48f","bytes":284085,"name":"main_callforward_3908_v1_52","path":"tools/current_runtime/main3908_unified_f64_mse_scalar_view44_v1/units/main_callforward_3908_v1_52.hepta","sha256":"79c229e8873915d5a7e6ca7fdb1015fd8a4754c89ad19efe37e3ba8dc91908e8"},{"blob_sha":"6b9c2e2197b897ae40efc55b0dcb4cd2b46a85c2","bytes":179729,"name":"main_callforward_3908_v1_53","path":"tools/current_runtime/main3908_unified_f64_mse_scalar_broadcast_v1/units/main_callforward_3908_v1_53.hepta","sha256":"89a5c8b02601aff120cdbc01e59e5ef78bea6604b945e7c457c6462109b20f39"},{"blob_sha":"1ef32b04a38373c3fe2cc40a8f2fe91a17e71e20","bytes":270875,"name":"main_callforward_3908_v1_54","path":"tools/current_runtime/main3908_unified_f64_mse_mean_v1/units/main_callforward_3908_v1_54.hepta","sha256":"8e0e8a59fc38efae5a7f129761b5f8ff0b3f13b4af2b66ef1dc09b4708128e30"},{"blob_sha":"e715ef5447cf7ea3e738bc9cbb4038831f715ed6","bytes":298832,"name":"main_callforward_3908_v1_55","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_55.hepta","sha256":"fba717a8503192e03229a459211c0942a52ce420bec201ad8d41d8dd40067f5c"},{"blob_sha":"dd3e9dfa7bfd9593c8abbaa22295ee9627c4a68d","bytes":342163,"name":"main_callforward_3908_v1_56","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_56.hepta","sha256":"867a51cfa993ee24c273061dd64ec12690ed0315cb9f1b6af89033741db81bc7"},{"blob_sha":"b385e3ce29e0f83b0d4d20e2bb7f508ae612fe62","bytes":326710,"name":"main_callforward_3908_v1_57","path":"tools/current_runtime/main3908_unified_f64_mse_scalar_view44_v1/units/main_callforward_3908_v1_57.hepta","sha256":"654b286699668a2e882eca2fc1527e97e8af6b0eee2d2d2a56a018a30c0724c2"},{"blob_sha":"9675fa879f4797749830fd27be28f6e8e5d37a38","bytes":224618,"name":"main_callforward_3908_v1_58","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_58.hepta","sha256":"397a38850f32b057221488aa0fdaf13a578194324ffdb71deaa990e339b32e4e"},{"blob_sha":"ad7caf09f8aebc1795cc247b554145f0b810f644","bytes":82796,"name":"main_callforward_3908_v1_59","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_59.hepta","sha256":"da2c28072574e3fcd06358674463d91f0db5bc1ce9ea57e66acfe1918b3acd2d"},{"blob_sha":"67be027278d1e5b8dbfa3b81c7caa1087ae1ce24","bytes":236075,"name":"main_callforward_3908_v1_60","path":"tools/current_runtime/main3908_unified_f64_mse_reduction_v1/units/main_callforward_3908_v1_60.hepta","sha256":"2ea8bf40533663f20846d0759f4977a2237087fe2a0756201aa77944f6d42ba4"},{"blob_sha":"e13e41741953fbf0e00f2c330bebcf660b8c57ed","bytes":26483,"name":"owners","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/owners.hepta","sha256":"09274f88c68676e369501fbd3883a1799bea857786e6a962dfb8dfb4b177cc19"}],"replacements":["unifiedhalf2876_previous_command_argument","rankndetach3227_previous_detach"],"additions":[],"new_moves":[],"changed_current_units":["main_callforward_3908_v1_33","main_callforward_3908_v1_49"],"unchanged_current_functions":4031,"whole_unchanged_current_units":62,"required_new_external_declarations":[{"consumer_unit":"main_callforward_3908_v1_49","provider_unit":"main_callforward_3908_v1_41","name":"f64permview_source_v1","ABI":{"parameters":["mutbuf","u64"],"results":["u64"],"effects":["read","trap","write"]},"header":"fn f64permview_source_v1(s:mutbuf,node:u64) -> (u64) effects(read,write,trap) external()"}],"exact_edits":2,"qualification_transferred":false,"prior_five_corrective_bodies_preserved":[{"name":"saved6prefix_v1_prepare","identity":{"blob_sha":"dffa8e80de162e8b34333a2f486fde60107e2f61","bytes":17968,"sha256":"aac70e871b282db753886fef30108b228b595acb0ce75228c0f58e5c4ae695aa"}},{"name":"binary","identity":{"blob_sha":"5c13be5e99b5f83d5615603f0f3b137786581617","bytes":5228,"sha256":"9e69fc09676e7f46cb61cff4285718cf4b2a332169a93aad1861d2c7be8b4027"}},{"name":"f64binaryad_node_valid","identity":{"blob_sha":"f86e7e0caf8399c0690941f04ca3c14a0605c1b3","bytes":16413,"sha256":"fe3120c390dd77c8045eb0340107882d1c3a75ba2b006592ed64fa2243732523"}},{"name":"f64binaryad_saved_check","identity":{"blob_sha":"9a185a2ae5a8578b024ada2d51a74408ac44ec91","bytes":1885,"sha256":"a0a6224a1205f1663f780eaddccad891000917c1b69531c02b4c1d4774bb0098"}},{"name":"f64binaryad_backward","identity":{"blob_sha":"6c6b33aac0f42fa170eecc949dc66e4d7b66368d","bytes":14230,"sha256":"0112e7dddf4ee838490b28f5c44147498f9454fdfd84c2f0621ec7e960dab86e"}}],"view50_51_and_fixed1118_unchanged":true}''')
FORWARD_PARAMETER_INVERSE = json.loads(r'''{"placement_before":{"path":"tools/current_runtime/main3908_unified_f64_mse_scalar_view44_v1/placement-component.json","blob_sha":"f991d7539adbf74bde3f3836bff03b9e0109a6ca","bytes":479469,"sha256":"ecdd4b026b0b2fc8372d504659fbe296694d93d2e8d64d56aff1f18ef3fa5f13"},"original_replacement_count":6,"added_body_map_keys":["unifiedhalf2876_previous_command_argument","rankndetach3227_previous_detach"],"removed_keys":["forward_parameter_revision","forward_parameter_component_sources","complete_forward_parameter_inverse"]}''')
CORRECTIVE_SOURCES = json.loads(r'''[{"path":"tools/current_runtime/main3908_mse_retained_saved6_v1/complete-function-component.json","blob_sha":"47ba3d04f38593e5cd4e936186a7d0f3d480026f","bytes":32944,"sha256":"f915c2145ef17b891f9453b30fe229dd680ef07a3fa3f726c0f1b0d5ba3124f2"},{"role":"sub_component","path":"tools/current_runtime/main3908_f64_sub_ad_v1/component.json","blob_sha":"cd1cb0e33b6ac898bd43c072846ae65db486b068","bytes":186106,"sha256":"ec1117f567c5b7f28b7864bbdfdf16befcfd173257741bca951d908c7e8fe633"}]''')
CORRECTIVE_REVISION = json.loads(r'''{"schema":"heptatorch.view44.retained-saved6-f64-sub.corrective-revision.v1","current_published_source_contract":{"path":"tools/current_runtime/main3908_unified_f64_mse_scalar_view44_v1/contract.json","blob_sha":"f0f4b8df87633d3c13740c59e39c653a8e6c7098","bytes":114818,"sha256":"69caded8602c17430732ddd6cbb4c20db50674411b7691c0ea307c36723c80bf"},"current_published_source_interface":{"path":"tools/current_runtime/main3908_unified_f64_mse_scalar_view44_v1/source-candidate-interface.json","blob_sha":"f137c705a33c8c94307a84f56712361be801d2b8","bytes":294892,"sha256":"d0a4aa0588b3214317100c6dcc8ab2842e3c27a1286d135b9408641e598dd5e3"},"current_published_source":{"blob_sha":"b4b4c7e30a1d27f597facf0e9e6266a982c45a25","bytes":13274560,"sha256":"a585fd0c5749a8492a16c82916cfff740d7cbe8ff282fd8d4a08dc0958015c6f"},"replacements":["saved6prefix_v1_prepare","binary","f64binaryad_node_valid","f64binaryad_saved_check","f64binaryad_backward"],"additions":[],"new_moves":[],"changed_current_units":["main_callforward_3908_v1_48","main_callforward_3908_v1_52","main_callforward_3908_v1_57"],"unchanged_view_body":{"blob_sha":"1118dfea1a06e5b870b406ad3b4dc35070f50b06","bytes":5525,"sha256":"d2f04ce130f04863a18f57e6a6276855c8088d6bc108660556284af2d5fb0330"},"unchanged_current_view_units":[{"blob_sha":"a9a7819efe06009bc45b08f3cc63db4a24ccedf0","bytes":280685,"name":"main_callforward_3908_v1_50","path":"tools/current_runtime/main3908_unified_f64_mse_scalar_view44_v1/units/main_callforward_3908_v1_50.hepta","sha256":"3620da51829c129070df7c43b455120b3858dc117898fd95e093a0e9f8d3e73c"},{"blob_sha":"c0dcd4a01fa6c5cdf84f2c1d80cfc93b9b2b413c","bytes":256878,"name":"main_callforward_3908_v1_51","path":"tools/current_runtime/main3908_unified_f64_mse_scalar_view44_v1/units/main_callforward_3908_v1_51.hepta","sha256":"70391813c408a3db1f35df73f8103498da26cc7c3c995c0434fb9d469e2fb55a"}],"exact_corrective_edits":8,"qualification_transferred":false}''')
CORRECTIVE_INVERSE = json.loads(r'''{"placement_before":{"role":"canonical_component","path":"tools/current_runtime/main3908_unified_f64_mse_scalar_view44_v1/placement-component.json","blob_sha":"9d8a4755ab104ae882fbd28e861e75c98dae8ca1","bytes":55113,"sha256":"033176c8e923031b5aed6555271bb8201414c4f02cb94dae9526fb9144e6c0d7"},"original_replacement_count":1,"added_body_map_keys":["saved6prefix_v1_prepare","binary","f64binaryad_node_valid","f64binaryad_saved_check","f64binaryad_backward"],"removed_keys":["corrective_revision","corrective_component_sources","complete_corrective_inverse"]}''')
REPLACEMENTS = json.loads(r'''["view","saved6prefix_v1_prepare","binary","f64binaryad_node_valid","f64binaryad_saved_check","f64binaryad_backward","unifiedhalf2876_previous_command_argument","rankndetach3227_previous_detach","mse_f64_v1_operand_valid","mse_f64_v1_check","mse_f64_v1_edges","mse_f64_v1_apply"]''')
ADDITIONS = []
CANDIDATE_ORDER = ["view"]
PARENT_CONTRACT = BINDING["parent_contract"]
PARENT_CHECKER = BINDING["parent_checker"]
PARENT_INTERFACE = BINDING["parent_interface"]
PARENT_SOURCE = BINDING["parent_source"]
COMPONENT = BINDING["component"]
CANDIDATE = BINDING["candidate"]
AUTHORED_COMPONENT = BINDING["authored_component"]
PROOF_SCHEMA = "heptatorch.mse4005.scalar-view44-complete-parent-inverse.v1"
HEADER = b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
FIELDS = ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink")

JOINT_SOURCE = json.loads(r'''{"blob_sha":"dbbf397547ed3a97ba2084b8c1b270b747d1909e","bytes":13296738,"sha256":"886e1b4b88c206ad83e5f44aa98ece60c64c7acc60bbaa1924ad8de38f0478c1"}''')
PRIOR_FORWARD_COMPONENT_NORMALIZED = json.loads(r'''{"bytes":571153,"sha256":"adcba01ee8f41bd96516bac5c674f788e9113ad28dbcb25e507aca5f9b058c45"}''')
JOINT_REVISION = json.loads(r'''{"schema":"heptatorch.view44.one-sided-sub-mse-binary.corrective-revision.v1","canonical_before_commit":"fcf08b75b1504fbfabe9c3c082c394e918060197","source_publication_commit":"b11e8d39617f984c315b982740a847a0bcb55af1","current_source_contract":{"path":"tools/current_runtime/main3908_unified_f64_mse_scalar_view44_v1/contract.json","blob_sha":"4880f22e98a0bb257e84f249963fdb56172e90b6","bytes":147525,"sha256":"65063f3c6a916e335b2335751bc820b6a43aaf0099c8f2ffd21937138d22eedd"},"current_source":{"bytes":13296738,"sha256":"886e1b4b88c206ad83e5f44aa98ece60c64c7acc60bbaa1924ad8de38f0478c1"},"current_plan":{"blob_sha":"04ae38add61d67aebcb9eee17486a7a338ec8c98","bytes":4432611,"sha256":"cf9d6aa8c74b0f53e4f5cdea1a6e34af278fd54738a32ba65a7a61bab69d57fe"},"current_plan_manifest":{"blob_sha":"e01c12f0cfdff8f24519dce53c7d5e7e6f1e3f7b","bytes":3257,"path":"tools/current_runtime/main3908_unified_f64_mse_scalar_view44_v1/complete-plan.json.parts-manifest.json","sha256":"0eeafcca7efffc0b6b3be6764972ec57e50bcb63764b4cc696a464e5e2c32408"},"current_published_units":[{"blob_sha":"bd552c2a9b063d5b4f77b20571647cb2273adeb8","bytes":23515,"name":"rng03","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/rng03.hepta","sha256":"7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865"},{"blob_sha":"d70ed7c051e3b1e8cd594af82779cfb5c22a2ffb","bytes":10059,"name":"main_callforward_3908_v1_00","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_00.hepta","sha256":"c1e985157997bf755b3f062b54eece84de9ff4a77ccbbb899aa16de4f2b91994"},{"blob_sha":"dd05d4ba414449c2587827ac4593943e9e1ae7c0","bytes":1060,"name":"main_callforward_3908_v1_01","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_01.hepta","sha256":"6cba889d9e4f891da17de2bf221934fface6ff41b85cf24bea1edc0842a07654"},{"blob_sha":"c3041a7745551c39704061611afcbfc3541af085","bytes":425250,"name":"main_callforward_3908_v1_02","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_02.hepta","sha256":"6909d77fe96c77a75e7b3bee8a6d9857d293929b7688d702a968cdb08aca4f88"},{"blob_sha":"2612b2350eb63045fd5f3ef116f41a09c58e88b9","bytes":374590,"name":"main_callforward_3908_v1_03","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_03.hepta","sha256":"c31e01a30395baedd556bce291b1a0c4e657ef0434f1f4d8ba1768f0428a6173"},{"blob_sha":"f1e555bceea5cbd7fab63f843b3817e5074f18d0","bytes":852,"name":"main_callforward_3908_v1_04","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_04.hepta","sha256":"fa44a3ba9c3e5c4d0bd8e6773d5976dd387b9b96460abb231ea697db715aef46"},{"blob_sha":"8ecf04e3f405f7714b2f254c913571cb25309260","bytes":2222,"name":"main_callforward_3908_v1_05","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_05.hepta","sha256":"c6408ca9a66d0bf4bd7fb61b23094cc5528c8a310e5f49d791056718888f3608"},{"blob_sha":"1eafb3e7a9ab0c5cf45e3687ca983e3735a94b43","bytes":551647,"name":"main_callforward_3908_v1_06","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_06.hepta","sha256":"b13da00cf04e55d41e3fcd0ab4273f7b1aca1bfc7d53e4c7287974a01db1390d"},{"blob_sha":"d9b73cbee3f1b1c4e9b6fa50ae8c1eaeb559381a","bytes":2366,"name":"main_callforward_3908_v1_07","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_07.hepta","sha256":"207f5642ee6dfdb29177ec633e832a48d93b3b5a86b3fb594b940993affe3900"},{"blob_sha":"f9788b96840b0bf71fa069f4d2d140491243b030","bytes":421144,"name":"main_callforward_3908_v1_08","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_08.hepta","sha256":"b1066f2529e0679ced829279c47072c2d998fa77c07611d258b3f294a55edabe"},{"blob_sha":"b2cb5abff7701f9bb1103b1c168b717314ed97a1","bytes":11163,"name":"main_callforward_3908_v1_09","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_09.hepta","sha256":"2b36a8c16f710e6aed57b4acc85021515ff3ff41af3c239b1bda7fd66165359d"},{"blob_sha":"59df31327010c42dcf638f7310db508c8306bc86","bytes":272187,"name":"main_callforward_3908_v1_10","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_10.hepta","sha256":"9addd823261770dc6e5b8d187d184d255d3e38b5a123f1fe09f634f7df9ea769"},{"blob_sha":"1147efa2f451ddd8a18592e9654b39aa9add69e4","bytes":1176,"name":"main_callforward_3908_v1_11","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_11.hepta","sha256":"5191c2a3d23697486d59f2185ef9dc127c0928f09dee379e56940726dfe0eede"},{"blob_sha":"f61dbfd2e01541181dec4dc9e1ab542b11fea119","bytes":509580,"name":"main_callforward_3908_v1_12","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_12.hepta","sha256":"06435c9339428cc9c1fb0444992fedfef78982afe6a6d953b11bf32b4f797114"},{"blob_sha":"cce8fa20497ba7c25c60a90a70f04d82239b0721","bytes":7936,"name":"main_callforward_3908_v1_13","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_13.hepta","sha256":"6418c90107114dccff82fcd811c5f379d484b21f6914d92c244df63350d978b2"},{"blob_sha":"3200c4c8cec342e2e622210d3f55b56547113e04","bytes":704,"name":"main_callforward_3908_v1_14","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_14.hepta","sha256":"98ea6a90c32a809f46c6f4566040f215b96cba41d26bd7fded3125847bdd0af7"},{"blob_sha":"cc02ad908cda8121f513fe779e840df3e46906e6","bytes":521654,"name":"main_callforward_3908_v1_15","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_15.hepta","sha256":"b64e025b3e46dcc82e841138db6384282a23915cb9e1d0397d820459b9e493bc"},{"blob_sha":"8fef6800362871fb42c5090bd2e49c144d7c6174","bytes":90901,"name":"main_callforward_3908_v1_16","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_16.hepta","sha256":"d8b82bd90ae52dbf4c6ad28fce20e3c651ddcf698373d7a2b54cf8df58e36c92"},{"blob_sha":"4c5e1017f14cb3bb789e4626342cc21a1e7b3b0a","bytes":145104,"name":"main_callforward_3908_v1_17","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_17.hepta","sha256":"c315ac4016737bb52838c625b6dc580fe423492085e7c49983d44714ea31a02e"},{"blob_sha":"5e1b8dea6d85e4e68865b9521e6d4b5d70eca2b5","bytes":35056,"name":"main_callforward_3908_v1_18","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_18.hepta","sha256":"b6df66f1334314de74b89646574ce61260107f9810465e8478ea8a029a74e902"},{"blob_sha":"d738d0185cb374933f5d701906fea32172ed4d98","bytes":298129,"name":"main_callforward_3908_v1_61","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_61.hepta","sha256":"6696e05d74a2fe453566ebf841e229e5fb10a8057d7be289909734d3e71372c0"},{"blob_sha":"d881e9615459e52210c63aab652c5c4b542d0fef","bytes":418449,"name":"main_callforward_3908_v1_19","path":"tools/current_runtime/main3908_unified_f64_mse_scalar_broadcast_v1/units/main_callforward_3908_v1_19.hepta","sha256":"ba17cd833caeb7a5df74665243a1f925e11d9fda0ef754bdafca643ddf9e983d"},{"blob_sha":"0661c457b36120e4fddfc354d3b23360f120b69b","bytes":90161,"name":"main_callforward_3908_v1_20","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_20.hepta","sha256":"d6ed892e28e7334ed8284e79fa0d5d286bcdf8f543ad983e4d0ba74b917681bc"},{"blob_sha":"87920d9d4204a03bd0d2ac313aaa0a9e2ae8cac2","bytes":349491,"name":"main_callforward_3908_v1_21","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_21.hepta","sha256":"6ffddc7070635883dc66b598c374233b864905768c2c487957cdf24d67b881e5"},{"blob_sha":"07e054bca011bd9ab26ff60536833fb46938c49f","bytes":134840,"name":"main_callforward_3908_v1_22","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_22.hepta","sha256":"ccf8b9fa9583d68c2784baf666bfc7441f69892c64e35389d2ed72497663a2ca"},{"blob_sha":"6e32f2f7f182d0ccd69c90e0f3807e47a8d1f0e3","bytes":294122,"name":"main_callforward_3908_v1_23","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_23.hepta","sha256":"ff1d921a14bef65dbf91b2a026d4564dd5b3bac2a78fede1fb2443c1de88aee7"},{"blob_sha":"2b58736c8d37068931cbf72d6c5b4b1cc41a4dec","bytes":198453,"name":"main_callforward_3908_v1_24","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_24.hepta","sha256":"19e1af141c8b7fea62a79fb61d5b7bc0cad5b333a5d09938b72839079af6b37e"},{"blob_sha":"8e18e3986a39171c3a2d1f13fcdc11c8dfd7a0a2","bytes":231151,"name":"main_callforward_3908_v1_25","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_25.hepta","sha256":"8c3b7adb9d42a650b82d021e58fdd08b2af717a0e624dd7c6f22e3127835808e"},{"blob_sha":"d6ba8ab81c03452aebaf473acdc3e5e90922de2f","bytes":211286,"name":"main_callforward_3908_v1_26","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_26.hepta","sha256":"16f27e20c3b25bcf0e936a563db46cff8fbca4c276b82f0ff113bba70660362d"},{"blob_sha":"fa485b9f31f83d6729682d423bcebf9449d2ec52","bytes":334383,"name":"main_callforward_3908_v1_27","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_27.hepta","sha256":"f374fbf141f793353aa93af2157846988574f205629b48755caf3b47357ff11a"},{"blob_sha":"0bf5fa446f4fb49fe902416bd4c2366d1d95cc6d","bytes":257102,"name":"main_callforward_3908_v1_28","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_28.hepta","sha256":"29d3b2da9d30abcf999970418e167a1d27de4e0f801c90a74e128f62e046bb44"},{"blob_sha":"162a0e26252980eff7217aab7be6bc4b342746a0","bytes":76249,"name":"main_callforward_3908_v1_29","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_29.hepta","sha256":"66b5904b679ea4bb91ac86352888e06376c58bd0992e946eaecc28f4f8524298"},{"blob_sha":"abdedd376b3167836239f3f2435a774bf6a789e6","bytes":235875,"name":"main_callforward_3908_v1_30","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_30.hepta","sha256":"5cd5afc30e4eb390187c262ab093173976a6d26f4796e1071bc774610d91070c"},{"blob_sha":"c6097f088decadac9e73593e30ae71bef9fa059a","bytes":8511,"name":"main_callforward_3908_v1_31","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_31.hepta","sha256":"1d07a0cb451773ab189352ff6820ee6ff4e68a97ba956c82e183dccf5ae9872e"},{"blob_sha":"aac6eb99ef50954717b7e41c39fbfeca433797dd","bytes":360340,"name":"main_callforward_3908_v1_32","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_32.hepta","sha256":"c9a9bc515de4b97628585f0ad5183764af8f79af3793324321cda26523627c58"},{"blob_sha":"570024564821d76ef70afbfa314aa580ac8dd464","bytes":386857,"name":"main_callforward_3908_v1_33","path":"tools/current_runtime/main3908_unified_f64_mse_scalar_view44_v1/units/main_callforward_3908_v1_33.hepta","sha256":"ff78c8943d03b619320b963c0fe222e59debef3864c037b173242c07d6dcf623"},{"blob_sha":"6919fa7dc557093da4dac649c4b99d2249a72bb9","bytes":195545,"name":"main_callforward_3908_v1_34","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_34.hepta","sha256":"2e7b63a2d1625c07e5b2fddba2e27100d714db70a0ef97e84e31892a02f746b0"},{"blob_sha":"0c034a98c18fe9eade6d3912c892104a3835f526","bytes":197037,"name":"main_callforward_3908_v1_35","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_35.hepta","sha256":"db892380de9b0bd54661aa16b6dde51149a4fd3e8b7ad6d43ea41f5308ddd466"},{"blob_sha":"b2792a72686d644bef801d6936a9552bf813f283","bytes":373632,"name":"main_callforward_3908_v1_36","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_36.hepta","sha256":"a2d13bfd191dc200210b355e5c182ce071ac7536a99abe852cc48a1358ab3261"},{"blob_sha":"e39a62d5e0f14021466e2e266e01b0cb73675f5e","bytes":24404,"name":"main_callforward_3908_v1_37","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_37.hepta","sha256":"a420016965d229e000ff046086c3304b8b1982778304f953db7998732cde5a7a"},{"blob_sha":"698fef1bb39ca4d6013cf4dd1e9f23290dab58a0","bytes":191404,"name":"main_callforward_3908_v1_38","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_38.hepta","sha256":"39ebc5bb6865669f437bfc61b6be6b118caa1b592b2249570f653f5215275a6e"},{"blob_sha":"ee7ab810e7b1d6399dda26572863caa78ade3b8e","bytes":259675,"name":"main_callforward_3908_v1_39","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_39.hepta","sha256":"ee00d7d08486d515e279a3f664a7d49a6222c85e852f605d0fba56caf3fba51e"},{"blob_sha":"79075c682dfc3af8969df0976a0ad5d017cd57c9","bytes":169471,"name":"main_callforward_3908_v1_40","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_40.hepta","sha256":"ad83a77e41b580d326613f31a898b1a9b97b9a154fcbad4648fb12a7eb861bf7"},{"blob_sha":"b01b8eeabe6d5320d4594c9ac118fe2e5be9ded3","bytes":371085,"name":"main_callforward_3908_v1_41","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_41.hepta","sha256":"a1ff912fba42ffdbd78d9ee2a5039722a2c5954f5aef5edaaa88983ab8191ec6"},{"blob_sha":"4f3ff6bd4674fd2bc6e0f1d6d9e7c56070f36344","bytes":219148,"name":"main_callforward_3908_v1_42","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_42.hepta","sha256":"90774de102b1e8665af1f618c70a6435a10b7adbb0c2845af4f58c10a94a106e"},{"blob_sha":"71535b79b073ceb4fd5b59a108ed9c9d62e26ffa","bytes":214865,"name":"main_callforward_3908_v1_43","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_43.hepta","sha256":"0c9ae43bdd4901f76641c335dd22cfbbce75e94c7baf8dc55ce414072ee5faff"},{"blob_sha":"e64c83dbc99306003bb71733b1459e3fedafd522","bytes":307660,"name":"main_callforward_3908_v1_44","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_44.hepta","sha256":"f209486e5543685511deb6d0c9ba9982983df6bda41551ccfbd46bdf8167d4ba"},{"blob_sha":"79faf215a4756db0261e8fced1a5b8ba53f9e77d","bytes":87870,"name":"main_callforward_3908_v1_45","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_45.hepta","sha256":"8e6f4e6d9eefe69b33b7add69b29f5717eb1b4918c5d69a4bb50026853d3bc0b"},{"blob_sha":"22221eb016eea41c44e7f4d242b256f4456c92d6","bytes":360484,"name":"main_callforward_3908_v1_46","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_46.hepta","sha256":"26eec74072567dc83de7a388e5bbf0da0910346bf72dee88585e4080c84d405b"},{"blob_sha":"57316c1364b98983425cb35b935842d64b68adf8","bytes":300079,"name":"main_callforward_3908_v1_47","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_47.hepta","sha256":"f41688add8f14dc8dafbc69241b6d71dfacb9e6a192c991a21aa751990b5d2b3"},{"blob_sha":"34cfe1282e3a303fee77afaefae812a3bde7b896","bytes":246742,"name":"main_callforward_3908_v1_48","path":"tools/current_runtime/main3908_unified_f64_mse_scalar_view44_v1/units/main_callforward_3908_v1_48.hepta","sha256":"979c7033b29393c38522e1745f1391a4ee4b7a6d8d5f377992d2a1652cd7baf7"},{"blob_sha":"e9b5c512d6bd692ab812d17945b6dceb535f0966","bytes":397801,"name":"main_callforward_3908_v1_49","path":"tools/current_runtime/main3908_unified_f64_mse_scalar_view44_v1/units/main_callforward_3908_v1_49.hepta","sha256":"310fa145d4a2382019cd1cf0ced9499b6f4409520e3d291df57a61417cd9c9b0"},{"blob_sha":"a9a7819efe06009bc45b08f3cc63db4a24ccedf0","bytes":280685,"name":"main_callforward_3908_v1_50","path":"tools/current_runtime/main3908_unified_f64_mse_scalar_view44_v1/units/main_callforward_3908_v1_50.hepta","sha256":"3620da51829c129070df7c43b455120b3858dc117898fd95e093a0e9f8d3e73c"},{"blob_sha":"c0dcd4a01fa6c5cdf84f2c1d80cfc93b9b2b413c","bytes":256878,"name":"main_callforward_3908_v1_51","path":"tools/current_runtime/main3908_unified_f64_mse_scalar_view44_v1/units/main_callforward_3908_v1_51.hepta","sha256":"70391813c408a3db1f35df73f8103498da26cc7c3c995c0434fb9d469e2fb55a"},{"blob_sha":"506e51289f8d67aaf4ff402a473209d84b15c48f","bytes":284085,"name":"main_callforward_3908_v1_52","path":"tools/current_runtime/main3908_unified_f64_mse_scalar_view44_v1/units/main_callforward_3908_v1_52.hepta","sha256":"79c229e8873915d5a7e6ca7fdb1015fd8a4754c89ad19efe37e3ba8dc91908e8"},{"blob_sha":"6b9c2e2197b897ae40efc55b0dcb4cd2b46a85c2","bytes":179729,"name":"main_callforward_3908_v1_53","path":"tools/current_runtime/main3908_unified_f64_mse_scalar_broadcast_v1/units/main_callforward_3908_v1_53.hepta","sha256":"89a5c8b02601aff120cdbc01e59e5ef78bea6604b945e7c457c6462109b20f39"},{"blob_sha":"1ef32b04a38373c3fe2cc40a8f2fe91a17e71e20","bytes":270875,"name":"main_callforward_3908_v1_54","path":"tools/current_runtime/main3908_unified_f64_mse_mean_v1/units/main_callforward_3908_v1_54.hepta","sha256":"8e0e8a59fc38efae5a7f129761b5f8ff0b3f13b4af2b66ef1dc09b4708128e30"},{"blob_sha":"e715ef5447cf7ea3e738bc9cbb4038831f715ed6","bytes":298832,"name":"main_callforward_3908_v1_55","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_55.hepta","sha256":"fba717a8503192e03229a459211c0942a52ce420bec201ad8d41d8dd40067f5c"},{"blob_sha":"dd3e9dfa7bfd9593c8abbaa22295ee9627c4a68d","bytes":342163,"name":"main_callforward_3908_v1_56","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_56.hepta","sha256":"867a51cfa993ee24c273061dd64ec12690ed0315cb9f1b6af89033741db81bc7"},{"blob_sha":"b385e3ce29e0f83b0d4d20e2bb7f508ae612fe62","bytes":326710,"name":"main_callforward_3908_v1_57","path":"tools/current_runtime/main3908_unified_f64_mse_scalar_view44_v1/units/main_callforward_3908_v1_57.hepta","sha256":"654b286699668a2e882eca2fc1527e97e8af6b0eee2d2d2a56a018a30c0724c2"},{"blob_sha":"9675fa879f4797749830fd27be28f6e8e5d37a38","bytes":224618,"name":"main_callforward_3908_v1_58","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_58.hepta","sha256":"397a38850f32b057221488aa0fdaf13a578194324ffdb71deaa990e339b32e4e"},{"blob_sha":"ad7caf09f8aebc1795cc247b554145f0b810f644","bytes":82796,"name":"main_callforward_3908_v1_59","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/main_callforward_3908_v1_59.hepta","sha256":"da2c28072574e3fcd06358674463d91f0db5bc1ce9ea57e66acfe1918b3acd2d"},{"blob_sha":"67be027278d1e5b8dbfa3b81c7caa1087ae1ce24","bytes":236075,"name":"main_callforward_3908_v1_60","path":"tools/current_runtime/main3908_unified_f64_mse_reduction_v1/units/main_callforward_3908_v1_60.hepta","sha256":"2ea8bf40533663f20846d0759f4977a2237087fe2a0756201aa77944f6d42ba4"},{"blob_sha":"e13e41741953fbf0e00f2c330bebcf660b8c57ed","bytes":26483,"name":"owners","path":"tools/current_runtime/main3908_unified_f64_cumsum_v1/units/owners.hepta","sha256":"09274f88c68676e369501fbd3883a1799bea857786e6a962dfb8dfb4b177cc19"}],"previous_placement":{"blob_sha":"11f14c58dd9ce4913c68ab4ad19fb9b0c0b8c283","bytes":571153,"path":"tools/current_runtime/main3908_unified_f64_mse_scalar_view44_v1/placement-component.json","sha256":"fa530a9a39597357cfd1df568e7129d46216100c0302df543c0d6caacb895b4e"},"exact_replacement_names":["binary","f64binaryad_node_valid","f64binaryad_backward","mse_f64_v1_operand_valid","mse_f64_v1_check","mse_f64_v1_edges","mse_f64_v1_apply"],"updated_cumulative_replacements":["binary","f64binaryad_node_valid","f64binaryad_backward"],"new_cumulative_replacements":["mse_f64_v1_operand_valid","mse_f64_v1_check","mse_f64_v1_edges","mse_f64_v1_apply"],"exact_edits":14,"additions":[],"new_moves":[],"expected_changed_current_units":["main_callforward_3908_v1_48","main_callforward_3908_v1_49","main_callforward_3908_v1_52"],"original_function_count_preserved":4005,"qualification_transferred":false}''')
JOINT_INVERSE = json.loads(r'''{"schema":"heptatorch.view44.joint-placement-complete-inverse.v1","placement_before":{"blob_sha":"11f14c58dd9ce4913c68ab4ad19fb9b0c0b8c283","bytes":571153,"path":"tools/current_runtime/main3908_unified_f64_mse_scalar_view44_v1/placement-component.json","sha256":"fa530a9a39597357cfd1df568e7129d46216100c0302df543c0d6caacb895b4e"},"original_replacement_count":8,"original_move_count":1,"updated_rows":[{"name":"binary","index":2,"original_edit_count":2,"original_after_identity":{"blob_sha":"5c13be5e99b5f83d5615603f0f3b137786581617","bytes":5228,"sha256":"9e69fc09676e7f46cb61cff4285718cf4b2a332169a93aad1861d2c7be8b4027"}},{"name":"f64binaryad_node_valid","index":3,"original_edit_count":2,"original_after_identity":{"blob_sha":"f86e7e0caf8399c0690941f04ca3c14a0605c1b3","bytes":16413,"sha256":"fe3120c390dd77c8045eb0340107882d1c3a75ba2b006592ed64fa2243732523"}},{"name":"f64binaryad_backward","index":5,"original_edit_count":2,"original_after_identity":{"blob_sha":"6c6b33aac0f42fa170eecc949dc66e4d7b66368d","bytes":14230,"sha256":"0112e7dddf4ee838490b28f5c44147498f9454fdfd84c2f0621ec7e960dab86e"}}],"added_body_map_keys":["mse_f64_v1_operand_valid","mse_f64_v1_check","mse_f64_v1_edges","mse_f64_v1_apply"],"removed_keys":["joint_revision","joint_component_sources","complete_joint_inverse"]}''')
JOINT_SOURCES = json.loads(r'''[{"role":"sub","pin":{"path":"tools/current_runtime/main3908_f64_sub_one_sided_v1/component.json","blob_sha":"fb303923f73a38ce1d8b566a8cbd8b3c2711afa0","bytes":237355,"sha256":"6f7b28ec1f982cc3a21ba62e2c6b7736d5255a6f0ec793f5ac6689817d65ab0b"}},{"role":"mse","pin":{"path":"tools/current_runtime/main3908_mse_binary_queue_v1/component-inline.json","blob_sha":"ab9f3e6bceae5cdf58129b576c1aa0e719a343a6","bytes":162796,"sha256":"f39cc6e5f2779048fe2f812145f8c664e555b248ca7bca8707193d7348bfa0cd"}}]''')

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
        need(type(edit) is dict and set(edit) == {"offset","before","after",
             "before_identity","after_identity"} and type(edit["offset"]) is int,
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
    need(binding == BINDING, "entire exact view44 successor to immutable4005 scalar binding")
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
         "complete original view parameter/result/effect ABI remains unchanged")
    return True

def validate_corrective_sources(component):
    sources = component["corrective_component_sources"]
    need(type(sources) is list and len(sources) == 2
         and [r["pin"] for r in sources] == CORRECTIVE_SOURCES
         and component["corrective_revision"] == CORRECTIVE_REVISION
         and component["complete_corrective_inverse"] == CORRECTIVE_INVERSE,
         "complete two authored corrective sources and exact current revision")
    authored = []
    for row in sources:
        raw = row["complete_raw"].encode("utf-8")
        whole(raw,row["pin"],"entire authored corrective component")
        authored.append(decode(raw))
    saved, sub = authored
    need(saved["additions"] == [] and saved["moves"] == []
         and len(saved["replacements"]) == 1
         and type(sub["added_functions"]) is int and sub["added_functions"] == 0
         and len(sub["complete_replacements"]) == 4,
         "one retained-Saved and four subtraction replacements with no new function")
    originals = saved["replacements"] + sub["complete_replacements"]
    for number,(original,row) in enumerate(zip(originals,component["replacements"][1:])):
        if number == 0:
            a,b = original["before"],original["after"]
            unit,span = original["unit"],original["source_range"]
            source_edits = original["edits"]
            need(len(source_edits) == 1
                 and source_edits[0]["kind"] == "unique-prefix-replacement",
                 "one exact Saved prefix edit")
            e = source_edits[0]
            lo,hi = e["after_exact_from_complete_after_range"]
            fragments = [(e["before_exact"],b[lo:hi])]
            declared = dict(parameters=original["ABI"]["arguments"],
                results=original["ABI"]["returns"],effects=original["ABI"]["effects"])
            need(declared_abi(row["ABI"]) == declared_abi(declared),
                 "original Saved request ABI remains exact")
        else:
            a,b = original["complete_before"],original["complete_after"]
            unit = original["source_unit"]["name"]
            span = [original["start"],original["end"]]
            fragments = [(e["before"],e["after"]) for e in original["literal_edits"]]
        need(row["name"] == original["name"] and row["unit"] == unit
             and path_pin(row["source_unit"]) == path_pin(original["source_unit"])
             and row["source_range"] == span and row["before"] == a and row["after"] == b
             and pin_identity(row["before_identity"]) == pin_identity(original["before_identity"])
             and pin_identity(row["after_identity"]) == pin_identity(original["after_identity"])
             and len(row["edits"]) == len(fragments)
             and [(e["before"],e["after"]) for e in row["edits"]] == fragments,
             "normalized corrective body, provider, range and complete literal fragments")
        exact_edits(ascii_body(a,row["name"]),ascii_body(b,row["name"]),
                    row["edits"],row["name"])
    need([r["name"] for r in originals] == REPLACEMENTS[1:6]
         and len(component["replacements"]) == 6,
         "complete corrective function population and order")
    return True

def restore_forward_parameter_placement(component):
    sources = component["forward_parameter_component_sources"]
    need(type(sources) is list and len(sources) == 2
         and [r["pin"] for r in sources] == FORWARD_PARAMETER_SOURCES
         and component["forward_parameter_revision"] == FORWARD_PARAMETER_REVISION
         and component["complete_forward_parameter_inverse"] == FORWARD_PARAMETER_INVERSE,
         "complete forward16/17 and Parameter authored sources and exact revision")
    authored = []
    for source in sources:
        raw = source["complete_raw"].encode("utf-8")
        whole(raw,source["pin"],"entire authored forward or Parameter component")
        authored.append(decode(raw))
    forward, parameter = authored
    need(len(forward["replacements"]) == 1 and forward["additions"] == []
         and forward["moves"] == [] and len(parameter["changes"]) == 1
         and parameter["added_functions"] == [] and parameter["removed_functions"] == []
         and type(parameter["function_count_delta"]) is int
         and parameter["function_count_delta"] == 0,
         "two exact replacements, no new function or move")
    f,d = forward["replacements"][0],parameter["changes"][0]
    originals = [
        dict(name=f["name"],unit=f["unit_name"],source_unit=f["unit_before"],
             source_range=f["before_range"],before=f["before"],after=f["after"],
             before_identity=f["before_identity"],after_identity=f["after_identity"],
             edits=f["edits"]),
        dict(name=d["name"],unit=d["unit"],source_unit=parameter["baseline"]["complete_unit"],
             source_range=[d["range"]["start"],d["range"]["end"]],
             before=d["complete_before"],after=d["complete_after"],
             before_identity=d["before"],after_identity=d["after"],edits=d["edits"]),
    ]
    need([r["name"] for r in originals] == REPLACEMENTS[6:8]
         and len(component["replacements"]) == 8,
         "complete ordered forward and Parameter replacement population")
    for original,row in zip(originals,component["replacements"][6:]):
        need(row["name"] == original["name"] and row["unit"] == original["unit"]
             and path_pin(row["source_unit"]) == path_pin(original["source_unit"])
             and row["source_range"] == original["source_range"]
             and row["before"] == original["before"] and row["after"] == original["after"]
             and pin_identity(row["before_identity"]) == pin_identity(original["before_identity"])
             and pin_identity(row["after_identity"]) == pin_identity(original["after_identity"])
             and len(row["edits"]) == len(original["edits"]) == 1
             and [(e["before"],e["after"]) for e in row["edits"]]
                 == [(e["before"],e["after"]) for e in original["edits"]],
             "entire authored function, provider, range, identities and literal edit")
        exact_edits(ascii_body(row["before"],row["name"]),
                    ascii_body(row["after"],row["name"]),row["edits"],row["name"])
    need(declared_abi(f["before_ABI"]) == declared_abi(f["after_ABI"])
         == declared_abi(component["replacements"][6]["ABI"]),
         "forward resolver actual ABI unchanged")
    restored = decode(encode(component))
    inverse = restored["complete_forward_parameter_inverse"]
    restored["replacements"] = restored["replacements"][:inverse["original_replacement_count"]]
    for name in inverse["added_body_map_keys"]:
        del restored["body_map"][name]
    for key in inverse["removed_keys"]:
        del restored[key]
    need(identity(encode(restored)) == PRIOR_CORRECTIVE_COMPONENT_NORMALIZED,
         "entire prior Saved/sub/view placement restored without another checker layer")
    return restored

def restore_joint_placement(component):
    need(identity(encode(component)) == COMPONENT_NORMALIZED
         and component["joint_revision"] == JOINT_REVISION
         and component["joint_component_sources"] == JOINT_SOURCES
         and component["complete_joint_inverse"] == JOINT_INVERSE,
         "entire exact one-sided subtraction and MSE binary revision")
    pin_identity(JOINT_SOURCE)
    need({k:JOINT_SOURCE[k] for k in ("bytes","sha256")} == JOINT_REVISION["current_source"],
         "current source pair and complete Git identity agree")
    restored = decode(encode(component))
    inverse = restored["complete_joint_inverse"]
    for info in inverse["updated_rows"]:
        row = restored["replacements"][info["index"]]
        need(row["name"] == info["name"], "exact earlier subtraction row")
        body = ascii_body(row["after"],row["name"])
        for edit in reversed(row["edits"][info["original_edit_count"]:]):
            old,new = ascii_body(edit["before"],row["name"]),ascii_body(edit["after"],row["name"])
            at = edit["offset"]
            need(body[at:at+len(new)] == new and body.count(new) == 1,
                 "complete appended literal inverse")
            body = body[:at] + old + body[at+len(new):]
        whole(body,info["original_after_identity"],"whole earlier subtraction body")
        row["after"] = body.decode("ascii")
        row["after_identity"] = info["original_after_identity"]
        row["edits"] = row["edits"][:info["original_edit_count"]]
        restored["body_map"][row["name"]] = row["after"]
    restored["replacements"] = restored["replacements"][:inverse["original_replacement_count"]]
    restored["moves"] = restored["moves"][:inverse["original_move_count"]]
    for name in inverse["added_body_map_keys"]:
        del restored["body_map"][name]
    for key in inverse["removed_keys"]:
        del restored[key]
    need(identity(encode(restored)) == PRIOR_FORWARD_COMPONENT_NORMALIZED,
         "entire current forward/Parameter/Saved/sub/view placement restored")
    return restored

def validate_joint_sources(component, complete_raws):
    restored = restore_joint_placement(component)
    need(type(complete_raws) is list and len(complete_raws) == len(JOINT_SOURCES) == 2,
         "both complete independent authored components")
    values = []
    for source,raw in zip(JOINT_SOURCES,complete_raws):
        values.append(decode(whole(raw,source["pin"],"whole independent authored component")))
    sub,mse = values
    need(sub["changed_functions"] == ["binary","f64binaryad_node_valid","f64binaryad_backward"]
         and sub["added_functions"] == [] and len(sub["complete_replacements"]) == 3
         and len(mse["replacements"]) == 4 and mse["additions"] == [] and mse["moves"] == []
         and all(value[k] is False for value in values
                 for k in ("actual_CPython","actual_native","actual_Torch")),
         "strict three plus four replacements without added functions or qualification")
    rows = {r["name"]:r for r in component["replacements"]}
    prior = {r["name"]:r for r in restored["replacements"]}
    units = {p["name"]:p for p in JOINT_REVISION["current_published_units"]}
    for role, originals in (("sub",sub["complete_replacements"]),("mse",mse["replacements"])):
        for original in originals:
            name = original["name"]
            row = rows[name]
            prefix = len(prior[name]["edits"]) if role == "sub" else 0
            need(row["unit"] == original["whole_unit"]["name"]
                 and path_pin(original["whole_unit"]) == path_pin(units[row["unit"]])
                 and original["complete_before"] == (prior[name]["after"] if role == "sub" else row["before"])
                 and original["complete_after"] == row["after"]
                 and original["complete_inverse"] == original["complete_before"]
                 and pin_identity(original["before_identity"])
                     == full_identity(ascii_body(original["complete_before"],name))
                 and pin_identity(original["after_identity"]) == pin_identity(row["after_identity"])
                 and [(e["before"],e["after"]) for e in original["literal_edits"]]
                     == [(e["before"],e["after"]) for e in row["edits"][prefix:]],
                 "whole authored body, exact provider, identity and appended edits")
            exact_edits(ascii_body(original["complete_before"],name),
                        ascii_body(row["after"],name),row["edits"][prefix:],name)
    need([r["name"] for r in sub["complete_replacements"]+mse["replacements"]]
             == JOINT_REVISION["exact_replacement_names"],
         "complete ordered independent replacement names")
    return True

def joint_parent_unit_inverse(component, prior, current, plan, new_units):
    previous = restore_joint_placement(component)
    bodies = dict(prior["definitions"])
    bodies.update({name:ascii_body(body,name) for name,body in previous["body_map"].items()})
    descriptor = plan["joint_parent_unit_reconstruction"]
    need(descriptor["schema"] == "heptatorch.view44.joint-current-parent-whole-unit-inverse.v1"
         and descriptor["source"] == JOINT_SOURCE
         and descriptor["plan"] == JOINT_REVISION["current_plan"]
         and descriptor["aggregate_order_unchanged"] is True
         and descriptor["whole_unchanged_units"] == 61
         and [r["name"] for r in descriptor["changed_units"]]
             == JOINT_REVISION["expected_changed_current_units"],
         "strict whole current-parent reconstruction declaration")
    order = plan["whole_current_aggregate_definition_order"]
    need(list(prior["definitions"]) == list(current["definitions"]) == order
         and set(bodies) == set(order),
         "all complete original, current and immediate-parent aggregate bodies")
    whole(HEADER+b"".join(bodies[n] for n in order),JOINT_SOURCE,
          "entire previous current aggregate after seven whole-body inverses")
    changed = {r["name"]:r for r in descriptor["changed_units"]}
    rows = []
    for pin in JOINT_REVISION["current_published_units"]:
        name = pin["name"]
        actual = new_units[name]["raw"]
        if name in changed:
            entry = changed[name]
            need(path_pin(entry["before"]) == path_pin(pin)
                 and type(entry["before_definition_order"]) is list
                 and len(entry["before_definition_order"]) == len(set(entry["before_definition_order"]))
                 and set(entry["before_definition_order"]) == set(new_units[name]["parsed"]["definitions"]),
                 "exact three original current unit inventories")
            raw = ascii_body(entry["complete_before_envelope"],name) + b"".join(
                bodies[n] for n in entry["before_definition_order"])
            need(raw != actual,"each declared immediate changed unit really differs")
        else:
            raw = actual
        whole(raw,pin,"whole previous current unit restored")
        rows.append(dict(name=name,before=full_identity(raw),after=full_identity(actual),
                         whole_inverse=True,whole_unchanged=raw == actual))
    need(len(rows) == 64 and sum(r["whole_unchanged"] for r in rows) == 61,
         "all64 immediate whole-unit inverses and exactly61 intact units")
    return dict(schema="heptatorch.view44.joint-current-parent-whole-inverse.v1",
        source=JOINT_SOURCE,plan=JOINT_REVISION["current_plan"],
        source_contract=JOINT_REVISION["current_source_contract"],complete_units=rows,
        whole_aggregate_inverse=True,whole_unchanged_units=61,
        actual_native=False,actual_Torch=False)

def restore_previous_placement(component):
    need(identity(encode(component)) == COMPONENT_NORMALIZED,
         "complete exact current corrective placement component data")
    restored = restore_forward_parameter_placement(restore_joint_placement(component))
    validate_corrective_sources(restored)
    inverse = restored["complete_corrective_inverse"]
    restored["replacements"] = restored["replacements"][:inverse["original_replacement_count"]]
    for name in inverse["added_body_map_keys"]:
        del restored["body_map"][name]
    for key in inverse["removed_keys"]:
        del restored[key]
    need(identity(encode(restored)) == ORIGINAL_COMPONENT_NORMALIZED,
         "whole original view placement component restored without a new ancestor layer")
    return restored

def restore_authored_component(component):
    restored = restore_previous_placement(component)
    inverse = restored["complete_authored_inverse"]
    need(inverse == dict(schema_before="heptatorch.f64-opcode17-kind44.function-component.v2",
         moves_before=[],removed_keys=["authored_component","parent_source_contract",
             "placement_boundary","complete_authored_inverse"]),
         "exact authored component inverse shape")
    restored["schema"] = inverse["schema_before"]
    restored["moves"] = inverse["moves_before"]
    for key in inverse["removed_keys"]:
        del restored[key]
    return restored

def describe_component(component, candidate_raw, builder):
    restore_authored_component(component)
    need(component["schema"] == "heptatorch.f64-opcode17-kind44.placement-component.v1"
         and component["status"] == "SOURCE_CANDIDATE_NATIVE_AND_COMPLETE_IMAGE_PENDING"
         and component["source_only"] is True and component["native_execution"] is False
         and component["actual_CPython"] is False and component["actual_Torch"] is False
         and path_pin(component["parent_source_contract"]) == path_pin(PARENT_CONTRACT)
         and path_pin(component["authored_component"]) == path_pin(AUTHORED_COMPONENT)
         and [r["name"] for r in component["replacements"]] == REPLACEMENTS
         and component["additions"] == []
         and [dict(name=r["name"],from_unit=r["from_unit"],to_unit=r["to_unit"],
              identity=r["identity"],ABI=declared_abi(r["ABI"]))
              for r in component["moves"]] == EXPECTED_MOVES,
         "twelve exact replacements and the original unchanged complete-body move")
    scope = component["scope"]
    need(scope["opcode"] == 17 and scope["dtype"] == 4
         and scope["ranks"] == [0,1,2,3,4]
         and scope["preexisting_valid_and_contiguous_checks"] is True
         and scope["cases46_47_unchanged"] is True and scope["deterministic_inline"] is True,
         "finite unchanged F64 selected parent domain and original fallback")
    whole(candidate_raw,CANDIDATE,"complete inline view body")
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
             "complete actual original view ABI preserved")
        check_replacement_abi(name,aa,ba)
        before[name],after[name] = a,b
        rows.append(dict(name=name,before=full_identity(a),after=full_identity(b),
            before_ABI=aa,ABI=ba,normalized_ABI=ba,complete_edits=edits,
            exact_edits=len(edits),whole_forward=True,whole_inverse=True))
    need(set(after) == set(REPLACEMENTS) and after["view"] == candidate_raw
         and component["body_map"] == {n:b.decode("ascii") for n,b in after.items()}
         and rows == EXPECTED_FUNCTIONS and sum(r["exact_edits"] for r in rows) == 26,
         "whole twelve-function candidate and twenty-six literal forward/inverse edits")
    for row in component["moves"]:
        body = whole(ascii_body(row["body"],row["name"]),row["identity"],"moved complete body")
        parsed = builder.parse_source(HEADER+body)
        need(list(parsed["definitions"]) == [row["name"]]
             and abi(parsed["signatures"][row["name"]]) == declared_abi(row["ABI"]),
             "moved complete function retains its full actual ABI")
    return dict(before=before,after=after,complete_functions=rows)

def load_parent(binding, bind, source_module):
    validate_binding(binding)
    raw = whole(bind(PARENT_CONTRACT),PARENT_CONTRACT,"immutable4005 scalar source contract")
    parent = decode(raw)
    original = source_module(PARENT_CHECKER,"loan_unchanged3997_source_checker")
    original.validate_contract(parent)
    need(parent["complete_source_identity"] == PARENT_SOURCE
         and parent["source_interface"] == PARENT_INTERFACE
         and parent["complete_units"] == BINDING["parent_units"],
         "whole original4005 scalar source, interface and physical units")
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
    whole(aggregate,PARENT_SOURCE,"whole original4005 scalar reconstructed aggregate")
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
    whole(current_raw,binding["current_source"],"whole view44 aggregate")
    whole(current_plan_raw,binding["current_plan"],"whole view44 plan")
    plan,current = decode(current_plan_raw),builder.parse_source(current_raw)
    parent,prior = parent_context["contract"],parent_context["parsed"]
    parent_raw = whole(parent_context["raw"],PARENT_SOURCE,"whole original4005 scalar aggregate")
    old_units,old_homes,old_bodies = unit_table(
        parent["complete_units"],parent_context["units"],builder,"parent")
    new_units,new_homes,new_bodies = unit_table(
        binding["current_units"],current_units,builder,"current")
    before,after = details["before"],details["after"]
    old_order,new_order = list(prior["definitions"]),list(current["definitions"])
    need(len(old_order) == len(set(old_order)) == 4005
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
             and new_homes[name] == next((m["to_unit"] for m in EXPECTED_MOVES
                 if m["name"] == name),old_homes[name]),
             "every original complete body/ABI/home except exact replacements")
        if name in REPLACEMENTS:
            check_replacement_abi(name,abi(prior["signatures"][name]),abi(current["signatures"][name]))
        else:
            need(current["signatures"][name] == prior["signatures"][name],
                 "every other complete original ABI is unchanged")
        if current["definitions"][name] != prior["definitions"][name]:
            changed.append(name)
    need(set(changed) == set(REPLACEMENTS),"exact twelve cumulative complete body replacements")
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
    for row in component["moves"]:
        name = row["name"]
        moved = ascii_body(row["body"],name)
        need(name not in REPLACEMENTS and name not in ADDITIONS
             and old_homes[name] == row["from_unit"] and new_homes[name] == row["to_unit"]
             and prior["definitions"][name] == current["definitions"][name] == moved
             and full_identity(moved) == row["identity"]
             and abi(prior["signatures"][name]) == abi(current["signatures"][name])
                 == declared_abi(row["ABI"]),
             "one complete intact exported function moved without body or ABI change")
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
    need(sum(r["before"] == r["after"] for r in unit_rows) == 57,
         "seven changed and57 whole units unchanged from immutable scalar parent")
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
        exact_edits=26,unchanged_original_functions=3993,replaced_original_functions=12,
        complete_joint_parent_inverse=joint_parent_unit_inverse(component,prior,current,plan,new_units),
        new_functions=0,old_function_moves=1,complete_moves=EXPECTED_MOVES,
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
         and value["exact_edits"] == 26 and value["unchanged_original_functions"] == 3993
         and value["replaced_original_functions"] == 12 and value["new_functions"] == 0
         and value["old_function_moves"] == 1 and value["complete_moves"] == EXPECTED_MOVES
         and value["whole_parent_inverse"] is True and value["whole_forward"] is True
         and value["original_parent_executed"] is False
         and value["current_native_qualification"] == "HOLD"
         and value["actual_native"] is False and value["actual_Torch"] is False,
         "entire new inverse proof, never actual qualification")
    immediate = value["complete_joint_parent_inverse"]
    need(immediate["schema"] == "heptatorch.view44.joint-current-parent-whole-inverse.v1"
         and immediate["source"] == JOINT_SOURCE
         and immediate["plan"] == JOINT_REVISION["current_plan"]
         and immediate["source_contract"] == JOINT_REVISION["current_source_contract"]
         and immediate["whole_aggregate_inverse"] is True
         and immediate["whole_unchanged_units"] == 61
         and immediate["actual_native"] is False and immediate["actual_Torch"] is False,
         "entire current-parent inverse retained in actual SOURCE report")
    current_rows = immediate["complete_units"]
    need(len(current_rows) == 64
         and sum(row["whole_unchanged"] for row in current_rows) == 61,
         "every immediate current-parent unit and unchanged count")
    for row,old,new in zip(current_rows,JOINT_REVISION["current_published_units"],binding["current_units"]):
        need(row["name"] == old["name"] == new["name"]
             and row["before"] == pin_identity(old) and row["after"] == pin_identity(new)
             and row["whole_inverse"] is True
             and row["whole_unchanged"] == (row["before"] == row["after"]),
             "complete strict immediate before/after identity")
    rows = value["complete_unit_inverses"]
    need(len(rows) == 64 and sum(r["before"] == r["after"] for r in rows) == 57,
         "complete64 inverse with exactly57 whole unchanged scalar-parent units")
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
    directory = output/"complete-parent4005-scalar-source"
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
    attempt.update(status="PASS_UNCHANGED4005_SCALAR_SOURCE_WITH_ALL_ANCESTORS",
        parent_contract=PARENT_CONTRACT,parent_source=PARENT_SOURCE,
        relative_output="complete-parent4005-scalar-source/source-report.json",
        exact_parent_inverse_completed_before_original_call=True,
        original_checker_bytes_unchanged=True,
        actual_current_compiler=False,actual_current_linker=False,
        actual_current_native=False,actual_current_Torch=False,
        current_native_image=None,old_image_qualification_transferred=False)
    return attempt

def validate_current_source_report(value, binding, original, parent, bind):
    validate_inverse_proof(value["complete_immediate_component_inverse"],binding)
    need(value["schema"] == "heptatorch.mse4005.scalar-view44-actual-python-source.v1"
         and value["status"] == "PASS_COMPLETE_MSE_SCALAR_VIEW44_SOURCE_ONLY"
         and value["source"] == {k:binding["current_source"][k] for k in ("bytes","sha256")}
         and value["source_interface"] == binding["current_interface"],
         "one exact4005 SOURCE report")
    prior = value["complete_parent4005_scalar_source"]
    original.validate_complete_source_report(prior["complete_report"],parent,bind)
    raw = original.encode(prior["complete_report"])
    need(identity(raw) == prior["complete_report_identity"]
         and full_identity(raw) == prior["complete_report_git_identity"]
         and prior["original_checker"] == prior["executed_checker"] == PARENT_CHECKER
         and prior["parent_contract"] == PARENT_CONTRACT and prior["parent_source"] == PARENT_SOURCE
         and prior["relative_output"] == "complete-parent4005-scalar-source/source-report.json"
         and prior["status"] == "PASS_UNCHANGED4005_SCALAR_SOURCE_WITH_ALL_ANCESTORS"
         and prior["complete_original_return"] is None
         and prior["exact_parent_inverse_completed"] is True
         and prior["exact_parent_inverse_completed_before_original_call"] is True
         and prior["original_checker_bytes_unchanged"] is True
         and all(prior[k] is False for k in ("actual_native","actual_Torch",
             "actual_current_compiler","actual_current_linker","actual_current_native",
             "actual_current_Torch","old_image_qualification_transferred"))
         and prior["current_native_image"] is None,
         "whole unchanged4005 scalar report and all prior3991/3963/3960/3940 execution retained")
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
        ("complete_inputs","complete_inputs_after","complete_parent4005_scalar_source"),"new4005-scalar-view44")
    compare_report_inputs(left,right,"new4005-scalar-view44")
    a,b = left["complete_parent4005_scalar_source"],right["complete_parent4005_scalar_source"]
    compare_fields(a,b,
        ("complete_report","complete_report_identity","complete_report_git_identity"),"parent3997")
    inherited = original.compare_complete_source_reports(
        a["complete_report"],b["complete_report"],parent,bind)
    need(inherited == dict(whole_current_SOURCE_reports_compared=True,
        whole_parent3997_loan_SOURCE_reports_compared=True,
        whole_parent3997_SOURCE_reports_compared=True,
        whole_parent3991_SOURCE_reports_compared=True,
        whole_parent3963_SOURCE_reports_compared=True,
        whole_parent3960_and3940_SOURCE_reports_compared=True,
        excluded_only_per_run_physical_fields_and_derived_report_identities=True,
        all_source_identities_and_predicates_preserved=True,
        current_native_qualification="HOLD",old_image_qualification_transferred=False),
        "unchanged full4005 scalar and all ancestor SOURCE comparisons")
    return dict(whole_current_SOURCE_reports_compared=True,
        whole_parent4005_scalar_SOURCE_reports_compared=True,
        whole_parent3997_loan_SOURCE_reports_compared=True,
        whole_parent3997_SOURCE_reports_compared=True,
        whole_parent3991_SOURCE_reports_compared=True,
        whole_parent3963_SOURCE_reports_compared=True,
        whole_parent3960_and3940_SOURCE_reports_compared=True,
        excluded_only_per_run_physical_fields_and_derived_report_identities=True,
        all_source_identities_and_predicates_preserved=True,
        current_native_qualification="HOLD",old_image_qualification_transferred=False)

