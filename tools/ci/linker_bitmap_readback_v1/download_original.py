#!/usr/bin/env python3
"""Fetch one exact completed original artifact through GitHub's CLI."""
from pathlib import Path
import argparse, hashlib, json, os, subprocess, sys
HERE=Path(__file__).resolve().parent
LOCK="507e636d1e1a20313a38d42fe1555d8e907da783f04359cb2edd051b65d1d062"
def need(value,message):
    if not value:raise ValueError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def save(path,raw):
    with path.open("xb")as stream:stream.write(raw)
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated assertion-enabled readback preparation")
    lock_raw=(HERE/"inputs.json").read_bytes()
    need(sha(lock_raw)==LOCK,"complete fixed metadata contract")
    lock=json.loads(lock_raw)
    output=args.output.absolute()
    need(output.resolve()==output and not output.exists(),"fresh readback output")
    output.mkdir(parents=True)
    (output/"source").mkdir()
    for name in ("download_original.py","inputs.json","read_complete_originals.py"):
        data=(HERE/name).read_bytes();save(output/"source"/name,data)
        if name=="read_complete_originals.py":
            need(len(data)==lock["reader"]["bytes"] and sha(data)==lock["reader"]["sha256"],
                 "exact whole independent reader")
    base="repos/"+lock["repository"]
    authorities={}
    for role,route in (("run",base+"/actions/runs/"+str(lock["run_id"])),
                       ("artifact",base+"/actions/artifacts/"+str(lock["artifact_id"]))):
        completed=subprocess.run(["gh","api",route],stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,
                                 stderr=subprocess.PIPE,timeout=60,check=True)
        need(not completed.stderr,"complete successful GitHub authority lookup")
        save(output/(role+"-authority.json"),completed.stdout)
        authorities[role]=json.loads(completed.stdout)
    run,artifact=authorities["run"],authorities["artifact"]
    need(run["id"]==lock["run_id"] and run["run_attempt"]==lock["run_attempt"]
         and run["head_sha"]==lock["head_sha"] and run["status"]=="completed"
         and run["conclusion"]=="success","exact original successful workflow authority")
    need(artifact["id"]==lock["artifact_id"] and artifact["name"]==lock["artifact_name"]
         and artifact["size_in_bytes"]==lock["artifact_bytes"] and artifact["expired"] is False
         and artifact["digest"]=="sha256:"+lock["artifact_sha256"]
         and artifact["workflow_run"]["id"]==lock["run_id"]
         and artifact["workflow_run"]["head_sha"]==lock["head_sha"],
         "same exact official original artifact authority")
    target=output/"original-artifact.zip"
    with target.open("xb")as stream:
        completed=subprocess.run(["gh","api",base+"/actions/artifacts/"+str(lock["artifact_id"])+"/zip"],
            stdin=subprocess.DEVNULL,stdout=stream,stderr=subprocess.PIPE,timeout=300,check=True)
    need(not completed.stderr,"complete successful original archive download")
    raw=target.read_bytes()
    need(len(raw)==lock["artifact_bytes"] and sha(raw)==lock["artifact_sha256"],"entire official original ZIP")
    report=dict(status="PASS_ORIGINAL_ARTIFACT_FETCH_ONLY",run_id=run["id"],head_sha=run["head_sha"],
        artifact_id=artifact["id"],bytes=len(raw),sha256=sha(raw),
        actual_process=dict(pid=os.getpid(),argv=list(sys.orig_argv)),
        numerical_execution_performed=False,full_pytorch_rewrite_complete=False)
    save(output/"download-report.json",(json.dumps(report,indent=2,sort_keys=True)+"\n").encode())
    print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":main()
