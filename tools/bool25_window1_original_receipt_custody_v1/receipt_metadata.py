"""Read one fixed Bool window1 receipt; export its22 complete metadata files only."""
import ast, base64, hashlib, json, os, stat, sys, types
from pathlib import Path, PurePosixPath
HERE=Path(__file__).resolve(strict=True).parent
SCHEMA="heptatorch.bool25-window1-original-receipt-custody"
PHYSICAL=("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink")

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
    need(window["index"]==1 and plan["windows"]==[dict(index=0,start=0,end=188),dict(index=1,start=188,end=206)]
         and window["original_selection"]==plan["windows"][1],"fixed second original whole-file window")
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
         and window["expected_export_files"]==18 and len(allnames)==window["expected_receipt_members"]==209,
         "exact full receiptZIP population includes the always workflow context")
    return allnames,names,known,plan["windows"][1]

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
         and inventory["window_index"]==1 and inventory["window"]==old_window
         and inventory["window_count"]==2 and inventory["whole_file_count"]==206,
         "complete actual second original export-window inventory")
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
    need(len(files)==inventory["file_count"]==18 and [r["path"] for r in files]==names[188:206],
         "exact last18 complete files with original ordinals188 through205")
    total=0
    file_encoded=0
    prefix="bool25-application-report-receive/window-1/"
    for ordinal,row in enumerate(files,start=188):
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
    need(total==inventory["complete_bytes"],"complete actual second-window raw report census")
    # Every original job saved all187 originals; this job emitted only the last18.
    # Read and hash the whole ZIP, but export only this job's22 exact metadata files.
    original_selected={r["path"]:r["identity"] for r in basis["files"] if r["path"].startswith("selected/")}
    need(len(original_selected)==187 and all(rows[n]["identity"]==p for n,p in original_selected.items()),
         "all187 original whole reports and binaries are present, not only the18 in this emitted window")
    need(all(n.startswith("selected/") and rows[n]["identity"]==original_selected[n] for n in names[19:188]),
         "all169 other selected files are checked within the fixed ZIP but not exported")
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
         and result["window_index"]==1 and result["whole_report_windows_required"]==2 and "failure" not in result,
         "complete original successful Bool1 receiving result")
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
         and exported["window_index"]==1 and exported["window"]==old_window
         and exported["whole_file_count"]==206 and exported["window_count"]==2
         and exported["original_global_failure_reclassified"] is False
         and exported["complete_files"]==18 and exported["complete_original_selected_files"]==187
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
         and context["window_index"]==1 and context["whole_report_windows_required"]==2
         and context["official_context"]==expected_context and context["result_exists"] is True
         and context["original_global_failure_reclassified"] is False
         and context["native_executed"] is False and context["Torch_executed"] is False
         and context["archived_code_executed"] is False and context["qualification"]=="HOLD",
         "whole always-produced workflow context is the exact original successful Bool1 job")
    proof=dict(schema=SCHEMA+".complete-original-receipt-inventory-proof.v1",
        status="PASS_ALL209_ORIGINAL_RECEIPT_MEMBER_BYTES_AND_RECORDED_EXPORT_BINDINGS",
        receipt_window=1,receipt_artifact=window["artifact_id"],whole_receipt_ZIP=window["zip"],
        current_original_window_inventory=identity(inventory_raw),current_original_result=identity(result_raw),
        current_original_workflow_context=identity(context_raw),complete_original_report_file_count=206,
        complete_original_selected_report_count=187,original_emitted_window_file_count=18,
        other_original_whole_files_checked_in_fixed_ZIP=169,complete_actual_window_raw_bytes=total,
        complete_actual_window_encoded_characters=exported["encoded_characters"],
        original_global_encoded_characters=41244248,original_global_encoded_limit=33554432,
        original_global_failure_reclassified=False,historical_physical_rows_not_reused_as_current=True,
        original_dedicated_job_log_received=False,original_window1_receipt_metadata_checked=True,
        original_application_qualification_recomputed=False,native_executed=False,Torch_executed=False,
        archived_code_executed=False,qualification="HOLD_COMPLETE_INDEPENDENT_HOST_AND_APPLICATION_ADMISSION")
    return {"original-window-inventory.json":inventory_raw,"original-result.json":result_raw,
            "original-workflow-context.json":context_raw,"original-failed-global-inventory.json":basis_raw,
            "original-failed-global-diagnostic.json":diagnostic_raw},proof

