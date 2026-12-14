from pathlib import Path,PurePosixPath
import base64,ctypes,fcntl,hashlib,json,os,posixpath,stat,sys,tarfile,traceback,zlib
CFG=json.loads("{\"B\":\"/home/qq/heptatorch-work/20261210-96be4b2d\",\"actual_current_missing_set\":{\"bytes\":667696580,\"count\":179,\"source_census_sha256\":\"8f75157d9c50325a2e4bef32c610670d808bcbdfec5bebeda0b5039d2c1aa3be\",\"strict_present_directories\":770,\"strict_present_files\":12388},\"anchor\":\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/compatibility/pytorch-official-wheel-members.json\",\"anchor_sha256\":\"0e5377c5bd2767e35bfbcb81346dbc522ad9864e0d2d68b6a3705e0befd042f0\",\"archive\":\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/build/pytorch-reference-installed.tar.zst\",\"archive_current\":{\"metadata\":{\"acl_sha256\":\"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855\",\"gid\":1000,\"link_count\":2,\"metadata_platform\":\"linux\",\"mode\":384,\"uid\":1000,\"xattr_names\":[],\"xattr_sha256\":{}},\"mode\":384,\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/build/pytorch-reference-installed.tar.zst\",\"sha256\":\"306c8745d44eb5f4f84764d3e97440c45fe8b9035b3723dc81248ff14173d4d5\",\"size\":209368927,\"version\":\"66306:87954668:209368927:1797156764720359276:1797214841615547146\"},\"base_inputs\":{\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/compatibility/pytorch-official-wheel-members.json\":{\"bytes\":2227036,\"mode\":384,\"sha256\":\"0e5377c5bd2767e35bfbcb81346dbc522ad9864e0d2d68b6a3705e0befd042f0\"},\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tests/pinned_reference_custody.py\":{\"bytes\":52536,\"mode\":384,\"sha256\":\"fa91a644b8743493ed6ed8f29da966494983cf5eed7300faa715ee4e08c7212e\"},\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/overlap_view_vjp167_reference_v1/reference-contract.json\":{\"bytes\":22057,\"mode\":384,\"sha256\":\"54cec49c51e6396f14ee48ba813b1665d86cdf8dafc1b8bdef3a506c56a0c089\"},\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/overlap_view_vjp167_reference_v1/reference.py\":{\"bytes\":10190,\"mode\":384,\"sha256\":\"0f59afeeb241d7a2cf5de4ccf87310082d2775a49b81293943a57797fa226a81\"},\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/parameterized_elu_layout_f32/qualify.py\":{\"bytes\":37015,\"mode\":384,\"sha256\":\"83758dc6f15982d5004419ef7d60ef0c455b703fc1c05a809dbf3d3771fd3539\"},\"/home/qq/heptatorch-work/20261210-96be4b2d/overlap-view-vjp167-fixed48-reference-v1/failure.json\":{\"bytes\":2441,\"mode\":384,\"sha256\":\"bdfbff68af5089962bb2b88088911c90dff85bfc9d47c858d8e2ec357c475396\"},\"/home/qq/heptatorch-work/20261210-96be4b2d/overlap-view-vjp167-fixed48-reference-v1/oracle-provenance.json\":{\"bytes\":5847,\"mode\":384,\"sha256\":\"e1ad638349ef3fe487fb92ff39fd674104b62dd54bff2314373af3aabd8e205b\"},\"/home/qq/heptatorch-work/20261210-96be4b2d/overlap-view-vjp167-fixed48-reference-v1/process-progress.jsonl\":{\"bytes\":400,\"mode\":384,\"sha256\":\"eb7cfea68a82d9457cb78af748579727c0250d422dc9d8ee85059c21b9862e6b\"},\"/home/qq/heptatorch-work/20261210-96be4b2d/overlap-view-vjp167-fixed48-reference-v1/reference-capsule/reference-inputs.json\":{\"bytes\":17144,\"mode\":384,\"sha256\":\"c9155776a1a14a6bdd500c1bdfba206022461bebbb05e3d24b9fc501363b05ef\"},\"/home/qq/heptatorch-work/20261210-96be4b2d/overlap-view-vjp167-fixed48-reference-v1/reference-capsule/torch-import.stderr\":{\"bytes\":0,\"mode\":384,\"sha256\":\"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855\"},\"/home/qq/heptatorch-work/20261210-96be4b2d/overlap-view-vjp167-fixed48-reference-v1/reference-capsule/torch-import.stdout\":{\"bytes\":0,\"mode\":384,\"sha256\":\"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855\"},\"/home/qq/heptatorch-work/20261210-96be4b2d/overlap-view-vjp167-fixed48-reference-v1/source-admission.json\":{\"bytes\":3435,\"mode\":384,\"sha256\":\"1527f9009c53077050f331542f070a9b210518bffd3c3608d0cb7f0d43bcd22a\"},\"/home/qq/heptatorch-work/20261210-96be4b2d/overlap-view-vjp167-fixed48-reference-v1/source-input-manifest.json\":{\"bytes\":23960,\"mode\":384,\"sha256\":\"a15276f7ddcc99adb626055240c0a7c3bf2a05801bb9b894b2636a6e560dc044\"},\"/home/qq/heptatorch-work/20261210-96be4b2d/parallel-v3/strict-oracle.lock\":{\"bytes\":0,\"mode\":384,\"sha256\":\"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855\"},\"/home/qq/heptatorch-work/20261210-96be4b2d/wide-data-alias-installed-archive-readonly-inspection-v1/member-index.json\":{\"bytes\":6729253,\"mode\":384,\"sha256\":\"e23af590544528fa91eac690f089a9018e725315d3f81e960f3a741b64d6401c\"},\"/usr/bin/python3.14\":{\"bytes\":7477160,\"mode\":493,\"sha256\":\"52e0a13e60a981d8c4b6478be2ba5176f69da07948a056bf49cf6f077e30cb41\"}},\"census_inputs\":{\"/home/qq/heptatorch-work/20261210-96be4b2d/overlap-view-vjp167-installed-mirror-census-after-fenced18f4b-v3/census-controller.py\":{\"bytes\":47189,\"mode\":384,\"sha256\":\"fe3a4ad9a86c67c444fdd565b86c08bf6d12daa3932c6b6c028c400e47472fb9\"},\"/home/qq/heptatorch-work/20261210-96be4b2d/overlap-view-vjp167-installed-mirror-census-after-fenced18f4b-v3/current-missing-candidates.json\":{\"bytes\":61951,\"mode\":384,\"sha256\":\"2a0d04d7b7d50fb2bb44c9a56aab220223d856209930f33a9e0482d427af7f64\"},\"/home/qq/heptatorch-work/20261210-96be4b2d/overlap-view-vjp167-installed-mirror-census-after-fenced18f4b-v3/current-target-census.json\":{\"bytes\":11283561,\"mode\":384,\"sha256\":\"8f75157d9c50325a2e4bef32c610670d808bcbdfec5bebeda0b5039d2c1aa3be\"},\"/home/qq/heptatorch-work/20261210-96be4b2d/overlap-view-vjp167-installed-mirror-census-after-fenced18f4b-v3/failed-reference-census.json\":{\"bytes\":58011,\"mode\":384,\"sha256\":\"9d8736bd4f7f94cb8894c512b59bab9d07f416b0e97fbd1375822881e53439b6\"},\"/home/qq/heptatorch-work/20261210-96be4b2d/overlap-view-vjp167-installed-mirror-census-after-fenced18f4b-v3/input-inventory.json\":{\"bytes\":6244,\"mode\":384,\"sha256\":\"e1ab2921ad1b0fc6efdb725e45255075d269087fff889a13ecec7655a2a689fb\"},\"/home/qq/heptatorch-work/20261210-96be4b2d/overlap-view-vjp167-installed-mirror-census-after-fenced18f4b-v3/original-archive-identities.json\":{\"bytes\":3329,\"mode\":384,\"sha256\":\"0d674f795c79b9844153a6d87c7c2178d3e04c0be3ec8102e9c946601c896e47\"},\"/home/qq/heptatorch-work/20261210-96be4b2d/overlap-view-vjp167-installed-mirror-census-after-fenced18f4b-v3/report.json\":{\"bytes\":4561,\"mode\":384,\"sha256\":\"090d98a8b3f8548a5337a690edd3a3307d7b8bb61cd870d74664d2d64a44f744\"},\"/home/qq/heptatorch-work/20261210-96be4b2d/overlap-view-vjp167-installed-mirror-census-after-fenced18f4b-v3/transport-index.json\":{\"bytes\":9641,\"mode\":384,\"sha256\":\"2f95157cae9e689019166a1fbff87e624a3304e8981df145e7927b4a1db06c64\"}},\"census_job\":\"1a274b66fa2-10ced-192d6\",\"census_output\":\"/home/qq/heptatorch-work/20261210-96be4b2d/overlap-view-vjp167-installed-mirror-census-after-fenced18f4b-v3\",\"census_versions\":{\"/home/qq/heptatorch-work/20261210-96be4b2d/overlap-view-vjp167-installed-mirror-census-after-fenced18f4b-v3/census-controller.py\":\"66306:101189499:47189:1797254448669589032:1797254448669589032\",\"/home/qq/heptatorch-work/20261210-96be4b2d/overlap-view-vjp167-installed-mirror-census-after-fenced18f4b-v3/current-missing-candidates.json\":\"66306:101189471:61951:1797254448468228820:1797254448468228820\",\"/home/qq/heptatorch-work/20261210-96be4b2d/overlap-view-vjp167-installed-mirror-census-after-fenced18f4b-v3/current-target-census.json\":\"66306:101189469:11283561:1797254448397272663:1797254448397272663\",\"/home/qq/heptatorch-work/20261210-96be4b2d/overlap-view-vjp167-installed-mirror-census-after-fenced18f4b-v3/failed-reference-census.json\":\"66306:101189470:58011:1797254448466189707:1797254448466189707\",\"/home/qq/heptatorch-work/20261210-96be4b2d/overlap-view-vjp167-installed-mirror-census-after-fenced18f4b-v3/input-inventory.json\":\"66306:101189498:6244:1797254448669083636:1797254448669083636\",\"/home/qq/heptatorch-work/20261210-96be4b2d/overlap-view-vjp167-installed-mirror-census-after-fenced18f4b-v3/original-archive-identities.json\":\"66306:101189472:3329:1797254448468815683:1797254448468815683\",\"/home/qq/heptatorch-work/20261210-96be4b2d/overlap-view-vjp167-installed-mirror-census-after-fenced18f4b-v3/report.json\":\"66306:101189500:4561:1797254448680861467:1797254448680861467\",\"/home/qq/heptatorch-work/20261210-96be4b2d/overlap-view-vjp167-installed-mirror-census-after-fenced18f4b-v3/transport-index.json\":\"66306:101189497:9641:1797254448668510122:1797254448668510122\"},\"current_census_complete_actual\":{\"bytes\":267707,\"git_blob_sha1\":\"59aebcdf215d00100cf75113e688dce41c5b61a0\",\"sha256\":\"83ff66e73369ff8df2af53fbacb82b2a11ed1ab14d0f6a52fde3c1987de08106\"},\"current_census_complete_verification\":{\"bytes\":4158,\"git_blob_sha1\":\"e9f39c9ab1ddd33fa2b97664773dd0234fbaf9e9\",\"sha256\":\"7f0e4e6836afc54e74c09cebb2860fe5d10a940dcf28e5adaab7fa7663925cc8\"},\"current_census_original_H\":{\"bytes\":123526,\"git_blob_sha1\":\"ad2b0fc8c0ee1ba4cb54be40b0759857609b2299\",\"sha256\":\"1df1dffbd7c2cf85fcf23c009ea1ee9970d6b0d83565b9569c5dd75a5772576b\"},\"current_census_root_review\":{\"bytes\":10412,\"git_blob_sha1\":\"061aaf380c40f1fbf0ce8ff3c9b348990a718756\",\"sha256\":\"87d031bba7ade01a08c42bdd2f7f793bb2d6b433e217db582ae8c1f1ed514320\"},\"executable\":\"/usr/bin/python3.14\",\"failed_output\":\"/home/qq/heptatorch-work/20261210-96be4b2d/overlap-view-vjp167-fixed48-reference-v1\",\"failed_output_expected_payloads\":{\"failure.json\":{\"bytes\":2441,\"sha256\":\"bdfbff68af5089962bb2b88088911c90dff85bfc9d47c858d8e2ec357c475396\"},\"oracle-provenance.json\":{\"bytes\":5847,\"sha256\":\"e1ad638349ef3fe487fb92ff39fd674104b62dd54bff2314373af3aabd8e205b\"},\"process-progress.jsonl\":{\"bytes\":400,\"sha256\":\"eb7cfea68a82d9457cb78af748579727c0250d422dc9d8ee85059c21b9862e6b\"},\"reference-capsule/reference-inputs.json\":{\"bytes\":17144,\"sha256\":\"c9155776a1a14a6bdd500c1bdfba206022461bebbb05e3d24b9fc501363b05ef\"},\"reference-capsule/reference-inputs/inventory-lock.json\":{\"bytes\":2743,\"sha256\":\"d204c5a8268a0d0f0a1dd162b5e0ab184beee83310bcad643b084deb691f3f49\"},\"reference-capsule/reference-inputs/numpy-pip-install.json\":{\"bytes\":56696,\"sha256\":\"74fdb946ce3b36fd34846f140ef13615bdecf6bc561d1f2d605e2798a8e6d948\"},\"reference-capsule/reference-inputs/oracle-lock.json\":{\"bytes\":5018,\"sha256\":\"ca2e54ce65083bbe0ab3d47b6878971271765ab35a9dd70725fa345fceed3944\"},\"reference-capsule/reference-inputs/pip-install.json\":{\"bytes\":158235,\"sha256\":\"f2e5733b34e426f89cfa6854c9605843aabb1ab9d24baba74d0dd229b8c5621c\"},\"reference-capsule/reference-inputs/python.bin\":{\"bytes\":31062600,\"sha256\":\"4a1fe4df3f608f79f79d2f18693ba4440eca4998cf9806b480e48c84a6fc5b6d\"},\"reference-capsule/reference-inputs/reference-requirements.txt\":{\"bytes\":447,\"sha256\":\"cd49cdce73d64b096d08b346f171d13c29fd1c40b40e3845383b05c9ac4a0b89\"},\"reference-capsule/reference-inputs/support.py\":{\"bytes\":61783,\"sha256\":\"ef8fe89aa7dbff4ee03f9d5762d2736a3648d9e48e97ad5df7bec615676f04ae\"},\"reference-capsule/reference-inputs/torch-INSTALLER\":{\"bytes\":4,\"sha256\":\"ceebae7b8927a3227e5303cf5e0f1f7b34bb542ad7250ac03fbcde36ec2f1508\"},\"reference-capsule/reference-inputs/torch-METADATA\":{\"bytes\":35446,\"sha256\":\"8bbf94c86c3be6cf586385861d476b78cb66d19b67fef49ece4f7d68ca428cc3\"},\"reference-capsule/reference-inputs/torch-RECORD\":{\"bytes\":1513726,\"sha256\":\"fe17ab7f1a71be7b47206ea2a12eb6b102f2022376561bb492728c432d169688\"},\"reference-capsule/reference-inputs/torch-WHEEL\":{\"bytes\":117,\"sha256\":\"4702bc42c02dec9626fa98252620ea23b96f45b590eb1231f0f1eee9e7c704a2\"},\"reference-capsule/reference-inputs/torch-direct_url.json\":{\"bytes\":298,\"sha256\":\"438ccf416e13e4878c2a13534052969b6ddd2570c6a74010dadd6ed667af2d4f\"},\"reference-capsule/reference-inputs/torch-extension.bin\":{\"bytes\":10721,\"sha256\":\"b09d26e7781dffdf26001f7f89d85fc1e7866c9d241cde7ecc5277e11950d6e0\"},\"reference-capsule/reference-inputs/torch-init.py\":{\"bytes\":133486,\"sha256\":\"7ed81103f3d256de131b886e67be458b3205784e3b4af9c495041282391e19db\"},\"reference-capsule/reference-inputs/torch-version.py\":{\"bytes\":313,\"sha256\":\"a513ea7b2abed29b28946bdecc9053297ac41717603fa4e87827daa0a739fff3\"},\"reference-capsule/torch-import.stderr\":{\"bytes\":0,\"sha256\":\"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855\"},\"reference-capsule/torch-import.stdout\":{\"bytes\":0,\"sha256\":\"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855\"},\"source-admission.json\":{\"bytes\":3435,\"sha256\":\"1527f9009c53077050f331542f070a9b210518bffd3c3608d0cb7f0d43bcd22a\"},\"source-input-manifest.json\":{\"bytes\":23960,\"sha256\":\"a15276f7ddcc99adb626055240c0a7c3bf2a05801bb9b894b2636a6e560dc044\"},\"source-inputs/01877cf6c6dd3958fff3cc48efe7d483c382a037448e6e788c3c9022f6ac7655.bin\":{\"bytes\":27982,\"sha256\":\"01877cf6c6dd3958fff3cc48efe7d483c382a037448e6e788c3c9022f6ac7655\"},\"source-inputs/027e42aa0a12d3db88d5c00cdea6455963722b80c343eea68d93ae7ecc913f9d.bin\":{\"bytes\":5557,\"sha256\":\"027e42aa0a12d3db88d5c00cdea6455963722b80c343eea68d93ae7ecc913f9d\"},\"source-inputs/03aaf6006e6fb5a539b51ce9644e2f49bc8c79b64aa88235df19967c0d4fcc61.bin\":{\"bytes\":10034,\"sha256\":\"03aaf6006e6fb5a539b51ce9644e2f49bc8c79b64aa88235df19967c0d4fcc61\"},\"source-inputs/0b40dfb69fbf11ebb33e023dd0e33f8745e5c3641b07bd6a9a90537ba800abdf.bin\":{\"bytes\":2644,\"sha256\":\"0b40dfb69fbf11ebb33e023dd0e33f8745e5c3641b07bd6a9a90537ba800abdf\"},\"source-inputs/0f36129bc8cb5c4e7fbbc6102445d92057b283689417a6bfd0327df346ac3ea9.bin\":{\"bytes\":4204,\"sha256\":\"0f36129bc8cb5c4e7fbbc6102445d92057b283689417a6bfd0327df346ac3ea9\"},\"source-inputs/0f4bded7c4f7064a5811a2e5c940196777a11b9fd98f1631e3b4e6d292b4d186.bin\":{\"bytes\":3887,\"sha256\":\"0f4bded7c4f7064a5811a2e5c940196777a11b9fd98f1631e3b4e6d292b4d186\"},\"source-inputs/0f59afeeb241d7a2cf5de4ccf87310082d2775a49b81293943a57797fa226a81.bin\":{\"bytes\":10190,\"sha256\":\"0f59afeeb241d7a2cf5de4ccf87310082d2775a49b81293943a57797fa226a81\"},\"source-inputs/147add1f086f1fbd957b3624e56abda4132cdc1ec4d3678f23ea40855757c00f.bin\":{\"bytes\":226922,\"sha256\":\"147add1f086f1fbd957b3624e56abda4132cdc1ec4d3678f23ea40855757c00f\"},\"source-inputs/1aaaab9a7c779be49e802139c9e7120af9fff4ca1e50fda58f47df9b7e37442c.bin\":{\"bytes\":1452,\"sha256\":\"1aaaab9a7c779be49e802139c9e7120af9fff4ca1e50fda58f47df9b7e37442c\"},\"source-inputs/1c29b4d8e8f468eab4d4478e39cba9492e5a27d6616f6e94b676d7fc72e27f67.bin\":{\"bytes\":4140,\"sha256\":\"1c29b4d8e8f468eab4d4478e39cba9492e5a27d6616f6e94b676d7fc72e27f67\"},\"source-inputs/1f2864c051fcaf948b2c6167ba67d8c0e960b5ba1dc04652597096bb26437ee3.bin\":{\"bytes\":2445,\"sha256\":\"1f2864c051fcaf948b2c6167ba67d8c0e960b5ba1dc04652597096bb26437ee3\"},\"source-inputs/24128a53316d2f4bd49358a2b82a871cee8137c7c7e303978ce91c28329cc192.bin\":{\"bytes\":14494,\"sha256\":\"24128a53316d2f4bd49358a2b82a871cee8137c7c7e303978ce91c28329cc192\"},\"source-inputs/2645c4dc703891bd7e07660c64afc9f730d9fc68d69041376e531cd2ee4582d7.bin\":{\"bytes\":5547,\"sha256\":\"2645c4dc703891bd7e07660c64afc9f730d9fc68d69041376e531cd2ee4582d7\"},\"source-inputs/302c7ba9e45d361efc5ef6ebce3b67a0cc4083bd09b60851e350273d650ff48b.bin\":{\"bytes\":15277,\"sha256\":\"302c7ba9e45d361efc5ef6ebce3b67a0cc4083bd09b60851e350273d650ff48b\"},\"source-inputs/3d56b05d70469219d387ca61b1e0fb43ce6e029ddb9112c2c325f8d5bddea5eb.bin\":{\"bytes\":14829,\"sha256\":\"3d56b05d70469219d387ca61b1e0fb43ce6e029ddb9112c2c325f8d5bddea5eb\"},\"source-inputs/438ccf416e13e4878c2a13534052969b6ddd2570c6a74010dadd6ed667af2d4f.bin\":{\"bytes\":298,\"sha256\":\"438ccf416e13e4878c2a13534052969b6ddd2570c6a74010dadd6ed667af2d4f\"},\"source-inputs/4702bc42c02dec9626fa98252620ea23b96f45b590eb1231f0f1eee9e7c704a2.bin\":{\"bytes\":117,\"sha256\":\"4702bc42c02dec9626fa98252620ea23b96f45b590eb1231f0f1eee9e7c704a2\"},\"source-inputs/4a1fe4df3f608f79f79d2f18693ba4440eca4998cf9806b480e48c84a6fc5b6d.bin\":{\"bytes\":31062600,\"sha256\":\"4a1fe4df3f608f79f79d2f18693ba4440eca4998cf9806b480e48c84a6fc5b6d\"},\"source-inputs/4a4d1ae1ddea605f57594de991da2c92e89ae11d6aa6edf348107589b548082c.bin\":{\"bytes\":188779,\"sha256\":\"4a4d1ae1ddea605f57594de991da2c92e89ae11d6aa6edf348107589b548082c\"},\"source-inputs/4e57ee19f8156a0f4daa124dca793c65ca2db12f7af1b3e2ef67d5193887b602.bin\":{\"bytes\":2509,\"sha256\":\"4e57ee19f8156a0f4daa124dca793c65ca2db12f7af1b3e2ef67d5193887b602\"},\"source-inputs/54cec49c51e6396f14ee48ba813b1665d86cdf8dafc1b8bdef3a506c56a0c089.bin\":{\"bytes\":22057,\"sha256\":\"54cec49c51e6396f14ee48ba813b1665d86cdf8dafc1b8bdef3a506c56a0c089\"},\"source-inputs/5a7d2cbfb911568a74523496e8df73f588f0ee5ab0fde9f15a8d5e82991b78b3.bin\":{\"bytes\":10184,\"sha256\":\"5a7d2cbfb911568a74523496e8df73f588f0ee5ab0fde9f15a8d5e82991b78b3\"},\"source-inputs/5ede70f5fc6c7afa92d096b701c5cea2da498e3105035a3f178667ed144da0da.bin\":{\"bytes\":3392,\"sha256\":\"5ede70f5fc6c7afa92d096b701c5cea2da498e3105035a3f178667ed144da0da\"},\"source-inputs/602fa7e866a417c604fb7279fd0e2588cec4e44de3f469e6f9d24ba04afd0f69.bin\":{\"bytes\":5844,\"sha256\":\"602fa7e866a417c604fb7279fd0e2588cec4e44de3f469e6f9d24ba04afd0f69\"},\"source-inputs/63c02cdecbfeade8f31bd62b4ce934d0d8165d8132ccfb61bb6936e125184ca8.bin\":{\"bytes\":5558,\"sha256\":\"63c02cdecbfeade8f31bd62b4ce934d0d8165d8132ccfb61bb6936e125184ca8\"},\"source-inputs/6c02317b90c2d1265b7d8d29d3f1f39e28abf41b6d94afce4d91c297623a90c6.bin\":{\"bytes\":28237,\"sha256\":\"6c02317b90c2d1265b7d8d29d3f1f39e28abf41b6d94afce4d91c297623a90c6\"},\"source-inputs/6f089ffc28fe7bce62d6849af34d166ec119d406d1f24f620661aa5c0a835894.bin\":{\"bytes\":679,\"sha256\":\"6f089ffc28fe7bce62d6849af34d166ec119d406d1f24f620661aa5c0a835894\"},\"source-inputs/74b584243efba9732e050e65265033ff974bc2a0626e98f8e806d476af54732f.bin\":{\"bytes\":7281,\"sha256\":\"74b584243efba9732e050e65265033ff974bc2a0626e98f8e806d476af54732f\"},\"source-inputs/74e8e80b1876c3b97b685e944ed55bdd7b07b387f6e20fd4877281f7e79dd97b.bin\":{\"bytes\":5643,\"sha256\":\"74e8e80b1876c3b97b685e944ed55bdd7b07b387f6e20fd4877281f7e79dd97b\"},\"source-inputs/74fdb946ce3b36fd34846f140ef13615bdecf6bc561d1f2d605e2798a8e6d948.bin\":{\"bytes\":56696,\"sha256\":\"74fdb946ce3b36fd34846f140ef13615bdecf6bc561d1f2d605e2798a8e6d948\"},\"source-inputs/799597d715e37bdcfaa1ee238b4f6f160fe72a299d6a8d039ee3ddec16904326.bin\":{\"bytes\":262,\"sha256\":\"799597d715e37bdcfaa1ee238b4f6f160fe72a299d6a8d039ee3ddec16904326\"},\"source-inputs/7ed81103f3d256de131b886e67be458b3205784e3b4af9c495041282391e19db.bin\":{\"bytes\":133486,\"sha256\":\"7ed81103f3d256de131b886e67be458b3205784e3b4af9c495041282391e19db\"},\"source-inputs/83758dc6f15982d5004419ef7d60ef0c455b703fc1c05a809dbf3d3771fd3539.bin\":{\"bytes\":37015,\"sha256\":\"83758dc6f15982d5004419ef7d60ef0c455b703fc1c05a809dbf3d3771fd3539\"},\"source-inputs/840486eb7beef27072ded681778ba27d894a4dadf1515a2937a4e1529e6a1c45.bin\":{\"bytes\":6090,\"sha256\":\"840486eb7beef27072ded681778ba27d894a4dadf1515a2937a4e1529e6a1c45\"},\"source-inputs/8bbf94c86c3be6cf586385861d476b78cb66d19b67fef49ece4f7d68ca428cc3.bin\":{\"bytes\":35446,\"sha256\":\"8bbf94c86c3be6cf586385861d476b78cb66d19b67fef49ece4f7d68ca428cc3\"},\"source-inputs/94dbc890e0fac8dcde6dc3556bcafbdfffa5f8bce09d83e0169fed3ddbfbe5cd.bin\":{\"bytes\":42963,\"sha256\":\"94dbc890e0fac8dcde6dc3556bcafbdfffa5f8bce09d83e0169fed3ddbfbe5cd\"},\"source-inputs/95e54f2fd7f9e76d9028b09c6406c7745068d969817b247e5653470e193d5f47.bin\":{\"bytes\":5980,\"sha256\":\"95e54f2fd7f9e76d9028b09c6406c7745068d969817b247e5653470e193d5f47\"},\"source-inputs/9ca05abf0c722d7573cc26d099940d3f7e3b08bcab462192b584eab4821e40b1.bin\":{\"bytes\":12858,\"sha256\":\"9ca05abf0c722d7573cc26d099940d3f7e3b08bcab462192b584eab4821e40b1\"},\"source-inputs/9f5996a4020a146b441ecdc4340f3c9b88ffca2bb3abca42f421cfed359496e7.bin\":{\"bytes\":20510,\"sha256\":\"9f5996a4020a146b441ecdc4340f3c9b88ffca2bb3abca42f421cfed359496e7\"},\"source-inputs/a513ea7b2abed29b28946bdecc9053297ac41717603fa4e87827daa0a739fff3.bin\":{\"bytes\":313,\"sha256\":\"a513ea7b2abed29b28946bdecc9053297ac41717603fa4e87827daa0a739fff3\"},\"source-inputs/a5b987016eaa570aaa75368f481125e009e5051f762521a0920099229f6b1ba3.bin\":{\"bytes\":1768,\"sha256\":\"a5b987016eaa570aaa75368f481125e009e5051f762521a0920099229f6b1ba3\"},\"source-inputs/a713cca60674546b5e7f0ac5e688551244b3bc4ea3f1670829d20c01160b9459.bin\":{\"bytes\":2005,\"sha256\":\"a713cca60674546b5e7f0ac5e688551244b3bc4ea3f1670829d20c01160b9459\"},\"source-inputs/a8603d6309822a3f93fa4fcb5ada05e2f0f7e29a1b96db64fe6f59ce0c730558.bin\":{\"bytes\":322787,\"sha256\":\"a8603d6309822a3f93fa4fcb5ada05e2f0f7e29a1b96db64fe6f59ce0c730558\"},\"source-inputs/ad26e045ddc5d5c797ca7bc980834b72e7ca21427eae36366fd2e071cd43ed07.bin\":{\"bytes\":3879,\"sha256\":\"ad26e045ddc5d5c797ca7bc980834b72e7ca21427eae36366fd2e071cd43ed07\"},\"source-inputs/b09d26e7781dffdf26001f7f89d85fc1e7866c9d241cde7ecc5277e11950d6e0.bin\":{\"bytes\":10721,\"sha256\":\"b09d26e7781dffdf26001f7f89d85fc1e7866c9d241cde7ecc5277e11950d6e0\"},\"source-inputs/bc40ec075c52d5a7ee4cbdefa22bca1a6caf5d14439f4f9069e383ae9a79857a.bin\":{\"bytes\":63722,\"sha256\":\"bc40ec075c52d5a7ee4cbdefa22bca1a6caf5d14439f4f9069e383ae9a79857a\"},\"source-inputs/c6d5083c7aa9d57dfd88ba088c3cc36bb1994a07cc02af1be0355c3df0281bf7.bin\":{\"bytes\":3306,\"sha256\":\"c6d5083c7aa9d57dfd88ba088c3cc36bb1994a07cc02af1be0355c3df0281bf7\"},\"source-inputs/c83401d8eb321a564145b63c62fe1aefe4e4a3b2b62d4588fe7a847b24255b21.bin\":{\"bytes\":5050,\"sha256\":\"c83401d8eb321a564145b63c62fe1aefe4e4a3b2b62d4588fe7a847b24255b21\"},\"source-inputs/ca2e54ce65083bbe0ab3d47b6878971271765ab35a9dd70725fa345fceed3944.bin\":{\"bytes\":5018,\"sha256\":\"ca2e54ce65083bbe0ab3d47b6878971271765ab35a9dd70725fa345fceed3944\"},\"source-inputs/ca2f1e573307069dee2fdff70ba81f161f48817cd278ad5464b9809cf23ab2c6.bin\":{\"bytes\":37296,\"sha256\":\"ca2f1e573307069dee2fdff70ba81f161f48817cd278ad5464b9809cf23ab2c6\"},\"source-inputs/ccb4dd8b253c50a40267665ca75a3c7d7fa7c24805208d0f432a8d0448123587.bin\":{\"bytes\":19306,\"sha256\":\"ccb4dd8b253c50a40267665ca75a3c7d7fa7c24805208d0f432a8d0448123587\"},\"source-inputs/cd49cdce73d64b096d08b346f171d13c29fd1c40b40e3845383b05c9ac4a0b89.bin\":{\"bytes\":447,\"sha256\":\"cd49cdce73d64b096d08b346f171d13c29fd1c40b40e3845383b05c9ac4a0b89\"},\"source-inputs/ceebae7b8927a3227e5303cf5e0f1f7b34bb542ad7250ac03fbcde36ec2f1508.bin\":{\"bytes\":4,\"sha256\":\"ceebae7b8927a3227e5303cf5e0f1f7b34bb542ad7250ac03fbcde36ec2f1508\"},\"source-inputs/d204c5a8268a0d0f0a1dd162b5e0ab184beee83310bcad643b084deb691f3f49.bin\":{\"bytes\":2743,\"sha256\":\"d204c5a8268a0d0f0a1dd162b5e0ab184beee83310bcad643b084deb691f3f49\"},\"source-inputs/dc251383af4d860c6ae7f995a38df34b224c69366301dc398b666dd87e28ea3a.bin\":{\"bytes\":14963,\"sha256\":\"dc251383af4d860c6ae7f995a38df34b224c69366301dc398b666dd87e28ea3a\"},\"source-inputs/df28729897e8873ad3295b4dd5182805a8162ba11e9dbf1c4f9b7d375a308f4e.bin\":{\"bytes\":1446,\"sha256\":\"df28729897e8873ad3295b4dd5182805a8162ba11e9dbf1c4f9b7d375a308f4e\"},\"source-inputs/e9b94818e0200c62c9a019ebaec692a8d909cf87d7fc140eb0aef5b6c45d3368.bin\":{\"bytes\":20414,\"sha256\":\"e9b94818e0200c62c9a019ebaec692a8d909cf87d7fc140eb0aef5b6c45d3368\"},\"source-inputs/ea89ebf0352140a392c29db196c010e8c715b9f98f774b47e8a25e0ca8d542ba.bin\":{\"bytes\":172416,\"sha256\":\"ea89ebf0352140a392c29db196c010e8c715b9f98f774b47e8a25e0ca8d542ba\"},\"source-inputs/ef8fe89aa7dbff4ee03f9d5762d2736a3648d9e48e97ad5df7bec615676f04ae.bin\":{\"bytes\":61783,\"sha256\":\"ef8fe89aa7dbff4ee03f9d5762d2736a3648d9e48e97ad5df7bec615676f04ae\"},\"source-inputs/f1ca5d9370267a0b62e706ba1e6b20bcbcaf5bf4134508a6a81be599ebcfbd98.bin\":{\"bytes\":5095,\"sha256\":\"f1ca5d9370267a0b62e706ba1e6b20bcbcaf5bf4134508a6a81be599ebcfbd98\"},\"source-inputs/f1fddafc3e92781c40d8ae8e9dd0327161b90982c6dee0b22bda50bad47bc837.bin\":{\"bytes\":5275,\"sha256\":\"f1fddafc3e92781c40d8ae8e9dd0327161b90982c6dee0b22bda50bad47bc837\"},\"source-inputs/f2446f5e097bdf99ce39f2e10230e74caad1b20a1bc7d1b359071780964875a2.bin\":{\"bytes\":33870,\"sha256\":\"f2446f5e097bdf99ce39f2e10230e74caad1b20a1bc7d1b359071780964875a2\"},\"source-inputs/f2e5733b34e426f89cfa6854c9605843aabb1ab9d24baba74d0dd229b8c5621c.bin\":{\"bytes\":158235,\"sha256\":\"f2e5733b34e426f89cfa6854c9605843aabb1ab9d24baba74d0dd229b8c5621c\"},\"source-inputs/fa91a644b8743493ed6ed8f29da966494983cf5eed7300faa715ee4e08c7212e.bin\":{\"bytes\":52536,\"sha256\":\"fa91a644b8743493ed6ed8f29da966494983cf5eed7300faa715ee4e08c7212e\"},\"source-inputs/faf53148ed34cd7b3a46eedf391f7810a686f9fd33dfd1caf296619d3356f659.bin\":{\"bytes\":5267,\"sha256\":\"faf53148ed34cd7b3a46eedf391f7810a686f9fd33dfd1caf296619d3356f659\"},\"source-inputs/fc8351573033357bf16d440ba4b402efab792128cd1abd20205f1c97d338920c.bin\":{\"bytes\":18729,\"sha256\":\"fc8351573033357bf16d440ba4b402efab792128cd1abd20205f1c97d338920c\"},\"source-inputs/fe17ab7f1a71be7b47206ea2a12eb6b102f2022376561bb492728c432d169688.bin\":{\"bytes\":1513726,\"sha256\":\"fe17ab7f1a71be7b47206ea2a12eb6b102f2022376561bb492728c432d169688\"}},\"fixed_inputs\":{\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/compatibility/pytorch-official-wheel-members.json\":{\"bytes\":2227036,\"mode\":384,\"sha256\":\"0e5377c5bd2767e35bfbcb81346dbc522ad9864e0d2d68b6a3705e0befd042f0\"},\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tests/pinned_reference_custody.py\":{\"bytes\":52536,\"mode\":384,\"sha256\":\"fa91a644b8743493ed6ed8f29da966494983cf5eed7300faa715ee4e08c7212e\"},\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/overlap_view_vjp167_reference_v1/reference-contract.json\":{\"bytes\":22057,\"mode\":384,\"sha256\":\"54cec49c51e6396f14ee48ba813b1665d86cdf8dafc1b8bdef3a506c56a0c089\"},\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/overlap_view_vjp167_reference_v1/reference.py\":{\"bytes\":10190,\"mode\":384,\"sha256\":\"0f59afeeb241d7a2cf5de4ccf87310082d2775a49b81293943a57797fa226a81\"},\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/parameterized_elu_layout_f32/qualify.py\":{\"bytes\":37015,\"mode\":384,\"sha256\":\"83758dc6f15982d5004419ef7d60ef0c455b703fc1c05a809dbf3d3771fd3539\"},\"/home/qq/heptatorch-work/20261210-96be4b2d/overlap-view-vjp167-fixed48-reference-v1/failure.json\":{\"bytes\":2441,\"mode\":384,\"sha256\":\"bdfbff68af5089962bb2b88088911c90dff85bfc9d47c858d8e2ec357c475396\"},\"/home/qq/heptatorch-work/20261210-96be4b2d/overlap-view-vjp167-fixed48-reference-v1/oracle-provenance.json\":{\"bytes\":5847,\"mode\":384,\"sha256\":\"e1ad638349ef3fe487fb92ff39fd674104b62dd54bff2314373af3aabd8e205b\"},\"/home/qq/heptatorch-work/20261210-96be4b2d/overlap-view-vjp167-fixed48-reference-v1/process-progress.jsonl\":{\"bytes\":400,\"mode\":384,\"sha256\":\"eb7cfea68a82d9457cb78af748579727c0250d422dc9d8ee85059c21b9862e6b\"},\"/home/qq/heptatorch-work/20261210-96be4b2d/overlap-view-vjp167-fixed48-reference-v1/reference-capsule/reference-inputs.json\":{\"bytes\":17144,\"mode\":384,\"sha256\":\"c9155776a1a14a6bdd500c1bdfba206022461bebbb05e3d24b9fc501363b05ef\"},\"/home/qq/heptatorch-work/20261210-96be4b2d/overlap-view-vjp167-fixed48-reference-v1/reference-capsule/torch-import.stderr\":{\"bytes\":0,\"mode\":384,\"sha256\":\"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855\"},\"/home/qq/heptatorch-work/20261210-96be4b2d/overlap-view-vjp167-fixed48-reference-v1/reference-capsule/torch-import.stdout\":{\"bytes\":0,\"mode\":384,\"sha256\":\"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855\"},\"/home/qq/heptatorch-work/20261210-96be4b2d/overlap-view-vjp167-fixed48-reference-v1/source-admission.json\":{\"bytes\":3435,\"mode\":384,\"sha256\":\"1527f9009c53077050f331542f070a9b210518bffd3c3608d0cb7f0d43bcd22a\"},\"/home/qq/heptatorch-work/20261210-96be4b2d/overlap-view-vjp167-fixed48-reference-v1/source-input-manifest.json\":{\"bytes\":23960,\"mode\":384,\"sha256\":\"a15276f7ddcc99adb626055240c0a7c3bf2a05801bb9b894b2636a6e560dc044\"},\"/home/qq/heptatorch-work/20261210-96be4b2d/overlap-view-vjp167-installed-mirror-census-after-fenced18f4b-v3/census-controller.py\":{\"bytes\":47189,\"mode\":384,\"sha256\":\"fe3a4ad9a86c67c444fdd565b86c08bf6d12daa3932c6b6c028c400e47472fb9\"},\"/home/qq/heptatorch-work/20261210-96be4b2d/overlap-view-vjp167-installed-mirror-census-after-fenced18f4b-v3/current-missing-candidates.json\":{\"bytes\":61951,\"mode\":384,\"sha256\":\"2a0d04d7b7d50fb2bb44c9a56aab220223d856209930f33a9e0482d427af7f64\"},\"/home/qq/heptatorch-work/20261210-96be4b2d/overlap-view-vjp167-installed-mirror-census-after-fenced18f4b-v3/current-target-census.json\":{\"bytes\":11283561,\"mode\":384,\"sha256\":\"8f75157d9c50325a2e4bef32c610670d808bcbdfec5bebeda0b5039d2c1aa3be\"},\"/home/qq/heptatorch-work/20261210-96be4b2d/overlap-view-vjp167-installed-mirror-census-after-fenced18f4b-v3/failed-reference-census.json\":{\"bytes\":58011,\"mode\":384,\"sha256\":\"9d8736bd4f7f94cb8894c512b59bab9d07f416b0e97fbd1375822881e53439b6\"},\"/home/qq/heptatorch-work/20261210-96be4b2d/overlap-view-vjp167-installed-mirror-census-after-fenced18f4b-v3/input-inventory.json\":{\"bytes\":6244,\"mode\":384,\"sha256\":\"e1ab2921ad1b0fc6efdb725e45255075d269087fff889a13ecec7655a2a689fb\"},\"/home/qq/heptatorch-work/20261210-96be4b2d/overlap-view-vjp167-installed-mirror-census-after-fenced18f4b-v3/original-archive-identities.json\":{\"bytes\":3329,\"mode\":384,\"sha256\":\"0d674f795c79b9844153a6d87c7c2178d3e04c0be3ec8102e9c946601c896e47\"},\"/home/qq/heptatorch-work/20261210-96be4b2d/overlap-view-vjp167-installed-mirror-census-after-fenced18f4b-v3/report.json\":{\"bytes\":4561,\"mode\":384,\"sha256\":\"090d98a8b3f8548a5337a690edd3a3307d7b8bb61cd870d74664d2d64a44f744\"},\"/home/qq/heptatorch-work/20261210-96be4b2d/overlap-view-vjp167-installed-mirror-census-after-fenced18f4b-v3/transport-index.json\":{\"bytes\":9641,\"mode\":384,\"sha256\":\"2f95157cae9e689019166a1fbff87e624a3304e8981df145e7927b4a1db06c64\"},\"/home/qq/heptatorch-work/20261210-96be4b2d/parallel-v3/strict-oracle.lock\":{\"bytes\":0,\"mode\":384,\"sha256\":\"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855\"},\"/home/qq/heptatorch-work/20261210-96be4b2d/wide-data-alias-installed-archive-readonly-inspection-v1/member-index.json\":{\"bytes\":6729253,\"mode\":384,\"sha256\":\"e23af590544528fa91eac690f089a9018e725315d3f81e960f3a741b64d6401c\"},\"/usr/bin/python3.14\":{\"bytes\":7477160,\"mode\":493,\"sha256\":\"52e0a13e60a981d8c4b6478be2ba5176f69da07948a056bf49cf6f077e30cb41\"}},\"input_scope\":{\"actual_census_outputs\":8,\"base_sources\":16,\"original_failed_payloads\":90,\"total_fixed_sources\":24},\"multilink_full_inputs\":{\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/build/pytorch-reference-installed.tar.zst\":{\"metadata\":{\"acl_sha256\":\"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855\",\"gid\":1000,\"link_count\":2,\"metadata_platform\":\"linux\",\"mode\":384,\"uid\":1000,\"xattr_names\":[],\"xattr_sha256\":{}},\"mode\":384,\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/build/pytorch-reference-installed.tar.zst\",\"sha256\":\"306c8745d44eb5f4f84764d3e97440c45fe8b9035b3723dc81248ff14173d4d5\",\"size\":209368927,\"version\":\"66306:87954668:209368927:1797156764720359276:1797214841615547146\"},\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/build/pytorch-reference-wheel.whl\":{\"metadata\":{\"acl_sha256\":\"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855\",\"gid\":1000,\"link_count\":4,\"metadata_platform\":\"linux\",\"mode\":384,\"uid\":1000,\"xattr_names\":[],\"xattr_sha256\":{}},\"mode\":384,\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/build/pytorch-reference-wheel.whl\",\"sha256\":\"0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3\",\"size\":209530490,\"version\":\"66306:87959157:209530490:1796827375003091696:1796888217948388729\"}},\"no_original_output_mutation\":true,\"no_repair\":false,\"original_archive_metadata\":{\"bytes\":209368927,\"gid\":1000,\"mode\":384,\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/build/pytorch-reference-installed.tar.zst\",\"sha256\":\"306c8745d44eb5f4f84764d3e97440c45fe8b9035b3723dc81248ff14173d4d5\",\"uid\":1000,\"version\":\"66306:87954668:209368927:1797156764720359276:1797156769664052035\"},\"original_failed_job\":\"1a273fc795e-10ced-17e6e\",\"original_member_index\":{\"metadata\":{\"acl_sha256\":\"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855\",\"gid\":1000,\"link_count\":1,\"metadata_platform\":\"linux\",\"mode\":384,\"uid\":1000,\"xattr_names\":[],\"xattr_sha256\":{}},\"mode\":384,\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/wide-data-alias-installed-archive-readonly-inspection-v1/member-index.json\",\"sha256\":\"e23af590544528fa91eac690f089a9018e725315d3f81e960f3a741b64d6401c\",\"size\":6729253,\"version\":\"66306:95607485:6729253:1797183762857590384:1797183762857590384\"},\"out\":\"/home/qq/heptatorch-work/20261210-96be4b2d/overlap-view-vjp167-installed-missing179-file-entry-restoration-v3\",\"prior_fenced_unobserved\":{\"ROOT\":{\"bytes\":2616,\"git_blob_sha1\":\"9c8918a2ade9838701bfe9f682b1bb44a8ee04b1\",\"sha256\":\"fa3a042d4b016d38f1de8f60be90f4e7a58c9726cc26f9fd348180d5ba4364f1\"},\"business_effects_reverted\":false,\"current_process_quiescence_verified\":false,\"future_original_launch_fenced\":true,\"historical_execution_outcome\":\"unknown\",\"original_job_id\":\"1a274876ef5-10ced-18f4b\",\"original_request_canonical_sha256\":\"c359dee94d2ac083d8252116b06e20cb26dcb75388b1fb20a6e007c76cde64ca\",\"original_request_digest\":\"6b5f882b5450db1dca5a38e535ba6b083e9a6aa74eb818ff643cbdd520f5b9c0\",\"original_request_must_not_be_replayed\":true},\"repository\":\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch\",\"restoration_request\":\"current192d6-missing-files-only-no-replace-after-original18f4b-future-fence\",\"root_failure_closure\":{\"bytes\":6384,\"git_blob_sha1\":\"367082d9feacaea7fbcee1b278debc609e03a98c\",\"sha256\":\"8a7c76e7c1f9387526548f618c22b5b64a391a6df6f23cdaa4277bb1cf26c8f8\"},\"schema\":\"scope-overlap167-installed-mirror-missing179-after-fenced18f4b-restoration-config-v2\",\"statements\":{\"archive_link_counts_untouched\":[4,2],\"current_target_must_equal_complete192d6\":true,\"new_directories\":0,\"partial_transitions_preserved\":true,\"prior18f4b_historical_UNKNOWN_preserved\":true,\"prior18f4b_not_replayed\":true,\"reference_not_reexecuted\":true,\"retained_file_identity_changes\":0,\"whole_original_archive_required\":true},\"static_revision\":\"v2_current192d6_eight_full_identities_original17e6e_and18f4b_history_retained\",\"strict_lock\":\"/home/qq/heptatorch-work/20261210-96be4b2d/parallel-v3/strict-oracle.lock\",\"target\":\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/build/pytorch-reference-installed\"}")
B=Path(CFG['B']);R=Path(CFG['repository']);target=Path(CFG['target']);out=Path(CFG['out'])
ANCHOR=Path(CFG['anchor']);ANCHOR_SHA=CFG['anchor_sha256'];ROOT_NAME='pytorch-reference-installed'
FIXED_INPUTS={p:(r['bytes'],r['sha256'])for p,r in CFG['fixed_inputs'].items()}
READS={};OUTPUT_CREATED=False;PUBLISHED_NAMES=[];PENDING_PUBLICATION=None
BASE_INPUT_PATHS=set(CFG['base_inputs']);CENSUS_INPUTS=CFG['census_inputs'];census_out=Path(CFG['census_output'])
archive=Path(CFG['archive']);ARCHIVE_BYTES=CFG['archive_current']['size'];ARCHIVE_SHA=CFG['archive_current']['sha256'];ARCHIVE_VERSION=CFG['archive_current']['version']
ORIGINAL_FAILURE_JOB=CFG['original_failed_job']
def need(x,m):
 if not x:raise ValueError(m)
