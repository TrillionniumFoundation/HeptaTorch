import os, sys, json, hashlib, stat, pathlib, struct, weakref, threading, gc, time, traceback, subprocess
if not __debug__:
    raise RuntimeError("optimized execution is not admitted")
os.umask(0o077)
sys.dont_write_bytecode = True
cfg = json.load(sys.stdin)
R = pathlib.Path(cfg["output"])
R.mkdir(parents=False, exist_ok=False)
def canonical(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("ascii")
def sha(raw):
    return hashlib.sha256(raw).hexdigest()
def fields(st):
    return {k: str(v) for k,v in {
        "device":st.st_dev,"inode":st.st_ino,"mode":stat.S_IMODE(st.st_mode),
        "nlink":st.st_nlink,"uid":st.st_uid,"gid":st.st_gid,
        "size":st.st_size,"mtime_ns":st.st_mtime_ns,"ctime_ns":st.st_ctime_ns}.items()}
def read(path):
    path=pathlib.Path(path)
    fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW)
    try:
        a=os.fstat(fd)
        if not stat.S_ISREG(a.st_mode) or a.st_nlink!=1:
            raise AssertionError("expected ordinary single-link file: "+str(path))
        pieces=[]
        while True:
            b=os.read(fd,1024*1024)
            if not b: break
            pieces.append(b)
        raw=b"".join(pieces)
        b=os.fstat(fd)
        if fields(a)!=fields(b) or len(raw)!=a.st_size:
            raise AssertionError("input changed during read: "+str(path))
        return raw,{"path":str(path),"bytes":len(raw),"sha256":sha(raw),"physical":fields(b)}
    finally: os.close(fd)
def write(path,raw):
    path=pathlib.Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
    try:
        pos=0
        while pos<len(raw): pos+=os.write(fd,raw[pos:])
        os.fsync(fd)
    finally: os.close(fd)
    got,pin=read(path)
    if got!=raw: raise AssertionError("written bytes differ")
    return pin
write(R/"request-input.json",canonical(cfg))
source_watched={}
parent_raw,parent_pin=read(cfg["driver_parent"]["path"])
if len(parent_raw)!=cfg["driver_parent"]["bytes"] or sha(parent_raw)!=cfg["driver_parent"]["sha256"]:
    raise AssertionError("exact original decoder driver request")
source_watched[parent_pin["path"]]=(parent_raw,parent_pin)
parent_source=json.loads(parent_raw)["args"][4]
rebuilt=parent_source
for patch in cfg["driver_changes"]:
    if rebuilt.count(patch["old"])!=1: raise AssertionError("unique original-driver literal")
    rebuilt=rebuilt.replace(patch["old"],patch["new"],1)
if rebuilt!=cfg["source"]: raise AssertionError("complete new driver reconstruction")
restored=rebuilt
for patch in reversed(cfg["driver_changes"]):
    if restored.count(patch["new"])!=1: raise AssertionError("unique driver reverse literal")
    restored=restored.replace(patch["new"],patch["old"],1)
if restored!=parent_source: raise AssertionError("complete original driver inverse")
write(R/"controller.py",cfg["source"].encode("utf-8"))
write(R/"driver-changes.json",canonical(cfg["driver_changes"]))
input_path=pathlib.Path(cfg["frontend"])/"CLIENT_INPUTS.json"
raw,pin=read(input_path)
if len(raw)!=cfg["index_pin"]["bytes"] or sha(raw)!=cfg["index_pin"]["sha256"]:
    raise AssertionError("input index pin differs")
if json.loads(raw)!=cfg["modules"]: raise AssertionError("module index differs")
source_watched[str(input_path)]=(raw,pin)
copy_pins={}
for name,expected in cfg["modules"].items():
    path=pathlib.Path(cfg["frontend"])/"client"/"heptatorch"/name
    raw,pin=read(path)
    if len(raw)!=expected["bytes"] or sha(raw)!=expected["sha256"]:
        raise AssertionError("module pin differs: "+name)
    source_watched[str(path)]=(raw,pin)
    copy_pins[name]=write(R/"client"/"heptatorch"/name,raw)
