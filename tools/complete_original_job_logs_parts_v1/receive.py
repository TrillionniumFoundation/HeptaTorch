#!/usr/bin/env python3
"""Authenticate the entire original failed log-capture ZIP and relay every complete original file in bounded parts."""
import argparse
import hashlib
import importlib.util
import json
import os
import re
from pathlib import Path, PurePosixPath
import stat
import sys
import traceback
import zipfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CONTRACT_ID = {"bytes":24652,"sha256":"3f00255bfd437e84e844debb3ed80bb4ee38c788c170f08c9ecd30123d80eee8"}

def need(ok, message):
    if not ok:
        raise AssertionError(message)

def identity(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())

def save(path, value):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("x",encoding="utf-8") as stream:
        stream.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")

def read_source(path, expected=None):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode), "ordinary complete source: "+str(path))
    raw = path.read_bytes()
    after = path.lstat()
    fields = ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")
    physical = {key:getattr(before,key) for key in fields}
    need(physical == {key:getattr(after,key) for key in fields}, "complete stable source read")
    if expected is not None:
        need(identity(raw) == expected, "complete fixed source identity: "+str(path))
    return raw,physical

def sources(output):
    contract_path = HERE/"source-contract.json"
    contract_raw,contract_stat = read_source(contract_path,CONTRACT_ID)
    contract = parse_json(contract_raw)
    need(contract["schema"]=="heptatorch.complete-original-job-logs.parts-contract.v1"
         and contract["repository"]==os.environ["GITHUB_REPOSITORY"]
         and contract["part_bytes"]==1048576 and contract["max_report_bytes"]==64*1048576
         and contract["maximum_bundles"]==1 and contract["maximum_parts_per_bundle"]==64
         and contract["maximum_parts"]==64 and contract["bundle_members"]==["payload-original-logs.bin"]
         and contract["maximum_encoded_stdout_characters"]==2097152
         and contract["original_chunk_characters"]==16384
         and contract["source_archive_directory"]==dict(member_count=17,maximum_uncompressed_bytes=64*1048576),
         "fixed complete17-file capture and original bounded transport")
    raw,own_stat = read_source(Path(__file__))
    retained = {contract_path:(contract_raw,contract_stat),Path(__file__).resolve():(raw,own_stat)}
    for path in (HERE/"source-edits.json",HERE/"README.md",HERE/"check.py",
                 HERE/"workflow-edits.json",ROOT/contract["prepared_workflow"]):
        retained[path] = read_source(path)
    for fact in contract["fixed_inputs"].values():
        path = ROOT/helper_normalized(fact["path"])
        retained[path] = read_source(path,dict(bytes=fact["bytes"],sha256=fact["sha256"]))
    for path,(raw,_) in retained.items():
        target = output/"sources"/path.relative_to(ROOT)
        target.parent.mkdir(parents=True,exist_ok=True)
        with target.open("xb") as stream:
            need(stream.write(raw)==len(raw),"whole source snapshot write")
        need(target.read_bytes()==raw,"every complete fixed source copy")
    helper_path = ROOT/contract["helper"]["path"]
    spec = importlib.util.spec_from_file_location("complete_original_log_parts_fixed_archive_helper",helper_path)
    helper = importlib.util.module_from_spec(spec)
    exec(compile(retained[helper_path][0],str(helper_path),"exec",dont_inherit=True,optimize=0),helper.__dict__)
    return contract,helper,retained

def source_recheck(retained, output):
    result = {}
    for path,(raw,physical) in retained.items():
        current,current_stat = read_source(path)
        need(current == raw and current_stat == physical
             and (output/"sources"/path.relative_to(ROOT)).read_bytes() == raw,
             "all complete actual receiver sources remain unchanged")
        result[path.relative_to(ROOT).as_posix()] = dict(identity=identity(raw),physical=physical)
    return result

def official(contract,helper,token,output):
    suffix="/actions/runs/"+str(contract["source_run"])+"/attempts/"+str(contract["source_attempt"])
    run=helper.api_json(contract,suffix,token,output/"source-run.json")
    jobs=helper.api_json(contract,suffix+"/jobs?per_page=100&page=1",token,output/"source-jobs.json")
    artifacts=helper.api_json(contract,"/actions/runs/"+str(contract["source_run"])+"/artifacts?per_page=100&page=1",
                              token,output/"source-artifacts.json")
    need(type(run["id"]) is int and type(run["run_attempt"]) is int
         and run["id"]==contract["source_run"] and run["run_attempt"]==contract["source_attempt"]
         and run["head_sha"]==contract["source_head"] and run["path"]==contract["source_workflow"]
         and run["status"]=="completed" and run["conclusion"]=="failure"
         and run["repository"]["full_name"]==contract["repository"],
         "the exact original log capture remains failed; no earlier failure reclassified")
    need(type(jobs["total_count"]) is int and jobs["total_count"]==len(jobs["jobs"])==1,
         "the complete fixed original capture job population")
    job,=jobs["jobs"]
    fields=("id","run_id","run_attempt","head_sha","name","status","conclusion")
    core={key:job[key] for key in fields}
    core["steps"]=[{key:row[key] for key in ("number","name","status","conclusion")} for row in job["steps"]]
    need(json.dumps(core,sort_keys=True,allow_nan=False)==json.dumps(contract["source_expected_job"],sort_keys=True,allow_nan=False)
         and [row["number"] for row in job["steps"] if row["conclusion"]=="failure"]==[4],
         "all original nine step identities, types and outcomes including the transport failure")
    need(type(artifacts["total_count"]) is int and artifacts["total_count"]==len(artifacts["artifacts"])
         and 1<=artifacts["total_count"]<=100,"complete source artifact listing without omitted pages")
    matches=[row for row in artifacts["artifacts"] if row["id"]==contract["artifact_id"]]
    need(len(matches)==1,"one complete original finalized capture artifact")
    artifact,=matches
    need(artifact["name"]==contract["artifact_name"] and artifact["size_in_bytes"]==contract["zip"]["bytes"]
         and artifact["digest"]=="sha256:"+contract["zip"]["sha256"] and artifact["expired"] is False
         and artifact["workflow_run"]["id"]==contract["source_run"]
         and artifact["workflow_run"]["head_sha"]==contract["source_head"],
         "whole fixed capture artifact, original successful upload and exact failed-run provenance")
    return dict(run=run,jobs=jobs,artifacts=artifacts,artifact=artifact)

