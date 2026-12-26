#!/usr/bin/env python3
"""Actual current96 public complex constructor diagnosis; no numerical fallback."""
import json,pathlib,sys,traceback,struct
raw=sys.stdin.buffer.read();q=json.loads(raw)
sys.path.insert(0,str(pathlib.Path(q["inputs"]["common"]["path"]).parent))
from ITEM_COMMON import *
out=pathlib.Path(q["output"]);out.mkdir(parents=True,exist_ok=False)
put(out,"REQUEST.raw.json",raw)
require(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"isolated native flags")
require(pin(pathlib.Path(sys.executable).read_bytes())=={k:q["python"][k] for k in ("bytes","sha256")},"fixed Python")
for e in q["inputs"].values():read(e)
read(q["source"]);cold=json.loads(read(q["cold"]));read(q["native"])
require(q["native"]["sha256"]=="1d25bfc9960cd8caff620a71fd06b4cab3fa62b60e387a5f33b5bb9dbe2e50ca","actual marker image")
for rel,e in q["client14"].items():
    require(e["path"]==str(pathlib.Path(q["client_root"])/rel),"exact client path");read(e)
children=[]
def audit(event,args):
    if event=="import" and (args[0]=="torch" or str(args[0]).startswith("torch.")):raise RuntimeError("no Torch")
    if event=="subprocess.Popen":
        require(len(children)<2 and args[0]==q["native"]["path"] and list(args[1])==[q["native"]["path"]],"only native plus exact replay")
        children.append(dict(executable=args[0],argv=list(args[1]),cwd=args[2],env=args[3]))
    if event in ("os.system","os.fork","os.forkpty") or event.startswith(("socket.connect","os.exec","os.spawn")):raise RuntimeError("no network or extra processes")
sys.addaudithook(audit);sys.path.insert(0,q["client_root"])
import heptatorch as ht
from heptatorch._native import NativeSession,_parse_response,NativeError
owner=load_module("complex_factory_original_owner",q["inputs"]["owner_observer"]["path"])
report=dict(schema="heptatorch.current96-complex-public-factory-diagnosis.r46.v1",status="RUNNING",source=q["source"],cold=q["cold"],native=q["native"],client14=q["client14"],python=q["python"],argv=sys.orig_argv,events=[],qualification_claimed=False,backward_qualification_claimed=False)
held=[];session=None
def caught(exc):
    d=dict(type=type(exc).__module__+"."+type(exc).__qualname__,text=str(exc))
    if hasattr(exc,"status"):d["native_status"]=exc.status
    return d
