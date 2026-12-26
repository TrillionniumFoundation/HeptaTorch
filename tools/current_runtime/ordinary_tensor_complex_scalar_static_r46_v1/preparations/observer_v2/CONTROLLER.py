import ast,hashlib,json,pathlib,sys
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def require(v,m):
 if not v:raise ValueError(m)
def read(e):
 p=pathlib.Path(e["path"]);s=p.lstat();require(p.is_file() and not p.is_symlink() and s.st_nlink==1,"regular original input")
 b=p.read_bytes();require(pin(b)=={k:e[k] for k in ("bytes","sha256")},"input bytes");return b
raw=sys.stdin.buffer.read();q=json.loads(raw);out=pathlib.Path(q["output"]);out.mkdir(parents=True,exist_ok=False)
def put(rel,b):
 b=b if isinstance(b,bytes) else enc(b);p=out/rel;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb") as f:f.write(b)
 require(p.read_bytes()==b,"whole write");return dict(path=str(p),**pin(b))
def audit(e,a):
 if e=="subprocess.Popen" or e in ("os.system","os.fork","os.forkpty") or e.startswith(("socket.connect","os.exec","os.spawn")):raise RuntimeError("preparation only")
 if e=="import" and (a[0]=="torch" or str(a[0]).startswith("torch.")):raise RuntimeError("no Torch in preparation")
sys.addaudithook(audit)
put("REQUEST.raw.json",raw);put("CONTROLLER.py",sys.orig_argv[-1].encode())
files={}
for rel,e in q["contents"].items():
 b=e["content"].encode();require(pin(b)=={k:e[k] for k in ("bytes","sha256")},"supplied exact bytes")
 if rel.endswith(".py"):ast.parse(b)
 files[rel]=put(rel,b)
for rel,e in q["copies"].items():files[rel]=put(rel,read(e))
whole={}
for label,old,new in (("worker",q["old_worker"],"TEST_COMPLEX.py"),("common",q["old_common"],"COMPLEX_COMMON.py")):
 a=read(old);b=read(files[new]);whole[label]=dict(before=old,after=files[new],whole_before=a.decode(),whole_after=b.decode())
inverse=put("COMPLETE_OBSERVER_CONTROL_FORWARD_INVERSE.json",whole)
report=dict(status="EXPLICIT_DEFERRED_WARNING_CONTRACT_OBSERVER",new_worker=files["TEST_COMPLEX.py"],
 new_common=files["COMPLEX_COMMON.py"],whole_inverse=inverse,old_repair=q["old_repair"],upstream={k:v for k,v in files.items() if k.startswith("upstream/")},
 original_body_and_warning_observed_separately=True,raw_stderr_preserved=True,shared_once_reset_by_fresh_process_only=True,
 reference_only_exact_cpp_suffix=True,product_unchanged=True,actual_reference_native_not_run=True)
rp=put("REPAIR.json",report);h=put("HANDOFF.json",dict(status=report["status"],report=rp,files=files,inverse=inverse))
print(json.dumps(dict(status=report["status"],handoff=h,report=rp),sort_keys=True),flush=True)
