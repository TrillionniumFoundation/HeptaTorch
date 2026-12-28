"""Execute the unchanged seventeen source stages and one complete-history source increment.
Every original stage budget and source program stays fixed. No compiler, linker,
native image or Torch is executed by this eighteen-stage source pipeline.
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

SOURCE_STATUS = "PASS_PORTABLE_COMPOSED_QUERY_UNIQUE_SSA_COMPLETE_HISTORY_SOURCE_ONLY"
PASS_STATUS = "PASS_NEW_CI_ORIGINAL17_AND_COMPLETE_HISTORY_SOURCE_ONLY"
def verify_parent17(P17,P16,P,repo,out,cfg,cfg17,cfg16,cfg15,cfg13,identity,process,source17_files):
    root=out/"ci17";report=parse(read(root/"FINAL_REPORT.json"))
    command=["/usr/bin/python3","-I","-S","-B",str(repo/relative(cfg["original_ci17"]["namespace"])/"RUN_CI17.py"),"--repository",str(repo),"--output",str(root)]
    need(process["command"]==command and process["exit_code"]==0 and process["output_complete"]
         and process["identity"]==identity and process["cwd"]==str(repo),"complete actual original17 coordinator")
    actual=parse(P.local_pin(out,process["record"]))
    need(actual=={k:v for k,v in process.items()if k!="record"},"actual original17 coordinator record")
    request=parse(P.local_pin(out,actual["request"]))
    need(request["argv"]==command and request["identity"]==identity and request["cwd"]==str(repo)
         and request["stdin"]is None and request["all_seventeen_stage_budgets_unchanged"],"original17 coordinator request")
    P.local_pin(out,actual["stdout"]);P.local_pin(out,actual["stderr"])
    need(report["status"]==cfg["original_ci17"]["expected_status"] and report["identity"]==identity,"original17 terminal identity")
    declarations=cfg13["stages"]+cfg15["stages"]+cfg16["stages"]+cfg17["stages"]
    stages=report["stages"]
    need(len(stages)==17 and [x["name"]for x in stages]==[x["name"]for x in declarations]
         and all(x["status"]=="PASS"for x in stages),"seventeen actual stage outcomes")
    previous,binding=P17.verify_parent16(P16,P,repo,root,cfg17,cfg16,cfg15,cfg13,identity,report["original16"]["process"])
    need(binding==report["original16"] and previous["stages"]==stages[:16],"complete original16 proof replay")
    declaration,row=cfg17["stages"][0],stages[16];argv=P.bind_arguments(declaration,repo,root)
    control=parse(P.local_pin(root,row["control"]))
    need(control["argv"]==argv and control["cwd"]==str(repo) and control["timeout_seconds"]==180
         and control["memory_max_bytes"]==2147483648 and control["dependencies"]==["original16"]
         and control["new_CI_execution"]is True and control["original_job_restarted"]is False
         and row["actual_execution"]is True,"actual seventeenth original source command")
    P.verify_receipt(row["receipt"],root,argv,180,2147483648,repo,identity)
    current=P17.verify_combined(P,repo,root,cfg17,source17_files)
    need(current==row["integration"] and report["source_index"]==current["source_index"],"complete original17 source integration")
    need(report["stage_states"]=={"original16":"PASS",declaration["name"]:"PASS"}
         and report["original_sixteen_stage_program_unmodified"]is True
         and report["all_original14_limits_unchanged"]is True
         and report["all_fixed_package_and_workflow_bytes_unchanged"]is True,"complete original17 contract")
    for name in("compiler_executed","linker_executed","native_executed","Torch_executed",
                "historical_qualification_transferred","original_jobs_restarted"):
        need(report[name]is False,"source-only predecessor "+name)
    need(report["actual_cold"]is None and report["actual_native"]is None
         and report["full_SOURCE_admission"]is None,"no predecessor native transfer")
    artifacts=P.verify_artifacts(root,report)
    return report,dict(report=entry(root/"FINAL_REPORT.json"),process=process,artifacts=artifacts,
                       original_stage_count=17,original_program_unchanged=True,
                       original_workflows_unchanged=True,all_seventeen_original_receipts_reverified=True)
def verify_source_package(repo,declaration):
    root=repo/relative(declaration["namespace"]);table=declaration["files"]
    need(members(root)==set(table),"exact complete-history source package")
    bodies={n:read(root/relative(n),e)for n,e in table.items()}
    manifest=parse(bodies["MANIFEST.json"]);lock=parse(bodies["LOCK.json"])
    need(lock["manifest"]==pin(bodies["MANIFEST.json"]) and lock["entry"]==pin(bodies["materialize.py"])
         and manifest["files"]=={n:pin(b)for n,b in bodies.items()if n not in("MANIFEST.json","LOCK.json")},
         "complete-history source manifest/lock")
    return root,bodies

def verify_complete_history_at(P17,P,repo,out,cfg,files,old_root,root,history_root):
    code=repo/relative(cfg["source"]["namespace"])
    report=parse(read(root/"REPORT.json"));handoff=parse(read(root/"HANDOFF.json"))
    need(report["status"]==handoff["status"]==SOURCE_STATUS and handoff["report"]==entry(root/"REPORT.json"),"actual complete-history source terminal")
    frozen_parent=parse(files["EXPECTED_PARENT_INDEX.json"])
    frozen_middle=parse(files["EXPECTED_SOURCE_INDEX.json"]);frozen_final=parse(files["EXPECTED_FINAL_INDEX.json"])
    old,before,old_pin=P.profiles(old_root,frozen_parent,cfg["limits"])
    middle,mid,middle_pin=P.profiles(root/"proposal",frozen_middle,cfg["limits"])
    final,after,final_pin=P.profiles(root/"repaired",frozen_final,cfg["limits"])
    need(report["source_index"]==handoff["source_index"]==final_pin
         and report["assembly"]==str(root/"repaired"/"candidate") and report["supplied_parent_index"]==old_pin
         and report["original_parent_index"]==pin(files["EXPECTED_PARENT_INDEX.json"])
         and report["expected_intermediate_index"]==pin(files["EXPECTED_SOURCE_INDEX.json"])
         and report["expected_final_index"]==pin(files["EXPECTED_FINAL_INDEX.json"]),"exact actual/frozen source endpoints")
    for key in("all110_final_files_identical","all64_original14_passed","all_declarations_unique","known_intermediate_8c_native_failure_preserved"):
        need(report[key]is True,"source invariant "+key)
    need(report["exact_original_controllers_executed"]==2 and report["original_native_ssa_limit"]==2047
         and report["compiler_executed"]is False and report["native_executed"]is False
         and report["new_cold_qualification"]is None and report["new_native_qualification"]is None
         and report["full_SOURCE_admission"]is None,"exact source scope")
    C=module("_ci18_complete_history_reader",files["PARENT_CHAIN.py"],code/"PARENT_CHAIN.py")
    histories=[files["EXPECTED_PARENT_INDEX.json"]]+[files["history/INDEX_%02d.json"%d]for d in range(1,6)]
    checked=C.verify(read(old_pin["path"],old_pin),Path(old_pin["path"]),histories,history_root,read)
    chain_raw=P.local_pin(root,report["complete_parent_chain"])
    need(encode(checked)==chain_raw,"whole independently reconstructed six-index proof")
    controls=parse(P.local_pin(root,report["parent_chain_controls"]))
    need(controls["status"]=="PASS_POSITIVE660_AND16_REJECTIONS"
         and controls["positive_index_count"]==6 and controls["positive_file_occurrences"]==660
         and controls["negative_control_count"]==16 and len(controls["negative_controls"])==16
         and all(x["rejected"]is True and x["original_indexes_unchanged"]is True
                 and x["physical_files_unchanged"]is True for x in controls["negative_controls"])
         and controls["virtual_mutations_only"]is True,"complete history rejection controls")
    bindings=parse(P.local_pin(root,report["bindings"]))
    need(bindings["schema"]=="r47.composed-source-portable-physical-bindings.v3"
         and bindings["complete_parent_chain"]==report["complete_parent_chain"]
         and bindings["parent_chain_controls"]==report["parent_chain_controls"]
         and bindings["all_historical_reads_bound"]is True,"complete explicit physical source bindings")
    edge=bindings["explicit_parent_edge_projection"]
    need(edge["before"]==old["parent_index"] and edge["complete_six_level_binding"]is True
         and edge["after"]==dict(frozen_parent["parent_index"],path=old["parent_index"]["path"]),"only proven parent edge is projected")
    wrapper=module("_ci18_exact_portable_projection",files["materialize.py"],code/"materialize.py")
    projected=copy.deepcopy(old);projected["parent_index"]=edge["after"]
    need(wrapper.index_projection(projected,frozen_parent,old_root/"candidate")==bindings["parent_projection"]
         and wrapper.index_projection(middle,frozen_middle,root/"proposal"/"candidate")==bindings["intermediate_projection"]
         and wrapper.index_projection(final,frozen_final,root/"repaired"/"candidate")==bindings["final_projection"],"exact original strict member projections")
    r0=parse(read(root/"proposal"/"REPORT.json"));r1=parse(read(root/"repaired"/"REPORT.json"))
    need(report["original_source_gate_reports"]==[entry(root/"proposal"/"REPORT.json"),entry(root/"repaired"/"REPORT.json")]
         and r0["status"]=="PASS_COMPOSED_HALF_BACKWARD_FILL_AND_OWNED_QUERY_SOURCE_ONLY"
         and r1["status"]=="PASS_COMPOSED_HALF_QUERY_UNIQUE_SSA_SOURCE_ONLY","both exact original source controllers")
    for R in(r0,r1):
        for key in("all64_original14_passed","all_functions_and64_native_ssa_passed","complete82_forward_inverse","complete28_forward_inverse","all_inputs_unchanged"):
            need(R[key]is True,"original source predicate "+key)
        need(R["original_native_ssa_limit"]==2047 and R["limits"]==cfg["limits"],"original64/14/SSA")
        need(R["compiler_executed"]is False and R["native_executed"]is False,"original source-only execution")
    need(r1["all_declarations_unique"]is True and r1["all28_clients_unchanged"]is True
         and r1["counts_before"]==r1["counts_after"] and r1["unchanged_original_function_count"]==4454
         and r1["parent_duplicate_preserved_as_failure"]is True,"exact corrected SSA successor")
    P17.complete_inverse(P,root/"proposal",r0["full_source_inverse"],frozen_parent,middle,before,mid,"r47.composed-half-backward-fill-query.complete110-inverse.v1")
    P17.complete_inverse(P,root/"repaired",r1["full_source_inverse"],frozen_middle,final,mid,after,"r47.composed-half-query-unique-ssa.complete110-inverse.v1")
    model=parse(P.local_pin(root/"proposal",r0["model_bindings"]))
    need(model["status"]=="PASS_EXACT_FIXED_MODEL_AND_SOURCE_BINDINGS_ONLY"and model["native_executed"]is False,"fixed complete source-model bindings")
    for R,folder in((r0,root/"proposal"),(r1,root/"repaired")):
        units=parse(P.local_pin(folder,R["unit_proof"]))
        need(len(units["units"])==64 and units["limits"]==cfg["limits"],"complete original64 ABI/DAG proof")
        P.packed_json(folder,R["native_ssa_proof"])
    P.packed_json(root/"repaired",r1["declaration_uniqueness_proof"])
    reads=bindings["actual_reads"]+bindings["successor_actual_inputs"]+checked["all_actual_inputs"]
    for value in reads:
        physical=Path(value.get("physical",value.get("path","")))
        need(physical.is_absolute()and any(physical==base or base in physical.parents for base in(repo,out)),"declared physical source input")
        read(physical,value)
    for n,e in cfg["source"]["files"].items():read(code/relative(n),e)
    return dict(report=entry(root/"REPORT.json"),source_index=final_pin,assembly=report["assembly"],
                complete_parent_chain=report["complete_parent_chain"],parent_chain_controls=report["parent_chain_controls"],
                bindings=report["bindings"],source_reports=report["original_source_gate_reports"],
                complete_source_files=110,complete_history_indexes=6,complete_history_file_occurrences=660,negative_controls=16,
                original64_and14_unchanged=True,original_native_ssa_limit=2047,both_complete110_inverses_read=True,
                all_source_inputs_unchanged=True,original_controllers_unchanged=True,native_qualification=None,full_SOURCE_admission=None)
def verify_complete_history(P17,P,repo,out,cfg,files):
    return verify_complete_history_at(P17,P,repo,out,cfg,files,out/"ci17"/"repair",out/"completed",out/"ci17")
def run_parent17(command,repo,out,identity):
    stdout_path,stderr_path=out/"CI17.stdout.log",out/"CI17.stderr.log";started=time.time_ns()
    request=put(out/"CI17_COORDINATOR_REQUEST.json",dict(argv=command,cwd=str(repo),stdin=None,identity=identity,
        environment_mode="inherit actual GitHub Actions step environment",all_seventeen_stage_budgets_unchanged=True,
        coordinator_memory_limit_claimed=False,coordinator_timeout_is_workflow_only=True))
    with stdout_path.open("xb")as stdout,stderr_path.open("xb")as stderr:
        process=subprocess.Popen(command,cwd=repo,stdin=subprocess.DEVNULL,stdout=stdout,stderr=stderr);process.wait()
        stdout.flush();stderr.flush();os.fsync(stdout.fileno());os.fsync(stderr.fileno())
    result=dict(schema="r47.ci18.unchanged-ci17-coordinator.v1",request=request,command=command,cwd=str(repo),identity=identity,
        started_time_ns=started,finished_time_ns=time.time_ns(),exit_code=process.returncode,output_complete=True,
        stdout=entry(stdout_path),stderr=entry(stderr_path),original_program_unchanged=True,stage_limits_replaced=False)
    result["record"]=put(out/"CI17_COORDINATOR_ACTUAL.json",result);return result

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--repository",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);args=ap.parse_args()
    need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"invoke python3 -I -S -B")
    repo,out,code=absolute(args.repository),absolute(args.output),absolute(__file__).parent
    for path in(repo,out,code):no_links(path)
    need(repo.is_dir()and not out.exists()and out!=repo and repo not in out.parents and out not in repo.parents,"fresh output outside checkout")
    out.mkdir(parents=True)
    result=dict(schema="r47.ci18.original17-plus-complete-history.v1",status="PREPARING",stages=[],started_time_ns=time.time_ns(),
        initial_capacity=capacity(out),new_CI_execution=True,historical_qualification_transferred=False,original_jobs_restarted=False,
        compiler_executed=False,linker_executed=False,native_executed=False,Torch_executed=False,actual_cold=None,actual_native=None,full_SOURCE_admission=None)
    fixed={}
    try:
        lock_raw=read(code/"LOCK.json");manifest_raw=read(code/"PACKAGE_MANIFEST.json",parse(lock_raw)["manifest"]);manifest=parse(manifest_raw)
        need(members(code)==set(manifest["files"])|{"PACKAGE_MANIFEST.json","LOCK.json"},"exact CI18 package")
        for n,e in manifest["files"].items():
            raw=read(code/relative(n),e);fixed[str(code/n)]=pin(raw)
            if n.endswith(".py"):ast.parse(raw,filename=n)
        fixed[str(code/"LOCK.json")]=pin(lock_raw);fixed[str(code/"PACKAGE_MANIFEST.json")]=pin(manifest_raw)
        cfg=parse(read(code/"INPUTS.json"))
        need(cfg["schema"]=="r47.ci18.inputs.v1"and cfg["original_stage_count"]==17 and cfg["stage_count"]==18
             and len(cfg["stages"])==1 and len(cfg["limits"])==14,"additive eighteen-stage contract")
        identity={key:os.environ.get(name,"")for key,name in(
            ("run_id","GITHUB_RUN_ID"),("run_attempt","GITHUB_RUN_ATTEMPT"),("commit","GITHUB_SHA"),("workflow","GITHUB_WORKFLOW"),("repository","GITHUB_REPOSITORY"))}
        need(re.fullmatch("[0-9]+",identity["run_id"])and re.fullmatch("[0-9]+",identity["run_attempt"])
             and re.fullmatch("[0-9a-f]{40}",identity["commit"])
             and identity["repository"]=="TrillionniumFoundation/HeptaTorch","actual GitHub identity")
        head=subprocess.run(["/usr/bin/git","-C",str(repo),"rev-parse","HEAD"],capture_output=True,timeout=15,check=True)
        need(not head.stderr and head.stdout.decode().strip()==identity["commit"],"actual checkout commit")
        need(Path("/sys/fs/cgroup/cgroup.controllers").is_file(),"cgroup v2")
        sudo=subprocess.run(["/usr/bin/sudo","-n","true"],capture_output=True,timeout=10);need(sudo.returncode==0,"bounded systemd execution")
        result.update(identity=identity,host=dict(uname=list(os.uname()),python=sys.version,executable=sys.executable))
        p17=repo/relative(cfg["original_ci17"]["namespace"])
        cfg17=parse(read(p17/"INPUTS.json",cfg["original_ci17"]["files"]["INPUTS.json"]))
        P17=module("_ci18_original17_readers",read(p17/"RUN_CI17.py",cfg["original_ci17"]["files"]["RUN_CI17.py"]),p17/"RUN_CI17.py")
        p16=repo/relative(cfg17["original_ci16"]["namespace"])
        cfg16=parse(read(p16/"INPUTS.json",cfg17["original_ci16"]["files"]["INPUTS.json"]))
        P16=module("_ci18_original16_readers",read(p16/"RUN_CI16.py",cfg17["original_ci16"]["files"]["RUN_CI16.py"]),p16/"RUN_CI16.py")
        p15=repo/relative(cfg16["original_ci15"]["namespace"])
        P=module("_ci18_original15_readers",read(p15/"RUN_CI15.py",cfg16["original_ci15"]["files"]["RUN_CI15.py"]),p15/"RUN_CI15.py")
        p17,f17=P.verify_package(repo,cfg["original_ci17"]);p16,f16=P.verify_package(repo,cfg17["original_ci16"])
        p15,f15=P.verify_package(repo,cfg16["original_ci15"]);cfg15=parse(f15["INPUTS.json"])
        p13,f13=P.verify_package(repo,cfg15["original_ci13"]);cfg13=parse(f13["INPUTS.json"])
        s17,source17=P.verify_package(repo,cfg17["source"]);source_code,source_files=verify_source_package(repo,cfg["source"])
        for folder,bodies in((p17,f17),(p16,f16),(p15,f15),(p13,f13),(s17,source17),(source_code,source_files)):
            for n,b in bodies.items():fixed[str(folder/n)]=pin(b)
        for declaration in cfg["preserved_workflows"]+[cfg["workflow"]]:
            path=repo/relative(declaration["path"]);fixed[str(path)]=pin(read(path,declaration))
        preserved=parse(read(code/"PRESERVED_ORIGINAL17.json"))
        need(preserved["whole_run_utf8"].encode()==f17["RUN_CI17.py"]
             and preserved["whole_inputs_utf8"].encode()==f17["INPUTS.json"]
             and preserved["whole_workflow_utf8"].encode()==read(repo/relative(cfg17["workflow"]["path"]),cfg17["workflow"])
             and preserved["all_original_files"]==cfg["original_ci17"]["files"]
             and preserved["old_file_edits"]==[]and preserved["added_stage"]==cfg["stages"][0],"complete original17 preservation")
        original=cfg13["stages"]+cfg15["stages"]+cfg16["stages"]+cfg17["stages"]
        need(len(original)==17 and cfg17["stage_count"]==17 and cfg17["original_stage_count"]==16
             and cfg16["stage_count"]==16 and cfg15["stage_count"]==15 and len(cfg13["stages"])==13
             and sum(x["timeout_seconds"]for x in original)==cfg17["stage_budget_sum_seconds"]==3360
             and cfg["limits"]==cfg17["limits"]==cfg16["limits"]==cfg15["limits"]==cfg13["limits"],"all original17 budgets and fourteen limits")
        declaration=cfg["stages"][0];name=declaration["name"]
        need(name=="complete-parent-history-and-query-ssa"and declaration["dependencies"]==["original17"]
             and declaration["timeout_seconds"]==180 and declaration["memory_max_bytes"]==2147483648
             and declaration["output"]=="completed"and declaration["expected_status"]==SOURCE_STATUS
             and cfg["stage_budget_sum_seconds"]==3540 and cfg["workflow_timeout_minutes"]==63
             and cfg17["workflow_timeout_minutes"]==60,"only additive source stage and job allowance")
        need(pin(source_files["EXPECTED_PARENT_INDEX.json"])==cfg["expected_parent_index"]
             and pin(source_files["EXPECTED_FINAL_INDEX.json"])==cfg["expected_source_index"],"fixed0fd-to41fa endpoints")
        inverse=parse(source_files["WRAPPER_INVERSE.json"])
        need(inverse["whole_before_utf8"].encode()==source_files["materialize.original.py"]
             and inverse["whole_after_utf8"].encode()==source_files["materialize.py"]
             and inverse["before"]==pin(source_files["materialize.original.py"])
             and inverse["after"]==pin(source_files["materialize.py"]),"complete portable wrapper inverse")
        P17.whole_edit(source_files["materialize.original.py"],source_files["materialize.py"],inverse["edits"])
        need(pin(f13["ORIGINAL_CGROUP_RUNNER.py"])==cfg["supervisor"]==cfg17["supervisor"]
             and pin(f13["STAGE_ENTRY.py"])==cfg["observer"]==cfg17["observer"],"unchanged source supervisor and observer")
        helper=module("_ci18_original_cgroup_runner",f13["ORIGINAL_CGROUP_RUNNER.py"],p13/"ORIGINAL_CGROUP_RUNNER.py")
        put(out/"INPUTS.json",read(code/"INPUTS.json"));put(out/"PRESERVED_ORIGINAL17.json",read(code/"PRESERVED_ORIGINAL17.json"))
        put(out/"RESOURCE_BINDINGS.json",dict(original_seventeen=original,added_stage=declaration,original_budget_sum_seconds=3360,
            added_budget_seconds=180,all_stage_budget_sum_seconds=3540,old_workflows_unchanged=True,
            original_workflow_timeout_minutes=60,workflow_timeout_minutes=63,no_stage_budget_replaced_by_job_timeout=True))
        parent_pass=False
        try:
            command=["/usr/bin/python3","-I","-S","-B",str(p17/"RUN_CI17.py"),"--repository",str(repo),"--output",str(out/"ci17")]
            process=run_parent17(command,repo,out,identity)
            previous,binding=verify_parent17(P17,P16,P,repo,out,cfg,cfg17,cfg16,cfg15,cfg13,identity,process,source17)
            result["original17"]=binding;result["stages"]=previous["stages"];parent_pass=True
        except BaseException as error:
            result["original17_error"]=dict(type=type(error).__name__,text=str(error),traceback=traceback.format_exc())
            path=out/"ci17"/"FINAL_REPORT.json"
            if path.is_file():result["unaccepted_original17_report"]=entry(path)
            result["stages"]=[dict(name=d["name"],status="UNACCEPTED_PARENT_CHAIN",actual_stage_report_may_exist=True)for d in original]
        states={"original17":"PASS"if parent_pass else"FAIL"}
        row=dict(name=name,status="PREPARING",dependencies=declaration["dependencies"],timeout_seconds=180,
            memory_max_bytes=2147483648,initial_capacity=capacity(out),actual_execution=False)
        try:
            if not parent_pass:row.update(status="SKIPPED_DEPENDENCY",failed_dependencies=["original17"])
            else:
                command=P.bind_arguments(declaration,repo,out)
                control=dict(name=name,argv=command,stdin=None,cwd=str(repo),timeout_seconds=180,memory_max_bytes=2147483648,
                    script=entry(repo/relative(declaration["script"])),dependencies=declaration["dependencies"],
                    original_job_restarted=False,new_CI_execution=True)
                row["control"]=put(out/"controls"/(name+".json"),control);row["actual_execution"]=True
                receipt,actual=helper.run_bounded(name,command,None,180,2147483648,repo,out,p13,identity)
                row.update(receipt=receipt,exit_code=actual["exit_code"])
                P.verify_receipt(receipt,out,command,180,2147483648,repo,identity)
                row["integration"]=verify_complete_history(P17,P,repo,out,cfg,source_files);row["status"]="PASS"
        except BaseException as error:
            row.update(status="FAIL",error=dict(type=type(error).__name__,text=str(error),traceback=traceback.format_exc()))
        finally:
            row.update(finished_time_ns=time.time_ns(),final_capacity=capacity(out))
            result["stages"].append(row);states[name]=row["status"];put(out/"stage-results"/(name+".json"),row)
        need(len(result["stages"])==18,"all18 actual dispositions");result["stage_states"]=states
        if all(v=="PASS"for v in states.values()):
            result["status"]=PASS_STATUS;result["source_index"]=row["integration"]["source_index"]
        else:result["status"]="FAIL_NEW_CI_ORIGINAL17_OR_COMPLETE_HISTORY"
        for path,e in fixed.items():read(Path(path),e)
        result.update(all_fixed_package_and_workflow_bytes_unchanged=True,original_seventeen_stage_program_unmodified=True,
                      all_original14_limits_unchanged=True,original_native_ssa_limit=2047)
    except BaseException as error:
        result.update(status="FAIL_NEW_CI_PREPARATION_OR_COLLECTION",error=dict(type=type(error).__name__,text=str(error),traceback=traceback.format_exc()))
    finally:
        result.update(finished_time_ns=time.time_ns(),final_capacity=capacity(out))
        try:
            rows=[dict(relative_path=n,**entry(out/relative(n)))for n in sorted(members(out))if n not in("FINAL_REPORT.json","ARTIFACT_INDEX.json")]
            result["artifacts"]=put(out/"ARTIFACT_INDEX.json",dict(schema="r47.ci18.complete-output-index.v1",files=rows,
                file_count=len(rows),total_bytes=sum(r["bytes"]for r in rows),excludes=["ARTIFACT_INDEX.json","FINAL_REPORT.json"],
                includes_failures=True,raw_outputs_preserved=True))
        except BaseException as error:
            result.update(status="FAIL_NEW_CI_ARTIFACT_COLLECTION",collection_error=dict(type=type(error).__name__,text=str(error),traceback=traceback.format_exc()))
        rp=put(out/"FINAL_REPORT.json",result)
        print(json.dumps(dict(status=result["status"],report=rp,stage_dispositions=len(result["stages"]),new_CI_execution=True,native_executed=False),sort_keys=True),flush=True)
    return 0 if result["status"]==PASS_STATUS else 1
if __name__=="__main__":raise SystemExit(main())
