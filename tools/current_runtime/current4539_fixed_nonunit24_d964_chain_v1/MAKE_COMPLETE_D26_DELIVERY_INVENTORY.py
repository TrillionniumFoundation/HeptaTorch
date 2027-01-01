"""Inventory exact d26 source controls, original terminals and full proof transport."""
import hashlib,json,os,stat
from pathlib import Path
ROOT=Path("/workspace/library-files/heptatorch-execution-cp175/source/fixed-nonunit24-chain-on-d964-v1")
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def nine(s):return {k:getattr(s,k)for k in("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")}
def main():
 selected={}
 for directory in ["controls","actual-process-v1","actual-process-v2","capture-process-v1","capture-process-v2","restore-process-v1","fixed-source-transport-v2"]:
  q=ROOT/directory
  assert q.is_dir()
  for p in sorted(q.rglob("*")):
   if p.is_file()and"__pycache__"not in p.parts:
    selected[str(p.relative_to(ROOT))]=p
 for name in ["actual-v1/REPORT.json","actual-v2/REPORT.json","actual-v2/COMPLETE_PROFILE_INVERSE.json","actual-v2/package/PROFILE.json","restored-v1/REPORT.json"]:
  selected[name]=ROOT/name
 rows=[]
 for name,p in sorted(selected.items()):
  assert not any(q.is_symlink()for q in(p,*p.parents))
  with p.open("rb")as f:
   a=os.fstat(f.fileno());assert stat.S_ISREG(a.st_mode);b=f.read();z=os.fstat(f.fileno())
  assert nine(a)==nine(z)==nine(p.stat())and len(b)==a.st_size
  b.decode("utf-8")
  rows.append({"name":name,"original_path":str(p),"original_nine_fields":nine(a),**pin(b)})
 out={"schema":"heptatorch.complete-d26-source-delivery-inventory.v1","files":rows,
  "complete_proof_transport":"fixed-source-transport-v2/TRANSPORT.json",
  "large_runtime_and_all113_source_files_reconstructible_from_exact_d964_parent_and_full_relation":True,
  "source_actual_v1_failure_preserved":True,"capture_v1_status_spelling_failure_preserved":True,
  "native_execution_started":False,"full_SOURCE_admission":False}
 raw=(json.dumps(out,sort_keys=True,indent=2)+"\n").encode()
 path=ROOT/"COMPLETE_DELIVERY_INVENTORY.json";assert not path.exists();path.write_bytes(raw)
 print(json.dumps({"files":len(rows),"bytes":sum(r["bytes"]for r in rows),"inventory":pin(raw)}))
if __name__=="__main__":main()
