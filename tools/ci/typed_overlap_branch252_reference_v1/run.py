#!/usr/bin/env python3
"""One independent hosted source check and original fixed-Torch branch252 reference."""
import argparse,ast,gzip,hashlib,importlib.util,json,os,shutil,signal,stat,subprocess,sys,time,traceback
from pathlib import Path

TEST="tests/typed_overlap_branch252_reference_v1"
CI="tools/ci/typed_overlap_branch252_reference_v1"
FIXED="tools/ci/fixed_python312_reference_v1/environment.py"
PACK="tools/ci/package_evidence_v1.py"
SOURCE=Path("/tmp/heptatorch-typed-overlap-branch252-source-c10d-v1")
ENVROOT=Path("/tmp/heptatorch-fixed-python312-install-c10d-v1")
REFERENCE=Path("/tmp/heptatorch-typed-overlap-branch252-reference-c10d-v1")
PYTHON=ENVROOT/"prefix/bin/python3.12"
PYTHON_ID=dict(bytes=8020928,sha256="e50d468e8b0adfb05733f5b87b3cff34829c4a8c1aea50c865aa8bdfe4bb150f")
WHEEL_ID=dict(bytes=209530490,sha256="0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3")
EXPECTED_PATHS={
 CI+"/run.py",CI+"/resource_launcher.py",FIXED,PACK,
 "tools/ci/typed_leaf_hole2894_v1/environment.py",
 "tools/strict_private_reference_v1/dependencies.py",
 "compatibility/pytorch-oracle-lock.json","compatibility/pytorch-reference-requirements.txt",
 "artifacts/current_runtime/typed_leaf_hole2894_v1/python3.12.xz",
 "artifacts/current_runtime/typed_leaf_hole2894_v1/PYTHON-LICENSE.txt",
 TEST+"/producer.py",TEST+"/basis/dual168.py",TEST+"/source-edits.json",
 TEST+"/complete-population.json",TEST+"/check-source.py",TEST+"/read-report.py",
 TEST+"/reference_reader.py",TEST+"/plans/source-check-request.json",TEST+"/plans/reference-request.json"}
