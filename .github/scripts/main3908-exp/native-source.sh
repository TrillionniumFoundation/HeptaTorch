set -euo pipefail
python3.12 -I -S -B - <<'PY'
import ast, hashlib, json
from pathlib import Path
pins = {
  ".github/workflows/hia-linker-image16-object-stream-native.yml": {
    "bytes": 12551,
    "sha256": "fa6c8b1af94cfb92197aadde3526e6b7028237872e1f498972d5958a647650b6"
  },
  "reports/main3908_exp_source_v1/actual-50656981160/original-source-preflight-job.log": {
    "bytes": 2150696,
    "sha256": "9850cc1d7bd7e4d163320723223137ec19a86572c258f09a8c2c7447203eed19"
  },
  "reports/main3908_exp_source_v1/actual-50656981160/receive-root01/parts/part-000.utf8": {
    "bytes": 152611,
    "sha256": "4c700c0e1e0a800413eb790c64f840d1548dae238630dddf8a0897770d777a88"
  },
  "reports/main3908_exp_source_v1/actual-50656981160/receive-root01/parts/part-001.utf8": {
    "bytes": 50533,
    "sha256": "aa96c431ddadbc3367080766e643cb3bd813e203f39ea9af4381f1d3f3bda3bc"
  },
  "reports/main3908_exp_source_v1/actual-50656981160/receive-root01/parts/part-002.utf8": {
    "bytes": 900000,
    "sha256": "b7c78faf3809f08bbf8376bd032858b5e09d313112d466a25c52865f311e99a7"
  },
  "reports/main3908_exp_source_v1/actual-50656981160/receive-root01/parts/part-003.utf8": {
    "bytes": 900000,
    "sha256": "eb4b60eecbae2d1c163a4837367b5abd3791c6017ecfa7d937d9156c843c6c07"
  },
  "reports/main3908_exp_source_v1/actual-50656981160/receive-root01/parts/part-004.utf8": {
    "bytes": 900000,
    "sha256": "37a8cdc95ebf20b486d1012b36b123dec28aa4cb58508e0e32eb21281e659100"
  },
  "reports/main3908_exp_source_v1/actual-50656981160/receive-root01/parts/part-005.utf8": {
    "bytes": 402864,
    "sha256": "d0d750b3679b3b2a667830720788abb493d0d386a3a15c5e12dd236d6fa0587b"
  },
  "reports/main3908_exp_source_v1/actual-50656981160/receive-root01/parts/part-006.utf8": {
    "bytes": 1306,
    "sha256": "26ae64ec25083a51f9a35378994f6338e1b0cca876c5785b72ace3205db6473f"
  },
  "reports/main3908_exp_source_v1/actual-50656981160/receive-root01/parts/part-007.utf8": {
    "bytes": 12904,
    "sha256": "044b713fdfbc977fb94dae52fa318c4b1fbe58d6c9e2da1d1f741bac526c8d52"
  },
  "reports/main3908_exp_source_v1/actual-50656981160/receive-root01/parts/part-008.utf8": {
    "bytes": 63995,
    "sha256": "6d9aede9ae5e6d20a9ba97e0f0527117b63420103f1e082cfc40fc600c7f9865"
  },
  "reports/main3908_exp_source_v1/actual-50656981160/receive-root01/parts/part-009.utf8": {
    "bytes": 79163,
    "sha256": "87277a718e53d58614a3e1033f86694cab9e8b4aba6e2ed43b5035993aec031c"
  },
  "reports/main3908_exp_source_v1/actual-50656981160/receive-root01/parts/part-010.utf8": {
    "bytes": 12904,
    "sha256": "044b713fdfbc977fb94dae52fa318c4b1fbe58d6c9e2da1d1f741bac526c8d52"
  },
  "reports/main3908_exp_source_v1/actual-50656981160/receive-root01/parts/part-011.utf8": {
    "bytes": 709023,
    "sha256": "37bf7031ca90dd5b5a996be541d6d878c5761f4d2056bd407c4385b441cf31a4"
  },
  "reports/main3908_exp_source_v1/actual-50656981160/receive-root01/parts/part-012.utf8": {
    "bytes": 602,
    "sha256": "efc393d4554927cdd511d4474d3d033931ad69dc3949fbaebb710a64b80ae088"
  },
  "reports/main3908_exp_source_v1/actual-50656981160/receive-root01/parts/part-013.utf8": {
    "bytes": 152609,
    "sha256": "742328485fdd6843ba0fb8c5934d3ea818dce96f45c8dbd6e5ce28c0c2ad9d5b"
  },
  "reports/main3908_exp_source_v1/actual-50656981160/receive-root01/parts/part-014.utf8": {
    "bytes": 17910,
    "sha256": "1b3dce5be998139abfee1fd68647c0884198b3d0b24c64d562e748bcea4726a1"
  },
  "reports/main3908_exp_source_v1/actual-50656981160/receive-root01/parts/part-015.utf8": {
    "bytes": 661,
    "sha256": "3f2fe7494e5cc06ba4ee91b98249c925faaa63ff844ff3cc4015611ea04261c7"
  },
  "reports/main3908_exp_source_v1/actual-50656981160/receive-root01/parts/part-016.utf8": {
    "bytes": 402072,
    "sha256": "598eee4c56899e5fda0508fa33c0847b6276baf105c073f19f0442c12aa4de79"
  },
  "reports/main3908_exp_source_v1/actual-50656981160/receive-root01/parts/part-017.utf8": {
    "bytes": 900000,
    "sha256": "b5dd387ff8db5dd66ecd08749ef72d62de4218ee25ce7bef6f890f5bceb7e9f3"
  },
  "reports/main3908_exp_source_v1/actual-50656981160/receive-root01/parts/part-018.utf8": {
    "bytes": 891082,
    "sha256": "45afc3322173a8e50b60628c369ebf5ad4d52ce5b6aeedb1c2da688e44ce33cd"
  },
  "reports/main3908_exp_source_v1/actual-50656981160/receive-root01/parts/part-019.utf8": {
    "bytes": 900000,
    "sha256": "b1b855d33af93d2f21bad8c671024f4fd1882b34c3dd34f364a7161429afff16"
  },
  "reports/main3908_exp_source_v1/actual-50656981160/receive-root01/parts/part-020.utf8": {
    "bytes": 900000,
    "sha256": "c5a7ad522c3d8b856fe7d1a5ff83636a31d3b3e8ce9202f0e2061833a8c067ae"
  },
  "reports/main3908_exp_source_v1/actual-50656981160/receive-root01/parts/part-021.utf8": {
    "bytes": 900000,
    "sha256": "b9da694098341de7e67d0fadbd184834aa2fc409d4e94c33d818843a90028971"
  },
  "reports/main3908_exp_source_v1/actual-50656981160/receive-root01/parts/part-022.utf8": {
    "bytes": 900000,
    "sha256": "da5ffb58c954bc5a847349a7bf925e2601c5248636bb27a71d192bfb70d08c0b"
  },
  "reports/main3908_exp_source_v1/actual-50656981160/receive-root01/parts/part-023.utf8": {
    "bytes": 900000,
    "sha256": "bc461a74ef92cdf0c459c003e2a6c463aa5802ce9c486c759ad5b2a147dce9c1"
  },
  "reports/main3908_exp_source_v1/actual-50656981160/receive-root03/complete-original-byte-receipt.json": {
    "bytes": 70605,
    "sha256": "4e2ff29e6c21548fb9f7263acad9932b61c85a6203cfbe527c8d973182af62e2"
  },
  "reports/main3908_exp_source_v1/actual-50656981160/receive-root03/complete-original-report-roster.json": {
    "bytes": 23504,
    "sha256": "3f24db6867e8a8466435036a690cb7aa63b595afe0d3257be5e98f534d0f1a19"
  },
  "reports/main3908_exp_source_v1/actual-50656981160/receive-root03/new-parts/part-024.utf8": {
    "bytes": 368694,
    "sha256": "9d45030b4fc9fa81cf9b145b05c2cc46f4ca100d637d1a4387bcfe0a34832d7c"
  },
  "reports/main3908_exp_source_v1/actual-50656981160/receive-root03/new-parts/part-025.utf8": {
    "bytes": 1762,
    "sha256": "e55775f520a800367992f95f17549e2258e6759cc3405297cc349731730f2680"
  },
  "reports/main3908_exp_source_v1/actual-50656981160/semantic-root02/complete-semantic-receipt.json": {
    "bytes": 50363,
    "sha256": "f8e08a2a1a9e8320de0aafd05cfb9330b7dcac9e3a2b12572c5a23c6173df47d"
  },
  "reports/main3908_exp_source_v1/actual-50656981160/semantic-root02/official-artifacts.json": {
    "bytes": 787,
    "sha256": "d90452662c8bc39e7e4aa551b96dccb8463a204e076ac5c6f42b89d322bf2138"
  },
  "reports/main3908_exp_source_v1/actual-50656981160/semantic-root02/official-jobs.json": {
    "bytes": 2998,
    "sha256": "bb47170b1eba2ca6f91ddadebe0fca56fae7861f6291056781eb2b266659a9e9"
  },
  "reports/main3908_exp_source_v1/actual-50656981160/semantic-root02/official-run.json": {
    "bytes": 13731,
    "sha256": "0e15a2c86ad83874dc83d21b0bd79dfbde47ac51978252059500f669bf2dd99c"
  },
  "tests/main3884_call_forwarders_public48_v1/basis-resource.py": {
    "bytes": 7709,
    "sha256": "20b20146ed9bd14c3ebf2f82fe5dd0ac8ecfaa80d8bd3c21994a4ab673a71aa3"
  },
  "tests/main3884_call_forwarders_public48_v1/basis-supervisor.py": {
    "bytes": 9586,
    "sha256": "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
  },
  "tests/main3884_call_forwarders_public48_v1/build_admission.py": {
    "bytes": 11382,
    "sha256": "38ee397dc30f474ab975d91851436e6dfc93858fbf197216a472e8dd2c3b3b40"
  },
  "tests/main3884_call_forwarders_public48_v1/check_source.py": {
    "bytes": 16673,
    "sha256": "c7a687176826a64c25515bb0f7628ba851ae7ec4b85a56f5616006e3c2f79832"
  },
  "tests/main3884_call_forwarders_public48_v1/common.py": {
    "bytes": 3798,
    "sha256": "03816bf5112209761911e89a19adac391d568965d0f57988ce9181d5452a99c9"
  },
  "tests/main3884_call_forwarders_public48_v1/contract.json": {
    "bytes": 149087,
    "sha256": "bb4044ce766a93ec6dffb152446c36e2a1e01185ebdccd0caa84be31c65ef322"
  },
  "tests/main3884_call_forwarders_public48_v1/controller.py": {
    "bytes": 22064,
    "sha256": "e6030643f1e6ad83121691dad57ae429e53f8fe3baf6a611f8f11c213c9dbb63"
  },
  "tests/main3884_call_forwarders_public48_v1/f32step16/cases.json": {
    "bytes": 58691,
    "sha256": "546f02450f64bb9a761db8aacf03aaae820d07bb520d21924ff1bb5db467e9ea"
  },
  "tests/main3884_call_forwarders_public48_v1/f32step16/compare_component.py": {
    "bytes": 7900,
    "sha256": "59705ae64464b0a4031d65f8434707d4144cd79dcf8e3a780c27785c8664070e"
  },
  "tests/main3884_call_forwarders_public48_v1/f32step16/historical-source-lock.json": {
    "bytes": 7702,
    "sha256": "62a7f790617b7e3cf690d8c18395e61b1770244fb271f1f8e5d7065e6b89dd45"
  },
  "tests/main3884_call_forwarders_public48_v1/f32step16/native.py": {
    "bytes": 19097,
    "sha256": "e29fdf01cdc543acb46a3832ae4c755a6641353ee44e217924271d81ae9b9d62"
  },
  "tests/main3884_call_forwarders_public48_v1/f32step16/public_wire.py": {
    "bytes": 8160,
    "sha256": "506b327e0c9daf03703072f86811553055d63a5346a1cdf91007c4483545bfa5"
  },
  "tests/main3884_call_forwarders_public48_v1/f32step16/reader.py": {
    "bytes": 62144,
    "sha256": "a901d18ff29dd9c4ef5ba111b17e80d99b8c696408f9f719c44ca643c066e4d3"
  },
  "tests/main3884_call_forwarders_public48_v1/f32step16/source-lock.json": {
    "bytes": 1228,
    "sha256": "170e2cf476ace583795d46713e2a1523e01e8a23d2f0fc186b1d6716dbd05b26"
  },
  "tests/main3884_call_forwarders_public48_v1/f64step16/cases.json": {
    "bytes": 59298,
    "sha256": "052e9d9cacf2187b60041ed54c56e03ed464a921bd3540c6dfe525dd41a62e1e"
  },
  "tests/main3884_call_forwarders_public48_v1/f64step16/compare_component.py": {
    "bytes": 7874,
    "sha256": "fa833635549e8bf90970df98dd60f57de990ac8476ef900eb344614fd81a714a"
  },
  "tests/main3884_call_forwarders_public48_v1/f64step16/historical-source-lock.json": {
    "bytes": 5397,
    "sha256": "179e483eb3b7ea57e6d013733fa5e3810aaa4900bd758bf1cea126198044b591"
  },
  "tests/main3884_call_forwarders_public48_v1/f64step16/native.py": {
    "bytes": 19031,
    "sha256": "4fdeb8b3c0cdfeb96057d274393b9d6e8313822394369e5d72bbf7415a4f8e0a"
  },
  "tests/main3884_call_forwarders_public48_v1/f64step16/public_wire.py": {
    "bytes": 8160,
    "sha256": "506b327e0c9daf03703072f86811553055d63a5346a1cdf91007c4483545bfa5"
  },
  "tests/main3884_call_forwarders_public48_v1/f64step16/reader.py": {
    "bytes": 62094,
    "sha256": "4f0d896f56ce3b1a2c3e9b687438b98e618d7b42095980d21d83427e9488c547"
  },
  "tests/main3884_call_forwarders_public48_v1/f64step16/source-lock.json": {
    "bytes": 1222,
    "sha256": "533e33d31e120780d752222a24f84adf857fec2167797c168b276ad4c2f1b623"
  },
  "tests/main3884_call_forwarders_public48_v1/forwarder-source-derivation.json": {
    "bytes": 886982,
    "sha256": "37bee217d039e20393447d465fe72b6855940cf45876c06bd900dc182fbd590e"
  },
  "tests/main3884_call_forwarders_public48_v1/historical-inputs.json": {
    "bytes": 50114,
    "sha256": "5103c8eaee4f06e4229a03e3e19b3fd5035aa4e2ab2e01fa1ef329d413c177fe"
  },
  "tests/main3884_call_forwarders_public48_v1/observe_resource.py": {
    "bytes": 8914,
    "sha256": "8dfb2cd2d7e4430cfaeda924bf311d57ec6fd1a300006e041017bc58416d5c5b"
  },
  "tests/main3884_call_forwarders_public48_v1/original16_source.py": {
    "bytes": 6455,
    "sha256": "737a78d00b3d01aaf015a84d0e4d9de0c6fe52ecbf57a532cbd277e971ca55e7"
  },
  "tests/main3884_call_forwarders_public48_v1/original16-source-provenance.json": {
    "bytes": 230048,
    "sha256": "1b946b7d50670a774702025637f58cbd500449b59046a471bb311e5d867147a4"
  },
  "tests/main3884_call_forwarders_public48_v1/original16/archive.py": {
    "bytes": 5494,
    "sha256": "7a51821278a49658e865146b9da7fb16bb78d15ea304cc401fba20db14985672"
  },
  "tests/main3884_call_forwarders_public48_v1/original16/basis-resource.py": {
    "bytes": 7709,
    "sha256": "20b20146ed9bd14c3ebf2f82fe5dd0ac8ecfaa80d8bd3c21994a4ab673a71aa3"
  },
  "tests/main3884_call_forwarders_public48_v1/original16/basis-supervisor.py": {
    "bytes": 9586,
    "sha256": "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
  },
  "tests/main3884_call_forwarders_public48_v1/original16/build_admission.py": {
    "bytes": 14003,
    "sha256": "49c2d70a0717390430794763c296eda072c108c5bff00e23288747a758441cf8"
  },
  "tests/main3884_call_forwarders_public48_v1/original16/cases.json": {
    "bytes": 50144,
    "sha256": "df2acae232d181da2bf6d40c51de05d15f662c472edfd8ec7fb3fb3910ec1e55"
  },
  "tests/main3884_call_forwarders_public48_v1/original16/compare.py": {
    "bytes": 49558,
    "sha256": "bc1d172e439dd392e6c2d1461aa9eeb416ca48862669054cc32cf8c2122d83bd"
  },
  "tests/main3884_call_forwarders_public48_v1/original16/contract.json": {
    "bytes": 63007,
    "sha256": "82c2fa4ab2f0e228e6049c4a6b37e2486f8c4b5add954fa47f391a346a38c680"
  },
  "tests/main3884_call_forwarders_public48_v1/original16/controller.py": {
    "bytes": 13762,
    "sha256": "da6aceb56bc0e4c953f26759dfbab6e0c2d58a08e6db7c1482d9d40a8ce1e426"
  },
  "tests/main3884_call_forwarders_public48_v1/original16/native.py": {
    "bytes": 17044,
    "sha256": "1bce2176cf16f6eff183c05144e680ff90904d4d8561d0932102966901bae178"
  },
  "tests/main3884_call_forwarders_public48_v1/original16/public_wire.py": {
    "bytes": 8001,
    "sha256": "718eb838bd5ad27dde5648963e42de51dfbd54ba37b5b205a746a76e797d6151"
  },
  "tests/main3884_call_forwarders_public48_v1/original16/README.md": {
    "bytes": 2025,
    "sha256": "9f3aa7264a7dfabe34ca8857cc882e7cd6dc3dcb4be5138df7ae1d70e4695aa3"
  },
  "tests/main3884_call_forwarders_public48_v1/original16/reference-observed/actual-provenance/adam-default-step-report.json": {
    "bytes": 2234928,
    "sha256": "afa35abf595e9ad5589265211a93e7f75bfc0891a93f1a2802fc986ebd5923b1"
  },
  "tests/main3884_call_forwarders_public48_v1/original16/reference-observed/actual-provenance/report.json": {
    "bytes": 17313,
    "sha256": "223aa833f62feb8b941671f45d02cf823d4930e5ef551615d2e07777367c0dc6"
  },
  "tests/main3884_call_forwarders_public48_v1/original16/reference-observed/process/request-intent.json": {
    "bytes": 676,
    "sha256": "2a73f3ade8f5d6ec8156e25f9ea7933a07ef4c13670e2f6fd62d7121b505845a"
  },
  "tests/main3884_call_forwarders_public48_v1/original16/reference-observed/process/runner.json": {
    "bytes": 1349,
    "sha256": "084d38614328bbf87e8071f777337fe9a98056a3604a7f05740ba5d6fcf4eade"
  },
  "tests/main3884_call_forwarders_public48_v1/original16/reference-observed/process/runner.stderr": {
    "bytes": 0,
    "sha256": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
  },
  "tests/main3884_call_forwarders_public48_v1/original16/reference-observed/process/runner.stdout": {
    "bytes": 230,
    "sha256": "471eb3f548c90a8c325f6f6be8b2af8af2d947ccccfab84afeb5c6c936bb7053"
  },
  "tests/main3884_call_forwarders_public48_v1/original16/reference-observed/report.json": {
    "bytes": 21790,
    "sha256": "6ce158446c010a693278f85c88697ee989d89cef228d9f3bcae8696a77aabcbe"
  },
  "tests/main3884_call_forwarders_public48_v1/original16/reference-source/collect.py": {
    "bytes": 5138,
    "sha256": "f3cb6af0898557762d9288f78383c2da2c40bc02c2a430f8135e82462bb58810"
  },
  "tests/main3884_call_forwarders_public48_v1/original16/reference-source/contract.json": {
    "bytes": 2847,
    "sha256": "0261d144cea88b5ce99745226d9ac24249709ce018799a8d9f53a7b9523afd30"
  },
  "tests/main3884_call_forwarders_public48_v1/original16/reference-source/driver.py": {
    "bytes": 7268,
    "sha256": "cac25ca549032e9313ec365397480fb5ae825353830874ae1e5160dfa3478627"
  },
  "tests/main3884_call_forwarders_public48_v1/original16/reference-source/run_reference.py": {
    "bytes": 8687,
    "sha256": "5a58168bc2c038bcde4b3ffe6278b5c8e1cff7e57abfa385a64d7558601371f6"
  },
  "tests/main3884_call_forwarders_public48_v1/original16/reference-source/source-index.json": {
    "bytes": 2708,
    "sha256": "eb90e9fc720ce47840aeb3d936481b146fc5127b2158ba52481c29aef8067821"
  },
  "tests/main3884_call_forwarders_public48_v1/original16/run_native.py": {
    "bytes": 7035,
    "sha256": "46da0f249e3fa103787916c8a6153360eed907d821c02f9f0bd2491b6ffd13f8"
  },
  "tests/main3884_call_forwarders_public48_v1/README.md": {
    "bytes": 5457,
    "sha256": "c725314db5ac3c4256a467446397a6d3a38994073d1d516a13f606fc29dfd39d"
  },
  "tests/main3884_call_forwarders_public48_v1/reference.py": {
    "bytes": 10784,
    "sha256": "8c92b2d8118e3a9dad09af149b0bf9698ad4480379ef9ecdcacea13e0149eacc"
  },
  "tests/main3884_call_forwarders_public48_v1/run_native.py": {
    "bytes": 8099,
    "sha256": "8e92e2e78683affc5a36599396fb1d6a47f375d85624a2cbfa159580006f31be"
  },
  "tests/main3884_call_forwarders_public48_v1/source-provenance.json": {
    "bytes": 300492,
    "sha256": "8512b4c23eae36897e71f68afc416424eace14c953ae5fbdeefaff8d6d28f9c8"
  },
  "tests/main3884_step64_public16x2_v1/basis-resource.py": {
    "bytes": 7709,
    "sha256": "20b20146ed9bd14c3ebf2f82fe5dd0ac8ecfaa80d8bd3c21994a4ab673a71aa3"
  },
  "tests/main3884_step64_public16x2_v1/basis-supervisor.py": {
    "bytes": 9586,
    "sha256": "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
  },
  "tests/main3884_step64_public16x2_v1/build_admission.py": {
    "bytes": 10742,
    "sha256": "94b7e72d0daf1c935ecac43d8d074e934cefeb71ad551876a38a901712d966af"
  },
  "tests/main3884_step64_public16x2_v1/check_source.py": {
    "bytes": 9836,
    "sha256": "0745f47bfa575b228544066e177eef5b115cb2653ec1a9fe9ce4ca949f4c7ee4"
  },
  "tests/main3884_step64_public16x2_v1/common.py": {
    "bytes": 3800,
    "sha256": "ef45d278ef8b51f421ff40d4619df8af7d91ebabc9ef9c26e989d8272b977d23"
  },
  "tests/main3884_step64_public16x2_v1/contract.json": {
    "bytes": 117671,
    "sha256": "91bbcd23813d5f79d6b839eec971f1adc0ca8c6b259e95e048fe97fe20097a79"
  },
  "tests/main3884_step64_public16x2_v1/controller.py": {
    "bytes": 22044,
    "sha256": "88313495fab9f120f0747a50451472ab7b154cdd73de5065659fb6d6a15e1edb"
  },
  "tests/main3884_step64_public16x2_v1/f32step16/cases.json": {
    "bytes": 58691,
    "sha256": "546f02450f64bb9a761db8aacf03aaae820d07bb520d21924ff1bb5db467e9ea"
  },
  "tests/main3884_step64_public16x2_v1/f32step16/compare_component.py": {
    "bytes": 7900,
    "sha256": "59705ae64464b0a4031d65f8434707d4144cd79dcf8e3a780c27785c8664070e"
  },
  "tests/main3884_step64_public16x2_v1/f32step16/historical-source-lock.json": {
    "bytes": 7702,
    "sha256": "62a7f790617b7e3cf690d8c18395e61b1770244fb271f1f8e5d7065e6b89dd45"
  },
  "tests/main3884_step64_public16x2_v1/f32step16/native.py": {
    "bytes": 19097,
    "sha256": "cb365cbacc1905a223b2fc5991d72ce111ea7445fa0ace24bf4889d9578d9b61"
  },
  "tests/main3884_step64_public16x2_v1/f32step16/public_wire.py": {
    "bytes": 8160,
    "sha256": "506b327e0c9daf03703072f86811553055d63a5346a1cdf91007c4483545bfa5"
  },
  "tests/main3884_step64_public16x2_v1/f32step16/reader.py": {
    "bytes": 62144,
    "sha256": "a901d18ff29dd9c4ef5ba111b17e80d99b8c696408f9f719c44ca643c066e4d3"
  },
  "tests/main3884_step64_public16x2_v1/f32step16/source-lock.json": {
    "bytes": 1228,
    "sha256": "0e1e236acdc97b197a1d5feab601566fd792acc021d8572a96e85a18e65d8514"
  },
  "tests/main3884_step64_public16x2_v1/f64step16/cases.json": {
    "bytes": 59298,
    "sha256": "052e9d9cacf2187b60041ed54c56e03ed464a921bd3540c6dfe525dd41a62e1e"
  },
  "tests/main3884_step64_public16x2_v1/f64step16/compare_component.py": {
    "bytes": 7874,
    "sha256": "fa833635549e8bf90970df98dd60f57de990ac8476ef900eb344614fd81a714a"
  },
  "tests/main3884_step64_public16x2_v1/f64step16/historical-source-lock.json": {
    "bytes": 5397,
    "sha256": "179e483eb3b7ea57e6d013733fa5e3810aaa4900bd758bf1cea126198044b591"
  },
  "tests/main3884_step64_public16x2_v1/f64step16/native.py": {
    "bytes": 19031,
    "sha256": "9f85519a1a67031eafe1b730e4e498ce9c2dd2c09bfb5f88327a8b528ffb7470"
  },
  "tests/main3884_step64_public16x2_v1/f64step16/public_wire.py": {
    "bytes": 8160,
    "sha256": "506b327e0c9daf03703072f86811553055d63a5346a1cdf91007c4483545bfa5"
  },
  "tests/main3884_step64_public16x2_v1/f64step16/reader.py": {
    "bytes": 62094,
    "sha256": "4f0d896f56ce3b1a2c3e9b687438b98e618d7b42095980d21d83427e9488c547"
  },
  "tests/main3884_step64_public16x2_v1/f64step16/source-lock.json": {
    "bytes": 1222,
    "sha256": "d205571467b50cfed2119b32c36074ec10afdcfabf8a499f3e0e26deff159a9e"
  },
  "tests/main3884_step64_public16x2_v1/historical-inputs.json": {
    "bytes": 50114,
    "sha256": "5103c8eaee4f06e4229a03e3e19b3fd5035aa4e2ab2e01fa1ef329d413c177fe"
  },
  "tests/main3884_step64_public16x2_v1/observe_resource.py": {
    "bytes": 8914,
    "sha256": "ab238b618f6a0ba1f258334d03430a635f9b024122defbff71d37410b882376e"
  },
  "tests/main3884_step64_public16x2_v1/original16_source.py": {
    "bytes": 6455,
    "sha256": "737a78d00b3d01aaf015a84d0e4d9de0c6fe52ecbf57a532cbd277e971ca55e7"
  },
  "tests/main3884_step64_public16x2_v1/original16-source-provenance.json": {
    "bytes": 230048,
    "sha256": "1b946b7d50670a774702025637f58cbd500449b59046a471bb311e5d867147a4"
  },
  "tests/main3884_step64_public16x2_v1/original16/archive.py": {
    "bytes": 5494,
    "sha256": "8d00da4ce71394876e6b2ed37a5c7510aad2872378f54510d98fe996f0865185"
  },
  "tests/main3884_step64_public16x2_v1/original16/basis-resource.py": {
    "bytes": 7709,
    "sha256": "20b20146ed9bd14c3ebf2f82fe5dd0ac8ecfaa80d8bd3c21994a4ab673a71aa3"
  },
  "tests/main3884_step64_public16x2_v1/original16/basis-supervisor.py": {
    "bytes": 9586,
    "sha256": "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
  },
  "tests/main3884_step64_public16x2_v1/original16/build_admission.py": {
    "bytes": 13287,
    "sha256": "1180fa28b0fee478361bfc93e967ff43fdaf20b251681c4cb98446e2937f0515"
  },
  "tests/main3884_step64_public16x2_v1/original16/cases.json": {
    "bytes": 50144,
    "sha256": "df2acae232d181da2bf6d40c51de05d15f662c472edfd8ec7fb3fb3910ec1e55"
  },
  "tests/main3884_step64_public16x2_v1/original16/compare.py": {
    "bytes": 49558,
    "sha256": "a45a785e4250175847a4e16856f2d0d2a616ae92cc9380a2dd44fd983330cd97"
  },
  "tests/main3884_step64_public16x2_v1/original16/contract.json": {
    "bytes": 41445,
    "sha256": "a948026386a73ed16fa6f92bbb6e273a5eac5a4bc7a307858092349c123aab04"
  },
  "tests/main3884_step64_public16x2_v1/original16/controller.py": {
    "bytes": 13755,
    "sha256": "d7e110e2bc7572fd1c9e83941471148ba0b12f695466c71f4c2f22a2787a3ee6"
  },
  "tests/main3884_step64_public16x2_v1/original16/native.py": {
    "bytes": 17029,
    "sha256": "77d065113540c09a883b287b4643dc5b0ac2ebe7efb983990e4f4efa50ef01b6"
  },
  "tests/main3884_step64_public16x2_v1/original16/public_wire.py": {
    "bytes": 8001,
    "sha256": "718eb838bd5ad27dde5648963e42de51dfbd54ba37b5b205a746a76e797d6151"
  },
  "tests/main3884_step64_public16x2_v1/original16/README.md": {
    "bytes": 1833,
    "sha256": "b3242e35fcc57bb622040d061e8adb518ea0e818f07bf97b60130f618419ae3a"
  },
  "tests/main3884_step64_public16x2_v1/original16/reference-observed/actual-provenance/adam-default-step-report.json": {
    "bytes": 2234928,
    "sha256": "afa35abf595e9ad5589265211a93e7f75bfc0891a93f1a2802fc986ebd5923b1"
  },
  "tests/main3884_step64_public16x2_v1/original16/reference-observed/actual-provenance/report.json": {
    "bytes": 17313,
    "sha256": "223aa833f62feb8b941671f45d02cf823d4930e5ef551615d2e07777367c0dc6"
  },
  "tests/main3884_step64_public16x2_v1/original16/reference-observed/process/request-intent.json": {
    "bytes": 676,
    "sha256": "2a73f3ade8f5d6ec8156e25f9ea7933a07ef4c13670e2f6fd62d7121b505845a"
  },
  "tests/main3884_step64_public16x2_v1/original16/reference-observed/process/runner.json": {
    "bytes": 1349,
    "sha256": "084d38614328bbf87e8071f777337fe9a98056a3604a7f05740ba5d6fcf4eade"
  },
  "tests/main3884_step64_public16x2_v1/original16/reference-observed/process/runner.stderr": {
    "bytes": 0,
    "sha256": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
  },
  "tests/main3884_step64_public16x2_v1/original16/reference-observed/process/runner.stdout": {
    "bytes": 230,
    "sha256": "471eb3f548c90a8c325f6f6be8b2af8af2d947ccccfab84afeb5c6c936bb7053"
  },
  "tests/main3884_step64_public16x2_v1/original16/reference-observed/report.json": {
    "bytes": 21790,
    "sha256": "6ce158446c010a693278f85c88697ee989d89cef228d9f3bcae8696a77aabcbe"
  },
  "tests/main3884_step64_public16x2_v1/original16/reference-source/collect.py": {
    "bytes": 5138,
    "sha256": "f3cb6af0898557762d9288f78383c2da2c40bc02c2a430f8135e82462bb58810"
  },
  "tests/main3884_step64_public16x2_v1/original16/reference-source/contract.json": {
    "bytes": 2847,
    "sha256": "0261d144cea88b5ce99745226d9ac24249709ce018799a8d9f53a7b9523afd30"
  },
  "tests/main3884_step64_public16x2_v1/original16/reference-source/driver.py": {
    "bytes": 7268,
    "sha256": "cac25ca549032e9313ec365397480fb5ae825353830874ae1e5160dfa3478627"
  },
  "tests/main3884_step64_public16x2_v1/original16/reference-source/run_reference.py": {
    "bytes": 8687,
    "sha256": "5a58168bc2c038bcde4b3ffe6278b5c8e1cff7e57abfa385a64d7558601371f6"
  },
  "tests/main3884_step64_public16x2_v1/original16/reference-source/source-index.json": {
    "bytes": 2708,
    "sha256": "eb90e9fc720ce47840aeb3d936481b146fc5127b2158ba52481c29aef8067821"
  },
  "tests/main3884_step64_public16x2_v1/original16/run_native.py": {
    "bytes": 7035,
    "sha256": "46da0f249e3fa103787916c8a6153360eed907d821c02f9f0bd2491b6ffd13f8"
  },
  "tests/main3884_step64_public16x2_v1/README.md": {
    "bytes": 5841,
    "sha256": "e411fa24778c98a6eb34b714c9d6c7003319322ad7f5b7893f744ead4320aafc"
  },
  "tests/main3884_step64_public16x2_v1/reference.py": {
    "bytes": 10784,
    "sha256": "48ff09b13cc1d2f1e688cc18349475e2938274e1e8faf158c9eb2b29c69af567"
  },
  "tests/main3884_step64_public16x2_v1/run_native.py": {
    "bytes": 8095,
    "sha256": "891db233d84d172d57c92b9f396803cb3fd547c43cd51e8d4969062fba7b13e9"
  },
  "tests/main3884_step64_public16x2_v1/source-provenance.json": {
    "bytes": 300492,
    "sha256": "8512b4c23eae36897e71f68afc416424eace14c953ae5fbdeefaff8d6d28f9c8"
  },
  "tests/main3908_dptr_inline_public48_v1/basis-resource.py": {
    "bytes": 7709,
    "sha256": "20b20146ed9bd14c3ebf2f82fe5dd0ac8ecfaa80d8bd3c21994a4ab673a71aa3"
  },
  "tests/main3908_dptr_inline_public48_v1/basis-supervisor.py": {
    "bytes": 9586,
    "sha256": "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
  },
  "tests/main3908_dptr_inline_public48_v1/build_admission.py": {
    "bytes": 11414,
    "sha256": "3df56c3eb806c889a2ec1ec1d5a74d6721f7d402b1a79f973cd939248e0142de"
  },
  "tests/main3908_dptr_inline_public48_v1/check_source.py": {
    "bytes": 16129,
    "sha256": "68179f46f597720415816877eaeb4a57dafc555d37733223d04f01c9cb25ecd7"
  },
  "tests/main3908_dptr_inline_public48_v1/common.py": {
    "bytes": 3799,
    "sha256": "5d615c689a49fd8418bb6bfee7e88426abf864a0b29e87882e3ff519c6851988"
  },
  "tests/main3908_dptr_inline_public48_v1/contract.json": {
    "bytes": 143363,
    "sha256": "fa9b12d0f845a448e98c3c6db2787fbcacecdf360eea91ae6ac8c075bb9b164c"
  },
  "tests/main3908_dptr_inline_public48_v1/controller.py": {
    "bytes": 22097,
    "sha256": "fad6d566537d65c7254a28ae9df45665e8b6f52cddeb00ea690d54894614b5bd"
  },
  "tests/main3908_dptr_inline_public48_v1/f32step16/cases.json": {
    "bytes": 58691,
    "sha256": "546f02450f64bb9a761db8aacf03aaae820d07bb520d21924ff1bb5db467e9ea"
  },
  "tests/main3908_dptr_inline_public48_v1/f32step16/compare_component.py": {
    "bytes": 7900,
    "sha256": "59705ae64464b0a4031d65f8434707d4144cd79dcf8e3a780c27785c8664070e"
  },
  "tests/main3908_dptr_inline_public48_v1/f32step16/historical-source-lock.json": {
    "bytes": 7702,
    "sha256": "62a7f790617b7e3cf690d8c18395e61b1770244fb271f1f8e5d7065e6b89dd45"
  },
  "tests/main3908_dptr_inline_public48_v1/f32step16/native.py": {
    "bytes": 19097,
    "sha256": "7f445cfb5678d3bdd64cab5355c52d483f46147302891a4caa31c1a51cccc15a"
  },
  "tests/main3908_dptr_inline_public48_v1/f32step16/public_wire.py": {
    "bytes": 8160,
    "sha256": "506b327e0c9daf03703072f86811553055d63a5346a1cdf91007c4483545bfa5"
  },
  "tests/main3908_dptr_inline_public48_v1/f32step16/reader.py": {
    "bytes": 62144,
    "sha256": "a901d18ff29dd9c4ef5ba111b17e80d99b8c696408f9f719c44ca643c066e4d3"
  },
  "tests/main3908_dptr_inline_public48_v1/f32step16/source-lock.json": {
    "bytes": 1240,
    "sha256": "f6178791464c9381a6d86bcce6db84115c6637ea47951559a2a0ccc8572595c1"
  },
  "tests/main3908_dptr_inline_public48_v1/f64step16/cases.json": {
    "bytes": 59298,
    "sha256": "052e9d9cacf2187b60041ed54c56e03ed464a921bd3540c6dfe525dd41a62e1e"
  },
  "tests/main3908_dptr_inline_public48_v1/f64step16/compare_component.py": {
    "bytes": 7874,
    "sha256": "fa833635549e8bf90970df98dd60f57de990ac8476ef900eb344614fd81a714a"
  },
  "tests/main3908_dptr_inline_public48_v1/f64step16/historical-source-lock.json": {
    "bytes": 5397,
    "sha256": "179e483eb3b7ea57e6d013733fa5e3810aaa4900bd758bf1cea126198044b591"
  },
  "tests/main3908_dptr_inline_public48_v1/f64step16/native.py": {
    "bytes": 19031,
    "sha256": "e26878918786bf8c19c9aafe1dc2d8ca4ac79e4c7afc7d58cbb45218270b3557"
  },
  "tests/main3908_dptr_inline_public48_v1/f64step16/public_wire.py": {
    "bytes": 8160,
    "sha256": "506b327e0c9daf03703072f86811553055d63a5346a1cdf91007c4483545bfa5"
  },
  "tests/main3908_dptr_inline_public48_v1/f64step16/reader.py": {
    "bytes": 62094,
    "sha256": "4f0d896f56ce3b1a2c3e9b687438b98e618d7b42095980d21d83427e9488c547"
  },
  "tests/main3908_dptr_inline_public48_v1/f64step16/source-lock.json": {
    "bytes": 1234,
    "sha256": "e9672d62f4b4bc08ba7b693cabf26ceda81958e3ab364e939fece271769a6d22"
  },
  "tests/main3908_dptr_inline_public48_v1/forwarder-source-derivation.json": {
    "bytes": 886982,
    "sha256": "37bee217d039e20393447d465fe72b6855940cf45876c06bd900dc182fbd590e"
  },
  "tests/main3908_dptr_inline_public48_v1/historical-inputs.json": {
    "bytes": 50114,
    "sha256": "5103c8eaee4f06e4229a03e3e19b3fd5035aa4e2ab2e01fa1ef329d413c177fe"
  },
  "tests/main3908_dptr_inline_public48_v1/inline-source-derivation.json": {
    "bytes": 793987,
    "sha256": "99cf183d1c5b1f1e16c29dd8f79ecf28e679a2b53509ed235795a8e6be51d6fb"
  },
  "tests/main3908_dptr_inline_public48_v1/observe_resource.py": {
    "bytes": 8914,
    "sha256": "050d21758aa878e099c1bb00dae12fe523df2f9e80879d005fdd89c8fb0a0c09"
  },
  "tests/main3908_dptr_inline_public48_v1/original16_source.py": {
    "bytes": 6455,
    "sha256": "737a78d00b3d01aaf015a84d0e4d9de0c6fe52ecbf57a532cbd277e971ca55e7"
  },
  "tests/main3908_dptr_inline_public48_v1/original16-source-provenance.json": {
    "bytes": 230048,
    "sha256": "1b946b7d50670a774702025637f58cbd500449b59046a471bb311e5d867147a4"
  },
  "tests/main3908_dptr_inline_public48_v1/original16/archive.py": {
    "bytes": 5494,
    "sha256": "8f312b0e1a99a303db70678416811bd5226cf038bec7db7c7f2b03081242fe02"
  },
  "tests/main3908_dptr_inline_public48_v1/original16/basis-resource.py": {
    "bytes": 7709,
    "sha256": "20b20146ed9bd14c3ebf2f82fe5dd0ac8ecfaa80d8bd3c21994a4ab673a71aa3"
  },
  "tests/main3908_dptr_inline_public48_v1/original16/basis-supervisor.py": {
    "bytes": 9586,
    "sha256": "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
  },
  "tests/main3908_dptr_inline_public48_v1/original16/build_admission.py": {
    "bytes": 14023,
    "sha256": "279bf1c48d44efde8798fe27d0d180423b2a25204b7c73978512763b08230514"
  },
  "tests/main3908_dptr_inline_public48_v1/original16/cases.json": {
    "bytes": 50144,
    "sha256": "df2acae232d181da2bf6d40c51de05d15f662c472edfd8ec7fb3fb3910ec1e55"
  },
  "tests/main3908_dptr_inline_public48_v1/original16/compare.py": {
    "bytes": 49558,
    "sha256": "bc1d172e439dd392e6c2d1461aa9eeb416ca48862669054cc32cf8c2122d83bd"
  },
  "tests/main3908_dptr_inline_public48_v1/original16/contract.json": {
    "bytes": 48250,
    "sha256": "26d881c92b27d13e3598526c0ca15f8038fcaa73fce4064f61130d97311eea2d"
  },
  "tests/main3908_dptr_inline_public48_v1/original16/controller.py": {
    "bytes": 13758,
    "sha256": "79a80f09c2a6208c23951e9501d8e308ca5f2fee109bce02100abd10ad205544"
  },
  "tests/main3908_dptr_inline_public48_v1/original16/native.py": {
    "bytes": 17044,
    "sha256": "5495533df9a4feb134ccd6220ff70d1ec3d426fe0f28d5ef62daa243e308bd18"
  },
  "tests/main3908_dptr_inline_public48_v1/original16/public_wire.py": {
    "bytes": 8001,
    "sha256": "718eb838bd5ad27dde5648963e42de51dfbd54ba37b5b205a746a76e797d6151"
  },
  "tests/main3908_dptr_inline_public48_v1/original16/README.md": {
    "bytes": 2025,
    "sha256": "9f3aa7264a7dfabe34ca8857cc882e7cd6dc3dcb4be5138df7ae1d70e4695aa3"
  },
  "tests/main3908_dptr_inline_public48_v1/original16/reference-observed/actual-provenance/adam-default-step-report.json": {
    "bytes": 2234928,
    "sha256": "afa35abf595e9ad5589265211a93e7f75bfc0891a93f1a2802fc986ebd5923b1"
  },
  "tests/main3908_dptr_inline_public48_v1/original16/reference-observed/actual-provenance/report.json": {
    "bytes": 17313,
    "sha256": "223aa833f62feb8b941671f45d02cf823d4930e5ef551615d2e07777367c0dc6"
  },
  "tests/main3908_dptr_inline_public48_v1/original16/reference-observed/process/request-intent.json": {
    "bytes": 676,
    "sha256": "2a73f3ade8f5d6ec8156e25f9ea7933a07ef4c13670e2f6fd62d7121b505845a"
  },
  "tests/main3908_dptr_inline_public48_v1/original16/reference-observed/process/runner.json": {
    "bytes": 1349,
    "sha256": "084d38614328bbf87e8071f777337fe9a98056a3604a7f05740ba5d6fcf4eade"
  },
  "tests/main3908_dptr_inline_public48_v1/original16/reference-observed/process/runner.stderr": {
    "bytes": 0,
    "sha256": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
  },
  "tests/main3908_dptr_inline_public48_v1/original16/reference-observed/process/runner.stdout": {
    "bytes": 230,
    "sha256": "471eb3f548c90a8c325f6f6be8b2af8af2d947ccccfab84afeb5c6c936bb7053"
  },
  "tests/main3908_dptr_inline_public48_v1/original16/reference-observed/report.json": {
    "bytes": 21790,
    "sha256": "6ce158446c010a693278f85c88697ee989d89cef228d9f3bcae8696a77aabcbe"
  },
  "tests/main3908_dptr_inline_public48_v1/original16/reference-source/collect.py": {
    "bytes": 5138,
    "sha256": "f3cb6af0898557762d9288f78383c2da2c40bc02c2a430f8135e82462bb58810"
  },
  "tests/main3908_dptr_inline_public48_v1/original16/reference-source/contract.json": {
    "bytes": 2847,
    "sha256": "0261d144cea88b5ce99745226d9ac24249709ce018799a8d9f53a7b9523afd30"
  },
  "tests/main3908_dptr_inline_public48_v1/original16/reference-source/driver.py": {
    "bytes": 7268,
    "sha256": "cac25ca549032e9313ec365397480fb5ae825353830874ae1e5160dfa3478627"
  },
  "tests/main3908_dptr_inline_public48_v1/original16/reference-source/run_reference.py": {
    "bytes": 8687,
    "sha256": "5a58168bc2c038bcde4b3ffe6278b5c8e1cff7e57abfa385a64d7558601371f6"
  },
  "tests/main3908_dptr_inline_public48_v1/original16/reference-source/source-index.json": {
    "bytes": 2708,
    "sha256": "eb90e9fc720ce47840aeb3d936481b146fc5127b2158ba52481c29aef8067821"
  },
  "tests/main3908_dptr_inline_public48_v1/original16/run_native.py": {
    "bytes": 7035,
    "sha256": "46da0f249e3fa103787916c8a6153360eed907d821c02f9f0bd2491b6ffd13f8"
  },
  "tests/main3908_dptr_inline_public48_v1/README.md": {
    "bytes": 2481,
    "sha256": "f7cb7609b9f8e5e81628f354c9fdca1552718d8af70f04e665401ebb6075ece9"
  },
  "tests/main3908_dptr_inline_public48_v1/reference.py": {
    "bytes": 10784,
    "sha256": "3aa291f0302fa432c1da27e81318f52b22040872556a054aa0048d77bf6db853"
  },
  "tests/main3908_dptr_inline_public48_v1/run_native.py": {
    "bytes": 8123,
    "sha256": "24b15bc37762b4142d95b7a4137c11af9eff5c07ea6d3529cfe28860ae9ff3da"
  },
  "tests/main3908_dptr_inline_public48_v1/source-provenance.json": {
    "bytes": 300492,
    "sha256": "8512b4c23eae36897e71f68afc416424eace14c953ae5fbdeefaff8d6d28f9c8"
  },
  "tests/main3908_exp_public48_v1/basis-resource.py": {
    "bytes": 7709,
    "sha256": "20b20146ed9bd14c3ebf2f82fe5dd0ac8ecfaa80d8bd3c21994a4ab673a71aa3"
  },
  "tests/main3908_exp_public48_v1/basis-supervisor.py": {
    "bytes": 9586,
    "sha256": "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
  },
  "tests/main3908_exp_public48_v1/build_admission.py": {
    "bytes": 11382,
    "sha256": "f3502d96fc677bd0bad0f094235007a20fb2a77f51d683803152a7278229f432"
  },
  "tests/main3908_exp_public48_v1/check_source.py": {
    "bytes": 16092,
    "sha256": "03b1d53ecb71497ca0d81496a955215dfd305be8b0846967d04d583d318a97f5"
  },
  "tests/main3908_exp_public48_v1/common.py": {
    "bytes": 3791,
    "sha256": "b47734b600809793c12d5ce3ad1c6b8ba8192d870572d37a32eff812f0bf5cec"
  },
  "tests/main3908_exp_public48_v1/contract.json": {
    "bytes": 141190,
    "sha256": "ad0dbfb9701a5bc997fd9784f18e597f46f908eda61cc6cd0a6f0a7c84cbd7f8"
  },
  "tests/main3908_exp_public48_v1/controller.py": {
    "bytes": 22057,
    "sha256": "254df6b5b63ee827b579a3e1e60d9406850e33c2974781c9f82a666c7b93d60b"
  },
  "tests/main3908_exp_public48_v1/exp-source-derivation.json": {
    "bytes": 727094,
    "sha256": "0e2061b435c37e758628f9dc0f0e31fc6942f20904e1f513b690b38c03449d90"
  },
  "tests/main3908_exp_public48_v1/f32step16/cases.json": {
    "bytes": 58691,
    "sha256": "546f02450f64bb9a761db8aacf03aaae820d07bb520d21924ff1bb5db467e9ea"
  },
  "tests/main3908_exp_public48_v1/f32step16/compare_component.py": {
    "bytes": 7900,
    "sha256": "59705ae64464b0a4031d65f8434707d4144cd79dcf8e3a780c27785c8664070e"
  },
  "tests/main3908_exp_public48_v1/f32step16/historical-source-lock.json": {
    "bytes": 7702,
    "sha256": "62a7f790617b7e3cf690d8c18395e61b1770244fb271f1f8e5d7065e6b89dd45"
  },
  "tests/main3908_exp_public48_v1/f32step16/native.py": {
    "bytes": 19097,
    "sha256": "0b26c2ea801d417165f4575e6124cb01831bbfe979e92fac9513a64a114702f0"
  },
  "tests/main3908_exp_public48_v1/f32step16/public_wire.py": {
    "bytes": 8160,
    "sha256": "506b327e0c9daf03703072f86811553055d63a5346a1cdf91007c4483545bfa5"
  },
  "tests/main3908_exp_public48_v1/f32step16/reader.py": {
    "bytes": 62144,
    "sha256": "a901d18ff29dd9c4ef5ba111b17e80d99b8c696408f9f719c44ca643c066e4d3"
  },
  "tests/main3908_exp_public48_v1/f32step16/source-lock.json": {
    "bytes": 1240,
    "sha256": "785d5174fc4cf5a52d46a54e3d3b14c8c29029f175a70f7c0005390504f2172a"
  },
  "tests/main3908_exp_public48_v1/f64step16/cases.json": {
    "bytes": 59298,
    "sha256": "052e9d9cacf2187b60041ed54c56e03ed464a921bd3540c6dfe525dd41a62e1e"
  },
  "tests/main3908_exp_public48_v1/f64step16/compare_component.py": {
    "bytes": 7874,
    "sha256": "fa833635549e8bf90970df98dd60f57de990ac8476ef900eb344614fd81a714a"
  },
  "tests/main3908_exp_public48_v1/f64step16/historical-source-lock.json": {
    "bytes": 5397,
    "sha256": "179e483eb3b7ea57e6d013733fa5e3810aaa4900bd758bf1cea126198044b591"
  },
  "tests/main3908_exp_public48_v1/f64step16/native.py": {
    "bytes": 19031,
    "sha256": "5325a6c8282fd9a5da04155722e2c37174665fd7d788986250194f3e75f0974b"
  },
  "tests/main3908_exp_public48_v1/f64step16/public_wire.py": {
    "bytes": 8160,
    "sha256": "506b327e0c9daf03703072f86811553055d63a5346a1cdf91007c4483545bfa5"
  },
  "tests/main3908_exp_public48_v1/f64step16/reader.py": {
    "bytes": 62094,
    "sha256": "4f0d896f56ce3b1a2c3e9b687438b98e618d7b42095980d21d83427e9488c547"
  },
  "tests/main3908_exp_public48_v1/f64step16/source-lock.json": {
    "bytes": 1234,
    "sha256": "dbe0002c3f5a14fed0676070461a58c385b013ec9d05bf664b83dbc230c8e8d4"
  },
  "tests/main3908_exp_public48_v1/forwarder-source-derivation.json": {
    "bytes": 886982,
    "sha256": "37bee217d039e20393447d465fe72b6855940cf45876c06bd900dc182fbd590e"
  },
  "tests/main3908_exp_public48_v1/historical-inputs.json": {
    "bytes": 50114,
    "sha256": "5103c8eaee4f06e4229a03e3e19b3fd5035aa4e2ab2e01fa1ef329d413c177fe"
  },
  "tests/main3908_exp_public48_v1/inline-source-derivation.json": {
    "bytes": 793987,
    "sha256": "99cf183d1c5b1f1e16c29dd8f79ecf28e679a2b53509ed235795a8e6be51d6fb"
  },
  "tests/main3908_exp_public48_v1/observe_resource.py": {
    "bytes": 8914,
    "sha256": "c6e0ee1e1dd2e9d1e4a4fabe9db85053261b1f34c70615314c84c51a286773d1"
  },
  "tests/main3908_exp_public48_v1/original16_source.py": {
    "bytes": 6455,
    "sha256": "737a78d00b3d01aaf015a84d0e4d9de0c6fe52ecbf57a532cbd277e971ca55e7"
  },
  "tests/main3908_exp_public48_v1/original16-source-provenance.json": {
    "bytes": 230048,
    "sha256": "1b946b7d50670a774702025637f58cbd500449b59046a471bb311e5d867147a4"
  },
  "tests/main3908_exp_public48_v1/original16/archive.py": {
    "bytes": 5494,
    "sha256": "8f312b0e1a99a303db70678416811bd5226cf038bec7db7c7f2b03081242fe02"
  },
  "tests/main3908_exp_public48_v1/original16/basis-resource.py": {
    "bytes": 7709,
    "sha256": "20b20146ed9bd14c3ebf2f82fe5dd0ac8ecfaa80d8bd3c21994a4ab673a71aa3"
  },
  "tests/main3908_exp_public48_v1/original16/basis-supervisor.py": {
    "bytes": 9586,
    "sha256": "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
  },
  "tests/main3908_exp_public48_v1/original16/build_admission.py": {
    "bytes": 13999,
    "sha256": "de132e28dd83a276a84bb7b4bd42ec937b3a4e357ada41ba08b80fc97dda5a6d"
  },
  "tests/main3908_exp_public48_v1/original16/cases.json": {
    "bytes": 50144,
    "sha256": "df2acae232d181da2bf6d40c51de05d15f662c472edfd8ec7fb3fb3910ec1e55"
  },
  "tests/main3908_exp_public48_v1/original16/compare.py": {
    "bytes": 49558,
    "sha256": "bc1d172e439dd392e6c2d1461aa9eeb416ca48862669054cc32cf8c2122d83bd"
  },
  "tests/main3908_exp_public48_v1/original16/contract.json": {
    "bytes": 44856,
    "sha256": "40019ba9745811895dc08bcfec131d7108a716db39da442faf07ff9be6d402fa"
  },
  "tests/main3908_exp_public48_v1/original16/controller.py": {
    "bytes": 13750,
    "sha256": "d0a98b4e83096b35e1da21f56bc44ab6674018b5cdff2149a207c720f10dd169"
  },
  "tests/main3908_exp_public48_v1/original16/native.py": {
    "bytes": 17044,
    "sha256": "7e9ca0b9e8060e2dc1c5d34b30b19526ba141503336702409b0a6f23cc534e89"
  },
  "tests/main3908_exp_public48_v1/original16/public_wire.py": {
    "bytes": 8001,
    "sha256": "718eb838bd5ad27dde5648963e42de51dfbd54ba37b5b205a746a76e797d6151"
  },
  "tests/main3908_exp_public48_v1/original16/README.md": {
    "bytes": 2025,
    "sha256": "9f3aa7264a7dfabe34ca8857cc882e7cd6dc3dcb4be5138df7ae1d70e4695aa3"
  },
  "tests/main3908_exp_public48_v1/original16/reference-observed/actual-provenance/adam-default-step-report.json": {
    "bytes": 2234928,
    "sha256": "afa35abf595e9ad5589265211a93e7f75bfc0891a93f1a2802fc986ebd5923b1"
  },
  "tests/main3908_exp_public48_v1/original16/reference-observed/actual-provenance/report.json": {
    "bytes": 17313,
    "sha256": "223aa833f62feb8b941671f45d02cf823d4930e5ef551615d2e07777367c0dc6"
  },
  "tests/main3908_exp_public48_v1/original16/reference-observed/process/request-intent.json": {
    "bytes": 676,
    "sha256": "2a73f3ade8f5d6ec8156e25f9ea7933a07ef4c13670e2f6fd62d7121b505845a"
  },
  "tests/main3908_exp_public48_v1/original16/reference-observed/process/runner.json": {
    "bytes": 1349,
    "sha256": "084d38614328bbf87e8071f777337fe9a98056a3604a7f05740ba5d6fcf4eade"
  },
  "tests/main3908_exp_public48_v1/original16/reference-observed/process/runner.stderr": {
    "bytes": 0,
    "sha256": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
  },
  "tests/main3908_exp_public48_v1/original16/reference-observed/process/runner.stdout": {
    "bytes": 230,
    "sha256": "471eb3f548c90a8c325f6f6be8b2af8af2d947ccccfab84afeb5c6c936bb7053"
  },
  "tests/main3908_exp_public48_v1/original16/reference-observed/report.json": {
    "bytes": 21790,
    "sha256": "6ce158446c010a693278f85c88697ee989d89cef228d9f3bcae8696a77aabcbe"
  },
  "tests/main3908_exp_public48_v1/original16/reference-source/collect.py": {
    "bytes": 5138,
    "sha256": "f3cb6af0898557762d9288f78383c2da2c40bc02c2a430f8135e82462bb58810"
  },
  "tests/main3908_exp_public48_v1/original16/reference-source/contract.json": {
    "bytes": 2847,
    "sha256": "0261d144cea88b5ce99745226d9ac24249709ce018799a8d9f53a7b9523afd30"
  },
  "tests/main3908_exp_public48_v1/original16/reference-source/driver.py": {
    "bytes": 7268,
    "sha256": "cac25ca549032e9313ec365397480fb5ae825353830874ae1e5160dfa3478627"
  },
  "tests/main3908_exp_public48_v1/original16/reference-source/run_reference.py": {
    "bytes": 8687,
    "sha256": "5a58168bc2c038bcde4b3ffe6278b5c8e1cff7e57abfa385a64d7558601371f6"
  },
  "tests/main3908_exp_public48_v1/original16/reference-source/source-index.json": {
    "bytes": 2708,
    "sha256": "eb90e9fc720ce47840aeb3d936481b146fc5127b2158ba52481c29aef8067821"
  },
  "tests/main3908_exp_public48_v1/original16/run_native.py": {
    "bytes": 7035,
    "sha256": "46da0f249e3fa103787916c8a6153360eed907d821c02f9f0bd2491b6ffd13f8"
  },
  "tests/main3908_exp_public48_v1/README.md": {
    "bytes": 2322,
    "sha256": "f465a2488959f7a7696b21ea3ea5ad5b1303776c3a9625d908ff7ee6323197e0"
  },
  "tests/main3908_exp_public48_v1/reference.py": {
    "bytes": 10784,
    "sha256": "dcc2e0ee2d7bc4a11e8e19ce3b9d2577cc5253636cfa87ed8d49157a4a9fab1d"
  },
  "tests/main3908_exp_public48_v1/run_native.py": {
    "bytes": 8107,
    "sha256": "4168d517c93cd04380f061c27f1f6701580a41d96ad6980f8763702fcc4d6569"
  },
  "tests/main3908_exp_public48_v1/source-provenance.json": {
    "bytes": 300492,
    "sha256": "8512b4c23eae36897e71f68afc416424eace14c953ae5fbdeefaff8d6d28f9c8"
  },
  "tools/current_runtime/linker_image16_object_stream_native_v1/behavior.py": {
    "bytes": 15525,
    "sha256": "bf5dfe3a1b45d311cd6b12c3e7375ff23958e0781d9fa266111b41f8c97b9d79"
  },
  "tools/current_runtime/linker_image16_object_stream_native_v1/build.py": {
    "bytes": 7536,
    "sha256": "38aac20307be091c15b45dccea60a3b47ce42724264e845877b4c0c833a78d77"
  },
  "tools/current_runtime/linker_image16_object_stream_native_v1/cases.py": {
    "bytes": 7362,
    "sha256": "9242f7c0d2eebc18e8fbac302c96c61b618e2e33767646308ee2defa2e58c729"
  },
  "tools/current_runtime/linker_image16_object_stream_native_v1/common.py": {
    "bytes": 5631,
    "sha256": "694afcb5159380dcf8c91ab6cbc28202f07e2a7c79c088ecc398029a3160ced7"
  },
  "tools/current_runtime/linker_image16_object_stream_native_v1/contract.json": {
    "bytes": 43491,
    "sha256": "f59fccc26709ddc851e931684cf359f863809a16887859c69ecbf394fc346138"
  },
  "tools/current_runtime/linker_image16_object_stream_native_v1/evidence.py": {
    "bytes": 10403,
    "sha256": "8449d4d0b50c039bb3c99374e9f4dae4313ffe2fb7beafb7497202edc8b2a3bf"
  },
  "tools/current_runtime/linker_image16_object_stream_native_v1/fixtures.json": {
    "bytes": 14001,
    "sha256": "1a1c7a764adf61e56f4a1889e584a6230e1e6b8ee5ac5c1e2f18dcfab085b2b3"
  },
  "tools/current_runtime/linker_image16_object_stream_native_v1/README.md": {
    "bytes": 7746,
    "sha256": "1e410fa391f4e090c225480f399f0fd3789cdb040169e422a21ad4a5c7045bf3"
  },
  "tools/current_runtime/linker_image16_object_stream_native_v1/run.py": {
    "bytes": 17455,
    "sha256": "b4c3a0d32c42ac63c869d612ed2f3b32bdb574d03e1e4125c5a1ad581e2161e7"
  },
  "tools/current_runtime/linker_image16_object_stream_v1/candidate.hepta": {
    "bytes": 310378,
    "sha256": "d3f1fb0d584b07e3a4406082268e04597a4a83aa914743c57858ef282896924b"
  },
  "tools/current_runtime/linker_image16_object_stream_v1/compose.py": {
    "bytes": 6551,
    "sha256": "f438b1138165a1b57491e38fc43ff3b86b3b9de8cec24d66ee15a9c499b17ae5"
  },
  "tools/current_runtime/linker_image16_object_stream_v1/contract.json": {
    "bytes": 4011,
    "sha256": "deb1e81fefc88d30f1010dd6a75e41bfb0aaa219dcfa48124c23ed5e94d477e3"
  },
  "tools/current_runtime/linker_image16_object_stream_v1/README.md": {
    "bytes": 8111,
    "sha256": "1def6aa674ddba5d62f08186b911fcebce70038a5d622fc1facf213a4db7203f"
  },
  "tools/current_runtime/main3777_streamed_linker_native_v1/historical-qualification/artifacts.json": {
    "bytes": 787,
    "sha256": "c9169613648845e161c3397d0a54a0c09beb88f824a68aaf37ded35c65321f37"
  },
  "tools/current_runtime/main3777_streamed_linker_native_v1/historical-qualification/behavior.json": {
    "bytes": 199010,
    "sha256": "bd17df2f0a99652aa8d30129df8a86e05047ea2321864f059df00ba4a744f9aa"
  },
  "tools/current_runtime/main3777_streamed_linker_native_v1/historical-qualification/comparison.json": {
    "bytes": 184461,
    "sha256": "a00ff16f4c20a45765744d87cb305549e4717be746c9bbe3c6757d7c10e08bbe"
  },
  "tools/current_runtime/main3777_streamed_linker_native_v1/historical-qualification/complete_transport_receipt.json": {
    "bytes": 480945,
    "sha256": "a159c1fbf6a051882cf47f65aa69e13038d084671bec548235fe1e62028efaf8"
  },
  "tools/current_runtime/main3777_streamed_linker_native_v1/historical-qualification/jobs.json": {
    "bytes": 4972,
    "sha256": "3039b15b6ec378e577daecb5d8b51dc61ef4444e9655c1c81ce3736221c93704"
  },
  "tools/current_runtime/main3777_streamed_linker_native_v1/historical-qualification/objects/entry.json": {
    "bytes": 18439,
    "sha256": "0becf322038ecf34dcaa944615f539d22231a6c741f689aa4bd07969646310e0"
  },
  "tools/current_runtime/main3777_streamed_linker_native_v1/historical-qualification/objects/leaf.json": {
    "bytes": 1486,
    "sha256": "60a2f90adea0a5bbaaa3bc46d75d4c93bf425e6d7cdbd0c5c2f7fc8d0322694d"
  },
  "tools/current_runtime/main3777_streamed_linker_native_v1/historical-qualification/objects/tail-32767.json": {
    "bytes": 47808,
    "sha256": "cb8f0f188f564ab64a464a075a6ae02d66d8b3aed70ef0594fa2b0123d12d273"
  },
  "tools/current_runtime/main3777_streamed_linker_native_v1/historical-qualification/objects/tail-32768.json": {
    "bytes": 47948,
    "sha256": "2d4fbbac82d43ef3f648dbbec2900ccd213437d9c1621d5e7f0dac0a492694d5"
  },
  "tools/current_runtime/main3777_streamed_linker_native_v1/historical-qualification/objects/tail-32769.json": {
    "bytes": 48088,
    "sha256": "a0e237036a967d07a45b48b4211a48b6b7c6b0fcd0a285252159bcc4ed2effb1"
  },
  "tools/current_runtime/main3777_streamed_linker_native_v1/historical-qualification/objects/worker-0.json": {
    "bytes": 380822,
    "sha256": "06f36c47c0c7b58e87b7d8f6814ab8d3782b27fe1f345bffa33e5df842bb490f"
  },
  "tools/current_runtime/main3777_streamed_linker_native_v1/historical-qualification/objects/worker-1.json": {
    "bytes": 380822,
    "sha256": "f5b987f3fc3167e0977ac147c8d019c063536f24ef573a65e5337a013c9d308c"
  },
  "tools/current_runtime/main3777_streamed_linker_native_v1/historical-qualification/objects/worker-10.json": {
    "bytes": 380828,
    "sha256": "adb49bd5cf565f0c12842cf739ab258999fa2c9c20977b9a075d8da65ce5db69"
  },
  "tools/current_runtime/main3777_streamed_linker_native_v1/historical-qualification/objects/worker-11.json": {
    "bytes": 380828,
    "sha256": "2b186d46e2a999a1d4f4a6eca4dbef77d415d036ddf01ce8c1bab5f51947e571"
  },
  "tools/current_runtime/main3777_streamed_linker_native_v1/historical-qualification/objects/worker-2.json": {
    "bytes": 380822,
    "sha256": "7fc6d2e47f0a22073e89dbeaddff1a9aeef2abe7b6ba3996ebad36300b7b291a"
  },
  "tools/current_runtime/main3777_streamed_linker_native_v1/historical-qualification/objects/worker-3.json": {
    "bytes": 380822,
    "sha256": "be0a2cad3069529746f7545f2e22c8a22e58487ab9166adc74402710d877746d"
  },
  "tools/current_runtime/main3777_streamed_linker_native_v1/historical-qualification/objects/worker-4.json": {
    "bytes": 380822,
    "sha256": "d2db2a3187dbb69934db5097d46ea369504ee4ed76e1be28b574179252a212a1"
  },
  "tools/current_runtime/main3777_streamed_linker_native_v1/historical-qualification/objects/worker-5.json": {
    "bytes": 380822,
    "sha256": "83663fcbd02089059ec318e31361ff430ac9a266cf4d866fb97720c27542a477"
  },
  "tools/current_runtime/main3777_streamed_linker_native_v1/historical-qualification/objects/worker-6.json": {
    "bytes": 380822,
    "sha256": "ffff3b3d4e32707fc836ac3b8422ff73ee284331a1bcb6b091066be51bf3345b"
  },
  "tools/current_runtime/main3777_streamed_linker_native_v1/historical-qualification/objects/worker-7.json": {
    "bytes": 380822,
    "sha256": "6f8ec5e700fd21af9bf03155027361a8f3cb13a03d0370b3a975724aed5c5dbb"
  },
  "tools/current_runtime/main3777_streamed_linker_native_v1/historical-qualification/objects/worker-8.json": {
    "bytes": 380822,
    "sha256": "ca04b3dcec67e316ba8eaee78f52e8260f99c649680687038e093b20f517c0d9"
  },
  "tools/current_runtime/main3777_streamed_linker_native_v1/historical-qualification/objects/worker-9.json": {
    "bytes": 380822,
    "sha256": "51f3c9700a1917a219ff467de921b960aa59efe6276c267490a5b127d7f329a0"
  },
  "tools/current_runtime/main3777_streamed_linker_native_v1/historical-qualification/objects/wrong-abi-leaf.json": {
    "bytes": 1485,
    "sha256": "cdd5354bc89c3c2ac35c84b909e35f32b491061175a430f42b4658957035011e"
  },
  "tools/current_runtime/main3777_streamed_linker_native_v1/historical-qualification/run.json": {
    "bytes": 13754,
    "sha256": "78fa106647c79ddcc23eff163b5880b350e63ff87a6b886b70f7680c71b631d5"
  },
  "tools/current_runtime/main3777_streamed_linker_native_v1/historical-qualification/source.json": {
    "bytes": 164752,
    "sha256": "1eac9f4c898f82cc8a3cf6da25060a5cfc7f9081c1780679a2cf730f7653c34f"
  },
  "tools/current_runtime/main3777_streamed_linker_native_v1/historical-qualification/whole_log.log": {
    "bytes": 798342,
    "sha256": "6f027fd3aeff8fd45fd09937c23aa366b58172f71999a2b661ba4eb8759b9fbd"
  },
  "tools/current_runtime/main3870_wide_adam_source_v1/source/aggregate.part-0.hepta": {
    "bytes": 3000000,
    "sha256": "8119dd2739265294bf40f7e001349c9d946b872cb4401552aa6d8fed6fa41627"
  },
  "tools/current_runtime/main3870_wide_adam_source_v1/source/aggregate.part-1.hepta": {
    "bytes": 3000000,
    "sha256": "b452478fbf89e0c8865964d3bdcf21d991003df0a64505ddf5e0017bbee186bc"
  },
  "tools/current_runtime/main3870_wide_adam_source_v1/source/aggregate.part-2.hepta": {
    "bytes": 3000000,
    "sha256": "ed88f8efbb05a7a0d1eae24f6d5862d4e8c21b26aedff67af71852ef28295114"
  },
  "tools/current_runtime/main3870_wide_adam_source_v1/source/aggregate.part-3.hepta": {
    "bytes": 3000000,
    "sha256": "01b8265bcc74a24b89ce85d16128bcb11a04d9834bef94b161c1d0692f9c3ec6"
  },
  "tools/current_runtime/main3870_wide_adam_source_v1/source/aggregate.part-4.hepta": {
    "bytes": 638503,
    "sha256": "a0af0c235a1edbe6e42e90ef057a29b7848badeed061caca9d6618a33d7fb46e"
  },
  "tools/current_runtime/main3884_call_forwarders_native_v1/archive.py": {
    "bytes": 13852,
    "sha256": "d40a31447b7fe040af9d56e787b0e31f1df0e2e837e4cc340c561a61062d0270"
  },
  "tools/current_runtime/main3884_call_forwarders_native_v1/common.py": {
    "bytes": 6306,
    "sha256": "39ade6bcba4686e86e77b5c7f32d1608e564208114a3edde09b25e602da435a8"
  },
  "tools/current_runtime/main3884_call_forwarders_native_v1/contract.json": {
    "bytes": 180629,
    "sha256": "311c6082e025d74f4678661954ead455a9c98e0f997ed1b78b2328ee6f1ca206"
  },
  "tools/current_runtime/main3884_call_forwarders_preflight_v1/input-pins.json": {
    "bytes": 45147,
    "sha256": "d513d477723900755cfa4704b29c2a48535575c50c0fcdcb9ed676c36ee0cf55"
  },
  "tools/current_runtime/main3884_call_forwarders_preflight_v1/verify.py": {
    "bytes": 22433,
    "sha256": "0bdf1ecc8a297ed97df7d375f584f046c68ae6585e99007c7b0c934e9616de61"
  },
  "tools/current_runtime/main3884_call_forwarders_source_v1/build_portable.py": {
    "bytes": 18770,
    "sha256": "d5bf98ca77428f406e35b99d12726f90e19d7fd80a1f75c2038c6ac4555b0e20"
  },
  "tools/current_runtime/main3884_call_forwarders_source_v1/checkers/basis-dense-builder.py": {
    "bytes": 18770,
    "sha256": "46cd0f9365409c04cec2d79c4154183febd50e386aa47b72d9db607050d1bb71"
  },
  "tools/current_runtime/main3884_call_forwarders_source_v1/checkers/basis-source-checker.py": {
    "bytes": 9493,
    "sha256": "9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7"
  },
  "tools/current_runtime/main3884_call_forwarders_source_v1/checkers/basis-ssa-slot-checker.py": {
    "bytes": 3762,
    "sha256": "512b3ae595821ba00ad3229407495352390ae18e96e29189baa057a95fdedae7"
  },
  "tools/current_runtime/main3884_call_forwarders_source_v1/complete-plan.json": {
    "bytes": 2410378,
    "sha256": "8828c64b82d0069e29112ad7873afe4820389ff8bca17478b3e07085145c4e4b"
  },
  "tools/current_runtime/main3884_call_forwarders_source_v1/compose.js": {
    "bytes": 19722,
    "sha256": "5363e4a017f7575caaa0376009b3ef68fa5be9d0a59c8ffaf56a89c487af5b52"
  },
  "tools/current_runtime/main3884_call_forwarders_source_v1/compose.py": {
    "bytes": 24071,
    "sha256": "ed05e0f2b7074be0d01d50c98db0dd356e75fa86c1f3339232da77ba2534338e"
  },
  "tools/current_runtime/main3884_call_forwarders_source_v1/composition-report.json": {
    "bytes": 3255222,
    "sha256": "ccabd03ee82612fafc0e932cbada14a8a2ea15edecce353388a80b56c09c2c71"
  },
  "tools/current_runtime/main3884_call_forwarders_source_v1/derive.js": {
    "bytes": 10214,
    "sha256": "60a50c30b4530317afebec52fa750674f09fcde4d2a66ad61d15f6779d144fdf"
  },
  "tools/current_runtime/main3884_call_forwarders_source_v1/facts.json": {
    "bytes": 3886216,
    "sha256": "0ba26d659c82a16c3c64ef6c4883be4931a902030f28e264eaea6e66c6f630d6"
  },
  "tools/current_runtime/main3884_call_forwarders_source_v1/manifest.json": {
    "bytes": 12907,
    "sha256": "fc8d423c9a749f6c99349dbd28dd70a402d2365fbf99b110c8325b84bb2a54c9"
  },
  "tools/current_runtime/main3884_call_forwarders_source_v1/model.json": {
    "bytes": 2615529,
    "sha256": "13b9922702c47c2ed0a44f8e2058b310a51b1a5459c5a349f218cba82b2bd288"
  },
  "tools/current_runtime/main3884_call_forwarders_source_v1/parent-facts.json": {
    "bytes": 3853553,
    "sha256": "3e283b7b43769bf114bc6eac8c7db5faf0fa3efde36b9aa59763638e317341b5"
  },
  "tools/current_runtime/main3884_call_forwarders_source_v1/parent-inputs.json": {
    "bytes": 25862,
    "sha256": "7e4ac8a1e0a77accbbcbfc025d2f26a0629b6d74b6ee93484f90a1aa7e7c5ee1"
  },
  "tools/current_runtime/main3884_call_forwarders_source_v1/parent-plan.json": {
    "bytes": 2384103,
    "sha256": "c70324e647f063d3f83209339c9b945be3ac49958b815835bc63e73a864ff207"
  },
  "tools/current_runtime/main3884_call_forwarders_source_v1/partition.py": {
    "bytes": 12496,
    "sha256": "2c467533a79976f7e44ca9bde0b69610b8db0e6b70c33a33d3ab7f5d427b075a"
  },
  "tools/current_runtime/main3884_call_forwarders_source_v1/prepare.py": {
    "bytes": 13472,
    "sha256": "2514241369dc8ca04b8092dd4e80317a593ef1c69ac39a396f7ca3001400e6dd"
  },
  "tools/current_runtime/main3884_call_forwarders_source_v1/README.md": {
    "bytes": 6829,
    "sha256": "47d36d1b059f9c03ac23a3cfaa55992b92dc6d24bb5848b7d3ee40e7f3a71fdf"
  },
  "tools/current_runtime/main3884_call_forwarders_source_v1/source-index.json": {
    "bytes": 3519,
    "sha256": "44f09b56448466136b08632a0d802160fd753382e990a9237455cbbcd030b241"
  },
  "tools/current_runtime/main3884_call_forwarders_source_v1/source-lock.json": {
    "bytes": 14227,
    "sha256": "2369ed1ed03f36b650d2579ecd3a1ca9e0c57ff800f37da1cff0284dc4ce2ac1"
  },
  "tools/current_runtime/main3884_call_forwarders_source_v1/source/aggregate.part-0.hepta": {
    "bytes": 3000000,
    "sha256": "d0b4c4e550501fd3b4e02bfcb077fa52a1d33089f6512380032631cdc4097ce1"
  },
  "tools/current_runtime/main3884_call_forwarders_source_v1/source/aggregate.part-1.hepta": {
    "bytes": 3000000,
    "sha256": "5eabc4267350b915a92b9268cdc8343fe0188c166deebe2156b8f3bb16b85a45"
  },
  "tools/current_runtime/main3884_call_forwarders_source_v1/source/aggregate.part-2.hepta": {
    "bytes": 3000000,
    "sha256": "4d9c54b2074c8502890e5658dd7807c318b19ae3affaee30e9a57dd60ee33f1e"
  },
  "tools/current_runtime/main3884_call_forwarders_source_v1/source/aggregate.part-3.hepta": {
    "bytes": 3000000,
    "sha256": "4ab931644b2606c8730d3ba68265aad5167ac603a9ab29a6628a22c45f616781"
  },
  "tools/current_runtime/main3884_call_forwarders_source_v1/source/aggregate.part-4.hepta": {
    "bytes": 839315,
    "sha256": "2bb3f9dd6dba3e3c3201eae56de95a551340d9db3385ddfa5ce805c661843dc9"
  },
  "tools/current_runtime/main3884_call_forwarders_source_v1/units/main_callforward_3908_v1_00.hepta": {
    "bytes": 169231,
    "sha256": "c1c112d1f05550b71c1f70a96d88d2ed2b6c6602cf5d94412fc9d8a711bfbff3"
  },
  "tools/current_runtime/main3884_call_forwarders_source_v1/units/main_callforward_3908_v1_01.hepta": {
    "bytes": 178399,
    "sha256": "f1e9abe4e1c68456bb343f38983267c4e3f4b308328b68121a5ece50e8e773e9"
  },
  "tools/current_runtime/main3884_call_forwarders_source_v1/units/main_callforward_3908_v1_02.hepta": {
    "bytes": 130649,
    "sha256": "be1b861cf91b2eaa09110b7638c4c0ed6cd9ba67f18e7f1142af6f8b90c59cbd"
  },
  "tools/current_runtime/main3884_call_forwarders_source_v1/units/main_callforward_3908_v1_03.hepta": {
    "bytes": 145010,
    "sha256": "0f7791461cc8fd8101f6bfa15585070989c520e284aef4b9db5ede5abcf280b7"
  },
  "tools/current_runtime/main3884_call_forwarders_source_v1/units/main_callforward_3908_v1_04.hepta": {
    "bytes": 193639,
    "sha256": "6e1ce609476dc7721d4bd8c29e65314b065d5721db3573562d87d2d47007d907"
  },
  "tools/current_runtime/main3884_call_forwarders_source_v1/units/main_callforward_3908_v1_05.hepta": {
    "bytes": 201575,
    "sha256": "64f8e45328ddf6db965cf6068b572ecd57097efe1313cb1c957c49d87d73e3ae"
  },
  "tools/current_runtime/main3884_call_forwarders_source_v1/units/main_callforward_3908_v1_06.hepta": {
    "bytes": 202771,
    "sha256": "ff7370392d3f33b48ffc1f5062d883d9b13482e6a3a54af7a4850b0614c78725"
  },
  "tools/current_runtime/main3884_call_forwarders_source_v1/units/main_callforward_3908_v1_07.hepta": {
    "bytes": 164370,
    "sha256": "910cd38eb3305bbc8c5ae7ab8028094fd6f0aaaa1e0848503e4b4d005e80a589"
  },
  "tools/current_runtime/main3884_call_forwarders_source_v1/units/main_callforward_3908_v1_08.hepta": {
    "bytes": 224122,
    "sha256": "599ae672bee4f5162c25c49332f516d1230a2cf54adf02b6752dd8dcb7204c58"
  },
  "tools/current_runtime/main3884_call_forwarders_source_v1/units/main_callforward_3908_v1_09.hepta": {
    "bytes": 203073,
    "sha256": "fcc5d6d550edaae9987519f7e0ee556d71fa68c9bc3ae088038a4c5027851093"
  },
  "tools/current_runtime/main3884_call_forwarders_source_v1/units/main_callforward_3908_v1_10.hepta": {
    "bytes": 165109,
    "sha256": "ee9add1b99f2e80a5004aa7e4728cb442b28d85127bbe7e9bb5215d57b90bb13"
  },
  "tools/current_runtime/main3884_call_forwarders_source_v1/units/main_callforward_3908_v1_11.hepta": {
    "bytes": 170449,
    "sha256": "df204150443225b98537d15ec157ae9b08196e55ff37fe70c8b10137bc465aef"
  },
  "tools/current_runtime/main3884_call_forwarders_source_v1/units/main_callforward_3908_v1_12.hepta": {
    "bytes": 234586,
    "sha256": "c120331ccd7b9e266116349f376f71cfc68b8d347c97d572ace97e34a77eae92"
  },
  "tools/current_runtime/main3884_call_forwarders_source_v1/units/main_callforward_3908_v1_13.hepta": {
    "bytes": 224980,
    "sha256": "574a0ab047d4a56d62031073b3b6c221c09c7ccb1dc1c64a0b2c860baed9b426"
  },
  "tools/current_runtime/main3884_call_forwarders_source_v1/units/main_callforward_3908_v1_14.hepta": {
    "bytes": 203680,
    "sha256": "f4399d521d9dda366b4ab0a4ecfe3529264fbb59e1d16a0fd0d0eb4d74bf393a"
  },
  "tools/current_runtime/main3884_call_forwarders_source_v1/units/main_callforward_3908_v1_15.hepta": {
    "bytes": 229429,
    "sha256": "31c44e157eff2591aaab347ca3ca95a32c665eee486e0dd20f3deac91fca9f38"
  },
  "tools/current_runtime/main3884_call_forwarders_source_v1/units/main_callforward_3908_v1_16.hepta": {
    "bytes": 230115,
    "sha256": "18eb6d3deee51766eeec773fb97ebd7771d6dcb6bcc4470a2586a6c6866a88b3"
  },
  "tools/current_runtime/main3884_call_forwarders_source_v1/units/main_callforward_3908_v1_17.hepta": {
    "bytes": 218066,
    "sha256": "9d3c00f64820fd27c41204e70040e901970881b5028197f3a663394999a5dfdf"
  },
  "tools/current_runtime/main3884_call_forwarders_source_v1/units/main_callforward_3908_v1_18.hepta": {
    "bytes": 214088,
    "sha256": "48b96b1dc27072b2b4e56a3d82be7db8b2dabbf98dac28341edc45a1439e9d9c"
  },
  "tools/current_runtime/main3884_call_forwarders_source_v1/units/main_callforward_3908_v1_19.hepta": {
    "bytes": 238687,
    "sha256": "aa7536427745290158955f36c15befa38e495a0cd48aa7e54def64c0ad3afe0e"
  },
  "tools/current_runtime/main3884_call_forwarders_source_v1/units/main_callforward_3908_v1_20.hepta": {
    "bytes": 224932,
    "sha256": "79e4caa05718f5e630b9ceac0569a90e960e8c14c08cbbb16127cef4f5255702"
  },
  "tools/current_runtime/main3884_call_forwarders_source_v1/units/main_callforward_3908_v1_21.hepta": {
    "bytes": 221093,
    "sha256": "bdb252b59f232f6dfc0bc3b343bf131769584a7c307543085fdbc3de3431eae1"
  },
  "tools/current_runtime/main3884_call_forwarders_source_v1/units/main_callforward_3908_v1_22.hepta": {
    "bytes": 223567,
    "sha256": "e4c45a80c8f3af7fbe41a426b2a575c9d10920f6a2e4cbbff3eb3208b734c89c"
  },
  "tools/current_runtime/main3884_call_forwarders_source_v1/units/main_callforward_3908_v1_23.hepta": {
    "bytes": 207748,
    "sha256": "223428aeb3743c01452c5cc89d5ccaf7822a3985fbcd3bedb84ec6cc77db7c17"
  },
  "tools/current_runtime/main3884_call_forwarders_source_v1/units/main_callforward_3908_v1_24.hepta": {
    "bytes": 198453,
    "sha256": "19e1af141c8b7fea62a79fb61d5b7bc0cad5b333a5d09938b72839079af6b37e"
  },
  "tools/current_runtime/main3884_call_forwarders_source_v1/units/main_callforward_3908_v1_25.hepta": {
    "bytes": 233438,
    "sha256": "9d477cff5e086e840cdd5182eafcaafbc5e8d321357dd04efad453f637a60947"
  },
  "tools/current_runtime/main3884_call_forwarders_source_v1/units/main_callforward_3908_v1_26.hepta": {
    "bytes": 211286,
    "sha256": "16f27e20c3b25bcf0e936a563db46cff8fbca4c276b82f0ff113bba70660362d"
  },
  "tools/current_runtime/main3884_call_forwarders_source_v1/units/main_callforward_3908_v1_27.hepta": {
    "bytes": 225244,
    "sha256": "5af6e8690b4cf7c55ae1abdfe83d807389babfa3f5cda64b2b0830dbdb55c5bf"
  },
  "tools/current_runtime/main3884_call_forwarders_source_v1/units/main_callforward_3908_v1_28.hepta": {
    "bytes": 266312,
    "sha256": "13d78d2898dd545210c43a655cb0d05dd737168ecb539f156d5379e2bfabaca2"
  },
  "tools/current_runtime/main3884_call_forwarders_source_v1/units/main_callforward_3908_v1_29.hepta": {
    "bytes": 221914,
    "sha256": "619fff60804168652a87c12a45cf4e36092940ea8b924b240ae10504b77b6ce7"
  },
  "tools/current_runtime/main3884_call_forwarders_source_v1/units/main_callforward_3908_v1_30.hepta": {
    "bytes": 250317,
    "sha256": "82e4b7cd15aa427d4e2308624d29bb3500c0d7e416366d502226da4c9ca47c7b"
  },
  "tools/current_runtime/main3884_call_forwarders_source_v1/units/main_callforward_3908_v1_31.hepta": {
    "bytes": 224135,
    "sha256": "c4436ef6ed0e829db2f9fbfa77e1a2fb1377259061730d4eb54ccdc0980ec9c2"
  },
  "tools/current_runtime/main3884_call_forwarders_source_v1/units/main_callforward_3908_v1_32.hepta": {
    "bytes": 235109,
    "sha256": "7398dab2ebc73de5eddfe58e475ab1892ae19ac71926971cf3bfc36f1461747b"
  },
  "tools/current_runtime/main3884_call_forwarders_source_v1/units/main_callforward_3908_v1_33.hepta": {
    "bytes": 242325,
    "sha256": "2b049714ebc9d9d38fdb78f7a97d04bf3af1b42b1222043b029f7d060d412e79"
  },
  "tools/current_runtime/main3884_call_forwarders_source_v1/units/main_callforward_3908_v1_34.hepta": {
    "bytes": 218270,
    "sha256": "c340fbca8a77d2f84685f3e4391bbdf315b327eaa605090304703a2470d31066"
  },
  "tools/current_runtime/main3884_call_forwarders_source_v1/units/main_callforward_3908_v1_35.hepta": {
    "bytes": 221610,
    "sha256": "f57a39f8c3fbe2de584d9caddab40b534776e446af38c2f060bcd314f72f666a"
  },
  "tools/current_runtime/main3884_call_forwarders_source_v1/units/main_callforward_3908_v1_36.hepta": {
    "bytes": 206309,
    "sha256": "88242931a623149080ab2b9291f60946c80544edfefe981d217b55162aa001ae"
  },
  "tools/current_runtime/main3884_call_forwarders_source_v1/units/main_callforward_3908_v1_37.hepta": {
    "bytes": 210231,
    "sha256": "a35d629459c42eec9d2fab641088f32a5c395d5e0ba219168ee878be18be2b03"
  },
  "tools/current_runtime/main3884_call_forwarders_source_v1/units/main_callforward_3908_v1_38.hepta": {
    "bytes": 228843,
    "sha256": "812d0f0ee2265813f34d01432f254218a5888570ac9210db6be41820d7df396e"
  },
  "tools/current_runtime/main3884_call_forwarders_source_v1/units/main_callforward_3908_v1_39.hepta": {
    "bytes": 230015,
    "sha256": "4bea924c68f9b0a09a0c21d817d690c298c269af522c0baa7f08f62b3b21c138"
  },
  "tools/current_runtime/main3884_call_forwarders_source_v1/units/main_callforward_3908_v1_40.hepta": {
    "bytes": 227526,
    "sha256": "9fd4a93721ae2b618f324e658ac087e2976dacb036d6778e0b2ed8e1c7960e63"
  },
  "tools/current_runtime/main3884_call_forwarders_source_v1/units/main_callforward_3908_v1_41.hepta": {
    "bytes": 234701,
    "sha256": "b83c6bf10d748e876935ac6b42b4e2e5fdb6b7466d27ce7b73c8abc22db8f44f"
  },
  "tools/current_runtime/main3884_call_forwarders_source_v1/units/main_callforward_3908_v1_42.hepta": {
    "bytes": 218064,
    "sha256": "1b6e50a569a9880ee55938ae00c382fdb847e10507e10f51be8da20e6af53595"
  },
  "tools/current_runtime/main3884_call_forwarders_source_v1/units/main_callforward_3908_v1_43.hepta": {
    "bytes": 214428,
    "sha256": "de4629421b58b9d7ce07493a529917a0db1d4b8a573ba9b3539e00b43e8d0942"
  },
  "tools/current_runtime/main3884_call_forwarders_source_v1/units/main_callforward_3908_v1_44.hepta": {
    "bytes": 218778,
    "sha256": "7d667a0493ef0fbcffd655307e6e63bfa9c41108b87cfbea79be7d03ba601756"
  },
  "tools/current_runtime/main3884_call_forwarders_source_v1/units/main_callforward_3908_v1_45.hepta": {
    "bytes": 279589,
    "sha256": "f21db9d6d51d9dd126baa686af1582dce493934459b1aef96e15a4cd5818f224"
  },
  "tools/current_runtime/main3884_call_forwarders_source_v1/units/main_callforward_3908_v1_46.hepta": {
    "bytes": 276297,
    "sha256": "1639b99aff94c54c3faaef2d97f7cfd285d0ffeedc80890c3ec8c0add7586ff0"
  },
  "tools/current_runtime/main3884_call_forwarders_source_v1/units/main_callforward_3908_v1_47.hepta": {
    "bytes": 287398,
    "sha256": "41ca0211490780958e1d03c4eff4fb1be9fa6189a2274418fa4e2826eab67750"
  },
  "tools/current_runtime/main3884_call_forwarders_source_v1/units/main_callforward_3908_v1_48.hepta": {
    "bytes": 241452,
    "sha256": "7b272d891594a2b700e0e257f6aee61679ad4a7d336b4a781dacc4b2e6148136"
  },
  "tools/current_runtime/main3884_call_forwarders_source_v1/units/main_callforward_3908_v1_49.hepta": {
    "bytes": 211980,
    "sha256": "62db5649960ef7bb5a60ecbb0dddc64b73ec537b364757d93cb43d325d0b8379"
  },
  "tools/current_runtime/main3884_call_forwarders_source_v1/units/main_callforward_3908_v1_50.hepta": {
    "bytes": 228255,
    "sha256": "fe2381bcc0753869a8b24090ab8f397903dfb56406f09fc670ae3291722dfb7f"
  },
  "tools/current_runtime/main3884_call_forwarders_source_v1/units/main_callforward_3908_v1_51.hepta": {
    "bytes": 233816,
    "sha256": "2964839a55f40516852af8bc89097154897e39eb1162951e03ec2d90035d4301"
  },
  "tools/current_runtime/main3884_call_forwarders_source_v1/units/main_callforward_3908_v1_52.hepta": {
    "bytes": 257507,
    "sha256": "54791bdf217f8078e0bcac97be3e5d861aa582424a2a321b211d07498cbb622a"
  },
  "tools/current_runtime/main3884_call_forwarders_source_v1/units/main_callforward_3908_v1_53.hepta": {
    "bytes": 260837,
    "sha256": "9c5c1947ec37be1f1d93d961d5f2c433c17ae2e4aa271d5288ed84a83357ace6"
  },
  "tools/current_runtime/main3884_call_forwarders_source_v1/units/main_callforward_3908_v1_54.hepta": {
    "bytes": 259686,
    "sha256": "0d71586ffe929ca2fbc024504c9a0bf39116e409804f0f6098394fce534b6bd7"
  },
  "tools/current_runtime/main3884_call_forwarders_source_v1/units/main_callforward_3908_v1_55.hepta": {
    "bytes": 266800,
    "sha256": "4697dbcea4c723ae4a623f5ae18e99238c56e4838370aa75d8d40484b00f2567"
  },
  "tools/current_runtime/main3884_call_forwarders_source_v1/units/main_callforward_3908_v1_56.hepta": {
    "bytes": 299673,
    "sha256": "40cf810aef94d1b957df586e6c04bc0f02a378194a53e0a4e57c48c94d115b56"
  },
  "tools/current_runtime/main3884_call_forwarders_source_v1/units/main_callforward_3908_v1_57.hepta": {
    "bytes": 324340,
    "sha256": "dd5a6230c05676da03b60a8d75bbaf9dbf320c3ea77f859910843c8de24e833a"
  },
  "tools/current_runtime/main3884_call_forwarders_source_v1/units/main_callforward_3908_v1_58.hepta": {
    "bytes": 224610,
    "sha256": "ec34864ed3ada441a02d15994f5593371207ca0cfc6cdad1320edeb11ad429cc"
  },
  "tools/current_runtime/main3884_call_forwarders_source_v1/units/main_callforward_3908_v1_59.hepta": {
    "bytes": 128811,
    "sha256": "999b60ef365ca8155f30278b18efcbe237f5e7d8e7ea98b29c33692417155005"
  },
  "tools/current_runtime/main3884_call_forwarders_source_v1/units/main_callforward_3908_v1_60.hepta": {
    "bytes": 156891,
    "sha256": "2e3e60496a5448eef124fb95d8358c8957d088ddaa8e513bafff362c60bbaa90"
  },
  "tools/current_runtime/main3884_call_forwarders_source_v1/units/main_callforward_3908_v1_61.hepta": {
    "bytes": 50146,
    "sha256": "62e3715d65e4cc4e7653babe77d1b5dad8a62fd9374bb2ae8688d5366e9fa946"
  },
  "tools/current_runtime/main3884_call_forwarders_source_v1/units/owners.hepta": {
    "bytes": 26483,
    "sha256": "09274f88c68676e369501fbd3883a1799bea857786e6a962dfb8dfb4b177cc19"
  },
  "tools/current_runtime/main3884_call_forwarders_source_v1/units/rng03.hepta": {
    "bytes": 23515,
    "sha256": "7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865"
  },
  "tools/current_runtime/main3884_step64_preflight_v1/input-pins.json": {
    "bytes": 25375,
    "sha256": "20bb0ef1e90a7a1ac5bfc27dc02fcbcc8e008c0f785903d47e74d8b73f10b4aa"
  },
  "tools/current_runtime/main3884_step64_preflight_v1/verify.py": {
    "bytes": 18469,
    "sha256": "dcdd2aaca6d7564aca843b4a8bece62c09c19b8200a59612717d336cb5aac02b"
  },
  "tools/current_runtime/main3884_step64_source_v1/build_portable.py": {
    "bytes": 18770,
    "sha256": "d5bf98ca77428f406e35b99d12726f90e19d7fd80a1f75c2038c6ac4555b0e20"
  },
  "tools/current_runtime/main3884_step64_source_v1/checkers/basis-dense-builder.py": {
    "bytes": 18770,
    "sha256": "46cd0f9365409c04cec2d79c4154183febd50e386aa47b72d9db607050d1bb71"
  },
  "tools/current_runtime/main3884_step64_source_v1/checkers/basis-source-checker.py": {
    "bytes": 9493,
    "sha256": "9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7"
  },
  "tools/current_runtime/main3884_step64_source_v1/checkers/basis-ssa-slot-checker.py": {
    "bytes": 3762,
    "sha256": "512b3ae595821ba00ad3229407495352390ae18e96e29189baa057a95fdedae7"
  },
  "tools/current_runtime/main3884_step64_source_v1/complete-plan.json": {
    "bytes": 2384103,
    "sha256": "c70324e647f063d3f83209339c9b945be3ac49958b815835bc63e73a864ff207"
  },
  "tools/current_runtime/main3884_step64_source_v1/component.js": {
    "bytes": 14134,
    "sha256": "55a9fc95b6a57308802fe8e62783f80b3147e4e4d57635c5dfe82b05d03a6942"
  },
  "tools/current_runtime/main3884_step64_source_v1/compose.js": {
    "bytes": 6860,
    "sha256": "60b439577d65f56a484fd018c1bda2b0ed2ecad7441c1cbd52c7eb95df9f3ddb"
  },
  "tools/current_runtime/main3884_step64_source_v1/compose.py": {
    "bytes": 26764,
    "sha256": "65f142d5ce2e0108b4c1faa06b8d6d926d0b43cee7c65e40f2dd6fbdd568a130"
  },
  "tools/current_runtime/main3884_step64_source_v1/composition.json": {
    "bytes": 477385,
    "sha256": "593acf9679854b60b679a2cb0cbd19b288fcbf56390f432ca3393e8bef1a6e9a"
  },
  "tools/current_runtime/main3884_step64_source_v1/donor-inputs.json": {
    "bytes": 617172,
    "sha256": "7da58065fdb15e703065809b686fdb0bef32f163eaf0397cf1d4ccadf78f50c8"
  },
  "tools/current_runtime/main3884_step64_source_v1/facts.json": {
    "bytes": 3853553,
    "sha256": "3e283b7b43769bf114bc6eac8c7db5faf0fa3efde36b9aa59763638e317341b5"
  },
  "tools/current_runtime/main3884_step64_source_v1/fixtures/f32-original16/cases.json": {
    "bytes": 58691,
    "sha256": "546f02450f64bb9a761db8aacf03aaae820d07bb520d21924ff1bb5db467e9ea"
  },
  "tools/current_runtime/main3884_step64_source_v1/fixtures/f32-original16/reference-contract.json": {
    "bytes": 4393,
    "sha256": "b591baf5f6fb6c7cb4557b1cc7a974238fe285d317a2a12375b83c711eea271f"
  },
  "tools/current_runtime/main3884_step64_source_v1/fixtures/f64-original16/cases.json": {
    "bytes": 59298,
    "sha256": "052e9d9cacf2187b60041ed54c56e03ed464a921bd3540c6dfe525dd41a62e1e"
  },
  "tools/current_runtime/main3884_step64_source_v1/fixtures/f64-original16/reference-contract.json": {
    "bytes": 4808,
    "sha256": "cb0f4d0f7e124df8a36ff7d734d5bc922fb87f217ae88eb6ee1455980e4605d4"
  },
  "tools/current_runtime/main3884_step64_source_v1/fixtures/parent3870/fixed-torch/torch/optim/adam.py": {
    "bytes": 40308,
    "sha256": "5ecb37579ebbec6cdcf4aa69b394136b98d425144a549d679c6369f9c76146b8"
  },
  "tools/current_runtime/main3884_step64_source_v1/fixtures/parent3870/options/check_native.py": {
    "bytes": 4089,
    "sha256": "f3098a36ace2cac9590b501c53017c46d11f5fa33ade9ef2233dd474e082b1db"
  },
  "tools/current_runtime/main3884_step64_source_v1/fixtures/parent3870/options/original-contract.json": {
    "bytes": 3076,
    "sha256": "75931115da8881125e67889f53c5fcf49d080071f532fb633b398226f4599a5b"
  },
  "tools/current_runtime/main3884_step64_source_v1/fixtures/parent3870/options/original-options.hepta": {
    "bytes": 2867,
    "sha256": "cd0b73af2506f09f72930d570d0496f5c3786b5762c17592227a8ab16040eea3"
  },
  "tools/current_runtime/main3884_step64_source_v1/fixtures/parent3870/options/prepare_oracle.py": {
    "bytes": 4520,
    "sha256": "ab58f7c6dc8a1fa97fbbd341f185afe7bd3278caf173fdf8ee80da014a5db7b0"
  },
  "tools/current_runtime/main3884_step64_source_v1/fixtures/parent3870/options/workload.json": {
    "bytes": 62903,
    "sha256": "afd034c4daac1d5b4b65a8482c5c8ab8abc2641684f9b62bf7ea055651f54687"
  },
  "tools/current_runtime/main3884_step64_source_v1/fixtures/parent3870/pow/LICENSE": {
    "bytes": 1062,
    "sha256": "d225a13f8c2bb68daa9ccaf432f816de9646aa939575fbd5c4cf072336364f42"
  },
  "tools/current_runtime/main3884_step64_source_v1/fixtures/parent3870/pow/NOTICE": {
    "bytes": 406,
    "sha256": "9acdc6a46b1dbd3c1ee988ca2f15898a4b78b931f06c3986072a049b7ff57718"
  },
  "tools/current_runtime/main3884_step64_source_v1/fixtures/parent3870/pow/prior-four-platform-differences.json": {
    "bytes": 2351,
    "sha256": "4a68b84596a987b297f7c05615638c5f79614b3960dc21462b6dd44c514b1ea0"
  },
  "tools/current_runtime/main3884_step64_source_v1/fixtures/parent3870/public48/build_plan.py": {
    "bytes": 3313,
    "sha256": "7047060496980eb5f26f31648de76896df369cfe73574654a82707e7fe165822"
  },
  "tools/current_runtime/main3884_step64_source_v1/fixtures/parent3870/public48/cases.json": {
    "bytes": 193826,
    "sha256": "a0c240d2f6842241b40980a50585c497fb865d54d9c57d2a0639d8f924390911"
  },
  "tools/current_runtime/main3884_step64_source_v1/fixtures/parent3870/public48/reference-contract.json": {
    "bytes": 3479,
    "sha256": "8d99459025e697bdd7cde2471c540efc8b900fe091cf18e470279d0bc38833f8"
  },
  "tools/current_runtime/main3884_step64_source_v1/fixtures/parent3870/public8/cases.json": {
    "bytes": 27472,
    "sha256": "2bab9e99085701c99138b03cda58ae345a0edfa3510b1989429c895bdd394349"
  },
  "tools/current_runtime/main3884_step64_source_v1/fixtures/parent3870/public8/wire.py": {
    "bytes": 10461,
    "sha256": "350c474fa01c34978b4b13830a7ebcc739a2c3a8d526b033fcc93d8fbd6439ab"
  },
  "tools/current_runtime/main3884_step64_source_v1/fixtures/parent3870/scope.json": {
    "bytes": 3490,
    "sha256": "84d19631c1bdde9d9c231cd3e0f03c2cd3bb6381205dbeec9019bea6da955a17"
  },
  "tools/current_runtime/main3884_step64_source_v1/fixtures/source-scope.json": {
    "bytes": 8994,
    "sha256": "7e682aa21502445f4ffb0b3738833efe599b6b2fa35cfe00cdec6e99bcc6787f"
  },
  "tools/current_runtime/main3884_step64_source_v1/fixtures/step64-oracle/complete-original-review.json": {
    "bytes": 32014,
    "sha256": "5dfabac5bc4c2f397254b619378d5fc2aef13d5223025a58424c26a96e9d702e"
  },
  "tools/current_runtime/main3884_step64_source_v1/fixtures/step64-oracle/ieee_step_oracle.js": {
    "bytes": 6453,
    "sha256": "91668ea3e9cdb3af137e8194ebb2b66917ebbd058498b0296e160cc8f127e8f3"
  },
  "tools/current_runtime/main3884_step64_source_v1/fixtures/step64-oracle/source-bindings.json": {
    "bytes": 1440,
    "sha256": "62dc1af24b86d48c48bbb22b71707803dd66f2b87b73ab5abce7ea882da6fe90"
  },
  "tools/current_runtime/main3884_step64_source_v1/fragment.hepta": {
    "bytes": 68001,
    "sha256": "df7badb1b6d130ac0cac0586aae4fdf1f2950f72cbe32974735b13c799f62640"
  },
  "tools/current_runtime/main3884_step64_source_v1/manifest.json": {
    "bytes": 12095,
    "sha256": "36e3f4009fe32bd143659fe680f5692b86ce16f980024f005f7f51ae01631380"
  },
  "tools/current_runtime/main3884_step64_source_v1/owners.hepta": {
    "bytes": 26483,
    "sha256": "09274f88c68676e369501fbd3883a1799bea857786e6a962dfb8dfb4b177cc19"
  },
  "tools/current_runtime/main3884_step64_source_v1/packing-config.json": {
    "bytes": 1346,
    "sha256": "612929a70995f43a479452beac1c0476c02b44d48e6ae7d7c2f70e06cff07db2"
  },
  "tools/current_runtime/main3884_step64_source_v1/parent-facts.json": {
    "bytes": 3838139,
    "sha256": "39c1ac14a8b5ec2d773cfdcd39bfc16d95dcf6ee29cbe9f4e3e2dcca84030659"
  },
  "tools/current_runtime/main3884_step64_source_v1/partition.py": {
    "bytes": 12466,
    "sha256": "ec3432bdaa82c92cc1370b8e8bd8d15b5d3c8b185ee5e011f5f9593300d139fa"
  },
  "tools/current_runtime/main3884_step64_source_v1/prepare.py": {
    "bytes": 11378,
    "sha256": "984572b11c6ab8bd371932b4ef175cf035969b92ac4774ea38a3f67e6436e5dd"
  },
  "tools/current_runtime/main3884_step64_source_v1/README.md": {
    "bytes": 3326,
    "sha256": "58090e416e64c9c299119ade3c304ba2df459f3003731b61f9ecef0398012f68"
  },
  "tools/current_runtime/main3884_step64_source_v1/rng03.hepta": {
    "bytes": 23515,
    "sha256": "7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865"
  },
  "tools/current_runtime/main3884_step64_source_v1/source-index.json": {
    "bytes": 7280,
    "sha256": "f92cf8b0480d06ca7f9bed33ba74653114b211a7d2ddd8755f99e230fde68447"
  },
  "tools/current_runtime/main3884_step64_source_v1/source-lock.json": {
    "bytes": 18997,
    "sha256": "24d82a55f714849dd9895ff625315285765c16f1c98548316772639923601a08"
  },
  "tools/current_runtime/main3884_step64_source_v1/source/aggregate.part-0.hepta": {
    "bytes": 3000000,
    "sha256": "4113f9c717549734c816b29f3afe23c4b6728a68de65336a2288837d6314d38f"
  },
  "tools/current_runtime/main3884_step64_source_v1/source/aggregate.part-1.hepta": {
    "bytes": 3000000,
    "sha256": "b452478fbf89e0c8865964d3bdcf21d991003df0a64505ddf5e0017bbee186bc"
  },
  "tools/current_runtime/main3884_step64_source_v1/source/aggregate.part-2.hepta": {
    "bytes": 3000000,
    "sha256": "ed88f8efbb05a7a0d1eae24f6d5862d4e8c21b26aedff67af71852ef28295114"
  },
  "tools/current_runtime/main3884_step64_source_v1/source/aggregate.part-3.hepta": {
    "bytes": 3000000,
    "sha256": "01b8265bcc74a24b89ce85d16128bcb11a04d9834bef94b161c1d0692f9c3ec6"
  },
  "tools/current_runtime/main3884_step64_source_v1/source/aggregate.part-4.hepta": {
    "bytes": 706504,
    "sha256": "08d7a232b80b2079d913fdba51730a4c4f5f723b26c60eb8c5095b7f839a421e"
  },
  "tools/current_runtime/main3884_step64_source_v1/units/main_step64_3884_v1_00.hepta": {
    "bytes": 169226,
    "sha256": "c19adcf7cf882c8f67086b3713d5a9d65f460633367e5436e400f75ddc7209c8"
  },
  "tools/current_runtime/main3884_step64_source_v1/units/main_step64_3884_v1_01.hepta": {
    "bytes": 178394,
    "sha256": "3185e3d1f50338d02d6ba6a0f9dd94ce4bf42ec73384ebe197d2bae6f4f97cf8"
  },
  "tools/current_runtime/main3884_step64_source_v1/units/main_step64_3884_v1_02.hepta": {
    "bytes": 130644,
    "sha256": "94d62f0cf9a8e140ddaed9c955582f0ec0738f53ee14fe9abf68e31df2f36c95"
  },
  "tools/current_runtime/main3884_step64_source_v1/units/main_step64_3884_v1_03.hepta": {
    "bytes": 145005,
    "sha256": "a7df968f9875c0d8cb92bf0f971ff5aadff45ef7e96beebfc9158878cd0c7e82"
  },
  "tools/current_runtime/main3884_step64_source_v1/units/main_step64_3884_v1_04.hepta": {
    "bytes": 193634,
    "sha256": "f6733d80d418bfab6a568e5cfad466a729339dd9063d066f1124de244745a8ca"
  },
  "tools/current_runtime/main3884_step64_source_v1/units/main_step64_3884_v1_05.hepta": {
    "bytes": 201570,
    "sha256": "b96bae1ce3f3a98f70b8a795ca97ae60485107225be2c50226a4318e4ee07d7a"
  },
  "tools/current_runtime/main3884_step64_source_v1/units/main_step64_3884_v1_06.hepta": {
    "bytes": 202766,
    "sha256": "8fe932c7bc5e340695e925483e0be1cd533e3e710d2b68460a1ef3acc720a3b9"
  },
  "tools/current_runtime/main3884_step64_source_v1/units/main_step64_3884_v1_07.hepta": {
    "bytes": 164365,
    "sha256": "beae600131a83158f4814c1384d31a8dd80c427d3bc5fbd3956bc689a55f82a6"
  },
  "tools/current_runtime/main3884_step64_source_v1/units/main_step64_3884_v1_08.hepta": {
    "bytes": 224117,
    "sha256": "6d8208ab1f1e03612414c7adb7ca0192129e4b1c48ce50575fccc3fd567647f2"
  },
  "tools/current_runtime/main3884_step64_source_v1/units/main_step64_3884_v1_09.hepta": {
    "bytes": 203068,
    "sha256": "9241c2b3dc8e36eff71628b3b6fa8337c146b2081af1f652269ce25322c71f38"
  },
  "tools/current_runtime/main3884_step64_source_v1/units/main_step64_3884_v1_10.hepta": {
    "bytes": 165104,
    "sha256": "ba1bcd5e0530e879d683bb7bca135f644b402caffd4d65e27e6e5121a94a6e07"
  },
  "tools/current_runtime/main3884_step64_source_v1/units/main_step64_3884_v1_11.hepta": {
    "bytes": 170444,
    "sha256": "cdae76067ad740cce6b6236f26fc5d8858a53ec5bbe5b74ceabf34d4488a37f5"
  },
  "tools/current_runtime/main3884_step64_source_v1/units/main_step64_3884_v1_12.hepta": {
    "bytes": 234581,
    "sha256": "770f151d04f44aed761fab45a202015134b1fe0cf25efb6e66ce5c33b0567329"
  },
  "tools/current_runtime/main3884_step64_source_v1/units/main_step64_3884_v1_13.hepta": {
    "bytes": 220197,
    "sha256": "cf394bfb1be241229247627cb77ea480c32930d0e8f6a9f87853da21d61c8d09"
  },
  "tools/current_runtime/main3884_step64_source_v1/units/main_step64_3884_v1_14.hepta": {
    "bytes": 199659,
    "sha256": "a3271a36d7dc7b78a9baf877afcd2e9534bf86d61d7915aa3878402495a62040"
  },
  "tools/current_runtime/main3884_step64_source_v1/units/main_step64_3884_v1_15.hepta": {
    "bytes": 224837,
    "sha256": "41ede24110caa377cd36e8b58c49602fb80a19a9c3c376f6136358f16c38892f"
  },
  "tools/current_runtime/main3884_step64_source_v1/units/main_step64_3884_v1_16.hepta": {
    "bytes": 230110,
    "sha256": "c1a7788fbf85f8b7f339a0f33f80aa71a4aa0f16c6ccf9bd77f2058226075924"
  },
  "tools/current_runtime/main3884_step64_source_v1/units/main_step64_3884_v1_17.hepta": {
    "bytes": 218061,
    "sha256": "cd762f0b902ae05476ed414ea6e8aac4b3c5ff892dd1f1f8800922d9877ff953"
  },
  "tools/current_runtime/main3884_step64_source_v1/units/main_step64_3884_v1_18.hepta": {
    "bytes": 210639,
    "sha256": "7e3268d9be1714a04ba25e87fa3a20b0b509f6c8dc8caa4014d087fb6a7a3b3f"
  },
  "tools/current_runtime/main3884_step64_source_v1/units/main_step64_3884_v1_19.hepta": {
    "bytes": 238682,
    "sha256": "330a5074ff6d900cb6d1c5a9f2c45dd39809ae692c27758609986e407c379443"
  },
  "tools/current_runtime/main3884_step64_source_v1/units/main_step64_3884_v1_20.hepta": {
    "bytes": 226200,
    "sha256": "9cf3e6d9af5947831b9525fc399c0ad86838d4f2c5c3ce68b61f8d6c3c3c8a2a"
  },
  "tools/current_runtime/main3884_step64_source_v1/units/main_step64_3884_v1_21.hepta": {
    "bytes": 217810,
    "sha256": "58660be7a62ad178ca89bfdcd815b4e6c6c77f6dc564ffbe1ca3adc746a843f4"
  },
  "tools/current_runtime/main3884_step64_source_v1/units/main_step64_3884_v1_22.hepta": {
    "bytes": 223562,
    "sha256": "371f79da6ef70d35ad2b38c38708b3b72ba57ece742b6c249eda238a95a7bad7"
  },
  "tools/current_runtime/main3884_step64_source_v1/units/main_step64_3884_v1_23.hepta": {
    "bytes": 206040,
    "sha256": "fb8a6026c30e25edffd15ad83d621a110fd18164ca89d97b440042fd5520fd79"
  },
  "tools/current_runtime/main3884_step64_source_v1/units/main_step64_3884_v1_24.hepta": {
    "bytes": 193482,
    "sha256": "058c031726bbabb954c4e227f9e344a6b1e557d07f1b75dc845c8c7333f44358"
  },
  "tools/current_runtime/main3884_step64_source_v1/units/main_step64_3884_v1_25.hepta": {
    "bytes": 229463,
    "sha256": "52168baa45aa79798136bfe4a8618400c8f6c580ce4767ca3bb6d49876d085b0"
  },
  "tools/current_runtime/main3884_step64_source_v1/units/main_step64_3884_v1_26.hepta": {
    "bytes": 206994,
    "sha256": "de4db000a6118524ca0dbafd336a9c666cf4d646b283ae0acb4969a9a693cb63"
  },
  "tools/current_runtime/main3884_step64_source_v1/units/main_step64_3884_v1_27.hepta": {
    "bytes": 220547,
    "sha256": "9fe2583e6f316741ba3675f50c4605cab2ebf541c9f918b2d608533a329e4237"
  },
  "tools/current_runtime/main3884_step64_source_v1/units/main_step64_3884_v1_28.hepta": {
    "bytes": 266307,
    "sha256": "28ec835887748c89fc1cfd39928f7643af4116335698e81d3106e177d23cd189"
  },
  "tools/current_runtime/main3884_step64_source_v1/units/main_step64_3884_v1_29.hepta": {
    "bytes": 221909,
    "sha256": "7c54dcdc6c2338bc840827301989998edc3e0e72150849298131055d3bcdb84e"
  },
  "tools/current_runtime/main3884_step64_source_v1/units/main_step64_3884_v1_30.hepta": {
    "bytes": 250312,
    "sha256": "f0cc76f52839ce3a157af89c81bbaf7d05e38dbada17e4d7504cd0d5d6398f32"
  },
  "tools/current_runtime/main3884_step64_source_v1/units/main_step64_3884_v1_31.hepta": {
    "bytes": 224130,
    "sha256": "a44b1068436adc50dbd1d26b6aeacb2926d6ada811f99d283365ce6521b4e128"
  },
  "tools/current_runtime/main3884_step64_source_v1/units/main_step64_3884_v1_32.hepta": {
    "bytes": 235104,
    "sha256": "604a1c180bdb8674f36be31ca8bf3033e45f81edfd4ac371273c371fd9f476b6"
  },
  "tools/current_runtime/main3884_step64_source_v1/units/main_step64_3884_v1_33.hepta": {
    "bytes": 242320,
    "sha256": "2ce4abcd4a6411b0c2b65d64275c9afd1e381acd8d2d03ad5b2ccf4058f6026c"
  },
  "tools/current_runtime/main3884_step64_source_v1/units/main_step64_3884_v1_34.hepta": {
    "bytes": 212940,
    "sha256": "725fd6398b85c0e22bc866d974957c2d8224df74478eab6d20fafd44520dd517"
  },
  "tools/current_runtime/main3884_step64_source_v1/units/main_step64_3884_v1_35.hepta": {
    "bytes": 218082,
    "sha256": "6de5b47a72cc35084ce2ef81bcfe56115b620690025f5e17be03fdd6f1d8527c"
  },
  "tools/current_runtime/main3884_step64_source_v1/units/main_step64_3884_v1_36.hepta": {
    "bytes": 200854,
    "sha256": "f6bd5cb68a0a28607689dfa5ba89be5659ba3ed92cce406817c089f55b49314f"
  },
  "tools/current_runtime/main3884_step64_source_v1/units/main_step64_3884_v1_37.hepta": {
    "bytes": 210226,
    "sha256": "df4b32f0c7345eebe018201f9a5beb6d2629b6ea945b451e5d9197094fa8273b"
  },
  "tools/current_runtime/main3884_step64_source_v1/units/main_step64_3884_v1_38.hepta": {
    "bytes": 228838,
    "sha256": "56f09e2bf4627895787644d0bb85c7111d84ca8b6afac0312d5a9132ceea7cb5"
  },
  "tools/current_runtime/main3884_step64_source_v1/units/main_step64_3884_v1_39.hepta": {
    "bytes": 229245,
    "sha256": "06ea5b7a9da6b87cbcbc4ffd8bc7fef3be6524dff12d21c1d6efbaa1ed86021f"
  },
  "tools/current_runtime/main3884_step64_source_v1/units/main_step64_3884_v1_40.hepta": {
    "bytes": 221754,
    "sha256": "a4e7018ec0501ca063846d14a536c3ae05123381d58871f264e06e63dabbb532"
  },
  "tools/current_runtime/main3884_step64_source_v1/units/main_step64_3884_v1_41.hepta": {
    "bytes": 231327,
    "sha256": "fbce8f58739bcb27cf4089482e6dd58c5eb822c31d483aef4a361c210d23620f"
  },
  "tools/current_runtime/main3884_step64_source_v1/units/main_step64_3884_v1_42.hepta": {
    "bytes": 217736,
    "sha256": "be56a17006109283909702ee63eb8ae34b914e0b8dd601de817e9eed01689532"
  },
  "tools/current_runtime/main3884_step64_source_v1/units/main_step64_3884_v1_43.hepta": {
    "bytes": 210357,
    "sha256": "92689c9bb4c529482fca80459ebd994b694c04c6e749b8b72a76fd5c3cda28f6"
  },
  "tools/current_runtime/main3884_step64_source_v1/units/main_step64_3884_v1_44.hepta": {
    "bytes": 214241,
    "sha256": "6b08d9baae7c5096a5ce9475eb022c80fa2b9d1144dacc4e3979c1a0a8daab56"
  },
  "tools/current_runtime/main3884_step64_source_v1/units/main_step64_3884_v1_45.hepta": {
    "bytes": 279584,
    "sha256": "4a73c4c069b6c8b017122c6ec3e47c082d0ea416348659516e3b332def8f6aba"
  },
  "tools/current_runtime/main3884_step64_source_v1/units/main_step64_3884_v1_46.hepta": {
    "bytes": 276292,
    "sha256": "33afbc58b22b236394ea58b348bd8b7b57e68b80305da582c2caed60078e7372"
  },
  "tools/current_runtime/main3884_step64_source_v1/units/main_step64_3884_v1_47.hepta": {
    "bytes": 287393,
    "sha256": "cc61753d0b7eef13643f8a3b9a2568d2f3f08fb021b2e638944682c4158d48d9"
  },
  "tools/current_runtime/main3884_step64_source_v1/units/main_step64_3884_v1_48.hepta": {
    "bytes": 233587,
    "sha256": "928cca7852be967c0f97582e74420894c24a08db29a91c17a297e347103366f0"
  },
  "tools/current_runtime/main3884_step64_source_v1/units/main_step64_3884_v1_49.hepta": {
    "bytes": 207775,
    "sha256": "5048bda3af31e4b90a8b5cdf6e7801b299496e42422db55d6df54d2e95209c20"
  },
  "tools/current_runtime/main3884_step64_source_v1/units/main_step64_3884_v1_50.hepta": {
    "bytes": 224694,
    "sha256": "fd295ed9e8385bff904c61f922f9cf1c645220767ade4fb40d672cb36e3fe839"
  },
  "tools/current_runtime/main3884_step64_source_v1/units/main_step64_3884_v1_51.hepta": {
    "bytes": 233811,
    "sha256": "0a0636e7e8f037edc4dfc0e3642d3fb828d1f76dcd728b67e1affde91255425d"
  },
  "tools/current_runtime/main3884_step64_source_v1/units/main_step64_3884_v1_52.hepta": {
    "bytes": 257502,
    "sha256": "d43c6b30f5cbb5f6e7f2b1b2c6204ec3f2dbd05d7cdce1eaf79df4f7873970f9"
  },
  "tools/current_runtime/main3884_step64_source_v1/units/main_step64_3884_v1_53.hepta": {
    "bytes": 260832,
    "sha256": "bdb707778440a28b3abf31c74934991855f0cb0bcf0a70fc8c66cd841a26e801"
  },
  "tools/current_runtime/main3884_step64_source_v1/units/main_step64_3884_v1_54.hepta": {
    "bytes": 259681,
    "sha256": "7d3d9ce1e56d317752e663246d8ec666161e643535aef368b1e2e21c989a6369"
  },
  "tools/current_runtime/main3884_step64_source_v1/units/main_step64_3884_v1_55.hepta": {
    "bytes": 266795,
    "sha256": "fbe7c86298b395cc52326a260eafa467643065f5cf4a09511fe031be3f5d283c"
  },
  "tools/current_runtime/main3884_step64_source_v1/units/main_step64_3884_v1_56.hepta": {
    "bytes": 299668,
    "sha256": "2f773e2283a83bb7ff75cbdfd85ac622ae202cc9d6c5f6dc57923682e1d0d299"
  },
  "tools/current_runtime/main3884_step64_source_v1/units/main_step64_3884_v1_57.hepta": {
    "bytes": 324335,
    "sha256": "86334a4a4eabd69b80e9fbb736afbb2b72bd4f99dcd5616e159eaa7210716fad"
  },
  "tools/current_runtime/main3884_step64_source_v1/units/main_step64_3884_v1_58.hepta": {
    "bytes": 224605,
    "sha256": "375aa9b9b929a88fcb510eee4d6c561e4deb7930072ff1fff050c79e15663f64"
  },
  "tools/current_runtime/main3884_step64_source_v1/units/main_step64_3884_v1_59.hepta": {
    "bytes": 128806,
    "sha256": "1cb2b53275bbb6681d0139b4e311e54999ee7ce4951f0889262cdd62e33e8210"
  },
  "tools/current_runtime/main3884_step64_source_v1/units/main_step64_3884_v1_60.hepta": {
    "bytes": 156886,
    "sha256": "7a61da18bd773bb531825a2a54eae45a19c7054251585649ed277ca372e0d479"
  },
  "tools/current_runtime/main3884_step64_source_v1/units/owners.hepta": {
    "bytes": 26483,
    "sha256": "09274f88c68676e369501fbd3883a1799bea857786e6a962dfb8dfb4b177cc19"
  },
  "tools/current_runtime/main3884_step64_source_v1/units/rng03.hepta": {
    "bytes": 23515,
    "sha256": "7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865"
  },
  "tools/current_runtime/main3908_dptr_inline_native_v1/archive.py": {
    "bytes": 13852,
    "sha256": "93be4d40d4514653fef82a00da1512f7b529afeec9f078e3df5a2ae8c7169366"
  },
  "tools/current_runtime/main3908_dptr_inline_native_v1/common.py": {
    "bytes": 6299,
    "sha256": "43cdffe1356f72a7f3faeb6422a18dc5ab135a517999f791d157bed1a784e3b8"
  },
  "tools/current_runtime/main3908_dptr_inline_native_v1/contract.json": {
    "bytes": 187053,
    "sha256": "400c4a5612528b71ddd8dfbaa44381340240a331a0c7861b173d578b7462026c"
  },
  "tools/current_runtime/main3908_exp_application_gate_v1/archive_windows.py": {
    "bytes": 34201,
    "sha256": "b746d6d0ab7ddcd7764d4c48dbea5268607d2f67dacc2977139f092a759f90c8"
  },
  "tools/current_runtime/main3908_exp_application_gate_v1/archive-derivation.json": {
    "bytes": 75221,
    "sha256": "246a13b9fbfdc3d07eadba73acfc5dd5df634b9f7ba361afb60fedddeb11c81e"
  },
  "tools/current_runtime/main3908_exp_application_gate_v1/contract.json": {
    "bytes": 51645,
    "sha256": "55fa592d6772c3c3d81c7e7b2cb169250c9fbfb887ec74c0731162f9b12e901e"
  },
  "tools/current_runtime/main3908_exp_application_gate_v1/README.md": {
    "bytes": 2165,
    "sha256": "78ffa821154d961a7fb001c2984aafef3666e75f71ac069105b6605fcc7528f3"
  },
  "tools/current_runtime/main3908_exp_application_gate_v1/source_check.py": {
    "bytes": 10322,
    "sha256": "88af1431ad0401f1cd584935579c876b21841295d14f7339b65c9378f9d9a17f"
  },
  "tools/current_runtime/main3908_exp_native_v1/archive.py": {
    "bytes": 13852,
    "sha256": "189db1862d1f3e3d30e80a7880c7b7a3183b2b4f04d190a427c6025f0bc1bd63"
  },
  "tools/current_runtime/main3908_exp_native_v1/check_source.py": {
    "bytes": 15477,
    "sha256": "cd7a7f768e793a6c42b262dcce3883eccc6b39da2a29e80e38b98d8fa1f94613"
  },
  "tools/current_runtime/main3908_exp_native_v1/cold.py": {
    "bytes": 12493,
    "sha256": "7d426f663865cec16c986123d9e7368530a03c8c16b3ebe91f8bb8d4a0a41550"
  },
  "tools/current_runtime/main3908_exp_native_v1/common.py": {
    "bytes": 6283,
    "sha256": "255623cf937d030066452c5df1d074cbaa2cbe26d6ef4ec54418b7577863d9d3"
  },
  "tools/current_runtime/main3908_exp_native_v1/compose.py": {
    "bytes": 5398,
    "sha256": "9aed4064a44364dce663ab89e95ca3f3720d8706cc4bb92af055c4fde8017abd"
  },
  "tools/current_runtime/main3908_exp_native_v1/contract.json": {
    "bytes": 200338,
    "sha256": "fa5ad4559dd2137ca37bf0c752903b180a2da9f1509f33866c7d8566920a3306"
  },
  "tools/current_runtime/main3908_exp_native_v1/custody.py": {
    "bytes": 3551,
    "sha256": "fee04d929634233444f3fa5b8242892e0a0e2c723726074349e0174a57426f55"
  },
  "tools/current_runtime/main3908_exp_native_v1/linker.py": {
    "bytes": 22354,
    "sha256": "65e37dfe8869e3b3485b29ca467c3f76cf7bb0fb9df05ad69f75bd31cc1ffbff"
  },
  "tools/current_runtime/main3908_exp_native_v1/native_build.py": {
    "bytes": 7299,
    "sha256": "ea893e778b208eca32e758ade6a4cd72e52fad856efd061d90260827dc579fb6"
  },
  "tools/current_runtime/main3908_exp_native_v1/native-build-edits.json": {
    "bytes": 6571,
    "sha256": "a0cc17ef4a29e01d0bd2edb0bfe63536cac304d21ea53411da891a43941943b2"
  },
  "tools/current_runtime/main3908_exp_native_v1/qualified-linker.json": {
    "bytes": 7244,
    "sha256": "0b43966e5f9e4558e36f0813f7d9bb5d3fc3cc71e3d6f6fb5829fbaca58d750d"
  },
  "tools/current_runtime/main3908_exp_native_v1/README.md": {
    "bytes": 3547,
    "sha256": "99f64c48f141f5b8f84a9c2d83384b0e64c5d58361be73bdc5c6c1f39308e37f"
  },
  "tools/current_runtime/main3908_exp_native_v1/relocations.py": {
    "bytes": 19878,
    "sha256": "18a4f6c6b118893f61d94c680586c6d412862b7d41b58ec7be151b0ee6b2259b"
  },
  "tools/current_runtime/main3908_exp_native_v1/run.py": {
    "bytes": 9603,
    "sha256": "269c572b0b6a3c496d78da527016b2f601e507ca4c14bc7cebb7f0179d08cbbe"
  },
  "tools/current_runtime/main3908_exp_native_v1/source_preflight.py": {
    "bytes": 25316,
    "sha256": "bb3c25374e21760bece4ab32be7ffa733019ce81bc446a37cf7c34bd015ea5a5"
  },
  "tools/current_runtime/main3908_exp_native_v1/source_receipt.py": {
    "bytes": 30852,
    "sha256": "b9eb8fa7a116e9a6cf482decd01468943864e0a2cfcad3831dfce0715f09f948"
  },
  "tools/current_runtime/main3908_exp_native_v1/source-preflight-context-edits.json": {
    "bytes": 1405,
    "sha256": "1a66efaf7a85cf15869f38786f4cb540a8f8b05ee022be41506d4114098640cf"
  },
  "tools/current_runtime/main3908_exp_native_v1/source-qualification.json": {
    "bytes": 30558,
    "sha256": "43799ff08401882a9372f5190cf01465d4c6faa9e5c698e6bef3dc018d5ae685"
  },
  "tools/current_runtime/main3908_exp_native_v1/source.py": {
    "bytes": 30509,
    "sha256": "50e8ea9ab5137b3266b3b6e4c185dc05d15d8fa2a3edf584b8f1f58fc3a36dac"
  },
  "tools/current_runtime/main3908_exp_native_v1/stage.py": {
    "bytes": 4799,
    "sha256": "8c6d3813b674b8153c751d5e8033b4965fe39726373a58d6ae5b5e621a7bb759"
  },
  "tools/current_runtime/main3908_exp_preflight_v1/input-pins.json": {
    "bytes": 71275,
    "sha256": "6803cf5e82b1af4beb3d8026bb0e746cdebb28333778df6948663d72f07ea827"
  },
  "tools/current_runtime/main3908_exp_preflight_v1/verify.py": {
    "bytes": 25291,
    "sha256": "87e07ab1da97ae6dff000b50b943761838ba5d5118b8dc0d587aee2b6bde8c35"
  },
  "tools/current_runtime/main3908_exp_source_v1/build_portable.py": {
    "bytes": 18770,
    "sha256": "d5bf98ca77428f406e35b99d12726f90e19d7fd80a1f75c2038c6ac4555b0e20"
  },
  "tools/current_runtime/main3908_exp_source_v1/checkers/basis-source-checker.py": {
    "bytes": 9493,
    "sha256": "9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7"
  },
  "tools/current_runtime/main3908_exp_source_v1/checkers/basis-ssa-slot-checker.py": {
    "bytes": 3762,
    "sha256": "512b3ae595821ba00ad3229407495352390ae18e96e29189baa057a95fdedae7"
  },
  "tools/current_runtime/main3908_exp_source_v1/complete-plan.json": {
    "bytes": 2450178,
    "sha256": "f71882f351677de661ef18d80545b4955df25fb0687d4cac9a73f078ad045ff3"
  },
  "tools/current_runtime/main3908_exp_source_v1/compose.py": {
    "bytes": 24928,
    "sha256": "efe7e96b6fa75636ada622fa4b268c4c584609c75ff787aad37b456e28c75d7f"
  },
  "tools/current_runtime/main3908_exp_source_v1/expf.after.hepta": {
    "bytes": 1048,
    "sha256": "f5c72356f44c6985d8c729a38c6baf050fcf922901743941a1d56c293545f9b3"
  },
  "tools/current_runtime/main3908_exp_source_v1/expf.before.hepta": {
    "bytes": 2912,
    "sha256": "7a51f73d544e555bd248feae8e2746d58edd329c01f3fb06d96f00c3543cc879"
  },
  "tools/current_runtime/main3908_exp_source_v1/facts.json": {
    "bytes": 3886080,
    "sha256": "3535687ff2ee12ee6347235cc3030267f6c7afba3f515ef6d9400b35a121d950"
  },
  "tools/current_runtime/main3908_exp_source_v1/manifest.json": {
    "bytes": 12904,
    "sha256": "044b713fdfbc977fb94dae52fa318c4b1fbe58d6c9e2da1d1f741bac526c8d52"
  },
  "tools/current_runtime/main3908_exp_source_v1/model.json": {
    "bytes": 66180,
    "sha256": "5aa839c9f8affaedd6630b3c5ad323869707271778a9d8c67b38321227d436ca"
  },
  "tools/current_runtime/main3908_exp_source_v1/packing-order-correction.json": {
    "bytes": 14219,
    "sha256": "e04536b5432450fb7bce3d7f55b84f9ddfa54b5623c270469fe69c5bb8fd1cd7"
  },
  "tools/current_runtime/main3908_exp_source_v1/parent-facts.json": {
    "bytes": 3886216,
    "sha256": "0ba26d659c82a16c3c64ef6c4883be4931a902030f28e264eaea6e66c6f630d6"
  },
  "tools/current_runtime/main3908_exp_source_v1/parent-inputs.json": {
    "bytes": 43474,
    "sha256": "46c3818b37de5f0d196510a39a1dc33add2f12bc31439a78c8de8913b3d6c25f"
  },
  "tools/current_runtime/main3908_exp_source_v1/parent-plan.json": {
    "bytes": 2410378,
    "sha256": "8828c64b82d0069e29112ad7873afe4820389ff8bca17478b3e07085145c4e4b"
  },
  "tools/current_runtime/main3908_exp_source_v1/partition.py": {
    "bytes": 12944,
    "sha256": "4e67a2819157fda5c054a036791c58fdf76557f5ac11748c1437b5f00fafc7ca"
  },
  "tools/current_runtime/main3908_exp_source_v1/prepare.py": {
    "bytes": 13487,
    "sha256": "c5e0430282ed697cf2eb0d08407fbce392ebca0959999ef3c6154e28bb32c495"
  },
  "tools/current_runtime/main3908_exp_source_v1/README.md": {
    "bytes": 2447,
    "sha256": "e93ed80d1f371c42f369dc00d8022eee508eadf341db924f3accfb6971c69195"
  },
  "tools/current_runtime/main3908_exp_source_v1/source-index.json": {
    "bytes": 6316,
    "sha256": "e36bcf983a3e9b677235f1d0e19572a50874298865f3d224983a1333a79be9aa"
  },
  "tools/current_runtime/main3908_exp_source_v1/source-lock.json": {
    "bytes": 15929,
    "sha256": "025d748c92fa5e3246eb0ea35e8896691b09ea2557585d6619f845833b6d6bc8"
  },
  "tools/current_runtime/main3908_exp_source_v1/source/aggregate.part-000.hepta": {
    "bytes": 800000,
    "sha256": "65ab10865fd8e63469a277354d0c46675c0a6b4ed04f18a1c0fbc97389781dc3"
  },
  "tools/current_runtime/main3908_exp_source_v1/source/aggregate.part-001.hepta": {
    "bytes": 800000,
    "sha256": "2dcf6a5814417e91bae567f178e9288a82af13f2fb9ad63489cd280893f0c2b8"
  },
  "tools/current_runtime/main3908_exp_source_v1/source/aggregate.part-002.hepta": {
    "bytes": 800000,
    "sha256": "285e680214e906fc6775dd8dc668924a52d8dda0f145c105a04da623c96441b6"
  },
  "tools/current_runtime/main3908_exp_source_v1/source/aggregate.part-003.hepta": {
    "bytes": 800000,
    "sha256": "e8ca0f5de0399478ef896aba182582e3b0c854706e9971ed3159b2d4bf887030"
  },
  "tools/current_runtime/main3908_exp_source_v1/source/aggregate.part-004.hepta": {
    "bytes": 800000,
    "sha256": "1259a9254b29418d98ed458092ae81eb31bb85d058b5554fc466d513e2aa9846"
  },
  "tools/current_runtime/main3908_exp_source_v1/source/aggregate.part-005.hepta": {
    "bytes": 800000,
    "sha256": "a620e298847b62126ac2bd88967634b070fd053603126fab8dd31b767be10f96"
  },
  "tools/current_runtime/main3908_exp_source_v1/source/aggregate.part-006.hepta": {
    "bytes": 800000,
    "sha256": "25b30198e06806d3ef99235b15b143ba781ede975ce17a8162cfead4f30946a1"
  },
  "tools/current_runtime/main3908_exp_source_v1/source/aggregate.part-007.hepta": {
    "bytes": 800000,
    "sha256": "c83b545d51ab9f1ad6b35559d710b9b68e4d065cc950e72a162a239d11171814"
  },
  "tools/current_runtime/main3908_exp_source_v1/source/aggregate.part-008.hepta": {
    "bytes": 800000,
    "sha256": "4039d59c074eb5249e7c45e0a8ed9defc1648e4f94f486bf780fa2ce4d038dfa"
  },
  "tools/current_runtime/main3908_exp_source_v1/source/aggregate.part-009.hepta": {
    "bytes": 800000,
    "sha256": "ca1c6d9b3f80e9a2977816fe79424fe82d38632bc8ec3bdf7eb04f21704be17a"
  },
  "tools/current_runtime/main3908_exp_source_v1/source/aggregate.part-010.hepta": {
    "bytes": 800000,
    "sha256": "876d87cd2a7403047c2f4a967bbd8a938de020b2a13f30f2e945ddcce3e54133"
  },
  "tools/current_runtime/main3908_exp_source_v1/source/aggregate.part-011.hepta": {
    "bytes": 800000,
    "sha256": "ae802353649b91f05e2d5d5c11112e40924f5ea3739e70851252c83fdac5e5fd"
  },
  "tools/current_runtime/main3908_exp_source_v1/source/aggregate.part-012.hepta": {
    "bytes": 800000,
    "sha256": "0c3022052e142f11db6b9d0c8dc78d1354ac9790064b8888cf495c56e5f1a0c4"
  },
  "tools/current_runtime/main3908_exp_source_v1/source/aggregate.part-013.hepta": {
    "bytes": 800000,
    "sha256": "890a11c93f528c258184adfbbe56edde1f60e6b7391a777a3e60fe07eb8536ef"
  },
  "tools/current_runtime/main3908_exp_source_v1/source/aggregate.part-014.hepta": {
    "bytes": 800000,
    "sha256": "d96823f79941b317644082ba1b3882728e507f383cdd989dd0c74431c8332291"
  },
  "tools/current_runtime/main3908_exp_source_v1/source/aggregate.part-015.hepta": {
    "bytes": 800000,
    "sha256": "c444b9d7cdf0aa8813c19e330fd450b082f0226e45187200aec995c7f4de0fce"
  },
  "tools/current_runtime/main3908_exp_source_v1/source/aggregate.part-016.hepta": {
    "bytes": 37451,
    "sha256": "83895fbe6a6dc09bfbada1440ef51549565f02c97ad54ebdcee924571595738a"
  },
  "tools/current_runtime/main3908_exp_source_v1/units/main_callforward_3908_v1_00.hepta": {
    "bytes": 169231,
    "sha256": "c1c112d1f05550b71c1f70a96d88d2ed2b6c6602cf5d94412fc9d8a711bfbff3"
  },
  "tools/current_runtime/main3908_exp_source_v1/units/main_callforward_3908_v1_01.hepta": {
    "bytes": 178399,
    "sha256": "f1e9abe4e1c68456bb343f38983267c4e3f4b308328b68121a5ece50e8e773e9"
  },
  "tools/current_runtime/main3908_exp_source_v1/units/main_callforward_3908_v1_02.hepta": {
    "bytes": 130649,
    "sha256": "3bea5663aedfeb8b25491a4ab639ff32b633357456541c6bdb16f3bb3a99118a"
  },
  "tools/current_runtime/main3908_exp_source_v1/units/main_callforward_3908_v1_03.hepta": {
    "bytes": 145010,
    "sha256": "0f7791461cc8fd8101f6bfa15585070989c520e284aef4b9db5ede5abcf280b7"
  },
  "tools/current_runtime/main3908_exp_source_v1/units/main_callforward_3908_v1_04.hepta": {
    "bytes": 193639,
    "sha256": "6e1ce609476dc7721d4bd8c29e65314b065d5721db3573562d87d2d47007d907"
  },
  "tools/current_runtime/main3908_exp_source_v1/units/main_callforward_3908_v1_05.hepta": {
    "bytes": 201575,
    "sha256": "64f8e45328ddf6db965cf6068b572ecd57097efe1313cb1c957c49d87d73e3ae"
  },
  "tools/current_runtime/main3908_exp_source_v1/units/main_callforward_3908_v1_06.hepta": {
    "bytes": 202771,
    "sha256": "ff7370392d3f33b48ffc1f5062d883d9b13482e6a3a54af7a4850b0614c78725"
  },
  "tools/current_runtime/main3908_exp_source_v1/units/main_callforward_3908_v1_07.hepta": {
    "bytes": 164370,
    "sha256": "910cd38eb3305bbc8c5ae7ab8028094fd6f0aaaa1e0848503e4b4d005e80a589"
  },
  "tools/current_runtime/main3908_exp_source_v1/units/main_callforward_3908_v1_08.hepta": {
    "bytes": 224122,
    "sha256": "599ae672bee4f5162c25c49332f516d1230a2cf54adf02b6752dd8dcb7204c58"
  },
  "tools/current_runtime/main3908_exp_source_v1/units/main_callforward_3908_v1_09.hepta": {
    "bytes": 203073,
    "sha256": "fcc5d6d550edaae9987519f7e0ee556d71fa68c9bc3ae088038a4c5027851093"
  },
  "tools/current_runtime/main3908_exp_source_v1/units/main_callforward_3908_v1_10.hepta": {
    "bytes": 165109,
    "sha256": "ee9add1b99f2e80a5004aa7e4728cb442b28d85127bbe7e9bb5215d57b90bb13"
  },
  "tools/current_runtime/main3908_exp_source_v1/units/main_callforward_3908_v1_11.hepta": {
    "bytes": 170449,
    "sha256": "df204150443225b98537d15ec157ae9b08196e55ff37fe70c8b10137bc465aef"
  },
  "tools/current_runtime/main3908_exp_source_v1/units/main_callforward_3908_v1_12.hepta": {
    "bytes": 234586,
    "sha256": "c120331ccd7b9e266116349f376f71cfc68b8d347c97d572ace97e34a77eae92"
  },
  "tools/current_runtime/main3908_exp_source_v1/units/main_callforward_3908_v1_13.hepta": {
    "bytes": 224980,
    "sha256": "574a0ab047d4a56d62031073b3b6c221c09c7ccb1dc1c64a0b2c860baed9b426"
  },
  "tools/current_runtime/main3908_exp_source_v1/units/main_callforward_3908_v1_14.hepta": {
    "bytes": 203680,
    "sha256": "f4399d521d9dda366b4ab0a4ecfe3529264fbb59e1d16a0fd0d0eb4d74bf393a"
  },
  "tools/current_runtime/main3908_exp_source_v1/units/main_callforward_3908_v1_15.hepta": {
    "bytes": 229429,
    "sha256": "31c44e157eff2591aaab347ca3ca95a32c665eee486e0dd20f3deac91fca9f38"
  },
  "tools/current_runtime/main3908_exp_source_v1/units/main_callforward_3908_v1_16.hepta": {
    "bytes": 230115,
    "sha256": "18eb6d3deee51766eeec773fb97ebd7771d6dcb6bcc4470a2586a6c6866a88b3"
  },
  "tools/current_runtime/main3908_exp_source_v1/units/main_callforward_3908_v1_17.hepta": {
    "bytes": 218066,
    "sha256": "9d3c00f64820fd27c41204e70040e901970881b5028197f3a663394999a5dfdf"
  },
  "tools/current_runtime/main3908_exp_source_v1/units/main_callforward_3908_v1_18.hepta": {
    "bytes": 214088,
    "sha256": "48b96b1dc27072b2b4e56a3d82be7db8b2dabbf98dac28341edc45a1439e9d9c"
  },
  "tools/current_runtime/main3908_exp_source_v1/units/main_callforward_3908_v1_19.hepta": {
    "bytes": 236752,
    "sha256": "81d73095be75f6d5a708f475f3db7d2e3e292e5db71dc16f1a9dd4c7306c3f78"
  },
  "tools/current_runtime/main3908_exp_source_v1/units/main_callforward_3908_v1_20.hepta": {
    "bytes": 224932,
    "sha256": "79e4caa05718f5e630b9ceac0569a90e960e8c14c08cbbb16127cef4f5255702"
  },
  "tools/current_runtime/main3908_exp_source_v1/units/main_callforward_3908_v1_21.hepta": {
    "bytes": 221093,
    "sha256": "bdb252b59f232f6dfc0bc3b343bf131769584a7c307543085fdbc3de3431eae1"
  },
  "tools/current_runtime/main3908_exp_source_v1/units/main_callforward_3908_v1_22.hepta": {
    "bytes": 223567,
    "sha256": "e4c45a80c8f3af7fbe41a426b2a575c9d10920f6a2e4cbbff3eb3208b734c89c"
  },
  "tools/current_runtime/main3908_exp_source_v1/units/main_callforward_3908_v1_23.hepta": {
    "bytes": 207748,
    "sha256": "223428aeb3743c01452c5cc89d5ccaf7822a3985fbcd3bedb84ec6cc77db7c17"
  },
  "tools/current_runtime/main3908_exp_source_v1/units/main_callforward_3908_v1_24.hepta": {
    "bytes": 198453,
    "sha256": "19e1af141c8b7fea62a79fb61d5b7bc0cad5b333a5d09938b72839079af6b37e"
  },
  "tools/current_runtime/main3908_exp_source_v1/units/main_callforward_3908_v1_25.hepta": {
    "bytes": 233438,
    "sha256": "9d477cff5e086e840cdd5182eafcaafbc5e8d321357dd04efad453f637a60947"
  },
  "tools/current_runtime/main3908_exp_source_v1/units/main_callforward_3908_v1_26.hepta": {
    "bytes": 211286,
    "sha256": "16f27e20c3b25bcf0e936a563db46cff8fbca4c276b82f0ff113bba70660362d"
  },
  "tools/current_runtime/main3908_exp_source_v1/units/main_callforward_3908_v1_27.hepta": {
    "bytes": 225244,
    "sha256": "5af6e8690b4cf7c55ae1abdfe83d807389babfa3f5cda64b2b0830dbdb55c5bf"
  },
  "tools/current_runtime/main3908_exp_source_v1/units/main_callforward_3908_v1_28.hepta": {
    "bytes": 266312,
    "sha256": "13d78d2898dd545210c43a655cb0d05dd737168ecb539f156d5379e2bfabaca2"
  },
  "tools/current_runtime/main3908_exp_source_v1/units/main_callforward_3908_v1_29.hepta": {
    "bytes": 221914,
    "sha256": "619fff60804168652a87c12a45cf4e36092940ea8b924b240ae10504b77b6ce7"
  },
  "tools/current_runtime/main3908_exp_source_v1/units/main_callforward_3908_v1_30.hepta": {
    "bytes": 250317,
    "sha256": "82e4b7cd15aa427d4e2308624d29bb3500c0d7e416366d502226da4c9ca47c7b"
  },
  "tools/current_runtime/main3908_exp_source_v1/units/main_callforward_3908_v1_31.hepta": {
    "bytes": 224135,
    "sha256": "c4436ef6ed0e829db2f9fbfa77e1a2fb1377259061730d4eb54ccdc0980ec9c2"
  },
  "tools/current_runtime/main3908_exp_source_v1/units/main_callforward_3908_v1_32.hepta": {
    "bytes": 235109,
    "sha256": "7398dab2ebc73de5eddfe58e475ab1892ae19ac71926971cf3bfc36f1461747b"
  },
  "tools/current_runtime/main3908_exp_source_v1/units/main_callforward_3908_v1_33.hepta": {
    "bytes": 242325,
    "sha256": "2b049714ebc9d9d38fdb78f7a97d04bf3af1b42b1222043b029f7d060d412e79"
  },
  "tools/current_runtime/main3908_exp_source_v1/units/main_callforward_3908_v1_34.hepta": {
    "bytes": 188768,
    "sha256": "504df03e63d0402d535863dbb4358bb1fd041c06fc5c91377796b3e8a3c04942"
  },
  "tools/current_runtime/main3908_exp_source_v1/units/main_callforward_3908_v1_35.hepta": {
    "bytes": 186986,
    "sha256": "ed4d92afc5be68300967dbbc79567b257ea98e5c7b4a2e2f7f0ee5010914c793"
  },
  "tools/current_runtime/main3908_exp_source_v1/units/main_callforward_3908_v1_36.hepta": {
    "bytes": 206309,
    "sha256": "88242931a623149080ab2b9291f60946c80544edfefe981d217b55162aa001ae"
  },
  "tools/current_runtime/main3908_exp_source_v1/units/main_callforward_3908_v1_37.hepta": {
    "bytes": 210231,
    "sha256": "a35d629459c42eec9d2fab641088f32a5c395d5e0ba219168ee878be18be2b03"
  },
  "tools/current_runtime/main3908_exp_source_v1/units/main_callforward_3908_v1_38.hepta": {
    "bytes": 228843,
    "sha256": "812d0f0ee2265813f34d01432f254218a5888570ac9210db6be41820d7df396e"
  },
  "tools/current_runtime/main3908_exp_source_v1/units/main_callforward_3908_v1_39.hepta": {
    "bytes": 230015,
    "sha256": "4bea924c68f9b0a09a0c21d817d690c298c269af522c0baa7f08f62b3b21c138"
  },
  "tools/current_runtime/main3908_exp_source_v1/units/main_callforward_3908_v1_40.hepta": {
    "bytes": 227526,
    "sha256": "9fd4a93721ae2b618f324e658ac087e2976dacb036d6778e0b2ed8e1c7960e63"
  },
  "tools/current_runtime/main3908_exp_source_v1/units/main_callforward_3908_v1_41.hepta": {
    "bytes": 234701,
    "sha256": "b83c6bf10d748e876935ac6b42b4e2e5fdb6b7466d27ce7b73c8abc22db8f44f"
  },
  "tools/current_runtime/main3908_exp_source_v1/units/main_callforward_3908_v1_42.hepta": {
    "bytes": 218064,
    "sha256": "1b6e50a569a9880ee55938ae00c382fdb847e10507e10f51be8da20e6af53595"
  },
  "tools/current_runtime/main3908_exp_source_v1/units/main_callforward_3908_v1_43.hepta": {
    "bytes": 214428,
    "sha256": "de4629421b58b9d7ce07493a529917a0db1d4b8a573ba9b3539e00b43e8d0942"
  },
  "tools/current_runtime/main3908_exp_source_v1/units/main_callforward_3908_v1_44.hepta": {
    "bytes": 218778,
    "sha256": "7d667a0493ef0fbcffd655307e6e63bfa9c41108b87cfbea79be7d03ba601756"
  },
  "tools/current_runtime/main3908_exp_source_v1/units/main_callforward_3908_v1_45.hepta": {
    "bytes": 279589,
    "sha256": "f21db9d6d51d9dd126baa686af1582dce493934459b1aef96e15a4cd5818f224"
  },
  "tools/current_runtime/main3908_exp_source_v1/units/main_callforward_3908_v1_46.hepta": {
    "bytes": 276297,
    "sha256": "1639b99aff94c54c3faaef2d97f7cfd285d0ffeedc80890c3ec8c0add7586ff0"
  },
  "tools/current_runtime/main3908_exp_source_v1/units/main_callforward_3908_v1_47.hepta": {
    "bytes": 287398,
    "sha256": "41ca0211490780958e1d03c4eff4fb1be9fa6189a2274418fa4e2826eab67750"
  },
  "tools/current_runtime/main3908_exp_source_v1/units/main_callforward_3908_v1_48.hepta": {
    "bytes": 241452,
    "sha256": "7b272d891594a2b700e0e257f6aee61679ad4a7d336b4a781dacc4b2e6148136"
  },
  "tools/current_runtime/main3908_exp_source_v1/units/main_callforward_3908_v1_49.hepta": {
    "bytes": 211980,
    "sha256": "62db5649960ef7bb5a60ecbb0dddc64b73ec537b364757d93cb43d325d0b8379"
  },
  "tools/current_runtime/main3908_exp_source_v1/units/main_callforward_3908_v1_50.hepta": {
    "bytes": 228255,
    "sha256": "fe2381bcc0753869a8b24090ab8f397903dfb56406f09fc670ae3291722dfb7f"
  },
  "tools/current_runtime/main3908_exp_source_v1/units/main_callforward_3908_v1_51.hepta": {
    "bytes": 233816,
    "sha256": "2964839a55f40516852af8bc89097154897e39eb1162951e03ec2d90035d4301"
  },
  "tools/current_runtime/main3908_exp_source_v1/units/main_callforward_3908_v1_52.hepta": {
    "bytes": 257507,
    "sha256": "54791bdf217f8078e0bcac97be3e5d861aa582424a2a321b211d07498cbb622a"
  },
  "tools/current_runtime/main3908_exp_source_v1/units/main_callforward_3908_v1_53.hepta": {
    "bytes": 260837,
    "sha256": "9c5c1947ec37be1f1d93d961d5f2c433c17ae2e4aa271d5288ed84a83357ace6"
  },
  "tools/current_runtime/main3908_exp_source_v1/units/main_callforward_3908_v1_54.hepta": {
    "bytes": 259686,
    "sha256": "0d71586ffe929ca2fbc024504c9a0bf39116e409804f0f6098394fce534b6bd7"
  },
  "tools/current_runtime/main3908_exp_source_v1/units/main_callforward_3908_v1_55.hepta": {
    "bytes": 266800,
    "sha256": "4697dbcea4c723ae4a623f5ae18e99238c56e4838370aa75d8d40484b00f2567"
  },
  "tools/current_runtime/main3908_exp_source_v1/units/main_callforward_3908_v1_56.hepta": {
    "bytes": 299673,
    "sha256": "40cf810aef94d1b957df586e6c04bc0f02a378194a53e0a4e57c48c94d115b56"
  },
  "tools/current_runtime/main3908_exp_source_v1/units/main_callforward_3908_v1_57.hepta": {
    "bytes": 324340,
    "sha256": "dd5a6230c05676da03b60a8d75bbaf9dbf320c3ea77f859910843c8de24e833a"
  },
  "tools/current_runtime/main3908_exp_source_v1/units/main_callforward_3908_v1_58.hepta": {
    "bytes": 224610,
    "sha256": "ec34864ed3ada441a02d15994f5593371207ca0cfc6cdad1320edeb11ad429cc"
  },
  "tools/current_runtime/main3908_exp_source_v1/units/main_callforward_3908_v1_59.hepta": {
    "bytes": 128811,
    "sha256": "999b60ef365ca8155f30278b18efcbe237f5e7d8e7ea98b29c33692417155005"
  },
  "tools/current_runtime/main3908_exp_source_v1/units/main_callforward_3908_v1_60.hepta": {
    "bytes": 196549,
    "sha256": "f2bacb3bb544aae2860ffacf71bcf3bfe7c76eae00c49e4fe7f63d2d75177ad3"
  },
  "tools/current_runtime/main3908_exp_source_v1/units/main_callforward_3908_v1_61.hepta": {
    "bytes": 74983,
    "sha256": "d7f69c75de671d3bad3d9eb4b19e14380158216891e43c7ce06775b72cf928d4"
  },
  "tools/current_runtime/main3908_exp_source_v1/units/owners.hepta": {
    "bytes": 26483,
    "sha256": "09274f88c68676e369501fbd3883a1799bea857786e6a962dfb8dfb4b177cc19"
  },
  "tools/current_runtime/main3908_exp_source_v1/units/rng03.hepta": {
    "bytes": 23515,
    "sha256": "7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865"
  },
  "tests/main3908_exp_callers13_v1/contract.json": {
    "bytes": 20133,
    "sha256": "53eb26d1d47d1314a318df92378a5f8d9b32ac4a70b0fd521e9f286789be0dbb"
  },
  "tests/main3908_exp_callers13_v1/common.py": {
    "bytes": 7793,
    "sha256": "ef7a087b6be99351a40b5be7824b83afc45b2c404779be4acd82ac6820353c67"
  },
  "tests/main3908_exp_callers13_v1/model.py": {
    "bytes": 6061,
    "sha256": "74561537c095221343b3658d76b76f288c3a16f1a1545dba0cf0f4a090409619"
  },
  "tests/main3908_exp_callers13_v1/native.py": {
    "bytes": 5594,
    "sha256": "29deffe74679d6a82242f6a13b1ae3da3dffa4485b57d6868cc29e67c3729f2d"
  },
  "tests/main3908_exp_callers13_v1/reference.py": {
    "bytes": 8258,
    "sha256": "26eb2e5675d0a0a4b2c45c6e53958f6cc2a9bf95917f565f09554fa3dc8e0d5f"
  },
  "tests/main3908_exp_callers13_v1/run.py": {
    "bytes": 11879,
    "sha256": "a63fc69b6bc53b853cd4a6875300d9c9d0642a6c3a1f3b200c4782e95ed46001"
  },
  "tests/main3908_exp_callers13_v1/read.py": {
    "bytes": 7949,
    "sha256": "7f458af90c48738bf8f17f74312fa799180c691c9af8e6c8a0a3df1d4c22e42e"
  },
  "tests/main3908_exp_callers13_v1/source_guard.py": {
    "bytes": 2198,
    "sha256": "8961b117d4c8588cde86f69268678d8b646799b60d2c4a58a865df7ab5ece256"
  },
  "tests/main3908_exp_callers13_v1/rankn_compare.py": {
    "bytes": 8553,
    "sha256": "f4fa6122d3783058abdc65b125b817eda25042886144d5e9beabdff537a91736"
  },
  "tests/main3908_exp_callers13_v1/reference_install.py": {
    "bytes": 5494,
    "sha256": "afba53c89bf5c172cd609a78ea607ab68d569616ed94f8cb88cbae0610775832"
  },
  "tests/main3908_exp_callers13_v1/runtime-inputs.json": {
    "bytes": 763,
    "sha256": "63175158c3c1edd49a7976de47019832bc0f6a8546e4fc3c005ba23bec1c59c9"
  },
  "tests/main3908_exp_callers13_v1/cases.json": {
    "bytes": 74014,
    "sha256": "78f87b8591ef5cc2de18fa2338529c9922b183c48e1b64e9932845a41d5e2f68"
  },
  "tests/main3908_exp_callers13_v1/source-routes.json": {
    "bytes": 126741,
    "sha256": "b43e6c5a604c51eff71510c7423475574e37dd40255718eaa3b0ff33c2800e01"
  },
  "tests/main3908_exp_callers13_v1/case-routes.json": {
    "bytes": 5698,
    "sha256": "91e1000e451d1dc00c5718e1a8c7b2e439d91801e5f37b34e429b7d6de1116e2"
  },
  "tests/main3908_exp_callers13_v1/README.md": {
    "bytes": 4157,
    "sha256": "42d17b295af631881acffa40d173455479ac909b95cd1fe3e0b0fff25c2c7419"
  },
  "tests/main3908_exp_callers13_v1/check_source.py": {
    "bytes": 9506,
    "sha256": "7ad39ea6751f72c5c040ffa96bc36f852d2cc4ba315cbb2505020a286046902b"
  },
  "tests/main3908_exp_callers13_v1/rankn-native/README.md": {
    "bytes": 1501,
    "sha256": "330ca1460200a4a737354a728fbf8bb02ac14fdd3395a27d240eebd0c86fb9a9"
  },
  "tests/main3908_exp_callers13_v1/rankn-native/basis-cases-f64.json": {
    "bytes": 52371,
    "sha256": "9227821cf03ec57b3e51440c5664aac3575a5742ae4fdf8c09632770dd70bf30"
  },
  "tests/main3908_exp_callers13_v1/rankn-native/basis-partial58-probe.py": {
    "bytes": 11189,
    "sha256": "c7a663527968bb4710b4bccfb43f2984d6125d50fc0a796973446840090ece3e"
  },
  "tests/main3908_exp_callers13_v1/rankn-native/basis-probe-v1.py": {
    "bytes": 9115,
    "sha256": "2473bf283e9c0eb34c8a34d6e33ef25e1749c61964f92ce523cb282d5fecda5d"
  },
  "tests/main3908_exp_callers13_v1/rankn-native/basis-retained16.py": {
    "bytes": 13887,
    "sha256": "584212e2255fe5dc0004488216d2e7acc0609401e0b06bf03fb74547d84a9f69"
  },
  "tests/main3908_exp_callers13_v1/rankn-native/cases.json": {
    "bytes": 42642,
    "sha256": "11b63eeea54355f572df213346580a90ca843ab7e653a2c6b33366627e0e9d09"
  },
  "tests/main3908_exp_callers13_v1/rankn-native/f32-observer-inverse.json": {
    "bytes": 14095,
    "sha256": "28353fc9d113a672d023bcfa4978bf43f83f607b18c2364e1d3c082ff9d19d62"
  },
  "tests/main3908_exp_callers13_v1/rankn-native/observer-basis-pins.json": {
    "bytes": 2584,
    "sha256": "9f806291266d2eb6fbb00a9eed671a23c9a6f44b565e8ed1890ad1f9de14270f"
  },
  "tests/main3908_exp_callers13_v1/rankn-native/observer-basis/basis-lowrank-F32-matmul.hepta": {
    "bytes": 12941,
    "sha256": "e2fe3a9ea484ea070a103008e3229793911e28e9da468456c62bbd96028086a8"
  },
  "tests/main3908_exp_callers13_v1/rankn-native/observer-basis/basis-rankn-probe.py": {
    "bytes": 14590,
    "sha256": "f93a5051c7187ac8d2a75cdca185e1ceaaa6c0e9881b20ecb65c440e292ed286"
  },
  "tests/main3908_exp_callers13_v1/rankn-native/observer-basis/cases.json": {
    "bytes": 463548,
    "sha256": "7a60b0e9de07d52b530e43c0a967274fb4cd6c75bc2596c10f7828a3985db212"
  },
  "tests/main3908_exp_callers13_v1/rankn-native/observer-basis/observer-inverse.json": {
    "bytes": 2688,
    "sha256": "9094f4e7ce3449077119b67a9c94793c323e69af76c01fa4767d9a048ce7e000"
  },
  "tests/main3908_exp_callers13_v1/rankn-native/observer-basis/observer-lowrank-metadata-inverse.json": {
    "bytes": 1664,
    "sha256": "b68f2481a9c896719da0d493996dbdebc5d1f1cee9e258131adeea735919649f"
  },
  "tests/main3908_exp_callers13_v1/rankn-native/observer-basis/original-true-asstrided-contracts.json": {
    "bytes": 48517,
    "sha256": "fc6de15cf60c88ce51a33f3c1b6e0b6ea3d46a2690e32a0993759211514e41a3"
  },
  "tests/main3908_exp_callers13_v1/rankn-native/observer-basis/original/basis-f32-f64-probe.py": {
    "bytes": 12135,
    "sha256": "e018c110a82686109266037141d468f8752bc4c6f58e3ca84cb507c64b4f35ee"
  },
  "tests/main3908_exp_callers13_v1/rankn-native/observer-basis/original/basis-half-native.py": {
    "bytes": 29406,
    "sha256": "9c2cd19a5bb04eaa037f5905a52bce2dcc31042101f72d07e71205745160a14f"
  },
  "tests/main3908_exp_callers13_v1/rankn-native/observer-basis/original/four-dtype-observer-inverse.json": {
    "bytes": 731,
    "sha256": "a181389b228c6314b08b42230e34dfe372980d4bc87d7b1034c9b7ba8397c41c"
  },
  "tests/main3908_exp_callers13_v1/rankn-native/observer-basis/original/lifetime.py": {
    "bytes": 4315,
    "sha256": "f04410021c1b9a7ed239f49bbb1314ca9a08d34ca744279b793e8a4c7614689f"
  },
  "tests/main3908_exp_callers13_v1/rankn-native/observer-basis/original/literal_encoding.py": {
    "bytes": 722,
    "sha256": "bd1e310490b0859ffa523afe770df7031ff767fd33e7f74554fb68264986eaf2"
  },
  "tests/main3908_exp_callers13_v1/rankn-native/observer-basis/original/memory.py": {
    "bytes": 1031,
    "sha256": "b667dcc5b3537372621acc4b88ccc3f4c61c0bf8b8fe8f489c3bcce754b6f9c3"
  },
  "tests/main3908_exp_callers13_v1/rankn-native/observer-basis/original/owner_client.py": {
    "bytes": 9780,
    "sha256": "dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b"
  },
  "tests/main3908_exp_callers13_v1/rankn-native/observer-basis/original/probe.py": {
    "bytes": 12123,
    "sha256": "d3e7a3cfa38af26ab54d5be45d185d8e8abd3f82fcd8423f8e6025fbfede57aa"
  },
  "tests/main3908_exp_callers13_v1/rankn-native/observer-basis/original/protocol.py": {
    "bytes": 4215,
    "sha256": "7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9"
  },
  "tests/main3908_exp_callers13_v1/rankn-native/observer-basis/plan.py": {
    "bytes": 4262,
    "sha256": "499bcd188025ac02ee588e39a2a4f4c74cbab7ee9e587b3d7859eb84457e8df2"
  },
  "tests/main3908_exp_callers13_v1/rankn-native/observer-basis/probe.py": {
    "bytes": 15379,
    "sha256": "431e321d01f9cd50aa15ee482e7e1f7ba74e2cc8bd8f34f0bfccff8145b9d9f7"
  },
  "tests/main3908_exp_callers13_v1/rankn-native/observer-basis/process.py": {
    "bytes": 9586,
    "sha256": "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
  },
  "tests/main3908_exp_callers13_v1/rankn-native/observer-basis/source-index.json": {
    "bytes": 2687,
    "sha256": "c7f2023d12458da3d67a7e955698264d80686c37954ae70a5bacedbab1bccf97"
  },
  "tests/main3908_exp_callers13_v1/rankn-native/observer-capture-inverse.json": {
    "bytes": 10121,
    "sha256": "22277916865ad5421108812642b721053e8e5d52d74d8ca74d3c5777e57b6f6e"
  },
  "tests/main3908_exp_callers13_v1/rankn-native/owner.py": {
    "bytes": 2761,
    "sha256": "8d08af02cb71ecdf82bcb1ae3e17fe21e83480d474097297e1787cdd66b1ac80"
  },
  "tests/main3908_exp_callers13_v1/rankn-native/partial58-probe-inverse.json": {
    "bytes": 6572,
    "sha256": "4739ee3035b48bfd8d9a16aefb16b924c90cf077aa5ca422e3b963b584c7d3c9"
  },
  "tests/main3908_exp_callers13_v1/rankn-native/probe.py": {
    "bytes": 15055,
    "sha256": "b10665b8066e0175188d2bf07ef91d489ee79f0749746fe21748c57a1da66700"
  },
  "tests/main3908_exp_callers13_v1/rankn-reference/driver.py": {
    "bytes": 3077,
    "sha256": "e618a8fd201cbc8454aae815b0cc28be0ae42f5b6343843bbb6681b6fcf887d2"
  },
  "tests/main3908_exp_callers13_v1/rankn-reference/original-reference.py": {
    "bytes": 6791,
    "sha256": "e4b4723131b52f564e35e283246a9b97ba391dc79aa94be27a9d19dea025eae2"
  },
  "tests/main3908_exp_callers13_v1/source-units/main_callforward_3908_v1_19.hepta": {
    "bytes": 236752,
    "sha256": "81d73095be75f6d5a708f475f3db7d2e3e292e5db71dc16f1a9dd4c7306c3f78"
  },
  "tests/main3908_exp_callers13_v1/source-units/main_callforward_3908_v1_28.hepta": {
    "bytes": 266312,
    "sha256": "13d78d2898dd545210c43a655cb0d05dd737168ecb539f156d5379e2bfabaca2"
  },
  "tests/main3908_exp_callers13_v1/source-units/main_callforward_3908_v1_29.hepta": {
    "bytes": 221914,
    "sha256": "619fff60804168652a87c12a45cf4e36092940ea8b924b240ae10504b77b6ce7"
  },
  "tests/main3908_exp_callers13_v1/source-units/main_callforward_3908_v1_30.hepta": {
    "bytes": 250317,
    "sha256": "82e4b7cd15aa427d4e2308624d29bb3500c0d7e416366d502226da4c9ca47c7b"
  },
  "tests/main3908_exp_callers13_v1/source-units/main_callforward_3908_v1_32.hepta": {
    "bytes": 235109,
    "sha256": "7398dab2ebc73de5eddfe58e475ab1892ae19ac71926971cf3bfc36f1461747b"
  },
  "tests/main3908_exp_callers13_v1/source-units/main_callforward_3908_v1_35.hepta": {
    "bytes": 186986,
    "sha256": "ed4d92afc5be68300967dbbc79567b257ea98e5c7b4a2e2f7f0ee5010914c793"
  },
  "tests/main3908_exp_callers13_v1/source-units/main_callforward_3908_v1_53.hepta": {
    "bytes": 260837,
    "sha256": "9c5c1947ec37be1f1d93d961d5f2c433c17ae2e4aa271d5288ed84a83357ace6"
  },
  "tests/main3908_exp_callers13_v1/source-units/main_callforward_3908_v1_34.hepta": {
    "bytes": 188768,
    "sha256": "504df03e63d0402d535863dbb4358bb1fd041c06fc5c91377796b3e8a3c04942"
  },
  "tests/main3908_exp_callers13_v1/source-units/main_callforward_3908_v1_15.hepta": {
    "bytes": 229429,
    "sha256": "31c44e157eff2591aaab347ca3ca95a32c665eee486e0dd20f3deac91fca9f38"
  },
  "tests/main3908_exp_callers13_v1/source-units/main_callforward_3908_v1_58.hepta": {
    "bytes": 224610,
    "sha256": "ec34864ed3ada441a02d15994f5593371207ca0cfc6cdad1320edeb11ad429cc"
  },
  "tests/main3908_exp_callers13_v1/source-units/main_callforward_3908_v1_50.hepta": {
    "bytes": 228255,
    "sha256": "fe2381bcc0753869a8b24090ab8f397903dfb56406f09fc670ae3291722dfb7f"
  },
  "tests/half_logical/__init__.py": {
    "bytes": 83,
    "sha256": "4c5fbdf0c7f8da54986ba8c0aef475abc92284941bcf215c0545a3528dc8b8fb"
  },
  "tests/half_logical/reference.py": {
    "bytes": 10182,
    "sha256": "5bb6a3804717968dba37f3174809a7c1eee5b225f0a3085b44fcec7656155528"
  },
  "tests/half_logical/native.py": {
    "bytes": 29406,
    "sha256": "9c2cd19a5bb04eaa037f5905a52bce2dcc31042101f72d07e71205745160a14f"
  },
  "tests/numeric_predicates/__init__.py": {
    "bytes": 84,
    "sha256": "7d9b42b2f3b86a533773fdb030f2cb539632f68ffdb22874a5071d0a4cc1b64f"
  },
  "tests/numeric_predicates/reference.py": {
    "bytes": 6360,
    "sha256": "3ec85934110f2d8f273bc1e209a9c9ce13331cc4ff915dc9d7058d81913d0abd"
  },
  "tests/numeric_predicates/native.py": {
    "bytes": 12082,
    "sha256": "c0e9d1ba6f0dac5499f091333611a5bea0fb6f4a25e74faa39f35486fd404d2d"
  },
  "tests/numeric_predicates/cases.py": {
    "bytes": 5237,
    "sha256": "e69bebed091db88ef81eda2ea2052af6b2d88c74840909ee27e2cbdf6a9ec694"
  },
  "tests/forward_nograd/__init__.py": {
    "bytes": 0,
    "sha256": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
  },
  "tests/forward_nograd/reference.py": {
    "bytes": 10545,
    "sha256": "fcc870bfc6267afe25d46bfcbd4db6aa1b9684e675e53e7a3807a86274b723ab"
  },
  "tests/forward_nograd/native.py": {
    "bytes": 12126,
    "sha256": "11b652b683feef6b6404f41fc1c1247790b2d6ca380dc76f2d812dddec8c895e"
  },
  "tests/forward_nograd/cases.py": {
    "bytes": 6421,
    "sha256": "e97359274f9385e0e76879762d7c9c099055d90eb34655d4da77c0922e777066"
  },
  "tests/current_runtime_process.py": {
    "bytes": 9586,
    "sha256": "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
  },
  "tests/differentiable_view_native_review/protocol.py": {
    "bytes": 4215,
    "sha256": "7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9"
  },
  "tests/differentiable_view_native_review/owner_client.py": {
    "bytes": 9780,
    "sha256": "dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b"
  },
  "tests/pytorch_oracle.py": {
    "bytes": 61783,
    "sha256": "ef8fe89aa7dbff4ee03f9d5762d2736a3648d9e48e97ad5df7bec615676f04ae"
  },
  "tests/pinned_reference_custody.py": {
    "bytes": 52536,
    "sha256": "fa91a644b8743493ed6ed8f29da966494983cf5eed7300faa715ee4e08c7212e"
  },
  "tests/prepare_independent_reference_wheel.py": {
    "bytes": 4634,
    "sha256": "33622d27709d77e9beb983404acfda31c7c6665839090b501ef5fd284d8f5cd8"
  },
  "compatibility/pytorch-oracle-lock.json": {
    "bytes": 5018,
    "sha256": "ca2e54ce65083bbe0ab3d47b6878971271765ab35a9dd70725fa345fceed3944"
  },
  "compatibility/pytorch-reference-requirements.txt": {
    "bytes": 447,
    "sha256": "cd49cdce73d64b096d08b346f171d13c29fd1c40b40e3845383b05c9ac4a0b89"
  },
  "compatibility/pytorch-official-wheel-members.json": {
    "bytes": 2227036,
    "sha256": "0e5377c5bd2767e35bfbcb81346dbc522ad9864e0d2d68b6a3705e0befd042f0"
  },
  "compatibility/upstream-lock.json": {
    "bytes": 2743,
    "sha256": "d204c5a8268a0d0f0a1dd162b5e0ab184beee83310bcad643b084deb691f3f49"
  },
  "tools/current_runtime/integrated_activation_f32/qualify_silu.py": {
    "bytes": 19165,
    "sha256": "709cb3e709903302bc826a1bb23fb3506f168f9c6f9f4d26f0bb5e3427da8d11"
  },
  "tools/current_runtime/main3908_half_exhaustive_v1/contract.json": {
    "bytes": 26223,
    "sha256": "a783252b4866c5ddac81c96578a3e6a3d51d61019b9ae1a4fa198cd78de3a906"
  },
  "tools/current_runtime/main3908_half_exhaustive_v1/README.md": {
    "bytes": 6873,
    "sha256": "320fd1fdc3499f0af34b7e23c3683036dc05153ad305dcedea3cc9b3ded1c6a5"
  },
  "tools/current_runtime/main3908_half_exhaustive_v1/acceptance-derivations.json": {
    "bytes": 53875,
    "sha256": "51b9b7799ea60938512da1ab5e806e8314295c359e7973c04d9cb0add462b5c0"
  },
  "tools/current_runtime/main3908_half_exhaustive_v1/check_source.py": {
    "bytes": 17236,
    "sha256": "33584cfbc424958daa693cae6093850380d11e712223319c581bbaf5793f2576"
  },
  "tools/current_runtime/main3908_half_exhaustive_v1/common.py": {
    "bytes": 9550,
    "sha256": "5792cbac952a439fb051cb6b2bc26612eb63228d48fff73950579f1614edc95b"
  },
  "tools/current_runtime/main3908_half_exhaustive_v1/f64-cases.json": {
    "bytes": 45137,
    "sha256": "897955ae779ab9387b14340fde21b76a1a43ed3d9b8daefb85767c0322e0b5e5"
  },
  "tools/current_runtime/main3908_half_exhaustive_v1/f64-import-derivations.json": {
    "bytes": 37574,
    "sha256": "5dfa2ee00b6fa623ea5092dd063b145c8b2bbcaa42a171b7c12b146f24b1ede0"
  },
  "tools/current_runtime/main3908_half_exhaustive_v1/f64_cases.py": {
    "bytes": 2382,
    "sha256": "6c7f64f54fdaabfb717c034770c644dc329727ae6f3063c1ef7995625f63b2fd"
  },
  "tools/current_runtime/main3908_half_exhaustive_v1/f64_compare.py": {
    "bytes": 3514,
    "sha256": "4666ec0af1285a8d119acdf5287cd976a5c01b629321487ac86ef3b8001b83ad"
  },
  "tools/current_runtime/main3908_half_exhaustive_v1/f64_engine.py": {
    "bytes": 8101,
    "sha256": "0b78a27a2d592524545f07584dc3f17661787fed82c9c9bfbc6baea4b33be39e"
  },
  "tools/current_runtime/main3908_half_exhaustive_v1/f64_io.py": {
    "bytes": 13721,
    "sha256": "39c103689178d99a8c94d691a518e909d89f31b4b41ebe9fe764bcee32a03dfe"
  },
  "tools/current_runtime/main3908_half_exhaustive_v1/f64_reference.py": {
    "bytes": 6867,
    "sha256": "d7ef53208cbeed53c37ca580aef413c97c1a22e4dc38e90c807f5b478c59bda4"
  },
  "tools/current_runtime/main3908_half_exhaustive_v1/f64_sessions.py": {
    "bytes": 4772,
    "sha256": "c6fc5a2195f2cd1bfb47c22b0e561922d84f061b0e949a1eff0010be9399fc64"
  },
  "tools/current_runtime/main3908_half_exhaustive_v1/half_acceptance.py": {
    "bytes": 6939,
    "sha256": "5062e57a8c21e4db36e6a121ed6e3d44e51f297622b08824f814872269ce9434"
  },
  "tools/current_runtime/main3908_half_exhaustive_v1/half_exp.py": {
    "bytes": 30234,
    "sha256": "247588244caab464105bcfada0dc73a2edc30d3662661c014f0322ce5cb9d1d2"
  },
  "tools/current_runtime/main3908_half_exhaustive_v1/half_read.py": {
    "bytes": 13428,
    "sha256": "9a522721ce54e67c11881bae7828a4c47f2fe2add537fbbf9ae92480d465de11"
  },
  "tools/current_runtime/main3908_half_exhaustive_v1/half_run.py": {
    "bytes": 3723,
    "sha256": "400d887db813638ca001040acdff3ce12c6e4079d3e69e794f3e574e89e4cf25"
  },
  "tools/current_runtime/main3908_half_exhaustive_v1/half_sigmoid.py": {
    "bytes": 30294,
    "sha256": "9cb013ee3baecdc4fc855a93d36357ae4d0eaa623040de54b3e1feebc9c949b2"
  },
  "tools/current_runtime/main3908_half_exhaustive_v1/half_tanh.py": {
    "bytes": 30249,
    "sha256": "c455e860c73216b623d1265f22cc1d1b2e13bb23ab4f40c6963e5757faf7a852"
  },
  "tools/current_runtime/main3908_half_exhaustive_v1/legacy_preparation.py": {
    "bytes": 3692,
    "sha256": "a7a2f7ada5890b1c1583c0f86f4d7efeb96f5ea3093d21c21f60d2bfbd15f29a"
  },
  "tools/current_runtime/main3908_half_exhaustive_v1/observer-derivations.json": {
    "bytes": 205504,
    "sha256": "4f9205095d3be94671914009f2e93eb93d771e55a0f083e4599e27fae132928f"
  },
  "tools/current_runtime/main3908_half_exhaustive_v1/original597-source-status.json": {
    "bytes": 3315,
    "sha256": "ebb76591fb57ffa229c313fbf87146c8283fcd623aaa878287b2f513c3aa3c7a"
  },
  "tools/current_runtime/main3908_half_exhaustive_v1/private_reference.py": {
    "bytes": 6860,
    "sha256": "de03220a969f9799c41465351dc82be5ef52253813f64266a8546a6b876d2f62"
  },
  "tools/current_runtime/main3908_half_exhaustive_v1/read.py": {
    "bytes": 11470,
    "sha256": "9e77f50d8092e5d16d902f6d2cbe1c67924d2dc2a8dba2368a88291d798ea29e"
  },
  "tools/current_runtime/main3908_half_exhaustive_v1/reference_preparation.py": {
    "bytes": 5067,
    "sha256": "29b1d6235e86d6f6d859d35ef2eefc7aaa5dff170c853e93f81ba582f5a40fab"
  },
  "tools/current_runtime/main3908_half_exhaustive_v1/run.py": {
    "bytes": 9934,
    "sha256": "c22c600a76a132b6c8aaa93d59ceaa33123d45b63c452cbd41a5784ab0f8b6f3"
  },
  "tests/f64_shared_vml_autograd597_v1/admission.py": {
    "bytes": 2625,
    "sha256": "09a8c285014a2bb3f145fb5b2fdc23f1f4ea0aefb116cb2d0af060665ceb8a6d"
  },
  "tests/f64_shared_vml_autograd597_v1/binding.py": {
    "bytes": 4685,
    "sha256": "3a6488524d08b67f4aac050193d306c682a5bbce2406fa2844883fd564c1a71a"
  },
  "tests/f64_shared_vml_autograd597_v1/engine.py": {
    "bytes": 8091,
    "sha256": "390ca85b3bbe77d7a57d560b222681a17f1ea5e774e704232163694741ef8d3b"
  },
  "tests/f64_shared_vml_autograd597_v1/evidence.py": {
    "bytes": 9816,
    "sha256": "296209c21cb6c75043b367ab4e06b47e6093eca2f858e8c10a3a6ce0de8d37ff"
  },
  "tests/f64_shared_vml_autograd597_v1/native.py": {
    "bytes": 6042,
    "sha256": "1e973ef46628c021612f612b4680b0f0ebb620741e25401d1fe16b4128f8b436"
  },
  "tests/f64_shared_vml_autograd597_v1/read.py": {
    "bytes": 9146,
    "sha256": "0f82102c2676361fa94160d5ba60b89bfa3e79e623fa81e6d8f42acf856af876"
  },
  "tests/f64_transcendental_wide_v1/compare.py": {
    "bytes": 3514,
    "sha256": "4666ec0af1285a8d119acdf5287cd976a5c01b629321487ac86ef3b8001b83ad"
  },
  "tests/f64_transcendental_wide_v1/engine.py": {
    "bytes": 4747,
    "sha256": "437ed42cfbdf350bef5e6217a1838395ecd74a8796a160f33eec865943ea7e26"
  },
  "tests/f64_unary_autograd_mathematics_v1/cases.py": {
    "bytes": 10017,
    "sha256": "6ebee02ac106da7b0fe2bbb775630b6691388c695a5db7c4c8d2651da8705b3b"
  },
  "tests/f64_unary_autograd_mathematics_v1/contract.json": {
    "bytes": 2296,
    "sha256": "2d98015aa4491ac4532c0e8d129b9089c7f13e2910c6e9884e50149a55c4cff1"
  },
  "tests/f64_unary_autograd_mathematics_v1/numeric.py": {
    "bytes": 7327,
    "sha256": "4c3640cdd20740a703be6540ae95ac75a4e481dc388f45bb7369188194b82ea8"
  },
  "tests/f64_unary_autograd_mathematics_v1/read.py": {
    "bytes": 10318,
    "sha256": "3aa74cbde924374724f0e9c8b4036df5d20c5a7e594790d90168d118d6958a24"
  },
  "tests/integer_tensor_review/wire/owner_client.py": {
    "bytes": 9780,
    "sha256": "dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b"
  },
  "tests/integer_tensor_review/wire/protocol.py": {
    "bytes": 4215,
    "sha256": "7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9"
  },
  "tools/current_runtime/build.py": {
    "bytes": 18770,
    "sha256": "9c93f8ff3fcfda8358e51a4c12efb3b0e0962abed9b5a750ca32d5a5568ac14d"
  },
  "tools/current_runtime/half_exp/cases.py": {
    "bytes": 3538,
    "sha256": "d38cbe51d9eaf9e9be643f86ce53a3f797026bc0172c7babc9cd5d22fa0cab85"
  },
  "tools/current_runtime/half_exp/ci.py": {
    "bytes": 9326,
    "sha256": "999f34651f86073d6d5f5153c7609f40b092c25f9f52ab26a5b3d46718564de4"
  },
  "tools/current_runtime/half_exp/execution.json": {
    "bytes": 1782,
    "sha256": "9763e17a9be46dc34f3ea1cd5bd717a3eeb6e75028e3915e2aadf3d1c1d27893"
  },
  "tools/current_runtime/half_exp/exp.hepta": {
    "bytes": 3376,
    "sha256": "f63d2efdcd67603d8d6017bfb73231efa2b033c370cd02306cb5d7fcef44b9f2"
  },
  "tools/current_runtime/half_exp/project.py": {
    "bytes": 6369,
    "sha256": "f86518c8da57849b6d308b5428c64ac6106f74445501692812791865346c6085"
  },
  "tools/current_runtime/half_exp/qualify.py": {
    "bytes": 29165,
    "sha256": "0e3067ab2b55b7c6cdbdfcbc01e829a80ffccd4a57c3814a80967f70eb938509"
  },
  "tools/current_runtime/half_exp/README.md": {
    "bytes": 6947,
    "sha256": "52235c25daa7e359ca9579836f1b28864528cc34f01580658bef32c8c82f401a"
  },
  "tools/current_runtime/half_exp/reference.py": {
    "bytes": 5984,
    "sha256": "8a713258afa5f348c52c5401319ee8bf6d2d7aaf5b5c8fbef709af2ed9fa0317"
  },
  "tools/current_runtime/half_exp/source_controls.py": {
    "bytes": 2579,
    "sha256": "68b74b57debc9c850ed6dda2e16febdc72e2b2fb5ae041321e1a9dc261889f25"
  },
  "tools/current_runtime/half_exp/source-contract.json": {
    "bytes": 5206,
    "sha256": "f954ede5e7eeefbdeb8b1fcb077fda0f5d8ad323f31c53f38d3157c05e846f71"
  },
  "tools/current_runtime/half_exp/unary.hepta": {
    "bytes": 1040,
    "sha256": "b6cda87da42caf00f8414558302b16e7aba9db46cc54d7a83d635edf2128070c"
  },
  "tools/current_runtime/half_sigmoid/cases.py": {
    "bytes": 3558,
    "sha256": "a9ce54be8d7b5e09247131c71eae9554dcdb000c9ff178307b6c73a792718fe7"
  },
  "tools/current_runtime/half_sigmoid/ci.py": {
    "bytes": 9338,
    "sha256": "e89544e6052450cfe99bc785e2d8a68ed176b6b9648fc66d724f8929131eb325"
  },
  "tools/current_runtime/half_sigmoid/execution.json": {
    "bytes": 1319,
    "sha256": "3ff70cadad9c3d9c4eee7f06d424b035c019b6488eab2528434f74b135aa91f9"
  },
  "tools/current_runtime/half_sigmoid/project.py": {
    "bytes": 6499,
    "sha256": "e47a6e5fbd4c0adbb40ef97218469cf1cbc7c19e4d6a08bd4c6c2d830a493eb7"
  },
  "tools/current_runtime/half_sigmoid/qualify.py": {
    "bytes": 29221,
    "sha256": "b311f8123d97250c49a08d630ae23fb47e46c333df72f94e83b0a9fd92ec9de8"
  },
  "tools/current_runtime/half_sigmoid/README.md": {
    "bytes": 6577,
    "sha256": "1ee18b1529f05a087a7bad7553aef889d27f27619824386c5d5062bfe7346544"
  },
  "tools/current_runtime/half_sigmoid/reference.py": {
    "bytes": 6896,
    "sha256": "41553a39d8693285d9cd16f01e5f890a7cd11c68a16f055622a178e94b4ce7dd"
  },
  "tools/current_runtime/half_sigmoid/sigmoid.hepta": {
    "bytes": 3897,
    "sha256": "ae62060654afd25a789169b99ce0bf7d3a875b8def2f4c7a39ad851f3e286b44"
  },
  "tools/current_runtime/half_sigmoid/source_controls.py": {
    "bytes": 2599,
    "sha256": "ac94cb1121359c94a3613f5f09b89a807c7c277b94b82701d7d2f17efbf7d3aa"
  },
  "tools/current_runtime/half_sigmoid/source-contract.json": {
    "bytes": 5484,
    "sha256": "0e115462d753516a3c197e77da919cc26bfefe1315bd85d1113fe96cea87d1d4"
  },
  "tools/current_runtime/half_sigmoid/unary.hepta": {
    "bytes": 1056,
    "sha256": "c13457af5766f6a5f01bb5de20b7c2789f3e7424e0aa2fea408ed7a0762c2929"
  },
  "tools/current_runtime/half_tanh/cases.py": {
    "bytes": 3537,
    "sha256": "a87f405ecceb831532e1689e938232e09885a10b3dbf7ff7fd5c173fc9e8857f"
  },
  "tools/current_runtime/half_tanh/ci.py": {
    "bytes": 9330,
    "sha256": "c0b8e648fa7f116b89d8fd26e084b98b81d5edc1ced7c6642946d608b9b3a0b3"
  },
  "tools/current_runtime/half_tanh/execution.json": {
    "bytes": 1840,
    "sha256": "0a37c933b8acc28474f010ea0f710a6d4a745af7c4658ef59a16363d982a3569"
  },
  "tools/current_runtime/half_tanh/project.py": {
    "bytes": 6441,
    "sha256": "554b14923a2285ace05d6decb0b6090eaf9e3c9fd6d584029fbae290e4a2d73c"
  },
  "tools/current_runtime/half_tanh/qualify.py": {
    "bytes": 29179,
    "sha256": "5ff4856a26d33395cbd0ed0de525c96c611e0bffae83d0f59721ba4611531ca1"
  },
  "tools/current_runtime/half_tanh/README.md": {
    "bytes": 6173,
    "sha256": "8166940d0ae12f9bf597595028e1dd547fe93d2455501640c62f8c8e2defa089"
  },
  "tools/current_runtime/half_tanh/reference.py": {
    "bytes": 6135,
    "sha256": "fa97e3cf4d83abf3f98996683c74a0721fd22135f2e113c2ed645a6aa4c4255c"
  },
  "tools/current_runtime/half_tanh/source_controls.py": {
    "bytes": 2584,
    "sha256": "4d97642e2e81dc5e5114070cfb8d98cc9bfc680054940165111a52612fcbb721"
  },
  "tools/current_runtime/half_tanh/source-contract.json": {
    "bytes": 5536,
    "sha256": "64dadbbbe4a70fc8cbb74346d30117f3f374cdfbad1a7990b3aaf343123986e7"
  },
  "tools/current_runtime/half_tanh/tanh.hepta": {
    "bytes": 3161,
    "sha256": "41c9f128d4c46704e2cb474d36ee086b8e212fdc7b11c85f9e0bbb2b05ba737b"
  },
  "tools/current_runtime/half_tanh/unary.hepta": {
    "bytes": 1056,
    "sha256": "404137e156c6261d535b032e8f21d5f8643db6a73522a01b5f731d651e0b03ce"
  },
  "tools/current_runtime/half_view_unary/cases.py": {
    "bytes": 3787,
    "sha256": "5720af9b38ea3881f9c7f191e656c8aac4230ed7c458be06e220270b237306ae"
  },
  "tools/current_runtime/opt_in_count_nonzero/lifecycle.py": {
    "bytes": 3161,
    "sha256": "651a647df22f60576993488ffa4269f2b6beac23d92f5a19b7403516c3897ab8"
  },
  "tools/current_runtime/opt_in_count_nonzero/qualify.py": {
    "bytes": 16901,
    "sha256": "06429cf85a2f813657443ed785e728fa99379b9125058282c62576980663c3d2"
  },
  "tools/current_runtime/opt_in_empty_f32_view/offset_live.hepta": {
    "bytes": 5573,
    "sha256": "f7001b3fd0644471063ed6426350da5a617f1173babefc559fea4de7d117d02e"
  },
  "tools/current_runtime/opt_in_empty_f32_view/project.py": {
    "bytes": 4730,
    "sha256": "c4f475b4a7b2290d188c89639e736d43ab88702414f43c0ccea47d15df1634b2"
  },
  "tools/current_runtime/opt_in_empty_f32_view/public_f64_empty_strided_view.hepta": {
    "bytes": 24722,
    "sha256": "20ffef5d7a8e7a721bb95823fe3126cce2cf7f6b444bde63ef8eb1fa818b1522"
  },
  "tools/current_runtime/opt_in_empty_f32_view/so_tensor_live.hepta": {
    "bytes": 6539,
    "sha256": "3136cb0b9c8c652e44dc071660af3daa482456159da01d99b72f7b9db3e4a094"
  },
  "tools/current_runtime/opt_in_empty_f32_view/source-contract.json": {
    "bytes": 1812,
    "sha256": "8cb2051557c6e313f5a5b9dc11d04b9f0d1606c8b3654aedd65c3ec6d033fbf6"
  },
  "tools/current_runtime/opt_in_empty_f32_view/to_strided_view.hepta": {
    "bytes": 5317,
    "sha256": "b9776a5432c45facce166d910bb79f5b0b925f6272de73d6ae5ecdc3d56fe3c0"
  },
  "tools/current_runtime/opt_in_half_strided_view/offset_live.hepta": {
    "bytes": 6361,
    "sha256": "82d9ed4f68c685c4a6577dc895dca5d102ec3141b16716cb69b3427eb9408d91"
  },
  "tools/current_runtime/opt_in_half_strided_view/project.py": {
    "bytes": 5356,
    "sha256": "706a90a4ea1a6e1b7dd9b4537569b8163931a0afdfc7f6814fd6f66bc27d62f1"
  },
  "tools/current_runtime/opt_in_half_strided_view/public_f64_empty_strided_view.hepta": {
    "bytes": 24936,
    "sha256": "e8d279a8e009e8910fbfd22f781a16a4364416ce92807b246b1662f91cf9bb5f"
  },
  "tools/current_runtime/opt_in_half_strided_view/qualify.py": {
    "bytes": 19404,
    "sha256": "b971e1380b91e33f79ff88c2bb8aaf007fd76e202481b60451833b22eb7d1a00"
  },
  "tools/current_runtime/opt_in_half_strided_view/so_tensor_live.hepta": {
    "bytes": 6543,
    "sha256": "870008810c809a4039bca043f8f07e407109722daaedadd165caf808125ca83b"
  },
  "tools/current_runtime/opt_in_half_strided_view/source-contract.json": {
    "bytes": 2271,
    "sha256": "63e05535b6a01320b6cfcde4f3d1e655e1d6d2f96362068e3255e1cf36f19c4d"
  },
  "tools/current_runtime/opt_in_half_strided_view/to_command.hepta": {
    "bytes": 2740,
    "sha256": "58abe2d4cae82373fa968a25e6a82f52b0c4e8700f47b967a0bc5209b08bd2f4"
  },
  "tools/current_runtime/opt_in_half_strided_view/to_strided_view.hepta": {
    "bytes": 5625,
    "sha256": "ce989d0b4575f91682bc3c896e9ccc99bb5b943794e53d33fee9198da5b63450"
  },
  "tools/current_runtime/opt_in_integral_prod/qualify.py": {
    "bytes": 13288,
    "sha256": "63cccdb9af6dcd5d848850e0ba25c1160c3440d0c004bb0283edbd86c8e396b5"
  },
  "tools/current_runtime/opt_in_round_rne/qualify.py": {
    "bytes": 19735,
    "sha256": "e517317bdfbbe668e0278530837fa0e36aaad083d8b9723b781e7f9fa1a5ea24"
  },
  "tools/current_runtime/opt_in_unary_strided/project.py": {
    "bytes": 4836,
    "sha256": "b52c55509e6e1c512c585e644bc2c5d8ef4c0b3e1881fa9b424b574c6cd992ce"
  },
  "tools/current_runtime/partition.py": {
    "bytes": 6360,
    "sha256": "72dfb4337b84d810e28d5fa664198200001783d860a230e027906890e20685d4"
  },
  "tools/current_runtime/source/units/owners.hepta": {
    "bytes": 18082,
    "sha256": "867a27b3a86634ea6a873909eb8bc16d5d8027c98c7cb9340376fba51312ec86"
  },
  "tools/current_runtime/source/units/rng03.hepta": {
    "bytes": 23515,
    "sha256": "7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865"
  },
  "tools/current_runtime/unified_cpu/qualify.py": {
    "bytes": 22240,
    "sha256": "4e39fabfcdf2975b40f024420163e1af02926e98b17f9de1b95c68353ed95b8b"
  },
  "tools/stack_budget/inspect_stack.py": {
    "bytes": 4962,
    "sha256": "71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92"
  },
  "tools/current_runtime/main3908_half_prepared_inputs_v1/inputs.json": {
    "bytes": 13629,
    "sha256": "309b67c5970b748b4a2a39588b44124198c57e95393231bf6224df8971eacfd7"
  },
  "tools/current_runtime/main3908_half_prepared_inputs_v1/prepare.py": {
    "bytes": 15573,
    "sha256": "1ed492b0e6fef203d8d998fb2e8592d47a026958d1a800dd55cbe5917cc0e223"
  },
  "tools/current_runtime/main3908_half_prepared_inputs_v1/check_source.py": {
    "bytes": 10964,
    "sha256": "a0f978894ce597b4245b1d15d121114abb518daf22d1b2f661dc4985d15ea34a"
  },
  "tools/current_runtime/main3908_half_prepared_inputs_v1/README.md": {
    "bytes": 2453,
    "sha256": "39f6b8afd4a505f7ee68806a37a74f11c2f2466c082743f25cfd4445bfd32bdf"
  },
  "tools/current_runtime/unified_autograd/prepare.py": {
    "bytes": 8140,
    "sha256": "2a52dd633d3ab4b8b46952330120cb20e3676ebf8d81e641d69d6d7e37d91904"
  },
  "tools/current_runtime/unified_autograd/fixed.py": {
    "bytes": 7695,
    "sha256": "540ab8ca5bc49e18de86bfceaf8fb12a7d7e61f934b5c7bd338829bc41f8075a"
  },
  "tools/current_runtime/unified_autograd/expanded.py": {
    "bytes": 14775,
    "sha256": "8a166b2908cb56c4472c97dcbe18298cf2d54303cd5928a37730771aab21ee40"
  },
  "tools/current_runtime/unified_autograd/compose.py": {
    "bytes": 5106,
    "sha256": "99108d175270380ee7e5f612dc57445ed74d9802700f61bd9fb6ced66bfeca93"
  },
  "tools/current_runtime/unified_round_arg/compose.py": {
    "bytes": 7095,
    "sha256": "e0e73b5c03c0bf56a06a7c96e64730cde42d4d738c33dbed3276d2d67c27d25d"
  },
  "tools/current_runtime/opt_in_f32_add_bits/project.py": {
    "bytes": 3892,
    "sha256": "3e6ba69e523595d88bc5ee8dd9c95551af9b91a439738a62aa73219e6741be09"
  },
  "tools/current_runtime/opt_in_f32_incoming_bits/project.py": {
    "bytes": 3924,
    "sha256": "297c3d7c3d2dddfe63d893a951d03771bee0ece9e8816223847d1cd0bcaeac00"
  },
  "tools/current_runtime/opt_in_round_rne/project.py": {
    "bytes": 3336,
    "sha256": "e7b90d99f230b80cfd7ad9a745374381889671e50990e9e4f62ccf6c00a71bf5"
  },
  "tools/current_runtime/opt_in_round_autograd/project.py": {
    "bytes": 7270,
    "sha256": "ce8054c811eb4388e45e44f7081804b70bff165562720fb38cc3a35def555adb"
  },
  "tools/current_runtime/opt_in_round_strided/project.py": {
    "bytes": 4844,
    "sha256": "3add767d81a59da7ffd64420880cec065630f5d5dbd658e1df9269437697fec3"
  },
  "tools/current_runtime/round_strided_autograd/project.py": {
    "bytes": 4719,
    "sha256": "021343f6695032a35e645b15a49dcaa736db965f39d0f9ffef374e3792b601af"
  },
  "tools/current_runtime/opt_in_rounding_autograd/project.py": {
    "bytes": 8410,
    "sha256": "ae8c535c98877d180d6c32653b55607e24718c5b271c4292ecfa426706e06d4b"
  },
  "tools/current_runtime/opt_in_abs_f32_autograd/project.py": {
    "bytes": 6422,
    "sha256": "c86afa161c7d22df15fdbceb080d23aae156f293b699098307c4b4a6eb2e8746"
  },
  "tools/current_runtime/opt_in_f64_unary_strided/project.py": {
    "bytes": 4989,
    "sha256": "7d2386a4a4accc0b514826196f38c00fc9f72b655d6511aaf3b7e566ea1c6bde"
  },
  "tools/current_runtime/opt_in_floating_arg_axis/project.py": {
    "bytes": 8920,
    "sha256": "8e77faa31865e5708cf80b791d4f64f8e1d9eef6fc10e8bfb0d3a95a840cb966"
  },
  "tools/current_runtime/opt_in_round_rne/round.hepta": {
    "bytes": 8620,
    "sha256": "2040eb6bbf7ef1f72aab1bed9e4d1fb5eb1a5f9cfb57e6215596f5496ff9a524"
  },
  "tools/current_runtime/opt_in_round_autograd/backward.hepta": {
    "bytes": 1164,
    "sha256": "ab00c2fb053dc0e28570efe17ffb1ee82ab19d84c33176a247aebaaa3fe722d2"
  },
  "tools/current_runtime/opt_in_round_strided/source-contract.json": {
    "bytes": 1072,
    "sha256": "dee2cd4702f02bb36bfac224232716b1a9dd6b1828f606a90ef838ee4e28c2e4"
  },
  "tools/current_runtime/opt_in_round_strided/round.hepta": {
    "bytes": 2871,
    "sha256": "afae9b8b904baea6b9f2975e8113e2c8ca80d9c5fee1b6b97a6eaf1f03edc6a4"
  },
  "tools/current_runtime/opt_in_rounding_autograd/source-contract.json": {
    "bytes": 678,
    "sha256": "fd7ccc6fa442a8fce8eeb5eaee90e582311266a7399ccbb5b4f86d3d128f5073"
  },
  "tools/current_runtime/opt_in_rounding_autograd/backward.hepta": {
    "bytes": 1167,
    "sha256": "cc7a483b98aa00023bfdec43b9159c7ed9a0f4e759c8f1d682f14714ee50c11f"
  },
  "tools/current_runtime/opt_in_abs_f32_autograd/abs.hepta": {
    "bytes": 2529,
    "sha256": "5c7b80a39aeccc0d755afb4c645f24f2f64d55ca032e23fe0d3541e4404e20ea"
  },
  "tools/current_runtime/opt_in_abs_f32_autograd/backward.hepta": {
    "bytes": 2746,
    "sha256": "868b7d8eb28a08ac5ab43e11acb540694644ceec6464852f62ccab8fdc49b696"
  },
  "tools/current_runtime/opt_in_f64_unary_strided/source-contract.json": {
    "bytes": 1134,
    "sha256": "7e22f7c67f623b7563eff4c6a89b34df096278d9e15e2a493eb0d634061148bc"
  },
  "tools/current_runtime/opt_in_f64_unary_strided/unary.hepta": {
    "bytes": 2698,
    "sha256": "2a34d8418ef7be30db58efb9351f7b0681c1394ea1416c50d8eb76a99e5d5c08"
  },
  "tools/current_runtime/opt_in_floating_arg_axis/source-contract.json": {
    "bytes": 1491,
    "sha256": "d89a58acd5c60bb8b34a573503db08c27fb79dce6a7308887c852546741ba94f"
  },
  "tools/current_runtime/opt_in_floating_arg_axis/axis.hepta": {
    "bytes": 17367,
    "sha256": "4890ba358d57f720b0fd0e35436c931b38cb2db7eb485a2be5d1740ab372710c"
  },
  "tools/current_runtime/opt_in_floating_arg_axis/compare.hepta": {
    "bytes": 2882,
    "sha256": "e2d8e2e9682c9f4935b941705f7b99e37d34694af4f104c948f157c95f82c33e"
  },
  "tools/current_runtime/opt_in_floating_arg_axis/command.hepta": {
    "bytes": 3613,
    "sha256": "74e3771871645296bf0c76c73c8feb12172af56718cb74daa69ecdf408ed05b3"
  },
  "tools/current_runtime/opt_in_floating_arg_axis/kernel-transition.json": {
    "bytes": 6145,
    "sha256": "6c5bde6b9fe3fb48de083513d1c089f4154c46106561e5905c0062f1a8c4e6f3"
  },
  "tools/current_runtime/integral_axis_extension.py": {
    "bytes": 11484,
    "sha256": "634452f073713d288914c6c75cdc5cec441857a655ad68a833098b1733bc4771"
  },
  "validation/unified-round-arg-20261204/archive.json": {
    "bytes": 2240,
    "sha256": "54f5a87d4f215242d07809c12024c82cb0a9334d8a2b1b3198e196a0cdd0476d"
  },
  "validation/unified-round-arg-20261204/members.json": {
    "bytes": 41210,
    "sha256": "c348f0a2bdffd8e0b47b3af8fd552ec1da2c7a4e3835914839413c38f97e6c1e"
  },
  "tools/current_runtime/main3908_exp_production_callers_v1/contract.json": {
    "bytes": 8028,
    "sha256": "403d96242dde78ab76988076e35f9f62d66ea67d15637b92b013ab155ec22cd8"
  },
  "tools/current_runtime/main3908_exp_direct_helper_v1/contract.json": {
    "bytes": 3500,
    "sha256": "acaa5783d792f5d90fc2dc1c9abd613f35c753fa5c58d3e00a4e477fd27e5e07"
  },
  "validation/unified-round-arg-20261204/evidence.tar.xz.part000": {
    "bytes": 3145728,
    "sha256": "4b46a50527396e90b28de847e1196924aeef7699ef5d903a6c29585ee76cc337"
  },
  "validation/unified-round-arg-20261204/evidence.tar.xz.part001": {
    "bytes": 3145728,
    "sha256": "2ea33103bf044c0881d3bfba4b50c1d02a6baf09202d6d376c8993c8574d654b"
  },
  "validation/unified-round-arg-20261204/evidence.tar.xz.part002": {
    "bytes": 3145728,
    "sha256": "19ef92bb59bc47175f453ba23629fcddba39235c344cd8cc7fdd1c71f12e67c1"
  },
  "validation/unified-round-arg-20261204/evidence.tar.xz.part003": {
    "bytes": 3145728,
    "sha256": "fe82696c355019378408220887e350f25401d92a83e8f2eca5f9113371c08667"
  },
  "validation/unified-round-arg-20261204/evidence.tar.xz.part004": {
    "bytes": 3145728,
    "sha256": "bd2c81a8b8c9cc01398a8f9a7b8d4bee450089083381a75885f26052d485e2d1"
  },
  "validation/unified-round-arg-20261204/evidence.tar.xz.part005": {
    "bytes": 3145728,
    "sha256": "9cba116af051d49966f2e565e79cabd449fcf349cf1f97fe502e348c389bbfc8"
  },
  "validation/unified-round-arg-20261204/evidence.tar.xz.part006": {
    "bytes": 3145728,
    "sha256": "ce588e4cde63b479f480a0a976f76e184728b4963d70bc9f754f07d92f8c6c88"
  },
  "validation/unified-round-arg-20261204/evidence.tar.xz.part007": {
    "bytes": 3145728,
    "sha256": "6b3c51a24c16e483eab5735ba649e25ba82304643984e7b313d647115c3342c0"
  },
  "validation/unified-round-arg-20261204/evidence.tar.xz.part008": {
    "bytes": 3145728,
    "sha256": "d8c0044fa97295b38d215f7ab9983b38ef5b04c5cdbdcc83a7f34bdefc7d4fac"
  },
  "validation/unified-round-arg-20261204/evidence.tar.xz.part009": {
    "bytes": 3145728,
    "sha256": "ba5c9fe43596f896540bad099e29f5f002f092130fd43ceeb5bc9caef2bbafd8"
  },
  "validation/unified-round-arg-20261204/evidence.tar.xz.part010": {
    "bytes": 3145728,
    "sha256": "7c44935ca255e95ecc201ebf04fa4a71b652c0328cd51bc537407a6ba5c66384"
  },
  "validation/unified-round-arg-20261204/evidence.tar.xz.part011": {
    "bytes": 832520,
    "sha256": "15b99b4303c1c05fd21be0815d657942c7be1c27a084a464b6965746cd3fc132"
  },
  "reports/main3908_original597_reference_v1/case-extraction-v1/complete-extraction-proof.json": {
    "bytes": 232185,
    "sha256": "085e261134b50b2fcf18ca70d202f91d151e35c9681607d022c96be101c31261"
  },
  "reports/main3908_original597_reference_v1/case-extraction-v1/data/cases-part-000.utf8": {
    "bytes": 900000,
    "sha256": "1da29623ebf14902d1f503b0dd5095982717c2dca941df61f8762a69b2414f08"
  },
  "reports/main3908_original597_reference_v1/case-extraction-v1/data/cases-part-001.utf8": {
    "bytes": 900000,
    "sha256": "eaf753494a5f3b6dec853aa8bbc1998ba7d3161ad7c037204097b4ef18b9143d"
  },
  "reports/main3908_original597_reference_v1/case-extraction-v1/data/cases-part-002.utf8": {
    "bytes": 900000,
    "sha256": "d6453fe008b74c4d6befdb50aed064f1adbf4c8ee0c223afc86a5faa8273406c"
  },
  "reports/main3908_original597_reference_v1/case-extraction-v1/data/cases-part-003.utf8": {
    "bytes": 900000,
    "sha256": "101453e6ca5b26fdcbe34b5c4e5a5e8ebc78a83b6d8ab2cba86e6b7ff4ccdc0f"
  },
  "reports/main3908_original597_reference_v1/case-extraction-v1/data/cases-part-004.utf8": {
    "bytes": 900000,
    "sha256": "d1f482875f8c639f044d87b6cd86bb85df830c502d655ec4b0d296a358028e18"
  },
  "reports/main3908_original597_reference_v1/case-extraction-v1/data/cases-part-005.utf8": {
    "bytes": 900000,
    "sha256": "2eae82fc5285bad6c6f1e52ca7d5a64309fb619820117cfb7e3b9bfe6b8d4e9d"
  },
  "reports/main3908_original597_reference_v1/case-extraction-v1/data/cases-part-006.utf8": {
    "bytes": 900000,
    "sha256": "0ee424318d53fc5123d3c3069b0bbf679633eec89fd97d829ec9c0d64c31ac7b"
  },
  "reports/main3908_original597_reference_v1/case-extraction-v1/data/cases-part-007.utf8": {
    "bytes": 900000,
    "sha256": "4bba3b2b1693ffb4a005dd0a1b3aaecb071e142c9ab263368b7c467070d5dcfd"
  },
  "reports/main3908_original597_reference_v1/case-extraction-v1/data/cases-part-008.utf8": {
    "bytes": 700152,
    "sha256": "7ca959d8d3d454d19dab2a02506d8eed20a2f6a1b8ff1410e26b5a3cfca3ee03"
  },
  "reports/main3908_original597_reference_v1/case-extraction-v1/storage.json": {
    "bytes": 4782,
    "sha256": "2c2b2e3e152c61d05539dbbe0ed35715379905fb4c9069bf334c432d19b7a491"
  },
  "tools/current_runtime/main3908_original597_v1/README.md": {
    "bytes": 5385,
    "sha256": "a09fe8ec05efaaa28a34f31956b0c6050cf2645bdd81287eee2ac76523152a6a"
  },
  "tools/current_runtime/main3908_original597_v1/binding.py": {
    "bytes": 112,
    "sha256": "1be6205ac589da894d0a2323de4cb864f075b1d6c96e0ecd701f42af469a506f"
  },
  "tools/current_runtime/main3908_original597_v1/check_source.py": {
    "bytes": 6421,
    "sha256": "9e911bac3c45b3457a375d980d7922812978ed591d5fa198abcad1caf52a24d2"
  },
  "tools/current_runtime/main3908_original597_v1/common.py": {
    "bytes": 8460,
    "sha256": "21d43035886ea70d75a7828b14d3338a12522922941ea39761e8d77f33c519d8"
  },
  "tools/current_runtime/main3908_original597_v1/compare.py": {
    "bytes": 3514,
    "sha256": "4666ec0af1285a8d119acdf5287cd976a5c01b629321487ac86ef3b8001b83ad"
  },
  "tools/current_runtime/main3908_original597_v1/contract.json": {
    "bytes": 31420,
    "sha256": "ca9022dbb6960dc152d10cd4a02ff7f5d25b71f36ed3fb68ea710146493148fe"
  },
  "tools/current_runtime/main3908_original597_v1/engine.py": {
    "bytes": 8091,
    "sha256": "390ca85b3bbe77d7a57d560b222681a17f1ea5e774e704232163694741ef8d3b"
  },
  "tools/current_runtime/main3908_original597_v1/inventory.py": {
    "bytes": 3332,
    "sha256": "4c091d63963853ffd2c33f21dfacfaeefc1d8f3342419de59f7b26ff08193530"
  },
  "tools/current_runtime/main3908_original597_v1/invocations.py": {
    "bytes": 3065,
    "sha256": "8a3145d365d1b5d69e6155ea9fe09ffbea2de6e719385539fafb59f5b932f422"
  },
  "tools/current_runtime/main3908_original597_v1/native.py": {
    "bytes": 3908,
    "sha256": "911a72c91c59af6e6b71f5e6539b820d4a8b390593a59b375b74621dae3af2a1"
  },
  "tools/current_runtime/main3908_original597_v1/observations.py": {
    "bytes": 17867,
    "sha256": "5c469bdf7463b396162ccd27410b336dcdb2458f78ac579693c8850e72480664"
  },
  "tools/current_runtime/main3908_original597_v1/population.py": {
    "bytes": 7981,
    "sha256": "efeeb7d3d724c6316681487ff4aa79f8b66dc4cd0d1bc05a2c1ace3d4aa53e71"
  },
  "tools/current_runtime/main3908_original597_v1/private_reference.py": {
    "bytes": 6860,
    "sha256": "de03220a969f9799c41465351dc82be5ef52253813f64266a8546a6b876d2f62"
  },
  "tools/current_runtime/main3908_original597_v1/read.py": {
    "bytes": 10636,
    "sha256": "af955bc5cb3a2cdba0115edf1eb883a1bf358b5412b4382c40e8c8bcefdeeb42"
  },
  "tools/current_runtime/main3908_original597_v1/reference.py": {
    "bytes": 7463,
    "sha256": "33d18bab18592b84b727c5be77e43febe59745f592c411907083978b3887c682"
  },
  "tools/current_runtime/main3908_original597_v1/reference_preparation.py": {
    "bytes": 5067,
    "sha256": "29b1d6235e86d6f6d859d35ef2eefc7aaa5dff170c853e93f81ba582f5a40fab"
  },
  "tools/current_runtime/main3908_original597_v1/run.py": {
    "bytes": 9421,
    "sha256": "b9533d519fa3c10e7f4da2f9592bb55aef092a18e0afb7b876532ed1c9aa09a2"
  },
  "tools/current_runtime/main3908_original597_v1/sessions.py": {
    "bytes": 4747,
    "sha256": "437ed42cfbdf350bef5e6217a1838395ecd74a8796a160f33eec865943ea7e26"
  },
  "tools/current_runtime/main3908_original597_v1/source-lineage.json": {
    "bytes": 131186,
    "sha256": "43aec96e74939761f2efd9a9efeb3f209bf27b1dcf1aa2d2f291d0dd4c895801"
  },
  "tools/current_runtime/main3908_original597_v1/source_gate.py": {
    "bytes": 2554,
    "sha256": "89cf15003d0b36df8f03e95959112108a847a323a9db89b9bea5fe71513d37f5"
  },
  "tools/current_runtime/main3908_public_cumsum224_v1/README.md": {
    "bytes": 5653,
    "sha256": "0c453210cb17ee0a3c841f81c2c04ab62b16eea5182ba7d9326490c73bc26696"
  },
  "tools/current_runtime/main3908_public_cumsum224_v1/binding.py": {
    "bytes": 112,
    "sha256": "1be6205ac589da894d0a2323de4cb864f075b1d6c96e0ecd701f42af469a506f"
  },
  "tools/current_runtime/main3908_public_cumsum224_v1/check_source.py": {
    "bytes": 6740,
    "sha256": "ae284a07fef2a585a5d0efaba57c5bc4511d2dc906c1335b7c6d1e8c570e4ef8"
  },
  "tools/current_runtime/main3908_public_cumsum224_v1/common.py": {
    "bytes": 8542,
    "sha256": "1227f1dc41679761707b8b28c7a8a02ac6f44d4615a001aab816139f3ad835b1"
  },
  "tools/current_runtime/main3908_public_cumsum224_v1/contract.json": {
    "bytes": 27254,
    "sha256": "a5c1ffc802fb6c9bc1e32e90f240244fed34690651ed5b31dea00cdb9fbd392e"
  },
  "tools/current_runtime/main3908_public_cumsum224_v1/engine.py": {
    "bytes": 6554,
    "sha256": "065b36655c76315a97362e9efb43d1ca37c926c320d10b4f917fe0fa5fb97b5b"
  },
  "tools/current_runtime/main3908_public_cumsum224_v1/inventory.py": {
    "bytes": 3337,
    "sha256": "0ef135b9d8590b6f0dee814c373fd8b2b33db12c2ebb1f3c540018c74b100bff"
  },
  "tools/current_runtime/main3908_public_cumsum224_v1/invocations.py": {
    "bytes": 3067,
    "sha256": "423aaebd3e3d1c18b8d9f750727dfdef54a5354ac23c27bd7b3a5905e5544681"
  },
  "tools/current_runtime/main3908_public_cumsum224_v1/native.py": {
    "bytes": 3916,
    "sha256": "2b9ba02cbdac51ef007b6881570f492801a1dff5c006952f5e2ba962e034668e"
  },
  "tools/current_runtime/main3908_public_cumsum224_v1/observations.py": {
    "bytes": 17767,
    "sha256": "1ee43d3c468755e167ccd33c98ff46db57ed2d4da5ace16eb0e8f43305860ed3"
  },
  "tools/current_runtime/main3908_public_cumsum224_v1/observer.py": {
    "bytes": 6809,
    "sha256": "c180410d44809098c83f6cc2aabe368675092b0d355839e644a4a54f65c1bbf7"
  },
  "tools/current_runtime/main3908_public_cumsum224_v1/population-inverse.json": {
    "bytes": 740823,
    "sha256": "4f615d2f44c683dac75c107d1df8561bbb668bdee24d2298776c8cda5f4e7b44"
  },
  "tools/current_runtime/main3908_public_cumsum224_v1/population.json": {
    "bytes": 118287,
    "sha256": "2dd2ac970722da78d18454820a8aa0b304732309a23ca0ff9e01d4d1acbbea4e"
  },
  "tools/current_runtime/main3908_public_cumsum224_v1/population.py": {
    "bytes": 6495,
    "sha256": "16f8b571bc15996627087439ae01bf66ced815f772038c7ae4edebf5adc9ce9b"
  },
  "tools/current_runtime/main3908_public_cumsum224_v1/private_reference.py": {
    "bytes": 6860,
    "sha256": "de03220a969f9799c41465351dc82be5ef52253813f64266a8546a6b876d2f62"
  },
  "tools/current_runtime/main3908_public_cumsum224_v1/read.py": {
    "bytes": 10627,
    "sha256": "89eaae0c3e911502ea0e45ebb6ea9405b16264caee40de2069027fc1db93409d"
  },
  "tools/current_runtime/main3908_public_cumsum224_v1/reference.py": {
    "bytes": 6020,
    "sha256": "770bb5e1ae7ab0fb7a04513c208e32e34a276ac2581b9047ee595f0c6aeb4b4f"
  },
  "tools/current_runtime/main3908_public_cumsum224_v1/reference_preparation.py": {
    "bytes": 5067,
    "sha256": "29b1d6235e86d6f6d859d35ef2eefc7aaa5dff170c853e93f81ba582f5a40fab"
  },
  "tools/current_runtime/main3908_public_cumsum224_v1/resources.py": {
    "bytes": 782,
    "sha256": "751d455f4b1994b53784273272aeb13f9adc8c1d54a380e482be60bd6be193d8"
  },
  "tools/current_runtime/main3908_public_cumsum224_v1/run.py": {
    "bytes": 9418,
    "sha256": "4f1cf38bb1663e6dbfe63c34e8efadf87a670d1c38919854ce49ccd38b749104"
  },
  "tools/current_runtime/main3908_public_cumsum224_v1/sessions.py": {
    "bytes": 959,
    "sha256": "f075ba12a00c8ec0490c6ae7013c98af4e2b2bb9e15fb500722c366e2b5da206"
  },
  "tools/current_runtime/main3908_public_cumsum224_v1/source-lineage.json": {
    "bytes": 296114,
    "sha256": "fc1e3b0ad9b8430c06aefbc42975e94c421a820ddcb073e2d5be821a7374c998"
  },
  "tools/current_runtime/main3908_public_cumsum224_v1/source-routes.json": {
    "bytes": 120795,
    "sha256": "799317197617a20acd01a31976fd8242b62f951871d130090d029ec3ec7c5292"
  },
  "tools/current_runtime/main3908_public_cumsum224_v1/source_gate.py": {
    "bytes": 2626,
    "sha256": "0ccc5a9a89f792048409fd5eacc8170baf69537604c2f3695b22c5fd70b07953"
  },
  "tools/current_runtime/main3908_public_cumsum224_v1/source_guard.py": {
    "bytes": 2642,
    "sha256": "4102d423b7c654c2c333b1f5a74aef3d4f73cfafa453528a8025a79c9dbc311b"
  },
  "tools/current_runtime/main3908_public_cumsum224_v1/wire.py": {
    "bytes": 1556,
    "sha256": "37e0b36ae49a348c0ebb0726ff5c71f32b42e5c3345e3a8e6a59015a79ee9264"
  }
}
for name,pin in pins.items():
    path=Path(name);raw=path.read_bytes()
    assert {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}==pin,name
    if name.endswith('.py'):
        ast.parse(raw,filename=name)
        compile(raw,name,'exec',dont_inherit=True,optimize=0)