baseline=pathlib.Path(cfg["previous_frontend"])
for name,expected in cfg["previous_modules"].items():
    path=baseline/name
    raw,pin=read(path)
    if len(raw)!=expected["bytes"] or sha(raw)!=expected["sha256"]:
        raise AssertionError("baseline module pin differs: "+name)
    source_watched[str(path)]=(raw,pin)
    candidate,_=read(R/"client"/"heptatorch"/name)
    if name=="_tensor.py":
        old=cfg["frontend_patch"]["old"].encode("utf-8");new=cfg["frontend_patch"]["new"].encode("utf-8")
        if raw.count(old)!=1 or candidate.count(new)!=1 or raw.replace(old,new,1)!=candidate or candidate.replace(new,old,1)!=raw:
            raise AssertionError("Node type source full inverse failed")
        inverse_pin=write(R/"node-source-inverse.json",canonical({"before":pin,"after":copy_pins[name],"old":old.decode(),"new":new.decode(),"forward_full_bytes_equal":True,"reverse_full_bytes_equal":True,"other_twelve_pins_identical":True}))
    elif raw!=candidate:
        raise AssertionError("unrelated frontend module differs: "+name)
changed_modules=[n for n in cfg["modules"] if cfg["modules"][n]!=cfg["previous_modules"][n]]
if changed_modules!=["_tensor.py"]: raise AssertionError("unexpected source difference")
abi_raw=cfg["abi_text"].encode("ascii")
if len(abi_raw)!=cfg["abi_pin"]["bytes"] or sha(abi_raw)!=cfg["abi_pin"]["sha256"]:
    raise AssertionError("ABI pin differs")
write(R/"ABI.json",abi_raw)
write(R/"CLIENT_INPUTS.json",canonical(cfg["modules"]))
blocked_processes=[]
def deny_spawn(*args,**kwargs):
    blocked_processes.append({"args":repr(args),"kwargs":repr(kwargs)})
    raise AssertionError("no subprocess/native execution is admitted in this decoder test")
subprocess.Popen=deny_spawn
sys.path.insert(0,str(R/"client"))
import heptatorch
import heptatorch._tensor as T
import heptatorch._native as N
import heptatorch._grad_mode as G
if G.is_grad_enabled() is not True: raise AssertionError("initial mode")
U=(1<<64)-1
HANDLE=(1<<32)|(1<<24)|3
DEFAULT_WORDS=(1,7,11,11,10,10)
def node_payload(words=DEFAULT_WORDS): return struct.pack("<6Q",*words)
def body(value=1,payload=None,opcode=96,error=0,declared=None,count=1,top_status=0):
    if payload is None: payload=node_payload()
    if declared is None: declared=len(payload)
    head=struct.pack("<8s3Q",b"HTORSP03",3,count,top_status)
    return head+struct.pack("<4Q",opcode,error,value,declared)+payload
def refusal(status):
    return struct.pack("<8s3Q",b"HTORSP03",3,0,status)
def envelope(raw,magic=b"HTOWNS01",length=None):
    return magic+struct.pack("<Q",len(raw) if length is None else length)+raw
class Wire(N.NativeSession):
    def __init__(self,responses):
        self._lock=threading.RLock();self._closed=False;self._timeout=1.0
        self._attempted=0;self._completed=0
        self.responses=list(responses);self.pending=b""
        self.frames=[];self.events=[];self.aborts=0;self.mode=True;self.owner=None
    def _write(self,request,deadline):
        if self.pending: raise AssertionError("response bytes left pending")
        if request[:8]!=b"HTOWNR01": raise AssertionError("owner request magic")
        length=struct.unpack("<Q",request[8:16])[0]
        packet=request[16:]
        if length!=len(packet): raise AssertionError("owner request length")
        magic,count,total,versioned=struct.unpack("<8s3Q",packet[:32])
        if count!=1 or total!=len(packet): raise AssertionError("request shape")
        words=struct.unpack("<8Q",packet[32:96])
        locked=bool(self.owner is None or self.owner._gate._is_owned())
        if not locked: raise AssertionError("session gate not held")
        frame={"request_hex":request.hex(),"magic":magic.decode("ascii"),"words":list(words),"session_gate_held":locked,"mode_before":self.mode}
        self.frames.append(frame)
        if words[0]==60130:
            if words[1] not in (0,1) or any(words[2:]) or magic!=b"HTORCH03":
                raise AssertionError("unexpected gradient mode command")
            self.mode=bool(words[1])
            raw=body(value=words[1],payload=b"",opcode=60130)
            answer=envelope(raw)
        elif words[0]==96:
            if words!=(96,HANDLE,5,0,0,0,0,0) or magic!=b"HTINSP01" or versioned!=1:
                raise AssertionError("query5 wire differs from fixed ABI")
            if not self.responses: raise AssertionError("no planned response")
            planned=self.responses.pop(0)
            answer=planned if isinstance(planned,bytes) else planned["envelope"]
        else:
            raise AssertionError("unexpected opcode in query-only stub")
        frame["response_hex"]=answer.hex()
        self.pending=answer
    def _read(self,count,deadline):
        if len(self.pending)<count:
            raise N.ProtocolError("stub response ended before requested extent")
        result=self.pending[:count];self.pending=self.pending[count:]
        return result
    def _event(self,event): self.events.append(event)
    def _abort(self): self.aborts+=1;self._closed=True
    def close(self): self._closed=True
