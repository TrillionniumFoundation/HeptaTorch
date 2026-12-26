import ast,hashlib,json,pathlib,sys,types
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def require(v,m):
    if not v:raise ValueError(m)
def read(e):
    p=pathlib.Path(e["path"]);s=p.lstat()
    require(p.is_file() and not p.is_symlink() and s.st_nlink==1,"one complete bound input")
    b=p.read_bytes();require(pin(b)=={k:e[k] for k in ("bytes","sha256")},"whole input "+str(p));return b
raw=sys.stdin.buffer.read();q=json.loads(raw);out=pathlib.Path(q["output"])
require(str(out)=="p008_003/HeptaTorch-work/r46-tensor-complex-scalar-numeric-v1/proposal-v1","isolated destination")
out.mkdir(parents=True,exist_ok=False)
def put(rel,b):
    b=b if isinstance(b,bytes) else enc(b);p=out/rel;p.parent.mkdir(parents=True,exist_ok=True)
    with p.open("xb") as f:f.write(b)
    require(p.read_bytes()==b,"complete output");return dict(path=str(p),**pin(b))
def audit(event,args):
    if event=="subprocess.Popen" or event in ("os.system","os.fork","os.forkpty") or event.startswith(("socket.connect","os.exec","os.spawn")):
        raise RuntimeError("static client preparation only")
    if event=="import" and (args[0]=="torch" or str(args[0]).startswith("torch.")):raise RuntimeError("no Torch in preparation")
sys.addaudithook(audit)
put("REQUEST.raw.json",raw);put("CONTROLLER.py",sys.orig_argv[-1].encode())
controls={}
for rel,e in q["contents"].items():
    b=e["content"].encode();require(pin(b)=={k:e[k] for k in ("bytes","sha256")},"complete supplied code")
    if rel.endswith(".py"):ast.parse(b)
    controls[rel]=put(rel,b)
for rel,e in q["copied_inputs"].items():controls[rel]=put(rel,read(e))
sys.path.insert(0,str(out/"code"))
def load(name,rel):
    m=types.ModuleType(name);m.__file__=str(out/rel);sys.modules[name]=m
    exec(compile(read(controls[rel]),str(out/rel),"exec"),m.__dict__);return m
T=load("complex_transform","code/TRANSFORM.py");V=load("complex_verifier","code/INDEPENDENT_VERIFIER.py")
IT=load("parent_integral_transform","parents/INT_TRANSFORM.py");IV=load("parent_integral_verifier","parents/INT_VERIFIER.py")
FT=load("parent_float_transform","parents/FLOAT_TRANSFORM.py");FV=load("parent_float_verifier","parents/FLOAT_VERIFIER.py")
CC=load("complex_contracts","code/COMPLEX_COMMON.py")
F=json.loads(read(controls["parents/FLOAT_REPORT.json"]));I=json.loads(read(controls["parents/INT_REPORT.json"]))
require(F["status"]=="PASS_ADDITIVE_SCALAR_FLOAT_PROTOCOL_STATIC" and I["status"]=="PASS_ISOLATED_INTEGRAL_SCALAR_SLOT_STATIC","actual static parent records")
require(len(F["client14_before"])==len(F["client14_after"])==len(I["client14_before"])==14,"complete original client populations")
before={};after={};whole={};stages={};facts={}
for rel,e in sorted(F["client14_after"].items()):
    f=read(e);c=read(F["client14_before"][rel]);ic=read(I["client14_before"][rel])
    require(c==ic,"exact common canonical parent")
    if rel=="heptatorch/_tensor.py":
        require(FT.transform(c)==f and FT.inverse(f)==c,"root float whole inverse")
        base=IT.transform(f);a=T.transform(base)
        require(IT.inverse(base)==f and T.inverse(a)==base,"whole composed inverse")
        require(FT.transform(IT.transform(c))==base,"float/integral disjoint composition")
        float_facts=FV.verify(c,f,read(controls["upstream/python_variable_methods.cpp"]),read(controls["upstream/TypeCast.h"]),read(controls["upstream/overflows.h"]))
        int_facts=IV.verify(f,base);facts=V.verify(base,a)
        stages=dict(canonical=put("parent-contexts/canonical.py",c),float_after=put("parent-contexts/float-after.py",f),
          float_original_record=q["float_report"],integral_original_record=q["integral_report"],
          float_facts=float_facts,integral_facts=int_facts,float_int_commute=True)
        whole[rel]=dict(canonical=pin(c),float_after=pin(f),before=pin(base),after=pin(a),
          whole_canonical=c.decode(),whole_float_after=f.decode(),whole_before=base.decode(),whole_after=a.decode())
    else:
        require(f==c,"all thirteen root-float unchanged clients");base=a=f
    before[rel]=put("client-before/"+rel,base);after[rel]=put("client-after/"+rel,a)
