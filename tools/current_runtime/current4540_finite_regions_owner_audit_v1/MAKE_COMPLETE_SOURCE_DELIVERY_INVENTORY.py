"""Create one complete source-only delivery inventory for finite regions and the fixed audit composition."""
import hashlib,json,os,stat
from pathlib import Path
ROOT=Path("/workspace/library-files/heptatorch-execution-cp175/source")
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def fields(s):return {k:getattr(s,k)for k in("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")}
def main():
 selected={}
 for role,folder in [("regions","single-predecessor-regions-v1"),("audit","finite-regions-owner-audit-v1")]:
  root=ROOT/folder
  dirs=["controls","actual-process-v1","restore-process-v1","capture-process-v1","fixed-source-transport-v1"]
  names=["actual-v1/REPORT.json","actual-v1/COMPLETE_PROFILE_INVERSE.json","actual-v1/package/PROFILE.json","restored-v1/REPORT.json"]
  if role=="regions":
   dirs+=["fixtures-process-v1","census-process-v1"]
   names+=["fixtures-v1/REPORT.json","fixtures-v1/COMPLETE_CONTROLS_PROOF.json","census-v1/REPORT.json"]
  for d in dirs:
   base=root/d;assert base.is_dir()
   for p in base.rglob("*"):
    if p.is_file()and"__pycache__"not in p.parts:selected[role+"/"+str(p.relative_to(root))]=p
  for n in names:selected[role+"/"+n]=root/n
 for n in ["RUN_502E99CD_LOCAL65_DIAGNOSTIC.py","502E99CD_NATIVE_CONTROL_INVERSE.json"]:selected["native-prepared/"+n]=ROOT/n
 rows=[]
 for n,p in sorted(selected.items()):
  assert not any(q.is_symlink()for q in(p,*p.parents))
  with p.open("rb")as f:
   a=os.fstat(f.fileno());assert stat.S_ISREG(a.st_mode);b=f.read();z=os.fstat(f.fileno())
  assert fields(a)==fields(z)==fields(p.stat())and len(b)==a.st_size
  b.decode("utf-8");rows.append({"name":n,"original_path":str(p),"original_nine_fields":fields(a),**pin(b)})
 obj={"schema":"heptatorch.complete4540-finite-regions-owner-audit-source-inventory.v1","files":rows,
  "parent_d26_complete_delivery_git":"55f0b7cf1f349848dda6e9b9e9d84dfb2f91e3c3",
  "all_complete_zlib_relations_carried_by_fixed_parts":True,"native65_prepared_only":True,"full_SOURCE_admission":False}
 raw=(json.dumps(obj,sort_keys=True,indent=2)+"\n").encode();p=ROOT/"finite-regions-owner-audit-v1/COMPLETE_SOURCE_DELIVERY_INVENTORY.json"
 assert not p.exists();p.write_bytes(raw)
 print(json.dumps({"files":len(rows),"payload_bytes":sum(q["bytes"]for q in rows),"inventory":pin(raw)}))
if __name__=="__main__":main()
