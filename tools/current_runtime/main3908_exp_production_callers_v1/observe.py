"""Run97 public scalar requests on one separately admitted new cold image."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import resource
import sys
import traceback

HERE=Path(__file__).resolve().parent
COMMON={"bytes":5800,"sha256":"4062f17feea1defaae7cd4a060c51ec1037b33aef8c4fef96da757166b7cc290"}

def common():
    path=HERE/"common.py";raw=path.read_bytes()
    if {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}!=COMMON:
        raise ValueError("whole scalar common before import")
    value=importlib.util.module_from_spec(importlib.util.spec_from_file_location("exp_scalar_observer_common",path))
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),value.__dict__)
    if path.read_bytes()!=raw:raise ValueError("scalar common changed during import")
    return value

C=common()

def abort_session(session,out,G):
    """Failure-only OS cleanup; never issue or retry another native request."""
    detail={"native_request_retried":False,"new_native_request_sent":False,
            "normal_owner_close_claimed":False,"errors":[]}
    if session is None:return detail
    detail["actual_pid"]=session.p.pid
    try:
        if session.p.stdin is not None:
            session.p.stdin.close();session.p.stdin=None
    except BaseException:
        detail["errors"].append({"stage":"close-pipe","traceback":traceback.format_exc()})
    try:
        if session.p.poll() is None:session.p.kill()
    except BaseException:
        detail["errors"].append({"stage":"kill","traceback":traceback.format_exc()})
    try:
        extra,error=session.p.communicate(timeout=15)
        for name,data in (("abort-stdout.bin",extra),("abort-stderr.bin",error)):
            with (out/name).open("xb") as stream:
                stream.write(data);stream.flush();os.fsync(stream.fileno())
            detail[name]=C.identity(data)
        detail["exit_code"]=session.p.returncode
        detail["remaining_output_fully_collected"]=True
    except BaseException as error:
        detail["errors"].append({"stage":"collect","traceback":traceback.format_exc()})
        for name,data in (("stdout",getattr(error,"output",None)),("stderr",getattr(error,"stderr",None))):
            if type(data) is bytes:
                path=out/("abort-timeout-partial-"+name+".bin")
                with path.open("xb") as stream:stream.write(data)
                detail[path.name]=C.identity(data)
        detail["remaining_output_fully_collected"]=False
    for name in ("requests","responses"):
        try:
            stream=getattr(session,name)
            if not stream.closed:stream.flush();stream.close()
        except BaseException:
            detail["errors"].append({"stage":"close-"+name,"traceback":traceback.format_exc()})
    for name in ("requests.frames.bin","responses.frames.bin"):
        try:
            path=session.out/name
            if path.is_file():detail[name]=G.read(path)[1]
        except BaseException:
            detail["errors"].append({"stage":"save-"+name,"traceback":traceback.format_exc()})
    detail["complete_returned_frame_ledger"]=session.rows
    return detail

def execute(args):
    env=C.load(args.producer_root,args.contract_sha256,active=True)
    G=env["G"];S=env["S"];W=env["W"];config=env["config"]
    C.need(args.execute_public_scalar97,"explicit public scalar invocation required")
    paths={name:getattr(args,name).absolute() for name in ("gate_root","base","upstream","context","binding","output")}
    C.need(all(path.resolve(strict=True)==path for name,path in paths.items() if name!="output"),
           "canonical original workspaces and input reports")
    out=paths["output"];out.mkdir(parents=True,exist_ok=False)
    result={"schema":"heptatorch.exp.public-scalar97-observation.v1","status":"STARTED",
        "side":args.side,"source":C.SOURCE,"contract":C.identity(env["config_raw"]),
        "fixture":C.identity(env["fixture_raw"]),"native":None,"actual_pid":None,
        "cases":[],"attempts":[],"normal_public_completion":False,"complete_transport":None,
        "production_process_entry_executed":False,"private_helper_invoked":False,
        "process_memory_accessed":False,"branch_instrumentation_performed":False,
        "Torch_executed":False,"new_HIA_image_created":False,
        "all17site_qualification":False,"full_binary32_domain_qualification":False,
        "overall_qualification":"HOLD"}
    C.save(G,out/"attempt-start.json",result)
    session=None;code=1;image_raw=None;image_fact=None
    try:
        resource.setrlimit(resource.RLIMIT_CORE,(0,0))
        resource.setrlimit(resource.RLIMIT_AS,(512<<20,512<<20))
        resource.setrlimit(resource.RLIMIT_CPU,(120,120))
        resource.setrlimit(resource.RLIMIT_STACK,(8<<20,8<<20))
        resource.setrlimit(resource.RLIMIT_FSIZE,(64<<20,64<<20))
        ctx_raw=env["inputs"].read(paths["context"]);ctx=G.decode(ctx_raw)
        C.need(ctx["schema"]=="heptatorch.step3884.application-outer-context.v1",
               "original complete outer context")
        before=C.binding(env,paths["base"],paths["upstream"],paths["gate_root"],ctx["context"])
        bound_raw=env["inputs"].read(paths["binding"])
        C.need(C.identity(bound_raw)["sha256"]==args.binding_sha256
               and G.decode(bound_raw)==before,"complete original same-workspace binding independently repeated")
        image,image_raw,image_fact=C.image(env,before,args.side)
        result["native"]=image["identity"];result["binding"]=C.identity(bound_raw)
        result["complete_image_before"]=image_fact
        C.save(G,out/"complete-image-admission-association.json",{
            "complete_binding":C.identity(bound_raw),"binding_path":str(paths["binding"]),
            "complete_original_rebinding_equal":True,"native":image["identity"],
            "side":args.side,"full_native_qualification":False})
        session=W.Session(Path(image["path"]),out/"native")
        result["actual_pid"]=session.p.pid
        result["production_process_entry_executed"]=True
        for index,case in enumerate(S.fixtures(env["fixture"])):
            attempt={"index":index,"name":case["name"],"status":"STARTED",
                     "actual_pid":session.p.pid,"command":list(S.command(case))}
            result["attempts"].append(attempt)
            C.save(G,out/"attempts"/("%03d-start.json"%index),attempt)
            response=session.one(S.command(case))
            row=S.record(case,response,index+1)
            result["cases"].append(row);attempt["status"]="RETURNED_EXACT_WORD"
            C.save(G,out/"cases"/("%03d.json"%index),row)
        terminal=session.finish()
        result["complete_transport"]=terminal
        result["normal_public_completion"]=True
        requests=G.read(out/"native/requests.frames.bin")[0]
        responses=G.read(out/"native/responses.frames.bin")[0]
        ledger=G.decode(G.read(out/"native/frames.json")[0])
        saved_terminal=G.decode(G.read(out/"native/transport.json")[0])
        stderr=G.read(out/"native/stderr.bin")[0];extra=G.read(out/"native/stdout-after-eof.bin")[0]
        replay=S.replay(W,env["fixture"],requests,responses,ledger,saved_terminal,stderr,extra,image["identity"])
        C.need(replay["cases"]==result["cases"] and saved_terminal==terminal
               and len(result["attempts"])==97
               and all(r["status"]=="RETURNED_EXACT_WORD" for r in result["attempts"]),
               "all97 original requests and responses rederive every complete observed case")
        C.save(G,out/"complete-saved-frame-replay.json",replay)
        after_raw,after_fact=G.read(Path(image["path"]),image["identity"])
        C.need(after_raw==image_raw and after_fact==image_fact,"entire executed current image unchanged")
        result["complete_image_after"]=after_fact
        result["complete_fixed_inputs"]=env["inputs"].finish()
        result.update(status="PASS_PUBLIC_SCALAR97_ON_ONE_CURRENT_IMAGE",case_count=97,
                      exp_cases=70,sigmoid_cases=27,source_branch_counts=env["fixture"]["sigmoid_source_branches"],
                      saved_frames_independently_replayed=True)
        code=0
    except BaseException:
        result["status"]="FAIL_PUBLIC_SCALAR97"
        result["complete_failure"]=traceback.format_exc()
        if session is not None and not session.finished:
            result["failure_cleanup"]=abort_session(session,out,G)
        elif session is not None:
            result["failure_after_complete_session"]=True
    finally:
        C.save(G,out/"report.json",result)
        print(json.dumps({key:result.get(key) for key in
            ("schema","status","side","source","actual_pid","case_count",
             "production_process_entry_executed","normal_public_completion","complete_failure",
             "all17site_qualification","overall_qualification")},sort_keys=True,allow_nan=False),flush=True)
    return code

def main():
    parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    for name in ("producer-root","gate-root","base","upstream","context","binding","output"):
        parser.add_argument("--"+name,type=Path,required=True)
    parser.add_argument("--contract-sha256",required=True)
    parser.add_argument("--binding-sha256",required=True)
    parser.add_argument("--side",choices=("a","b"),required=True)
    parser.add_argument("--execute-public-scalar97",action="store_true")
    return execute(parser.parse_args())

if __name__=="__main__":raise SystemExit(main())
