"""Inventory complete source controls, actual processes and reversible fixed transports."""
import hashlib,json,os,stat
from pathlib import Path
ROOT=Path("/workspace/library-files/heptatorch-execution-cp175/source")
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def fields(s):return{k:getattr(s,k)for k in("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")}
def main():
 selected={}
 plans=[
 ("branch","identical-branch-edges-v1",["controls","fixtures-v1-process","census-v1-process"],
  ["fixtures-v1/REPORT.json","fixtures-v1/COMPLETE_CONTROLS_PROOF.json","census-v1/REPORT.json"]),
 ("forwarder","finite-empty-forwarders-v1",["controls","fixtures-v1-process"],
  ["fixtures-v1/REPORT.json","fixtures-v1/COMPLETE_CONTROLS_PROOF.json"]),
 ("combined","control-flow-compression-on502-v1",["controls","census-v1-process","actual-v1-process","independent-restore-v1-process","capture-v1-process","fixed-source-transport-v1"],
  ["README.md","census-v1/REPORT.json","actual-v1/REPORT.json","actual-v1/COMPLETE_PROFILE_INVERSE.json","actual-v1/package/PROFILE.json","independent-restore-v1/REPORT.json"])]
 for role,folder,dirs,names in plans:
  root=ROOT/folder
  for d in dirs:
   base=root/d;assert base.is_dir()
   for p in base.rglob("*"):
    if p.is_file()and"__pycache__"not in p.parts:selected[role+"/"+str(p.relative_to(root))]=p
  for n in names:selected[role+"/"+n]=root/n
 basis={
 "ORIGINAL_SOURCE_VM.py":ROOT.parent/"ci-pure-frozen-v1/ORIGINAL_SOURCE_VM.py",
 "TOTAL_CONSTANTS_OPTIMIZER.py":ROOT/"af72-total-constants-v1/controls/TOTAL_CONSTANTS_OPTIMIZER.py",
 "RUN_BOUNDED_SOURCE_PROCESS.py":ROOT/"af72-total-constants-v1/controls/RUN_BOUNDED_SOURCE_PROCESS.py",
 "SINGLE_PREDECESSOR_REGIONS.py":ROOT/"single-predecessor-regions-v1/controls/SINGLE_PREDECESSOR_REGIONS.py",
 "CHECK_FINITE_REGIONS.py":ROOT/"single-predecessor-regions-v1/controls/CHECK_FINITE_REGIONS.py",
 "build.py":ROOT/"finite-regions-owner-audit-v1/actual-v1/package/tools/current_runtime/build.py"}
 for name,p in basis.items():selected["basis/"+name]=p
 for n in("REPORT.json","COMPLETE_CONTROLS_PROOF.json"):selected["basis/region-fixture/"+n]=ROOT/"single-predecessor-regions-v1/fixtures-v1"/n
 for n in("REQUEST.json","TERMINAL.json","stdout","stderr"):selected["basis/region-fixture-process/"+n]=ROOT/"single-predecessor-regions-v1/fixtures-process-v1"/n
 rows=[]
 for n,p in sorted(selected.items()):
  assert not any(q.is_symlink()for q in(p,*p.parents))
  with p.open("rb")as f:
   a=os.fstat(f.fileno());assert stat.S_ISREG(a.st_mode);b=f.read();z=os.fstat(f.fileno())
  assert fields(a)==fields(z)==fields(p.stat())and len(b)==a.st_size
  b.decode("utf-8");rows.append({"name":n,"original_path":str(p),"original_nine_fields":fields(a),**pin(b)})
 obj={"schema":"heptatorch.complete4540-control-flow-source-delivery-inventory.v1","files":rows,
  "parent_source_delivery_git":"174557de54de35c734cd702c50c67bf659881ddc",
  "parent_native_delivery_git":"9d362621b826aebd1ea5a853e1b193caf647b837",
  "all_three_complete_zlib_relations_carried_by_fixed_parts":True,"new_native_executed":False,"full_SOURCE_admission":False}
 raw=(json.dumps(obj,sort_keys=True,indent=2)+"\n").encode();p=ROOT/"control-flow-compression-on502-v1/COMPLETE_SOURCE_DELIVERY_INVENTORY.json"
 assert not p.exists();p.write_bytes(raw)
 print(json.dumps({"files":len(rows),"payload_bytes":sum(q["bytes"]for q in rows),"inventory":pin(raw)}))
if __name__=="__main__":main()
