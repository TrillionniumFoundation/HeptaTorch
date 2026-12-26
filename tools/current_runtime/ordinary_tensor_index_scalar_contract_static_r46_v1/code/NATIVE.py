#!/usr/bin/env python3
"""Actual complete canonical14 index baseline/candidate with full Owner and frame replay."""
import pathlib,sys
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from INDEX_COMMON import *
import os
raw=sys.stdin.buffer.read();q=json.loads(raw)
require(q.get("capture_report") is not None,"actual reference is unbound")
out=pathlib.Path(q["output"]);out.mkdir(parents=True,exist_ok=False)
put(out,"REQUEST.raw.json",raw)
require(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"explicit Python flags")
require(pin(pathlib.Path(sys.executable).read_bytes())=={k:q["python"][k] for k in ("bytes","sha256")},"fixed Python")
S,E,cold,manifest=check_bound_context(q)
obj,cases=cases_from(q["cases"])
capture=json.loads(read(q["capture_report"]))
require(capture["status"]=="PASS_FINITE_INDEX_REFERENCE" and capture["cases"]==q["cases"],"complete actual reference")
require(q["client_version"] in ("baseline","candidate"),"explicit canonical version")
side="before" if q["client_version"]=="baseline" else "after"
client=manifest[side]
for rel,e in client.items():
    require(pathlib.Path(e["path"])==pathlib.Path(q["client_root"])/rel,"complete explicit client root")
    read(e)
for e in q["inputs"].values():read(e)
children=[]
def audit(event,args):
    if event=="import" and (args[0]=="torch" or str(args[0]).startswith("torch.")):
        raise RuntimeError("native has no Torch implementation")
    if event=="subprocess.Popen":
        require(len(children)<2 and args[0]==q["native"]["path"] and list(args[1])==[q["native"]["path"]],
                "one native and one complete deterministic replay only")
        children.append(dict(executable=args[0],argv=list(args[1]),cwd=args[2],env=args[3]))
    if event in ("os.system","os.fork","os.forkpty") or event.startswith(("socket.connect","os.exec","os.spawn")):
        raise RuntimeError("no extra process or network")
sys.addaudithook(audit)
sys.path.insert(0,q["client_root"])
import heptatorch as ht
from heptatorch._native import NativeSession,_parse_response
require("torch" not in sys.modules,"native only")
owner=load_module("index_original_owner_observer",pathlib.Path(__file__).with_name("owner")/"owner_observer.py")
records=[];ownership=[];held=[];session=None
report=dict(schema="finite-index-native-v1",status="RUNNING",client_version=q["client_version"],
    source=q["source"],source_completion=q["source_completion"],cold_handoff=q["cold_handoff"],native=q["native"],
    client_manifest=q["client_manifest"],client14=client,client_root=q["client_root"],cases=q["cases"],
    capture_report=q["capture_report"],python=q["python"],actual_argv=sys.orig_argv,records=records,
    canonical_main_overlay_not_source_client=True,full_suite_qualification=False,
    test_execution_complete=False,Torch_executed=False,source_compiler_cold_executed=False)
