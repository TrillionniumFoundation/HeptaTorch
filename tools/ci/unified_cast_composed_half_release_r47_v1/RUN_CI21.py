"""Execute unchanged eighteen source stages and three portable half-source phases.
All original resource profiles and source programs remain fixed.
"""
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


PASS21 = "PASS_NEW_CI_ORIGINAL18_AND_PORTABLE_HALF_RELEASE_SOURCE_ONLY"
def verify_parent18(P18,P17,P16,P,repo,out,cfg,cfg18,cfg17,cfg16,cfg15,cfg13,identity,process,source17,source18):
    root=out/"ci18";report=parse(read(root/"FINAL_REPORT.json"))
    command=["/usr/bin/python3","-I","-S","-B",str(repo/relative(cfg["original_ci18"]["namespace"])/"RUN_CI18.py"),"--repository",str(repo),"--output",str(root)]
    need(process["command"]==command and process["exit_code"]==0 and process["output_complete"]
         and process["identity"]==identity and process["cwd"]==str(repo),"actual unchanged CI18 coordinator")
    actual=parse(P.local_pin(out,process["record"]))
    need(actual=={k:v for k,v in process.items()if k!="record"},"whole CI18 coordinator record")
    request=parse(P.local_pin(out,actual["request"]))
    need(request["argv"]==command and request["identity"]==identity and request["cwd"]==str(repo)
         and request["stdin"]is None and request["all_eighteen_stage_budgets_unchanged"],"actual CI18 coordinator request")
    P.local_pin(out,actual["stdout"]);P.local_pin(out,actual["stderr"])
    need(report["status"]==cfg["original_ci18"]["expected_status"]and report["identity"]==identity,"original18 terminal identity")
    declarations=cfg13["stages"]+cfg15["stages"]+cfg16["stages"]+cfg17["stages"]+cfg18["stages"]
    stages=report["stages"]
    need(len(stages)==18 and [v["name"]for v in stages]==[v["name"]for v in declarations]
         and all(v["status"]=="PASS"for v in stages),"eighteen actual dispositions")
    previous,binding=P18.verify_parent17(P17,P16,P,repo,root,cfg18,cfg17,cfg16,cfg15,cfg13,identity,report["original17"]["process"],source17)
    need(binding==report["original17"]and previous["stages"]==stages[:17],"whole original17 independent replay")
    declaration,row=cfg18["stages"][0],stages[17];argv=P.bind_arguments(declaration,repo,root)
    control=parse(P.local_pin(root,row["control"]))
    need(control["argv"]==argv and control["cwd"]==str(repo)and control["timeout_seconds"]==180
         and control["memory_max_bytes"]==2147483648 and control["dependencies"]==["original17"]
         and control["new_CI_execution"]is True and control["original_job_restarted"]is False
         and row["actual_execution"]is True,"actual eighteenth source command")
    P.verify_receipt(row["receipt"],root,argv,180,2147483648,repo,identity)
    current=P18.verify_complete_history(P17,P,repo,root,cfg18,source18)
    need(current==row["integration"]and report["source_index"]==current["source_index"],"complete original18 source integration")
    need(report["stage_states"]=={"original17":"PASS",declaration["name"]:"PASS"}
         and report["original_seventeen_stage_program_unmodified"]is True
         and report["all_original14_limits_unchanged"]is True
         and report["all_fixed_package_and_workflow_bytes_unchanged"]is True,"original18 contract")
    for key in("compiler_executed","linker_executed","native_executed","Torch_executed","historical_qualification_transferred","original_jobs_restarted"):
        need(report[key]is False,"source-only original18 scope "+key)
    for key in("actual_cold","actual_native","full_SOURCE_admission"):need(report[key]is None,"no original18 native transfer")
    artifacts=P.verify_artifacts(root,report)
    return report,dict(report=entry(root/"FINAL_REPORT.json"),process=process,artifacts=artifacts,
        original_stage_count=18,original_program_unchanged=True,original_workflows_unchanged=True,all_eighteen_original_receipts_reverified=True)

