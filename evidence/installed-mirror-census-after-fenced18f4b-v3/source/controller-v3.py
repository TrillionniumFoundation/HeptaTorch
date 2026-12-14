from pathlib import Path,PurePosixPath
import base64,fcntl,hashlib,json,os,posixpath,stat,sys,tarfile,traceback,zlib
CFG=json.loads("{\"B\":\"/home/qq/heptatorch-work/20261210-96be4b2d\",\"actual_current_missing_set\":null,\"anchor\":\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/compatibility/pytorch-official-wheel-members.json\",\"anchor_sha256\":\"0e5377c5bd2767e35bfbcb81346dbc522ad9864e0d2d68b6a3705e0befd042f0\",\"executable\":\"/usr/bin/python3.14\",\"failed_output\":\"/home/qq/heptatorch-work/20261210-96be4b2d/overlap-view-vjp167-fixed48-reference-v1\",\"failed_output_expected_payloads\":{\"failure.json\":{\"bytes\":2441,\"sha256\":\"bdfbff68af5089962bb2b88088911c90dff85bfc9d47c858d8e2ec357c475396\"},\"oracle-provenance.json\":{\"bytes\":5847,\"sha256\":\"e1ad638349ef3fe487fb92ff39fd674104b62dd54bff2314373af3aabd8e205b\"},\"process-progress.jsonl\":{\"bytes\":400,\"sha256\":\"eb7cfea68a82d9457cb78af748579727c0250d422dc9d8ee85059c21b9862e6b\"},\"reference-capsule/reference-inputs.json\":{\"bytes\":17144,\"sha256\":\"c9155776a1a14a6bdd500c1bdfba206022461bebbb05e3d24b9fc501363b05ef\"},\"reference-capsule/reference-inputs/inventory-lock.json\":{\"bytes\":2743,\"sha256\":\"d204c5a8268a0d0f0a1dd162b5e0ab184beee83310bcad643b084deb691f3f49\"},\"reference-capsule/reference-inputs/numpy-pip-install.json\":{\"bytes\":56696,\"sha256\":\"74fdb946ce3b36fd34846f140ef13615bdecf6bc561d1f2d605e2798a8e6d948\"},\"reference-capsule/reference-inputs/oracle-lock.json\":{\"bytes\":5018,\"sha256\":\"ca2e54ce65083bbe0ab3d47b6878971271765ab35a9dd70725fa345fceed3944\"},\"reference-capsule/reference-inputs/pip-install.json\":{\"bytes\":158235,\"sha256\":\"f2e5733b34e426f89cfa6854c9605843aabb1ab9d24baba74d0dd229b8c5621c\"},\"reference-capsule/reference-inputs/python.bin\":{\"bytes\":31062600,\"sha256\":\"4a1fe4df3f608f79f79d2f18693ba4440eca4998cf9806b480e48c84a6fc5b6d\"},\"reference-capsule/reference-inputs/reference-requirements.txt\":{\"bytes\":447,\"sha256\":\"cd49cdce73d64b096d08b346f171d13c29fd1c40b40e3845383b05c9ac4a0b89\"},\"reference-capsule/reference-inputs/support.py\":{\"bytes\":61783,\"sha256\":\"ef8fe89aa7dbff4ee03f9d5762d2736a3648d9e48e97ad5df7bec615676f04ae\"},\"reference-capsule/reference-inputs/torch-INSTALLER\":{\"bytes\":4,\"sha256\":\"ceebae7b8927a3227e5303cf5e0f1f7b34bb542ad7250ac03fbcde36ec2f1508\"},\"reference-capsule/reference-inputs/torch-METADATA\":{\"bytes\":35446,\"sha256\":\"8bbf94c86c3be6cf586385861d476b78cb66d19b67fef49ece4f7d68ca428cc3\"},\"reference-capsule/reference-inputs/torch-RECORD\":{\"bytes\":1513726,\"sha256\":\"fe17ab7f1a71be7b47206ea2a12eb6b102f2022376561bb492728c432d169688\"},\"reference-capsule/reference-inputs/torch-WHEEL\":{\"bytes\":117,\"sha256\":\"4702bc42c02dec9626fa98252620ea23b96f45b590eb1231f0f1eee9e7c704a2\"},\"reference-capsule/reference-inputs/torch-direct_url.json\":{\"bytes\":298,\"sha256\":\"438ccf416e13e4878c2a13534052969b6ddd2570c6a74010dadd6ed667af2d4f\"},\"reference-capsule/reference-inputs/torch-extension.bin\":{\"bytes\":10721,\"sha256\":\"b09d26e7781dffdf26001f7f89d85fc1e7866c9d241cde7ecc5277e11950d6e0\"},\"reference-capsule/reference-inputs/torch-init.py\":{\"bytes\":133486,\"sha256\":\"7ed81103f3d256de131b886e67be458b3205784e3b4af9c495041282391e19db\"},\"reference-capsule/reference-inputs/torch-version.py\":{\"bytes\":313,\"sha256\":\"a513ea7b2abed29b28946bdecc9053297ac41717603fa4e87827daa0a739fff3\"},\"reference-capsule/torch-import.stderr\":{\"bytes\":0,\"sha256\":\"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855\"},\"reference-capsule/torch-import.stdout\":{\"bytes\":0,\"sha256\":\"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855\"},\"source-admission.json\":{\"bytes\":3435,\"sha256\":\"1527f9009c53077050f331542f070a9b210518bffd3c3608d0cb7f0d43bcd22a\"},\"source-input-manifest.json\":{\"bytes\":23960,\"sha256\":\"a15276f7ddcc99adb626055240c0a7c3bf2a05801bb9b894b2636a6e560dc044\"},\"source-inputs/01877cf6c6dd3958fff3cc48efe7d483c382a037448e6e788c3c9022f6ac7655.bin\":{\"bytes\":27982,\"sha256\":\"01877cf6c6dd3958fff3cc48efe7d483c382a037448e6e788c3c9022f6ac7655\"},\"source-inputs/027e42aa0a12d3db88d5c00cdea6455963722b80c343eea68d93ae7ecc913f9d.bin\":{\"bytes\":5557,\"sha256\":\"027e42aa0a12d3db88d5c00cdea6455963722b80c343eea68d93ae7ecc913f9d\"},\"source-inputs/03aaf6006e6fb5a539b51ce9644e2f49bc8c79b64aa88235df19967c0d4fcc61.bin\":{\"bytes\":10034,\"sha256\":\"03aaf6006e6fb5a539b51ce9644e2f49bc8c79b64aa88235df19967c0d4fcc61\"},\"source-inputs/0b40dfb69fbf11ebb33e023dd0e33f8745e5c3641b07bd6a9a90537ba800abdf.bin\":{\"bytes\":2644,\"sha256\":\"0b40dfb69fbf11ebb33e023dd0e33f8745e5c3641b07bd6a9a90537ba800abdf\"},\"source-inputs/0f36129bc8cb5c4e7fbbc6102445d92057b283689417a6bfd0327df346ac3ea9.bin\":{\"bytes\":4204,\"sha256\":\"0f36129bc8cb5c4e7fbbc6102445d92057b283689417a6bfd0327df346ac3ea9\"},\"source-inputs/0f4bded7c4f7064a5811a2e5c940196777a11b9fd98f1631e3b4e6d292b4d186.bin\":{\"bytes\":3887,\"sha256\":\"0f4bded7c4f7064a5811a2e5c940196777a11b9fd98f1631e3b4e6d292b4d186\"},\"source-inputs/0f59afeeb241d7a2cf5de4ccf87310082d2775a49b81293943a57797fa226a81.bin\":{\"bytes\":10190,\"sha256\":\"0f59afeeb241d7a2cf5de4ccf87310082d2775a49b81293943a57797fa226a81\"},\"source-inputs/147add1f086f1fbd957b3624e56abda4132cdc1ec4d3678f23ea40855757c00f.bin\":{\"bytes\":226922,\"sha256\":\"147add1f086f1fbd957b3624e56abda4132cdc1ec4d3678f23ea40855757c00f\"},\"source-inputs/1aaaab9a7c779be49e802139c9e7120af9fff4ca1e50fda58f47df9b7e37442c.bin\":{\"bytes\":1452,\"sha256\":\"1aaaab9a7c779be49e802139c9e7120af9fff4ca1e50fda58f47df9b7e37442c\"},\"source-inputs/1c29b4d8e8f468eab4d4478e39cba9492e5a27d6616f6e94b676d7fc72e27f67.bin\":{\"bytes\":4140,\"sha256\":\"1c29b4d8e8f468eab4d4478e39cba9492e5a27d6616f6e94b676d7fc72e27f67\"},\"source-inputs/1f2864c051fcaf948b2c6167ba67d8c0e960b5ba1dc04652597096bb26437ee3.bin\":{\"bytes\":2445,\"sha256\":\"1f2864c051fcaf948b2c6167ba67d8c0e960b5ba1dc04652597096bb26437ee3\"},\"source-inputs/24128a53316d2f4bd49358a2b82a871cee8137c7c7e303978ce91c28329cc192.bin\":{\"bytes\":14494,\"sha256\":\"24128a53316d2f4bd49358a2b82a871cee8137c7c7e303978ce91c28329cc192\"},\"source-inputs/2645c4dc703891bd7e07660c64afc9f730d9fc68d69041376e531cd2ee4582d7.bin\":{\"bytes\":5547,\"sha256\":\"2645c4dc703891bd7e07660c64afc9f730d9fc68d69041376e531cd2ee4582d7\"},\"source-inputs/302c7ba9e45d361efc5ef6ebce3b67a0cc4083bd09b60851e350273d650ff48b.bin\":{\"bytes\":15277,\"sha256\":\"302c7ba9e45d361efc5ef6ebce3b67a0cc4083bd09b60851e350273d650ff48b\"},\"source-inputs/3d56b05d70469219d387ca61b1e0fb43ce6e029ddb9112c2c325f8d5bddea5eb.bin\":{\"bytes\":14829,\"sha256\":\"3d56b05d70469219d387ca61b1e0fb43ce6e029ddb9112c2c325f8d5bddea5eb\"},\"source-inputs/438ccf416e13e4878c2a13534052969b6ddd2570c6a74010dadd6ed667af2d4f.bin\":{\"bytes\":298,\"sha256\":\"438ccf416e13e4878c2a13534052969b6ddd2570c6a74010dadd6ed667af2d4f\"},\"source-inputs/4702bc42c02dec9626fa98252620ea23b96f45b590eb1231f0f1eee9e7c704a2.bin\":{\"bytes\":117,\"sha256\":\"4702bc42c02dec9626fa98252620ea23b96f45b590eb1231f0f1eee9e7c704a2\"},\"source-inputs/4a1fe4df3f608f79f79d2f18693ba4440eca4998cf9806b480e48c84a6fc5b6d.bin\":{\"bytes\":31062600,\"sha256\":\"4a1fe4df3f608f79f79d2f18693ba4440eca4998cf9806b480e48c84a6fc5b6d\"},\"source-inputs/4a4d1ae1ddea605f57594de991da2c92e89ae11d6aa6edf348107589b548082c.bin\":{\"bytes\":188779,\"sha256\":\"4a4d1ae1ddea605f57594de991da2c92e89ae11d6aa6edf348107589b548082c\"},\"source-inputs/4e57ee19f8156a0f4daa124dca793c65ca2db12f7af1b3e2ef67d5193887b602.bin\":{\"bytes\":2509,\"sha256\":\"4e57ee19f8156a0f4daa124dca793c65ca2db12f7af1b3e2ef67d5193887b602\"},\"source-inputs/54cec49c51e6396f14ee48ba813b1665d86cdf8dafc1b8bdef3a506c56a0c089.bin\":{\"bytes\":22057,\"sha256\":\"54cec49c51e6396f14ee48ba813b1665d86cdf8dafc1b8bdef3a506c56a0c089\"},\"source-inputs/5a7d2cbfb911568a74523496e8df73f588f0ee5ab0fde9f15a8d5e82991b78b3.bin\":{\"bytes\":10184,\"sha256\":\"5a7d2cbfb911568a74523496e8df73f588f0ee5ab0fde9f15a8d5e82991b78b3\"},\"source-inputs/5ede70f5fc6c7afa92d096b701c5cea2da498e3105035a3f178667ed144da0da.bin\":{\"bytes\":3392,\"sha256\":\"5ede70f5fc6c7afa92d096b701c5cea2da498e3105035a3f178667ed144da0da\"},\"source-inputs/602fa7e866a417c604fb7279fd0e2588cec4e44de3f469e6f9d24ba04afd0f69.bin\":{\"bytes\":5844,\"sha256\":\"602fa7e866a417c604fb7279fd0e2588cec4e44de3f469e6f9d24ba04afd0f69\"},\"source-inputs/63c02cdecbfeade8f31bd62b4ce934d0d8165d8132ccfb61bb6936e125184ca8.bin\":{\"bytes\":5558,\"sha256\":\"63c02cdecbfeade8f31bd62b4ce934d0d8165d8132ccfb61bb6936e125184ca8\"},\"source-inputs/6c02317b90c2d1265b7d8d29d3f1f39e28abf41b6d94afce4d91c297623a90c6.bin\":{\"bytes\":28237,\"sha256\":\"6c02317b90c2d1265b7d8d29d3f1f39e28abf41b6d94afce4d91c297623a90c6\"},\"source-inputs/6f089ffc28fe7bce62d6849af34d166ec119d406d1f24f620661aa5c0a835894.bin\":{\"bytes\":679,\"sha256\":\"6f089ffc28fe7bce62d6849af34d166ec119d406d1f24f620661aa5c0a835894\"},\"source-inputs/74b584243efba9732e050e65265033ff974bc2a0626e98f8e806d476af54732f.bin\":{\"bytes\":7281,\"sha256\":\"74b584243efba9732e050e65265033ff974bc2a0626e98f8e806d476af54732f\"},\"source-inputs/74e8e80b1876c3b97b685e944ed55bdd7b07b387f6e20fd4877281f7e79dd97b.bin\":{\"bytes\":5643,\"sha256\":\"74e8e80b1876c3b97b685e944ed55bdd7b07b387f6e20fd4877281f7e79dd97b\"},\"source-inputs/74fdb946ce3b36fd34846f140ef13615bdecf6bc561d1f2d605e2798a8e6d948.bin\":{\"bytes\":56696,\"sha256\":\"74fdb946ce3b36fd34846f140ef13615bdecf6bc561d1f2d605e2798a8e6d948\"},\"source-inputs/799597d715e37bdcfaa1ee238b4f6f160fe72a299d6a8d039ee3ddec16904326.bin\":{\"bytes\":262,\"sha256\":\"799597d715e37bdcfaa1ee238b4f6f160fe72a299d6a8d039ee3ddec16904326\"},\"source-inputs/7ed81103f3d256de131b886e67be458b3205784e3b4af9c495041282391e19db.bin\":{\"bytes\":133486,\"sha256\":\"7ed81103f3d256de131b886e67be458b3205784e3b4af9c495041282391e19db\"},\"source-inputs/83758dc6f15982d5004419ef7d60ef0c455b703fc1c05a809dbf3d3771fd3539.bin\":{\"bytes\":37015,\"sha256\":\"83758dc6f15982d5004419ef7d60ef0c455b703fc1c05a809dbf3d3771fd3539\"},\"source-inputs/840486eb7beef27072ded681778ba27d894a4dadf1515a2937a4e1529e6a1c45.bin\":{\"bytes\":6090,\"sha256\":\"840486eb7beef27072ded681778ba27d894a4dadf1515a2937a4e1529e6a1c45\"},\"source-inputs/8bbf94c86c3be6cf586385861d476b78cb66d19b67fef49ece4f7d68ca428cc3.bin\":{\"bytes\":35446,\"sha256\":\"8bbf94c86c3be6cf586385861d476b78cb66d19b67fef49ece4f7d68ca428cc3\"},\"source-inputs/94dbc890e0fac8dcde6dc3556bcafbdfffa5f8bce09d83e0169fed3ddbfbe5cd.bin\":{\"bytes\":42963,\"sha256\":\"94dbc890e0fac8dcde6dc3556bcafbdfffa5f8bce09d83e0169fed3ddbfbe5cd\"},\"source-inputs/95e54f2fd7f9e76d9028b09c6406c7745068d969817b247e5653470e193d5f47.bin\":{\"bytes\":5980,\"sha256\":\"95e54f2fd7f9e76d9028b09c6406c7745068d969817b247e5653470e193d5f47\"},\"source-inputs/9ca05abf0c722d7573cc26d099940d3f7e3b08bcab462192b584eab4821e40b1.bin\":{\"bytes\":12858,\"sha256\":\"9ca05abf0c722d7573cc26d099940d3f7e3b08bcab462192b584eab4821e40b1\"},\"source-inputs/9f5996a4020a146b441ecdc4340f3c9b88ffca2bb3abca42f421cfed359496e7.bin\":{\"bytes\":20510,\"sha256\":\"9f5996a4020a146b441ecdc4340f3c9b88ffca2bb3abca42f421cfed359496e7\"},\"source-inputs/a513ea7b2abed29b28946bdecc9053297ac41717603fa4e87827daa0a739fff3.bin\":{\"bytes\":313,\"sha256\":\"a513ea7b2abed29b28946bdecc9053297ac41717603fa4e87827daa0a739fff3\"},\"source-inputs/a5b987016eaa570aaa75368f481125e009e5051f762521a0920099229f6b1ba3.bin\":{\"bytes\":1768,\"sha256\":\"a5b987016eaa570aaa75368f481125e009e5051f762521a0920099229f6b1ba3\"},\"source-inputs/a713cca60674546b5e7f0ac5e688551244b3bc4ea3f1670829d20c01160b9459.bin\":{\"bytes\":2005,\"sha256\":\"a713cca60674546b5e7f0ac5e688551244b3bc4ea3f1670829d20c01160b9459\"},\"source-inputs/a8603d6309822a3f93fa4fcb5ada05e2f0f7e29a1b96db64fe6f59ce0c730558.bin\":{\"bytes\":322787,\"sha256\":\"a8603d6309822a3f93fa4fcb5ada05e2f0f7e29a1b96db64fe6f59ce0c730558\"},\"source-inputs/ad26e045ddc5d5c797ca7bc980834b72e7ca21427eae36366fd2e071cd43ed07.bin\":{\"bytes\":3879,\"sha256\":\"ad26e045ddc5d5c797ca7bc980834b72e7ca21427eae36366fd2e071cd43ed07\"},\"source-inputs/b09d26e7781dffdf26001f7f89d85fc1e7866c9d241cde7ecc5277e11950d6e0.bin\":{\"bytes\":10721,\"sha256\":\"b09d26e7781dffdf26001f7f89d85fc1e7866c9d241cde7ecc5277e11950d6e0\"},\"source-inputs/bc40ec075c52d5a7ee4cbdefa22bca1a6caf5d14439f4f9069e383ae9a79857a.bin\":{\"bytes\":63722,\"sha256\":\"bc40ec075c52d5a7ee4cbdefa22bca1a6caf5d14439f4f9069e383ae9a79857a\"},\"source-inputs/c6d5083c7aa9d57dfd88ba088c3cc36bb1994a07cc02af1be0355c3df0281bf7.bin\":{\"bytes\":3306,\"sha256\":\"c6d5083c7aa9d57dfd88ba088c3cc36bb1994a07cc02af1be0355c3df0281bf7\"},\"source-inputs/c83401d8eb321a564145b63c62fe1aefe4e4a3b2b62d4588fe7a847b24255b21.bin\":{\"bytes\":5050,\"sha256\":\"c83401d8eb321a564145b63c62fe1aefe4e4a3b2b62d4588fe7a847b24255b21\"},\"source-inputs/ca2e54ce65083bbe0ab3d47b6878971271765ab35a9dd70725fa345fceed3944.bin\":{\"bytes\":5018,\"sha256\":\"ca2e54ce65083bbe0ab3d47b6878971271765ab35a9dd70725fa345fceed3944\"},\"source-inputs/ca2f1e573307069dee2fdff70ba81f161f48817cd278ad5464b9809cf23ab2c6.bin\":{\"bytes\":37296,\"sha256\":\"ca2f1e573307069dee2fdff70ba81f161f48817cd278ad5464b9809cf23ab2c6\"},\"source-inputs/ccb4dd8b253c50a40267665ca75a3c7d7fa7c24805208d0f432a8d0448123587.bin\":{\"bytes\":19306,\"sha256\":\"ccb4dd8b253c50a40267665ca75a3c7d7fa7c24805208d0f432a8d0448123587\"},\"source-inputs/cd49cdce73d64b096d08b346f171d13c29fd1c40b40e3845383b05c9ac4a0b89.bin\":{\"bytes\":447,\"sha256\":\"cd49cdce73d64b096d08b346f171d13c29fd1c40b40e3845383b05c9ac4a0b89\"},\"source-inputs/ceebae7b8927a3227e5303cf5e0f1f7b34bb542ad7250ac03fbcde36ec2f1508.bin\":{\"bytes\":4,\"sha256\":\"ceebae7b8927a3227e5303cf5e0f1f7b34bb542ad7250ac03fbcde36ec2f1508\"},\"source-inputs/d204c5a8268a0d0f0a1dd162b5e0ab184beee83310bcad643b084deb691f3f49.bin\":{\"bytes\":2743,\"sha256\":\"d204c5a8268a0d0f0a1dd162b5e0ab184beee83310bcad643b084deb691f3f49\"},\"source-inputs/dc251383af4d860c6ae7f995a38df34b224c69366301dc398b666dd87e28ea3a.bin\":{\"bytes\":14963,\"sha256\":\"dc251383af4d860c6ae7f995a38df34b224c69366301dc398b666dd87e28ea3a\"},\"source-inputs/df28729897e8873ad3295b4dd5182805a8162ba11e9dbf1c4f9b7d375a308f4e.bin\":{\"bytes\":1446,\"sha256\":\"df28729897e8873ad3295b4dd5182805a8162ba11e9dbf1c4f9b7d375a308f4e\"},\"source-inputs/e9b94818e0200c62c9a019ebaec692a8d909cf87d7fc140eb0aef5b6c45d3368.bin\":{\"bytes\":20414,\"sha256\":\"e9b94818e0200c62c9a019ebaec692a8d909cf87d7fc140eb0aef5b6c45d3368\"},\"source-inputs/ea89ebf0352140a392c29db196c010e8c715b9f98f774b47e8a25e0ca8d542ba.bin\":{\"bytes\":172416,\"sha256\":\"ea89ebf0352140a392c29db196c010e8c715b9f98f774b47e8a25e0ca8d542ba\"},\"source-inputs/ef8fe89aa7dbff4ee03f9d5762d2736a3648d9e48e97ad5df7bec615676f04ae.bin\":{\"bytes\":61783,\"sha256\":\"ef8fe89aa7dbff4ee03f9d5762d2736a3648d9e48e97ad5df7bec615676f04ae\"},\"source-inputs/f1ca5d9370267a0b62e706ba1e6b20bcbcaf5bf4134508a6a81be599ebcfbd98.bin\":{\"bytes\":5095,\"sha256\":\"f1ca5d9370267a0b62e706ba1e6b20bcbcaf5bf4134508a6a81be599ebcfbd98\"},\"source-inputs/f1fddafc3e92781c40d8ae8e9dd0327161b90982c6dee0b22bda50bad47bc837.bin\":{\"bytes\":5275,\"sha256\":\"f1fddafc3e92781c40d8ae8e9dd0327161b90982c6dee0b22bda50bad47bc837\"},\"source-inputs/f2446f5e097bdf99ce39f2e10230e74caad1b20a1bc7d1b359071780964875a2.bin\":{\"bytes\":33870,\"sha256\":\"f2446f5e097bdf99ce39f2e10230e74caad1b20a1bc7d1b359071780964875a2\"},\"source-inputs/f2e5733b34e426f89cfa6854c9605843aabb1ab9d24baba74d0dd229b8c5621c.bin\":{\"bytes\":158235,\"sha256\":\"f2e5733b34e426f89cfa6854c9605843aabb1ab9d24baba74d0dd229b8c5621c\"},\"source-inputs/fa91a644b8743493ed6ed8f29da966494983cf5eed7300faa715ee4e08c7212e.bin\":{\"bytes\":52536,\"sha256\":\"fa91a644b8743493ed6ed8f29da966494983cf5eed7300faa715ee4e08c7212e\"},\"source-inputs/faf53148ed34cd7b3a46eedf391f7810a686f9fd33dfd1caf296619d3356f659.bin\":{\"bytes\":5267,\"sha256\":\"faf53148ed34cd7b3a46eedf391f7810a686f9fd33dfd1caf296619d3356f659\"},\"source-inputs/fc8351573033357bf16d440ba4b402efab792128cd1abd20205f1c97d338920c.bin\":{\"bytes\":18729,\"sha256\":\"fc8351573033357bf16d440ba4b402efab792128cd1abd20205f1c97d338920c\"},\"source-inputs/fe17ab7f1a71be7b47206ea2a12eb6b102f2022376561bb492728c432d169688.bin\":{\"bytes\":1513726,\"sha256\":\"fe17ab7f1a71be7b47206ea2a12eb6b102f2022376561bb492728c432d169688\"}},\"fixed_inputs\":{\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/compatibility/pytorch-official-wheel-members.json\":{\"bytes\":2227036,\"mode\":384,\"sha256\":\"0e5377c5bd2767e35bfbcb81346dbc522ad9864e0d2d68b6a3705e0befd042f0\"},\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tests/pinned_reference_custody.py\":{\"bytes\":52536,\"mode\":384,\"sha256\":\"fa91a644b8743493ed6ed8f29da966494983cf5eed7300faa715ee4e08c7212e\"},\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/overlap_view_vjp167_reference_v1/reference-contract.json\":{\"bytes\":22057,\"mode\":384,\"sha256\":\"54cec49c51e6396f14ee48ba813b1665d86cdf8dafc1b8bdef3a506c56a0c089\"},\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/overlap_view_vjp167_reference_v1/reference.py\":{\"bytes\":10190,\"mode\":384,\"sha256\":\"0f59afeeb241d7a2cf5de4ccf87310082d2775a49b81293943a57797fa226a81\"},\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/parameterized_elu_layout_f32/qualify.py\":{\"bytes\":37015,\"mode\":384,\"sha256\":\"83758dc6f15982d5004419ef7d60ef0c455b703fc1c05a809dbf3d3771fd3539\"},\"/home/qq/heptatorch-work/20261210-96be4b2d/overlap-view-vjp167-fixed48-reference-v1/failure.json\":{\"bytes\":2441,\"mode\":384,\"sha256\":\"bdfbff68af5089962bb2b88088911c90dff85bfc9d47c858d8e2ec357c475396\"},\"/home/qq/heptatorch-work/20261210-96be4b2d/overlap-view-vjp167-fixed48-reference-v1/oracle-provenance.json\":{\"bytes\":5847,\"mode\":384,\"sha256\":\"e1ad638349ef3fe487fb92ff39fd674104b62dd54bff2314373af3aabd8e205b\"},\"/home/qq/heptatorch-work/20261210-96be4b2d/overlap-view-vjp167-fixed48-reference-v1/process-progress.jsonl\":{\"bytes\":400,\"mode\":384,\"sha256\":\"eb7cfea68a82d9457cb78af748579727c0250d422dc9d8ee85059c21b9862e6b\"},\"/home/qq/heptatorch-work/20261210-96be4b2d/overlap-view-vjp167-fixed48-reference-v1/reference-capsule/reference-inputs.json\":{\"bytes\":17144,\"mode\":384,\"sha256\":\"c9155776a1a14a6bdd500c1bdfba206022461bebbb05e3d24b9fc501363b05ef\"},\"/home/qq/heptatorch-work/20261210-96be4b2d/overlap-view-vjp167-fixed48-reference-v1/reference-capsule/torch-import.stderr\":{\"bytes\":0,\"mode\":384,\"sha256\":\"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855\"},\"/home/qq/heptatorch-work/20261210-96be4b2d/overlap-view-vjp167-fixed48-reference-v1/reference-capsule/torch-import.stdout\":{\"bytes\":0,\"mode\":384,\"sha256\":\"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855\"},\"/home/qq/heptatorch-work/20261210-96be4b2d/overlap-view-vjp167-fixed48-reference-v1/source-admission.json\":{\"bytes\":3435,\"mode\":384,\"sha256\":\"1527f9009c53077050f331542f070a9b210518bffd3c3608d0cb7f0d43bcd22a\"},\"/home/qq/heptatorch-work/20261210-96be4b2d/overlap-view-vjp167-fixed48-reference-v1/source-input-manifest.json\":{\"bytes\":23960,\"mode\":384,\"sha256\":\"a15276f7ddcc99adb626055240c0a7c3bf2a05801bb9b894b2636a6e560dc044\"},\"/home/qq/heptatorch-work/20261210-96be4b2d/parallel-v3/strict-oracle.lock\":{\"bytes\":0,\"mode\":384,\"sha256\":\"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855\"},\"/home/qq/heptatorch-work/20261210-96be4b2d/wide-data-alias-installed-archive-readonly-inspection-v1/member-index.json\":{\"bytes\":6729253,\"mode\":384,\"sha256\":\"e23af590544528fa91eac690f089a9018e725315d3f81e960f3a741b64d6401c\"},\"/usr/bin/python3.14\":{\"bytes\":7477160,\"mode\":493,\"sha256\":\"52e0a13e60a981d8c4b6478be2ba5176f69da07948a056bf49cf6f077e30cb41\"}},\"multilink_full_inputs\":{\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/build/pytorch-reference-installed.tar.zst\":{\"metadata\":{\"acl_sha256\":\"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855\",\"gid\":1000,\"link_count\":2,\"metadata_platform\":\"linux\",\"mode\":384,\"uid\":1000,\"xattr_names\":[],\"xattr_sha256\":{}},\"mode\":384,\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/build/pytorch-reference-installed.tar.zst\",\"sha256\":\"306c8745d44eb5f4f84764d3e97440c45fe8b9035b3723dc81248ff14173d4d5\",\"size\":209368927,\"version\":\"66306:87954668:209368927:1797156764720359276:1797214841615547146\"},\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/build/pytorch-reference-wheel.whl\":{\"metadata\":{\"acl_sha256\":\"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855\",\"gid\":1000,\"link_count\":4,\"metadata_platform\":\"linux\",\"mode\":384,\"uid\":1000,\"xattr_names\":[],\"xattr_sha256\":{}},\"mode\":384,\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/build/pytorch-reference-wheel.whl\",\"sha256\":\"0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3\",\"size\":209530490,\"version\":\"66306:87959157:209530490:1796827375003091696:1796888217948388729\"}},\"no_original_output_mutation\":true,\"no_repair\":true,\"original_archive_metadata\":{\"bytes\":209368927,\"gid\":1000,\"mode\":384,\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/build/pytorch-reference-installed.tar.zst\",\"sha256\":\"306c8745d44eb5f4f84764d3e97440c45fe8b9035b3723dc81248ff14173d4d5\",\"uid\":1000,\"version\":\"66306:87954668:209368927:1797156764720359276:1797156769664052035\"},\"original_failed_job\":\"1a273fc795e-10ced-17e6e\",\"original_member_index\":{\"metadata\":{\"acl_sha256\":\"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855\",\"gid\":1000,\"link_count\":1,\"metadata_platform\":\"linux\",\"mode\":384,\"uid\":1000,\"xattr_names\":[],\"xattr_sha256\":{}},\"mode\":384,\"path\":\"/home/qq/heptatorch-work/20261210-96be4b2d/wide-data-alias-installed-archive-readonly-inspection-v1/member-index.json\",\"sha256\":\"e23af590544528fa91eac690f089a9018e725315d3f81e960f3a741b64d6401c\",\"size\":6729253,\"version\":\"66306:95607485:6729253:1797183762857590384:1797183762857590384\"},\"out\":\"/home/qq/heptatorch-work/20261210-96be4b2d/overlap-view-vjp167-installed-mirror-census-after-fenced18f4b-v3\",\"repository\":\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch\",\"restoration_request\":null,\"root_failure_closure\":{\"bytes\":6384,\"git_blob_sha1\":\"367082d9feacaea7fbcee1b278debc609e03a98c\",\"sha256\":\"8a7c76e7c1f9387526548f618c22b5b64a391a6df6f23cdaa4277bb1cf26c8f8\"},\"schema\":\"scope-overlap167-installed-mirror-current-census-config-v1\",\"static_revision\":\"v2_use_original_full_archive_directory_metadata\",\"strict_lock\":\"/home/qq/heptatorch-work/20261210-96be4b2d/parallel-v3/strict-oracle.lock\",\"target\":\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/build/pytorch-reference-installed\"}")
B=Path(CFG['B']);R=Path(CFG['repository']);target=Path(CFG['target']);out=Path(CFG['out'])
ANCHOR=Path(CFG['anchor']);ANCHOR_SHA=CFG['anchor_sha256'];ROOT_NAME='pytorch-reference-installed'
FIXED_INPUTS={p:(r['bytes'],r['sha256'])for p,r in CFG['fixed_inputs'].items()}
READS={};OUTPUT_CREATED=False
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

