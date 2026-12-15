"""Exact process authority and whole archive/native-record verification."""
import collections
import hashlib
import io
from pathlib import Path
import tarfile

def authority(B,path,expected_args,expected_stdout):
    record=B.document(B.read(path))
    B.need(record["schema"]=="heptatorch.boundary215.accepted-recovery-process-authority.v1","exact new authority schema")
    request=record["request"];launch=B.document(record["launch_raw"]["content"][0]["text"])
    status=B.document(record["status_raw"]["content"][0]["text"]);job=launch["job"]
    B.need(request["host"]==job["host"]=="desktop"
        and request["executable"]==job["executable"]=="/usr/bin/python3.12"
        and request["args"]==job["args"]==expected_args
        and request["idempotency_key"]==job["idempotency_key"]
        and request["timeout_seconds"]==180000 and request["cpu_quota_percent"]==200
        and request["memory_max_bytes"]==4294967296 and request["nice"]==5
        and request.get("cwd") is None and not request.get("env")
        and job["launch_state"]=="launched" and job["launch_error"] is None
        and job["execution_mode"]=="operator" and job["cwd"] is None and job["env_keys"]==[]
        and launch["launch"]["ok"] is True and launch["local_record_pending"] is False,
        "whole exact actually launched new recovery argv and execution identity")
    B.need(status["job_id"]==job["id"] and status["state"]=="succeeded"
        and status["exit_code"]==0 and status["output_complete"] is True
        and status["output_durable"] is True and status["terminal_publication_confirmed"] is True
        and status["cancelled"] is False and status["timed_out"] is False,
        "actual successful complete new authority, never a failed or unknown old worker")
    streams={}
    for channel in ("stdout","stderr"):
        offset=0;size=None;complete=False;chunks=[]
        for raw in record["pages_raw"]:
            page=B.document(raw["content"][0]["text"])
            B.need(page["job_id"]==job["id"],"all complete stream pages belong to the exact new job")
            item=page[channel]
            if item["offset"]!=offset:continue
            block=bytes.fromhex(item["bytes_hex"])
            B.need(block==item["text"].encode() and item["next_offset"]==offset+len(block),"entire exact stdout/stderr byte chunk")
            if size is None:size=item["size"]
            B.need(item["size"]==size,"stable full process output")
            chunks.append(block);offset+=len(block);complete=item["eof"]
            if complete:break
        counters=status["log_bytes"][channel]
        B.need(complete and offset==size==counters["stored"]==counters["seen"]
            and status["log_errors"][channel] is None and status["log_synced"][channel] is True
            and status["log_truncated"][channel] is False,"both entire untruncated output streams through actual EOF")
        streams[channel]=b"".join(chunks)
    B.need(streams["stdout"]==expected_stdout and streams["stderr"]==b"",
        "whole H output exactly equals captured child stdout plus the fixed final supervisor result")
    return dict(job_id=job["id"],authority=B.identity(path),actual_exit_code=0,
        stdout=dict(bytes=len(streams["stdout"]),sha256=B.sha(streams["stdout"])),
        stderr=dict(bytes=0,sha256=B.sha(b"")),complete_EOF=True)

def supervisor(B,process,expected,timeout):
    receipt=B.document(B.read(process/"runner.json"))
    B.need(receipt["argv"]==expected and receipt["timeout_seconds"]==timeout
        and receipt["started"] is True and receipt["exit_code"]==0
        and receipt["stdout_EOF"] is True and receipt["stderr_EOF"] is True
        and receipt["forced_cleanup"] is False and not receipt.get("timed_out")
        and not receipt.get("execution_error") and not receipt["cleanup_errors"]
        and not receipt["running_descendants_after_cleanup"] and not receipt["terminated_process_groups"],
        "exact complete unmodified supervisor invocation and clean process-tree completion")
    for stream in ("stdout","stderr"):
        B.need(B.identity(process/("runner."+stream))==dict(bytes=receipt[stream+"_bytes"],sha256=receipt[stream+"_sha256"]),
            "entire captured process stream identity")
    B.need(receipt["stderr_bytes"]==0,"empty full successful stderr")
    return receipt

