import ast,copy,hashlib,json,os,stat,struct,subprocess,sys,time,traceback,types
from pathlib import Path
F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watch={}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,e=None):
 p=Path(p);s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not any(x.is_symlink()for x in(p,*p.parents)),str(p);ph={k:str(getattr(s,k))for k in F};b=p.read_bytes();assert ph=={k:str(getattr(p.lstat(),k))for k in F}
 if isinstance(e,str):assert pin(b)["sha256"]==e,str(p)
 elif e:assert pin(b)=={k:e[k]for k in("bytes","sha256")},str(p)
 v=dict(**pin(b),physical=ph);assert str(p)not in watch or watch[str(p)]==v,str(p);watch[str(p)]=v;return b
def put(p,b):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b;return dict(path=str(p),**pin(b))
def tree(root,pins):
 root=Path(root);assert {p.relative_to(root).as_posix()for p in root.rglob("*")if p.is_file()}==set(pins),str(root)
 return {n:read(root/n,e)for n,e in pins.items()}
def finish_watch():
 for p,v in list(watch.items()):read(p,v)

q=json.load(sys.stdin);O=Path(q["receipt"]);O.mkdir(parents=True,exist_ok=False);put(O/"CONTROLLER.py",q["program"].encode());put(O/"REQUEST.json",enc({k:v for k,v in q.items()if k!="program"}));read(q["entry"]["path"],q["entry"]);read(q["index"]["path"],q["index"]);read(q["python"]["path"],q["python"])
argv=[q["python"]["path"],"-I","-B","-S",q["entry"]["path"],"--archive",q["archive"],"--archive-index-sha256",q["index"]["sha256"],"--output",q["output"]];start=time.monotonic();p=subprocess.run(argv,capture_output=True,env={"PATH":"","PYTHONDONTWRITEBYTECODE":"1"},timeout=800)
process=put(O/"PROCESS.json",enc(dict(argv=argv,exit_code=p.returncode,seconds=time.monotonic()-start,stdout=put(O/"stdout.bin",p.stdout),stderr=put(O/"stderr.bin",p.stderr),stdout_EOF=True,stderr_EOF=True)));rp=Path(q["output"])/"REPORT.json";result=None;rr=None
if rp.is_file():b=read(rp);rr=dict(path=str(rp),**pin(b));result=json.loads(b)
finish_watch();ok=p.returncode==0 and not p.stderr and result and result["status"]=="PASS_ACTUAL_COMPLETE_RESTORE";out=dict(status="PASS_ARCHIVE_RESTORE_ENTRY"if ok else"FAIL_ARCHIVE_RESTORE_PRESERVED",archive=q["archive"],entry=q["entry"],index=q["index"],process=process,report=rr,inputs=put(O/"ALL_INPUTS.json",enc(watch)));receipt=put(O/"REPORT.json",enc(out));print(json.dumps(dict(status=out["status"],receipt=receipt,report=rr,stdout=p.stdout.decode(errors="replace")[-10000:],stderr=p.stderr.decode(errors="replace")[-4000:]),sort_keys=True),flush=True);raise SystemExit(0 if ok else 1)
