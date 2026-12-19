#!/usr/bin/env python3
"""Relay only two fixed receipt ZIPs and complete metadata to immutable same-repository blobs."""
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
SCHEMA = "heptatorch.saved6-receipt-zip-relay"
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
    need(contract["schema"]==SCHEMA+".contract.v1" and contract["windows"][0]["index"]==0
         and contract["windows"][1]["index"]==1 and len(contract["windows"])==2,"only fixed original windows0/1")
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
         and run["repository"]["full_name"]==contract["repository"],"exact original receipt run/head/attempt/workflow/repository")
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
             "original selected job completed; noncontiguous step ordinals retained")
        need(artifact["expired"] is False and artifact["size_in_bytes"]==window["zip"]["bytes"]
             and artifact["digest"]=="sha256:"+window["zip"]["sha256"],"fixed whole artifact extent/digest")
        selected[str(window["index"])]=dict(job=job,artifact=artifact)
    fixed_run={k:run[k] for k in ("id","run_attempt","head_sha","head_branch","workflow_id","path","event")}
    return dict(run=fixed_run,selected=selected)

def expected_receipt(contract,body,selection,window):
    need(selection["schema"]=="heptatorch.saved6-native22.complete-selection-diagnostic.v1","complete original selection object")
    records=selection["chosen_files"]
    need(len(records)==4861 and selection["chosen_file_count"]==4861
         and selection["failed_bounds"]==["original_member_bytes","selected_file_count"]
         and selection["missing_required_members"]==[],"original global-count/oversize failures remain visible")
    need([r["path"] for r in records]==sorted({r["path"] for r in records}),"all original selection paths once in order")
    limits=contract["limits"]
    need(body["limits"]==contract["original_body_limits"]
         and body["fixed_actual_selection"]==contract["original_body_source"]["selection"],
         "unchanged entire original body budget and actual selection")
    old=body["complete_body_windows"][window["index"]]
    desired=window["original_selection"]
    need({k:old[k] for k in desired}==desired,"all exact source-derived window coordinates")
    subset=records[desired["start"]:desired["end"]]
    need(len(subset)==desired["file_count"]==2048
         and sum(r["identity"]["bytes"] for r in subset)==desired["file_bytes"],"complete fixed2048 original members and bytes")
    need(all(r["identity"]["bytes"]<=limits["maximum_receipt_member_bytes"] for r in subset),
         "neither oversized original report exception enters windows0/1")
    names=list(contract["expected_original_metadata"])+["selected/"+r["path"] for r in subset]
    need(len(names)==window["expected_export_files"]==2069 and len(set(names))==len(names),"all2069 original exported files once")
    allnames=names+["body-export-inventory.json","body-export-inventory-root.json","result.json"]
    need(len(allnames)==window["expected_receipt_members"]==2072,"complete exact ZIP population")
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

