import ast,hashlib,json,pathlib,sys,types
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def require(v,m):
 if not v:raise ValueError(m)
def read(e):
 p=pathlib.Path(e["path"]);s=p.lstat();require(p.is_file() and not p.is_symlink() and s.st_nlink==1,"regular pinned input");b=p.read_bytes()
 require(pin(b)=={k:e[k] for k in ("bytes","sha256")},"complete pinned input");return b
raw=sys.stdin.buffer.read();q=json.loads(raw);out=pathlib.Path(q["output"]);out.mkdir(parents=True,exist_ok=False)
def put(rel,b):
 b=b if isinstance(b,bytes) else enc(b);p=out/rel;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb") as f:f.write(b)
 require(p.read_bytes()==b,"complete output");return dict(path=str(p),**pin(b))
def audit(e,a):
 if e=="subprocess.Popen" or e in ("os.system","os.fork","os.forkpty") or e.startswith(("socket.connect","os.exec","os.spawn")):raise RuntimeError("only static client preparation")
 if e=="import" and (a[0]=="torch" or str(a[0]).startswith("torch.")):raise RuntimeError("no Torch in static preparation")
sys.addaudithook(audit)
put("REQUEST.raw.json",raw);put("CONTROLLER.py",sys.orig_argv[-1].encode());controls={}
for rel,b in q["contents"].items():
 b=b.encode()
 if rel.endswith(".py"):ast.parse(b)
 controls[rel]=put(rel,b)
for rel,e in q["copies"].items():controls[rel]=put(rel,read(e))
def load(name,rel):
 m=types.ModuleType(name);m.__file__=str(out/rel);exec(compile(read(controls[rel]),m.__file__,"exec"),m.__dict__);return m
T=load("literal_T","code/TRANSFORM.py");V=load("literal_V","code/INDEPENDENT_VERIFIER.py")
parent=json.loads(read(q["parent_static"]));before={};after={};whole={}
for rel,e in sorted(parent["client14_after"].items()):
 b=read(q["canonical_tensor"]) if rel=="heptatorch/_tensor.py" else read(e)
 a=T.transform(b) if rel=="heptatorch/_tensor.py" else b
 if a!=b:
  require(rel=="heptatorch/_tensor.py" and T.inverse(a)==b,"one exact product inverse");facts=V.verify(b,a)
  whole[rel]=dict(before=pin(b),after=pin(a),whole_before=b.decode(),whole_after=a.decode(),exact_before=T.OLD.decode(),exact_after=T.NEW.decode())
 before[rel]=put("client-before/"+rel,b);after[rel]=put("client-after/"+rel,a)
require(len(before)==len(after)==14 and len(whole)==1,"complete fourteen")
b=read(before["heptatorch/_tensor.py"]);a=read(after["heptatorch/_tensor.py"])
neg=[]
for label,needle,replacement in [
 ("integer_admission",b"(float32, float64, complex64, complex128)",b"(float32, float64, complex64, complex128, int64)"),
 ("lost_grad_predicate",b"if requires_grad and dtype not in",b"if dtype not in"),
 ("wrong_native_opcode",b"return (97, dtype.value, Payload(config + raw))",b"return (98, dtype.value, Payload(config + raw))"),
 ("changed_shared_warning",b"_SCALAR_REQUIRES_GRAD_WARNED = True",b"_SCALAR_REQUIRES_GRAD_WARNED = False")]:
 require(a.count(needle)==1,"exact negative span");bad=a.replace(needle,replacement,1);rejected=False
 try:V.verify(b,bad)
 except (ValueError,SyntaxError,AssertionError):rejected=True
 require(rejected,"independent negative rejected");neg.append(dict(label=label,rejected=True))
old=read(q["old_worker"]);new=read(controls["execution/TEST_COMPLEX.py"]);current=old
for x,y in q["worker_edits"]:
 require(current.count(x.encode())==1,"exact worker forward");current=current.replace(x.encode(),y.encode(),1)
require(current==new,"whole worker forward")
for x,y in reversed(q["worker_edits"]):
 require(current.count(y.encode())==1,"exact worker inverse");current=current.replace(y.encode(),x.encode(),1)
require(current==old,"whole worker inverse")
wi=put("EXECUTION_WHOLE_FORWARD_INVERSE.json",dict(before=q["old_worker"],after=controls["execution/TEST_COMPLEX.py"],whole_before=old.decode(),whole_after=new.decode(),exact_edits=q["worker_edits"],original_all_assertions_Owner_frame_and_population_unchanged=True))
repair=put("execution/REPAIR.json",dict(status="EXPLICIT_DEFERRED_WARNING_CONTRACT_OBSERVER",new_worker=controls["execution/TEST_COMPLEX.py"],new_common=controls["execution/COMPLEX_COMMON.py"],whole_inverse=wi,old_repair=q["old_repair"],exact_new_cold_handoff=q["cold_handoff"],original_assertions_unchanged=True,new_execution_not_run=True))
cold=json.loads(read(q["cold_handoff"]));require(cold["status"]=="PASS_ORIGINAL_COMPLETE64_COLD_BUILD_MEAN_MARKER_REPAIR" and cold["native"]==q["native"] and cold["original_14_limits"]==q["original_14_limits"] and cold["all64_cold_objects_and_one_link_actual"],"actual original new cold schema")
inverse=put("COMPLETE14_LITERAL_FORWARD_INVERSE.json",dict(parent_static=q["parent_static"],canonical_tensor=q["canonical_tensor"],before=before,after=after,whole_changed=whole,unchanged13=[r for r in before if r not in whole],source82_and_HIA_not_changed=True))
report=dict(status="PASS_CANONICAL_COMPLEX_GRAD_LITERAL_STATIC",parent_static=q["parent_static"],canonical_tensor=q["canonical_tensor"],client14_before=before,client14_after=after,roots=dict(before=str(out/"client-before"),after=str(out/"client-after")),controls=controls,complete14_inverse=inverse,facts=facts,negative_controls=neg,execution_repair=repair,execution_inverse=wi,new_cold_handoff=q["cold_handoff"],native=q["native"],original_14_limits=q["original_14_limits"],actual_native=None,full_SOURCE_or17=None,scope="only existing rank<=4 literal97 complex requires-grad admission; command90 and higher-rank factory unchanged")
rp=put("STATIC_REPORT.json",report);hp=put("HANDOFF.json",dict(status=report["status"],report=rp,transform=controls["code/TRANSFORM.py"],verifier=controls["code/INDEPENDENT_VERIFIER.py"],complete14_inverse=inverse,execution_repair=repair,execution_inverse=wi,native_execution=None))
print(json.dumps(dict(status=report["status"],report=rp,handoff=hp),sort_keys=True),flush=True)
