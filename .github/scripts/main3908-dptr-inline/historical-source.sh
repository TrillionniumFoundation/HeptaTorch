set -euo pipefail
python3.12 -I -S -B - <<'PY'
import ast, hashlib, json
from pathlib import Path
root = Path(".toolchain/step3884-historical-reference").absolute()
assert root.resolve(strict=True) == root and root.is_dir()
pins = {
  "tests/adam_f32_step_boundary_public16_v1/native-prepared-v2/package/basis/basis/compare_component.py": {
    "bytes": 7081,
    "sha256": "81cfc2f75c38e1041cc84c3efe595d8c69fef0bdf6eddc9dac25dc83b77ae228"
  },
  "tests/adam_f32_step_boundary_public16_v1/native-prepared-v2/package/basis/basis/native.py": {
    "bytes": 16879,
    "sha256": "14dabf78631df441dd0ba9e7b473178868be2690a9edf974394798c90b7b1acb"
  },
  "tests/adam_f32_step_boundary_public16_v1/native-prepared-v2/package/basis/basis/public_wire.py": {
    "bytes": 8160,
    "sha256": "14cf449ebe88f58e1357868ae5e53ed67817aa4d7b7824e1edb03b9b6ff1d98b"
  },
  "tests/adam_f32_step_boundary_public16_v1/native-prepared-v2/package/basis/basis/reader.py": {
    "bytes": 59066,
    "sha256": "055c04d4603a922a0ffcff14aad585fb84c0885031e3067fce0f8f0b58afd57e"
  },
  "tests/adam_f32_step_boundary_public16_v1/native-prepared-v2/package/basis/basis/run_native.py": {
    "bytes": 3325,
    "sha256": "7d960db2f14d5d91346a36ffb3e1b7fa9c81aca089514d0dd851280466417ecf"
  },
  "tests/adam_f32_step_boundary_public16_v1/native-prepared-v2/package/basis/cases.json": {
    "bytes": 56552,
    "sha256": "44b24c0beaabb464a1ed6435c49bd71d571a68b0e6bb883ee4eea79852a1c592"
  },
  "tests/adam_f32_step_boundary_public16_v1/native-prepared-v2/package/basis/compare_component.py": {
    "bytes": 7877,
    "sha256": "92dc4826fbafcce5a35c2f6316984a30f4bc3b86c938828a9102a07d8fdb065b"
  },
  "tests/adam_f32_step_boundary_public16_v1/native-prepared-v2/package/basis/large-step-derivation.json": {
    "bytes": 3402,
    "sha256": "daba724fef4ddd2a59d1a078b758b557ee5680c766b39ad542218ba765f908bf"
  },
  "tests/adam_f32_step_boundary_public16_v1/native-prepared-v2/package/basis/native.py": {
    "bytes": 19127,
    "sha256": "658ac9af838606af72cc5622a595df78800509cd96986a5331325cdd1423c65e"
  },
  "tests/adam_f32_step_boundary_public16_v1/native-prepared-v2/package/basis/public_wire.py": {
    "bytes": 8160,
    "sha256": "14cf449ebe88f58e1357868ae5e53ed67817aa4d7b7824e1edb03b9b6ff1d98b"
  },
  "tests/adam_f32_step_boundary_public16_v1/native-prepared-v2/package/basis/reader.py": {
    "bytes": 61948,
    "sha256": "8c149276fe9cdb150a507f004b8f4d8ac3b368498ffcb75aa825e010569a47f0"
  },
  "tests/adam_f32_step_boundary_public16_v1/native-prepared-v2/package/basis/run_native.py": {
    "bytes": 3337,
    "sha256": "711e3b975ddcd69be3ca9ae42fbb5c2bbb61c8fe13f6a04063b1a15ce8bfb0bf"
  },
  "tests/adam_f32_step_boundary_public16_v1/native-prepared-v2/package/basis/source-lock.json": {
    "bytes": 2059,
    "sha256": "9195789bce52c0e9c884da5936730c76b6d57088a3067e92096103a0e1009510"
  },
  "tests/adam_f32_step_boundary_public16_v1/native-prepared-v2/package/basis/whole-source-inverses.json": {
    "bytes": 11463,
    "sha256": "44c9cbabd3670925214ef5aaa4aaee76c42717943acff67dab05a5755d5e7c1f"
  },
  "tests/adam_f32_step_boundary_public16_v1/native-prepared-v2/package/basis-native-v1/basis/basis/compare_component.py": {
    "bytes": 7081,
    "sha256": "81cfc2f75c38e1041cc84c3efe595d8c69fef0bdf6eddc9dac25dc83b77ae228"
  },
  "tests/adam_f32_step_boundary_public16_v1/native-prepared-v2/package/basis-native-v1/basis/basis/native.py": {
    "bytes": 16879,
    "sha256": "14dabf78631df441dd0ba9e7b473178868be2690a9edf974394798c90b7b1acb"
  },
  "tests/adam_f32_step_boundary_public16_v1/native-prepared-v2/package/basis-native-v1/basis/basis/public_wire.py": {
    "bytes": 8160,
    "sha256": "14cf449ebe88f58e1357868ae5e53ed67817aa4d7b7824e1edb03b9b6ff1d98b"
  },
  "tests/adam_f32_step_boundary_public16_v1/native-prepared-v2/package/basis-native-v1/basis/basis/reader.py": {
    "bytes": 59066,
    "sha256": "055c04d4603a922a0ffcff14aad585fb84c0885031e3067fce0f8f0b58afd57e"
  },
  "tests/adam_f32_step_boundary_public16_v1/native-prepared-v2/package/basis-native-v1/basis/basis/run_native.py": {
    "bytes": 3325,
    "sha256": "7d960db2f14d5d91346a36ffb3e1b7fa9c81aca089514d0dd851280466417ecf"
  },
  "tests/adam_f32_step_boundary_public16_v1/native-prepared-v2/package/basis-native-v1/basis/cases.json": {
    "bytes": 56552,
    "sha256": "44b24c0beaabb464a1ed6435c49bd71d571a68b0e6bb883ee4eea79852a1c592"
  },
  "tests/adam_f32_step_boundary_public16_v1/native-prepared-v2/package/basis-native-v1/basis/compare_component.py": {
    "bytes": 7877,
    "sha256": "92dc4826fbafcce5a35c2f6316984a30f4bc3b86c938828a9102a07d8fdb065b"
  },
  "tests/adam_f32_step_boundary_public16_v1/native-prepared-v2/package/basis-native-v1/basis/large-step-derivation.json": {
    "bytes": 3402,
    "sha256": "daba724fef4ddd2a59d1a078b758b557ee5680c766b39ad542218ba765f908bf"
  },
  "tests/adam_f32_step_boundary_public16_v1/native-prepared-v2/package/basis-native-v1/basis/native.py": {
    "bytes": 19127,
    "sha256": "658ac9af838606af72cc5622a595df78800509cd96986a5331325cdd1423c65e"
  },
  "tests/adam_f32_step_boundary_public16_v1/native-prepared-v2/package/basis-native-v1/basis/public_wire.py": {
    "bytes": 8160,
    "sha256": "14cf449ebe88f58e1357868ae5e53ed67817aa4d7b7824e1edb03b9b6ff1d98b"
  },
  "tests/adam_f32_step_boundary_public16_v1/native-prepared-v2/package/basis-native-v1/basis/reader.py": {
    "bytes": 61948,
    "sha256": "8c149276fe9cdb150a507f004b8f4d8ac3b368498ffcb75aa825e010569a47f0"
  },
  "tests/adam_f32_step_boundary_public16_v1/native-prepared-v2/package/basis-native-v1/basis/run_native.py": {
    "bytes": 3337,
    "sha256": "711e3b975ddcd69be3ca9ae42fbb5c2bbb61c8fe13f6a04063b1a15ce8bfb0bf"
  },
  "tests/adam_f32_step_boundary_public16_v1/native-prepared-v2/package/basis-native-v1/basis/source-lock.json": {
    "bytes": 2059,
    "sha256": "9195789bce52c0e9c884da5936730c76b6d57088a3067e92096103a0e1009510"
  },
  "tests/adam_f32_step_boundary_public16_v1/native-prepared-v2/package/basis-native-v1/basis/whole-source-inverses.json": {
    "bytes": 11463,
    "sha256": "44c9cbabd3670925214ef5aaa4aaee76c42717943acff67dab05a5755d5e7c1f"
  },
  "tests/adam_f32_step_boundary_public16_v1/native-prepared-v2/package/basis-native-v1/cases.json": {
    "bytes": 58691,
    "sha256": "546f02450f64bb9a761db8aacf03aaae820d07bb520d21924ff1bb5db467e9ea"
  },
  "tests/adam_f32_step_boundary_public16_v1/native-prepared-v2/package/basis-native-v1/compare_component.py": {
    "bytes": 7904,
    "sha256": "dad4ad9e6290a9a0e432be2c1dc397f6ce6ccbf599a3d58c1a3d926ca3a8f88b"
  },
  "tests/adam_f32_step_boundary_public16_v1/native-prepared-v2/package/basis-native-v1/image_admission.py": {
    "bytes": 5166,
    "sha256": "335d69b883b29e7fc445694faa6c61f1b11cf63e0d55f6f88d8531873f4ddc7d"
  },
  "tests/adam_f32_step_boundary_public16_v1/native-prepared-v2/package/basis-native-v1/native.py": {
    "bytes": 19169,
    "sha256": "d24d07a2cc30ae022a258d4fa8a94372571852df49199d02145a049d11aa703f"
  },
  "tests/adam_f32_step_boundary_public16_v1/native-prepared-v2/package/basis-native-v1/public_wire.py": {
    "bytes": 8160,
    "sha256": "506b327e0c9daf03703072f86811553055d63a5346a1cdf91007c4483545bfa5"
  },
  "tests/adam_f32_step_boundary_public16_v1/native-prepared-v2/package/basis-native-v1/reader.py": {
    "bytes": 62120,
    "sha256": "5271b6b690b9b826962c9bc783c8c843926616c39eca507d4006c3cfb03d54d0"
  },
  "tests/adam_f32_step_boundary_public16_v1/native-prepared-v2/package/basis-native-v1/run_native.py": {
    "bytes": 3661,
    "sha256": "149d24941f6296507b66666f499d73f7ec93fba706748c59458e3f0aea7b51c8"
  },
  "tests/adam_f32_step_boundary_public16_v1/native-prepared-v2/package/basis-native-v1/source-lock.json": {
    "bytes": 3440,
    "sha256": "6f0119fd45691bca2ba63c3a83b40647f5b83956400da6a0c2bbb9ecf29ee456"
  },
  "tests/adam_f32_step_boundary_public16_v1/native-prepared-v2/package/basis-native-v1/whole-source-inverses.json": {
    "bytes": 8275,
    "sha256": "79321fa362b538c9d93b700291510aaaf16dfbf961e343b733d3c8c49032f915"
  },
  "tests/adam_f32_step_boundary_public16_v1/native-prepared-v2/package/cases.json": {
    "bytes": 58691,
    "sha256": "546f02450f64bb9a761db8aacf03aaae820d07bb520d21924ff1bb5db467e9ea"
  },
  "tests/adam_f32_step_boundary_public16_v1/native-prepared-v2/package/compare_component.py": {
    "bytes": 7900,
    "sha256": "59705ae64464b0a4031d65f8434707d4144cd79dcf8e3a780c27785c8664070e"
  },
  "tests/adam_f32_step_boundary_public16_v1/native-prepared-v2/package/image_admission.py": {
    "bytes": 5166,
    "sha256": "335d69b883b29e7fc445694faa6c61f1b11cf63e0d55f6f88d8531873f4ddc7d"
  },
  "tests/adam_f32_step_boundary_public16_v1/native-prepared-v2/package/native.py": {
    "bytes": 19193,
    "sha256": "a5ae857e2fa67f5389e3d0a16373d9069f00657c31c99a8565a6ca7cf9871656"
  },
  "tests/adam_f32_step_boundary_public16_v1/native-prepared-v2/package/public_wire.py": {
    "bytes": 8160,
    "sha256": "506b327e0c9daf03703072f86811553055d63a5346a1cdf91007c4483545bfa5"
  },
  "tests/adam_f32_step_boundary_public16_v1/native-prepared-v2/package/reader.py": {
    "bytes": 62144,
    "sha256": "a901d18ff29dd9c4ef5ba111b17e80d99b8c696408f9f719c44ca643c066e4d3"
  },
  "tests/adam_f32_step_boundary_public16_v1/native-prepared-v2/package/run_native.py": {
    "bytes": 3661,
    "sha256": "149d24941f6296507b66666f499d73f7ec93fba706748c59458e3f0aea7b51c8"
  },
  "tests/adam_f32_step_boundary_public16_v1/native-prepared-v2/package/scalar-protocol-source.json": {
    "bytes": 18967,
    "sha256": "ac7145fa54bee785062ee4f4aa2b8c15848c56f4bfe7fb5902961721f61e8f27"
  },
  "tests/adam_f32_step_boundary_public16_v1/native-prepared-v2/package/scalar-wire-inverses.json": {
    "bytes": 1975,
    "sha256": "f41fd3fd64ce6906a7a51b7b10334defb76612eb557c79a8450372c04be73799"
  },
  "tests/adam_f32_step_boundary_public16_v1/native-prepared-v2/package/whole-source-inverses.json": {
    "bytes": 8275,
    "sha256": "79321fa362b538c9d93b700291510aaaf16dfbf961e343b733d3c8c49032f915"
  },
  "tests/adam_f32_step_boundary_public16_v1/native-prepared-v2/package/source-lock.json": {
    "bytes": 7702,
    "sha256": "62a7f790617b7e3cf690d8c18395e61b1770244fb271f1f8e5d7065e6b89dd45"
  },
  "tests/adam_step_word_f64_public16_v1/pure-prepared-v1/package/basis-original/basis/compare_component.py": {
    "bytes": 7081,
    "sha256": "81cfc2f75c38e1041cc84c3efe595d8c69fef0bdf6eddc9dac25dc83b77ae228"
  },
  "tests/adam_step_word_f64_public16_v1/pure-prepared-v1/package/basis-original/basis/native.py": {
    "bytes": 16879,
    "sha256": "14dabf78631df441dd0ba9e7b473178868be2690a9edf974394798c90b7b1acb"
  },
  "tests/adam_step_word_f64_public16_v1/pure-prepared-v1/package/basis-original/basis/public_wire.py": {
    "bytes": 8160,
    "sha256": "14cf449ebe88f58e1357868ae5e53ed67817aa4d7b7824e1edb03b9b6ff1d98b"
  },
  "tests/adam_step_word_f64_public16_v1/pure-prepared-v1/package/basis-original/basis/reader.py": {
    "bytes": 59066,
    "sha256": "055c04d4603a922a0ffcff14aad585fb84c0885031e3067fce0f8f0b58afd57e"
  },
  "tests/adam_step_word_f64_public16_v1/pure-prepared-v1/package/basis-original/basis/run_native.py": {
    "bytes": 3325,
    "sha256": "7d960db2f14d5d91346a36ffb3e1b7fa9c81aca089514d0dd851280466417ecf"
  },
  "tests/adam_step_word_f64_public16_v1/pure-prepared-v1/package/basis-original/cases.json": {
    "bytes": 56552,
    "sha256": "44b24c0beaabb464a1ed6435c49bd71d571a68b0e6bb883ee4eea79852a1c592"
  },
  "tests/adam_step_word_f64_public16_v1/pure-prepared-v1/package/basis-original/compare_component.py": {
    "bytes": 7877,
    "sha256": "92dc4826fbafcce5a35c2f6316984a30f4bc3b86c938828a9102a07d8fdb065b"
  },
  "tests/adam_step_word_f64_public16_v1/pure-prepared-v1/package/basis-original/large-step-derivation.json": {
    "bytes": 3402,
    "sha256": "daba724fef4ddd2a59d1a078b758b557ee5680c766b39ad542218ba765f908bf"
  },
  "tests/adam_step_word_f64_public16_v1/pure-prepared-v1/package/basis-original/native.py": {
    "bytes": 19127,
    "sha256": "658ac9af838606af72cc5622a595df78800509cd96986a5331325cdd1423c65e"
  },
  "tests/adam_step_word_f64_public16_v1/pure-prepared-v1/package/basis-original/public_wire.py": {
    "bytes": 8160,
    "sha256": "14cf449ebe88f58e1357868ae5e53ed67817aa4d7b7824e1edb03b9b6ff1d98b"
  },
  "tests/adam_step_word_f64_public16_v1/pure-prepared-v1/package/basis-original/reader.py": {
    "bytes": 61948,
    "sha256": "8c149276fe9cdb150a507f004b8f4d8ac3b368498ffcb75aa825e010569a47f0"
  },
  "tests/adam_step_word_f64_public16_v1/pure-prepared-v1/package/basis-original/run_native.py": {
    "bytes": 3337,
    "sha256": "711e3b975ddcd69be3ca9ae42fbb5c2bbb61c8fe13f6a04063b1a15ce8bfb0bf"
  },
  "tests/adam_step_word_f64_public16_v1/pure-prepared-v1/package/basis-original/source-lock.json": {
    "bytes": 2059,
    "sha256": "9195789bce52c0e9c884da5936730c76b6d57088a3067e92096103a0e1009510"
  },
  "tests/adam_step_word_f64_public16_v1/pure-prepared-v1/package/basis-original/whole-source-inverses.json": {
    "bytes": 11463,
    "sha256": "44c9cbabd3670925214ef5aaa4aaee76c42717943acff67dab05a5755d5e7c1f"
  },
  "tests/adam_step_word_f64_public16_v1/pure-prepared-v1/package/native.py": {
    "bytes": 19127,
    "sha256": "1a8f6f9dd82a7b5e6903afa950cbec5c4a345962705ad14adac61b4313f9eb73"
  },
  "tests/adam_step_word_f64_public16_v1/pure-prepared-v1/package/public_wire.py": {
    "bytes": 8160,
    "sha256": "506b327e0c9daf03703072f86811553055d63a5346a1cdf91007c4483545bfa5"
  },
  "tests/adam_step_word_f64_public16_v1/pure-prepared-v1/package/reader.py": {
    "bytes": 62094,
    "sha256": "4f0d896f56ce3b1a2c3e9b687438b98e618d7b42095980d21d83427e9488c547"
  },
  "tests/adam_step_word_f64_public16_v1/pure-prepared-v1/package/run_native.py": {
    "bytes": 3369,
    "sha256": "2400f5850089d02d366e8bcd6ee7ff86b6f5eeb75681588d39d48d6404ab18cd"
  },
  "tests/adam_step_word_f64_public16_v1/pure-prepared-v1/package/cases.json": {
    "bytes": 59298,
    "sha256": "052e9d9cacf2187b60041ed54c56e03ed464a921bd3540c6dfe525dd41a62e1e"
  },
  "tests/adam_step_word_f64_public16_v1/pure-prepared-v1/package/whole-source-inverses.json": {
    "bytes": 3424,
    "sha256": "e12a5788f49c12e2c1df6f419eec4c6167d161a02379652d6d07454cbeccb4f0"
  },
  "tests/adam_step_word_f64_public16_v1/pure-prepared-v1/package/scope.json": {
    "bytes": 930,
    "sha256": "911dff1feac99eac94e4cb6aeba6c92151df3ba7461920c7ddbebe9ee943f63b"
  },
  "tests/adam_step_word_f64_public16_v1/pure-prepared-v1/package/basis-native-source-lock.json": {
    "bytes": 4745,
    "sha256": "4a7dd4e9ead182be57fb5d40ee7cf8c990d5bf1fdec55bcf8c53e87274a7ce02"
  },
  "tests/adam_step_word_f64_public16_v1/pure-prepared-v1/package/compare_component.py": {
    "bytes": 7874,
    "sha256": "fa833635549e8bf90970df98dd60f57de990ac8476ef900eb344614fd81a714a"
  },
  "tests/adam_step_word_f64_public16_v1/pure-prepared-v1/package/pure-inverse.json": {
    "bytes": 1107,
    "sha256": "bc92e98a20b7a7b0a3dcbd9dcb6e5f1f7d5bae5d3b5feda8b56400e18fbcdc0f"
  },
  "tests/adam_step_word_f64_public16_v1/pure-prepared-v1/package/source-lock.json": {
    "bytes": 5397,
    "sha256": "179e483eb3b7ea57e6d013733fa5e3810aaa4900bd758bf1cea126198044b591"
  },
  "tests/adam_f32_step_boundary_public16_v1/evidence/reference-originals-v1/manifest.json": {
    "bytes": 6919,
    "sha256": "4a7e310b159425a0b92f870a7098c80a34b9613433fc7ee6d24467eb65e2f842"
  },
  "tests/adam_f32_step_boundary_public16_v1/evidence/reference-originals-v1/transport-index.json": {
    "bytes": 2995,
    "sha256": "bdcd3ea96eccdb7a9624834438387c106b14ee1a2c67a5cbd2a1d6008cd3da59"
  },
  "tests/adam_f32_step_boundary_public16_v1/evidence/reference-originals-v1/reassemble.py": {
    "bytes": 1836,
    "sha256": "4ccc46065fe32a2b59dbad3a05892aa2dcf940dff8d7491245f39231d0420b1f"
  },
  "tests/adam_f32_step_boundary_public16_v1/evidence/reference-originals-v1/verify.py": {
    "bytes": 3720,
    "sha256": "360d7abb3c80865d60f3ff2c1ec8b0638e0a6c79e32f116a75efd9d42f531d1c"
  },
  "tests/adam_f32_step_boundary_public16_v1/evidence/reference-originals-v1/transport/part-000.b64": {
    "bytes": 320001,
    "sha256": "e46c3082916025b941f7098686ebb84bd7d81cd8bf02a4be8076fa86311bcc30"
  },
  "tests/adam_f32_step_boundary_public16_v1/evidence/reference-originals-v1/transport/part-001.b64": {
    "bytes": 320001,
    "sha256": "2e2f6282bf39f1e361a57f299481ee6dfa96b316916ef5b9cdb37447e29f28b9"
  },
  "tests/adam_f32_step_boundary_public16_v1/evidence/reference-originals-v1/transport/part-002.b64": {
    "bytes": 320001,
    "sha256": "22405051aaf79ca3c61287cbb99383b8b5089763ce8606133a1decddbc09c539"
  },
  "tests/adam_f32_step_boundary_public16_v1/evidence/reference-originals-v1/transport/part-003.b64": {
    "bytes": 320001,
    "sha256": "febdde66d50bc8365c1f6d481b6b5c1f37a8679e7959d56c1eee5364244d1247"
  },
  "tests/adam_f32_step_boundary_public16_v1/evidence/reference-originals-v1/transport/part-004.b64": {
    "bytes": 320001,
    "sha256": "fdeab08d2185cbc6850dcb96307557881e9c5d8876a6e648e4adcb2c40558076"
  },
  "tests/adam_f32_step_boundary_public16_v1/evidence/reference-originals-v1/transport/part-005.b64": {
    "bytes": 320001,
    "sha256": "a5b71b4106589d89ddf588a94610849035146b599436d386f96b37e75fdf982c"
  },
  "tests/adam_f32_step_boundary_public16_v1/evidence/reference-originals-v1/transport/part-006.b64": {
    "bytes": 320001,
    "sha256": "6b27fcfc750cfb6687c8e6e0b3d185f5d13016ecd63af146160d6de43fb5aa74"
  },
  "tests/adam_f32_step_boundary_public16_v1/evidence/reference-originals-v1/transport/part-007.b64": {
    "bytes": 320001,
    "sha256": "4da62fe8b237802c21e28936fca2fcc76dd4939ab973bbf28718a78f0b95eb79"
  },
  "tests/adam_f32_step_boundary_public16_v1/evidence/reference-originals-v1/transport/part-008.b64": {
    "bytes": 229841,
    "sha256": "81401129a7f7212cfe902530e6514bfb94891aa7bfffa0d5dc02fbb02ee067a6"
  },
  "tests/adam_step_word_f64_public16_v1/evidence/complete-actual-reference-v1/index.json": {
    "bytes": 22777,
    "sha256": "b7bc139b59b7885c5680ddace9357542242764ac2b561e58c266bf960a71e666"
  },
  "tests/adam_step_word_f64_public16_v1/evidence/complete-actual-reference-v1/restore.py": {
    "bytes": 8257,
    "sha256": "d56c078413413b2918a051d68fcc80a38b3bc71cf54538df8e724a087ecf9f88"
  },
  "tests/adam_step_word_f64_public16_v1/evidence/complete-actual-reference-v1/collect-complete-originals.py": {
    "bytes": 16065,
    "sha256": "ff9241681eb41efc572deb57ceb01f0b4398f7df07839976031a45f411cdc817"
  },
  "tests/adam_step_word_f64_public16_v1/evidence/complete-actual-reference-v1/parts/part-0000.b64": {
    "bytes": 60001,
    "sha256": "bc08449aadee3b8cf22d37da872bd691d9d4b87aab0d41e8ab65af856eb84482"
  },
  "tests/adam_step_word_f64_public16_v1/evidence/complete-actual-reference-v1/parts/part-0001.b64": {
    "bytes": 60001,
    "sha256": "52a5df39dfed499da7a99decd61d9db787070ea0382a1b4bce3cf77c2d7e5bcb"
  },
  "tests/adam_step_word_f64_public16_v1/evidence/complete-actual-reference-v1/parts/part-0002.b64": {
    "bytes": 60001,
    "sha256": "d4133f3bf34754d53110b34bbd44d428cfe2edb99899b93823409898cfb113f2"
  },
  "tests/adam_step_word_f64_public16_v1/evidence/complete-actual-reference-v1/parts/part-0003.b64": {
    "bytes": 60001,
    "sha256": "3b21ebe1136bc09520e19a492ad2d8149357674361066162f151b3aba163a03e"
  },
  "tests/adam_step_word_f64_public16_v1/evidence/complete-actual-reference-v1/parts/part-0004.b64": {
    "bytes": 60001,
    "sha256": "a09515b206ac78654ca39772353e2ec36add915c82a73cd75f2a25a546d1fa58"
  },
  "tests/adam_step_word_f64_public16_v1/evidence/complete-actual-reference-v1/parts/part-0005.b64": {
    "bytes": 60001,
    "sha256": "6020c3fdc72c6e58c4e9ee71dbd923a5f8ae8f29ac64ab20b9aac2431ca3530e"
  },
  "tests/adam_step_word_f64_public16_v1/evidence/complete-actual-reference-v1/parts/part-0006.b64": {
    "bytes": 60001,
    "sha256": "67bfb6e40bf75f260cc17abc8d8532d1d4350e5b484f817fe679f483bedd73f2"
  },
  "tests/adam_step_word_f64_public16_v1/evidence/complete-actual-reference-v1/parts/part-0007.b64": {
    "bytes": 60001,
    "sha256": "17d867974bce88efb971d868275328d17859953964975b1d2e73bf8940604ebc"
  },
  "tests/adam_step_word_f64_public16_v1/evidence/complete-actual-reference-v1/parts/part-0008.b64": {
    "bytes": 60001,
    "sha256": "9397c0535b7e7d851677d653719fb1b2b8e0eec9e7987fdb7bf7fa44676f04fc"
  },
  "tests/adam_step_word_f64_public16_v1/evidence/complete-actual-reference-v1/parts/part-0009.b64": {
    "bytes": 60001,
    "sha256": "c46ddc9e54abf6125162233f99930ab3e1900ee7555aefd44c30a3f7c987d300"
  },
  "tests/adam_step_word_f64_public16_v1/evidence/complete-actual-reference-v1/parts/part-0010.b64": {
    "bytes": 60001,
    "sha256": "160f5f8904fe2062d2c753d299264be1d923664d40ea9bf3e405ea8ef8a53aea"
  },
  "tests/adam_step_word_f64_public16_v1/evidence/complete-actual-reference-v1/parts/part-0011.b64": {
    "bytes": 60001,
    "sha256": "740a0ed2e731c549a4f87a5dbf1fe428172926fd148fb3b441c3b33d225b6094"
  },
  "tests/adam_step_word_f64_public16_v1/evidence/complete-actual-reference-v1/parts/part-0012.b64": {
    "bytes": 60001,
    "sha256": "6610f2e71c34efc26e2a4f96802c321984edd222954c686fbbfedcb3e6e5fae7"
  },
  "tests/adam_step_word_f64_public16_v1/evidence/complete-actual-reference-v1/parts/part-0013.b64": {
    "bytes": 60001,
    "sha256": "363ee3071e18b393dcacfbfa30589a61d7a0830441bab5e817f743071b75e679"
  },
  "tests/adam_step_word_f64_public16_v1/evidence/complete-actual-reference-v1/parts/part-0014.b64": {
    "bytes": 60001,
    "sha256": "d896b58fb8f8b406a5c04f2ef37e135492a58872818d87d37daccafffac8af9e"
  },
  "tests/adam_step_word_f64_public16_v1/evidence/complete-actual-reference-v1/parts/part-0015.b64": {
    "bytes": 60001,
    "sha256": "e79ef1fab2f6a20ec3aa29610f06c1514f56158966435ca5603b856bd41c061f"
  },
  "tests/adam_step_word_f64_public16_v1/evidence/complete-actual-reference-v1/parts/part-0016.b64": {
    "bytes": 60001,
    "sha256": "f0eab6a8a2b97ffd36b21b349a20a4e14747e12c33811eb61dd875671e40fa4c"
  },
  "tests/adam_step_word_f64_public16_v1/evidence/complete-actual-reference-v1/parts/part-0017.b64": {
    "bytes": 60001,
    "sha256": "0e07697b9907a9b61a576729f374383fc680848822e01a551da1f29246cfadbc"
  },
  "tests/adam_step_word_f64_public16_v1/evidence/complete-actual-reference-v1/parts/part-0018.b64": {
    "bytes": 60001,
    "sha256": "95ed2d46c55a62fa0aa650034aee41006a3a182eb698f0c1d2a9cd713a0c821d"
  },
  "tests/adam_step_word_f64_public16_v1/evidence/complete-actual-reference-v1/parts/part-0019.b64": {
    "bytes": 60001,
    "sha256": "0cc7081a7b0dbebcde37097fda9829b203150c3bcfeecc198b3184fedbfd3265"
  },
  "tests/adam_step_word_f64_public16_v1/evidence/complete-actual-reference-v1/parts/part-0020.b64": {
    "bytes": 60001,
    "sha256": "17294ce53ed5bdd10d06311bab51067a7d9d523242e6b51b430eefdac7a8963f"
  },
  "tests/adam_step_word_f64_public16_v1/evidence/complete-actual-reference-v1/parts/part-0021.b64": {
    "bytes": 60001,
    "sha256": "575bfb378e09f843e307aec7f7951e4415ab3f38c37b5f0a471e41eeeba191d0"
  },
  "tests/adam_step_word_f64_public16_v1/evidence/complete-actual-reference-v1/parts/part-0022.b64": {
    "bytes": 60001,
    "sha256": "ea652bfbd09a0b9fe1c2546c3a1153279351b0c6e4c46577c59f75074b1e111b"
  },
  "tests/adam_step_word_f64_public16_v1/evidence/complete-actual-reference-v1/parts/part-0023.b64": {
    "bytes": 60001,
    "sha256": "7a9a9923bd12c9352e8bf08504f72dedc02306b9656a912f0bfae7de63ba276a"
  },
  "tests/adam_step_word_f64_public16_v1/evidence/complete-actual-reference-v1/parts/part-0024.b64": {
    "bytes": 60001,
    "sha256": "3c0d5e52c73484f63c1af0c254ea549d9d18858fed7dabab252395fec0fb85b7"
  },
  "tests/adam_step_word_f64_public16_v1/evidence/complete-actual-reference-v1/parts/part-0025.b64": {
    "bytes": 60001,
    "sha256": "ad92048f452b0a238c82cfd42af19e2e3b59e33ae8fec2c3ce148750e66564e2"
  },
  "tests/adam_step_word_f64_public16_v1/evidence/complete-actual-reference-v1/parts/part-0026.b64": {
    "bytes": 60001,
    "sha256": "b21671740491be9cea1086e078119774fc703f2c063938e91d79276012c18796"
  },
  "tests/adam_step_word_f64_public16_v1/evidence/complete-actual-reference-v1/parts/part-0027.b64": {
    "bytes": 60001,
    "sha256": "5e61ad34d04bcbdcbcc2d6b34dae4c8219e2518a1d33f418fdcaad4af24aaad3"
  },
  "tests/adam_step_word_f64_public16_v1/evidence/complete-actual-reference-v1/parts/part-0028.b64": {
    "bytes": 60001,
    "sha256": "a2cfae608d6bf44ef88061599eb2965ccfa11766161c096f6a93246e3e346a70"
  },
  "tests/adam_step_word_f64_public16_v1/evidence/complete-actual-reference-v1/parts/part-0029.b64": {
    "bytes": 60001,
    "sha256": "3af21b30e6ae7d215ba7bef852ecef3baf083eba282a67cf1e4d6d66c4f305dd"
  },
  "tests/adam_step_word_f64_public16_v1/evidence/complete-actual-reference-v1/parts/part-0030.b64": {
    "bytes": 60001,
    "sha256": "abb8399963a1452fce5a676a58c65ca4f6bc455b64e3cfa0ea551c36e6a5ae0c"
  },
  "tests/adam_step_word_f64_public16_v1/evidence/complete-actual-reference-v1/parts/part-0031.b64": {
    "bytes": 60001,
    "sha256": "63c9a0edb174d1c6a3985d0bc7d7c26c4c7a2f27bf0e0d30899d51ee5468c6e8"
  },
  "tests/adam_step_word_f64_public16_v1/evidence/complete-actual-reference-v1/parts/part-0032.b64": {
    "bytes": 60001,
    "sha256": "9bd74aa5b2a4961ccd6eec4f153c5e472d585838ec59105f523a945c4d87da92"
  },
  "tests/adam_step_word_f64_public16_v1/evidence/complete-actual-reference-v1/parts/part-0033.b64": {
    "bytes": 60001,
    "sha256": "9b73e1a731c51363d4602558f7908bfab01f826d97b9fb573d1dae8736012e20"
  },
  "tests/adam_step_word_f64_public16_v1/evidence/complete-actual-reference-v1/parts/part-0034.b64": {
    "bytes": 60001,
    "sha256": "97f3c94d19049a774d5970815ef6b66d77f96b9db710b73d94be91d5f82a91f8"
  },
  "tests/adam_step_word_f64_public16_v1/evidence/complete-actual-reference-v1/parts/part-0035.b64": {
    "bytes": 60001,
    "sha256": "1a2449c5845bd8c557a6567a70361f145ee47ad19c7dfddb6e4f459aa909289b"
  },
  "tests/adam_step_word_f64_public16_v1/evidence/complete-actual-reference-v1/parts/part-0036.b64": {
    "bytes": 60001,
    "sha256": "5c002b0be1afdad0929270181ee7ad92240372132fd8088dd631b7a3b28a2ce9"
  },
  "tests/adam_step_word_f64_public16_v1/evidence/complete-actual-reference-v1/parts/part-0037.b64": {
    "bytes": 60001,
    "sha256": "224a81d7e2890a3753ac52d0d5adb44a5ea47ed5a140caa4004030afd8e804bf"
  },
  "tests/adam_step_word_f64_public16_v1/evidence/complete-actual-reference-v1/parts/part-0038.b64": {
    "bytes": 60001,
    "sha256": "5a33090c380bfe24b8b66730b86dc05fa0ebd661e2fc8fae8c27cc0d70455642"
  },
  "tests/adam_step_word_f64_public16_v1/evidence/complete-actual-reference-v1/parts/part-0039.b64": {
    "bytes": 60001,
    "sha256": "2e4baaf3a9ccd7f89ba1f4979fdfecdde2de17c78d5fe79f54bbffb1bfe89167"
  },
  "tests/adam_step_word_f64_public16_v1/evidence/complete-actual-reference-v1/parts/part-0040.b64": {
    "bytes": 60001,
    "sha256": "89e079fc1930c922372ce97deaf72d3a2b6c99b7fd652af43baecd1ea2deff8f"
  },
  "tests/adam_step_word_f64_public16_v1/evidence/complete-actual-reference-v1/parts/part-0041.b64": {
    "bytes": 60001,
    "sha256": "22ae206f459bebb85950b6040f3e48dd0cc560dbfa2fc0fb1d9c4032aecb74f3"
  },
  "tests/adam_step_word_f64_public16_v1/evidence/complete-actual-reference-v1/parts/part-0042.b64": {
    "bytes": 60001,
    "sha256": "6443fb6925733133a1baaad751f3733f3f94ac49507e1f66b7becbd9bc5cc35d"
  },
  "tests/adam_step_word_f64_public16_v1/evidence/complete-actual-reference-v1/parts/part-0043.b64": {
    "bytes": 60001,
    "sha256": "54fba029090c132ba27dfed811f4ecde54402d13698afcb87e6f8ad92b243b59"
  },
  "tests/adam_step_word_f64_public16_v1/evidence/complete-actual-reference-v1/parts/part-0044.b64": {
    "bytes": 60001,
    "sha256": "b8505dfc6a58ed2f965c920610aaf7f9d295bb73481446dc2d73111819c2b932"
  },
  "tests/adam_step_word_f64_public16_v1/evidence/complete-actual-reference-v1/parts/part-0045.b64": {
    "bytes": 6801,
    "sha256": "1ec4ca7392e535ce55c02aa660811afabb2b4562cb2647e12050c59c0488c60a"
  }
}
for name, pin in pins.items():
    path = root.joinpath(*name.split('/'))
    assert path.resolve(strict=True) == path and path.is_file() and not path.is_symlink(), name
    raw = path.read_bytes()
    assert {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()} == pin, name
    if name.endswith('.py'):
        ast.parse(raw, filename=name)
        compile(raw, name, 'exec', dont_inherit=True, optimize=0)
