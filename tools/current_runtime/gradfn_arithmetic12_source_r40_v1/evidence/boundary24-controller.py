"""Observe native grad_fn boundary behavior without a reference backend."""
import hashlib,importlib,json,os,stat,sys,types,traceback
from pathlib import Path
inp=json.load(sys.stdin);O=Path(inp["output"]);os.umask(0o077);O.mkdir(mode=0o700,exist_ok=False)
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
watch={}
def need(v,m):
    if not v:raise AssertionError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def js(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(path,pin):
    p=Path(path);s=p.lstat();before={k:str(getattr(s,k))for k in FIELDS}
    need(p.is_absolute()and stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not any(q.is_symlink()for q in(p,*p.parents)),"regular direct input")
    b=p.read_bytes();need(before=={k:str(getattr(p.lstat(),k))for k in FIELDS},"stable full input")
    need(len(b)==pin["bytes"]and sha(b)==pin["sha256"],"whole input pin")
    row={"path":str(p),"bytes":len(b),"sha256":sha(b),"physical":before}
    need(str(p)not in watch or watch[str(p)]==row,"nine fields unchanged");watch[str(p)]=row
    return b
def put(name,b):
    p=O/name;p.parent.mkdir(parents=True,exist_ok=True)
    with p.open("xb")as f:need(f.write(b)==len(b),"full write");f.flush();os.fsync(f.fileno())
    p.chmod(0o600);return{"path":str(p),"bytes":len(b),"sha256":sha(b)}
def err(e):return{"type":type(e).__name__,"message":str(e),"status":getattr(e,"status",None)}
def observation(fn):
    try:return{"status":"RETURNED","value":fn()}
    except Exception as e:return{"status":"RAISED","error":err(e)}
try:
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"isolated diagnostic")
    put("controller.py",inp["source"].encode());put("input.json",js(inp))
    for pin in inp["products"].values():read(pin["path"],pin)
    for name,pin in inp["modules"].items():read(Path(inp["bindings"])/name,pin)
    tx=inp["transport"];traw=tx["text"].encode();need(len(traw)==tx["bytes"]and sha(traw)==tx["sha256"],"exact protocol checker")
    tp=put("transport.py",traw);read(tp["path"],tp)
    tr=types.ModuleType("boundary_transport");tr.__file__=tp["path"];exec(compile(traw,tp["path"],"exec"),tr.__dict__)
    put("inputs-before.json",js(watch))
    sys.path.insert(0,str(Path(inp["bindings"]).parent));api=importlib.import_module("heptatorch")
    need(Path(api.__file__).resolve()==Path(inp["bindings"])/"__init__.py"and "torch"not in sys.modules,"pinned native frontend only")
    class TrackingSession(api.TensorSession):
        def __init__(self,*a,**k):self.held={};super().__init__(*a,**k)
        def _wrap(self,row,*,rankn=False):
            tensor=super()._wrap(row,rankn=rankn)
            self.held.setdefault(tensor._handle,tensor);return tensor
    allrows={};metrics=[];lifetime=True
    for mode in("native","replay"):
        if mode=="replay":tr.make_replay(api,O/"native")
        rows=[]
        for case in inp["plan"]:
            trace=O/mode/"traces"/case["id"];held=[];target=None
            record={"case_id":case["id"],"dtype":case["dtype"],"operation":case["operation"]}
            image=inp["products"]["image"]
            with TrackingSession(image["path"],expected_sha256=image["sha256"],trace_directory=trace)as s:
                try:
                    values=[[True,False],[False,True]]if case["dtype"]=="bool"else [[1,2],[3,4]]
                    if case["dtype"].startswith("complex"):values=[[1+2j,2-1j],[3+0j,4+1j]]
                    base=s.tensor(values,dtype=getattr(api,case["dtype"]),requires_grad=case["requires_grad"])
                    op=case["operation"]
                    if op=="leaf":target=base
                    elif op=="transpose":target=base.transpose(0,1)
                    elif op=="clone":target=base.clone()
                    elif op=="add":target=base+base
                    elif op=="mul":target=base*base
                    elif op=="sum":target=base.sum()
                    elif op=="neg":target=base.neg()
                    elif op=="relu":target=base.relu()
                    elif op=="sigmoid":target=base.sigmoid()
                    else:raise AssertionError("unknown plan operation")
                    def get():
                        node=target.grad_fn;held.append(node)
                        return None if node is None else{"type":type(node).__name__,"name":node.name()}
                    record["first"]=observation(get);record["second"]=observation(get)
                    record["repeated_identity"]=len(held)==2 and held[0]is held[1]
                except Exception as e:record["setup_error"]=err(e)
                record["audit_before"]=observation(s.audit)
                old=[]
                for tensor in reversed(list(s.held.values())):
                    h=tensor._handle
                    try:
                        tensor.release();old.append(h)
                    except Exception as e:
                        lifetime=False;record.setdefault("release_errors",[]).append(err(e))
                revoked=[]
                for h in old:
                    try:s.native.command(96,h,5);revoked.append(False);lifetime=False
                    except api.NativeError as e:
                        revoked.append(e.status==1);lifetime=lifetime and e.status==1
                record["all_released_handles_revoked"]=all(revoked)and len(old)==len(s.held)
                record["audit_after"]=observation(s.audit)
                for key in("audit_before","audit_after"):
                    lifetime=lifetime and record[key]=={"status":"RETURNED","value":True}
                record["held_nodes_after_release"]=[None if n is None else{"type":type(n).__name__,"name":n.name()}for n in held]
            record["held_nodes_after_session_close"]=[None if n is None else{"type":type(n).__name__,"name":n.name()}for n in held]
            if target is not None:record["closed_tensor_getter"]=observation(lambda:target.grad_fn)
            rows.append(record)
            if mode=="native":metrics.append({"case_id":case["id"],**tr.protocol(trace)})
        allrows[mode]=rows;put(mode+"/case-results.json",js(rows))
    need(js(allrows["native"])==js(allrows["replay"]),"complete saved-wire replay observations equal")
    for path,pin in list(watch.items()):read(path,pin)
    put("inputs-after.json",js(watch));put("protocol.json",js(metrics))
    rows=allrows["native"]
    summary={"schema":"heptatorch.gradfn.native-boundaries.r40.v1","status":"COMPLETE_NATIVE_DIAGNOSTIC","cases":len(rows),"life_pass":lifetime,
        "returned":sum(r.get("first",{}).get("status")=="RETURNED"for r in rows),"refused":sum(r.get("first",{}).get("status")=="RAISED"for r in rows),
        "setup_errors":sum("setup_error"in r for r in rows),"native_frames":sum(m["frames"]for m in metrics),"native_commands":sum(m["commands"]for m in metrics),
        "native_executed":True,"Torch_executed":False,"all_inputs_bytes_and_nine_fields_unchanged":True,"complete_saved_wire_replay_equal":True,
        "rows":put("observations.json",js(rows)),"products":inp["products"],"production_oracle_qualified":False,"full_pytorch_rewrite_complete":False}
    receipt=put("report.json",js(summary));print(json.dumps({"report":receipt,**{k:summary[k]for k in("status","cases","life_pass","returned","refused","setup_errors","native_frames","native_commands")}},sort_keys=True),flush=True)
except BaseException:
    put("failure.json",js({"status":"FAIL","traceback":traceback.format_exc()}));raise