try:
    session=ht.TensorSession(q["native"]["path"],timeout=10,expected_sha256=q["native"]["sha256"],
                             trace_directory=out/"native/transport")
    collector=owner.Collector(session.native,out/"native/owners")
    for c,reference in zip(cases,capture["records"]):
        require(c==reference["spec"] and c["id"]==reference["id"],"same order and original literal")
        raw_value=raw_case(c);require(raw_value.hex()==reference["raw_hex"],"same full reference bytes")
        x=session.from_bytes(raw_value,c["shape"],dtype=getattr(ht,c["dtype"]),requires_grad=c["requires_grad"])
        held.append(x)
        if collector.root is None:collector.bind_root(x._handle)
        before=collector.capture(c["id"]+"-before")
        first=session.native._completed;rankn_before=x._rankn
        result=observation(x,c)
        last=session.native._completed;rankn_after=x._rankn
        after=collector.capture(c["id"]+"-after")
        require([owner.live_rows(before["memory"],k) for k in range(1,9)]==
                [owner.live_rows(after["memory"],k) for k in range(1,9)],"all eight live owner tables unchanged")
        require(before["memory"].node(x._handle)==after["memory"].node(x._handle),"complete original input84 unchanged")
        ownership.append(dict(id=c["id"],all8_tables_equal=True,input84_equal=True,
            complete_owner_equal=before["raw"]==after["raw"],before=before["record"],after=after["record"]))
        records.append(dict(id=c["id"],spec=c,raw_hex=raw_value.hex(),observation=result,
            frame_start=first,frame_end=last,rankn_before=rankn_before,rankn_after=rankn_after,
            matches_reference=result==reference["observation"]))
    require(len(records)==101,"no omitted observation")
    for x in reversed(held):x.release()
    session.audit();summary=collector.finish_after_release();session.close()
    requests=(out/"native/transport/requests.frames.bin").read_bytes()
    responses=(out/"native/transport/responses.frames.bin").read_bytes()
    rf=frames(requests,b"HTOWNR01");sf=frames(responses,b"HTOWNS01")
    require(len(rf)==len(sf),"complete paired frames")
    command_checks=[]
    for r in records:
        cs=[c for body in rf[r["frame_start"]:r["frame_end"]] for c in commands(body)]
        codes=[c[0] for c in cs]
        if side=="before":expected=[]
        else:
            initial=[147,96] if r["rankn_before"] else ([13,96,147,96] if r["rankn_after"] else [13,96])
            expected=initial+(([147,96,147,96,147] if r["rankn_after"] else [13,96,13,96,98]) if accepted(r["spec"]) else [])
        require(codes==expected,"complete original metadata/item fallback sequence for "+r["id"])
        command_checks.append(dict(id=r["id"],codes=codes,status="PASS"))
    trace=json.loads((out/"native/transport/transport.json").read_bytes())
    require(trace["exit_code"]==0 and trace["clean_eof"] and trace["process_stopped"] and trace["cleanup_errors"]==[]
        and trace["stderr"]["bytes"]==trace["stdout_after_responses"]["bytes"]==0,"native clean terminal")
    Replay=owner.replay_type(NativeSession)
    replay=Replay(q["native"]["path"],timeout=10,expected_sha256=q["native"]["sha256"],trace_directory=out/"replay")
    try:
        for a,b in zip(rf,sf):require(replay.exchange(a)==_parse_response(b),"every complete parsed response")
    finally:replay.close()
    replaytrace=json.loads((out/"replay/transport.json").read_bytes())
    require(replaytrace["exit_code"]==0 and replaytrace["clean_eof"] and replaytrace["process_stopped"]
        and replaytrace["cleanup_errors"]==[] and replaytrace["stderr"]["bytes"]==replaytrace["stdout_after_responses"]["bytes"]==0,
        "fresh replay clean terminal")
    require((out/"replay/requests.frames.bin").read_bytes()==requests and
            (out/"replay/responses.frames.bin").read_bytes()==responses,"entire raw frame streams identical")
    require(len(children)==2,"exact two native processes")
    mismatches=[r["id"] for r in records if not r["matches_reference"]]
    report.update(status="PASS_FINITE_INDEX_NATIVE" if not mismatches else "FAIL_FINITE_INDEX_CONTRACT",
        test_execution_complete=True,matched=101-len(mismatches),failed=len(mismatches),mismatches=mismatches,
        owner_checks=ownership,owner_summary=summary,command_checks=command_checks,frames=len(rf),
        actual_children=children,native_terminal=trace,replay_terminal=replaytrace,
        owner_replay=json.loads((out/"replay/full-owner-replay.json").read_bytes()))
except BaseException as exc:
    report.update(status="FAIL_INDEX_EXECUTION",failure=error(exc))
finally:
    if session is not None and not session.closed:
        try:session.close()
        except BaseException as exc:report.update(status="FAIL_INDEX_EXECUTION",cleanup_error=error(exc))
for e in client.values():read(e)
read(q["native"]);require("torch" not in sys.modules,"no Python numerical fallback")
report["actual_artifacts"]={}
for p in sorted(out.rglob("*")):
    if p.is_file() and p.name!="REPORT.json":
        report["actual_artifacts"][str(p.relative_to(out))]=dict(path=str(p),**pin(p.read_bytes()))
rp=put(out,"REPORT.json",report)
print(json.dumps(dict(status=report["status"],report=rp,client=q["client_version"],failed=report.get("failed"),failure=report.get("failure")),sort_keys=True),flush=True)
raise SystemExit(0 if report["status"]=="PASS_FINITE_INDEX_NATIVE" else 1)