def session(responses):
    s=T.TensorSession.__new__(T.TensorSession)
    s.native=Wire(responses);s._gate=threading.RLock()
    s._tensors=weakref.WeakValueDictionary();s._grad_nodes=weakref.WeakValueDictionary()
    s._requires_partial_backward=False;s.native.owner=s
    x=T.Tensor(s,HANDLE,_key=T._TOKEN);s._tensors[HANDLE]=x
    return s,x
def identity(x):
    if x is None: return None
    return {"type":type(x).__name__,"name":x.name(),"identity":list(x._identity),"description":list(x._description)}
def error_info(e):
    return {"type":type(e).__name__,"message":str(e),"status":getattr(e,"status",None),"suppress_context":e.__suppress_context__}
valid_specs=[
    ("transpose_f32",1,(1,7,11,11,10,10),"TransposeBackward0"),
    ("transpose_f64",1,(1,7,11,11,44,112),"TransposeBackward0"),
    ("permute_f32",2,(1,7,11,11,48,48),"PermuteBackward0"),
    ("permute_f64",2,(1,7,11,11,44,113),"PermuteBackward0"),
    ("as_strided_f32",3,(1,7,11,11,44,44),"AsStridedBackward0"),
    ("as_strided_f64",3,(1,7,11,11,44,111),"AsStridedBackward0"),
    ("rebased_as_strided",3,(1,7,11,12,44,144),"AsStridedBackward0"),
    ("clone",4,(1,7,11,11,17,17),"CloneBackward0"),
    ("u64_identity_ceiling",1,(1,U,U,U,10,10),"TransposeBackward0"),
]
decoder_bad=[
    ("none_with_payload",0,b"\0"),
    ("unknown_enum_11",11,node_payload()),
    ("unknown_enum_u64",U,node_payload()),
    ("node_empty_payload",1,b""),
    ("node_short_payload",1,node_payload()[:-1]),
    ("node_long_payload",1,node_payload()+b"\0"),
    ("wrong_abi_zero",1,node_payload((0,7,11,11,10,10))),
    ("wrong_abi_two",1,node_payload((2,7,11,11,10,10))),
    ("zero_node",1,node_payload((1,0,11,11,10,10))),
    ("zero_birth",1,node_payload((1,7,0,11,10,10))),
    ("epoch_below_birth",1,node_payload((1,7,11,10,10,10))),
    ("zero_kind",1,node_payload((1,7,11,11,0,10))),
    ("zero_provenance",1,node_payload((1,7,11,11,10,0))),
]
wire_bad=[
    ("owner_bad_magic",envelope(body(),magic=b"BADOWN01")),
    ("owner_short_length",envelope(body(),length=31)),
    ("owner_oversized_length",envelope(body(),length=N.MAX_BODY_BYTES+1)),
    ("application_bad_magic",envelope(b"BADRSP03"+body()[8:])),
    ("application_bad_version",envelope(struct.pack("<8s3Q",b"HTORSP03",4,1,0)+body()[32:])),
    ("record_nonzero_error",envelope(body(error=7))),
    ("record_overlong_payload",envelope(body(declared=49))),
    ("record_trailing_bytes",envelope(body()+b"x")),
    ("record_wrong_opcode",envelope(body(opcode=97))),
    ("zero_response_records",envelope(struct.pack("<8s3Q",b"HTORSP03",3,0,0))),
    ("response_count_exceeds_extent",envelope(struct.pack("<8s3Q",b"HTORSP03",3,4,0)+body()[32:])),
    ("atomic_refusal_with_record",envelope(body(top_status=7))),
    ("atomic_refusal_trailing_byte",envelope(refusal(7)+b"x")),
    ("truncated_owner_payload",envelope(body()[:-1],length=len(body()))),
]
plan={"schema":"heptatorch.gradfn-query5-decoder-test-plan.r40.v1","scope":"real Python encoder/parser/request/exchange and Node decoder; in-memory transport only; no native or Torch",
      "valid":[{"id":a,"enum":b,"words":list(c),"name":d} for a,b,c,d in valid_specs],
      "invalid_decoder":[{"id":a,"enum":b,"payload_hex":c.hex(),"expected":"ProtocolError"} for a,b,c in decoder_bad],
      "invalid_wire":[{"id":a,"response_hex":b.hex(),"expected":"ProtocolError and abort"} for a,b in wire_bad],
      "extra_controls":["none_both_modes","native_status_64115_both_modes","native_status_7_both_modes","cache_repeated","cache_epoch","cache_birth","cache_sessions","cache_description_enum","cache_description_kind","cache_description_provenance","cache_weak_gc","read_only_fields","constructor_key","released_tensor","closed_session","held_snapshot_close","concurrent_same_session","opaque_nonzero_snapshot","encoder_singleton","encoder_reserved","thread_mode_restoration"]}
