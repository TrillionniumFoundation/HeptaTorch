#!/usr/bin/env python3
"""Preserve a complete, quiescent capacity CI tree; never grant runtime qualification."""
import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import subprocess
import sys
import time
import traceback

STAGES=('source', 'toolchain', 'native', 'machine', 'capacity-semantics', 'capacity-prepare', 'capacity-native', 'capacity-machine', 'capacity-readback', 'capacity-api112', 'capacity-copy112', 'capacity-fixed208', 'capacity-sgd-lifecycle')
AUDIT="_capacity-collection"
PROPERTIES=("LoadState","ActiveState","SubState","MainPID","ControlGroup","Result","ExecMainCode","ExecMainStatus")

def need(value,message):
    if not value:raise ValueError(message)

def encode(value):
    return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()

def pin(raw):
    return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}

def version(st):
    return {"device":st.st_dev,"inode":st.st_ino,"mode":st.st_mode,"links":st.st_nlink,
            "bytes":st.st_size,"mtime_ns":st.st_mtime_ns,"ctime_ns":st.st_ctime_ns}

def plain(path):
    path=Path(path)
    need(path.is_absolute()and ".."not in path.parts and str(path)==str(PurePosixPath(path)),"canonical absolute collection path")
    for parent in (*reversed(path.parents),path):
        need(not parent.is_symlink(),"no symlink collection path component")
    return path

def put(directory,name,raw):
    path=directory/name
    need(path.parent==directory and not path.exists()and not path.is_symlink(),"fresh direct audit output")
    with path.open("xb")as f:
        f.write(raw);f.flush();os.fsync(f.fileno())
    need(path.read_bytes()==raw,"whole audit output readback")
    return {"path":str(path),**pin(raw)}

def snapshot(root):
    files={};directories={}
    def walk(directory):
        st=directory.lstat();need(stat.S_ISDIR(st.st_mode),"ordinary directory in artifact tree")
        relative=directory.relative_to(root).as_posix()
        directories[relative]=version(st)
        for path in sorted(directory.iterdir(),key=lambda p:p.name):
            if directory==root and path.name==AUDIT:continue
            state=path.lstat()
            need(not stat.S_ISLNK(state.st_mode),"symlink is not a complete artifact member")
            if stat.S_ISDIR(state.st_mode):walk(path)
            else:
                need(stat.S_ISREG(state.st_mode),"only complete ordinary artifact files")
                files[path.relative_to(root).as_posix()]=version(state)
    walk(root)
    return {"files":files,"directories":directories}

def stream_file(path,expected):
    descriptor=os.open(path,os.O_RDONLY|os.O_CLOEXEC|os.O_NOFOLLOW)
    try:
        first=os.fstat(descriptor)
        need(stat.S_ISREG(first.st_mode)and version(first)==expected,"artifact descriptor initial version")
        sha=hashlib.sha256();git=hashlib.sha1(b"blob "+str(first.st_size).encode()+b"\0");count=0
        while True:
            block=os.read(descriptor,1048576)
            if not block:break
            count+=len(block);sha.update(block);git.update(block)
        last=os.fstat(descriptor)
        need(count==first.st_size and version(last)==expected and version(path.lstat())==expected,
             "artifact complete EOF and stable descriptor/path version")
        return {"bytes":count,"sha256":sha.hexdigest(),"git_blob_sha1":git.hexdigest(),
                "version_before":version(first),"version_after":version(last),"EOF":True}
    finally:os.close(descriptor)

def inventory(root):
    before=snapshot(root);rows={};total=0
    for name,expected in before["files"].items():
        row=stream_file(root.joinpath(*PurePosixPath(name).parts),expected)
        rows[name]=row;total+=row["bytes"]
    after=snapshot(root)
    need(before==after,"entire artifact membership and every version remain unchanged")
    return {"schema":"heptatorch.capacity-ci.complete-artifact-inventory.v2","root":str(root),
            "file_count":len(rows),"total_bytes":total,"directory_count":len(before["directories"]),
            "files":rows,"directories":before["directories"],"second_snapshot_equal":True,
            "excluded_only_collector_owned_directory":AUDIT,"all_files_complete_EOF":True}

