#!/usr/bin/env python3
"""Run the frozen boundary40 fixture with isolated admission and Torch processes."""
import argparse
import ast
import gzip
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import resource
import signal
import subprocess
import sys
import threading
import time
import traceback

SOURCE = "6a1c5ef34ed6717265e69d6f7826238bbfa2a7bf7fe78328dd9e20497360dfe4"
NATIVE = "7731d30f06ad9986c12d6a95235b7e78e4e668f6c795ebdff537dfa11013fb3c"
FIXTURE = "7bfe31b6dbfabf4bbcbec5f346c09fbc0a18b61c4fe16313103b3a171ec53fe4"
NATIVE_BODY = "ae0da65fb08515657ad600cd354d8d5fba9891e6dffb99f644f10e0e2be96b51"
REFERENCE_ENV = {"ATEN_CPU_CAPABILITY":"avx2","OMP_NUM_THREADS":"1","MKL_NUM_THREADS":"1"}

def need(ok, message):
    if not ok:
        raise AssertionError(message)

def pin(raw):
    return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}

def file_pin(path):
    before=path.stat()
    with path.open("rb") as stream:
        sha=hashlib.file_digest(stream,"sha256").hexdigest()
    after=path.stat()
    need((before.st_dev,before.st_ino,before.st_size,before.st_mtime_ns,before.st_mode)==
         (after.st_dev,after.st_ino,after.st_size,after.st_mtime_ns,after.st_mode),
         "complete file stable during hash: "+str(path))
    return {"bytes":before.st_size,"sha256":sha}

def save(path, data):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(data,indent=2,sort_keys=True,allow_nan=False)+"\n")

def load(path,name):
    raw=path.read_bytes()
    spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    need(path.read_bytes()==raw,"whole imported source unchanged")
    return module

def census(root):
    return {str(p.relative_to(root)):dict(file_pin(p),mode=p.stat().st_mode&0o7777)
            for p in sorted(root.rglob("*")) if p.is_file()}

def input_census(a):
    result={}
    for directory in (a.root/"source",a.root/"reader-repository"):
        for name,row in census(directory).items():
            result[str(directory/name)]=row
    for path in (Path(__file__).resolve(),a.parent,a.composer,
                 a.composer.with_name("basis-source-checker.py"),a.composer.with_name("kernels.hepta")):
        result[str(path)]=dict(file_pin(path),mode=path.stat().st_mode&0o7777)
    return result

def whole_fixture_inverse(a):
    directory=a.root/"source"
    raw=(directory/"zero_axis40.py").read_bytes()
    need(pin(raw)["sha256"]==FIXTURE,"exact frozen independent-shard fixture")
    text=raw.decode()
    first=json.loads((directory/"source-inverse.json").read_bytes())
    need(first["candidate"]==pin(raw),"entire current source identity")
    for edit in reversed(first["reversible_edits"]):
        need(text.count(edit["new"])==1,"unique exact reference-selection inverse")
        text=text.replace(edit["new"],edit["old"],1)
    basis=(directory/"basis-zero-axis40-streamed-v2.py").read_bytes()
    need(text.encode()==basis and first["basis"]==pin(basis),"whole v2 reference source inverse")
    transitions=[
      ("parent-streamed-reference-source-inverse.json","basis-zero-axis40-v1.py"),
      ("parent-boundary40-source-inverse.json","basis-zero-axis120-v1.py"),
      ("parent-zero-axis120-source-inverse.json","basis-inline-view216-v4.py")]
    inverses=[]
    for proof_name,basis_name in transitions:
        proof=json.loads((directory/proof_name).read_bytes())
        need(proof["derived"]==pin(text.encode()),"entire derived source identity")
        for edit in reversed(proof["edits"]):
            need(text.count(edit["after"])==edit["count"],"complete exact previous-source inverse")
            text=text.replace(edit["after"],edit["before"])
        previous=(directory/basis_name).read_bytes()
        need(text.encode()==previous and proof["original"]==pin(previous),"whole prior source bytes recovered")
        inverses.append(dict(proof=proof_name,original=pin(previous)))
    def native_body(source):
        s=source.decode()
        node=next(x for x in ast.parse(s).body if isinstance(x,ast.FunctionDef) and x.name=="native")
        return "".join(s.splitlines(keepends=True)[node.lineno-1:node.end_lineno]).encode()
    body=native_body(raw)
    need(pin(body)==dict(bytes=12447,sha256=NATIVE_BODY),"frozen complete original native function")
    for name in ("basis-zero-axis40-streamed-v2.py","basis-zero-axis40-v1.py"):
        need(native_body((directory/name).read_bytes())==body,"whole native assertion body byte identical")
    return dict(status="PASS_COMPLETE_FOUR_SOURCE_INVERSES_ONLY",current=pin(raw),
        native_function=pin(body),original_native_function_byte_identical=True,inverses=inverses,
        numerical_qualification_added=False)

