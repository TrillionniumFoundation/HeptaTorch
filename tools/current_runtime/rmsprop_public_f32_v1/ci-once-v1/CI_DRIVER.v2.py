#!/usr/bin/env python3
"""One-shot original-source preparation and fixed public Torch-reference CI."""
import argparse
import ast
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time

RMS="tools/current_runtime/rmsprop_public_f32_v1"
REF="tools/current_runtime/fixed_torch215_reference_recovery_v1"
OLD="tools/current_runtime/current8b83_mov32_f64_rank64_sgd_duplicates_release_v1/release-v1"
MEMORY={"offline":536870912,"client":268435456,"source":268435456,
        "download":268435456,"site":2147483648,"reference":2147483648}
OUTER={"offline":120,"client":20,"source":20,"download":630,"site":150,"reference":150}
PROFILE={"offline":"offline","client":"source","source":"source","download":"download",
         "site":"site","reference":"reference"}

def need(x,m):
    if not x: raise ValueError(m)

def pin(raw):
    return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}

def encode(x):
    return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()

def read(path,expected=None):
    path=Path(os.path.abspath(path));need(all(not x.is_symlink() for x in (path,*path.parents)),"ordinary checked input")
    a=path.stat();raw=path.read_bytes();b=path.stat()
    keys=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")
    av=[getattr(a,k) for k in keys];need(av==[getattr(b,k) for k in keys],"stable complete input")
    if expected is not None:
        need(pin(raw)=={k:expected[k] for k in ("bytes","sha256")},"fixed input bytes "+str(path))
    return raw,{"content":pin(raw),"physical":av}

def put(path,raw):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("xb") as stream:
        stream.write(raw);stream.flush();os.fsync(stream.fileno())
    need(path.read_bytes()==raw,"whole output readback")

def controls(checkout):
    trigger_raw,trigger_id=read(checkout/RMS/"ci-once-v1/TRIGGER.json")
    trigger=json.loads(trigger_raw)
    own,own_id=read(Path(__file__),trigger["driver"])
    index_raw,index_id=read(checkout/RMS/"ci-once-v1/CI_INPUTS.json",trigger["index"])
    index=json.loads(index_raw)
    rows={}
    for row in index["files"]:
        need(row["path"] not in rows and not Path(row["path"]).is_absolute()
             and ".." not in Path(row["path"]).parts,"unique canonical control")
        raw,identity=read(checkout/row["path"],row)
        rows[row["path"]]=identity
    need(index["historical_native_or_reference_rerun"] is False,"fresh source and reference only")
    return trigger,index,{"trigger":trigger_id,"index":index_id,"driver":own_id,"files":rows}

def make_frozen(checkout,output):
    sources={
        "ORIGINAL_ENTRY.py":RMS+"/basis/ORIGINAL_ENTRY.py",
        "COMPLETE_SOURCE_RELATION.json":RMS+"/source-candidate-v2/COMPLETE_SOURCE_RELATION.json",
        "COMPLETE_UNIT_INPUT.json":RMS+"/source-candidate-v2/COMPLETE_UNIT_INPUT.json",
        "scan3920v1_26.hepta":RMS+"/source-candidate-v2/scan3920v1_26.hepta"
    }
    target=output/"source-frozen";need(not target.exists(),"fresh source control roles")
    for name,relative in sources.items():
        raw,_=read(checkout/relative)
        put(target/name,raw)
    return target

def worker_argv(stage,checkout,output):
    py=sys.executable
    rms=checkout/RMS;ref=checkout/REF
    if stage=="offline":
        return [py,"-I","-B",str(checkout/OLD/"INSTALL.py"),"--output",str(output/"old-install")]
    if stage=="client":
        return [py,"-I","-B",str(rms/"controls/PREPARE_CLIENT14.py"),
                "--source",str(rms/"basis/client/heptatorch"),
                "--manifest",str(rms/"basis/CLIENT14_MANIFEST.json"),
                "--candidate",str(rms/"client-candidate-v2/optim.py"),
                "--output",str(output/"client-candidate")]
    if stage=="source":
        return [py,"-I","-B",str(rms/"controls/PREPARE_COMPLETE113.v3.py"),
                "--package",str(output/"old-install/package"),
                "--frozen",str(output/"source-frozen"),"--output",str(output/"source-candidate")]
    if stage=="download":
        return [py,"-I","-B",str(ref/"DOWNLOAD_FIXED10.v2.py"),"--frozen",str(ref),
                "--output",str(output/"fixed-wheels")]
    if stage=="site":
        return [py,"-I","-B",str(ref/"INSTALL_AND_AUDIT_FIXED10.v2.py"),"--frozen",str(ref),
                "--wheels",str(output/"fixed-wheels"),"--output",str(output/"recovered-reference")]
    if stage=="reference":
        return [py,"-I","-B",str(rms/"controls/CHECK_TORCH_RMSPROP20.v2.py"),
                "--recovery",str(output/"recovered-reference"),"--common",str(ref/"REFERENCE_COMMON.py"),
                "--scenarios",str(rms/"controls/RMSPROP_SCENARIOS.py"),
                "--cases",str(rms/"basis/PREDECLARED_RMSPROP20.json"),
                "--output",str(output/"reference20")]
    raise ValueError("unrecognized stage")

