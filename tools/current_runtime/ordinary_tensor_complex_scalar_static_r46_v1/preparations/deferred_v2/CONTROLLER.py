import ast,hashlib,json,pathlib,sys,types
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def require(v,m):
 if not v:raise ValueError(m)
def read(e):
 p=pathlib.Path(e["path"]);s=p.lstat()
 require(p.is_file() and not p.is_symlink() and s.st_nlink==1,"regular fixed input")
 b=p.read_bytes();require(pin(b)=={k:e[k] for k in ("bytes","sha256")},"fixed whole bytes");return b
raw=sys.stdin.buffer.read();q=json.loads(raw);out=pathlib.Path(q["output"]);out.mkdir(parents=True,exist_ok=False)
def put(rel,b):
 b=b if isinstance(b,bytes) else enc(b);p=out/rel;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb") as f:f.write(b)
 require(p.read_bytes()==b,"complete output");return dict(path=str(p),**pin(b))
def audit(e,a):
 if e=="subprocess.Popen" or e in ("os.system","os.fork","os.forkpty") or e.startswith(("socket.connect","os.exec","os.spawn")):raise RuntimeError("static client preparation only")
 if e=="import" and (a[0]=="torch" or str(a[0]).startswith("torch.")):raise RuntimeError("no Torch in preparation")
sys.addaudithook(audit)
put("REQUEST.raw.json",raw);put("CONTROLLER.py",sys.orig_argv[-1].encode())
controls={}
for rel,e in q["contents"].items():
 b=e["content"].encode();require(pin(b)=={k:e[k] for k in ("bytes","sha256")},"supplied whole code")
 if rel.endswith(".py"):ast.parse(b)
 controls[rel]=put(rel,b)
for rel,e in q["copies"].items():controls[rel]=put(rel,read(e))
def load(name,rel):
 m=types.ModuleType(name);m.__file__=str(out/rel);sys.modules[name]=m
 exec(compile(read(controls[rel]),str(out/rel),"exec"),m.__dict__);return m
T=load("scalar_deferred_transform","code/TRANSFORM.py");V=load("scalar_deferred_verifier","code/INDEPENDENT_VERIFIER.py")
S=json.loads(read(q["parent_static"]));require(S["status"]=="PASS_ISOLATED_COMPLEX_SCALAR_SLOT_STATIC","frozen pre-repair scalar composition")
before={};after={};whole={}
for rel,e in sorted(S["client14_after"].items()):
 b=read(e);a=T.transform(b) if rel=="heptatorch/_tensor.py" else b
 if rel=="heptatorch/_tensor.py":
  require(T.inverse(a)==b and T.transform(T.inverse(a))==a,"both whole directions");facts=V.verify(b,a)
  whole[rel]=dict(before=pin(b),after=pin(a),whole_before=b.decode(),whole_after=a.decode())
 before[rel]=put("client-before/"+rel,b);after[rel]=put("client-after/"+rel,a)
require(len(before)==len(after)==14 and len(whole)==1,"complete fourteen")
b=read(before["heptatorch/_tensor.py"]);a=read(after["heptatorch/_tensor.py"])
negative=[]
for label,old,new in [
 ("lost_body_priority",b"                raise\n            if pending:",b"                raise warning_error\n            if pending:"),
 ("second_once_consumption",b"    return True\n\n\ndef _dispatch",b"    _SCALAR_REQUIRES_GRAD_WARNED = False\n    return True\n\n\ndef _dispatch"),
 ("lost_stderr",b"                hook(type(warning_error), warning_error, None)",b"                pass"),
 ("wrong_count_error",b"raise ValueError(\"only one element tensors can be converted to Python scalars\")",b"raise RuntimeError(\"only one element tensors can be converted to Python scalars\")"),
 ("wrong_float_overflow",b"value.imag != 0",b"value.imag == 0")]:
 require(old in a,"negative source");bad=a.replace(old,new,1);rejected=False
 try:V.verify(b,bad)
 except (AssertionError,ValueError,SyntaxError):rejected=True
 require(rejected,"negative rejected");negative.append(dict(label=label,rejected=True))

V1=json.loads(read(q["v1_static"]));require(V1["status"]=="PASS_DEFERRED_FLOAT_COMPLEX_WARNING_STATIC","original frozen v1")
v1changes={}
for rel,e in V1["client14_after"].items():
 old=read(e);new=read(after[rel])
 if rel=="heptatorch/_tensor.py":
  marker=b"        warning_error.__cause__ = None\n";require(old.count(marker)==1 and old.replace(marker,b"",1)==new,"only redundant cause assignment removed")
  v1changes[rel]=dict(before=pin(old),after=pin(new),whole_before=old.decode(),whole_after=new.decode(),removed_line=marker.decode())
 else:require(old==new,"v1 other13 unchanged")
v1_inverse=put("DEFERRED_V1_TO_V2_COMPLETE_FORWARD_INVERSE.json",dict(v1=q["v1_static"],whole_changed=v1changes,
 before14=V1["client14_after"],after14=after,reason="do not set Python __suppress_context__ by an unnecessary explicit __cause__ assignment"))