def main():
 global OUTPUT_CREATED
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize and sys.version_info[:2]==(3,14),"fixed isolated system Python3.14, metadata only")
 need(str(Path(sys.executable).resolve(strict=True))==CFG["executable"],"exact independently pinned metadata interpreter")
 need(absent(out)and out.parent.resolve(strict=True)==out.parent and stat.S_ISDIR(out.parent.lstat().st_mode),"one fresh external metadata output")
 originals={p:read_pinned(p,pin)for p,pin in FIXED_INPUTS.items()}
 need(len(READS)==16 and all(READS[p]["mode"]==CFG["fixed_inputs"][p]["mode"]for p in READS),"all16 complete original source/evidence input identities")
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
  fcntl.flock(lock_fd,fcntl.LOCK_SH)
  need([str(x)for x in signature(os.fstat(lock_fd))]==READS[str(lock)]["signature"],"same original strict oracle lock")
  initial_target=target_fact()
  archives_before={p:hash_multilink_original(p,pin)for p,pin in CFG["multilink_full_inputs"].items()}
  first=current_census(expected,dirs);failed_first=failed_reference_census()
  second=current_census(expected,dirs);failed_second=failed_reference_census()
  need(first==second and failed_first==failed_second,"two whole current censuses and failed-output payload censuses identical")
  need(target_fact()==initial_target,"original installed root identity unchanged")
  archives_after={p:hash_multilink_original(p,pin)for p,pin in CFG["multilink_full_inputs"].items()}
  need(archives_after==archives_before,"all original archive bytes/versions/linkcounts unchanged")
  for p,pin in FIXED_INPUTS.items():need(read_pinned(p,pin)==originals[p],"all16 source/evidence inputs unchanged")
  need([str(x)for x in signature(os.fstat(lock_fd))]==READS[str(lock)]["signature"],"original strict lock unchanged")

  need(absent(out),"output remains absent until every readonly precheck completes")
  out.mkdir(mode=0o700);OUTPUT_CREATED=True
  census_raw=encoded(dict(schema="scope-overlap167.installed-mirror-current-census.v1",original_failed_job=CFG["original_failed_job"],official_member_anchor_sha256=ANCHOR_SHA,target_before=initial_target,target_after=target_fact(),two_complete_censuses_identical=True,current=second,no_target_mutation=True))
  census=put(out/"current-target-census.json",census_raw)
  failed_raw=encoded(dict(schema="scope-overlap167.original-failed-reference-census.v1",current=failed_second,two_complete_censuses_identical=True,no_target_mutation=True))
  failed_pin=put(out/"failed-reference-census.json",failed_raw)
  missing={n:r for n,r in second["files"].items()if r["status"]=="missing"}
  missing_raw=encoded(dict(schema="scope-overlap167.current-missing-candidates.v1",source_census_sha256=census["sha256"],count=len(missing),bytes=sum(r["expected"]["bytes"]for r in missing.values()),rows=missing,restoration_executed=False))
  missing_pin=put(out/"current-missing-candidates.json",missing_raw)
  archive_pin=put(out/"original-archive-identities.json",encoded(dict(before=archives_before,after=archives_after,full_bytes_unchanged=True,original_link_counts_preserved=True,payloads_decoded=False)))
  transported=transport("current-target-census",census_raw,out/"current-target-census.json")
  transport_index=put(out/"transport-index.json",encoded(dict(schema="heptatorch.readonly-exact-metadata-transport.v1",files=[transported],raw_total_bytes=transported["raw_bytes"],compressed_total_bytes=transported["compressed"]["bytes"],all_roundtrips=True)))
  input_inventory=put(out/"input-inventory.json",encoded(READS))
  source=sys.orig_argv[sys.orig_argv.index("-c")+1].encode()
  controller=put(out/"census-controller.py",source)
  need(target_fact()==initial_target,"installed root unchanged through external metadata writes")
  for p,pin in FIXED_INPUTS.items():need(read_pinned(p,pin)==originals[p],"all original inputs unchanged at final use")
  need([str(x)for x in signature(os.fstat(lock_fd))]==READS[str(lock)]["signature"],"final original lock identity")
  eligible=(bool(missing)and second["counts"]["directories"]==dict(matching=770,missing=0,mismatch=0,blocked=0)and second["counts"]["files"]["mismatch"]==second["counts"]["files"]["blocked"]==0 and second["extra_entries"]==[]and all(r["reason"]=="absent"and r["actual"]is None for r in missing.values()))
  result=dict(schema="scope-overlap167.installed-mirror-readonly-inspection.v1",status="PASS_READONLY_INSTALLED_MIRROR_CENSUS",original_failed_job=CFG["original_failed_job"],official_member_anchor_sha256=ANCHOR_SHA,expected_files=12567,expected_directories=770,expected_immutable_bytes=751277549,counts=second["counts"],current_missing_files=len(missing),current_missing_bytes=sum(r["expected"]["bytes"]for r in missing.values()),eligible_for_subsequent_exact_missing_file_only_review=eligible,known_failed_path_status=second["files"][ROOT_NAME+"/torch/_C/_VariableFunctions.pyi"]["status"],two_complete_target_censuses_identical=True,failed_reference_files=failed_second["files_count"],failed_reference_directories=failed_second["directories_count"],failed_reference_bytes=failed_second["payload_bytes"],two_complete_failed_reference_censuses_identical=True,whole_original_archive_bytes_verified=True,archive_payloads_decoded=False,original_archive_link_counts_preserved=True,fixed_original_inputs=len(READS),multilink_original_archives=len(archives_after),all_fixed_original_inputs_unchanged=True,original_strict_lock_unchanged=True,target_before=initial_target,target_after=target_fact(),target_modified=False,target_restored=False,failed_reference_modified=False,historical_snapshots_maps_or_RECORD_modified=False,Torch_executed=False,native_executed=False,source_gate_reexecuted=False,original_HIA_SOURCE_or_cold_reexecuted=False,transport_parts=len(transported["parts"]),outputs=dict(current_census=census,failed_reference_census=failed_pin,missing_candidates=missing_pin,archive_identities=archive_pin,transport_index=transport_index,input_inventory=input_inventory,controller=controller))
  receipt=put(out/"report.json",encoded(result))
  print(json.dumps(dict(result=result,receipt=receipt),sort_keys=True),flush=True)
 finally:os.close(lock_fd)

try:main()
except BaseException:
 if OUTPUT_CREATED and not(out/"failure.json").exists():
  put(out/"failure.json",encoded(dict(status="FAIL_READONLY_INSTALLED_MIRROR_CENSUS",traceback=traceback.format_exc(),original_failed_job=CFG["original_failed_job"],target_modified=False,target_restored=False,failed_reference_modified=False,Torch_executed=False,native_executed=False,automatic_retry=False)))
 raise
