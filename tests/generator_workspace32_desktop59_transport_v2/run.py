#!/usr/bin/env python3
"""Continue the completed failed Git transport, then run the unchanged original59 pipeline."""
import argparse
import base64
import gzip
import hashlib
import json
import os
from pathlib import Path
import stat
import sys
import time
import traceback
import types

HERE=Path(__file__).resolve().parent
ORIGINAL_INDEX="bd5c909e7f52f49e6365efd18b78538e9c4dd87f1baa3e4623b28c6716666d59"
ORIGINAL_SOURCE="641df9b97ddbcf84391970e84009a9056989ecb3b0efe6d5ac27d11f2e688a2e"
ORIGINAL_RUN="43e1b1391bc1dfadf3e2181dac82b5e01aac8367d493234c9aa284837d8dc3ee"
ORIGINAL_SUPERVISOR="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
FAILED_REPORT="78d82b6cc3f328048c3a65226a40e8dbeda4d69bff3ed5ce49791bd9ce7144ba"
FAILED_GIT_STDERR="da118fc712fa33415df17982787d450e4ec49047a5773ac2f497b59600488bbc"
FAILED_OUTER_STDERR="9c9b4871b54b091ee015ea62df8951239da79097a1cebf3205865ffb11bb474c"

def need(ok,message):
    if not ok:raise ValueError(message)

def sha(raw):return hashlib.sha256(raw).hexdigest()

def save(path,value):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("x") as stream:stream.write(json.dumps(value,sort_keys=True,indent=2)+"\n")

def identity(path):
    path=Path(path).absolute();need(path.resolve(strict=True)==path,"ordinary canonical input")
    before=path.stat();need(stat.S_ISREG(before.st_mode) and before.st_nlink==1,"single ordinary input")
    raw=path.read_bytes();after=path.stat()
    fields=("st_dev","st_ino","st_size","st_mode","st_nlink","st_mtime_ns","st_ctime_ns")
    physical={k:getattr(after,k) for k in fields}
    need(physical=={k:getattr(before,k) for k in fields},"stable complete input")
    return raw,dict(bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(after.st_mode),physical=physical)

def module(path,name,expected):
    raw,row=identity(path);need(row["sha256"]==expected,"fixed complete module: "+name)
    mod=types.ModuleType(name);mod.__file__=str(path)
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),mod.__dict__)
    return mod

def own(expected):
    raw,row=identity(HERE/"source-index.json");need(row["sha256"]==expected,"fixed resume index")
    index=json.loads(raw)
    need(index["schema"]=="heptatorch.workspace32.desktop59-transport-resume-source.v2"
         and index["file_count"]==len(index["files"])==2,"complete two-source transport successor")
    need({p.name for p in HERE.iterdir()}==set(index["files"])|{"source-index.json"},"exact source census")
    result={str(HERE/"source-index.json"):row}
    for name,wanted in index["files"].items():
        raw,row=identity(HERE/name)
        need({k:row[k] for k in ("bytes","sha256","mode")}==wanted,"entire own source and mode")
        if name.endswith(".py"):compile(raw,str(HERE/name),"exec",dont_inherit=True,optimize=0)
        result[str(HERE/name)]=row
    return result