def archive(zip_path,contract,output):
    records,names,bare_names=[],set(),set()
    selected={}
    expected=set(contract["original_members"])
    with zipfile.ZipFile(zip_path,"r") as source:
        infos=source.infolist()
        save(output/"complete-ZIP-central-directory.json",dict(member_count=len(infos),
            members=[dict(filename=row.filename,orig_filename=row.orig_filename,
                bytes=row.file_size,compressed_bytes=row.compress_size,CRC=row.CRC,
                flags=row.flag_bits,compression=row.compress_type,external_attr=row.external_attr,
                create_system=row.create_system,timestamp=list(row.date_time),header_offset=row.header_offset,
                extra=identity(row.extra),comment=identity(row.comment),directory=row.is_dir()) for row in infos]))
        need(len(infos)==contract["original_member_count"]==contract["max_members"]==17,
             "all and only seventeen original captured files")
        need(sum(row.file_size for row in infos)<=contract["source_archive_directory"]["maximum_uncompressed_bytes"],
             "complete original ZIP fits one existing64MiB bundle without truncation")
        for info in infos:
            name=info.filename
            path=helper_normalized(name)
            need(name==info.orig_filename and not info.is_dir() and name not in names and name not in bare_names
                 and name in expected,"exact unique canonical original file, not directory or duplicate alias")
            names.add(name)
            bare_names.add(name)
            need(not(info.flag_bits&1) and info.compress_type in (zipfile.ZIP_STORED,zipfile.ZIP_DEFLATED)
                 and 0<=info.file_size<=contract["max_member_bytes"],
                 "ordinary bounded complete original ZIP data")
            kind=stat.S_IFMT(info.external_attr>>16)
            need(kind in (0,stat.S_IFREG),"no original symlink, device or executable archive loading")
            destination=output/"original-artifact"/path
            destination.parent.mkdir(parents=True,exist_ok=True)
            digest,count=hashlib.sha256(),0
            with source.open(info,"r") as stream,destination.open("xb") as target:
                while block:=stream.read(1<<20):
                    count+=len(block)
                    need(count<=info.file_size,"no bytes past original member extent")
                    digest.update(block)
                    need(target.write(block)==len(block),"complete original member write")
            need(count==info.file_size,"every original member through EOF and ZIP CRC")
            fact=dict(bytes=count,sha256=digest.hexdigest())
            raw,_=read_source(destination,fact)
            need(len(raw)==count,"whole original saved file readback")
            records.append(dict(name=name,identity=fact,compressed_bytes=info.compress_size,
                CRC=info.CRC,flags=info.flag_bits,compression=info.compress_type,
                external_attr=info.external_attr,create_system=info.create_system,
                timestamp=list(info.date_time),header_offset=info.header_offset,
                extra=identity(info.extra),comment=identity(info.comment),directory=False))
            selected[name]=fact
        need(names==expected,"no original member omitted or undeclared member substituted")
        comment=identity(source.comment)
    return dict(members=records,member_count=len(records),comment=comment,
        complete_uncompressed_bytes=sum(row["identity"]["bytes"] for row in records),
        complete_retained_evidence=selected,every_member_read_through_EOF_and_CRC=True,
        every_original_file_retained=True,archived_source_executed=False)

def no_duplicate_keys(pairs):
    result = {}
    for key, value in pairs:
        need(key not in result, "no duplicate JSON keys")
        result[key] = value
    return result

def parse_json(raw):
    return json.loads(raw.decode("utf-8"), object_pairs_hook=no_duplicate_keys,
                      parse_constant=lambda value: (_ for _ in ()).throw(ValueError(value)))

def helper_normalized(name):
    need(type(name) is str and name and "\x00" not in name and "\\" not in name,
         "complete nonempty relative member name")
    path = PurePosixPath(name)
    need(not path.is_absolute() and str(path) == name
         and all(part not in ("",".","..") for part in path.parts), "exact relative member components")
    return path

