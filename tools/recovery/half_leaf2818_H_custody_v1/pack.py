"""Whole-byte H-only PAX custody; preserve all three new actual roots and every bound input."""
import base64,decimal,gzip,hashlib,io,json,os,resource,shutil,stat,sys,tarfile,time,traceback
from pathlib import Path
ROOTS={
 "cold-success":Path("/tmp/HeptaTorch-half-leaf-ad-native-v3"),
 "source":Path("/tmp/HeptaTorch-half-leaf-ad-source-v2"),
 "fresh-twelve":Path("/tmp/HeptaTorch-half-leaf-ad-fresh-H-probe-v1")}
DECLARED_INPUTS=json.loads("{\"/tmp/HeptaTorch-common2764-native-only-20261216-v1/execution/parent2662/native/toolchain/stack-linker-session\":{\"bytes\":450560,\"sha256\":\"63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68\"},\"/tmp/HeptaTorch-common2764-native-only-20261216-v1/execution/parent2662/native/toolchain/stack-module-compiler\":{\"bytes\":729088,\"sha256\":\"b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f\"},\"/tmp/HeptaTorch-common2764-root-20261216/HeptaTorch/tests/common2019_original35_v1/source-contract.json\":{\"bytes\":23557,\"sha256\":\"1ea5a01c8b3f4994b53d1a4db3a9c7a6aeb6915ee92d063421460a7c8b7aa063\"},\"/tmp/HeptaTorch-common2764-root-20261216/HeptaTorch/tests/current_runtime_process.py\":{\"bytes\":9586,\"sha256\":\"36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523\"},\"/tmp/HeptaTorch-common2764-root-20261216/HeptaTorch/tools/ci/common2699_original_groups_v1/resource.py\":{\"bytes\":7709,\"sha256\":\"20b20146ed9bd14c3ebf2f82fe5dd0ac8ecfaa80d8bd3c21994a4ab673a71aa3\"},\"/tmp/HeptaTorch-common2764-root-20261216/HeptaTorch/tools/current_runtime/common2764_bool_bitwise_v1/compose.py\":{\"bytes\":17145,\"sha256\":\"f0f665a343d022cfdd7ce4d5a7ad3f21fea991da62126979fbd0addbb6444194\"},\"/tmp/HeptaTorch-common2764-root-20261216/HeptaTorch/tools/current_runtime/f64_autograd_retained_v1/compose.py\":{\"bytes\":11897,\"sha256\":\"814686a474b4b3935a8563e08023e1ebbbc840117657afb972db7f5b06b4779c\"},\"/tmp/HeptaTorch-common2764-root-20261216/HeptaTorch/tools/current_runtime/f64_autograd_retained_v1/source-checker.py\":{\"bytes\":9493,\"sha256\":\"9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7\"},\"/tmp/HeptaTorch-common2764-root-20261216/HeptaTorch/tools/current_runtime/f64_unary_autograd_v1/emit.py\":{\"bytes\":37691,\"sha256\":\"67ac190c307b1cd251f3739571d533bfbe50aac197fd1066718297449f8e1aa1\"},\"/tmp/HeptaTorch-common2764-root-20261216/HeptaTorch/tools/current_runtime/integrated_is_set_to1317_v1/build_portable.py\":{\"bytes\":18770,\"sha256\":\"6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead\"},\"/tmp/HeptaTorch-common2764-root-20261216/HeptaTorch/tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta\":{\"bytes\":19708,\"sha256\":\"eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e\"},\"/tmp/HeptaTorch-common2764-root-20261216/HeptaTorch/tools/current_runtime/integrated_is_set_to1317_v1/partition_portable.py\":{\"bytes\":6372,\"sha256\":\"ecade981c0a02e9f4588a8491e84da01d9b8a2a674372b53a9b64461caea52de\"},\"/tmp/HeptaTorch-common2764-root-20261216/HeptaTorch/tools/current_runtime/integrated_is_set_to1317_v1/rng03.hepta\":{\"bytes\":23515,\"sha256\":\"7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865\"},\"/tmp/HeptaTorch-common2764-root-20261216/HeptaTorch/tools/current_runtime/linker_image16_v1/portable.py\":{\"bytes\":3844,\"sha256\":\"2e7ab60d526a2f201af23ab7f7ea1486c2f971b23cb75f7aeb2692219988171d\"},\"/tmp/HeptaTorch-common2764-root-20261216/HeptaTorch/tools/current_runtime/rankn_half_leaf_ad_support_v1/build-derivation.json\":{\"bytes\":2982,\"sha256\":\"3dc2f8b8a8c71f530a8922865d671a010c687c66640cd31a8dae7f2716716ae4\"},\"/tmp/HeptaTorch-common2764-root-20261216/HeptaTorch/tools/current_runtime/rankn_half_leaf_ad_support_v1/build.py\":{\"bytes\":4874,\"sha256\":\"22ddb514c4e01d9fe9a5df01f7d49f8c162495fc7e678e6c606a6c62be6ae97f\"},\"/tmp/HeptaTorch-common2764-root-20261216/HeptaTorch/tools/current_runtime/rankn_half_leaf_ad_support_v1/compose.py\":{\"bytes\":16814,\"sha256\":\"5919517d2bb288de7aba6d2c47c6a3410bec9f8ee4efef7040495eefe02fa3a7\"},\"/tmp/HeptaTorch-common2764-root-20261216/HeptaTorch/tools/current_runtime/rankn_half_leaf_ad_support_v1/emission.json\":{\"bytes\":9554,\"sha256\":\"38e0a072b1e5f42c219498e224f5e33c637caaf104bc6510e7e388944188d6a9\"},\"/tmp/HeptaTorch-common2764-root-20261216/HeptaTorch/tools/current_runtime/rankn_half_leaf_ad_support_v1/emit.py\":{\"bytes\":15896,\"sha256\":\"b81a17da01dd8c46f1dc9f97947ab11c2eb38337cc25fae0f8be66cfc306dd47\"},\"/tmp/HeptaTorch-common2764-root-20261216/HeptaTorch/tools/current_runtime/rankn_half_leaf_ad_support_v1/freeze.py\":{\"bytes\":5675,\"sha256\":\"95d4aa60a9632db06a440d1803649bf75753e33a6c63496097b077937fd3b60f\"},\"/tmp/HeptaTorch-common2764-root-20261216/HeptaTorch/tools/current_runtime/rankn_half_leaf_ad_support_v1/kernels.hepta\":{\"bytes\":81099,\"sha256\":\"cbf6ae48cf45b21b08702ad5dcbe10ff412f956ecc7867bf7f5635c7ee79ae36\"},\"/tmp/HeptaTorch-common2764-root-20261216/HeptaTorch/tools/current_runtime/rankn_half_leaf_ad_support_v1/source-lock.json\":{\"bytes\":250689,\"sha256\":\"dbb6025377c2a70602b35b717277c1426bc0233ec87028ac98cde2686c15b936\"},\"/tmp/HeptaTorch-common2764-root-20261216/HeptaTorch/tools/current_runtime/rankn_logical_not_v2/build.py\":{\"bytes\":6543,\"sha256\":\"0d45916d2cce89457e690a78ea240b4bf2fd11272ff5ce425908666f4fc37213\"},\"/tmp/HeptaTorch-common2764-root-20261216/HeptaTorch/tools/current_runtime/rankn_readonly_validation_v1/compose.py\":{\"bytes\":7186,\"sha256\":\"9a14f24faa5c6f5a94302cfa7d997d071a5baf8e3c79e4165751c8608868d073\"},\"/tmp/HeptaTorch-common2764-root-20261216/HeptaTorch/tools/current_runtime/unified_isfinite_logical_not_v1/routes_original.py\":{\"bytes\":8062,\"sha256\":\"3f20cad1c9c0f25241ffafeb3920d29443cc2cf13efd9745e9f33be27fcdba12\"},\"/tmp/HeptaTorch-f64-inplace-ad2805-native-v1/build/aggregate.hepta\":{\"bytes\":9197173,\"sha256\":\"a7a5169c2285ad407f4c327297cb9f859de9e17dcc748fdca02757ff9756b9fd\"},\"/tmp/HeptaTorch-half-leaf-ad-source-v2/source-admission.json\":{\"bytes\":434612,\"sha256\":\"7681b4f75c5924c361fe1ca707e56abfd0b9dea63f15e4f45ac69f83c792f62c\"},\"/tmp/HeptaTorch-common2764-root-20261216/HeptaTorch/tools/current_runtime/linker_image16_v1/native-lock.json\":{\"bytes\":1029,\"sha256\":\"90d5519167fe7b80102fd1cb36024d53a926f415b8b0154754f0a9014d98ec38\"},\"/tmp/HeptaTorch-common2764-root-20261216/HeptaTorch/tools/current_runtime/linker_input32_v1/portable.py\":{\"bytes\":18771,\"sha256\":\"ce3a497d236630c1d819158bba6bf8831afe14c84460ae5b31382018cbc0d21a\"},\"/tmp/HeptaTorch-common2764-root-20261216/HeptaTorch/tools/stack_budget/inspect_stack.py\":{\"bytes\":4962,\"sha256\":\"71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92\"},\"/tmp/HeptaTorch-half-leaf-ad-native-v3/build/source/manifest.json\":{\"bytes\":9774,\"sha256\":\"a4ff624efac278a24842a22ab865a3fcdbbcfb43e8a894a486ae4f9a411c1ebb\"},\"/tmp/HeptaTorch-half-leaf-ad-native-v3/build/source/runtime.hepta\":{\"bytes\":9254590,\"sha256\":\"977ff248cee5d47d703050da923a08868077744e73f585daa9523f4545e64c7a\"},\"/tmp/HeptaTorch-half-leaf-ad-native-v3/build/source/units/hiahalfleafad_00.hepta\":{\"bytes\":211734,\"sha256\":\"abe1299ec9c6a7efe3ff556141106a36034eb4408368e11c3c9fda212b100ca5\"},\"/tmp/HeptaTorch-half-leaf-ad-native-v3/build/source/units/hiahalfleafad_01.hepta\":{\"bytes\":181947,\"sha256\":\"12d1a8b6e283545a9ccd76f4a5228bd1b774afb5e3e17d0bc748b68af7e1d2d2\"},\"/tmp/HeptaTorch-half-leaf-ad-native-v3/build/source/units/hiahalfleafad_02.hepta\":{\"bytes\":189248,\"sha256\":\"8f2c6b6be17838e843c2115e3c39dc445536a5fb8890948a6f8aab037cd047ac\"},\"/tmp/HeptaTorch-half-leaf-ad-native-v3/build/source/units/hiahalfleafad_03.hepta\":{\"bytes\":175181,\"sha256\":\"48bb5fedcb753439cd72d9506023aa38cbb47a3bbdfec82c824878b5ccb33d5c\"},\"/tmp/HeptaTorch-half-leaf-ad-native-v3/build/source/units/hiahalfleafad_04.hepta\":{\"bytes\":207283,\"sha256\":\"fbbde4728460450189c24989383891775a0ae842dd529d1be32d91af5429e029\"},\"/tmp/HeptaTorch-half-leaf-ad-native-v3/build/source/units/hiahalfleafad_05.hepta\":{\"bytes\":192585,\"sha256\":\"e4309629d7bccccb9f9aa373b1a8b9e4358f93bc7948a5e113aa640d18de5c3d\"},\"/tmp/HeptaTorch-half-leaf-ad-native-v3/build/source/units/hiahalfleafad_06.hepta\":{\"bytes\":156914,\"sha256\":\"f8e54e0f5c7ba713c2c8239c15c6ecbc7c52e2a44fb75cb873e28f5c3c0a3872\"},\"/tmp/HeptaTorch-half-leaf-ad-native-v3/build/source/units/hiahalfleafad_07.hepta\":{\"bytes\":137321,\"sha256\":\"beaa67c903990d12f5b59a15914758ade95359a7357058f6dccb22564984525a\"},\"/tmp/HeptaTorch-half-leaf-ad-native-v3/build/source/units/hiahalfleafad_08.hepta\":{\"bytes\":171507,\"sha256\":\"d2bde4536278c661d572ba2d6b61c3ff6e48e14048cd0b42da976eca9f1b8fbb\"},\"/tmp/HeptaTorch-half-leaf-ad-native-v3/build/source/units/hiahalfleafad_09.hepta\":{\"bytes\":180053,\"sha256\":\"391600d1b24073789b8d28a0132908e240f8d6f76196813b7dcd2cadfff2a97d\"},\"/tmp/HeptaTorch-half-leaf-ad-native-v3/build/source/units/hiahalfleafad_10.hepta\":{\"bytes\":184234,\"sha256\":\"45c58b26764b35c530b75a8c3a5bf45a4e6a62595b11988fbcd5bbebce11f2a1\"},\"/tmp/HeptaTorch-half-leaf-ad-native-v3/build/source/units/hiahalfleafad_11.hepta\":{\"bytes\":185843,\"sha256\":\"e4e41114145ad3a339b135f1a3f2e112d8dc05a2bec4f921ed6e68be6d8e233b\"},\"/tmp/HeptaTorch-half-leaf-ad-native-v3/build/source/units/hiahalfleafad_12.hepta\":{\"bytes\":208081,\"sha256\":\"b22a3e89a86b1fa4f05351304c5930f3d4fef5ee852e56ed6e44ef41cdfac9fb\"},\"/tmp/HeptaTorch-half-leaf-ad-native-v3/build/source/units/hiahalfleafad_13.hepta\":{\"bytes\":178733,\"sha256\":\"f3466769e5b827c4a6f637776f00abc411aca7e9939c9584b9e005d1a36e4891\"},\"/tmp/HeptaTorch-half-leaf-ad-native-v3/build/source/units/hiahalfleafad_14.hepta\":{\"bytes\":206450,\"sha256\":\"463825f9545b2aa209bc1a0e388d80a309297967ff50ba68365019ab0724de6e\"},\"/tmp/HeptaTorch-half-leaf-ad-native-v3/build/source/units/hiahalfleafad_15.hepta\":{\"bytes\":229341,\"sha256\":\"15d669137627d2009f6d6ebd08a3edca5e8c85735874ed5e23e082cd932b47b6\"},\"/tmp/HeptaTorch-half-leaf-ad-native-v3/build/source/units/hiahalfleafad_16.hepta\":{\"bytes\":237838,\"sha256\":\"7fd8f5a4f2a320ccb1d67bb7e1e998473a12f1181551658576ba60ee4ac96e89\"},\"/tmp/HeptaTorch-half-leaf-ad-native-v3/build/source/units/hiahalfleafad_17.hepta\":{\"bytes\":200541,\"sha256\":\"2f653ddcb6c4cfc5c7638230e54a9293ec63bf91789f7d59a80c68216430cb49\"},\"/tmp/HeptaTorch-half-leaf-ad-native-v3/build/source/units/hiahalfleafad_18.hepta\":{\"bytes\":195396,\"sha256\":\"a623bd6e0cfd89c520af7dcf5f66650f3861f1684e3a6f56f187203688f6ec1d\"},\"/tmp/HeptaTorch-half-leaf-ad-native-v3/build/source/units/hiahalfleafad_19.hepta\":{\"bytes\":178465,\"sha256\":\"1ced401b766b5a9c218e7febe60da7661bda243dcbe465b2c1d2b7ba39a6863b\"},\"/tmp/HeptaTorch-half-leaf-ad-native-v3/build/source/units/hiahalfleafad_20.hepta\":{\"bytes\":181936,\"sha256\":\"c475fe5b11d707b9d64216cc1015b3fb7c0972124111a707f1d68018182921a3\"},\"/tmp/HeptaTorch-half-leaf-ad-native-v3/build/source/units/hiahalfleafad_21.hepta\":{\"bytes\":217465,\"sha256\":\"07311504a71b91e48b0b27afe2a255581d0c63a398fd13605f73c356728e096c\"},\"/tmp/HeptaTorch-half-leaf-ad-native-v3/build/source/units/hiahalfleafad_22.hepta\":{\"bytes\":209887,\"sha256\":\"ae3dfe8104ff3e085406f247c61ee49fd3bd2b78d5ea5f52c4851da3773cf4a1\"},\"/tmp/HeptaTorch-half-leaf-ad-native-v3/build/source/units/hiahalfleafad_23.hepta\":{\"bytes\":128761,\"sha256\":\"d8ed8106fbc16e42839baf512c7cdfee9301723bf1a24399e712ac2340fe74bb\"},\"/tmp/HeptaTorch-half-leaf-ad-native-v3/build/source/units/hiahalfleafad_24.hepta\":{\"bytes\":152059,\"sha256\":\"c0e24d7c75401dabe90967ea53fbf41e9d89413b6b785eb61c75b59ed6e49dc8\"},\"/tmp/HeptaTorch-half-leaf-ad-native-v3/build/source/units/hiahalfleafad_25.hepta\":{\"bytes\":113096,\"sha256\":\"377be61bab8972a9514b557688630db0df1cbfd4087f61a9a26e8eb2c77d1c70\"},\"/tmp/HeptaTorch-half-leaf-ad-native-v3/build/source/units/hiahalfleafad_26.hepta\":{\"bytes\":194794,\"sha256\":\"96451a34253db9a194b446e1b92cc32afbd6b9ca086ae8a677f459a485958f6e\"},\"/tmp/HeptaTorch-half-leaf-ad-native-v3/build/source/units/hiahalfleafad_27.hepta\":{\"bytes\":216078,\"sha256\":\"2460653ecfaef13d5c7fb7a63fde2b6c810ee9f6b04d58018064938b2d041c5c\"},\"/tmp/HeptaTorch-half-leaf-ad-native-v3/build/source/units/hiahalfleafad_28.hepta\":{\"bytes\":180788,\"sha256\":\"16437298c23ee361dc204fd91c7c8a533b1c1596dd026afdb0bf89cd6481c33d\"},\"/tmp/HeptaTorch-half-leaf-ad-native-v3/build/source/units/hiahalfleafad_29.hepta\":{\"bytes\":144257,\"sha256\":\"62be74b5974df18f3c7391788e37ac0877d157d732af327a2b3da95eb8b25487\"},\"/tmp/HeptaTorch-half-leaf-ad-native-v3/build/source/units/hiahalfleafad_30.hepta\":{\"bytes\":117666,\"sha256\":\"35e5e268b567a804990c7c2120aea9d0ca686fffca035497d9defe3ace227a9c\"},\"/tmp/HeptaTorch-half-leaf-ad-native-v3/build/source/units/hiahalfleafad_31.hepta\":{\"bytes\":127361,\"sha256\":\"30141fb455cbc5db010971cb6aab476a66773d272dc7fe077840d9467298af2e\"},\"/tmp/HeptaTorch-half-leaf-ad-native-v3/build/source/units/hiahalfleafad_32.hepta\":{\"bytes\":203202,\"sha256\":\"7504ea4784946afc96d2e7c64781da13495cad6a72fe74ef1677461d27234b02\"},\"/tmp/HeptaTorch-half-leaf-ad-native-v3/build/source/units/hiahalfleafad_33.hepta\":{\"bytes\":216801,\"sha256\":\"ad4941bb0456a86253771e4eb973eeab8447570055d8c144a52ffdf90022d332\"},\"/tmp/HeptaTorch-half-leaf-ad-native-v3/build/source/units/hiahalfleafad_34.hepta\":{\"bytes\":258867,\"sha256\":\"117db18a60c5de2c2fcfa767f1e47257e3b38b82f18c664fe58554a0c594af85\"},\"/tmp/HeptaTorch-half-leaf-ad-native-v3/build/source/units/hiahalfleafad_35.hepta\":{\"bytes\":167220,\"sha256\":\"6fc9f6db1888a04b8f3307ce3bcc72ddff1713eaab74879d68870543aa7227f0\"},\"/tmp/HeptaTorch-half-leaf-ad-native-v3/build/source/units/hiahalfleafad_36.hepta\":{\"bytes\":247149,\"sha256\":\"fbc6877aac755eb8e231cd3ca34f2c4797174acb0890bd27bd977458d625216d\"},\"/tmp/HeptaTorch-half-leaf-ad-native-v3/build/source/units/hiahalfleafad_37.hepta\":{\"bytes\":270097,\"sha256\":\"5ef73d54e6a357ded47d8a23999d6150667861af3c425f9097a5305536aca3c1\"},\"/tmp/HeptaTorch-half-leaf-ad-native-v3/build/source/units/hiahalfleafad_38.hepta\":{\"bytes\":123960,\"sha256\":\"8880f60a1c48542580daa12b14665b7522f73ef48d1323ec4309f03374b39c93\"},\"/tmp/HeptaTorch-half-leaf-ad-native-v3/build/source/units/hiahalfleafad_39.hepta\":{\"bytes\":163738,\"sha256\":\"4e3bfe08729e633ecb5591686279bbb591df63576b9e45684503cfe7594fadda\"},\"/tmp/HeptaTorch-half-leaf-ad-native-v3/build/source/units/hiahalfleafad_40.hepta\":{\"bytes\":161597,\"sha256\":\"1de7bf162c4a7627e420a8dc30eec65f3a0123437dbbbce1e6a680a76a8c1878\"},\"/tmp/HeptaTorch-half-leaf-ad-native-v3/build/source/units/hiahalfleafad_41.hepta\":{\"bytes\":230283,\"sha256\":\"f7785b752eec51d702f4572666874fab7960aaf7a095a0c4885304f29a6e8d7a\"},\"/tmp/HeptaTorch-half-leaf-ad-native-v3/build/source/units/hiahalfleafad_42.hepta\":{\"bytes\":203762,\"sha256\":\"50466ba1f2be83ad0e14826de08cf97299987fa2dcf88eb5b99108f0942e7d54\"},\"/tmp/HeptaTorch-half-leaf-ad-native-v3/build/source/units/hiahalfleafad_43.hepta\":{\"bytes\":263376,\"sha256\":\"a077ecb0fc2eed934006585344a00ea85c5d7318f2a64dbef5ef2a0f5519472a\"},\"/tmp/HeptaTorch-half-leaf-ad-native-v3/build/source/units/hiahalfleafad_44.hepta\":{\"bytes\":296632,\"sha256\":\"049df6371d5ee63e097f276c8ac34996fc023cd734a3d824dd7964d0024fe21c\"},\"/tmp/HeptaTorch-half-leaf-ad-native-v3/build/source/units/hiahalfleafad_45.hepta\":{\"bytes\":215524,\"sha256\":\"4e122a0aca86f46bbc15fe70440bf04cdecd4df48df34b6a5af7e9231ba771e8\"},\"/tmp/HeptaTorch-half-leaf-ad-native-v3/build/source/units/hiahalfleafad_46.hepta\":{\"bytes\":117331,\"sha256\":\"c616622589f3cce751c31db3ad16b351c676184ba68025352f6c8e5439541b7a\"},\"/tmp/HeptaTorch-half-leaf-ad-native-v3/build/source/units/hiahalfleafad_47.hepta\":{\"bytes\":117493,\"sha256\":\"180b9c92e1c722d5bff00dc347b8763b2e2adaa7df815ae7723d01765ae01eaa\"},\"/tmp/HeptaTorch-half-leaf-ad-native-v3/build/source/units/hiahalfleafad_48.hepta\":{\"bytes\":127568,\"sha256\":\"9fb00552fd13cd71b831dd5622109ce16bf863fdf5c658ae45b6eee0d8fb73bf\"},\"/tmp/HeptaTorch-half-leaf-ad-native-v3/build/source/units/hiahalfleafad_49.hepta\":{\"bytes\":170796,\"sha256\":\"c2ecbe214198ee5ad5219df4245ee1061b75dabf7eb35748f2164ab884a725d5\"},\"/tmp/HeptaTorch-half-leaf-ad-native-v3/build/source/units/hiahalfleafad_50.hepta\":{\"bytes\":221042,\"sha256\":\"ff7485fd9414dfd06f510e10e7e1da9edb7b7a9ea4b9b3410e83385a2c9a35f5\"},\"/tmp/HeptaTorch-half-leaf-ad-native-v3/build/source/units/hiahalfleafad_51.hepta\":{\"bytes\":42328,\"sha256\":\"a971539c896df04d8de334c6b583a1944cf57f4a4e3cce8a8854c0382a91ee5d\"},\"/tmp/HeptaTorch-half-leaf-ad-native-v3/build/source/units/owners.hepta\":{\"bytes\":19708,\"sha256\":\"eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e\"},\"/tmp/HeptaTorch-half-leaf-ad-native-v3/build/source/units/rng03.hepta\":{\"bytes\":23515,\"sha256\":\"7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865\"},\"/tmp/HeptaTorch-common2764-root-20261216/HeptaTorch/tests/differentiable_view_native_review/owner_client.py\":{\"bytes\":9780,\"sha256\":\"dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b\"},\"/tmp/HeptaTorch-common2764-root-20261216/HeptaTorch/tests/differentiable_view_native_review/protocol.py\":{\"bytes\":4215,\"sha256\":\"7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9\"},\"/tmp/HeptaTorch-common2764-root-20261216/HeptaTorch/tests/rankn_inplace_not_v1/common.py\":{\"bytes\":5664,\"sha256\":\"792b7aa3e04952ef4082d1ca3babc028a41dc0ebec6a7046b600d0914f327806\"},\"/tmp/HeptaTorch-common2764-root-20261216/HeptaTorch/tests/rankn_tensor/cases.py\":{\"bytes\":3736,\"sha256\":\"9b816817a214ec2f9af90d106e213bdffa03f608578282cdab49aaa3206fd432\"},\"/tmp/HeptaTorch-common2764-root-20261216/HeptaTorch/tests/rankn_tensor/observer.py\":{\"bytes\":6156,\"sha256\":\"59ef9fee5d6cede4f5a42c3bba69fd017d80c208f7037fdd6b4e4933dc244547\"},\"/tmp/HeptaTorch-common2764-root-20261216/HeptaTorch/tests/rankn_views/cases.py\":{\"bytes\":3805,\"sha256\":\"3b904c98c92fbc28c2849d8df8836b2e11ea3e42f67f6a8e365df37f441d3ea1\"},\"/tmp/HeptaTorch-common2764-root-20261216/HeptaTorch/tests/rankn_views/controls_replay.py\":{\"bytes\":35640,\"sha256\":\"e2f9001204d992fada37fbb257401c32b0ddeee2fc0b3142d471cf8d7cb033dd\"},\"/tmp/HeptaTorch-common2764-root-20261216/HeptaTorch/tests/rankn_views/observer.py\":{\"bytes\":13429,\"sha256\":\"8af3e34c5612c7663446b378952912f98735b151099928ae8b0f373bbbec2881\"},\"/tmp/HeptaTorch-common2764-root-20261216/HeptaTorch/tests/rankn_views/owner_cas.py\":{\"bytes\":3583,\"sha256\":\"7399f07c393af45599670e59d6aa2aaa755743a489f36e022e65157c20dcb68b\"},\"/tmp/HeptaTorch-common2764-root-20261216/HeptaTorch/tests/rankn_views/support.py\":{\"bytes\":8495,\"sha256\":\"e4f99af41555710b991521a1eb0134eae4018d3a62774cab87ce0c2d70da094f\"},\"/tmp/HeptaTorch-common2778-H-inplace-references-v2/AD48/observations.jsonl.gz\":{\"bytes\":129336,\"sha256\":\"2e627d2e54b8ce77a19ef480c0ea0fbacf7f6e30fac82c3637ffa5f79032fa12\"},\"/tmp/HeptaTorch-common2778-H-inplace-references-v2/AD48/report.json\":{\"bytes\":47031,\"sha256\":\"06cd4b2d660d44959da096cc74a6fc5966bb2450dd4ba2513d470ff297d64214\"},\"/tmp/HeptaTorch-half-leaf-ad-fresh-H-probe-v1/probe.py\":{\"bytes\":19956,\"sha256\":\"72547cb520b12aa7ed2231cff865ca77a8c76eabf7e30973f17b3324893a5089\"},\"/tmp/HeptaTorch-half-leaf-ad-native-v3/build/aggregate.hepta\":{\"bytes\":9254590,\"sha256\":\"977ff248cee5d47d703050da923a08868077744e73f585daa9523f4545e64c7a\"},\"/tmp/HeptaTorch-half-leaf-ad-native-v3/build/native/build.json\":{\"bytes\":83004,\"sha256\":\"d723cd776a3c7411d7467f0a0a68e04069c1ef4801669ddce2761d7899e250ec\"},\"/tmp/HeptaTorch-half-leaf-ad-native-v3/build/native/heptatorch\":{\"bytes\":10674176,\"sha256\":\"d6d07ee5f869bf3b31a18a7f82f33857bee0bbfc52a1dcbcc8272e82d5cde2e4\"},\"/tmp/HeptaTorch-half-leaf-ad-cold-request-v3.py\":{\"bytes\":40961,\"sha256\":\"4012d8cf5f1cb94b667b276976ffe5f6bd64b6a126c4e377fa919f9f253fe9ec\"}}")
OUT=Path("/tmp/HeptaTorch-HalfLeaf2818-H-checkpoint-v1")
NAME="HeptaTorch_HalfLeaf2818_H_ColdSource_FreshTwelve_AllInputs_20261216"
ARCHIVE=OUT/(NAME+".tar.gz")
MANIFEST=OUT/(NAME+".manifest.json")
VERIFY=OUT/(NAME+".verification.json")
SOURCE_SHA="977ff248cee5d47d703050da923a08868077744e73f585daa9523f4545e64c7a"
NATIVE_SHA="d6d07ee5f869bf3b31a18a7f82f33857bee0bbfc52a1dcbcc8272e82d5cde2e4"
CAP=64<<20
def need(x,m):
 if not x:raise ValueError(m)