dtype_plan=[("float32",4,"f"),("float64",8,"d"),("int64",8,"q"),("bool",1,"?"),("complex64",8,"ff"),("complex128",16,"dd")]
plan["dtype_checks"]=[{"name":name,"str":"torch."+name,"repr":"heptatorch."+name,"itemsize":size,"format":fmt} for name,size,fmt in dtype_plan]
frozen_plan_raw,frozen_plan_pin=read(cfg["frozen_plan"]["path"])
if len(frozen_plan_raw)!=cfg["frozen_plan"]["bytes"] or sha(frozen_plan_raw)!=cfg["frozen_plan"]["sha256"]:
    raise AssertionError("complete historical decoder plan pin")
source_watched[frozen_plan_pin["path"]]=(frozen_plan_raw,frozen_plan_pin)
old_plan=json.loads(frozen_plan_raw)
renamed=[x for x in old_plan["invalid_decoder"] if x["id"]=="unknown_enum_5"]
if len(renamed)!=1 or renamed[0]["enum"]!=5: raise AssertionError("exact unknown-enum control")
renamed[0]["id"]="unknown_enum_11";renamed[0]["enum"]=11
if plan!=old_plan: raise AssertionError("original plan changed beyond enumerated range extension")
arithmetic_specs=[("add",5,1,"AddBackward0"),("mul",6,3,"MulBackward0"),("sum",7,7,"SumBackward0"),("neg",8,6,"NegBackward0"),("relu",9,5,"ReluBackward0"),("sigmoid",10,14,"SigmoidBackward0")]
plan["schema"]="heptatorch.gradfn-node12-decoder-test-plan.r40.v1"
plan["historical_plan"]=cfg["frozen_plan"]
plan["historical_control_update"]={"id_before":"unknown_enum_5","enum_before":5,"id_after":"unknown_enum_11","enum_after":11,"reason":"six newly supported public name enums occupy values 5 through 10"}
plan["arithmetic_extensions"]=[{"id":key,"enum":value,"opaque_kind":kind,"name":name,"controls":["enabled_identity","disabled_identity","description_conflict","generation_change","weak_snapshot"]} for key,value,kind,name in arithmetic_specs]
write(R/"plan.json",canonical(plan))
results=[];transcripts=[]
def record(case_id,fn):
    try:
        value=fn()
        results.append({"id":case_id,"passed":True,"observed":value})
    except BaseException as e:
        results.append({"id":case_id,"passed":False,"error":error_info(e),"traceback":traceback.format_exc()})
def track(case_id,s):
    transcripts.append({"id":case_id,"frames":s.native.frames,"events":s.native.events,"attempted":s.native._attempted,"completed":s.native._completed,"closed":s.native.closed,"aborts":s.native.aborts,"remaining_planned":len(s.native.responses),"pending_bytes":len(s.native.pending)})
def must_raise(fn,typ,message=None):
    try: fn()
    except BaseException as e:
        if type(e) is not typ: raise AssertionError("wrong exception "+repr(e)) from e
        if message is not None and str(e)!=message: raise AssertionError("wrong message")
        return error_info(e)
    raise AssertionError("expected "+typ.__name__)
