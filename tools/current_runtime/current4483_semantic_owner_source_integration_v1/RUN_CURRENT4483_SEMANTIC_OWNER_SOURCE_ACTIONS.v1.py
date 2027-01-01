#!/usr/bin/env python3
"""Run the exact current4483 complete source construction in one fresh CI unit.

The original runtime and all Core35/Query163/root12 sources are restored as
complete new physical entities. This component does not run any of their model
entry points and issues no SOURCE/Core/original32 authorization.
"""
import argparse
import contextlib
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import pwd
import resource
import signal
import subprocess
import sys
import time
import traceback
import types
PREFIX = "tools/current_runtime/current4483_semantic_owner_source_integration_v1"
CONTROLS = [
  {
    "name": "DERIVE_CURRENT4483_SEMANTIC_OWNER_UNION.v1.py",
    "bytes": 43311,
    "sha256": "081a33f60e15d8538822848264c9c8eb1ffbc524671911aa597f6ea7a1648911",
    "git_blob_sha": "3ceaf1b069de035b068e5a41e70013c2381f9c50"
  },
  {
    "name": "RESTORE_ORIGINAL_CORE35_QUERY163_ROOT12.v2.py",
    "bytes": 13722,
    "sha256": "1571701f83c1a38666119caa885883e2453f94371fe4618ab69ff270f6e2d1c3",
    "git_blob_sha": "392cdbe5acd03abc27e188ee67f492aec268fb2d"
  },
  {
    "name": "ORIGINAL_CORE35_QUERY163_ROOT12_INPUTS.json",
    "bytes": 104363,
    "sha256": "a929fcd024a73df7e671d9b02c03a38200042da311378152ea29d2e1887f5428",
    "git_blob_sha": "f4e3dd4ef123c7cf0c97876d7758621e24e57e01"
  },
  {
    "name": "original-controls/COMPLETE_RUNTIME_CUSTODY_HELPER.py",
    "bytes": 22142,
    "sha256": "4166dd1f04b82176b3bc97a5e26b4409ce0d8165b4520ab028c7bcee4dbbd2e6",
    "git_blob_sha": "75289afb9e6701d0463df391af1c33b19e885355"
  },
  {
    "name": "original-controls/COMPLETE_SEMANTIC147_READER.py",
    "bytes": 5359,
    "sha256": "41a58fbf02a2e15587e96e639df770c2aafe1503aaf48c7864be1c62f1efa991",
    "git_blob_sha": "1eb5f489e4f5178a9fb43a9e0f3503f7ae596a00"
  },
  {
    "name": "original-controls/ORIGINAL147_SEMANTIC_FACTORY.py",
    "bytes": 69653,
    "sha256": "b0435ea43d237913bb40d362b8d52d95b8428607455788c3f077dcb365bfc1e8",
    "git_blob_sha": "b6bbdbc75486b406bfb1f74b8566b075a2aa6138"
  },
  {
    "name": "original-controls/ACTIVE_SOURCE_BUILDER.py",
    "bytes": 18797,
    "sha256": "e669c3dc017a2438b567975df25ede7a4200a0e5f6bcde54321a2e9c1794e14c",
    "git_blob_sha": "bd9ff2bc0dc08fbf8a82267e4e6fa92b4c48b376"
  }
]
ENVELOPE = {"repository_path":"tools/current_runtime/current110_source32/recovery-v2/semantic/COMPLETE_OUTPUTS.envelope.json",
            "bytes":5902105,"sha256":"7c0b175bff1bd3193c2aa43640c05f835904afe92f79ba7acdcb6effb8b152f4",
            "git_blob_sha":"10a2b96f9b81fbffc2c823d3988b1d5f60009ee6"}
RESOURCE = {"CPU_seconds":60,"wall_seconds":90,"address_space_bytes":2147483648,
            "aggregate_memory_bytes":2147483648}
def need(value,message):
    if not value:
        raise AssertionError(message)
def pin(raw):
    return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def module(raw,name,path):
    value = types.ModuleType(name)
    value.__file__ = str(path)
    sys.modules[name] = value
    exec(compile(raw,str(path),"exec"),value.__dict__)
    return value
def deadline(signum,frame):
    raise TimeoutError("entire source construction component90-second wall budget")
