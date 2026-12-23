import hashlib,io,json,lzma,os,stat,tarfile,time
from pathlib import Path
R=Path("/home/qq/heptatorch-c491-r41-recovery/HeptaTorch");D=R/"build/lowrank-f64-inactive-mul-trace-r45-v1";P=R/"tools/current_runtime/f64_inactive_view_mul_r45_v1";E=P/"evidence"
P.mkdir(exist_ok=False);E.mkdir()
F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def ident(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1
 return {k:str(getattr(s,k))for k in F}
def read(p):
 a=ident(p);b=p.read_bytes();assert ident(p)==a;return b,{**pin(b),"physical":a}
def put(p,b):
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
original=json.loads((D/"postcheck-r3/ACCEPTED_FILES.json").read_bytes())
history={"source_postcheck":str(D/"postcheck-r3/ACCEPTED_FILES.json"),"source_postcheck_pin":pin((D/"postcheck-r3/ACCEPTED_FILES.json").read_bytes()),"currently_same":[],"currently_missing":[],"currently_changed":[],"scope":"Current observations after the original postcheck; previous terminal reports remain unchanged. Historical retirement markers are preserved rather than treating missing physical entities as continuously present."}
for path,expected in original.items():
 p=Path(path)
 if not p.exists():history["currently_missing"].append({"path":path,"last_recorded":expected});continue
 b,actual=read(p)
 if actual==expected:history["currently_same"].append(path)
 else:history["currently_changed"].append({"path":path,"last_recorded":expected,"current":actual})
marker=D/"native-with-ctor-r1/HISTORICAL_GENERATED_NATIVE_OUTPUTS_RETIRED_795c_v1839.json"
if marker.exists():history["external_retirement_record"]={"path":str(marker),"record":json.loads(marker.read_bytes()),"pin":pin(marker.read_bytes())}
files=sorted(p for p in D.rglob("*")if p.is_file());assert all(not p.is_symlink()for p in D.rglob("*"))
included={};excluded={};all_before={}
for p in files:
 raw,row=read(p);rel=str(p.relative_to(D));all_before[rel]=row
 reason=None
 if rel.startswith(("native-with-ctor-r1/","native-with-ctor-r2/"))and p.suffix not in(".json",".stderr"):
  reason="Reconstructible generated native image/object/compiler input/link stream; original build and inspection records and exact bytes/SHA remain included or indexed. No artifact deleted by this packaging task."
 elif rel.startswith(("source-with-ctor-r1/","source-with-ctor-r2/"))and p.suffix==".hepta":
  reason="Reconstructible complete HIA runtime or unit; pinned basis, whole function deltas, original generator command, manifest and full source inverse reports retained."
 elif rel=="candidate-operand-r1/runtime.hepta":
  reason="Reconstructible duplicate runtime produced by the exact preserved operand whole-function patch."
 if reason:excluded[rel]={**row,"reason":reason}
 else:included[rel]=row
index={"schema":"heptatorch.complete-native-evidence-index.r45.v1","root":str(D),"payload_files":included,"payload_members":len(included),"payload_bytes":sum(v["bytes"]for v in included.values()),"index_excludes_its_own_bytes":True}
ex={"schema":"heptatorch.explicit-reconstructible-exclusions.r45.v1","root":str(D),"files":excluded,"members":len(excluded),"bytes":sum(v["bytes"]for v in excluded.values()),"no_files_deleted":True}
metadata={"INDEX.json":enc(index),"EXCLUDED_FILES.json":enc(ex),"HISTORICAL_PRODUCTS_STATE.json":enc(history)}
archive=E/"native-r2.tar.xz";expected={}
with tarfile.open(archive,"w:xz",format=tarfile.PAX_FORMAT,preset=6)as tf:
 def add(name,b,mode=0o644):
  ti=tarfile.TarInfo(name);ti.size=len(b);ti.mode=mode;ti.mtime=0;ti.uid=ti.gid=0;ti.uname=ti.gname=""
  tf.addfile(ti,io.BytesIO(b));expected[name]=pin(b)
 for rel,row in included.items():
  p=D/rel;b,actual=read(p);assert actual==row;add("payload/"+rel,b,int(row["physical"]["st_mode"])&0o777)
 for name,b in metadata.items():add(name,b)
seen={}
with tarfile.open(archive,"r:xz")as tf:
 for member in tf:
  assert member.isfile()and member.name not in seen and member.name in expected
  b=tf.extractfile(member).read();assert pin(b)==expected[member.name];seen[member.name]=pin(b)
assert seen==expected
for rel,row in all_before.items():
 b,current=read(D/rel);assert current==row,("changed during archive",rel)
assert sorted(str(p.relative_to(D))for p in D.rglob("*")if p.is_file())==sorted(all_before)
for name,b in metadata.items():put(E/name,b)
raw,arc=read(archive);blob=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
report={"schema":"heptatorch.complete-native-evidence-readback.r45.v1","status":"PASS_ALL_ARCHIVE_MEMBERS_READBACK","archive":{"path":str(archive),**pin(raw),"git_blob_sha1":blob},"payload_members":len(included),"metadata_members":len(metadata),"all_members":len(seen),"all_member_bytes_sha256_readback":True,"all_source_files_nine_fields_unchanged_during_archive":True,"excluded_members":len(excluded),"excluded_bytes":ex["bytes"],"current_postcheck_identity":{"same":len(history["currently_same"]),"missing":len(history["currently_missing"]),"changed":len(history["currently_changed"])},"index":pin(metadata["INDEX.json"]),"excluded_index":pin(metadata["EXCLUDED_FILES.json"]),"historical_products":pin(metadata["HISTORICAL_PRODUCTS_STATE.json"]),"no_files_deleted":True}
put(E/"ARCHIVE.json",enc(report));print(json.dumps(report,sort_keys=True),flush=True)