for key,value,words,name in valid_specs:
    def run(key=key,value=value,words=words,name=name):
        s,x=session([envelope(body(value,node_payload(words)))])
        n=x.grad_fn
        assert type(n).__name__==name and n.name()==name and tuple(n._identity)==words[1:4]
        assert tuple(n._description)==(value,words[4],words[5])
        assert len(s._grad_nodes)==1 and s.native._attempted==1 and not s.native.closed
        track(key,s);return identity(n)
    record("valid/"+key,run)
for key,value,payload in decoder_bad:
    def run(key=key,value=value,payload=payload):
        s,x=session([envelope(body(value,payload))])
        e=must_raise(lambda:x.grad_fn,N.ProtocolError)
        assert not s._grad_nodes and s.native._attempted==1
        track(key,s)
        return {"error":e,"cache_entries":0,"session_closed":s.native.closed,"decoder_rejection_closes_session":False}
    record("decoder_reject/"+key,run)
for key,answer in wire_bad:
    def run(key=key,answer=answer):
        s,x=session([answer])
        e=must_raise(lambda:x.grad_fn,N.ProtocolError)
        assert not s._grad_nodes and s.native.closed and s.native.aborts==1 and s.native._attempted==1
        track(key,s);return {"error":e,"closed":True,"no_retry":True}
    record("wire_reject/"+key,run)
for enabled in (True,False):
    ctx=G.enable_grad if enabled else G.no_grad
    def run_none(enabled=enabled,ctx=ctx):
        s,x=session([envelope(body(0,b""))])
        with ctx(): n=x.grad_fn
        assert n is None and not s._grad_nodes and s.native.mode and G.is_grad_enabled()
        assert [f["words"][0] for f in s.native.frames]==([96] if enabled else [60130,96,60130])
        track("none/"+str(enabled),s);return {"value":None,"mode_restored":True,"frames":len(s.native.frames)}
    record("none/"+str(enabled),run_none)
    for status in (64115,7):
        def run_error(enabled=enabled,ctx=ctx,status=status):
            s,x=session([envelope(refusal(status))])
            with ctx():
                e=must_raise(lambda:x.grad_fn,RuntimeError if status==64115 else N.NativeError,
                             T._NO_GRAD_VIEW_REBASE_ERROR if status==64115 else None)
                assert G.is_grad_enabled()==enabled
            assert s.native.mode and not s.native.closed and not s._grad_nodes and G.is_grad_enabled()
            assert [f["words"][0] for f in s.native.frames]==([96] if enabled else [60130,96,60130])
            track("status/"+str(status)+"/"+str(enabled),s)
            return {"error":e,"mode_restored":True,"session_usable":True}
        record("native_error/"+str(status)+"/"+str(enabled),run_error)
def repeated():
    s,x=session([envelope(body())]*2);a=x.grad_fn;b=x.grad_fn
    assert a is b and len(s._grad_nodes)==1
    track("repeated",s);return {"same":True,"identity":identity(a)}
record("identity/repeated",repeated)
def epoch_change():
    s,x=session([envelope(body()),envelope(body(3,node_payload((1,7,11,12,44,144)))),envelope(body(3,node_payload((1,7,11,12,44,144))))])
    a=x.grad_fn;b=x.grad_fn;c=x.grad_fn
    assert a is not b and b is c and a.name()=="TransposeBackward0" and b.name()=="AsStridedBackward0" and len(s._grad_nodes)==2
    track("epoch",s);return {"old":identity(a),"new":identity(b),"repeat":b is c}
record("identity/epoch_change",epoch_change)
def birth_change():
    s,x=session([envelope(body()),envelope(body(1,node_payload((1,7,12,12,10,10))))])
    a=x.grad_fn;b=x.grad_fn
    assert a is not b and len(s._grad_nodes)==2
    track("birth",s);return {"old":identity(a),"new":identity(b)}
record("identity/descriptor_reuse_birth",birth_change)
def different_sessions():
    a,x=session([envelope(body())]);b,y=session([envelope(body())])
    na=x.grad_fn;nb=y.grad_fn
    assert na is not nb and na._identity==nb._identity
    track("sessionA",a);track("sessionB",b)
    return {"same":False,"same_numeric_identity":True}
