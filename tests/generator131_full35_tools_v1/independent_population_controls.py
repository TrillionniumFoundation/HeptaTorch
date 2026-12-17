#!/usr/bin/env python3
"""Actual source-inverse and native-birth controls, without numerical qualification."""
import ast
import copy
import hashlib
import json
from pathlib import Path
import stat
import subprocess
import sys
import traceback
import types

ROOT=Path("/tmp/heptatorch-generator-independent-population-c10d-v1")
INDEX=Path(str(ROOT)+"-inputs.json")
INDEX_SHA="4adc0cd8612031d98702a4e250d5dc4657a18e2192d0c4836d978f181e836770"
BASIS=Path("/tmp/heptatorch-new-tools-original59-c10d-v1")
IMAGE=Path("/data/heptatorch-view2831-c10d/cold-desktop-v1/native/heptatorch")
IMAGE_SHA="adc02834aa60a5402fa23c2fdea73389b5b1b0b1bab04bc398a0ed97567bcf15"

def need(value,message):
    if not value: raise ValueError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def encoded(value):return (json.dumps(value,sort_keys=True,indent=2)+"\n").encode()
def save(path,raw):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("xb") as stream:stream.write(raw)
def load(path,raw,name):
    m=types.ModuleType(name);m.__file__=str(path)
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"original isolated flags")
    ROOT.mkdir(parents=True,exist_ok=False)
    result=dict(schema="heptatorch.generator131.independent-population-controls.v1",status="FAIL",
        positive=[],refusals=[],native_numerical_cases_executed=0,full131_executed=False,full35_qualified=False)
    seen={}
    def bind(path,expected=None):
        path=Path(path).resolve(strict=True);before=path.stat();raw=path.read_bytes();after=path.stat()
        need((before.st_dev,before.st_ino,before.st_size,before.st_mtime_ns,before.st_ctime_ns)==
             (after.st_dev,after.st_ino,after.st_size,after.st_mtime_ns,after.st_ctime_ns),"stable complete original input")
        row=dict(bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(after.st_mode))
        need(expected is None or row["sha256"]==expected,"whole fixed source input")
        need(seen.setdefault(str(path),row)==row,"unchanged original input")
        return raw
    def refused(label,call):
        try:call()
        except Exception as e:result["refusals"].append(dict(label=label,error=type(e).__name__,message=str(e)));return
        raise AssertionError("control unexpectedly passed: "+label)
    try:
        index=json.loads(bind(INDEX,INDEX_SHA));save(ROOT/"inputs.json",bind(INDEX,INDEX_SHA))
        need(sha(index["basis_source"].encode())=="7057ffcbe054d60c118298aa79a73171fc82e3dae9f84bd17e00aae4a10f2093",
             "complete unchanged predecessor helper")
        for name,text in index["files"].items():
            raw=text.encode();compile(raw,name,"exec",dont_inherit=True,optimize=0)
            save(ROOT/"helpers"/name,raw)
        old=load(ROOT/"basis-source.py",index["basis_source"].encode(),"old_tool_helper")
        new=load(ROOT/"helpers/source.py",bind(ROOT/"helpers/source.py"),"new_process_source")
        P=load(ROOT/"helpers/process_population.py",bind(ROOT/"helpers/process_population.py"),"population")
        B=load(ROOT/"helpers/process_births.py",bind(ROOT/"helpers/process_births.py",P.BIRTH_SHA),"births")
        original_raw=bind(BASIS/"report.json","e79cf2e00338c0036165eea56e2f4e4c3ff63da5943b5f9fdcf5c42e2b43a098")
        original=json.loads(original_raw)
        need(original["status"]=="PASS_COMPLETE_ORIGINAL59_SUBSET_ONLY","actual original59 producer, no transferred gate")
        package=BASIS/"package"
        mf_raw=bind(package/"package-manifest.json",original["inputs"][str(package/"package-manifest.json")]["sha256"])
        manifest=json.loads(mf_raw)
        files={name:bind(package/name,pin["sha256"]) for name,pin in manifest["files"].items()}
        modes={name:stat.S_IMODE((package/name).stat().st_mode) for name in files}
        plain,plain_modes,plain_manifest=old.restore_portable(files,modes,manifest)
        derived,derived_modes,derived_manifest=new.portable(plain,plain_modes,plain_manifest,bind)
        need(new.restore_portable(derived,derived_modes,derived_manifest)==(plain,plain_modes,plain_manifest),
             "whole two-layer inverses")
        result["positive"].append("complete original125 through tool and process overlays and exact inverse")
        need(new.definitions(derived["run.py"])==new.definitions(plain["run.py"]),"all original functions identical")
        result["positive"].append("all original runner functions and comparisons unchanged")
        for name,raw in derived.items():
            save(ROOT/"generated"/name,raw);(ROOT/"generated"/name).chmod(derived_modes[name])
        save(ROOT/"generated/package-manifest.json",encoded(derived_manifest))
        result["source_counts"]=dict(original=len(plain),final=len(derived))
        for name in ["run.py","process_births.py","process_population.py",new.PROCESS_PROOF,
                     new.PROCESS_BASIS+"run.py",new.PROCESS_BASIS+"package-manifest.json",
                     "admission.py","processes.py","test_entry.py",new.PROOF]:
            changed=dict(derived);changed[name]+=b"\n"
            refused("mutated complete "+name,lambda changed=changed:new.restore_portable(changed,derived_modes,derived_manifest))
        changed=copy.deepcopy(derived_modes);changed["process_population.py"]=0o755
        refused("changed helper mode",lambda:new.restore_portable(derived,changed,derived_manifest))
        changed=copy.deepcopy(derived_manifest);changed["files"].pop("process_births.py")
        refused("missing actual source manifest member",lambda:new.restore_portable(derived,derived_modes,changed))
        for name in new.PROCESS_HELPERS:
            def wrong(path,expected,name=name):
                raw=bind(path,expected)
                return raw+b"\n" if Path(path).name==name else raw
            refused("unbound helper "+name,lambda wrong=wrong:new.portable(plain,plain_modes,plain_manifest,wrong))
        image=bind(IMAGE,IMAGE_SHA)
        capture=P.Capture(ROOT/"actual-empty-input-birth",B,{IMAGE_SHA})
        need(capture.run is subprocess.run,"independent C++ reference subprocess.run unchanged")
        process=capture.Popen([str(IMAGE)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env={"PATH":""})
        stdout,stderr=process.communicate(input=b"",timeout=30)
        save(ROOT/"actual-empty-input-birth/stdout.bin",stdout);save(ROOT/"actual-empty-input-birth/stderr.bin",stderr)
        need(process.returncode==0 and stdout==stderr==b"","actual original HIA empty-input normal exit")
        births=capture.finish(True)
        need(len(births)==1 and births[0]["pid"]==process.pid and births[0]["start_ticks"]>0
             and births[0]["actual_proc_exe"]==P.identity(image),"actual independent live executable and start ticks")
        result["positive"].append("one actual native HIA process with independent live birth and normal EOF")
        refused("late incomplete success population",lambda:P.Capture(ROOT/"no-launch",B,{IMAGE_SHA}).finish(True))
        bad=ROOT/"not-executable-image";save(bad,image);bad.chmod(0o644)
        failed=P.Capture(ROOT/"actual-failed-start",B,{IMAGE_SHA})
        refused("actual non-executable Popen failure",lambda:failed.Popen([str(bad)],stdin=subprocess.PIPE,
                  stdout=subprocess.PIPE,stderr=subprocess.PIPE,env={"PATH":""}))
        rows=failed.finish(False)
        need(len(rows)==len(failed.attempts)==1 and rows[0]["started"] is False
             and rows[0]["exit_code"] is None and failed.attempts[0]["error"]
             and failed.attempts[0]["birth_index"]==0,"failed original attempt retained without invented PID")
        result["positive"].append("failed actual native start retained without success, PID or exit invention")
        refused("failed start cannot pass",lambda:failed.finish(True))
        denied=P.Capture(ROOT/"unadmitted-attempt",B,set())
        refused("unadmitted full image",lambda:denied.Popen([str(IMAGE)],stdin=subprocess.PIPE,
                  stdout=subprocess.PIPE,stderr=subprocess.PIPE,env={"PATH":""}))
        need(denied.finish(False)==[] and len(denied.attempts)==1 and denied.attempts[0]["birth_index"] is None,
             "pre-launch refusal preserved")
        result["positive"].append("pre-launch identity refusal retains original attempt")
        refused("unadmitted attempt cannot pass",lambda:denied.finish(True))
        for path,row in list(seen.items()):bind(path,row["sha256"])
        result.update(status="PASS_SOURCE_INVERSES_AND_ACTUAL_BIRTH_CONTROLS_ONLY",
            inputs=seen,all_original_inputs_unchanged=True,actual_native_processes_started=1,
            actual_failed_start_attempts=1,actual_identity_refusal_attempts=1,
            original_case_function_definitions_unchanged=True,
            numerical_qualification_transferred=False)
    except BaseException:result["error"]=traceback.format_exc()
    save(ROOT/"report.json",encoded(result))
    print(json.dumps(dict(status=result["status"],positive=len(result["positive"]),refusals=len(result["refusals"]),
                         error=result.get("error")),sort_keys=True))
    return 0 if result["status"].startswith("PASS_") else 1
if __name__=="__main__":raise SystemExit(main())
