#!/usr/bin/env python3
"""Actual native scalar-float contract observation and full owned-process replay."""
import pathlib,sys
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from ITEM_COMMON import *
import os,traceback,warnings
raw=sys.stdin.buffer.read();q=json.loads(raw);out=pathlib.Path(q["output"]);out.mkdir(parents=True,exist_ok=False)
put(out,"REQUEST.raw.json",raw)
require(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"fixed isolated native flags")
require(pin(pathlib.Path(sys.executable).read_bytes())=={k:q["python"][k] for k in ("bytes","sha256")},"fixed Python bytes")
for e in q["inputs"].values():read(e)
static=json.loads(read(q["static_report"]));capture=json.loads(read(q["capture_report"]))
require(static["status"]=="PASS_ADDITIVE_SCALAR_FLOAT_PROTOCOL_STATIC","whole static proposal")
require(capture["status"]=="PASS_FLOAT_PROTOCOL_FIXED_REFERENCE_CAPTURE" and capture["case_group"]==q["case_group"]
    and len(capture["eleven_checks"])==11 and all(capture["eleven_checks"].values()),"actual fixed reference")
require(q["client_version"] in ("before","after"),"explicit canonical client")
client=static["client14_"+q["client_version"]]
require(q["client_root"]==static["roots"][q["client_version"]] and len(client)==14,"complete canonical14")
for rel,e in client.items():
    require(pathlib.Path(e["path"])==pathlib.Path(q["client_root"])/rel,"exact client role");read(e)
cold=json.loads(read(q["cold_handoff"]));read(q["native"])
require(cold["status"]=="PASS_ORIGINAL_COMPLETE64_COLD_BUILD_EXACT_REPRODUCTION" and cold["native"]==q["native"],"actual original cold image")
catalog=json.loads(read(q["cases"]));rows=catalog["groups"][q["case_group"]]
require(capture["cases_pin"]==q["cases"] and capture["cases"]==len(rows)==len(capture["events"]),"fixed complete case population")
require([r["id"] for r in rows]==list(range(len(rows))),"complete fixed case order")
children=[]
def audit(event,args):
    if event=="import" and (args[0]=="torch" or str(args[0]).startswith("torch.")):
        raise RuntimeError("native phase has no Torch implementation")
    if event=="subprocess.Popen":
        require(len(children)<2 and args[0]==q["native"]["path"] and list(args[1])==[q["native"]["path"]],"only native and exact replay")
        children.append(dict(executable=args[0],argv=list(args[1]),cwd=args[2],env=args[3]))
    if event in ("os.system","os.fork","os.forkpty") or event.startswith(("socket.connect","os.exec","os.spawn")):
        raise RuntimeError("no additional process or network")
sys.addaudithook(audit);sys.path.insert(0,q["client_root"])
import heptatorch as ht
from heptatorch._native import NativeSession,_parse_response
require("torch" not in sys.modules,"native client only")
owner=load_module("float_original_owner_observer",q["inputs"]["owner_observer"]["path"])
warning_message="Converting a tensor with requires_grad=True to a scalar may lead to unexpected behavior.\nConsider using tensor.detach() first."
warning_suffix=" (Triggered internally at /__w/pytorch/pytorch/torch/csrc/autograd/generated/python_variable_methods.cpp:820.)"
def reference_view(record):
    value=copy.deepcopy(record)
    for entry in value["warnings"]:
        if entry["type"]=="builtins.UserWarning":
            require(entry["text"]==warning_message+warning_suffix,"exact fixed internal-location warning suffix")
            entry["text"]=warning_message
    if value.get("exception",{}).get("type")=="builtins.UserWarning":
        require(value["exception"]["text"]==warning_message+warning_suffix,"exact fixed internal-location exception suffix")
        value["exception"]["text"]=warning_message
    return value
events=[];checks=[];owner_checks=[];held=[];session=None;collector=None
report=dict(schema="heptatorch.scalar-float-native.r46.v1",status="RUNNING",
    case_group=q["case_group"],client_version=q["client_version"],client14=client,static_report=q["static_report"],
    capture_report=q["capture_report"],cases=q["cases"],cold_handoff=q["cold_handoff"],native=q["native"],
    python=q["python"],actual_argv=sys.orig_argv,events=events,checks=checks,owner_checks=owner_checks,
    contract_derived_population=True,original_Dynamo_tests_executed=False,full_PyTorch_qualification=False,all17_closed=False,
    Torch_executed=False,native_executed=False,SOURCE_COLD_executed=False,
    warning_comparison=dict(reference_only_exact_suffix=warning_suffix,all_raw_warnings_retained=True,default_warn_once=True))
