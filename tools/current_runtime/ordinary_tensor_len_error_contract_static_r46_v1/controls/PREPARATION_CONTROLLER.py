import ast,hashlib,json,pathlib,sys,types,copy
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def require(v,m):
    if not v:raise ValueError(m)
def read(e):
    p=pathlib.Path(e["path"]);s=p.lstat()
    require(p.is_file() and not p.is_symlink() and s.st_nlink==1,"one regular original input")
    b=p.read_bytes();require(pin(b)=={k:e[k] for k in ("bytes","sha256")},"complete original input "+str(p));return b
raw=sys.stdin.buffer.read();q=json.loads(raw);out=pathlib.Path(q["output"])
require(str(out)=="p008_001/HeptaTorch-work/r46-tensor-len-error-contract-numeric-v1/proposal-v1","isolated new directory")
out.mkdir(parents=True,exist_ok=False)
def put(rel,b):
    b=b if isinstance(b,bytes) else enc(b);p=out/rel;p.parent.mkdir(parents=True,exist_ok=True)
    with p.open("xb") as f:f.write(b)
    require(p.read_bytes()==b,"whole output readback");return dict(path=str(p),**pin(b))
def audit(event,args):
    if event=="subprocess.Popen" or event in ("os.system","os.fork","os.forkpty") or event.startswith(("socket.connect","os.exec","os.spawn")):
        raise RuntimeError("pure static preparation; no process or network")
    if event=="import" and (args[0]=="torch" or str(args[0]).startswith("torch.")):raise RuntimeError("no Torch during preparation")
sys.addaudithook(audit)
put("REQUEST.raw.json",raw);put("CONTROLLER.py",sys.orig_argv[-1].encode())
controls={}
for rel,e in q["contents"].items():
    b=e["content"].encode();require(pin(b)=={k:e[k] for k in ("bytes","sha256")},"complete supplied original "+rel)
    if rel.endswith(".py"):ast.parse(b)
    controls[rel]=put(rel,b)
for key,e in q["copied_inputs"].items():controls[key]=put(key,read(e))
def load(name,rel):
    m=types.ModuleType(name);m.__file__=str(out/rel);sys.modules[name]=m
    exec(compile((out/rel).read_bytes(),str(out/rel),"exec"),m.__dict__);return m
T=load("length_original_transform","code/TRANSFORM.py");V=load("length_independent_verifier","code/INDEPENDENT_VERIFIER.py")
parent=json.loads(read(q["item_static_report"]))
require(parent["status"]=="PASS_ISOLATED_ITEM_V5_CLIENT_ONLY" and len(parent["client14_after"])==14,"complete original item v5")
before={};after={};full={};facts={}
for rel,e in sorted(parent["client14_after"].items()):
    b=read(e);a=T.transform(b) if rel=="heptatorch/_tensor.py" else b
    before[rel]=put("client-v5/client14/"+rel,b);after[rel]=put("client-v6/client14/"+rel,a)
    if a!=b:
        require(rel=="heptatorch/_tensor.py","only one client")
        facts["frozen_v5"]=V.verify(b,a);require(T.inverse(a)==b,"whole client inverse")
        full[rel]=dict(before=pin(b),after=pin(a),whole_before=b.decode(),whole_after=a.decode())
require(len(full)==1 and all(before[k]["sha256"]==after[k]["sha256"] for k in before if k!="heptatorch/_tensor.py"),"13 other clients unchanged")
main=read(controls["canonical/main-before.py"]);main_after=T.transform(main)
facts["canonical_main"]=V.verify(main,main_after);require(T.inverse(main_after)==main,"canonical full inverse")
controls["canonical/main-after.py"]=put("canonical/main-after.py",main_after)
main_inverse=put("CANONICAL_MAIN_COMPLETE_FORWARD_INVERSE.json",dict(commit=q["canonical_commit"],path="bindings/python/heptatorch/_tensor.py",
 before=pin(main),after=pin(main_after),whole_before=main.decode(),whole_after=main_after.decode()))
negative=[]
new=read(after["heptatorch/_tensor.py"])
for name,bad in [
 ("wrong_exception_type",new.replace(b'raise TypeError("len() of a 0-d tensor")',b'raise RuntimeError("len() of a 0-d tensor")')),
 ("extra_shape_read",new.replace(b'        shape = self.shape\n        if not shape:',b'        shape = self.shape\n        shape = self.shape\n        if not shape:')),
 ("wrong_non_scalar_result",new.replace(b'        return shape[0]\n',b'        return 1\n')),
 ("wrong_text",new.replace(b'len() of a 0-d tensor',b'length of a scalar'))]:
    rejected=False
    try:V.verify(read(before["heptatorch/_tensor.py"]),bad)
    except (AssertionError,ValueError):rejected=True
    require(rejected,"independent negative rejection "+name);negative.append(dict(name=name,rejected=True))
inverse=put("COMPLETE14_CLIENT_FORWARD_INVERSE.json",dict(before=before,after=after,whole_changed=full,
 unchanged=[x for x in before if x not in full],HIA_source_or_binary_changed=False))
sys.path.insert(0,str(out/"code"));LC=load("length_original_test_selector","code/LEN_COMMON.py")
contract=LC.length_contract(read(controls["upstream/torch_tensor.py"]),controls["upstream/torch_tensor.py"]["path"])
class Placeholder:pass
selected,selection=LC.selected_length_class(read(controls["upstream/test_len_protocol.py"]),
 controls["upstream/test_len_protocol.py"]["path"],Placeholder,Placeholder)
report=dict(schema="isolated-length-error-text-r46-v1",status="PASS_ISOLATED_LENGTH_ERROR_TEXT_ONLY",
 parent_item_static=q["item_static_report"],canonical_commit=q["canonical_commit"],controls=controls,
 roots=dict(v5=str(out/"client-v5/client14"),v6=str(out/"client-v6/client14")),
 client14_before=before,client14_after=after,facts=facts,negative_controls=negative,
 complete14_inverse=inverse,canonical_inverse=main_inverse,upstream_contract=contract,original_selection=selection,
 source82_unchanged=True,HIA_changed=False,native_qualification=None,reference_qualification=None,
 actual_source_or_cold_qualification=None,full_Dynamo_qualification=None,all17_closed=False)
rp=put("STATIC_REPORT.json",report)
handoff=put("HANDOFF.json",dict(status=report["status"],report=rp,transform=controls["code/TRANSFORM.py"],
 verifier=controls["code/INDEPENDENT_VERIFIER.py"],original_contract=controls["upstream/torch_tensor.py"],
 original_tests=controls["upstream/test_len_protocol.py"],complete14_inverse=inverse,canonical_inverse=main_inverse,
 worker=controls["code/TEST_LENGTH.py"],native_and_reference_unexecuted=True))
print(json.dumps(dict(status=report["status"],handoff=handoff,report=rp),sort_keys=True),flush=True)