def group_empty(path):
    if not path.exists():return {"path":str(path),"exists":False,"quiescent":True}
    need(path.is_dir()and not path.is_symlink(),"ordinary observed cgroup")
    text=(path/"cgroup.procs").read_text()
    children=sorted(str(p)for p in path.iterdir()if p.is_dir())
    need(not text.split()and not children,"live or nested service cgroup remains during collection")
    return {"path":str(path),"exists":True,"members":text,"child_cgroups":children,"quiescent":True}

def service_state(unit,result):
    need(result.returncode in(0,4),"systemctl observation failed")
    properties={}
    for line in result.stdout.decode("utf-8","strict").splitlines():
        key,value=line.split("=",1)
        need(key in PROPERTIES and key not in properties,"unique requested service observation")
        properties[key]=value
    required={"LoadState","ActiveState","SubState","MainPID","ControlGroup"}
    need(required<=set(properties),"complete service liveness observation")
    need(properties["LoadState"]in("loaded","not-found")and properties["MainPID"]=="0"
         and properties["ActiveState"]in("inactive","failed")
         and properties["SubState"]in("dead","failed","exited"),"service still active or unknown")
    if properties["LoadState"]=="not-found":
        need(properties["ActiveState"]=="inactive"and properties["SubState"]=="dead"
             and properties["ControlGroup"]=="","unloaded unit must have no live service identity")
    else:need(result.returncode==0,"loaded service observation must succeed")
    candidates={Path("/sys/fs/cgroup/system.slice")/(unit+".service")}
    if properties["ControlGroup"]:
        rel=PurePosixPath(properties["ControlGroup"])
        need(rel.is_absolute()and ".."not in rel.parts and str(rel)==properties["ControlGroup"],"canonical observed service cgroup")
        need(rel.name==unit+".service","observed cgroup belongs to this exact run service")
        candidates.add(Path("/sys/fs/cgroup").joinpath(*rel.parts[1:]))
    return {"properties":properties,"groups":[group_empty(p)for p in sorted(candidates)],"quiescent":True}

def observe_services(run_id,attempt,audit,phase):
    need(phase in("before","after"),"explicit service observation phase")
    records=[];errors=[]
    for stage in STAGES:
        unit="heptatorch-current110-"+stage+"-"+run_id+"-"+attempt
        command=["/usr/bin/systemctl","show",unit]+["--property="+n for n in PROPERTIES]
        record={"stage":stage,"unit":unit,"argv":command,"quiescent":False}
        try:
            result=subprocess.run(command,capture_output=True,timeout=10,env={"PATH":"/usr/bin:/bin","LC_ALL":"C"})
            record.update(exit_code=result.returncode,
                stdout=put(audit,phase+"-"+stage+".systemctl.stdout",result.stdout),
                stderr=put(audit,phase+"-"+stage+".systemctl.stderr",result.stderr))
            record.update(service_state(unit,result))
        except BaseException:
            record["error"]=traceback.format_exc();errors.append(stage)
        records.append(record)
    return records,errors

def stage_records(root,data):
    rows=[]
    for stage in STAGES:
        directory=root/stage;report=directory/"REPORT.json"
        item={"stage":stage,"directory_exists":directory.exists(),"final_report_exists":report.exists()}
        launch={}
        for kind in("stdout","stderr","exit_code"):
            relative="service-launch-records/"+stage+"."+kind
            if relative in data["files"]:
                row=data["files"][relative]
                launch[kind]={"path":str(root/relative),**{k:row[k]for k in("bytes","sha256")}}
                if kind=="exit_code":
                    raw=(root/relative).read_bytes()
                    need(pin(raw)=={k:row[k]for k in("bytes","sha256")}
                         and re.fullmatch(rb"(?:0|[1-9][0-9]{0,2})\n",raw)and 0<=int(raw)<=255,
                         "complete observed shell exit status")
                    launch["observed_exit_code"]=int(raw)
        item["raw_service_launch"]=launch
        item["raw_service_launch_complete"]=all(k in launch for k in("stdout","stderr","exit_code"))
        if report.exists():
            raw=report.read_bytes();expected=data["files"][stage+"/REPORT.json"]
            need(pin(raw)=={k:expected[k]for k in("bytes","sha256")},"stage report belongs to complete raw inventory")
            item["report"]={"path":str(report),**pin(raw)}
            try:
                value=json.loads(raw);item["recorded_status"]=value.get("status")
                item["recorded_error"]=value.get("error")
                item["recorded_head"]=value.get("head")
            except BaseException:item["report_parse_error"]=traceback.format_exc()
        else:item["recorded_status"]="NO_FINAL_REPORT_PARTIAL_OR_NOT_STARTED"
        rows.append(item)
    return rows

