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

q=json.load(sys.stdin);O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False);put(O/"CONTROLLER.py",q["program"].encode());put(O/"REQUEST.json",enc({k:v for k,v in q.items()if k!="program"}));P=Path(q["package"])
I=json.loads(read(q["source_inputs"]["path"],q["source_inputs"]));read(q["python"]["path"],q["python"])
for n,e in I["files"].items():read(P/n,e)
entry=Path(q["restore"]["path"]);assert entry==P/"restore.py";read(entry,q["restore"]);read(q["index"]["path"],q["index"])
argv=[q["python"]["path"],"-I","-B","-S",str(entry),"--archive",q["archive"],"--archive-index-sha256",q["index"]["sha256"],"--output",q["restored_output"]]
start=time.monotonic();p=subprocess.run(argv,capture_output=True,env={"PATH":"","PYTHONDONTWRITEBYTECODE":"1"},timeout=350);stdout=put(O/"stdout.bin",p.stdout);stderr=put(O/"stderr.bin",p.stderr);rp=Path(q["restored_output"])/"REPORT.json";raw=read(rp);r=json.loads(raw);assert p.returncode==0 and not p.stderr and r["status"]=="PASS_ACTUAL_COMPLETE_RESTORE";finish_watch()
receipt=put(O/"REPORT.json",enc(dict(status="PASS_PUBLIC_RESTORE_EXECUTED",archive=q["archive"],source_inputs=q["source_inputs"],restore=q["restore"],index=q["index"],actual_report=dict(path=str(rp),**pin(raw)),files=r["files"],bytes=r["bytes"],process=dict(argv=argv,exit_code=p.returncode,seconds=time.monotonic()-start,stdout=stdout,stderr=stderr,stdout_EOF=True,stderr_EOF=True),inputs=put(O/"ALL_INPUTS.json",enc(watch)))))
print(json.dumps(dict(status="PASS_PUBLIC_RESTORE_EXECUTED",receipt=receipt,actual_report=dict(path=str(rp),**pin(raw)),files=r["files"],bytes=r["bytes"]),sort_keys=True),flush=True)
