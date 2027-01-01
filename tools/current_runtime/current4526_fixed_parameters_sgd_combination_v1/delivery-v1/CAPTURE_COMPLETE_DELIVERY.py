"""Inventory complete source inverses and every original new3d4 native result."""
import hashlib,json,os,stat
from pathlib import Path
ROOT=Path("/workspace/library-files/heptatorch-execution-cp175/source/fixed-parameters-on9177-v1")
S=ROOT.parent
P=S.parent
SGD=P/"frontend-rankn-sgd-v1/overlap-order-repair-v1/source-v3"
NATIVE=S/"native3d4d6ce9-parameters-sgd-local-v1"
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def nine(s):return{k:getattr(s,k)for k in("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")}
def read(p):
 assert not any(q.is_symlink()for q in(p,*p.parents))
 with p.open("rb")as f:
  a=os.fstat(f.fileno());b=f.read();z=os.fstat(f.fileno())
 assert stat.S_ISREG(a.st_mode)and a.st_nlink==1 and nine(a)==nine(z)==nine(p.stat())and len(b)==a.st_size
 return b,nine(a)
source_report=json.loads(read(ROOT/"actual-v1/REPORT.json")[0]);assert source_report["status"]=="PASS_COMPLETE4526_DEAD_FORWARD_PARAMETERS_SOURCE_ONLY"
assert source_report["complete_unit24_unchanged"]and source_report["complete_runtime_commutation"]
for row in source_report["all113_files"]:
 for role in("actual-v1","restore-v1"):
  b,_=read(ROOT/role/"package"/row["path"]);assert {k:pin(b)[k]for k in("bytes","sha256")}==row["after"]
files={}
for d in("controls","fixed-source-transport-v1","native-capsule-v1","source-process-v1","restore-process-v1",
 "source-capture-process-v1","transport-reader-process-v1","native-capture-process-v1","layout-process-v1","layout-v1"):
 for p in(ROOT/d).rglob("*"):
  if p.is_file()and p.suffix!=".zip"and "__pycache__"not in p.parts:files[str(p.relative_to(ROOT))]=p
for n in("REPORT.json","COMPLETE_PROFILE_INVERSE.json","package/PROFILE.json","package/source82/tools/current_runtime/source/manifest.json"):
 files["actual-v1/"+n]=ROOT/"actual-v1"/n
for n in("restore-v1/REPORT.json","transport-reader-v1/REPORT.json"):
 files[n]=ROOT/n
for n in("REPORT.json","cold/build.json","builder.stdout","builder.stderr"):files["native-originals/"+n]=NATIVE/n
for p in ROOT.glob("ACTUAL_*.json"):files[p.name]=p
for n in("README.md","CAPTURE_COMPLETE_DELIVERY.py"):files["delivery-v1/"+n]=ROOT/"delivery-v1"/n
external={
 "basis/ROOT9177_COMPLETE_SOURCE_RELATION.json":SGD/"COMPLETE_SOURCE_RELATION.json",
 "basis/ROOT9177_PROFILE.json":SGD/"package/PROFILE.json",
 "basis/ROOT9177_COMPLETE_UNIT24.hepta":SGD/"package/source82/tools/current_runtime/source/units/scan3920v1_24.hepta",
 "basis/FIXED75F_PROFILE.json":S/"total-scalar-identities-v1/actual-v1/package/PROFILE.json",
 "basis/FIXED21209_PROFILE.json":S/"dead-forward-parameters-on75f-v1/actual-v1/package/PROFILE.json",
 "basis/DEAD_FORWARD_PARAMETERS.py":S/"dead-forward-parameters-v1/controls/DEAD_FORWARD_PARAMETERS.py",
 "basis/CHECK_DEAD_FORWARD_PARAMETERS.py":S/"dead-forward-parameters-v1/controls/CHECK_DEAD_FORWARD_PARAMETERS.py",
 "basis/TOTAL_CONSTANTS_OPTIMIZER.py":S/"af72-total-constants-v1/controls/TOTAL_CONSTANTS_OPTIMIZER.py",
 "basis/ORIGINAL_SOURCE_VM.py":P/"ci-pure-frozen-v1/ORIGINAL_SOURCE_VM.py",
 "basis/FORWARD_TOTAL_SCALAR_CHECK.py":S/"c9a-independent-forward-v1/controls/FORWARD_TOTAL_SCALAR_CHECK.py",
 "basis/RUN_BOUNDED_SOURCE_PROCESS.py":S/"af72-total-constants-v1/controls/RUN_BOUNDED_SOURCE_PROCESS.py",
 "basis/build.py":SGD/"package/tools/current_runtime/build.py",
 "controls/RUN_3D4D6CE9_LOCAL65_DIAGNOSTIC.py":S/"RUN_3D4D6CE9_LOCAL65_DIAGNOSTIC.py",
 "controls/COMPLETE_NATIVE_CONTROL_INVERSE.json":S/"3D4D6CE9_NATIVE_CONTROL_INVERSE.json"}
files.update(external);rows=[]
for name,p in sorted(files.items()):
 b,f=read(p);b.decode("utf-8");rows.append({"name":name,"original_path":str(p),"original_nine_fields":f,**pin(b)})
out={"schema":"heptatorch.complete3d4d6ce9-delivery-inventory.v1","files":rows,
 "payload_files":len(rows),"payload_bytes":sum(r["bytes"]for r in rows),
 "all113_constructed_and_independently_restored_body_pins_rechecked":True,
 "whole_native_originals_via207_member_zip":True,"native_reexecuted_for_preservation":False,
 "original_inputs_unchanged":True,"runtime_qualification":False}
b=enc(out);p=ROOT/"delivery-v1/INVENTORY.json";p.write_bytes(b);assert p.read_bytes()==b
print(json.dumps({"status":"PASS_INVENTORY_ONLY","inventory":pin(b),"files":len(rows),"bytes":out["payload_bytes"]}))
