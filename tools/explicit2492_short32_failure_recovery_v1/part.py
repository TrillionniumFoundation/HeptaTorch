#!/usr/bin/env python3
"""Authenticate every preparation ZIP member and emit one complete bounded original failure interval."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import stat
import sys
import traceback
import zipfile

HERE=Path(__file__).resolve().parent
raw=(HERE/"recover.py").read_bytes()
if hashlib.sha256(raw).hexdigest()!="b09997b4bba469271263d1ab217cccfb92dfca400046c16da80d1196beafa507":
    raise AssertionError("complete current failure receiver source")
spec=importlib.util.spec_from_file_location("short32_complete_failure_recovery",HERE/"recover.py")
r=importlib.util.module_from_spec(spec)
exec(compile(raw,str(HERE/"recover.py"),"exec",dont_inherit=True,optimize=0),r.__dict__)
if (HERE/"recover.py").read_bytes()!=raw:
    raise AssertionError("complete receiver source changed during import")


def natural(value):
    if not re.fullmatch(r"0|[1-9][0-9]*",value):
        raise argparse.ArgumentTypeError("one canonical decimal integer")
    return int(value)


def integer(value):
    return type(value) is int and value>=0


def pin(value):
    return (type(value) is dict and set(value)=={"bytes","sha256"}
            and integer(value["bytes"]) and type(value["sha256"]) is str
            and re.fullmatch(r"[0-9a-f]{64}",value["sha256"]) is not None)


def metadata(args, contract, token, output, label):
    run=r.api_json(contract,"/actions/runs/"+str(args.run)+"/attempts/"+str(args.attempt),
                   token,output/(label+"-run.json"))
    pages,jobs=[],[]
    for page in range(1,5):
        observed=r.api_json(contract,"/actions/runs/"+str(args.run)+"/attempts/"+str(args.attempt)
            +"/jobs?per_page=100&page="+str(page),token,output/(label+"-jobs-"+str(page)+".json"))
        r.need(integer(observed["total_count"]) and type(observed["jobs"]) is list,
               "whole bounded preparation workflow job pages")
        if pages:
            r.need(observed["total_count"]==pages[0]["total_count"],"one complete job census across pages")
        pages.append(observed);jobs.extend(observed["jobs"])
        if len(jobs)==observed["total_count"]:
            break
        r.need(len(jobs)<observed["total_count"] and len(observed["jobs"])==100,
               "no missing or duplicated workflow job page")
    r.need(len(jobs)==pages[0]["total_count"] and len({job["id"] for job in jobs})==len(jobs),
           "entire workflow job census without truncation")
    r.need(type(run["id"]) is type(run["run_attempt"]) is int
           and run["id"]==args.run and run["run_attempt"]==args.attempt
           and run["head_sha"]==args.head and run["path"]==contract["recovery_workflow"]
           and run["status"] in ("queued","in_progress","completed"),
           "the actual fixed preparation workflow run and attempt")
    selected=[job for job in jobs if job["name"]=="prepare"]
    r.need(len(selected)==1,"exactly one complete preparation job")
    job,=selected
    r.need(type(job["id"]) is type(job["run_id"]) is type(job["run_attempt"]) is int
           and job["run_id"]==args.run and job["run_attempt"]==args.attempt
           and job["head_sha"]==args.head and job["status"]=="completed" and job["conclusion"]=="success"
           and [row["name"] for row in job["steps"]]==contract["preparation_step_names"]
           and all(type(row["number"]) is int and row["status"]=="completed" for row in job["steps"])
           and all(row["conclusion"]=="success" for row in job["steps"]
                   if row["name"] not in contract["upload_step_names"])
           and next(row for row in job["steps"] if row["name"]==contract["upload_step_names"][0])["conclusion"]
               in ("success","failure")
           and next(row for row in job["steps"] if row["name"]==contract["upload_step_names"][1])["conclusion"]
               in ("success","skipped"),
           "the successful preparation and every full declared step")
    artifact=r.api_json(contract,"/actions/artifacts/"+str(args.artifact),token,output/(label+"-artifact.json"))
    base_name=contract["payload"]["prepare_artifact_prefix"]+"-"+str(args.run)+"-"+str(args.attempt)
    upload_states={row["name"]:row["conclusion"] for row in job["steps"]}
    valid_names={base_name+suffix for suffix,step in zip(("", "-retry"),contract["upload_step_names"])
                 if upload_states[step]=="success"}
    r.need(type(artifact["id"]) is type(artifact["size_in_bytes"]) is int
           and artifact["id"]==args.artifact and artifact["size_in_bytes"]==args.zip_bytes
           and artifact["digest"]=="sha256:"+args.zip_sha256
           and artifact["name"] in valid_names
           and artifact["expired"] is False and artifact["workflow_run"]["id"]==args.run
           and artifact["workflow_run"]["head_sha"]==args.head,
           "complete authenticated preparation artifact identity")
    return dict(run=run,job_pages=pages,preparation_job=job,artifact=artifact)


def validate_plan(plan, contract):
    keys={"schema","original_run","original_job","original_head","original_ZIP","original_TAR",
          "original_member_count","part_bytes","payload_member","whole_payload","files","parts",
          "all_original_selected_bytes_retained","archived_code_executed","new_native_or_Torch_execution",
          "original_failure_remains","public_qualification"}
    r.need(type(plan) is dict and set(plan)==keys
           and plan["schema"]=="heptatorch.explicit2492.short32-native-failure-payload.v1"
           and type(plan["original_run"]) is type(plan["original_job"]) is int
           and plan["original_run"]==contract["run_id"] and plan["original_job"]==contract["job_id"]
           and plan["original_head"]==contract["run_head"] and plan["original_ZIP"]==contract["zip"]
           and plan["original_TAR"]==contract["tar"] and type(plan["original_member_count"]) is int
           and plan["original_member_count"]==contract["members"]
           and type(plan["part_bytes"]) is int and plan["part_bytes"]==contract["payload"]["part_bytes"]
           and plan["payload_member"]==contract["payload"]["member"]
           and pin(plan["whole_payload"]) and 0<plan["whole_payload"]["bytes"]<=contract["payload"]["maximum_bytes"]
           and plan["all_original_selected_bytes_retained"] is True
           and plan["archived_code_executed"] is plan["new_native_or_Torch_execution"] is False
           and plan["original_failure_remains"]=="failure" and plan["public_qualification"]=="HOLD",
           "every exact preparation plan field and original failure identity")
    r.need(type(plan["files"]) is list and 0<len(plan["files"])<=4096
           and type(plan["parts"]) is list
           and len(plan["parts"])==(plan["whole_payload"]["bytes"]+plan["part_bytes"]-1)//plan["part_bytes"]
           and 0<len(plan["parts"])<=contract["payload"]["maximum_parts"],
           "whole bounded file and part census")
    offset=0;names=[]
    for row in plan["files"]:
        r.need(type(row) is dict and set(row)=={"path","offset","bytes","sha256"}
               and integer(row["offset"]) and row["offset"]==offset
               and pin(dict(bytes=row["bytes"],sha256=row["sha256"])),
               "each complete original file has one contiguous exact interval")
        name=str(r.normalized(row["path"]))
        r.need(name not in ("payload-plan.json",plan["payload_member"]),"no payload/plan recursive file")
        names.append(name);offset+=row["bytes"]
    r.need(names==sorted(set(names)) and offset==plan["whole_payload"]["bytes"],
           "all complete original files exactly consume the payload")
    required={"source-contract.json","reader-source.py","source-edits.json","source-proof.json",
              "complete-source-inputs.json","original-manifest.json","original-SHA256SUMS",
              "original-native-member-readback.json","complete-archive-readback.json",
              "complete-original-diagnostics.json","recovery-result.json",
              "official-before-run.json","official-before-jobs.json","official-before-artifact.json",
              "official-after-run.json","official-after-jobs.json","official-after-artifact.json"}
    required|={"complete-members/"+name for name in contract["required_members"]}
    required|={"complete-members/"+name for name in contract["source_pins"]}
    required|={"current-source/"+name for name in contract["receiver_inputs"]}
    r.need(required<=set(names),"all mandatory complete original bytes and source/API custody retained")
    offset=0
    for index,row in enumerate(plan["parts"]):
        r.need(type(row) is dict and set(row)=={"index","offset","bytes","sha256"}
               and type(row["index"]) is int and row["index"]==index
               and integer(row["offset"]) and row["offset"]==offset
               and pin(dict(bytes=row["bytes"],sha256=row["sha256"]))
               and row["bytes"]==min(plan["part_bytes"],plan["whole_payload"]["bytes"]-offset),
               "all original fixed1MiB intervals in exact order")
        offset+=row["bytes"]
    r.need(offset==plan["whole_payload"]["bytes"],"all planned intervals consume the entire payload")
    return names


def archive(args, contract, zip_path, output):
    with zipfile.ZipFile(zip_path,"r") as source:
        infos=source.infolist()
        r.need(len(infos)<=8194 and all(info.orig_filename==info.filename and not(info.flag_bits&1)
               for info in infos),"bounded complete unencrypted preparation ZIP directory")
        seen=set();ordinary={}
        for info in infos:
            text=info.filename[:-1] if info.is_dir() else info.filename
            name=str(r.normalized(text))
            r.need(name not in seen,"no duplicate preparation path")
            seen.add(name)
            kind=stat.S_IFMT(info.external_attr>>16)
            if info.is_dir():
                r.need(info.file_size==0 and kind in (0,stat.S_IFDIR),"ordinary zero-byte ZIP directory")
                with source.open(info,"r") as stream:
                    r.need(stream.read(1)==b"","directory EOF and CRC")
            else:
                r.need(kind in (0,stat.S_IFREG),"only complete regular preparation ZIP members")
                ordinary[name]=info
        r.need("payload-plan.json" in ordinary and ordinary["payload-plan.json"].file_size==args.plan_bytes
               and args.plan_bytes<=2<<20,"the whole pinned preparation plan extent")
        plan_raw=source.read(ordinary["payload-plan.json"])
        r.need(r.identity(plan_raw)==dict(bytes=args.plan_bytes,sha256=args.plan_sha256),
               "entire original preparation plan bytes and ZIP CRC")
        (output/"payload-plan.json").write_bytes(plan_raw)
        plan=r.parse_json(plan_raw);names=validate_plan(plan,contract)
        r.need(set(ordinary)==set(names)|{"payload-plan.json",plan["payload_member"]},
               "all preparation files, the entire payload, and no unrecorded member")
        r.need(args.index<len(plan["parts"]),"one existing original bounded part index")
        selected=plan["parts"][args.index]
        r.need(ordinary[plan["payload_member"]].file_size==plan["whole_payload"]["bytes"],
               "complete original payload extent declared by the ZIP")
        rows=[];retained={}
        retained_names={"source-contract.json","reader-source.py","source-edits.json","recovery-result.json",
                        "complete-archive-readback.json","complete-original-diagnostics.json"}
        for row in plan["files"]:
            info=ordinary[row["path"]]
            r.need(info.file_size==row["bytes"],"whole original file declared extent")
            digest=hashlib.sha256();size=0;pieces=[]
            with source.open(info,"r") as stream:
                while block:=stream.read(1<<20):
                    size+=len(block);r.need(size<=row["bytes"],"original file bounded EOF")
                    digest.update(block)
                    if row["path"] in retained_names:
                        pieces.append(block)
                r.need(stream.read(1)==b"","original member complete EOF and CRC")
            observed=dict(bytes=size,sha256=digest.hexdigest())
            r.need(observed==dict(bytes=row["bytes"],sha256=row["sha256"]),
                   "every entire original preparation member is read, not only the requested interval")
            rows.append(dict(path=row["path"],identity=observed))
            if row["path"] in retained_names:
                retained[row["path"]]=b"".join(pieces)
        r.need(retained["source-contract.json"]==(HERE/"source-contract.json").read_bytes()
               and retained["reader-source.py"]==(HERE/"recover.py").read_bytes()
               and retained["source-edits.json"]==(HERE/"source-edits.json").read_bytes(),
               "the exact current sources and contract made this preparation")
        recovery=r.parse_json(retained["recovery-result.json"])
        diag=r.parse_json(retained["complete-original-diagnostics.json"])
        readback=r.parse_json(retained["complete-archive-readback.json"])
        r.need(recovery["status"]=="PASS_COMPLETE_ORIGINAL_SHORT32_FAILURE_RECOVERY_ONLY"
               and recovery["original_run"]==contract["run_id"] and recovery["original_head"]==contract["run_head"]
               and recovery["whole_ZIP"]==contract["zip"] and recovery["whole_archive"]==readback
               and readback["archive"]==contract["tar"] and readback["members"]==contract["members"]
               and recovery["diagnostics"]["report"]==r.identity(retained["complete-original-diagnostics.json"])
               and diag["status"]=="PASS_COMPLETE_ORIGINAL_SHORT32_FAILURE_BYTES_ONLY"
               and diag["original_failure_remains"]==recovery["original_failure_remains"]=="failure"
               and recovery["new_native_or_compiler_execution"] is recovery["archived_code_executed"] is False,
               "complete actual successful recovery of an unchanged original failed experiment")
        whole=hashlib.sha256();offset=0;selected_raw=bytearray()
        with source.open(ordinary[plan["payload_member"]],"r") as stream:
            for row in plan["files"]:
                digest=hashlib.sha256();left=row["bytes"]
                while left:
                    block=stream.read(min(1<<20,left))
                    r.need(block and len(block)<=left,"entire original file interval in the payload")
                    low=max(offset,selected["offset"]);high=min(offset+len(block),selected["offset"]+selected["bytes"])
                    if low<high:
                        selected_raw.extend(block[low-offset:high-offset])
                    digest.update(block);whole.update(block);offset+=len(block);left-=len(block)
                r.need(digest.hexdigest()==row["sha256"],"payload interval equals the separately read whole original file")
            r.need(stream.read(1)==b"","whole original preparation payload EOF and ZIP CRC")
        data=bytes(selected_raw)
        r.need(dict(bytes=offset,sha256=whole.hexdigest())==plan["whole_payload"]
               and r.identity(data)==dict(bytes=selected["bytes"],sha256=selected["sha256"]),
               "whole payload SHA and complete selected original interval agree")
    (output/"original-part.bin").write_bytes(data)
    r.need((output/"original-part.bin").read_bytes()==data,"complete selected original bytes written and reread")
    proof=dict(schema="heptatorch.explicit2492.short32-failure-preparation-ZIP-readback.v1",
        whole_payload=plan["whole_payload"],complete_files=rows,complete_directory_entries=len(infos),
        complete_files_read=len(rows),complete_file_intervals_read=len(plan["files"]),
        all_members_read_through_EOF_and_CRC=True,complete_plan=r.identity(plan_raw),
        selected_part=selected,archived_code_executed=False,original_failure_remains="failure")
    r.write_json(output/"complete-ZIP-readback.json",proof)
    return plan,data,proof


def main():
    parser=argparse.ArgumentParser(allow_abbrev=False)
    for key in ("index","run","attempt","artifact","zip-bytes","plan-bytes"):
        parser.add_argument("--"+key,type=natural,required=True)
    for key in ("head","zip-sha256","plan-sha256"):
        parser.add_argument("--"+key,required=True)
    parser.add_argument("--zip",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    r.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
           "literal isolated Python source reader with all assertions")
    r.need(re.fullmatch(r"[0-9a-f]{40}",args.head) and re.fullmatch(r"[0-9a-f]{64}",args.zip_sha256)
           and re.fullmatch(r"[0-9a-f]{64}",args.plan_sha256)
           and args.run==int(os.environ["GITHUB_RUN_ID"]) and args.attempt==int(os.environ["GITHUB_RUN_ATTEMPT"])
           and args.head==os.environ["GITHUB_SHA"] and 0<args.zip_bytes<=1<<30,
           "one concrete actual same-run preparation ZIP, never guessed artifact metadata")
    contract_raw=(HERE/"source-contract.json").read_bytes();contract=r.parse_json(contract_raw)
    source=r.source_proof();inputs=r.local_inputs(contract)
    output=args.output.absolute();zip_path=args.zip.absolute()
    r.need(not output.exists() and not zip_path.exists() and not zip_path.is_relative_to(output),
           "fresh complete interval evidence and separate ZIP")
    output.mkdir(parents=True,exist_ok=False);zip_path.parent.mkdir(parents=True,exist_ok=True)
    r.write_json(output/"source-proof.json",source);r.write_json(output/"complete-source-inputs.json",inputs)
    token=os.environ.pop("GITHUB_TOKEN")
    result=dict(status="FAIL_INCOMPLETE_ORIGINAL_SHORT32_FAILURE_PART",index=args.index,
        original_run=contract["run_id"],original_failure_remains="failure",
        native_executed=False,Torch_executed=False,archived_code_executed=False,public_qualification="HOLD")
    try:
        before=metadata(args,contract,token,output,"official-before")
        selected_contract=dict(repository=contract["repository"],artifact_id=args.artifact,
            zip=dict(bytes=args.zip_bytes,sha256=args.zip_sha256))
        result["whole_preparation_ZIP"]=r.download(selected_contract,token,zip_path)
        plan,data,proof=archive(args,contract,zip_path,output)
        after=metadata(args,contract,token,output,"official-after")
        r.need(before["preparation_job"]==after["preparation_job"] and before["artifact"]==after["artifact"]
               and (HERE/"source-contract.json").read_bytes()==contract_raw
               and r.local_inputs(contract)==inputs and r.source_proof()==source,
               "whole immutable preparation job/artifact and current source custody remain equal")
        result.update(status="PASS_COMPLETE_ORIGINAL_SHORT32_FAILURE_PART_ONLY",
            preparation_run=args.run,preparation_head=args.head,preparation_attempt=args.attempt,
            complete_before=before,complete_after=after,complete_ZIP_readback=proof,
            plan=r.identity((output/"payload-plan.json").read_bytes()),part=plan["parts"][args.index])
        r.bounded_export(plan["payload_member"],data,"complete-original-short32-failure-payload-part",
            dict(part_index=args.index,part_offset=plan["parts"][args.index]["offset"],
                 whole_payload=plan["whole_payload"],plan_identity=result["plan"],
                 preparation_run=args.run,preparation_attempt=args.attempt,preparation_head=args.head,
                 preparation_artifact=args.artifact,original_run=contract["run_id"],
                 original_job=contract["job_id"],original_head=contract["run_head"]))
    except BaseException:
        result["traceback"]=traceback.format_exc()
        raise
    finally:
        del token
        r.write_json(output/"part-result.json",result)
    print(json.dumps(dict(status=result["status"],part=result["part"],plan=result["plan"],
        whole_payload=plan["whole_payload"],original_failure_remains="failure",
        native_executed=False,Torch_executed=False,public_qualification="HOLD"),
        sort_keys=True,separators=(",",":")),flush=True)


if __name__=="__main__":
    main()