def main(argv=None):
    parser=argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--root",type=Path,required=True);parser.add_argument("--repo",type=Path,required=True)
    for name in("head","run-id","run-attempt","job"):parser.add_argument("--"+name,required=True)
    args=parser.parse_args(argv)
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"isolated collector")
    root=plain(args.root);repo=plain(args.repo)
    need(re.fullmatch("[0-9a-f]{40}",args.head)and re.fullmatch("[1-9][0-9]*",args.run_id)
         and re.fullmatch("[1-9][0-9]*",args.run_attempt)and args.job=="capacity","actual independent workflow context")
    need(root.name=="heptatorch-current110-capacity-"+args.run_id+"-"+args.run_attempt
         and root!=repo and repo not in root.parents and root not in repo.parents,"exact independent artifact root")
    root.mkdir(parents=True,exist_ok=True)
    audit=root/AUDIT;need(not audit.exists()and not audit.is_symlink(),"create-only collector audit directory")
    audit.mkdir();start=time.monotonic();error=None
    report={"schema":"heptatorch.capacity-ci.complete-collection.v2","status":"FAIL_COLLECTION",
            "head":args.head,"run_id":args.run_id,"run_attempt":args.run_attempt,"job":args.job,
            "root":str(root),"artifact_includes_all_original_raw_bytes":True,
            "execution_origin":"new-independent-CI-capacity-artifact-collection",
            "native_qualification":None,"full_SOURCE_admission":None,"runtime_qualified":False,
            "H_original_job_completed":False,"collection_does_not_promote_stage_status":True}
    put(audit,"START.json",encode(report))
    try:
        actual_head=subprocess.check_output(["/usr/bin/git","-C",str(repo),"rev-parse","HEAD"],timeout=10,
            env={"PATH":"/usr/bin:/bin","LC_ALL":"C"}).decode().strip()
        need(actual_head==args.head,"collector same actual checkout head")
        own=Path(__file__);relative=own.relative_to(repo).as_posix();raw=own.read_bytes()
        committed=subprocess.check_output(["/usr/bin/git","--no-replace-objects","-C",str(repo),"cat-file","blob",args.head+":"+relative],
            timeout=10,env={"PATH":"/usr/bin:/bin","LC_ALL":"C"})
        need(committed==raw,"collector complete committed source")
        report["controller"]={"path":str(own),**pin(raw)}
        services,errors=observe_services(args.run_id,args.run_attempt,audit,"before")
        report["service_observations_before"]=put(audit,"SERVICE_OBSERVATIONS_BEFORE.json",encode(services))
        report["service_observation_errors_before"]=errors
        data=inventory(root)
        report["complete_inventory"]=put(audit,"COMPLETE_ARTIFACT_INVENTORY.json",encode(data))
        report["file_count"]=data["file_count"];report["total_bytes"]=data["total_bytes"]
        report["stages"]=stage_records(root,data)
        services_after,errors_after=observe_services(args.run_id,args.run_attempt,audit,"after")
        report["service_observations_after"]=put(audit,"SERVICE_OBSERVATIONS_AFTER.json",encode(services_after))
        report["service_observation_errors_after"]=errors_after
        need(snapshot(root)=={"files":{n:r["version_after"]for n,r in data["files"].items()},
                              "directories":data["directories"]},"complete artifact versions stable after service observations")
        need(not errors and not errors_after,"all independent services must be quiescent for complete custody")
        report["status"]="PASS_COMPLETE_QUIESCENT_ARTIFACT_CUSTODY_ONLY"
    except BaseException:error=traceback.format_exc();report["error"]=error
    report["elapsed_seconds"]=time.monotonic()-start
    row=put(audit,"REPORT.json",encode(report))
    print(json.dumps({"status":report["status"],"report":row,"runtime_qualified":False},sort_keys=True))
    if error:print(error,file=sys.stderr)
    return 1 if error else 0

if __name__=="__main__":raise SystemExit(main())