def stage_once(stage,checkout,output):
    trigger,index,binding=controls(checkout)
    initial=json.loads((output/"WHOLE_CHECKOUT_BINDING.json").read_bytes())
    need(binding==initial,"same-head complete source/controls")
    if stage=="source":
        make_frozen(checkout,output)
    args=worker_argv(stage,checkout,output)
    parent=output/"stages"/stage;need(not parent.exists(),"one fresh stage identity")
    parent.mkdir(parents=True)
    supervisor=[sys.executable,"-I","-B",str(checkout/REF/"RUN_EXACT_ONCE.v2.py"),
                "--profile",PROFILE[stage],"--output",str(parent/"process"),"--",*args]
    run=os.environ["GITHUB_RUN_ID"];attempt=os.environ["GITHUB_RUN_ATTEMPT"]
    need(run.isdigit() and attempt.isdigit(),"actual GitHub run identity")
    unit="hepta-rmsprop-"+run+"-"+attempt+"-"+stage
    command=["sudo","systemd-run","--unit="+unit,"--service-type=exec","--wait","--pipe","--collect",
             "--property=User="+str(os.getuid()),"--property=Group="+str(os.getgid()),
             "--property=WorkingDirectory="+str(checkout),
             "--property=MemoryAccounting=yes","--property=MemoryMax="+str(MEMORY[stage]),
             "--property=MemorySwapMax=0","--property=TimeoutStopSec=5s",
             "--property=KillMode=control-group","--property=LimitCPU=infinity",
             "--property=RuntimeMaxSec="+str(OUTER[stage]+20),
             "--setenv=HEPTA_REFERENCE_REQUIRE_CGROUP=1",*supervisor]
    request={"schema":"heptatorch.rmsprop-source-reference.systemd-stage.v1",
             "stage":stage,"unit":unit,"command":command,"worker_argv":args,
             "run_id":run,"run_attempt":attempt,"github_sha":os.environ["GITHUB_SHA"],
             "memory_max":MEMORY[stage],"outer_seconds":OUTER[stage],
             "original_source64_or_reference_only":True,"retry_count":0,
             "native_executed":False,"all_controls":binding}
    put(parent/"REQUEST.json",encode(request))
    start=time.monotonic();q=subprocess.Popen(command,stdin=subprocess.DEVNULL,
                                             stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    timed=False;cleanup=[];stdout_eof=stderr_eof=False
    try:
        stdout,stderr=q.communicate(timeout=OUTER[stage]+30)
        stdout_eof=stderr_eof=True
    except subprocess.TimeoutExpired:
        timed=True
        k=subprocess.run(["sudo","systemctl","kill","--kill-whom=all","--signal=KILL",unit],
                         stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=10)
        cleanup.append({"argv":k.args,"returncode":k.returncode,"stdout_hex":k.stdout.hex(),"stderr_hex":k.stderr.hex()})
        try:
            stdout,stderr=q.communicate(timeout=15);stdout_eof=stderr_eof=True
        except subprocess.TimeoutExpired as ex:
            stdout=ex.stdout or b"";stderr=ex.stderr or b""
            q.kill()
            tail_out,tail_err=q.communicate(timeout=5)
            stdout=tail_out;stderr=tail_err
            stdout_eof=stderr_eof=True
    put(parent/"systemd.stdout",stdout);put(parent/"systemd.stderr",stderr)
    terminal={"schema":"heptatorch.rmsprop-source-reference.systemd-terminal.v1",
              "stage":stage,"unit":unit,"returncode":q.returncode,"timed_out":timed,
              "stdout":pin(stdout),"stderr":pin(stderr),"stdout_EOF":stdout_eof,"stderr_EOF":stderr_eof,
              "reaped":q.returncode is not None,"elapsed_seconds":time.monotonic()-start,
              "cleanup":cleanup,"no_retry":True,"success":False}
    report_path=parent/"process/TERMINAL.json"
    if report_path.is_file():
        raw,_=read(report_path);observed=json.loads(raw)
        terminal["supervisor_terminal"]=pin(raw)
        terminal["success"]=(q.returncode==0 and not timed and not cleanup and stdout_eof and stderr_eof
                             and observed["original_resource_gate_pass"] is True
                             and observed["aggregate_cgroup_qualification"] is True)
    put(parent/"TERMINAL.json",encode(terminal))
    print(json.dumps(terminal,sort_keys=True),flush=True)
    return 0 if terminal["success"] else 1

def main():
    ap=argparse.ArgumentParser(allow_abbrev=False)
    ap.add_argument("--checkout",type=Path,required=True)
    ap.add_argument("--output",type=Path,required=True)
    ap.add_argument("--stage",choices=("preflight",*MEMORY,"final"),required=True)
    a=ap.parse_args();checkout=a.checkout.resolve();output=a.output.resolve()
    if a.stage=="preflight":
        need(not output.exists(),"fresh complete CI output")
        output.mkdir(parents=True)
        trigger,index,binding=controls(checkout)
        parsed=[]
        for relative in binding["files"]:
            if relative.endswith(".py"):
                raw=(checkout/relative).read_bytes()
                ast.parse(raw,filename=relative);compile(raw,relative,"exec",dont_inherit=True,optimize=0)
                parsed.append(relative)
        need(sys.implementation.name=="cpython" and sys.version_info[:2]==(3,12),"CPython312 required")
        put(output/"WHOLE_CHECKOUT_BINDING.json",encode(binding))
        put(output/"PREFLIGHT.json",encode({"status":"PASS_WHOLE_INPUTS_AND_PYTHON_SYNTAX_ONLY",
                                          "python":sys.version,"executable":sys.executable,
                                          "python_sources":parsed,"native_executed":False,
                                          "Torch_executed":False,"source64_executed":False,
                                          "github_sha":os.environ["GITHUB_SHA"]}))
        return 0
    if a.stage!="final":
        return stage_once(a.stage,checkout,output)
    report={"schema":"heptatorch.rmsprop-source-reference.once-ci.v1","status":"FAIL",
            "native_compilation_executed":False,"native_application_executed":False,
            "runtime_qualification":False,"existing_registry_unchanged":True,
            "full_PyTorch":False,"no_historical_run_repeated":True}
    try:
        _,_,binding=controls(checkout)
        need(binding==json.loads((output/"WHOLE_CHECKOUT_BINDING.json").read_bytes()),"all original checkout physical versions final")
        statuses={}
        for name in MEMORY:
            p=output/"stages"/name/"TERMINAL.json"
            if p.is_file():
                raw,_=read(p);statuses[name]={"terminal":json.loads(raw),"pin":pin(raw)}
            else:
                statuses[name]={"missing":True}
        report["all_stage_terminals"]=statuses
        need(all("terminal" in statuses[n] and statuses[n]["terminal"]["success"] is True for n in MEMORY),"all six complete stage gates")
        source=json.loads((output/"source-candidate/REPORT.json").read_bytes())
        client=json.loads((output/"client-candidate/REPORT.json").read_bytes())
        reference=json.loads((output/"reference20/REPORT.json").read_bytes())
        need(source["status"]=="PASS_COMPLETE113_ORIGINAL64_SOURCE_ONLY","actual full113/64 source gate")
        need(client["status"]=="PASS_CLIENT14_COPY_AST_AND_COMPLETE_INVERSE_ONLY","actual new client14 gate")
        need(reference["status"]=="PASS_COMPLETE_FIXED_TORCH_RMSPROP20_180_OBSERVATIONS","actual full20/180 fixed reference")
        report.update(status="PASS_COMPLETE_SOURCE_CLIENT_AND_INDEPENDENT_REFERENCE_ONLY",
                      source=source,client=client,
                      reference_report=pin((output/"reference20/REPORT.json").read_bytes()))
    except BaseException as ex:
        report["failure"]={"type":type(ex).__name__,"message":str(ex)}
    put(output/"REPORT.json",encode(report));print(json.dumps({"status":report["status"]}),flush=True)
    return 0 if report["status"]=="PASS_COMPLETE_SOURCE_CLIENT_AND_INDEPENDENT_REFERENCE_ONLY" else 1

if __name__=="__main__":
    raise SystemExit(main())
