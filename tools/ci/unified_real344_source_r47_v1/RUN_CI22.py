"""Run the unchanged original21 source pipeline, then the fixed real344 portable source gate."""
import argparse
import ast
import copy
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys
import time
import traceback
import types
import zlib

GROUPS = (("source82", "source82", 82), ("client14", "client14", 14),
          ("canonical_client14", "canonical-client14", 14))
COUNT_KEYS = ("functions", "blocks", "instructions", "external_calls", "unit_count")
SOURCE_ROOT = "tools/current_runtime/source/"
RUNTIME = SOURCE_ROOT + "runtime.hepta"
MANIFEST = SOURCE_ROOT + "manifest.json"
OWNER = SOURCE_ROOT + "units/alpha_f64_partition_r39_v1.hepta"
BUILDER = "tools/current_runtime/build.py"

def need(value, message):
    if not value:
        raise ValueError(message)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def ident(value):
    return {key: value[key] for key in ("bytes", "sha256")}

def unique(pairs):
    result = {}
    for key, value in pairs:
        need(key not in result, "duplicate JSON member")
        result[key] = value
    return result

def parse(raw):
    return json.loads(raw, object_pairs_hook=unique)

def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()

def absolute(value):
    return Path(os.path.abspath(os.fspath(value)))

def relative(name):
    need(type(name) is str, "relative name type")
    path = Path(name)
    need(bool(name) and not path.is_absolute() and ".." not in path.parts
         and "\\" not in name and path.as_posix() == name, "normalized relative path")
    return path

def no_links(path):
    need(path.is_absolute() and not any(p.is_symlink() for p in (path, *path.parents)),
         "absolute non-symlink path")

def read(path, expected=None):
    path = Path(path)
    no_links(path)
    with path.open("rb") as source:
        before = os.fstat(source.fileno())
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1,
             "regular single-link input")
        raw = source.read()
        after = os.fstat(source.fileno())
    current = path.lstat()
    need(all(getattr(before, field) == getattr(after, field) == getattr(current, field)
             for field in ("st_dev", "st_ino", "st_size", "st_mtime_ns", "st_ctime_ns")),
         "stable complete read")
    if expected is not None:
        need(pin(raw) == ident(expected), "whole file identity: " + str(path))
    return raw

def entry(path):
    return dict(path=str(path), **pin(read(path)))

