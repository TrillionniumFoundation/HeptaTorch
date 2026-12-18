from pathlib import Path
import hashlib,json,os
argv=["/tmp/HeptaTorch-cpython31216-full35-runtime-v1/runtime/bin/python3.12","-I","-S","-B","/tmp/HeptaTorch-public-cumsum224-metadata3607-source-H-v1/repository/tests/public_float_cumsum_v2/native/wrapper.py","--phase","execute","--repository","/tmp/HeptaTorch-public-cumsum224-metadata3607-source-H-v1/repository","--source-lock-sha256","817387ff22a355eba1752217ee465f5b8388e0702612e082114a4bfd3d1e6e35","--production-package","/tmp/HeptaTorch-public-rankn-metadata3607-native-H-v1/package","--cold-root","/tmp/HeptaTorch-public-rankn-metadata3607-native-H-v1/native-sampled-v1","--parent","/tmp/HeptaTorch-weighted-rmsprop3595-saved-native-H-v2/native-sampled-v1/build/source/aggregate.hepta","--native-sha256","ade22732741aec99f7a64f1a82f9b2ed3e1c9b5e6fcbd430bafdd3ebf2b7e756","--native-bytes","13139968","--reference-root","/tmp/HeptaTorch-public-float-cumsum224-reference-v1","--output","/tmp/HeptaTorch-public-cumsum224-metadata3607-native-H-v1"]
p=Path(argv[4]);b=p.read_bytes()
assert len(b)==6295 and hashlib.sha256(b).hexdigest()=="a303c1dc67560ac3b866305a48ca54c0f58425f8509174fb866802622269f743"
p=Path("/tmp/HeptaTorch-public-cumsum224-metadata3607-source-H-v1/source-execution/report.json");b=p.read_bytes()
assert len(b)==24257 and hashlib.sha256(b).hexdigest()=="f5d749ebd8c6ec6251730810bdea355f82eb483d14d6a24e3fe3d1e9826c25f0"
r=json.loads(b);assert r["status"]=="PASS_PUBLIC_CUMSUM224_SOURCE_REFERENCE_ONLY" and r["Torch_executed"] is False
assert not Path("/tmp/HeptaTorch-public-cumsum224-metadata3607-native-H-v1").exists(),"new independent native and pure output"
print(json.dumps(dict(status="START_UNCHANGED_PUBLIC224_NATIVE_AND_PURE",source_gate="1a28ac959f5-774e-6460",new_Torch=False)),flush=True)
os.execv(argv[0],argv)
