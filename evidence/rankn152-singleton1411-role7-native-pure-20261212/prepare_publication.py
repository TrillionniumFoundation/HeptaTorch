#!/usr/bin/env python3
"""Package completed role7 source and records; no gate or native execution."""
from pathlib import Path
import base64,hashlib,io,json,lzma,os,re,stat,sys,tarfile,time,types,zlib
CONFIG=json.loads(r'''{"B":"/home/qq/heptatorch-work/20261210-96be4b2d","C":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs","T":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime","R":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch","output":"/home/qq/heptatorch-work/20261210-96be4b2d/publication-singleton1411-role7-native-pure-light-v2","prefix":"evidence/rankn152-singleton1411-role7-native-pure-20261212","source_directories":[{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_dims_singleton_role7_v1","role":"original22-production","expected_files":22,"exclude_prefixes":[]},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_dims_singleton_role7_pure_v3","role":"independent27-production","expected_files":27,"exclude_prefixes":[]}],"roots":[{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_dims_singleton_role7_v1","role":"original22-production","expected_files":22,"exclude_prefixes":[]},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_dims_singleton_role7_pure_v3","role":"independent27-production","expected_files":27,"exclude_prefixes":[]},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn152-singleton1411-role7-qualification-source-v1","role":"rankn152-singleton1411-role7-qualification-source-v1","exclude_prefixes":[]},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn152-singleton1411-role7-allocation-authority-v1","role":"rankn152-singleton1411-role7-allocation-authority-v1","exclude_prefixes":[]},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn152-singleton1411-original-role7-native-v1","role":"rankn152-singleton1411-original-role7-native-v1","exclude_prefixes":["source-inputs/","reference-capsule/reference-inputs/"]},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn152-singleton1411-role7-oracle-environment-diagnosis-v1","role":"rankn152-singleton1411-role7-oracle-environment-diagnosis-v1","exclude_prefixes":[]},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn152-singleton1411-original-role7-native-v2","role":"rankn152-singleton1411-original-role7-native-v2","exclude_prefixes":["source-inputs/","reference-capsule/reference-inputs/"]},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn152-singleton1411-original-role7-pure-v2","role":"rankn152-singleton1411-original-role7-pure-v2","exclude_prefixes":[]},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn152-singleton1411-role7-pure-binding-source-v3","role":"rankn152-singleton1411-role7-pure-binding-source-v3","exclude_prefixes":[]},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn152-singleton1411-original-role7-pure-v3","role":"rankn152-singleton1411-original-role7-pure-v3","exclude_prefixes":[]}],"extra":[{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/rankn152-singleton1411-original-role7-native-intent-v1.json","bytes":8888,"sha256":"5c8bb32ea2da8f5e7e197438e32b4278081a6ca6a5f1bee3b1e7c92a14f0934f"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/rankn152-singleton1411-original-role7-native-intent-v2.json","bytes":11524,"sha256":"b94897bccaa9aee456145ed19eb0093d9dcb483d32b2cce2467529f8291ddb20"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/rankn152-singleton1411-original-role7-native-v2-actual-authority.json","bytes":11943,"sha256":"d005a5b1c728ed646b4e47c20860cabc1bb73ba411e9faf54ad9293bd23a404a"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/rankn152-singleton1411-original-role7-pure-intent-v2.json","bytes":7530,"sha256":"94feb8cb2227a065cd39d46f24b6b83785fb4a6398982baf57384900d7a913c1"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/rankn152-singleton1411-original-role7-pure-intent-v3.json","bytes":11283,"sha256":"c1dc97fc2d69169349a22fdf8ebbda6821841560d8d7073e51f9b56ef60c393e"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/rankn152-singleton1411-original-role7-pure-v2-actual-failure-authority.json","bytes":9766,"sha256":"6854ec199294e14ca8456b6dd9a5fbc3e1b9129fa2979141eb0b8c9842a0d139"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/rankn152-singleton1411-role7-pure-v2-transport-identity-diagnosis.json","bytes":9628,"sha256":"d4cc9b2755506fce9e0f414b2afc8cc1d8133f7c7a5b7c15870941a80adcc8b0"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/rankn152-singleton1411-original-role7-pure-v3-actual-authority.json","bytes":7273,"sha256":"27b50b423781fc1ced20fbda1bd124d2223dd42f71699ab082030478c6ae9cf2"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/root-reviewed-singleton1411-role7-independent-pure-v3.json","bytes":4062,"sha256":"253e4b896f4beddc1a8966f5f4aee478702fba89eb07a25adb365fc0553b68bb"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/prepare-singleton1411-role7-pure-v3-complete-review-handoff-v2.py","bytes":15283,"sha256":"34e129fb50d22640533171f277f7fd26dc95b8edf1293d7667314b9f91c53fa3"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/singleton1411-role7-pure-v3-review-handoff-v1-actual-failure-authority.json","bytes":7039,"sha256":"8f9203f1e9092e4042ae6d30b9327f64822151a1f3a732e71e71164db560a12c"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/prepare-singleton1411-role7-pure-v3-complete-review-handoff-v2-derivation.json","bytes":37280,"sha256":"bb78d701a38fa85c313213c25c8028276a7d82ea67523d8c50a97596a619f8a5"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/rankn152-singleton1411-original-role7-native-actual-authority-v1.json","bytes":9518,"sha256":"6f1d55d1abf1f97b5fa2da7e873a45679ce1dd747c3c96b8f9ac4fa3375c7648"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/rankn152-singleton1411-original-role7-native-launch-v1.json","bytes":4084,"sha256":"74ab7ec77391db6cc55497edfc85c7de58e9c85c87c4216e358bba64c2d42e61"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/rankn152-singleton1411-original-role7-request-derivation-v2.json","bytes":17362,"sha256":"4eac823aaf8127e661dbeb27036e50719bcf6ef13a228f813e2a7b6f30d9b3ef"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/root-reviewed-singleton1411-original-role7-native-v1.json","bytes":4543,"sha256":"d6e355bb3ff9bd083cc17cc9de353afe21e5d354a38b16a2692c65b20815cd28"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/root-reviewed-singleton1411-role7-original-environment-correction-v2.json","bytes":3028,"sha256":"75e624574ca3a3eafe0ad0b710dc084df977a4440b5218b7781862f32adf0563"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/root-reviewed-singleton1411-role7-independent-pure-v2.json","bytes":4493,"sha256":"42f4d1e290022ceaedfe268f0dde01bf1df90c4024b586f2ba71940850f36e86"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/diagnose-singleton1411-role7-oracle-environment-v1.py","bytes":8168,"sha256":"f5e6f4d8e505b6bb196dabecbf0956ac5f571e9b6605de49fce8512bbc46b9fe"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/prepare-rankn152-singleton1411-role7-independent-pure-source-v3.py","bytes":6833,"sha256":"48bd3dad49a702425c3d8feb70847fd1b575dbe54c855bbee4ac75488691f114"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/rankn152-singleton1411-role7-pure-source-payload-v3.json","bytes":100797,"sha256":"1a3f8b57b9f5ec1bb3f30eace2a296b1b69b09eebeeaa53850c8bc42c24a8ca5"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/rankn152-singleton1411-role7-production-payload-v1.json","bytes":317607,"sha256":"6fe8e3e82086c07067b5b7630e80eeb0eaf282bcc0d23b8a26fbe7ed1ee13cab"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/prepare-rankn152-singleton1411-role7-source-v1.py","bytes":10282,"sha256":"aa1428f69df41512260c16f19f15d8c55dad783ffc9140dbe83b328ce04c1aa7"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/prepare-singleton1411-role7-pure-v3-complete-review-handoff-v1.py","bytes":13717,"sha256":"3c3d9869510b0fd9aa7313a3adcf1066c8d1f3deadafd1b72a30d10893be81f7"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/rankn152-resource12-native-v2-actual-authority.json","bytes":17456,"sha256":"b0268c17f802c287302cf6838f47a2649900b5dc66ff3ad9abdeddaab470470c"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/scope-role7-pure-v3-independent-review-v1/independent-static-review.json","bytes":3810,"sha256":"6861c077cfcf9d1dc7492482bb30a6ae2e95d0b410ea871cf83d62e2729316d3"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/prepare-singleton1411-role7-native-pure-complete-light-publication-v1.py","bytes":36873,"sha256":"13bfba6d9d0b1298599a37bbf7dbae6c4fbc53676fc5e1784db0ecd22a62cab0"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/publication-singleton1411-role7-native-pure-light-v1/failure.json","bytes":1014,"sha256":"b150b8b5f80c6afd133c7e983a8ed43a2b92b4115791b7b3a42332a17d6d33eb"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/publication-singleton1411-role7-native-pure-light-v1/catalog.json","bytes":999099,"sha256":"75d602064c053c33a6309795cc40edb315f384fd2315e0f4a29369e04a5cf7db"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/singleton1411-role7-light-package-v1-actual-failure-authority.json","bytes":6796,"sha256":"f9caf842215c6b1969bbf45788a9ac3760d660612f651de6cfafc68b4eeceb4e"}],"original_component_commit":"2c54698b6657fc33daa36dbbb004c4619f69e21d","native_job":"1a269f434a7-10ced-e5c1","native_report_sha256":"a8676ed08ca39afdc92fa376c71118f087b7b83d01a7aa6f5560764b0e283633","pure_job":"1a26a162259-10ced-e92f","pure_report_sha256":"78f76f571000267fb845af31c4111d1e5bce3f129c58e1c1af01d371625d6ab0","native_authority":{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/rankn152-singleton1411-original-role7-native-v2-actual-authority.json","bytes":11943,"sha256":"d005a5b1c728ed646b4e47c20860cabc1bb73ba411e9faf54ad9293bd23a404a"},"pure_authority":{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/rankn152-singleton1411-original-role7-pure-v3-actual-authority.json","bytes":7273,"sha256":"27b50b423781fc1ced20fbda1bd124d2223dd42f71699ab082030478c6ae9cf2"},"original22_files":{"owner_client.py":{"bytes":9781,"sha256":"71064c911c47b1563337217004bb8de1c35e9509c055917ddb0b361ead281072"},"protocol.py":{"bytes":4215,"sha256":"06d395f53a43ed1b66ba985e18fbf52e102d961664140776facb935f5c0ec237"},"capture.py":{"bytes":2308,"sha256":"3f4d41a93682584ef5cb4c8a1a6143bd2a4b24a860055b0fa32fd90bcc6cfb29"},"physical_replay.py":{"bytes":17408,"sha256":"9c470e6911763ce5c80e35103ae0d2603d54f1826962d9f9dcdd45c4b66d9313"},"original_gate.py":{"bytes":13687,"sha256":"48cdc63d1b646719dc73261b875fe124d7c4a46dc0a4d2850c4d4f5d903d2a40"},"limits.py":{"bytes":4450,"sha256":"7fd8602d917b7af9dea8862a690c9bf3bdc8b4bf0d1df7412830b251aa6c2886"},"capacity.py":{"bytes":15429,"sha256":"b751baabd738f596bea208bba2e36982629fc7726cc4d34b5d69b03ec2f70c4a"},"gate.py":{"bytes":20316,"sha256":"ae3f84c6c1d3b668b00809c381d1d7167c0cac05935e07808a9c74028d5f7cd2"},"support.py":{"bytes":13714,"sha256":"2b3b24a9a3973369e67ed536dcbc222089e1b0f7f35043b535605c74e4fba263"},"qualify.py":{"bytes":8872,"sha256":"63d598904f638228742917d2d9b4d88f77849ec461683c901c09a463f72f4a42"},"read_record.py":{"bytes":12460,"sha256":"3fa1b84a1008435f33e78d59e784f6e7cd0884f265c734f25f02e5259fc13b63"},"source_controls.py":{"bytes":9939,"sha256":"492be0a3f01da9a3c0e50a324bda6fce84f6b3ad11bf7eece2346f68221a1fc4"},"resource-domain.json":{"bytes":36021,"sha256":"01100d0cc851472f76d9023398bc831e58a3f5a2f6a25573f96a5627d471c607"},"authority.py":{"bytes":15203,"sha256":"6637bbf920e8df1f5392bf77ab82a80bc42a39f6c8d73332a6054aba627d8c7a"},"pagination_controls.py":{"bytes":7234,"sha256":"6454a8ae16ad5dc52f170a2d59dabc998a310000a158949291f60f89b30f0c26"},"pagination-derivation.json":{"bytes":250666,"sha256":"4261fdd5f5a1af955ba078838866c441f9f4aa3ca09911ac9d5124b50f87abe9"},"framework-derivation.json":{"bytes":225987,"sha256":"8e81beb66c6886307f3e3800c20fa67ac349edb9be3785f9d50c7ebad5b3feb9"},"build_binding.py":{"bytes":4088,"sha256":"4453573aeb205affff50d0eab51ee365ff183423126255733ac8ca114cb1ff1f"},"admit.py":{"bytes":21953,"sha256":"9140883824d009ec931e69f35cf4c5b5b8a9273961b2eaafc78294e1434cb314"},"selected_scope.py":{"bytes":6785,"sha256":"b9df7db97766d5e20e4c8c015ce95bc27004deb5e0a9479cf5b7098b14380676"},"binding-derivation.json":{"bytes":185654,"sha256":"c826c2061b41a83f3404621849da6149bd7e7aef351e68c13d849f51fad677c4"},"source-contract.json":{"bytes":3802,"sha256":"f2377c40b53bdeacc47d8f18a986ded3ccd3d90953cbc40d859f5cea4f9b9d0d"}},"pure27_files":{"origins/original-22/owner_client.py":{"bytes":9781,"sha256":"71064c911c47b1563337217004bb8de1c35e9509c055917ddb0b361ead281072"},"origins/original-22/protocol.py":{"bytes":4215,"sha256":"06d395f53a43ed1b66ba985e18fbf52e102d961664140776facb935f5c0ec237"},"origins/original-22/capture.py":{"bytes":2308,"sha256":"3f4d41a93682584ef5cb4c8a1a6143bd2a4b24a860055b0fa32fd90bcc6cfb29"},"origins/original-22/physical_replay.py":{"bytes":17408,"sha256":"9c470e6911763ce5c80e35103ae0d2603d54f1826962d9f9dcdd45c4b66d9313"},"origins/original-22/original_gate.py":{"bytes":13687,"sha256":"48cdc63d1b646719dc73261b875fe124d7c4a46dc0a4d2850c4d4f5d903d2a40"},"origins/original-22/limits.py":{"bytes":4450,"sha256":"7fd8602d917b7af9dea8862a690c9bf3bdc8b4bf0d1df7412830b251aa6c2886"},"origins/original-22/capacity.py":{"bytes":15429,"sha256":"b751baabd738f596bea208bba2e36982629fc7726cc4d34b5d69b03ec2f70c4a"},"origins/original-22/gate.py":{"bytes":20316,"sha256":"ae3f84c6c1d3b668b00809c381d1d7167c0cac05935e07808a9c74028d5f7cd2"},"origins/original-22/support.py":{"bytes":13714,"sha256":"2b3b24a9a3973369e67ed536dcbc222089e1b0f7f35043b535605c74e4fba263"},"origins/original-22/qualify.py":{"bytes":8872,"sha256":"63d598904f638228742917d2d9b4d88f77849ec461683c901c09a463f72f4a42"},"origins/original-22/read_record.py":{"bytes":12460,"sha256":"3fa1b84a1008435f33e78d59e784f6e7cd0884f265c734f25f02e5259fc13b63"},"origins/original-22/source_controls.py":{"bytes":9939,"sha256":"492be0a3f01da9a3c0e50a324bda6fce84f6b3ad11bf7eece2346f68221a1fc4"},"origins/original-22/resource-domain.json":{"bytes":36021,"sha256":"01100d0cc851472f76d9023398bc831e58a3f5a2f6a25573f96a5627d471c607"},"origins/original-22/authority.py":{"bytes":15203,"sha256":"6637bbf920e8df1f5392bf77ab82a80bc42a39f6c8d73332a6054aba627d8c7a"},"origins/original-22/pagination_controls.py":{"bytes":7234,"sha256":"6454a8ae16ad5dc52f170a2d59dabc998a310000a158949291f60f89b30f0c26"},"origins/original-22/pagination-derivation.json":{"bytes":250666,"sha256":"4261fdd5f5a1af955ba078838866c441f9f4aa3ca09911ac9d5124b50f87abe9"},"origins/original-22/framework-derivation.json":{"bytes":225987,"sha256":"8e81beb66c6886307f3e3800c20fa67ac349edb9be3785f9d50c7ebad5b3feb9"},"origins/original-22/build_binding.py":{"bytes":4088,"sha256":"4453573aeb205affff50d0eab51ee365ff183423126255733ac8ca114cb1ff1f"},"origins/original-22/admit.py":{"bytes":21953,"sha256":"9140883824d009ec931e69f35cf4c5b5b8a9273961b2eaafc78294e1434cb314"},"origins/original-22/selected_scope.py":{"bytes":6785,"sha256":"b9df7db97766d5e20e4c8c015ce95bc27004deb5e0a9479cf5b7098b14380676"},"origins/original-22/binding-derivation.json":{"bytes":185654,"sha256":"c826c2061b41a83f3404621849da6149bd7e7aef351e68c13d849f51fad677c4"},"origins/original-22/source-contract.json":{"bytes":3802,"sha256":"f2377c40b53bdeacc47d8f18a986ded3ccd3d90953cbc40d859f5cea4f9b9d0d"},"physical_replay.py":{"bytes":17408,"sha256":"ebaa53341267aaeec6ee3106059ed04caeb6061eb224ab98be537d99e6d46805"},"read_record.py":{"bytes":14927,"sha256":"0b48141f2ed7e4af8ca45b424bc25e0f27b1368f4318079fd598f99661567279"},"binding-derivation.json":{"bytes":38086,"sha256":"b1425e35ef7c0c38d705ac7e5fd626424dac42c352b3657eb3d8b86ac05ef3af"},"source_controls.py":{"bytes":9043,"sha256":"d972116b03dd25401b19aaa8015b8620e774ee3e76d7cd3fd65267a16831f9e1"},"source-contract.json":{"bytes":7579,"sha256":"cad62c873c9ecc9fb36a96c42bfcd4ca44dd2c4e1db08faaa00cce4d60c36730"}},"restorer":{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/restore-singleton1411-role7-selected-complete-evidence-v1.py","bytes":3192,"sha256":"98290d685781079bf748e8d4bd554ab85b340eb5dc946e0dd130fcbac0d4a4c2"}}''')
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