def bootstrap(path, want):
    import stat
    path = Path(path)
    need(path.is_absolute() and str(path)==os.path.normpath(str(path)),
         "absolute fixed restorer source path")
    parents = []
    fd = None
    def st(s):
        return {"device":s.st_dev,"inode":s.st_ino,"mode":s.st_mode,"nlink":s.st_nlink,
                "uid":s.st_uid,"gid":s.st_gid,"bytes":s.st_size,
                "mtime_ns":s.st_mtime_ns,"ctime_ns":s.st_ctime_ns}
    try:
        current = os.open(path.anchor,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
        parents.append(current)
        for name in path.parts[1:-1]:
            current = os.open(name,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW,dir_fd=current)
            parents.append(current)
        fd = os.open(path.name,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK,dir_fd=current)
        before = os.fstat(fd)
        need(stat.S_ISREG(before.st_mode) and before.st_nlink==1,"ordinary fixed restorer source")
        with os.fdopen(fd,"rb",closefd=False) as stream:
            raw = stream.read(want["bytes"]+1)
        after = os.fstat(fd)
        named = os.stat(path.name,dir_fd=current,follow_symlinks=False)
        need(st(before)==st(after)==st(named) and pin(raw)=={k:want[k] for k in ("bytes","sha256")},
             "complete restorer bytes and unchanged nine fields")
        git = hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
        need(git==want["git_blob_sha"],"whole fixed restorer Git identity")
    finally:
        if fd is not None:
            os.close(fd)
        for current in reversed(parents):
            os.close(current)
    return raw,{"path":str(path),**pin(raw),"git_blob_sha":git,"entity":st(after),"whole_EOF":True}

def manager_seconds(value):
    if value=="1min 30s":return 90
    if value=="90s":return 90
    if value=="90000000us":return 90
    raise AssertionError("unexpected exact90s manager duration "+repr(value))
def cgroup_observation(unit):
    raw=Path("/proc/self/cgroup").read_text()
    rows=[x[3:]for x in raw.splitlines()if x.startswith("0::")]
    need(len(rows)==1,"one unified actual cgroup")
    cg=rows[0];need(cg.startswith("/")and".."not in PurePosixPath(cg).parts,"safe actual cgroup")
    root=Path("/sys/fs/cgroup");path=root/cg.lstrip("/")
    need(path.is_dir(),"actual cgroup directory")
    props=["ControlGroup","MainPID","ExecMainPID","User","MemoryMax","MemoryAccounting","RuntimeMaxUSec","LimitCPU","LimitAS","KillMode","InvocationID","ActiveState","SubState"]
    process=subprocess.run(["/usr/bin/systemctl","show",unit,"--no-pager","--property="+",".join(props)],stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=5,check=False)
    need(process.returncode==0 and process.stderr==b"","complete manager observation")
    text=process.stdout.decode();pairs=dict(x.split("=",1)for x in text.splitlines()if"="in x)
    need(set(pairs)==set(props),"all manager properties")
    need(pairs["ControlGroup"]==cg and int(pairs["MainPID"])==os.getpid()and int(pairs["ExecMainPID"])==os.getpid(),"actual own unit process")
    need(pairs["User"]in(str(os.getuid()),pwd.getpwuid(os.getuid()).pw_name),"actual same UID service")
    need(pairs["MemoryMax"]=="2147483648"and pairs["MemoryAccounting"]=="yes"and manager_seconds(pairs["RuntimeMaxUSec"])==90,"original2GiB90s manager limits")
    need(pairs["LimitCPU"]=="60"and pairs["LimitAS"]=="2147483648"and pairs["KillMode"]=="control-group","original60CPU2GiBAS and complete group cleanup")
    need(pairs["ActiveState"]=="active"and pairs["SubState"]=="running"and len(pairs["InvocationID"])==32,"live unique original invocation")
    values={n:(path/n).read_text()for n in("memory.max","memory.current","memory.peak","memory.events","cpu.stat","pids.current")}
    need(values["memory.max"].strip()=="2147483648","actual cgroup2GiB")
    ancestors=[];walk=path
    while True:
        ancestors.append({"path":str(walk),"cpu.max":(walk/"cpu.max").read_text()if(walk/"cpu.max").exists()else None,"memory.max":(walk/"memory.max").read_text()if(walk/"memory.max").exists()else None})
        if walk==root:break
        walk=walk.parent
    return {"proc_self_cgroup":raw,"path":cg,"pid":os.getpid(),"uid":os.getuid(),"unit":unit,"manager_stdout":text,"manager_stderr":"","manager_exit":0,"properties":pairs,"kernel_files":values,"ancestors":ancestors}

def main():
    started = time.monotonic()
    need(sys.flags.isolated==1 and sys.flags.no_site==1 and
         sys.dont_write_bytecode and sys.flags.optimize==0,
         "isolated original source-only Python process")
    resource.setrlimit(resource.RLIMIT_CPU,(60,60))
    resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648))
    signal.signal(signal.SIGALRM,deadline)
    signal.alarm(90)
    p = argparse.ArgumentParser()
    for key in ("repo","output","head","unit","self-sha256"):
        p.add_argument("--"+key,required=True)
    p.add_argument("--self-bytes",type=int,required=True)
    q = p.parse_args()
    repo = Path(q.repo)
    out = Path(q.output)
    for path in (repo,out):
        need(path.is_absolute() and str(path)==os.path.normpath(str(path)),
             "normalized actual repository and output")
    need(not out.exists() and not out.is_symlink() and repo not in out.parents
         and out not in repo.parents and repo!=out,"new independent CI output root")
    need(len(q.head)==40 and all(c in"0123456789abcdef" for c in q.head),
         "entire actual source Git head")
    run = os.environ["GITHUB_RUN_ID"]
    attempt = os.environ["GITHUB_RUN_ATTEMPT"]
    need(run.isdigit() and attempt=="1" and
         q.unit=="heptatorch-current4483-semantic-owner-source-"+run+"-"+attempt+".service"
         and os.environ["GITHUB_SHA"]==q.head,
         "one exact push invocation, no retry identity")
    for parent in out.parents:
        need(parent.is_dir() and not parent.is_symlink(),"ordinary output ancestry")
    helper_pin = next(x for x in CONTROLS if x["name"]=="original-controls/COMPLETE_RUNTIME_CUSTODY_HELPER.py")
    helper_path = repo/PREFIX/helper_pin["name"]
    helper_raw,helper_row = bootstrap(helper_path,helper_pin)
    H = module(helper_raw,"fixed_runtime_custody_functions_only",helper_path)
    out.mkdir(mode=0o700)
    observations = []
    phase = "source-input-preparation"
    try:
        head = H.whole(repo/".git/HEAD").decode().strip()
        need(head==q.head,"exact detached checked-out event commit")
        own_path = repo/PREFIX/"RUN_CURRENT4483_SEMANTIC_OWNER_SOURCE_ACTIONS.v1.py"
        need(Path(__file__)==own_path,"executed complete published controller role")
        own = H.whole(own_path,{"bytes":q.self_bytes,"sha256":q.self_sha256})
        need(H.whole(helper_path,helper_pin)==helper_raw,"same complete fixed runtime helper")
        observations.append(cgroup_observation(q.unit))
        inputs = out/"inputs"
        inputs.mkdir(mode=0o700)
        controls = inputs/"controls"
        controls.mkdir(mode=0o700)
        H.create(inputs/"EXECUTED_ACTIONS_CONTROLLER.py",own,pin(own))
        copies = {}
        for row in CONTROLS:
            raw = H.whole(repo/PREFIX/row["name"],row)
            destination = controls/row["name"]
            destination.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
            H.create(destination,raw,row)
            copies[row["name"]] = destination
        envelope = controls/"ORIGINAL_SEMANTIC147_OUTPUTS.envelope.json"
        H.create(envelope,H.whole(repo/ENVELOPE["repository_path"],ENVELOPE),ENVELOPE)
        origin,origin_rows = H.bind_delivery(repo,H.ORIGIN_PREFIX,H.PINS["origin_delivery"],93)
        H.create(inputs/"ORIGINAL_FRESH_ORIGIN_DELIVERY.json",
                 H.whole(repo/H.ORIGIN_PREFIX/"COMPLETE_DELIVERY.json",H.PINS["origin_delivery"]),
                 H.PINS["origin_delivery"])
        runtime,restoration = H.restore_exact_runtime(repo,origin,inputs)
        H.emit(out/"COMPLETE_RUNTIME_RESTORATION.json",restoration)
        H.emit(out/"COMPLETE_FIXED_CONTROL_BINDING.json",
               {"schema":"heptatorch.current4483.source-construction.fixed-controls.v1",
                "head":q.head,"controls":CONTROLS,"original_envelope":ENVELOPE,
                "origin_delivery":origin_rows,
                "actual_source_and_copy_entities":list(H.WATCH.values()),
                "original147_envelope_whole_verification_pending":True,
                "original210_inputs_restore_pending":True,
                "source_constructor_started":False,"Core_grant":False,
                "full_SOURCE_admission":None})
        del restoration,origin,origin_rows
        restorer_path = copies["RESTORE_ORIGINAL_CORE35_QUERY163_ROOT12.v2.py"]
        restorer_pin = next(x for x in CONTROLS if x["name"]==restorer_path.name)
        R = module(H.whole(restorer_path,restorer_pin),"fixed_original210_restorer",restorer_path)
        population_root = out/"original-role-restoration"
        phase = "all-original210-physical-copies"
        s = io.StringIO()
        e = io.StringIO()
        try:
            with contextlib.redirect_stdout(s),contextlib.redirect_stderr(e):
                restored_rc = R.run(types.SimpleNamespace(
                    repository_root=str(repo),
                    specification=str(copies["ORIGINAL_CORE35_QUERY163_ROOT12_INPUTS.json"]),
                    output=str(population_root)))
        finally:
            H.create(out/"ORIGINAL210_RESTORATION.stdout",s.getvalue().encode())
            H.create(out/"ORIGINAL210_RESTORATION.stderr",e.getvalue().encode())
        need(restored_rc==0 and e.getvalue()=="","actual entire original210 restoration")
        restoration_report = H.whole(population_root/"REPORT.json")
        need(json.loads(s.getvalue())["report"]["sha256"]==pin(restoration_report)["sha256"],
             "actual complete restoration stdout and report join")
        derive_path = copies["DERIVE_CURRENT4483_SEMANTIC_OWNER_UNION.v1.py"]
        derive_pin = next(x for x in CONTROLS if x["name"]==derive_path.name)
        D = module(H.whole(derive_path,derive_pin),"fixed_current4483_source_constructor",derive_path)
        phase = "entire-current4483-semantic-and-owner-union"
        s = io.StringIO()
        e = io.StringIO()
        try:
            with contextlib.redirect_stdout(s),contextlib.redirect_stderr(e):
                derived_rc = D.run(types.SimpleNamespace(
                    restorer=str(restorer_path),runtime=str(runtime),
                    original_envelope=str(envelope),
                    original_reader=str(copies["original-controls/COMPLETE_SEMANTIC147_READER.py"]),
                    original_factory=str(copies["original-controls/ORIGINAL147_SEMANTIC_FACTORY.py"]),
                    builder=str(copies["original-controls/ACTIVE_SOURCE_BUILDER.py"]),
                    population_spec=str(copies["ORIGINAL_CORE35_QUERY163_ROOT12_INPUTS.json"]),
                    population_report=str(population_root/"REPORT.json"),
                    output=str(out/"constructed")))
        finally:
            H.create(out/"SOURCE_CONSTRUCTION.stdout",s.getvalue().encode())
            H.create(out/"SOURCE_CONSTRUCTION.stderr",e.getvalue().encode())
        need(derived_rc==0 and e.getvalue()=="","complete new source constructor actually passed")
        construction_report = H.whole(out/"constructed/REPORT.json")
        summary = json.loads(construction_report)
        need(json.loads(s.getvalue())["report"]["sha256"]==pin(construction_report)["sha256"]
             and summary["status"]=="PASS_CURRENT4483_COMPLETE_SOURCE_CONSTRUCTION_ONLY",
             "whole actual source-construction stdout/report role")
        need(summary["complete_physical_counts"]=={"functions":4483,"blocks":44388,"instructions":210013}
             and summary["construction_refusal_counts"]=={"original":8,"additional":24}
             and summary["owner_union_counts"]["helpers"]==27,
             "entire current physical and original semantic-construction populations")
        for key in ("model_executed","compiler_executed","native_executed","SOURCE_executed",
                    "Core_grant","original_source_models_executed",
                    "original_previous134_factory_reexecuted",
                    "original9_fixed_factory_input_refusals_reexecuted",
                    "historical_entity_identity_inherited","current64_physical_gate_inherited"):
            need(summary[key] is False,"exact construction-only scope "+key)
        need(summary["full_SOURCE_admission"] is None and summary["original32_admission"] is None,
             "no SOURCE or original32 permission from source construction")
        for key in ("complete4483_source_relation",
                    "all4450_unprojected_bodies_and_calls_remain_physical",
                    "all33_original_semantic_projections_retained",
                    "all147_original_edit_prefixes_retained","all27_helpers_complete",
                    "all_original213_entities_rechecked"):
            need(summary[key] is True,"all complete source proof obligations "+key)
        need(summary["resource"]=={"cpu_seconds":60,"wall_seconds":90,"memory_bytes":2147483648}
             and summary["original14_limits"]==D.LIMITS,"original source-construction budgets")
        need(summary["initial_cgroup"]["path"]==observations[0]["path"]
             and summary["final_cgroup"]["path"]==observations[0]["path"],
             "one actual resource cgroup across preparation and complete construction")
        for path in sorted(out.rglob("*")):
            need(not path.is_symlink(),"no output symlink")
            if path.is_file():
                H.whole(path)
            else:
                need(path.is_dir(),"no special output")
        for path,row in list(H.WATCH.items()):
            H.whole(Path(path),row)
        phase = "final-original-resource-and-entity-observation"
        observations.append(cgroup_observation(q.unit))
        first,last = observations[0],observations[-1]
        need(first["path"]==last["path"] and
             first["properties"]["InvocationID"]==last["properties"]["InvocationID"],
             "same actual invocation before and after all work")
        def stats(text):
            return {k:int(v) for k,v in (x.split() for x in text.splitlines())}
        initial_events = stats(first["kernel_files"]["memory.events"])
        final_events = stats(last["kernel_files"]["memory.events"])
        need(final_events["oom"]==initial_events["oom"]
             and final_events["oom_kill"]==initial_events["oom_kill"],
             "no actual aggregate OOM during restoration or source construction")
        need(stats(last["kernel_files"]["cpu.stat"])["usage_usec"]<60000000
             and int(last["kernel_files"]["memory.peak"])<=2147483648,
             "whole actual aggregate60CPU and2GiB")
        for observation in observations:
            for ancestor in observation["ancestors"]:
                memory = ancestor["memory.max"]
                need(memory is None or memory.strip()=="max" or int(memory)>=2147483648,
                     "no hidden smaller ancestor aggregate memory bound")
        need(resource.getrlimit(resource.RLIMIT_CPU)==(60,60)
             and resource.getrlimit(resource.RLIMIT_AS)==(2147483648,2147483648),
             "unchanged original process limits")
        usage = resource.getrusage(resource.RUSAGE_SELF)
        child_usage = resource.getrusage(resource.RUSAGE_CHILDREN)
        cpu = usage.ru_utime+usage.ru_stime+child_usage.ru_utime+child_usage.ru_stime
        elapsed = time.monotonic()-started
        need(cpu<60 and elapsed<90,"all restoration/construction/verification within original budgets")
        result = {
            "schema":"heptatorch.current4483.semantic-owner-source.actual-actions-v1",
            "status":"PASS_FRESH_ACTIONS_CURRENT4483_SEMANTIC_OWNER_SOURCE_COMPONENT",
            "run_id":run,"attempt":attempt,"head":q.head,"unit":q.unit,
            "controller":pin(own),"constructor":derive_pin,"resource":RESOURCE,
            "source_construction_report":{"path":str(out/"constructed/REPORT.json"),**pin(construction_report)},
            "original210_restoration_report":{"path":str(population_root/"REPORT.json"),**pin(restoration_report)},
            "actual_cgroup_observations":observations,
            "complete_actual_new_inputs_and_outputs":list(H.WATCH.values()),
            "actual_CPU_seconds_including_observation_children":cpu,
            "actual_elapsed_seconds":elapsed,"max_RSS_KiB":usage.ru_maxrss,
            "component_main_executed_once":True,
            "original35_163_12_input_roles":210,"original_independent_output_entities":213,
            "original_source_models_executed":False,"model_executed":False,
            "compiler_executed":False,"native_executed":False,"Torch_executed":False,
            "strict_bridge_main_executed":False,"current64_guard_main_executed":False,
            "Core_gate_grant_issued":False,"runtime_qualified":False,
            "full_SOURCE_admission":None,"original32_admission":None,
            "default_qualification_mutated":False,"registry_mutated":False,
            "full_pytorch_rewrite_complete":False}
        report = H.emit(out/"REPORT.json",result)
        need(time.monotonic()-started<90,"whole final report within the original90-second wall bound")
        signal.alarm(0)
        print(json.dumps({"status":result["status"],"report":report,
                          "full_SOURCE_admission":None,"runtime_qualified":False},
                         sort_keys=True),flush=True)
        return 0
    except BaseException as error:
        failure = {
            "schema":"heptatorch.current4483.semantic-owner-source.actual-actions-failure-v1",
            "status":"FAIL_FRESH_ACTIONS_CURRENT4483_SEMANTIC_OWNER_SOURCE_COMPONENT",
            "phase":phase,"error":repr(error),"traceback":traceback.format_exc(),
            "elapsed_seconds":time.monotonic()-started,
            "head":q.head,"run_id":run,"attempt":attempt,"unit":q.unit,
            "observations":observations,"complete_current_entities_observed":list(H.WATCH.values()),
            "full_SOURCE_admission":None,"Core_gate_grant_issued":False,
            "native_executed":False,"runtime_qualified":False}
        try:
            H.emit(out/"FAILURE.json",failure)
        except BaseException:
            pass
        signal.alarm(0)
        print(json.dumps({"status":failure["status"],"phase":phase,"error":repr(error)},
                         sort_keys=True),file=sys.stderr,flush=True)
        return 1
if __name__=="__main__":
    raise SystemExit(main())
