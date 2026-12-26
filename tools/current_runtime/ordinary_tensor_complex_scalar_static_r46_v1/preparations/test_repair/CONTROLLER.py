import ast,hashlib,json,pathlib,sys
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def require(x,m):
    if not x:raise ValueError(m)
def read(e):
    p=pathlib.Path(e["path"]);s=p.lstat()
    require(p.is_file() and not p.is_symlink() and s.st_nlink==1,"regular pinned input")
    b=p.read_bytes();require(pin(b)=={k:e[k] for k in ("bytes","sha256")},"exact original input");return b
raw=sys.stdin.buffer.read();q=json.loads(raw);o=pathlib.Path(q["output"]);o.mkdir(parents=True,exist_ok=False)
def put(rel,x):
    b=x if isinstance(x,bytes) else enc(x);p=o/rel;p.parent.mkdir(parents=True,exist_ok=True)
    with p.open("xb") as f:f.write(b)
    require(p.read_bytes()==b,"readback");return dict(path=str(p),**pin(b))
def audit(event,args):
    if event=="subprocess.Popen" or event in ("os.system","os.fork","os.forkpty") or event.startswith(("socket.connect","os.exec","os.spawn")):raise RuntimeError("static test repair only")
    if event=="import" and (args[0]=="torch" or str(args[0]).startswith("torch.")):raise RuntimeError("no Torch")
sys.addaudithook(audit)
put("REQUEST.raw.json",raw);put("CONTROLLER.py",sys.orig_argv[-1].encode())
oldw=read(q["old_worker"]);oldc=read(q["old_common"]);nw=q["worker"]["content"].encode();nc=q["common"]["content"].encode()
require(pin(nw)=={k:q["worker"][k] for k in ("bytes","sha256")} and pin(nc)=={k:q["common"][k] for k in ("bytes","sha256")},"exact additions")
t=oldw
for a,b in q["worker_edits"]:
    require(t.count(a.encode())==1,"one before edit");t=t.replace(a.encode(),b.encode(),1)
require(t==nw,"whole worker forward")
for a,b in reversed(q["worker_edits"]):
    require(t.count(b.encode())==1,"one after edit");t=t.replace(b.encode(),a.encode(),1)
require(t==oldw and nc==oldc+q["common_append"].encode(),"whole reverse and exact append")
ast.parse(nw);ast.parse(nc)
w=put("TEST_COMPLEX.py",nw);c=put("COMPLEX_COMMON.py",nc)
support={name:put(name,read(e)) for name,e in q["support"].items()}
root_compare=read(q["root_compare"]);require(q["suffix"].encode() in root_compare and b"exact original warning exception origin" in root_compare,"original accepted warning origin rule")
put("ORIGINAL_FLOAT_COMPARE.py",root_compare)
failure=read(q["failure_report"]);F=json.loads(failure)
require(F["failed_contracts"]==1 and F["original_mixed_failed"] is False and F["original_mixed"]["counts"]==dict(assertEqual=7,assertRaises=11),"preserve actual first failure")
put("ORIGINAL_REFERENCE_FAILURE.json",failure)
whole=put("COMPLETE_WORKER_AND_COMMON_FORWARD_INVERSE.json",dict(
 worker=dict(before=pin(oldw),after=pin(nw),whole_before=oldw.decode(),whole_after=nw.decode(),exact_edits=q["worker_edits"]),
 common=dict(before=pin(oldc),after=pin(nc),whole_before=oldc.decode(),whole_after=nc.decode(),exact_append=q["common_append"])))
rp=put("REPAIR.json",dict(status="EXACT_REFERENCE_WARNING_ORIGIN_ADAPTATION",
 old_worker=q["old_worker"],new_worker=w,old_common=q["old_common"],new_common=c,whole_inverse=whole,
 original_failure_report=q["failure_report"],original_failure_job=q["failure_job"],original_float_compare=q["root_compare"],
 rule="reference UserWarning only; require entire fixed body plus single exact C++ source suffix; remove only that suffix",
 suffix=q["suffix"],raw_warnings_and_raw_errors_preserved=True,product_unchanged=True,original_assertions_unchanged=True))
refq=q["old_reference_Q"];oldraw=read(q["old_reference_stdin"])
require(json.loads(oldraw)==refq,"exact original request values")
newq=json.loads(oldraw);newq["output"]=q["new_reference_output"]
newq["inputs"]["worker"]=w;newq["inputs"]["complex_common"]=c;newq["execution_repair"]=rp
for key,rel in (("item_common","ITEM_COMMON.py"),("integral_common","INT_COMMON.py"),("owner_client","owner/owner_client.py"),("owner_observer","owner/owner_observer.py")):newq["inputs"][key]=support[rel]
# The original shared support modules and Owner code are exact copied originals.
newraw=enc(newq);qp=put("REFERENCE_REQUEST.json",newraw)
L=q["old_reference_launch_without_stdin"];oldL=dict(L,stdin=oldraw.decode());L["args"]=["-I","-S","-B",w["path"]];L["stdin"]=newraw.decode();L["idempotency_key"]=q["new_key"]
lp=put("PREPARED_REFERENCE_LAUNCH.json",L)
put("COMPLETE_REQUEST_LAUNCH_FORWARD_INVERSE.json",dict(request=dict(whole_before=oldraw.decode(),whole_after=newraw.decode()),
 launch=dict(whole_before=oldL,whole_after=L),exact_worker_common_and_unchanged_support_relocation_output_repair_key=True))
hp=put("HANDOFF.json",dict(status="PREPARED_EXACT_COMPLEX_WARNING_REFERENCE_ADAPTATION",repair=rp,request=qp,launch=lp,
 whole_control_inverse=whole,product_changed=False,native_or_reference_executed=False))
print(json.dumps(dict(status="PREPARED_EXACT_COMPLEX_WARNING_REFERENCE_ADAPTATION",handoff=hp,repair=rp,launch=lp),sort_keys=True))