record("identity/session_scope",different_sessions)
for label,value,words in [("enum",2,DEFAULT_WORDS),("kind",1,(1,7,11,11,48,10)),("provenance",1,(1,7,11,11,10,48))]:
    def conflict(label=label,value=value,words=words):
        s,x=session([envelope(body()),envelope(body(value,node_payload(words))),envelope(body())])
        a=x.grad_fn;e=must_raise(lambda:x.grad_fn,N.ProtocolError);b=x.grad_fn
        assert a is b and len(s._grad_nodes)==1 and a._description==(1,10,10)
        track("conflict/"+label,s);return {"error":e,"cache_preserved":True,"original":identity(a)}
    record("identity/conflict_"+label,conflict)
def weak_gc():
    s,x=session([envelope(body())]*2);a=x.grad_fn;ref=weakref.ref(a)
    description=identity(a);del a;gc.collect()
    assert ref() is None and len(s._grad_nodes)==0
    b=x.grad_fn;assert identity(b)==description
    track("weak_gc",s);return {"unheld_wrapper_collected":True,"same_snapshot_reconstructed":True,"native_retention_claimed":False}
record("identity/weak_cache",weak_gc)
def readonly_fields():
    s,x=session([envelope(body())]);a=x.grad_fn
    errors=[must_raise(lambda:setattr(a,"_identity",(1,2,3)),AttributeError),
            must_raise(lambda:setattr(a,"anything",1),AttributeError),
            must_raise(lambda:delattr(a,"_description"),AttributeError)]
    assert a._identity==(7,11,11) and a._description==(1,10,10)
    track("readonly",s);return errors
record("wrapper/read_only",readonly_fields)
record("wrapper/direct_constructor_refused",lambda:must_raise(lambda:T.TransposeBackward0((1,2,3),(1,10,10)),TypeError))
def invalid_tensor(closed):
    s,x=session([])
    if closed: s.close()
    else: x._released=True
    e=must_raise(lambda:x.grad_fn,N.ProtocolError)
    assert not s.native.frames
    return {"error":e,"native_frames":0}
record("getter/released_tensor",lambda:invalid_tensor(False))
record("getter/closed_session",lambda:invalid_tensor(True))
def held_snapshot():
    s,x=session([envelope(body())]);a=x.grad_fn
    before=identity(a);s.close();after=identity(a)
    assert before==after and len(s.native.frames)==1
    track("held_snapshot",s);return {"before":before,"after":after,"scope":"immutable Python snapshot only; no native graph retention established"}
record("wrapper/held_snapshot_after_stub_close",held_snapshot)
def concurrency():
    s,x=session([envelope(body())]*2);barrier=threading.Barrier(3);items=[];errors=[]
    def work():
        try:
            barrier.wait(timeout=2);items.append(x.grad_fn)
        except BaseException as e: errors.append(repr(e))
    workers=[threading.Thread(target=work) for _ in range(2)]
    for w in workers:w.start()
    barrier.wait(timeout=2)
    for w in workers:w.join(timeout=3)
    assert not any(w.is_alive() for w in workers) and not errors and len(items)==2 and items[0] is items[1]
    assert len(s._grad_nodes)==1 and all(f["session_gate_held"] for f in s.native.frames)
    track("concurrent",s);return {"same":True,"serialized_frames":2,"errors":errors}
record("getter/concurrent_cache",concurrency)
def opaque_fields():
    s,x=session([envelope(body(1,node_payload((1,7,11,11,999,999))))])
    a=x.grad_fn;assert a._description==(1,999,999)
    track("opaque",s)
    return {"accepted":identity(a),"scope":"observed decoder policy: nonzero kind/provenance opaque; native validity not established"}
record("decoder/opaque_nonzero_snapshot_observation",opaque_fields)
def encode_singleton():
    e=must_raise(lambda:N.encode_packet([(96,HANDLE,5),(96,HANDLE,5)]),ValueError)
    return {"error":e}
record("encoder/query5_singleton",encode_singleton)
def encode_reserved():
    raw=N.encode_packet([(96,HANDLE,5)])
    expected=b"HTINSP01"+struct.pack("<3Q",1,96,1)+struct.pack("<8Q",96,HANDLE,5,0,0,0,0,0)
    assert raw==expected and len(raw)==96
    return {"bytes":len(raw),"sha256":sha(raw),"hex":raw.hex()}
