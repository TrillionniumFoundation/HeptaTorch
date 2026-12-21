set -euo pipefail
python3.12 -I -S -B - <<'PY'
import hashlib,json,os,stat
from pathlib import Path
root=Path(os.environ["GITHUB_WORKSPACE"])/"current35"
pins = {
  ".github/workflows/hia-main3884-call-forwarders-native.yml": {
    "bytes": 123970,
    "sha256": "d826965d159d4bd882226579c44f3e14bcbf8a36db0a6bf99aa4112d8847fa9a"
  },
  ".github/workflows/hia-main3908-original35-source-preflight.yml": {
    "bytes": 5679,
    "sha256": "2b4d67a93f5d906b1083f73d61b83a9b2b122406b195c7cbef3e9e2a87e32bd6"
  },
  "compatibility/pytorch-official-wheel-members.json": {
    "bytes": 2227036,
    "sha256": "0e5377c5bd2767e35bfbcb81346dbc522ad9864e0d2d68b6a3705e0befd042f0"
  },
  "compatibility/pytorch-oracle-lock.json": {
    "bytes": 5018,
    "sha256": "ca2e54ce65083bbe0ab3d47b6878971271765ab35a9dd70725fa345fceed3944"
  },
  "compatibility/pytorch-reference-requirements.txt": {
    "bytes": 447,
    "sha256": "cd49cdce73d64b096d08b346f171d13c29fd1c40b40e3845383b05c9ac4a0b89"
  },
  "compatibility/upstream-lock.json": {
    "bytes": 2743,
    "sha256": "d204c5a8268a0d0f0a1dd162b5e0ab184beee83310bcad643b084deb691f3f49"
  },
  "reports/main3908_generator_probe64_v1/actual-50569940649-v1/independent-source-semantics-v1/complete-result.json": {
    "bytes": 563510,
    "sha256": "a9a2c66cc0d8a0c6ccd861b8abd84afa858fac7fab7259ec4fd228b2e148ef20"
  },
  "reports/main3908_generator_probe64_v1/actual-50569940649-v1/independent-source-semantics-v1/root-admission.json": {
    "bytes": 24829,
    "sha256": "7d9c75b0fcc67a451771683f5a53c1638768c52f1c2a803b15c7d395fd675c79"
  },
  "reports/main3908_generator_probe64_v1/actual-50569940649-v1/original/artifacts.json": {
    "bytes": 799,
    "sha256": "16c2f8c798ee786d153cc8abd48d55cadaef4171b38bffa6310a855f6e028905"
  },
  "reports/main3908_generator_probe64_v1/actual-50569940649-v1/original/job.log": {
    "bytes": 1399931,
    "sha256": "5524c6b5030a55390d3b4faff019ae2569a471498b14c58c4cca3dff3a53b0bc"
  },
  "reports/main3908_generator_probe64_v1/actual-50569940649-v1/original/jobs.json": {
    "bytes": 3123,
    "sha256": "8f6eb32715455fa46ef9afff38e5c9d19a4dbddb915cd1befc468e4f3acf1d61"
  },
  "reports/main3908_generator_probe64_v1/actual-50569940649-v1/original/run.json": {
    "bytes": 14070,
    "sha256": "aa9d076fdafbdbf9e4550046325d7cc4638e84eb53d2628252bcbc101695efe9"
  },
  "reports/main3908_generator_probe64_v1/actual-50569940649-v1/reports/composition.json": {
    "bytes": 86444,
    "sha256": "28c84b797f9e0df5da06a4147c44754694fcb8635aca7751a6a1e6f310177ed4"
  },
  "reports/main3908_generator_probe64_v1/actual-50569940649-v1/reports/controls.json": {
    "bytes": 1598,
    "sha256": "5cc7fdaec6f4cfb6833f739bef97ddbb38abb87ebedbdb816474d97ae4092d0c"
  },
  "reports/main3908_generator_probe64_v1/actual-50569940649-v1/reports/input-custody-after.json": {
    "bytes": 48552,
    "sha256": "c999ca275ddd79a88d67d9031d5004158bb90d41a4780fb2884c82248f27dd41"
  },
  "reports/main3908_generator_probe64_v1/actual-50569940649-v1/reports/input-custody-before.json": {
    "bytes": 48638,
    "sha256": "4a4387499499f27bcfebece698c35bad69f8dc74e28cfdee98153840a2bf5af2"
  },
  "reports/main3908_generator_probe64_v1/actual-50569940649-v1/reports/restoration.json": {
    "bytes": 76257,
    "sha256": "ea70b31895ade5b0b8b6d7ca9415379128bfd0a1977c25a4a4981eda4ca0aec3"
  },
  "reports/main3908_generator_probe64_v1/actual-50569940649-v1/reports/result.json": {
    "bytes": 3470,
    "sha256": "3b4831103e0c994c4c8da88217ce503f7d9a6dcfd9ef4d94d2427676c6012f0d"
  },
  "reports/main3908_generator_probe64_v1/actual-50569940649-v1/reports/source-check.json": {
    "bytes": 7756,
    "sha256": "170be30e3237ace277c52a0fb530efe57145d157be9b184a74a3c7f9f19ed27d"
  },
  "reports/main3908_generator_probe64_v1/actual-50569940649-v1/reports/syntax.json": {
    "bytes": 995,
    "sha256": "6961a5750049fc463140e11725c8ecd5933392330d77cf866d22efcd81b8dc0e"
  },
  "reports/main3908_generator_probe64_v1/actual-50569940649-v1/reports/workflow-context.json": {
    "bytes": 786,
    "sha256": "9a737e27484f43be4cd7411875d0dce526116d092cf58791bcfbc0f81b89a304"
  },
  "reports/main3908_original35_execution_v1/generator64-source-input-v1/storage-parts/original-source.part-000.json": {
    "bytes": 900000,
    "sha256": "46a6ef706a8e0cc199dcbb8eb6ea4a1f74074a8b6d203f2b7211858e4b5f15c5"
  },
  "reports/main3908_original35_execution_v1/generator64-source-input-v1/storage-parts/original-source.part-001.json": {
    "bytes": 900000,
    "sha256": "e52a0f9def6cf4a15b42326245e0dfe3603e292fd1dda514d8bbdbd97c20ba94"
  },
  "reports/main3908_original35_execution_v1/generator64-source-input-v1/storage-parts/original-source.part-002.json": {
    "bytes": 900000,
    "sha256": "05cde20297f452a4811f0348b82d497bf2c50e107118079bdbcf9cb8914da5a4"
  },
  "reports/main3908_original35_execution_v1/generator64-source-input-v1/storage-parts/original-source.part-003.json": {
    "bytes": 900000,
    "sha256": "bcb3627f04f28436add593df6be1a6b6d947056ede3c4584aad014bae2b1ad32"
  },
  "reports/main3908_original35_execution_v1/generator64-source-input-v1/storage-parts/original-source.part-004.json": {
    "bytes": 900000,
    "sha256": "446139ddddd68738f40da85ec3b85a3668aef232b24ebefeefeb84a3c3f044d6"
  },
  "reports/main3908_original35_execution_v1/generator64-source-input-v1/storage-parts/original-source.part-005.json": {
    "bytes": 900000,
    "sha256": "833224d52c1687615dfb4c70f6420913d3183eb4ecb1295840c5157110069dab"
  },
  "reports/main3908_original35_execution_v1/generator64-source-input-v1/storage-parts/original-source.part-006.json": {
    "bytes": 900000,
    "sha256": "493c198429b24094014cdc07d252e3226ad687e50e9e2a9cd06cf4c49ee81729"
  },
  "reports/main3908_original35_execution_v1/generator64-source-input-v1/storage-parts/original-source.part-007.json": {
    "bytes": 753416,
    "sha256": "aaf7b301bd32b18fb94195c155319b52f3f8083be7e7b9917637e476ac6ed58e"
  },
  "reports/main3908_original35_execution_v1/generator64-source-input-v1/storage-parts/qualification-plan.part-000.json": {
    "bytes": 900000,
    "sha256": "718a94d4999c577d09dfd04d4a2b669967ba212e41c2c4a085b738598cf4b50b"
  },
  "reports/main3908_original35_execution_v1/generator64-source-input-v1/storage-parts/qualification-plan.part-001.json": {
    "bytes": 900000,
    "sha256": "ff60cd8940bdae9e52e4f45b79d129b854c936dbab18f89cba1c5761f3dfb814"
  },
  "reports/main3908_original35_execution_v1/generator64-source-input-v1/storage-parts/qualification-plan.part-002.json": {
    "bytes": 900000,
    "sha256": "c3a4cd01a9949fb176266a9e1e8f1ce03f616f7e70bc94dc606796dcb6e30d45"
  },
  "reports/main3908_original35_execution_v1/generator64-source-input-v1/storage-parts/qualification-plan.part-003.json": {
    "bytes": 900000,
    "sha256": "cf87a379d1f4b08c49558f0efa4ea9611c15023bc2134bd21a1f7cbf87ed1c86"
  },
  "reports/main3908_original35_execution_v1/generator64-source-input-v1/storage-parts/qualification-plan.part-004.json": {
    "bytes": 900000,
    "sha256": "97e0587fe7e6e52a614badc92242b846b3203c71a858456ad23de6e45560f646"
  },
  "reports/main3908_original35_execution_v1/generator64-source-input-v1/storage-parts/qualification-plan.part-005.json": {
    "bytes": 900000,
    "sha256": "4cbbd0a27b1f9c343fbd49e5e0ad4d36691d4defcad30949509700a2e0e96903"
  },
  "reports/main3908_original35_execution_v1/generator64-source-input-v1/storage-parts/qualification-plan.part-006.json": {
    "bytes": 900000,
    "sha256": "f7a102857f80d79bd0d5f6aec1b49c294c9f2b096eb5015c940d3de1712c9a10"
  },
  "reports/main3908_original35_execution_v1/generator64-source-input-v1/storage-parts/qualification-plan.part-007.json": {
    "bytes": 721340,
    "sha256": "1920786e547369a8bce3d322dfa0359f8d782338b55f5bfdf681f0d88f08ebe2"
  },
  "reports/main3908_original402_actual50580806652_v1/complete-host-source-receipt.json": {
    "bytes": 931736,
    "sha256": "6b95dab7e5bceb13dc0fa4efb1b709c097818a22f8ac49ab004401da11d926a4"
  },
  "reports/main3908_original402_actual50580806652_v1/official/artifacts.json": {
    "bytes": 799,
    "sha256": "ff4bd03adbf6843319d3d81bfb540e07f29978aa8b556eb13c8ca482a246e1f4"
  },
  "reports/main3908_original402_actual50580806652_v1/official/jobs.json": {
    "bytes": 2524,
    "sha256": "ee008a036603c4d100f86931c4f3e26ffd55613f7fe56ab9eaa8f537df2a7467"
  },
  "reports/main3908_original402_actual50580806652_v1/official/run.json": {
    "bytes": 13789,
    "sha256": "e533d3d9ca0791f00369bdbec3388c407ae7a32289aa4a6d3719db5b7a079069"
  },
  "reports/main3908_original402_actual50580806652_v1/official/whole-job.log": {
    "bytes": 592920,
    "sha256": "3efc8ead7bb30c381726e387c71c59c5381538b9ab7e4c6ba7e5541364e6a759"
  },
  "reports/main3908_original402_actual50580806652_v1/original/complete-source-report.json": {
    "bytes": 710810,
    "sha256": "793bb69165343a7b7c7ab538796be83a84ae5602f5906675255bb883c17c4216"
  },
  "reports/main3908_original402_actual50580806652_v1/original/coordinator-contract.json": {
    "bytes": 111707,
    "sha256": "4f1443b0b1c9a9d3c2fe8431f5f1d17d2cbc637e25e8380acf7e9ed87e060c16"
  },
  "tests/bf16_copy/__init__.py": {
    "bytes": 70,
    "sha256": "7cb9113cc9fa7ce6569c7fc1ac7f31a52ea77703aa351cc41a55c266ecfee899"
  },
  "tests/bf16_copy/cases.py": {
    "bytes": 3333,
    "sha256": "bb6c161e31ca33af78a81a13143175a26a8abc229d5140f2e007b9872cc33095"
  },
  "tests/bf16_copy/reference.py": {
    "bytes": 4717,
    "sha256": "849adab42c0fa066f8fa2a9cafe4d83aca7b9c101e91abf65070fa3e4cf5309a"
  },
  "tests/bf16_copy/run.py": {
    "bytes": 14655,
    "sha256": "677f3fc718f9745ca3c6c1e6c17e695233801e84a7ed9f6395709169144d4cb9"
  },
  "tests/common2019_live32_v1/build_bridge.py": {
    "bytes": 3451,
    "sha256": "a333ac9e850f21567e72db38d9f1c1822b1c3f96a90621ebe2ee4b211d7e43e8"
  },
  "tests/common2019_live32_v1/run.py": {
    "bytes": 20098,
    "sha256": "3f04ec22d61f90bb387e6c9bede3e2f9cb49a076b4cdbc7673f1edec76201a42"
  },
  "tests/current_runtime270.py": {
    "bytes": 10447,
    "sha256": "2e54cfb121ca56d641c0feca30ede4992d1fad505f7a4ea5bd399e966a4392d7"
  },
  "tests/current_runtime35.py": {
    "bytes": 8201,
    "sha256": "87f4572e795e688ac18804a9622bfee271a2af3e50e05efd77a5e051a9415b03"
  },
  "tests/current_runtime_admission.py": {
    "bytes": 36247,
    "sha256": "fbf7fb0eef2d0436cce8a0ba01113b8ae5bede307c2c059dbf6ef722c6514b61"
  },
  "tests/current_runtime_asstrided/common.py": {
    "bytes": 17886,
    "sha256": "edc725271b693a18e556710aae42795ddf28222950250e89093de328c55911fa"
  },
  "tests/current_runtime_asstrided/qualify.py": {
    "bytes": 24406,
    "sha256": "0e090798a82bee05d809f7c15b4b24c96a0196bb21aeedc9ba2ce56d137ad13e"
  },
  "tests/current_runtime_asstrided/sources.json": {
    "bytes": 15843,
    "sha256": "28ebdd8182315916c6caa58220f3225fae30050038b2419f674d28ddcad9639b"
  },
  "tests/current_runtime_asstrided/worker.py": {
    "bytes": 10351,
    "sha256": "c81f5eb69cdd98847f10e28280588dec03a369e3fd94ca3a41ad2d2bf4f20bc0"
  },
  "tests/current_runtime_cat4/cases.json": {
    "bytes": 2810,
    "sha256": "f8f635548b1e9fd421c9b1af44dc57d82b33f8d3e8a476c19fa906ee4b095d5e"
  },
  "tests/current_runtime_cat4/packet.py": {
    "bytes": 11974,
    "sha256": "874c40452fdfe9b1827ef3352b79b0d49f4842b7ee608aa2290582509e2a3e36"
  },
  "tests/current_runtime_cat4/qualify.py": {
    "bytes": 25264,
    "sha256": "2d72ca5c8b8e92684e27b30505f32c9e8294ae27554311a68ae1eee6a31f4576"
  },
  "tests/current_runtime_cat4/run.py": {
    "bytes": 11060,
    "sha256": "97fc3c409bb64228c8202b6f4a4d840d2467c5b70b268a898a741d1aed5a54fc"
  },
  "tests/current_runtime_cat4/transport.py": {
    "bytes": 7023,
    "sha256": "1619952a094057ebd4b837b03e65c287b90bd0283b44482d32585f2bdfbaed0f"
  },
  "tests/current_runtime_f64_arithmetic_fe_owner.py": {
    "bytes": 10115,
    "sha256": "e8dca3371ac3e9a841e0ca3fcea2f096c4f1e9a101828844adcedb2c51954937"
  },
  "tests/current_runtime_f64_arithmetic_successor.py": {
    "bytes": 32706,
    "sha256": "6d9a7b5390992bbaaf2e11c09e874eec1b0b431062cd1ab35cd456298dec6af3"
  },
  "tests/current_runtime_f64_fixtures.py": {
    "bytes": 45079,
    "sha256": "16fc0df715400049a09cd38a00122d1f0eeb40c2a0fa5b74467dc281100d61b9"
  },
  "tests/current_runtime_f64_neg_successor.py": {
    "bytes": 11208,
    "sha256": "e5fec5f377bf36446b7480b9f58e82babedbf529c65d67a926960e8388f651da"
  },
  "tests/current_runtime_f64_readback.py": {
    "bytes": 43167,
    "sha256": "09473544f15e48e93c9dfcce5af0fb1edc3280dc868ad826b3c4a295ab5533e5"
  },
  "tests/current_runtime_fixtures.py": {
    "bytes": 11914,
    "sha256": "a8c00f1958bf9166d1e36c012bec95b29333a6cd434a19b2296c5ce4434c175b"
  },
  "tests/current_runtime_generator131.py": {
    "bytes": 30280,
    "sha256": "aa62ed395d9b7744f9779e859d9f930f28d7072bc841f4de9c880fd62dfadec8"
  },
  "tests/current_runtime_generator_binding.json": {
    "bytes": 281116,
    "sha256": "b4422af9ec3512eb3eb1676345e35515d4ff94dbb79e202d370b0a0a12a7c83d"
  },
  "tests/current_runtime_generator_binding.py": {
    "bytes": 18365,
    "sha256": "ca188c5c0a81ab086b658a4e2b86d15be38e8a89d41e81d940453f9ee994cece"
  },
  "tests/current_runtime_generator_fixtures.py": {
    "bytes": 20626,
    "sha256": "eb282d3d61386201d84f6264be31a47a1a73ab4842cf837ad964499a6e89868a"
  },
  "tests/current_runtime_half_addsub_successor.py": {
    "bytes": 51554,
    "sha256": "153badd8fba008f88fd87ebbf71388b90504fd5dedeb8a78c86f9a5e18298528"
  },
  "tests/current_runtime_half_div_controls.py": {
    "bytes": 3750,
    "sha256": "b430bcb961781757c84cb5df3adba4c720de1294688a280cb4ad87bf8fae51d8"
  },
  "tests/current_runtime_half_div_successor.py": {
    "bytes": 17844,
    "sha256": "f31377a5aa6450e29bb7220c1af2e0bc1fa8a5405efe04b81c48e56cf7b3aeb8"
  },
  "tests/current_runtime_half_fe_owner.py": {
    "bytes": 10158,
    "sha256": "6723a7991039ae474409dbb7e482e2490af9a4d9e71117d7e5eff776fd7ed54c"
  },
  "tests/current_runtime_half_fixtures.py": {
    "bytes": 15960,
    "sha256": "4e8565e6aff2ce72ec3317b94317b078ced74a9f4952a1406c04e2032c852ac4"
  },
  "tests/current_runtime_half_mul_successor.py": {
    "bytes": 15752,
    "sha256": "47557e7730d00c374864d2e2948a511e86b47ae653034adaa0f776445fc556ad"
  },
  "tests/current_runtime_half_neg_successor.py": {
    "bytes": 13751,
    "sha256": "1d5a464ad7ff3ac56656cd361de2024ca77db3ead2e9da6687a043039a3a5b41"
  },
  "tests/current_runtime_half_readback.py": {
    "bytes": 50064,
    "sha256": "c5ce33f1f5a6a4673cf82db86579ec067224631917db3bc63b83fe39c889c80b"
  },
  "tests/current_runtime_half_refusals12.py": {
    "bytes": 18784,
    "sha256": "6461ea5959a864741c73eb35164a59d55418bcbd3fa9aafac5a8cdbfc6082f4f"
  },
  "tests/current_runtime_historical/profile.py": {
    "bytes": 17288,
    "sha256": "8ad021bcc8380818f0c8c9c2a177c665aba76a5aabdb85f1b3d3826555df750e"
  },
  "tests/current_runtime_historical/run.py": {
    "bytes": 20830,
    "sha256": "36c1309130b4cd0b4529880d68ffc21cbdab6ff27a739edc040169337c41406d"
  },
  "tests/current_runtime_legacy/identity-proof.json": {
    "bytes": 19680,
    "sha256": "cea99a513d9e85378eef24d6f6e3de163e95027dba402b911ea786ab8148cc38"
  },
  "tests/current_runtime_legacy/run.py": {
    "bytes": 14963,
    "sha256": "e4f3c6118ce66bcec7489533a876652075674bca86ecb05cb4183b0a1780cb42"
  },
  "tests/current_runtime_legacy/sum32.py": {
    "bytes": 22296,
    "sha256": "7cec93c961401e5013ea4e2b1b2cf227ba18a91bf5ae06d4fd75e15520ecabca"
  },
  "tests/current_runtime_live32.py": {
    "bytes": 18275,
    "sha256": "4439a7b32254d01609b2d0b1639c1416349df8d0acbac5bbe2d21bb36fba3cfe"
  },
  "tests/current_runtime_live32_readback.py": {
    "bytes": 13106,
    "sha256": "5167d530c3cdc69b2a49401801dd85f959fc4ebebf32c4cb156bd345f7064a0b"
  },
  "tests/current_runtime_metadata10/common.py": {
    "bytes": 12102,
    "sha256": "0684b2cd764ea61de02079d1cdc7be65d9ac3ba1ecbf8e81eef4d1e098156d6b"
  },
  "tests/current_runtime_metadata10/frozen/native_v2.py": {
    "bytes": 13483,
    "sha256": "8d001a8d44c353e186204146c9e5e030a23e0b1959f5a0e045a61a0cb021bef6"
  },
  "tests/current_runtime_metadata10/qualify.py": {
    "bytes": 18286,
    "sha256": "a37ec19494d624e36f01014eb9761dff200da99e15bbb2e79a70b0c5ba7ee5c9"
  },
  "tests/current_runtime_metadata10/readback.py": {
    "bytes": 16418,
    "sha256": "e6204f409cb153a64f165aa150bc3c2f0c225e6eb05dc9715e4e1a53ec8a2b59"
  },
  "tests/current_runtime_metadata10/source.json": {
    "bytes": 3217,
    "sha256": "e1019b0629106cbd7b439967536f0a7b5768ed921ce3503d722371793a92eb18"
  },
  "tests/current_runtime_metadata10/worker.py": {
    "bytes": 16471,
    "sha256": "3ae9a9e0dc9a603d1cabf20af40bc9b662867a8024b6a9b010f5cc4baecbf858"
  },
  "tests/current_runtime_original35/binding.py": {
    "bytes": 2773,
    "sha256": "29d25567c08e309c25d96d56f4476e3842ceda164c9647eb5c9397a04fad181a"
  },
  "tests/current_runtime_original35/constructor_transition.py": {
    "bytes": 4656,
    "sha256": "08ce9c057886ff43329e227a08c948d202661f38379ead700713c0e86e7733e3"
  },
  "tests/current_runtime_original35/observer.py": {
    "bytes": 12917,
    "sha256": "b45d14f848daf65fce29c662bd5d26bda75d1c9ef1af2eade877c73d88508509"
  },
  "tests/current_runtime_original35/worker.py": {
    "bytes": 12760,
    "sha256": "a38d8242111f89029d2bf84292860576f297a8153a14626dedb80f2fd1fb9518"
  },
  "tests/current_runtime_process.py": {
    "bytes": 9586,
    "sha256": "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
  },
  "tests/current_runtime_public_f64_logical192.py": {
    "bytes": 18477,
    "sha256": "cc2c2c98aed713a14fd3c0a1b907d94a996475a2ccec49a5bba849f6262e88d6"
  },
  "tests/current_runtime_resources/adapter.py": {
    "bytes": 25820,
    "sha256": "06427079f198f07bfc9980577d860d32db099e17eb56c871e6b87b8f91298a9c"
  },
  "tests/current_runtime_resources/qualify.py": {
    "bytes": 18722,
    "sha256": "37ed1e12fefd7b6503d871be848f4166e5b5b9e6cf89c33063045f7e115e27e1"
  },
  "tests/current_runtime_resources/sources.json": {
    "bytes": 42049,
    "sha256": "863e4cc4a101d6280c8cfc69090e1097bcd6e0df7f9c8508a3c74a39d2e0b96a"
  },
  "tests/current_runtime_torch.py": {
    "bytes": 5155,
    "sha256": "570b5c300bc9967e9f7d92e934008b85bdb8b3e6e58818d67ec6a549e82598ca"
  },
  "tests/current_runtime_typed_relu_controls.py": {
    "bytes": 13847,
    "sha256": "b0cdca3b07c72023388622bb7499bfc487333c91c1eabf97a53c2b214d1d92e6"
  },
  "tests/f64_view/__init__.py": {
    "bytes": 79,
    "sha256": "d072068cd69ec3f10c1848c60f91623c9a4b3736973fb00425f5013502e7e2fb"
  },
  "tests/f64_view/cases.py": {
    "bytes": 10856,
    "sha256": "f8086cc7db4d6bff4ea2ba5a487523d3fc76ae6f7bf6c51aa007d03160e2dfb2"
  },
  "tests/f64_view/evidence.py": {
    "bytes": 17632,
    "sha256": "01dfce8c8b580241fb84ab2df62fa0d69343990ac4e93bde4dd29d5dd3104415"
  },
  "tests/f64_view/family_cases.py": {
    "bytes": 6891,
    "sha256": "2ea34c8d2d5dea2f601113b970c284b9677752290783e88f7e2513c9283cca16"
  },
  "tests/f64_view/family_evidence.py": {
    "bytes": 19482,
    "sha256": "64e90c11c6453a17b82e23eeb5625ac9d4f38d3dbc0b01bd3d0da80bca2e50c1"
  },
  "tests/f64_view/family_native.py": {
    "bytes": 23829,
    "sha256": "86fd92529baac34577976829f99089f3ffa9096c97997979f6f83ca2c30314e0"
  },
  "tests/f64_view/family_reference.py": {
    "bytes": 16949,
    "sha256": "fd4c377f966beb2194c9a105f3943fd80b0c1ac7f09f499e6979fad0666e9af4"
  },
  "tests/f64_view/legacy_binding.py": {
    "bytes": 4374,
    "sha256": "6297b1ce89cad1ac37601cd2c15a3c12b0251b5b1e1e5ed946711a2b898c64db"
  },
  "tests/f64_view/legacy_integration.py": {
    "bytes": 17348,
    "sha256": "8afa57a73ae95a99d7e1ee59e7f181d63a36ec4746b810d4f8a02ed45cde9373"
  },
  "tests/f64_view/legacy_successors.py": {
    "bytes": 34532,
    "sha256": "d07fcfcc0429161ea876a28259f6acc02a8cf2a7c1b8f2113f16a240a39b7dc0"
  },
  "tests/f64_view/native.py": {
    "bytes": 27876,
    "sha256": "8c2c49b9c12369e4cddfce12feb7ec9a0525208c9a9421174e0be831572ee0cb"
  },
  "tests/f64_view/qualify.py": {
    "bytes": 2202,
    "sha256": "d1d100abb82085ea2c2cacc788fc4a7f92c574c5f91b9f035aafaa49b7d68e30"
  },
  "tests/f64_view/reference.py": {
    "bytes": 17344,
    "sha256": "e956be929dba86755cd386fec67ec6456df06507079211630386fe7a237c53a7"
  },
  "tests/f64_view/run.py": {
    "bytes": 15265,
    "sha256": "663758824eecdc0ce6a1013cd723b61f5600db7020ab64fbbe99c5563e7a6217"
  },
  "tests/forward_nograd/__init__.py": {
    "bytes": 0,
    "sha256": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
  },
  "tests/forward_nograd/cases.py": {
    "bytes": 6421,
    "sha256": "e97359274f9385e0e76879762d7c9c099055d90eb34655d4da77c0922e777066"
  },
  "tests/forward_nograd/native.py": {
    "bytes": 12126,
    "sha256": "11b652b683feef6b6404f41fc1c1247790b2d6ca380dc76f2d812dddec8c895e"
  },
  "tests/forward_nograd/reference.py": {
    "bytes": 10545,
    "sha256": "fcc870bfc6267afe25d46bfcbd4db6aa1b9684e675e53e7a3807a86274b723ab"
  },
  "tests/forward_nograd/run.py": {
    "bytes": 23386,
    "sha256": "9b3966e323ac14ef9941d7005745c2b6ef9d4ff2fe70674060c6bc79689bf8e0"
  },
  "tests/half_addsub/__init__.py": {
    "bytes": 72,
    "sha256": "e10a4e35dcc20aa0abdcb8dc5cf71a456c01e793ff7f911b3bef3fd5a63fba4d"
  },
  "tests/half_addsub/cases.py": {
    "bytes": 9244,
    "sha256": "81baae1aba19585dadded41f4724ad22ff26bf776bce436ebc74a7c285b1742b"
  },
  "tests/half_addsub/reference.py": {
    "bytes": 6676,
    "sha256": "32e026c2447610afd1f5128d827c02f8f47ae85c3bad596c9f8969224bddfdf9"
  },
  "tests/half_addsub/run.py": {
    "bytes": 33246,
    "sha256": "eeb053e4f9e3d9526693ecb80149b370000fc5ecd43ee808e5fbf2b916e9ce75"
  },
  "tests/half_div/__init__.py": {
    "bytes": 0,
    "sha256": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
  },
  "tests/half_div/cases.py": {
    "bytes": 8810,
    "sha256": "a07e1d8c3550fddcb248bca6e3692ffaa68d7be34ac1c9cee20f7eaff71ef0f8"
  },
  "tests/half_div/reference.py": {
    "bytes": 6390,
    "sha256": "d662b6146d7e4b5191a1130d3c567ec4ade0114ec2655f72864564e2f7e4eb66"
  },
  "tests/half_div/run.py": {
    "bytes": 24153,
    "sha256": "0af272b169d22aeab9e3faf7d8b69a130b339d3b3b4dd5ea36140e30c7397454"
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
  "tests/half_logical/run.py": {
    "bytes": 9964,
    "sha256": "f358bc08f4d35ad48c16ebd024f2341fb4bde8a8f58cab2746635912a0fc7199"
  },
  "tests/half_mul/__init__.py": {
    "bytes": 61,
    "sha256": "81379faa2e5c2e58e1a16125fb06f0cb489292c6113f67065fad1ecd8c8744c6"
  },
  "tests/half_mul/cases.py": {
    "bytes": 5071,
    "sha256": "79a9aed4d13720fde5a811121375c0ef8056a7a409a2352ea68c4a7af35a3c6a"
  },
  "tests/half_mul/legacy_controls.py": {
    "bytes": 2108,
    "sha256": "4fd1aba5f2340d8e96b43ef60b8d67d385c65113e701270018795c76241d5ddf"
  },
  "tests/half_mul/reference.py": {
    "bytes": 5691,
    "sha256": "33fb836f2a1b556a3a4575f0f99d2e416b2c2ed1fdc525e9b7468001c766765b"
  },
  "tests/half_mul/run.py": {
    "bytes": 26457,
    "sha256": "57ddd2bb858ff062e6a35633ec265a44f72a03de64f091beccdf078c35d146df"
  },
  "tests/half_neg/__init__.py": {
    "bytes": 77,
    "sha256": "f02584b81106f7440ca54bf8f59beb9a3e05feb8c1123964325d5e946b839163"
  },
  "tests/half_neg/cases.py": {
    "bytes": 4044,
    "sha256": "643da7cd50f0b9364444bac11a091b99b1fd6670b91979dca40e3227ee07cd69"
  },
  "tests/half_neg/reference.py": {
    "bytes": 5550,
    "sha256": "b6f7ee4cd1ec107800abb650ce0aabbd63fd7edbbbb642a2290c5ae4d178a2bf"
  },
  "tests/half_neg/run.py": {
    "bytes": 23496,
    "sha256": "f36fe06d82b539d5f4d3324a91ce2d0d9ab6a9d2033892e274d8c1377c53bec2"
  },
  "tests/indexed_f32/__init__.py": {
    "bytes": 76,
    "sha256": "4f0decb788ca2416d9ade7ef53ea8e7ad1d197e7dc948aa440eb41213de52c22"
  },
  "tests/indexed_f32/cases.py": {
    "bytes": 5241,
    "sha256": "33df926d14fc236168aca8df417089661cdb1ee387478a18882351e3076634a3"
  },
  "tests/indexed_f32/native.py": {
    "bytes": 10195,
    "sha256": "fb9f14b99866ff58ec89a1424b612b7745c44e0fc61871ea689cbf5c1e5acc50"
  },
  "tests/indexed_f32/reference.py": {
    "bytes": 9566,
    "sha256": "8f670fe2358d20430007b60c78a4263bec51039524a06ef28dd187dc0f60df7a"
  },
  "tests/indexed_f32/run.py": {
    "bytes": 22945,
    "sha256": "cbb61de9f5fc53fb2e6afc868ca56afc0c64f6477f00419de04afa9cde9c44ea"
  },
  "tests/join_forward/__init__.py": {
    "bytes": 0,
    "sha256": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
  },
  "tests/join_forward/cases.py": {
    "bytes": 5323,
    "sha256": "78cd5094c222d57ea8cfc18c586e2a014971fa91361e836c3e2c3886b0e4b48c"
  },
  "tests/join_forward/native.py": {
    "bytes": 10592,
    "sha256": "f0442044534de231a44ef44bc7d1916c0a93dbb095f83e01a471694af744f0bc"
  },
  "tests/join_forward/reference.py": {
    "bytes": 10212,
    "sha256": "47061f24c5ee7b8094af549079d8e5f441de4033105500e078231ea8f484b88b"
  },
  "tests/join_forward/run.py": {
    "bytes": 23681,
    "sha256": "c48838b991479a4df7049829a86c753169e22a2a9590c2a90eaf3066306a04da"
  },
  "tests/logical_reductions/cases.py": {
    "bytes": 5689,
    "sha256": "347bb0d518fc34d589a6018a49729a18f62ce0b29cc2cc028952da38c64b57a5"
  },
  "tests/logical_reductions/native.py": {
    "bytes": 17642,
    "sha256": "f6d5d2a3112df5193c3df4e3f78ce734ad69f6340068d8ecc63c48ec23575355"
  },
  "tests/logical_reductions/qualify.py": {
    "bytes": 11161,
    "sha256": "e1d713f00f5a71920ee94b0fd617a8cb91209fa342849c1ac4ea8a96d4e4a25c"
  },
  "tests/logical_reductions/reference.py": {
    "bytes": 5580,
    "sha256": "fcdae0181548b0de2e13399d453d3319c2e0e2d4c7dcbcf20f1dcad2ad9b145f"
  },
  "tests/main3908_original35_candidate_v1/__init__.py": {
    "bytes": 84,
    "sha256": "952dd0c482e58504589ad2eb25128d542113fcf56e0678230992319ad0c151c9"
  },
  "tests/main3908_original35_candidate_v1/bf16_copy/run.py": {
    "bytes": 14930,
    "sha256": "64e1d4c839bf400fd4da3892d20c9c46587f6776db510532ad437fd851b903ca"
  },
  "tests/main3908_original35_candidate_v1/context.py": {
    "bytes": 7043,
    "sha256": "3c38c7655b0eef6f6eba9cd3656729d2b5328e4a23fe311ddcbac18c0af0ee78"
  },
  "tests/main3908_original35_candidate_v1/coordinator-cat-model.json": {
    "bytes": 38447,
    "sha256": "69119fc6bc9c53bdd58a0c57cbd505d1c30c4aa66e2af956096677601f931691"
  },
  "tests/main3908_original35_candidate_v1/coordinator-contract.json": {
    "bytes": 130943,
    "sha256": "35604bc42abac0b6e2c48a205a8a45f5b5d684a35213845131f770ba28a758b5"
  },
  "tests/main3908_original35_candidate_v1/coordinator-edits.json": {
    "bytes": 71310,
    "sha256": "789fa4a1843a088966127c78bf3fb5492602e6cae5cf4bebc0dfcfbcd0258ae4"
  },
  "tests/main3908_original35_candidate_v1/coordinator-resource-proof-edits.json": {
    "bytes": 41194,
    "sha256": "73b374e6d5bd5371580642af972ff6f029055cc4ad344544ad92012857d2f8c2"
  },
  "tests/main3908_original35_candidate_v1/coordinator_generator.py": {
    "bytes": 18422,
    "sha256": "f75226e8101821fbf976169f2ceaa9a05cad569af58111ec7e58fcbd0972c858"
  },
  "tests/main3908_original35_candidate_v1/coordinator_package.py": {
    "bytes": 7177,
    "sha256": "a79a9ccdb0cf0c6e4683acd75c7ddd0e8ac8fc362839881645d80588c21db1b8"
  },
  "tests/main3908_original35_candidate_v1/coordinator_source.py": {
    "bytes": 6433,
    "sha256": "06f8303a7cdd88871f14d32c7f037d8903e702adc305b7d3a16717aa07b52b27"
  },
  "tests/main3908_original35_candidate_v1/current-source-guard.json": {
    "bytes": 260762,
    "sha256": "ccacc41e85c99fca575b9422b01087cf7edccb6ddf414a2608dcedd0ecfef71f"
  },
  "tests/main3908_original35_candidate_v1/current_runtime270.py": {
    "bytes": 10502,
    "sha256": "e1c080bc93b371ad1ac3900fef662f1c3c5bb43c0a263a776c68eeadc767ffb9"
  },
  "tests/main3908_original35_candidate_v1/current_runtime35.py": {
    "bytes": 8582,
    "sha256": "b7420b70d400290518b4b8886f7d06afd612a715a509b7d3bc4040a29085a930"
  },
  "tests/main3908_original35_candidate_v1/current_runtime_admission.py": {
    "bytes": 37806,
    "sha256": "c9e0e6fdc59bfd2cb15c311d120f6a0ebc0af71f2d96243910044b27419be7fc"
  },
  "tests/main3908_original35_candidate_v1/current_runtime_asstrided/common.py": {
    "bytes": 19989,
    "sha256": "11e8d5450051ad5b48ba03fdefee0fbf8f3a0c4a4c40668a1559a554eecae945"
  },
  "tests/main3908_original35_candidate_v1/current_runtime_asstrided/qualify.py": {
    "bytes": 24760,
    "sha256": "955e047d1ceb8a938f85974b602390118236fb54edcac14cb50468a0bccbea8c"
  },
  "tests/main3908_original35_candidate_v1/current_runtime_asstrided/sources.json": {
    "bytes": 15843,
    "sha256": "28ebdd8182315916c6caa58220f3225fae30050038b2419f674d28ddcad9639b"
  },
  "tests/main3908_original35_candidate_v1/current_runtime_asstrided/worker.py": {
    "bytes": 10596,
    "sha256": "d85212711f1a26a035538a598550ae435e82b75e18cc6b4994399ef06fdb61f4"
  },
  "tests/main3908_original35_candidate_v1/current_runtime_cat4/cases.json": {
    "bytes": 2810,
    "sha256": "f8f635548b1e9fd421c9b1af44dc57d82b33f8d3e8a476c19fa906ee4b095d5e"
  },
  "tests/main3908_original35_candidate_v1/current_runtime_cat4/packet.py": {
    "bytes": 11974,
    "sha256": "874c40452fdfe9b1827ef3352b79b0d49f4842b7ee608aa2290582509e2a3e36"
  },
  "tests/main3908_original35_candidate_v1/current_runtime_cat4/qualify.py": {
    "bytes": 26071,
    "sha256": "44f9f4633beaab19ea3c35b3a0d0bab52635099b3776742b0ae83a9bb201cde4"
  },
  "tests/main3908_original35_candidate_v1/current_runtime_cat4/run.py": {
    "bytes": 11441,
    "sha256": "0a1fbad2094fb680450c177a8fe6f10adfffec7e932dc04344ca8a9bf9449839"
  },
  "tests/main3908_original35_candidate_v1/current_runtime_cat4/transport.py": {
    "bytes": 7023,
    "sha256": "1619952a094057ebd4b837b03e65c287b90bd0283b44482d32585f2bdfbaed0f"
  },
  "tests/main3908_original35_candidate_v1/current_runtime_f64_arithmetic_fe_owner.py": {
    "bytes": 10115,
    "sha256": "8444a4f3a52a7d9a72974ea1724be57fbbc8c06684423dd6bb99988d403a70dc"
  },
  "tests/main3908_original35_candidate_v1/current_runtime_f64_arithmetic_successor.py": {
    "bytes": 34455,
    "sha256": "1e60f868729fbdbd04933bef5b27f8f167f4c9d5dfe465f71baabaa0185c9f32"
  },
  "tests/main3908_original35_candidate_v1/current_runtime_f64_fixtures.py": {
    "bytes": 47907,
    "sha256": "3fdff94efe46ed1158b12f51f3778e78305b84d014910054b350684bb42c194b"
  },
  "tests/main3908_original35_candidate_v1/current_runtime_f64_readback.py": {
    "bytes": 43535,
    "sha256": "2fcc0825664ba8781b8c4409bd527e4f30bd9c40d5dda8fd0139c65876ed622e"
  },
  "tests/main3908_original35_candidate_v1/current_runtime_half_addsub_successor.py": {
    "bytes": 53472,
    "sha256": "5f55789f6278172f8e29c73027465b3c94297c8e63d362eeab5b8bca876e9c87"
  },
  "tests/main3908_original35_candidate_v1/current_runtime_half_div_successor.py": {
    "bytes": 17877,
    "sha256": "61cba4303d6c8f3fa1856ecc8cb5b01736b356ed13cb88a51a518e4eb7d1175b"
  },
  "tests/main3908_original35_candidate_v1/current_runtime_half_fe_owner.py": {
    "bytes": 10158,
    "sha256": "70f63d62196f4ff8e95595f65ad44901f3afbb24c54014b8a660c34c873e2acd"
  },
  "tests/main3908_original35_candidate_v1/current_runtime_half_fixtures.py": {
    "bytes": 16356,
    "sha256": "d1f793a550a4b460318c19a6ee5bd21507c23243bad16968f9b42673450792c1"
  },
  "tests/main3908_original35_candidate_v1/current_runtime_half_readback.py": {
    "bytes": 50443,
    "sha256": "ae058b048899c7827cc6b4b7aa9a0cf0fdb2e500b2122a99086706edce4e632d"
  },
  "tests/main3908_original35_candidate_v1/current_runtime_historical/profile.py": {
    "bytes": 17535,
    "sha256": "164a5c4cb7e70e551553cb2b9522cbdb1a92cf3b1e234798ad81342cc7862cc3"
  },
  "tests/main3908_original35_candidate_v1/current_runtime_historical/run.py": {
    "bytes": 20974,
    "sha256": "f082522cfea332883dd91677c79e34d4a9d8611b6a8c8e4f9348b2245d3c9359"
  },
  "tests/main3908_original35_candidate_v1/current_runtime_legacy/run.py": {
    "bytes": 15303,
    "sha256": "59218df5bab7dfa358bdc691907e052d2ee1c3ad2bc2668e26dd541c1fb88754"
  },
  "tests/main3908_original35_candidate_v1/current_runtime_legacy/sum32.py": {
    "bytes": 22720,
    "sha256": "ae2387d39de861347f65c7b5cd3a3ea07d0d3b573cf4e15d4a730682e0935242"
  },
  "tests/main3908_original35_candidate_v1/current_runtime_live32.py": {
    "bytes": 22387,
    "sha256": "efd4ea9e58a2fe9473d317cd7c9e29cb604e58e60329f944e92b17792adb89a4"
  },
  "tests/main3908_original35_candidate_v1/current_runtime_metadata10/common.py": {
    "bytes": 14821,
    "sha256": "d83d8846200857e9b3dcc850daff6c09e67e1fba9b9547afa7cca103778d3e67"
  },
  "tests/main3908_original35_candidate_v1/current_runtime_metadata10/frozen/native_v2.py": {
    "bytes": 13483,
    "sha256": "8d001a8d44c353e186204146c9e5e030a23e0b1959f5a0e045a61a0cb021bef6"
  },
  "tests/main3908_original35_candidate_v1/current_runtime_metadata10/qualify.py": {
    "bytes": 18732,
    "sha256": "8b32952907f8b26951378dd1668f9cb3f404bec32efcd24cf6da3ef123fd48ca"
  },
  "tests/main3908_original35_candidate_v1/current_runtime_metadata10/readback.py": {
    "bytes": 16418,
    "sha256": "e6204f409cb153a64f165aa150bc3c2f0c225e6eb05dc9715e4e1a53ec8a2b59"
  },
  "tests/main3908_original35_candidate_v1/current_runtime_metadata10/source.json": {
    "bytes": 3217,
    "sha256": "e1019b0629106cbd7b439967536f0a7b5768ed921ce3503d722371793a92eb18"
  },
  "tests/main3908_original35_candidate_v1/current_runtime_metadata10/worker.py": {
    "bytes": 16737,
    "sha256": "bc923c67fcbd435d6780b131b638f7ec0e07eef82b0430803996644c83390664"
  },
  "tests/main3908_original35_candidate_v1/current_runtime_original35/binding.py": {
    "bytes": 2807,
    "sha256": "b629d036dae2229f2d41fa5b57270765548a0d8ffcea25f38b8e81ad91c3b01b"
  },
  "tests/main3908_original35_candidate_v1/current_runtime_original35/constructor_transition.py": {
    "bytes": 3609,
    "sha256": "27cbb93e6b010be114ca3fe3da49f92c4186a5a30c3854e25c6362f1e443d480"
  },
  "tests/main3908_original35_candidate_v1/current_runtime_original35/observer.py": {
    "bytes": 12564,
    "sha256": "28445eba5b2bfaecf5caea7a2f23948d357d94c3d76e631d393d17c42f9dbfc3"
  },
  "tests/main3908_original35_candidate_v1/current_runtime_original35/worker.py": {
    "bytes": 13258,
    "sha256": "cbc672e589d2dfa5a86ae5c66e69c57632dfffec12e2eaaea0bece6fbd762fe2"
  },
  "tests/main3908_original35_candidate_v1/current_runtime_public_f64_logical192.py": {
    "bytes": 22249,
    "sha256": "f18c7fbbfdd985083bdb9bd5a61da08a67ae6a142088790c9c49952c87556024"
  },
  "tests/main3908_original35_candidate_v1/current_runtime_resources/adapter.py": {
    "bytes": 24030,
    "sha256": "8f7458aa94b70b7a8841ba2164425a7e86cfd7c044e9976899997691201db0ac"
  },
  "tests/main3908_original35_candidate_v1/current_runtime_resources/qualify.py": {
    "bytes": 19795,
    "sha256": "7afd59b6e27b4d365311da0d75a9173d7842a52ddd8bc7e7aa4f6623ed1b8fa3"
  },
  "tests/main3908_original35_candidate_v1/current_runtime_resources/source-model.json": {
    "bytes": 852629,
    "sha256": "3309dbf5355db74fa04fec72e0de91d627c4fac6593f3a3518890dd960eb1a79"
  },
  "tests/main3908_original35_candidate_v1/current_runtime_resources/source.py": {
    "bytes": 11804,
    "sha256": "a772e85b202797396052b5526221ebb63d1b0e25e1ddfdca952aded3de4a0fb5"
  },
  "tests/main3908_original35_candidate_v1/current_runtime_resources/sources.json": {
    "bytes": 42049,
    "sha256": "863e4cc4a101d6280c8cfc69090e1097bcd6e0df7f9c8508a3c74a39d2e0b96a"
  },
  "tests/main3908_original35_candidate_v1/current_source.py": {
    "bytes": 10309,
    "sha256": "52cf1335160cb3a5c1d66fc32457fc37ea00e630b42a31311da129784a5e22ff"
  },
  "tests/main3908_original35_candidate_v1/f64_legacy_view_binding.py": {
    "bytes": 4556,
    "sha256": "56231b0f214df8b0c3ceb8e78f7040706f6bc846add9524e73b6049307686572"
  },
  "tests/main3908_original35_candidate_v1/f64_view.py": {
    "bytes": 16486,
    "sha256": "d9a9692dedef32e47752c4db78a4b9da3d8e6d145f27155b2364fe01c6652b21"
  },
  "tests/main3908_original35_candidate_v1/forward_nograd/run.py": {
    "bytes": 23641,
    "sha256": "ca62c4c6342ba81ba7ef46f7336e25de903019d3c35012bab65b99074bb9bfe7"
  },
  "tests/main3908_original35_candidate_v1/half_addsub/run.py": {
    "bytes": 33517,
    "sha256": "63b36d5bf0873e7b33ab991fae062281512507b908ec374618d4414cd5d3ced4"
  },
  "tests/main3908_original35_candidate_v1/half_div/run.py": {
    "bytes": 24430,
    "sha256": "a0bb41783739f7161cbeffa1ba9594f624ef329ac7549fdd003efa78fb357c15"
  },
  "tests/main3908_original35_candidate_v1/half_logical/run.py": {
    "bytes": 10078,
    "sha256": "1618e241c133212affb6db428051a440cf2de2dd45053b76caaf61fb12e51ec3"
  },
  "tests/main3908_original35_candidate_v1/half_mul/run.py": {
    "bytes": 26734,
    "sha256": "b51bc3a865d8cd1f321187c5078040ff9c22b67450c6d045099caddca92cc159"
  },
  "tests/main3908_original35_candidate_v1/half_neg/run.py": {
    "bytes": 23773,
    "sha256": "a48e6df7a4b5ac507967eb0b3c105b4cc858af01dbc2d8177c201b2b697ac3bf"
  },
  "tests/main3908_original35_candidate_v1/indexed_f32/run.py": {
    "bytes": 23203,
    "sha256": "62c3b33511bb419c83c41cd85745e64c3940d51393530c51ce92359818db92d5"
  },
  "tests/main3908_original35_candidate_v1/join_forward/run.py": {
    "bytes": 23938,
    "sha256": "0bfc30b0ca7f902c8fcf427f1c0203a7d7cf65697c67894e9541270a5dbe1275"
  },
  "tests/main3908_original35_candidate_v1/live32_build_bridge.py": {
    "bytes": 3953,
    "sha256": "b2ce5774c0505aeeac9b50bffc3d3bc0270bef279f367dadb5036d5a39e844b8"
  },
  "tests/main3908_original35_candidate_v1/logical_reductions/cases.py": {
    "bytes": 5689,
    "sha256": "347bb0d518fc34d589a6018a49729a18f62ce0b29cc2cc028952da38c64b57a5"
  },
  "tests/main3908_original35_candidate_v1/logical_reductions/native.py": {
    "bytes": 17642,
    "sha256": "163c3bf16b024a8bd2109c439dbee96b3e229268d4f7a5984a5d6ee4c90b0b52"
  },
  "tests/main3908_original35_candidate_v1/logical_reductions/qualify.py": {
    "bytes": 11405,
    "sha256": "804675d06c60cb258e5ab6dd907563a09b11fcf5a51c9267b31467b77b14b95f"
  },
  "tests/main3908_original35_candidate_v1/logical_reductions/reference.py": {
    "bytes": 5580,
    "sha256": "fcdae0181548b0de2e13399d453d3319c2e0e2d4c7dcbcf20f1dcad2ad9b145f"
  },
  "tests/main3908_original35_candidate_v1/numeric_predicates/run.py": {
    "bytes": 17946,
    "sha256": "ddacda2112731ad452dc313f392dc4c2916b660ff3a6e36efb9f0526b590a672"
  },
  "tests/main3908_original35_candidate_v1/public_f64_arithmetic/run.py": {
    "bytes": 32647,
    "sha256": "fff1eecb03e55386162c90e59c3b95995471a8a8460a1e00bdce25b7d2c6e6c1"
  },
  "tests/main3908_original35_candidate_v1/public_f64_logical/qualify736.py": {
    "bytes": 17925,
    "sha256": "55b29822fc6133bf13acfe60296ec5a0af44ab58f6119e665c71473e1d884f09"
  },
  "tests/main3908_original35_candidate_v1/public_f64_logical/run736.py": {
    "bytes": 19287,
    "sha256": "14d5bfac559105aef6043475b93cf97ffa41e3d8b8c85e8d73dfa3fac70bd61a"
  },
  "tests/main3908_original35_candidate_v1/public_f64_logical/source-edits.json": {
    "bytes": 15701,
    "sha256": "6dd9d14d4e0ced7e3e22ce5d3a891d00901255aa74c356a21824c7023ccf8252"
  },
  "tests/main3908_original35_candidate_v1/qualify.py": {
    "bytes": 123213,
    "sha256": "3c39dd942bb97ab1dc2ebf7aa0fd4710a873d0a6932986bce263812175cb9d77"
  },
  "tests/main3908_original35_candidate_v1/qualify_f64_view.py": {
    "bytes": 2323,
    "sha256": "2c61536cd3516c5d4a2cf446626317f7f70fc29b5007147efd1c0451786cca0a"
  },
  "tests/main3908_original35_candidate_v1/same_f64_arithmetic/run.py": {
    "bytes": 31876,
    "sha256": "4dac05227a348c767ae4261c244feadbc194df158ca54ab10163384536f65423"
  },
  "tests/main3908_original35_candidate_v1/signbit/run.py": {
    "bytes": 14291,
    "sha256": "fdbef125f1dbddb97fc35c2aaba262f30d26239ace39762a9b8fcc4d9a261d8b"
  },
  "tests/main3908_original35_candidate_v1/spatial_forward/run.py": {
    "bytes": 19146,
    "sha256": "e7d81204a48d29056582f0cf7c6d17c8143b7df6bd7449ee5b243421bf3f82ee"
  },
  "tests/main3908_original35_candidate_v1/sum_f32_review/fusion.py": {
    "bytes": 16242,
    "sha256": "59506d33c3d6a95f17806e17d5fd2c19f8d27a268d61868534c09fae73b2b9b7"
  },
  "tests/main3908_original35_candidate_v1/sum_f32_review/fusion_support.py": {
    "bytes": 13448,
    "sha256": "96085e308dd7efdefc0d6347356f1bf3bbdc72689ad563087315ca63e516b70f"
  },
  "tests/main3908_original35_candidate_v1/typed_index_select/run.py": {
    "bytes": 34384,
    "sha256": "5cfa4190abdf81bbf8521fef20bedb5f435571303e5fd688deb9d6e26d6146c2"
  },
  "tests/main3908_original35_candidate_v1/typed_relu/run.py": {
    "bytes": 21616,
    "sha256": "c483b1c6dd45465be74d69a72a60b4540012fec28e0d5e53853d62cf6a1fb6f4"
  },
  "tests/main3908_original35_candidate_v1/wide_neg/run.py": {
    "bytes": 24098,
    "sha256": "d91f65616202d7285352a5d93930a21873bcdc3da8ac0c86ff369dcd1129d9cd"
  },
  "tests/numeric_predicates/__init__.py": {
    "bytes": 84,
    "sha256": "7d9b42b2f3b86a533773fdb030f2cb539632f68ffdb22874a5071d0a4cc1b64f"
  },
  "tests/numeric_predicates/cases.py": {
    "bytes": 5237,
    "sha256": "e69bebed091db88ef81eda2ea2052af6b2d88c74840909ee27e2cbdf6a9ec694"
  },
  "tests/numeric_predicates/evidence.py": {
    "bytes": 5586,
    "sha256": "a3d39ee66d5511d49bb484bc9b95a131504085679546d25266b281e26b879c84"
  },
  "tests/numeric_predicates/native.py": {
    "bytes": 12082,
    "sha256": "c0e9d1ba6f0dac5499f091333611a5bea0fb6f4a25e74faa39f35486fd404d2d"
  },
  "tests/numeric_predicates/reference.py": {
    "bytes": 6360,
    "sha256": "3ec85934110f2d8f273bc1e209a9c9ce13331cc4ff915dc9d7058d81913d0abd"
  },
  "tests/numeric_predicates/run.py": {
    "bytes": 17681,
    "sha256": "e9fe4a7361cef25aca14c24ecd17c5413f058e5ccb3c35190d66b0be3b479991"
  },
  "tests/pinned_reference_custody.py": {
    "bytes": 52536,
    "sha256": "fa91a644b8743493ed6ed8f29da966494983cf5eed7300faa715ee4e08c7212e"
  },
  "tests/prepare_independent_reference_wheel.py": {
    "bytes": 4634,
    "sha256": "33622d27709d77e9beb983404acfda31c7c6665839090b501ef5fd284d8f5cd8"
  },
  "tests/public_f64_arithmetic/__init__.py": {
    "bytes": 77,
    "sha256": "5fb6365ecc9b87ede4ba5db6ab0e7eb42d093dd140f42c7753061bca5643b34b"
  },
  "tests/public_f64_arithmetic/cases.py": {
    "bytes": 10836,
    "sha256": "68aba41765e05a925bf29dc53f28503bc180a211d094ccaf8c923596aee04d87"
  },
  "tests/public_f64_arithmetic/reference.py": {
    "bytes": 6913,
    "sha256": "6d7972a92978f6319cb69a4ba08ad3edfa4a8ee8bfcba0143b0773728e2a1664"
  },
  "tests/public_f64_arithmetic/run.py": {
    "bytes": 32404,
    "sha256": "3a3b94a106af23972dc18177bfb4ab996e0d87351a3f49412ca85ed4a53b0e3b"
  },
  "tests/public_f64_logical/cases.py": {
    "bytes": 5816,
    "sha256": "e689699b519e57eec44edac5d4c319d3ea718a3777056d1514d1f0e43a08bef3"
  },
  "tests/public_f64_logical/common.py": {
    "bytes": 2773,
    "sha256": "29d25567c08e309c25d96d56f4476e3842ceda164c9647eb5c9397a04fad181a"
  },
  "tests/public_f64_logical/derive736.py": {
    "bytes": 7897,
    "sha256": "62051d7c5778bd7cbbb2b1d45e194e72fd5c3faf47acb984e76da7ebf5bf71b3"
  },
  "tests/public_f64_logical/native.py": {
    "bytes": 13318,
    "sha256": "cc48760e9dad13dfdd834dca5086bc5fb96803dc29914d43b20f29cfb239320e"
  },
  "tests/public_f64_logical/qualify.py": {
    "bytes": 17704,
    "sha256": "98b150d9295451c3be9ff4209d9f42350430e46ec0c3cd42ab3e84eab91b84f2"
  },
  "tests/public_f64_logical/qualify736.py": {
    "bytes": 17647,
    "sha256": "347550d93205e72ee6e33435b6ec8b2b5b83172ca82febf4c6b1520b51846ed9"
  },
  "tests/public_f64_logical/reference.py": {
    "bytes": 6945,
    "sha256": "2531920b4b13c991b33a3608ea2c168b184e4e7d6891b870ae874e95b1c9e296"
  },
  "tests/public_f64_logical/run.py": {
    "bytes": 18363,
    "sha256": "a155cea27556e7c8647835f11641b4732557dd882d3ec024820a06cd96aeab5f"
  },
  "tests/public_f64_logical/run736.py": {
    "bytes": 18346,
    "sha256": "b3af0484128e6b33e295c414e972236405fc9038c15e6705d377c0f37685fb54"
  },
  "tests/pytorch_cpu_generator_oracle.py": {
    "bytes": 18891,
    "sha256": "3b9e1c9058776c67c00c4b07610a2a0d377dda16ca4a956d7e66c442bdfd4157"
  },
  "tests/pytorch_oracle.py": {
    "bytes": 61783,
    "sha256": "ef8fe89aa7dbff4ee03f9d5762d2736a3648d9e48e97ad5df7bec615676f04ae"
  },
  "tests/qualify_current_runtime.py": {
    "bytes": 120839,
    "sha256": "ad0beeee9884c313db46a089011043e634cc255d06718f6349b3377ecfc98618"
  },
  "tests/same_f64_arithmetic/__init__.py": {
    "bytes": 82,
    "sha256": "a6dcddc48ca2370b1caf50c6065927e241493089d1494f131b479d3e3f7fcff1"
  },
  "tests/same_f64_arithmetic/cases.py": {
    "bytes": 10268,
    "sha256": "3d93f6c0c8e0bda799fb5b4debb1a246f559edf7faf3e243d911286e04f9200a"
  },
  "tests/same_f64_arithmetic/reference.py": {
    "bytes": 7065,
    "sha256": "e9bff3a1a8b93771b375b84ae655728600b9ec54e155185f2faa1bf3be935bc5"
  },
  "tests/same_f64_arithmetic/run.py": {
    "bytes": 31629,
    "sha256": "b85c19db360a112650cde116b1de3790702a0a940b82465e5511045091063d5f"
  },
  "tests/signbit/__init__.py": {
    "bytes": 82,
    "sha256": "28b2f009de665a7122a5bb49ffef1173092abc53a9018ba2d01dc732a664d8e4"
  },
  "tests/signbit/cases.py": {
    "bytes": 341,
    "sha256": "634059245c835c8620806975c8b153973058a0deef18c9c8503470a2e4e2c06c"
  },
  "tests/signbit/evidence.py": {
    "bytes": 6692,
    "sha256": "814161b56b25a43bc7e44cecc830165faf1aec76eead0dee120079a46847fd15"
  },
  "tests/signbit/native.py": {
    "bytes": 2641,
    "sha256": "c754b4b4d3049fb3de9a51802f0ad2fd6d47fa92bbf4d76e7ce1be7053243924"
  },
  "tests/signbit/reference.py": {
    "bytes": 8178,
    "sha256": "4af95d575ce786bddaa877ce82cd814ca368b7eb71a1c2b00d9cb18b8d62e437"
  },
  "tests/signbit/run.py": {
    "bytes": 14024,
    "sha256": "fb500a7d6f34e4748c389e0b582dfc7b3bc4063333dab029468fc0317abc7714"
  },
  "tests/spatial_forward/__init__.py": {
    "bytes": 83,
    "sha256": "e000a036520089d7ba7ca01717c8565df14004519ad81abe9bfc8c850aaf41e8"
  },
  "tests/spatial_forward/cases.py": {
    "bytes": 7805,
    "sha256": "f6dc5c14434ad05415058f51004d917df4055b317f1a032f6dfb18f2040a2316"
  },
  "tests/spatial_forward/native.py": {
    "bytes": 10600,
    "sha256": "71f8cbfe758b256d76fb947ef0358fe0b57222e0e6d66be3ba3970348e015b8d"
  },
  "tests/spatial_forward/reference.py": {
    "bytes": 9889,
    "sha256": "39bb705aea70b711de671744d1b8acb4e75a5f4e279d25521f9abd36e0ca27bd"
  },
  "tests/spatial_forward/run.py": {
    "bytes": 18824,
    "sha256": "ab1fe3a834e7e241f0c859fa1dcc126b4f8444e37b14619cd5076008edf98591"
  },
  "tests/sum_f32_review/allocation_controls.py": {
    "bytes": 11402,
    "sha256": "29341dcf264c7449e32ae132aa879531462f48073845ad33274450a061e669f4"
  },
  "tests/sum_f32_review/cases.py": {
    "bytes": 4416,
    "sha256": "b43046f57884880be4c936826f9fd36e5d153ce19fb3f9b6f4355a56c01f9b16"
  },
  "tests/sum_f32_review/cat-delta.json": {
    "bytes": 10975,
    "sha256": "cf90860307f8b4dac2d369371a0c23176f5e8d8fc1d050a7daf03eb4e6a8726d"
  },
  "tests/sum_f32_review/common.py": {
    "bytes": 1786,
    "sha256": "7784ea8a57ea02adac975a69f0aeccb825b87a51989608dfac710e97e223f2c7"
  },
  "tests/sum_f32_review/controls.py": {
    "bytes": 4850,
    "sha256": "5e10237b7fc7ae831adcfc9368c16f9b3db6590b091826bc7327a7f430f25b59"
  },
  "tests/sum_f32_review/emit_cat.py": {
    "bytes": 5519,
    "sha256": "2b4e162ca8cd1c8c4b27184ddf72ef7e0a35ec903ee918ce4d9223546d740248"
  },
  "tests/sum_f32_review/fusion.py": {
    "bytes": 15883,
    "sha256": "d40259dd324b3f97e5b2a96e241249acd15e9e13fdbfcfc5e75d8b5f88e7112c"
  },
  "tests/sum_f32_review/fusion_support.py": {
    "bytes": 13022,
    "sha256": "a6c9639e16d4ac030c86b63e177bc830b70745519be557915bfd7c1ee16a4084"
  },
  "tests/sum_f32_review/native.py": {
    "bytes": 35016,
    "sha256": "8599ede3bace8c41a0e62e6672b03b2b885247dcc099defb2227a45869432252"
  },
  "tests/sum_f32_review/native_support.py": {
    "bytes": 20312,
    "sha256": "5e0a66b1a45c469f6c80ec611ff49d26288230b736b6939f957cba8a7ad21ec1"
  },
  "tests/sum_f32_review/owner_adapter.py": {
    "bytes": 7539,
    "sha256": "4ef9545bb42dbc1ef5da603814a157163bed18418992d9b2489fd39378c3a4aa"
  },
  "tests/sum_f32_review/reference.py": {
    "bytes": 13954,
    "sha256": "d00c56de5577b3d85433010a7163e125ab0d723432b8c014a0f4789811980fe7"
  },
  "tests/sum_f32_review/sf_sum_f32.hepta": {
    "bytes": 3310,
    "sha256": "da9e19a49edfa40679d732f3873a805703bdf4ec1aebae6aa963c5aa1d585b4e"
  },
  "tests/sum_f32_review/source-manifest.json": {
    "bytes": 2424,
    "sha256": "a97c262047f17c50a9ad77815754644e1df19350ec2511f274997b4711dda974"
  },
  "tests/sum_f32_review/transition.json": {
    "bytes": 24286,
    "sha256": "fc102e38302708bbee94f7021071ee11875aeb28563dc07c26b890c68d09c840"
  },
  "tests/typed_index_select/__init__.py": {
    "bytes": 56,
    "sha256": "a5d2201160746e39c704062fe3037d44a34f0a093cedd425ea0a2909b5d0c4b0"
  },
  "tests/typed_index_select/cases.py": {
    "bytes": 3968,
    "sha256": "d7fa9d3cf962546d29c114f6dca307cc02b1108bf95942113ffc7fe847bb6f7d"
  },
  "tests/typed_index_select/reference.py": {
    "bytes": 9330,
    "sha256": "a429816100247fb50b0b82100e04eb8e6bc340644688f5070b0b0375164f8010"
  },
  "tests/typed_index_select/run.py": {
    "bytes": 34133,
    "sha256": "8c0d127b6150bcb401b3a9cf7401e6e025512d3f7a6507e14e6fc007a9344510"
  },
  "tests/typed_relu/__init__.py": {
    "bytes": 77,
    "sha256": "838cea508ffc398ae7319d22d3666cea7a0a06050b24fc67aa025d1d43d2a481"
  },
  "tests/typed_relu/cases.py": {
    "bytes": 1055,
    "sha256": "385968517dbd6f5ecd5606384fb8b8920544e0195fc4bf349dc0df76524538ac"
  },
  "tests/typed_relu/reference.py": {
    "bytes": 6157,
    "sha256": "f0ecb1e92449743714c24d7ef50ede74477075c3298fbde3426e397617ef4b26"
  },
  "tests/typed_relu/run.py": {
    "bytes": 21343,
    "sha256": "4bcaad8ebe594c7e09985159f0f13c5ab3f18fbc43cdb0b03c9a5dde08789edf"
  },
  "tests/wide_neg/__init__.py": {
    "bytes": 72,
    "sha256": "01ea777820ede90061e80091e3f765f6eac9844d2c43d60dab95dcb3c48a2ba6"
  },
  "tests/wide_neg/cases.py": {
    "bytes": 5534,
    "sha256": "5796a0561637004f3cd5a5ac16cc0612e0ed51bd0c381c0440c2ced666ec0b84"
  },
  "tests/wide_neg/reference.py": {
    "bytes": 5948,
    "sha256": "b40d811d0d3a030f45a8d086b6cf7df1e549cb1be778a6f7ea430346ec342ba3"
  },
  "tests/wide_neg/run.py": {
    "bytes": 23821,
    "sha256": "2ea0b003bdc371446da8efee479fb1b501808410fe9e48de8232babcbd4ad35f"
  },
  "tools/current_runtime/build.py": {
    "bytes": 18770,
    "sha256": "9c93f8ff3fcfda8358e51a4c12efb3b0e0962abed9b5a750ca32d5a5568ac14d"
  },
  "tools/current_runtime/cat_source_transition.json": {
    "bytes": 17161,
    "sha256": "5ce5962e35ec9eb26bc10c39b751e412aa20379123758e2e3f17fc9063772297"
  },
  "tools/current_runtime/cat_source_transition.py": {
    "bytes": 3874,
    "sha256": "dd52101c7369946c2534871653d97703329f4f35fca48574e7b3545810aa00a3"
  },
  "tools/current_runtime/forward_source_delta.json": {
    "bytes": 179885,
    "sha256": "5d3e68d50ebdf26b4132aaf1536cdb9a4201982b1f37dfd83ff92f3ecf9a7f74"
  },
  "tools/current_runtime/forward_source_transition.py": {
    "bytes": 7129,
    "sha256": "c8fca08e2c2756873c331cef92003f94296e36cbe2e52014bfd8bc6942d7a1b6"
  },
  "tools/current_runtime/fusion_source_transition.py": {
    "bytes": 15985,
    "sha256": "f6367a2fba18703e9d807f250e18d503c717969454369754166ee510640c7a40"
  },
  "tools/current_runtime/half_addsub_fe_owner_contract.json": {
    "bytes": 13253,
    "sha256": "1539f3026a33fd692f691891ac9a63fc2b4f74c87311332b6657daf5ee9d7e54"
  },
  "tools/current_runtime/half_addsub_fe_tombstone_contract.json": {
    "bytes": 23576,
    "sha256": "5175934e9ffd6cf02c165d4dd9efb86f857a3d99afc371e805888dcd169a8262"
  },
  "tools/current_runtime/indexed_forward_source_transition.py": {
    "bytes": 3433,
    "sha256": "bfac3860d7b9c7d6cff9c0f2f5d70b51addfeb2b531160c6682a4f94f0556200"
  },
  "tools/current_runtime/main3884_call_forwarders_native_v1/README.md": {
    "bytes": 4930,
    "sha256": "424a80207eba073e2eb663c1008ee0945f26f01eb6332d00e67ecd744d562a5d"
  },
  "tools/current_runtime/main3884_call_forwarders_native_v1/archive.py": {
    "bytes": 13852,
    "sha256": "d40a31447b7fe040af9d56e787b0e31f1df0e2e837e4cc340c561a61062d0270"
  },
  "tools/current_runtime/main3884_call_forwarders_native_v1/cold.py": {
    "bytes": 12407,
    "sha256": "562c17169a7e0b452804ffd7adf61ada71fe882107f26f7c40f6b8ad078b188f"
  },
  "tools/current_runtime/main3884_call_forwarders_native_v1/common.py": {
    "bytes": 6306,
    "sha256": "39ade6bcba4686e86e77b5c7f32d1608e564208114a3edde09b25e602da435a8"
  },
  "tools/current_runtime/main3884_call_forwarders_native_v1/compose.py": {
    "bytes": 5379,
    "sha256": "c1e81e70d4668908763bf633e8dcc58f2711f83176ab97a23f93a2fbf4b8d0b0"
  },
  "tools/current_runtime/main3884_call_forwarders_native_v1/contract.json": {
    "bytes": 180629,
    "sha256": "311c6082e025d74f4678661954ead455a9c98e0f997ed1b78b2328ee6f1ca206"
  },
  "tools/current_runtime/main3884_call_forwarders_native_v1/custody.py": {
    "bytes": 3551,
    "sha256": "e9359ff4e11de131398ac84f858c0aa0634ae9c52d9866b0cec58cabab9df424"
  },
  "tools/current_runtime/main3884_call_forwarders_native_v1/linker.py": {
    "bytes": 22354,
    "sha256": "41d475870b7255c8c6dd8ca79c8202989192f439e9e287aed444663572d52042"
  },
  "tools/current_runtime/main3884_call_forwarders_native_v1/native-build-edits.json": {
    "bytes": 6571,
    "sha256": "a0cc17ef4a29e01d0bd2edb0bfe63536cac304d21ea53411da891a43941943b2"
  },
  "tools/current_runtime/main3884_call_forwarders_native_v1/native_build.py": {
    "bytes": 7299,
    "sha256": "e65903bb2fd0d61259523107258bc2329ec61d0ddefdea6add015a9a23c001dc"
  },
  "tools/current_runtime/main3884_call_forwarders_native_v1/qualified-linker.json": {
    "bytes": 7244,
    "sha256": "0b43966e5f9e4558e36f0813f7d9bb5d3fc3cc71e3d6f6fb5829fbaca58d750d"
  },
  "tools/current_runtime/main3884_call_forwarders_native_v1/relocations.py": {
    "bytes": 19878,
    "sha256": "a8b2d9113743a342dfd1929b93de36cab2f44589c0608070cc2f9fd9421a28c4"
  },
  "tools/current_runtime/main3884_call_forwarders_native_v1/run.py": {
    "bytes": 9615,
    "sha256": "41ff4f8babc0d511e7182e86d99d6295b137ee2e37f5dab489e02d015390c530"
  },
  "tools/current_runtime/main3884_call_forwarders_native_v1/source-preflight-context-edits.json": {
    "bytes": 1401,
    "sha256": "6faeac8eac41d1eec26c30914f094818879606570038ae92dd844d5f2be880c8"
  },
  "tools/current_runtime/main3884_call_forwarders_native_v1/source-qualification.json": {
    "bytes": 47524,
    "sha256": "fdf9e1594a1bcefb12c8e33d04b086797d659f5f33b1a1555595dc60116229ad"
  },
  "tools/current_runtime/main3884_call_forwarders_native_v1/source.py": {
    "bytes": 33022,
    "sha256": "ebc63767cecab78c4602482ec1340d7e34c9cd2d68b9e65e3e76d67e8edf0b34"
  },
  "tools/current_runtime/main3884_call_forwarders_native_v1/source_preflight.py": {
    "bytes": 22458,
    "sha256": "79a2ca23f5320244d7c0e2cbf36c9323ba79fd0b1f528ebeaa1855b123d4cdb4"
  },
  "tools/current_runtime/main3884_call_forwarders_native_v1/source_receipt.py": {
    "bytes": 17423,
    "sha256": "787f9386215adb8596e1c59067f4ca7131df9e6028bf2dfc7f04998daa0b9d97"
  },
  "tools/current_runtime/main3884_call_forwarders_native_v1/stage.py": {
    "bytes": 4799,
    "sha256": "dbff11de3b8745a3c6a6629b6d8ac8e8212771e8e7615b831b8dfb8e59459a08"
  },
  "tools/current_runtime/main3884_call_forwarders_source_v1/build_portable.py": {
    "bytes": 18770,
    "sha256": "d5bf98ca77428f406e35b99d12726f90e19d7fd80a1f75c2038c6ac4555b0e20"
  },
  "tools/current_runtime/main3884_call_forwarders_source_v1/complete-plan.json": {
    "bytes": 2410378,
    "sha256": "8828c64b82d0069e29112ad7873afe4820389ff8bca17478b3e07085145c4e4b"
  },
  "tools/current_runtime/main3884_call_forwarders_source_v1/manifest.json": {
    "bytes": 12907,
    "sha256": "fc8d423c9a749f6c99349dbd28dd70a402d2365fbf99b110c8325b84bb2a54c9"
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
  "tools/current_runtime/main3908_generator131_v1/README.md": {
    "bytes": 7985,
    "sha256": "35da2900ecefdbeb99a861705603e157dcc24686c9c48a05eb98b1754ac45a01"
  },
  "tools/current_runtime/main3908_generator131_v1/basis/legacy_image16/linker.hepta": {
    "bytes": 302972,
    "sha256": "e1094d16a229b896e6579a59a3def35dd57fa513da5e253da24c1aecffc9f9a5"
  },
  "tools/current_runtime/main3908_generator131_v1/basis/legacy_image16/source.py": {
    "bytes": 4121,
    "sha256": "b2ca3f0feba95ea4cfa221b9ea0645fbfde89caa1b8956287aa452ea0acac7eb"
  },
  "tools/current_runtime/main3908_generator131_v1/basis/original-reader.py": {
    "bytes": 30280,
    "sha256": "aa62ed395d9b7744f9779e859d9f930f28d7072bc841f4de9c880fd62dfadec8"
  },
  "tools/current_runtime/main3908_generator131_v1/basis/runtime_image16/build.py": {
    "bytes": 18624,
    "sha256": "122d67f6d630d8a083ed1d70928b2d4ae0c4bc23a092b46afdf9c66c54725c8f"
  },
  "tools/current_runtime/main3908_generator131_v1/basis/runtime_image16/linker.hepta": {
    "bytes": 284515,
    "sha256": "e822bff94e5ea46d1e8ca5a7bd46c1f42b1b91300d53774c308a937c75a1f900"
  },
  "tools/current_runtime/main3908_generator131_v1/basis/runtime_image16/native-lock.json": {
    "bytes": 587,
    "sha256": "75feb61b9c401f183b6e34275e290102aaf65f5d45fa0e1fdaf6b457277ea0a6"
  },
  "tools/current_runtime/main3908_generator131_v1/basis/runtime_image16/source.py": {
    "bytes": 4326,
    "sha256": "57bbcd90b3d05b7a0f157527e6947a0cfeabb17b5f314a15ce78ace47a50ffa6"
  },
  "tools/current_runtime/main3908_generator131_v1/bridge.py": {
    "bytes": 3181,
    "sha256": "ae7f93116f81aec330fd27b007b988cd984157c633ce0f34965a4c1200a7189e"
  },
  "tools/current_runtime/main3908_generator131_v1/check_source.py": {
    "bytes": 3190,
    "sha256": "f24087cb54813b213f98d16833f0dca3356de4df2e35819ed4eaf8fa46baf89d"
  },
  "tools/current_runtime/main3908_generator131_v1/common.py": {
    "bytes": 16060,
    "sha256": "c7fb82fbdc437b918d0dd7cb72f77d6a683160fae44f7688bbddbbbda9939bb1"
  },
  "tools/current_runtime/main3908_generator131_v1/contract.json": {
    "bytes": 55135,
    "sha256": "7e86739714e165f9f8f78e326dda0d1b9c93c0aed26034329e15f619bd0f269a"
  },
  "tools/current_runtime/main3908_generator131_v1/preparation.py": {
    "bytes": 22278,
    "sha256": "a9d48298ae39ceae4ae1da7e8efcb41cb04fb2f86c8c9dda4e440763979b02b1"
  },
  "tools/current_runtime/main3908_generator131_v1/preparation_readback.py": {
    "bytes": 18812,
    "sha256": "46d7f0752294b015e2ca8c26f1291c982e82d521fa6ef33cb7ba85b32e30d47d"
  },
  "tools/current_runtime/main3908_generator131_v1/reader-edits.json": {
    "bytes": 85517,
    "sha256": "b1d852d84207a38b68560507446b1c31ba3d9e91c22358c82fcca1f47cda11ff"
  },
  "tools/current_runtime/main3908_generator131_v1/reader.py": {
    "bytes": 33078,
    "sha256": "6b27a390fed4f8c5072d5f36b00cd41d4a1a04a9b265c2780bd55f1097ce6e83"
  },
  "tools/current_runtime/main3908_generator131_v1/run.py": {
    "bytes": 13734,
    "sha256": "043e5104a367d0adc8f92e02b9003b0e8d29f2841e3e3d211657713f73664155"
  },
  "tools/current_runtime/main3908_generator131_v1/source-edits.json": {
    "bytes": 161516,
    "sha256": "1f7dbac983e6cea6244d87208234291f1fae73f74696d7176a6f989db82868c2"
  },
  "tools/current_runtime/main3908_generator131_v1/source.py": {
    "bytes": 12876,
    "sha256": "ad44d05c1c98cbf7849a81d763703630b2c5936930b4c4cdade12d19ad35f454"
  },
  "tools/current_runtime/main3908_generator_probe64_v1/common.py": {
    "bytes": 5801,
    "sha256": "263d47b52767c77bf7949ae606b87f11062d00ec42ca020ee6c4e6fe5c482d95"
  },
  "tools/current_runtime/main3908_generator_probe64_v1/compose.py": {
    "bytes": 15786,
    "sha256": "0ad8a725b5138cb475ecda758d386c2c5fa276d816c0e32c542e48548fe00b89"
  },
  "tools/current_runtime/main3908_generator_probe64_v1/contract.json": {
    "bytes": 30930,
    "sha256": "08b25e15e047b5157fc653ecef1478d862a4ba953bc01e510bb02ec6251e745d"
  },
  "tools/current_runtime/main3908_generator_probe64_v1/export.py": {
    "bytes": 6771,
    "sha256": "9683b83889a3d0ff8d1a61e83e65df4623b1dd0ab738a09961851c8fec87343d"
  },
  "tools/current_runtime/main3908_generator_probe64_v1/preflight.py": {
    "bytes": 31411,
    "sha256": "0c31c711a1380acbe9a00f483411694364ed44a942428ff4adc8373a97785568"
  },
  "tools/current_runtime/main3908_original35_execution_v1/activate.js": {
    "bytes": 15752,
    "sha256": "9b90b7e19cf68abc06a34ba191f740b4c7d9156c575a4e87acec1c68423bd19e"
  },
  "tools/current_runtime/main3908_original35_execution_v1/activation.py": {
    "bytes": 49649,
    "sha256": "84e7483dda6a18bbd5e0fff578a810c9398ccae373d2c1711bfdfd6db7d0c844"
  },
  "tools/current_runtime/main3908_original35_execution_v1/actual-source-activation.json": {
    "bytes": 624865,
    "sha256": "21ddab95241ed854763a6eb73d2172ff7ce05ce330d91f2266c2df597d8d831d"
  },
  "tools/current_runtime/main3908_original35_execution_v1/archive.py": {
    "bytes": 9554,
    "sha256": "647731ab4b3ba80e413036e9bed634947bd107726ce09b22cb663584f03468e7"
  },
  "tools/current_runtime/main3908_original35_execution_v1/basis/f64-proof-repair.json": {
    "bytes": 35792,
    "sha256": "1c1e3c5cbdc931c1f1f3afc36cce57efa46fe02b214b8e3841b89e79c147ce01"
  },
  "tools/current_runtime/main3908_original35_execution_v1/basis/final-composition-consumer-repair.json": {
    "bytes": 745497,
    "sha256": "c0003e5637b6e47d5d0fceda2f050b6367d02cacaacb3f55b8ad8221f0613f96"
  },
  "tools/current_runtime/main3908_original35_execution_v1/basis/partial-source-alignment.json": {
    "bytes": 554000,
    "sha256": "8b8fb628f0122523e4783dcf37820c219a2c595894233d172335ddc27a134bbf"
  },
  "tools/current_runtime/main3908_original35_execution_v1/check_source.py": {
    "bytes": 9585,
    "sha256": "530d6c3ea8d5f68c0eb58d91af7cdc3545656ed254a62dbfac3419a76ee08220"
  },
  "tools/current_runtime/main3908_original35_execution_v1/common.py": {
    "bytes": 7217,
    "sha256": "cb8a8eab33b37107eda83df2aec06c0d250570174abb84e6accf5cfc6a3028e9"
  },
  "tools/current_runtime/main3908_original35_execution_v1/contract.json": {
    "bytes": 136281,
    "sha256": "301d578262e8d0662f811e0555c36df8662be038d54e2c88a42fd9418e53ee5c"
  },
  "tools/current_runtime/main3908_original35_execution_v1/reference.py": {
    "bytes": 5478,
    "sha256": "fa7933c02bad290292705cd9e8a95911c33415a1c3b9ba4b0aa9e61521be4560"
  },
  "tools/current_runtime/main3908_original35_execution_v1/run.py": {
    "bytes": 30045,
    "sha256": "30e23d6277d6343c90ba19b2e3ee8c39c3dbca675c7a9cfd0ce1c60479efb708"
  },
  "tools/current_runtime/main3908_original35_execution_v1/runtime-inputs.json": {
    "bytes": 27388,
    "sha256": "a3a8e232fdf1e6c823cddaaa4175b3a4bc05df8d9cf8a71b1aea3310881c3f54"
  },
  "tools/current_runtime/main3908_original35_execution_v1/source_receipts.py": {
    "bytes": 33509,
    "sha256": "8966b8c2b2d1badf0190751fcf7ae3ab3cafee9d62916c060b05392f91d8ab39"
  },
  "tools/current_runtime/main3908_original35_qualification_v1/README.md": {
    "bytes": 2526,
    "sha256": "f8cac9079a3a30b9e0a52239cdfafe5691aa75750dcc715c41252ddb333e1cb7"
  },
  "tools/current_runtime/main3908_original35_qualification_v1/candidate.py": {
    "bytes": 31535,
    "sha256": "bd4576bb6113a3a710cc5389e09f3c61fe49199b35f1ca365ab9847292a8dc34"
  },
  "tools/current_runtime/main3908_original35_qualification_v1/complete-coordinator.md": {
    "bytes": 4717,
    "sha256": "23a7a14039d449b14e532fd9137eb5846b96c1ddf33431264fa5a55153695cbf"
  },
  "tools/current_runtime/main3908_original35_qualification_v1/complete-source-check.py": {
    "bytes": 38349,
    "sha256": "22c7580946bc3d6d164e021df545763ee22bf71211d216cd66745370c5328e39"
  },
  "tools/current_runtime/main3908_original35_qualification_v1/generator-run-edits.json": {
    "bytes": 7237,
    "sha256": "22176695787fa8095d4d39e556c603d28fab0ccfb7d4510f66e649c6abec0150"
  },
  "tools/current_runtime/main3908_original35_qualification_v1/generator-run.py": {
    "bytes": 16508,
    "sha256": "1ce230fc5772710ff3d1a36cfcc0809aabf0f5f1c12374f4a66a850f5657b86e"
  },
  "tools/current_runtime/main3908_original35_qualification_v1/profile.json": {
    "bytes": 12224,
    "sha256": "34c980643aecd4181bc9ab025be435bb12891010b16186f778e284a69b55502d"
  },
  "tools/current_runtime/main3908_original35_qualification_v1/source-check.py": {
    "bytes": 22647,
    "sha256": "ec84cc389eeab55468d897eca7afbe0113351f62e8d3b2af8b3af075e5a507ef"
  },
  "tools/current_runtime/main3908_original35_qualification_v1/source-contract.json": {
    "bytes": 15575,
    "sha256": "00aea3b8c244a3baa576d51d2956a2ca5ec506db5acfac4c8ccece5d2f7ceefe"
  },
  "tools/current_runtime/main3908_original35_qualification_v1/source-evidence/Owner-plan.json": {
    "bytes": 4452,
    "sha256": "0efe3c2ef79173882087fc24e00eccbccd910dd4f221ff1f6364c56c222cd4f8"
  },
  "tools/current_runtime/main3908_original35_qualification_v1/source-evidence/owners.hepta": {
    "bytes": 26483,
    "sha256": "09274f88c68676e369501fbd3883a1799bea857786e6a962dfb8dfb4b177cc19"
  },
  "tools/current_runtime/main3908_original35_qualification_v1/source-evidence/prior-provider-ABI.py": {
    "bytes": 30466,
    "sha256": "75227b2254615cea2c7c1ed5b0e6e2453291b55e3e617687517179e884db6062"
  },
  "tools/current_runtime/main3908_original35_qualification_v1/source-evidence/public-cli.json": {
    "bytes": 563079,
    "sha256": "8b65e1792931de4c6d1a0bf3c35dd78a02f04df92fc07401d61539ece6f4215d"
  },
  "tools/current_runtime/main3908_original35_qualification_v1/source-ledger.json": {
    "bytes": 94581,
    "sha256": "3daac381dae514cd3d1bb29521dc886c3df68d8e893b2c7f04a62011f8955f45"
  },
  "tools/current_runtime/qualification.py": {
    "bytes": 7806,
    "sha256": "f4be6d41c29659c3132f1f64014ad9d8ebcf612db3a9cb556ee5ddd178a540b6"
  },
  "tools/current_runtime/source/manifest.json": {
    "bytes": 4429,
    "sha256": "a5cf09f191db4887b4452001e0b72e75fffb2147f2476544cc3be49d8ffa2c85"
  },
  "tools/current_runtime/source/runtime.hepta": {
    "bytes": 2664217,
    "sha256": "aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"
  },
  "tools/runtime_cli/current-profiles.json": {
    "bytes": 14616,
    "sha256": "e190e029760d9a482a58bfe1527d231bf556e8b21178705f33ac425ab51d66ee"
  },
  "tools/runtime_cli/current.py": {
    "bytes": 21007,
    "sha256": "27c85cea86e78f830a5b6c3efe28d04e7a4a982777dd8534dc8f8419cb25412c"
  },
  "tools/stack_budget/inspect_stack.py": {
    "bytes": 4962,
    "sha256": "71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92"
  },
  "tools/stack_budget/profile.json": {
    "bytes": 12361,
    "sha256": "c09ea156d0c5f52c4e71ed2dd8d5457acb34339575b174fcb8ca993d633bbcd3"
  },
  "tools/stack_budget/startup.py": {
    "bytes": 6007,
    "sha256": "89e57b1da4b00e239a456595d88d7bd9a83cfad22ff4d2584a5ea584f3cb460a"
  },
  "validation/current-f64-48-reference/complete.tar.xz": {
    "bytes": 9900816,
    "sha256": "22971ae1c4b94f633ae99e3decda88704391c644faa1b1bd7d49528f7f04dc3b"
  },
  "validation/current-f64-48-reference/manifest.json": {
    "bytes": 67975,
    "sha256": "e220f593f80844b6ec5959e302561fbf0fb8e6be5826deb5211910351682bf60"
  },
  "validation/current-f64-48-source/complete.tar.xz": {
    "bytes": 488232,
    "sha256": "10029f4ee37980f435f562795c5a7e7a51e10762248f1780a460c76c9741135d"
  },
  "validation/current-f64-48-source/manifest.json": {
    "bytes": 21105,
    "sha256": "29c36cfe0b0b2861419457e69918d7e1382ecce96a7d46a1a7ac1c841fbc2edc"
  },
  "validation/current-generator-candidate/complete.tar.xz": {
    "bytes": 16984,
    "sha256": "9fcbeccffeaa4aad12e5662cb35739baf94f880ba54944ceea62b052e1ba47c2"
  },
  "validation/current-generator-candidate/manifest.json": {
    "bytes": 4252,
    "sha256": "b1b1c5d41d7cda5976fdeb0d534de738b1177de522f76f7751bffc8b6598cf1e"
  },
  "validation/current-generator-original26/complete.tar.xz": {
    "bytes": 45460,
    "sha256": "30249ad9a07bdf4aa63051199476e82167ad56feecac988137fb381556f48644"
  },
  "validation/current-generator-original26/manifest.json": {
    "bytes": 5534,
    "sha256": "0da4084676c8b864a7a0c6cffc1c28d589b3a06efb9550d4f3ff0899226f9ef5"
  },
  "validation/current-generator131-source/complete.tar.xz": {
    "bytes": 63116,
    "sha256": "08a61e25450142adcdcd9741ea298d2bcbfd9063fa195c2d824574217e394e88"
  },
  "validation/current-generator131-source/manifest.json": {
    "bytes": 10978,
    "sha256": "e0a9f338adfafe2aac4e0fafa9786616640d5a5d24f3c187eba333af3c7ed70f"
  },
  "validation/current-half47-reference/complete.tar.xz": {
    "bytes": 907880,
    "sha256": "241b11a19d29e7615b9d9b08da3bf75ed333af9a853cbf2482494138c4061102"
  },
  "validation/current-half47-reference/manifest.json": {
    "bytes": 68642,
    "sha256": "544ce7446e11c09c115509b82e5b536cb454806cebe790bd444826f8df4b54c0"
  },
  "validation/current-half47-source/complete.tar.xz": {
    "bytes": 471936,
    "sha256": "875d8dc72d0e8c7d15b3aa0f9c90176cbe4c90a532895d5a85d73395e4a87c0b"
  },
  "validation/current-half47-source/manifest.json": {
    "bytes": 28252,
    "sha256": "6a0b3541412976672e7b4abeddc714aa198139f9ec705fcaa769748e7e72f9a0"
  },
  "validation/current-runtime-baseline/complete.tar.xz": {
    "bytes": 281676,
    "sha256": "7656fa9e918ed4ef73d29009da3cf6fb0840fe0b4d0775f3a37b7871ef25bde8"
  },
  "validation/current-runtime-baseline/manifest.json": {
    "bytes": 2854,
    "sha256": "e4ac41437792606e36524d85e1f2049c106527ffcbf8055cebf068c4f83547ca"
  },
  "validation/current-runtime-references/complete.tar.xz": {
    "bytes": 536900,
    "sha256": "3a29420768a1bf7808976f04cb3ce3e6091db55ff6ae7858879f1b7ff70b69ea"
  },
  "validation/current-runtime-references/manifest.json": {
    "bytes": 37532,
    "sha256": "666fa775586679cfd42606c95656ad261c8856332431931ed4b0fcfd8865057e"
  },
  "validation/current-runtime270-source/complete.tar.xz": {
    "bytes": 51596,
    "sha256": "47afac432997a33aa5b874c2c088fa1b238262903f7d2c230abc2be34a2ad40a"
  },
  "validation/current-runtime270-source/manifest.json": {
    "bytes": 2214,
    "sha256": "45e251c6cd275797c5bf121a7e190c5e89232e2f6592ae95bed37369a313ecef"
  },
  "validation/current-runtime32-source/complete.tar.xz": {
    "bytes": 37656,
    "sha256": "e94e11a2997a24c7629cfbe5afc5aac7503ed039701c956a77dcb09357f6f927"
  },
  "validation/current-runtime32-source/manifest.json": {
    "bytes": 1331,
    "sha256": "8064f242e8a4923fe6c86adce43dc1d6e30668abfc46c28fafe0ec83ee52557b"
  },
  "validation/current-runtime76-reference/complete.tar.xz": {
    "bytes": 131848,
    "sha256": "ce4aff6daaf5bb727fa6a520cbecf98dd8e09e67ffffa6cb60171a210b82e490"
  },
  "validation/current-runtime76-reference/manifest.json": {
    "bytes": 8331,
    "sha256": "a3d49014e99b68a98a7cc41a787d4fa6102129b63aed720dc857b5d6e862ef4d"
  },
  "validation/current-runtime800/qualification-plan.json": {
    "bytes": 13664,
    "sha256": "16a3992c146b44abc81e03d5fc65fe9cfc4e9476cd7fc8b91259c7dcc8004c76"
  },
  "validation/half-logical264-reference/heptatorch-half-reference.custody.json": {
    "bytes": 1178,
    "sha256": "6bb8d0fc36d8ba349f71dac12f20bcffc64c327a362780ce42a89b7e4db29d30"
  },
  "validation/half-logical264-reference/heptatorch-half-reference.manifest.json": {
    "bytes": 360610,
    "sha256": "a0336c08a1fc729b207c09c196ea263f742eeccba900f0abd6301881e5667d40"
  },
  "validation/half-logical264-reference/heptatorch-half-reference.run.stderr": {
    "bytes": 350,
    "sha256": "3911a69017e2e3896020687fcab010bf8a8a24b897ffb5875739c99231696085"
  },
  "validation/half-logical264-reference/heptatorch-half-reference.run.stdout": {
    "bytes": 4285,
    "sha256": "e1650a76d3f308c7b030e55657ed15b4472c12d32c0277cc5bcb75fa32a46ced"
  },
  "validation/half-logical264-reference/heptatorch-half-reference.seal.stderr": {
    "bytes": 0,
    "sha256": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
  },
  "validation/half-logical264-reference/heptatorch-half-reference.seal.stdout": {
    "bytes": 137,
    "sha256": "e663dad78108144ef80b930bed89481faf4072303a2132ea531e9d35d36c9128"
  },
  "validation/half-logical264-reference/heptatorch-half-reference.sha256": {
    "bytes": 310,
    "sha256": "53f9f93f3fba52b16bb142205852cefd1a2217f48a090201d6dd4672a0364b2c"
  },
  "validation/half-logical264-reference/heptatorch-half-reference.tar.xz": {
    "bytes": 6448068,
    "sha256": "54d7c68a6879328eb3e66f7c82c265bc39df831c812228f75c045b5749c349fb"
  },
  "validation/half-logical264-reference/publication.json": {
    "bytes": 1804,
    "sha256": "03d9fa1f79b28d3ffa5ccb040da294f2a345d82f10382d37d4df7211dc86fbe9"
  },
  "validation/public-f64-logical192-reference/complete.tar.xz": {
    "bytes": 2185904,
    "sha256": "08d4487ff3e3134a8b02683cc11e91b7729d8fa97fe64ed74fd3e5aa51fbd905"
  },
  "validation/public-f64-logical192-reference/manifest.json": {
    "bytes": 6842,
    "sha256": "7bbed5ef853b5ab4f011c69139d101a9f84b6d424e38de8e81023dfddb2051f3"
  },
  "validation/sum-bool27-reference/execution.json": {
    "bytes": 4984,
    "sha256": "40ec5a8f5762e7aa5d2164e5eba5c41d09f6197e55fecceead78e20476ee36df"
  },
  "validation/sum-bool27-reference/manifest.json": {
    "bytes": 740,
    "sha256": "243b78143a0e008355ee3e31c77ac3713765e0b51af6463cef665c5b79ba90ba"
  },
  "validation/sum-bool27-reference/report.json.xz": {
    "bytes": 16332,
    "sha256": "353a8b2853773bc6678bb62fc9559d6f4244c571ba40c6b80f352b2649cd6edd"
  },
  "validation/sum-f32-reference17/complete.tar.xz": {
    "bytes": 76988,
    "sha256": "1494c31492261a84b3311d568109992c48c5062b52802b2909da5f82f9f5604d"
  },
  "validation/sum-f32-reference17/manifest.json": {
    "bytes": 19449,
    "sha256": "5f08c46df30f4f747968270e332687861add4449d8771cebb3d26018a2b13903"
  }
}
for name,pin in pins.items():
    path=root/name
    assert path.resolve(strict=True)==path and path.is_file() and not path.is_symlink(),name
    before=path.stat(); raw=path.read_bytes(); after=path.stat()
    keys=("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink")
    assert all(getattr(before,key)==getattr(after,key) for key in keys) and before.st_nlink==1,name
    assert {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}==pin,name
print(json.dumps({"status":"PASS_COMPLETE_FIXED_EXECUTION_INPUTS","files":len(pins)}),flush=True)
# This supplements the unchanged510-source gate with the complete original cold-input contract.
# It does not execute any HIA compiler, linker, application, or reference.
from pathlib import PurePosixPath
def cold_unique(pairs):
    out = {}
    for key, value in pairs:
        assert key not in out, "duplicate cold-source JSON key: " + key
        out[key] = value
    return out
def cold_json(raw):
    def invalid(value):
        raise ValueError("nonfinite cold-source JSON token: " + value)
    return json.loads(raw, object_pairs_hook=cold_unique, parse_constant=invalid)
def cold_path(base, name):
    assert type(name) is str and name and "\\" not in name, name
    part = PurePosixPath(name)
    assert not part.is_absolute() and str(part) == name and all(x not in ("", ".", "..") for x in part.parts), name
    path = base.joinpath(*part.parts)
    assert base.is_absolute() and base.resolve(strict=True) == base, str(base)
    assert path.resolve(strict=True) == path and not path.is_symlink(), name
    return path
def cold_read(base, name, pin):
    assert type(pin) is dict and set(pin) == {"bytes", "sha256"}, name
    assert type(pin["bytes"]) is int and pin["bytes"] >= 0, name
    assert type(pin["sha256"]) is str and len(pin["sha256"]) == 64 and all(x in "0123456789abcdef" for x in pin["sha256"]), name
    path = cold_path(base, name)
    before = path.lstat()
    assert stat.S_ISREG(before.st_mode) and before.st_nlink == 1, name
    keys = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")
    def physical(row):
        return tuple(getattr(row, key) for key in keys)
    with path.open("rb") as handle:
        assert physical(os.fstat(handle.fileno())) == physical(before), name
        raw = handle.read()
        assert physical(os.fstat(handle.fileno())) == physical(before), name
    assert physical(path.lstat()) == physical(before) and len(raw) == before.st_size, name
    assert {"bytes":len(raw), "sha256":hashlib.sha256(raw).hexdigest()} == pin, name
    return raw
def cold_add(target, rows):
    assert type(rows) is dict
    for name, pin in rows.items():
        if name in target:
            assert target[name] == pin, "conflicting complete cold-source pin: " + name
        target[name] = pin
assert len(pins) == 510 and sum(row["bytes"] for row in pins.values()) == 85787987
catalog_path = "tools/runtime_cli/current-profiles.json"
catalog = cold_json(cold_read(root, catalog_path, pins[catalog_path]))
assert catalog["schema"] == "heptatorch.public-current-native.profiles.v1"
profile = catalog["profiles"]["main3908"]
native_name = "tools/current_runtime/main3884_call_forwarders_native_v1/contract.json"
assert profile["contract"] == native_name and profile["name"] == "main3908"
native = cold_json(cold_read(root, native_name, pins[native_name]))
assert native["schema"] == "heptatorch.main3884.call-forwarders.complete-native-build-contract.v1"
assert native["candidate"] == profile["source"] and native["functions"] == profile["functions"] == 3908
assert native["units"] == profile["units"] == 64 and native["cold_builds"] == 2
assert native["limits"] == profile["limits"] and native["expected_application_compiler_linker_children"] == 130
assert native["baseline_commit"] == profile["baseline_commit"] == "6c31c2b753f923276a2e9138709f6cb3974bcfda"
assert native["upstream_commit"] == profile["upstream_commit"] == "f33d8da316de8fdf27b504371f1a5310997ff548"
assert len(native["base_inputs"]) == 215 and len(native["local_inputs"]) == 18 and len(native["repository_inputs"]) == 284
current_cold = {}
cold_add(current_cold, profile["fixed_controller_inputs"])
cold_add(current_cold, native["repository_inputs"])
cold_add(current_cold, {profile["producer_namespace"] + "/" + name:pin for name,pin in native["local_inputs"].items()})
cold_add(current_cold, {native_name:pins[native_name], native["workflow_path"]:pins[native["workflow_path"]]})
assert len(current_cold) == 304 and sum(pin["bytes"] for pin in current_cold.values()) == 116786640
for name, pin in current_cold.items():
    if name in pins:
        assert pins[name] == pin, "old510/cold complete identity conflict: " + name
    else:
        cold_read(root, name, pin)
current_extra = {name:pin for name,pin in current_cold.items() if name not in pins}
assert len(current_extra) == 212 and sum(pin["bytes"] for pin in current_extra.values()) == 87359896
baseline = root.parent / "baseline"
for name, pin in native["base_inputs"].items():
    cold_read(baseline, name, pin)
assert sum(pin["bytes"] for pin in native["base_inputs"].values()) == 77789692
stream_name = native["streamed_gate_namespace"] + "/contract.json"
stream = cold_json(cold_read(root, stream_name, current_cold[stream_name]))
assert stream["schema"] == "heptatorch.linker-image16.object-stream-native-contract.v1"
assert stream["baseline_commit"] == native["baseline_commit"] and stream["upstream_commit"] == native["upstream_commit"]
assert stream["baseline_inputs"] == native["base_inputs"] and len(stream["current_inputs"]) == 12
assert stream["workflow_path"] in current_cold
for name, pin in stream["current_inputs"].items():
    assert current_cold.get(name) == pin, "complete streamed-source subset: " + name
manifest_name = native["source_preflight_manifest_path"]
source_inputs = cold_json(cold_read(root, manifest_name, current_cold[manifest_name]))
assert source_inputs["schema"] == "heptatorch.main3884-call-forwarders.source-preflight.inputs.v1"
assert source_inputs["complete_inputs"] == len(source_inputs["inputs"]) == 207
assert source_inputs["source"] == native["candidate"] and source_inputs["source_units"] == 64
for name, pin in source_inputs["inputs"].items():
    assert current_cold.get(name) == pin, "complete207-source subset: " + name
parent_name = native["source_namespace"] + "/parent-inputs.json"
parent_inputs = cold_json(cold_read(root, parent_name, current_cold[parent_name]))
assert parent_inputs["schema"] == "heptatorch.main3884-call-forwarders.exact-parent-inputs.v1" and len(parent_inputs["files"]) == 118
for name, pin in parent_inputs["files"].items():
    assert source_inputs["inputs"].get(name) == current_cold.get(name) == pin, "complete118-parent subset: " + name
cold_read(root.parent / "hepta", "docs/HIA_SELFHOST_CORE_SUPPORT.json", stream["upstream_contract"])
cold_read(root.parent / "hepta", "pyproject.toml", {"bytes":426,"sha256":"97b48ef4d10f96bab48f1149d8f4093e4080c4bfb9cb361a9e4951bbbf54eb0e"})
print(json.dumps({"status":"PASS_COMPLETE_DECLARED_COLD_SOURCE_INPUT_CLOSURE_ONLY",
    "original_fixed_inputs":510, "original_fixed_input_bytes":85787987,
    "current_native_inputs":304, "additional_current_inputs":212,
    "current_union_inputs":722, "current_union_input_bytes":173147883,
    "baseline_inputs":215, "baseline_input_bytes":77789692, "upstream_contract_inputs":2,
    "original207_source_inputs":207, "original118_parent_inputs":118,
    "all_original_inner_gates_required":True, "native_executed":False, "Torch_executed":False}),flush=True)
PY
