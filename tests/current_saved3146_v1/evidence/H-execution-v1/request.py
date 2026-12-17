#!/usr/bin/env python3
"""Complete original105 current3146 pair observation, native and replay."""
import hashlib,json,os,stat,subprocess,sys,time,traceback,urllib.request
from pathlib import Path
D=Path("/tmp/HeptaTorch-common2764-root-20261216/HeptaTorch")
G=Path("/tmp/HeptaTorch-current3146-saved105-v1")
Z=Path("/tmp/HeptaTorch-current-f64-zero3146-paired-H-v1")
C=Path("/tmp/HeptaTorch-current-saved3125-paired-H-v1")
FIXED_REF="8ae0697a936d2d9ec05dfcfdcd25b721b24f70b8"
FILES={
  "tests/common2019_original35_v1/source-contract.json": {
    "bytes": 23557,
    "sha256": "1ea5a01c8b3f4994b53d1a4db3a9c7a6aeb6915ee92d063421460a7c8b7aa063"
  },
  "tests/common2699_f64_factory_successor_v1/engine.py": {
    "bytes": 9561,
    "sha256": "347eeb1b6388f0e95c0083202fdd7bfdd814a1ad4f486e5dd45994ea9ca20adc"
  },
  "tests/common2699_f64_factory_successor_v1/model.py": {
    "bytes": 11341,
    "sha256": "d79fd3fe4fea78da37b314f3176a24ae3616f355f503f7c39e8c42bbc6dd076f"
  },
  "tests/common2699_f64_factory_successor_v1/source-lock.json": {
    "bytes": 6780,
    "sha256": "fd0766e164a310f9b7873c3152388d2a1342476edb817d11115dd11dfe56cd18"
  },
  "tests/common2699_f64_factory_successor_v1/transport.py": {
    "bytes": 2868,
    "sha256": "d1eb6550440e610fac48db70843d7d59ede9c601ed6c82bd828c152a78622d44"
  },
  "tests/common2711_f64_seed_version_probe_v1/reference.py": {
    "bytes": 5962,
    "sha256": "948abede8a38607d6df27dda4d9919ef29d7c6675aa6090b69f4c3f1052ce962"
  },
  "tests/common2778_f64_clone_v1/adapter.py": {
    "bytes": 10484,
    "sha256": "34bbe8b80e085aa2e4eed0290fdada927740104e7872dee7100ec353a7617d10"
  },
  "tests/common2778_f64_clone_v1/chain.py": {
    "bytes": 284,
    "sha256": "3eb966b3cc3f901bef2f5d79b01eabffffee71139ea0e00c5aa9845b81e5bbdb"
  },
  "tests/common2778_f64_clone_v1/single.py": {
    "bytes": 283,
    "sha256": "a42ff656bfca77b8acc1e432246ed95da2c55654d502ad1b0fb2caea59c7aafc"
  },
  "tests/common2778_f64_clone_v1/source-lock.json": {
    "bytes": 10374,
    "sha256": "a0ac4cfbc6475ebab0c937ef5d2a2884abd32966cbab673a6a853cc556d03b31"
  },
  "tests/common2778_native_v1/binding.py": {
    "bytes": 19295,
    "sha256": "a4f3f14ffe03ec6bd747e00f57510cbedf47f5d73e99b9aa92e952efca873866"
  },
  "tests/common2778_native_v1/execution-lock.json": {
    "bytes": 935,
    "sha256": "c240af75803bac0804b6833270410e3ade6adda02052b09aad9906866ac8752b"
  },
  "tests/common2778_native_v1/observe.py": {
    "bytes": 2033,
    "sha256": "602a3669e82eae74d58a4b1239ca28be3989caf681ac4f278ea3343251035abf"
  },
  "tests/common2778_native_v1/source-lock.json": {
    "bytes": 65952,
    "sha256": "2fe8f6c490c9ea75870e9ddcff4f2c492858e0270a90ccccabc31cfc40e2add3"
  },
  "tests/common2805_native_v1/binding.py": {
    "bytes": 17754,
    "sha256": "8a4c0457ca9053934288a8d9eed8fe582357bb27fa2b959e4bef718a56eeb5c3"
  },
  "tests/common2805_native_v1/build-profiles.json": {
    "bytes": 4171,
    "sha256": "b7f8ec4de8af6a6792b88b9ba2df2461bb0a0eb6a1e9b413fe03b1bc3ea72ead"
  },
  "tests/common2805_native_v1/observe_build.py": {
    "bytes": 1566,
    "sha256": "4ad3f0ee0b67036d1348affbd335e208eae7262674f5a00f63d3c0dc8af825a1"
  },
  "tests/common2805_native_v1/source-lock.json": {
    "bytes": 1429,
    "sha256": "ed3f2094ed8711f091a04fb893e7d213914a27251bc56eb5870cf57b76e29899"
  },
  "tests/common2805_native_v1/source_preflight.py": {
    "bytes": 4858,
    "sha256": "6adad09dc151678f59101e5c2bd5b0b1ac885b53d0a67b949788cacbaa2d635a"
  },
  "tests/current_f64_clone3143_v1/binding.py": {
    "bytes": 3083,
    "sha256": "e34458cb85e2a300b702f6779f341e31d096f5c4b63f333af0e8ba18e3896b39"
  },
  "tests/current_f64_clone3143_v1/derive.py": {
    "bytes": 774,
    "sha256": "3301631596ba63ee6bf156fc26345a685abde8db361bbe404f16ef60908554a6"
  },
  "tests/current_f64_clone3143_v1/execution-lock.json": {
    "bytes": 318,
    "sha256": "25b171ed04fa39687ac33b7fbce8c0e73e3b3b764b214197ef143522a4215e3e"
  },
  "tests/current_f64_clone3143_v1/observe_build.py": {
    "bytes": 1192,
    "sha256": "321846a313fd12215c05c3b5f428d5468b9e2bbd780378a5f992d2af6396a927"
  },
  "tests/current_f64_clone3143_v1/paired_readback.py": {
    "bytes": 3506,
    "sha256": "a8eb1df8264f7e87b838117055ba77074a53f2a92be7463615f80e99754fa1b4"
  },
  "tests/current_f64_clone3143_v1/source-lock.json": {
    "bytes": 27294,
    "sha256": "4482390df18e93bab54f4df4a1813915f8d0f6520b45ddeba0338c61d5e7489b"
  },
  "tests/current_runtime_process.py": {
    "bytes": 9586,
    "sha256": "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
  },
  "tests/current_saved3125_ad48_v1/binding_patch.py": {
    "bytes": 14449,
    "sha256": "e7e080244a21165c9cf069f666374c69acfeefe752ef8f343a296d34a4778d20"
  },
  "tests/differentiable_view_native_review/owner_client.py": {
    "bytes": 9780,
    "sha256": "dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b"
  },
  "tests/differentiable_view_native_review/protocol.py": {
    "bytes": 4215,
    "sha256": "7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9"
  },
  "tests/f64_clone_autograd_smoke_v1/binding.py": {
    "bytes": 7323,
    "sha256": "b1db8fec245232e136c06ba4e580bfcd383e4685c384412eb318489f80d79d9b"
  },
  "tests/f64_clone_autograd_smoke_v1/cases.py": {
    "bytes": 955,
    "sha256": "fcc59b1be96c766803e92f07e6a5feb0b5f71da09de3a0d4de5aa4a12ef6fdbe"
  },
  "tests/f64_clone_autograd_smoke_v1/collect_reference.py": {
    "bytes": 750,
    "sha256": "b0872fbe5415e0b3ec94d7ce129c03115717090f3ef4cb4f849754d7fce13ed8"
  },
  "tests/f64_clone_autograd_smoke_v1/engine.py": {
    "bytes": 6660,
    "sha256": "feb77a435103a2692af0d81666d490319bc49c44e9842a2e541f42c260433a57"
  },
  "tests/f64_clone_autograd_smoke_v1/inputs-lock.json": {
    "bytes": 998,
    "sha256": "71d259c721f5902842233440521e4b31cb85852573b5fbba059ff24fab201802"
  },
  "tests/f64_clone_autograd_smoke_v1/model.py": {
    "bytes": 11002,
    "sha256": "e82f6894c4cafe61982f41f205fd256e96777ecceeadc910f6c9ed004e500b79"
  },
  "tests/f64_clone_autograd_smoke_v1/reader.py": {
    "bytes": 6544,
    "sha256": "436a047bf32fe716b37733e25fc5c3e745d79ae1f7b8f805c04669d22ce99d08"
  },
  "tests/f64_clone_autograd_smoke_v1/reference.py": {
    "bytes": 3337,
    "sha256": "0bbfe3db575c9679597cc791039207da010435c7c52a2f6e4b106792f49d5b64"
  },
  "tests/f64_clone_autograd_smoke_v1/run.py": {
    "bytes": 6530,
    "sha256": "0ff7820f230d4141099690a94a90418e4aa156b451c141bff19c70335852af73"
  },
  "tests/f64_clone_chain_single_v1/adapter.py": {
    "bytes": 3738,
    "sha256": "8ee0a2c40e110a796dd0bd6e3c8a778a6e5f6ceec575454943a702878482ed03"
  },
  "tests/f64_clone_chain_single_v1/run.py": {
    "bytes": 294,
    "sha256": "500e591763bfb9b0cea184dbfb0f742305cb3ede8ffdbcd833dcc2083dd5d176"
  },
  "tests/f64_clone_chain_single_v1/source-lock.json": {
    "bytes": 8454,
    "sha256": "ec15f37c68f2c9f1c92e04b10509841aba846e4b9126767d3a15a3ae470b930b"
  },
  "tests/f64_clone_chain_v1/binding.py": {
    "bytes": 3630,
    "sha256": "fbdce48e36ac408c7a728f77ac9b3e810bb84931ee78c6945c16924ad0e47e62"
  },
  "tests/f64_clone_chain_v1/cases.py": {
    "bytes": 1231,
    "sha256": "a4fd577543af37ca7d595e2e0534ba0a4899784b5b3a27f61a1e37620975720d"
  },
  "tests/f64_clone_chain_v1/collect_reference.py": {
    "bytes": 750,
    "sha256": "b0872fbe5415e0b3ec94d7ce129c03115717090f3ef4cb4f849754d7fce13ed8"
  },
  "tests/f64_clone_chain_v1/engine.py": {
    "bytes": 9044,
    "sha256": "c87ebef0117149a9c0517ec029e3a136e6e60a2c4e703716e722e2947bb435b6"
  },
  "tests/f64_clone_chain_v1/execution-lock.json": {
    "bytes": 696,
    "sha256": "b27868295b9e15a6da01816aec7bfcdf0bea12fb783372711d06d201b0a3f693"
  },
  "tests/f64_clone_chain_v1/inputs-lock.json": {
    "bytes": 2089,
    "sha256": "3ff0dbe19d0d955e69bbd74e85601d7add6edc4f1d804ae39543935508565fd8"
  },
  "tests/f64_clone_chain_v1/model.py": {
    "bytes": 11002,
    "sha256": "e82f6894c4cafe61982f41f205fd256e96777ecceeadc910f6c9ed004e500b79"
  },
  "tests/f64_clone_chain_v1/reader.py": {
    "bytes": 7762,
    "sha256": "c2e214095874a3e54cc722ddad293977d52584ed121107c32ccf09efc03ecbc4"
  },
  "tests/f64_clone_chain_v1/reference.py": {
    "bytes": 6459,
    "sha256": "82d8b425e0f81c2a428916a644d08288233d1b65fe1b477fee93eb98cfebf685"
  },
  "tests/f64_clone_chain_v1/run.py": {
    "bytes": 2767,
    "sha256": "120fd3e913c6a0031f7565d187f92cf7fe05b19ddeebd75279da0abc10a1c4ec"
  },
  "tests/f64_clone_chain_v1/supervise.py": {
    "bytes": 6062,
    "sha256": "3ac9f5107516e6c2baa4952c55a061e94efcc7ce55d06ad7e6e666f64e273a93"
  },
  "tests/f64_inplace_ad_saved_v1/binding.py": {
    "bytes": 2964,
    "sha256": "8ce0c3eaec69aeabd579d024e4ffe31fe30c8bec6212854a9d81afc5be8c4faa"
  },
  "tests/f64_inplace_ad_saved_v1/cases.py": {
    "bytes": 75043,
    "sha256": "3ff380692e82b3f7fd5b750b74d4b0b1bcdf899a8e5790fec6df52d52c770dc9"
  },
  "tests/f64_inplace_ad_saved_v1/collect_reference.py": {
    "bytes": 750,
    "sha256": "b0872fbe5415e0b3ec94d7ce129c03115717090f3ef4cb4f849754d7fce13ed8"
  },
  "tests/f64_inplace_ad_saved_v1/engine.py": {
    "bytes": 9269,
    "sha256": "8b6cd9292b82ffc9f819fb9e60c66ecad381ff5369838d7a8c4f6d4984ad4390"
  },
  "tests/f64_inplace_ad_saved_v1/gate-lock.json": {
    "bytes": 2313,
    "sha256": "48e343c6c163c6f7129de1a94f92f35673caf8a241fbb4cd549bd1b108fe0abc"
  },
  "tests/f64_inplace_ad_saved_v1/gate_stage.py": {
    "bytes": 4479,
    "sha256": "ebdb1166311b07497281e162f970d5e9c7483ed0b003c5f17adb82395751a9c4"
  },
  "tests/f64_inplace_ad_saved_v1/inputs-lock.json": {
    "bytes": 2161,
    "sha256": "3e09c27ea5c7b67a11b5f885b49fe5b0583010ffb169191c83b8c84d9622826a"
  },
  "tests/f64_inplace_ad_saved_v1/model.py": {
    "bytes": 10843,
    "sha256": "ca746215f57d97123967f52c61a9ebbfd1cf0e5bc147cbc48e64a0b2fc67da76"
  },
  "tests/f64_inplace_ad_saved_v1/reader.py": {
    "bytes": 13448,
    "sha256": "5111ca4712d77a619fe594022ec420f7de78334cf9c2d1d895c16d98be6440fb"
  },
  "tests/f64_inplace_ad_saved_v1/reference.py": {
    "bytes": 11029,
    "sha256": "7abb052af8d20678919fa65466bd9bcc7e198c83ace97aa9c44991391f4bf1bd"
  },
  "tests/f64_inplace_ad_saved_v1/reference_preflight.py": {
    "bytes": 3444,
    "sha256": "aa61a8aa22b667c5ce45a3e0a1fe17e4d6a50da50f71d0ca3eb298f02518ac72"
  },
  "tests/f64_inplace_ad_saved_v1/reference_stage.py": {
    "bytes": 8114,
    "sha256": "e259ea4e78e6a6e934945d38c43d35e2fb0c9198b505f35cfa614d651fc694e7"
  },
  "tests/f64_inplace_ad_saved_v1/run.py": {
    "bytes": 5243,
    "sha256": "33d2eba36e0d5d2b3553dd7f2d6c470c08474ddc62d4587b6636131db986ef7b"
  },
  "tests/f64_inplace_ad_saved_v2/adapter.py": {
    "bytes": 4860,
    "sha256": "2ec43bbc0a4c6d53aa62353b42ec6b1bfec5c77f4fd32d6e1115048acbb85f91"
  },
  "tests/f64_inplace_ad_saved_v2/check.py": {
    "bytes": 5875,
    "sha256": "b10cd4b6ddfc1ec322e138a18cdf0bd6cf20a4243e0b6537e05479211de68e6e"
  },
  "tests/f64_inplace_ad_saved_v2/gate_stage.py": {
    "bytes": 270,
    "sha256": "aa20b347b7a60c24bf8c30a1acf18a78146b71c305bdaa23690b43b3d7cfe452"
  },
  "tests/f64_inplace_ad_saved_v2/run.py": {
    "bytes": 294,
    "sha256": "8a91363e7faa5d9fe50fa39315db8c413dc96b7866f8b70561d41726a886679d"
  },
  "tests/f64_inplace_ad_saved_v2/source-lock.json": {
    "bytes": 2434,
    "sha256": "7ffe5875d1eb09d58be100317f361224b7cbec628ab4f335d02b25fef636954a"
  },
  "tests/f64_inplace_ad_saved_v3/adapter.py": {
    "bytes": 4635,
    "sha256": "1c06df2f598609d919303be651573c7f9561610fd4f1c0bb35fa24d2254df46f"
  },
  "tests/f64_inplace_ad_saved_v3/check.py": {
    "bytes": 5875,
    "sha256": "b10cd4b6ddfc1ec322e138a18cdf0bd6cf20a4243e0b6537e05479211de68e6e"
  },
  "tests/f64_inplace_ad_saved_v3/gate_stage.py": {
    "bytes": 270,
    "sha256": "aa20b347b7a60c24bf8c30a1acf18a78146b71c305bdaa23690b43b3d7cfe452"
  },
  "tests/f64_inplace_ad_saved_v3/run.py": {
    "bytes": 294,
    "sha256": "8a91363e7faa5d9fe50fa39315db8c413dc96b7866f8b70561d41726a886679d"
  },
  "tests/f64_inplace_ad_saved_v3/source-lock.json": {
    "bytes": 4181,
    "sha256": "b29c90d069804f6a7818c44bad085a1fd1ff2202713c0cb81734ddb61c17a1d6"
  },
  "tests/f64_inplace_ad_saved_v4/adapter.py": {
    "bytes": 3957,
    "sha256": "2e7c913fe670d66dbf7c2dfe170b72f8c064f045de4c92ddcab98c13c4303a79"
  },
  "tests/f64_inplace_ad_saved_v4/gate_stage.py": {
    "bytes": 267,
    "sha256": "9f08a79e6512c2dc44b040fb3703f7c9a6f846bf88faf31df0044b348f415bcf"
  },
  "tests/f64_inplace_ad_saved_v4/lifetime.py": {
    "bytes": 9554,
    "sha256": "31157a076fb3605640703a466adcebb8ef90491e39a5d7e438e490160552b1bb"
  },
  "tests/f64_inplace_ad_saved_v4/run.py": {
    "bytes": 285,
    "sha256": "068a0245d36ca9e6be966f5f36d8277a0aa88c10b8dbd8d3b7860f3205df4567"
  },
  "tests/f64_inplace_ad_saved_v4/source-lock.json": {
    "bytes": 2896,
    "sha256": "dd117b86238d366ca9a7f50b9d58bc2c0383e285c18598b2c979c3b3755b2e0a"
  },
  "tests/f64_inplace_ad_saved_v5/adapter.py": {
    "bytes": 4466,
    "sha256": "b61f9958f01108153711776482539f22741f8fd8753d025f94d9e08614db5e3a"
  },
  "tests/f64_inplace_ad_saved_v5/check.py": {
    "bytes": 2494,
    "sha256": "e5498afa68892510c522cc2041b29f40024b189d0f570e4eeeae06982d2042b4"
  },
  "tests/f64_inplace_ad_saved_v5/gate_stage.py": {
    "bytes": 180,
    "sha256": "51af1b24d55de447244aee67e9a23d0aef332a4f11b3fd4f13c9915bd5a1d5c2"
  },
  "tests/f64_inplace_ad_saved_v5/run.py": {
    "bytes": 196,
    "sha256": "5946cf664008bb2394d5ab5bc5993fe745b12b3bbace98d43ac3a61a8d204784"
  },
  "tests/f64_inplace_ad_saved_v5/source-lock.json": {
    "bytes": 4369,
    "sha256": "b9d96e41ab74ac7fa65425b2c71e65844c7f8802c67da775fdef43dc0d735065"
  },
  "tests/half_logical/__init__.py": {
    "bytes": 83,
    "sha256": "4c5fbdf0c7f8da54986ba8c0aef475abc92284941bcf215c0545a3528dc8b8fb"
  },
  "tests/half_logical/native.py": {
    "bytes": 29406,
    "sha256": "9c2cd19a5bb04eaa037f5905a52bce2dcc31042101f72d07e71205745160a14f"
  },
  "tests/half_logical/reference.py": {
    "bytes": 10182,
    "sha256": "5bb6a3804717968dba37f3174809a7c1eee5b225f0a3085b44fcec7656155528"
  },
  "tests/numeric_predicates/__init__.py": {
    "bytes": 84,
    "sha256": "7d9b42b2f3b86a533773fdb030f2cb539632f68ffdb22874a5071d0a4cc1b64f"
  },
  "tests/numeric_predicates/cases.py": {
    "bytes": 5237,
    "sha256": "e69bebed091db88ef81eda2ea2052af6b2d88c74840909ee27e2cbdf6a9ec694"
  },
  "tests/numeric_predicates/native.py": {
    "bytes": 12082,
    "sha256": "c0e9d1ba6f0dac5499f091333611a5bea0fb6f4a25e74faa39f35486fd404d2d"
  },
  "tests/rankn_float_unary_v1/reference.py": {
    "bytes": 10635,
    "sha256": "db6498310fad9bb61468efd279a4c25829934007dfd468eb7cadb6945daf97ce"
  },
  "tests/rankn_float_unary_v1/reference_identity.py": {
    "bytes": 5172,
    "sha256": "cfcbc286fa7b06c5e0131d7c59422924bb7faa8412a47e845b9b6021108e71c4"
  },
  "tests/rankn_minmax_v1/reference.py": {
    "bytes": 9248,
    "sha256": "39c9c306ed9ff2261e51bd9083599bfba9f33ff41bde9d58f69164ed44f65439"
  },
  "tests/unified3131_sgd_saved_v1/binding.py": {
    "bytes": 7455,
    "sha256": "d0008066df4fcec5a77017340b0b58456f2b565aa78becc2120c919838dc35a0"
  },
  "tests/unified3131_sgd_saved_v1/derive.py": {
    "bytes": 774,
    "sha256": "3301631596ba63ee6bf156fc26345a685abde8db361bbe404f16ef60908554a6"
  },
  "tests/unified3131_sgd_saved_v1/execution-lock.json": {
    "bytes": 359,
    "sha256": "016af3f7e7ba852ac993470c34bcef7f3198b31fdc8fc4b827d69756bb9bc923"
  },
  "tests/unified3131_sgd_saved_v1/observe_build.py": {
    "bytes": 2893,
    "sha256": "329ce69a3c97c547c1fd9a152b3ed10400d423d87643be651cf1471a571ce622"
  },
  "tests/unified3131_sgd_saved_v1/paired_readback.py": {
    "bytes": 6827,
    "sha256": "841578c2d9737ce4074a82cf849b1ac33e973577ee78693dd453a836c507507d"
  },
  "tests/unified3131_sgd_saved_v1/source-lock.json": {
    "bytes": 12288,
    "sha256": "c1c91ef5a7e6f3a2bd706c4df76162274f1d1993e45ab25b4b12bf1ce3ad0fb0"
  },
  "tests/unified_retained_unary_coexistence_v1/collect_reference.py": {
    "bytes": 2563,
    "sha256": "65b7936231464bc1027aeebba36e51db9421fc69c2bade53a21a8aaf3380435e"
  },
  "tools/ci/common2699_original_groups_v1/resource.py": {
    "bytes": 7709,
    "sha256": "20b20146ed9bd14c3ebf2f82fe5dd0ac8ecfaa80d8bd3c21994a4ab673a71aa3"
  },
  "tools/current_runtime/f64_autograd_retained_v1/compose.py": {
    "bytes": 11897,
    "sha256": "814686a474b4b3935a8563e08023e1ebbbc840117657afb972db7f5b06b4779c"
  },
  "tools/current_runtime/f64_autograd_retained_v1/source-checker.py": {
    "bytes": 9493,
    "sha256": "9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7"
  },
  "tools/current_runtime/f64_clone_autograd_v1/compose.py": {
    "bytes": 12496,
    "sha256": "6e6d74e2c9ea6191e0d9f26064ade92c9f5d1e5ea422a2e0c94adb9f3f049801"
  },
  "tools/current_runtime/f64_clone_autograd_v1/emission.json": {
    "bytes": 3824,
    "sha256": "0f222bc0fb433a5f7f3915c40b7765faf8e678999b186dd36ce1c943eae46cbc"
  },
  "tools/current_runtime/f64_clone_autograd_v1/emit.py": {
    "bytes": 22835,
    "sha256": "8c8c5c643fea2120722ed6e06ab55ca8b9b7718db4d689be30eb5bb404753f83"
  },
  "tools/current_runtime/f64_clone_autograd_v1/kernels.hepta": {
    "bytes": 71371,
    "sha256": "533fa96fa1043785e6a37d0746e43cdbbf4ba0675e406cb858016adae28526fe"
  },
  "tools/current_runtime/f64_clone_autograd_v1/source-lock.json": {
    "bytes": 53471,
    "sha256": "95ea7e9de86b2ca41981d6b18e30b4b4d259e6a99bba92d3b2aedecef3decc9b"
  },
  "tools/current_runtime/f64_clone_chain_v1/compose.py": {
    "bytes": 13834,
    "sha256": "006934b87df96affb109ef3585eab879e8d4ed4cdf441a0a6d73a8a3e6aba949"
  },
  "tools/current_runtime/f64_clone_chain_v1/emission.json": {
    "bytes": 4628,
    "sha256": "98b637d3950e01450e30e1f6e9c68ecce0fd769a1251271f1f5b0986629dabdd"
  },
  "tools/current_runtime/f64_clone_chain_v1/emit.py": {
    "bytes": 12588,
    "sha256": "4b65caa5d387ab6af0aabcb8318b7e51d259e05752e7f8b702b59b134bbdd02e"
  },
  "tools/current_runtime/f64_clone_chain_v1/kernels.hepta": {
    "bytes": 53133,
    "sha256": "77782ae8995e35bfdefd036dcd3f769355e779f697d0d0fbfbf5e6684bf61136"
  },
  "tools/current_runtime/f64_clone_chain_v1/source-lock.json": {
    "bytes": 52035,
    "sha256": "5deda4d84c74ad5af9ffb2e6281e1b8dafeae0248c46fd583df73f5337df2268"
  },
  "tools/current_runtime/f64_unary_autograd_v1/emit.py": {
    "bytes": 37691,
    "sha256": "67ac190c307b1cd251f3739571d533bfbe50aac197fd1066718297449f8e1aa1"
  },
  "tools/current_runtime/rankn_readonly_validation_v1/compose.py": {
    "bytes": 7186,
    "sha256": "9a14f24faa5c6f5a94302cfa7d997d071a5baf8e3c79e4165751c8608868d073"
  },
  "tools/current_runtime/unified_isfinite_logical_not_v1/routes_original.py": {
    "bytes": 8062,
    "sha256": "3f20cad1c9c0f25241ffafeb3920d29443cc2cf13efd9745e9f33be27fcdba12"
  },
  "tests/current_saved3146_v1/derive.py": {
    "bytes": 774,
    "sha256": "3301631596ba63ee6bf156fc26345a685abde8db361bbe404f16ef60908554a6"
  },
  "tests/current_saved3146_v1/binding.py": {
    "bytes": 1178,
    "sha256": "3f9762238516c2e236c015a440630b13d8f333e5df365f13dccd5fccbc8e08b5"
  },
  "tests/current_saved3146_v1/paired_readback.py": {
    "bytes": 1314,
    "sha256": "1b1ec756d32b7d5137cc15f0cccbf12b83bddbc4d28ca44d30d5945134b938c3"
  },
  "tests/current_saved3146_v1/observe_build.py": {
    "bytes": 1139,
    "sha256": "8fc07fdf54e799231696225f8fdd76a7bee77c94761527382a2a19576ff75f71"
  },
  "tests/current_saved3146_v1/adapter.py": {
    "bytes": 1057,
    "sha256": "2f0a94b6c2abf69869902106eb4d6b55787bf21dd6a995ca1971c766d56b3c81"
  },
  "tests/current_saved3146_v1/run.py": {
    "bytes": 196,
    "sha256": "5946cf664008bb2394d5ab5bc5993fe745b12b3bbace98d43ac3a61a8d204784"
  },
  "tests/current_saved3146_v1/gate_stage.py": {
    "bytes": 180,
    "sha256": "51af1b24d55de447244aee67e9a23d0aef332a4f11b3fd4f13c9915bd5a1d5c2"
  },
  "tests/current_saved3146_v1/check.py": {
    "bytes": 813,
    "sha256": "b5965ca80a5bfc8b14be9ea10cf9fbe9c814210183376cd9054aa3e855dece0a"
  },
  "tests/current_saved3146_v1/source-lock.json": {
    "bytes": 43956,
    "sha256": "ef0c1c231fcaad985e2d1d07e6d3a27270f0ab616fbba285d6a9883538ab2c89"
  },
  "tests/current_saved3146_v1/execution-lock.json": {
    "bytes": 312,
    "sha256": "48d3e9ba1832346c5934f6bb6bc511faf7b268bec37592614ebf5f5455d25541"
  },
  "tests/current_saved3146_v1/derivations.json": {
    "bytes": 24806,
    "sha256": "0f37e605f31954059fa2aa0f2f2393808b509623b009c97f5b8358d320f46742"
  }
}
def need(ok,message):
 if not ok:raise ValueError(message)
