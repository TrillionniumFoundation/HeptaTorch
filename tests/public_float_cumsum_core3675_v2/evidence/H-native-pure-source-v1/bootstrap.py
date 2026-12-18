from pathlib import Path
import hashlib,json,os
argv=["/tmp/HeptaTorch-cpython31216-full35-runtime-v1/runtime/bin/python3.12","-I","-S","-B","/tmp/HeptaTorch-public-cumsum224-core3675-source-H-v3/repository/tests/public_float_cumsum_core3675_v2/native/wrapper.py","--phase","execute","--repository","/tmp/HeptaTorch-public-cumsum224-core3675-source-H-v3/repository","--source-lock-sha256","e64a53da5aeb8c3afd4ae84dfae5b8dc0086eb7f99cf732e0b13dde497abd3e9","--production-package","/tmp/HeptaTorch-combined-core3675-native-H-v2/package","--cold-root","/tmp/HeptaTorch-combined-core3675-native-H-v2/native-sampled-v1","--parent","/tmp/HeptaTorch-weighted-rmsprop3595-saved-native-H-v2/native-sampled-v1/build/source/aggregate.hepta","--native-sha256","47309913ebf4403ec3fdc01788d497299bca77d97195e4b856a5bde6a060e4fe","--native-bytes","13385728","--reference-root","/tmp/HeptaTorch-public-float-cumsum224-reference-v1","--output","/tmp/HeptaTorch-public-cumsum224-core3675-capacity-native-H-v1"]
p=Path(argv[4]);b=p.read_bytes()
assert len(b)==6295 and hashlib.sha256(b).hexdigest()=="a303c1dc67560ac3b866305a48ca54c0f58425f8509174fb866802622269f743"
p=Path("/tmp/HeptaTorch-public-cumsum224-core3675-source-H-v3/source-execution/report.json");b=p.read_bytes()
assert len(b)==36624 and hashlib.sha256(b).hexdigest()=="a2cea6b9b3b5f02ba449f6a8d315fc4d59977dbaccb35ff87f599c1ed40eb605"
r=json.loads(b);assert r["status"]=="PASS_PUBLIC_CUMSUM224_SOURCE_REFERENCE_ONLY" and r["Torch_executed"] is False
assert not Path("/tmp/HeptaTorch-public-cumsum224-core3675-capacity-native-H-v1").exists(),"new independent native and pure output"
print(json.dumps(dict(status="START_UNCHANGED_PUBLIC224_NATIVE_AND_PURE",source_gate="1a28b802744-774e-682e",new_Torch=False)),flush=True)
os.execv(argv[0],argv)
