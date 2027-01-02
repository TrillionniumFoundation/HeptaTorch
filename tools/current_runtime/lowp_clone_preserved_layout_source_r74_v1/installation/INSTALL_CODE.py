import hashlib,json,os,resource,signal,stat,sys
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15)
if os.getpriority(os.PRIO_PROCESS,0)<19:os.nice(19-os.getpriority(os.PRIO_PROCESS,0))
def need(x,m):
 if not x:raise ValueError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
raw=sys.stdin.buffer.read(1048577);need(len(raw)<=1048576,"stdin cap")
q=json.loads(raw);root=Path(q["root"])
need(not root.exists() and root.parent.is_dir(),"fresh source controls directory")
need(all(not x.is_symlink() for x in (root.parent,*root.parents)),"no symlink parent")
root.mkdir()
rows=[]
for f in q["files"]:
 p=Path(f["path"]);need(root in p.parents and ".." not in p.parts,"inside exact output")
 b=f["content"].encode();need(pin(b)==f["pin"],"complete frozen input")
 p.parent.mkdir(parents=True,exist_ok=True)
 fd=os.open(p,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
 with os.fdopen(fd,"wb") as h:h.write(b)
 need(p.read_bytes()==b and stat.S_ISREG(p.lstat().st_mode),"whole file readback")
 rows.append({"path":str(p),"pin":pin(b),"mode":p.stat().st_mode&0o777})
report={"schema":"heptatorch.clone74.immutable-control-install.v1","status":"PASS_COMPLETE_CONTROL_INSTALL_ONLY","input":pin(raw),"files":rows,"native_HIA_Torch_executed":False}
b=(json.dumps(report,sort_keys=True,indent=2)+"\n").encode()
with (root/"INSTALL_REPORT.json").open("xb") as h:h.write(b)
need((root/"INSTALL_REPORT.json").read_bytes()==b,"report readback")
print(json.dumps({"status":report["status"],"report":pin(b),"files":len(rows)}),flush=True)
