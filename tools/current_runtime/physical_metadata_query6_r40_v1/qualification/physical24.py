import os,sys,json,hashlib,stat,pathlib,struct,traceback,re,importlib
if not __debug__: raise RuntimeError("optimized execution rejected")
os.umask(0o077);sys.dont_write_bytecode=True
cfg=json.load(sys.stdin);R=pathlib.Path(cfg["output"]);R.mkdir(exist_ok=False)
def sha(b):return hashlib.sha256(b).hexdigest()
def js(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode("ascii")
def fields(s):return {k:str(v)for k,v in {"device":s.st_dev,"inode":s.st_ino,"mode":stat.S_IMODE(s.st_mode),"nlink":s.st_nlink,"uid":s.st_uid,"gid":s.st_gid,"size":s.st_size,"mtime_ns":s.st_mtime_ns,"ctime_ns":s.st_ctime_ns}.items()}
def read(p):
    p=pathlib.Path(p);fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
    try:
        a=os.fstat(fd)
        if not stat.S_ISREG(a.st_mode)or a.st_nlink!=1:raise AssertionError("ordinary file required "+str(p))
        blocks=[]
        while True:
            b=os.read(fd,1048576)
            if not b:break
            blocks.append(b)
        b=b"".join(blocks);z=os.fstat(fd)
        if fields(a)!=fields(z)or len(b)!=z.st_size:raise AssertionError("changed input")
        return b,{"path":str(p),"bytes":len(b),"sha256":sha(b),"physical":fields(z)}
    finally:os.close(fd)
def write(p,b):
    p=pathlib.Path(p);p.parent.mkdir(parents=True,exist_ok=True)
    fd=os.open(p,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
    try:
        at=0
        while at<len(b):at+=os.write(fd,b[at:])
        os.fsync(fd)
    finally:os.close(fd)
    x,pin=read(p)
    if x!=b:raise AssertionError("writeback")
    return pin
watched={}
def checked(p,pin):
    b,q=read(p)
    if len(b)!=pin["bytes"]or sha(b)!=pin["sha256"]:raise AssertionError("pin mismatch "+str(p))
    watched[str(p)]=(b,q);return b
write(R/"request-input.json",js(cfg))
client=pathlib.Path(cfg["client"])
index=checked(cfg["client_index"]["path"],cfg["client_index"])
if json.loads(index)!=cfg["modules"]:raise AssertionError("index differs")
for name,pin in cfg["modules"].items():write(R/"client"/"heptatorch"/name,checked(client/name,pin))
for name,pin in cfg["products"].items():checked(pin["path"],pin)
runtime=watched[cfg["products"]["runtime"]["path"]][0].decode("ascii")
extracted={};missing=[]
for name in cfg["functions"]:
    start=re.search(r"(?m)^fn "+re.escape(name)+r"\(",runtime)
    if start is None:missing.append(name);continue
    end=runtime.find("\nend\n",start.start())
    if end<0:raise AssertionError("function end missing")
    raw=runtime[start.start():end+5].encode("ascii")
    extracted[name]=write(R/"source"/(name+".hepta"),raw)
write(R/"source-extract.json",js({"runtime":cfg["products"]["runtime"],"functions":extracted,"missing":missing}))
write(R/"plan.json",js(cfg["plan"]))
sys.path.insert(0,str(R/"client"))
import heptatorch as H
from heptatorch._native import NativeSession,NativeError,ProtocolError
def err(e):return {"type":type(e).__name__,"message":str(e),"status":getattr(e,"status",None)}
def rawrow(row):return {"opcode":row.opcode,"value":row.value,"payload_hex":row.payload.hex()}
results=[]
for case in cfg["plan"]:
    case_id=case["id"];D=R/"cases"/case_id
    row={"id":case_id,"dtype":case["dtype"],"reader":case["reader"],"events":[],"source_case":case["source_case"]}
    s=H.TensorSession(cfg["products"]["image"]["path"],expected_sha256=cfg["products"]["image"]["sha256"],trace_directory=D/"native",timeout=10)
    held=[];known={}
    def keep(x):
        if isinstance(x,H.Tensor):held.append(x);known[x._handle]=x
        return x
    def emit(name,fn):
        try:v=fn();row["events"].append({"action":name,"status":"RETURNED","value":v});return v
        except Exception as e:row["events"].append({"action":name,"status":"RAISED","error":err(e)});return None
    def gradients(target):
        g=keep(target.grad)
        if g is None:return None
        return {"handle":g._handle,"values":g.tolist(),"shape":list(g.shape),"strides":list(g.stride()),"version":g._version,"requires_grad":g.requires_grad}
    try:
        dtype=getattr(H,case["dtype"]);spec=case["source_case"]
        base=keep(s.tensor(spec["base_values"],dtype=dtype,requires_grad=True))
        target=keep(base.transpose(0,1));left=keep(s.zeros(spec["target_shape"],dtype=dtype,requires_grad=True))
        target.retain_grad()
        old=keep(H.add(left,target,alpha=spec["alpha"]))
        seed=keep(s.ones(spec["target_shape"],dtype=dtype))
        with H.no_grad():filled=target.fill_(spec["fill_value"])
        assert filled is target
        row["mutation_same_object"]=True
        reader=case["reader"]
        def selected():
            if reader=="none":return None
            if reader=="version":return target._version
            if reader=="requires_grad":return target.requires_grad
            if reader=="retains_grad":return target.retains_grad
            if reader=="grad":
                g=keep(target.grad)
                return None if g is None else {"handle":g._handle}
            if reader=="metadata":
                m=target.metadata()
                return {"shape":list(m.shape),"strides":list(m.strides),"requires_grad":m.requires_grad,"is_leaf":m.is_leaf}
            if reader=="is_leaf":return target.is_leaf
            if reader=="opcode13":return rawrow(s.native.command(13,target._handle))
            if reader=="query0":return rawrow(s.native.command(96,target._handle,0))
            if reader=="query2":return rawrow(s.native.command(96,target._handle,2))
            if reader=="query4":return rawrow(s.native.command(96,target._handle,4))
            if reader=="snapshot":
                return {"version":target._version,"requires_grad":target.requires_grad,
                        "retains_grad":target.retains_grad,"grad":gradients(target)}
            raise AssertionError("unplanned reader")
        emit("selected_read",selected)
        for i in (1,2):
            emit("backward_"+str(i),lambda:old.backward(seed,retain_graph=True))
            emit("target_gradient_"+str(i),lambda:gradients(target))
        emit("target_retains_grad_final",lambda:target.retains_grad)
        row["audit_before_release"]=s.audit()
        held.extend(list(s._tensors.values()))
        for x in held:known[x._handle]=x
        for handle,x in sorted(known.items(),reverse=True):
            if not x._released:x.release()
        row["audit_after_release"]=s.audit()
        revoked=[]
        for handle in sorted(known):
            try:s.native.command(96,handle,4)
            except NativeError as e:
                revoked.append({"handle":handle,"status":e.status})
                if e.status!=1:raise AssertionError("released public handle remained live")
            else:raise AssertionError("released public handle remained live")
        row["released_handles_revoked"]=revoked;row["status"]="CAPTURED"
    except Exception as e:
        row["status"]="RAISED";row["error"]=err(e);row["traceback"]=traceback.format_exc()
    finally:
        try:s.close();row["session_closed"]=True
        except Exception as e:row["close_error"]=err(e);row["status"]="RAISED"
    request_bytes,request_pin=read(D/"native"/"requests.frames.bin")
    response_bytes,response_pin=read(D/"native"/"responses.frames.bin")
    transport_bytes,transport_pin=read(D/"native"/"transport.json")
    transport=json.loads(transport_bytes)
    row["transport"]=transport
    row["wire_pins"]={"requests":request_pin,"responses":response_pin,"transport":transport_pin}
    replay=NativeSession(cfg["products"]["image"]["path"],expected_sha256=cfg["products"]["image"]["sha256"],trace_directory=D/"replay",timeout=10)
    cursor=0;frames=0
    try:
        while cursor<len(request_bytes):
            if request_bytes[cursor:cursor+8]!=b"HTOWNR01":raise AssertionError("saved request framing")
            length=struct.unpack_from("<Q",request_bytes,cursor+8)[0]
            packet=request_bytes[cursor+16:cursor+16+length]
            if len(packet)!=length:raise AssertionError("saved request short")
            try:replay.exchange(packet)
            except NativeError:pass
            cursor+=16+length;frames+=1
    finally:replay.close()
    rq,rqp=read(D/"replay"/"requests.frames.bin");rs,rsp=read(D/"replay"/"responses.frames.bin")
    rt,rtp=read(D/"replay"/"transport.json")
    row["replay"]={"frames":frames,"requests_equal":rq==request_bytes,"responses_equal":rs==response_bytes,"request":rqp,"response":rsp,"transport":json.loads(rt),"transport_pin":rtp}
    if rq!=request_bytes or rs!=response_bytes:row["status"]="REPLAY_DIFFERED"
    write(D/"result.json",js(row));results.append(row)
observed=[]
for row in results:
    reads=[e for e in row["events"]if e["action"]=="selected_read"]
    grads=[e for e in row["events"]if e["action"].startswith("target_gradient_")]
    observed.append({"id":row["id"],"dtype":row["dtype"],"reader":row["reader"],"status":row["status"],"read":reads,"gradients":grads,"lifetime":row.get("audit_before_release")==True and row.get("audit_after_release")==True and all(v["status"]==1 for v in row.get("released_handles_revoked",[])),"wire_replay":row.get("replay",{}).get("responses_equal")})
for p,(raw,pin)in watched.items():
    b,q=read(p)
    if b!=raw or q!=pin:raise AssertionError("input changed "+p)
outputs={"cases":write(R/"case-results.json",js(results)),"summary":write(R/"summary.json",js(observed))}
tree_pins={}
for p in sorted(R.rglob("*")):
    if p.is_file():tree_pins[str(p)]=read(p)[1]
for p,pin in tree_pins.items():
    if read(p)[1]!=pin:raise AssertionError("output changed "+p)
report={"schema":"heptatorch.f32-physical-metadata-isolation.r40.v1","status":"CAPTURED_NATIVE_ISOLATION","case_count":len(results),"captured":sum(r["status"]=="CAPTURED" for r in results),"all_lifetime":all(x["lifetime"] for x in observed),"all_wire_replay":all(x["wire_replay"] for x in observed),"native_sessions":2*len(results),"torch_runs":0,"products":cfg["products"],"client_modules":cfg["modules"],"source_extract":extracted,"input_states":{p:q for p,(_,q)in watched.items()},"all_input_bytes_and_nine_fields_unchanged":True,"outputs":outputs,"terminal_outputs":tree_pins,"full_pytorch_rewrite_complete":False}
pin=write(R/"report.json",js(report))
print(json.dumps({"report":pin,"cases":len(results),"captured":report["captured"],"all_lifetime":report["all_lifetime"],"all_wire_replay":report["all_wire_replay"]},sort_keys=True))
if report["captured"]!=len(results)or not report["all_lifetime"]or not report["all_wire_replay"]:raise SystemExit(2)
