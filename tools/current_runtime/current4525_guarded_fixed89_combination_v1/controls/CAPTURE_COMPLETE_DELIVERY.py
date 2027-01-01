"""Capture complete49ca controls and results without repeating execution."""
import hashlib,json
from pathlib import Path
ROOT=Path("/workspace/library-files/heptatorch-execution-cp175/source/guarded-fixed-scalar-combination-v1")
BASE=Path("/workspace/library-files/heptatorch-execution-cp175")
OUT=ROOT/"delivery-v1"
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def enc(j):return(json.dumps(j,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(name,p):
 b=p.read_bytes();d=OUT/name;d.parent.mkdir(parents=True,exist_ok=True)
 with d.open("xb")as f:assert f.write(b)==len(b)
 assert d.read_bytes()==b
def main():
 OUT.mkdir(parents=True,exist_ok=False)
 for p in sorted((ROOT/"controls").iterdir()):
  if p.suffix in(".py",".json"):put("controls/"+p.name,p)
 for dirname in("actual-v1-process","actual-v2-process","restore-v1-process","transport-readback-v1-process","link-placement-v1-process","native-capture-v1-process"):
  for p in sorted((ROOT/dirname).iterdir()):
   if p.is_file():put(dirname+"/"+p.name,p)
 for name in("actual-v1/REPORT.json","actual-v2/REPORT.json","actual-v2/COMPLETE_PROFILE_INVERSE.json","restore-v1/REPORT.json","transport-readback-v1/REPORT.json","link-placement-v1/REPORT.json","INPUTS_PREPARED.json"):
  put(name,ROOT/name)
 for dirname in("fixed-source-transport-v1","native-capsule-v1"):
  for p in sorted((ROOT/dirname).glob("*.json")):put(dirname+"/"+p.name,p)
 parent=BASE/"precision/metadata-address-cache-v1/actual-package-v2/source/package"
 for name,path in(
  ("basis/PARENT9F61_PROFILE.json",parent/"PROFILE.json"),
  ("basis/PARENT9F61_COMPLETE_DELIVERY.json",ROOT/"basis/PARENT9F61_COMPLETE_DELIVERY.json"),
  ("basis/PARENT_CF_COMPLETE_DELIVERY.json",BASE/"source/af72-total-constants-v1/COMPLETE_DELIVERY.json"),
  ("basis/PARENT_CSE_COMPLETE_DELIVERY.json",BASE/"source/block-total-values-v1/COMPLETE_DELIVERY.json"),
  ("basis/ORIGINAL_SOURCE_VM.py",BASE/"ci-pure-frozen-v1/ORIGINAL_SOURCE_VM.py"),
  ("basis/FORWARD_TOTAL_SCALAR_CHECK.py",BASE/"source/c9a-independent-forward-v1/controls/FORWARD_TOTAL_SCALAR_CHECK.py"),
  ("basis/build.py",parent/"tools/current_runtime/build.py"),
  ("controls/RUN_BOUNDED_SOURCE_PROCESS.py",BASE/"source/af72-total-constants-v1/controls/RUN_BOUNDED_SOURCE_PROCESS.py"),
  ("controls/READ_ACTUAL_LINK_PLACEMENT.py",BASE/"source/block-total-values-v1/controls/READ_ACTUAL_LINK_PLACEMENT.py"),
  ("controls/RUN_49CA21E7_LOCAL65_DIAGNOSTIC.py",BASE/"source/RUN_49CA21E7_LOCAL65_DIAGNOSTIC.py"),
  ("candidate113/PROFILE.json",ROOT/"actual-v2/package/PROFILE.json"),
  ("candidate113/source-manifest.json",ROOT/"actual-v2/package/source82/tools/current_runtime/source/manifest.json")):put(name,path)
 r=json.loads((ROOT/"actual-v2/REPORT.json").read_bytes())
 assert r["status"]=="PASS_COMPLETE4525_GUARDED_FIXED89_SOURCE_ONLY"and r["changed_functions"]==89
 for name in("actual-v2","restore-v1"):
  t=json.loads((ROOT/(name+"-process")/"TERMINAL.json").read_bytes())
  assert t["status"]=="PASS"and t["exit_code"]==0 and t["stdout_EOF"]and t["stderr_EOF"]and t["actual_resources_pass"]
  assert t["total_child_CPU_seconds"]<=60 and t["elapsed_seconds"]<=90
 assert json.loads((ROOT/"actual-v1/REPORT.json").read_bytes())["error"]=="complete typed deletion census"
 index={"schema":"heptatorch.complete113.fixed9f61-to49ca-source-index.v1","rows":r["all113_files"],
  "parent_profile":r["parent_profile"],"candidate_profile":r["candidate_profile"],
  "complete_relations":"fixed-source-transport-v1/TRANSPORT.json","candidate_runtime":r["candidate_runtime"],
  "all89_old_function_relations_replayed":True,"two_guard_bodies_unchanged":True,
  "standalone_raw_runtime_or_unit_Git_claimed":False,"full_SOURCE_admission":False}
 (OUT/"COMPLETE113_SOURCE_INDEX.json").write_bytes(enc(index))
 files=[{"name":str(p.relative_to(OUT)),**pin(p.read_bytes())}for p in sorted(OUT.rglob("*"))if p.is_file()]
 report={"schema":"heptatorch.fixed49ca.complete-local-delivery-capture.v1","status":"PASS","files":files,"file_count":len(files),"bytes":sum(x["bytes"]for x in files),
         "new_runtime_or_tool_execution":False,"all_copies_whole_readback":True,"source_origin_index":None,"full_SOURCE_admission":False}
 (ROOT/"DELIVERY_LOCAL_CAPTURE.json").write_bytes(enc(report))
 print(json.dumps({"status":"PASS","file_count":len(files),"bytes":report["bytes"],"capture":pin(enc(report))}))
if __name__=="__main__":main()
