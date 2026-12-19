#!/usr/bin/env python3
"""Receive one fixed successful Bool0 receipt ZIP using two explicit bounded blob transports."""
import argparse
import ast
import base64
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import sys
import traceback
import types
import urllib.error
import urllib.request

HERE = Path(__file__).resolve(strict=True).parent
ROOT = HERE.parents[1]
SCHEMA = "heptatorch.bool25-window0-receipt-zip-relay"
PHYSICAL = ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink")

class RelayRefusal(Exception):
    pass

def need(ok, reason):
    if not ok:
        raise RelayRefusal(reason)

def identity(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())

def canonical(value):
    return json.dumps(value,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode("utf-8")

def parse(raw):
    def pairs(items):
        result={}
        for key,value in items:
            need(key not in result,"duplicate JSON key")
            result[key]=value
        return result
    return json.loads(raw.decode("utf-8"),object_pairs_hook=pairs,
        parse_constant=lambda value: (_ for _ in ()).throw(RelayRefusal("nonfinite JSON constant")))

def stable(path,expected=None):
    path=Path(path)
    need(path.is_absolute() and path.resolve(strict=True)==path,"canonical whole input path")
    a=path.lstat()
    need(stat.S_ISREG(a.st_mode) and a.st_nlink==1,"ordinary independent input")
    fact={k:str(getattr(a,k)) for k in PHYSICAL}
    with path.open("rb") as stream:
        need({k:str(getattr(os.fstat(stream.fileno()),k)) for k in PHYSICAL}==fact,"whole input descriptor identity")
        raw=stream.read()
        need({k:str(getattr(os.fstat(stream.fileno()),k)) for k in PHYSICAL}==fact,"whole input stable through EOF")
    need({k:str(getattr(path.lstat(),k)) for k in PHYSICAL}==fact and len(raw)==a.st_size,"whole input stable after EOF")
    if expected is not None:
        need(identity(raw)==expected,"complete input bytes and SHA")
    return raw,fact

def write(path,raw):
    path.parent.mkdir(parents=True,exist_ok=True)
    need(not path.exists() and not path.is_symlink(),"new complete output only")
    with path.open("xb") as stream:
        stream.write(raw)
    need(stable(path,identity(raw))[0]==raw,"entire output readback")

def dump(path,value):
    write(path,canonical(value)+b"\n")

def module(path,raw,name):
    ast.parse(raw,filename=str(path))
    result=types.ModuleType(name)
    result.__file__=str(path)
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),result.__dict__)
    return result

def source_admission(expected_lock,output):
    need(__debug__ and not sys.flags.optimize and sys.flags.isolated and sys.flags.no_site
         and sys.flags.dont_write_bytecode and sys.version_info[:2]==(3,12),"CPython3.12 -I -S -B")
    lockraw,lockphys=stable(HERE/"source-lock.json")
    need(identity(lockraw)["sha256"]==expected_lock,"whole independently pinned source lock")
    lock=parse(lockraw)
    need(lock["schema"]==SCHEMA+".source-lock.v1","exact relay source lock")
    sources,records={},{}
    for name,pin in lock["files"].items():
        need(str(PurePosixPath(name))==name and not PurePosixPath(name).is_absolute()
             and ".." not in PurePosixPath(name).parts,"fixed source relative path")
        raw,physical=stable(HERE/name,pin)
        sources[name]=raw
        records[name]=dict(identity=pin,physical=physical)
        if name.endswith(".py"):
            ast.parse(raw,filename=name)
            compile(raw,name,"exec",dont_inherit=True,optimize=0)
    contract=parse(sources["relay-contract.json"])
    need(contract["schema"]==SCHEMA+".contract.v1" and len(contract["windows"])==1
         and contract["windows"][0]["index"]==0 and len(contract["transport_partitions"])==2
         and [p["index"] for p in contract["transport_partitions"]]==[0,1],
         "only fixed successful original Bool0; two separate new transport partitions")
    wf,wfphys=stable(ROOT/contract["workflow_path"])
    need(os.environ["GITHUB_REPOSITORY"]==contract["repository"] and re.fullmatch("[0-9a-f]{40}",os.environ["GITHUB_SHA"]),
         "same repository current official execution context")
    Z=module(HERE/"original_zip_receiver.py",sources["original_zip_receiver.py"],"fixed_original_receipt_ZIP_reader")
    D=module(HERE/"original_download.py",sources["original_download.py"],"fixed_original_artifact_download")
    proof=dict(schema=SCHEMA+".source-admission.v1",status="PASS_COMPLETE_RELAY_SOURCE_ONLY",
        complete_sources=records,source_lock=dict(identity=identity(lockraw),physical=lockphys),
        complete_current_workflow=dict(path=contract["workflow_path"],identity=identity(wf),physical=wfphys),
        actual_context={k:os.environ.get(k) for k in ("GITHUB_REPOSITORY","GITHUB_SHA","GITHUB_RUN_ID","GITHUB_RUN_ATTEMPT","GITHUB_JOB","GITHUB_WORKFLOW_REF")},
        original_ZIP_reader_unchanged=True,original_downloader_unchanged=True,
        archived_code_executed=False,native_executed=False,Torch_executed=False,qualification="HOLD")
    dump(output/"source-admission.json",proof)
    return contract,Z,D,sources,records,dict(lock=(lockraw,lockphys),workflow=(wf,wfphys))

def source_finish(contract,records,extra):
    for name,row in records.items():
        need(stable(HERE/name,row["identity"])[1]==row["physical"],"all complete source inputs physically unchanged")
    need(stable(HERE/"source-lock.json")==extra["lock"] and stable(ROOT/contract["workflow_path"])==extra["workflow"],
         "whole source lock/workflow unchanged through relay")