def run_parent18(command,repo,out,identity):
    stdout_path,stderr_path=out/"CI18.stdout.log",out/"CI18.stderr.log";started=time.time_ns()
    request=put(out/"CI18_COORDINATOR_REQUEST.json",dict(argv=command,cwd=str(repo),stdin=None,identity=identity,
        environment_mode="inherit actual GitHub Actions step environment",all_eighteen_stage_budgets_unchanged=True,
        coordinator_memory_limit_claimed=False,coordinator_timeout_is_workflow_only=True))
    with stdout_path.open("xb")as stdout,stderr_path.open("xb")as stderr:
        process=subprocess.Popen(command,cwd=repo,stdin=subprocess.DEVNULL,stdout=stdout,stderr=stderr);process.wait()
        stdout.flush();stderr.flush();os.fsync(stdout.fileno());os.fsync(stderr.fileno())
    result=dict(schema="r47.ci21.unchanged-ci18-coordinator.v1",request=request,command=command,cwd=str(repo),identity=identity,
        started_time_ns=started,finished_time_ns=time.time_ns(),exit_code=process.returncode,output_complete=True,
        stdout=entry(stdout_path),stderr=entry(stderr_path),original_program_unchanged=True,stage_limits_replaced=False)
    result["record"]=put(out/"CI18_COORDINATOR_ACTUAL.json",result);return result

def half_inverse(P,root,descriptor,phase,old,current,before,after):
    value=P.packed_json(root,descriptor)
    need(value["before_index"]==old and value["after_index"]==current,"complete half inverse index binding")
    if phase=="compose":
        need(value["schema"]=="r47.retained93-high196-selected267.complete110-inverse.v1"
             and value["complete82_forward_inverse"]is True and value["complete28_forward_inverse"]is True,"combined original inverse contract")
    else:
        need(value["schema"]=="r47.high-half-view-release.complete110-inverse.v1"
             and value["whole_forward_inverse"]is True,"release original inverse contract")
    for group,_,count in GROUPS:
        rows=value["groups"][group]
        need(len(rows)==count and set(rows)==set(before[group])==set(after[group]),"all110 half inverse members")
        for name,row in rows.items():
            b,a=row["before_utf8"].encode(),row["after_utf8"].encode()
            need(b==before[group][name]and a==after[group][name]and pin(b)==row["before"]and pin(a)==row["after"],"all110 whole before/after inverse texts")
    return descriptor

