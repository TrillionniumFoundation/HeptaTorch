#!/usr/bin/env python3
"""Read-only independent verification of all archived main2303 cold artifacts."""
import base64
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import stat
import sys
import tarfile

def need(ok, message):
    if not ok:
        raise ValueError(message)

def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                git_blob_sha1=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest())

def pinned(raw, pin, label):
    result=identity(raw)
    for key in ("bytes","sha256","git_blob_sha1"):
        if key in pin:
            need(result[key]==pin[key],label+" "+key)
    return result

def physical(s):
    return [s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink]

def read(path):
    before=path.lstat()
    need(stat.S_ISREG(before.st_mode) and not path.is_symlink() and before.st_nlink==1,
         "ordinary single-link input "+str(path))
    raw=path.read_bytes()
    need(physical(before)==physical(path.lstat()) and len(raw)==before.st_size,
         "stable complete input "+str(path))
    return raw,dict(path=str(path),physical=physical(before),**identity(raw))

def main():
    original=Path(sys.argv[1]).resolve(strict=True)
    master_raw,master_read=read(Path(sys.argv[2]))
    expected=json.loads(master_raw)
    output=Path(sys.argv[3])
    need(not output.exists(),"fresh ROOT report")
    manifest_raw,manifest_read=read(original/"own-cold-complete-manifest.json")
    pinned(manifest_raw,expected["small_whole_originals"]["own-cold-complete-manifest.json"],"complete manifest")
    manifest=json.loads(manifest_raw)
    archive_raw,archive_read=read(original/"own-cold-complete.tar.xz")
    pinned(archive_raw,expected["archive"],"whole original archive")
    parts=[]
    joined=bytearray()
    for name,pin in sorted(expected["archive_parts"].items(),key=lambda row:row[1]["offset"]):
        need(pin["offset"]==len(joined),"contiguous transport")
        raw,observed=read(original/"immutable-transport"/name)
        pinned(raw,pin,"complete transport part "+name)
        joined.extend(raw)
        parts.append(observed)
    pinned(bytes(joined),expected["encoded"],"complete base64 transport")
    reconstructed=base64.b64decode(joined,validate=True)
    need(reconstructed==archive_raw,"all remote-pinned parts reconstruct exact archive")
    payloads={}
    tar_records={}
    with tarfile.open(fileobj=io.BytesIO(archive_raw),mode="r:xz") as tf:
        members=tf.getmembers()
        need(len(members)==manifest["files"]==213,"complete 213-member census")
        for member in members:
            name=member.name
            safe=PurePosixPath(name)
            need(member.isfile() and not safe.is_absolute() and ".." not in safe.parts
                 and "." not in safe.parts and name not in payloads
                 and name in manifest["members"],"unique ordinary archive member "+name)
            stream=tf.extractfile(member)
            need(stream is not None,"complete archive stream")
            raw=stream.read()
            pin=manifest["members"][name]
            p=pinned(raw,pin,"whole member "+name)
            need(len(raw)==member.size==pin["bytes"] and member.mode==pin["mode"],
                 "complete member bytes and mode "+name)
            payloads[name]=raw
            tar_records[name]=dict(**p,mode=member.mode,mtime=member.mtime,
                                   pax_headers=member.pax_headers)
    need(set(payloads)==set(manifest["members"]),"all original members present exactly once")
    need(sum(map(len,payloads.values()))==manifest["bytes"]==70849796,"complete archive body bytes")
    for name,pin in expected["small_whole_originals"].items():
        if name=="own-cold-complete-manifest.json":
            continue
        pinned(payloads[name],pin,"separate original complete body "+name)
    report=json.loads(payloads["own-cold-v1/report.json"])
    build=json.loads(payloads["own-cold-v1/native/build.json"])
    runner=json.loads(payloads["cold-process-v1/runner.json"])
    binding=report["actual_artifact_binding"]
    need(len(binding["artifacts"])==132 and binding["units"]==42 and binding["functions"]==2303,
         "whole original artifact binding census")
    artifact_rows={}
    for name,pin in binding["artifacts"].items():
        key="own-cold-v1/native/"+name
        artifact_rows[name]=pinned(payloads[key],pin,"original bound artifact "+name)
    need(report["source_functions"]==build["functions"]==2303
         and report["source_units"]==build["units_planned"]==42
         and report["tool_processes"]==len(build["processes"])==43
         and len(build["units"])==42 and report["complete_artifacts"]==132,
         "source/build/reader populations")
    pinned(payloads["own-cold-v1/native/runtime.hepta"],expected["source"],"own exact HIA source")
    pinned(payloads["own-cold-v1/native/heptatorch"],expected["actual"]["native"],"own actual ELF")
    pinned(payloads["own-cold-v1/native/build.json"],report["build_report"],"whole build receipt")
    need(build["objects_reused"] is False and build["link_exit"]==0
         and build["all_inputs_unchanged"] is True
         and build["compiler_sha256"]==expected["compiler_sha256"]
         and build["linker_sha256"]==expected["linker_sha256"]
         and build["limits"]==expected["resource_limits"],"actual independent tool identity and limits")
    process_rows=[]
    names=set()
    for proc in build["processes"]:
        name=proc["name"]
        need(name not in names,"unique process "+name)
        names.add(name)
        need(proc["started"] is True and proc["exit_code"]==0
             and proc["stdout_EOF"] is True and proc["stderr_EOF"] is True,
             "actual terminal process "+name)
        if name=="link":
            in_name="link.request.bin"; out_name="heptatorch"; err_name="link.stderr"
        else:
            in_name=name+".hepta"; out_name=name+".o"; err_name=name+".stderr"
        for role,member in (("input",in_name),("stdout",out_name),("stderr",err_name)):
            raw=payloads["own-cold-v1/native/"+member]
            need(len(raw)==proc[role+"_bytes"]
                 and hashlib.sha256(raw).hexdigest()==proc[role+"_sha256"],
                 "complete process "+role+" "+name)
        process_rows.append(proc)
    need("link" in names and len(names)==43,"all 42 compiler processes and one link")
    need(runner["exit_code"]==0 and runner["stdout_EOF"] is True and runner["stderr_EOF"] is True
         and runner["forced_cleanup"] is False and runner["cleanup_errors"]==[],
         "original supervised outer process")
    for role in ("stdout","stderr"):
        raw=payloads["cold-process-v1/runner."+role]
        need(len(raw)==runner[role+"_bytes"] and hashlib.sha256(raw).hexdigest()==runner[role+"_sha256"],
             "whole original supervisor stream "+role)
    need(report["result_executable_executed"] is False and report["runtime_qualified"] is False
         and report["torch_executed"] is False and build["full_pytorch_rewrite_complete"] is False,
         "build-only original stage boundary")
    result=dict(schema="heptatorch.root-complete-main2303-cold-archive-readback.v738",
        status="PASS_COMPLETE_ORIGINAL_ARCHIVE_AND_ALL_PROCESS_ARTIFACT_RELATIONSHIPS",
        master_read=master_read,archive=archive_read,manifest=manifest_read,
        original_parts=parts,archive_members=tar_records,complete_member_count=len(payloads),
        complete_member_bytes=sum(map(len,payloads.values())),all132_bound_artifacts=artifact_rows,
        all43_original_processes=process_rows,original_outer_process=runner,
        source=expected["source"],native=expected["actual"]["native"],
        remote_pinned_transport_reconstructs_exact_archive=True,
        all_original_stream_input_and_output_bytes_checked=True,
        original_manifest_physical_fields_retained_without_claiming_new_inodes=True,
        actual_root_compiler_execution=False,actual_root_native_execution=False,
        actual_root_Torch_execution=False,full_contract_qualification_transferred=False)
    output.write_text(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+"\n")
    print(json.dumps(dict(status=result["status"],report=identity(output.read_bytes()),
        members=len(payloads),member_bytes=result["complete_member_bytes"],
        artifacts=len(artifact_rows),processes=len(process_rows)),sort_keys=True))
if __name__=="__main__":
    main()

