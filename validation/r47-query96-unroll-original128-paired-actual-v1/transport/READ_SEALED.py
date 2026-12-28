import base64,hashlib,json,os,stat,zlib
from pathlib import Path
E=json.loads("{\"native-v1/REPORT.json\":{\"path\":\"/home/qq/HeptaTorch-work/r47-query96-unroll-original128-paired-numeric-v1/native-v1/REPORT.json\",\"bytes\":1602241,\"sha256\":\"86f3fcff7a862efdf23ab75821ed2ad3b428a495bb3408ce556186b4a81e23fe\"},\"native-v1/DIAGNOSTIC_CPU_REPORT.json\":{\"bytes\":422551,\"path\":\"/home/qq/HeptaTorch-work/r47-query96-unroll-original128-paired-numeric-v1/native-v1/DIAGNOSTIC_CPU_REPORT.json\",\"sha256\":\"d78482fd8be280a45c2c0b582843fe280d97d16b70cbeb16391afd2a689dfe05\"},\"cpu-analysis-v1/PER_CASE_CPU.json\":{\"bytes\":93098,\"path\":\"/home/qq/HeptaTorch-work/r47-query96-unroll-original128-paired-numeric-v1/cpu-analysis-v1/PER_CASE_CPU.json\",\"sha256\":\"da0f557a686260108b7fb3ae06a87b26ead80bba7f469cebaa1388cc90fe637c\"},\"cpu-analysis-v1/OWNER_HIGH_WATER.json\":{\"bytes\":453446,\"path\":\"/home/qq/HeptaTorch-work/r47-query96-unroll-original128-paired-numeric-v1/cpu-analysis-v1/OWNER_HIGH_WATER.json\",\"sha256\":\"684f1d2b8178560dd11c0942673840c1d0467b3dae2d7f83796fac51c4021b22\"},\"cpu-analysis-v1/ALL_CHECKED_FILES.json\":{\"bytes\":639674,\"path\":\"/home/qq/HeptaTorch-work/r47-query96-unroll-original128-paired-numeric-v1/cpu-analysis-v1/ALL_CHECKED_FILES.json\",\"sha256\":\"2243dfab9f69728835be6d99c0ce57f17de1f95c2a5ee30370890572bd90048a\"}}")
print("UNROLL128_SEALED_METADATA_BEGIN",flush=True)
for name,e in E.items():
 p=Path(e["path"]);assert not any(q.is_symlink()for q in(p,*p.parents))
 with p.open("rb")as f:a=os.fstat(f.fileno());b=f.read();z=os.fstat(f.fileno())
 assert stat.S_ISREG(a.st_mode)and a.st_nlink==1
 assert all(getattr(a,k)==getattr(z,k)==getattr(p.stat(),k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns"))
 assert len(b)==e["bytes"]and hashlib.sha256(b).hexdigest()==e["sha256"]
 c=zlib.compress(b,9)
 print(json.dumps(dict(name=name,original=e,compressed_bytes=len(c),compressed_sha256=hashlib.sha256(c).hexdigest(),zlib_b64=base64.b64encode(c).decode()),sort_keys=True),flush=True)
print("UNROLL128_SEALED_METADATA_END",flush=True)