require(len(whole)==1,"only complex method changes baseline")
a=read(after["heptatorch/_tensor.py"]);b=read(before["heptatorch/_tensor.py"])
negative=[]
changes=[
 ("drop_shared_warning",T.METHOD.replace("                _warn_scalar_requires_grad_once()","                pass")),
 ("wrong_count_exception",T.METHOD.replace("raise ValueError(","raise RuntimeError(")),
 ("drop_imaginary_result",T.METHOD.replace("return complex(self.item())","return complex(self.item().real)"))]
for name,replacement in changes:
    bad=a.replace(T.METHOD.encode(),replacement.encode(),1);rejected=False
    try:V.verify(b,bad)
    except (AssertionError,ValueError):rejected=True
    require(rejected,"negative verifier "+name);negative.append(dict(name=name,rejected=True))
for name,bad in [
 ("change_parent_helper",a.replace(b"_SCALAR_REQUIRES_GRAD_WARNED = True",b"_SCALAR_REQUIRES_GRAD_WARNED = False",1)),
 ("second_global_state",a+b"\n_COMPLEX_WARNED = False\n")]:
    rejected=False
    try:V.verify(b,bad)
    except (AssertionError,ValueError):rejected=True
    require(rejected,"negative verifier "+name);negative.append(dict(name=name,rejected=True))
contract=CC.scalar_contracts(read(controls["upstream/python_variable_methods.cpp"]))
original=CC.original_test_contract(read(controls["upstream/test_tensor_creation_ops.py"]))
population=put("FINITE_CONTRACT_CASES.json",CC.cases())
warning_plan=put("SHARED_WARNING_CASES.json",dict(population=CC.warning_population(),scenarios=CC.warning_scenarios(),
 expected={k:CC.expected_warning_rows(k) for k in CC.warning_scenarios()},fresh_process_per_scenario=True))
_,method=CC.original_method(read(controls["upstream/test_tensor_creation_ops.py"]))
original_method=put("upstream/TestTensorCreation.test_simple_scalar_cast.py",method)
inverse=put("COMPLETE14_AND_SCALAR_COMPOSITION_FORWARD_INVERSE.json",dict(before=before,after=after,whole_changed=whole,
 stages=stages,unchanged=[k for k in before if k not in whole],source82_and_HIA_unchanged=True))
report=dict(schema="isolated-complex-scalar-r46-v1",status="PASS_ISOLATED_COMPLEX_SCALAR_SLOT_STATIC",
 parent_float=q["float_report"],parent_integral=q["integral_report"],stages=stages,
 client14_before=before,client14_after=after,roots=dict(before=str(out/"client-before"),after=str(out/"client-after")),
 complete14_inverse=inverse,controls=controls,facts=facts,negative_controls=negative,contract=contract,
 original_test_contract=original,original_method=original_method,population=population,warning_plan=warning_plan,
 cases=len(CC.cases()),matrix_forms=3*len(CC.cases()),
 reference_result=None,native_result=None,source_cold_or_17_gate_result=None,source82_unchanged=True,HIA_unchanged=True,
 scope="explicit float+int client composition plus one complex method; no second warning state; no source qualification")
rp=put("STATIC_REPORT.json",report)
hp=put("HANDOFF.json",dict(status=report["status"],report=rp,transform=controls["code/TRANSFORM.py"],
 verifier=controls["code/INDEPENDENT_VERIFIER.py"],whole14_inverse=inverse,population=population,warning_plan=warning_plan,
 worker=controls["code/TEST_COMPLEX.py"],method_bytes=facts["new_method_bytes"],actual_reference_native_unexecuted=True))
print(json.dumps(dict(status=report["status"],handoff=hp,report=rp,cases=report["cases"],forms=report["matrix_forms"]),sort_keys=True),flush=True)