def receive_metadata(contract,sources,output,cache,token):
    """Read the sole fixed window1 ZIP; return only its22 complete metadata files."""
    need(contract["receipt_run"]==50469059923 and contract["receipt_attempt"]==1
         and contract["receipt_head"]=="36d210adf67441623f4514cfc8145156dd431588"
         and len(contract["windows"])==1 and contract["windows"][0]["index"]==1,
         "one immutable second-window archive profile")
    window=contract["windows"][0]
    need(window["job_id"]==155725689462 and window["artifact_id"]==17305098098
         and window["zip"]==dict(bytes=30646374,sha256="addb41bf7436e7b1703a98ca39d9fb57df95ca025a75db71f578e7cfd9b361b0"),
         "whole fixed window1 artifact identity")
    body=parse(sources["original-body-contract.json"])
    basis=parse(sources["original-failed-export-inventory.json"])
    old_diagnostic=parse(sources["original-transport-bound-diagnostic.json"])
    need(identity(sources["original-failed-export-inventory.json"])==body["two_window_export"]["complete_original_failed_inventory"]
         and identity(sources["original-transport-bound-diagnostic.json"])==body["two_window_export"]["complete_original_failed_diagnostic"],
         "complete prior global failure evidence")
    Z=module(HERE/"original_zip_receiver.py",sources["original_zip_receiver.py"],"fixed_bool1_ZIP_reader")
    D=module(HERE/"original_download.py",sources["original_download.py"],"fixed_bool1_archive_downloader")
    allnames,names,known,old_window=expected_receipt(contract,body,basis,old_diagnostic,window)
    selected=contract["metadata_member_paths"]
    need(selected==contract["expected_original_metadata"]+["export-inventory.json","result.json","workflow-context.json"]
         and len(selected)==len(set(selected))==22
         and set(selected)==set(allnames)-set("selected/"+n for n in basis["selected_original_members"]),
         "all and only22 actual original metadata files;187 original bodies are not exported")
    zipped=cache/"complete-original-window1.zip"
    D.download(dict(repository=contract["repository"],artifact_id=window["artifact_id"],zip=window["zip"]),token,zipped)
    raw,physical=stable(zipped,window["zip"])
    ceiling=max([contract["limits"]["maximum_receipt_member_bytes"]]+
                [p["bytes"] for p in contract["fixed_receipt_member_exceptions"].values()])
    rows,geometry=Z.zip_directory(raw,allnames,ceiling)
    structure_before=directory_report(raw,rows,geometry,window)
    dump(output/"complete-ZIP-directory-before-inflate.json",structure_before)
    need(all(receipt_member_within_limit(contract,r["name"],dict(bytes=r["expanded"],
             sha256=known.get(r["name"],{}).get("sha256"))) for r in rows),
         "each actual central extent retains64MiB or the one exact manifest/path/whole-identity exception")
    need(structure_before["complete_expanded_bytes"]<=contract["limits"]["maximum_combined_expanded_bytes"],
         "all209 original members remain within original384MiB expanded bound")
    full=Z.whole_zip(raw,allnames,known,ceiling,cache/"ZIP")
    need(full["member_count"]==209 and set(full["complete_members"])==set(allnames)
         and all(receipt_member_within_limit(contract,n,r["identity"]) for n,r in full["complete_members"].items()),
         "complete209-member directory,CRC,SHA,local headers,descriptors and EOF")
    structure=directory_report(raw,rows,geometry,window,full)
    dump(output/"complete-original-ZIP-structure.json",structure)
    member_root=cache/"ZIP/complete-members"
    _,proof=verify_original_inventory(contract,body,window,old_window,names,full,member_root,sources)
    dump(output/"complete-original-window1-inventory-proof.json",proof)
    files=[]
    total=0
    for name in selected:
        pin=full["complete_members"][name]["identity"]
        need(pin["bytes"]<=contract["limits"]["maximum_receipt_member_bytes"],
             "no metadata member uses the original selected/application exception")
        value,fact=stable(member_root/name,pin)
        target=output/"complete-original-metadata"/name
        write(target,value)
        need(stable(member_root/name,pin)==(value,fact),"original member bytes and current extraction physical state unchanged")
        files.append(dict(name="original-metadata/"+name,path=target,identity=pin,role="complete-original-window1-ZIP-metadata"))
        total+=len(value)
    need(total<=contract["transport_profiles"]["metadata"]["maximum_original_metadata_bytes"],
         "new independent metadata-only total bound; no original application limit changed")
    need(stable(zipped,window["zip"])==(raw,physical),
         "entire downloaded ZIP unchanged after all209 members and22 copied metadata files")
    summary=dict(schema=SCHEMA+".metadata-acquisition.v1",
        status="PASS_FIXED_ORIGINAL_WINDOW1_ZIP_AND22_METADATA_BYTES",
        receipt_run=contract["receipt_run"],receipt_job=window["job_id"],receipt_head=contract["receipt_head"],
        receipt_attempt=1,receipt_window=1,receipt_artifact=window["artifact_id"],whole_ZIP=window["zip"],
        whole_download_physical_before=physical,whole_download_physical_after=physical,
        complete_original_member_count=209,complete_original_file_count=206,
        all187_original_bodies_checked_inside_ZIP=True,original187_body_bytes_exported=False,
        full_original_ZIP_bytes_exported=False,complete_metadata_count=22,complete_metadata_bytes=total,
        complete_metadata=[dict(name=r["name"],identity=r["identity"],role=r["role"]) for r in files],
        structure=identity(canonical(structure)+b"\n"),inventory_proof=identity(canonical(proof)+b"\n"),
        original_window1_job_log_received_by_this_stage=False,
        original_global_encoded_failure_reclassified=False,
        original_application_qualification_recomputed=False,
        archived_code_executed=False,native_executed=False,Torch_executed=False,qualification="HOLD")
    dump(output/"complete-metadata-acquisition.json",summary)
    for name in ("complete-original-ZIP-structure.json","complete-original-window1-inventory-proof.json",
                 "complete-metadata-acquisition.json"):
        value,_=stable(output/name)
        files.append(dict(name="current-metadata-acquisition/"+name,path=output/name,
                          identity=identity(value),role="complete-current-readonly-acquisition-proof"))
    return files,summary