def official(D,contract,token,directory):
    directory.mkdir(parents=True,exist_ok=False)
    run_id=str(contract["receipt_run"])
    documents={}
    for name,suffix in (("run","/actions/runs/"+run_id),
        ("jobs","/actions/runs/"+run_id+"/attempts/1/jobs?per_page=100"),
        ("artifacts","/actions/runs/"+run_id+"/artifacts?per_page=100")):
        documents[name]=D.api_json(contract,suffix,token,directory/(name+".json"))
    run=documents["run"]
    need(run["id"]==contract["receipt_run"] and run["run_attempt"]==1
         and run["head_sha"]==contract["receipt_head"] and run["head_branch"]==contract["receipt_branch"]
         and run["path"]==contract["receipt_workflow_path"] and run["event"]=="push"
         and run["repository"]["id"]==contract["repository_id"]
         and run["repository"]["full_name"]==contract["repository"]
         and run["workflow_id"]==contract["receipt_workflow_id"]
         and run["status"]=="completed" and run["conclusion"]==contract["receipt_run_conclusion"]=="success",
         "exact successful original receipt run/head/attempt/workflow/repository")
    jobs,artifacts=documents["jobs"],documents["artifacts"]
    need(jobs["total_count"]==len(jobs["jobs"])<=contract["limits"]["maximum_official_rows"]
         and artifacts["total_count"]==len(artifacts["artifacts"])<=contract["limits"]["maximum_official_rows"],
         "complete bounded official lists without omitted pages")
    need(len({j["id"] for j in jobs["jobs"]})==len(jobs["jobs"])
         and len({a["id"] for a in artifacts["artifacts"]})==len(artifacts["artifacts"]),"unique complete official rows")
    selected={}
    for window in contract["windows"]:
        job=next((j for j in jobs["jobs"] if j["id"]==window["job_id"]),None)
        artifact=next((a for a in artifacts["artifacts"] if a["id"]==window["artifact_id"]),None)
        need(job==window["complete_fixed_job"] and artifact==window["complete_fixed_artifact"],
             "entire immutable original selected job and artifact metadata")
        need(job["status"]=="completed" and job["conclusion"]=="success"
             and all(s["status"]=="completed" and s["conclusion"]=="success" for s in job["steps"]),
             "every complete original Bool0 job step successful; original noncontinuous ordinals retained")
        need(artifact["expired"] is False and artifact["size_in_bytes"]==window["zip"]["bytes"]
             and artifact["digest"]=="sha256:"+window["zip"]["sha256"],"fixed whole artifact extent/digest")
        selected[str(window["index"])]=dict(job=job,artifact=artifact)
    fixed_run={k:run[k] for k in ("id","run_attempt","head_sha","head_branch","workflow_id","path","event")}
    return dict(run=fixed_run,selected=selected)

def receipt_member_within_limit(contract,name,fact):
    if fact["bytes"]<=contract["limits"]["maximum_receipt_member_bytes"]:
        return True
    return (contract["fixed_receipt_member_exceptions_manifest"]==contract["original_body_source"]["manifest"]
            and contract["fixed_receipt_member_exceptions"].get(name)==fact)

def expected_receipt(contract,body,basis,original_diagnostic,window):
    plan=body["two_window_export"]
    need(basis["schema"]=="heptatorch.bool25.application-archive-receive.complete-export.v1"
         and basis["status"]=="COMPLETE_BOOL25_APPLICATION_REPORT_BYTE_EXPORT_PLAN"
         and basis["limits"]==body["limits"]==contract["original_body_limits"],
         "complete immutable original failed global inventory and unchanged old budgets")
    need(basis["file_count"]==len(basis["files"])==206
         and [r["ordinal"] for r in basis["files"]]==list(range(206))
         and len(basis["selected_original_members"])==187,
         "complete original206 global file order and187 selected original files")
    need(original_diagnostic["status"]=="ORIGINAL_BOOL25_EXPORT_BOUND_FAILURE_PRESERVED"
         and original_diagnostic["complete_inventory"]==plan["complete_original_failed_inventory"]
         and original_diagnostic["failed_bounds"]==["encoded_characters"]
         and original_diagnostic["complete_bounds"]==dict(encoded_characters=False,total_export_bytes=True)
         and original_diagnostic["total_encoded_characters"]==41244248>33554432
         and original_diagnostic["original_limits"]==body["limits"]
         and original_diagnostic["original_report_payload_emitted"] is False
         and original_diagnostic["original_acceptance_changed"] is False,
         "the actual earlier global encoded failure remains a failure")
    need(contract["original_failed_global_inventory"]==plan["complete_original_failed_inventory"]
         and contract["original_failed_global_diagnostic"]==plan["complete_original_failed_diagnostic"],
         "all complete original global failure input pins")
    for key,value in (("original_run",body["run_id"]),("original_job",body["job_id"]),
        ("original_head",body["run_head"]),("original_artifact",body["artifact_id"]),
        ("whole_original_ZIP",body["zip"]),("whole_original_XZ",body["archive"]),
        ("whole_original_manifest",body["manifest"])):
        need(basis[key]==value,"whole historical original application binding: "+key)
    need(window["index"]==0 and plan["windows"]==[dict(index=0,start=0,end=188),dict(index=1,start=188,end=206)]
         and window["original_selection"]==plan["windows"][0],"fixed first original whole-file window")
    names=[r["path"] for r in basis["files"]]
    selected=basis["selected_original_members"]
    need(names[:19]==contract["expected_original_metadata"]
         and names[19:]==["selected/"+name for name in selected]
         and names==list(dict.fromkeys(names)) and selected==sorted(set(selected)),
         "all19 current local reports and187 original selected files have precise paths")
    exception=body["exact_original_member_size_exception"]
    need(contract["fixed_receipt_member_exceptions_manifest"]==exception["manifest"]==body["manifest"]
         and contract["fixed_receipt_member_exceptions"]=={"selected/"+exception["path"]:exception["identity"]},
         "only the original Bool application report manifest/path/full-identity exception")
    known={"complete-original-manifest.json":body["manifest"],"original-checksums.json":body["checksums"]}
    known.update({r["path"]:r["identity"] for r in basis["files"] if r["path"].startswith("selected/")})
    need(len(known)==189 and all(receipt_member_within_limit(contract,n,p) for n,p in known.items()),
         "all189 preknown complete original identities, including all binary process records")
    allnames=names+["export-inventory.json","result.json","workflow-context.json"]
    need(len(names)==window["expected_all_original_files"]==206
         and window["expected_export_files"]==188 and len(allnames)==window["expected_receipt_members"]==209,
         "exact full receiptZIP population includes the always workflow context")
    return allnames,names,known,plan["windows"][0]

