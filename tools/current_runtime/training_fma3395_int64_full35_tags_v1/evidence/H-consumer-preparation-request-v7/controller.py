#!/usr/bin/env python3
"""Rebind all original cold/source readers to repaired FMA; prepare all206 unchanged observers."""
import ast,base64,gzip,hashlib,io,json,os,shutil,stat,sys,time,traceback,types,urllib.parse,urllib.request
from pathlib import Path
ROOT=Path("/tmp/HeptaTorch-joint3395-full35-complete-inputs-v1/repository")
VALIDATION=ROOT.parent/"validation-source"
OUT=Path("/tmp/HeptaTorch-I64-full35-consumer-preparation-v7")
PREPARED=Path("/tmp/HeptaTorch-I64-full35-consumer-prepared-v7")
REPAIR_PACKAGE="tools/current_runtime/training_f32_tanh_vjp_fma_full35_v2"
PACKAGE="tools/current_runtime/training_f32_tanh_vjp_fma_full35_v1"
CURRENT_PACKAGE="tools/current_runtime/training_fma3395_int64_full35_v1"
SUPERVISOR_PIN=dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523")
COPY_PIN=dict(bytes=6303925,sha256="5630fa381bcb97c4fc964d3c86e75e64a5807215105d6ee7e0ff086f3699b5e5")
def need(v,m):
    if not v:raise ValueError("FMA full35 complete preparation: "+m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def enc(x):return (json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
def physical(path):
    a=path.lstat()
    need(path.is_absolute() and path.resolve(strict=True)==path and stat.S_ISREG(a.st_mode) and a.st_nlink==1,"canonical single-link input "+str(path))
    raw=path.read_bytes();b=path.lstat();fields=("st_dev","st_ino","st_size","st_mode","st_nlink","st_mtime_ns","st_ctime_ns")
    need(all(getattr(a,k)==getattr(b,k) for k in fields),"complete unchanged physical input")
    return raw,dict(path=str(path),content=pin(raw),physical={k:getattr(b,k) for k in fields})
def write(path,raw,existing=False):
    path.parent.mkdir(parents=True,exist_ok=True)
    if path.exists():
        need(existing,"fresh output root");old,p=physical(path)
        need(old==raw and stat.S_IMODE(p["physical"]["st_mode"])==0o644,"identical bytes and mode source only");return p
    with path.open("xb") as f:f.write(raw);f.flush();os.fsync(f.fileno())
    path.chmod(0o644);current,p=physical(path);need(current==raw,"all created bytes read back");return p
def resources():
    r=[x.split() for x in Path("/proc/meminfo").read_text().splitlines() if x.startswith("MemAvailable:")]
    need(len(r)==1 and r[0][2]=="kB","actual resource units")
    return dict(memory_available_bytes=int(r[0][1])*1024,disk_free_bytes=shutil.disk_usage(OUT.parent).free)
def module(path,raw,name):
    m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and sys.version_info[:2]==(3,12),"original isolated CPython3.12")
    os.umask(0o022);started=time.monotonic();payload_raw=sys.stdin.buffer.read();payload=json.loads(payload_raw)
    need(payload["schema"]=="heptatorch.actual3395fma-I64.complete-original206-consumer-request.v7","fixed source request")
    before=resources();need(before["memory_available_bytes"]>=3<<30 and before["disk_free_bytes"]>=2<<30,"original full source startup reserves")
    prior_fence=json.loads(payload["prior_unknown_fence_text"])
    need(prior_fence["schema"]=="hepta.process-retire-unobserved-result.v1"
         and prior_fence["job_id"]=="1a2883c72ce-774e-4b3c"
         and prior_fence["request_digest"]=="c4867dae6769d112f0dd55131ea3b0e629908b4d12e46a4ae680f75602c9dd0f"
         and prior_fence["future_original_launch_fenced"] is True
         and prior_fence["historical_execution_outcome"]=="unknown"
         and prior_fence["original_request_must_not_be_replayed"] is True
         and prior_fence["business_effects_reverted"] is False,"official exact-identity future fence; historical outcome remains unknown")
    prior_fence_v3=json.loads(payload["prior_unknown_v3_fence_text"])
    need(prior_fence_v3["schema"]=="hepta.process-retire-unobserved-result.v1"
         and prior_fence_v3["job_id"]=="1a2885fa6b9-774e-4c2f"
         and prior_fence_v3["request_digest"]=="aaf5af7a3a7cfeedc500b6fa34c7eab0b076273bf15f9681665df09d41c30abd"
         and prior_fence_v3["future_original_launch_fenced"] is True
         and prior_fence_v3["historical_execution_outcome"]=="unknown"
         and prior_fence_v3["original_request_must_not_be_replayed"] is True
         and prior_fence_v3["business_effects_reverted"] is False,
         "second original unknown identity officially future-fenced, historical effects unknown")
    old_roots=[Path("/tmp/HeptaTorch-fma3395-full35-generator-wheel-FE-preparation-v1"),
               Path("/tmp/HeptaTorch-fma3395-full35-generator-wheel-FE-prepared-v1"),
               Path("/tmp/HeptaTorch-fma3395-full35-generator-wheel-FE-preparation-v3"),
               Path("/tmp/HeptaTorch-fma3395-full35-generator-wheel-FE-prepared-v3")]
    need(all(not p.exists() and not p.is_symlink() for p in old_roots),"both original attempt and prepared roots remain absent")
    matching=[]
    for proc in Path("/proc").iterdir():
        if not proc.name.isdigit() or int(proc.name)==os.getpid():continue
        try:
            if proc.stat().st_uid!=os.geteuid():continue
            command=(proc/"cmdline").read_bytes()
        except FileNotFoundError:continue
        except ProcessLookupError:continue
        if any(str(p).encode() in command for p in old_roots):matching.append(int(proc.name))
    need(not matching,"no current same-user process references the two original output identities")
    cancelled=json.loads(payload["prior_cancelled_terminal_text"])
    cancelled_streams=json.loads(payload["prior_cancelled_streams_text"])
    need(cancelled["job_id"]=="1a2890b4221-774e-5375" and cancelled["state"]=="cancelled"
         and cancelled["exit_code"]==-15 and cancelled["cancelled"] is True
         and cancelled["timed_out"] is False and cancelled["output_complete"] is True
         and cancelled["output_durable"] is True,"original cancellation retained; cause remains unknown")
    need(cancelled_streams["job_id"]==cancelled["job_id"]
         and cancelled_streams["stdout"]["offset"]==0 and cancelled_streams["stdout"]["next_offset"]==5740
         and cancelled_streams["stdout"]["eof"] is True and cancelled_streams["stderr"]["eof"] is True
         and cancelled_streams["stderr"]["text"]==""
         and pin(cancelled_streams["stdout"]["text"].encode())==dict(bytes=5740,sha256="da6ffd78771bb50816d2684852c216141d1bf5e673f99b79af10ba30c16779d3"),
         "complete official cancelled streams unchanged")
    cancelled_roots=[Path("/tmp/HeptaTorch-I64-full35-consumer-preparation-v2"),Path("/tmp/HeptaTorch-I64-full35-consumer-prepared-v2")]
    cancelled_matching=[]
    for proc in Path("/proc").iterdir():
        if not proc.name.isdigit() or int(proc.name)==os.getpid():continue
        try:
            if proc.stat().st_uid!=os.geteuid():continue
            command=(proc/"cmdline").read_bytes()
        except (FileNotFoundError,ProcessLookupError):continue
        if any(str(p).encode() in command for p in cancelled_roots):cancelled_matching.append(int(proc.name))
    need(not cancelled_matching,"no actual current process references cancelled output identities; no original process is stopped")
    cancelled_report,cancelled_report_pin=physical(cancelled_roots[0]/"report.json")
    need(pin(cancelled_report)==dict(bytes=218699,sha256="52b3b4b7bdc8de8112191d9d84b081a1dfcdcc3b378563c90bc3f8ad46ab497b"),"whole frozen incomplete report retained without assigning completion")
    oom=payload["prior_OOM_history"]
    oom_terminal=json.loads(oom["v3_terminal_text"])
    oom_exit=json.loads(oom["v3_exit_text"])
    journal_exit=json.loads(oom["journal_exit_text"])
    journal_witness=json.loads(oom["journal_exit_witness_text"])
    need(oom_terminal["job_id"]=="1a28913885d-774e-53e3" and oom_terminal["state"]=="cancelled"
         and oom_terminal["exit_code"]==-15 and oom_terminal["cancelled"] is True
         and oom_terminal["timed_out"] is False and oom_terminal["output_complete"] is True
         and oom_terminal["output_durable"] is True,"entire original v3 cancellation retained")
    need(oom_exit["job_id"]==oom_terminal["job_id"] and oom_exit["exit_code"]==-15
         and journal_exit["job_id"]=="1a2891e2fe1-774e-544b" and journal_exit["exit_code"]==0
         and journal_exit["output_complete"] is True and journal_exit["output_durable"] is True
         and journal_exit["timed_out"] is False and journal_exit["cancelled"] is False,
         "original exit files for cancellation and read-only diagnosis")
    need(pin(oom["journal_stdout_text"].encode())==dict(bytes=14950,sha256="bdde0fa6024af6f84c31a613356d26786d7f08cba4b4ccfea1b9ff2b0f7643a6"),
         "complete original two-unit service journal")
    journal_rows=[json.loads(line) for line in oom["journal_stdout_text"].splitlines()]
    units={"hepta-runtime-job-1a2890b4221-774e-5375.service","hepta-runtime-job-1a28913885d-774e-53e3.service"}
    need({row["USER_UNIT"] for row in journal_rows if row.get("UNIT_RESULT")=="oom-kill"}==units,
         "both original cancellations have actual service OOM results")
    for job,name,expected in (("1a28913885d-774e-53e3","exit.json",oom["v3_exit_text"]),
                              ("1a2891e2fe1-774e-544b","exit.json",oom["journal_exit_text"]),
                              ("1a2891e2fe1-774e-544b","exit.witness.json",oom["journal_exit_witness_text"])):
        actual,_=physical(Path("/home/qian-qi/.local/state/hepta-runtime-mac-worker/jobs")/job/name)
        need(actual==expected.encode(),"complete original runtime terminal identity unchanged")
    oom_roots=[Path("/tmp/HeptaTorch-I64-full35-consumer-preparation-v3"),Path("/tmp/HeptaTorch-I64-full35-consumer-prepared-v3")]
    oom_matching=[]
    for proc in Path("/proc").iterdir():
        if not proc.name.isdigit() or int(proc.name)==os.getpid():continue
        try:
            if proc.stat().st_uid!=os.geteuid():continue
            command=(proc/"cmdline").read_bytes()
        except (FileNotFoundError,ProcessLookupError):continue
        if any(str(path).encode() in command for path in oom_roots):oom_matching.append(int(proc.name))
    need(not oom_matching,"no current process for the cancelled v3 identity before fresh output; no process is stopped")
    need(not OUT.exists() and not PREPARED.exists(),"new FMA source and readback roots");OUT.mkdir();write(OUT/"request-input.json",payload_raw)
    report=dict(schema="heptatorch.actual3395fma-I64.full35.cold-and-source-attempt.v1",status="RUNNING",resource_before=before,
                native_executed=False,Torch_executed=False,original33_executed=False,original35_qualified=False,actual_outer_command_routes_admitted=False)
    report["prior_unknown"]=dict(official_fence=prior_fence,historical_execution_outcome="unknown",business_effects_reverted=False,checked_paths=[str(p) for p in old_roots],both_output_roots_absent=True,current_same_user_matching_pids=matching,own_pid_excluded=os.getpid())
    report["prior_cancelled_attempt"]=dict(authoritative_terminal=cancelled,
        cause="UNKNOWN",original_output_roots=[str(p) for p in cancelled_roots],
        current_same_user_matching_pids=cancelled_matching,own_pid_excluded=os.getpid(),
        original_incomplete_report=cancelled_report_pin,official_streams=cancelled_streams,
        original_attempt_replayed=False,original_inputs_and_outputs_modified=False)
    report["prior_unknown_v3"]=dict(official_fence=prior_fence_v3,historical_execution_outcome="unknown",business_effects_reverted=False)
    report["prior_v3_OOM"]=dict(authoritative_terminal=oom_terminal,original_exit=oom_exit,
        service_journal=journal_rows,full_journal_sha256=pin(oom["journal_stdout_text"].encode())["sha256"],
        current_original_matching_pids=oom_matching,resource_limits_modified=False,
        original_attempt_replayed=False,global_or_cgroup_OOM_not_distinguished=True)
    failed_status=json.loads(payload["prior_failed_status_text"])
    failed_process=json.loads(payload["prior_failed_process_text"])
    need(failed_status["job_id"]=="1a288441003-774e-4b7b" and failed_status["state"]=="failed"
         and failed_status["exit_code"]==1 and failed_status["output_complete"] is True
         and failed_status["timed_out"] is False and failed_process["exit_code"]==1
         and failed_process["stdout_EOF"] is True and failed_process["stderr_EOF"] is True
         and failed_process["stderr_bytes"]==1284
         and failed_process["stderr_sha256"]=="75eae6b6883b7c445df65a84085a27399bc9a3d84844eb76786d7015ed6b6f51",
         "original complete preparation failure is preserved as a failure")
    need(pin(payload["prior_failed_stderr_text"].encode())==dict(bytes=1284,sha256="75eae6b6883b7c445df65a84085a27399bc9a3d84844eb76786d7015ed6b6f51"),
         "all original failed child stderr bytes retained")
    report["prior_failed_preparation"]=dict(authoritative_status=failed_status,process=failed_process,
        original_stderr=payload["prior_failed_stderr_text"],historical_status="FAIL_RETAINED",
        repaired_new_source_mode_policy="preserve mode captured by the complete original Inputs reader")
    save=lambda:(OUT/"report.json").write_bytes(enc(report))
    inputs={};copies={};failed=False;save()
    previous=payload["prior_consumer_failure"]
    authority=json.loads(previous["authority"]);process=json.loads(previous["child_process"])
    need(authority["job_id"]=="1a28905d8a5-774e-5325" and authority["state"]=="failed"
         and authority["exit_code"]==1 and authority["output_complete"] is True
         and authority["timed_out"] is False and authority["automatic_retry"] is False,
         "original consumer attempt is an authoritative retained failure")
    need(process["exit_code"]==1 and process["stdout_EOF"] is True and process["stderr_EOF"] is True
         and process["stderr_bytes"]==1683 and process["stderr_sha256"]=="5c11392a20bfeee270024324bf664b7f6cfea01b830159e92ef2de9df28d7640"
         and pin(previous["child_stderr"].encode())==dict(bytes=1683,sha256="5c11392a20bfeee270024324bf664b7f6cfea01b830159e92ef2de9df28d7640"),
         "entire original failed child process and stderr retained")
    report["prior_consumer_failure"]=previous;save()
    FE_previous=payload["prior_v4_FE_failure"]
    terminal=json.loads(FE_previous["authority"])
    need(terminal["job_id"]=="1a2892cc466-774e-54f3" and terminal["state"]=="failed"
         and terminal["exit_code"]==1 and terminal["output_complete"] is True
         and terminal["output_durable"] is True and terminal["cancelled"] is False
         and terminal["timed_out"] is False,"the actual failed v4 identity is retained")
    preserved={}
    for expected in FE_previous["files"]:
        prior_raw,prior_row=physical(Path(expected["path"]))
        need(prior_raw==expected["text"].encode()
             and pin(prior_raw)=={k:expected[k] for k in ("bytes","sha256")},
             "complete original v4 process/source/FE failure input unchanged")
        inputs[expected["path"]]=prior_row;preserved[expected["path"]]=prior_row
    need(any(json.loads(x["text"]).get("exit_code")==0 for x in FE_previous["files"]
             if x["path"].endswith("prepare-original206/process.json")),
         "original206 succeeded in v4 before the separate FE source failure")
    prior_gzip,prior_row=physical(Path(FE_previous["full_FE_gzip"]["path"]))
    need(pin(prior_gzip)=={k:FE_previous["full_FE_gzip"][k] for k in ("bytes","sha256")},
         "every byte of the entire original failed FE report archive")
    need(pin(gzip.decompress(prior_gzip))==FE_previous["complete_FE_report"],
         "entire original FE failure report length/SHA and gzip CRC")
    inputs[FE_previous["full_FE_gzip"]["path"]]=prior_row
    report["prior_v4_FE_failure"]=dict(authority=terminal,physical_originals=preserved,
        complete_FE_report=FE_previous["complete_FE_report"],original206_retains_PASS=True,
        original_FE_retains_FAIL=True,original33_not_executed=True,original35_not_qualified=True)
    save()
    try:
        raw,row=physical(ROOT.parent/"complete-copy-inputs.json");need(pin(raw)==COPY_PIN,"whole original6139 copy manifest")
        inputs[str(ROOT.parent/"complete-copy-inputs.json")]=row
        for relative,want in payload["new_sources"].items():
            rel=Path(relative);need(not rel.is_absolute() and ".." not in rel.parts and want["mode"]==0o644,"complete source path and mode");path=ROOT/rel
            if path.exists():
                raw,row=physical(path);need(pin(raw)=={k:want[k] for k in ("bytes","sha256")} and stat.S_IMODE(row["physical"]["st_mode"])==want["mode"],"existing whole fixed source")
            elif "source" in want:
                origin=Path(want["source"]);raw,source_row=physical(origin)
                need(pin(raw)=={k:want[k] for k in ("bytes","sha256")},"whole fixed original H source")
                inputs[str(origin)]=source_row;row=write(path,raw)
            else:
                need(len(want["ref"])==40,"immutable source commit")
                url="https://raw.githubusercontent.com/TrillionniumFoundation/HeptaTorch/"+want["ref"]+"/"+urllib.parse.quote(relative,safe="/")
                with urllib.request.urlopen(urllib.request.Request(url,headers={"User-Agent":"HeptaTorch-full35-FMA"}),timeout=120) as r:
                    need(r.status==200,"full immutable source response");raw=r.read(want["bytes"]+1);need(r.read(1)==b"","complete bounded source EOF")
                need(pin(raw)=={k:want[k] for k in ("bytes","sha256")},"complete immutable source pin "+relative);row=write(path,raw)
            if relative.endswith(".py"):ast.parse(raw,filename=str(path))
            copies[relative]=row
        need(len(copies)==76,"all original75 plus the whole ViewInfo constructor-domain preparer");report["source_copies"]=copies;save()
        # All original76 inputs remain fixed; new helpers are additive only.
        capsule_pin=payload["current_consumer_capsule"]
        need(capsule_pin["ref"]=="c9c79fab6db7c42897f3271bd4eb8473e2dc9872"
             and capsule_pin["path"]==CURRENT_PACKAGE+"/evidence/source-v1/complete-source-capsule.json.gz",
             "one frozen complete source capsule")
        original_capsule=Path("/tmp/HeptaTorch-I64-full35-consumer-preparation-v1/complete-source-capsule.json.gz")
        compressed,capsule_physical=physical(original_capsule)
        inputs[str(original_capsule)]=capsule_physical
        need(pin(compressed)==capsule_pin["compressed"],"every compressed source capsule byte")
        with gzip.GzipFile(fileobj=io.BytesIO(compressed),mode="rb") as stream:
            capsule_raw=stream.read(capsule_pin["complete_JSON"]["bytes"]+1)
            need(stream.read(1)==b"","all uncompressed source EOF and CRC")
        need(pin(capsule_raw)==capsule_pin["complete_JSON"],"entire source capsule JSON")
        capsule=json.loads(capsule_raw)
        need(capsule["schema"]=="heptatorch.complete-I64-full35-consumer-source-capsule.v1"
             and len(capsule["files"])==capsule_pin["complete_files"]==121,
             "all121 complete current consumer and shared files")
        inputs[str(OUT/"complete-source-capsule.json.gz")]=write(OUT/"complete-source-capsule.json.gz",compressed)
        inputs[str(OUT/"complete-source-capsule.json")]=write(OUT/"complete-source-capsule.json",capsule_raw)
        current_copies={}
        prefixes=(CURRENT_PACKAGE+"/","tools/current_runtime/training_fma3395_original_domains_v1/",
                  "tests/training_fma3395_int64_shared_v1/")
        for relative,want in capsule["files"].items():
            rel=Path(relative)
            need(not rel.is_absolute() and ".." not in rel.parts and relative.startswith(prefixes)
                 and want["mode"]==0o644,"new explicit source namespace and actual mode")
            if want["encoding"]=="utf-8":raw=want["content"].encode()
            else:
                need(want["encoding"]=="base64","explicit whole binary source encoding")
                raw=base64.b64decode(want["content"],validate=True)
            need(pin(raw)=={k:want[k] for k in ("bytes","sha256")}
                 and hashlib.sha1(b"blob "+str(len(raw)).encode()+bytes((0,))+raw).hexdigest()==want["git_blob"],
                 "all current source bytes and original Git blob identity")
            path=ROOT/rel;row=write(path,raw,existing=True)
            if relative.endswith(".py"):ast.parse(raw,filename=str(path))
            current_copies[relative]=row;inputs[str(path)]=row
        report["current_consumer_copies"]=current_copies
        report["complete_current_source_capsule"]={k:v for k,v in capsule_pin.items()};save()
        relative_assets=payload["complete_original_relative_assets"]
        need(set(relative_assets)=={"basis-constructor_domain.py","basis-constructor-domain-pins.json",
             "parameter-policy-inverse.json","source_policy.py","outer_parameter.py"},
             "entire original preparation relative-source closure")
        assets={}
        for name,want in relative_assets.items():
            need(Path(name).name==name and want["mode"]==0o644,"original helper filename and mode")
            origin=ROOT/REPAIR_PACKAGE/name;raw,row=physical(origin)
            need(pin(raw)=={k:want[k] for k in ("bytes","sha256")}
                 and stat.S_IMODE(row["physical"]["st_mode"])==want["mode"],
                 "whole original relative helper bytes and mode")
            inputs[str(origin)]=row
            destination=ROOT/CURRENT_PACKAGE/name
            copied=write(destination,raw,existing=True);inputs[str(destination)]=copied
            if name.endswith(".py"):compile(raw,str(destination),"exec",dont_inherit=True,optimize=0)
            assets[name]=dict(original=row,current=copied,whole_original_bytes_equal=True)
        report["complete_original_relative_assets"]=assets
        report["complete_consumer_runtime_files"]=len(current_copies)+len(assets)
        need(report["complete_consumer_runtime_files"]==126,"all121 frozen plus5 original-relative files")
        save()
        memory_sources=payload["memory_sources"]
        need(set(memory_sources)=={"README.md","basis-profile.py","basis-prepare_execution.py","profile.py",
             "prepare_execution.py","profile-inverse.json","prepare-inverse.json","check_source.py","source-lock.json"},
             "all nine complete independent input-retention sources")
        memory_copies={}
        for name,want in memory_sources.items():
            need(Path(name).name==name and want["mode"]==0o644,"exact independent source filename and mode")
            raw=want["content"].encode()
            need(pin(raw)=={k:want[k] for k in ("bytes","sha256")},"whole new input-retention source bytes")
            path=ROOT/"tools/current_runtime/training_fma3395_int64_full35_memory_v1"/name
            row=write(path,raw,existing=True);inputs[str(path)]=row;memory_copies[name]=row
            if name.endswith(".py"):compile(raw,str(path),"exec",dont_inherit=True,optimize=0)
        report["complete_input_retention_sources"]=memory_copies;save()
        FE_sources=payload["FE_sources"]
        need(set(FE_sources)=={'fe-routes-inverse.json', 'README.md', 'check_source.py', 'read_actual_fe.py', 'bridge-lock.json', 'prepare_execution.py', 'basis-fe_routes.py', 'basis-prepare-memory.py', 'basis-read_actual_fe.py', 'fe_domains_bridge.py', 'prepare-inverse.json', 'prepared-fe_routes.py', 'source-lock.json', 'before.hepta', 'argument.hepta', 'fe-reader-inverse.json'},"complete closed independent FE bridge source set")
        FE_copies={}
        for name,want in FE_sources.items():
            need(Path(name).name==name and want["mode"]==0o644,"complete bridge filename and mode")
            raw=want["content"].encode();need(pin(raw)=={k:want[k] for k in ("bytes","sha256")},"whole bridge source bytes")
            path=ROOT/"tools/current_runtime/training_fma3395_int64_full35_fe_v1"/name
            row=write(path,raw,existing=True);inputs[str(path)]=row;FE_copies[name]=row
            if name.endswith(".py"):compile(raw,str(path),"exec",dont_inherit=True,optimize=0)
        report["complete_I64_FE_sources"]=FE_copies;save()
        TOOL_sources=payload["TOOLS_sources"]
        need(sorted(TOOL_sources)==['tools/current_runtime/generator131_full35_tools_v1/common.py', 'tools/current_runtime/training_fma3395_int64_full35_tools_v1/README.md', 'tools/current_runtime/training_fma3395_int64_full35_tools_v1/actual-observer-inputs.json', 'tools/current_runtime/training_fma3395_int64_full35_tools_v1/basis-generator_tool_source.py', 'tools/current_runtime/training_fma3395_int64_full35_tools_v1/basis-prepare_execution.py', 'tools/current_runtime/training_fma3395_int64_full35_tools_v1/check_source.py', 'tools/current_runtime/training_fma3395_int64_full35_tools_v1/generator-helper-inputs.json', 'tools/current_runtime/training_fma3395_int64_full35_tools_v1/generator-source-inverse.json', 'tools/current_runtime/training_fma3395_int64_full35_tools_v1/generator_tool_source.py', 'tools/current_runtime/training_fma3395_int64_full35_tools_v1/prepare-inverse.json', 'tools/current_runtime/training_fma3395_int64_full35_tools_v1/prepare_execution.py', 'tools/current_runtime/training_fma3395_int64_full35_tools_v1/process_births.py', 'tools/current_runtime/training_fma3395_int64_full35_tools_v1/process_population.py', 'tools/current_runtime/training_fma3395_int64_full35_tools_v1/source-lock.json'],"complete original tool source adaptation closure")
        tool_copies={}
        for relative,want in sorted(TOOL_sources.items()):
            rel=Path(relative);need(not rel.is_absolute() and ".." not in rel.parts and want["mode"]==0o644,"declared relative tool source and mode")
            raw=want["content"].encode();need(pin(raw)=={k:want[k] for k in ("bytes","sha256")},"entire original tool source bytes")
            path=ROOT/rel;row=write(path,raw,existing=True);inputs[str(path)]=row;tool_copies[relative]=row
            if relative.endswith(".py"):compile(raw,str(path),"exec",dont_inherit=True,optimize=0)
        report["complete_original_Generator_tool_sources"]=tool_copies;save()
        TAG_sources=payload["TAG_sources"]
        need(sorted(TAG_sources)==['tools/current_runtime/training_fma3395_int64_full35_tags_v1/README.md', 'tools/current_runtime/training_fma3395_int64_full35_tags_v1/basis-observer.py', 'tools/current_runtime/training_fma3395_int64_full35_tags_v1/basis-prepare_execution.py', 'tools/current_runtime/training_fma3395_int64_full35_tags_v1/check_source.py', 'tools/current_runtime/training_fma3395_int64_full35_tags_v1/complete-inputs.json', 'tools/current_runtime/training_fma3395_int64_full35_tags_v1/derive.py', 'tools/current_runtime/training_fma3395_int64_full35_tags_v1/observer-inverse.json', 'tools/current_runtime/training_fma3395_int64_full35_tags_v1/prepare-inverse.json', 'tools/current_runtime/training_fma3395_int64_full35_tags_v1/prepare_execution.py', 'tools/current_runtime/training_fma3395_int64_full35_tags_v1/prepared-observer.py', 'tools/current_runtime/training_fma3395_int64_full35_tags_v1/source-lock.json', 'tools/current_runtime/training_fma3395_int64_full35_tags_v1/source_tags.py'],"complete actual state-header source closure")
        tag_copies={}
        for relative,want in sorted(TAG_sources.items()):
            rel=Path(relative);need(not rel.is_absolute() and ".." not in rel.parts and want["mode"]==0o644,"declared relative tag helper and original mode")
            raw=want["content"].encode();need(pin(raw)=={k:want[k]for k in ("bytes","sha256")},"complete tag helper source")
            path=ROOT/rel;row=write(path,raw,existing=True);inputs[str(path)]=row;tag_copies[relative]=row
            if relative.endswith(".py"):compile(raw,str(path),"exec",dont_inherit=True,optimize=0)
        report["complete_actual_state_header_sources"]=tag_copies;save()
        cp=ROOT/PACKAGE/"check_source.py";report["source_check"]=module(cp,physical(cp)[0],"full35_fma_source_check").check();save()
        rp=ROOT/REPAIR_PACKAGE/"check_repaired_preparation_v2.py"
        report["repair_source_check"]=module(rp,physical(rp)[0],"full35_fma_repaired_source_check").check();save()
        ip=ROOT/CURRENT_PACKAGE/"check_source.py"
        report["current_consumer_source_check"]=module(ip,physical(ip)[0],"full35_I64_complete_source_check").check();save()
        sp=ROOT/"tests/current_runtime_process.py";raw,row=physical(sp);need(pin(raw)==SUPERVISOR_PIN,"unchanged whole original supervisor")
        inputs[str(sp)]=row;supervisor=module(sp,raw,"full35_fma_original_process")
        def stage(name,argv,seconds):
            d=OUT/name;d.mkdir();request=dict(argv=argv,cwd=str(ROOT),timeout_seconds=seconds)
            write(d/"request.json",enc(request));print(json.dumps(dict(stage=name,state="starting")),flush=True)
            receipt=supervisor.execute(argv,d,seconds,cwd=ROOT,mirror_stderr=False);write(d/"process.json",enc(receipt))
            report.setdefault("stages",{})[name]=dict(request=request,receipt=receipt);save()
            need(receipt.get("started") is True and receipt.get("exit_code")==0 and receipt.get("stdout_EOF") is True
                 and receipt.get("stderr_EOF") is True and receipt.get("stderr_bytes")==0
                 and not any(receipt.get(k) for k in ("timed_out","forced_cleanup","execution_error","cleanup_errors","running_descendants_after_cleanup")),
                 "original complete process and EOF predicates "+name)
            for ch in ("stdout","stderr"):
                stream,p=physical(d/("runner."+ch));need(pin(stream)==dict(bytes=receipt[ch+"_bytes"],sha256=receipt[ch+"_sha256"]),"complete original stage stream");inputs[str(d/("runner."+ch))]=p
            print(json.dumps(dict(stage=name,state="completed")),flush=True)
        for name in ("profile.py","prepare_execution.py"):stage("help-"+name[:-3],[sys.executable,"-I","-S","-B",str(ROOT/PACKAGE/name),"--help"],30)
        stage("help-repaired-prepare",[sys.executable,"-I","-S","-B",str(ROOT/REPAIR_PACKAGE/"prepare_execution_generator_wheel_fe_viewinfo_v1.py"),"--help"],30)
        for name in ("profile.py","prepare_execution.py","read_actual_fe.py"):
            stage("help-current-"+name[:-3],[sys.executable,"-I","-S","-B",str(ROOT/CURRENT_PACKAGE/name),"--help"],30)
        memory_package=ROOT/"tools/current_runtime/training_fma3395_int64_full35_memory_v1"
        stage("complete-input-retention-source",[sys.executable,"-I","-S","-B",str(memory_package/"check_source.py"),
              "--output",str(OUT/"memory-source-proof")],60)
        for name in ("profile.py","prepare_execution.py"):
            stage("help-memory-"+name[:-3],[sys.executable,"-I","-S","-B",str(memory_package/name),"--help"],30)
        FE_package=ROOT/"tools/current_runtime/training_fma3395_int64_full35_fe_v1"
        stage("complete-I64-FE-source",[sys.executable,"-I","-S","-B",str(FE_package/"check_source.py"),
              "--output",str(OUT/"I64-FE-source-proof")],60)
        for name in ("prepare_execution.py","read_actual_fe.py"):
            stage("help-I64-FE-"+name[:-3],[sys.executable,"-I","-S","-B",str(FE_package/name),"--help"],30)
        tool_package=ROOT/"tools/current_runtime/training_fma3395_int64_full35_tools_v1"
        stage("complete-original-Generator-tool-source",[sys.executable,"-I","-S","-B",str(tool_package/"check_source.py"),
              "--expected-source-lock-sha256",'a746600b168baa2dedb118483957f385c17e865c1d65c255634a4df8acb99969',"--output",str(OUT/"Generator-source-proof")],60)
        for name in ("prepare_execution.py","check_source.py"):
            stage("help-original-Generator-"+name[:-3],[sys.executable,"-I","-S","-B",str(tool_package/name),"--help"],30)
        tag_package=ROOT/"tools/current_runtime/training_fma3395_int64_full35_tags_v1"
        stage("complete-original-owner-tag-source",[sys.executable,"-I","-S","-B",str(tag_package/"check_source.py"),
              "--expected-source-lock-sha256","464d3e1909c05e981ca29dcec7082f747322f06c24b379dcd3c89a36ec368f08","--output",str(OUT/"Owner-tag-source-proof")],60)
        for name in ("prepare_execution.py","check_source.py"):
            stage("help-original-owner-tag-"+name[:-3],[sys.executable,"-I","-S","-B",str(tag_package/name),"--help"],30)
        cold_entry=ROOT/CURRENT_PACKAGE/"profile.py"
        cold_script='import runpy,sys\ndef audit(event,args):\n if event.startswith(("subprocess.","socket.")) or event in ("os.system","os.fork","os.posix_spawn","ctypes.dlopen"): raise ValueError("readonly cold admission forbids producer execution")\nsys.addaudithook(audit)\nsys.argv='+repr([str(cold_entry),*payload["profile_arguments"]])+'\nrunpy.run_path('+repr(str(cold_entry))+',run_name="__main__")\n'
        stage("complete-original-FMA-and-I64-cold",[sys.executable,"-I","-S","-B","-c",cold_script],1800)
        admission=OUT/"actual-profile/admission.json";raw,row=physical(admission);ap=pin(raw);a=json.loads(raw)
        need(a["status"]=="PASS_TWO_COLD_BUILD_AND_SOURCE_ADMISSION_ONLY"
             and a["profile"]["source_sha256"]=="0e4a67dba2cbf163ac71139f55416422391246b6e2251418c3321308bfdcd2ad"
             and a["profile"]["native_sha256"]=="cab1b88a6d058718d791e46c4b5ceabfc1f008b3323ffd091eeb5cb3322618f5","complete repaired cold admission")
        inputs[str(admission)]=row;report["actual_admission"]=row;save()
        stage("prepare-original206",[sys.executable,"-I","-S","-B",str(tag_package/"prepare_execution.py"),
              "--admission",str(admission),"--expected-admission-sha256",ap["sha256"],
              "--output",str(PREPARED),"--validation-source",str(VALIDATION)],1800)
        raw,row=physical(PREPARED/"preparation.json");p=json.loads(raw)
        need(p["status"]=="PREPARED_ALL206_SOURCE_INVERSES_ONLY"
             and (p["functions"],p["units"],p["whole_file_inverse_files"],p["fixed_validation_files"])==(3395,29,206,2829)
             and p["fixed_validation_bytes"]==708963896
             and p["source_sha256"]=="0e4a67dba2cbf163ac71139f55416422391246b6e2251418c3321308bfdcd2ad"
             and p["native_sha256"]=="cab1b88a6d058718d791e46c4b5ceabfc1f008b3323ffd091eeb5cb3322618f5"
             and p["actual_outer_command_routes_admitted"] is False,"all206 inverses and original validation; no outer-route credit")
        need(p["complete_independent_generator_tool_source_inverse"]["every_original_case_control_and_comparison_preserved"] is True,"full original tool observer proof remains mandatory")
        need(p["complete_actual_state_header_observer_inverse"]["derived_sha256"]=="e28b23cb1c1cfb6644b19b63ba5fef192cac19af7fa22063e115f0258f594da2","complete current observer tag inverse in original206 ledger")
        report.update(preparation=row,complete_original_Generator_tool_observer_inverse=p["complete_independent_generator_tool_source_inverse"]);save()
        stage("complete-original-FE97-and29-cold",[sys.executable,"-I","-S","-B",str(FE_package/"read_actual_fe.py"),
              "--prepared",str(PREPARED),"--output",str(OUT/"FE97-readback")],1800)
        fe_raw,fe_row=physical(OUT/"FE97-readback/summary.json");fe_summary=json.loads(fe_raw)
        need(fe_summary["status"]=="PASS_COMPLETE_ORIGINAL_FE_COLD_AND_CURRENT_SOURCE"
             and fe_summary["native_executed"] is False and fe_summary["Torch_executed"] is False
             and fe_summary["original35_qualified"] is False,"complete FE source and old cold reader, no numerical scope")
        inputs[str(OUT/"FE97-readback/summary.json")]=fe_row
        report.update(status="PASS_COMPLETE_I64_COLD_ORIGINAL206_AND_FE97_SOURCE_ONLY",complete_FE_summary=fe_row)
    except BaseException:
        failed=True;report.update(status="FAIL_COMPLETE_I64_SOURCE_ATTEMPT_RETAINED",error=traceback.format_exc());print(report["error"],file=sys.stderr,flush=True)
    finally:
        try:
            for path,row in inputs.items():need(physical(Path(path))[1]==row,"all original inputs unchanged")
            for rel,row in copies.items():need(physical(ROOT/rel)[1]==row,"all source copies unchanged")
            after=resources();need(after["memory_available_bytes"]>=1<<30 and after["disk_free_bytes"]>=1<<30,"unchanged final source reserves")
            report.update(inputs=inputs,all_complete_inputs_unchanged=True,resource_after=after)
        except BaseException:failed=True;report.update(status="FAIL_COMPLETE_I64_SOURCE_ATTEMPT_RETAINED",readback_error=traceback.format_exc())
        report["elapsed_seconds"]=time.monotonic()-started;save()
        print(json.dumps({k:report[k] for k in ("status","native_executed","Torch_executed","original33_executed","original35_qualified")},sort_keys=True),flush=True)
    return int(failed)
if __name__=="__main__":raise SystemExit(main())
