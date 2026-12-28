import sys,json,pathlib,hashlib,os,stat,resource,signal,concurrent.futures,time,ast
resource.setrlimit(resource.RLIMIT_CPU,(15,15));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));signal.alarm(60)
P=pathlib.Path;payload="".join(sys.argv[1:]);q=json.loads(payload);root=P(q["root"]);root.mkdir(exist_ok=False);start=time.monotonic()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b;return dict(path=str(p),**pin(b))
def one(e):
 target=root/e["path"];assert pathlib.PurePosixPath(e["path"]).as_posix()==e["path"]and".."not in pathlib.PurePosixPath(e["path"]).parts
 if e.get("source"):
  p=P(e["source"]);assert p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents))
  with p.open("rb")as f:
   a=os.fstat(f.fileno());assert stat.S_ISREG(a.st_mode)and a.st_nlink==1;b=f.read();z=os.fstat(f.fileno())
  assert all(getattr(a,k)==getattr(z,k)==getattr(p.stat(),k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns"))
 else:b=e["whole_utf8"].encode()
 assert pin(b)=={k:e[k]for k in("bytes","sha256")}
 if e["path"].endswith(".py"):ast.parse(b);compile(b,e["path"],"exec")
 return put(target,b)
assert len(q["files"])==39 and len({e["path"]for e in q["files"]})==39
with concurrent.futures.ThreadPoolExecutor(max_workers=4)as pool:
 futures=[pool.submit(one,e)for e in q["files"]];files=[f.result()for f in futures]
for e in files:assert pin(P(e["path"]).read_bytes())=={k:e[k]for k in("bytes","sha256")}
controller=put(root/"MATERIALIZE.py",q["controller"].encode());inputs=put(root/"MATERIALIZE_INPUTS.json",payload.encode())
r=dict(schema="r47.getw7.complete-package-preparation.v1",status="PASS_COMPLETE39_FILES_AND_AST",files=files,controller=controller,inputs=inputs,elapsed_seconds=time.monotonic()-start,reader_executed=False,models_executed=False,native_executed=False)
raw=(json.dumps(r,sort_keys=True,indent=2)+"\n").encode();report=put(root/"PREPARATION.json",raw);print(json.dumps(dict(status=r["status"],report=report),sort_keys=True),flush=True)