contract=json.loads(Path("tools/current_runtime/main3908_exp_native_v1/contract.json").read_bytes())
assert contract['native_execution_enabled'] is True
assert contract['candidate']=={"bytes":12837451,"sha256":"71a61e77af2afcd6bfc3f229b9636fbd73a6ef876e4a92e5f0b6c861d01cc26b"}
assert contract['functions']==3908 and contract['units']==64
assert contract['expected_application_compiler_linker_children']==130
assert contract['source_preflight_actual_receipt']['actual_CPython_source_report_qualification'] is True
assert contract['source_preflight_actual_receipt']['complete_reports_independently_received'] is True
assert contract['source_preflight_actual_receipt']['status']=='PASS_BOUND_COMPLETE_ACTUAL_MAIN3908_EXP_SOURCE_REPORTS_ONLY'
assert contract['original_global_source_prediction']=={'threshold':32768,'predicate':'external_calls < 32768','external_calls':32729,'accepted':True}
assert contract['parent_original_global_source_prediction']=={'threshold':32768,'predicate':'external_calls < 32768','external_calls':32732,'accepted':True}
assert contract['historical3884_original_global_source_prediction']=={'threshold':32768,'predicate':'external_calls < 32768','external_calls':40265,'accepted':False}
assert contract['current_runtime_image'] is None and contract['runtime_qualified'] is False
assert contract['behavior_qualification_pending'] is True and contract['performance_qualification_pending'] is True
assert len(pins)==924
print(json.dumps({'status':'PASS_COMPLETE_MAIN3908_EXP_NATIVE_PRODUCTION_PINS','files':len(pins),'native_executed':False},sort_keys=True))
PY
python3.12 -I -S -B tools/current_runtime/main3908_exp_native_v1/run.py --phase source --base "$GITHUB_WORKSPACE/.toolchain/object-stream-baseline" --upstream "$GITHUB_WORKSPACE/.toolchain/hepta" --root "$RUNNER_TEMP/hia-main3908-exp"