def put(path, value):
    raw = value if isinstance(value, bytes) else encode(value)
    no_links(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as target:
        target.write(raw)
        target.flush()
        os.fsync(target.fileno())
    need(read(path) == raw, "complete output readback")
    return dict(path=str(path), **pin(raw))

def members(root):
    no_links(root)
    need(root.is_dir(), "member directory")
    result = set()
    for path in root.rglob("*"):
        no_links(path)
        mode = path.lstat().st_mode
        need(stat.S_ISDIR(mode) or stat.S_ISREG(mode), "ordinary member")
        if stat.S_ISREG(mode):
            result.add(path.relative_to(root).as_posix())
    return result

def capacity(root):
    value = os.statvfs(root)
    return dict(available_bytes=value.f_bavail * value.f_frsize,
                available_inodes=value.f_favail)

def module(name, body, path):
    result = types.ModuleType(name)
    result.__file__ = str(path)
    sys.modules[name] = result
    exec(compile(body, str(path), "exec"), result.__dict__)
    return result



PASS22 = "PASS_NEW_CI_ORIGINAL21_AND_REAL344_SOURCE_ONLY"

def package(repo, declaration, fixed):
    root=repo/relative(declaration["namespace"])
    need(members(root)==set(declaration["files"]),"complete fixed package membership")
    bodies={name:read(root/relative(name),e)for name,e in declaration["files"].items()}
    for name,b in bodies.items():fixed[str(root/relative(name))]=pin(b)
    return root,bodies

def original_context(repo, declaration, fixed):
    p21,f21=package(repo,declaration,fixed)
    P21=module("_ci22_original21",f21["RUN_CI21.py"],p21/"RUN_CI21.py")
    cfg=parse(f21["INPUTS.json"])
    p18=repo/relative(cfg["original_ci18"]["namespace"])
    cfg18=parse(read(p18/"INPUTS.json",cfg["original_ci18"]["files"]["INPUTS.json"]))
    P18=module("_ci21_original18_readers",read(p18/"RUN_CI18.py",cfg["original_ci18"]["files"]["RUN_CI18.py"]),p18/"RUN_CI18.py")
    p17=repo/relative(cfg18["original_ci17"]["namespace"])
    cfg17=parse(read(p17/"INPUTS.json",cfg18["original_ci17"]["files"]["INPUTS.json"]))
    P17=module("_ci21_original17_readers",read(p17/"RUN_CI17.py",cfg18["original_ci17"]["files"]["RUN_CI17.py"]),p17/"RUN_CI17.py")
    p16=repo/relative(cfg17["original_ci16"]["namespace"])
    cfg16=parse(read(p16/"INPUTS.json",cfg17["original_ci16"]["files"]["INPUTS.json"]))
    P16=module("_ci21_original16_readers",read(p16/"RUN_CI16.py",cfg17["original_ci16"]["files"]["RUN_CI16.py"]),p16/"RUN_CI16.py")
    p15=repo/relative(cfg16["original_ci15"]["namespace"])
    P=module("_ci21_original15_readers",read(p15/"RUN_CI15.py",cfg16["original_ci15"]["files"]["RUN_CI15.py"]),p15/"RUN_CI15.py")
    p18,f18=P.verify_package(repo,cfg["original_ci18"]);p17,f17=P.verify_package(repo,cfg18["original_ci17"])
    p16,f16=P.verify_package(repo,cfg17["original_ci16"]);p15,f15=P.verify_package(repo,cfg16["original_ci15"]);cfg15=parse(f15["INPUTS.json"])
    p13,f13=P.verify_package(repo,cfg15["original_ci13"]);cfg13=parse(f13["INPUTS.json"])
    s17,source17=P.verify_package(repo,cfg17["source"]);s18,source18=P18.verify_source_package(repo,cfg18["source"])
    scode,sfiles=P18.verify_source_package(repo,cfg["source"])
    W=module("_ci21_fixed_portable_source_reader",sfiles["materialize.py"],scode/"materialize.py");scfg=parse(sfiles["INPUTS.json"])
    combined,cb=W.package(repo,scfg["combined"]);release,rb=W.package(repo,scfg["release"])
    for folder,bodies in((p18,f18),(p17,f17),(p16,f16),(p15,f15),(p13,f13),(s17,source17),(s18,source18),(scode,sfiles),(combined,cb),(release,rb)):
        for name,b in bodies.items():fixed[str(folder/relative(name))]=pin(b)
    for declaration in cfg["preserved_workflows"]+[cfg["workflow"]]:
        path=repo/relative(declaration["path"]);fixed[str(path)]=pin(read(path,declaration))

    helper=module("_ci22_original_cgroup_runner",f13["ORIGINAL_CGROUP_RUNNER.py"],p13/"ORIGINAL_CGROUP_RUNNER.py")
    need(pin(f13["ORIGINAL_CGROUP_RUNNER.py"])==cfg["supervisor"]and pin(f13["STAGE_ENTRY.py"])==cfg["observer"],"original cgroup supervisor and observer")
    return dict(P21=P21,P18=P18,P17=P17,P16=P16,P=P,W=W,cfg=cfg,cfg18=cfg18,cfg17=cfg17,cfg16=cfg16,cfg15=cfg15,cfg13=cfg13,
        source17=source17,source18=source18,sfiles=sfiles,cb=cb,rb=rb,helper=helper,p13=p13,p21=p21,f21=f21)

def run_original21(command,repo,out,identity):
    request=put(out/"CI21_COORDINATOR_REQUEST.json",dict(argv=command,cwd=str(repo),stdin=None,identity=identity,
        environment_mode="inherit actual GitHub Actions step environment",all_twenty_one_stage_budgets_unchanged=True,
        coordinator_memory_limit_claimed=False,coordinator_timeout_is_workflow_only=True))
    started=time.time_ns()
    with (out/"CI21.stdout.log").open("xb")as stdout,(out/"CI21.stderr.log").open("xb")as stderr:
        process=subprocess.Popen(command,cwd=repo,stdin=subprocess.DEVNULL,stdout=stdout,stderr=stderr);process.wait()
        stdout.flush();stderr.flush();os.fsync(stdout.fileno());os.fsync(stderr.fileno())
    actual=dict(schema="r47.ci22.unchanged-ci21-coordinator.v1",request=request,command=command,cwd=str(repo),identity=identity,
        started_time_ns=started,finished_time_ns=time.time_ns(),exit_code=process.returncode,output_complete=True,
        stdout=entry(out/"CI21.stdout.log"),stderr=entry(out/"CI21.stderr.log"),original_program_unchanged=True,stage_limits_replaced=False)
    actual["record"]=put(out/"CI21_COORDINATOR_ACTUAL.json",actual)
    return actual

def verify_original21(C,repo,out,identity,process):
    P=C["P"];P21=C["P21"];cfg=C["cfg"];root=out/"ci21";R=parse(read(root/"FINAL_REPORT.json"))
    command=["/usr/bin/python3","-I","-S","-B",str(C["p21"]/"RUN_CI21.py"),"--repository",str(repo),"--output",str(root)]
    need(process["command"]==command and process["exit_code"]==0 and process["output_complete"]and process["identity"]==identity
         and process["cwd"]==str(repo),"actual complete original21 execution")
    actual=parse(P.local_pin(out,process["record"]));need(actual=={k:v for k,v in process.items()if k!="record"},"whole original21 coordinator record")
    request=parse(P.local_pin(out,process["request"]));need(request["argv"]==command and request["identity"]==identity
        and request["cwd"]==str(repo)and request["stdin"]is None and request["all_twenty_one_stage_budgets_unchanged"],"exact original21 request")
    P.local_pin(out,process["stdout"]);P.local_pin(out,process["stderr"])
    need(R["status"]==P21.PASS21 and R["identity"]==identity and len(R["stages"])==21,"all original21 actual outcomes")
    prior,binding=P21.verify_parent18(C["P18"],C["P17"],C["P16"],P,repo,root,cfg,C["cfg18"],C["cfg17"],C["cfg16"],C["cfg15"],C["cfg13"],
        identity,R["original18"]["process"],C["source17"],C["source18"])
    need(binding==R["original18"]and prior["stages"]==R["stages"][:18],"complete original18 recursive verification")
    for declaration,row in zip(cfg["stages"],R["stages"][18:]):
        argv=P.bind_arguments(declaration,repo,root);control=parse(P.local_pin(root,row["control"]))
        need(row["name"]==declaration["name"]and row["status"]=="PASS"and row["actual_execution"]is True,"all three actual portable phases")
        need(control["argv"]==argv and control["cwd"]==str(repo)and control["timeout_seconds"]==180
             and control["memory_max_bytes"]==2147483648 and control["dependencies"]==declaration["dependencies"]
             and control["new_CI_execution"]is True and control["original_job_restarted"]is False,"original phase control")
        P.verify_receipt(row["receipt"],root,argv,180,2147483648,repo,identity)
        proof=P21.verify_phase(P,C["W"],repo,root,cfg,declaration,C["sfiles"],C["cb"],C["rb"])
        need(proof==row["integration"],"complete source phase revalidation")
    need(R["stage_states"]==dict(original18="PASS",**{d["name"]:"PASS"for d in cfg["stages"]})
         and R["source_index"]==R["stages"][-1]["integration"]["source_index"],"final complete original21 endpoint")
    for name in("all_fixed_package_and_workflow_bytes_unchanged","original_eighteen_stage_program_unmodified","all_original14_limits_unchanged"):
        need(R[name]is True,"original21 invariant "+name)
    for name in("compiler_executed","linker_executed","native_executed","Torch_executed","historical_qualification_transferred","original_jobs_restarted"):
        need(R[name]is False,"original21 source-only scope "+name)
    for name in("actual_cold","actual_native","full_SOURCE_admission"):need(R[name]is None,"no original21 native transfer")
    artifacts=P.verify_artifacts(root,R)
    return R,dict(report=entry(root/"FINAL_REPORT.json"),process=process,artifacts=artifacts,original_stage_count=21,
        all_twenty_one_original_receipts_reverified=True,all_complete_source_phase_readers_unchanged=True,source_index=R["source_index"])

def verify_real344(C,M,repo,out,cfg,bodies):
    P=C["P"];root=out/"real344";target=root/"source"
    R=parse(read(root/"REPORT.json"));H=parse(read(root/"HANDOFF.json"))
    S=parse(read(target/"REPORT.json"));SH=parse(read(target/"HANDOFF.json"));I=parse(read(target/"STATIC_SOURCE_INDEX.json"))
    contract=parse(bodies["ENTRY_CONTRACT.json"]);before_index=parse(bodies["controls/PARENT_SOURCE_INDEX.json"]);after_index=parse(bodies["records/STATIC_SOURCE_INDEX.json"])
    base=out/"ci21"/"half-release"/"source"/"candidate";ip=base.parent/"STATIC_SOURCE_INDEX.json";provided=parse(read(ip))
    projection=M.project_index(provided,before_index)
    need(R["status"]==H["status"]==contract["portable_status"]and H["report"]==entry(root/"REPORT.json"),"complete portable real344 execution")
    need(S["status"]==SH["status"]==contract["source_status"]and R["original_source_report"]==SH["report"]==entry(target/"REPORT.json"),"unchanged SOURCE completion")
    need(R["provided_parent_index"]==entry(ip)and R["recorded_parent_index"]==contract["parent_index"]
         and R["parent_locator_projection"]==projection,"exact original21 to original0aac locator projection")
    after_projection=M.project_index(I,after_index)
    need(R["after_locator_projection"]==after_projection and R["source_index"]==H["source_index"]==S["source_index"]==SH["source_index"]
         ==entry(target/"STATIC_SOURCE_INDEX.json"),"complete final110 content and source index")
    need(R["assembly"]==H["assembly"]==S["assembly"]==SH["assembly"]==str(target/"candidate"),"one final assembly")
    need(I["limits"]==cfg["limits"]and {k:I[k]for k in COUNT_KEYS}==contract["counts_after"]==S["counts_after"]
         and I["unit_count"]==64 and len(I["limits"])==14,"all original64/14 and exact final counts")
    before={};after={}
    for group,directory,count in GROUPS:
        before[group]={};after[group]={}
        need(len(I[group])==len(provided[group])==count and set(I[group])==set(provided[group]),"all110 names")
        for n,e in I[group].items():
            path=target/"candidate"/directory/relative(n)
            need(e["path"]==str(path),"exact output locator")
            a=read(path,e);b=read(base/directory/relative(n),provided[group][n])
            need(pin(a)==ident(after_index[group][n])and pin(b)==ident(before_index[group][n]),"whole110 parent and successor")
            if group!="source82":need(a==b,"all28 clients byte-identical")
            before[group][n]=b;after[group][n]=a
    inv=P.packed_json(target,S["full_source_inverse"])
    need(inv["schema"]=="r47.real344.three-order-complete110-inverse.v1"and inv["before_index"]==before_index and inv["after_index"]==I
         and inv["all110_three_orders_equal"]is True and inv["all110_three_inverses_equal"]is True,"complete three-order inverse")
    need([x["order"]for x in inv["orders"]]==[x["order"]for x in inv["final_inverses"]]==contract["orders"],"all three dependency-respecting orders")
    for group,_,count in GROUPS:
        rows=inv["groups"][group];need(len(rows)==count and set(rows)==set(before[group]),"whole inverse membership")
        for n,row in rows.items():
            need(row["before_utf8"].encode()==before[group][n]and row["after_utf8"].encode()==after[group][n]
                 and row["before"]==pin(before[group][n])and row["after"]==pin(after[group][n]),"every original complete inverse body")
    for row in inv["orders"]:
        need(row["all110_inverse"]is True,"order inverse")
        for group,_,_ in GROUPS:
            need(row["all110_before"][group]=={n:pin(b)for n,b in before[group].items()},"order complete parent")
    need(all(x["whole110_inverse"]is True for x in inv["final_inverses"]),"three final manifest inverses")
    need(S["changed_functions"]==sorted(contract["changed_functions"])and S["changed_clients"]==[]
         and S["root_release_unchanged"]==contract["unchanged_root_release"],"five whole functions and original release")
    for key in("all_original64_14_passed","all_original_DAG_ABI_unchanged","all28_clients_unchanged","all110_three_orders_equal","all110_three_inverses_equal"):
        need(S[key]is True,"original SOURCE invariant "+key)
    need(R["actual_source"]is True and R["all110_output_content_equals_frozen_source"]is True and R["all344_original_identities_preserved"]is True,"portable source scope")
    for value in(R,S):
        for key in("compiler_executed","native_executed","Torch_executed","old_native_qualification_transferred"):need(value[key]is False,"no native transfer "+key)
        for key in("actual_cold","actual_native"):need(value[key]is None,"no cold/native inferred")
    need(S["original344_cases"]==344 and S["low224_dispatch_cases"]==224 and S["high120_backward_model_count"]==360
         and S["high120_model_controls"]==4733,"unchanged model populations")
    units=parse(P.local_pin(target,S["all64_abi_dag"]))
    need(len(units["units"])==64 and units["limits"]==cfg["limits"],"whole unit ABI/DAG proof")
    proofs={}
    def walk(value):
        if isinstance(value,dict):
            if value.get("codec")=="zlib"and {"file","decoded"}<=set(value):
                P.packed_json(target,value);proofs[value["file"]["path"]]=value
            elif {"path","bytes","sha256"}<=set(value):
                p=Path(value["path"])
                if p.is_absolute()and root in p.parents:read(p,value)
            for child in value.values():walk(child)
        elif isinstance(value,list):
            for child in value:walk(child)
    walk(R);walk(H);walk(S);walk(SH)
    need(read(root/"controls"/"SOURCE.py")==bodies["controls/SOURCE.py"],"complete original SOURCE unchanged")
    for group,directory,_ in GROUPS:
        for n,b in before[group].items():need(read(base/directory/relative(n))==b,"all110 parent inputs unchanged")
    return dict(report=entry(root/"REPORT.json"),original_source_report=entry(target/"REPORT.json"),source_index=entry(target/"STATIC_SOURCE_INDEX.json"),
        assembly=str(target/"candidate"),all110_input_output_and_inverse_bytes_read=True,all_three_orders_preserved=True,
        all_original64_and14_preserved=True,original344_case_identities_preserved=True,packed_proofs=proofs,actual_cold=None,actual_native=None)

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--repository",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);args=ap.parse_args()
    need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"invoke python3 -I -S -B")
    repo,out,code=absolute(args.repository),absolute(args.output),absolute(__file__).parent
    for p in(repo,out,code):no_links(p)
    need(repo.is_dir()and not out.exists()and out!=repo and repo not in out.parents and out not in repo.parents,"fresh output outside checkout")
    out.mkdir(parents=True);fixed={}
    result=dict(schema="r47.ci22.original21-plus-real344-source.v1",status="PREPARING",stages=[],started_time_ns=time.time_ns(),
        new_CI_execution=True,original_jobs_restarted=False,historical_qualification_transferred=False,
        compiler_executed=False,linker_executed=False,native_executed=False,Torch_executed=False,actual_cold=None,actual_native=None)
    try:
        lock=parse(read(code/"LOCK.json"));manifest=parse(read(code/"PACKAGE_MANIFEST.json",lock["manifest"]))
        need(members(code)==set(manifest["files"])|{"LOCK.json","PACKAGE_MANIFEST.json"},"complete CI22 package")
        for n,e in manifest["files"].items():
            b=read(code/relative(n),e);fixed[str(code/relative(n))]=pin(b)
            if n.endswith(".py"):ast.parse(b,filename=n)
        need(pin(read(code/"RUN_CI22.py"))==lock["entry"],"fixed CI22 entry")
        cfg=parse(read(code/"INPUTS.json"));need(cfg["stage_count"]==22 and cfg["original_stage_count"]==21
            and len(cfg["stages"])==1 and cfg["stage_budget_sum_seconds"]==4260 and cfg["workflow_timeout_minutes"]==75,"additive single original-budget stage")
        fixed[str(code/"LOCK.json")]=pin(read(code/"LOCK.json"));fixed[str(code/"PACKAGE_MANIFEST.json")]=pin(read(code/"PACKAGE_MANIFEST.json"))
        identity={k:os.environ.get(v,"")for k,v in(("run_id","GITHUB_RUN_ID"),("run_attempt","GITHUB_RUN_ATTEMPT"),("commit","GITHUB_SHA"),("workflow","GITHUB_WORKFLOW"),("repository","GITHUB_REPOSITORY"))}
        need(re.fullmatch("[0-9]+",identity["run_id"])and re.fullmatch("[0-9]+",identity["run_attempt"])
            and re.fullmatch("[0-9a-f]{40}",identity["commit"])and identity["repository"]=="TrillionniumFoundation/HeptaTorch","actual GitHub identity")
        head=subprocess.run(["/usr/bin/git","-C",str(repo),"rev-parse","HEAD"],capture_output=True,timeout=15,check=True)
        need(not head.stderr and head.stdout.decode().strip()==identity["commit"],"actual checkout commit")
        need(Path("/sys/fs/cgroup/cgroup.controllers").is_file(),"cgroup v2")
        sudo=subprocess.run(["/usr/bin/sudo","-n","true"],capture_output=True,timeout=10);need(sudo.returncode==0,"bounded systemd runner")
        result["identity"]=identity
        C=original_context(repo,cfg["original_ci21"],fixed);P=C["P"]
        source,bodies=package(repo,cfg["source"],fixed);M=module("_ci22_original_real344",bodies["materialize.py"],source/"materialize.py")
        contract=parse(bodies["ENTRY_CONTRACT.json"]);declaration=cfg["stages"][0]
        need(C["cfg"]["stage_budget_sum_seconds"]==4080 and C["cfg"]["workflow_timeout_minutes"]==72
             and C["cfg"]["limits"]==cfg["limits"]and len(cfg["limits"])==14,"unchanged all parent budgets and limits")
        need(declaration["timeout_seconds"]==180 and declaration["memory_max_bytes"]==2147483648
             and declaration["expected_status"]==contract["portable_status"]and declaration["dependencies"]==["original21"],"original added source profile")
        need(pin(bodies["records/STATIC_SOURCE_INDEX.json"])==ident(contract["expected_source_index"])
             and pin(bodies["controls/PARENT_SOURCE_INDEX.json"])==C["cfg"]["expected_source_index"]==contract["parent_index"],"explicit frozen0aac to7f855 endpoints")
        for d in(cfg["workflow"],C["cfg"]["workflow"]):
            p=repo/relative(d["path"]);fixed[str(p)]=pin(read(p,d))
        preserved=parse(read(code/"PRESERVED_ORIGINAL21.json"))
        need(preserved["whole_run_utf8"].encode()==C["f21"]["RUN_CI21.py"]and preserved["whole_inputs_utf8"].encode()==C["f21"]["INPUTS.json"]
             and preserved["whole_workflow_utf8"].encode()==read(repo/relative(C["cfg"]["workflow"]["path"]),C["cfg"]["workflow"])
             and preserved["old_file_edits"]==[]and preserved["added_stages"]==cfg["stages"],"whole original21 control preservation")
        put(out/"INPUTS.json",read(code/"INPUTS.json"));put(out/"RESOURCE_BINDINGS.json",dict(original_stage_count=21,original_budget_sum_seconds=4080,
            added_stage=declaration,all_stage_budget_sum_seconds=4260,workflow_timeout_minutes=75,original_workflow_timeout_minutes=72,no_stage_budget_replaced_by_job_timeout=True))
        parent_pass=False
        try:
            command=["/usr/bin/python3","-I","-S","-B",str(C["p21"]/"RUN_CI21.py"),"--repository",str(repo),"--output",str(out/"ci21")]
            process=run_original21(command,repo,out,identity);previous,binding=verify_original21(C,repo,out,identity,process)
            result["original21"]=binding;result["stages"]=previous["stages"];parent_pass=True
        except BaseException as e:
            result["original21_error"]=dict(type=type(e).__name__,text=str(e),traceback=traceback.format_exc())
            result["stages"]=[dict(name="original-stage-"+str(i+1),status="UNACCEPTED_PARENT_CHAIN")for i in range(21)]
            if(out/"ci21"/"FINAL_REPORT.json").is_file():result["unaccepted_original21_report"]=entry(out/"ci21"/"FINAL_REPORT.json")
        row=dict(name=declaration["name"],status="PREPARING",dependencies=["original21"],timeout_seconds=180,memory_max_bytes=2147483648,actual_execution=False)
        try:
            if not parent_pass:row["status"]="SKIPPED_DEPENDENCY"
            else:
                argv=P.bind_arguments(declaration,repo,out)
                row["control"]=put(out/"controls"/(declaration["name"]+".json"),dict(name=declaration["name"],argv=argv,stdin=None,cwd=str(repo),
                    timeout_seconds=180,memory_max_bytes=2147483648,script=entry(source/"materialize.py"),dependencies=["original21"],
                    original_job_restarted=False,new_CI_execution=True))
                row["actual_execution"]=True
                receipt,actual=C["helper"].run_bounded(declaration["name"],argv,None,180,2147483648,repo,out,C["p13"],identity)
                row.update(receipt=receipt,exit_code=actual["exit_code"])
                P.verify_receipt(receipt,out,argv,180,2147483648,repo,identity)
                row["integration"]=verify_real344(C,M,repo,out,cfg,bodies);row["status"]="PASS"
        except BaseException as e:row.update(status="FAIL",error=dict(type=type(e).__name__,text=str(e),traceback=traceback.format_exc()))
        finally:
            row["finished_time_ns"]=time.time_ns();result["stages"].append(row);put(out/"stage-results"/(declaration["name"]+".json"),row)
        need(len(result["stages"])==22,"all22 dispositions")
        result["status"]=PASS22 if parent_pass and row["status"]=="PASS"else"FAIL_NEW_CI_ORIGINAL21_OR_REAL344"
        if result["status"]==PASS22:result["source_index"]=row["integration"]["source_index"]
        for p,e in fixed.items():read(Path(p),e)
        result.update(original_twenty_one_stage_program_unmodified=True,all_fixed_inputs_unchanged=True,all_original14_limits_unchanged=True)
    except BaseException as e:result.update(status="FAIL_NEW_CI22_PREPARATION_OR_COLLECTION",error=dict(type=type(e).__name__,text=str(e),traceback=traceback.format_exc()))
    finally:
        result["finished_time_ns"]=time.time_ns()
        try:
            rows=[dict(relative_path=n,**entry(out/relative(n)))for n in sorted(members(out))if n not in("FINAL_REPORT.json","ARTIFACT_INDEX.json")]
            result["artifacts"]=put(out/"ARTIFACT_INDEX.json",dict(schema="r47.ci22.complete-output-index.v1",files=rows,file_count=len(rows),
                total_bytes=sum(x["bytes"]for x in rows),excludes=["ARTIFACT_INDEX.json","FINAL_REPORT.json"],includes_failures=True,raw_outputs_preserved=True))
        except BaseException as e:result.update(status="FAIL_NEW_CI22_ARTIFACT_COLLECTION",collection_error=dict(type=type(e).__name__,text=str(e),traceback=traceback.format_exc()))
        rp=put(out/"FINAL_REPORT.json",result);print(json.dumps(dict(status=result["status"],report=rp,stage_dispositions=len(result["stages"]),native_executed=False),sort_keys=True),flush=True)
    return 0 if result["status"]==PASS22 else 1
if __name__=="__main__":raise SystemExit(main())
