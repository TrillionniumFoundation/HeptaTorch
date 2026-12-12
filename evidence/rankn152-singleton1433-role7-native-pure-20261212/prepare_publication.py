#!/usr/bin/env python3
"""Package completed role7 source and records; no gate or native execution."""
from pathlib import Path
import ast,base64,hashlib,io,json,lzma,os,re,stat,sys,tarfile,time,types,zlib
CONFIG=json.loads(r'''{"B":"/home/qq/heptatorch-work/20261210-96be4b2d","C":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs","T":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime","R":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch","output":"/home/qq/heptatorch-work/20261210-96be4b2d/publication-singleton1433-role7-native-pure-complete-v1","prefix":"evidence/rankn152-singleton1433-role7-native-pure-20261212","source_directories":[{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_dims_singleton_role7_1433_v1","role":"current23-producer-and-pure","expected_files":23,"exclude_prefixes":[]},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_dims_singleton1433_admission_v1","role":"current5-actual-own-cold-admission","expected_files":5,"exclude_prefixes":[]}],"roots":[{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_dims_singleton_role7_1433_v1","role":"current23-producer-and-pure","expected_files":23,"exclude_prefixes":[]},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_dims_singleton1433_admission_v1","role":"current5-actual-own-cold-admission","expected_files":5,"exclude_prefixes":[]},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_dims_singleton_role7_v1","role":"original22-complete-before","expected_files":22,"exclude_prefixes":[]},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_dims_singleton_role7_pure_v3","role":"original27-pure-correction-ancestor","expected_files":27,"exclude_prefixes":[]},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn152-singleton1433-current-admission-source-v1","role":"actual-f00d-source-and-authority-controls","exclude_prefixes":[]},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn152-singleton1433-role7-allocation-authority-v2","role":"actual-efd2-allocator-binding","exclude_prefixes":[]},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn152-singleton1433-original-role7-source-v1","role":"actual-f0b4-complete-source-controls","exclude_prefixes":[]},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn152-singleton1433-original-role7-native-v1","role":"actual-f155-current-native","exclude_prefixes":["source-inputs/","reference-capsule/reference-inputs/"]},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn152-singleton1433-original-role7-pure-v1","role":"actual-f1ca-complete-physical-replay","exclude_prefixes":[]},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn152-singleton1411-original-role7-native-v1","role":"prior1411-failure-history-rankn152-singleton1411-original-role7-native-v1","exclude_prefixes":["source-inputs/","reference-capsule/reference-inputs/"]},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn152-singleton1411-role7-oracle-environment-diagnosis-v1","role":"prior1411-failure-history-rankn152-singleton1411-role7-oracle-environment-diagnosis-v1","exclude_prefixes":[]},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn152-singleton1411-original-role7-pure-v2","role":"prior1411-failure-history-rankn152-singleton1411-original-role7-pure-v2","exclude_prefixes":[]}],"extra":[{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/rankn152-singleton1411-original-role7-native-intent-v1.json","bytes":8888,"sha256":"5c8bb32ea2da8f5e7e197438e32b4278081a6ca6a5f1bee3b1e7c92a14f0934f"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/rankn152-singleton1411-original-role7-native-intent-v2.json","bytes":11524,"sha256":"b94897bccaa9aee456145ed19eb0093d9dcb483d32b2cce2467529f8291ddb20"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/rankn152-singleton1411-original-role7-native-v2-actual-authority.json","bytes":11943,"sha256":"d005a5b1c728ed646b4e47c20860cabc1bb73ba411e9faf54ad9293bd23a404a"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/rankn152-singleton1411-original-role7-pure-intent-v2.json","bytes":7530,"sha256":"94feb8cb2227a065cd39d46f24b6b83785fb4a6398982baf57384900d7a913c1"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/rankn152-singleton1411-original-role7-pure-intent-v3.json","bytes":11283,"sha256":"c1dc97fc2d69169349a22fdf8ebbda6821841560d8d7073e51f9b56ef60c393e"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/rankn152-singleton1411-original-role7-pure-v2-actual-failure-authority.json","bytes":9766,"sha256":"6854ec199294e14ca8456b6dd9a5fbc3e1b9129fa2979141eb0b8c9842a0d139"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/rankn152-singleton1411-role7-pure-v2-transport-identity-diagnosis.json","bytes":9628,"sha256":"d4cc9b2755506fce9e0f414b2afc8cc1d8133f7c7a5b7c15870941a80adcc8b0"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/rankn152-singleton1411-original-role7-pure-v3-actual-authority.json","bytes":7273,"sha256":"27b50b423781fc1ced20fbda1bd124d2223dd42f71699ab082030478c6ae9cf2"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/root-reviewed-singleton1411-role7-independent-pure-v3.json","bytes":4062,"sha256":"253e4b896f4beddc1a8966f5f4aee478702fba89eb07a25adb365fc0553b68bb"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/prepare-singleton1411-role7-pure-v3-complete-review-handoff-v2.py","bytes":15283,"sha256":"34e129fb50d22640533171f277f7fd26dc95b8edf1293d7667314b9f91c53fa3"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/singleton1411-role7-pure-v3-review-handoff-v1-actual-failure-authority.json","bytes":7039,"sha256":"8f9203f1e9092e4042ae6d30b9327f64822151a1f3a732e71e71164db560a12c"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/prepare-singleton1411-role7-pure-v3-complete-review-handoff-v2-derivation.json","bytes":37280,"sha256":"bb78d701a38fa85c313213c25c8028276a7d82ea67523d8c50a97596a619f8a5"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/rankn152-singleton1411-original-role7-native-actual-authority-v1.json","bytes":9518,"sha256":"6f1d55d1abf1f97b5fa2da7e873a45679ce1dd747c3c96b8f9ac4fa3375c7648"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/rankn152-singleton1411-original-role7-native-launch-v1.json","bytes":4084,"sha256":"74ab7ec77391db6cc55497edfc85c7de58e9c85c87c4216e358bba64c2d42e61"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/rankn152-singleton1411-original-role7-request-derivation-v2.json","bytes":17362,"sha256":"4eac823aaf8127e661dbeb27036e50719bcf6ef13a228f813e2a7b6f30d9b3ef"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/root-reviewed-singleton1411-original-role7-native-v1.json","bytes":4543,"sha256":"d6e355bb3ff9bd083cc17cc9de353afe21e5d354a38b16a2692c65b20815cd28"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/root-reviewed-singleton1411-role7-original-environment-correction-v2.json","bytes":3028,"sha256":"75e624574ca3a3eafe0ad0b710dc084df977a4440b5218b7781862f32adf0563"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/root-reviewed-singleton1411-role7-independent-pure-v2.json","bytes":4493,"sha256":"42f4d1e290022ceaedfe268f0dde01bf1df90c4024b586f2ba71940850f36e86"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/diagnose-singleton1411-role7-oracle-environment-v1.py","bytes":8168,"sha256":"f5e6f4d8e505b6bb196dabecbf0956ac5f571e9b6605de49fce8512bbc46b9fe"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/prepare-rankn152-singleton1411-role7-independent-pure-source-v3.py","bytes":6833,"sha256":"48bd3dad49a702425c3d8feb70847fd1b575dbe54c855bbee4ac75488691f114"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/rankn152-singleton1411-role7-pure-source-payload-v3.json","bytes":100797,"sha256":"1a3f8b57b9f5ec1bb3f30eace2a296b1b69b09eebeeaa53850c8bc42c24a8ca5"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/rankn152-singleton1411-role7-production-payload-v1.json","bytes":317607,"sha256":"6fe8e3e82086c07067b5b7630e80eeb0eaf282bcc0d23b8a26fbe7ed1ee13cab"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/prepare-rankn152-singleton1411-role7-source-v1.py","bytes":10282,"sha256":"aa1428f69df41512260c16f19f15d8c55dad783ffc9140dbe83b328ce04c1aa7"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/prepare-singleton1411-role7-pure-v3-complete-review-handoff-v1.py","bytes":13717,"sha256":"3c3d9869510b0fd9aa7313a3adcf1066c8d1f3deadafd1b72a30d10893be81f7"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/rankn152-resource12-native-v2-actual-authority.json","bytes":17456,"sha256":"b0268c17f802c287302cf6838f47a2649900b5dc66ff3ad9abdeddaab470470c"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/scope-role7-pure-v3-independent-review-v1/independent-static-review.json","bytes":3810,"sha256":"6861c077cfcf9d1dc7492482bb30a6ae2e95d0b410ea871cf83d62e2729316d3"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/prepare-singleton1411-role7-native-pure-complete-light-publication-v1.py","bytes":36873,"sha256":"13bfba6d9d0b1298599a37bbf7dbae6c4fbc53676fc5e1784db0ecd22a62cab0"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/publication-singleton1411-role7-native-pure-light-v1/failure.json","bytes":1014,"sha256":"b150b8b5f80c6afd133c7e983a8ed43a2b92b4115791b7b3a42332a17d6d33eb"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/publication-singleton1411-role7-native-pure-light-v1/catalog.json","bytes":999099,"sha256":"75d602064c053c33a6309795cc40edb315f384fd2315e0f4a29369e04a5cf7db"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/singleton1411-role7-light-package-v1-actual-failure-authority.json","bytes":6796,"sha256":"f9caf842215c6b1969bbf45788a9ac3760d660612f651de6cfafc68b4eeceb4e"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/rankn152-singleton1433-original-role7-native-intent-v1.json","bytes":17830,"sha256":"e34059a6853e9dbb29fb4e7c6f34e51192485d1db43964d886adb2a37c6ee906"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/rankn152-singleton1433-original-role7-pure-intent-v1.json","bytes":16884,"sha256":"b05d29dce288d48b6ff6244ab4b56d1c7bfee58350222c6b0c51dbaa57533b52"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/rankn152-singleton1433-original-role7-native-v1-actual-authority.json","bytes":11782,"sha256":"aad5b73e5e58fe1f0abe4440f3ed869ff545f2b852ae30d41fbb0acb5a4ffdca"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/rankn152-singleton1433-original-role7-pure-v1-actual-authority.json","bytes":7170,"sha256":"82ddb0172966254099452e00144c8595e77677dbec77e6afa59e8e1f63681f0d"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/prepare-rankn152-singleton1433-original-role7-source-v1.py","bytes":9330,"sha256":"0b9be0cd4850a079537a18dc406456fcc750888c049d36e9b31d311a0e6e584f"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/rankn152-singleton1433-original-role7-source-payload-v1.json","bytes":137587,"sha256":"437cf2047ad13dbf090f41563e5bf418d50aabc57b13ea0b72040bea8327fdcb"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/restore-singleton1433-role7-selected-complete-evidence-v1-derivation.json","bytes":7636,"sha256":"c1cb95d92da18f2d244192df9df8983ce3db848067fd18bef6c05825e8b9f243"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/prepare-rankn152-singleton1433-current-admission-source-v1.py","bytes":6158,"sha256":"120d4c4e69043ccd582fd7f81afa092e6caa9b7a7b91e57a1ee39b1b68d78ef6"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/rankn152-singleton1433-current-admission-source-payload-v1.json","bytes":158518,"sha256":"af7294e1cd269968a04fb860133a139f464efd22456c75fef41a23375aa1e16f"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/rankn152-singleton1433-allocator-v1-actual-failure-authority.json","bytes":5039,"sha256":"29ed32be264a8ac95c97c49233de6fbef421b60196a17dd5887d211fc0e1daf2"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/prepare-rankn152-singleton1433-role7-allocator-v2.py","bytes":7072,"sha256":"0a9464e2a49a51a0c458ee69fbccfbf6ad3423e5ad52c42eaad3eb663d0fe4d4"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/prepare-rankn152-singleton1433-role7-allocator-v2-derivation.json","bytes":16206,"sha256":"10e26f738f86c67982aa111e932443a71c6ec815426a856297a07c14ab3257b3"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/root-reviewed-singleton1433-original-role7-native-v1.json","bytes":5797,"sha256":"9237448be4cdb93f7cd0d2d568ae66f315fd54bae3cca2e8fa5a53b36ecb786e"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/root-reviewed-singleton1433-original-role7-pure-v1.json","bytes":3659,"sha256":"ad1c7ecba6f6a7208a751108fbdbe81a977ddcb08e0e7f3141528cf012b3ea97"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/restore-singleton1411-role7-selected-complete-evidence-v1.py","bytes":3192,"sha256":"98290d685781079bf748e8d4bd554ab85b340eb5dc946e0dd130fcbac0d4a4c2"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/run-rankn152-singleton-copy1433-own-cold-recovery-v3.py","bytes":18032,"sha256":"70e1c6c07bf816c39d45a9c93ae821d92eefe92f1a76057829864f035fd746d8"}],"original_component_commit":"b34818bbc2092f16d4d79da36ceb97927035b544","native_job":"1a26a79b3b5-10ced-f155","native_report_sha256":"86807367edaee2da40c58c583eeb0fd3997ef25365d21e056820836b13fc38e3","pure_job":"1a26a846c48-10ced-f1ca","pure_report_sha256":"3f40fab8e9ba9614c6c6df7a4a3963c471cb7cb68115d833db282bac52b4428f","native_authority":{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/rankn152-singleton1433-original-role7-native-v1-actual-authority.json","bytes":11782,"sha256":"aad5b73e5e58fe1f0abe4440f3ed869ff545f2b852ae30d41fbb0acb5a4ffdca"},"pure_authority":{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/rankn152-singleton1433-original-role7-pure-v1-actual-authority.json","bytes":7170,"sha256":"82ddb0172966254099452e00144c8595e77677dbec77e6afa59e8e1f63681f0d"},"production_file_maps":{"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_dims_singleton_role7_1433_v1":{"admit.py":{"bytes":2827,"mode":420,"path":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_dims_singleton_role7_1433_v1/admit.py","sha256":"842c68b517e09a48b9377b05b05d6408f992b430d0bfafe5c7b2f11b988631ad"},"authority.py":{"bytes":15203,"mode":420,"path":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_dims_singleton_role7_1433_v1/authority.py","sha256":"6637bbf920e8df1f5392bf77ab82a80bc42a39f6c8d73332a6054aba627d8c7a"},"binding-derivation.json":{"bytes":1018573,"mode":420,"path":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_dims_singleton_role7_1433_v1/binding-derivation.json","sha256":"7b4056c1cf789bfaa2c8c567edd974641ccf24058a3763e5a3d746d470457fde"},"build_binding.py":{"bytes":4088,"mode":420,"path":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_dims_singleton_role7_1433_v1/build_binding.py","sha256":"4453573aeb205affff50d0eab51ee365ff183423126255733ac8ca114cb1ff1f"},"capacity.py":{"bytes":15442,"mode":420,"path":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_dims_singleton_role7_1433_v1/capacity.py","sha256":"41d5612433b35d8c1f4f982e941c5af68e77620c31512245f14142d09534b3ac"},"capture.py":{"bytes":2308,"mode":420,"path":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_dims_singleton_role7_1433_v1/capture.py","sha256":"3f4d41a93682584ef5cb4c8a1a6143bd2a4b24a860055b0fa32fd90bcc6cfb29"},"framework-derivation.json":{"bytes":225987,"mode":420,"path":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_dims_singleton_role7_1433_v1/framework-derivation.json","sha256":"8e81beb66c6886307f3e3800c20fa67ac349edb9be3785f9d50c7ebad5b3feb9"},"gate.py":{"bytes":20316,"mode":420,"path":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_dims_singleton_role7_1433_v1/gate.py","sha256":"ae3f84c6c1d3b668b00809c381d1d7167c0cac05935e07808a9c74028d5f7cd2"},"limits.py":{"bytes":4450,"mode":420,"path":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_dims_singleton_role7_1433_v1/limits.py","sha256":"7fd8602d917b7af9dea8862a690c9bf3bdc8b4bf0d1df7412830b251aa6c2886"},"original_gate.py":{"bytes":13687,"mode":420,"path":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_dims_singleton_role7_1433_v1/original_gate.py","sha256":"48cdc63d1b646719dc73261b875fe124d7c4a46dc0a4d2850c4d4f5d903d2a40"},"owner_client.py":{"bytes":9781,"mode":420,"path":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_dims_singleton_role7_1433_v1/owner_client.py","sha256":"71064c911c47b1563337217004bb8de1c35e9509c055917ddb0b361ead281072"},"pagination-derivation.json":{"bytes":250666,"mode":420,"path":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_dims_singleton_role7_1433_v1/pagination-derivation.json","sha256":"4261fdd5f5a1af955ba078838866c441f9f4aa3ca09911ac9d5124b50f87abe9"},"pagination_controls.py":{"bytes":7234,"mode":420,"path":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_dims_singleton_role7_1433_v1/pagination_controls.py","sha256":"6454a8ae16ad5dc52f170a2d59dabc998a310000a158949291f60f89b30f0c26"},"physical_replay.py":{"bytes":17408,"mode":420,"path":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_dims_singleton_role7_1433_v1/physical_replay.py","sha256":"348227e01bb8a45bdcba83c3d172b28a37e7947fd79bde62ba1294a172b32426"},"protocol.py":{"bytes":4215,"mode":420,"path":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_dims_singleton_role7_1433_v1/protocol.py","sha256":"06d395f53a43ed1b66ba985e18fbf52e102d961664140776facb935f5c0ec237"},"qualify.py":{"bytes":8872,"mode":420,"path":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_dims_singleton_role7_1433_v1/qualify.py","sha256":"2f48c02581864d06bac0b8497cd7fcb4009b49def2944a05c166d169eded5606"},"read_record.py":{"bytes":12602,"mode":420,"path":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_dims_singleton_role7_1433_v1/read_record.py","sha256":"54eeb930429d1fa11c16d726daef64a0081ee6bbbb5cd70962f4c172af6ac608"},"reader_controls.py":{"bytes":3028,"mode":420,"path":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_dims_singleton_role7_1433_v1/reader_controls.py","sha256":"8004c4c298386a2782f9e9134f29b956502d7885d6c875979952646128b84b15"},"resource-domain.json":{"bytes":36021,"mode":420,"path":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_dims_singleton_role7_1433_v1/resource-domain.json","sha256":"01100d0cc851472f76d9023398bc831e58a3f5a2f6a25573f96a5627d471c607"},"selected_scope.py":{"bytes":6785,"mode":420,"path":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_dims_singleton_role7_1433_v1/selected_scope.py","sha256":"b9df7db97766d5e20e4c8c015ce95bc27004deb5e0a9479cf5b7098b14380676"},"source-contract.json":{"bytes":4266,"mode":420,"path":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_dims_singleton_role7_1433_v1/source-contract.json","sha256":"03f6d70b290a828ca3b1cccb349cd7e0caecd70629aa32be8e4f609db2859f39"},"source_controls.py":{"bytes":9933,"mode":420,"path":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_dims_singleton_role7_1433_v1/source_controls.py","sha256":"9877539a23c73c1ac749800b83f74a4e5889f59f9519ced49019a58f3671601d"},"support.py":{"bytes":15028,"mode":420,"path":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_dims_singleton_role7_1433_v1/support.py","sha256":"5e66e9d5c187543cc3608c3adfc3865dd6d7a78fba4ea4c9716610e44666981e"}},"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_dims_singleton1433_admission_v1":{"admit.py":{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_dims_singleton1433_admission_v1/admit.py","bytes":23900,"sha256":"721fb650811ba747134fc204dd5baf1280cce8acd7cea543e2b691f66e80e93c","mode":420},"build_binding.py":{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_dims_singleton1433_admission_v1/build_binding.py","bytes":4088,"sha256":"63d0a22164f16d988ca594e98dc5713dfdeee7a1835454f0e52d6ed2ae343047","mode":420},"derivation.json":{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_dims_singleton1433_admission_v1/derivation.json","bytes":109729,"sha256":"deed01378003715f6471eb5ada57cef87e705f18e678178131f883fc34b5aee0","mode":420},"source_controls.py":{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_dims_singleton1433_admission_v1/source_controls.py","bytes":4473,"sha256":"9622d6144b810b731f6f87461d6acbbcf344bc444aac619845bcc3b122574577","mode":420},"source-contract.json":{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_dims_singleton1433_admission_v1/source-contract.json","bytes":1379,"sha256":"a4df219aca1ad1ba2341af41ec808973d65c0b0ffb16cc81ebeae0bace450ad2","mode":420}}},"original22_files":{"owner_client.py":{"bytes":9781,"sha256":"71064c911c47b1563337217004bb8de1c35e9509c055917ddb0b361ead281072"},"protocol.py":{"bytes":4215,"sha256":"06d395f53a43ed1b66ba985e18fbf52e102d961664140776facb935f5c0ec237"},"capture.py":{"bytes":2308,"sha256":"3f4d41a93682584ef5cb4c8a1a6143bd2a4b24a860055b0fa32fd90bcc6cfb29"},"physical_replay.py":{"bytes":17408,"sha256":"9c470e6911763ce5c80e35103ae0d2603d54f1826962d9f9dcdd45c4b66d9313"},"original_gate.py":{"bytes":13687,"sha256":"48cdc63d1b646719dc73261b875fe124d7c4a46dc0a4d2850c4d4f5d903d2a40"},"limits.py":{"bytes":4450,"sha256":"7fd8602d917b7af9dea8862a690c9bf3bdc8b4bf0d1df7412830b251aa6c2886"},"capacity.py":{"bytes":15429,"sha256":"b751baabd738f596bea208bba2e36982629fc7726cc4d34b5d69b03ec2f70c4a"},"gate.py":{"bytes":20316,"sha256":"ae3f84c6c1d3b668b00809c381d1d7167c0cac05935e07808a9c74028d5f7cd2"},"support.py":{"bytes":13714,"sha256":"2b3b24a9a3973369e67ed536dcbc222089e1b0f7f35043b535605c74e4fba263"},"qualify.py":{"bytes":8872,"sha256":"63d598904f638228742917d2d9b4d88f77849ec461683c901c09a463f72f4a42"},"read_record.py":{"bytes":12460,"sha256":"3fa1b84a1008435f33e78d59e784f6e7cd0884f265c734f25f02e5259fc13b63"},"source_controls.py":{"bytes":9939,"sha256":"492be0a3f01da9a3c0e50a324bda6fce84f6b3ad11bf7eece2346f68221a1fc4"},"resource-domain.json":{"bytes":36021,"sha256":"01100d0cc851472f76d9023398bc831e58a3f5a2f6a25573f96a5627d471c607"},"authority.py":{"bytes":15203,"sha256":"6637bbf920e8df1f5392bf77ab82a80bc42a39f6c8d73332a6054aba627d8c7a"},"pagination_controls.py":{"bytes":7234,"sha256":"6454a8ae16ad5dc52f170a2d59dabc998a310000a158949291f60f89b30f0c26"},"pagination-derivation.json":{"bytes":250666,"sha256":"4261fdd5f5a1af955ba078838866c441f9f4aa3ca09911ac9d5124b50f87abe9"},"framework-derivation.json":{"bytes":225987,"sha256":"8e81beb66c6886307f3e3800c20fa67ac349edb9be3785f9d50c7ebad5b3feb9"},"build_binding.py":{"bytes":4088,"sha256":"4453573aeb205affff50d0eab51ee365ff183423126255733ac8ca114cb1ff1f"},"admit.py":{"bytes":21953,"sha256":"9140883824d009ec931e69f35cf4c5b5b8a9273961b2eaafc78294e1434cb314"},"selected_scope.py":{"bytes":6785,"sha256":"b9df7db97766d5e20e4c8c015ce95bc27004deb5e0a9479cf5b7098b14380676"},"binding-derivation.json":{"bytes":185654,"sha256":"c826c2061b41a83f3404621849da6149bd7e7aef351e68c13d849f51fad677c4"},"source-contract.json":{"bytes":3802,"sha256":"f2377c40b53bdeacc47d8f18a986ded3ccd3d90953cbc40d859f5cea4f9b9d0d"}},"restorer":{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/restore-singleton1433-role7-selected-complete-evidence-v1.py","bytes":3192,"sha256":"bda26bcf7743c2eb383faf5be5993284c6a468e35f3425344f1ace8c465a9ee1"},"restorer_derivation":{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/restore-singleton1433-role7-selected-complete-evidence-v1-derivation.json","bytes":7636,"sha256":"c1cb95d92da18f2d244192df9df8983ce3db848067fd18bef6c05825e8b9f243"},"published_original_restorer":{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/restore-singleton1411-role7-selected-complete-evidence-v1.py","bytes":3192,"sha256":"98290d685781079bf748e8d4bd554ab85b340eb5dc946e0dd130fcbac0d4a4c2"},"old_packager":{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/prepare-singleton1411-role7-native-pure-complete-light-publication-v2.py","bytes":41581,"sha256":"ef49c64c35408ad70b127fc7f701757f4341ccdf7f2d52ac6361707b674ba07e"}}''')
P=Path(CONFIG["output"]);R=Path(CONFIG["R"]);C=Path(CONFIG["C"])
PREFIX=CONFIG["prefix"];CAS=P/"cas";PAYLOAD=P/"payload"
WATCH={};INCLUDED={};EXTERNAL={};ROOTS=[];PAYLOAD_MAP={}
def need(v,m):
 if not v:raise AssertionError(m)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def gitsha(raw):return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
