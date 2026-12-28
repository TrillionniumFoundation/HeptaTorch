import contextlib,hashlib,io,json,os,pathlib,resource,signal,sys,time,traceback,types
resource.setrlimit(resource.RLIMIT_AS,(1073741824,1073741824));resource.setrlimit(resource.RLIMIT_CPU,(60,60));signal.alarm(60)
c=json.loads("".join(sys.argv[1:]));out=pathlib.Path(c["output"]);assert not out.exists();out.mkdir();start=time.monotonic()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def put(n,b):
 p=out/n;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb") as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
 return dict(path=str(p),**pin(b))
def guard(e,a):
 if e in ("subprocess.Popen","os.system","os.fork","os.forkpty") or e.startswith(("socket.connect","os.exec","os.spawn")):raise RuntimeError("component reader only")
sys.addaudithook(guard)
put("MATERIALIZE_CONFIG.json",json.dumps(c,sort_keys=True,indent=2).encode()+b"\n")
for n,e in c["files"].items():
 assert not pathlib.PurePosixPath(n).is_absolute() and ".." not in pathlib.PurePosixPath(n).parts
 b=pathlib.Path(e["input"]).read_bytes() if "input" in e else e["whole_utf8"].encode()
 assert pin(b)=={k:e[k] for k in ("bytes","sha256")},n
 put(n,b)
try:
 for name in ("APPLY","HIA_APPLY","FROZEN_HIA_VM","VERIFY"):
  p=out/(name+".py");m=types.ModuleType(name);m.__file__=str(p);sys.modules[name]=m;exec(compile(p.read_bytes(),str(p),"exec"),m.__dict__)
 capture=io.StringIO()
 with contextlib.redirect_stdout(capture):r=m.main(out)
 report=dict(status="PASS_COMPONENT_RECORDED_MODELS_AND_EXACT_APPLICATION",result=r,elapsed_seconds=time.monotonic()-start,timeout_seconds=60,memory_limit_bytes=1073741824,native_executed=False,compiler_executed=False,Torch_executed=False,whole_files=len(c["files"]))
 put("reader/OUTPUT.txt",capture.getvalue().encode());rp=put("reader/REPORT.json",(json.dumps(report,sort_keys=True,indent=2)+"\n").encode());print(json.dumps(dict(report=rp,status=report["status"],elapsed_seconds=report["elapsed_seconds"]),sort_keys=True),flush=True)
except BaseException as e:
 put("reader/FAILURE.json",(json.dumps(dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc(),elapsed_seconds=time.monotonic()-start),sort_keys=True,indent=2)+"\n").encode());raise