def verify_v2_census_correction():
 previous_script=read(C/"prepare-singleton1411-role7-native-pure-complete-light-publication-v1.py","13bfba6d9d0b1298599a37bbf7dbae6c4fbc53676fc5e1784db0ecd22a62cab0")
 previous_catalog=read(Path(CONFIG["B"])/"publication-singleton1411-role7-native-pure-light-v1"/"catalog.json","75d602064c053c33a6309795cc40edb315f384fd2315e0f4a29369e04a5cf7db")
 derivation_path=C/"prepare-singleton1411-role7-native-pure-complete-light-publication-v2-derivation.json"
 d=json.loads(read(derivation_path));current=read(Path(__file__))
 need(d["schema"]=="heptatorch.singleton1411-role7-publication-census-correction.v2"and d["before"]==previous_script.decode()and d["after"]==current.decode(),"complete old/new packager bodies")
 reconstructed=previous_script.decode()
 for e in d["edits"]:
  need(reconstructed.count(e["before"])==1,"unique complete forward anchor")
  reconstructed=reconstructed.replace(e["before"],e["after"])
 need(reconstructed==current.decode()and d["before_sha256"]==sha(previous_script)and d["after_sha256"]==sha(current),"whole forward derivation")
 for e in reversed(d["edits"]):
  need(reconstructed.count(e["after"])==1,"unique complete inverse anchor")
  reconstructed=reconstructed.replace(e["after"],e["before"])
 need(reconstructed.encode()==previous_script,"whole original packager exact inverse")
 cat=json.loads(previous_catalog);orders=[]
 for root in cat["complete_roots"]:
  rp=Path(root["root"]);current_paths=[str(q.relative_to(rp))for q in sorted(rp.rglob("*"))if q.is_file()]
  original_paths=root["complete_regular_file_census"]
  need(current_paths==original_paths and len(current_paths)==len(set(current_paths)),"unchanged full original Path-ordered census")
  canonical=sorted(current_paths)
  need(canonical==sorted(original_paths),"unchanged canonical complete census")
  orders.append(dict(root=str(rp),files=len(current_paths),original_Path_order_differs_from_string_order=canonical!=original_paths,added=[],removed=[],canonical_full_census=canonical))
 need(any(x["original_Path_order_differs_from_string_order"]for x in orders),"actual prior ordering mismatch demonstrated")
 for row in cat["included"]+cat["external"]:
  need(whole(row["original_path"],row["sha256"])=={k:row[k]for k in("original_path","bytes","sha256","mode")},"all prior included and external originals unchanged")
 return dict(status="PASS_EXACT_OLD_CENSUS_AND_ALL_BYTES_WITH_ORDER_ONLY_CORRECTION",old_failure_job="1a26a1f8e51-10ced-ea1d",old_failure_retained=True,prior_catalog_sha256=sha(previous_catalog),whole_old_packager_inverse=True,edit_count=len(d["edits"]),complete_roots=orders,changed_original_files=0,added_original_files=0,removed_original_files=0,original_source_and_native_pure_gates_unchanged=True,native_Torch_or_gate_executed=False)