try:
    session=ht.TensorSession(q["native"]["path"],timeout=10,expected_sha256=q["native"]["sha256"],trace_directory=out/"native/transport")
    collector=owner.Collector(session.native,out/"native/owners")
    root=session.tensor(1.0,dtype=ht.float32);held.append(root);collector.bind_root(root._handle)
    for dtype_name,fmt in (("complex64","ff"),("complex128","dd")):
        dtype=getattr(ht,dtype_name)
        for shape in ((),(2,)):
            count=1 if not shape else 2
            value=complex(1.25,-2.5);data=value if not shape else [value,complex(-3.0,4.25)]
            literal=struct.pack("<"+fmt*count,*([1.25,-2.5] if count==1 else [1.25,-2.5,-3.0,4.25]))
            for mode in ("tensor_requires","bytes_requires","requires_method"):
                label=dtype_name+"-"+str(shape)+"-"+mode
                before=collector.capture(label+"-before")
                event=dict(label=label,dtype=dtype_name,shape=list(shape),mode=mode,frame_start=session.native._completed)
                tensor=None
                try:
                    if mode=="tensor_requires":tensor=session.tensor(data,dtype=dtype,requires_grad=True)
                    elif mode=="bytes_requires":tensor=session.from_bytes(literal,shape,dtype=dtype,requires_grad=True)
                    else:
                        tensor=session.tensor(data,dtype=dtype)
                        held.append(tensor);result=tensor.requires_grad_(True)
                        require(result is tensor,"public requires_grad_ identity")
                    if all(tensor is not old for old in held):held.append(tensor)
                    m=tensor.metadata()
                    event.update(constructor_status="RETURN",metadata=dict(shape=list(m.shape),dtype=m.dtype.name,requires_grad=m.requires_grad,is_leaf=m.is_leaf))
                    try:event["readback"]=dict(status="RETURN",raw=tensor.to_bytes().hex())
                    except Exception as exc:event["readback"]=dict(status="EXCEPTION",exception=caught(exc))
                    try:
                        v=tensor.item()
                        event["item"]=dict(status="RETURN",type=type(v).__name__,value_binary64_le=struct.pack("<dd",v.real,v.imag).hex() if isinstance(v,complex) else struct.pack("<d",v).hex())
                    except Exception as exc:event["item"]=dict(status="EXCEPTION",exception=caught(exc))
                except Exception as exc:event.update(constructor_status="EXCEPTION",exception=caught(exc))
                event["frame_end"]=session.native._completed
                after=collector.capture(label+"-after")
                event.update(before=before["record"],after=after["record"])
                report["events"].append(event)
    for tensor in reversed(held):tensor.release()
    session.audit();report["owner_summary"]=collector.finish_after_release();session.close()
    req=(out/"native/transport/requests.frames.bin").read_bytes();res=(out/"native/transport/responses.frames.bin").read_bytes()
    rf=frames(req,b"HTOWNR01");sf=frames(res,b"HTOWNS01");require(len(rf)==len(sf),"complete streams")
    def terminal(t):
        require(t["exit_code"]==0 and t["clean_eof"] and t["process_stopped"] and t["cleanup_errors"]==[] and t["stderr"]["bytes"]==t["stdout_after_responses"]["bytes"]==0,"clean terminal")
    tr=json.loads((out/"native/transport/transport.json").read_bytes());terminal(tr)
    Replay=owner.replay_type(NativeSession)
    replay=Replay(q["native"]["path"],timeout=10,expected_sha256=q["native"]["sha256"],trace_directory=out/"replay")
    try:
        def outcome(function, body):
            try:
                return ("RETURN", function(body))
            except NativeError as exc:
                return ("NATIVE_ERROR", exc.status)
        for a,b in zip(rf,sf):
            require(outcome(replay.exchange,a)==outcome(_parse_response,b),"full fresh success or refusal response equality")
    finally:replay.close()
    rt=json.loads((out/"replay/transport.json").read_bytes());terminal(rt)
    require((out/"replay/requests.frames.bin").read_bytes()==req and (out/"replay/responses.frames.bin").read_bytes()==res,"whole streams identical")
    require(len(children)==2,"two actual native processes")
    report.update(status="COMPLETE_ACTUAL_DIAGNOSIS",frames=len(rf),actual_children=children,native_terminal=tr,replay_terminal=rt,owner_replay=json.loads((out/"replay/full-owner-replay.json").read_bytes()))
except BaseException as exc:report.update(status="FAIL_DIAGNOSTIC_EXECUTION",failure=dict(error=caught(exc),traceback=traceback.format_exc()))
finally:
    if session is not None and not session.closed:
        try:session.close()
        except BaseException as exc:report.update(status="FAIL_DIAGNOSTIC_EXECUTION",cleanup_error=caught(exc))
for e in q["client14"].values():read(e)
read(q["native"]);require("torch" not in sys.modules,"no fallback")
report["artifacts"]={}
for p in sorted(out.rglob("*")):
    if p.is_file() and p.name!="REPORT.json":report["artifacts"][str(p.relative_to(out))]=dict(path=str(p),**pin(p.read_bytes()))
rp=put(out,"REPORT.json",report)
print(json.dumps(dict(status=report["status"],report=rp,events=[{k:v for k,v in e.items() if k not in ("before","after")} for e in report["events"]],failure=report.get("failure")),sort_keys=True),flush=True)
raise SystemExit(0 if report["status"]=="COMPLETE_ACTUAL_DIAGNOSIS" else 1)
