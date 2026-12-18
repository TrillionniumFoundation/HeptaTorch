#!/usr/bin/env python3
"""Rebind all original cold/source readers to repaired FMA; prepare all206 unchanged observers."""
import ast,hashlib,json,os,shutil,stat,sys,time,traceback,types,urllib.parse,urllib.request
from pathlib import Path
ROOT=Path("/tmp/HeptaTorch-joint3395-full35-complete-inputs-v1/repository")
VALIDATION=ROOT.parent/"validation-source"
OUT=Path("/tmp/HeptaTorch-fma3395-full35-viewinfo-preparation-v1")
PREPARED=Path("/tmp/HeptaTorch-fma3395-full35-viewinfo-prepared-v1")
REPAIR_PACKAGE="tools/current_runtime/training_f32_tanh_vjp_fma_full35_v2"
PACKAGE="tools/current_runtime/training_f32_tanh_vjp_fma_full35_v1"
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
    need(payload["schema"]=="heptatorch.actual3395fma.complete-full35-generator-wheel-FE-request.v1","fixed source request")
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
    need(not OUT.exists() and not PREPARED.exists(),"new FMA source and readback roots");OUT.mkdir();write(OUT/"request-input.json",payload_raw)
    report=dict(schema="heptatorch.actual3395fma.full35.cold-and-source-attempt.v1",status="RUNNING",resource_before=before,
                native_executed=False,Torch_executed=False,original33_executed=False,original35_qualified=False,actual_outer_command_routes_admitted=False)
    report["prior_unknown"]=dict(official_fence=prior_fence,historical_execution_outcome="unknown",business_effects_reverted=False,checked_paths=[str(p) for p in old_roots],both_output_roots_absent=True,current_same_user_matching_pids=matching,own_pid_excluded=os.getpid())
    report["prior_unknown_v3"]=dict(official_fence=prior_fence_v3,historical_execution_outcome="unknown",business_effects_reverted=False)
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
        cp=ROOT/PACKAGE/"check_source.py";report["source_check"]=module(cp,physical(cp)[0],"full35_fma_source_check").check();save()
        rp=ROOT/REPAIR_PACKAGE/"check_repaired_preparation_v2.py"
        report["repair_source_check"]=module(rp,physical(rp)[0],"full35_fma_repaired_source_check").check();save()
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
        cold_entry=ROOT/PACKAGE/"profile.py"
        cold_script='import runpy,sys\ndef audit(event,args):\n if event.startswith(("subprocess.","socket.")) or event in ("os.system","os.fork","os.posix_spawn","ctypes.dlopen"): raise ValueError("readonly cold admission forbids producer execution")\nsys.addaudithook(audit)\nsys.argv='+repr([str(cold_entry),*payload["profile_arguments"]])+'\nrunpy.run_path('+repr(str(cold_entry))+',run_name="__main__")\n'
        stage("complete-original-and-FMA-cold",[sys.executable,"-I","-S","-B","-c",cold_script],1800)
        admission=OUT/"actual-profile/admission.json";raw,row=physical(admission);ap=pin(raw);a=json.loads(raw)
        need(a["status"]=="PASS_TWO_COLD_BUILD_AND_SOURCE_ADMISSION_ONLY"
             and a["profile"]["source_sha256"]=="b5a45c8d53ca2ea04921664b6dd9fc2b1338662ea25311f143753ee909f02dc9"
             and a["profile"]["native_sha256"]=="c203122e7e0fe2e89b0035336a2f52c228d99f4a8c5a02eb1a6460d7994938f7","complete repaired cold admission")
        inputs[str(admission)]=row;report["actual_admission"]=row;save()
        stage("prepare-original206",[sys.executable,"-I","-S","-B",str(ROOT/REPAIR_PACKAGE/"prepare_execution_generator_wheel_fe_viewinfo_v1.py"),
              "--admission",str(admission),"--expected-admission-sha256",ap["sha256"],
              "--output",str(PREPARED),"--validation-source",str(VALIDATION)],1800)
        raw,row=physical(PREPARED/"preparation.json");p=json.loads(raw)
        need(p["status"]=="PREPARED_ALL206_SOURCE_INVERSES_ONLY"
             and (p["functions"],p["units"],p["whole_file_inverse_files"],p["fixed_validation_files"])==(3395,29,206,2829)
             and p["fixed_validation_bytes"]==708963896
             and p["source_sha256"]=="b5a45c8d53ca2ea04921664b6dd9fc2b1338662ea25311f143753ee909f02dc9"
             and p["native_sha256"]=="c203122e7e0fe2e89b0035336a2f52c228d99f4a8c5a02eb1a6460d7994938f7"
             and p["actual_outer_command_routes_admitted"] is False,"all206 inverses and original validation; no outer-route credit")
        report.update(preparation=row);save()
        stage("complete-original-FE97-and29-cold",[sys.executable,"-I","-S","-B",str(ROOT/REPAIR_PACKAGE/"read_actual_fe.py"),
              "--prepared",str(PREPARED),"--output",str(OUT/"FE97-readback")],1800)
        fe_raw,fe_row=physical(OUT/"FE97-readback/summary.json");fe_summary=json.loads(fe_raw)
        need(fe_summary["status"]=="PASS_COMPLETE_ORIGINAL_FE_COLD_AND_CURRENT_SOURCE"
             and fe_summary["native_executed"] is False and fe_summary["Torch_executed"] is False
             and fe_summary["original35_qualified"] is False,"complete FE source and old cold reader, no numerical scope")
        inputs[str(OUT/"FE97-readback/summary.json")]=fe_row
        report.update(status="PASS_COMPLETE_FMA_COLD_ORIGINAL206_AND_FE97_SOURCE_ONLY",complete_FE_summary=fe_row)
    except BaseException:
        failed=True;report.update(status="FAIL_COMPLETE_FMA_SOURCE_ATTEMPT_RETAINED",error=traceback.format_exc());print(report["error"],file=sys.stderr,flush=True)
    finally:
        try:
            for path,row in inputs.items():need(physical(Path(path))[1]==row,"all original inputs unchanged")
            for rel,row in copies.items():need(physical(ROOT/rel)[1]==row,"all source copies unchanged")
            after=resources();need(after["memory_available_bytes"]>=1<<30 and after["disk_free_bytes"]>=1<<30,"unchanged final source reserves")
            report.update(inputs=inputs,all_complete_inputs_unchanged=True,resource_after=after)
        except BaseException:failed=True;report.update(status="FAIL_COMPLETE_FMA_SOURCE_ATTEMPT_RETAINED",readback_error=traceback.format_exc())
        report["elapsed_seconds"]=time.monotonic()-started;save()
        print(json.dumps({k:report[k] for k in ("status","native_executed","Torch_executed","original33_executed","original35_qualified")},sort_keys=True),flush=True)
    return int(failed)
if __name__=="__main__":raise SystemExit(main())