def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"fixed isolated publication interpreter")
 sys.addaudithook(deny);P.mkdir(parents=True,exist_ok=False);CAS.mkdir();PAYLOAD.mkdir();started=time.monotonic()
 correction=verify_v2_census_correction();dump(P/"census-correction-proof.json",correction)
 native_root=Path(CONFIG["B"])/"rankn152-singleton1411-original-role7-native-v2"
 pure_root=Path(CONFIG["B"])/"rankn152-singleton1411-original-role7-pure-v3"
 nr=json.loads(read(native_root/"report.json",CONFIG["native_report_sha256"]));pr=json.loads(read(pure_root/"report.json",CONFIG["pure_report_sha256"]))
 na,ne=actual(CONFIG["native_authority"],CONFIG["native_job"],CONFIG["native_report_sha256"])
 pa,pe=actual(CONFIG["pure_authority"],CONFIG["pure_job"],CONFIG["pure_report_sha256"])
 need(nr["status"]=="PASS_ORIGINAL_ROLE7_128MiB_SAME_REQUEST_RECOVERY_NATIVE_ONLY"and pr["status"]=="PASS_ORIGINAL_ROLE7_128MiB_AND_COMPLETE_PHYSICAL_REPLAY","actual role7 native and pure")
 need(nr["source_sha256"]==pr["source_sha256"]=="2d67b07f1099ea4b65f2ef55ea69d8e404ff38dc67de74ba32bd8d64d27db668"
      and nr["native_sha256"]==pr["native_sha256"]=="2716f32f2d4d256d90eb748b97c707db58c22ba0021be14e94811749d4ba625e"
      and nr["selected_original_role"]==pr["selected_original_role"]==7 and nr["cases"]==pr["cases"]==1
      and nr["frames"]==pr["frames"]==25 and nr["counts"]==pr["counts"]==ne["counts"],"one exact candidate and complete counters")
 need(nr["native_request_timeout_seconds"]==120 and nr["native_timeout_seconds"]==1800
      and nr["maximum_output_bytes"]==134217728 and pr["maximum_I64_result128MiB_completely_compared"]is True
      and nr["Owner_capture_limit_bytes"]==pr["Owner_capture_limit_bytes"]==536870912
      and nr["wire_limit_unchanged"]==pr["wire_limit_unchanged"]==1048576,"entire original resource domain")
 need(pr["old_pure_failure_job_id"]=="1a269f9bc96-10ced-e61c"and pr["old_pure_failure_retained"]is True
      and nr["old_roles0_to6_repeated"]is False and pr["old_roles0_to6_repeated"]is False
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
 add(C/"prepare-singleton1411-role7-native-pure-complete-light-publication-v2-derivation.json");add(P/"census-correction-proof.json")
 for key,root in(("original22_files",Path(CONFIG["source_directories"][0]["path"])),("pure27_files",Path(CONFIG["source_directories"][1]["path"]))):
  need({str(p.relative_to(root))for p in root.rglob("*")if p.is_file()}==set(CONFIG[key]),"full immutable source map")
  for rel,pin in CONFIG[key].items():
   row=INCLUDED[str(root/rel)];need(row["sha256"]==pin["sha256"]and row["bytes"]==pin["bytes"],"complete source identity")
 original=Path(CONFIG["source_directories"][0]["path"]);new=Path(CONFIG["source_directories"][1]["path"])
 for name,pin in CONFIG["original22_files"].items():need(read(original/name,pin["sha256"])==read(new/"origins/original-22"/name,pin["sha256"]),"all original22 full-byte mappings")
 owners=[]
 for path in sorted((native_root/"owners").iterdir()):
  need(path.name.endswith(".owner.xz"),"complete raw Owner naming")
  digest=hashlib.sha256();length=0
  with lzma.open(path,"rb")as stream:
   for chunk in iter(lambda:stream.read(1048576),b""):length+=len(chunk);digest.update(chunk);need(length<=536870912,"original complete per-Owner bound")
  need(digest.hexdigest()==path.name[:-9],"whole raw Owner identity")
  owners.append(dict(path=str(path),compressed_bytes=INCLUDED[str(path)]["bytes"],compressed_sha256=INCLUDED[str(path)]["sha256"],raw_bytes=length,raw_sha256=digest.hexdigest()))
 need(len(owners)==pr["Owner_files"]==9 and sum(x["raw_bytes"]for x in owners)==pr["Owner_raw_bytes"],"all nine original Owners fully decoded and hashed")
 catalog=dict(schema="heptatorch.singleton1411-role7-selected-complete-catalog.v1",included=[INCLUDED[k]for k in sorted(INCLUDED)],external=[EXTERNAL[k]for k in sorted(EXTERNAL)],complete_roots=ROOTS,complete_original_Owner_records=owners,source_snapshot_boundary="Physical source-inputs and reference-capsule/reference-inputs snapshots remain external with whole SHA256/bytes/mode. All selected production, execution metadata, raw25 frame streams and all9 compressed Owner originals are included.",native_job=CONFIG["native_job"],pure_job=CONFIG["pure_job"],old_native_failure="1a269eb350a-10ced-e524",old_pure_failure="1a269f9bc96-10ced-e61c",original_failed_large_request="1a2698a7f1e-10ced-db47")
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
 original_payload(C/"prepare-singleton1411-role7-native-pure-complete-light-publication-v2-derivation.json",PREFIX+"/packaging-census-v2-derivation.json")
 original_payload(P/"census-correction-proof.json",PREFIX+"/packaging-census-v2-proof.json")
 emit(PREFIX+"/catalog.json",catalog_raw)
 dump(P/"restore-report.json",restored);emit(PREFIX+"/restore-report.json",encoded(restored))
 archive_raw=archive.read_bytes();archive_parts=[]
 for ordinal,offset in enumerate(range(0,len(archive_raw),9000000)):
  rel=PREFIX+"/archive/complete-selected-evidence.cas.tar.xz.part-%04d"%ordinal
  row=emit(rel,archive_raw[offset:offset+9000000]);archive_parts.append({k:row[k]for k in("path","bytes","sha256","git_sha1")})
 result_scope=dict(source_sha256=nr["source_sha256"],native_sha256=nr["native_sha256"],source_functions=1411,native_job=CONFIG["native_job"],pure_job=CONFIG["pure_job"],native_report_sha256=CONFIG["native_report_sha256"],pure_report_sha256=CONFIG["pure_report_sha256"],original_role=7,original_plan_roles=12,original_count=1,original_request_timeout_seconds=120,maximum_result_bytes=134217728,frames=25,Owner_files=9,Owner_raw_bytes=sum(x["raw_bytes"]for x in owners),complete_raw_frames_and_all_Owners_archived=True,all22_original_and27_pure_sources_direct=True,old_failures_retained=True,full_resource12_qualified=False,full135318_qualified=False,other_candidate_qualification_transferred=False,external_source_snapshot_files=len(EXTERNAL),external_source_snapshot_bytes=sum(x["bytes"]for x in EXTERNAL.values()))
 emit(PREFIX+"/scope.json",encoded(result_scope))
 readme=("# Original role7: 128 MiB singleton I64 recovery\n\n"
  "This package records one original role, using source "+nr["source_sha256"]+" and its own compiled image "+nr["native_sha256"]+". The original 120-second request deadline, 1800-second native budget, 512 MiB Owner capture ceiling and 1 MiB wire ceiling remain unchanged.\n\n"
  "The actual native e5c1 and independent pure e92f passed. The full 25-frame request/response stream and all nine compressed Owner originals are included and restored; their expanded bytes total "+str(pr["Owner_raw_bytes"])+". The unchanged reference compares the full 128 MiB result after the exact pressure request fails with status3 and leaves the complete Owner unchanged, then succeeds after restoring the original limit. Release, stale-handle, independent Storage/Version and audit checks remain intact.\n\n"
  "All 22 original producer sources and 27 independent pure sources, including the complete original22 copies and whole-module inverses, are direct Git files. The e524 environment refusal, metadata-only diagnosis and five-variable request restoration are preserved. The e61c pure failure before frame consumption and the independently admitted two-constant reader correction are preserved. No native operation was repeated for the pure correction.\n\n"
  "The included archive is complete for its catalogued selected originals, full SOURCE outputs, control fixtures, frame streams and all Owner captures. Source-inputs and reference-capsule/reference-inputs snapshots remain external with every whole-file SHA256, size and mode recorded in catalog.json; this is not a complete archive of those physical source snapshots. The source/model/cold component is independently fixed by commit "+CONFIG["original_component_commit"]+".\n\n"
  "This result covers original role7 only. It does not qualify all12 resource roles, the full135318 reduction matrix, another compiled candidate, or1433. Original db47 remains failed, and its completed prefix was not rerun.\n\n"
  "The first packaging job ea1d failed after full restoration because a Path-component-ordered census was compared with a string-ordered census. Its original script, complete catalog, failure and actual H authority remain included. This separate v2 verifies every original file and the entire original Path-ordered census unchanged before comparing both complete lists under the same string order. No native or pure gate was repeated.\n\n"
  "Restore by concatenating the archive parts in listed order, then run restore_selected.py with --archive, --catalog, --output and the catalog SHA256 from publication-manifest.json. Restoration creates fresh copies and never changes originals.\n")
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
 manifest=dict(schema="heptatorch.singleton1411-role7-source-and-actual-publication.v2",status="PASS_INCLUDED_RESTORE_AND_COMPLETE_SOURCE_PAYLOAD",prefix=PREFIX,scope=result_scope,source_files=49,payload_files=len(payload),payload_bytes=sum(x["bytes"]for x in payload),payload=payload,archive=dict(format="tar.xz-cas",sha256=sha(archive_raw),bytes=len(archive_raw),parts=archive_parts),catalog=dict(path=PREFIX+"/catalog.json",bytes=len(catalog_raw),sha256=sha(catalog_raw)),included_originals=len(INCLUDED),included_original_bytes=sum(x["bytes"]for x in INCLUDED.values()),external_originals=len(EXTERNAL),external_original_bytes=sum(x["bytes"]for x in EXTERNAL.values()),restore=restored,all_production_source_direct=True,full_nine_Owners_included=True,all_ancestral_snapshots_included=False,original_component_commit=CONFIG["original_component_commit"])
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
 report=dict(status="PASS_ROLE7_ALL49_PRODUCTION_NATIVE_PURE_AND_SELECTED_COMPLETE_RECORDS_PACKAGE",source_sha256=nr["source_sha256"],native_sha256=nr["native_sha256"],native_job=CONFIG["native_job"],pure_job=CONFIG["pure_job"],production_files=49,payload_files=len(payload),inline_files=len(inline),binary_files=len(binary),payload_bytes=sum(x["bytes"]for x in payload),included_originals=len(INCLUDED),included_original_bytes=sum(x["bytes"]for x in INCLUDED.values()),external_snapshots=len(EXTERNAL),external_snapshot_bytes=sum(x["bytes"]for x in EXTERNAL.values()),all25_frames_and9_Owners_included=True,Owner_raw_bytes=pr["Owner_raw_bytes"],complete_restore=True,archive_bytes=len(archive_raw),archive_sha256=sha(archive_raw),manifest_sha256=sha((P/"publication-manifest.json").read_bytes()),tree_entries_sha256=sha((P/"tree-entries.json").read_bytes()),metadata_index=str(transport/"index.json"),metadata_index_sha256=sha((transport/"index.json").read_bytes()),metadata_chunks=len(chunks),old_packaging_failure_job="1a26a1f8e51-10ced-ea1d",complete_prior_census_and_originals_verified=True,native_Torch_or_gate_executed=False,seconds=time.monotonic()-started)
 dump(P/"report.json",report);print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":
 try:main()
 except BaseException:
  import traceback
  if P.exists()and not(P/"failure.json").exists():dump(P/"failure.json",dict(status="FAIL_PACKAGING_ONLY",traceback=traceback.format_exc(),native_Torch_or_gate_executed=False))
  raise
