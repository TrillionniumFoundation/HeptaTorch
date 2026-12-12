"""Resume only the three failed original35 groups; preserve all original predicates."""
import argparse,ast,copy,fcntl,gzip,hashlib,importlib.util,json,lzma,stat,sys,time,traceback
from pathlib import Path

def sha(raw):return hashlib.sha256(raw).hexdigest()
def need(ok,label):
    if not ok:raise AssertionError(label)
def dump(path,value):
    data=(json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
    Path(path).write_bytes(data);return dict(path=str(path),bytes=len(data),sha256=sha(data))
def module(path,name,bind):
    raw=bind(path);spec=importlib.util.spec_from_file_location(name,path)
    m=importlib.util.module_from_spec(spec);sys.modules[name]=m
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def tool_text(value):
    if isinstance(value,str):return value
    need(isinstance(value,dict)and not value.get("isError"),"original successful MCP read")
    parts=[x["text"]for x in value["content"]if x["type"]=="text"]
    need(len(parts)==1,"one original H JSON text");return parts[0]
def authority(value,job,exit_code,require_launch=True):
    if "terminal_raw"in value:
        status=json.loads(value["terminal_raw"])
        pages=value.get("output_pages_raw")
        if pages is None:pages=[value["output_raw"]]
        request=value.get("request")
        launch=json.loads(value["launch_raw"])if"launch_raw"in value else None
    else:
        status=json.loads(tool_text(value["status"]));pages=[tool_text(value["output"])]
        request=value["launch_args"];launch=json.loads(tool_text(value["launch"]))
    need(not require_launch or launch is not None,"original launch evidence required")
    if launch is not None:need(launch["job"]["id"]==job and launch["job"]["launch_error"]is None,"original launched task identity")
    else:need(request is not None and request["job_id"]==job,"preserved original durable request identity")
    need(status["job_id"]==job and status["state"]==("succeeded"if exit_code==0 else"failed")
         and type(status["exit_code"])is int and status["exit_code"]==exit_code,"actual prior H terminal identity")
    need(all(status.get(k)is True for k in("output_complete","output_durable","terminal_publication_confirmed")),"confirmed durable H terminal")
    need(all(status.get(k)is False for k in("timed_out","cancelled")),"no timeout or cancellation")
    streams={}
    for stream in("stdout","stderr"):
        at=0;whole=b""
        for encoded in pages:
            row=json.loads(tool_text(encoded))
            need(row["job_id"]==job,"all original H pages belong to exact job")
            v=row[stream];data=bytes.fromhex(v["bytes_hex"])
            need(data==v["text"].encode()and v["offset"]==at and v["next_offset"]==at+len(data),"whole H text/hex and contiguous bytes")
            need(v["size"]==status["log_bytes"][stream]["stored"],"page total size equals terminal")
            at=v["next_offset"];whole+=data
            need(v["eof"]==(at==v["size"]),"exact H EOF cursor")
        need(status["log_synced"][stream]is True and status["log_truncated"][stream]is False
             and status["log_errors"][stream]is None,"complete untruncated durable stream")
        need(at==status["log_bytes"][stream]["stored"]==status["log_bytes"][stream]["seen"],"whole H stream denominator")
        streams[stream]=whole
    need(not streams["stderr"],"prior/source H stderr must be empty")
    return status,streams,request
def inverse(before,after,edits):
    candidate=before
    for e in edits:
        a=e["before"].encode();b=e["after"].encode();n=e["count"]
        need(type(n)is int and n>0 and a!=b and candidate.count(a)==n,"whole forward edit occurrence")
        candidate=candidate.replace(a,b,n)
    need(candidate==after,"entire forward module")
    for e in reversed(edits):
        a=e["before"].encode();b=e["after"].encode();n=e["count"]
        need(candidate.count(b)==n,"whole inverse edit occurrence");candidate=candidate.replace(b,a,n)
    need(candidate==before,"entire module inverse")
    return True

def admit(g,here,expected):
    inputs=g["Inputs"]();raw=inputs.bind(here/"source-contract.json",expected);c=json.loads(raw)
    need(c["schema"]=="heptatorch.original35.three-selected-continuation-source.v1","explicit finite continuation")
    need(c["selected"]==["original76","sum32","resource7"]and c["new_resource_suites"]==["r4","backward"],"only failed groups")
    need(c["stage_budgets"]=={k:g["SUITE_TIMEOUT_SECONDS"][k]for k in c["selected"]}=={"original76":900,"sum32":3600,"resource7":1200},"all original execution budgets")
    need((g["SOURCE"],g["IMAGE"],g["FUNCTIONS"],g["UNITS"])==
         (c["source_sha256"],c["native_sha256"],1247,25),"same frozen 1247 source and image")
    for name,row in c["local_inputs"].items():
        p=here/name;b=inputs.bind(p,row["sha256"])
        need(len(b)==row["bytes"]and stat.S_IMODE(p.stat().st_mode)==row["mode"],"complete local bytes/mode")
    for p,row in c["external_inputs"].items():
        b=inputs.bind(Path(p),row["sha256"])
        need(len(b)==row["bytes"]and stat.S_IMODE(Path(p).stat().st_mode)==row["mode"],"complete prerequisite bytes/mode")
    d=json.loads(inputs.bind(here/"framework-derivation.json"))
    for row in d["files"]:
        before=inputs.bind(here/row["before"],row["original_sha256"])
        after=inputs.bind(here/row["after"],row["derived_sha256"])
        inverse(before,after,row["edits"])
    old=inputs.bind(Path(c["original_coordinator"]),c["original_coordinator_sha256"])
    new=inputs.bind(here/"run.py")
    old_defs={x.name:ast.get_source_segment(old.decode(),x)for x in ast.parse(old).body if isinstance(x,(ast.FunctionDef,ast.ClassDef))}
    new_defs={x.name:ast.get_source_segment(new.decode(),x)for x in ast.parse(new).body if isinstance(x,(ast.FunctionDef,ast.ClassDef))}
    need(old_defs.keys()==new_defs.keys()and [k for k in old_defs if old_defs[k]!=new_defs[k]]==["main"],"all old validators, fixtures, constructors and numerical code remain byte-identical")
    for name in("qualify_legacy","qualify_sum32","qualify_resource7","Inputs"):
        need((old_defs[name]+"\n").encode()==inputs.bind(here/"original-functions"/(name+".py")),"original complete validator extraction")
    for key in("legacy","resource"):
        item=c["source_prerequisites"][key];v=json.loads(inputs.bind(Path(item["authority"]),item["authority_sha256"]))
        _,streams,_=authority(v,item["job_id"],0);observed=json.loads(streams["stdout"])
        report_raw=inputs.bind(Path(item["report"]),item["report_sha256"]);report=json.loads(report_raw)
        need(observed["report_sha256"]==sha(report_raw)and observed["report_bytes"]==len(report_raw)
             and observed["status"]==report["status"]==item["status"],"actual source report emitted by exact successful H task")
        need(report["native_executed"]is False and report["Torch_executed"]is False,"SOURCE is not native qualification")
        sc=json.loads(inputs.bind(Path(item["contract"]),item["contract_sha256"]))
        need(report["source_contract_sha256"]==item["contract_sha256"]
             and sc["native_sha256"]==c["native_sha256"]and sc["source_sha256"]==c["source_sha256"],"same fixed source contracts")
    before=json.loads(inputs.bind(Path(c["old_qualification"]),c["old_qualification_sha256"]))
    need(before["status"]=="FAIL"and before["actual_build_sha256"]==c["build_sha256"]
         and before["source_sha256"]==c["source_sha256"]and before["native_sha256"]==c["native_sha256"],"preserved old actual failure")
    suites=before["suites"]
    need([x["name"]for x in suites]==list(g["GROUPS"])and len(suites)==35,"original complete 35 denominator")
    bad=[x["name"]for x in suites if x["status"]!="PASS"or x["qualified"]is not True]
    need(bad==c["selected"],"exact three original failed groups only")
    passed=[x for x in suites if x["name"]not in bad]
    need(len(passed)==32 and sum(x["cases"]for x in passed)==16250,"32 completed prior groups preserved")
    prior=[]
    for row in passed:
        r=row["original_report"];p=Path(c["old_native"])/r["path"]
        b=inputs.bind(p,r["sha256"]);need(len(b)==r["bytes"],"complete prior actual report")
        prior.append(dict(name=row["name"],cases=row["cases"],report=dict(path=str(p),bytes=len(b),sha256=sha(b))))
    a=json.loads(inputs.bind(here/"evidence/bcb6-actual-authority-raw-v1.json"))
    authority(a,"1a2685259d5-10ced-bcb6",1,require_launch=False)
    ref=json.loads(inputs.bind(Path(c["reference_inspection"]),c["reference_inspection_sha256"]))
    need(ref["status"]=="PASS_READONLY_INPUT_CENSUS"and len(ref["frozen_reference_files"])==113,"full original Sum32 reference census")
    for row in ref["frozen_reference_files"]:
        p=Path(row["path"]);b=inputs.bind(p,row["sha256"])
        need(len(b)==row["bytes"]and stat.S_IMODE(p.stat().st_mode)==row["mode"],"unchanged fixed reference full bytes/mode")
    built=g["current_profile"].admit_build(Path(c["build_directory"]),inputs.bind,c["build_sha256"])
    need(len(built["units"])==25 and built["source_sha256"]==c["source_sha256"]and built["native_sha256"]==c["native_sha256"],"same actual complete cold build")
    return c,inputs,dict(status="PASS_SELECTED_CONTINUATION_SOURCE_AND_FIXED_INPUTS_ONLY",old32_reports=prior,
         old32_reexecuted=False,old206_reexecuted=False,F64_reexecuted=False,old35_failed_report_preserved=True,
         original_resource_r3_reexecuted=False,original_numerical_predicates_unchanged=True,
         original_stage_budgets=c["stage_budgets"],reference_files=113,unchanged_original_functions=len(old_defs)-1,
         candidate_source_sha256=c["source_sha256"],candidate_native_sha256=c["native_sha256"],
         actual_build_sha256=c["build_sha256"],SOURCE_receipts_bound=["c891","cfaf"])

def validate_receipt(r):
    need(r["started"]is True and r["exit_code"]==0 and r["stdout_EOF"]is True and r["stderr_EOF"]is True
         and r["stderr_bytes"]==0 and not r.get("timed_out")and not r.get("forced_cleanup")
         and not r.get("cleanup_errors")and not r.get("execution_error")and not r.get("error")
         and not r.get("running_descendants_after_cleanup"),"all original complete successful runner predicates")
def make_commands(c,here,out):
    common=["--build-directory",c["build_directory"],"--expected-build-sha256",c["build_sha256"]]
    shared=Path(c["old_native"])/"references/original-sum-inputs"
    py=[sys.executable,"-I","-S","-B"]
    return {
        "original76":py+[str(here/"legacy/tests/current_runtime_legacy/run.py"),*common,"--output",str(out/"original76")],
        "sum32":py+[str(here/"legacy/tests/current_runtime_legacy/sum32.py"),*common,
            "--original-source",str(shared/"original32-source"),"--parent-source",str(shared/"parent-native32-source"),
            "--reference-source",str(shared/"reference32-source"),"--reference",str(shared/"reference32/actual.json"),
            "--output",str(out/"sum32")],
        "resource7":py+[str(here/"resources/qualify.py"),*common,"--repository",c["prepared_root"],
             "--suite","failed-r4-backward","--output",str(out/"resource-new4")]}

class ResourceDirectories:
    def __init__(self,old,new):self.old=old;self.new=new
    def __truediv__(self,name):
        need(name in("r4","backward","r3"),"explicit original resource directory map")
        return(self.old if name=="r3"else self.new)/name

def complete_resource(g,c,here,out,new,inputs):
    old=json.loads(inputs.bind(Path(c["old_resource_report"]),c["old_resource_report_sha256"]))
    need(new["status"]=="PASS_SELECTED_RESOURCES"and new["selected_suites"]==["r4","backward"]
         and new["cases"]==4 and new["failures"]==[],"exact newly executed four resource cases")
    old_rows=[x for x in old["suites"]if x["suite"]=="r3"]
    need(len(old_rows)==1 and old_rows[0]["status"]=="PASS"and old_rows[0]["cases"]==3,"three prior actual resources")
    for proof in(old,new):
        for path,row in proof["inputs"].items():
            raw=inputs.bind(Path(path),row["sha256"])
            need(len(raw)==row["bytes"]and stat.S_IMODE(Path(path).stat().st_mode)==row["mode"],"all resource input bytes and modes unchanged")
    joined=copy.deepcopy(new);joined["suites"].append(copy.deepcopy(old_rows[0]))
    joined.update(status="PASS_CURRENT_RESOURCE7",selected_suites=["r4","backward","r3"],cases=7,
        frames=sum(x["frames"]for x in joined["suites"]),checks=sum(x["checks"]for x in joined["suites"]))
    joined["execution_history"]=dict(schema="heptatorch.original35.resource7.explicit-partial-continuation.v1",
        prior_r3_report=dict(path=c["old_resource_report"],sha256=c["old_resource_report_sha256"]),
        new_four_report=str(out/"resource-new4/report.json"),prior_r3_reexecuted=False,
        same_actual_build_sha256=c["build_sha256"],old_failure_rewritten=False)
    counts=g["qualify_resource7"](joined,c["build_sha256"],ResourceDirectories(
        Path(c["old_native"])/"resource7",out/"resource-new4"),inputs)
    dump(out/"resource7-combined-actual-history.json",joined)
    return counts

def domain_readback(c,here,out,inputs):
    dom=module(here/"resources/resource_domain.py","selected_resource_domain_readback",inputs.bind)
    expected=json.loads(inputs.bind(Path(c["resource_source_root"])/"complete-source-domain-proof.json"))
    totals=[];count=0;owner_bytes=0
    for name in("r4","backward"):
        root=out/"resource-new4"/name
        report=json.loads(inputs.bind(root/"actual/report.json"))
        proof=json.loads(inputs.bind(root/"adaptation/source-bindings.json"))
        for row in proof["edits"]:
            raw=inputs.bind(Path(row["original_path"]),row["original_sha256"])
            after=inputs.bind(root/"adaptation"/row["derived_path"],row["derived_sha256"])
            edits=[dict(before=bytes.fromhex(x["before_hex"]).decode(),after=bytes.fromhex(x["after_hex"]).decode(),count=x["count"])for x in row["edits"]]
            inverse(raw,after,edits)
        observer=module(root/"adaptation/owner_view05.py","selected_resource_observer_"+name,inputs.bind)
        record=json.loads(inputs.bind(root/"adaptation/actual-public-saved-domain-observations.json"))
        need(record["status"]=="ACTUAL_COMMITTED_DOMAIN_OBSERVATIONS"and record["source_proof"]==expected
             and record["original_snapshot_verifier_executed_before_each_observation"]is True
             and record["extra_native_commands"]==0 and record["original_budget_or_reference_edits"]is False,"actual complete source-domain history")
        seen=[]
        for case in report["cases"]:
            folder=root/"actual"/case["name"]
            for event in case["snapshots"]:
                owner=event["owner"];arch=inputs.bind(folder/owner["path"],owner["archive_sha256"])
                z=lzma.LZMADecompressor();raw=z.decompress(arch,max_length=owner["bytes"]+1)
                need(z.eof and not z.unused_data and len(raw)==owner["bytes"]and sha(raw)==owner["sha256"],"complete single Owner XZ and full SHA")
                snapraw=gzip.decompress(inputs.bind(folder/event["snapshot_file"]))
                need(sha(snapraw)==event["snapshot_sha256"],"complete original snapshot canonical hash")
                snap=json.loads(snapraw);decoded=observer.decode_owner(raw,snap["pointer"])
                need(observer.canonical(decoded)==snapraw,"all 84Q/table fields decoded again from original entire Owner")
                need(observer.verify_snapshot(decoded)==event["result"],"all original Owner verifier predicates replayed")
                seen.append(dom.snapshot_facts(raw,decoded));count+=1;owner_bytes+=len(raw)
        need(seen==record["observations"]and len(seen)==record["complete_observation_count"]>0,"every actual committed source-domain snapshot in original order")
        totals.append(dict(suite=name,observations=len(seen),whole_source_inverse_checked=True))
    return dict(status="PASS_COMPLETE_ACTUAL84Q_PUBLIC_SAVED_DOMAIN_READBACK",observations=count,
                owner_bytes=owner_bytes,suites=totals,native_commands_executed=0,numerical_expectations_modified=False)

def run(g,path,argv=None):
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--expected-source-contract-sha256",required=True)
    ap.add_argument("--output",type=Path,required=True);ap.add_argument("--source-only",action="store_true")
    ap.add_argument("--source-report",type=Path);ap.add_argument("--expected-source-report-sha256")
    ap.add_argument("--source-authority",type=Path);ap.add_argument("--expected-source-authority-sha256")
    ap.add_argument("--source-job-id")
    a=ap.parse_args(argv);need(not sys.flags.optimize,"all original assertions remain enabled")
    here=path.parent;out=a.output.resolve();need(not out.exists(),"one exclusive new execution directory")
    out.mkdir(parents=True,exist_ok=False);report=dict(schema="heptatorch.original35.three-selected-continuation.v1",
        status="RUNNING",native_executed=False,Torch_executed=False,compiler_executed=False,
        all35_single_execution_claimed=False,historical_failures_rewritten=False,old32_reexecuted=False,
        old206_reexecuted=False,F64_reexecuted=False,old_r3_reexecuted=False,rows=[],failures=[])
    inputs=None
    try:
        c,inputs,source=admit(g,here,a.expected_source_contract_sha256)
        report.update(source=source,source_contract_sha256=a.expected_source_contract_sha256,
             source_sha256=c["source_sha256"],native_sha256=c["native_sha256"],actual_build_sha256=c["build_sha256"])
        if a.source_only:
            commands=make_commands(c,here,out)
            need(list(commands)==c["selected"]and all(v[:4]==[sys.executable,"-I","-S","-B"]for v in commands.values()),"original isolated interpreter flags")
            need("--references"not in commands["original76"]and "--suite"in commands["resource7"]
                 and commands["resource7"][commands["resource7"].index("--suite")+1]=="failed-r4-backward","original archive recovery and failed-only resource selection")
            report.update(status="PASS_SELECTED_CONTINUATION_SOURCE_ONLY",launch_plan=commands,
                          source_check_native_executions=0,source_check_Torch_executions=0)
        else:
            need(all((a.source_report,a.expected_source_report_sha256,a.source_authority,a.expected_source_authority_sha256,a.source_job_id)),"mandatory actual new source gate")
            sr=inputs.bind(a.source_report,a.expected_source_report_sha256);source_report=json.loads(sr)
            _,streams,_=authority(json.loads(inputs.bind(a.source_authority,a.expected_source_authority_sha256)),a.source_job_id,0)
            emitted=json.loads(streams["stdout"].splitlines()[-1])
            need(emitted["report_sha256"]==sha(sr)and emitted["report_bytes"]==len(sr)
                 and source_report["status"]=="PASS_SELECTED_CONTINUATION_SOURCE_ONLY"
                 and source_report["source_contract_sha256"]==a.expected_source_contract_sha256,"unique actual source gate emitted complete matching report")
            commands=make_commands(c,here,out)
            for name,command in commands.items():
                execution=out/(name+"-execution");execution.mkdir()
                row=dict(name=name,status="RUNNING",qualified=False,argv=command,timeout_seconds=c["stage_budgets"][name])
                report["rows"].append(row);dump(out/"report.json",report)
                print(json.dumps(dict(suite=name,status="RUNNING")),flush=True)
                try:
                    with Path(c["oracle_lock"]).open("a+b")as lock:
                        at=time.monotonic();fcntl.flock(lock.fileno(),fcntl.LOCK_EX)
                        row["oracle_lock_wait_seconds"]=time.monotonic()-at
                        receipt=g["execute"](command,execution,c["stage_budgets"][name])
                    row["runner"]=receipt;validate_receipt(receipt)
                    directory=out/("resource-new4"if name=="resource7"else name)
                    data=inputs.bind(directory/"report.json");actual=json.loads(data)
                    report["native_executed"]=report["native_executed"]or actual.get("native_executed")is True
                    row["actual_report"]=dict(path=str(directory/"report.json"),bytes=len(data),sha256=sha(data))
                    need(actual["source_sha256"]==c["source_sha256"]and actual["native_sha256"]==c["native_sha256"],"actual same fixed source and ELF")
                    if name=="original76":counts=g["qualify_legacy"](actual,c["build_sha256"])
                    elif name=="sum32":counts=g["qualify_sum32"](actual,c["build_sha256"])
                    else:
                        counts=complete_resource(g,c,here,out,actual,inputs)
                        readback=domain_readback(c,here,out,inputs);dump(out/"resource-domain-physical-readback.json",readback)
                        row["actual84Q_domain"]=readback
                    row.update(status="PASS",qualified=True,**counts)
                except BaseException as error:
                    row.update(status="FAIL",error=repr(error),traceback=traceback.format_exc())
                    report["failures"].append(dict(group=name,error=repr(error)))
                dump(out/"report.json",report)
                print(json.dumps(dict(suite=name,status=row["status"])),flush=True)
            report["status"]="PASS_SELECTED_ORIGINAL76_SUM32_AND_RESOURCE7_CONTINUATION"if not report["failures"]else"FAIL"
            if report["status"].startswith("PASS"):
                need([r["cases"]for r in report["rows"]]==[76,32,7],"full original three-group denominator")
                report.update(newly_executed_cases=112,previous_resource_cases_read_back=3,
                    selected_cases_qualified=115,old32_completed_cases=16250,composite_case_denominator=16365,
                    qualification_scope="Three failed groups on same exact1247 image; prior32 are immutable bound actual history, not rerun or replaced.")
    except BaseException as error:
        report.update(status="FAIL",error=repr(error),traceback=traceback.format_exc())
    finally:
        if inputs is not None:
            errors=inputs.recheck();report.update(input_recheck_errors=errors,all_inputs_unchanged=not errors,inputs=inputs.records)
            if errors:report["status"]="FAIL"
        info=dump(out/"report.json",report)
    print(json.dumps(dict(status=report["status"],report_path=info["path"],report_bytes=info["bytes"],report_sha256=info["sha256"])),flush=True)
    return int(not report["status"].startswith("PASS_"))
