set -euo pipefail
python3.12 -I -S -B - <<'PY'
import ast, hashlib, json
from pathlib import Path
pins = {
  ".github/workflows/hia-linker-image16-object-stream-native.yml": {
    "bytes": 12551,
    "sha256": "fa6c8b1af94cfb92197aadde3526e6b7028237872e1f498972d5958a647650b6"
  },
  "reports/main3908_dptr_inline_source_v1/actual-50555347731-v1/complete-original-report-storage.json": {
    "bytes": 27479,
    "sha256": "c5a4df66ca24e130cf073fc80dbae414703b7bb37fd23619350e19019a4b58ee"
  },
  "reports/main3908_dptr_inline_source_v1/actual-50555347731-v1/official/artifacts.json": {
    "bytes": 795,
    "sha256": "51f53296b49aad5a37a06d97d0e8219d3af3aff7aa903c4a0d361bbef49616c5"
  },
  "reports/main3908_dptr_inline_source_v1/actual-50555347731-v1/official/job.log": {
    "bytes": 2551812,
    "sha256": "7f7b0a7352b36e9bd9d7c89e6ca0e6dfd88f3ab84eff46de2a6ca915dcbd2851"
  },
  "reports/main3908_dptr_inline_source_v1/actual-50555347731-v1/official/jobs.json": {
    "bytes": 3024,
    "sha256": "909d04389a91ef1d1ae66495dc3be98cd8e83d7e13faefa55b2e3b5d8e1115b9"
  },
  "reports/main3908_dptr_inline_source_v1/actual-50555347731-v1/official/run.json": {
    "bytes": 13765,
    "sha256": "99a07ef42ec0c2d6bd988d94a3608b21b959a222d70fa92d17334b9527d6940c"
  },
  "reports/main3908_dptr_inline_source_v1/actual-50555347731-v1/original/input-custody-after.json": {
    "bytes": 146713,
    "sha256": "d0c429c1c8710c65fee8f9def4562fefbb647a4fff25dafecc8ef8255324160c"
  },
  "reports/main3908_dptr_inline_source_v1/actual-50555347731-v1/original/input-custody-before.json": {
    "bytes": 146715,
    "sha256": "8f12c9baddf994954dd90dd839a51966c300524daa090b6578d2737dda665fe2"
  },
  "reports/main3908_dptr_inline_source_v1/actual-50555347731-v1/original/prepared/independent-check-only/build.json": {
    "bytes": 79434,
    "sha256": "0a1c08053b8d33b391007ecc140f44dafb4a42455e08d2b050e9dea3c79062eb"
  },
  "reports/main3908_dptr_inline_source_v1/actual-50555347731-v1/original/prepared/independent-check-only/manifest.json": {
    "bytes": 12898,
    "sha256": "4a010a691b9338fd3f37213ddf7beceb6c8d391b08ba49aab4bb166c99ea2810"
  },
  "reports/main3908_dptr_inline_source_v1/actual-50555347731-v1/original/prepared/parent-preparation/report.json": {
    "bytes": 403106,
    "sha256": "59ebf365402e54a21f3db6b81cfadd2da565186a84c81b275ca367e36fa30ee8"
  },
  "reports/main3908_dptr_inline_source_v1/actual-50555347731-v1/original/prepared/parent-preparation/source/source-admission.json.parts/index.json": {
    "bytes": 1762,
    "sha256": "e55775f520a800367992f95f17549e2258e6759cc3405297cc349731730f2680"
  },
  "reports/main3908_dptr_inline_source_v1/actual-50555347731-v1/original/prepared/partition/manifest.json": {
    "bytes": 12898,
    "sha256": "4a010a691b9338fd3f37213ddf7beceb6c8d391b08ba49aab4bb166c99ea2810"
  },
  "reports/main3908_dptr_inline_source_v1/actual-50555347731-v1/original/prepared/partition/partition.json": {
    "bytes": 63784,
    "sha256": "29810e30112d29fb8a9dd942c27dde65c87734359ac0855128ee41445565351b"
  },
  "reports/main3908_dptr_inline_source_v1/actual-50555347731-v1/original/prepared/report.json": {
    "bytes": 708719,
    "sha256": "90e1ac7a3d4fb8d11e461959366f73d9b89653e71ebcf6763033f894e2c6aec7"
  },
  "reports/main3908_dptr_inline_source_v1/actual-50555347731-v1/original/prepared/report.json.parts/index.json": {
    "bytes": 602,
    "sha256": "24df73b7cb6bdabf238310cab7ca0016ab770accd6693d88015c8433a06d6fda"
  },
  "reports/main3908_dptr_inline_source_v1/actual-50555347731-v1/original/prepared/source/source-admission.json.parts/index.json": {
    "bytes": 1990,
    "sha256": "0bd3c49e165c6e9a401ba64d34af79daa7280add4d79ddde5eeb369544a21ccc"
  },
  "reports/main3908_dptr_inline_source_v1/actual-50555347731-v1/original/result.json": {
    "bytes": 17937,
    "sha256": "6032764f79a11c5757003f555201708247a8b48a88dececdcf0aa8a7b1d624cf"
  },
  "reports/main3908_dptr_inline_source_v1/actual-50555347731-v1/original/workflow-context.json": {
    "bytes": 677,
    "sha256": "86c2ebe3c642733a96088e5d5ba87a3fd4e8ff75185c0feb47c47c61b9241643"
  },
  "reports/main3908_dptr_inline_source_v1/actual-50555347731-v1/semantic-v1/complete-semantic-receipt.json": {
    "bytes": 29915,
    "sha256": "cab04c77a55b3ca9b24741e4169ff9f3d16698822ed985d1f7acfa0ca63ac571"
  },
  "reports/main3908_dptr_inline_source_v1/actual-50555347731-v1/storage-parts/prepared/parent-preparation/source/composition.json/part-000.utf8": {
    "bytes": 900000,
    "sha256": "b5dd387ff8db5dd66ecd08749ef72d62de4218ee25ce7bef6f890f5bceb7e9f3"
  },
  "reports/main3908_dptr_inline_source_v1/actual-50555347731-v1/storage-parts/prepared/parent-preparation/source/composition.json/part-001.utf8": {
    "bytes": 891082,
    "sha256": "45afc3322173a8e50b60628c369ebf5ad4d52ce5b6aeedb1c2da688e44ce33cd"
  },
  "reports/main3908_dptr_inline_source_v1/actual-50555347731-v1/storage-parts/prepared/parent-preparation/source/source-admission.json/part-000.utf8": {
    "bytes": 900000,
    "sha256": "b1b855d33af93d2f21bad8c671024f4fd1882b34c3dd34f364a7161429afff16"
  },
  "reports/main3908_dptr_inline_source_v1/actual-50555347731-v1/storage-parts/prepared/parent-preparation/source/source-admission.json/part-001.utf8": {
    "bytes": 900000,
    "sha256": "c5a7ad522c3d8b856fe7d1a5ff83636a31d3b3e8ce9202f0e2061833a8c067ae"
  },
  "reports/main3908_dptr_inline_source_v1/actual-50555347731-v1/storage-parts/prepared/parent-preparation/source/source-admission.json/part-002.utf8": {
    "bytes": 900000,
    "sha256": "b9da694098341de7e67d0fadbd184834aa2fc409d4e94c33d818843a90028971"
  },
  "reports/main3908_dptr_inline_source_v1/actual-50555347731-v1/storage-parts/prepared/parent-preparation/source/source-admission.json/part-003.utf8": {
    "bytes": 900000,
    "sha256": "da5ffb58c954bc5a847349a7bf925e2601c5248636bb27a71d192bfb70d08c0b"
  },
  "reports/main3908_dptr_inline_source_v1/actual-50555347731-v1/storage-parts/prepared/parent-preparation/source/source-admission.json/part-004.utf8": {
    "bytes": 900000,
    "sha256": "bc461a74ef92cdf0c459c003e2a6c463aa5802ce9c486c759ad5b2a147dce9c1"
  },
  "reports/main3908_dptr_inline_source_v1/actual-50555347731-v1/storage-parts/prepared/parent-preparation/source/source-admission.json/part-005.utf8": {
    "bytes": 368694,
    "sha256": "9d45030b4fc9fa81cf9b145b05c2cc46f4ca100d637d1a4387bcfe0a34832d7c"
  },
  "reports/main3908_dptr_inline_source_v1/actual-50555347731-v1/storage-parts/prepared/source/composition.json/part-000.utf8": {
    "bytes": 900000,
    "sha256": "129729a783b2dacd7bdffbf31066f20d3ad041dbcd79bceb2e71baef2d28b108"
  },
  "reports/main3908_dptr_inline_source_v1/actual-50555347731-v1/storage-parts/prepared/source/composition.json/part-001.utf8": {
    "bytes": 900000,
    "sha256": "1ab398e1a49e2f914052c603bacc2847e6ef3b1f9bb575e1bdeb9a4e4ba47e4d"
  },
  "reports/main3908_dptr_inline_source_v1/actual-50555347731-v1/storage-parts/prepared/source/composition.json/part-002.utf8": {
    "bytes": 753531,
    "sha256": "2986a82f89e9ef3935fe9e5fea0fe8f0ef135a62ef3150f928f392f3f106f0ec"
  },
  "reports/main3908_dptr_inline_source_v1/actual-50555347731-v1/storage-parts/prepared/source/source-admission.json/part-000.utf8": {
    "bytes": 900000,
    "sha256": "f1e5f104a29081adff54f8bb483890008694a787056ad3d144ef2b35b053b60b"
  },
  "reports/main3908_dptr_inline_source_v1/actual-50555347731-v1/storage-parts/prepared/source/source-admission.json/part-001.utf8": {
    "bytes": 900000,
    "sha256": "72b231b81f184284b2717722ba92fdc9775a64df323b1212771436d75100aeb1"
  },
  "reports/main3908_dptr_inline_source_v1/actual-50555347731-v1/storage-parts/prepared/source/source-admission.json/part-002.utf8": {
    "bytes": 900000,
    "sha256": "44d5ba434f2c0ebbebda54fee2291ec0fd4d0cc014677fb704002223fbe1fd0d"
  },
  "reports/main3908_dptr_inline_source_v1/actual-50555347731-v1/storage-parts/prepared/source/source-admission.json/part-003.utf8": {
    "bytes": 900000,
    "sha256": "b45251c7e4e3008e29c9f4d74fa37caf0fa04300b4ae3136ed45f4be83c6c802"
  },
  "reports/main3908_dptr_inline_source_v1/actual-50555347731-v1/storage-parts/prepared/source/source-admission.json/part-004.utf8": {
    "bytes": 900000,
    "sha256": "b5dd60d15cc315d5d2b443919f1856bb10f64b6ce96e342f150f223170a572d7"
  },
  "reports/main3908_dptr_inline_source_v1/actual-50555347731-v1/storage-parts/prepared/source/source-admission.json/part-005.utf8": {
    "bytes": 900000,
    "sha256": "a5898b1fa25df91b1a42b093adf67b7e036e424497b49643a443220b48664534"
  },
  "reports/main3908_dptr_inline_source_v1/actual-50555347731-v1/storage-parts/prepared/source/source-admission.json/part-006.utf8": {
    "bytes": 188101,
    "sha256": "b00d7dd996e92e76b6b0d9e5c34c9f7aa88d2598a218bf8db91f46f954917098"
  },
  "reports/main3908_dptr_inline_source_v1/actual-50555347731-v1/transport-result.json": {
    "bytes": 105770,
    "sha256": "6a13547a525e5570ab382a0d831b28479997d11000839fe4d3ef3ad5ed02be74"
  },
  "tools/current_runtime/linker_image16_object_stream_native_v1/README.md": {
    "bytes": 7746,
    "sha256": "1e410fa391f4e090c225480f399f0fd3789cdb040169e422a21ad4a5c7045bf3"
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
  "tools/current_runtime/linker_image16_object_stream_native_v1/run.py": {
    "bytes": 17455,
    "sha256": "b4c3a0d32c42ac63c869d612ed2f3b32bdb574d03e1e4125c5a1ad581e2161e7"
  },
  "tools/current_runtime/linker_image16_object_stream_v1/README.md": {
    "bytes": 8111,
    "sha256": "1def6aa674ddba5d62f08186b911fcebce70038a5d622fc1facf213a4db7203f"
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
  "tools/current_runtime/main3884_call_forwarders_preflight_v1/input-pins.json": {
    "bytes": 45147,
    "sha256": "d513d477723900755cfa4704b29c2a48535575c50c0fcdcb9ed676c36ee0cf55"
  },
  "tools/current_runtime/main3884_call_forwarders_preflight_v1/verify.py": {
    "bytes": 22433,
    "sha256": "0bdf1ecc8a297ed97df7d375f584f046c68ae6585e99007c7b0c934e9616de61"
  },
  "tools/current_runtime/main3884_call_forwarders_source_v1/README.md": {
    "bytes": 6829,
    "sha256": "47d36d1b059f9c03ac23a3cfaa55992b92dc6d24bb5848b7d3ee40e7f3a71fdf"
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
  "tools/current_runtime/main3884_step64_source_v1/README.md": {
    "bytes": 3326,
    "sha256": "58090e416e64c9c299119ade3c304ba2df459f3003731b61f9ecef0398012f68"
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
  "tools/current_runtime/main3908_dptr_inline_preflight_v1/input-pins.json": {
    "bytes": 63429,
    "sha256": "f6cd8f73e4d5236854d7ddba01ba12458478c7f034fd6af63484457625d11342"
  },
  "tools/current_runtime/main3908_dptr_inline_preflight_v1/verify.py": {
    "bytes": 23447,
    "sha256": "91fe6bbc1b53a65f83c60dd57c621b72f8cf2e673f387490de4a598ec0c10b68"
  },
  "tools/current_runtime/main3908_dptr_inline_source_v1/README.md": {
    "bytes": 4919,
    "sha256": "0b8fabd82419ee97bc1e004f543cb8fa422b2bba003b7a618f0f9a4a4a8b4740"
  },
  "tools/current_runtime/main3908_dptr_inline_source_v1/build_portable.py": {
    "bytes": 18770,
    "sha256": "d5bf98ca77428f406e35b99d12726f90e19d7fd80a1f75c2038c6ac4555b0e20"
  },
  "tools/current_runtime/main3908_dptr_inline_source_v1/checkers/basis-dense-builder.py": {
    "bytes": 18770,
    "sha256": "46cd0f9365409c04cec2d79c4154183febd50e386aa47b72d9db607050d1bb71"
  },
  "tools/current_runtime/main3908_dptr_inline_source_v1/checkers/basis-source-checker.py": {
    "bytes": 9493,
    "sha256": "9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7"
  },
  "tools/current_runtime/main3908_dptr_inline_source_v1/checkers/basis-ssa-slot-checker.py": {
    "bytes": 3762,
    "sha256": "512b3ae595821ba00ad3229407495352390ae18e96e29189baa057a95fdedae7"
  },
  "tools/current_runtime/main3908_dptr_inline_source_v1/complete-plan.json": {
    "bytes": 2412852,
    "sha256": "aa80dcc4512243c91936d0f4a72bbeeb2597bd031d0850143599d03601cea63a"
  },
  "tools/current_runtime/main3908_dptr_inline_source_v1/compose.py": {
    "bytes": 29417,
    "sha256": "f2c9ab9b5480a66ce50ec2ec48199cd6815b9da479588ad0f46ec251e00016bb"
  },
  "tools/current_runtime/main3908_dptr_inline_source_v1/facts.json": {
    "bytes": 3855046,
    "sha256": "356e7983a34439c30ef148193e96d0862131b69ac27dfe164ba097e5f8b96422"
  },
  "tools/current_runtime/main3908_dptr_inline_source_v1/manifest.json": {
    "bytes": 12898,
    "sha256": "4a010a691b9338fd3f37213ddf7beceb6c8d391b08ba49aab4bb166c99ea2810"
  },
  "tools/current_runtime/main3908_dptr_inline_source_v1/model.json": {
    "bytes": 7482902,
    "sha256": "b8b4dbdbd2f0246edfa05f59074e5e0e0d25c0274d374adad719579e3b700a7a"
  },
  "tools/current_runtime/main3908_dptr_inline_source_v1/packing-order-correction.json": {
    "bytes": 546769,
    "sha256": "cbd07cf3ababcb15916218158389adb8e7b6249d48a855bdebf95a5b877c0250"
  },
  "tools/current_runtime/main3908_dptr_inline_source_v1/parent-facts.json": {
    "bytes": 3886216,
    "sha256": "0ba26d659c82a16c3c64ef6c4883be4931a902030f28e264eaea6e66c6f630d6"
  },
  "tools/current_runtime/main3908_dptr_inline_source_v1/parent-inputs.json": {
    "bytes": 43557,
    "sha256": "570212f271e01adc27099f1698f828c35b343e9028a2e6173d2b9efc8c6af118"
  },
  "tools/current_runtime/main3908_dptr_inline_source_v1/parent-plan.json": {
    "bytes": 2410378,
    "sha256": "8828c64b82d0069e29112ad7873afe4820389ff8bca17478b3e07085145c4e4b"
  },
  "tools/current_runtime/main3908_dptr_inline_source_v1/partition.py": {
    "bytes": 12491,
    "sha256": "cc4fb27986c90ca4cd982cbdb99df9ebd7308082d5d7dc958523338b58c2f6b6"
  },
  "tools/current_runtime/main3908_dptr_inline_source_v1/prepare.py": {
    "bytes": 13549,
    "sha256": "77974eaadae8aa6d4423539659fa0a5e0c8fa8017080f3c51e2845cb81622bbf"
  },
  "tools/current_runtime/main3908_dptr_inline_source_v1/source-index.json": {
    "bytes": 3813,
    "sha256": "7de6d8272eeeab6683c54c18689b7a430a9df80b941b2f965947651c4fd60fa6"
  },
  "tools/current_runtime/main3908_dptr_inline_source_v1/source-lock.json": {
    "bytes": 13966,
    "sha256": "7cf6dbf3574a9cb23c45224ee8b4d192a7cc72f158fcb99aadc2abb89fe7a968"
  },
  "tools/current_runtime/main3908_dptr_inline_source_v1/source/aggregate.part-0.hepta": {
    "bytes": 3000000,
    "sha256": "ef0ceddd9d9b292a9283b6217edadb949b9bba97c0e06c8952bda4093b1a8f40"
  },
  "tools/current_runtime/main3908_dptr_inline_source_v1/source/aggregate.part-1.hepta": {
    "bytes": 3000000,
    "sha256": "d41ff5090267f10d1e3aafec6213096b0461bb465ab71a93afde9c9f81f8b959"
  },
  "tools/current_runtime/main3908_dptr_inline_source_v1/source/aggregate.part-2.hepta": {
    "bytes": 3000000,
    "sha256": "b9e54802f59bbdcd29e7d32d04d3614f26e5c7bc1118ec247d02d632c65a4109"
  },
  "tools/current_runtime/main3908_dptr_inline_source_v1/source/aggregate.part-3.hepta": {
    "bytes": 3000000,
    "sha256": "9eb30c851ba1b86f2de0270ac0651f314f222da55afded555bea6929dacdfc47"
  },
  "tools/current_runtime/main3908_dptr_inline_source_v1/source/aggregate.part-4.hepta": {
    "bytes": 1712857,
    "sha256": "d0c7f8f1c1c4d783d20b365f24ec27faa2c8207279b2d76596a1389d0fcea2a8"
  },
  "tools/current_runtime/main3908_dptr_inline_source_v1/units/main_callforward_3908_v1_00.hepta": {
    "bytes": 169231,
    "sha256": "c1c112d1f05550b71c1f70a96d88d2ed2b6c6602cf5d94412fc9d8a711bfbff3"
  },
  "tools/current_runtime/main3908_dptr_inline_source_v1/units/main_callforward_3908_v1_01.hepta": {
    "bytes": 178399,
    "sha256": "f1e9abe4e1c68456bb343f38983267c4e3f4b308328b68121a5ece50e8e773e9"
  },
  "tools/current_runtime/main3908_dptr_inline_source_v1/units/main_callforward_3908_v1_02.hepta": {
    "bytes": 130649,
    "sha256": "be1b861cf91b2eaa09110b7638c4c0ed6cd9ba67f18e7f1142af6f8b90c59cbd"
  },
  "tools/current_runtime/main3908_dptr_inline_source_v1/units/main_callforward_3908_v1_03.hepta": {
    "bytes": 145010,
    "sha256": "0f7791461cc8fd8101f6bfa15585070989c520e284aef4b9db5ede5abcf280b7"
  },
  "tools/current_runtime/main3908_dptr_inline_source_v1/units/main_callforward_3908_v1_04.hepta": {
    "bytes": 193639,
    "sha256": "6e1ce609476dc7721d4bd8c29e65314b065d5721db3573562d87d2d47007d907"
  },
  "tools/current_runtime/main3908_dptr_inline_source_v1/units/main_callforward_3908_v1_05.hepta": {
    "bytes": 201575,
    "sha256": "64f8e45328ddf6db965cf6068b572ecd57097efe1313cb1c957c49d87d73e3ae"
  },
  "tools/current_runtime/main3908_dptr_inline_source_v1/units/main_callforward_3908_v1_06.hepta": {
    "bytes": 202771,
    "sha256": "ff7370392d3f33b48ffc1f5062d883d9b13482e6a3a54af7a4850b0614c78725"
  },
  "tools/current_runtime/main3908_dptr_inline_source_v1/units/main_callforward_3908_v1_07.hepta": {
    "bytes": 164370,
    "sha256": "910cd38eb3305bbc8c5ae7ab8028094fd6f0aaaa1e0848503e4b4d005e80a589"
  },
  "tools/current_runtime/main3908_dptr_inline_source_v1/units/main_callforward_3908_v1_08.hepta": {
    "bytes": 224122,
    "sha256": "599ae672bee4f5162c25c49332f516d1230a2cf54adf02b6752dd8dcb7204c58"
  },
  "tools/current_runtime/main3908_dptr_inline_source_v1/units/main_callforward_3908_v1_09.hepta": {
    "bytes": 203073,
    "sha256": "fcc5d6d550edaae9987519f7e0ee556d71fa68c9bc3ae088038a4c5027851093"
  },
  "tools/current_runtime/main3908_dptr_inline_source_v1/units/main_callforward_3908_v1_10.hepta": {
    "bytes": 165109,
    "sha256": "ee9add1b99f2e80a5004aa7e4728cb442b28d85127bbe7e9bb5215d57b90bb13"
  },
  "tools/current_runtime/main3908_dptr_inline_source_v1/units/main_callforward_3908_v1_11.hepta": {
    "bytes": 170449,
    "sha256": "df204150443225b98537d15ec157ae9b08196e55ff37fe70c8b10137bc465aef"
  },
  "tools/current_runtime/main3908_dptr_inline_source_v1/units/main_callforward_3908_v1_12.hepta": {
    "bytes": 234586,
    "sha256": "c120331ccd7b9e266116349f376f71cfc68b8d347c97d572ace97e34a77eae92"
  },
  "tools/current_runtime/main3908_dptr_inline_source_v1/units/main_callforward_3908_v1_13.hepta": {
    "bytes": 257850,
    "sha256": "d37d773ab7f8d2ebca5e3da47e521ae25443601b05a5dba39ba63e99d375ea23"
  },
  "tools/current_runtime/main3908_dptr_inline_source_v1/units/main_callforward_3908_v1_14.hepta": {
    "bytes": 239040,
    "sha256": "95510b452c5db8fb24de6eebe00be94ee1c98264d6b71d635b08743c3b6ff4c1"
  },
  "tools/current_runtime/main3908_dptr_inline_source_v1/units/main_callforward_3908_v1_15.hepta": {
    "bytes": 275584,
    "sha256": "2d19db51ca29d4f1c99d1e391d0b65969ab055b1d1d3cc6882cf516de061548c"
  },
  "tools/current_runtime/main3908_dptr_inline_source_v1/units/main_callforward_3908_v1_16.hepta": {
    "bytes": 230115,
    "sha256": "18eb6d3deee51766eeec773fb97ebd7771d6dcb6bcc4470a2586a6c6866a88b3"
  },
  "tools/current_runtime/main3908_dptr_inline_source_v1/units/main_callforward_3908_v1_17.hepta": {
    "bytes": 218066,
    "sha256": "9d3c00f64820fd27c41204e70040e901970881b5028197f3a663394999a5dfdf"
  },
  "tools/current_runtime/main3908_dptr_inline_source_v1/units/main_callforward_3908_v1_18.hepta": {
    "bytes": 259356,
    "sha256": "daca9b2eb510a75b0b02d628c5cd29a71e55454bf51151c473f5672ad1a1d409"
  },
  "tools/current_runtime/main3908_dptr_inline_source_v1/units/main_callforward_3908_v1_19.hepta": {
    "bytes": 238687,
    "sha256": "aa7536427745290158955f36c15befa38e495a0cd48aa7e54def64c0ad3afe0e"
  },
  "tools/current_runtime/main3908_dptr_inline_source_v1/units/main_callforward_3908_v1_20.hepta": {
    "bytes": 266829,
    "sha256": "bf8c13e5d7b44dcfd30e7eb93b9b957bebed5e862e440f811b5b3453a6ae03e5"
  },
  "tools/current_runtime/main3908_dptr_inline_source_v1/units/main_callforward_3908_v1_21.hepta": {
    "bytes": 241610,
    "sha256": "1ad79beeac18baf50e8a38614b512f756d30ce04e7b53480ffe043de4f5a02cd"
  },
  "tools/current_runtime/main3908_dptr_inline_source_v1/units/main_callforward_3908_v1_22.hepta": {
    "bytes": 223567,
    "sha256": "e4c45a80c8f3af7fbe41a426b2a575c9d10920f6a2e4cbbff3eb3208b734c89c"
  },
  "tools/current_runtime/main3908_dptr_inline_source_v1/units/main_callforward_3908_v1_23.hepta": {
    "bytes": 252263,
    "sha256": "898d33e13c300aaf077591655d799fe009abe67eaa5d586256ea9b7d43835298"
  },
  "tools/current_runtime/main3908_dptr_inline_source_v1/units/main_callforward_3908_v1_24.hepta": {
    "bytes": 240373,
    "sha256": "0c33daaa3771ee6516512e30d262df90ca0a3d9c02ebebed3e8d7c6be9738afa"
  },
  "tools/current_runtime/main3908_dptr_inline_source_v1/units/main_callforward_3908_v1_25.hepta": {
    "bytes": 272959,
    "sha256": "be7dbc41556c45a847585bdfec420255e121cae2f43b6edda51f6720120141f5"
  },
  "tools/current_runtime/main3908_dptr_inline_source_v1/units/main_callforward_3908_v1_26.hepta": {
    "bytes": 246727,
    "sha256": "8dd530e15e94e0b31af972ddaf548ba056e4ce46dc71b1a0c6dbe624fcc3dcce"
  },
  "tools/current_runtime/main3908_dptr_inline_source_v1/units/main_callforward_3908_v1_27.hepta": {
    "bytes": 252308,
    "sha256": "dcf364ea053c8fa44bab071feaa182c290dd9233945c28647a469a871e6680cb"
  },
  "tools/current_runtime/main3908_dptr_inline_source_v1/units/main_callforward_3908_v1_28.hepta": {
    "bytes": 266312,
    "sha256": "13d78d2898dd545210c43a655cb0d05dd737168ecb539f156d5379e2bfabaca2"
  },
  "tools/current_runtime/main3908_dptr_inline_source_v1/units/main_callforward_3908_v1_29.hepta": {
    "bytes": 221914,
    "sha256": "619fff60804168652a87c12a45cf4e36092940ea8b924b240ae10504b77b6ce7"
  },
  "tools/current_runtime/main3908_dptr_inline_source_v1/units/main_callforward_3908_v1_30.hepta": {
    "bytes": 250317,
    "sha256": "82e4b7cd15aa427d4e2308624d29bb3500c0d7e416366d502226da4c9ca47c7b"
  },
  "tools/current_runtime/main3908_dptr_inline_source_v1/units/main_callforward_3908_v1_31.hepta": {
    "bytes": 224135,
    "sha256": "c4436ef6ed0e829db2f9fbfa77e1a2fb1377259061730d4eb54ccdc0980ec9c2"
  },
  "tools/current_runtime/main3908_dptr_inline_source_v1/units/main_callforward_3908_v1_32.hepta": {
    "bytes": 235109,
    "sha256": "7398dab2ebc73de5eddfe58e475ab1892ae19ac71926971cf3bfc36f1461747b"
  },
  "tools/current_runtime/main3908_dptr_inline_source_v1/units/main_callforward_3908_v1_33.hepta": {
    "bytes": 242325,
    "sha256": "2b049714ebc9d9d38fdb78f7a97d04bf3af1b42b1222043b029f7d060d412e79"
  },
  "tools/current_runtime/main3908_dptr_inline_source_v1/units/main_callforward_3908_v1_34.hepta": {
    "bytes": 264450,
    "sha256": "1024badf6f1a6f2819c035a150d475237d11b3e56da7adf57e72f36a8f27c4ea"
  },
  "tools/current_runtime/main3908_dptr_inline_source_v1/units/main_callforward_3908_v1_35.hepta": {
    "bytes": 274403,
    "sha256": "beccfb2b103bd1196c633ea507d3dd9331f0de6c810df33ca990d9480b51c019"
  },
  "tools/current_runtime/main3908_dptr_inline_source_v1/units/main_callforward_3908_v1_36.hepta": {
    "bytes": 238318,
    "sha256": "94e4cf7201293d0353955e9584e56f53709590cef4a16935ea81b64f8864d728"
  },
  "tools/current_runtime/main3908_dptr_inline_source_v1/units/main_callforward_3908_v1_37.hepta": {
    "bytes": 210231,
    "sha256": "a35d629459c42eec9d2fab641088f32a5c395d5e0ba219168ee878be18be2b03"
  },
  "tools/current_runtime/main3908_dptr_inline_source_v1/units/main_callforward_3908_v1_38.hepta": {
    "bytes": 228843,
    "sha256": "812d0f0ee2265813f34d01432f254218a5888570ac9210db6be41820d7df396e"
  },
  "tools/current_runtime/main3908_dptr_inline_source_v1/units/main_callforward_3908_v1_39.hepta": {
    "bytes": 264475,
    "sha256": "c2742584f0f952d913c5586a3adff5a4a83a738cb94abe3b2ad1bbd3770339cd"
  },
  "tools/current_runtime/main3908_dptr_inline_source_v1/units/main_callforward_3908_v1_40.hepta": {
    "bytes": 271960,
    "sha256": "5500b06885781d9f4925cab84042de3c1b0171ed0d747bd84b89425cf6b2de4f"
  },
  "tools/current_runtime/main3908_dptr_inline_source_v1/units/main_callforward_3908_v1_41.hepta": {
    "bytes": 266779,
    "sha256": "fac812690a69a7a504011534387eb7e7d8350bff4dd088fd4a13b76d96a42f36"
  },
  "tools/current_runtime/main3908_dptr_inline_source_v1/units/main_callforward_3908_v1_42.hepta": {
    "bytes": 254150,
    "sha256": "b29a827275792039ad6c02e4e6babad445369ba0cd5b224a1ec36c5e9ad50712"
  },
  "tools/current_runtime/main3908_dptr_inline_source_v1/units/main_callforward_3908_v1_43.hepta": {
    "bytes": 249707,
    "sha256": "41c4c63d682252d49c64c04d0af297a37f6616949d6b7b7614116a8a11807dfc"
  },
  "tools/current_runtime/main3908_dptr_inline_source_v1/units/main_callforward_3908_v1_44.hepta": {
    "bytes": 264019,
    "sha256": "fbf54e1cc1d836e8518a065a5bf51a329feb91f50f9779c244388d0ede20166d"
  },
  "tools/current_runtime/main3908_dptr_inline_source_v1/units/main_callforward_3908_v1_45.hepta": {
    "bytes": 279589,
    "sha256": "f21db9d6d51d9dd126baa686af1582dce493934459b1aef96e15a4cd5818f224"
  },
  "tools/current_runtime/main3908_dptr_inline_source_v1/units/main_callforward_3908_v1_46.hepta": {
    "bytes": 276297,
    "sha256": "1639b99aff94c54c3faaef2d97f7cfd285d0ffeedc80890c3ec8c0add7586ff0"
  },
  "tools/current_runtime/main3908_dptr_inline_source_v1/units/main_callforward_3908_v1_47.hepta": {
    "bytes": 287398,
    "sha256": "41ca0211490780958e1d03c4eff4fb1be9fa6189a2274418fa4e2826eab67750"
  },
  "tools/current_runtime/main3908_dptr_inline_source_v1/units/main_callforward_3908_v1_48.hepta": {
    "bytes": 241452,
    "sha256": "7b272d891594a2b700e0e257f6aee61679ad4a7d336b4a781dacc4b2e6148136"
  },
  "tools/current_runtime/main3908_dptr_inline_source_v1/units/main_callforward_3908_v1_49.hepta": {
    "bytes": 255756,
    "sha256": "4b227bfadbc0592669b62ea21da6935155aa7d9094f5ab1bc7108413aa122e39"
  },
  "tools/current_runtime/main3908_dptr_inline_source_v1/units/main_callforward_3908_v1_50.hepta": {
    "bytes": 282460,
    "sha256": "e9b88d26a2794530dd7f82cbbd436a12af1273533f88d63f065063b740889d2b"
  },
  "tools/current_runtime/main3908_dptr_inline_source_v1/units/main_callforward_3908_v1_51.hepta": {
    "bytes": 233816,
    "sha256": "2964839a55f40516852af8bc89097154897e39eb1162951e03ec2d90035d4301"
  },
  "tools/current_runtime/main3908_dptr_inline_source_v1/units/main_callforward_3908_v1_52.hepta": {
    "bytes": 257507,
    "sha256": "54791bdf217f8078e0bcac97be3e5d861aa582424a2a321b211d07498cbb622a"
  },
  "tools/current_runtime/main3908_dptr_inline_source_v1/units/main_callforward_3908_v1_53.hepta": {
    "bytes": 260837,
    "sha256": "9c5c1947ec37be1f1d93d961d5f2c433c17ae2e4aa271d5288ed84a83357ace6"
  },
  "tools/current_runtime/main3908_dptr_inline_source_v1/units/main_callforward_3908_v1_54.hepta": {
    "bytes": 259686,
    "sha256": "0d71586ffe929ca2fbc024504c9a0bf39116e409804f0f6098394fce534b6bd7"
  },
  "tools/current_runtime/main3908_dptr_inline_source_v1/units/main_callforward_3908_v1_55.hepta": {
    "bytes": 266800,
    "sha256": "4697dbcea4c723ae4a623f5ae18e99238c56e4838370aa75d8d40484b00f2567"
  },
  "tools/current_runtime/main3908_dptr_inline_source_v1/units/main_callforward_3908_v1_56.hepta": {
    "bytes": 299673,
    "sha256": "40cf810aef94d1b957df586e6c04bc0f02a378194a53e0a4e57c48c94d115b56"
  },
  "tools/current_runtime/main3908_dptr_inline_source_v1/units/main_callforward_3908_v1_57.hepta": {
    "bytes": 324340,
    "sha256": "dd5a6230c05676da03b60a8d75bbaf9dbf320c3ea77f859910843c8de24e833a"
  },
  "tools/current_runtime/main3908_dptr_inline_source_v1/units/main_callforward_3908_v1_58.hepta": {
    "bytes": 224610,
    "sha256": "ec34864ed3ada441a02d15994f5593371207ca0cfc6cdad1320edeb11ad429cc"
  },
  "tools/current_runtime/main3908_dptr_inline_source_v1/units/main_callforward_3908_v1_59.hepta": {
    "bytes": 128811,
    "sha256": "999b60ef365ca8155f30278b18efcbe237f5e7d8e7ea98b29c33692417155005"
  },
  "tools/current_runtime/main3908_dptr_inline_source_v1/units/main_callforward_3908_v1_60.hepta": {
    "bytes": 156891,
    "sha256": "2e3e60496a5448eef124fb95d8358c8957d088ddaa8e513bafff362c60bbaa90"
  },
  "tools/current_runtime/main3908_dptr_inline_source_v1/units/main_callforward_3908_v1_61.hepta": {
    "bytes": 55838,
    "sha256": "9cb85a6864c45935c316d079bddcb56c078f6474ba6b1b4cfed19b1c47a950b6"
  },
  "tools/current_runtime/main3908_dptr_inline_source_v1/units/owners.hepta": {
    "bytes": 26483,
    "sha256": "09274f88c68676e369501fbd3883a1799bea857786e6a962dfb8dfb4b177cc19"
  },
  "tools/current_runtime/main3908_dptr_inline_source_v1/units/rng03.hepta": {
    "bytes": 23515,
    "sha256": "7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865"
  },
  "tools/current_runtime/main3908_dptr_inline_native_v1/common.py": {
    "bytes": 6299,
    "sha256": "43cdffe1356f72a7f3faeb6422a18dc5ab135a517999f791d157bed1a784e3b8"
  },
  "tools/current_runtime/main3908_dptr_inline_native_v1/archive.py": {
    "bytes": 13852,
    "sha256": "93be4d40d4514653fef82a00da1512f7b529afeec9f078e3df5a2ae8c7169366"
  },
  "tools/current_runtime/main3908_dptr_inline_native_v1/cold.py": {
    "bytes": 12501,
    "sha256": "d65966749dcbac26ae46512956dcf46b1bdeae4a0b27aa190615690c0678d356"
  },
  "tools/current_runtime/main3908_dptr_inline_native_v1/custody.py": {
    "bytes": 3551,
    "sha256": "1b177b2d489baa1b889887b969ff5461b85cb16e4e00f5f31c22ca866bbb29c8"
  },
  "tools/current_runtime/main3908_dptr_inline_native_v1/linker.py": {
    "bytes": 22354,
    "sha256": "a5ea1c862e01660b4b39f15ae31d85ade58a93ae6e11fc46e5b39ef6c5d05edd"
  },
  "tools/current_runtime/main3908_dptr_inline_native_v1/native_build.py": {
    "bytes": 7299,
    "sha256": "2f40694b4cf049a0958af005326b03c965ca9d785ed1fc4a28906a2d1131b3dd"
  },
  "tools/current_runtime/main3908_dptr_inline_native_v1/relocations.py": {
    "bytes": 19878,
    "sha256": "36578bce4ff34c5242490585c279f1f00ee10e0b0e84d7062ee31d7a2cefbf94"
  },
  "tools/current_runtime/main3908_dptr_inline_native_v1/run.py": {
    "bytes": 9643,
    "sha256": "b3834bc6c4f17c9d0dc15ea50dc04c078c654fa039c70022411c52c24ff566f3"
  },
  "tools/current_runtime/main3908_dptr_inline_native_v1/stage.py": {
    "bytes": 4799,
    "sha256": "9d313414c8a84de918dead1148e5ce66079e13fda7df2011f7f75fb0f0afa52f"
  },
  "tools/current_runtime/main3908_dptr_inline_native_v1/compose.py": {
    "bytes": 5407,
    "sha256": "4022a8aa578208e4d6865d0ffe921771c9befd1698fd84ed67f0a83378f7cfef"
  },
  "tools/current_runtime/main3908_dptr_inline_native_v1/source.py": {
    "bytes": 36486,
    "sha256": "ed595820886b54d9233e761f35b6158812e8ccd911b5d7a9d67df01f87330049"
  },
  "tools/current_runtime/main3908_dptr_inline_native_v1/source_receipt.py": {
    "bytes": 19508,
    "sha256": "eaa5fd68753f990e1def19ef6ce5bd4a4ab22105a1de30ce305e3ce7d2005f4d"
  },
  "tools/current_runtime/main3908_dptr_inline_native_v1/source_preflight.py": {
    "bytes": 23472,
    "sha256": "375395de22871775f5771d96395906a57f3081148f82182616c46bed72166a35"
  },
  "tools/current_runtime/main3908_dptr_inline_native_v1/source-preflight-context-edits.json": {
    "bytes": 1413,
    "sha256": "4f5a722c81f9ce89dc8ea94230458f7e8521c7978afd6fc10dbee3d7e1351246"
  },
  "tools/current_runtime/main3908_dptr_inline_native_v1/native-build-edits.json": {
    "bytes": 6571,
    "sha256": "a0cc17ef4a29e01d0bd2edb0bfe63536cac304d21ea53411da891a43941943b2"
  },
  "tools/current_runtime/main3908_dptr_inline_native_v1/qualified-linker.json": {
    "bytes": 7244,
    "sha256": "0b43966e5f9e4558e36f0813f7d9bb5d3fc3cc71e3d6f6fb5829fbaca58d750d"
  },
  "tools/current_runtime/main3908_dptr_inline_native_v1/README.md": {
    "bytes": 4387,
    "sha256": "5abbd560c841cbd6fb7984f1857a6e759a33988ed908dddd564f7a01c861d411"
  },
  "tools/current_runtime/main3908_dptr_inline_native_v1/source-qualification.json": {
    "bytes": 33943,
    "sha256": "9e245e146316be2764c7e5e64c71e4b49ef8e32afe98be331fe4d8e2201c6c16"
  },
  "tools/current_runtime/main3908_dptr_inline_native_v1/contract.json": {
    "bytes": 187053,
    "sha256": "400c4a5612528b71ddd8dfbaa44381340240a331a0c7861b173d578b7462026c"
  }
}
for name,pin in pins.items():
    path=Path(name);raw=path.read_bytes()
    assert {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}==pin,name
    if name.endswith('.py'):
        ast.parse(raw,filename=name)
        compile(raw,name,'exec',dont_inherit=True,optimize=0)
contract=json.loads(Path("tools/current_runtime/main3908_dptr_inline_native_v1/contract.json").read_bytes())
assert contract['native_execution_enabled'] is True
assert contract['candidate']=={"bytes":13712857,"sha256":"75f59c2b1e25f6a59802d71a00292200017e5e38eeea010337cf74fae5740a38"}
assert contract['functions']==3908 and contract['units']==64
assert contract['expected_application_compiler_linker_children']==130
assert contract['source_preflight_actual_receipt']['actual_CPython_source_report_qualification'] is True
assert contract['source_preflight_actual_receipt']['complete_reports_independently_received'] is True
assert contract['source_preflight_actual_receipt']['status']=='PASS_BOUND_COMPLETE_ACTUAL_MAIN3908_DPTR_INLINE_SOURCE_REPORTS_ONLY'
assert contract['original_global_source_prediction']=={'threshold':32768,'predicate':'external_calls < 32768','external_calls':31671,'accepted':True}
assert contract['parent_original_global_source_prediction']=={'threshold':32768,'predicate':'external_calls < 32768','external_calls':32732,'accepted':True}
assert contract['historical3884_original_global_source_prediction']=={'threshold':32768,'predicate':'external_calls < 32768','external_calls':40265,'accepted':False}
assert contract['current_runtime_image'] is None and contract['runtime_qualified'] is False
assert contract['behavior_qualification_pending'] is True and contract['performance_qualification_pending'] is True
assert len(pins)==397
print(json.dumps({'status':'PASS_COMPLETE_MAIN3908_DPTR_INLINE_NATIVE_PRODUCTION_PINS','files':len(pins),'native_executed':False},sort_keys=True))
PY
python3.12 -I -S -B tools/current_runtime/main3908_dptr_inline_native_v1/run.py --phase source --base "$GITHUB_WORKSPACE/.toolchain/object-stream-baseline" --upstream "$GITHUB_WORKSPACE/.toolchain/hepta" --root "$RUNNER_TEMP/hia-main3908-dptr-inline"
