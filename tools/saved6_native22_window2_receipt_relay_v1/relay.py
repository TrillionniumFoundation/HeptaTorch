#!/usr/bin/env python3
"""Receive one fixed failed window2 receipt ZIP using two explicit bounded blob transports."""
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
SCHEMA = "heptatorch.saved6-window2-receipt-zip-relay"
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
         and contract["windows"][0]["index"]==2 and len(contract["transport_partitions"])==2
         and [p["index"] for p in contract["transport_partitions"]]==[0,1],
         "only fixed failed original window2; two separate new transport partitions")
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
         and run["status"]=="completed" and run["conclusion"]==contract["receipt_run_conclusion"]=="failure",
         "exact failed original receipt run/head/attempt/workflow/repository")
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
        need(job["status"]=="completed" and job["conclusion"]=="failure"
             and [s["number"] for s in job["steps"] if s["conclusion"]=="failure"]==[4]
             and all(s["status"]=="completed" and s["conclusion"]==("failure" if s["number"]==4 else "success")
                     for s in job["steps"]),
             "original failed receive step and successful complete failure archival remain unchanged")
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

def expected_receipt(contract,body,selection,window):
    need(selection["schema"]=="heptatorch.saved6-native22.complete-selection-diagnostic.v1","complete original selection object")
    records=selection["chosen_files"]
    need(len(records)==4861 and selection["chosen_file_count"]==4861
         and selection["failed_bounds"]==["original_member_bytes","selected_file_count"]
         and selection["missing_required_members"]==[],"original global-count/oversize failures remain visible")
    need([r["path"] for r in records]==sorted({r["path"] for r in records}),"all original selection paths once in order")
    need(body["limits"]==contract["original_body_limits"]
         and body["fixed_actual_selection"]==contract["original_body_source"]["selection"],
         "unchanged entire original body budget and actual selection")
    need(window["index"]==2,"exact original failed window")
    old=body["complete_body_windows"][2]
    desired=window["original_selection"]
    need({k:old[k] for k in desired}==desired,"all exact source-derived original window coordinates")
    subset=records[desired["start"]:desired["end"]]
    need(len(subset)==desired["file_count"]==765
         and sum(r["identity"]["bytes"] for r in subset)==desired["file_bytes"]==218788371,
         "complete fixed765 original members and bytes")
    exceptions={"selected/"+name:fact for name,fact in body["fixed_oversized_original_members"].items()}
    need(exceptions==contract["fixed_receipt_member_exceptions"]
         and body["fixed_oversized_original_members_manifest"]==contract["fixed_receipt_member_exceptions_manifest"],
         "only two exact original manifest/path/full-identity exceptions")
    need(all(receipt_member_within_limit(contract,"selected/"+r["path"],r["identity"]) for r in subset),
         "unchanged ordinary member bound and exact two original exceptions")
    names=list(contract["expected_original_metadata"])+["selected/"+r["path"] for r in subset]
    need(len(names)==window["expected_export_files"]==786 and len(set(names))==len(names),"all786 original planned files once")
    allnames=names+["body-export-inventory.json","body-export-inventory-root.json","result.json"]
    need(len(allnames)==window["expected_receipt_members"]==789,"complete exact failed receipt ZIP population")
    known={"complete-original-manifest.json":body["manifest"],"original-checksums.json":body["checksums"],
        "complete-selection-diagnostic.json":body["fixed_actual_selection"]}
    known.update({"selected/"+r["path"]:r["identity"] for r in subset})
    return allnames,names,known,old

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

