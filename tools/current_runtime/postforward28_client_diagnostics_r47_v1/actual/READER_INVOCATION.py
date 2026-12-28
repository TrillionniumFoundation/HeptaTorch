import ast,hashlib,json,os,pathlib,resource,signal,sys,time,types
resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));resource.setrlimit(resource.RLIMIT_CPU,(60,60));signal.alarm(60)
c=json.loads("".join(sys.argv[1:]));P=pathlib.Path;out=P(c["output"]);assert not out.exists();out.mkdir();start=time.monotonic()
def put(n,b):
 p=out/n;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb") as f:f.write(b);f.flush();os.fsync(f.fileno())
def guard(event,args):
 if event in ("subprocess.Popen","os.system","os.fork","os.forkpty") or event.startswith(("socket.connect","os.exec","os.spawn")):raise RuntimeError("reader only")
sys.addaudithook(guard)
for n,s in c["files"].items():ast.parse(s);put(n,s.encode())
m=P(c["model_output"]);index=json.loads((m/"ARTIFACTS.json").read_bytes())
pairs={"PATCH_SPEC.json":"PATCH_SPEC.json","REPORT.json":"actual/REPORT.json","MODEL_COMPLETE.json.zlib.b64":"actual/MODEL_COMPLETE.json.zlib.b64"}
for role in ("canonical_client14","client14"):
 pairs[role+"/ORIGINAL_tensor.py"]="original/"+role+"/_tensor.py";pairs[role+"/_tensor.py"]="candidate/"+role+"/_tensor.py"
for old,new in pairs.items():
 b=(m/old).read_bytes();e=index[old];assert len(b)==e["bytes"] and hashlib.sha256(b).hexdigest()==e["sha256"];put(new,b)
a=types.ModuleType("APPLY");exec(compile(c["files"]["APPLY.py"],str(out/"APPLY.py"),"exec"),a.__dict__);sys.modules["APPLY"]=a
v=types.ModuleType("reader");exec(compile(c["files"]["VERIFY.py"],str(out/"VERIFY.py"),"exec"),v.__dict__)
r=v.main(out);r.update(elapsed_seconds=time.monotonic()-start,timeout_seconds=60,memory_limit_bytes=536870912,memory_limit_kind="POSIX_RLIMIT_AS",pid=os.getpid())
put("ACTUAL_READER.json",(json.dumps(r,sort_keys=True,indent=2)+"\n").encode())