def signature(s):return(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
def absent(p):
 try:p.lstat()
 except FileNotFoundError:return True
 return False
def encoded(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,raw):
 fd=os.open(p,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
 with os.fdopen(fd,'wb')as f:f.write(raw);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==raw and stat.S_IMODE(p.stat().st_mode)==0o600,'exact new inspection file')
 return dict(path=str(p),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),mode=0o600)
def read_pinned(path,pin):
 p=Path(path);before=p.lstat()
 need(stat.S_ISREG(before.st_mode)and before.st_nlink==1 and p.resolve()==p,"regular fixed original input "+str(p))
 raw=p.read_bytes();after=p.lstat()
 need(signature(before)==signature(after)and len(raw)==pin[0]and hashlib.sha256(raw).hexdigest()==pin[1],"complete unchanged original input "+str(p))
 row=dict(bytes=len(raw),sha256=pin[1],mode=stat.S_IMODE(before.st_mode),signature=[str(x)for x in signature(before)])
 need(str(p)not in READS or READS[str(p)]==row,"unchanged fixed source identity")
 READS[str(p)]=row;return raw
def read_execution_entry():
 need(len(sys.argv)==3 and sys.orig_argv==[CFG["executable"],"-I","-S","-B",*sys.argv],"exact real file entry argv")
 path=Path(sys.argv[0]);digest=sys.argv[1];size_text=sys.argv[2]
 need(path==Path("/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/root-current192d6-missing179-restoration-file-entry-v3.py") and path.resolve(strict=True)==path,"one exact independent execution source path")
 need(len(digest)==64 and all(c in "0123456789abcdef"for c in digest)and size_text.isascii()and size_text.isdecimal()and str(int(size_text))==size_text,"canonical independent execution source pin")
 size=int(size_text);need(0<size<=131072,"bounded complete execution source")
 fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW|os.O_CLOEXEC)
 try:
  before=os.fstat(fd)
  need(stat.S_ISREG(before.st_mode)and before.st_nlink==1 and stat.S_IMODE(before.st_mode)==0o600 and before.st_uid==before.st_gid==1000,"private single-link execution source")
  with os.fdopen(os.dup(fd),"rb")as stream:body=stream.read(size+1)
  after=os.fstat(fd);named=path.lstat()
  need(signature(before)==signature(after)==signature(named)and before.st_uid==after.st_uid==named.st_uid and before.st_gid==after.st_gid==named.st_gid,"same unchanged execution source descriptor and pathname")
  need(len(body)==size and hashlib.sha256(body).hexdigest()==digest,"complete execution source bytes")
  return body,dict(path=str(path),bytes=size,sha256=digest,mode=0o600,uid=before.st_uid,gid=before.st_gid,signature=[str(x)for x in signature(before)])
 finally:os.close(fd)
