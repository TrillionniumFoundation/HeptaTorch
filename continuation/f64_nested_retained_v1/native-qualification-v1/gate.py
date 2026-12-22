#!/usr/bin/env python3
"""Supervise one complete nested binary build or 150-case retained-gradient native fixture process."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import sys
import traceback

PREFIX="continuation/f64_nested_retained_v1/native-qualification-v1/"
SUPERVISOR={"path":"tests/current_runtime_process.py","blob_sha":"d4341ebeaea9423433f92b1ea19807445a843724","bytes":9586,"sha256":"36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"}
STATUSES={"build":"PASS_NESTED_RETAINED_BINARY_TWO_COLD_AND_ORIGINAL_OWNER_PREPARATION",
          "run":"PASS_NESTED_RETAINED_BINARY_NATIVE_FIXTURES_ONLY"}

def need(ok,label):
    if not ok:
        raise AssertionError("nested binary retained-gradient outer gate: "+label)

def identity(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
        blob_sha=hashlib.sha1(b"blob "+str(len(raw)).encode("ascii")+b"\0"+raw).hexdigest())

def decode(raw):
    def object_pairs(pairs):
        result={}
        for key,value in pairs:
            need(key not in result,"no duplicate JSON object key")
            result[key]=value
        return result
    def nonfinite(value):
        raise ValueError("non-finite JSON constant "+value)
    return json.loads(raw,object_pairs_hook=object_pairs,parse_constant=nonfinite)

def physical(path):
    path=Path(path)
    need(path.is_absolute() and path.resolve(strict=True)==path and path.is_file()
        and not path.is_symlink(),"canonical complete regular file "+str(path))
    def fact(info):
        return dict(device=info.st_dev,inode=info.st_ino,mode=info.st_mode,
                    links=info.st_nlink,size=info.st_size,
                    mtime_ns=info.st_mtime_ns,ctime_ns=info.st_ctime_ns)
    before=fact(path.stat())
    raw=path.read_bytes()
    need(fact(path.stat())==before and len(raw)==before["size"],"whole file stable during read "+str(path))
    return raw,dict(path=str(path),identity=identity(raw),stat=before)

def fixed(root,pin):
    need(isinstance(pin,dict) and type(pin.get("path")) is str,"whole fixed source pin")
    path=Path(pin["path"])
    need(not path.is_absolute() and path.as_posix()==pin["path"] and path.parts and all(x not in (".","..") for x in path.parts),
         "canonical repository relative input")
    raw,fact=physical(root/path)
    need(all(type(pin.get(k)) is type(fact["identity"][k]) and pin[k]==fact["identity"][k]
             for k in ("bytes","sha256","blob_sha")),"whole source three identities "+pin["path"])
    return raw,fact

def module_from_raw(raw,path,name):
    spec=importlib.util.spec_from_file_location(name,path)
    need(spec is not None and spec.loader is not None,"original module spec")
    module=importlib.util.module_from_spec(spec)
    sys.modules[name]=module
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),module.__dict__)
    return module

def error_record(error):
    return dict(type=type(error).__name__,message=str(error),
                traceback="".join(traceback.format_exception(error)))

def save(path,value):
    raw=(json.dumps(value,sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)+"\n").encode("utf-8")
    with Path(path).open("xb") as stream:
        stream.write(raw)
    reread,fact=physical(path)
    need(reread==raw and decode(reread)==value,"complete gate report write and readback")
    return fact

def bind_terminal(directory,receipt,argv,report):
    saved_raw,saved_fact=physical(directory/"runner.json")
    saved=decode(saved_raw)
    if receipt is not None:
        need(saved==receipt,"entire original supervisor returned and saved receipt")
    result=dict(complete_original_receipt=saved,complete_original_receipt_fact=saved_fact,complete_streams={})
    for name in ("stdout","stderr"):
        raw,fact=physical(directory/("runner."+name))
        need(type(saved[name+"_bytes"]) is int and len(raw)==saved[name+"_bytes"]
             and hashlib.sha256(raw).hexdigest()==saved[name+"_sha256"],
             "entire original "+name+" stream")
        result["complete_streams"][name]=fact
    report["complete_supervised_terminal"]=result
    return result

def require_success(saved,argv,budget):
    need(saved["argv"]==argv and type(saved["timeout_seconds"]) is int and saved["timeout_seconds"]==budget,
         "exact original process command and phase budget")
    need(saved["started"] is True and saved["stdout_EOF"] is True and saved["stderr_EOF"] is True
         and saved["forced_cleanup"] is False and saved["stderr_mirrored"] is True
         and not saved.get("timed_out") and not saved.get("execution_error")
         and type(saved["exit_code"]) is int and saved["exit_code"]==0
         and saved["cleanup_errors"]==[] and saved["running_descendants_after_cleanup"]==[]
         and saved["terminated_process_groups"]==[]
         and saved["termination_method"]=="exact-PID-starttime-and-pidfd-signals",
         "unchanged full original EOF zero-exit and process cleanup predicates")

def observed_pair(value):
    need(type(value) is dict and type(value.get("bytes")) is int and value["bytes"]>0
         and type(value.get("sha256")) is str and len(value["sha256"])==64
         and all(x in "0123456789abcdef" for x in value["sha256"]),"whole observed bytes and SHA256")
    return dict(bytes=value["bytes"],sha256=value["sha256"])

def validate_build_directory(directory,fixture_identity,outer):
    raw,fact=physical(directory/"result.json")
    result=decode(raw)
    need(result["schema"]=="heptatorch.f64.nested-retained-binary.actual-build.v1"
         and result["status"]==STATUSES["build"]
         and result["fixture_input"]==observed_pair(fixture_identity)
         and result["native_application_executed"] is False
         and result["historical_native_qualification_transferred"] is False
         and result["original_production_owners_unchanged"] is True
         and result["error"] is None
         and result["complete_inputs_after"]==result["complete_inputs"],
         "whole successful SOURCE-bound build and original Owner preparation")
    need(type(result["actual_cold_processes"]) is int and result["actual_cold_processes"]==130
         and len(result["cold"])==2 and len(result["private_probe_preparation_processes"])==2,
         "all130 cold compiler processes and two separate original Owner preparation processes")
    image=observed_pair(result["image"])
    need(image["bytes"]<=16777216 and all(row["image"]==image for row in result["cold"]),
         "two cold images equal exact complete image16")
    reads=[]
    for ordinal,side in enumerate(("a","b")):
        cold=directory/"cold"/side
        build_raw,build_fact=physical(cold/"build.json")
        built=decode(build_raw)
        need(observed_pair(build_fact["identity"])==result["cold"][ordinal]["build"]
             and built["status"]=="PASS_NATIVE_BUILD_ONLY" and built["all_inputs_unchanged"] is True
             and built["functions"]==4007 and built["units_planned"]==64
             and len(built["units"])==64 and len(built["processes"])==65,
             "whole original65-process64-unit cold report "+side)
        image_raw,image_fact=physical(cold/"heptatorch")
        need(observed_pair(image_fact["identity"])==image
             and image_raw[:6]==b"\x7fELF\x02\x01"
             and built["native_bytes"]==image["bytes"] and built["native_sha256"]==image["sha256"],
             "complete actual cold ELF image readback "+side)
        reads.append(dict(side=side,complete_build_report=dict(fact=build_fact,value=built),
                          complete_image=image_fact))
    for row in result["private_probe_preparation_processes"]:
        need(row["started"] is True and row["stdout_EOF"] is True and row["stderr_EOF"] is True
             and type(row["exit_code"]) is int and row["exit_code"]==0
             and not row.get("timed_out") and not row.get("error")
             and row["stderr"]==dict(bytes=0,sha256=hashlib.sha256(b"").hexdigest()),
             "complete original Owner preparation tool process")
    old=outer.get("complete_build_input")
    current=dict(fact=fact,value=result,complete_cold_readbacks=reads)
    need(old is None or old==current,"entire successful build unchanged between validation reads")
    outer["complete_build_input"]=current
    return result

def validate_child(phase,result,args,fixture,fixture_identity,outer):
    if phase=="build":
        built=validate_build_directory(args.output.absolute(),fixture_identity,outer)
        need(result==built,"complete build child return equals physical successful build")
        outer["candidate_application_executed"]=False
        outer["native_fixture_qualification_granted"]=False
        return
    built=validate_build_directory(args.build.absolute(),fixture_identity,outer)
    names=fixture["expected_case_names"]
    need(type(names) is list and len(names)==150 and len(set(names))==150
         and all(type(name) is str and name for name in names),"all150 fixed distinct nested fixture cases")
    need(result["side"]==args.side and result["native"]==built["image"]
         and result["actual_native"] is True and result["actual_Torch"] is False
         and type(result["complete_cases"]) is list
         and [row["name"] for row in result["complete_cases"]]==names
         and all(row["status"]=="PASS" for row in result["complete_cases"]),
         "all150 actual cases for exactly one source-bound cold native image")
    outer["candidate_application_executed"]=True
    outer["native_fixture_qualification_granted"]=True
    outer["complete_fixed_case_names"]=names
    outer["side"]=args.side

def main():
    parser=argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("phase",choices=("build","run"))
    parser.add_argument("--repository",type=Path,required=True)
    parser.add_argument("--fixture",type=Path,required=True)
    parser.add_argument("--fixture-sha256",required=True)
    parser.add_argument("--child-report",required=True)
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--gate-output",type=Path,required=True)
    parser.add_argument("--active-native-sha256")
    parser.add_argument("--side",choices=("a","b"))
    for name in ("base-source","source","compiler","session-linker","runtime-linker","runtime-tool-report","build"):
        parser.add_argument("--"+name,type=Path)
    args=parser.parse_args()
    root=args.repository.absolute()
    need(root.resolve(strict=True)==root and Path.cwd().resolve(strict=True)==root
         and root==Path(__file__).resolve(strict=True).parents[3],"exact repository and original process cwd")
    need(len(args.fixture_sha256)==64 and all(x in "0123456789abcdef" for x in args.fixture_sha256),
         "complete caller fixture SHA256")
    need(args.child_report==("result.json" if args.phase=="build" else "report.json"),
         "exact original child report filename for phase")
    output=args.output.absolute()
    gate=args.gate_output.absolute()
    need(gate.parent.resolve(strict=True)==gate.parent and not gate.exists()
         and not gate.is_symlink(),"fresh canonical outer gate directory")
    need(output.parent.resolve(strict=True)==output.parent and not output.exists()
         and not output.is_symlink() and output!=gate,"fresh separate canonical child output")
    gate.mkdir()
    budget=1800 if args.phase=="build" else 600
    process_dir=gate/"process"
    process_dir.mkdir()
    report=dict(schema="heptatorch.nested-retained-binary.complete-supervised-phase.v1",phase=args.phase,
        status="ENTERED",fixture_sha256=args.fixture_sha256,original_supervisor=SUPERVISOR,
        process_seconds=budget,actual_CPython=True,actual_native=False,actual_Torch=False,
        numeric_qualification=False,full_PyTorch_qualification=False,
        source_inputs=[],complete_retention_errors=[])
    primary=None
    retained=[]
    receipt=None
    argv=None
    child_report_path=output/args.child_report
    try:
        fixture_path=args.fixture.absolute()
        need(fixture_path.resolve(strict=True)==fixture_path
             and fixture_path==root/PREFIX/"fixture-input.json","fixed fixture under isolated candidate prefix")
        fixture_raw,fixture_fact=physical(fixture_path)
        need(fixture_fact["identity"]["sha256"]==args.fixture_sha256,"complete fixture caller digest")
        fixture=decode(fixture_raw)
        need(type(fixture) is dict and fixture.get("schema")=="heptatorch.f64.nested-retained-binary.native-fixture-input.v1"
             and fixture.get("status")=="PENDING_ACTUAL_SOURCE_AND_NATIVE","complete fixed isolated fixture object")
        report["complete_fixture_identity"]=fixture_fact
        retained.append(fixture_fact)
        own_pin=fixture["programs"]["gate"]
        need(own_pin["path"]==PREFIX+"gate.py","fixed own gate role")
        own_raw,own_fact=fixed(root,own_pin)
        need(root/own_pin["path"]==Path(__file__).resolve(strict=True),"actual outer gate is fixed fixture body")
        report["own_pin"]=own_pin
        retained.append(own_fact)
        child_pin=fixture["programs"][args.phase]
        need(child_pin["path"]==PREFIX+args.phase+".py","fixed child phase role")
        child_raw,child_fact=fixed(root,child_pin)
        compile(child_raw,str(root/child_pin["path"]),"exec",dont_inherit=True,optimize=0)
        retained.append(child_fact)
        supervisor_raw,supervisor_fact=fixed(root,SUPERVISOR)
        retained.append(supervisor_fact)
        supervisor=module_from_raw(supervisor_raw,root/SUPERVISOR["path"],"nested_original_process_supervisor")
        interpreter=Path(sys.executable).resolve(strict=True)
        argv=[str(interpreter),"-I","-S","-B",str(root/child_pin["path"]),
              "--fixture-sha256",args.fixture_sha256]
        if args.phase=="build":
            need(type(args.active_native_sha256) is str and len(args.active_native_sha256)==64
                 and all(x in "0123456789abcdef" for x in args.active_native_sha256),
                 "whole active native contract SHA256")
            argv+=["--active-native-sha256",args.active_native_sha256]
            for name in ("base-source","source","compiler","session-linker","runtime-linker","runtime-tool-report"):
                path=getattr(args,name.replace("-","_"))
                need(path is not None,"required actual build input "+name)
                path=path.absolute()
                need(path.resolve(strict=True)==path,"canonical actual build input "+name)
                argv+=["--"+name,str(path)]
        else:
            need(args.build is not None,"complete successful nested build directory")
            build=args.build.absolute()
            need(build.resolve(strict=True)==build and build.is_dir(),"canonical existing nested build")
            need(args.side in ("a","b"),"one actual cold image side")
            argv+=["--build",str(build),"--side",args.side]
            validate_build_directory(build,fixture_fact["identity"],report)
        argv+=["--output",str(output)]
        report["argv"]=argv
        report["source_inputs"]=retained
        receipt=supervisor.execute(argv,process_dir,budget,cwd=root)
        report["complete_supervised_terminal"]=bind_terminal(process_dir,receipt,argv,report)
        require_success(report["complete_supervised_terminal"]["complete_original_receipt"],argv,budget)
        raw,fact=physical(child_report_path)
        result=decode(raw)
        report["complete_child_report"]=dict(fact=fact,value=result)
        need(type(result) is dict and result.get("status")==STATUSES[args.phase],
             "complete successful original child report status")
        validate_child(args.phase,result,args,fixture,fixture_fact["identity"],report)
        report["actual_native"]=args.phase=="run"
        report["actual_native_build_tools"]=args.phase=="build"
        report["status"]="PASS_NESTED_RETAINED_BINARY_SUPERVISED_"+args.phase.upper()
    except BaseException as error:
        primary=error
        report["status"]="FAIL_NESTED_RETAINED_BINARY_SUPERVISED_"+args.phase.upper()
        report["complete_primary"]=error_record(error)
    finally:
        failures=[]
        def retain(stage,action):
            try:
                action()
            except BaseException as error:
                failures.append(error)
                report["complete_retention_errors"].append(dict(stage=stage,exception=error_record(error)))
                if primary is not None:
                    primary.add_note("nested outer gate "+stage+" also failed: "+repr(error))
        def retain_process():
            if argv is not None and (process_dir/"runner.json").is_file():
                bind_terminal(process_dir,receipt,argv,report)
        def retain_child():
            if child_report_path.is_file():
                raw,fact=physical(child_report_path)
                value=decode(raw)
                existing=report.get("complete_child_report")
                need(existing is None or existing==dict(fact=fact,value=value),
                     "entire child report remains unchanged through outer gate")
                report["complete_child_report"]=dict(fact=fact,value=value)
                report["actual_native_reported_by_child"]=value.get("actual_native") if isinstance(value,dict) else None
        def retain_inputs():
            after=[]
            for before in retained:
                unused,fact=physical(Path(before["path"]))
                need(fact==before,"whole original fixed input unchanged "+before["path"])
                after.append(fact)
            report["complete_source_inputs_after"]=after
        retain("original-full-process-receipt-and-streams",retain_process)
        retain("whole-original-child-report",retain_child)
        retain("whole-fixed-input-readback",retain_inputs)
        report["primary_present"]=primary is not None
        if failures:
            report["status"]="FAIL_NESTED_RETAINED_BINARY_COMPLETE_RETENTION"
        try:
            report_fact=save(gate/"report.json",report)
        except BaseException as error:
            if primary is not None:
                primary.add_note("complete outer gate report retention failed: "+repr(error))
                raise primary from error
            raise
    print(json.dumps(dict(status=report["status"],phase=args.phase,
        complete_report=report_fact["identity"],actual_native=report["actual_native"],
        actual_Torch=False,numeric_qualification=False),sort_keys=True),flush=True)
    if primary is not None:
        raise primary
    if failures:
        raise failures[0]

if __name__=="__main__":
    main()