ENV=dict(PYTHONDONTWRITEBYTECODE="1",ATEN_CPU_CAPABILITY="avx2",OMP_NUM_THREADS="1",
         MKL_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",LD_LIBRARY_PATH="")
def need(value,message):
    if not value:raise AssertionError(message)
def pin(path):
    p=Path(path);a=p.lstat()
    need(stat.S_ISREG(a.st_mode) and a.st_nlink==1,"one regular source or observation "+str(p))
    with p.open("rb") as f:s=hashlib.file_digest(f,"sha256").hexdigest()
    b=p.lstat();fields=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")
    need(all(getattr(a,k)==getattr(b,k) for k in fields),"complete stable read "+str(p))
    return dict(bytes=a.st_size,sha256=s)
def save(path,value):
    p=Path(path);p.parent.mkdir(parents=True,exist_ok=True)
    raw=(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
    with p.open("xb") as f:f.write(raw)
    need(p.read_bytes()==raw,"complete original record")
def load_json(path):return json.loads(Path(path).read_bytes())
def copy_exact(src,dst):
    a=pin(src);dst.parent.mkdir(parents=True,exist_ok=True)
    with Path(src).open("rb") as f,dst.open("xb") as g:shutil.copyfileobj(f,g,1<<20)
    dst.chmod(stat.S_IMODE(Path(src).stat().st_mode))
    need(pin(src)==pin(dst)==a,"whole independent copied input")
    need((Path(src).stat().st_dev,Path(src).stat().st_ino)!=(dst.stat().st_dev,dst.stat().st_ino),
         "independent copied file")
def source_plan(repository,lock_path,expected,out):
    need(pin(lock_path)["sha256"]==expected,"entire externally fixed input lock")
    lock=load_json(lock_path)
    need(lock["schema"]=="heptatorch.branch252.hosted-reference-inputs.v1"
         and set(lock["files"])==EXPECTED_PATHS and len(EXPECTED_PATHS)==19,"all19 complete source inputs")
    before={}
    for name,wanted in sorted(lock["files"].items()):
        p=repository/name
        need(p.resolve(strict=True)==p,"canonical source path")
        before[name]=pin(p);need(before[name]==wanted,"whole fixed source "+name)
        if name.endswith(".py"):compile(p.read_bytes(),name,"exec",dont_inherit=True,optimize=0)
    need(before[TEST+"/producer.py"]==dict(bytes=22830,sha256="b282a6ba150615ad36a68e5eee8c71901343686b75cc0dbae4c8783a264060f1")
         and before[TEST+"/reference_reader.py"]==dict(bytes=21147,sha256="985c0a94299587b298eebff93201e29beaf754370639c84947da4055f1ceb65c")
         and before[FIXED]==dict(bytes=17239,sha256="d5b098d855935973c33927d2af1dbbb2f4beddc744554dd03c52b97ab62f0584"),
         "original producer, pure reader and complete fixed-Python wrapper")
    source=load_json(repository/TEST/"plans/source-check-request.json")["request"]
    reference=load_json(repository/TEST/"plans/reference-request.json")["request"]
    need(source["idempotency_key"]=="native-frontier-branch252-python-source-only-check-c10d-v1"
         and source["executable"]=="/usr/bin/python3" and source["timeout_seconds"]==120
         and source["memory_max_bytes"]==536870912,"unchanged original source request")
    need(reference["idempotency_key"]=="native-frontier-branch252-fixed-torch-reference-c10d-v1"
         and reference["executable"]==str(PYTHON) and reference["args"]==["-I","-B",str(SOURCE/"producer.py")]
         and reference["timeout_seconds"]==600 and reference["memory_max_bytes"]==2147483648,
         "unchanged original reference executable, path and budget")
    need(all(r["cpu_quota_percent"]==100 and r["nice"]==10 for r in (source,reference)),
         "unchanged one-CPU/nice limits")
    need(source["args"]==["-I","-S","-B",str(SOURCE/"check-source.py"),
         "--basis",str(SOURCE/"basis-dual168.py"),"--producer",str(SOURCE/"producer.py"),
         "--edits",str(SOURCE/"source-edits.json"),"--expected-population",str(SOURCE/"complete-population.json"),
         "--output",str(SOURCE/"source-check-v1")],"complete source-check argv")
    report=dict(schema="heptatorch.branch252.hosted-source-plan.v1",status="PASS_COMPLETE_HOSTED_REFERENCE_SOURCE_PLAN_ONLY",
        inputs=before,source_request=source,reference_request=reference,source_files=19,
        original_desktop_sourcegate_job="1a2880903a7-774e-48fc",original_desktop_sourcegate_outcome="UNKNOWN",
        original_desktop_fence_outcome="UNKNOWN",original_desktop_reference_not_launched=True,
        fixed_reference_source_unchanged=True,Torch_executed=False,HIA_executed=False,native_executed=False,
        original20GiB_gate_executed=False,numerical_qualification_granted=False)
    save(out/"source-plan.json",report)
    return before,source,reference
def stage(repository,out,name,argv,seconds,memory,environment):
    directory=out/"processes"/name;directory.mkdir(parents=True,exist_ok=False)
    run_id=os.environ.get("GITHUB_RUN_ID");attempt=os.environ.get("GITHUB_RUN_ATTEMPT")
    need(run_id and run_id.isdigit() and attempt and attempt.isdigit(),"actual unique hosted execution identity")
    unit="hepta-branch252-"+run_id+"-"+attempt+"-"+name+".service"
    script=next(x for x in argv[1:] if x.endswith(".py"))
    cpu=min(os.sched_getaffinity(0))
    request=dict(schema="heptatorch.branch252.hosted-resource-request.v1",stage=name,unit=unit,
        uid=os.getuid(),gid=os.getgid(),cpu=cpu,argv=argv,script=script,
        input_pins={argv[0]:pin(Path(argv[0]).resolve(strict=True)),script:pin(script)},
        limits=dict(timeout_seconds=seconds,memory_max_bytes=memory,cpu_quota_percent=100,nice=10),
        environment_overrides=environment,admission=str(directory/"resource-admission.json"),
        native_HIA_executed=False)
    request_path=directory/"request.json";save(request_path,request)
    launcher=repository/CI/"resource_launcher.py"
    command=["/usr/bin/sudo","-n","/usr/bin/systemd-run","--quiet","--wait","--pipe","--service-type=exec",
        "--unit="+unit,"--uid="+str(os.getuid()),"--gid="+str(os.getgid()),
        "--working-directory="+str(repository),
        "--property=CPUQuota=100%","--property=MemoryMax="+str(memory),
        "--property=Nice=10","--property=CPUAffinity="+str(cpu),
        "--property=RuntimeMaxSec="+str(seconds)+"s","--property=TimeoutStopSec=20s",
        "--property=KillMode=control-group"]
    command.extend("--setenv="+k+"="+v for k,v in sorted(environment.items()))
    command.extend(["/usr/bin/python3.12","-I","-S","-B",str(launcher),str(request_path),pin(request_path)["sha256"]])
    save(directory/"systemd-invocation.json",dict(argv=command,outer_timeout_seconds=seconds+30,
        numerical_timeout_seconds=seconds,cleanup_allowance_seconds=30,
        launcher=pin(launcher),github_run_id=run_id,github_run_attempt=attempt))
    start=time.monotonic();p=None;stdout=b"";stderr=b""
    timed_out=False;cleanup=[];both_eof=False;capture_error=None
    try:
        p=subprocess.Popen(command,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,start_new_session=True)
        try:
            stdout,stderr=p.communicate(timeout=seconds+30);both_eof=True
        except subprocess.TimeoutExpired as initial:
            timed_out=True;stdout=initial.output or b"";stderr=initial.stderr or b""
            for action in (["kill","--kill-whom=all","--signal=SIGKILL"],["stop"]):
                try:
                    q=subprocess.run(["/usr/bin/sudo","-n","/usr/bin/systemctl",*action,unit],
                        stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=25,check=False)
                    cleanup.append(dict(action=action,exit_code=q.returncode,
                        stdout=q.stdout.decode(errors="replace"),stderr=q.stderr.decode(errors="replace")))
                except BaseException:
                    cleanup.append(dict(action=action,error=traceback.format_exc()))
            if p.poll() is None:os.killpg(p.pid,signal.SIGKILL)
            try:
                stdout,stderr=p.communicate(timeout=20);both_eof=True
            except subprocess.TimeoutExpired as final:
                stdout=final.output or stdout;stderr=final.stderr or stderr
                capture_error=traceback.format_exc()
    except BaseException:
        capture_error=traceback.format_exc()
    (directory/"stdout").write_bytes(stdout);(directory/"stderr").write_bytes(stderr)
    terminal=dict(argv=command,pid=p.pid if p else None,exit_code=p.returncode if p else None,timed_out=timed_out,
        stdout_EOF=both_eof,stderr_EOF=both_eof,stdout=pin(directory/"stdout"),stderr=pin(directory/"stderr"),
        elapsed_seconds=time.monotonic()-start,owned_unit_cleanup=cleanup,capture_error=capture_error,
        enforced_runtime_seconds=seconds,limits=request["limits"])
    save(directory/"terminal.json",terminal)
    need(p is not None and p.returncode==0 and not timed_out and not stderr and both_eof
         and capture_error is None,"complete clean stage terminal "+name)
    resource=load_json(directory/"resource-admission.json")
    need(resource["argv"]==argv and resource["limits"]==request["limits"]
         and resource["unit"]==unit and resource["same_pid_exec_follows"] is True,
         "actual entire cgroup admission and same-PID execution")
    return terminal
def snapshot_existing(repository,out):
    spec=importlib.util.spec_from_file_location("branch252_exact_package",repository/PACK)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    records={}
    for name,root in (("original-source-root",SOURCE),("original-fixed-reference-environment",ENVROOT),
                      ("original-reference252-output",REFERENCE)):
        if not root.exists():continue
        before=module.inventory(root,[])
        destination=out/name
        need(not destination.exists(),"new complete preservation snapshot")
        shutil.copytree(root,destination,symlinks=True,copy_function=shutil.copy2)
        need(module.inventory(root,[])==before and module.inventory(destination,[])==before,
             "every source snapshot path, byte, mode and link unchanged")
        records[name]=dict(original_root=str(root),entries=len(before),
            files=sum(r["type"]=="file" for r in before.values()),complete_manifest=before,
            all_original_paths_bytes_modes_links_retained=True)
    save(out/"complete-original-snapshots.json",records)
    return {k:{a:b for a,b in v.items() if a!="complete_manifest"} for k,v in records.items()}
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"-I -S -B")
    p=argparse.ArgumentParser(allow_abbrev=False)
    for name in ("repository","input-lock","output"):p.add_argument("--"+name,type=Path,required=True)
    p.add_argument("--input-lock-sha256",required=True);p.add_argument("--plan",action="store_true")
    a=p.parse_args();repo=a.repository.resolve(strict=True);out=a.output.absolute()
    need(out.resolve()==out and not out.exists() and not out.is_relative_to(repo),"independent fresh evidence root")
    out.mkdir(parents=True,exist_ok=False)
    result=dict(schema="heptatorch.branch252.hosted-reference.v1",status="FAIL",cases=0,backward_calls=0,
        HIA_executed=False,native_executed=False,candidate2962_qualified=False,
        full_pytorch_rewrite_complete=False,original_desktop_job_qualification_changed=False,
        original_desktop_sourcegate="UNKNOWN",original_desktop_reference_request_submitted=False,
        full_private17467_environment_qualified=False,processes=[],Torch_reference_started=False)
    before={};copied=out/"repository";error=None
    try:
        before,source_req,reference_req=source_plan(repo,a.input_lock,a.input_lock_sha256,out)
        for name in sorted(before):copy_exact(repo/name,copied/name)
        copy_exact(a.input_lock,out/"input-lock.json")
        if a.plan:
            result.update(status="PASS_HOSTED252_SOURCE_PLAN_ONLY",complete_fixed_inputs=19)
        else:
            need(sys.platform=="linux" and sys.version_info[:2]==(3,12),"original Linux/Python controller")
            need(all(not p.exists() for p in (SOURCE,ENVROOT,REFERENCE)),"all actual output roots are new on this host")
            need(shutil.disk_usage(Path("/tmp")).free>=20*(1<<30),"original20GiB pre-execution floor")
            SOURCE.mkdir()
            for source,target in (("producer.py","producer.py"),("basis/dual168.py","basis-dual168.py"),
                ("source-edits.json","source-edits.json"),("complete-population.json","complete-population.json"),
                ("check-source.py","check-source.py")):
                copy_exact(copied/TEST/source,SOURCE/target)
            result["processes"].append(stage(copied,out,"source-check",
                [source_req["executable"],*source_req["args"]],120,536870912,source_req["env"]))
            source_report=load_json(SOURCE/"source-check-v1/report.json")
            need(source_report["status"]=="PASS_BRANCH252_COMPLETE_PYTHON_AST_SOURCE_INVERSE_AND_INTEGER_POPULATION_ONLY"
                 and source_report["cases"]==252 and source_report["planned_backwards"]==756
                 and source_report["original_inputs_unchanged"] is True,"entire original source acceptance")
            ENVROOT.mkdir()
            result["processes"].append(stage(copied,out,"fixed-environment",
                ["/usr/bin/python3.12","-I","-S","-B",str(copied/FIXED),"--repository",str(copied),
                 "--prefix",str(ENVROOT/"prefix"),"--output",str(ENVROOT/"environment")],
                7500,2147483648,ENV))
            environment=load_json(ENVROOT/"environment/report.json")
            bootstrap=load_json(ENVROOT/"environment-bootstrap-admission/report.json")
            need(environment["status"]=="PASS_FRESH_FIXED_REFERENCE_ENVIRONMENT_AND_ACTUAL_IMPORT"
                 and bootstrap["status"]=="PASS_FRESH_FIXED_REFERENCE_FROM_SYSTEM_BASE_AND_INHERITED_IMPORT",
                 "both whole original fresh reference acceptance reports")
            need(environment["python_identity"]==PYTHON_ID and environment["wheel_identity"]==WHEEL_ID
                 and pin(PYTHON)==PYTHON_ID and pin(Path(environment["wheel"]))==WHEEL_ID,
                 "actual whole fixed interpreter and official wheel")
            need(shutil.disk_usage(Path("/tmp")).free>=20*(1<<30),"original20GiB immediately before actual reference")
            need(not REFERENCE.exists(),"the original reference population has not already run on this host")
            result["reference_attempt_submitted"]=True
            result["Torch_reference_started"]=None
            result["processes"].append(stage(copied,out,"reference252",
                [reference_req["executable"],*reference_req["args"]],600,2147483648,reference_req["env"]))
            report_path=REFERENCE/"report.json";identity=pin(report_path);reference=load_json(report_path)
            need(reference["status"]=="PASS_FIXED_TORCH_TYPED_OVERLAP_BRANCH252_OBSERVATIONS_ONLY"
                 and reference["cases_count"]==252 and reference["backward_calls"]==756
                 and reference["candidate2962_qualified"] is False,"entire original252 reference completed")
            result["processes"].append(stage(copied,out,"readback252",
                ["/usr/bin/python3.12","-I","-S","-B",str(copied/TEST/"read-report.py"),
                 "--report",str(report_path),"--producer",str(SOURCE/"producer.py"),
                 "--population",str(SOURCE/"complete-population.json"),"--output",str(out/"complete-reader"),
                 "--expected-report-bytes",str(identity["bytes"]),"--expected-report-sha256",identity["sha256"]],
                600,2147483648,dict(PYTHONDONTWRITEBYTECODE="1")))
            reader=load_json(out/"complete-reader/report.json")
            need(reader["status"]=="PASS_ALL252_COMPLETE_REFERENCE_OBSERVATIONS_AND_IDENTITIES_READBACK_ONLY"
                 and reader["cases"]==252 and reader["backward_observations"]==756
                 and reader["all_None_states_and_identity_matrices_preserved"] is True,
                 "all original252 rows, None states and complete identities read back")
            need(pin(report_path)==identity,"whole actual reference unchanged after reader")
            result.update(status="PASS_FIXED_TORCH_BRANCH252_HOSTED_REFERENCE_AND_COMPLETE_READBACK",
                cases=252,backward_calls=756,Torch_reference_started=True,reference_report=identity,reference_status=reference["status"],
                complete_reader=pin(out/"complete-reader/report.json"),original_source_gate=pin(SOURCE/"source-check-v1/report.json"),
                fixed_interpreter=PYTHON_ID,official_wheel=WHEEL_ID)
    except BaseException:
        error=traceback.format_exc();result["error"]=error
    finally:
        try:
            if before:need({name:pin(repo/name) for name in before}==before,"all original checked-out source bytes unchanged")
            if before and copied.exists():need({name:pin(copied/name) for name in before}==before,"all complete copied fixed source bytes unchanged")
            if copied.exists() and not a.plan:
                result["complete_original_snapshots"]=snapshot_existing(copied,out)
        except BaseException:
            result["preservation_error"]=traceback.format_exc()
            result["status"]="FAIL_HOSTED252_ORIGINAL_PRESERVATION"
            error=error or result["preservation_error"]
        if error and result["status"].startswith("PASS"):result["status"]="FAIL_HOSTED252_RETAINED"
        result["github_run_id"]=os.environ.get("GITHUB_RUN_ID")
        result["github_run_attempt"]=os.environ.get("GITHUB_RUN_ATTEMPT")
        save(out/"qualification.json",result)
        print(json.dumps({k:result.get(k) for k in ("status","cases","backward_calls","error","preservation_error")},sort_keys=True),flush=True)
    return 0 if result["status"].startswith("PASS") and not error else 1
if __name__=="__main__":raise SystemExit(main())