def directory_report(raw,rows,geometry,window,readback=None):
    full=[]
    for row in rows:
        # Complete raw headers preserve every scalar and every unknown extra/comment byte.
        record={k:row[k] for k in ("name","central_index","central_offset","central_bytes",
            "local","data_start","data_end","complete_local_extent","compressed","expanded",
            "crc32","method","flags","mode","external_attributes")}
        record.update(original_name_bytes_base64=base64.b64encode(row["name_raw"]).decode("ascii"),
            complete_central_header_base64=base64.b64encode(raw[row["central_offset"]:row["central_offset"]+row["central_bytes"]]).decode("ascii"),
            complete_local_header_base64=base64.b64encode(raw[row["local"]:row["data_start"]]).decode("ascii"),
            complete_descriptor_base64=base64.b64encode(raw[row["data_end"]:row["local"]+row["complete_local_extent"]]).decode("ascii"))
        if readback is not None:
            record["complete_uncompressed_identity"]=readback["complete_members"][row["name"]]["identity"]
        full.append(record)
    return dict(schema=SCHEMA+".complete-original-ZIP-structure.v1",window_index=window["index"],
        receipt_artifact=window["artifact_id"],whole_ZIP=identity(raw),geometry=geometry,
        complete_central_order=full,complete_final_records_base64=base64.b64encode(raw[geometry["central_end"]:]).decode("ascii"),
        complete_member_count=len(rows),complete_expanded_bytes=sum(r["expanded"] for r in rows),
        method_counts={str(m):sum(r["method"]==m for r in rows) for m in sorted({r["method"] for r in rows})},
        actual_CRC32_and_full_SHA_verified=readback is not None,
        all_original_name_extra_comment_and_header_bytes_preserved=True,
        archived_code_executed=False,native_executed=False,Torch_executed=False,qualification="HOLD")

