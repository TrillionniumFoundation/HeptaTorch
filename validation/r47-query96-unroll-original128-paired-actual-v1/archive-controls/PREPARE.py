import ast,hashlib,json,os,resource,signal,time
from pathlib import Path
resource.setrlimit(resource.RLIMIT_AS,(4294967296,4294967296));resource.setrlimit(resource.RLIMIT_CPU,(60,60));signal.alarm(60);start=time.monotonic()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
p=Path("/home/qq/HeptaTorch-work/r47-query96-unroll-original128-paired-numeric-v1/metadata-transfer-v1.json");b=p.read_bytes();assert pin(b)=={"bytes":68496,"sha256":"7fc2ba76c34d80785c384cd75dfe940873a4639d0f4e68a6de8aa23f55074c95"};x=json.loads(b);d=Path(x["root"]);assert not d.exists();d.mkdir(parents=True)
for name,raw in x["files"].items():
 data=raw.encode();assert pin(data)==x["expected"][name];fpath=d/name
 if name.endswith(".py"):ast.parse(data);compile(data,str(fpath),"exec")
 with fpath.open("xb")as f:f.write(data);f.flush();os.fsync(f.fileno())
 assert fpath.read_bytes()==data and fpath.stat().st_nlink==1
q=json.loads((d/"INPUTS.json").read_bytes())
for e in q["fixed"].values():
 fpath=Path(e["path"]);assert not any(z.is_symlink()for z in(fpath,*fpath.parents));assert fpath.stat().st_nlink==1;assert pin(fpath.read_bytes())=={k:e[k]for k in("bytes","sha256")}
for name,e in x["expected"].items():assert pin((d/name).read_bytes())==e
r=dict(status="PASS_EXACT_ARCHIVE_CONTROLS_AND_FIXED_INPUTS",files=x["expected"],fixed_count=len(q["fixed"]),elapsed_seconds=time.monotonic()-start,native_executed=False,compiler_executed=False,source_executed=False,cgroup_limit_claimed=False)
rb=(json.dumps(r,sort_keys=True,indent=2)+"\n").encode();rp=d/"PREPARATION_REPORT.json"
with rp.open("xb")as f:f.write(rb);f.flush();os.fsync(f.fileno())
assert rp.read_bytes()==rb
print("UNROLL128_METADATA_PREPARED="+json.dumps(dict(status=r["status"],report=dict(path=str(rp),**pin(rb)),files=len(x["files"]),fixed_count=len(q["fixed"])),sort_keys=True),flush=True)