record("encoder/exact_frame",encode_reserved)
def protocol_no_grad():
    s,x=session([envelope(body(opcode=97))])
    with G.no_grad():
        e=must_raise(lambda:x.grad_fn,N.ProtocolError)
        assert not G.is_grad_enabled()
    assert G.is_grad_enabled() and s.native.closed and [f["words"][0] for f in s.native.frames]==[60130,96]
    track("protocol_nograd",s)
    return {"error":e,"thread_mode_restored":True,"aborted_transport_not_reused":True,"native_restore_omitted_after_abort":True}
record("mode/protocol_abort_restoration",protocol_no_grad)
def decoder_no_grad():
    s,x=session([envelope(body(0,b"x"))])
    with G.no_grad():
        e=must_raise(lambda:x.grad_fn,N.ProtocolError)
        assert not G.is_grad_enabled()
    assert G.is_grad_enabled() and s.native.mode and not s.native.closed and [f["words"][0] for f in s.native.frames]==[60130,96,60130]
    track("decoder_nograd",s)
    return {"error":e,"thread_and_stub_mode_restored":True,"decoder_rejection_closes_session":False}
record("mode/decoder_error_restoration",decoder_no_grad)
for name,size,fmt in dtype_plan:
    def dtype_check(name=name,size=size,fmt=fmt):
        value=getattr(T.DType,name)
        assert str(value)=="torch."+name and repr(value)=="heptatorch."+name
        assert value.itemsize==size and value.format==fmt and getattr(T.DType,name) is value
        return {"str":str(value),"repr":repr(value),"itemsize":value.itemsize,"format":value.format,"enum_identity_stable":True}
    record("dtype/"+name,dtype_check)
prior_cases_path=pathlib.Path(cfg["previous_tests"])/"case-results.json"
prior_raw,prior_pin=read(prior_cases_path)
if len(prior_raw)!=23633 or sha(prior_raw)!="1fcd3b30a253bcc05652c86d5263fc41bb80d3bd3744449c6c4a558643a21669":
    raise AssertionError("prior 67 decoder case pin differs")
source_watched[str(prior_cases_path)]=(prior_raw,prior_pin)
prior_rows=json.loads(prior_raw)
renamed=[x for x in prior_rows if x["id"]=="decoder_reject/unknown_enum_5"]
if len(renamed)!=1: raise AssertionError("unique old enum observation")
renamed[0]["id"]="decoder_reject/unknown_enum_11"
if results!=prior_rows or len(results)!=67: raise AssertionError("all 67 original decoder observations changed beyond enum-range label")

for key,value,kind,name in arithmetic_specs:
    for enabled in (True,False):
        def arithmetic_identity(key=key,value=value,kind=kind,name=name,enabled=enabled):
            s,x=session([envelope(body(value,node_payload((1,7,11,11,kind,kind))))]*2)
            ctx=G.enable_grad if enabled else G.no_grad
            with ctx():
                a=x.grad_fn;b=x.grad_fn
                assert G.is_grad_enabled()==enabled
                assert a is b and type(a).__name__==name and a.name()==name
                assert a._identity==(7,11,11) and a._description==(value,kind,kind)
            assert G.is_grad_enabled() and s.native.mode and len(s._grad_nodes)==1 and not s.native.closed
            assert not s.native.responses and not s.native.pending
            track("arithmetic/"+key+"/"+str(enabled),s)
            return {"node":identity(a),"same_object":True,"mode_restored":True,"frames":len(s.native.frames)}
        record("arithmetic/"+key+"/identity/"+str(enabled),arithmetic_identity)
    def arithmetic_conflict(key=key,value=value,kind=kind,name=name):
        valid=envelope(body(value,node_payload((1,7,11,11,kind,kind))))
        s,x=session([valid,envelope(body(1,node_payload((1,7,11,11,kind,kind)))),valid])
        a=x.grad_fn;e=must_raise(lambda:x.grad_fn,N.ProtocolError);b=x.grad_fn
        assert a is b and a.name()==name and len(s._grad_nodes)==1
        track("arithmetic/"+key+"/conflict",s)
        return {"error":e,"original":identity(a),"cache_preserved":True}
    record("arithmetic/"+key+"/description_conflict",arithmetic_conflict)
    def arithmetic_generation(key=key,value=value,kind=kind,name=name):
        s,x=session([envelope(body(value,node_payload((1,7,11,11,kind,kind)))),envelope(body(value,node_payload((1,7,11,12,kind,kind)))),envelope(body(value,node_payload((1,7,12,12,kind,kind))))])
        a=x.grad_fn;b=x.grad_fn;c=x.grad_fn
        assert a is not b and b is not c and a is not c and len(s._grad_nodes)==3
        assert [a._identity,b._identity,c._identity]==[(7,11,11),(7,11,12),(7,12,12)]
        assert a.name()==b.name()==c.name()==name
        track("arithmetic/"+key+"/generations",s)
        return {"original":identity(a),"new_epoch":identity(b),"new_birth":identity(c),"three_distinct":True}
    record("arithmetic/"+key+"/generation_change",arithmetic_generation)
    def arithmetic_weak(key=key,value=value,kind=kind,name=name):
        s,x=session([envelope(body(value,node_payload((1,7,11,11,kind,kind))))]*2)
        a=x.grad_fn;before=identity(a);ref=weakref.ref(a);del a;gc.collect()
        assert ref() is None and not s._grad_nodes
        b=x.grad_fn;assert identity(b)==before
        must_raise(lambda:setattr(b,"_identity",(1,2,3)),AttributeError)
        must_raise(lambda:getattr(T,name)((1,2,3),(value,kind,kind)),TypeError)
        s.close();assert identity(b)==before
        track("arithmetic/"+key+"/weak_snapshot",s)
        return {"unheld_wrapper_collected":True,"snapshot":before,"immutable_after_stub_close":True}
    record("arithmetic/"+key+"/weak_snapshot",arithmetic_weak)