def metadata(st):return(st.st_dev,st.st_ino,st.st_size,st.st_mode,st.st_mtime_ns,st.st_ctime_ns,st.st_nlink)
def whole(path,pin=None):
 path=Path(path);a=path.lstat();need(stat.S_ISREG(a.st_mode)and not path.is_symlink()and a.st_nlink==1,"single-link regular original "+str(path))
 sh=hashlib.sha256();count=0
 with path.open("rb")as stream:
  for chunk in iter(lambda:stream.read(1048576),b""):count+=len(chunk);sh.update(chunk)
 b=path.lstat();need(metadata(a)==metadata(b)and count==a.st_size and(pin is None or sh.hexdigest()==pin),"whole stable original "+str(path))
 row=dict(original_path=str(path),bytes=count,sha256=sh.hexdigest(),mode=stat.S_IMODE(a.st_mode))
 need(str(path)not in WATCH or WATCH[str(path)]==row,"stable repeated original");WATCH[str(path)]=row;return row
def read(path,pin=None):
 row=whole(path,pin);data=Path(path).read_bytes();need(len(data)==row["bytes"]and sha(data)==row["sha256"],"complete bound input");return data
def write(path,raw,mode=0o644):
 path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb")as stream:stream.write(raw)
 path.chmod(mode)