def validate_capture(contract,helper,retained,output,archive_proof,complete_raw_members=None):
    root=output/"original-artifact"
    captured=archive_proof["complete_retained_evidence"]
    need(set(captured)==set(contract["original_members"]),"whole actual17-file original population")
    if complete_raw_members is not None:
        need(type(complete_raw_members) is dict and set(complete_raw_members)==set(captured),
             "every restored original member supplied exactly once")
    def raw(name):
        need(name in captured,"one declared original complete member")
        if complete_raw_members is None:
            return read_source(root/helper_normalized(name),captured[name])[0]
        result=complete_raw_members[name]
        need(type(result) is bytes and identity(result)==captured[name],
             "whole restored original member equals the authenticated capture identity")
        return result
    wanted=contract["original_manifest"]
    manifest_raw=raw(wanted["path"])
    need(identity(manifest_raw)==dict(bytes=wanted["bytes"],sha256=wanted["sha256"]),
         "the exact whole58737-byte original manifest from the actual failed capture")
    manifest=parse_json(manifest_raw)
    c=contract["original_capture_contract_data"]
    original_contract_raw=retained[ROOT/contract["original_capture_contract"]["path"]][0]
    need(parse_json(original_contract_raw)==c and identity(original_contract_raw)
         ==dict(bytes=contract["original_capture_contract"]["bytes"],sha256=contract["original_capture_contract"]["sha256"]),
         "whole fixed original capture contract, no caller substituted summary")
    capture_path=ROOT/contract["original_capture_source"]["path"]
    spec=importlib.util.spec_from_file_location("original_log_parts_trusted_current_capture_predicates",capture_path)
    original=importlib.util.module_from_spec(spec)
    exec(compile(retained[capture_path][0],str(capture_path),"exec",dont_inherit=True,optimize=0),original.__dict__)
    need(set(manifest)=={"schema","source_contract","complete_current_sources","complete_current_source_physical_readback",
         "complete_original_targets","complete_original_log_bytes","complete_original_log_encoded_characters",
         "native_or_Torch_executed","original_workflows_reexecuted","original_failures_reclassified",
         "application_qualified","full_PyTorch_rewrite_complete"}
         and manifest["schema"]=="heptatorch.complete-original-failed-job-logs.manifest.v1"
         and manifest["source_contract"]==identity(original_contract_raw),
         "all original manifest fields and complete capture-source identity")
    for key in ("native_or_Torch_executed","original_workflows_reexecuted","original_failures_reclassified",
                "application_qualified","full_PyTorch_rewrite_complete"):
        need(manifest[key] is False,"unchanged original scope: "+key)
    pins=contract["complete_capture_source_pins"]
    need(manifest["complete_current_sources"]==pins
         and set(manifest["complete_current_source_physical_readback"])==set(pins)
         and c["source_files"]==list(pins),"all six complete original source and physical records")
    for path,fact in pins.items():
        saved=raw("complete-current-sources/"+path)
        need(identity(saved)==fact and saved==retained[ROOT/path][0],
             "each entire archived original source equals its fixed current trusted source")
        physical=manifest["complete_current_source_physical_readback"][path]
        fields={"st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink"}
        need(set(physical)==fields and all(type(value) is str and re.fullmatch(r"0|[1-9][0-9]*",value)
             for value in physical.values()) and int(physical["st_size"])==len(saved)
             and stat.S_ISREG(int(physical["st_mode"])) and int(physical["st_nlink"])>=1,
             "all seven lossless original source physical fields retained without host projection")
    rows=manifest["complete_original_targets"]
    need(type(rows) is list and len(rows)==2,"two whole original logs and metadata populations")
    expected_members=set(["complete-original-logs.json"]+["complete-current-sources/"+p for p in pins])
    total,encoded=0,0
    metadata={}
    for row,target in zip(rows,c["targets"]):
        need(set(row)=={"target","complete_original_run","complete_original_job","complete_metadata_files",
             "original_log_member","original_log","compressed_log","original_chunks","encoded_characters",
             "complete_log_HTTP_readback","complete_run_HTTP_readback","complete_job_HTTP_readback",
             "exact_failed_source_bound_before_and_after_whole_log"} and row["target"]==target
             and row["exact_failed_source_bound_before_and_after_whole_log"] is True,
             "whole original target, every receipt field and before/after binding")
        name=target["name"]
        files={suffix:name+"/"+suffix for suffix in ("run.before.json","job.before.json","run.after.json","job.after.json")}
        need(set(row["complete_metadata_files"])==set(files.values()),"all four whole original API files")
        values={}
        for suffix,path in files.items():
            current=raw(path)
            fact=row["complete_metadata_files"][path]
            need(set(fact)=={"bytes","sha256"} and type(fact["bytes"]) is int
                 and 0<len(current)<=c["maximum_metadata_bytes"] and identity(current)==fact,
                 "every original before/after metadata byte and fixed identity")
            values[suffix]=parse_json(current)
            expected_members.add(path)
        original.bind_original(values["run.before.json"],values["job.before.json"],target,c["repository"])
        original.bind_original(values["run.after.json"],values["job.after.json"],target,c["repository"])
        need(values["run.before.json"]==row["complete_original_run"]
             and values["job.before.json"]==row["complete_original_job"],
             "entire original before metadata objects equal their full raw retained files")
        log_name=name+"/original-job.log"
        log=raw(log_name)
        fact=row["original_log"]
        need(row["original_log_member"]==log_name and set(fact)=={"bytes","sha256"}
             and type(fact["bytes"]) is int and 0<len(log)<=c["maximum_log_bytes"]
             and identity(log)==fact,"all original raw log bytes through exact complete SHA and EOF")
        expected_members.add(log_name)
        compressed=row["compressed_log"]
        need(set(compressed)=={"bytes","sha256"} and type(compressed["bytes"]) is int and compressed["bytes"]>0
             and re.fullmatch(r"[0-9a-f]{64}",compressed["sha256"])
             and type(row["original_chunks"]) is int and type(row["encoded_characters"]) is int
             and row["encoded_characters"]==4*((compressed["bytes"]+2)//3)
             and row["original_chunks"]==(row["encoded_characters"]+16383)//16384,
             "entire recorded original compressed-log census; not a new stdout qualification")
        prefix="https://api.github.com/repos/"+c["repository"]
        checks=[(row["complete_log_HTTP_readback"],identity(log),prefix+"/actions/jobs/"+str(target["job"])+"/logs",c["maximum_log_bytes"],True),
            (row["complete_run_HTTP_readback"],row["complete_metadata_files"][files["run.before.json"]],
             prefix+"/actions/runs/"+str(target["run"])+"/attempts/"+str(target["attempt"]),c["maximum_metadata_bytes"],False),
            (row["complete_job_HTTP_readback"],row["complete_metadata_files"][files["job.before.json"]],
             prefix+"/actions/jobs/"+str(target["job"]),c["maximum_metadata_bytes"],False)]
        for proof,expected,api,maximum,redirects in checks:
            need(set(proof)=={"complete_EOF","declared_bytes","content_encoding","complete_HTTP_wire",
                 "complete_decoded_body","complete_decoding_and_checksum_verified","original_api","redirect_hosts",
                 "authorization_sent_only_to_api_github_com","signed_redirect_URL_or_token_saved"}
                 and proof["complete_EOF"] is proof["complete_decoding_and_checksum_verified"] is True
                 and proof["original_api"]==api and proof["complete_decoded_body"]==expected
                 and proof["authorization_sent_only_to_api_github_com"] is True
                 and proof["signed_redirect_URL_or_token_saved"] is False
                 and proof["content_encoding"] in ("identity","gzip","deflate"),
                 "all original complete HTTP receipt fields and exact decoded-body identity")
            wire=proof["complete_HTTP_wire"]
            need(set(wire)=={"bytes","sha256"} and type(wire["bytes"]) is int and 0<=wire["bytes"]<=maximum
                 and re.fullmatch(r"[0-9a-f]{64}",wire["sha256"])
                 and (proof["declared_bytes"] is None or type(proof["declared_bytes"]) is int
                      and proof["declared_bytes"]==wire["bytes"])
                 and (proof["content_encoding"]!="identity" or wire==expected),
                 "complete original HTTP wire identity and declared extent")
            need(type(proof["redirect_hosts"]) is list and len(proof["redirect_hosts"])<=5
                 and (redirects or proof["redirect_hosts"]==[])
                 and all(type(host) is str and original.allowed_redirect("https://"+host+"/")
                         for host in proof["redirect_hosts"]),
                 "complete original redirect hostname census without saved authorization")
        total+=len(log)
        encoded+=row["encoded_characters"]
        metadata[name]=dict(complete_before_run=values["run.before.json"],complete_before_job=values["job.before.json"],
            complete_after_run=values["run.after.json"],complete_after_job=values["job.after.json"],
            complete_raw_metadata_identities=row["complete_metadata_files"],complete_raw_log=identity(log))
    need(expected_members==set(captured) and total==manifest["complete_original_log_bytes"]
         ==contract["original_log_bytes"] and total<=c["maximum_combined_log_bytes"]
         and encoded==manifest["complete_original_log_encoded_characters"]==contract["original_log_encoded_characters"]
         and encoded+contract["original_manifest_encoded_characters"]==contract["original_encoded_characters"]
         and contract["original_encoded_characters"]>c["maximum_encoded_stdout_characters"],
         "whole original17-file EOF and actual unchanged transport failure census")
    requested={}
    for name in sorted(expected_members):
        role=("complete-original-failed-job-log" if name.endswith("/original-job.log") else
              "complete-original-failed-job-log-manifest" if name=="complete-original-logs.json" else
              "complete-original-capture-source" if name.startswith("complete-current-sources/") else
              "complete-original-before-after-API")
        requested["original-artifact/"+name]=role
    scope=dict(original_capture_run=contract["source_run"],original_capture_job=contract["source_job"],
        original_capture_head=contract["source_head"],original_capture_remains="failure",
        original_ZIP=contract["zip"],complete_original_manifest=identity(manifest_raw),
        complete_original_members=17,complete_original_sources=6,complete_original_API_files=8,
        complete_original_logs=2,complete_original_log_bytes=total,
        complete_original_metadata=metadata,complete_original_recorded_encoded_characters=contract["original_encoded_characters"],
        original_encoded_stdout_limit=c["maximum_encoded_stdout_characters"],
        original_encoded_stdout_bound_was_exceeded=True,all_original_raw_files_retained=True,
        source_full_ZIP_and_every_member_CRC_read=True,archived_source_executed=False,
        original_failure_reclassified=False,original_workflows_reexecuted=False,
        native_or_Torch_executed=False,application_qualified=False,full_PyTorch_rewrite_complete=False)
    return requested,scope

def complete_payload_census(files,contract):
    expected=["original-artifact/"+name for name in contract["original_members"]]
    need([row["path"] for row in files]==expected and len(files)==17,
         "the complete ordered original17-file population, with no omissions or extra projections")
    roles={}
    for row in files:
        name=row["path"][len("original-artifact/"):]
        wanted=("complete-original-failed-job-log" if name.endswith("/original-job.log") else
                "complete-original-failed-job-log-manifest" if name=="complete-original-logs.json" else
                "complete-original-capture-source" if name.startswith("complete-current-sources/") else
                "complete-original-before-after-API")
        need(row["role"]==wanted,"every entire original file retains its declared role")
        roles[wanted]=roles.get(wanted,0)+1
    need(roles=={"complete-original-failed-job-log":2,"complete-original-failed-job-log-manifest":1,
         "complete-original-capture-source":6,"complete-original-before-after-API":8},
         "all original logs, complete manifest, whole source snapshots and before/after APIs")
    return dict(files=len(files),bytes=sum(row["identity"]["bytes"] for row in files),
        complete_paths=[row["path"] for row in files],roles=roles,
        selected_file_bytes_omitted=False,selected_files_summarized=False,
        original_failure_reclassified=False)

def pack_payloads(output,requested,contract):
    files,parts,work = [],[],[]
    total,digest = 0,hashlib.sha256()
    limit = contract["max_report_bytes"]
    try:
        for name,role in sorted(requested.items()):
            path = output/helper_normalized(name)
            raw,before = read_source(path)
            start,cursor = total,0
            need(total+len(raw)<=contract["source_archive_directory"]["maximum_uncompressed_bytes"],
                 "all selected complete original files fit the explicit64MiB transport budget")
            while cursor<len(raw):
                index=total//limit
                need(index<contract["maximum_bundles"],"complete payload fits the one explicit64MiB bundle")
                if index==len(work):
                    member=contract["bundle_members"][index]
                    work.append(dict(member=member,offset=total,bytes=0,digest=hashlib.sha256(),
                                     stream=(output/member).open("xb")))
                row=work[index]
                count=min(len(raw)-cursor,limit-row["bytes"])
                block=raw[cursor:cursor+count]
                need(count>0,"every original byte advances the complete bounded bundle")
                row["stream"].write(block)
                row["digest"].update(block)
                digest.update(block)
                row["bytes"]+=count
                total+=count
                cursor+=count
            current,after = read_source(path)
            need(current==raw and after==before,"whole selected original payload stable during packing")
            files.append(dict(path=name,role=role,bundle_offset=start,identity=identity(raw)))
    finally:
        for row in work:
            row["stream"].close()
    need(total>0 and len(work)<=contract["maximum_bundles"]
         and sum(row["identity"]["bytes"] for row in files)==total,
         "every original file remains complete in the ordered whole payload stream")
    bundles=[]
    for index,row in enumerate(work):
        expected=dict(bytes=row["bytes"],sha256=row["digest"].hexdigest())
        raw,_=read_source(output/row["member"],expected)
        need(0<len(raw)<=limit and (index==len(work)-1 or len(raw)==limit),
             "each complete bundle has the original64MiB ceiling and exact preceding boundary")
        local=[]
        for offset in range(0,len(raw),contract["part_bytes"]):
            part=dict(index=len(parts),offset=row["offset"]+offset,bundle_index=index,
                      bundle_part_index=len(local),bundle_offset=offset,
                      **identity(raw[offset:offset+contract["part_bytes"]]))
            local.append(part)
            parts.append(part)
        need(1<=len(local)<=contract["maximum_parts_per_bundle"]
             and sum(part["bytes"] for part in local)==len(raw),"all whole bytes of each64MiB bundle")
        bundles.append(dict(member=row["member"],offset=row["offset"],identity=expected,
                            parts=local,part_count=len(local)))
    need(1<=len(parts)<=contract["maximum_parts"]
         and len(parts)==(total+contract["part_bytes"]-1)//contract["part_bytes"]
         and sum(row["bytes"] for row in parts)==total,"complete flat bounded part matrix and exact full EOF")
    return dict(layout="ordered-complete-file-stream-in-bounded-bundles.v2",
                identity=dict(bytes=total,sha256=digest.hexdigest()),files=files,bundles=bundles,
                parts=parts,part_count=len(parts),part_bytes=contract["part_bytes"])


def artifact_inventory(output):
    result = {}
    for directory,dirs,names in os.walk(output,followlinks=False):
        for name in dirs:
            need(not (Path(directory)/name).is_symlink(), "only own ordinary artifact directories")
        for name in names:
            path = Path(directory)/name
            need(path.relative_to(output).as_posix() not in ("payload-plan.json","readback.json"),
                 "complete artifact inventory precedes its two own index reports")
            raw,_ = read_source(path)
            result[path.relative_to(output).as_posix()] = identity(raw)
    return result

def prepare_payloads(args,contract,helper,retained,output,zip_path):
    token=os.environ.pop("GITHUB_TOKEN")
    metadata=official(contract,helper,token,output)
    zip_fact=helper.download(contract,token,zip_path)
    del token
    archive_proof=archive(zip_path,contract,output)
    save(output/"complete-received-ZIP-readback.json",archive_proof)
    requested,scope=validate_capture(contract,helper,retained,output,archive_proof)
    packed=pack_payloads(output,requested,contract)
    population=complete_payload_census(packed["files"],contract)
    need(packed["identity"]["bytes"]==archive_proof["complete_uncompressed_bytes"],
         "every whole original ZIP file byte is represented once in the complete payload")
    source_bindings=source_recheck(retained,output)
    inventory=artifact_inventory(output)
    expected={"original-artifact/"+name for name in contract["original_members"]}
    expected|={"sources/"+path.relative_to(ROOT).as_posix() for path in retained}
    expected|={"source-run.json","source-jobs.json","source-artifacts.json",
               "complete-ZIP-central-directory.json","complete-received-ZIP-readback.json"}
    expected|={row["member"] for row in packed["bundles"]}
    need(set(inventory)==expected and len(inventory)+2<=contract["prepared_max_members"]
         and sum(row["bytes"] for row in inventory.values())<=contract["max_total_uncompressed_bytes"],
         "entire prepared original/source/API/bundle inventory within unchanged artifact bounds")
    manifest=dict(schema="heptatorch.complete-original-job-logs.parts-manifest.v1",
        source_artifact=contract["artifact_id"],source_zip=zip_fact,source_run=contract["source_run"],
        source_job=contract["source_job"],source_head=contract["source_head"],
        complete_payload=packed,complete_artifact_payloads=inventory,
        expected_complete_population=population,whole_original_failure_scope=scope,
        complete_original_capture_manifest=contract["original_manifest"],
        original_failure_reclassified=False,failed_poststate_inferred=False,native_or_Torch_executed=False)
    manifest_raw=(json.dumps(manifest,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
    need(len(manifest_raw)<=contract["max_report_bytes"],"whole manifest stays within existing complete-report bound")
    with (output/"payload-plan.json").open("xb") as stream:
        need(stream.write(manifest_raw)==len(manifest_raw),"whole fresh payload plan write")
    need((output/"payload-plan.json").read_bytes()==manifest_raw,"whole payload plan readback")
    receipt=dict(schema="heptatorch.complete-original-job-logs.preparation.v1",
        status="PASS_COMPLETE_FAILED_CAPTURE_ZIP_AND_ALL_ORIGINAL_LOG_BYTES",
        official_source=metadata,whole_original_capture_ZIP=zip_fact,
        complete_capture_archive_readback=archive_proof,whole_original_failure_scope=scope,
        complete_manifest=identity(manifest_raw),complete_receiver_sources=source_bindings,
        original_failure_reclassified=False,failed_poststate_inferred=False,archived_source_executed=False,
        native_or_Torch_executed=False,original_boundary_suite_qualified=False)
    save(output/"readback.json",receipt)
    final_expected=dict(inventory,**{"payload-plan.json":identity(manifest_raw),
        "readback.json":identity(read_source(output/"readback.json")[0])})
    final_actual={}
    for path in sorted(output.rglob("*")):
        need(not path.is_symlink(),"no final prepared artifact redirection")
        if path.is_file():
            final_actual[path.relative_to(output).as_posix()]=identity(read_source(path)[0])
    need(final_actual==final_expected and len(final_actual)<=contract["prepared_max_members"]
         and sum(row["bytes"] for row in final_actual.values())<=contract["max_total_uncompressed_bytes"],
         "all actual prepared files including both whole indexes fit the unchanged complete artifact bounds")
    need(source_recheck(retained,output)==source_bindings,
         "all complete source bytes and physical identities retained through preparation")
    emitted=helper.binary_chunks("payload-plan.json",manifest_raw,"complete-original-failed-log-parts-manifest")
    need(sum(len(row["encoded"]) for row in emitted)<=contract["maximum_encoded_stdout_characters"],
         "whole prepare manifest remains within the unchanged2MiB encoded stdout bound")
    with Path(os.environ["GITHUB_OUTPUT"]).open("a",encoding="utf-8") as stream:
        stream.write("matrix="+json.dumps(dict(include=[dict(part=row["index"]) for row in packed["parts"]]),
                     sort_keys=True,separators=(",",":"))+"\n")
        stream.write("manifest_sha256="+identity(manifest_raw)["sha256"]+"\n")
    for record in emitted:
        print(json.dumps(record,sort_keys=True,separators=(",",":")),flush=True)
    print(json.dumps(dict(status="COMPLETE_ORIGINAL_FAILED_LOG_PARTS_MANIFEST",
        manifest_identity=identity(manifest_raw),part_count=packed["part_count"],
        whole_payload=packed["identity"],bundle_count=len(packed["bundles"])),sort_keys=True),flush=True)
    print(json.dumps(dict(status=receipt["status"],whole_original_capture_ZIP=zip_fact,
        whole_payload=packed["identity"],part_count=packed["part_count"],bundle_count=len(packed["bundles"]),
        complete_files=len(packed["files"]),original_failure_reclassified=False,
        native_or_Torch_executed=False),sort_keys=True),flush=True)

def prepared_official(args,contract,helper,token,output):
    run_id=int(os.environ["GITHUB_RUN_ID"])
    attempt=int(os.environ["GITHUB_RUN_ATTEMPT"])
    run=helper.api_json(contract,"/actions/runs/"+str(run_id)+"/attempts/"+str(attempt),token,output/"prepared-run.json")
    first=helper.api_json(contract,"/actions/runs/"+str(run_id)+"/attempts/"+str(attempt)+"/jobs?per_page=100&page=1",
                          token,output/"prepared-jobs-1.json")
    need(type(first["total_count"]) is int and 2<=first["total_count"]<=contract["maximum_parts"]+1,
         "entire prepare plus at-most64 complete part jobs")
    pages=[first]
    for page in range(2,(first["total_count"]+99)//100+1):
        pages.append(helper.api_json(contract,"/actions/runs/"+str(run_id)+"/attempts/"+str(attempt)+"/jobs?per_page=100&page="+str(page),
                                     token,output/("prepared-jobs-"+str(page)+".json")))
    rows=[row for page in pages for row in page["jobs"]]
    need(all(page["total_count"]==first["total_count"] for page in pages)
         and len(rows)==len({row["id"] for row in rows})==first["total_count"],
         "all official job pages and exact complete unique job population")
    artifact=helper.api_json(contract,"/actions/artifacts/"+str(args.prepared_artifact),token,output/"prepared-artifact.json")
    need(run["id"]==run_id and run["run_attempt"]==attempt
         and run["head_sha"]==os.environ["GITHUB_SHA"] and run["path"]==contract["prepared_workflow"]
         and run["status"] in ("queued","in_progress"),
         "immutable current receiver run; retain corrected queued aggregate-state compatibility")
    prepared=[row for row in rows if row["name"]==contract["prepared_job"]]
    need(len(prepared)==1 and prepared[0]["status"]=="completed" and prepared[0]["conclusion"]=="success"
         and prepared[0]["run_id"]==run_id and prepared[0]["run_attempt"]==attempt
         and prepared[0]["head_sha"]==os.environ["GITHUB_SHA"],
         "one actually successful complete original-log preparation")
    prefix=contract["prepared_artifact_prefix"]+"-"+str(run_id)+"-"+str(attempt)
    need(artifact["id"]==args.prepared_artifact and artifact["expired"] is False
         and artifact["name"] in (prefix,prefix+"-retry") and artifact["digest"]=="sha256:"+args.prepared_sha256
         and 0<artifact["size_in_bytes"]<=contract["max_total_uncompressed_bytes"]
         and artifact["workflow_run"]["id"]==run_id
         and artifact["workflow_run"]["head_sha"]==os.environ["GITHUB_SHA"],
         "entire successful preparation artifact and exact same-run provenance")
    return dict(run=run,job_pages=pages,artifact=artifact),dict(
        bytes=artifact["size_in_bytes"],sha256=args.prepared_sha256)

def emit_payload_part(args,contract,helper,retained,output,zip_path):
    need(args.index is not None and args.prepared_artifact is not None
         and args.prepared_sha256 is not None and args.manifest_sha256 is not None
         and re.fullmatch(r"[0-9a-f]{64}",args.prepared_sha256)
         and re.fullmatch(r"[0-9a-f]{64}",args.manifest_sha256),
         "complete independent successful preparation identity and one part index")
    token = os.environ.pop("GITHUB_TOKEN")
    metadata,expected_zip = prepared_official(args,contract,helper,token,output)
    prepared_contract = dict(contract,artifact_id=args.prepared_artifact,zip=expected_zip)
    zip_fact = helper.download(prepared_contract,token,zip_path)
    del token
    selected,archive_proof = prepared_archive(zip_path,contract)
    manifest_raw = selected["payload-plan.json"]
    need(identity(manifest_raw)["sha256"] == args.manifest_sha256,
         "whole actual preparation manifest identity supplied by the successful preparation job")
    manifest = helper.parse_json(manifest_raw)
    preparation = helper.parse_json(selected["readback.json"])
    need(manifest["schema"]=="heptatorch.complete-original-job-logs.parts-manifest.v1"
         and manifest["source_artifact"]==contract["artifact_id"] and manifest["source_zip"]==contract["zip"]
         and manifest["source_run"]==contract["source_run"] and manifest["source_job"]==contract["source_job"]
         and manifest["source_head"]==contract["source_head"]
         and preparation["schema"]=="heptatorch.complete-original-job-logs.preparation.v1"
         and preparation["status"]=="PASS_COMPLETE_FAILED_CAPTURE_ZIP_AND_ALL_ORIGINAL_LOG_BYTES"
         and preparation["complete_manifest"]==identity(manifest_raw)
         and preparation["whole_original_capture_ZIP"]==contract["zip"]
         and preparation["whole_original_failure_scope"]==manifest["whole_original_failure_scope"],
         "entire preparation bound to the exact original failed capture ZIP and complete log scope")
    for value in (manifest,preparation):
        need(value["original_failure_reclassified"] is False and value["failed_poststate_inferred"] is False
             and value["native_or_Torch_executed"] is False,"original failures are never promoted")
    need(preparation["archived_source_executed"] is False
         and preparation["original_boundary_suite_qualified"] is False,
         "pure original-byte preparation does not execute source or confer native qualification")
    scope=manifest["whole_original_failure_scope"]
    need(scope["original_capture_run"]==contract["source_run"]
         and scope["original_capture_job"]==contract["source_job"]
         and scope["original_capture_head"]==contract["source_head"]
         and scope["original_capture_remains"]=="failure" and scope["original_ZIP"]==contract["zip"]
         and scope["complete_original_manifest"]==dict(bytes=contract["original_manifest"]["bytes"],
                                                     sha256=contract["original_manifest"]["sha256"])
         and scope["complete_original_members"]==17 and scope["complete_original_sources"]==6
         and scope["complete_original_API_files"]==8 and scope["complete_original_logs"]==2
         and scope["complete_original_log_bytes"]==contract["original_log_bytes"]
         and scope["complete_original_recorded_encoded_characters"]==contract["original_encoded_characters"]
         and scope["original_encoded_stdout_limit"]==contract["maximum_encoded_stdout_characters"]
         and scope["original_encoded_stdout_bound_was_exceeded"] is True
         and scope["all_original_raw_files_retained"] is True
         and scope["source_full_ZIP_and_every_member_CRC_read"] is True,
         "complete original logged capture failure and all17 files survive restoration")
    for key in ("archived_source_executed","original_failure_reclassified","original_workflows_reexecuted",
                "native_or_Torch_executed","application_qualified","full_PyTorch_rewrite_complete"):
        need(scope[key] is False,"unchanged whole original-log scope: "+key)
    rows = {row["name"]:row for row in archive_proof["members"] if not row["directory"]}
    expected_members = manifest["complete_artifact_payloads"]
    need(set(rows) == set(expected_members)|{"payload-plan.json","readback.json"},
         "all prepared artifact files are declared exactly; no extra or missing selected inputs")
    for name,fact in expected_members.items():
        need(rows[name]["identity"] == fact, "every complete prepared input retained through full ZIP CRC/EOF")
    for path,(raw,_) in retained.items():
        name = "sources/"+path.relative_to(ROOT).as_posix()
        need(name in rows and rows[name]["identity"] == identity(raw),
             "whole actual preparing source equals this independently pinned receiver source")
    bundle = manifest["complete_payload"]
    need(set(bundle)=={"layout","identity","files","bundles","parts","part_count","part_bytes"}
         and bundle["layout"]=="ordered-complete-file-stream-in-bounded-bundles.v2"
         and bundle["part_bytes"]==contract["part_bytes"]
         and type(bundle["bundles"]) is list and 1<=len(bundle["bundles"])<=contract["maximum_bundles"],
         "whole exact complete diagnostic bundle layout, never a partial original file")
    rebuilt,parts,offset=[],[],0
    for index,value in enumerate(bundle["bundles"]):
        need(set(value)=={"member","offset","identity","parts","part_count"}
             and value["member"]==contract["bundle_members"][index] and value["offset"]==offset,
             "exact ordered canonical whole bundle members and contiguous global offsets")
        member_raw=selected[value["member"]]
        need(identity(member_raw)==value["identity"] and 0<len(member_raw)<=contract["max_report_bytes"]
             and (index==len(bundle["bundles"])-1 or len(member_raw)==contract["max_report_bytes"]),
             "every whole actual bounded64MiB bundle is independently SHA256 checked")
        local=[]
        for local_offset in range(0,len(member_raw),contract["part_bytes"]):
            row=dict(index=len(parts),offset=offset+local_offset,bundle_index=index,
                     bundle_part_index=len(local),bundle_offset=local_offset,
                     **identity(member_raw[local_offset:local_offset+contract["part_bytes"]]))
            local.append(row)
            parts.append(row)
        need(local==value["parts"] and len(local)==value["part_count"]
             and 1<=len(local)<=contract["maximum_parts_per_bundle"],
             "all complete original per-bundle1MiB intervals are reconstructed independently")
        rebuilt.append(member_raw)
        offset+=len(member_raw)
    need(set(selected)=={"payload-plan.json","readback.json"}|{row["member"] for row in bundle["bundles"]},
         "exact complete present bundle population; no missing or additional bundle")
    raw=b"".join(rebuilt)
    need(identity(raw)==bundle["identity"] and len(raw)==offset
         and 0<len(raw)<=contract["source_archive_directory"]["maximum_uncompressed_bytes"]
         and preparation["complete_capture_archive_readback"]["member_count"]
             ==contract["source_archive_directory"]["member_count"]
         and preparation["complete_capture_archive_readback"]["complete_uncompressed_bytes"]
             ==len(raw),
         "every original diagnostic byte retained under the authenticated full source ZIP extent")
    need(complete_payload_census(bundle["files"],contract)==manifest["expected_complete_population"],
         "complete explicit payload population is unchanged across artifact restoration")
    files_end=0
    seen=set()
    for row in bundle["files"]:
        name=str(helper_normalized(row["path"]))
        fact=row["identity"]
        need(name not in seen and row["bundle_offset"]==files_end
             and name in rows and rows[name]["identity"]==fact
             and identity(raw[files_end:files_end+fact["bytes"]])==fact,
             "every whole original file, including a cross-bundle file, retains its complete exact SHA256")
        seen.add(name)
        files_end+=fact["bytes"]
    need(files_end==len(raw),"no omitted or trailing complete original payload bytes")
    originals={}
    for entry in bundle["files"]:
        name=entry["path"]
        need(name.startswith("original-artifact/"),"whole original file namespace")
        first=entry["bundle_offset"]
        originals[name[len("original-artifact/"):]]=raw[first:first+entry["identity"]["bytes"]]
    wanted_again,scope_again=validate_capture(contract,helper,retained,output,
        preparation["complete_capture_archive_readback"],originals)
    need(wanted_again=={entry["path"]:entry["role"] for entry in bundle["files"]}
         and scope_again==scope,"every original source/log/before-after API independently rechecked after restoration")
    need(parts==bundle["parts"] and len(parts)==bundle["part_count"]
         and 1<=len(parts)<=contract["maximum_parts"]
         and len(parts)==(len(raw)+contract["part_bytes"]-1)//contract["part_bytes"]
         and 0<=args.index<len(parts),"entire explicit flat part matrix reconstructed from all complete bundles")
    row=parts[args.index]
    selected_bundle=bundle["bundles"][row["bundle_index"]]
    part=raw[row["offset"]:row["offset"]+row["bytes"]]
    need(identity(part)==dict(bytes=row["bytes"],sha256=row["sha256"]),
         "the selected whole interval has exactly its reconstructed original bytes")
    member="payload-bytes.bin.part-"+str(args.index).zfill(3)
    (output/member).write_bytes(part)
    (output/"payload-plan.json").write_bytes(manifest_raw)
    source_bindings = source_recheck(retained,output)
    receipt = dict(schema="heptatorch.complete-original-job-logs.part-readback.v1",
        status="PASS_COMPLETE_CAPTURE_PREPARATION_AND_ORIGINAL_LOG_PART",
        official_preparation=metadata,whole_preparation_ZIP=zip_fact,
        complete_preparation_archive_readback=archive_proof,complete_manifest_identity=identity(manifest_raw),
        whole_payload=bundle["identity"],index=args.index,part=row,
        complete_bundles=[{key:value for key,value in item.items() if key!="parts"} for item in bundle["bundles"]],
        complete_receiver_sources=source_bindings,
        original_failure_reclassified=False,failed_poststate_inferred=False,
        archived_source_executed=False,native_or_Torch_executed=False,original_boundary_suite_qualified=False)
    save(output/"readback.json",receipt)
    need(source_recheck(retained,output) == source_bindings, "complete part receiver source custody through EOF")
    emitted=helper.binary_chunks(member,part,"complete-original-failed-job-log-byte-interval")
    need(sum(len(row["encoded"]) for row in emitted)<=contract["maximum_encoded_stdout_characters"],
         "the complete1MiB part stays within the unchanged2MiB encoded stdout bound")
    for record in emitted:
        record.update(whole_payload_identity=bundle["identity"],manifest_identity=identity(manifest_raw),
            part_index=args.index,part_count=len(parts),part_offset=row["offset"],part_identity=identity(part),
            bundle_index=row["bundle_index"],bundle_count=len(bundle["bundles"]),
            bundle_member=selected_bundle["member"],bundle_identity=selected_bundle["identity"],
            bundle_part_index=row["bundle_part_index"],bundle_offset=row["bundle_offset"])
        print(json.dumps(record,sort_keys=True,separators=(",",":")),flush=True)
    print(json.dumps(dict(status=receipt["status"],index=args.index,part=row,
        whole_payload=bundle["identity"],manifest_identity=identity(manifest_raw),
        bundle_count=len(bundle["bundles"]),complete_files=len(bundle["files"]),
        original_failure_reclassified=False,native_or_Torch_executed=False),sort_keys=True),flush=True)

def prepared_archive(zip_path,contract):
    selected_names = {"payload-plan.json","readback.json"} | set(contract["bundle_members"])
    selected,records,names,bare_names = {},[],set(),set()
    with zipfile.ZipFile(zip_path,"r") as source:
        infos = source.infolist()
        need(0 < len(infos) <= contract["prepared_max_members"], "bounded complete ZIP member census")
        need(sum(row.file_size for row in infos) <= contract["max_total_uncompressed_bytes"],
             "bounded complete uncompressed artifact extent")
        for info in infos:
            name = info.filename
            bare = name[:-1] if name.endswith("/") else name
            parsed = PurePosixPath(bare)
            need(info.filename == info.orig_filename and bare and not name.startswith("/")
                 and "\\" not in name and "\x00" not in name
                 and str(parsed) == bare and all(part not in ("",".","..") for part in parsed.parts)
                 and name not in names and bare not in bare_names, "exact unique relative ZIP member path")
            names.add(name)
            bare_names.add(bare)
            need(not (info.flag_bits & 1) and info.compress_type in (zipfile.ZIP_STORED,zipfile.ZIP_DEFLATED)
                 and 0 <= info.file_size <= contract["max_member_bytes"], "ordinary bounded complete ZIP data")
            mode = info.external_attr >> 16
            kind = stat.S_IFMT(mode)
            need(kind in ((0,stat.S_IFDIR) if info.is_dir() else (0,stat.S_IFREG)),
                 "only original ordinary files and directories; no source extraction")
            need(not info.is_dir() or info.file_size == 0, "empty ZIP directory payload")
            digest,count,chunks = hashlib.sha256(),0,[]
            with source.open(info,"r") as stream:
                while block := stream.read(1 << 20):
                    count += len(block)
                    need(count <= info.file_size, "no bytes beyond the complete member extent")
                    digest.update(block)
                    if name in selected_names:
                        chunks.append(block)
            need(count == info.file_size, "complete member through EOF and ZIP CRC")
            fact = dict(bytes=count,sha256=digest.hexdigest())
            records.append(dict(name=name,identity=fact,compressed_bytes=info.compress_size,
                CRC=info.CRC,flags=info.flag_bits,compression=info.compress_type,
                external_attr=info.external_attr,create_system=info.create_system,
                timestamp=list(info.date_time),header_offset=info.header_offset,
                extra=identity(info.extra),comment=identity(info.comment),directory=info.is_dir()))
            if name in selected_names:
                selected[name] = b"".join(chunks)
        need({"payload-plan.json","readback.json",contract["bundle_members"][0]}<=set(selected)
             and set(selected)<=selected_names,
             "both complete prepared metadata files and every present bounded payload bundle are retained exactly")
        comment = identity(source.comment)
    return selected,dict(members=records,member_count=len(records),comment=comment,
        complete_uncompressed_bytes=sum(row["identity"]["bytes"] for row in records),
        every_member_read_through_EOF_and_CRC=True,archived_source_executed=False)

def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "literal Python -I -S -B with assertions")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--phase",choices=("prepare","part"),required=True)
    parser.add_argument("--index",type=int)
    parser.add_argument("--prepared-artifact",type=int)
    parser.add_argument("--prepared-sha256")
    parser.add_argument("--manifest-sha256")
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--zip",type=Path,required=True)
    args = parser.parse_args()
    output,zip_path = args.output.absolute(),args.zip.absolute()
    need(not output.exists() and not zip_path.exists(), "fresh complete receiver outputs")
    output.mkdir(parents=True)
    zip_path.parent.mkdir(parents=True,exist_ok=True)
    try:
        contract,helper,retained = sources(output)
        if args.phase == "prepare":
            need(args.index is None and args.prepared_artifact is None
                 and args.prepared_sha256 is None and args.manifest_sha256 is None,
                 "complete preparation selects no partial payload")
            prepare_payloads(args,contract,helper,retained,output,zip_path)
        else:
            emit_payload_part(args,contract,helper,retained,output,zip_path)
        return 0
    except BaseException:
        save(output/"receiver-failure.json",dict(status="FAIL_COMPLETE_ORIGINAL_JOB_LOG_PARTS_READBACK",
            traceback=traceback.format_exc(),native_or_Torch_executed=False,
            original_failure_reclassified=False,failed_poststate_inferred=False))
        raise

if __name__ == "__main__":
    raise SystemExit(main())
