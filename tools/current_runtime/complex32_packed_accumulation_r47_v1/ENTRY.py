import hashlib,importlib.util,json,os,pathlib,resource,signal,sys,time,traceback,zlib
P=pathlib.Path;here=P(__file__).resolve().parent
resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648))
resource.setrlimit(resource.RLIMIT_CPU,(60,60));signal.alarm(90)
started=time.monotonic();cpu=time.process_time()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(o):return(json.dumps(o,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(n,b):
 if not isinstance(b,bytes):b=enc(b)
 p=here/n
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
 return dict(path=str(p),**pin(b))
def guard(event,args):
 if event in("subprocess.Popen","os.system","os.fork","os.forkpty")or event.startswith(("socket.connect","os.exec","os.spawn")):raise RuntimeError("component HIA interpreter only")
sys.addaudithook(guard)
Q=json.loads((here/"INPUTS.json").read_bytes());raw={}
for n,e in Q["files"].items():
 p=here/n;assert not p.is_symlink()
 a=p.stat();b=p.read_bytes();z=p.stat();assert (a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(z.st_dev,z.st_ino,z.st_size,z.st_mtime_ns,z.st_ctime_ns)
 assert pin(b)==e;raw[n]=b
 if n.endswith(".py"):compile(b,str(p),"exec")
module=importlib.util.spec_from_file_location("c32_exact_arithmetic",here/"MODEL.py");M=importlib.util.module_from_spec(module);module.loader.exec_module(M)
try:
 proof=M.verify(raw["SPEC.json"],raw["COMPLETE_HIA_CLOSURE.json"],raw["ORIGINAL_VM.py"],raw["ORIGINAL_CASE792.json"])
 decoded=enc(proof);packed=zlib.compress(decoded,1);assert zlib.decompress(packed)==decoded
 pp=put("COMPLETE_PROOF.json.zlib",packed)
 summary={k:v for k,v in proof.items()if k not in("records","complete_closure")}
 summary.update(inputs=Q,elapsed_seconds=time.monotonic()-started,cpu_seconds=time.process_time()-cpu,pid=os.getpid(),peak_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
  proof=dict(file=pp,decoded=pin(decoded)),model_only=True)
 rp=put("REPORT.json",summary);print(json.dumps(dict(status=summary["status"],report=rp,proof=pp,elapsed_seconds=summary["elapsed_seconds"],cpu_seconds=summary["cpu_seconds"]),sort_keys=True),flush=True)
except BaseException:
 failure=dict(status="FAIL_COMPLEX32_ARITHMETIC_COMPONENT",inputs=Q,traceback=traceback.format_exc(),elapsed_seconds=time.monotonic()-started,cpu_seconds=time.process_time()-cpu,pid=os.getpid())
 put("FAILURE.json",failure);raise