def verify_original_inventory(contract,body,window,old_window,names,readback,member_root,D):
    rows=readback["complete_members"]
    def original(name):
        return stable(member_root/name,rows[name]["identity"])[0]
    inventory_raw=original("body-export-inventory.json")
    root_raw=original("body-export-inventory-root.json")
    result_raw=original("result.json")
    inventory,root,result=map(parse,(inventory_raw,root_raw,result_raw))
    need(inventory["schema"]=="heptatorch.saved6-native22.application-body-window.complete-export.v1"
         and inventory["status"]=="COMPLETE_ORIGINAL_REPORT_WINDOW_EXPORT_PLAN"
         and inventory["scope"]=="body" and inventory["window"]==old_window,"complete original failed-window inventory")
    need(inventory["original_run"]==body["run_id"] and inventory["original_job"]==body["job_id"]
         and inventory["original_head"]==body["run_head"] and inventory["original_artifact"]==body["artifact_id"]
         and inventory["original_attempt"]==1,"original successful application tuple unchanged")
    need(inventory["whole_original_ZIP"]==body["zip"] and inventory["whole_original_manifest"]==body["manifest"]
         and inventory["whole_original_XZ"]==body["archive"] and inventory["whole_original_selection"]==body["fixed_actual_selection"],
         "complete original application archive/source identities")
    need(inventory["limits"]==body["limits"] and inventory["qualification"]=="HOLD"
         and inventory["original_reports_truncated"] is False and inventory["original_bytes_changed"] is False,
         "original limits/qualification/no-truncation fields retained")
    files=inventory["files"]
    need(inventory["file_count"]==len(files)==786 and [r["path"] for r in files]==names,
         "exact entire786 originally planned files")
    need(inventory["selected_original_members"]==[p[len("selected/"):] for p in names if p.startswith("selected/")],
         "all original selected paths unchanged")
    total=0
    encoded_without_root=0
    prefix="saved6-native22-application-reports/window-2/body"
    for ordinal,row in enumerate(files):
        need(row["ordinal"]==ordinal and row["identity"]==rows[row["path"]]["identity"]
             and row["complete_original_bytes_preserved"] is True and row["byte_encoding"]=="raw",
             "each actual member matches complete original inventory")
        need(set(row["physical"])==set(PHYSICAL) and all(isinstance(v,str) for v in row["physical"].values()),
             "complete historical physical observations retained separately")
        raw=original(row["path"])
        need(row["part_count"]==len(row["parts"]),"original per-file part count")
        verify_original_parts(raw,row["parts"],body["limits"])
        need(all(p["member"]==prefix+"/files/"+("%04d"%ordinal)+"/part-"+("%04d"%i)+".bin"
                 for i,p in enumerate(row["parts"])),"exact original source-derived part paths")
        total+=len(raw)
        encoded_without_root+=sum(p["encoded_characters"] for p in row["parts"])
    need(total==inventory["complete_bytes"],"whole actual original raw report bytes")
    need(root["schema"]=="heptatorch.saved6-native22.complete-inventory-byte-root.v1"
         and root["status"]=="COMPLETE_ORIGINAL_WINDOW_INVENTORY_BYTE_ROOT"
         and root["scope"]=="body" and root["window"]==old_window
         and root["inventory"]==identity(inventory_raw) and root["part_count"]==len(root["parts"])
         and root["complete_raw_report_bytes"]==total and root["complete_exported_files"]==786,
         "whole original root binds complete inventory and all reports")
    for key,value in (("original_run",body["run_id"]),("original_job",body["job_id"]),
        ("original_head",body["run_head"]),("original_artifact",body["artifact_id"]),
        ("whole_original_manifest",body["manifest"]),("whole_original_selection",body["fixed_actual_selection"])):
        need(root[key]==value,"whole root original identity: "+key)
    need(root["all_original_inventory_bytes_preserved"] is True and root["qualification"]=="HOLD",
         "original root remains a complete inventory plan")
    verify_original_parts(inventory_raw,root["parts"],body["limits"])
    need(all(p["member"]==prefix+"/inventory/part-"+("%04d"%i)+".bin"
             for i,p in enumerate(root["parts"])),"exact original complete inventory part paths")
    encoded_without_root+=sum(p["encoded_characters"] for p in root["parts"])
    need(result==contract["complete_original_failure_result"]
         and result["status"]=="FAIL_COMPLETE_ORIGINAL_SAVED6_NATIVE22_REPORT_WINDOW"
         and result["window_index"]==2 and result["failure"]["type"]=="ValueError",
         "entire original actual failure JSON equals the original complete official log")
    need(result["failure"]["message"]==
         "fixed Saved6 native22 report-window receipt: all raw and encoded bytes planned within unchanged total limits before emission",
         "exact original combined-bound refusal is preserved")
    need("complete_export" not in result and "window" not in result
         and result["original_XZ_decoded"] is False and result["selected_original_report_bodies_received"] is False
         and result["original_application_report_received"] is False,
         "original before-update failure flags remain exactly as written, not rewritten from current receipt")
    for obj in (inventory,result):
        need(obj["native_executed"] is False and obj["Torch_executed"] is False
             and obj["archived_code_executed"] is False and obj["all_original_report_windows_received"] is False,
             "original failed receipt does not rerun or qualify all windows")
    need(result["original_failure_reclassified"] is False and result["original_qualification_recomputed"] is False
         and result["qualification"]=="HOLD","all original failure/numerical boundaries retained")
    choice=parse(original("complete-window-selection.json"))
    need(choice["window"]==old_window and choice["failed_bounds"]==[]
         and all(choice["complete_bounds"].values()),"entire original window selection passed before export")
    raw_total=total+len(inventory_raw)+len(root_raw)
    limits=body["limits"]
    raw_pass=raw_total<=limits["maximum_total_export_bytes"]
    lower_proves_encoded_failure=encoded_without_root>limits["maximum_encoded_characters"]
    # The original failing conjunction and independently exact raw count determine the
    # encoded predicate when raw passed. No original root-compressed count was logged.
    encoded_outcome="FAIL" if raw_pass or lower_proves_encoded_failure else "UNKNOWN"
    reconstructed=D.binary_chunks(prefix+"/export-inventory-root.json",root_raw,
                                  "saved6-native22-body-complete-inventory-root")
    root_encoded=sum(len(r["encoded"]) for r in reconstructed)
    need(reconstructed and all(r["complete_identity"]==identity(root_raw)
         and r["complete_zlib_EOF_and_byte_roundtrip"] is True for r in reconstructed),
         "current reconstruction of the exact root bytes uses the entire fixed original codec")
    failures=([] if raw_pass else ["maximum_total_export_bytes"])
    if encoded_outcome=="FAIL":
        failures.append("maximum_encoded_characters")
    diagnostic=dict(schema=SCHEMA+".original-combined-bound-diagnostic.v1",
        status="COMPLETE_ORIGINAL_FAILURE_AND_EXACT_BYTE_COUNTS",
        original_receipt_run=contract["receipt_run"],original_failed_job=window["job_id"],
        original_failed_artifact=window["artifact_id"],whole_receipt_ZIP=window["zip"],
        original_failure_result=identity(result_raw),original_complete_failure=result,
        original_inventory=identity(inventory_raw),original_inventory_root=identity(root_raw),
        complete_original_report_files=len(files),complete_original_report_bytes=total,
        complete_inventory_bytes=len(inventory_raw),complete_root_bytes=len(root_raw),
        exact_original_raw_total=raw_total,original_raw_limit=limits["maximum_total_export_bytes"],
        raw_bound_outcome="PASS" if raw_pass else "FAIL",
        recorded_original_encoded_characters_without_root=encoded_without_root,
        original_encoded_limit=limits["maximum_encoded_characters"],
        encoded_bound_outcome=encoded_outcome,proved_failed_bounds=failures,
        encoded_failure_proved_by_recorded_lower_bound=lower_proves_encoded_failure,
        encoded_failure_proved_by_original_failure_and_exact_raw_pass=raw_pass,
        exact_original_root_encoded_characters=None,exact_original_total_encoded_characters=None,
        current_root_encoding_reconstruction=dict(complete_fixed_codec_chunks=reconstructed,
            encoded_characters=root_encoded,root=identity(root_raw),
            reconstructed_total_encoded_characters=encoded_without_root+root_encoded,
            original_historical_compressed_root_bytes_observed=False,
            current_reconstruction_not_claimed_original_encoding=True),
        all_original_result_flags_preserved=True,original_failure_reclassified=False,
        original_single_window_bound_accepted=False,
        current_complete_receipt_member_bytes_received=True,
        native_executed=False,Torch_executed=False,archived_code_executed=False,
        qualification="HOLD_INDEPENDENT_HOST_AND_APPLICATION_ADMISSION")
    proof=dict(window_index=2,original_inventory=identity(inventory_raw),original_inventory_root=identity(root_raw),
        original_result=identity(result_raw),complete_original_export_files=786,
        complete_original_export_bytes=total,old_physical_observations_preserved_not_reused=True,
        original_failed_receipt_result_preserved=True,all_original_report_windows_received=False,
        original_global_selection_failures=contract["original_failed_global_selection_bounds"],qualification="HOLD")
    return {"original-inventory.json":inventory_raw,"original-inventory-root.json":root_raw,
            "original-result.json":result_raw},proof,diagnostic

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
    selection=parse(sources["original-selected-files.json"])
    need(identity(sources["original-selected-files.json"])==body["fixed_actual_selection"],
         "whole fixed original selection bytes")
    before=official(D,contract,token,output/"official/before")
    need(len(contract["windows"])==1 and contract["windows"][0]["index"]==2,"one immutable download target")
    window=contract["windows"][0]
    allnames,names,known,old_window=expected_receipt(contract,body,selection,window)
    directory=cache/"window-2"
    directory.mkdir(parents=True,exist_ok=False)
    zipped=directory/"complete-original-receipt.zip"
    D.download(dict(repository=contract["repository"],artifact_id=window["artifact_id"],zip=window["zip"]),token,zipped)
    raw,physical=stable(zipped,window["zip"])
    # The original ZIP parser remains byte-for-byte unchanged. Its scalar ceiling is
    # followed, before inflation, by the strict original per-path/per-identity policy.
    scan_ceiling=max([contract["limits"]["maximum_receipt_member_bytes"]]+
                     [p["bytes"] for p in contract["fixed_receipt_member_exceptions"].values()])
    rows,geometry=Z.zip_directory(raw,allnames,scan_ceiling)
    report=directory_report(raw,rows,geometry,window)
    dump(output/"window-2/complete-directory-before-inflate.json",report)
    need(all(receipt_member_within_limit(contract,r["name"],dict(bytes=r["expanded"],
             sha256=known.get(r["name"],{}).get("sha256"))) for r in rows),
         "every actual central extent passes64MiB or the exact two original manifest/path/whole-identity exceptions")
    expanded=report["complete_expanded_bytes"]
    need(expanded<=contract["limits"]["maximum_combined_expanded_bytes"],
         "complete actual failed receipt ZIP expansion within independent384MiB before inflation")
    full=Z.whole_zip(raw,allnames,known,scan_ceiling,directory/"ZIP")
    need(full["member_count"]==789 and set(full["complete_members"])==set(allnames)
         and all(receipt_member_within_limit(contract,name,row["identity"])
                 for name,row in full["complete_members"].items()),
         "all789 complete ordinary members pass actualCRC/SHA/EOF and the same exact identity policy")
    structure=directory_report(raw,rows,geometry,window,full)
    dump(output/"window-2/complete-ZIP-structure.json",structure)
    original,proof,diagnostic=verify_original_inventory(contract,body,window,old_window,names,
        full,directory/"ZIP/complete-members",D)
    dump(output/"window-2/raw-and-encoded-failure-diagnostic.json",diagnostic)
    payloads,refs=[],{}
    prefix="window-2/"
    row=prepare_payload(output,prefix+"complete-ZIP-structure.json",canonical(structure)+b"\n","utf-8-json",
        "All actual central/local/name/extra/comment/descriptor/final bytes and every complete decoded member identity")
    payloads.append(row);refs["structure"]=row["name"]
    for name,value in original.items():
        row=prepare_payload(output,prefix+name,value,"utf-8-json","Entire unmodified original failed receipt JSON")
        payloads.append(row);refs[name]=row["name"]
    row=prepare_payload(output,prefix+"raw-and-encoded-failure-diagnostic.json",canonical(diagnostic)+b"\n","utf-8-json",
        "Exact raw census and recorded encoded lower bound; original failure unchanged; root recompression explicitly a current reconstruction")
    payloads.append(row);refs["failure-diagnostic"]=row["name"]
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
    need(len(parts)==52 and parts[0]["start"]==0 and parts[-1]["end"]==len(raw)
         and all(parts[i]["end"]==parts[i+1]["start"] for i in range(len(parts)-1)),
         "all52 original binary ZIP parts once in continuous order")
    need(stable(zipped,window["zip"])==(raw,physical),"whole original failed receipt ZIP unchanged through all members/parts")
    receipt=dict(window_index=2,artifact_id=window["artifact_id"],job_id=window["job_id"],
        whole_ZIP=window["zip"],original_download_physical_before=physical,
        original_download_physical_after=physical,complete_parts=parts,complete_member_count=789,
        complete_expanded_bytes=expanded,complete_original_metadata=refs,
        original_inventory_proof=proof,original_member_physical_is_historical_only=True,
        original_receipt_failure_preserved=True,qualification="HOLD")
    del raw,full,structure,original,diagnostic
    after=official(D,contract,token,output/"official/after")
    need(before==after,"entire fixed failed job/artifact and run identity unchanged")
    custody=dict(schema=SCHEMA+".official-custody.v1",before=before,after=after,
        selected_complete_objects_unchanged=True,whole_before_after_run_jobs_artifacts_preserved=True,
        original_failed_window2_job_preserved=True,original_failed_parent_run_preserved=True,
        original_successful_application_run_not_reclassified=True)
    dump(output/"complete-official-custody.json",custody)
    for name in ["source-admission.json","complete-official-custody.json"]+[
        "official/"+phase+"/"+name+".json" for phase in ("before","after") for name in ("run","jobs","artifacts")]:
        value,_=stable(output/name)
        payloads.append(prepare_payload(output,"relay-metadata/"+name,value,"utf-8-json",
            "Complete current relay metadata, not an original body substitute"))
    downloads=[dict(window=window,path=zipped,physical=physical)]
    return payloads,[receipt],downloads,expanded