def identity(path):
 p=Path(path);a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),"ordinary physical file "+str(p))
 h=hashlib.sha256();n=0
 with p.open("rb") as f:
  for b in iter(lambda:f.read(1<<20),b""):h.update(b);n+=len(b)
 z=p.lstat();need(all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns")) and n==a.st_size,"stable complete bytes")
 return dict(bytes=n,sha256=h.hexdigest())
def save(path,value):
 path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("x") as f:f.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")
def rawsave(path,raw):
 fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
 with os.fdopen(fd,"wb") as f:f.write(raw)
def stage(label,argv,timeout):
 output=G/"processes"/label;output.mkdir(parents=True,exist_ok=False)
 save(output/"argv.json",argv);start=time.monotonic()
 with (output/"stdout").open("xb") as stdout,(output/"stderr").open("xb") as stderr:
  r=subprocess.run(argv,cwd=D,stdout=stdout,stderr=stderr,timeout=timeout,check=False)
 record=dict(label=label,argv=argv,cwd=str(D),exit_code=r.returncode,elapsed_seconds=time.monotonic()-start,
 stdout=identity(output/"stdout"),stderr=identity(output/"stderr"),stdout_EOF=True,stderr_EOF=True,process_has_terminated=True)
 save(output/"process.json",record)
 print(json.dumps(dict(stage=label,exit_code=r.returncode,elapsed_seconds=record["elapsed_seconds"])),flush=True)
 need(r.returncode==0 and (output/"stderr").read_bytes()==b"","whole original "+label+" process")
 return record
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"original Python flags")
 G.mkdir(parents=False,exist_ok=False);start=time.monotonic();records=[]
 own=identity(__file__);save(G/"controller.json",dict(path=str(Path(__file__).resolve()),identity=own,argv=sys.argv))
 try:
  restored=[]
  for relative,expected in FILES.items():
   path=D/relative
   if path.exists():
    need(identity(path)==expected,"existing fixed source "+relative);created=False
   else:
    url="https://raw.githubusercontent.com/TrillionniumFoundation/HeptaTorch/"+FIXED_REF+"/"+relative
    with urllib.request.urlopen(url,timeout=60) as response:
     need(response.status==200,"fixed Git source status");data=response.read(expected["bytes"]+1)
    need(dict(bytes=len(data),sha256=hashlib.sha256(data).hexdigest())==expected,"entire declared source "+relative)
    path.parent.mkdir(parents=True,exist_ok=True);rawsave(path,data);created=True
    need(identity(path)==expected,"whole create-only source readback")
   restored.append(dict(path=str(path),identity=expected,created=created))
  save(G/"complete-source-restoration.json",dict(files=restored,fixed_ref=FIXED_REF,original_sources_unchanged=True))
  H=D/"tests/current_saved3146_v1"
  records.append(stage("source-preflight",[sys.executable,"-I","-S","-B",str(H/"check.py"),"--output",str(G/"source-preflight")],300))
  need(identity(Z/"paired-cold/build/report.json")==dict(bytes=135997,sha256="728b99dc0c6ef090e8baf9165a509f4edb4fa849f1b9cd01ea787e130269cc4b"),"actual fixed paired report")
  need(identity(Z/"paired-cold/build/composed/aggregate.hepta")==dict(bytes=10296955,sha256="f0b408a350fcf899dcc474a2efed52e7d9ea14a8da0a68d79b59b05d2ecb7824"),"actual3146 source")
  need(identity(Z/"paired-cold/build/native-first/heptatorch")==dict(bytes=11776000,sha256="f20161a9cc2501f74c42b257970377f7a9db5d4d71b5d32d99ef9db7235e0704"),"actual3146 ELF")
  args={
   "binary":Z/"paired-cold/build/native-first/heptatorch","build-report":Z/"paired-cold/build/native-first/build.json",
   "parent-source":Path("/tmp/HeptaTorch-current-f64-clone3143-paired-H-v1/paired-cold/build/composed/aggregate.hepta"),
   "parent3131":Path("/tmp/HeptaTorch-unified3131-saved-sgd-paired-H-v2/paired-cold/build/composed/aggregate.hepta"),
   "parent3125":C/"sources/3125.hepta","chain-parent":C/"sources/3118.hepta","saved-donor":C/"sources/3061.hepta",
   "seed-parent":C/"sources/2812.hepta","base3112":C/"sources/3112.hepta",
   "aggregate":Z/"paired-cold/build/composed/aggregate.hepta","paired-report":Z/"paired-cold/build/report.json","build-repository":Z/"repository"}
  argv=[sys.executable,"-I","-S","-B",str(H/"observe_build.py")]
  for k,v in args.items():argv+=["--"+k,str(v)]
  argv+=["--output",str(G/"admission")]
  import importlib.util
  rp=D/"tools/ci/common2699_original_groups_v1/resource.py"
  spec=importlib.util.spec_from_file_location("current3146_full_original_resource",rp)
  resource=importlib.util.module_from_spec(spec);spec.loader.exec_module(resource)
  limits=dict(schema="heptatorch.current3146.complete-paired-read-resource.v1",startup_disk_bytes=3<<30,disk_reserve_bytes=2<<30,
   startup_memory_bytes=3<<30,memory_reserve_bytes=2<<30,group_output_cap_bytes=1536<<20,stop_before_group_bytes=1408<<20,
   sample_interval_seconds=2,timeout_seconds=3600)
  initial=resource.observation(G,G);save(G/"admission-resource-start.json",dict(profile=limits,actual=initial))
  need(resource.violation(initial,limits,startup=True) is None,"full paired read original-size startup guard")
  admission=resource.execute(argv,G/"admission-control",3600,G,G/"admission",limits)
  records.append(dict(label="complete-paired-admission",process=admission))
  need(admission.get("exit_code")==0 and admission.get("stdout_EOF") is True and admission.get("stderr_EOF") is True and not admission.get("resource_violation") and not admission.get("timed_out") and not admission.get("forced_cleanup") and not admission.get("cleanup_errors") and not admission.get("running_descendants_after_cleanup") and not admission.get("execution_error"),"entire full paired read process")
  need((G/"admission-control/runner.stderr").read_bytes()==b"","full paired read strict stderr")
  print(json.dumps(dict(stage="complete-paired-admission",exit_code=0)),flush=True)
  profile=G/"admission/execution-lock.json";profile_pin=identity(profile);observed=json.loads(profile.read_bytes())
  need(observed["status"]=="FROZEN_ACTUAL_COMPLETE_PAIRED_COLD_PROFILE" and observed["observed_by_complete_reader"] is True,"actual complete pair observed")
  args["execution-lock"]=profile;args["execution-lock-sha256"]=profile_pin["sha256"];args["candidate-kind"]="f64"
  reference=Path("/tmp/HeptaTorch-f64-saved105-reference-v1/reference")
  for mode,group in (("native",G/"native"),("replay",G/"replay")):
   argv=[sys.executable,"-I","-S","-B",str(H/"gate_stage.py")]
   for k,v in args.items():argv+=["--"+k,str(v)]
   argv+=["--mode",mode,"--reference",str(reference),"--output",str(group)]
   if mode=="replay":argv+=["--evidence",str(G/"native/execution")]
   records.append(stage("original105-"+mode,argv,4500))
  for relative,expected in FILES.items():need(identity(D/relative)==expected,"every original/new source unchanged")
  need(identity(__file__)==own and identity(profile)==profile_pin,"whole controller and observed profile unchanged")
  reports={mode:dict(outer=identity(G/mode/"report.json"),full=identity(G/mode/"execution/report.json")) for mode in ("native","replay")}
  result=dict(schema="heptatorch.current3146.saved105.complete-attempt.v1",status="PASS_COMPLETE_ORIGINAL105_NATIVE_AND_REPLAY",
   cases=105,events=438,backwards=321,genuine_Saved_errors=24,stages=records,reports=reports,execution_profile=profile_pin,
   all_inputs_unchanged=True,Torch_executed=False,original_reference_physical_identity_predicates_preserved=True,
   original_native_and_replay_resource_profiles_unchanged=True,elapsed_seconds=time.monotonic()-start)
 except BaseException:
  result=dict(schema="heptatorch.current3146.saved105.complete-attempt.v1",status="FAIL_COMPLETE_ORIGINAL105_ATTEMPT_RETAINED",
   stages=records,traceback=traceback.format_exc(),elapsed_seconds=time.monotonic()-start)
  save(G/"report.json",result);raise
 save(G/"report.json",result)
 print(json.dumps(dict(status=result["status"],reports=reports,elapsed_seconds=result["elapsed_seconds"])),flush=True)
if __name__=="__main__":main()
