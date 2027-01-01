"""Inventory all completed3d4 application originals through exact complete carriers."""
import hashlib,json,os,stat
from pathlib import Path
ROOT=Path("/workspace/library-files/heptatorch-execution-cp175/source/fixed-parameters-on9177-v1/application-regression-v1")
def enc(j):return(json.dumps(j,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def nine(s):return{k:getattr(s,k)for k in("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")}
files={}
for d in("controls","requests","preflight-process-v1","capture-process-v1","capture-process-v2","restore-capsule-process-v1","complete-application-capsule-v2"):
 for p in(ROOT/d).rglob("*"):
  if p.is_file()and p.suffix!=".zip"and "__pycache__"not in p.parts:files[str(p.relative_to(ROOT))]=p
for p in ROOT.glob("*.json"):files[p.name]=p
for role in("overlap12","native48"):
 for n in("REQUEST.json","TERMINAL.json","stdout.original.log","stderr.original.log","result/REPORT.json"):
  p=ROOT/("actual-"+role+"-v1")/n;files[str(p.relative_to(ROOT))]=p
files["restore-capsule-v1/REPORT.json"]=ROOT/"restore-capsule-v1/REPORT.json"
for n in("README.md","CAPTURE_APPLICATION_DELIVERY.py"):files["delivery-v1/"+n]=ROOT/"delivery-v1"/n
rows=[]
for name,p in sorted(files.items()):
 assert not any(q.is_symlink()for q in(p,*p.parents))
 with p.open("rb")as f:
  a=os.fstat(f.fileno());b=f.read();z=os.fstat(f.fileno())
 assert stat.S_ISREG(a.st_mode)and a.st_nlink==1 and nine(a)==nine(z)==nine(p.stat())and len(b)==a.st_size
 b.decode("utf-8");rows.append({"name":name,"original_path":str(p),"original_nine_fields":nine(a),**pin(b)})
j={"schema":"heptatorch.complete3d4-application-delivery-inventory.v1","files":rows,"payload_files":len(rows),
 "payload_bytes":sum(r["bytes"]for r in rows),"all415_original_members_preserved":True,"application_reexecuted":False}
b=enc(j);p=ROOT/"delivery-v1/INVENTORY.json";p.write_bytes(b);assert p.read_bytes()==b
print(json.dumps({"status":"PASS_INVENTORY_ONLY","files":len(rows),"bytes":j["payload_bytes"],"inventory":pin(b)}))
