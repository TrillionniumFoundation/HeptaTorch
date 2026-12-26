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
report=dict(schema="heptatorch.current96-finalizer-refusal-cleanup.r46.v1",status="RUNNING",source=q["source"],cold=q["cold"],native=q["native"],client14=q["client14"],python=q["python"],argv=sys.orig_argv,events=[],qualification_claimed=False,backward_qualification_claimed=False)
held=[];session=None
def caught(exc):
    d=dict(type=type(exc).__module__+"."+type(exc).__qualname__,text=str(exc))
    if hasattr(exc,"status"):d["native_status"]=exc.status
    return d
try:
    session=ht.TensorSession(q["native"]["path"],timeout=10,expected_sha256=q["native"]["sha256"],trace_directory=out/"native/transport")
    collector=owner.Collector(session.native,out/"native/owners")
    root=session.tensor(1.0,dtype=ht.float32);held.append(root);collector.bind_root(root._handle)
    for stage in ("physical_dtype", "graph_probe"):
        before=collector.capture(stage+"-before-failure")
        original_command=session.native.command
        original_probe=session.native._graph_probe
        if stage=="physical_dtype":
            def failing_command(opcode,*args):
                if opcode==96 and len(args)==2 and args[1]==6:
                    return original_command(opcode,args[0],99999)
                return original_command(opcode,*args)
            session.native.command=failing_command
        else:
            def failing_probe(handle,mode):
                return original_probe(handle,99999)
            session.native._graph_probe=failing_probe
        observed=None;start=session.native._completed
        try:
            unexpected=session.tensor(2.0,dtype=ht.float32)
            held.append(unexpected)
        except NativeError as exc:
            observed=caught(exc)
        finally:
            session.native.command=original_command
            session.native._graph_probe=original_probe
        require(observed is not None and observed["native_status"]==7,"real native unsupported-command refusal reached wrap cleanup")
        require(not session.closed,"successful native reference cleanup keeps session usable")
        after=collector.capture(stage+"-after-failure")
        require([owner.live_rows(before["memory"],k) for k in range(1,9)]==[owner.live_rows(after["memory"],k) for k in range(1,9)],"all eight live tables unchanged after wrap failure")
        require(before["memory"].node(root._handle)==after["memory"].node(root._handle),"all84 existing root words unchanged")
        report["events"].append(dict(stage=stage,exception=observed,frame_start=start,frame_end=session.native._completed,all8_live_tables_equal=True,root84_equal=True,before=before["record"],after=after["record"]))
    for name,value in (("float32",2.0),("float64",2.0),("bool",True),("int64",2),("complex64",complex(2,-3)),("complex128",complex(2,-3))):
        tensor=session.tensor(value,dtype=getattr(ht,name));held.append(tensor)
        metadata=tensor.metadata()
        require(metadata.dtype.name==name and metadata.shape==() and not metadata.requires_grad,"all six public dtype constructors retain physical metadata")
        report["events"].append(dict(control_dtype=name,raw=tensor.to_bytes().hex(),scalar_type=type(tensor.item()).__name__))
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
    report.update(status="PASS_ACTUAL_FINALIZER_REFUSAL_CLEANUP",frames=len(rf),actual_children=children,native_terminal=tr,replay_terminal=rt,owner_replay=json.loads((out/"replay/full-owner-replay.json").read_bytes()))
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
raise SystemExit(0 if report["status"]=="PASS_ACTUAL_FINALIZER_REFUSAL_CLEANUP" else 1)