assert len(pins) == 135
print(json.dumps({'status':'PASS_COMPLETE_FIXED_ORIGINAL_STEP16X2_SOURCE_PINS','files':len(pins),'archive_restored':False,'Torch_executed':False},sort_keys=True))
PY
python3.12 -I -S -B - <<'PY'
import ast, hashlib, json
from pathlib import Path
pins = {
  "tools/current_runtime/main3908_dptr_inline_application_gate_v1/archive_windows.py": {
    "bytes": 34257,
    "sha256": "bde4f6bc379f8ef6a1d4c52f516becff98968ae025d69d60db040b3868694b21"
  },
  "tools/current_runtime/main3908_dptr_inline_application_gate_v1/source_check.py": {
    "bytes": 10346,
    "sha256": "3176cd7a11d22c15df1bda66f02d967c6d971d820577aa628b843df7eadafade"
  },
  "tools/current_runtime/main3908_dptr_inline_application_gate_v1/archive-derivation.json": {
    "bytes": 80417,
    "sha256": "2b6b457569395348484889f80d6482152bf1c2f1950846f960cce715dc871235"
  },
  "tools/current_runtime/main3908_dptr_inline_application_gate_v1/README.md": {
    "bytes": 2355,
    "sha256": "9538bf382f716a9beb56eea4bc45708c3bfc07ecfed00a7b729af36cdb030089"
  },
  "tools/current_runtime/main3908_dptr_inline_application_gate_v1/contract.json": {
    "bytes": 36525,
    "sha256": "c8222a023f7b6d838bcfe851c345d20636cc343589fd5f7d03946871691df29c"
  }
}
for name, pin in pins.items():
    path = Path(name).absolute()
    assert path.resolve(strict=True) == path and path.is_file() and not path.is_symlink(), name
    raw = path.read_bytes()
    assert {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()} == pin, name
    if name.endswith('.py'):
        ast.parse(raw, filename=name)
        compile(raw, name, 'exec', dont_inherit=True, optimize=0)
    assert path.read_bytes() == raw, name
assert len(pins) == 5
print(json.dumps({'status': 'PASS_COMPLETE_MAIN3908_ORIGINAL48_WINDOW_SOURCE_PINS', 'files': len(pins), 'native_executed': False}, sort_keys=True))
PY
python3.12 -I -S -B tools/current_runtime/main3908_dptr_inline_application_gate_v1/source_check.py --output "$RUNNER_TEMP/hia-main3908-dptr-inline/application-workflow-source" --contract-sha256 c8222a023f7b6d838bcfe851c345d20636cc343589fd5f7d03946871691df29c