def terminal(B,A,child,batch,lines):
    name=batch["name"];index=batch["index"];count=len(batch["indices"]);final=child["final"]
    B.need(child["name"]==child["path"]==name and child["geometry_index"]==index
        and child["exit_code"]==0 and child["native_sha256"]==B.NATIVE_SHA
        and set(final)==A.FINAL_FIELDS and final["all_cases_passed"] is True
        and final["batch_index"]==index and final["case_indices"]==batch["indices"]
        and [x["index"] for x in final["cases"]]==batch["indices"]
        and final["frames"]==child["frames"]==15*count
        and final["owner_observations"]==child["owner_observations"]==52*count
        and final["ordered_events"]==67*count,"exact successful complete native case terminal")
    totals=collections.Counter()
    for case in final["cases"]:
        index=case["index"];row=B.document(lines[index])
        B.need(case["reference_raw_identity"]==dict(bytes=len(lines[index]),sha256=B.sha(lines[index]))
            and case["actual_gradient_sha256"]==B.sha(bytes.fromhex(row["outputs"]["gradient"]["logical_raw"]))
            and case["frames"]==15 and case["owners"]==52 and case["events"]==67
            and case["full_reference_words_and_input_preservation"] is True
            and case["complete_Owner_rollback_and_reclamation"] is True,
            "every whole fresh reference gradient, input version, Owner, rollback and release case")
        totals.update(case["counts"])
    B.need(dict(totals)==final["actual_counts"],"all exact per-case counters")
    return totals

def native_files(c,root,child,files,current):
    B=c.B;R=c.C.raw_reader;R.E.FILES.clear()
    session=R.ReplaySession(root,child,files,B.NATIVE_SHA)
    expected={child["path"]+"/"+name for name in R.PRINCIPAL}
    expected.update(child["path"]+"/"+item["file"] for item in session.objects.values())
    B.need(set(files)==set(current)==expected,"all and only complete original native six principals and CAS")
    for name,pin in files.items():
        R.E.validate_file_record(pin)
        path=R.E.inside(root,name)
        B.need(B.file_record(path)==current[name],"all current physical raw files unchanged since the accepted replay")
        R.E.compare_file_record(R.E.file_digest(path,pin["sha256"]),pin)
    for key,item in session.objects.items():
        R.E.decode_gzip(R.E.inside(root/child["path"],item["file"]),item["bytes"],key,
            item["compressed_bytes"],item["compressed_sha256"],64<<20)
    R.E.FILES.clear()
    return dict(files=len(files),complete_original_transport=session.transport,
        all_compressed_CAS_decoded=True,actual_native_exit_code=child["exit_code"])

def archive(B,record,batch,checkpoint,report):
    name=batch["name"];arc=checkpoint["archive"];manifest_path=record/arc["manifest"]
    B.need(arc["file"]=="sealed/"+name+".tar.gz" and arc["manifest"]=="manifests/"+name+".json"
        and arc["manifest_identity"]==B.identity(manifest_path)
        and arc["every_member_reopened_and_verified"] is True,"exact fully verified recovery archive identity")
    raw=B.read(record/arc["file"])
    B.need(len(raw)==arc["bytes"] and B.sha(raw)==arc["sha256"]
        and hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==arc["git_blob_sha1"],
        "whole actual recovery archive SHA and Git blob identity")
    manifest=B.document(B.read(manifest_path));pins=manifest["files"]
    required=set(report["files"])|{"inputs/"+name+".jsonl","reports/"+name+".json","decisions/"+name+".json"}
    B.need(manifest["schema"]=="heptatorch.boundary215.recovery-archive-files.v1"
        and set(pins)==required and manifest["original_native_files"]==report["files"]
        and manifest["original_native_record"]==report["evidence_root"]
        and manifest["original_file_metadata_retained_without_fabricating_old_worker_success"] is True,
        "whole original native/input/report/decision archive population")
    for key,pin in report["files"].items():
        B.need({k:pins[key][k] for k in ("bytes","sha256","mode")}=={k:pin[k] for k in ("bytes","sha256","mode")},
            "every archived native byte preserves its actual original identity")
    for key in sorted(required-set(report["files"])):
        B.need(B.file_record(record/key)==pins[key],"entire current accepted input/report/decision physical record")
    expected=dict(pins);expected[arc["manifest"]]=B.file_record(manifest_path)
    B.need(arc["files"]==len(expected) and arc["uncompressed_bytes"]==sum(x["bytes"] for x in expected.values()),
        "complete whole archive member denominator")
    seen=set()
    with tarfile.open(fileobj=io.BytesIO(raw),mode="r:gz") as tar:
        for member in tar:
            B.need(member.isfile() and member.name in expected and member.name not in seen,
                "all and only unique explicit regular recovery archive members")
            pin=expected[member.name];data=tar.extractfile(member).read()
            B.need(len(data)==member.size==pin["bytes"] and B.sha(data)==pin["sha256"]
                and member.mode==pin["mode"],"every complete recovery archive member independently decompressed and compared")
            seen.add(member.name)
    B.need(seen==set(expected),"complete archive population without omissions")
    return dict(archive=arc,every_member_independently_verified=True,record=str(record))
