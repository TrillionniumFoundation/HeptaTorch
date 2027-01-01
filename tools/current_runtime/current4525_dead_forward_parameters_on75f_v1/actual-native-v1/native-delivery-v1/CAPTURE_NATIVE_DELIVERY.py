"""Inventory the complete already-finished21209 originals and lossless carriers."""
import hashlib,json,os,stat
from pathlib import Path
ROOT=Path("/workspace/library-files/heptatorch-execution-cp175/source/dead-forward-parameters-on75f-v1")
NATIVE=ROOT.parent/"native21209fdb-dead-parameters-local-v1"
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def nine(s):return{k:getattr(s,k)for k in("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")}
def read(p):
 assert not any(q.is_symlink()for q in(p,*p.parents))
 with p.open("rb")as f:
  a=os.fstat(f.fileno());b=f.read();z=os.fstat(f.fileno())
 assert stat.S_ISREG(a.st_mode)and a.st_nlink==1 and nine(a)==nine(z)==nine(p.stat())and len(b)==a.st_size
 return b,nine(a)
files={}
for d in("native-capsule-v1","native-capture-process-v1","layout-process-v1","layout-v1"):
 for p in(ROOT/d).rglob("*"):
  if p.is_file()and p.suffix!=".zip":files[str(p.relative_to(ROOT))]=p
for name in("CAPTURE_NATIVE_ORIGINALS.py","COMPLETE_NATIVE_CAPTURE_INVERSE.json","READ_EXACT_LINKER_PLACEMENT.py"):
 files["controls/"+name]=ROOT/"controls"/name
for name in("REPORT.json","cold/build.json","builder.stdout","builder.stderr"):files["native-originals/"+name]=NATIVE/name
for name in("ACTUAL_NATIVE_COMMAND_TERMINAL.json","ACTUAL_CAPTURE_COMMAND_TERMINAL.json","ACTUAL_LAYOUT_COMMAND_TERMINAL.json"):
 files[name]=ROOT/name
for name in("README.md","SOURCE_PREPARED_CHECKPOINT.json","CAPTURE_NATIVE_DELIVERY.py"):
 files["native-delivery-v1/"+name]=ROOT/"native-delivery-v1"/name
rows=[]
for name,p in sorted(files.items()):
 b,f=read(p);b.decode("utf-8");rows.append({"name":name,"original_path":str(p),"original_nine_fields":f,**pin(b)})
out={"schema":"heptatorch.complete21209-native-delivery-inventory.v1","files":rows,
 "payload_files":len(rows),"payload_bytes":sum(r["bytes"]for r in rows),
 "all204_actual_originals_via207_member_zip":True,"native_reexecuted_for_custody":False,
 "source_prepared_checkpoint_git":"c5b1df6981ef7ccf427406f5c4fa07434d35ef12","runtime_qualification":False}
b=enc(out);p=ROOT/"native-delivery-v1/INVENTORY.json";p.write_bytes(b);assert p.read_bytes()==b
print(json.dumps({"status":"PASS_INVENTORY_ONLY","inventory":pin(b),"files":len(rows),"bytes":out["payload_bytes"]}))