def previous(previous_root,out):
    source=previous_root/"source"
    V=module(source/"source.py","original_desktop_source",ORIGINAL_SOURCE)
    original_sources,inverse=V.verify(ORIGINAL_INDEX)
    prior=sys.modules.get("source");sys.modules["source"]=V
    try:original=module(source/"run.py","original_desktop_run",ORIGINAL_RUN)
    finally:
        if prior is None:sys.modules.pop("source",None)
        else:sys.modules["source"]=prior
    process=module(source/"basis-process.py","original_complete_process",ORIGINAL_SUPERVISOR)
    failed_raw,failed_pin=identity(previous_root/"execution-v1/report.json")
    need(failed_pin["sha256"]==FAILED_REPORT,"entire original failed report")
    failed=json.loads(failed_raw)
    expected=["project-"+n for n in ("git-init","git-remote","git-fetch","sparse-enabled","sparse-noncone","git-checkout","actual-head")]
    expected += ["support-"+n for n in ("git-init","git-remote","git-fetch","sparse-enabled","sparse-noncone","git-checkout")]
    need(failed["status"]=="FAIL" and [r["label"] for r in failed["stages"]]==expected
         and set(failed["checkouts"])=={"project"},"actual stopped thirteen-stage transport, no native pipeline")
    files={}
    def capture(path):
        raw,row=identity(path);name=path.relative_to(previous_root).as_posix()
        need(name not in files,"unique complete failed evidence member")
        files[name]=dict(row,original_path=str(path),data_base64=base64.b64encode(raw).decode())
        return raw
    for path in sorted(source.iterdir()):capture(path)
    capture(previous_root/"execution-v1/report.json")
    for path in sorted((previous_root/"execution-authority").iterdir()):capture(path)
    for number,stage in enumerate(failed["stages"]):
        directory=Path(stage["directory"])
        need(directory==previous_root/"execution-v1/processes"/expected[number],"fixed original Git stage path")
        request=json.loads(capture(directory/"request.json"))
        receipt=json.loads(capture(directory/"runner.json"))
        need(request==stage["request"] and receipt==stage["receipt"]
             and receipt["argv"]==request["argv"],"complete original process/request binding")
        for stream in ("stdout","stderr"):
            raw=capture(directory/("runner."+stream))
            need(receipt[stream+"_EOF"] and len(raw)==receipt[stream+"_bytes"]
                 and sha(raw)==receipt[stream+"_sha256"],"every complete original Git process stream")
        need(receipt["started"] and receipt["pid"]>0 and not receipt["forced_cleanup"]
             and not receipt.get("execution_error") and not receipt.get("timed_out")
             and not receipt["cleanup_errors"] and not receipt["terminated_process_groups"]
             and not receipt["running_descendants_after_cleanup"],"original finished process, no restart of unknown work")
        need(receipt["exit_code"]==(128 if number==12 else 0),"twelve successes followed by actual Git exit128")
    need(files["execution-v1/processes/support-git-checkout/runner.stderr"]["sha256"]==FAILED_GIT_STDERR
         and files["execution-authority/runner.stderr"]["sha256"]==FAILED_OUTER_STDERR,"exact recorded network error")
    outer=json.loads(base64.b64decode(files["execution-authority/runner.json"]["data_base64"]))
    request=json.loads(base64.b64decode(files["execution-authority/request.json"]["data_base64"]))
    need(outer["argv"]==request["argv"] and outer["pid"]==2832156 and outer["exit_code"]==1
         and not outer["forced_cleanup"] and not outer["cleanup_errors"]
         and not outer["terminated_process_groups"] and not outer["running_descendants_after_cleanup"],
         "whole actual failed outer process")
    for stream in ("stdout","stderr"):
        raw=base64.b64decode(files["execution-authority/runner."+stream]["data_base64"])
        need(outer[stream+"_EOF"] and outer[stream+"_bytes"]==len(raw)
             and outer[stream+"_sha256"]==sha(raw),"actual failed outer streams")
    need(not (previous_root/"execution-v1/actual-original59").exists(),"original transport never started numerical pipeline")
    body=json.dumps(dict(schema="heptatorch.desktop59.original-transport-failure-files.v1",files=files),sort_keys=True,separators=(",",":")).encode()
    compressed=gzip.compress(body,mtime=0)
    encoded=base64.b64encode(compressed)+b"\n";archive=out/"original-failure.json.gz.b64";archive.write_bytes(encoded)
    restore=out/"original-failure-restored";restore.mkdir()
    decoded=json.loads(gzip.decompress(base64.b64decode(encoded)))
    need(decoded["files"]==files,"complete original failure bundle inverse")
    for name,row in decoded["files"].items():
        path=restore/name;path.parent.mkdir(parents=True,exist_ok=True)
        raw=base64.b64decode(row["data_base64"]);need(len(raw)==row["bytes"] and sha(raw)==row["sha256"],"complete failed original member")
        path.write_bytes(raw);path.chmod(row["mode"])
        reread,pin=identity(path)
        need(reread==raw and pin["mode"]==row["mode"],"all original failed bytes and modes restored")
    proof=dict(schema="heptatorch.desktop59.original-transport-failure-capture.v1",status="PASS_ALL_FAILED_SOURCE_AND_PROCESS_BYTES_AND_MODES",
      files=len(files),payload_bytes=sum(r["bytes"] for r in files.values()),encoded=dict(bytes=len(encoded),sha256=sha(encoded)),
      compressed=dict(bytes=len(compressed),sha256=sha(compressed)),bundle=dict(bytes=len(body),sha256=sha(body)),
      failed_report_sha256=FAILED_REPORT,actual_failed_stage_count=13,actual_failed_pid=2832156,
      actual_failed_exit_code=1,actual_git_checkout_exit_code=128,native_executed=False,Torch_executed=False,
      partial_Git_object_store_archived=False,old_failed_outcome_reclassified=False,
      original_sources=original_sources,whole_original_CI_inverse=inverse)
    save(out/"original-failure-capture.json",proof)
    return V,original,process,failed,proof,original_sources,inverse

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--previous",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--source-manifest-sha256",required=True)
    args=parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,"real -I -S -B")
    producer=own(args.source_manifest_sha256)
    root=args.output.absolute();root.mkdir(parents=True,exist_ok=False)
    old=args.previous.resolve(strict=True)
    report=dict(schema="heptatorch.workspace32.desktop59.explicit-transport-resume.v2",status="FAIL",
      original_failure_preserved=True,original_unknown_job_restarted=False,GitHub_CI_execution=False,
      original131_qualified=False,original35_qualified=False,full_pytorch_rewrite_complete=False,
      producer_inputs=producer,stages=[],checkouts={},error=None)
    code=1
    try:
        V,O,P,failed,capture,old_sources,inverse=previous(old,root)
        report.update(previous_capture=capture,original_CI_source_inverse=inverse)
        actual_python=Path(sys.executable).resolve(strict=True)
        actual_git=Path(failed["actual_git"]["path"]).resolve(strict=True)
        need(identity(actual_git)[1]["sha256"]==failed["actual_git"]["sha256"],"same admitted actual Git executable")
        execution_id="desktop-resume-pid-%d-time-%d"%(os.getpid(),time.time_ns())
        report["actual_process"]=dict(pid=os.getpid(),argv=list(sys.orig_argv),execution_id=execution_id)
        os.umask(0o022)
        def execute(label,argv,timeout,clean_stderr=False):
            directory=root/"processes"/label;directory.mkdir(parents=True,exist_ok=False)
            argv=list(map(str,argv));request=dict(argv=argv,cwd=str(root),timeout_seconds=timeout,original_process_supervisor_sha256=ORIGINAL_SUPERVISOR)
            save(directory/"request.json",request)
            receipt=P.execute(argv,directory,timeout,cwd=root,mirror_stderr=False)
            need(receipt["argv"]==argv and json.loads((directory/"runner.json").read_bytes())==receipt,"whole actual resume process")
            for name in ("stdout","stderr"):
                raw=(directory/("runner."+name)).read_bytes()
                need(receipt[name+"_EOF"] and len(raw)==receipt[name+"_bytes"] and sha(raw)==receipt[name+"_sha256"],"whole real stream")
            report["stages"].append(dict(label=label,directory=str(directory),request=request,receipt=receipt))
            need(receipt["started"] and receipt["exit_code"]==0 and not receipt["forced_cleanup"]
                 and not receipt.get("execution_error") and not receipt.get("timed_out") and not receipt["cleanup_errors"]
                 and not receipt["terminated_process_groups"] and not receipt["running_descendants_after_cleanup"]
                 and (not clean_stderr or receipt["stderr_bytes"]==0),"actual resumed stage: "+label)
            return directory
        for config in O.CHECKOUT:
            label=config["label"]
            if label in ("project","support"):
                directory=old/"execution-v1/checkouts"/label
                need((directory/".git/info/sparse-checkout").read_text()==config["patterns"],"unchanged explicit original sparse contract")
                remote=execute(label+"-retained-remote",[actual_git,"-C",directory,"remote","get-url","origin"],60,True)
                need((remote/"runner.stdout").read_bytes()==("https://github.com/"+config["repo"]+".git\n").encode(),"same public fixed remote")
                if label=="support":
                    head=execute(label+"-retained-FETCH_HEAD",[actual_git,"-C",directory,"rev-parse","FETCH_HEAD"],60,True)
                    need((head/"runner.stdout").read_bytes()==config["ref"].encode()+b"\n","actual previous completed fetch of fixed commit")
                    execute(label+"-resume-completed-failed-checkout",[actual_git,"-C",directory,"checkout","--detach","--quiet","FETCH_HEAD"],1800)
            else:
                directory=root/"checkouts"/label;directory.parent.mkdir(parents=True,exist_ok=True)
                execute(label+"-git-init",[actual_git,"init","--quiet","--initial-branch=temporary",directory],60)
                execute(label+"-git-remote",[actual_git,"-C",directory,"remote","add","origin","https://github.com/"+config["repo"]+".git"],60)
                execute(label+"-git-fetch",[actual_git,"-C",directory,"-c","protocol.version=2","fetch","--depth=1","--filter=blob:none","--no-tags","origin",config["ref"]],1800)
                execute(label+"-sparse-enabled",[actual_git,"-C",directory,"config","core.sparseCheckout","true"],60)
                execute(label+"-sparse-noncone",[actual_git,"-C",directory,"config","core.sparseCheckoutCone","false"],60)
                path=directory/".git/info/sparse-checkout"
                with path.open("x") as stream:stream.write(config["patterns"])
                execute(label+"-git-checkout",[actual_git,"-C",directory,"checkout","--detach","--quiet","FETCH_HEAD"],1800)
            head=execute(label+"-actual-fixed-HEAD",[actual_git,"-C",directory,"rev-parse","HEAD"],60,True)
            need((head/"runner.stdout").read_bytes()==config["ref"].encode()+b"\n","actual fixed checkout head")
            report["checkouts"][label]=dict(path=str(directory),ref=config["ref"],repository=config["repo"])
        paths={k:Path(v["path"]) for k,v in report["checkouts"].items()}
        need((paths["project"]/"tests/generator_workspace32_abi59_ci_v1/ci.py").read_bytes()==(old/"source/basis-ci.py").read_bytes(),"whole unchanged original Git CI")
        command=[actual_python,"-I","-S","-B",old/"source/derived-desktop-ci.py",
          "--repository",paths["project"],"--support",paths["support"],"--upstream",paths["hepta"],
          "--capsule-repository",paths["capsule"],"--output",root/"actual-original59",
          "--execution-id",execution_id,"--execution-attempt","1","--head-sha",O.CHECKOUT[0]["ref"]]
        execute("original-bootstrap-double-cold-pair59-and-pure",command,14400,True)
        raw=(root/"actual-original59/ci-report.json").read_bytes();actual=json.loads(raw)
        need(actual["schema"]=="heptatorch.workspace32.original59.independent-desktop.v1"
             and actual["status"]=="PASS_FRESH_ORIGINAL_BOOTSTRAP_TWO_WORKSPACE32_COLDS_STRICT_PAIR_AND_ORIGINAL59"
             and actual["desktop_execution_id"]==execution_id and actual["fixed_project_head_sha"]==O.CHECKOUT[0]["ref"]
             and actual["GitHub_CI_execution"] is False and actual["independent_zero_process_original59_replay"] is True
             and actual["original131_qualified"] is False and actual["original35_qualified"] is False,"original whole pipeline actually passed")
        for key,value in [("original_bootstrap_phases",12),("original_capacity_controls",16),
          ("ABI_tool_native_processes",20),("complete_ABI_inputs",425),("complete_ABI_artifacts",108),
          ("identical_nonreport_artifact_pairs",53),("actual_tool_and_probe_processes",71),
          ("original_empty_exit2_refusals",10),("persistent_services",2),("persistent_frames",5),
          ("complete_Owner_endpoints",10),("original59_cases",59)]:need(actual[key]==value,"unchanged original denominator: "+key)
        for config in O.CHECKOUT:
            path=execute(config["label"]+"-final-HEAD",[actual_git,"-C",paths[config["label"]],"rev-parse","HEAD"],60,True)
            need((path/"runner.stdout").read_bytes()==config["ref"].encode()+b"\n","all four final real heads unchanged")
        need(V.verify(ORIGINAL_INDEX)==(old_sources,inverse) and own(args.source_manifest_sha256)==producer
             and sha((old/"execution-v1/report.json").read_bytes())==FAILED_REPORT,"whole sources and previous failure unchanged")
        report.update(status="PASS_RESUMED_ACTUAL_GIT_TRANSPORT_AND_COMPLETE_ORIGINAL59_PIPELINE",native_executed=True,Torch_executed=False,
          actual_pipeline=actual,original_pipeline_report=dict(bytes=len(raw),sha256=sha(raw)))
        code=0
    except BaseException:report["error"]=traceback.format_exc()
    finally:save(root/"report.json",report)
    print(json.dumps({k:report[k] for k in ("status","original131_qualified","GitHub_CI_execution")},sort_keys=True))
    if report["error"]:print(report["error"],file=sys.stderr)
    return code

if __name__=="__main__":raise SystemExit(main())
