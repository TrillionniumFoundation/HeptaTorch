import ast,hashlib,json,pathlib,sys,types
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def require(v,m):
    if not v:raise ValueError(m)
def read(e):
    p=pathlib.Path(e["path"]);s=p.lstat()
    require(p.is_file() and not p.is_symlink() and s.st_nlink==1,"one complete bound input")
    b=p.read_bytes();require(pin(b)=={k:e[k] for k in ("bytes","sha256")},"complete input "+str(p));return b
raw=sys.stdin.buffer.read();q=json.loads(raw);out=pathlib.Path(q["output"])
require(str(out)=="p008_001/HeptaTorch-work/r46-tensor-integral-scalar-numeric-v1/proposal-v1","isolated destination")
out.mkdir(parents=True,exist_ok=False)
def put(rel,b):
    b=b if isinstance(b,bytes) else enc(b);p=out/rel;p.parent.mkdir(parents=True,exist_ok=True)
    with p.open("xb")as f:f.write(b)
    require(p.read_bytes()==b,"complete output readback");return dict(path=str(p),**pin(b))
def audit(event,args):
    if event=="subprocess.Popen" or event in ("os.system","os.fork","os.forkpty") or event.startswith(("socket.connect","os.exec","os.spawn")):
        raise RuntimeError("pure client static preparation")
    if event=="import" and (args[0]=="torch" or str(args[0]).startswith("torch.")):raise RuntimeError("no Torch in static preparation")
sys.addaudithook(audit)
put("REQUEST.raw.json",raw);put("CONTROLLER.py",sys.orig_argv[-1].encode())
controls={}
for rel,e in q["contents"].items():
    b=e["content"].encode();require(pin(b)=={k:e[k] for k in ("bytes","sha256")},"whole supplied original "+rel)
    if rel.endswith(".py"):ast.parse(b)
    controls[rel]=put(rel,b)
for rel,e in q["copied_inputs"].items():controls[rel]=put(rel,read(e))
sys.path.insert(0,str(out/"code"))
def load(name,rel):
    m=types.ModuleType(name);m.__file__=str(out/rel);sys.modules[name]=m
    exec(compile((out/rel).read_bytes(),str(out/rel),"exec"),m.__dict__);return m
T=load("integral_transform","code/TRANSFORM.py");V=load("integral_independent_verifier","code/INDEPENDENT_VERIFIER.py")
IC=load("integral_contracts","code/INT_COMMON.py")
parent=json.loads(read(q["parent_manifest"]));require(len(parent["before"])==14,"canonical 14 members")
before={};after={};whole={};facts={}
for rel,e in sorted(parent["before"].items()):
    b=read(e);a=T.transform(b) if rel=="heptatorch/_tensor.py" else b
    git=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
    require(git==parent["parent_client_git"][rel],"complete canonical original Git identity")
    before[rel]=put("client-before/"+rel,b);after[rel]=put("client-after/"+rel,a)
    if b!=a:
        require(rel=="heptatorch/_tensor.py","only one client change")
        facts=V.verify(b,a);require(T.inverse(a)==b,"complete method and file inverse")
        whole[rel]=dict(before=pin(b),after=pin(a),whole_before=b.decode(),whole_after=a.decode())
require(len(whole)==1 and read(before["heptatorch/_tensor.py"])==read(controls["canonical/main-before.py"]),"exact reviewed canonical context")
negative=[]
a=read(after["heptatorch/_tensor.py"]);b=read(before["heptatorch/_tensor.py"])
for name,bad in (
 ("wrong_numel_exception",a.replace(b'raise ValueError("only one element',b'raise RuntimeError("only one element',1)),
 ("ignore_imaginary_component",a.replace(b'value.imag != 0 or ',b'',1)),
 ("wrong_complex_upper_boundary",a.replace(b'value.real < (1 << 63)',b'value.real <= (1 << 63)',1)),
 ("change_existing_item",a.replace(b'a Tensor with {count} elements cannot be converted to Scalar',b'wrong previous item error',1))):
    rejected=False
    try:V.verify(b,bad)
    except (AssertionError,ValueError):rejected=True
    require(rejected,"independent negative rejection "+name);negative.append(dict(name=name,rejected=True))
contract=IC.scalar_contracts(read(controls["upstream/python_variable_methods.cpp"]),read(controls["upstream/python_numbers.h"]),
 read(controls["upstream/TypeCast.h"]),read(controls["upstream/overflows.h"]))
boundary=IC.original_test_boundary(read(controls["upstream/test_tensor_creation_ops.py"]),read(controls["upstream/test_nb_int.py"]))
population=put("FINITE_CONTRACT_CASES.json",IC.cases())
inverse=put("COMPLETE14_CLIENT_FORWARD_INVERSE.json",dict(before=before,after=after,whole_changed=whole,
 unchanged=[k for k in before if k not in whole],source82_and_HIA_unchanged=True))
report=dict(schema="isolated-integral-scalar-r46-v1",status="PASS_ISOLATED_INTEGRAL_SCALAR_SLOT_STATIC",
 canonical_commit=q["canonical_commit"],parent_manifest=q["parent_manifest"],parent_git=parent["parent_client_git"],
 client14_before=before,client14_after=after,roots=dict(before=str(out/"client-before"),after=str(out/"client-after")),
 complete14_inverse=inverse,controls=controls,facts=facts,negative_controls=negative,contract=contract,
 original_tests=boundary,case_count=len(IC.cases()),protocol_forms=len(IC.cases())*3,population=population,
 upstream_commit=q["upstream_commit"],upstream_git=q["upstream_git"],
 native_result=None,reference_result=None,full_SOURCE_cold_or_17_gate_result=None,
 source82_unchanged=True,HIA_unchanged=True,client_is_explicit_canonical_overlay_not_SOURCE_client=True)
rp=put("STATIC_REPORT.json",report)
hp=put("HANDOFF.json",dict(status=report["status"],report=rp,transform=controls["code/TRANSFORM.py"],
 verifier=controls["code/INDEPENDENT_VERIFIER.py"],whole14_inverse=inverse,population=population,
 worker=controls["code/TEST_INTEGRAL.py"],method_bytes=facts["new_method_bytes"],native_reference_unexecuted=True))
print(json.dumps(dict(status=report["status"],handoff=hp,report=rp,cases=report["case_count"]),sort_keys=True),flush=True)