def run(a,label,argv,env=None,timeout=1800):
    directory=a.root/"processes"/label
    directory.mkdir(parents=True,exist_ok=False)
    request=dict(argv=list(map(str,argv)),cwd=str(a.root),environment_overrides=env or {},
        affinity=sorted(os.sched_getaffinity(0)),timeout_seconds=timeout)
    save(directory/"request.json",request)
    start=time.monotonic()
    child=subprocess.Popen(request["argv"],cwd=a.root,env=dict(os.environ,**request["environment_overrides"]),
        stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
    stop=threading.Event()
    maxima={"samples":0,"max_sampled_RSS_kib":0,"max_sampled_HWM_kib":0}
    def observe():
        with (directory/"rss-samples.jsonl").open("x") as stream:
            while not stop.is_set():
                try:
                    fields={}
                    for line in (Path("/proc")/str(child.pid)/"status").read_text().splitlines():
                        if line.startswith(("VmRSS:","VmHWM:","VmSize:")):
                            key,value,*unused=line.split();fields[key.rstrip(":")]=int(value)
                    mem={}
                    for line in Path("/proc/meminfo").read_text().splitlines():
                        if line.startswith(("MemFree:","MemAvailable:")):
                            key,value,*unused=line.split();mem[key.rstrip(":")]=int(value)
                    row=dict(elapsed_seconds=time.monotonic()-start,pid=child.pid,process_kib=fields,system_kib=mem)
                    stream.write(json.dumps(row,sort_keys=True)+"\n");stream.flush()
                    maxima["samples"]+=1
                    maxima["max_sampled_RSS_kib"]=max(maxima["max_sampled_RSS_kib"],fields.get("VmRSS",0))
                    maxima["max_sampled_HWM_kib"]=max(maxima["max_sampled_HWM_kib"],fields.get("VmHWM",0))
                except (FileNotFoundError,ProcessLookupError):
                    break
                stop.wait(0.2)
    observer=threading.Thread(target=observe,daemon=True);observer.start()
    timed=False
    try:
        stdout,stderr=child.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        timed=True;os.killpg(child.pid,signal.SIGKILL);stdout,stderr=child.communicate(timeout=20)
    finally:
        stop.set();observer.join(timeout=2)
    (directory/"stdout").write_bytes(stdout);(directory/"stderr").write_bytes(stderr)
    terminal=dict(request=request,pid=child.pid,exit_code=child.returncode,stdout_EOF=True,stderr_EOF=True,
        timed_out=timed,elapsed_seconds=time.monotonic()-start,stdout=pin(stdout),stderr=pin(stderr),
        resource_observation=maxima,cumulative_children_ru_maxrss_kib=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss)
    save(directory/"terminal.json",terminal)
    print(json.dumps(dict(stage=label,exit_code=child.returncode,elapsed_seconds=terminal["elapsed_seconds"],
        resource_observation=maxima)),flush=True)
    return terminal

def success(terminal):
    need(terminal["exit_code"]==0 and terminal["stdout_EOF"] and terminal["stderr_EOF"]
         and not terminal["timed_out"] and terminal["stderr"]["bytes"]==0,"complete successful process terminal")

def admit(a):
    start=time.monotonic()
    before=census(a.build)
    inputs=input_census(a)
    proof=whole_fixture_inverse(a)
    reader=load(a.root/"reader-repository/tools/current_runtime/linker_image16_v1/application_reader.py",
                "boundary40_complete_original_artifact_reader")
    reader.PROFILES["boundary40_actual2810"]=dict(functions=2810,units=54,prefix="hiavieworder2810",
        source=SOURCE,native=NATIVE,linker="63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68")
    binding=reader.bind(a.build/"native","boundary40_actual2810")
    top=json.loads((a.build/"build.json").read_bytes())
    raw=(a.build/"aggregate.hepta").read_bytes()
    need(pin(raw)=={k:top["source"][k] for k in ("bytes","sha256")} and pin(raw)["sha256"]==SOURCE,
         "entire actual2810 source")
    need(file_pin(a.parent)=={k:top["parent"][k] for k in ("bytes","sha256")},"exact restored2803 parent bytes")
    need(file_pin(a.composer)=={k:top["composer"][k] for k in ("bytes","sha256")},"entire actual composer")
    composer=load(a.composer,"boundary40_entire_actual_source_inverse")
    rebuilt,source_admission=composer.compose(a.parent)
    need(rebuilt==raw and source_admission==json.loads((a.build/"source-admission.json").read_bytes()),
         "whole exact2810 recomposition and every saved admission field")
    need(census(a.build)==before and input_census(a)==inputs,"all actual build and producer files unchanged")
    report=dict(status="PASS_COMPLETE_SOURCE_AND_NATIVE_ARTIFACT_ADMISSION_ONLY",source_sha256=SOURCE,
        native_sha256=NATIVE,functions=2810,objects=54,binding=binding,source_admission=source_admission,
        cold_census=before,producer_inputs=inputs,fixture_inverse=proof,phase=a.phase,
        current_parent_path=str(a.parent),recorded_parent_path=top["parent"]["path"],
        restored_parent_byte_identity_verified=True,elapsed_seconds=time.monotonic()-start,
        numerical_qualification_added=False)
    save(a.root/("admission-"+a.phase+".json"),report)
    print(json.dumps(dict(status=report["status"],phase=a.phase,objects=54)),flush=True)

def reference(a):
    fixture=load(a.root/"source/zero_axis40.py","boundary40_exact_frozen_fixture")
    need(file_pin(a.root/"source/zero_axis40.py")["sha256"]==FIXTURE,"reference fixture identity")
    all_cases=fixture.cases()
    uniform=None;metadata=[]
    def argv(index):
        return [a.python,"-I","-B",a.root/"source/zero_axis40.py","--mode","reference","--case-index",
                str(index),"--output",a.root/"reference-shards"/f"{index:02d}"]
    def validate(index,terminal):
        expected=dict(argv=list(map(str,argv(index))),cwd=str(a.root),environment_overrides=REFERENCE_ENV,
            affinity=sorted(os.sched_getaffinity(0)),timeout_seconds=1800)
        need(terminal["request"]==expected,"exact independent reference process request")
        success(terminal)
        path=a.root/"reference-shards"/f"{index:02d}"/"report.json"
        data=json.loads(path.read_bytes())
        need(data["status"]=="PASS_FRESH_PINNED_LOADED_TORCH_ZERO_AXIS40_REFERENCE_SHARD"
             and data["cases"]==1 and data["backward_calls"]==3,"one complete original reference case")
        need(data["reference_selection"]==dict(case_index=index,planned_population=40),"exact reference selection")
        need(data["source"]==file_pin(a.root/"source/zero_axis40.py"),"whole collector source")
        need(data["actual_Torch_executed"] and not data["native_executed"],"actual fresh Torch process")
        need(data["loaded_members_before"]==data["loaded_members_after"],"all three full loaded files before and after")
        need([x["case"] for x in data["rows"]]==[all_cases[index]],"complete exact case geometry")
        with gzip.open(path.with_name("complete-reference-rows.jsonl.gz"),"rb") as stream:
            row=stream.read()
        need(row.endswith(b"\n") and json.loads(row)==data["rows"][0],"entire independent row including gzip CRC")
        need(data["complete_streamed_rows"]==dict(cases=1,**pin(row),all_original_case_fields_retained=True),
             "every original row byte retained")
        terminal_path=a.root/"processes"/f"fresh-reference-{index:02d}"/"terminal.json"
        return data,row,dict(index=index,case_id=all_cases[index]["id"],report_path=str(path),
            report=file_pin(path),row=pin(row),terminal_path=str(terminal_path),terminal=file_pin(terminal_path))
    for index in range(40):
        terminal=run(a,f"fresh-reference-{index:02d}",argv(index),REFERENCE_ENV)
        data,row,identity=validate(index,terminal)
        fields={key:data[key] for key in ("source","torch_version","torch_git","cpu_capability","threads",
            "interop_threads","loaded_members_before","loaded_members_after","actual_Torch_executed",
            "native_executed","complete_fixed_private_environment_verified","full_pytorch_rewrite_complete")}
        if uniform is None:uniform=fields
        need(fields==uniform,"all independent processes have the same complete pinned member identities")
        metadata.append(identity)
        save(a.root/"reference-progress.json",dict(completed_cases=len(metadata),planned_cases=40,
            last_case_index=index,completed_case_indexes=[x["index"] for x in metadata]))
        del data,row
    need([x["index"] for x in metadata]==list(range(40)),"complete forty original cases")
    root=a.root/"reference";root.mkdir(exist_ok=False)
    combined=dict(uniform,status="PASS_FRESH_PINNED_LOADED_TORCH_ZERO_AXIS40_REFERENCE",cases=40,
        backward_calls=120,independent_process_shards=metadata,all_shard_complete_pinned_members_equal=True,
        source_selection=dict(exact_population=40,original_case_order=True,one_process_per_case=True),
        reused_previous_attempt_reference=False)
    with (root/"report.json").open("xb") as stream:
        header=json.dumps(combined,sort_keys=True,allow_nan=False).encode()
        stream.write(header[:-1]+b', "rows": [')
        for index,identity in enumerate(metadata):
            terminal=json.loads(Path(identity["terminal_path"]).read_bytes())
            data,row,checked=validate(index,terminal)
            need(checked==identity,"all complete original shards unchanged at join")
            if index:stream.write(b",")
            stream.write(row)
            del data,row
        stream.write(b"]}\n")
    save(root/"join-admission.json",dict(status="PASS_COMPLETE_FORTY_PINNED_REFERENCE_PROCESSES_JOINED",
        cases=40,backward_calls=120,reference=file_pin(root/"report.json"),shards=metadata,
        native_executed=False,all_original_reference_fields_retained=True,reused_previous_attempt_reference=False))
    print(json.dumps(dict(stage="fresh-reference-complete",cases=40,backward_calls=120)),flush=True)

def native(a):
    argv=[sys.executable,"-I","-S","-B",a.root/"source/zero_axis40.py","--mode","native",
          "--binary",a.build/"native/heptatorch","--reference",a.root/"reference/report.json",
          "--output",a.root/"native"]
    terminal=run(a,"native-original40",argv,timeout=3600)
    need(terminal["stdout_EOF"] and terminal["stderr_EOF"] and not terminal["timed_out"],"entire native driver terminal")
    sys.exit(terminal["exit_code"] if terminal["exit_code"]>=0 else 128-terminal["exit_code"])

def all_stages(a):
    start=time.monotonic()
    common=[sys.executable,"-I","-S","-B",Path(__file__).resolve(),"--root",a.root,"--build",a.build,
            "--parent",a.parent,"--composer",a.composer,"--python",a.python]
    processes=[]
    t=run(a,"admission-before",common+["--stage","admit","--phase","before"]);processes.append(t);success(t)
    t=run(a,"reference-coordinator",common+["--stage","reference"],timeout=3600);processes.append(t);success(t)
    t=run(a,"native-coordinator",common+["--stage","native"],timeout=3600);processes.append(t)
    t=run(a,"admission-after",common+["--stage","admit","--phase","after"]);processes.append(t);success(t)
    before=json.loads((a.root/"admission-before.json").read_bytes())
    after=json.loads((a.root/"admission-after.json").read_bytes())
    for key in ("binding","source_admission","cold_census","producer_inputs","fixture_inverse"):
        need(before[key]==after[key],"complete before/after admission equality: "+key)
    actual=json.loads((a.root/"native/report.json").read_bytes())
    okay=processes[2]["exit_code"]==0 and actual["status"]=="PASS_FINITE_ZERO_AXIS40_NATIVE_BOUNDARIES"
    report=dict(status="PASS_BOUNDED_ZERO_AXIS40_BOUNDARIES" if okay else "FAIL_BOUNDED_ZERO_AXIS40_BOUNDARIES",
        functions=2810,source_sha256=SOURCE,native_sha256=NATIVE,objects=54,
        source_and_native_admission_in_separate_terminated_processes=True,
        entire_fixture_native_body_unchanged=True,whole_actual_source_recomposed=True,
        complete_original_artifact_reader_before_after=True,all_cold_artifact_files_and_sources_unchanged=True,
        actual_complete_cold_file_count=len(before["cold_census"]),processes=processes,
        native_report=file_pin(a.root/"native/report.json"),reference=file_pin(a.root/"reference/report.json"),
        cases=actual["cases"],planned_cases=actual["planned_cases"],failures=actual["failures"],
        frames=actual["frames"],owner_snapshots=actual["owner_snapshots"],owner_logical_bytes=actual["owner_logical_bytes"],
        strict_one_cpu=True,elapsed_seconds=time.monotonic()-start,qualification_transferred=False,
        complete_fixed_private_environment_verified=False,full_pytorch_rewrite_complete=False)
    save(a.root/"report.json",report)
    print(json.dumps(report),flush=True)
    if not okay:sys.exit(1)

def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    for name in ("root","build","parent","composer","python"):p.add_argument("--"+name,type=Path,required=True)
    p.add_argument("--stage",choices=("all","admit","reference","native"),default="all")
    p.add_argument("--phase",choices=("before","after"))
    a=p.parse_args()
    for name in ("root","build","parent","composer","python"):
        setattr(a,name,getattr(a,name).absolute())
    allowed=sorted(os.sched_getaffinity(0));os.sched_setaffinity(0,{allowed[0]})
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated standard-library orchestration")
    try:
        {"all":all_stages,"admit":admit,"reference":reference,"native":native}[a.stage](a)
    except SystemExit:
        raise
    except BaseException:
        save(a.root/("failure-"+a.stage+("-"+a.phase if a.phase else "")+".json"),
             dict(status="FAIL_BOUNDARY40_ISOLATED_STAGE",stage=a.stage,phase=a.phase,traceback=traceback.format_exc()))
        raise

if __name__=="__main__":
    main()