def verify_original_inventory(contract,body,window,old_window,names,readback,member_root):
    rows=readback["complete_members"]
    def original(name):
        return stable(member_root/name,rows[name]["identity"])[0]
    inventory_raw=original("body-export-inventory.json")
    root_raw=original("body-export-inventory-root.json")
    result_raw=original("result.json")
    inventory,root,result=map(parse,(inventory_raw,root_raw,result_raw))
    need(inventory["schema"]=="heptatorch.saved6-native22.application-body-window.complete-export.v1"
         and inventory["status"]=="COMPLETE_ORIGINAL_REPORT_WINDOW_EXPORT_PLAN"
         and inventory["scope"]=="body" and inventory["window"]==old_window,"complete original window inventory")
    need(inventory["original_run"]==body["run_id"] and inventory["original_job"]==body["job_id"]
         and inventory["original_head"]==body["run_head"] and inventory["original_artifact"]==body["artifact_id"]
         and inventory["original_attempt"]==1,"original application tuple unchanged")
    need(inventory["whole_original_ZIP"]==body["zip"] and inventory["whole_original_manifest"]==body["manifest"]
         and inventory["whole_original_XZ"]==body["archive"] and inventory["whole_original_selection"]==body["fixed_actual_selection"],
         "complete original outer source identities")
    need(inventory["limits"]==body["limits"] and inventory["qualification"]=="HOLD"
         and inventory["original_reports_truncated"] is False and inventory["original_bytes_changed"] is False,
         "original limits/qualification/no-truncation fields retained")
    files=inventory["files"]
    need(inventory["file_count"]==len(files)==2069 and [r["path"] for r in files]==names,"exact entire2069 original export population")
    need(inventory["selected_original_members"]==[p[len("selected/"):] for p in names if p.startswith("selected/")],
         "all original selected paths unchanged")
    total=0
    for ordinal,row in enumerate(files):
        need(row["ordinal"]==ordinal and row["identity"]==rows[row["path"]]["identity"]
             and row["complete_original_bytes_preserved"] is True and row["byte_encoding"]=="raw",
             "each actual member matches complete original inventory")
        need(set(row["physical"])==set(PHYSICAL) and all(isinstance(v,str) for v in row["physical"].values()),
             "complete historical physical observations retained separately")
        raw=original(row["path"])
        need(row["part_count"]==len(row["parts"]),"original per-file part count")
        verify_original_parts(raw,row["parts"],body["limits"])
        total+=len(raw)
    need(total==inventory["complete_bytes"],"whole actual original raw export bytes")
    need(root["schema"]=="heptatorch.saved6-native22.complete-inventory-byte-root.v1"
         and root["status"]=="COMPLETE_ORIGINAL_WINDOW_INVENTORY_BYTE_ROOT"
         and root["scope"]=="body" and root["window"]==old_window
         and root["inventory"]==identity(inventory_raw) and root["part_count"]==len(root["parts"])
         and root["complete_raw_report_bytes"]==total and root["complete_exported_files"]==2069,
         "whole original root binds complete inventory and all reports")
    verify_original_parts(inventory_raw,root["parts"],body["limits"])
    need(result["schema"]=="heptatorch.saved6-native22.application-report-window.result.v1"
         and result["status"]=="PASS_COMPLETE_ORIGINAL_SAVED6_NATIVE22_REPORT_WINDOW_BYTES_ONLY"
         and "failure" not in result and result["window_index"]==window["index"] and result["window"]==old_window,
         "entire original successful receipt result")

    for key,value in (("original_run",body["run_id"]),("original_job",body["job_id"]),
        ("original_head",body["run_head"]),("original_artifact",body["artifact_id"]),
        ("whole_original_ZIP",body["zip"]),("whole_original_XZ",body["archive"]),
        ("whole_original_manifest",body["manifest"]),("whole_original_selection",body["fixed_actual_selection"]),
        ("selected_file_count",2048),("selected_total_bytes",window["original_selection"]["file_bytes"])):
        need(result[key]==value,"whole result original identity/count: "+key)
    need(result["original_XZ_decoded"] is True and result["selected_original_report_bodies_received"] is True
         and result["original_application_report_received"]==("selected/application/report.json" in names),
         "only originally received report scope")
    for obj in (inventory,result):
        need(obj["native_executed"] is False and obj["Torch_executed"] is False
             and obj["archived_code_executed"] is False and obj["all_original_report_windows_received"] is False,
             "original body receipt does not rerun or qualify all windows")
    need(result["original_failure_reclassified"] is False and result["original_qualification_recomputed"] is False
         and result["qualification"]=="HOLD" and result["actual_native_ELF_bytes_exported"] is False,
         "all original failure/numerical/image boundaries retained")
    exported=result["complete_export"]
    need(exported["inventory"]==identity(inventory_raw) and exported["inventory_root"]==identity(root_raw)
         and exported["complete_files"]==2069 and exported["complete_original_selected_files"]==2048
         and exported["complete_bytes"]==total and exported["inventory_parts"]==len(root["parts"])
         and exported["complete_parts"]==sum(r["part_count"] for r in files)
         and exported["scope"]=="body" and exported["window"]==old_window,
         "complete result-to-inventory byte binding")
    need(total+len(inventory_raw)+len(root_raw)<=body["limits"]["maximum_total_export_bytes"]
         and exported["encoded_characters"]<=body["limits"]["maximum_encoded_characters"],
         "original per-window values remain within their recorded gates")
    choice=parse(original("complete-window-selection.json"))
    need(choice["window"]==old_window and choice["failed_bounds"]==[]
         and all(choice["complete_bounds"].values()),"entire original window selection passed")
    return {"original-inventory.json":inventory_raw,"original-inventory-root.json":root_raw,
            "original-result.json":result_raw},dict(window_index=window["index"],original_inventory=identity(inventory_raw),
            original_inventory_root=identity(root_raw),original_result=identity(result_raw),
            complete_original_export_files=2069,complete_original_export_bytes=total,
            old_physical_observations_preserved_not_reused=True,all_original_report_windows_received=False,
            original_global_selection_failures=contract["original_failed_global_selection_bounds"],qualification="HOLD")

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
    downloads=[]
    combined_expanded=0
    for window in contract["windows"]:
        allnames,names,known,old_window=expected_receipt(contract,body,selection,window)
        directory=cache/("window-"+str(window["index"]))
        directory.mkdir(parents=True,exist_ok=False)
        zipped=directory/"complete-original-receipt.zip"
        D.download(dict(repository=contract["repository"],artifact_id=window["artifact_id"],zip=window["zip"]),token,zipped)
        raw,physical=stable(zipped,window["zip"])
        rows,geometry=Z.zip_directory(raw,allnames,contract["limits"]["maximum_receipt_member_bytes"])
        report=directory_report(raw,rows,geometry,window)
        dump(output/("window-"+str(window["index"]))/ "complete-directory-before-inflate.json",report)
        combined_expanded+=report["complete_expanded_bytes"]
        downloads.append(dict(window=window,path=zipped,physical=physical,rows=rows,geometry=geometry,
            names=names,allnames=allnames,known=known,old_window=old_window,directory=directory))
        del raw
    need(combined_expanded<=contract["limits"]["maximum_combined_expanded_bytes"],
         "both full actual ZIP directory expansion sums within independent384MiB bound before any inflation")
    payloads,receipts=[],[]
    for item in downloads:
        window=item["window"];prefix="window-"+str(window["index"])+"/"
        raw,physical=stable(item["path"],window["zip"])
        need(physical==item["physical"],"complete fixed ZIP physical identity before inflation")
        full=Z.whole_zip(raw,item["allnames"],item["known"],
            contract["limits"]["maximum_receipt_member_bytes"],item["directory"]/"ZIP")
        need(full["member_count"]==2072 and set(full["complete_members"])==set(item["allnames"]),
             "all exact original ordinary ZIP members through complete CRC/SHA/EOF")
        structure=directory_report(raw,item["rows"],item["geometry"],window,full)
        dump(output/prefix/"complete-ZIP-structure.json",structure)
        original,proof=verify_original_inventory(contract,body,window,item["old_window"],item["names"],
            full,item["directory"]/"ZIP/complete-members")
        refs={}
        structural=canonical(structure)+b"\n"
        row=prepare_payload(output,prefix+"complete-ZIP-structure.json",structural,"utf-8-json",
            "All actual central/local/name/extra/comment/descriptor/final bytes and every complete decoded member identity")
        payloads.append(row);refs["structure"]=row["name"]
        for name,value in original.items():
            row=prepare_payload(output,prefix+name,value,"utf-8-json","Entire unmodified original receipt JSON")
            payloads.append(row);refs[name]=row["name"]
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
        need(parts[0]["start"]==0 and parts[-1]["end"]==len(raw)
             and all(parts[i]["end"]==parts[i+1]["start"] for i in range(len(parts)-1)),
             "all original binary ZIP bytes once in continuous order")
        need(stable(item["path"],window["zip"])==(raw,physical),"whole original receipt ZIP unchanged through all decoded members/parts")
        receipts.append(dict(window_index=window["index"],artifact_id=window["artifact_id"],job_id=window["job_id"],
            whole_ZIP=window["zip"],original_download_physical_before=physical,
            original_download_physical_after=physical,complete_parts=parts,
            complete_member_count=2072,complete_expanded_bytes=structure["complete_expanded_bytes"],
            complete_original_metadata=refs,original_inventory_proof=proof,
            original_member_physical_is_historical_only=True,qualification="HOLD"))
        del raw,full,structure,original
    after=official(D,contract,token,output/"official/after")
    need(before==after,"entire fixed selected original jobs/artifacts and run identity unchanged")
    custody=dict(schema=SCHEMA+".official-custody.v1",before=before,after=after,
        selected_complete_objects_unchanged=True,
        whole_before_after_run_jobs_artifacts_preserved=True,
        unrelated_window2_status_not_required_equal=True,original_whole_run_success_not_inferred=True)
    dump(output/"complete-official-custody.json",custody)
    for name in ["source-admission.json","complete-official-custody.json"]+[
        "official/"+phase+"/"+name+".json" for phase in ("before","after") for name in ("run","jobs","artifacts")]:
        raw,_=stable(output/name)
        payloads.append(prepare_payload(output,"relay-metadata/"+name,raw,"utf-8-json","Complete current relay metadata, not an original body substitute"))
    return payloads,receipts,downloads,combined_expanded