def verify_original_parts(raw,parts,limits):
    expected=max(1,(len(raw)+limits["maximum_part_bytes"]-1)//limits["maximum_part_bytes"])
    need(len(parts)==expected,"complete original part census")
    offset=0
    for index,row in enumerate(parts):
        end=min(len(raw),offset+limits["maximum_part_bytes"])
        need(row["index"]==index and row["start"]==offset and row["end"]==end
             and row["identity"]==identity(raw[offset:end]),"all original part raw intervals and full identities")
        need(row["encoded_characters"]==4*((row["compressed_identity"]["bytes"]+2)//3)
             and row["chunk_count"]==(row["encoded_characters"]+limits["chunk_characters"]-1)//limits["chunk_characters"],
             "original encoded length/chunk metadata preserved")
        offset=end
    need(offset==len(raw),"original part intervals through whole EOF")

def verify_original_inventory(contract,body,window,old_window,names,readback,member_root,sources):
    rows=readback["complete_members"]
    def original(name):
        return stable(member_root/name,rows[name]["identity"])[0]
    inventory_raw=original("export-inventory.json")
    result_raw=original("result.json")
    context_raw=original("workflow-context.json")
    inventory,result,context=map(parse,(inventory_raw,result_raw,context_raw))
    basis_raw=sources["original-failed-export-inventory.json"]
    diagnostic_raw=sources["original-transport-bound-diagnostic.json"]
    basis=parse(basis_raw)
    need(identity(basis_raw)==body["two_window_export"]["complete_original_failed_inventory"]
         and identity(diagnostic_raw)==body["two_window_export"]["complete_original_failed_diagnostic"],
         "whole prior global failure sources remain exact")
    need(inventory["schema"]=="heptatorch.bool25.application-archive-receive.window-export.v1"
         and inventory["status"]=="COMPLETE_BOOL25_APPLICATION_REPORT_WINDOW_BYTE_EXPORT_PLAN"
         and inventory["window_index"]==0 and inventory["window"]==old_window
         and inventory["window_count"]==2 and inventory["whole_file_count"]==206,
         "complete actual first original export-window inventory")
    for obj in (inventory,result):
        for key,value in (("original_run",body["run_id"]),("original_job",body["job_id"]),
            ("original_head",body["run_head"]),("original_artifact",body["artifact_id"]),
            ("whole_original_ZIP",body["zip"]),("whole_original_XZ",body["archive"]),
            ("whole_original_manifest",body["manifest"])):
            need(obj[key]==value,"complete original application identity: "+key)
        need(obj["native_executed"] is False and obj["Torch_executed"] is False
             and obj["compiler_executed"] is False and obj["archived_code_executed"] is False
             and obj["qualification"]=="HOLD","original receipt did not rerun or qualify an application")
    need(inventory["original_attempt"]==1 and inventory["original_archive_member_count"]==body["original_file_count"]
         and inventory["limits"]==body["limits"] and inventory["original_reports_truncated"] is False
         and inventory["original_bytes_changed"] is False,"all original inventory bounds/counts and complete bytes")
    need(inventory["original_failed_global_inventory"]==identity(basis_raw)
         and inventory["original_failed_global_diagnostic"]==identity(diagnostic_raw)
         and inventory["original_global_failure_reclassified"] is False
         and inventory["all187_original_files_revalidated"] is True
         and inventory["current_window_inventory_measured"] is True
         and inventory["complete_original_order"]==names,
         "all206 paths and original global failure retained in measured current inventory")
    need(inventory["selected_original_members"]==basis["selected_original_members"]
         and len(inventory["selected_original_members"])==187,"complete original187 selection")
    files=inventory["files"]
    need(len(files)==inventory["file_count"]==188 and [r["path"] for r in files]==names[:188],
         "exact first188 complete files, not a truncated part of a file")
    total=0
    file_encoded=0
    prefix="bool25-application-report-receive/window-0/"
    for ordinal,row in enumerate(files):
        need(row["ordinal"]==ordinal and row["identity"]==rows[row["path"]]["identity"]
             and row["complete_original_bytes_preserved"] is True and row["byte_encoding"]=="raw",
             "each full actual exported member matches its measured current inventory")
        need(set(row["physical"])==set(PHYSICAL) and all(isinstance(v,str) for v in row["physical"].values()),
             "all historical receiving physical fields retained as historical data")
        raw=original(row["path"])
        need(row["part_count"]==len(row["parts"]),"complete original per-file part count")
        verify_original_parts(raw,row["parts"],body["limits"])
        need(all(p["member"]==prefix+"files/"+("%04d"%ordinal)+"/part-"+("%04d"%i)+".bin"
                 for i,p in enumerate(row["parts"])),"exact original whole-file ordinal and part path")
        total+=len(raw)
        file_encoded+=sum(p["encoded_characters"] for p in row["parts"])
    need(total==inventory["complete_bytes"],"complete actual first-window raw report census")
    # Every job's original archive stage saved all187 originals, including the18 files
    # outside this job's emitted window. Their complete original byte pins are required.
    original_selected={r["path"]:r["identity"] for r in basis["files"] if r["path"].startswith("selected/")}
    need(len(original_selected)==187 and all(rows[n]["identity"]==p for n,p in original_selected.items()),
         "all187 original whole reports and binaries are present, not only the169 in this emitted window")
    need(all(n.startswith("selected/") and rows[n]["identity"]==original_selected[n] for n in names[188:]),
         "all18 remaining original selected files received in full from the receipt ZIP")
    saved=parse(original("complete-selected-file-readback.json"))
    need(set(saved)==set(basis["selected_original_members"]),"whole187 saved-file original binding map")
    for name,row in saved.items():
        need(row["identity"]==rows["selected/"+name]["identity"]
             and row["entire_original_TAR_member_bytes_equal"] is True
             and set(row["current_transport_physical"])==set(PHYSICAL)
             and all(isinstance(v,str) for v in row["current_transport_physical"].values()),
             "complete original saved report identity and historical physical fields: "+name)
    need(result["schema"]=="heptatorch.bool25.application-archive-receive.result.v1"
         and result["status"]=="PASS_COMPLETE_ORIGINAL_BOOL25_WINDOW_BYTES_ONLY"
         and result["window_index"]==0 and result["whole_report_windows_required"]==2 and "failure" not in result,
         "complete original successful Bool0 receiving result")
    need(result["original_global_failure_reclassified"] is False
         and result["original_failure_reclassified"] is False
         and result["original_qualification_recomputed"] is False
         and result["actual_native_ELF_bytes_exported"] is False,
         "original failures and numerical/image boundaries remain unchanged")
    need(result["original_reported_application_status"]==body["original_bounded_status"]
         and result["original_reported_bounded_qualification"]==body["original_bounded_qualification"]
         and result["complete_original_archive_members"]==body["original_file_count"]
         and result["complete_original_archive_file_bytes"]==body["original_file_bytes"],
         "original bounded application report and whole archive census retained")
    xz=parse(original("complete-XZ-readback.json"))
    need(result["whole_decoded_original_TAR"]==xz["expanded"],"original complete decoded TAR identity cross-binding")
    exported=result["complete_export"]
    need(exported["inventory"]==identity(inventory_raw)
         and exported["window_index"]==0 and exported["window"]==old_window
         and exported["whole_file_count"]==206 and exported["window_count"]==2
         and exported["original_global_failure_reclassified"] is False
         and exported["complete_files"]==188 and exported["complete_original_selected_files"]==187
         and exported["complete_bytes"]==total
         and exported["complete_parts"]==sum(r["part_count"] for r in files),
         "complete original actual export result equals the full window inventory")
    need(len(inventory_raw)<=body["limits"]["maximum_part_bytes"]
         and total+len(inventory_raw)<=body["limits"]["maximum_total_export_bytes"]
         and type(exported["encoded_characters"]) is int
         and file_encoded<exported["encoded_characters"]<=body["limits"]["maximum_encoded_characters"]
         and (exported["encoded_characters"]-file_encoded)%4==0,
         "complete original separately bounded successful export; no prior global PASS inferred")
    controls=parse(original("source-admission/controls.json"))
    source=parse(original("source-admission/report.json"))
    need(source["schema"]=="heptatorch.bool25.application-archive-receive.source-admission.v1"
         and source["status"]=="PASS_FIXED_BOOL25_APPLICATION_RECEIVER_SOURCE_ONLY"
         and source["source_lock"]==contract["original_source_lock"]
         and source["current_head"]==contract["receipt_head"] and source["current_run"]==contract["receipt_run"]
         and source["current_attempt"]==1 and source["complete_parser_controls"]==controls,
         "whole original source/controls reports bind this exact receipt execution")
    inputs=source["complete_fixed_inputs"]
    need(set(inputs)==set(contract["complete_original_locked_inputs"]),"all15 complete original receiving source inputs")
    for name,pin in contract["complete_original_locked_inputs"].items():
        need(inputs[name]["identity"]==pin and set(inputs[name]["physical"])==set(PHYSICAL),
             "entire actual original receiving source identity: "+name)
    for key,value in (("original_run",body["run_id"]),("original_head",body["run_head"]),
        ("original_job",body["job_id"]),("original_attempt",1)):
        need(source[key]==value,"source report original application tuple: "+key)
    need(source["native_executed"] is False and source["Torch_executed"] is False
         and source["archived_code_executed"] is False and source["qualification"]=="HOLD",
         "original source controls do not grant application qualification")
    expected_context=dict(GITHUB_REPOSITORY=contract["repository"],GITHUB_SHA=contract["receipt_head"],
        GITHUB_REF="refs/heads/"+contract["receipt_branch"],GITHUB_RUN_ID=str(contract["receipt_run"]),
        GITHUB_RUN_ATTEMPT="1",GITHUB_JOB=contract["original_workflow_job_key"],
        GITHUB_WORKFLOW_REF=contract["repository"]+"/"+contract["receipt_workflow_path"]+"@refs/heads/"+contract["receipt_branch"])
    need(context["schema"]=="heptatorch.bool25.application-report-receiver.workflow-context.v1"
         and context["window_index"]==0 and context["whole_report_windows_required"]==2
         and context["official_context"]==expected_context and context["result_exists"] is True
         and context["original_global_failure_reclassified"] is False
         and context["native_executed"] is False and context["Torch_executed"] is False
         and context["archived_code_executed"] is False and context["qualification"]=="HOLD",
         "whole always-produced workflow context is the exact original successful Bool0 job")
    proof=dict(schema=SCHEMA+".complete-original-receipt-inventory-proof.v1",
        status="PASS_ALL209_ORIGINAL_RECEIPT_MEMBER_BYTES_AND_RECORDED_EXPORT_BINDINGS",
        receipt_window=0,receipt_artifact=window["artifact_id"],whole_receipt_ZIP=window["zip"],
        current_original_window_inventory=identity(inventory_raw),current_original_result=identity(result_raw),
        current_original_workflow_context=identity(context_raw),complete_original_report_file_count=206,
        complete_original_selected_report_count=187,original_emitted_window_file_count=188,
        remaining_original_whole_files_received=18,complete_actual_window_raw_bytes=total,
        complete_actual_window_encoded_characters=exported["encoded_characters"],
        original_global_encoded_characters=41244248,original_global_encoded_limit=33554432,
        original_global_failure_reclassified=False,historical_physical_rows_not_reused_as_current=True,
        original_dedicated_job_log_received=False,original_window1_received=False,
        original_application_qualification_recomputed=False,native_executed=False,Torch_executed=False,
        archived_code_executed=False,qualification="HOLD_COMPLETE_INDEPENDENT_HOST_AND_APPLICATION_ADMISSION")
    return {"original-window-inventory.json":inventory_raw,"original-result.json":result_raw,
            "original-workflow-context.json":context_raw,"original-failed-global-inventory.json":basis_raw,
            "original-failed-global-diagnostic.json":diagnostic_raw},proof

def git_sha(raw):
    return hashlib.sha1(b"blob "+str(len(raw)).encode("ascii")+b"\0"+raw).hexdigest()

def prepare_payload(output,name,raw,encoding,meaning):
    need(name and str(PurePosixPath(name))==name and not PurePosixPath(name).is_absolute()
         and ".." not in PurePosixPath(name).parts,"new payload name")
    raw.decode("utf-8","strict")
    path=output/"payloads"/name
    write(path,raw)
    _,physical=stable(path,identity(raw))
    return dict(name=name,blob_sha=git_sha(raw),identity=identity(raw),encoding=encoding,
                meaning=meaning,current_payload_physical=physical)

def git_json(D,contract,token,method,suffix,body=None,maximum=1048576):
    need((method=="POST" and suffix=="/git/blobs" and body is not None)
         or (method=="GET" and re.fullmatch(r"/git/blobs/[0-9a-f]{40}",suffix) and body is None),
         "only immutable same-repository blob creation and full readback")
    url="https://api.github.com/repos/"+contract["repository"]+suffix
    request=urllib.request.Request(url,data=canonical(body) if body is not None else None,method=method,headers={
        "Authorization":"Bearer "+token,"Accept":"application/vnd.github+json",
        "X-GitHub-Api-Version":"2022-11-28","Content-Type":"application/json",
        "User-Agent":"HeptaTorch-fixed-receipt-blob-relay"})
    with urllib.request.build_opener(D.NoRedirect).open(request,timeout=180) as response:
        need(response.status==(201 if method=="POST" else 200),"complete Git blob API response")
        raw=response.read(maximum+1)
        need(len(raw)<=maximum and not response.read(1),"complete bounded Git JSON response EOF")
    return parse(raw)

def create_readback_blob(D,contract,token,raw,expected):
    need(identity(raw)==expected["identity"] and git_sha(raw)==expected["blob_sha"],"planned complete payload identity")
    made=git_json(D,contract,token,"POST","/git/blobs",dict(content=raw.decode("utf-8"),encoding="utf-8"))
    need(made["sha"]==expected["blob_sha"],"actual Git SHA1 matches whole planned content")
    received=git_json(D,contract,token,"GET","/git/blobs/"+made["sha"],
        maximum=4*((len(raw)+2)//3)+(1<<20))
    need(received["sha"]==made["sha"] and received["size"]==len(raw) and received["encoding"]=="base64",
         "whole remote blob metadata")
    text=received["content"]
    need(isinstance(text,str) and re.fullmatch(r"[A-Za-z0-9+/=\r\n]*",text),"only exact Git base64 alphabet")
    compact=text.replace("\r","").replace("\n","")
    back=base64.b64decode(compact,validate=True)
    need(base64.b64encode(back).decode("ascii")==compact and back==raw and identity(back)==expected["identity"]
         and git_sha(back)==made["sha"],"complete remote decoded byte equality/SHA256/GitSHA1")
    return dict(name=expected["name"],blob_sha=made["sha"],identity=expected["identity"],
                complete_remote_readback=True)

def receive_fixed_receipts(contract,Z,D,sources,output,cache,token):
    body=parse(sources["original-body-contract.json"])
    basis=parse(sources["original-failed-export-inventory.json"])
    historical_diagnostic=parse(sources["original-transport-bound-diagnostic.json"])
    need(identity(sources["original-failed-export-inventory.json"])==body["two_window_export"]["complete_original_failed_inventory"]
         and identity(sources["original-transport-bound-diagnostic.json"])==body["two_window_export"]["complete_original_failed_diagnostic"],
         "whole actual historical failure sources")
    before=official(D,contract,token,output/"official/before")
    need(len(contract["windows"])==1 and contract["windows"][0]["index"]==0,"one immutable Bool0 download target")
    window=contract["windows"][0]
    allnames,names,known,old_window=expected_receipt(contract,body,basis,historical_diagnostic,window)
    directory=cache/"window-0"
    directory.mkdir(parents=True,exist_ok=False)
    zipped=directory/"complete-original-receipt.zip"
    D.download(dict(repository=contract["repository"],artifact_id=window["artifact_id"],zip=window["zip"]),token,zipped)
    raw,physical=stable(zipped,window["zip"])
    scan_ceiling=max([contract["limits"]["maximum_receipt_member_bytes"]]+
                     [p["bytes"] for p in contract["fixed_receipt_member_exceptions"].values()])
    rows,geometry=Z.zip_directory(raw,allnames,scan_ceiling)
    report=directory_report(raw,rows,geometry,window)
    dump(output/"window-0/complete-directory-before-inflate.json",report)
    need(all(receipt_member_within_limit(contract,r["name"],dict(bytes=r["expanded"],
             sha256=known.get(r["name"],{}).get("sha256"))) for r in rows),
         "every actual central extent passes64MiB or the sole original manifest/path/whole-identity exception")
    expanded=report["complete_expanded_bytes"]
    need(expanded<=contract["limits"]["maximum_combined_expanded_bytes"],
         "complete actual Bool0 receipt ZIP expansion within independent384MiB before inflation")
    full=Z.whole_zip(raw,allnames,known,scan_ceiling,directory/"ZIP")
    need(full["member_count"]==209 and set(full["complete_members"])==set(allnames)
         and all(receipt_member_within_limit(contract,name,row["identity"])
                 for name,row in full["complete_members"].items()),
         "all209 complete ordinary members pass actualCRC/SHA/EOF and exact identity policy")
    structure=directory_report(raw,rows,geometry,window,full)
    dump(output/"window-0/complete-ZIP-structure.json",structure)
    original,proof=verify_original_inventory(contract,body,window,old_window,names,
        full,directory/"ZIP/complete-members",sources)
    dump(output/"window-0/complete-receipt-inventory-proof.json",proof)
    payloads,refs=[],{}
    prefix="window-0/"
    row=prepare_payload(output,prefix+"complete-ZIP-structure.json",canonical(structure)+b"\n","utf-8-json",
        "All actual central/local/name/extra/comment/descriptor/final bytes and every complete decoded member identity")
    payloads.append(row);refs["structure"]=row["name"]
    for name,value in original.items():
        row=prepare_payload(output,prefix+name,value,"utf-8-json","Entire unmodified original receipt or prior global failure JSON")
        payloads.append(row);refs[name]=row["name"]
    row=prepare_payload(output,prefix+"complete-receipt-inventory-proof.json",canonical(proof)+b"\n","utf-8-json",
        "Complete actual window inventory and all187 original report/binary identities; earlier global failure retained")
    payloads.append(row);refs["inventory-proof"]=row["name"]
    parts=[]
    size=contract["limits"]["raw_zip_part_bytes"]
    for index,start in enumerate(range(0,len(raw),size)):
        part=raw[start:start+size]
        text=base64.b64encode(part)
        need(len(text)<=contract["limits"]["maximum_base64_part_characters"]
             and base64.b64decode(text,validate=True)==part,"bounded canonical original binary ZIP part")
        row=prepare_payload(output,prefix+"zip-part-"+("%04d"%index)+".b64",text,
            "canonical-base64-of-original-ZIP-binary","No recompression; complete consecutive original ZIP bytes")
        payloads.append(row)
        parts.append(dict(index=index,start=start,end=start+len(part),raw_identity=identity(part),
            payload=row["name"],blob_sha=row["blob_sha"],base64_identity=row["identity"]))
    need(len(parts)==46 and parts[0]["start"]==0 and parts[-1]["end"]==len(raw)
         and all(parts[i]["end"]==parts[i+1]["start"] for i in range(len(parts)-1)),
         "all46 original binary ZIP parts once in continuous order")
    need(stable(zipped,window["zip"])==(raw,physical),"whole original Bool0 receipt ZIP unchanged through all members/parts")
    receipt=dict(window_index=0,artifact_id=window["artifact_id"],job_id=window["job_id"],
        whole_ZIP=window["zip"],original_download_physical_before=physical,
        original_download_physical_after=physical,complete_parts=parts,complete_member_count=209,
        complete_expanded_bytes=expanded,complete_original_metadata=refs,
        original_inventory_proof=proof,original_member_physical_is_historical_only=True,
        original_global_export_failure_preserved=True,original_window1_received=False,qualification="HOLD")
    del raw,full,structure,original
    after=official(D,contract,token,output/"official/after")
    need(before==after,"entire fixed successful job/artifact and run identity unchanged")
    custody=dict(schema=SCHEMA+".official-custody.v1",before=before,after=after,
        selected_complete_objects_unchanged=True,whole_before_after_run_jobs_artifacts_preserved=True,
        original_successful_Bool0_job_preserved=True,original_successful_parent_run_preserved=True,
        original_global_export_failure_reclassified=False,
        original_dedicated_job_log_received=False)
    dump(output/"complete-official-custody.json",custody)
    for name in ["source-admission.json","complete-official-custody.json"]+[
        "official/"+phase+"/"+name+".json" for phase in ("before","after") for name in ("run","jobs","artifacts")]:
        value,_=stable(output/name)
        payloads.append(prepare_payload(output,"relay-metadata/"+name,value,"utf-8-json",
            "Complete current relay metadata, not an original body substitute"))
    downloads=[dict(window=window,path=zipped,physical=physical)]
    return payloads,[receipt],downloads,expanded

def partition_payloads(contract,payloads,receipts):
    need(len(receipts)==1 and receipts[0]["window_index"]==0,"one exact Bool0 receipt partition plan")
    receipt=receipts[0]
    parts=receipt["complete_parts"]
    need(len(parts)==46 and len({p["name"] for p in payloads})==len(payloads),"entire unique46-part binary source")
    byname={p["name"]:p for p in payloads}
    partnames={p["payload"] for p in parts}
    need(len(partnames)==46 and partnames<=set(byname),"all original ZIP part payloads present")
    metadata=[p for p in payloads if p["name"] not in partnames]
    need(all(p["encoding"]=="utf-8-json" for p in metadata),"only completeJSON auxiliary payloads")
    groups=[]
    assigned=[]
    for spec in contract["transport_partitions"]:
        first,end=spec["first_raw_zip_part"],spec["end_raw_zip_part"]
        chosen=parts[first:end]
        need(spec["index"]==len(groups) and len(chosen)==23
             and chosen[0]["start"]==spec["raw_start"] and chosen[-1]["end"]==spec["raw_end"],
             "exact separate transport partition coordinates")
        need(sum(p["base64_identity"]["bytes"] for p in chosen)==spec["base64_zip_characters"],
             "all fixed originalZIP text bytes in each separate transport")
        rows=(metadata if spec["index"]==0 else [])+[byname[p["payload"]] for p in chosen]
        need(spec["includes_complete_original_inventory_and_diagnostic"]==(spec["index"]==0)
             and spec["includes_final_collection_index"]==(spec["index"]==1),
             "complete inventory/diagnostic in first transport; final collection in second")
        groups.append(dict(spec=spec,payloads=rows,parts=chosen))
        assigned.extend(p["name"] for p in rows)
    need(len(groups)==2 and len(assigned)==len(set(assigned))==len(payloads)
         and set(assigned)==set(byname),"two independent bounded transports cover every payload once")
    need(groups[0]["spec"]["raw_start"]==0
         and groups[0]["spec"]["raw_end"]==groups[1]["spec"]["raw_start"]
         and groups[1]["spec"]["raw_end"]==receipt["whole_ZIP"]["bytes"],
         "no original binary byte omitted or repeated across transport boundary")
    return groups

def publish_payloads(contract,D,token,output,payloads,receipts,expanded,source_records,extra,downloads):
    groups=partition_payloads(contract,payloads,receipts)
    source_finish(contract,source_records,extra)
    planned=[]
    for group in groups:
        number=group["spec"]["index"]
        index=dict(schema=SCHEMA+".complete-partition-index.v1",
            status="PASS_ONE_COMPLETE_BOUNDED_TRANSPORT_PARTITION_ONLY",
            repository=contract["repository"],receipt_run=contract["receipt_run"],
            receipt_head=contract["receipt_head"],receipt_attempt=1,
            original_source_publication=contract["receipt_source_publication"],
            current_context={k:os.environ.get(k) for k in ("GITHUB_SHA","GITHUB_RUN_ID","GITHUB_RUN_ATTEMPT","GITHUB_JOB")},
            complete_executing_source_lock=identity(extra["lock"][0]),
            complete_executing_workflow=identity(extra["workflow"][0]),
            transport_partition=group["spec"],complete_transport_partition_specs=contract["transport_partitions"],
            complete_receipt=receipts[0],complete_payloads=group["payloads"],
            complete_payload_count=len(group["payloads"]),complete_receipt_expanded_bytes=expanded,
            payload_text_bytes_excluding_indexes=sum(p["identity"]["bytes"] for p in group["payloads"]),
            raw_zip_part_bytes=contract["limits"]["raw_zip_part_bytes"],
            maximum_base64_part_characters=contract["limits"]["maximum_base64_part_characters"],
            maximum_total_payload_text_bytes=contract["limits"]["maximum_total_payload_text_bytes"],
            budget_scope="This independent transport counts all its payload text and its own full index. Transport1 also counts the final collection index. The two transports are not an original global32MiB PASS.",
            all_this_partition_payload_blobs_created_and_whole_remote_readback=True,
            whole_original_ZIP_parts_received_by_this_partition=False,
            complete_original_inventory_and_diagnostic_payload_partition=0,
            original_receipt_success_reclassified=False,
            original_receipt_parent_success_reclassified=False,
            original_dedicated_job_log_received=False,original_window1_received=False,original_part_log_streams_received=False,all_original_report_windows_received=False,
            original_global_export_failures=contract["original_failed_global_export_bounds"],
            native_executed=False,Torch_executed=False,compiler_executed=False,archived_code_executed=False,
            actual_Owner_memory_observed=False,refs_written=False,commits_created=False,workflow_dispatched=False,
            qualification="HOLD_COMPLETE_COLLECTION_AND_INDEPENDENT_HOST_ADMISSION")
        raw=canonical(index)+b"\n"
        need(len(raw)<=contract["limits"]["maximum_index_bytes"],"whole bounded transport index")
        record=dict(name="transport-"+str(number)+"/complete-index.json",blob_sha=git_sha(raw),
                    identity=identity(raw),transport_partition=number)
        planned.append(dict(group=group,index=index,raw=raw,record=record))
    collection=dict(schema=SCHEMA+".complete-collection-index.v1",
        status="PASS_COMPLETE_FIXED_BOOL25_WINDOW0_RECEIPT_ZIP_BLOBS_ONLY",
        repository=contract["repository"],receipt_run=contract["receipt_run"],receipt_head=contract["receipt_head"],
        receipt_attempt=1,receipt_window=0,receipt_job=contract["windows"][0]["job_id"],
        receipt_artifact=contract["windows"][0]["artifact_id"],whole_original_receipt_ZIP=contract["windows"][0]["zip"],
        complete_executing_source_lock=identity(extra["lock"][0]),complete_executing_workflow=identity(extra["workflow"][0]),
        current_context={k:os.environ.get(k) for k in ("GITHUB_SHA","GITHUB_RUN_ID","GITHUB_RUN_ATTEMPT","GITHUB_JOB")},
        complete_transport_partition_specs=contract["transport_partitions"],
        complete_transport_indexes=[dict(p["record"],complete_remote_readback=True,
            payload_text_bytes_excluding_indexes=p["index"]["payload_text_bytes_excluding_indexes"])
            for p in planned],complete_transport_count=2,complete_original_receipt_members=209,
        complete_original_ZIP_parts=46,complete_original_ZIP_base64_characters=40880140,
        complete_combined_receipt_expanded_bytes=expanded,
        maximum_payload_text_bytes_per_transport=contract["limits"]["maximum_total_payload_text_bytes"],
        final_collection_index_counted_in_transport=1,
        original_single32MiB_transport_passed=False,
        all_original_ZIP_binary_bytes_preserved=True,complete_original_inventory_JSON_bytes_preserved=True,
        complete_original_result_JSON_bytes_preserved=True,
        complete_original_global_failure_diagnostic_preserved=True,
        whole_original_member_content_received_by_producer=True,
        original_dedicated_job_log_received=False,original_window1_received=False,original_part_log_streams_received=False,all_original_report_windows_received=False,
        original_receipt_success_reclassified=False,original_receipt_parent_success_reclassified=False,
        original_global_export_failures=contract["original_failed_global_export_bounds"],
        original_application_qualification_recomputed=False,actual_Owner_memory_observed=False,
        native_executed=False,Torch_executed=False,compiler_executed=False,archived_code_executed=False,
        refs_written=False,commits_created=False,workflow_dispatched=False,
        qualification="HOLD_INDEPENDENT_HOST_AND_APPLICATION_ADMISSION")
    collection_raw=canonical(collection)+b"\n"
    need(len(collection_raw)<=contract["limits"]["maximum_index_bytes"],"one bounded complete collection index")
    budget_rows=[]
    for p in planned:
        number=p["group"]["spec"]["index"]
        amount=p["index"]["payload_text_bytes_excluding_indexes"]+len(p["raw"])+(len(collection_raw) if number==1 else 0)
        need(amount<=contract["limits"]["maximum_total_payload_text_bytes"],
             "each explicit transport including every full index stays within its own32MiB before anyGitwrite")
        budget_rows.append(dict(partition=number,payload_text_bytes=p["index"]["payload_text_bytes_excluding_indexes"],
            full_partition_index_bytes=len(p["raw"]),full_collection_index_bytes=len(collection_raw) if number==1 else 0,
            complete_total_text_bytes=amount,maximum_total_text_bytes=contract["limits"]["maximum_total_payload_text_bytes"]))
    collection_record=dict(name="complete-collection-index.json",blob_sha=git_sha(collection_raw),identity=identity(collection_raw))
    dump(output/"planned-git-payloads.json",dict(schema=SCHEMA+".pending-plan.v1",status="PLANNED_NO_GIT_BLOBS_YET",
        complete_transport_budgets=budget_rows,complete_transport_indexes=[p["index"] for p in planned],
        complete_expected_collection=collection_record,original_global32MiB_not_claimed_pass=True))
    completed=[]
    for p in planned:
        verified=[]
        for row in p["group"]["payloads"]:
            raw,physical=stable(output/"payloads"/row["name"],row["identity"])
            need(physical==row["current_payload_physical"],"whole new payload physical identity beforeGitwrite")
            verified.append(create_readback_blob(D,contract,token,raw,row))
            need(stable(output/"payloads"/row["name"],row["identity"])==(raw,physical),
                 "entire new payload unchanged after remote readback")
            dump(output/"git-readbacks"/("transport-"+str(p["group"]["spec"]["index"]))/
                 (("%04d"%(len(verified)-1))+".json"),verified[-1])
        need(len(verified)==len(p["group"]["payloads"]) and all(x["complete_remote_readback"] for x in verified),
             "every payload of this exact transport actually created and fully read")
        source_finish(contract,source_records,extra)
        for item in downloads:
            need(stable(item["path"],item["window"]["zip"])[1]==item["physical"],
                 "whole original ZIP unchanged through completed transport payload readbacks")
        write(output/p["record"]["name"],p["raw"])
        received=create_readback_blob(D,contract,token,p["raw"],p["record"])
        completed.append(received)
        print(canonical(dict(schema=SCHEMA+".complete-partition-locator.v1",
            transport_partition=p["group"]["spec"]["index"],complete_index=received,
            all_collection_partitions_received=False,qualification="HOLD")).decode("utf-8"),flush=True)
    need(len(completed)==2 and all(x["complete_remote_readback"] for x in completed),
         "both entire independent transport indexes actually created and readback")
    source_finish(contract,source_records,extra)
    for item in downloads:
        need(stable(item["path"],item["window"]["zip"])[1]==item["physical"],
             "whole original ZIP remains unchanged after both payload/index readbacks and before final collection")
    write(output/collection_record["name"],collection_raw)
    final=create_readback_blob(D,contract,token,collection_raw,collection_record)
    need(final["complete_remote_readback"],"entire final collection index Gitreadback")
    return collection,final,budget_rows

def main():
    parser=argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--source-lock-sha256",required=True)
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--cache",type=Path,required=True)
    args=parser.parse_args()
    output=args.output.resolve();cache=args.cache.resolve()
    need(not output.exists() and not cache.exists() and not output.is_relative_to(ROOT)
         and not cache.is_relative_to(ROOT) and not output.is_relative_to(cache)
         and not cache.is_relative_to(output),"fresh separate relay output and binary cache")
    output.mkdir(parents=True,exist_ok=False);cache.mkdir(parents=True,exist_ok=False)
    result=dict(schema=SCHEMA+".result.v1",status="FAIL_FIXED_BOOL25_WINDOW0_RECEIPT_ZIP_RELAY",
        receipt_run=50469059923,receipt_job=155725689749,receipt_artifact=17303509514,
        requested_original_window=0,requested_transport_partitions=[0,1],
        original_global_failure_reclassified=False,original_global32MiB_passed=False,
        all_original_report_windows_received=False,native_executed=False,Torch_executed=False,
        compiler_executed=False,archived_code_executed=False,refs_written=False,
        commits_created=False,workflow_dispatched=False,qualification="HOLD")
    exit_code=0
    try:
        contract,Z,D,sources,records,extra=source_admission(args.source_lock_sha256,output)
        token=os.environ["GH_TOKEN"]
        need(bool(token),"required dedicated workflow token")
        payloads,receipts,downloads,expanded=receive_fixed_receipts(contract,Z,D,sources,output,cache,token)
        for item in downloads:
            need(stable(item["path"],item["window"]["zip"])[1]==item["physical"],
                 "complete download custody through all original member bytes")
        collection,index_readback,budgets=publish_payloads(contract,D,token,output,payloads,receipts,
            expanded,records,extra,downloads)
        result.update(status="PASS_FIXED_BOOL25_WINDOW0_ZIP_TWO_BOUNDED_TRANSPORTS_ONLY",
            complete_collection_index=index_readback,complete_original_receipt_ZIPs=1,
            complete_original_member_files=209,complete_originalZIP_parts=46,
            complete_receipt_expanded_bytes=expanded,complete_transport_budgets=budgets,
            complete_payload_count=len(payloads),original_global_export_failures=contract["original_failed_global_export_bounds"])
        envelope=dict(schema=SCHEMA+".small-complete-collection-envelope.v1",status=result["status"],
            complete_collection_index_git_blob=index_readback,complete_collection_index=collection,
            complete_transport_budgets=budgets,
            index_serialization="UTF-8 canonical sort_keys compact JSON followed by one newline",
            qualification="HOLD")
        need(len(canonical(envelope))<=contract["limits"]["maximum_index_bytes"]+4096,"one bounded complete collection log")
        print(canonical(envelope).decode("utf-8"),flush=True)
    except BaseException as error:
        exit_code=1
        # Network exceptions may contain temporary signed URLs. Never retain a token or signed target.
        message=str(error) if isinstance(error,(RelayRefusal,AssertionError)) else "See exact exception type/status; network target and credential deliberately excluded."
        result["failure"]=dict(type=type(error).__name__,message=message,
            http_status=getattr(error,"code",None),code_traceback=traceback.format_tb(error.__traceback__))
    finally:
        dump(output/"result.json",result)
        print(canonical(result).decode("utf-8"),flush=True)
    if exit_code:
        raise SystemExit(exit_code)

if __name__=="__main__":
    main()
