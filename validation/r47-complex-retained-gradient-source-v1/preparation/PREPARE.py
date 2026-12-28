import ast,hashlib,json,os,pathlib,stat,sys,time,traceback
P=pathlib.Path
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def read(path):
 p=P(path)
 assert p.is_absolute() and not any(x.is_symlink()for x in(p,*p.parents))
 with p.open("rb")as f:
  a=os.fstat(f.fileno());assert stat.S_ISREG(a.st_mode)and a.st_nlink==1
  b=f.read();z=os.fstat(f.fileno())
 t=p.stat();assert all(getattr(a,k)==getattr(z,k)==getattr(t,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns"))
 return b
assert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize
q=json.loads(sys.argv[1]);R={"schema":"r47.retained93.prepare-report.v1","status":"STARTING","source_gate":False,"compiler_executed":False,"native_executed":False,"started_time_ns":time.time_ns()}
try:
 originals={};copies={}
 for row in q["copies"]:
  b=read(row["source"]);assert pin(b)=={k:row[k]for k in("bytes","sha256")};originals[row["source"]]=b
  assert not P(row["target"]).exists();copies[row["target"]]=b
 for row in q["written"]:
  b=read(row["path"]);assert pin(b)=={k:row[k]for k in("bytes","sha256")};originals[row["path"]]=b
 for path,b in {**copies,**originals}.items():
  if path.endswith(".py"):ast.parse(b,path);compile(b,path,"exec")
 for path,b in copies.items():
  p=P(path);p.parent.mkdir(parents=True,exist_ok=True)
  with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
  assert read(p)==b
 for path,b in originals.items():assert read(path)==b
 R.update(status="PASS_EXACT_SOURCE_CONTROLS_COPY_AND_PYTHON_SYNTAX_ONLY",copied_files={p:pin(b)for p,b in copies.items()},original_files={p:pin(b)for p,b in originals.items()},source_gate=False)
except BaseException as e:R.update(status="FAIL_PREPARE",error={"type":type(e).__name__,"text":str(e),"traceback":traceback.format_exc()})
R["finished_time_ns"]=time.time_ns();raw=(json.dumps(R,sort_keys=True,indent=2)+"\n").encode();p=P(q["output"]);p.parent.mkdir(parents=True,exist_ok=True)
with p.open("xb")as f:f.write(raw);f.flush();os.fsync(f.fileno())
assert read(p)==raw
print(json.dumps({"status":R["status"],"report":{"path":str(p),**pin(raw)}},sort_keys=True),flush=True)
raise SystemExit(0 if R["status"].startswith("PASS_")else 1)