def publish_payloads(contract,D,token,output,payloads,receipts,combined_expanded,source_records,extra,downloads):
    need(len({p["name"] for p in payloads})==len(payloads),"one full payload per unique name")
    source_finish(contract,source_records,extra)
    index=dict(schema=SCHEMA+".complete-index.v1",
        status="PASS_COMPLETE_FIXED_TWO_RECEIPT_ZIP_BLOBS_ONLY",
        repository=contract["repository"],receipt_run=contract["receipt_run"],receipt_head=contract["receipt_head"],
        receipt_attempt=1,original_source_publication=contract["receipt_source_publication"],
        current_context={k:os.environ.get(k) for k in ("GITHUB_SHA","GITHUB_RUN_ID","GITHUB_RUN_ATTEMPT","GITHUB_JOB")},
        complete_executing_source_lock=identity(extra["lock"][0]),
        complete_executing_workflow=identity(extra["workflow"][0]),
        complete_windows=receipts,complete_payloads=payloads,
        complete_payload_count=len(payloads),complete_combined_expanded_bytes=combined_expanded,
        payload_text_bytes_excluding_index=sum(p["identity"]["bytes"] for p in payloads),
        raw_zip_part_bytes=contract["limits"]["raw_zip_part_bytes"],
        maximum_base64_part_characters=contract["limits"]["maximum_base64_part_characters"],
        maximum_total_payload_text_bytes=contract["limits"]["maximum_total_payload_text_bytes"],
        budget_scope="All original ZIP base64 text parts plus every full JSON payload and the entire index text. HTTP envelope/base64 response formatting is not application payload.",
        all_payload_blobs_created_and_whole_remote_readback=True,
        all_original_ZIP_binary_bytes_preserved=True,
        complete_original_inventory_JSON_bytes_preserved=True,
        whole_original_member_content_received_by_producer=True,
        original_part_log_streams_received=False,
        original_global_selection_failures=contract["original_failed_global_selection_bounds"],
        original_window2_received=False,all_original_report_windows_received=False,
        original_failure_reclassified=False,original_qualification_recomputed=False,
        archived_code_executed=False,compiler_executed=False,native_executed=False,Torch_executed=False,
        refs_written=False,commits_created=False,workflow_dispatched=False,
        actual_Owner_memory_observed=False,qualification="HOLD_INDEPENDENT_HOST_AND_APPLICATION_ADMISSION")
    index_raw=canonical(index)+b"\n"
    need(len(index_raw)<=contract["limits"]["maximum_index_bytes"]
         and index["payload_text_bytes_excluding_index"]+len(index_raw)<=contract["limits"]["maximum_total_payload_text_bytes"],
         "complete planned index and ALL payload text within independent32MiB before Git writes")
    plan=dict(schema=SCHEMA+".pending-plan.v1",status="PLANNED_NO_GIT_BLOBS_YET",
        expected_index=identity(index_raw),expected_index_git_sha1=git_sha(index_raw),
        complete_payloads=payloads,total_payload_text_including_index=index["payload_text_bytes_excluding_index"]+len(index_raw))
    dump(output/"planned-git-payloads.json",plan)
    verified=[]
    for row in payloads:
        raw,physical=stable(output/"payloads"/row["name"],row["identity"])
        need(physical==row["current_payload_physical"],"whole new payload physical identity before Git write")
        verified.append(create_readback_blob(D,contract,token,raw,row))
        need(stable(output/"payloads"/row["name"],row["identity"])==(raw,physical),"entire new payload unchanged after remote readback")
        dump(output/"git-readbacks"/(("%04d"%(len(verified)-1))+".json"),verified[-1])
    need(len(verified)==len(payloads) and all(r["complete_remote_readback"] for r in verified),"all payloads actually created and fully read back")
    source_finish(contract,source_records,extra)
    for item in downloads:
        need(stable(item["path"],item["window"]["zip"])[1]==item["physical"],"whole original ZIP remains unchanged through all remote blob readbacks")
    write(output/"complete-index.json",index_raw)
    index_record=dict(name="complete-index.json",blob_sha=git_sha(index_raw),identity=identity(index_raw))
    index_readback=create_readback_blob(D,contract,token,index_raw,index_record)
    need(index_readback["complete_remote_readback"],"complete final index whole Git readback")
    return index,index_readback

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
    result=dict(schema=SCHEMA+".result.v1",status="FAIL_FIXED_RECEIPT_ZIP_RELAY",receipt_run=50466134902,
        requested_windows=[0,1],original_window2_received=False,all_original_report_windows_received=False,
        native_executed=False,Torch_executed=False,compiler_executed=False,archived_code_executed=False,
        refs_written=False,commits_created=False,workflow_dispatched=False,qualification="HOLD")
    exit_code=0
    try:
        contract,Z,D,sources,records,extra=source_admission(args.source_lock_sha256,output)
        token=os.environ["GH_TOKEN"]
        need(bool(token),"required dedicated workflow token")
        payloads,receipts,downloads,expanded=receive_fixed_receipts(contract,Z,D,sources,output,cache,token)
        for item in downloads:
            need(stable(item["path"],item["window"]["zip"])[1]==item["physical"],"download custody through all full original files")
        index,index_readback=publish_payloads(contract,D,token,output,payloads,receipts,expanded,records,extra,downloads)
        result.update(status="PASS_FIXED_RECEIPT_ZIP_RELAY_BYTES_ONLY",complete_index=index_readback,
            complete_original_receipt_ZIPs=2,complete_original_member_files=4144,
            complete_combined_expanded_bytes=expanded,complete_payload_count=index["complete_payload_count"],
            original_global_selection_failures=contract["original_failed_global_selection_bounds"])
        envelope=dict(schema=SCHEMA+".small-complete-index-envelope.v1",status=result["status"],
            complete_index_git_blob=index_readback,complete_index=index,
            index_serialization="UTF-8 canonical sort_keys compact JSON followed by one newline",
            qualification="HOLD")
        need(len(canonical(envelope))<=contract["limits"]["maximum_index_bytes"]+4096,"one bounded complete log index")
        print(canonical(envelope).decode("utf-8"),flush=True)
    except BaseException as error:
        exit_code=1
        # Network exceptions may contain temporary signed URLs. Preserve type/status and code traceback, never those URLs or the token.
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
