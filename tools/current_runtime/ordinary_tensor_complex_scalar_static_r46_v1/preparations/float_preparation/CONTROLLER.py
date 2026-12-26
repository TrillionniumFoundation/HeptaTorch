import ast,hashlib,json,pathlib,sys,types
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def require(v,m):
 if not v:raise ValueError(m)
def read(e):
 p=pathlib.Path(e["path"]);s=p.lstat();require(p.is_file() and not p.is_symlink() and s.st_nlink==1,"regular fixed input")
 b=p.read_bytes();require(pin(b)=={k:e[k] for k in ("bytes","sha256")},"whole bound input");return b
raw=sys.stdin.buffer.read();q=json.loads(raw);out=pathlib.Path(q["output"]);out.mkdir(parents=True,exist_ok=False)
def put(rel,b):
 b=b if isinstance(b,bytes) else enc(b);p=out/rel;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb") as f:f.write(b)
 require(p.read_bytes()==b,"whole write");return dict(path=str(p),**pin(b))
def audit(e,a):
 if e=="subprocess.Popen" or e in ("os.system","os.fork","os.forkpty") or e.startswith(("socket.connect","os.exec","os.spawn")):raise RuntimeError("static adaptation only")
 if e=="import" and (a[0]=="torch" or str(a[0]).startswith("torch.")):raise RuntimeError("no Torch in adaptation")
sys.addaudithook(audit)
put("REQUEST.raw.json",raw);put("CONTROLLER.py",sys.orig_argv[-1].encode())
files={}
for rel,e in q["contents"].items():
 b=e["content"].encode();require(pin(b)=={k:e[k] for k in ("bytes","sha256")},"supplied source")
 if rel.endswith(".py"):ast.parse(b)
 files[rel]=put(rel,b)
for rel,e in q["copies"].items():files[rel]=put(rel,read(e))
def load(name,rel):
 m=types.ModuleType(name);m.__file__=str(out/rel);sys.modules[name]=m
 exec(compile(read(files[rel]),str(out/rel),"exec"),m.__dict__);return m
T=load("complex_original_transform","code/TRANSFORM.py");V=load("complex_original_verifier","code/INDEPENDENT_VERIFIER.py")
D=load("deferred_transform","code/DEFERRED_TRANSFORM.py");DV=load("deferred_verifier","code/DEFERRED_VERIFIER.py")
F=load("root_float_transform","original/FLOAT_TRANSFORM.py");FV=load("root_float_verifier","original/FLOAT_VERIFIER.py")
P=load("current_scalar_projection","code/CURRENT_FLOAT_PROJECTION.py")
b=read(files["current-main/before.py"]);middle=T.transform(b);a=D.transform(middle)
require(pin(a)==q["expected_main_after"],"exact canonical current after")
cv=V.verify(b,middle);dv=DV.verify(middle,a);require(T.inverse(D.inverse(a))==b,"two-stage main inverse")
put("current-main/with-original-complex.py",middle);after=put("current-main/after.py",a)
restored,pf=P.legacy_float_source(a,out);require(restored==b,"current projection exact old main")
base=F.inverse(restored);require(F.transform(base)==restored,"old float whole forward")
facts=FV.verify(base,restored,read(files["upstream/python_variable_methods.cpp"]),read(files["upstream/TypeCast.h"]),read(files["upstream/overflows.h"]))
require(facts["helper"]["bytes"]==527 and facts["method"]["bytes"]==668,"old historical float check retained")
whole=put("CURRENT_MAIN_COMPLETE_FORWARD_INVERSE.json",dict(parent_commit=q["parent_commit"],before=pin(b),after=pin(a),
 before_git_blob=q["main_git"],whole_before=b.decode(),whole_intermediate=middle.decode(),whole_after=a.decode(),
 complex_facts=cv,deferred_facts=dv,historical_float=facts,only_tensor_scalar_regions_changed=True))
control={}
for name,old,new in (("native","original/NATIVE.py","NATIVE.py"),("comparer","original/COMPARE.py","COMPARE.py"),("float_workflow","original/tensor-float-protocol-r46.yml","tensor-float-protocol-r46.yml")):
 x=read(files[old]);y=read(files[new]);control[name]=dict(before=files[old],after=files[new],whole_before=x.decode(),whole_after=y.decode())
ci=read(files["tensor-float-protocol-r46.yml"]);oldci=read(files["original/tensor-float-protocol-r46.yml"])
require(b"MemoryMax=4294967296" in ci and b"RuntimeMaxSec=1200s" in ci,"original CI resources")
require(b"contract_derived_cases\"]==109" in ci and b"original_comparison_calls\"]==218" in ci,"original package checks retained")
delta=put("COMPLETE_EXECUTION_AND_CI_CONTROL_FORWARD_INVERSE.json",control)
rp=put("REPORT.json",dict(status="PASS_PREPARED_FLOAT_REGRESSION_AND_MAIN_ADAPTATION",files=files,current_main_inverse=whole,
 current_main_after=after,control_inverse=delta,original_float_cases=q["cases"],original_float_reference_reports=q["reference_reports"],
 original_native_resources=q["original_native_resources"],source_cold_compile_executed=False,
 actual_float109_rerun=None,actual_complex288_and_mixed18_rerun=None))
hp=put("HANDOFF.json",dict(status="PASS_PREPARED_FLOAT_REGRESSION_AND_MAIN_ADAPTATION",report=rp,
 current_main_inverse=whole,current_main_after=after,control_inverse=delta,files=files))
print(json.dumps(dict(status="PASS_PREPARED_FLOAT_REGRESSION_AND_MAIN_ADAPTATION",report=rp,handoff=hp),sort_keys=True),flush=True)