def partition_payloads(contract,payloads,receipts):
    need(len(receipts)==1 and receipts[0]["window_index"]==2,"one exact failed receipt partition plan")
    receipt=receipts[0]
    parts=receipt["complete_parts"]
    need(len(parts)==52 and len({p["name"] for p in payloads})==len(payloads),"entire unique52-part binary source")
    byname={p["name"]:p for p in payloads}
    partnames={p["payload"] for p in parts}
    need(len(partnames)==52 and partnames<=set(byname),"all original ZIP part payloads present")
    metadata=[p for p in payloads if p["name"] not in partnames]
    need(all(p["encoding"]=="utf-8-json" for p in metadata),"only completeJSON auxiliary payloads")
    groups=[]
    assigned=[]
    for spec in contract["transport_partitions"]:
        first,end=spec["first_raw_zip_part"],spec["end_raw_zip_part"]
        chosen=parts[first:end]
        need(spec["index"]==len(groups) and len(chosen)==26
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
            original_failed_window2_receipt_reclassified=False,
            original_failed_parent_run_reclassified=False,
            original_part_log_streams_received=False,all_original_report_windows_received=False,
            original_global_selection_failures=contract["original_failed_global_selection_bounds"],
            native_executed=False,Torch_executed=False,compiler_executed=False,archived_code_executed=False,
            actual_Owner_memory_observed=False,refs_written=False,commits_created=False,workflow_dispatched=False,
            qualification="HOLD_COMPLETE_COLLECTION_AND_INDEPENDENT_HOST_ADMISSION")
        raw=canonical(index)+b"\n"
        need(len(raw)<=contract["limits"]["maximum_index_bytes"],"whole bounded transport index")
        record=dict(name="transport-"+str(number)+"/complete-index.json",blob_sha=git_sha(raw),
                    identity=identity(raw),transport_partition=number)
        planned.append(dict(group=group,index=index,raw=raw,record=record))
    collection=dict(schema=SCHEMA+".complete-collection-index.v1",
        status="PASS_COMPLETE_FIXED_FAILED_WINDOW2_RECEIPT_ZIP_BLOBS_ONLY",
        repository=contract["repository"],receipt_run=contract["receipt_run"],receipt_head=contract["receipt_head"],
        receipt_attempt=1,receipt_window=2,receipt_job=contract["windows"][0]["job_id"],
        receipt_artifact=contract["windows"][0]["artifact_id"],whole_original_receipt_ZIP=contract["windows"][0]["zip"],
        complete_executing_source_lock=identity(extra["lock"][0]),complete_executing_workflow=identity(extra["workflow"][0]),
        current_context={k:os.environ.get(k) for k in ("GITHUB_SHA","GITHUB_RUN_ID","GITHUB_RUN_ATTEMPT","GITHUB_JOB")},
        complete_transport_partition_specs=contract["transport_partitions"],
        complete_transport_indexes=[dict(p["record"],complete_remote_readback=True,
            payload_text_bytes_excluding_indexes=p["index"]["payload_text_bytes_excluding_indexes"])
            for p in planned],complete_transport_count=2,complete_original_receipt_members=789,
        complete_original_ZIP_parts=52,complete_original_ZIP_base64_characters=45945296,
        complete_combined_receipt_expanded_bytes=expanded,
        maximum_payload_text_bytes_per_transport=contract["limits"]["maximum_total_payload_text_bytes"],
        final_collection_index_counted_in_transport=1,
        original_single32MiB_transport_passed=False,
        all_original_ZIP_binary_bytes_preserved=True,complete_original_inventory_JSON_bytes_preserved=True,
        complete_original_failed_result_JSON_bytes_preserved=True,
        complete_original_raw_and_encoded_failure_diagnostic_preserved=True,
        whole_original_member_content_received_by_producer=True,
        original_part_log_streams_received=False,all_original_report_windows_received=False,
        original_failed_window2_receipt_reclassified=False,original_failed_parent_run_reclassified=False,
        original_global_selection_failures=contract["original_failed_global_selection_bounds"],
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
    result=dict(schema=SCHEMA+".result.v1",status="FAIL_FIXED_WINDOW2_RECEIPT_ZIP_RELAY",
        receipt_run=50466134902,receipt_job=155716597130,receipt_artifact=17302203729,
        requested_original_window=2,requested_transport_partitions=[0,1],
        original_receipt_failure_reclassified=False,original_global32MiB_passed=False,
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
        result.update(status="PASS_FIXED_FAILED_WINDOW2_ZIP_TWO_BOUNDED_TRANSPORTS_ONLY",
            complete_collection_index=index_readback,complete_original_receipt_ZIPs=1,
            complete_original_member_files=789,complete_originalZIP_parts=52,
            complete_receipt_expanded_bytes=expanded,complete_transport_budgets=budgets,
            complete_payload_count=len(payloads),original_global_selection_failures=contract["original_failed_global_selection_bounds"])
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