def target_fact():
 try:s=target.lstat()
 except FileNotFoundError:return dict(path=str(target),state="absent")
 return dict(path=str(target),state="present",kind="directory"if stat.S_ISDIR(s.st_mode)else"symlink"if stat.S_ISLNK(s.st_mode)else"other",signature=[str(x)for x in signature(s)])
def current_facts(s):
 kind="directory"if stat.S_ISDIR(s.st_mode)else"regular"if stat.S_ISREG(s.st_mode)else"symlink"if stat.S_ISLNK(s.st_mode)else"other"
 return dict(kind=kind,mode=stat.S_IMODE(s.st_mode),uid=s.st_uid,gid=s.st_gid,links=s.st_nlink,bytes=s.st_size,signature=[str(x)for x in signature(s)])
def current_census(expected,dirs):
 directories={};files={};extra_entries=[]
 base=target.parent;bs=base.lstat()
 need(stat.S_ISDIR(bs.st_mode)and base.resolve()==base,"fixed target parent is a real directory")
 def parent_problem(name):
  for parent in PurePosixPath(name).parents:
   key=str(parent)
   if key==".":continue
   row=directories[key]
   if row["status"]=="missing":return("missing_parent",key)
   if row["status"]=="blocked"or row["actual"]["kind"]!="directory":return("unsafe_parent",key)
  return None
 def open_parent(name):
  parts=PurePosixPath(name).parts
  fd=os.open(base,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
  try:
   need(signature(os.fstat(fd))==signature(bs),"stable fixed parent descriptor")
   for i,part in enumerate(parts[:-1]):
    rel="/".join(parts[:i+1]);row=directories[rel]
    need(row["actual"]is not None and row["actual"]["kind"]=="directory","open only current expected parent directories")
    nxt=os.open(part,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW,dir_fd=fd)
    os.close(fd);fd=nxt
    need([str(x)for x in signature(os.fstat(fd))]==row["actual"]["signature"],"complete parent descriptor remains identical")
   return fd
  except BaseException:
   os.close(fd);raise
 for name in sorted(dirs,key=lambda x:(len(PurePosixPath(x).parts),x)):
  wanted={k:dirs[name][k]for k in("mode","uid","gid")}
  problem=parent_problem(name)
  if problem:
   directories[name]=dict(status="missing"if problem[0]=="missing_parent"else"blocked",reason=problem[0],parent=problem[1],expected=wanted,actual=None);continue
  fd=open_parent(name)
  try:
   try:s=os.stat(PurePosixPath(name).name,dir_fd=fd,follow_symlinks=False)
   except FileNotFoundError:
    directories[name]=dict(status="missing",reason="absent",expected=wanted,actual=None);continue
   actual=current_facts(s)
   equal=actual["kind"]=="directory"and all(actual[k]==wanted[k]for k in wanted)
   directories[name]=dict(status="matching"if equal else"mismatch",reason=None if equal else"type_mode_or_owner",expected=wanted,actual=actual)
  finally:os.close(fd)
 for name,wanted in sorted(expected.items()):
  want=dict(bytes=wanted["bytes"],sha256=wanted["sha256"],mode=wanted["mode"]&~0o022)
  problem=parent_problem(name)
  if problem:
   files[name]=dict(status="missing"if problem[0]=="missing_parent"else"blocked",reason=problem[0],parent=problem[1],expected=want,actual=None,whole_payload_read=False);continue
  fd=open_parent(name)
  try:
   leaf=PurePosixPath(name).name
   try:s=os.stat(leaf,dir_fd=fd,follow_symlinks=False)
   except FileNotFoundError:
    files[name]=dict(status="missing",reason="absent",expected=want,actual=None,whole_payload_read=False);continue
   actual=current_facts(s)
   if actual["kind"]!="regular"or s.st_size!=want["bytes"]:
    files[name]=dict(status="mismatch",reason="type"if actual["kind"]!="regular"else"size",expected=want,actual=actual,whole_payload_read=False);continue
   digest=hashlib.sha256();total=0
   source=os.open(leaf,os.O_RDONLY|os.O_NOFOLLOW,dir_fd=fd)
   with os.fdopen(source,"rb")as stream:
    need(signature(os.fstat(stream.fileno()))==signature(s),"exact current file descriptor")
    while True:
     block=stream.read(1024*1024)
     if not block:break
     total+=len(block);need(total<=want["bytes"],"bounded current immutable file read");digest.update(block)
    need(total==s.st_size and signature(os.fstat(stream.fileno()))==signature(s)and signature(os.stat(leaf,dir_fd=fd,follow_symlinks=False))==signature(s),"whole current file stable")
   actual["sha256"]=digest.hexdigest()
   same=actual["sha256"]==want["sha256"]and actual["mode"]==want["mode"]
   files[name]=dict(status="matching"if same else"mismatch",reason=None if same else"hash_or_mode",expected=want,actual=actual,whole_payload_read=True,archive_owner_matches=(s.st_uid==s.st_gid==1000))
  finally:os.close(fd)
 known=set(expected)|set(dirs)
 for name,row in sorted(directories.items()):
  if row["actual"]is None or row["actual"]["kind"]!="directory":continue
  fd=open_parent(name)
  try:
   leaf=PurePosixPath(name).name
   child=os.open(leaf,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW,dir_fd=fd)
   try:
    need([str(x)for x in signature(os.fstat(child))]==row["actual"]["signature"],"stable expected directory before full entry census")
    names=[]
    with os.scandir(child)as entries:
     for ent in entries:
      need(len(names)<78873,"bounded complete target directory entry census")
      names.append(ent.name)
    for child_name in sorted(names):
     rel=name+"/"+child_name
     if rel in known:continue
     need(len(extra_entries)<65536,"bounded complete extra-entry census")
     ent=os.stat(child_name,dir_fd=child,follow_symlinks=False)
     extra_entries.append(dict(name=rel,actual=current_facts(ent),excluded_original_RECORD=(rel==ROOT_NAME+"/torch-2.15.0+cpu.dist-info/RECORD"),payload_or_subtree_read=False))
    need([str(x)for x in signature(os.fstat(child))]==row["actual"]["signature"]and [str(x)for x in signature(os.stat(leaf,dir_fd=fd,follow_symlinks=False))]==row["actual"]["signature"],"stable expected directory after full entry census")
   finally:os.close(child)
  finally:os.close(fd)
 need(signature(base.lstat())==signature(bs),"target parent unchanged through current census")
 need(set(files)==set(expected)and set(directories)==set(dirs),"complete exact current 12567/770 path coverage")
 states=("matching","missing","mismatch","blocked")
 counts=dict(files={k:sum(r["status"]==k for r in files.values())for k in states},directories={k:sum(r["status"]==k for r in directories.values())for k in states},extra_entries=len(extra_entries),whole_payload_files=sum(r["whole_payload_read"]for r in files.values()),whole_payload_bytes=sum(r["actual"]["bytes"]for r in files.values()if r["whole_payload_read"]))
 need(sum(counts["files"].values())==12567 and sum(counts["directories"].values())==770,"exact all-path census denominators")
 return dict(files=files,directories=directories,extra_entries=extra_entries,counts=counts,extra_payload_or_subtrees_read=False,parent_signature=[str(x)for x in signature(bs)])
def transport(label,raw,source_path):
 need(label in("original-member-index","current-target-census")and 0<len(raw)<=64*1024*1024,"bounded exact metadata transport domain")
 compressed=zlib.compress(raw,9)
 dec=zlib.decompressobj();restored=dec.decompress(compressed,len(raw)+1)
 need(dec.eof and not dec.unused_data and not dec.unconsumed_tail and restored==raw,"complete bounded lossless metadata roundtrip")
 compressed_pin=put(out/(label+".zlib"),compressed)
 encoded_compressed=base64.b64encode(compressed);parts=[]
 for offset in range(0,len(encoded_compressed),60000):
  block=encoded_compressed[offset:offset+60000]
  pin=put(out/(label+"-part-%04d.b64"%(offset//60000)),block)
  pin.update(offset=offset,ordinal=offset//60000);parts.append(pin)
 whole=b"".join(Path(p["path"]).read_bytes()for p in parts)
 need(whole==encoded_compressed and base64.b64decode(whole,validate=True)==compressed,"all physical encoded metadata parts reconstruct exact compressed bytes")
 return dict(label=label,source_path=str(source_path),raw_bytes=len(raw),raw_sha256=hashlib.sha256(raw).hexdigest(),compression="zlib",compressed=compressed_pin,base64_bytes=len(whole),base64_sha256=hashlib.sha256(whole).hexdigest(),parts=parts,whole_roundtrip=True)

def hash_multilink_original(path,pin):
 p=Path(path);before=p.lstat()
 need(p.resolve(strict=True)==p and stat.S_ISREG(before.st_mode),"exact original archive path")
 version=":".join(str(x)for x in(before.st_dev,before.st_ino,before.st_size,before.st_mtime_ns,before.st_ctime_ns))
 need(version==pin["version"]and before.st_size==pin["size"]and stat.S_IMODE(before.st_mode)==pin["mode"],"whole original archive identity")
 need(before.st_nlink==pin["metadata"]["link_count"]and before.st_uid==pin["metadata"]["uid"]and before.st_gid==pin["metadata"]["gid"],"original archive links and ownership preserved")
 descriptor=os.open(p,os.O_RDONLY|os.O_NOFOLLOW);digest=hashlib.sha256();total=0
 with os.fdopen(descriptor,"rb")as stream:
  need(signature(os.fstat(stream.fileno()))==signature(before),"exact original archive descriptor")
  while True:
   block=stream.read(1024*1024)
   if not block:break
   total+=len(block);need(total<=pin["size"],"bounded whole original archive read");digest.update(block)
  need(total==pin["size"]and digest.hexdigest()==pin["sha256"],"whole original archive bytes")
  need(signature(os.fstat(stream.fileno()))==signature(before),"archive descriptor unchanged")
 need(signature(p.lstat())==signature(before),"archive path unchanged")
 return dict(path=str(p),bytes=total,sha256=digest.hexdigest(),version=version,actual=current_facts(before),read_only=True)

def failed_reference_census():
 root=Path(CFG["failed_output"]);wanted=CFG["failed_output_expected_payloads"]
 need(root.resolve(strict=True)==root and stat.S_ISDIR(root.lstat().st_mode),"original failed output directory")
 original=root.lstat();files={};directories={}
 root_fd=os.open(root,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
 def visit(fd,relative):
  before=os.fstat(fd);need(stat.S_ISDIR(before.st_mode),"failed output real directory")
  need(len(directories)<128,"bounded failed output directory count")
  directories[relative]=current_facts(before);names=sorted(os.listdir(fd))
  need(len(names)<=512 and len(set(names))==len(names),"bounded unique failed output entries")
  for name in names:
   need(name not in("","..",".")and "/"not in name,"literal failed output child")
   rel=name if relative=="."else relative+"/"+name
   state=os.stat(name,dir_fd=fd,follow_symlinks=False)
   if stat.S_ISDIR(state.st_mode):
    child=os.open(name,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW,dir_fd=fd)
    try:
     need(signature(os.fstat(child))==signature(state),"exact failed child directory")
     visit(child,rel)
     need(signature(os.stat(name,dir_fd=fd,follow_symlinks=False))==signature(state),"failed child path unchanged")
    finally:os.close(child)
   else:
    need(stat.S_ISREG(state.st_mode)and rel in wanted,"only original expected ordinary failed output files")
    pin=wanted[rel];need(state.st_size==pin["bytes"],"original failed output extent")
    digest=hashlib.sha256();total=0;source=os.open(name,os.O_RDONLY|os.O_NOFOLLOW,dir_fd=fd)
    with os.fdopen(source,"rb")as stream:
     need(signature(os.fstat(stream.fileno()))==signature(state),"exact failed output descriptor")
     while True:
      block=stream.read(1024*1024)
      if not block:break
      total+=len(block);need(total<=pin["bytes"],"bounded failed output read");digest.update(block)
     need(signature(os.fstat(stream.fileno()))==signature(state),"failed output descriptor unchanged")
    need(total==pin["bytes"]and digest.hexdigest()==pin["sha256"],"whole original failed output bytes")
    need(signature(os.stat(name,dir_fd=fd,follow_symlinks=False))==signature(state),"failed output path unchanged")
    files[rel]=dict(actual=current_facts(state),bytes=total,sha256=digest.hexdigest(),whole_payload_read=True)
  need(signature(os.fstat(fd))==signature(before)and sorted(os.listdir(fd))==names,"complete failed directory unchanged")
 try:
  need(signature(os.fstat(root_fd))==signature(original),"exact original failed root")
  visit(root_fd,".")
 finally:os.close(root_fd)
 need(signature(root.lstat())==signature(original),"whole failed root identity unchanged")
 need(set(files)==set(wanted)and len(files)==90,"all90 original failed files, no new outputs")
 return dict(path=str(root),files=files,directories=directories,files_count=len(files),directories_count=len(directories),payload_bytes=sum(x["bytes"]for x in files.values()),source_failed_job=CFG["original_failed_job"],no_writes=True)

def stage_missing_archive(expected,dirs,byname,missing,stage):
 s=archive.lstat()
 need(stat.S_ISREG(s.st_mode)and s.st_nlink==CFG["archive_current"]["metadata"]["link_count"]==2 and s.st_size==ARCHIVE_BYTES and stat.S_IMODE(s.st_mode)==0o600 and s.st_uid==s.st_gid==1000 and archive.resolve()==archive,"exact original two-link archive, no link or mode mutation")
 version=":".join(str(x)for x in(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns))
 need(version==ARCHIVE_VERSION,"original immutable archive version")
 chosen={name:i for i,name in enumerate(sorted(missing))}
 staged={};seen=set();regular=directories=payload_bytes=0
 fd=os.open(archive,os.O_RDONLY|os.O_NOFOLLOW)
 with os.fdopen(fd,"rb")as stream:
  need(signature(os.fstat(stream.fileno()))==signature(s),"exact original archive descriptor")
  need(hashlib.file_digest(stream,"sha256").hexdigest()==ARCHIVE_SHA,"whole original archive before staging")
  stream.seek(0)
  with tarfile.open(fileobj=stream,mode="r|*",ignore_zeros=True)as tar:
   for member in tar:
    original=member.name;name=original[2:]if original.startswith("./")else original;path=PurePosixPath(name)
    need(name and not path.is_absolute()and ".."not in path.parts and str(path)==name.rstrip("/")and "\\"not in name and path.parts[0]==ROOT_NAME,"exact safe original archive name")
    name=str(path);need(name in byname and name not in seen,"complete unique pinned archive name");seen.add(name)
    prior=byname[name]
    need(member.mode&~0o777==0 and member.uid==member.gid==1000 and not member.issparse(),"ordinary original member metadata")
    need(original==prior["original_name"]and member.mode==prior["mode"]and member.size==prior["bytes"]and member.uid==prior["uid"]and member.gid==prior["gid"],"complete original archive row metadata")
    if member.isdir():
     need(name in dirs and prior["kind"]=="directory"and member.size==0,"original required directory only")
     directories+=1;continue
    need(member.isfile()and name in expected and prior["kind"]=="regular","only original ordinary file payloads")
    wanted=expected[name]
    need(member.size==wanted["bytes"]and member.mode==(wanted["mode"]&~0o022),"exact immutable extent and installed mode")
    source=tar.extractfile(member);need(source is not None,"whole original payload stream")
    destination=stage/("%04d.payload"%chosen[name])if name in chosen else None
    writer=None
    if destination is not None:
     descriptor=os.open(destination,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
     writer=os.fdopen(descriptor,"wb")
    digest=hashlib.sha256();actual=0
    try:
     with source:
      while True:
       block=source.read(1024*1024)
       if not block:break
       actual+=len(block);need(actual<=member.size,"bounded complete original payload")
       digest.update(block)
       if writer is not None:need(writer.write(block)==len(block),"complete staged write")
     need(actual==member.size and digest.hexdigest()==wanted["sha256"]==prior["sha256"]==prior["logical_sha256"],"full original payload equals both fixed sources")
     if writer is not None:
      writer.flush();os.fchmod(writer.fileno(),member.mode);os.fsync(writer.fileno())
    finally:
     if writer is not None:writer.close()
    if destination is not None:
     rawstat=destination.lstat()
     need(stat.S_ISREG(rawstat.st_mode)and rawstat.st_nlink==1 and rawstat.st_uid==rawstat.st_gid==1000 and rawstat.st_size==wanted["bytes"]and stat.S_IMODE(rawstat.st_mode)==member.mode,"new stage regular file identity")
     with destination.open("rb")as check:
      need(signature(os.fstat(check.fileno()))==signature(rawstat)and hashlib.file_digest(check,"sha256").hexdigest()==wanted["sha256"]and signature(os.fstat(check.fileno()))==signature(rawstat),"whole staged payload readback")
     need(signature(destination.lstat())==signature(rawstat),"staged path unchanged")
     staged[name]=dict(path=str(destination),actual=current_facts(rawstat),sha256=wanted["sha256"])
    regular+=1;payload_bytes+=actual
  need(signature(os.fstat(stream.fileno()))==signature(s)and signature(archive.lstat())==signature(s),"archive stable through all original payloads")
  stream.seek(0);need(hashlib.file_digest(stream,"sha256").hexdigest()==ARCHIVE_SHA,"whole original archive after staging")
 need(signature(archive.lstat())==signature(s),"original archive remains unchanged")
 need(seen==set(byname)and len(seen)==13337 and regular==12567 and directories==770 and payload_bytes==751277549,"all original archive members and payloads checked")
 need(set(staged)==set(missing)and len(staged)==179 and sum(expected[n]["bytes"]for n in staged)==667696580,"only the exact missing file set staged")
 return staged,dict(members=len(seen),regular_payloads=regular,directories=directories,payload_bytes=payload_bytes,archive_sha256=ARCHIVE_SHA,archive_version=version)

def fixed_directory(actual,prior,entries_may_change):
 got=current_facts(actual)
 if not entries_may_change:
  need(got==prior,"complete untouched directory identity")
 else:
  need(got["kind"]==prior["kind"]=="directory"and all(got[k]==prior[k]for k in("mode","uid","gid","links"))and got["signature"][:4]==prior["signature"][:4],"existing directory inode/type/permissions/owner/link count retained")

def open_target_parent(name,before,changed):
 base=target.parent;parts=PurePosixPath(name).parts
 fd=os.open(base,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
 try:
  need([str(x)for x in signature(os.fstat(fd))]==before["parent_signature"],"unchanged installed parent directory")
  for i,part in enumerate(parts[:-1]):
   rel="/".join(parts[:i+1]);prior=before["directories"][rel]
   need(prior["status"]=="matching","all original parents were already present")
   nxt=os.open(part,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW,dir_fd=fd)
   os.close(fd);fd=nxt;fixed_directory(os.fstat(fd),prior["actual"],rel in changed)
  return fd
 except BaseException:
  os.close(fd);raise

def publish_missing(staged,missing,before,stage):
 global PENDING_PUBLICATION
 library=ctypes.CDLL(None,use_errno=True)
 move=library.renameat2
 move.argtypes=(ctypes.c_int,ctypes.c_char_p,ctypes.c_int,ctypes.c_char_p,ctypes.c_uint)
 move.restype=ctypes.c_int
 stage_fd=os.open(stage,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
 changed=set();receipts=[]
 try:
  for ordinal,name in enumerate(sorted(missing)):
   item=staged[name];source_name=Path(item["path"]).name;leaf=PurePosixPath(name).name
   parent_name=str(PurePosixPath(name).parent)
   fd=open_target_parent(name,before,changed)
   source_fd=None
   try:
    source_fd=os.open(source_name,os.O_RDONLY|os.O_NOFOLLOW,dir_fd=stage_fd)
    source_stat=os.fstat(source_fd)
    need(current_facts(source_stat)==item["actual"],"complete unchanged staged file before publication")
    try:os.stat(leaf,dir_fd=fd,follow_symlinks=False)
    except FileNotFoundError:pass
    else:raise ValueError("original missing destination now exists: "+name)
    PENDING_PUBLICATION=dict(ordinal=ordinal,name=name,destination=str(target.parent/name),stage=item,expected=missing[name]["expected"],before_status="missing",operation="renameat2_RENAME_NOREPLACE")
    intent=put(out/("publication-intent-%04d.json"%ordinal),encoded(PENDING_PUBLICATION))
    ctypes.set_errno(0)
    answer=move(stage_fd,os.fsencode(source_name),fd,os.fsencode(leaf),1)
    if answer!=0:
     error=ctypes.get_errno();raise OSError(error,os.strerror(error),str(target.parent/name))
    PUBLISHED_NAMES.append(name);changed.add(parent_name)
    after=os.stat(leaf,dir_fd=fd,follow_symlinks=False)
    a=signature(source_stat);b=signature(after)
    need(a[:6]==b[:6]and signature(os.fstat(source_fd))==b,"same complete staged inode/mode/extent/mtime published")
    need(stat.S_ISREG(after.st_mode)and after.st_nlink==1 and after.st_uid==after.st_gid==1000,"new ordinary single-link installed file")
    try:os.stat(source_name,dir_fd=stage_fd,follow_symlinks=False)
    except FileNotFoundError:pass
    else:raise ValueError("stage path remains after atomic move")
    os.fsync(fd);os.fsync(stage_fd)
    check_fd=open_target_parent(name,before,changed)
    try:need(signature(os.fstat(check_fd))==signature(os.fstat(fd)),"published parent still at exact original path")
    finally:os.close(check_fd)
    record=dict(ordinal=ordinal,name=name,destination=str(target.parent/name),expected=missing[name]["expected"],stage_before=item["actual"],published_actual=current_facts(after),atomic_no_replace=True,intent=intent)
    receipt=put(out/("publication-receipt-%04d.json"%ordinal),encoded(record))
    receipts.append(dict(record=record,receipt=receipt));PENDING_PUBLICATION=None
   finally:
    if source_fd is not None:os.close(source_fd)
    os.close(fd)
 finally:os.close(stage_fd)
 need(PUBLISHED_NAMES==sorted(missing)and len(receipts)==179,"every and only original missing file published once")
 return receipts,changed

def verify_restored(before,after,missing,receipts,changed):
 need(set(after["files"])==set(before["files"])and set(after["directories"])==set(before["directories"]),"complete original paths retained")
 need(after["extra_entries"]==before["extra_entries"]==[]and not after["extra_payload_or_subtrees_read"],"no new undeclared target entries")
 need(after["parent_signature"]==before["parent_signature"],"original installed parent unchanged")
 need(after["counts"]==dict(files=dict(matching=12567,missing=0,mismatch=0,blocked=0),directories=dict(matching=770,missing=0,mismatch=0,blocked=0),extra_entries=0,whole_payload_files=12567,whole_payload_bytes=751277549),"complete installed payload/mode restoration")
 published={x["record"]["name"]:x["record"]for x in receipts}
 need(set(published)==set(missing)and changed=={str(PurePosixPath(n).parent)for n in missing},"only declared publication and directory-entry changes")
 for name,old in before["files"].items():
  now=after["files"][name]
  need(now["status"]=="matching"and now["reason"]is None and now["whole_payload_read"]and now["expected"]==old["expected"],"all original immutable files fully read and matched")
  if name not in missing:
   need(now==old,"every original matching file retains complete physical identity and bytes")
  else:
   receipt=published[name];actual=dict(now["actual"]);actual.pop("sha256")
   need(old["status"]=="missing"and actual==receipt["published_actual"]and now["actual"]["sha256"]==receipt["expected"]["sha256"]and now["archive_owner_matches"],"each new file exactly matches its actual publication and original payload")
 for name,old in before["directories"].items():
  now=after["directories"][name]
  need(now["status"]==old["status"]=="matching"and now["expected"]==old["expected"]and now["reason"]is None,"all original directory modes/ownership retained")
  if name not in changed:need(now==old,"complete unchanged non-publication directory")
  else:
   a=now["actual"];b=old["actual"]
   need(a["kind"]==b["kind"]=="directory"and all(a[k]==b[k]for k in("mode","uid","gid","links"))and a["signature"][:4]==b["signature"][:4],"only directory entry size/timestamps may change")

def admit_actual_missing(originals,expected,dirs,initial_target):
 report=json.loads(originals[str(census_out/"report.json")])
 recorded=json.loads(originals[str(census_out/"current-target-census.json")])
 inventory=json.loads(originals[str(census_out/"input-inventory.json")])
 failed=json.loads(originals[str(census_out/"failed-reference-census.json")])
 candidates=json.loads(originals[str(census_out/"current-missing-candidates.json")])
 archives=json.loads(originals[str(census_out/"original-archive-identities.json")])
 need(report["schema"]=="scope-overlap167.installed-mirror-readonly-inspection.v1"and report["status"]=="PASS_READONLY_INSTALLED_MIRROR_CENSUS","whole actual192d6 successful readonly census")
 need(report["expected_files"]==12567 and report["expected_directories"]==770 and report["expected_immutable_bytes"]==751277549 and report["fixed_original_inputs"]==16 and report["multilink_original_archives"]==2,"whole actual192d6 denominators")
 for key in("two_complete_target_censuses_identical","two_complete_failed_reference_censuses_identical","all_fixed_original_inputs_unchanged","original_strict_lock_unchanged","whole_original_archive_bytes_verified","original_archive_link_counts_preserved","eligible_for_subsequent_exact_missing_file_only_review"):
  need(report[key]is True,"complete actual readonly guard "+key)
 for key in("target_modified","target_restored","failed_reference_modified","historical_snapshots_maps_or_RECORD_modified","Torch_executed","native_executed","source_gate_reexecuted","original_HIA_SOURCE_or_cold_reexecuted","archive_payloads_decoded"):
  need(report[key]is False,"original192d6 actual scope "+key)
 need(report["original_failed_job"]==ORIGINAL_FAILURE_JOB and report["official_member_anchor_sha256"]==ANCHOR_SHA,"same original17e6e failure and official anchor")
 for role,name in(("controller","census-controller.py"),("current_census","current-target-census.json"),("failed_reference_census","failed-reference-census.json"),("missing_candidates","current-missing-candidates.json"),("archive_identities","original-archive-identities.json"),("input_inventory","input-inventory.json"),("transport_index","transport-index.json")):
  path=str(census_out/name);pin=CENSUS_INPUTS[path]
  need(report["outputs"][role]==dict(path=path,bytes=pin["bytes"],sha256=pin["sha256"],mode=pin["mode"]),"whole actual192d6 output "+role)
 for path,pin in CENSUS_INPUTS.items():
  row=READS[path]
  need(all(row[k]==pin[k]for k in("bytes","sha256","mode"))and ":".join(row["signature"][i]for i in(0,1,4,5,6))==CFG["census_versions"][path],"all eight actual192d6 complete identities and versions")
 need(set(inventory)==BASE_INPUT_PATHS and len(inventory)==16,"all sixteen original sources unchanged")
 for path,row in inventory.items():need(row==READS[path],"complete original source identity including every inode and nanosecond")
 need(recorded["schema"]=="scope-overlap167.installed-mirror-current-census.v1"and recorded["official_member_anchor_sha256"]==ANCHOR_SHA and recorded["original_failed_job"]==ORIGINAL_FAILURE_JOB,"whole current census provenance")
 need(recorded["two_complete_censuses_identical"]and recorded["no_target_mutation"],"recorded two stable whole censuses")
 need(initial_target==recorded["target_before"]==recorded["target_after"]==report["target_before"]==report["target_after"]and initial_target["state"]=="present"and initial_target["kind"]=="directory","same original installed root")
 before=recorded["current"]
 need(set(before["files"])==set(expected)and set(before["directories"])==set(dirs)and before["extra_entries"]==[]and before["extra_payload_or_subtrees_read"]is False,"whole exact current file/directory set")
 states=("matching","missing","mismatch","blocked")
 counts=dict(files={state:sum(row["status"]==state for row in before["files"].values())for state in states},directories={state:sum(row["status"]==state for row in before["directories"].values())for state in states},extra_entries=0,whole_payload_files=sum(row["whole_payload_read"]for row in before["files"].values()),whole_payload_bytes=sum(row["actual"]["bytes"]for row in before["files"].values()if row["whole_payload_read"]))
 exact=dict(files=dict(matching=12388,missing=179,mismatch=0,blocked=0),directories=dict(matching=770,missing=0,mismatch=0,blocked=0),extra_entries=0,whole_payload_files=12388,whole_payload_bytes=83580969)
 need(counts==before["counts"]==report["counts"]==exact,"whole192d6 actual counters recomputed without historical substitution")
 missing={}
 for name,row in before["files"].items():
  wanted=expected[name];want=dict(bytes=wanted["bytes"],sha256=wanted["sha256"],mode=wanted["mode"]&~0o022)
  need(row["expected"]==want,"independent original bytes/hash/mode for every path")
  if row["status"]=="missing":
   need(set(row)=={"status","reason","expected","actual","whole_payload_read"}and row["reason"]=="absent"and row["actual"]is None and row["whole_payload_read"]is False,"only directly missing ordinary file destinations")
   missing[name]=row
  else:
   need(row["status"]=="matching"and row["reason"]is None and row["whole_payload_read"]is True and row["archive_owner_matches"]is True and row["actual"]["kind"]=="regular"and row["actual"]["links"]==1 and row["actual"]["uid"]==row["actual"]["gid"]==1000 and all(row["actual"][k]==want[k]for k in want),"all retained original ordinary files match")
 for name,row in before["directories"].items():
  need(row["status"]=="matching"and row["reason"]is None and row["expected"]=={key:dirs[name][key]for key in("mode","uid","gid")}and row["actual"]["kind"]=="directory"and all(row["actual"][key]==dirs[name][key]for key in("mode","uid","gid")),"all original directories exist with original metadata")
 need(len(missing)==179 and sum(expected[name]["bytes"]for name in missing)==667696580,"current exact missing-only extent")
 need(candidates["schema"]=="scope-overlap167.current-missing-candidates.v1"and candidates["source_census_sha256"]==CENSUS_INPUTS[str(census_out/"current-target-census.json")]["sha256"]and candidates["rows"]==missing and candidates["count"]==179 and candidates["bytes"]==667696580 and not candidates["restoration_executed"],"whole original192d6 missing table exact")
 need(failed["schema"]=="scope-overlap167.original-failed-reference-census.v1"and failed["two_complete_censuses_identical"]and failed["no_target_mutation"]and failed["current"]["files_count"]==90 and failed["current"]["directories_count"]==4 and failed["current"]["payload_bytes"]==67681068,"whole original90 failed source/runtime records")
 need(archives["before"]==archives["after"]and archives["full_bytes_unchanged"]and archives["original_link_counts_preserved"]and not archives["payloads_decoded"],"current two original archive identities retained")
 need(report["current_missing_files"]==179 and report["current_missing_bytes"]==667696580 and report["failed_reference_files"]==90 and report["failed_reference_directories"]==4 and report["failed_reference_bytes"]==67681068,"all actual failed/reference counts")
 return before,missing,failed["current"],archives["after"]

def main():
 global OUTPUT_CREATED
 source,entry_identity=read_execution_entry()
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize and sys.version_info[:2]==(3,14),"fixed isolated system Python3.14, metadata only")
 need(str(Path(sys.executable).resolve(strict=True))==CFG["executable"],"exact independently pinned metadata interpreter")
 need(absent(out)and out.parent.resolve(strict=True)==out.parent and stat.S_ISDIR(out.parent.lstat().st_mode),"one fresh external metadata output")
 originals={p:read_pinned(p,pin)for p,pin in FIXED_INPUTS.items()}
 need(len(READS)==24 and all(READS[p]["mode"]==CFG["fixed_inputs"][p]["mode"]for p in READS),"all24 complete original and actual192d6 source/evidence input identities")
 anchor=json.loads(originals[str(ANCHOR)])
 need(anchor["schema"]=="heptatorch.pinned-pytorch-wheel-members.v1"and anchor["wheel"]["sha256"]=="0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3"and anchor["wheel"]["bytes"]==209530490,"unchanged official wheel anchor")
 need(anchor["member_count"]==len(anchor["members"])==13337 and anchor["file_count"]==12568 and anchor["directory_count"]==769 and len(anchor["shared_libraries"])==12,"complete official wheel census")
 original_record=anchor["captured_core_members"]["original-wheel-RECORD"]
 need(original_record=="torch-2.15.0+cpu.dist-info/RECORD","only original pip-rewritten RECORD excluded")
 expected={ROOT_NAME+"/"+n:r for n,r in anchor["members"].items()if r["kind"]=="file"and n!=original_record}
 need(len(expected)==12567 and sum(r["bytes"]for r in expected.values())==751277549,"complete12567 immutable file domain")
 expected_dirs={ROOT_NAME}
 for name in expected:
  for parent in PurePosixPath(name).parents:
   if str(parent)!=".":expected_dirs.add(str(parent))
 need(len(expected_dirs)==770 and not(set(expected)&expected_dirs),"complete770 directory names")
 index_path=CFG["original_member_index"]["path"];old_index=json.loads(originals[index_path])
 need(old_index["schema"]=="heptatorch.wide-data-alias.installed-archive-member-index.v1"and old_index["official_member_anchor_sha256"]==ANCHOR_SHA and old_index["excluded_original_record"]==original_record,"whole original archive index schema")
 need(old_index["archive"]==CFG["original_archive_metadata"],"unchanged complete historical archive metadata, separate current2link identity")
 index_signature=READS[index_path]["signature"]
 need(":".join(index_signature[i]for i in(0,1,4,5,6))==CFG["original_member_index"]["version"],"exact original complete member-index version")
 rows=old_index["records"];byname={r["name"]:r for r in rows}
 need(len(rows)==len(byname)==13337 and set(byname)==set(expected)|expected_dirs,"whole original archive member set")
 dirs={}
 for name,row in byname.items():
  need(row["uid"]==row["gid"]==1000 and type(row["mode"])is int and 0<=row["mode"]<=0o777,"complete original member owner/mode")
  if name in expected_dirs:
   need(row["kind"]=="directory"and row["bytes"]==0,"all770 original directories")
   dirs[name]=row
  else:
   wanted=expected[name]
   need(row["kind"]=="regular"and row["bytes"]==row["logical_bytes"]==wanted["bytes"]and row["sha256"]==row["logical_sha256"]==wanted["sha256"]and row["mode"]==(wanted["mode"]&~0o022),"whole original logical file matches official anchor")
 need(len(dirs)==770,"exact original directory metadata")
 for name,row in expected.items():
  p=PurePosixPath(name)
  need(str(p)==name and not p.is_absolute()and ".."not in p.parts and "\\"not in name and p.parts[0]==ROOT_NAME,"safe exact member name")
  need(type(row["bytes"])is int and row["bytes"]>=0 and len(row["sha256"])==64 and 0<=row["mode"]<=0o777,"whole independent expected payload")
 failure=json.loads(originals[str(Path(CFG["failed_output"])/"failure.json")])
 need(failure["schema"]=="heptatorch.overlap-vjp167.reference-failure.v1"and failure["type"]=="FileNotFoundError"and failure["custody_finish_error"]is None,"preserved17e6e failure")
 need("pytorch-reference-installed/torch/_C/_VariableFunctions.pyi"in failure["message"]and not failure["native_executed"]and not failure["HIA_executed"],"same exact failed prerequisite, no numerical credit")
 contract_path=str(R/"tools/current_runtime/overlap_view_vjp167_reference_v1/reference-contract.json")
 contract=json.loads(originals[contract_path])
 need(contract["reference_cases"]==48 and contract["custody"]["original_eleven_checks"]==11 and contract["custody"]["installed_members_before_after"]==12567,"unchanged reference gates")
 lock=Path(CFG["strict_lock"]);lock_fd=os.open(lock,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  fcntl.flock(lock_fd,fcntl.LOCK_EX)
  need([str(x)for x in signature(os.fstat(lock_fd))]==READS[str(lock)]["signature"],"same original strict lock exclusively held")
  initial_target=target_fact()
  before,missing,failed_before,recorded_archives=admit_actual_missing(originals,expected,dirs,initial_target)
  archives_before={p:hash_multilink_original(p,pin)for p,pin in CFG["multilink_full_inputs"].items()}
  need(archives_before==recorded_archives,"both original multi-link archives still equal complete actual192d6")
  need(os.geteuid()==os.getegid()==1000,"ordinary original file owner for new payloads")
  need(hasattr(ctypes.CDLL(None),"renameat2"),"atomic no-replace publication is available")
  need(out.parent.resolve()==out.parent and stat.S_ISDIR(out.parent.lstat().st_mode)and out.parent.stat().st_dev==target.parent.stat().st_dev,"fresh evidence/staging on original filesystem")
  space=os.statvfs(out.parent);free=space.f_bavail*space.f_frsize
  need(free>=667696580+128*1024*1024,"complete missing staging and bounded evidence capacity")
  need(current_census(expected,dirs)==before and target_fact()==initial_target,"whole target still exactly equals original192d6 before any staging")
  need(failed_reference_census()==failed_before,"all90 original failed output identities and complete bytes unchanged before staging")
  for path,pin in FIXED_INPUTS.items():need(read_pinned(path,pin)==originals[path],"all24 fixed inputs unchanged before staging")
  need(absent(out),"one new independent missing-only restoration output")
  out.mkdir(mode=0o700);OUTPUT_CREATED=True
  stage=out/"missing-stage";stage.mkdir(mode=0o700)
  need(stage.stat().st_dev==target.stat().st_dev,"staging and installed targets on same original filesystem")
  plan_rows=[dict(name=name,destination=str(target.parent/name),bytes=row["expected"]["bytes"],sha256=row["expected"]["sha256"],mode=row["expected"]["mode"],uid=1000,gid=1000,before_status="missing")for name,row in sorted(missing.items())]
  plan=put(out/"missing-only-plan.json",encoded(dict(schema="scope-overlap167.existing-root-missing-only-plan.v1",census_job=CFG["census_job"],census_sha256=CENSUS_INPUTS[str(census_out/"current-target-census.json")]["sha256"],target_before=initial_target,matching_files_preserved=12388,existing_directories_preserved=770,new_directories=0,missing_files=179,missing_bytes=667696580,files=plan_rows,minimum_free_bytes=667696580+128*1024*1024,observed_free_bytes=free,no_overwrite=True,no_target_directory_replacement=True,original_failed_job=ORIGINAL_FAILURE_JOB)))
  staged,archive_validation=stage_missing_archive(expected,dirs,byname,missing,stage)
  stage_index=put(out/"staged-missing-files.json",encoded(staged))
  archive_receipt=put(out/"archive-validation.json",encoded(archive_validation))
  need(current_census(expected,dirs)==before and target_fact()==initial_target,"whole target still exactly matches before atomic publication")
  need(failed_reference_census()==failed_before,"all90 original failed artifacts still unchanged before publication")
  for path,pin in FIXED_INPUTS.items():need(read_pinned(path,pin)==originals[path],"all24 fixed inputs unchanged before publication")
  need([str(x)for x in signature(os.fstat(lock_fd))]==READS[str(lock)]["signature"],"same strict lock still held before publication")
  receipts,changed=publish_missing(staged,missing,before,stage)
  first=current_census(expected,dirs);second=current_census(expected,dirs)
  need(first==second,"two whole post-restoration target censuses identical")
  verify_restored(before,second,missing,receipts,changed)
  need(set(os.listdir(stage))==set(),"all staged files moved once, no remaining payload")
  failed_after=failed_reference_census();need(failed_after==failed_before,"all90 complete original failed records retained after restoration")
  archives_after={p:hash_multilink_original(p,pin)for p,pin in CFG["multilink_full_inputs"].items()}
  need(archives_before==archives_after,"both complete original archives unchanged including4/2 link counts")
  for path,pin in FIXED_INPUTS.items():need(read_pinned(path,pin)==originals[path],"all24 original inputs remain complete and unchanged")
  need(len(READS)==24 and [str(x)for x in signature(os.fstat(lock_fd))]==READS[str(lock)]["signature"],"complete input union and original lock unchanged")
  after_raw=encoded(dict(schema="scope-overlap167.restored-current-census.v1",original_census_job=CFG["census_job"],original_census_sha256=CENSUS_INPUTS[str(census_out/"current-target-census.json")]["sha256"],target_before=initial_target,target_after=target_fact(),two_complete_censuses_identical=True,current=second,previous_matching_files=12388,restored_missing_files=179,changed_directory_entries=sorted(changed),all_previous_file_identities_retained=True,no_directory_inode_or_mode_replaced=True,historical_snapshots_maps_or_RECORD_modified=False))
  after_pin=put(out/"restored-target-census.json",after_raw)
  publication_pin=put(out/"publication-receipts.json",encoded(receipts))
  archive_identity_pin=put(out/"original-archive-identities.json",encoded(dict(before=archives_before,after=archives_after,whole_bytes_unchanged=True,original_link_counts_preserved=True)))
  failed_pin=put(out/"failed-reference-census.json",encoded(dict(schema="scope-overlap167.restoration-original-failed-reference-custody.v1",before=failed_before,after=failed_after,whole_files_unchanged=True,no_writes=True)))
  transported=transport("current-target-census",after_raw,out/"restored-target-census.json")
  transport_index=put(out/"transport-index.json",encoded(dict(schema="heptatorch.readonly-exact-metadata-transport.v1",files=[transported],raw_total_bytes=transported["raw_bytes"],compressed_total_bytes=transported["compressed"]["bytes"],all_roundtrips=True)))
  input_inventory=put(out/"input-inventory.json",encoded(READS))
  need(read_execution_entry()==(source,entry_identity),"complete execution source unchanged before original controller receipt")
  controller=put(out/"restoration-controller.py",source)
  need(failed_reference_census()==failed_before,"original90 failure files still unchanged through final external evidence writes")
  for path,pin in FIXED_INPUTS.items():need(read_pinned(path,pin)==originals[path],"all24 original inputs unchanged at final use")
  need([str(x)for x in signature(os.fstat(lock_fd))]==READS[str(lock)]["signature"],"same original strict lock through final result")
  result=dict(schema="scope-overlap167.existing-root-missing-only-restoration.v1",status="PASS_EXACT_CURRENT192D6_MISSING_FILES_RESTORED",original_census_job=CFG["census_job"],original_failed_job=ORIGINAL_FAILURE_JOB,fixed_inputs=24,base_original_inputs=16,actual_census_inputs=8,expected_files=12567,expected_directories=770,expected_immutable_bytes=751277549,previous_matching_files=12388,restored_missing_files=179,restored_missing_bytes=667696580,created_target_directories=0,target_root_replaced=False,existing_files_overwritten=False,complete_previous_file_identities_retained=True,complete_directory_inode_mode_owner_link_identities_retained=True,directory_entry_changes=sorted(changed),counts=second["counts"],two_complete_post_restoration_censuses_identical=True,complete_original_archive_verified=True,original_archive_link_counts_preserved=True,original_strict_lock_unchanged=True,failed_reference_files=90,failed_reference_bytes=67681068,failed_reference_modified=False,all_fixed_original_inputs_unchanged=True,historical_snapshots_maps_or_RECORD_modified=False,target_modified=True,target_restored=True,target_before=initial_target,target_after=target_fact(),reference_observations_executed=False,source_gate_reexecuted=False,Torch_executed=False,native_executed=False,original_HIA_SOURCE_or_cold_reexecuted=False,transport_parts=len(transported["parts"]),outputs=dict(plan=plan,stage_index=stage_index,archive_validation=archive_receipt,publication_receipts=publication_pin,current_census=after_pin,archive_identities=archive_identity_pin,failed_reference_census=failed_pin,transport_index=transport_index,input_inventory=input_inventory,controller=controller))
  need(read_execution_entry()==(source,entry_identity),"complete execution source unchanged at final use")
  result["execution_entry"]=dict(schema="heptatorch.real-file-execution-entry.v1",actual_orig_argv=list(sys.orig_argv),source=entry_identity,additional_entry_files=1,original_fixed_inputs=24,separate_from_original_fixed_input_union=True)
  receipt=put(out/"report.json",encoded(result))
  print(json.dumps(dict(result=result,receipt=receipt),sort_keys=True),flush=True)
 finally:os.close(lock_fd)
try:main()
except BaseException:
 if OUTPUT_CREATED and not(out/"failure.json").exists():
  put(out/"failure.json",encoded(dict(status="FAIL_EXACT_CURRENT192D6_MISSING_FILES_RESTORATION",traceback=traceback.format_exc(),completed_publication_names=PUBLISHED_NAMES,pending_publication=PENDING_PUBLICATION,partial_target_effects_possible=bool(PUBLISHED_NAMES)or PENDING_PUBLICATION is not None,target_root_replaced=False,automatic_rollback=False,original_failed_job=ORIGINAL_FAILURE_JOB,reference_observations_executed=False,source_gate_reexecuted=False,Torch_executed=False,native_executed=False)))
 raise