try:
    session=ht.TensorSession(q["native"]["path"],timeout=10,expected_sha256=q["native"]["sha256"],trace_directory=out/"native/transport")
    report["native_executed"]=True;collector=owner.Collector(session.native,out/"native/owners")
    for row,expected in zip(rows,capture["events"]):
        require(row["id"]==expected["id"] and row["label"]==expected["label"],"fixed reference event")
        x=session.from_bytes(bytes.fromhex(row["raw"]),row["shape"],dtype=getattr(ht,row["dtype"]),requires_grad=row["requires_grad"])
        held.append(x)
        if collector.root is None:collector.bind_root(x._handle)
        if "view" in row:
            view=row["view"];x=x.as_strided(view["size"],view["stride"],view["storage_offset"]);held.append(x)
        meta,logical=x._values()
        event=dict(id=row["id"],label=row["label"],dtype="torch."+meta.dtype.name,shape=list(meta.shape),
            requires_grad=meta.requires_grad,input_logical_bytes_before=logical.hex())
        before=collector.capture("float-%s-before"%row["id"]);frame_start=session.native._completed
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter(row["warning_filter"])
            with ht.set_grad_enabled(row["grad_enabled"]):
                try:
                    if row["call"]=="float":value=float(x)
                    elif row["call"]=="dunder":value=x.__float__()
                    elif row["call"]=="pow3":value=math.pow(x,3)
                    else:raise ValueError("unknown fixed call")
                    require(type(value) is float,"Python scalar float return")
                    event.update(status="RETURN",result=dict(type="builtins.float",binary64_le=struct.pack("<d",value).hex()))
                except Exception as exc:
                    event.update(status="EXCEPTION",exception=dict(type=type(exc).__module__+"."+type(exc).__qualname__,text=str(exc)))
            event["warnings"]=[dict(type=type(w.message).__module__+"."+type(w.message).__qualname__,text=str(w.message)) for w in caught]
        frame_end=session.native._completed;after=collector.capture("float-%s-after"%row["id"])
        require([owner.live_rows(before["memory"],k) for k in range(1,9)]==[owner.live_rows(after["memory"],k) for k in range(1,9)],"all eight tables unchanged by scalar float")
        require(before["memory"].node(x._handle)==after["memory"].node(x._handle),"all84 input words unchanged")
        owner_checks.append(dict(id=row["id"],frame_start=frame_start,frame_end=frame_end,
            all8_tables_equal=True,input84_equal=True,complete_owner_equal=before["raw"]==after["raw"],
            before=before["record"],after=after["record"]))
        event["input_logical_bytes_after"]=x.to_bytes().hex();events.append(event)
        comparison=reference_view(expected)
        checks.append(dict(id=row["id"],label=row["label"],status="PASS" if event==comparison else "FAIL",
            differing_fields=[k for k in sorted(set(event)|set(comparison)) if event.get(k)!=comparison.get(k)]))
    require(len(events)==len(rows)==len(owner_checks)==len(checks),"complete fixed population")
    for x in reversed(held):x.release()
    session.audit();summary=collector.finish_after_release();session.close()
    req=(out/"native/transport/requests.frames.bin").read_bytes();res=(out/"native/transport/responses.frames.bin").read_bytes()
    rf=frames(req,b"HTOWNR01");sf=frames(res,b"HTOWNS01");require(len(rf)==len(sf),"complete paired streams")
    trace=json.loads((out/"native/transport/transport.json").read_bytes())
    def terminal(t):
        require(t["exit_code"]==0 and t["clean_eof"] and t["process_stopped"] and t["cleanup_errors"]==[]
            and t["stderr"]["bytes"]==t["stdout_after_responses"]["bytes"]==0,"clean complete native terminal")
    terminal(trace)
    Replay=owner.replay_type(NativeSession)
    replay=Replay(q["native"]["path"],timeout=10,expected_sha256=q["native"]["sha256"],trace_directory=out/"replay")
    try:
        for a,b in zip(rf,sf):require(replay.exchange(a)==_parse_response(b),"every native response in fresh process")
    finally:replay.close()
    replaytrace=json.loads((out/"replay/transport.json").read_bytes());terminal(replaytrace)
    require((out/"replay/requests.frames.bin").read_bytes()==req and (out/"replay/responses.frames.bin").read_bytes()==res,"whole raw stream equality")
    require(len(children)==2,"exact native and replay children")
    failed=sum(x["status"]!="PASS" for x in checks)
    report.update(status="PASS_SCALAR_FLOAT_FINITE_NATIVE" if failed==0 else "FAIL_SCALAR_FLOAT_FINITE_NATIVE",
        failed_contracts=failed,case_count=len(rows),frames=len(rf),actual_children=children,owner_summary=summary,
        native_terminal=trace,replay_terminal=replaytrace,owner_replay=json.loads((out/"replay/full-owner-replay.json").read_bytes()))
except BaseException as exc:
    report.update(status="FAIL_SCALAR_FLOAT_EXECUTION",failure=error(exc))
finally:
    if session is not None and not session.closed:
        try:session.close()
        except BaseException as exc:report.update(cleanup_error=error(exc),status="FAIL_SCALAR_FLOAT_EXECUTION")
for e in client.values():read(e)
read(q["native"]);require("torch" not in sys.modules,"no fallback imported")
report["all_client_and_native_bytes_unchanged"]=True;report["actual_artifacts"]={}
for p in sorted(out.rglob("*")):
    if p.is_file() and p.name!="REPORT.json":report["actual_artifacts"][str(p.relative_to(out))]=dict(path=str(p),**pin(p.read_bytes()))
rp=put(out,"REPORT.json",report)
print(json.dumps(dict(status=report["status"],report=rp,client=q["client_version"],group=q["case_group"],cases=len(events),
    failed=report.get("failed_contracts"),failure=report.get("failure")),sort_keys=True),flush=True)
raise SystemExit(0 if report["status"]=="PASS_SCALAR_FLOAT_FINITE_NATIVE" else 1)