def verify_phase_at(P,W,repo,out,cfg,declaration,source_files,combined_files,release_files,root,base=None,ip=None,controls=None):
    phase=declaration["phase"];root=Path(root)
    R=parse(read(root/"REPORT.json"));H=parse(read(root/"HANDOFF.json"));scfg=parse(source_files["INPUTS.json"])
    need(R["status"]==H["status"]==declaration["expected_status"]==scfg["phase_statuses"][phase]
         and R["phase"]==H["phase"]==phase and H["report"]==entry(root/"REPORT.json"),"actual complete portable phase")
    for key in("all_inputs_unchanged","original_controllers_unchanged"):need(R[key]is True,"portable original input invariant")
    for key in("compiler_executed","native_executed","Torch_executed","old_native_qualification_transferred"):need(R[key]is False,"portable source-only scope")
    for key in("actual_cold","actual_native","full_SOURCE_admission"):need(R[key]is None and H[key]is None,"no portable native transfer")
    need(R["source_executed"]is(phase!="prepare")and R["declared_resource_profile"]=={"timeout_seconds":180,"memory_max_bytes":2147483648},"source execution/resource declarations")
    source=repo/relative(cfg["source"]["namespace"]);combined=repo/relative(scfg["combined"]["namespace"]);release=repo/relative(scfg["release"]["namespace"])
    fixed={str(folder/relative(n)):pin(b)for folder,bodies in((source,source_files),(combined,combined_files),(release,release_files))for n,b in bodies.items()}
    proof=None;source_index=None;assembly=None
    if phase=="prepare":
        recovery=root/"recovered";C=parse(read(recovery/"RECOVERY_REPORT.json"))
        need(C["status"]=="PASS_EXACT58_SOURCE_CONTROLS_RECOVERY_ONLY"and C["logical_controls"]==58
             and C["original_fixed_dependencies"]==55 and C["source_gate_reexecuted"]is False,"original58 control recovery")
        need(R["recovery_report"]==entry(recovery/"RECOVERY_REPORT.json")and R["controls_root"]==H["controls_root"]==str(recovery/"controls")
             and R["logical_controls"]==58 and R["original_fixed_dependencies"]==55,"portable recovery endpoint")
        declarations=parse(combined_files["SOURCE_INPUTS.json"])["logical_controls"]
        need(members(recovery/"controls")==set(declarations),"all58 exact recovered members")
        for name,e in declarations.items():read(recovery/"controls"/relative(name),e)
        expected_argv=[str(combined/"PREPARE_CONTROLS.py"),"--output",str(recovery)]
        proof=dict(recovery_report=entry(recovery/"RECOVERY_REPORT.json"),complete_logical_controls=58,original_fixed_dependencies=55)
    else:
        if phase=="compose":
            need(base is not None and ip is not None and controls is not None,"explicit compose parent and controls")
            script=controls/"SOURCE.py";frozen_path=controls/"PARENT_SOURCE_INDEX.json"
            expected_old=combined_files["source_controls/PARENT_SOURCE_INDEX.json"];expected_new=combined_files["records/STATIC_SOURCE_INDEX.json"]
            logical=parse(combined_files["SOURCE_INPUTS.json"])["logical_controls"]
            need(members(controls)==set(logical),"all58 fixed controls")
            for name,e in logical.items():fixed[str(controls/relative(name))]=pin(read(controls/relative(name),e))
        else:
            need(base is not None and ip is not None and controls is None,"explicit release parent")
            script=release/"SOURCE.py";frozen_path=release/"PARENT_SOURCE_INDEX.json"
            expected_old=release_files["PARENT_SOURCE_INDEX.json"];expected_new=release_files["records/STATIC_SOURCE_INDEX.json"]
        actual_raw=read(ip);actual=parse(actual_raw);old=parse(expected_old);expected=parse(expected_new);fixed[str(ip)]=pin(actual_raw)
        before_projection,before=W.projection(actual,old,base)
        need(R["provided_parent_index"]==entry(ip)and R["frozen_parent_index"]==entry(frozen_path)
             and read(frozen_path)==expected_old and R["parent_locator_projection"]==before_projection,"complete portable parent projection")
        target=root/"source";SH=parse(read(target/"HANDOFF.json"));S=parse(read(target/"REPORT.json"));I=parse(read(target/"STATIC_SOURCE_INDEX.json"))
        after_projection,after=W.projection(I,expected,target/"candidate")
        source_index=entry(target/"STATIC_SOURCE_INDEX.json");assembly=str(target/"candidate")
        need(H["source_index"]==R["source_index"]==SH["source_index"]==S["source_index"]==source_index
             and H["assembly"]==R["assembly"]==SH["assembly"]==S["assembly"]==assembly,"one exact actual portable source endpoint")
        need(R["source_handoff"]==entry(target/"HANDOFF.json")and R["original_source_report"]==H["original_source_report"]==SH["report"]==entry(target/"REPORT.json")
             and S["status"]==SH["status"]==scfg["source_statuses"][phase],"whole original source outputs")
        need(R["after_locator_projection"]==after_projection and R["expected_frozen_result"]==pin(expected_new)
             and R["all110_output_content_equals_frozen_source"]is True and R["all_original64_14_passed"]is True
             and R["original_native_ssa_limit"]==2047,"all complete source bindings")
        for key in("all64_original14_passed","all_functions_and64_native_ssa_passed","all_declarations_unique","complete82_forward_inverse","complete28_forward_inverse","all_inputs_unchanged"):need(S[key]is True,"original source invariant "+key)
        unit_key="original64_abi_dag"if phase=="compose"else"unit_proof"
        units=parse(P.local_pin(target,S[unit_key]))
        need(len(units["units"])==64 and units["limits"]==cfg["limits"]and I["limits"]==cfg["limits"]and S["original_native_ssa_limit"]==2047 and I["unit_count"]==64,"all original64/14/SSA")
        if phase=="release":need(S["limits"]==cfg["limits"],"release report limits")
        for key in("compiler_executed","native_executed","Torch_executed","old_native_qualification_transferred"):need(S[key]is False,"original source-only scope")
        for key in("actual_cold","actual_native","full_SOURCE_admission"):need(S[key]is None,"no original source qualification transfer")
        inverse=half_inverse(P,target,S["full_source_inverse"],phase,old,I,before,after)
        proofs={}
        def walk(v):
            if isinstance(v,dict):
                if v.get("codec")=="zlib"and {"file","decoded"}<=set(v):
                    P.packed_json(target,v);proofs[v["file"]["path"]]=v
                elif {"path","bytes","sha256"}<=set(v):
                    p=Path(v["path"])
                    if p.is_absolute()and target in p.parents:read(p,v)
                for child in v.values():walk(child)
            elif isinstance(v,list):
                for child in v:walk(child)
        walk(S);walk(SH)
        for path,e in R["source_proofs_fully_read"].items():
            need(target in Path(path).parents,"source proof stays in actual source output");read(Path(path),e)
        for group,directory,_ in GROUPS:
            for name,b in before[group].items():need(read(base/directory/relative(name))==b,"all110 parent bytes unchanged")
        expected_argv=[str(script),"--base-assembly",str(base),"--base-index",str(frozen_path),"--output",str(target)]
        proof=dict(original_source_report=entry(target/"REPORT.json"),source_index=source_index,assembly=assembly,full_inverse=inverse,
            packed_source_proofs=proofs,all110_before_after_and_inverse_read=True,all_original64_and14_unchanged=True,original_native_ssa_limit=2047)
    invocation=R["invocation"]
    need(invocation["argv"]==expected_argv and invocation["exit_code"]==0 and invocation["original_controller_unchanged"]is True
         and type(invocation["elapsed_seconds"])in(int,float)and invocation["elapsed_seconds"]>=0,"unchanged original phase command")
    need(R["all_fixed_inputs"]==fixed,"complete actual fixed-input set")
    for path,e in fixed.items():read(Path(path),e)
    return dict(report=entry(root/"REPORT.json"),handoff=entry(root/"HANDOFF.json"),phase=phase,proof=proof,
        source_index=source_index,assembly=assembly,all_fixed_inputs_unchanged=True,native_qualification=None,full_SOURCE_admission=None)