def encoded(value):return(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def dump(path,value):write(path,encoded(value))
def add(path,pin=None,included=True,reason=None):
 row=whole(path,pin)
 if included:
  key=row["sha256"];target=CAS/key
  if not target.exists():
   with Path(path).open("rb")as src,target.open("xb")as dst:
    for chunk in iter(lambda:src.read(1048576),b""):dst.write(chunk)
   need(target.stat().st_size==row["bytes"]and sha(target.read_bytes())==key,"whole CAS copy")
  INCLUDED[str(path)]=row
 else:
  EXTERNAL[str(path)]={**row,"reason":reason}
 return row
def tool(result):
 need(result["isError"]is False,"original successful H tool")
 values=[x["text"]for x in result["content"]if x["type"]=="text"];need(len(values)==1,"complete raw H text")
 return json.loads(values[0])
def actual(authority,job,report_pin):
 original=read(authority["path"],authority["sha256"]);a=json.loads(original)
 st=tool(a["terminal"]);out=tool(a["output"]);launch=tool(a["launch"])
 need(st["job_id"]==out["job_id"]==launch["job"]["id"]==job and st["state"]=="succeeded"and st["exit_code"]==0 and st["terminal_publication_confirmed"]is True and st["output_complete"]is True and st["output_durable"]is True and st["cancelled"]is False and st["timed_out"]is False,"actual full terminal")
 for name in("stdout","stderr"):
  row=out[name];raw=bytes.fromhex(row["bytes_hex"])
  need(row["offset"]==0 and row["next_offset"]==row["size"]==len(raw)and row["eof"]is True and raw.decode()==row["text"],"complete actual raw H stream")
  need(st["log_bytes"][name]["seen"]==st["log_bytes"][name]["stored"]==len(raw)and st["log_synced"][name]is True and st["log_truncated"][name]is False and st["log_errors"][name]is None,"complete durable H bytes")
 need(out["stderr"]["size"]==0,"zero actual stderr")
 emitted=json.loads(out["stdout"]["text"].splitlines()[-1]);need(emitted["report_sha256"]==report_pin,"actual emitted whole report identity")
 return a,emitted
def emit(rel,raw,origin=None):
 need(rel not in PAYLOAD_MAP and not rel.startswith("/")and".."not in Path(rel).parts,"unique safe publication path")
 dest=PAYLOAD/rel;write(dest,raw)
 row=dict(path=rel,mode="100644",type="blob",bytes=len(raw),sha256=sha(raw),git_sha1=gitsha(raw),source=str(dest),original=origin)
 try:raw.decode("utf8");row["encoding"]="utf8"
 except UnicodeDecodeError:row["encoding"]="binary"
 PAYLOAD_MAP[rel]=row;return row
def original_payload(path,rel):
 row=INCLUDED[str(path)];return emit(rel,read(path,row["sha256"]),dict(path=str(path),mode=row["mode"],sha256=row["sha256"]))
def deny(event,args):
 if event in("subprocess.Popen","os.system","os.fork","os.posix_spawn","resource.prlimit","resource.setrlimit"):raise RuntimeError("publication cannot execute product")
 if event=="import"and args and(args[0]=="torch"or args[0].startswith("torch.")):raise RuntimeError("no Torch")

def verify_publication_derivation():
 old=read(CONFIG["old_packager"]["path"],CONFIG["old_packager"]["sha256"])
 d=json.loads(read(C/"prepare-singleton1433-role7-native-pure-complete-publication-v1-derivation.json"));current=read(Path(__file__))
 need(d["before"]["text"].encode()==old and d["after"]["text"].encode()==current
  and d["before"]["sha256"]==sha(old)and d["after"]["sha256"]==sha(current),"complete packager originals")
 forward=old
 for e in d["edits"]:
  a,b=e["before"].encode(),e["after"].encode();need(forward.count(a)==e["count"],"full packager forward boundary")
  forward=forward.replace(a,b,e["count"])
 need(forward==current,"complete packager forward")
 for e in reversed(d["edits"]):
  a,b=e["before"].encode(),e["after"].encode();need(forward.count(b)==e["count"],"full packager inverse boundary")
  forward=forward.replace(b,a,e["count"])
 need(forward==old,"complete original packager inverse")
 rd=json.loads(read(CONFIG["restorer_derivation"]["path"],CONFIG["restorer_derivation"]["sha256"]))
 before=read(rd["before"]["path"],rd["before"]["sha256"]);after=read(rd["after"]["path"],rd["after"]["sha256"])
 need(rd["before"]["text"].encode()==before and rd["after"]["text"].encode()==after and len(rd["edits"])==1,"whole restorer schema inverse")
 change=rd["edits"][0];a,b=change["before"].encode(),change["after"].encode()
 need(before.count(a)==after.count(b)==1 and before.replace(a,b)==after and after.replace(b,a)==before,"only restorer catalog schema")
 return dict(status="PASS_COMPLETE_PUBLISHED_PACKAGER_AND_RESTORER_DERIVATIONS",
  original_packager_sha256=sha(old),new_packager_sha256=sha(current),edits=len(d["edits"]),
  original_restorer_sha256=sha(before),new_restorer_sha256=sha(after),restorer_schema_edits=1,native_Torch_or_gate_executed=False)

def verify_actual_source(path,authority_pin,job,report_path,report_pin):
 a=json.loads(read(path,authority_pin));st=tool(a["terminal"]);out=tool(a["output"]);launch=tool(a["launch"])
 need(st["job_id"]==out["job_id"]==launch["job"]["id"]==job and st["state"]=="succeeded"and st["exit_code"]==0
  and st["terminal_publication_confirmed"]is True and st["output_complete"]is True and st["output_durable"]is True
  and st["cancelled"]is st["timed_out"]is False,"actual source terminal")
 for name in("stdout","stderr"):
  row=out[name];raw=bytes.fromhex(row["bytes_hex"])
  need(row["offset"]==0 and row["next_offset"]==row["size"]==len(raw)and row["eof"]is True and raw.decode()==row["text"],"complete source raw H")
  need(st["log_bytes"][name]["seen"]==st["log_bytes"][name]["stored"]==len(raw)
   and st["log_synced"][name]is True and st["log_truncated"][name]is False and st["log_errors"][name]is None,"complete durable source H")
 report=json.loads(read(report_path,report_pin))
 need(out["stderr"]["size"]==0 and json.loads(out["stdout"]["text"].splitlines()[-1])==report,"entire source emitted report")
 return dict(job=job,report_sha256=report_pin,authority_sha256=authority_pin,status=report["status"],native_executed=False)

def verify_current_source_inverses():
 current=Path(CONFIG["source_directories"][0]["path"]);admission=Path(CONFIG["source_directories"][1]["path"])
 for spelling,expected in CONFIG["production_file_maps"].items():
  root=Path(spelling);actual={str(p.relative_to(root))for p in root.rglob("*")if p.is_file()}
  need(actual==set(expected),"complete current production census")
  for name,pin in expected.items():
   row=INCLUDED[str(root/name)];need(row["sha256"]==pin["sha256"]and row["bytes"]==pin["bytes"]and row["mode"]==pin["mode"],"all28 production bytes/modes")
 d=json.loads(read(current/"binding-derivation.json"));old=Path(d["parent_directory"])
 need(set(d["original22"])==set(CONFIG["original22_files"]),"complete22 parent census")
 for name,row in d["original22"].items():
  data=read(old/name,row["sha256"]);need(data==row["text"].encode()and len(data)==row["bytes"]
   and row["sha256"]==CONFIG["original22_files"][name]["sha256"],"whole embedded original22")
 for mod in d["whole_module_derivations"]:
  before=read(old/mod["name"],mod["original"]["sha256"]);after=read(current/mod["name"],mod["after_sha256"]);work=before
  for e in mod["edits"]:
   a,b=e["before"].encode(),e["after"].encode();need(work.count(a)==e["count"],"whole7 forward");work=work.replace(a,b,e["count"])
  need(work==after,"whole7 new identity")
  for e in reversed(mod["edits"]):
   a,b=e["before"].encode(),e["after"].encode();need(work.count(b)==e["count"],"whole7 reverse");work=work.replace(b,a,e["count"])
  need(work==before,"complete7 original inverse")
 need(len(d["whole_module_derivations"])==7,"all7 changed modules")
 for name in d["unchanged"]:need(read(current/name)==read(old/name),"complete unchanged inherited source")
 ancestor=d["corrected_reader_ancestor"];before=read(ancestor["path"],ancestor["sha256"]);after=read(current/"physical_replay.py");work=before
 for e in ancestor["edits"]:
  a,b=e["before"].encode(),e["after"].encode();need(work.count(a)==e["count"],"corrected pure ancestor boundary");work=work.replace(a,b,e["count"])
 need(work==after,"full two-identity corrected reader ancestry")
 for e in reversed(ancestor["edits"]):
  a,b=e["before"].encode(),e["after"].encode();need(work.count(b)==e["count"],"corrected reader inverse boundary");work=work.replace(b,a,e["count"])
 need(work==before,"corrected reader whole original inverse")
 a=json.loads(read(admission/"derivation.json"));need(len(a["modules"])==2,"all2 admission module inverses")
 for mod in a["modules"]:
  before=read(mod["original"]["path"],mod["original"]["sha256"]);after=read(mod["derived"]["path"],mod["derived"]["sha256"])
  need(before==mod["original"]["text"].encode()and after==mod["derived"]["text"].encode(),"whole2 declared modules");work=before
  for e in mod["edits"]:
   aa,bb=e["before"].encode(),e["after"].encode();need(work.count(aa)==e["count"],"whole2 forward");work=work.replace(aa,bb,e["count"])
  need(work==after,"whole2 derived equality")
  for e in reversed(mod["edits"]):
   aa,bb=e["before"].encode(),e["after"].encode();need(work.count(bb)==e["count"],"whole2 reverse");work=work.replace(bb,aa,e["count"])
  need(work==before,"whole2 original equality")
  current_text=after.decode();current_defs={n.name:ast.get_source_segment(current_text,n)for n in ast.parse(current_text).body if isinstance(n,ast.FunctionDef)}
  for sec in mod.get("section_sources",[]):
   complete=read(sec["path"],sec["sha256"]);need(len(complete)==sec["bytes"],"complete cold original")
   text=complete.decode();definitions={n.name:ast.get_source_segment(text,n)for n in ast.parse(text).body if isinstance(n,ast.FunctionDef)}
   for name in sec["complete_functions_preserved"]:need(definitions[name]==current_defs[name],"complete unchanged cold definition")
 return dict(status="PASS_23_PLUS5_FULL_SOURCE_AND_ALL_WHOLE_MODULE_INVERSES",production_files=28,
  original22=22,producer_module_inverses=7,corrected_reader_identity_inverse=2,admission_module_inverses=2,native_Torch_or_gate_executed=False)


def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"fixed isolated publication interpreter")
 sys.addaudithook(deny);P.mkdir(parents=True,exist_ok=False);CAS.mkdir();PAYLOAD.mkdir();started=time.monotonic()
 correction=verify_publication_derivation();dump(P/"publication-derivation-proof.json",correction)
 native_root=Path(CONFIG["B"])/"rankn152-singleton1433-original-role7-native-v1"
 pure_root=Path(CONFIG["B"])/"rankn152-singleton1433-original-role7-pure-v1"
 nr=json.loads(read(native_root/"report.json",CONFIG["native_report_sha256"]));pr=json.loads(read(pure_root/"report.json",CONFIG["pure_report_sha256"]))
 na,ne=actual(CONFIG["native_authority"],CONFIG["native_job"],CONFIG["native_report_sha256"])
 pa,pe=actual(CONFIG["pure_authority"],CONFIG["pure_job"],CONFIG["pure_report_sha256"])
 need(nr["status"]=="PASS_ORIGINAL_ROLE7_128MiB_SAME_REQUEST_RECOVERY_NATIVE_ONLY"and pr["status"]=="PASS_ORIGINAL_ROLE7_128MiB_AND_COMPLETE_PHYSICAL_REPLAY","actual role7 native and pure")
 need(nr["source_sha256"]==pr["source_sha256"]=="87bff1d98bd790374bebaff036945ed9f5d7b0a817dfbe80ec7eff157e12e685"
      and nr["native_sha256"]==pr["native_sha256"]=="d0d3186aa178d03c45b9f89425ae5dcb4cf7e2bbb9e010f5d10e1700773c2817"
      and nr["selected_original_role"]==pr["selected_original_role"]==7 and nr["cases"]==pr["cases"]==1
      and nr["frames"]==pr["frames"]==25 and nr["counts"]==pr["counts"]==ne["counts"],"one exact candidate and complete counters")
 need(nr["native_request_timeout_seconds"]==120 and nr["native_timeout_seconds"]==1800
      and nr["maximum_output_bytes"]==134217728 and pr["maximum_I64_result128MiB_completely_compared"]is True
      and nr["Owner_capture_limit_bytes"]==pr["Owner_capture_limit_bytes"]==536870912
      and nr["wire_limit_unchanged"]==pr["wire_limit_unchanged"]==1048576,"entire original resource domain")
 need(nr["old_roles0_to6_repeated"]is False and pr["old_roles0_to6_repeated"]is False
      and nr["resource12_qualified"]is False and pr["all_fixed12_resource_and_recovery_gates_replayed"]is False
      and pr["other_candidate_qualification_transferred"]is False,"scope and retained failure boundaries")
 need(pe["cases"]==1 and pe["frames"]==25 and pe["Owner_files"]==9,"actual pure emitted denominator")
 for spec in CONFIG["roots"]:
  root=Path(spec["path"]);census=[]
  for path in sorted(root.rglob("*")):
   st=path.lstat()
   if stat.S_ISDIR(st.st_mode):continue
   need(stat.S_ISREG(st.st_mode)and not path.is_symlink(),"only complete regular selected tree")
   rel=str(path.relative_to(root));census.append(rel)
   reason=next((prefix for prefix in spec["exclude_prefixes"]if rel.startswith(prefix)),None)
   add(path,included=reason is None,reason=("External complete source/reference snapshot under "+reason)if reason else None)
  if "expected_files"in spec:need(len(census)==spec["expected_files"],"frozen complete production census")
  ROOTS.append(dict(root=str(root),role=spec["role"],complete_regular_file_census=census,excluded_prefixes=spec["exclude_prefixes"]))
 for row in CONFIG["extra"]:need(add(row["path"],row["sha256"])["bytes"]==row["bytes"],"whole exact authority/controller original")
 add(CONFIG["restorer"]["path"],CONFIG["restorer"]["sha256"]);add(Path(__file__))
 add(C/"prepare-singleton1433-role7-native-pure-complete-publication-v1-derivation.json");add(P/"publication-derivation-proof.json");add(CONFIG["old_packager"]["path"],CONFIG["old_packager"]["sha256"])
 inverse=verify_current_source_inverses();dump(P/"source-inverse-proof.json",inverse);add(P/"source-inverse-proof.json")
 source_records=[
 ("rankn152-singleton1433-current-admission-source-v1","c91a90721eae4afb6a6b11f28cf82234c4a7ac2f92d9633558f7267ea7d93a97","1a26a5fbdfa-10ced-f00d","99e36b7da68adac173a802a3531bf9630c2e73215ff0f1df809684e0e427c79b"),
 ("rankn152-singleton1433-role7-allocation-authority-v2","47325039b277f9bc88b5aede9e6fa10f8c3b7196e1d6d26b7b95f0f701cb5fd9","1a26a5d0858-10ced-efd2","d624c762eff6ac9e562e00493156fedd14891ac424c581a4e41ecb4ba4efef82"),
 ("rankn152-singleton1433-original-role7-source-v1","2c0d96608bf86ab460b3b4f65d78e6cd137a500d19a7beef1746fd0ab4e8dfcb","1a26a6a6c74-10ced-f0b4","56109514adf6d3d58349c96bd04c8ef8b471f0770473c16590a154d134ba34f5")]
 actual_sources=[]
 for root,ap,job,rp in source_records:
  directory=Path(CONFIG["B"])/root
  actual_sources.append(verify_actual_source(directory/"actual-authority-raw-v1.json",ap,job,directory/"report.json",rp))
 dump(P/"actual-source-allocator-admission-proof.json",actual_sources);add(P/"actual-source-allocator-admission-proof.json")
 owners=[]
 for path in sorted((native_root/"owners").iterdir()):
  need(path.name.endswith(".owner.xz"),"complete raw Owner naming")
  digest=hashlib.sha256();length=0
  with lzma.open(path,"rb")as stream:
   for chunk in iter(lambda:stream.read(1048576),b""):length+=len(chunk);digest.update(chunk);need(length<=536870912,"original complete per-Owner bound")
  need(digest.hexdigest()==path.name[:-9],"whole raw Owner identity")
  owners.append(dict(path=str(path),compressed_bytes=INCLUDED[str(path)]["bytes"],compressed_sha256=INCLUDED[str(path)]["sha256"],raw_bytes=length,raw_sha256=digest.hexdigest()))
 need(len(owners)==pr["Owner_files"]==9 and sum(x["raw_bytes"]for x in owners)==pr["Owner_raw_bytes"],"all nine original Owners fully decoded and hashed")
 catalog=dict(schema="heptatorch.singleton1433-role7-selected-complete-catalog.v1",included=[INCLUDED[k]for k in sorted(INCLUDED)],external=[EXTERNAL[k]for k in sorted(EXTERNAL)],complete_roots=ROOTS,complete_original_Owner_records=owners,source_snapshot_boundary="Physical source-inputs and reference-capsule/reference-inputs snapshots remain external with whole SHA256/bytes/mode. All selected production, execution metadata, raw25 frame streams and all9 compressed Owner originals are included.",native_job=CONFIG["native_job"],pure_job=CONFIG["pure_job"],old_native_failure="1a269eb350a-10ced-e524",old_pure_failure="1a269f9bc96-10ced-e61c",original_failed_large_request="1a2698a7f1e-10ced-db47")
 catalog_raw=encoded(catalog);write(P/"catalog.json",catalog_raw)
 archive=P/"complete-selected-evidence.cas.tar.xz"
 with tarfile.open(archive,"w:xz",preset=6,format=tarfile.PAX_FORMAT)as tf:
  for source in sorted(CAS.iterdir()):
   info=tarfile.TarInfo("cas/"+source.name);info.size=source.stat().st_size;info.mode=0o444;info.mtime=0;info.uid=info.gid=0;info.uname=info.gname=""
   with source.open("rb")as stream:tf.addfile(info,stream)
 restore_raw=read(CONFIG["restorer"]["path"],CONFIG["restorer"]["sha256"])
 module=types.ModuleType("role7_selected_complete_restorer");module.__file__=CONFIG["restorer"]["path"];exec(compile(restore_raw,module.__file__,"exec",dont_inherit=True,optimize=0),module.__dict__)
 restored=module.restore(archive,P/"catalog.json",P/"roundtrip",sha(catalog_raw))
 for row in catalog["included"]:
  target=P/"roundtrip"/module.safe_original(row["original_path"])
  need(target.read_bytes()==read(row["original_path"],row["sha256"])and stat.S_IMODE(target.stat().st_mode)==row["mode"],"each restored complete original equals live bytes/mode")
 for row in catalog["external"]:need(whole(row["original_path"],row["sha256"])=={k:v for k,v in row.items()if k!="reason"},"all excluded originals remain explicitly bound")
 for root in ROOTS:
  need(sorted(str(p.relative_to(root["root"]))for p in Path(root["root"]).rglob("*")if p.is_file())==sorted(root["complete_regular_file_census"]),"complete source/execution tree census unchanged")
 for source in CONFIG["source_directories"]:
  root=Path(source["path"])
  for path in sorted(root.rglob("*")):
   if path.is_file():original_payload(path,str(path.relative_to(R)))
 # Every explicit controller, intent, root review and raw-H authority is a full direct leaf.
 for row in CONFIG["extra"]:original_payload(Path(row["path"]),PREFIX+"/control/"+Path(row["path"]).name)
 for root in ROOTS[2:]:
  base=Path(root["root"])
  for rel in root["complete_regular_file_census"]:
   path=base/rel
   if str(path)in INCLUDED and len(Path(rel).parts)==1 and Path(rel).suffix in(".json",".jsonl")and INCLUDED[str(path)]["bytes"]<=65536:
    original_payload(path,PREFIX+"/results/"+base.name+"/"+rel)
 emit(PREFIX+"/restore_selected.py",restore_raw,dict(path=CONFIG["restorer"]["path"],sha256=CONFIG["restorer"]["sha256"]))
 original_payload(C/"prepare-singleton1433-role7-native-pure-complete-publication-v1-derivation.json",PREFIX+"/publication-derivation.json")
 original_payload(P/"publication-derivation-proof.json",PREFIX+"/publication-derivation-proof.json")
 original_payload(P/"source-inverse-proof.json",PREFIX+"/source-inverse-proof.json")
 original_payload(P/"actual-source-allocator-admission-proof.json",PREFIX+"/actual-source-allocator-admission-proof.json")
 emit(PREFIX+"/catalog.json",catalog_raw)
 dump(P/"restore-report.json",restored);emit(PREFIX+"/restore-report.json",encoded(restored))
 archive_raw=archive.read_bytes();archive_parts=[]
 for ordinal,offset in enumerate(range(0,len(archive_raw),9000000)):
  rel=PREFIX+"/archive/complete-selected-evidence.cas.tar.xz.part-%04d"%ordinal
  row=emit(rel,archive_raw[offset:offset+9000000]);archive_parts.append({k:row[k]for k in("path","bytes","sha256","git_sha1")})
 result_scope=dict(source_sha256=nr["source_sha256"],native_sha256=nr["native_sha256"],source_functions=1433,native_job=CONFIG["native_job"],pure_job=CONFIG["pure_job"],native_report_sha256=CONFIG["native_report_sha256"],pure_report_sha256=CONFIG["pure_report_sha256"],original_role=7,original_plan_roles=12,original_count=1,original_request_timeout_seconds=120,maximum_result_bytes=134217728,frames=25,Owner_files=9,Owner_raw_bytes=sum(x["raw_bytes"]for x in owners),complete_raw_frames_and_all_Owners_archived=True,all23_current_and5_admission_sources_direct=True,all22_original_sources_and27_corrected_ancestor_sources_archived=True,old_failures_retained=True,full_resource12_qualified=False,full135318_qualified=False,other_candidate_qualification_transferred=False,external_source_snapshot_files=len(EXTERNAL),external_source_snapshot_bytes=sum(x["bytes"]for x in EXTERNAL.values()))
 emit(PREFIX+"/scope.json",encoded(result_scope))
 readme=("# Original role7 on1433: 128 MiB singleton I64 recovery\n\n"
  "This package records own1433 source "+nr["source_sha256"]+" and its own compiled image "+nr["native_sha256"]+". Actual native f155 and independent pure f1ca passed the same one original role7. The original120-second read deadline,1800-second native/pure budgets,CPU200/4GiB,65536 margin,128 pressure attempts,512MiB full Owner capture ceiling and1MiB wire ceiling are unchanged.\n\n"
  "The exact pressure request returned status3 with complete Owner equality, then the same112-byte request recovered after restoring the original limit. The complete128MiB output was compared, with full metadata,Storage/Version independence,three releases,three stale refusals and five audits. All25 raw frames and nine compressed Owner originals are included and restored; expanded Owner bytes total "+str(pr["Owner_raw_bytes"])+". An OS-level failure is not attributed to a particular internal allocation.\n\n"
  "All23 current producer/pure sources and five current1433 admission sources are direct Git files. The complete original22 and corrected27-source ancestor are archived. Seven complete producer module inverses,two admission module inverses,and the corrected reader two-identity inverse are checked without rerunning gates. Actual f00d admission,efd2 allocator,f0b4 SOURCE and native/pure original H strings are included. The allocator efac failure and the earlier1411 e524/e61c failures and corrections remain preserved and are not relabeled1433 executions.\n\n"
  "This selected archive contains all catalogued source,control,execution metadata,raw frame streams and compressed Owner originals. Captured source-inputs and reference-capsule/reference-inputs physical snapshots remain external with their complete SHA256,bytes and mode,so this is not a fully offline archive of every ancestral input. Own1433 source/cold history,including ea55 unknown/fenced and ec3d failed,is already fixed by commit "+CONFIG["original_component_commit"]+".\n\n"
  "Only original role7 is qualified here. Old roles0..6 were not repeated; all12 resource roles,finite99,the full135318 reduction matrix and other candidates are not qualified by this package. Original db47 remains failed.\n\n"
  "Concatenate archive parts in manifest order and run restore_selected.py with --archive,--catalog,--output and --expected-catalog-sha256. Restoration validates every CAS object,file mode and complete selected census and only creates new files.\n")
 emit(PREFIX+"/README.md",readme.encode())

 original_payload(Path(__file__),PREFIX+"/prepare_publication.py")
 for path,row in list(WATCH.items()):need(whole(path,row["sha256"])==row,"all original bytes and modes unchanged at close")
 tree=[];inline=[];binary=[];payload=[]
 for rel,row in sorted(PAYLOAD_MAP.items()):
  raw=(PAYLOAD/rel).read_bytes();need(len(raw)==row["bytes"]and sha(raw)==row["sha256"]and gitsha(raw)==row["git_sha1"],"all complete payload bytes")
  payload.append(row)
  if row["encoding"]=="utf8":
   entry=dict(path=rel,mode=row["mode"],type="blob",content=raw.decode("utf8"));inline.append(entry)
  else:
   entry=dict(path=rel,mode=row["mode"],type="blob",sha=row["git_sha1"])
   binary.append(dict(ordinal=len(binary),path=rel,source=str(PAYLOAD/rel),bytes=len(raw),sha256=row["sha256"],git_sha1=row["git_sha1"]))
  tree.append(entry)
 manifest=dict(schema="heptatorch.singleton1433-role7-source-and-actual-publication.v1",status="PASS_INCLUDED_RESTORE_AND_COMPLETE_SOURCE_PAYLOAD",prefix=PREFIX,scope=result_scope,source_files=28,payload_files=len(payload),payload_bytes=sum(x["bytes"]for x in payload),payload=payload,archive=dict(format="tar.xz-cas",sha256=sha(archive_raw),bytes=len(archive_raw),parts=archive_parts),catalog=dict(path=PREFIX+"/catalog.json",bytes=len(catalog_raw),sha256=sha(catalog_raw)),included_originals=len(INCLUDED),included_original_bytes=sum(x["bytes"]for x in INCLUDED.values()),external_originals=len(EXTERNAL),external_original_bytes=sum(x["bytes"]for x in EXTERNAL.values()),restore=restored,all_production_source_direct=True,full_nine_Owners_included=True,all_ancestral_snapshots_included=False,original_component_commit=CONFIG["original_component_commit"])
 dump(P/"publication-manifest.json",manifest);dump(P/"tree-entries.json",tree);dump(P/"inline-entries.json",inline);dump(P/"binary-entries.json",binary)
 # Base64 transports are immutable views of already verified payloads, not repackaged evidence.
 for obj in binary:
  raw=Path(obj["source"]).read_bytes();root=P/"binary-transport"/("object-%04d"%obj["ordinal"]);root.mkdir(parents=True)
  chunks=[]
  for i,offset in enumerate(range(0,len(raw),45000)):
   part=raw[offset:offset+45000];data=base64.b64encode(part);path=root/("chunk-%04d.b64"%i);write(path,data)
   chunks.append(dict(index=i,path=str(path),offset=offset,decoded_bytes=len(part),decoded_sha256=sha(part),bytes=len(data),sha256=sha(data)))
  dump(root/"index.json",dict(schema="heptatorch.immutable-binary-transport.v1",object=obj,chunks=chunks,chunk_decoded_bytes=45000))
 bundle=dict(manifest=manifest,tree_entries=tree,inline_entries=inline,binary_entries=binary)
 bundle_raw=(json.dumps(bundle,sort_keys=True,separators=(",",":"),ensure_ascii=True)+"\n").encode();compressed=zlib.compress(bundle_raw,9)
 need(zlib.decompress(compressed)==bundle_raw and json.loads(zlib.decompress(compressed))==bundle,"whole metadata transport roundtrip")
 write(P/"metadata-bundle.json",bundle_raw);write(P/"metadata-bundle.json.zlib",compressed)
 transport=P/"metadata-transport";transport.mkdir();chunks=[]
 for i,offset in enumerate(range(0,len(compressed),45000)):
  part=compressed[offset:offset+45000];data=base64.b64encode(part);path=transport/("chunk-%04d.b64"%i);write(path,data)
  chunks.append(dict(index=i,path=str(path),offset=offset,decoded_bytes=len(part),decoded_sha256=sha(part),bytes=len(data),sha256=sha(data)))
 index=dict(schema="heptatorch.zlib-text-transport.v1",raw_path=str(P/"metadata-bundle.json"),raw_bytes=len(bundle_raw),raw_sha256=sha(bundle_raw),compressed_path=str(P/"metadata-bundle.json.zlib"),compressed_bytes=len(compressed),compressed_sha256=sha(compressed),algorithm="zlib9",chunk_decoded_bytes=45000,chunks=chunks)
 dump(transport/"index.json",index)
 report=dict(status="PASS_ROLE7_ALL28_PRODUCTION_NATIVE_PURE_AND_SELECTED_COMPLETE_RECORDS_PACKAGE",source_sha256=nr["source_sha256"],native_sha256=nr["native_sha256"],native_job=CONFIG["native_job"],pure_job=CONFIG["pure_job"],production_files=28,payload_files=len(payload),inline_files=len(inline),binary_files=len(binary),payload_bytes=sum(x["bytes"]for x in payload),included_originals=len(INCLUDED),included_original_bytes=sum(x["bytes"]for x in INCLUDED.values()),external_snapshots=len(EXTERNAL),external_snapshot_bytes=sum(x["bytes"]for x in EXTERNAL.values()),all25_frames_and9_Owners_included=True,Owner_raw_bytes=pr["Owner_raw_bytes"],complete_restore=True,archive_bytes=len(archive_raw),archive_sha256=sha(archive_raw),manifest_sha256=sha((P/"publication-manifest.json").read_bytes()),tree_entries_sha256=sha((P/"tree-entries.json").read_bytes()),metadata_index=str(transport/"index.json"),metadata_index_sha256=sha((transport/"index.json").read_bytes()),metadata_chunks=len(chunks),prior_packaging_failure_retained=True,complete_packager_restorer_and_source_inverses_verified=True,native_Torch_or_gate_executed=False,seconds=time.monotonic()-started)
 dump(P/"report.json",report);print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":
 try:main()
 except BaseException:
  import traceback
  if P.exists()and not(P/"failure.json").exists():dump(P/"failure.json",dict(status="FAIL_PACKAGING_ONLY",traceback=traceback.format_exc(),native_Torch_or_gate_executed=False))
  raise