if len(results)!=97: raise AssertionError("complete fixed 67+30 decoder population")
assert not blocked_processes
assert G.is_grad_enabled() is True
input_unchanged=True
for path,(expected,oldpin) in source_watched.items():
    actual,newpin=read(path)
    if actual!=expected or newpin!=oldpin: raise AssertionError("source input changed: "+path)
for name,oldpin in copy_pins.items():
    actual,newpin=read(oldpin["path"])
    if newpin!=oldpin: raise AssertionError("copied module changed: "+name)
result_pin=write(R/"case-results.json",canonical(results))
transcript_pin=write(R/"stub-wire.json",canonical(transcripts))
report={"schema":"heptatorch.gradfn-node12-decoder-audit.r40.v1",
        "status":"PASS_DECODER_STUB_ONLY" if all(r["passed"] for r in results) else "FAIL_DECODER_STUB_ONLY",
        "scope":"fixed Node12 Python modules; original 67 controls with unknown enum moved from 5 to 11, plus 30 arithmetic Node identity controls; in-memory owner I/O",
        "original_67_observations_equal_except_unknown_enum_label":True,"node_source_inverse":inverse_pin,"driver_forward_inverse_full_equal":True,"unknown_enum_control":{"before":5,"after":11},"new_arithmetic_controls":30,
        "native_processes":0,"torch_runs":0,"blocked_process_attempts":blocked_processes,
        "counts":{"total":len(results),"passed":sum(r["passed"] for r in results),"failed":sum(not r["passed"] for r in results)},
        "all_input_bytes_and_physical_fields_unchanged":input_unchanged,
        "source_inputs":{p:pin for p,(_,pin) in source_watched.items()},
        "copied_modules":copy_pins,"ABI":{"bytes":len(abi_raw),"sha256":sha(abi_raw)},
        "outputs":{"cases":result_pin,"stub_wire":transcript_pin},
        "semantic_limits":["Native object/Storage/graph ownership is untested here.",
          "Native source compilation and native query admission remain separate.",
          "Held Node name after stub close is a Python immutable snapshot observation, not a Torch or native lifecycle equivalence.",
          "Kind and provenance are accepted as opaque nonzero words; current decoder does not constrain their cross-mapping.",
          "Malformed semantic Node replies raise ProtocolError after transport completion without closing the session; malformed wire aborts the transport."],
        "production_oracle_qualified":False,"all_17_gates":"HOLD"}
report_pin=write(R/"report.json",canonical(report))
for pin in (result_pin,transcript_pin):
    _,actual=read(pin["path"])
    if actual!=pin: raise AssertionError("accepted output changed")
for path,(expected,oldpin) in source_watched.items():
    raw,pin=read(path)
    if raw!=expected or pin!=oldpin: raise AssertionError("terminal source change")
print(json.dumps({"report":report_pin,"counts":report["counts"],"status":report["status"]},sort_keys=True))
if report["counts"]["failed"]: raise SystemExit(2)
