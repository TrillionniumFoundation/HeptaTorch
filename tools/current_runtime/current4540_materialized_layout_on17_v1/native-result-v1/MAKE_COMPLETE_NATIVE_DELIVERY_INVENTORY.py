"""Inventory every Git transport member of the unique completed88f4 native capture."""
import hashlib,json,os,stat
from pathlib import Path
ROOT=Path("/workspace/library-files/heptatorch-execution-cp175/source")
HOME_ROOT=ROOT/"materialized-layout-on-control-flow-v1"
NATIVE=ROOT/"native88f4da16-materialized-layout-local-v1"
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def fields(s):return {k:getattr(s,k)for k in("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")}
def main():
 selected={}
 for directory in ["native-capsule-v1","native-capture-v1-process","layout-v1-process","layout-v1"]:
  for p in (HOME_ROOT/directory).rglob("*"):
   if p.is_file()and p.suffix!=".zip":selected[str(p.relative_to(HOME_ROOT))]=p
 for n in ["REPORT.json","cold/build.json"]:selected["actual-native/"+n]=NATIVE/n
 for n in ["CAPTURE_COMPLETE_88F4DA16_NATIVE.py","COMPLETE_NATIVE_CAPTURE_CONTROLLER_INVERSE.json"]:selected["controls/"+n]=HOME_ROOT/"controls"/n
 selected["controls/READ_EXACT_LINKER_PLACEMENT.py"]=ROOT/"block-coalescing-on3d4d-v1/controls/READ_EXACT_LINKER_PLACEMENT.py"
 for n in ["RUN_88F4DA16_LOCAL65_DIAGNOSTIC.py"]:selected["controls/"+n]=ROOT/n
 selected["controls/COMPLETE_NATIVE_CONTROL_INVERSE.json"]=HOME_ROOT/"controls/COMPLETE_NATIVE_CONTROL_INVERSE.json"
 rows=[]
 for name,p in sorted(selected.items()):
  assert not any(q.is_symlink()for q in(p,*p.parents))
  with p.open("rb")as f:
   a=os.fstat(f.fileno());assert stat.S_ISREG(a.st_mode);b=f.read();z=os.fstat(f.fileno())
  assert fields(a)==fields(z)==fields(p.stat())and len(b)==a.st_size
  b.decode("utf-8");rows.append({"name":name,"original_path":str(p),"original_nine_fields":fields(a),**pin(b)})
 obj={"schema":"heptatorch.current88f4da16-complete-native-delivery-inventory.v1","files":rows,
  "source_complete_delivery_git":"54f06d04531d65d569f024781b5a1ee296252b1f",
  "all204_actual_outputs_carried_by_complete207_member_capsule":True,"native_not_reexecuted":True,"full_SOURCE_admission":False}
 raw=(json.dumps(obj,sort_keys=True,indent=2)+"\n").encode();p=HOME_ROOT/"COMPLETE_NATIVE_DELIVERY_INVENTORY.json"
 assert not p.exists();p.write_bytes(raw)
 print(json.dumps({"files":len(rows),"payload_bytes":sum(r["bytes"]for r in rows),"inventory":pin(raw)}))
if __name__=="__main__":main()