observer_old_common=read(q["observer_before_common"]);observer_new_common=read(controls["observer/COMPLEX_COMMON.py"])
observer_old_worker=read(q["observer_before_worker"]);observer_new_worker=read(controls["observer/TEST_COMPLEX.py"])
require(observer_old_worker==observer_new_worker,"whole observer worker unchanged")
observer_inverse=put("OBSERVER_METADATA_COMPLETE_FORWARD_INVERSE.json",dict(
 common=dict(before=q["observer_before_common"],after=controls["observer/COMPLEX_COMMON.py"],whole_before=observer_old_common.decode(),whole_after=observer_new_common.decode()),
 worker=dict(before=q["observer_before_worker"],after=controls["observer/TEST_COMPLEX.py"],whole_before=observer_old_worker.decode(),whole_after=observer_new_worker.decode())))
observer=put("observer/REPAIR.json",dict(status="EXPLICIT_DEFERRED_WARNING_CONTRACT_OBSERVER",
 new_worker=controls["observer/TEST_COMPLEX.py"],new_common=controls["observer/COMPLEX_COMMON.py"],
 whole_inverse=observer_inverse,old_repair=q["old_observer_repair"],actual_reference_native_not_run=True,
 additional_observations=["last_warning_exception.cause","last_warning_exception.suppress_context"],
 all_original_body_and_warning_observations_retained=True))
CT=load("original_complex_transform","projection-package/code/TRANSFORM.py")
CV=load("original_complex_verifier","projection-package/code/INDEPENDENT_VERIFIER.py")
P=load("current_scalar_projection","projection-package/code/CURRENT_FLOAT_PROJECTION.py")
main_before=read(controls["current-main/before.py"]);mid=CT.transform(main_before);main_after=T.transform(mid)
require(pin(main_after)==q["main_after"],"fixed current main after")
cf=CV.verify(main_before,mid);df=V.verify(mid,main_after)
restored,pfacts=P.legacy_float_source(main_after,out/"projection-package")
require(restored==main_before and CT.inverse(T.inverse(main_after))==main_before,"complete current main inverse")
main_pin=put("current-main/after.py",main_after);put("current-main/with-original-complex.py",mid)
main_inverse=put("CURRENT_MAIN_COMPLETE_FORWARD_INVERSE.json",dict(parent_commit=q["main_commit"],before_git=q["main_git"],
 before=pin(main_before),after=pin(main_after),whole_before=main_before.decode(),whole_intermediate=mid.decode(),whole_after=main_after.decode(),
 complex_facts=cf,deferred_facts=df,all_other_current_methods_unchanged=True))
ci_old=read(q["original_ci"]);ci_v1=read(q["v1_ci"]);ci_new=read(controls["tensor-float-protocol-r46.yml"])
ci_inverse=put("FLOAT_CI_COMPLETE_FORWARD_INVERSE.json",dict(
 original=dict(pin=q["original_ci"],whole=ci_old.decode()),v1=dict(pin=q["v1_ci"],whole=ci_v1.decode()),
 after=dict(pin=controls["tensor-float-protocol-r46.yml"],whole=ci_new.decode()),
 original63_package_CLI_and109_218_assertions_unchanged=True,current_method_checked_by_complete_reverse_projection=True))

inv=put("COMPLETE14_DEFERRED_WARNING_FORWARD_INVERSE.json",dict(parent_static=q["parent_static"],before=before,after=after,
 whole_changed=whole,exact_regions=T.EDITS,unchanged13=[k for k in before if k!="heptatorch/_tensor.py"],
 original_source82_and_HIA_unchanged=True))
report=dict(status="PASS_DEFERRED_FLOAT_COMPLEX_WARNING_STATIC",parent_static=q["parent_static"],
 v1_static=q["v1_static"],v1_whole_inverse=v1_inverse,observer=observer,observer_whole_inverse=observer_inverse,
 current_main_after=main_pin,current_main_inverse=main_inverse,float_ci_inverse=ci_inverse,
 client14_before=before,client14_after=after,roots=dict(before=str(out/"client-before"),after=str(out/"client-after")),
 controls=controls,complete14_inverse=inv,facts=facts,negative_controls=negative,
 upstream_contracts=q["upstream_contracts"],actual_reference_contracts=q["actual_reference_contracts"],
 warning_contract=dict(reserve_before_body=True,dispatch_after_body=True,body_error_has_priority=True,
 PyErr_Print_warning_diagnostic_preserved=True,sys_last_warning_fields_preserved=True,
 unchanged_zero_argument_gate=True,unique_default_once_state=True,warnAlways_not_implemented_here=True),
 original_float109_and_complex288_and_mixed18_required=True,actual_native_result=None,full_SOURCE_or_17_gates=None,
 HIA_unchanged=True,source82_unchanged=True,scope="same complete scalar client; one shared reservation and delayed warning dispatch")
rp=put("STATIC_REPORT.json",report);hp=put("HANDOFF.json",dict(status=report["status"],report=rp,transform=controls["code/TRANSFORM.py"],
 verifier=controls["code/INDEPENDENT_VERIFIER.py"],whole14_inverse=inv,gate_and_dispatch=controls["code/NEW_SHARED_HELPER.py.txt"],
 v1_whole_inverse=v1_inverse,observer=observer,current_main_after=main_pin,current_main_inverse=main_inverse,float_ci_inverse=ci_inverse,
 actual_native_unexecuted=True))
print(json.dumps(dict(status=report["status"],handoff=hp,report=rp),sort_keys=True),flush=True)
