"""Complete source composition and prepared-native inventory, no execution."""
import hashlib,json,os,stat
from pathlib import Path
ROOT=Path("/workspace/library-files/heptatorch-execution-cp175")
S=ROOT/"source";D=S/"materialized-layout-on-control-flow-v1"
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def fields(s):return{k:getattr(s,k)for k in("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")}
def main():
 selected={}
 for directory in("controls","actual-v1-process","independent-restore-v1-process","capture-v1-process","fixed-source-transport-v1"):
  p=D/directory;assert p.is_dir()
  for q in p.rglob("*"):
   if q.is_file()and"__pycache__"not in q.parts:selected[str(q.relative_to(D))]=q
 for n in("actual-v1/REPORT.json","actual-v1/COMPLETE_PROFILE_INVERSE.json","actual-v1/package/PROFILE.json","independent-restore-v1/REPORT.json"):selected[n]=D/n
 selected["native-prepared/RUN_88F4DA16_LOCAL65_DIAGNOSTIC.py"]=S/"RUN_88F4DA16_LOCAL65_DIAGNOSTIC.py"
 for n,p in{
  "ORIGINAL_SOURCE_VM.py":ROOT/"ci-pure-frozen-v1/ORIGINAL_SOURCE_VM.py",
  "ORIGINAL_SSA_CHECKER.py":ROOT/"precision/metadata-address-cache-v1/PREPARE_METADATA_CACHE.v2.py",
  "build.py":D/"actual-v1/package/tools/current_runtime/build.py",
  "RUN_BOUNDED_SOURCE_PROCESS.py":S/"af72-total-constants-v1/controls/RUN_BOUNDED_SOURCE_PROCESS.py"}.items():selected["basis/"+n]=p
 rows=[]
 for n,p in sorted(selected.items()):
  assert not any(q.is_symlink()for q in(p,*p.parents))
  with p.open("rb")as f:
   a=os.fstat(f.fileno());assert stat.S_ISREG(a.st_mode);b=f.read();z=os.fstat(f.fileno())
  assert fields(a)==fields(z)==fields(p.stat())and len(b)==a.st_size
  b.decode();rows.append({"name":n,"original_path":str(p),"original_nine_fields":fields(a),**pin(b)})
 obj={"schema":"heptatorch.complete4540-materialized-layout-on17-source-inventory.v1","files":rows,
  "parent_complete_delivery_git":"7ae95c0ae88d91012efbf6f265bb65ccc1fae5cf",
  "fixed_precision_relation_git":"da4b6c3dd59f66180fc9bda0c265a0f8e42b3d59",
  "complete_source_relation_carried_by_fixed_parts":True,"new_native_prepared_only":True,
  "precision_constructor_resource_qualification_inherited":False,"full_SOURCE_admission":False}
 raw=(json.dumps(obj,sort_keys=True,indent=2)+"\n").encode();p=D/"COMPLETE_SOURCE_DELIVERY_INVENTORY.json";assert not p.exists();p.write_bytes(raw)
 print(json.dumps({"files":len(rows),"payload_bytes":sum(q["bytes"]for q in rows),"inventory":pin(raw)}))
if __name__=="__main__":main()