def verify_phase(P,W,repo,out,cfg,declaration,source_files,combined_files,release_files):
    phase=declaration["phase"];base=ip=controls=None
    if phase=="compose":
        base=out/"ci18"/"completed"/"repaired"/"candidate";ip=base.parent/"STATIC_SOURCE_INDEX.json";controls=out/"half-controls"/"recovered"/"controls"
    elif phase=="release":
        base=out/"half-composed"/"source"/"candidate";ip=base.parent/"STATIC_SOURCE_INDEX.json"
    return verify_phase_at(P,W,repo,out,cfg,declaration,source_files,combined_files,release_files,out/relative(declaration["output"]),base,ip,controls)

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--repository",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);args=ap.parse_args()
    need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"invoke python3 -I -S -B")
    repo,out,code=absolute(args.repository),absolute(args.output),absolute(__file__).parent
    for path in(repo,out,code):no_links(path)
    need(repo.is_dir()and not out.exists()and out!=repo and repo not in out.parents and out not in repo.parents,"fresh output outside checkout")
    out.mkdir(parents=True)
    result=dict(schema="r47.ci21.original18-plus-portable-half-release.v1",status="PREPARING",stages=[],started_time_ns=time.time_ns(),
        initial_capacity=capacity(out),new_CI_execution=True,historical_qualification_transferred=False,original_jobs_restarted=False,
        compiler_executed=False,linker_executed=False,native_executed=False,Torch_executed=False,actual_cold=None,actual_native=None,full_SOURCE_admission=None)
    fixed={}
    try:
        lock_raw=read(code/"LOCK.json");manifest_raw=read(code/"PACKAGE_MANIFEST.json",parse(lock_raw)["manifest"]);manifest=parse(manifest_raw)
        need(members(code)==set(manifest["files"])|{"PACKAGE_MANIFEST.json","LOCK.json"},"exact CI21 package")
        for name,e in manifest["files"].items():
            raw=read(code/relative(name),e);fixed[str(code/name)]=pin(raw)
            if name.endswith(".py"):ast.parse(raw,filename=name)
        fixed[str(code/"LOCK.json")]=pin(lock_raw);fixed[str(code/"PACKAGE_MANIFEST.json")]=pin(manifest_raw)
        need(parse(lock_raw)["entry"]==pin(read(code/"RUN_CI21.py")),"fixed CI21 coordinator")
        cfg=parse(read(code/"INPUTS.json"))
        need(cfg["schema"]=="r47.ci21.inputs.v1"and cfg["original_stage_count"]==18 and cfg["stage_count"]==21 and len(cfg["stages"])==3 and len(cfg["limits"])==14,"additive21 contract")
        identity={key:os.environ.get(name,"")for key,name in(
            ("run_id","GITHUB_RUN_ID"),("run_attempt","GITHUB_RUN_ATTEMPT"),("commit","GITHUB_SHA"),("workflow","GITHUB_WORKFLOW"),("repository","GITHUB_REPOSITORY"))}
        need(re.fullmatch("[0-9]+",identity["run_id"])and re.fullmatch("[0-9]+",identity["run_attempt"])
             and re.fullmatch("[0-9a-f]{40}",identity["commit"])and identity["repository"]=="TrillionniumFoundation/HeptaTorch","actual GitHub identity")
        head=subprocess.run(["/usr/bin/git","-C",str(repo),"rev-parse","HEAD"],capture_output=True,timeout=15,check=True)
        need(not head.stderr and head.stdout.decode().strip()==identity["commit"],"actual checkout commit")
        need(Path("/sys/fs/cgroup/cgroup.controllers").is_file(),"cgroup v2")
        sudo=subprocess.run(["/usr/bin/sudo","-n","true"],capture_output=True,timeout=10);need(sudo.returncode==0,"bounded systemd execution")
        result.update(identity=identity,host=dict(uname=list(os.uname()),python=sys.version,executable=sys.executable))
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
        preserved=parse(read(code/"PRESERVED_ORIGINAL18.json"))
        need(preserved["whole_run_utf8"].encode()==f18["RUN_CI18.py"]
             and preserved["whole_inputs_utf8"].encode()==f18["INPUTS.json"]
             and preserved["whole_workflow_utf8"].encode()==read(repo/relative(cfg18["workflow"]["path"]),cfg18["workflow"])
             and preserved["all_original_files"]==cfg["original_ci18"]["files"]
             and preserved["old_file_edits"]==[]and preserved["added_stages"]==cfg["stages"],"complete original18 preservation")
        original=cfg13["stages"]+cfg15["stages"]+cfg16["stages"]+cfg17["stages"]+cfg18["stages"]
        need(len(original)==18 and cfg18["stage_count"]==18 and sum(x["timeout_seconds"]for x in original)==cfg18["stage_budget_sum_seconds"]==3540
             and cfg["limits"]==cfg18["limits"]==cfg17["limits"]==cfg16["limits"]==cfg15["limits"]==cfg13["limits"],"all original18 budgets and fourteen limits")
        need([x["phase"]for x in cfg["stages"]]==["prepare","compose","release"]
             and [x["output"]for x in cfg["stages"]]==["half-controls","half-composed","half-release"]
             and [x["dependencies"]for x in cfg["stages"]]==[["original18"],["half-controls"],["half-composed"]]
             and [x["name"]for x in cfg["stages"]]==["half-controls","half-composed","half-release"],"exact added phase order and edges")
        for declaration in cfg["stages"]:
            need(declaration["timeout_seconds"]==180 and declaration["memory_max_bytes"]==2147483648
                 and declaration["expected_status"]==scfg["phase_statuses"][declaration["phase"]]
                 and declaration["script"]==cfg["source"]["namespace"]+"/materialize.py","unchanged source phase budget and entry")
        need(cfg["stage_budget_sum_seconds"]==4080 and cfg["workflow_timeout_minutes"]==72 and cfg18["workflow_timeout_minutes"]==63,"additive540 second allowance")
        need(pin(cb["source_controls/PARENT_SOURCE_INDEX.json"])==cfg["expected_parent_index"]
             and pin(cb["records/STATIC_SOURCE_INDEX.json"])==cfg["expected_composed_index"]
             and pin(rb["records/STATIC_SOURCE_INDEX.json"])==cfg["expected_source_index"],"fixed41fa/22c/0aac endpoints")
        need(pin(f13["ORIGINAL_CGROUP_RUNNER.py"])==cfg["supervisor"]==cfg18["supervisor"]
             and pin(f13["STAGE_ENTRY.py"])==cfg["observer"]==cfg18["observer"],"unchanged supervisor and observer")
        helper=module("_ci21_original_cgroup_runner",f13["ORIGINAL_CGROUP_RUNNER.py"],p13/"ORIGINAL_CGROUP_RUNNER.py")
        put(out/"INPUTS.json",read(code/"INPUTS.json"));put(out/"PRESERVED_ORIGINAL18.json",read(code/"PRESERVED_ORIGINAL18.json"))
        put(out/"RESOURCE_BINDINGS.json",dict(original_eighteen=original,added_stages=cfg["stages"],original_budget_sum_seconds=3540,
            added_budget_seconds=540,all_stage_budget_sum_seconds=4080,old_workflows_unchanged=True,
            original_workflow_timeout_minutes=63,workflow_timeout_minutes=72,no_stage_budget_replaced_by_job_timeout=True))
        parent_pass=False
        try:
            command=["/usr/bin/python3","-I","-S","-B",str(p18/"RUN_CI18.py"),"--repository",str(repo),"--output",str(out/"ci18")]
            process=run_parent18(command,repo,out,identity)
            previous,binding=verify_parent18(P18,P17,P16,P,repo,out,cfg,cfg18,cfg17,cfg16,cfg15,cfg13,identity,process,source17,source18)
            result["original18"]=binding;result["stages"]=previous["stages"];parent_pass=True
        except BaseException as error:
            result["original18_error"]=dict(type=type(error).__name__,text=str(error),traceback=traceback.format_exc())
            path=out/"ci18"/"FINAL_REPORT.json"
            if path.is_file():result["unaccepted_original18_report"]=entry(path)
            result["stages"]=[dict(name=d["name"],status="UNACCEPTED_PARENT_CHAIN",actual_stage_report_may_exist=True)for d in original]
        states={"original18":"PASS"if parent_pass else"FAIL"}
        for declaration in cfg["stages"]:
            name=declaration["name"]
            row=dict(name=name,phase=declaration["phase"],status="PREPARING",dependencies=declaration["dependencies"],timeout_seconds=180,
                memory_max_bytes=2147483648,initial_capacity=capacity(out),actual_execution=False)
            try:
                failed=[v for v in declaration["dependencies"]if states[v]!="PASS"]
                if failed:row.update(status="SKIPPED_DEPENDENCY",failed_dependencies=failed)
                else:
                    command=P.bind_arguments(declaration,repo,out)
                    control=dict(name=name,argv=command,stdin=None,cwd=str(repo),timeout_seconds=180,memory_max_bytes=2147483648,
                        script=entry(repo/relative(declaration["script"])),dependencies=declaration["dependencies"],original_job_restarted=False,new_CI_execution=True)
                    row["control"]=put(out/"controls"/(name+".json"),control);row["actual_execution"]=True
                    receipt,actual=helper.run_bounded(name,command,None,180,2147483648,repo,out,p13,identity)
                    row.update(receipt=receipt,exit_code=actual["exit_code"])
                    P.verify_receipt(receipt,out,command,180,2147483648,repo,identity)
                    row["integration"]=verify_phase(P,W,repo,out,cfg,declaration,sfiles,cb,rb);row["status"]="PASS"
            except BaseException as error:
                row.update(status="FAIL",error=dict(type=type(error).__name__,text=str(error),traceback=traceback.format_exc()))
            finally:
                row.update(finished_time_ns=time.time_ns(),final_capacity=capacity(out));result["stages"].append(row);states[name]=row["status"];put(out/"stage-results"/(name+".json"),row)
        need(len(result["stages"])==21,"all21 actual dispositions");result["stage_states"]=states
        if all(v=="PASS"for v in states.values()):
            result["status"]=PASS21;result["source_index"]=result["stages"][-1]["integration"]["source_index"]
        else:result["status"]="FAIL_NEW_CI_ORIGINAL18_OR_PORTABLE_HALF_RELEASE"
        for path,e in fixed.items():read(Path(path),e)
        result.update(all_fixed_package_and_workflow_bytes_unchanged=True,original_eighteen_stage_program_unmodified=True,
                      all_original14_limits_unchanged=True,original_native_ssa_limit=2047)
    except BaseException as error:
        result.update(status="FAIL_NEW_CI_PREPARATION_OR_COLLECTION",error=dict(type=type(error).__name__,text=str(error),traceback=traceback.format_exc()))
    finally:
        result.update(finished_time_ns=time.time_ns(),final_capacity=capacity(out))
        try:
            rows=[dict(relative_path=n,**entry(out/relative(n)))for n in sorted(members(out))if n not in("FINAL_REPORT.json","ARTIFACT_INDEX.json")]
            result["artifacts"]=put(out/"ARTIFACT_INDEX.json",dict(schema="r47.ci21.complete-output-index.v1",files=rows,
                file_count=len(rows),total_bytes=sum(r["bytes"]for r in rows),excludes=["ARTIFACT_INDEX.json","FINAL_REPORT.json"],
                includes_failures=True,raw_outputs_preserved=True))
        except BaseException as error:
            result.update(status="FAIL_NEW_CI_ARTIFACT_COLLECTION",collection_error=dict(type=type(error).__name__,text=str(error),traceback=traceback.format_exc()))
        rp=put(out/"FINAL_REPORT.json",result)
        print(json.dumps(dict(status=result["status"],report=rp,stage_dispositions=len(result["stages"]),new_CI_execution=True,native_executed=False),sort_keys=True),flush=True)
    return 0 if result["status"]==PASS21 else 1
if __name__=="__main__":raise SystemExit(main())
