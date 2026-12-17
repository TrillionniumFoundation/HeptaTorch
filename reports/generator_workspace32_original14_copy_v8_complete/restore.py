#!/usr/bin/env python3
import argparse,base64,gzip,hashlib,json,os,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
def sha(raw):return hashlib.sha256(raw).hexdigest()
def need(v,message):
    if not v:raise ValueError(message)
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,"real -I -S -B")
    p=argparse.ArgumentParser();p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    manifest=json.loads((HERE/"transport-manifest.json").read_bytes())
    encoded=(HERE/"bundle.json.gz.b64").read_bytes()
    need(len(encoded)==59449 and sha(encoded)=="0bd79c9585bd2ced5b6b2ce8562b684a917bc1849384f815ddfb45920fb06e75","whole transported base64 bytes")
    compressed=base64.b64decode(encoded.strip(),validate=True)
    need(len(compressed)==44586 and sha(compressed)=="638e8eff011dfe8119ac32098afe3ddcbf81ad3cde1d52debf800d053d404e4a","whole compressed bundle")
    raw=gzip.decompress(compressed)
    need(len(raw)==264565 and sha(raw)=="8f36af4ab7a72d31163529a4488a3d3c38a9bd90ec548ff39dfe3b3fd3d82bfb","whole uncompressed bundle")
    value=json.loads(raw);need(value["file_count"]==len(value["files"])==manifest["file_count"]==5,"all five original files")
    forbidden=[value["original_root"],"/data/heptatorch-half47-lowrank8-common2662-v5"]
    audit={"original_file_read_attempts":0}
    def hook(event,values):
        if event=="open" and values and isinstance(values[0],(str,bytes,os.PathLike)):
            path=os.path.abspath(os.fsdecode(values[0]))
            if any(path==root or path.startswith(root+"/") for root in forbidden):
                audit["original_file_read_attempts"]+=1;raise RuntimeError("forbidden original path during independent restoration")
        if event in {"subprocess.Popen","os.system","os.fork","os.forkpty","os.exec","os.posix_spawn","os.posix_spawnp"}:
            raise RuntimeError("no process in five-file restoration")
    sys.addaudithook(hook)
    out=a.output.absolute();out.mkdir(parents=True,exist_ok=False)
    rows={};metadata=[]
    for row in value["files"]:
        name=row["path"];path=out/name
        need(not Path(name).is_absolute() and ".." not in Path(name).parts and name not in rows,"safe unique original path")
        body=base64.b64decode(row["content_base64"],validate=True)
        need(len(body)==row["bytes"] and sha(body)==row["sha256"],"every entire original byte")
        path.parent.mkdir(parents=True,exist_ok=True)
        with path.open("xb") as stream:stream.write(body)
        path.chmod(row["mode"])
        need(path.stat().st_nlink==1 and path.stat().st_mode&511==row["mode"] and path.read_bytes()==body,"every original mode and complete reread")
        rows[name]=body;metadata.append({k:v for k,v in row.items() if k!="content_base64"})
    need(metadata==manifest["files"] and set(rows)=={p.relative_to(out).as_posix() for p in out.rglob("*") if p.is_file()},
         "entire original inventory and no extra files")
    need(sum(map(len,rows.values()))==197166,"all original source report bytes")
    source=json.loads(rows["source-stage/report.json"]);process=json.loads(rows["source-authority/runner.json"])
    request=json.loads(rows["source-authority/request.json"]);stdout=rows["source-authority/runner.stdout"];stderr=rows["source-authority/runner.stderr"]
    need(source["status"]=="PASS_COMPLETE_ORIGINAL14_SOURCE_AND_EXACT2662_CAPSULE"
       and source["original_qualifier_files"]==63 and source["derived_files"]==14
       and source["native_executed"] is False and source["Torch_executed"] is False
       and source["original131_qualified"] is False,"bounded actual original source14 stage")
    cap=source["capsule"]
    need(cap["original_members"]==207 and cap["fresh_complete_copy_inputs"]==208
       and cap["fresh_copy_reader_sources"]==22 and cap["original_copy_source_observations"]==206
       and cap["common_source_sha256"]=="7297311e3b25100760c316b68fc5a7d5d0247bb0157f2239eac9ab0885165853"
       and cap["common_native_sha256"]=="631187656ed6e9cc1e592199cb1d3bfbb1020912a57a74de3919b4b92809d5de",
       "entire actual copy-lineage source profile")
    need(process["argv"]==request["argv"] and process["pid"]==2703492 and process["exit_code"]==0
       and process["stdout_EOF"] and process["stderr_EOF"] and process["stdout_bytes"]==len(stdout)==147
       and process["stderr_bytes"]==len(stderr)==0 and sha(stdout)==process["stdout_sha256"]
       and sha(stderr)==process["stderr_sha256"] and not process["forced_cleanup"] and not process["cleanup_errors"]
       and not process["terminated_process_groups"] and not process["running_descendants_after_cleanup"],
       "whole original real source-process terminal and streams")
    need(json.loads(stdout)["status"]==source["status"] and audit["original_file_read_attempts"]==0,
       "actual source report joined to complete actual stdout")
    report=dict(status="PASS_ALL5_COMPLETE_ACTUAL_SOURCE14_REPORT_FILES_AND_ORIGINAL_MODES",
      restored_files=5,total_original_bytes=197166,all_complete_bytes_and_original_modes=True,
      source_report_sha256=sha(rows["source-stage/report.json"]),actual_source_process_pid=process["pid"],
      actual_source_process_exit_code=0,original_file_read_attempts=0,native_executed=False,Torch_executed=False,
      source_qualification_reexecuted_here=False,source_report_scope_verified=True,
      original131_qualified=False,original35_qualified=False)
    (out.parent/(out.name+"-proof.json")).write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
    print(json.dumps(report,sort_keys=True))
    return 0
if __name__=="__main__":raise SystemExit(main())
