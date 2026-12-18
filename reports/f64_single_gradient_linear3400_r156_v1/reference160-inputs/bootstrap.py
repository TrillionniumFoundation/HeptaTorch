import base64,hashlib,json,os,stat,sys,zlib
import importlib.util
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
 p=Path(p);a=p.lstat();assert stat.S_ISREG(a.st_mode) and not p.is_symlink();b=p.read_bytes();z=p.lstat();assert all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns"));return b
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
g=read("/data/heptatorch-ng6-singlelinear160-reference-input-r156-v1.json.gz");assert pin(g)==json.loads("{\"bytes\":100946,\"sha256\":\"aff2d358bcd46038367189eae417a6d9bce51089c15e92b352847f885aced4aa\"}")
T=dict(packet=json.loads("{\"bytes\":933757,\"sha256\":\"2ff030d7951fb86839f20f26e359ab8883c4be75caa53c9ebb538763873b492c\"}"))
raw=(json.dumps(dict(path="/data/heptatorch-ng6-singlelinear160-reference-input-r156-v1.json.gz",gzip=pin(g),packet=T["packet"]),sort_keys=True,indent=2)+"\n").encode()
d=zlib.decompressobj(31);packet=d.decompress(g,T["packet"]["bytes"]+1);assert not d.unconsumed_tail;packet+=d.flush()
assert d.eof and not d.unused_data and not d.unconsumed_tail and pin(packet)==T["packet"]
D=json.loads(packet);R=Path(D["root"]);assert str(R)=="/data/heptatorch-ng6-singlelinear160-fixed-reference-r156-v1";os.umask(0o022);R.mkdir(parents=True,exist_ok=False)
for name,row in D["files"].items():
 rel=Path(name);assert not rel.is_absolute() and ".." not in rel.parts and str(rel)==name
 value=row["text"].encode();assert pin(value)==row["pin"];q=R/"source"/rel;q.parent.mkdir(parents=True,exist_ok=True)
 with q.open("xb") as f:f.write(value)
 assert read(q)==value
for name,value in (("frozen-package.json",packet),("frozen-package.json.gz",g),("upload-binding.json",raw)):
 q=R/name
 with q.open("xb") as f:f.write(value)
 assert read(q)==value
source=R/"source"
assert D["schema"]=="heptatorch.f64-singlelinear160.fixed215-reference-source-package.r156.v1" and D["source_manifest"]==json.loads("{\"bytes\":6624,\"sha256\":\"f261d98c8f82388228787b7792efc543c129d8508380e33c6961c16bc7163a3b\"}")
assert pin(read(source/"source-index.json"))==D["source_manifest"]
spec=importlib.util.spec_from_file_location("singlelinear160_complete_source_proof",source/"source-proof.py");proof_module=importlib.util.module_from_spec(spec);spec.loader.exec_module(proof_module)
proof=proof_module.verify(source);proof_raw=(json.dumps(proof,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
assert pin(proof_raw)==json.loads("{\"bytes\":43801,\"sha256\":\"9cf667668a4bd66b02c3d9bd473f9fad75c9758c1c6f87d54132e102ecca3481\"}")
with (R/"source-admission.json").open("xb") as f:f.write(proof_raw)
assert read(R/"source-admission.json")==proof_raw
print(json.dumps({k:proof[k] for k in ("status","cases","events","backwards","errors","mutations","releases")}),flush=True)
environment=Path("/data/heptatorch-fixed215-r33-gh-transport-v4/environment-v1/environment.json")
assert pin(read(environment))==json.loads("{\"bytes\":1744,\"sha256\":\"0bcabca9503c2122877412a2fc07b60d0c0c575e700dd0a715a8b702e4318cc0\"}")
os.execv("/usr/bin/python3.12",["/usr/bin/python3.12","-I","-S","-B",str(source/"run.py"),"--environment",str(environment),"--environment-sha256","0bcabca9503c2122877412a2fc07b60d0c0c575e700dd0a715a8b702e4318cc0","--source-manifest-sha256",D["source_manifest"]["sha256"],"--output",str(R/"actual")])