def jd(v):return (json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
def save(p,v):
 with Path(p).open("xb") as f:f.write(jd(v))
def sha(p):
 h=hashlib.sha256()
 with Path(p).open("rb") as f:
  for b in iter(lambda:f.read(1<<20),b""):h.update(b)
 return h.hexdigest()
def observation():
 return dict(memory_available_bytes=int(next(x.split()[1] for x in Path("/proc/meminfo").read_text().splitlines() if x.startswith("MemAvailable:")))*1024,
  output_disk_free_bytes=shutil.disk_usage(OUT.parent).free,archive_bytes=ARCHIVE.stat().st_size if ARCHIVE.exists() else 0,
  peak_RSS_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
def guard():
 v=observation()
 need(v["memory_available_bytes"]>=512<<20,"explicit stream-only custody memory reserve512MiB")
 need(v["output_disk_free_bytes"]>=2<<30,"custody output filesystem reserve2GiB")
 need(v["archive_bytes"]<=CAP,"bounded64MiB archive")
 return v
def xattrs(p):
 return {n:base64.b64encode(os.getxattr(p,n,follow_symlinks=False)).decode() for n in sorted(os.listxattr(p,follow_symlinks=False))}
def row(p,name):
 a=p.lstat();attrs=xattrs(p)
 kind="directory" if stat.S_ISDIR(a.st_mode) else "file" if stat.S_ISREG(a.st_mode) else "symlink" if stat.S_ISLNK(a.st_mode) else "unsupported"
 need(kind!="unsupported","no unhandled original special file")
 v=dict(path=str(p),archive_name=name,kind=kind,mode=stat.S_IMODE(a.st_mode),uid=a.st_uid,gid=a.st_gid,
  device=a.st_dev,inode=a.st_ino,nlink=a.st_nlink,mtime_ns=a.st_mtime_ns,ctime_ns=a.st_ctime_ns,xattrs=attrs)
 if kind=="file":
  need(a.st_nlink==1,"explicit unique regular-file source; hardlinks require a separate topology adapter")
  v.update(bytes=a.st_size,sha256=sha(p))
 if kind=="symlink":v["link_target"]=os.readlink(p)
 b=p.lstat()
 need((a.st_dev,a.st_ino,a.st_size,a.st_mode,a.st_uid,a.st_gid,a.st_nlink,a.st_mtime_ns,a.st_ctime_ns)==
      (b.st_dev,b.st_ino,b.st_size,b.st_mode,b.st_uid,b.st_gid,b.st_nlink,b.st_mtime_ns,b.st_ctime_ns) and xattrs(p)==attrs,"original changed during full census")
 return v
def census():
 result={}
 for label,root in ROOTS.items():
  need(root.is_dir() and not root.is_symlink(),"exact admitted original root")
  pending=[root]
  while pending:
   p=pending.pop();relative=p.relative_to(root).as_posix()
   name=label+("/"+relative if relative!="." else "")
   need(name not in result and not name.startswith("/") and ".." not in Path(name).parts,"one bounded relative archive member")
   result[name]=row(p,name)
   if result[name]["kind"]=="directory":pending.extend(sorted(p.iterdir(),reverse=True))
  guard()
 for path,pin in DECLARED_INPUTS.items():
  p=Path(path)
  record_match(p,pin)
  if any(p==r or p.is_relative_to(r) for r in ROOTS.values()):continue
  name="bound-inputs/"+p.as_posix().lstrip("/")
  need(name not in result,"one external bound input")
  result[name]=row(p,name)
 return dict(sorted(result.items()))
def open_writers():
 observations=[];denied=[]
 for proc in Path("/proc").iterdir():
  if not proc.name.isdigit():continue
  try:descriptors=list((proc/"fd").iterdir())
  except (FileNotFoundError,ProcessLookupError):continue
  except PermissionError:denied.append(int(proc.name));continue
  for fd in descriptors:
   try:
    target=os.readlink(fd)
    if target.endswith(" (deleted)"):target=target[:-10]
    if not target.startswith("/"):continue
    p=Path(target)
    if not any(p==r or p.is_relative_to(r) for r in ROOTS.values()) and str(p) not in DECLARED_INPUTS:continue
    info=(proc/"fdinfo"/fd.name).read_text()
    flags=int(next(x.split()[1] for x in info.splitlines() if x.startswith("flags:")),8)
    observations.append(dict(pid=int(proc.name),fd=int(fd.name),path=str(p),flags=flags,writable=bool(flags&os.O_ACCMODE)))
   except (FileNotFoundError,ProcessLookupError):continue
   except PermissionError:denied.append(int(proc.name))
 need(not any(x["writable"] for x in observations),"no visible writer in the three frozen source/cold roots")
 return dict(visible_descriptors=observations,unreadable_processes=sorted(set(denied)),all_process_visibility_claimed=not denied)
def record_match(path,pin):
 need(Path(path).is_file() and Path(path).stat().st_size==pin["bytes"] and sha(path)==pin["sha256"],"complete declared file "+str(path))
def build_readback(rows):
 C=ROOTS["cold-success"];n=C/"build/native";P=ROOTS["fresh-twelve"]
 record_match(C/"report.json",dict(bytes=19094,sha256="66a7026c61f71a8c96343ec2ff2e3a8e2947ca81118d8b6b481bce79aebb323c"))
 record_match(n/"build.json",dict(bytes=83004,sha256="d723cd776a3c7411d7467f0a0a68e04069c1ef4801669ddce2761d7899e250ec"))
 record_match(C/"build/build.json",dict(bytes=8279,sha256="f5818dd686ac6af2fbfae9c1b27245d05452c3bad310cf8d0fdee33ad73f5502"))
 record_match(ROOTS["source"]/"source-admission.json",dict(bytes=434612,sha256="7681b4f75c5924c361fe1ca707e56abfd0b9dea63f15e4f45ac69f83c792f62c"))
 top=json.loads((C/"report.json").read_bytes());native=json.loads((n/"build.json").read_bytes())
 need(top["status"]=="PASS_COMPLETE_COLD_BUILD_ONLY" and top["units"]==54 and top["functions"]==2818
  and top["all_complete_inputs_unchanged"] and top["native_numerical_qualification"] is False,"actual new H cold-only scope")
 need(native["status"]=="PASS_NATIVE_BUILD_ONLY" and native["functions"]==2818 and native["units_planned"]==54
  and len(native["units"])==54 and len(native["processes"])==55 and native["objects_reused"] is False
  and native["all_inputs_unchanged"] and native["runtime_qualified"] is False and native["result_executable_executed"] is False
  and native["source_sha256"]==SOURCE_SHA and native["native_sha256"]==NATIVE_SHA,"entire actual fresh54 H cold metadata")
 record_match(n/"heptatorch",dict(bytes=10674176,sha256=NATIVE_SHA))
 record_match(C/"build/aggregate.hepta",dict(bytes=9254590,sha256=SOURCE_SHA))
 need(top["before"]==top["after"] and len(top["before"])==27,"whole27 original outer producer before/after equality")
 for path,pin in DECLARED_INPUTS.items():record_match(path,pin)
 need(len({u["name"] for u in native["units"]})==54,"every distinct original compile unit")
 for unit,process in zip(native["units"],native["processes"][:-1]):
  name=unit["name"];need("/" not in name and ".." not in name and process["name"]==name,"complete original unit order")
  need(unit["compiler_exit"]==0 and unit["compiler_stderr_bytes"]==0,"original unit terminal")
  record_match(n/(name+".hepta"),dict(bytes=process["input_bytes"],sha256=unit["source_sha256"]))
  record_match(C/"build/source/units"/(name+".hepta"),dict(bytes=process["input_bytes"],sha256=unit["source_sha256"]))
  record_match(n/(name+".o"),dict(bytes=unit["object_bytes"],sha256=unit["object_sha256"]))
 for process in native["processes"]:
  need(process["started"] is True and process["exit_code"]==0 and process["stdout_EOF"] and process["stderr_EOF"]
       and process["stderr_bytes"]==0,"all55 complete original native process terminals")
  name=process["name"]
  inp=n/"link.request.bin" if name=="link" else n/(name+".hepta")
  output=n/"heptatorch" if name=="link" else n/(name+".o")
  for path,prefix in ((inp,"input"),(output,"stdout"),(n/(name+".stderr"),"stderr")):
   record_match(path,dict(bytes=process[prefix+"_bytes"],sha256=process[prefix+"_sha256"]))
 need(native["processes"][-1]["name"]=="link","complete original linker terminal")
 for root,report in ((C,top),(P,json.loads((P/"report.json").read_bytes()))):
  outer=report["process"]
  need(json.loads((root/"control/runner.json").read_bytes())==outer,"entire outer actual process receipt")
  need(outer["started"] and outer["exit_code"]==0 and outer["stdout_EOF"] and outer["stderr_EOF"] and not outer["forced_cleanup"]
   and not outer["cleanup_errors"] and not outer["running_descendants_after_cleanup"],"original outer complete terminal")
  for stream in ("stdout","stderr"):record_match(root/("control/runner."+stream),dict(bytes=outer[stream+"_bytes"],sha256=outer[stream+"_sha256"]))
 record_match(P/"report.json",dict(bytes=10858,sha256="a2f562792b38c0bbcf9eee1a9c658211d12f817c820062d3f9c408fa9746a692"))
 record_match(P/"native/report.json",dict(bytes=353008,sha256="49253f08053789d8af81082b8d5803b33fb69bdd376356785d11ff1b0ee98434"))
 actual=json.loads((P/"native/report.json").read_bytes())
 need(actual["status"]=="OBSERVED_ALL_TWELVE_LEAF_DIAGNOSTICS_WITHOUT_QUALIFICATION" and actual["cases"]==12
  and len(actual["results"])==12 and actual["total_observed_gaps"]==36 and actual["runtime_qualified"] is False
  and actual["complete_AD_owner_semantic_model"] is False and actual["full_48_case_native_gate"] is False
  and actual["all_complete_inputs_unchanged"] is True,"original12 complete diagnostics and all36 true gaps preserved")
 mapping={}
 for path,pin in DECLARED_INPUTS.items():
  names=[name for name,r in rows.items() if r["path"]==path and r["kind"]=="file" and r["bytes"]==pin["bytes"] and r["sha256"]==pin["sha256"]]
  need(len(names)==1,"exact full path to archived bound input");mapping[path]=names[0]
 return dict(source_sha256=SOURCE_SHA,native_sha256=NATIVE_SHA,functions=2818,fresh_units=54,
  complete_compile_link_processes=55,complete_declared_native_inputs=len(native["inputs"]),
  original_outer_inputs=27,all_unique_bound_inputs=len(DECLARED_INPUTS),complete_bound_input_archive_map=mapping,
  complete_original_outer_streams=True,original12_cases=12,original36_gaps=36,
  numerical_qualification=False,full_Owner_semantic_requalification=False,
  Primary_original_raw_restored=False,new_H_execution_only=True,old_outputs_deleted=False)
def ns_text(value):
 seconds,remainder=divmod(value,1000000000);return str(seconds)+"."+str(remainder).zfill(9)
def info(v):
 t=tarfile.TarInfo(v["archive_name"]);t.mode=v["mode"];t.uid=v["uid"];t.gid=v["gid"];t.uname="";t.gname=""
 t.mtime=v["mtime_ns"]//1000000000
 t.pax_headers={"mtime":ns_text(v["mtime_ns"]),"HEPTATORCH.ctime_ns":str(v["ctime_ns"]),
  "HEPTATORCH.device":str(v["device"]),"HEPTATORCH.inode":str(v["inode"]),"HEPTATORCH.nlink":str(v["nlink"]),
  "HEPTATORCH.xattrs.base64":json.dumps(v["xattrs"],sort_keys=True,separators=(",",":"))}
 if v["kind"]=="directory":t.type=tarfile.DIRTYPE
 elif v["kind"]=="symlink":t.type=tarfile.SYMTYPE;t.linkname=v["link_target"]
 else:t.type=tarfile.REGTYPE;t.size=v["bytes"]
 return t
class AuditedRead:
 def __init__(self,stream):self.stream=stream;self.h=hashlib.sha256();self.bytes=0
 def read(self,n=-1):
  raw=self.stream.read(n);self.h.update(raw);self.bytes+=len(raw);return raw
def verify(archive,manifest,output):
 expected=json.loads(Path(manifest).read_bytes());entries=expected["entries"]
 seen=[];data_bytes=0;member_records=[]
 compressed_before=dict(bytes=Path(archive).stat().st_size,sha256=sha(archive))
 with Path(archive).open("rb") as source,gzip.GzipFile(fileobj=source,mode="rb") as gz:
  audited=AuditedRead(gz)
  with tarfile.open(fileobj=audited,mode="r|") as tar:
   for member in tar:
    need(member.name not in seen,"no duplicate PAX member");seen.append(member.name)
    if member.name=="custody/manifest.json":
     need(member.isfile(),"complete embedded manifest regular file")
     raw=tar.extractfile(member).read()
     need(raw==Path(manifest).read_bytes(),"whole embedded manifest exact external bytes")
     member_records.append(dict(name=member.name,kind="embedded_manifest",bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),mode=member.mode))
     data_bytes+=len(raw);continue
    need(member.name in entries,"no extra or omitted original archive member")
    pin=entries[member.name]
    need(member.mode==pin["mode"] and member.uid==pin["uid"] and member.gid==pin["gid"]
      and int(decimal.Decimal(member.pax_headers["mtime"])*1000000000)==pin["mtime_ns"],"whole original archive mode/owner/precise mtime")
    for key in ("ctime_ns","device","inode","nlink"):need(member.pax_headers["HEPTATORCH."+key]==str(pin[key]),"complete original topology metadata")
    need(json.loads(member.pax_headers["HEPTATORCH.xattrs.base64"])==pin["xattrs"],"all original xattr names and bytes")
    if pin["kind"]=="directory":need(member.isdir(),"original directory")
    elif pin["kind"]=="symlink":need(member.issym() and member.linkname==pin["link_target"],"whole original symlink")
    else:
     need(member.isfile() and member.size==pin["bytes"],"complete original regular-file extent")
     h=hashlib.sha256();count=0
     with tar.extractfile(member) as stream:
      for block in iter(lambda:stream.read(1<<20),b""):h.update(block);count+=len(block)
     need(count==pin["bytes"] and h.hexdigest()==pin["sha256"],"every original archived byte")
     data_bytes+=count
    member_records.append(dict(name=member.name,kind=pin["kind"],bytes=pin.get("bytes"),sha256=pin.get("sha256"),mode=member.mode))
   need(not any(tar.fileobj.buf),"PAX terminal buffer contains only padding")
  while True:
   tail=audited.read(1<<20)
   if not tail:break
   need(not any(tail),"gzip/PAX complete terminal padding")
 need(set(seen)==set(entries)|{"custody/manifest.json"},"complete archive member census")
 need(compressed_before==dict(bytes=Path(archive).stat().st_size,sha256=sha(archive)),"whole compressed archive unchanged after complete CRC/EOF")
 result=dict(schema="heptatorch.half-leaf2818.complete-PAX-readback.v1",status="PASS_EVERY_MEMBER_SHA_MODE_XATTR_AND_COMPLETE_GZIP_CRC_EOF",
  archive=compressed_before,manifest=dict(bytes=Path(manifest).stat().st_size,sha256=sha(manifest)),
  complete_members=len(seen),complete_regular_files=sum(r["kind"] in ("file","embedded_manifest") for r in member_records),
  complete_member_data_bytes=data_bytes,uncompressed_tar_bytes=audited.bytes,uncompressed_tar_sha256=audited.h.hexdigest(),
  every_member=member_records,source_or_native_executed=False,old_numerical_claims_changed=False)
 save(output,result);return result
def pack():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated pure custody")
 need(not OUT.exists(),"fresh custody output");OUT.mkdir()
 started=time.monotonic()
 try:
  initial=guard();writers_before=open_writers()
  before=census();need(all(any(v["path"]==str(root) and v["kind"]=="directory" for v in before.values()) for root in ROOTS.values()),"all three whole new H roots included")
  build=build_readback(before)
  producer=Path(__file__).resolve();all_entries=dict(before);all_entries["custody/pack.py"]=row(producer,"custody/pack.py")
  manifest=dict(schema="heptatorch.half-leaf2818.source-cold-checkpoint.v1",roots={k:str(v) for k,v in ROOTS.items()},
   original_files=sum(v["kind"]=="file" for v in before.values()),original_directories=sum(v["kind"]=="directory" for v in before.values()),
   original_file_bytes=sum(v.get("bytes",0) for v in before.values()),custody_additional_members=1,embedded_manifest_members=1,
   custody_resource_profile=dict(schema="heptatorch.streaming-custody-only.v2",address_space_max_bytes=128<<20,memory_reserve_bytes=512<<20,output_disk_reserve_bytes=2<<30,archive_cap_bytes=64<<20,read_block_max_bytes=1<<20,original_native_Torch_resource_profiles_unchanged=True),
   entries=all_entries,complete_actual_cold_readback=build,initial_resources=initial,visible_writers_before=writers_before,
   original_Primary_raw_lost=True,original_Primary_loss_record_git="425b7c7c6429729ffdd6396c9747eb2d01674b16",
   source_of_known_new_H_reports="337e7bc25417da02a7430210b08471d41cb6e81c",
   all_original_three_H_roots_and_bound_inputs_included=True,
   full_ancestor_machine_or_reference_environment_archived=False,new_native_or_Torch_execution=False)
  save(MANIFEST,manifest)
  with ARCHIVE.open("xb") as dst,gzip.GzipFile(filename="",mode="wb",fileobj=dst,mtime=0,compresslevel=6) as gz,tarfile.open(fileobj=gz,mode="w|",format=tarfile.PAX_FORMAT) as tar:
   for name,pin in all_entries.items():
    guard()
    if pin["kind"]=="file":
     with Path(pin["path"]).open("rb") as f:tar.addfile(info(pin),f)
    else:tar.addfile(info(pin))
   raw=MANIFEST.read_bytes();entry=tarfile.TarInfo("custody/manifest.json");entry.size=len(raw);entry.mode=0o644;entry.mtime=0;tar.addfile(entry,io.BytesIO(raw))
  guard();verification=verify(ARCHIVE,MANIFEST,VERIFY)
  after=census();need(after==before,"every original byte/mode/namespace/xattr and physical identity unchanged")
  need(row(producer,"custody/pack.py")==all_entries["custody/pack.py"],"complete custody producer unchanged")
  writers_after=open_writers();final=guard()
  receipt=dict(schema="heptatorch.half-leaf2818.complete-source-cold-custody.v1",
   status="PASS_COMPLETE_THREE_ORIGINAL_TREES_PAX_POSTCHECK_ONLY_LIBRARY_PENDING",
   archive=dict(path=str(ARCHIVE),bytes=ARCHIVE.stat().st_size,sha256=sha(ARCHIVE)),
   manifest=dict(path=str(MANIFEST),bytes=MANIFEST.stat().st_size,sha256=sha(MANIFEST)),
   verification=dict(path=str(VERIFY),bytes=VERIFY.stat().st_size,sha256=sha(VERIFY)),
   original_files=manifest["original_files"],original_members=len(before),archive_members=verification["complete_members"],
   original_file_bytes=manifest["original_file_bytes"],entire_original_post_census_equal=True,
   complete_cold_readback=build,visible_writers_after=writers_after,initial_resources=initial,final_resources=final,
   elapsed_seconds=time.monotonic()-started,Library_success=False,source_or_native_executed=False,old_roots_deleted=False)
  save(OUT/"report.json",receipt);print(json.dumps(receipt,sort_keys=True),flush=True)
 except BaseException:
  save(OUT/"failure.json",dict(status="FAIL_CUSTODY_ATTEMPT_RETAINED",traceback=traceback.format_exc(),observation=observation(),old_roots_deleted=False));raise
if __name__=="__main__":
 resource.setrlimit(resource.RLIMIT_AS,(128<<20,128<<20))
 if len(sys.argv)==1:pack()
 else:
  need(len(sys.argv)==5 and sys.argv[1]=="verify","verify ARCHIVE MANIFEST REPORT")
  value=verify(Path(sys.argv[2]),Path(sys.argv[3]),Path(sys.argv[4]));print(json.dumps(dict(status=value["status"],members=value["complete_members"])),flush=True)
