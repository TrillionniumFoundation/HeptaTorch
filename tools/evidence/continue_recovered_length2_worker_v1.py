#!/usr/bin/env python3
"""Continue unchanged whole-batch publication after exact prepared-commit reconciliation."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import types

DRIVER_SHA="7d00e3f46e7908b95452800b2824bfaf7e074d112aacd64d4b22b9147d271ef1"
RECONCILER_SHA="6897175bb14c81bd00de55d2187c153abe3dd5546221097fb8c60982adcb3319"
PUBLISHER_SHA="79ce6f9fca6573225f68156454d7c17cc021002b4fb28efdb3eff5889fe51866"
def need(v,m):
    if not v:raise AssertionError(m)
def authority(W,path,report):
    doc=W.document(W.read(path));q=doc["request"]
    def t(value):return W.document(value["content"][0]["text"])
    launch=t(doc["launch_raw"]);job=launch["job"];status=t(doc["status_raw"])
    need(q["host"]==job["host"]=="desktop" and q["executable"]==job["executable"]=="/usr/bin/python3.12"
        and q["args"]==job["args"] and q["idempotency_key"]==job["idempotency_key"]
        and job["launch_state"]=="launched" and job["launch_error"] is None and launch["launch"]["ok"] is True
        and launch["local_record_pending"] is False,"whole actual successful reconciliation launch")
    args=q["args"];need(args[:3]==["-I","-S","-B"] and W.identity(args[3])["sha256"]==RECONCILER_SHA
        and args[args.index("--owner-output")+1]==report["original_owner_output"]
        and args[args.index("--worker-id")+1]==str(report["worker_id"]),"exact whole reconciler and original publication scope")
    need(status["job_id"]==job["id"] and status["state"]=="succeeded" and status["exit_code"]==0
        and status["output_complete"] is True and status["output_durable"] is True
        and status["terminal_publication_confirmed"] is True and not status["timed_out"] and not status["cancelled"],
        "actual fully terminal successful reconciliation")
    offsets={"stdout":0,"stderr":0};streams={"stdout":bytearray(),"stderr":bytearray()};last={}
    for raw in doc["pages_raw"]:
        page=t(raw);need(page["job_id"]==job["id"],"complete reconciliation stream identity")
        for name in offsets:
            item=page[name];data=bytes.fromhex(item["bytes_hex"])
            need(data==item["text"].encode() and item["offset"]==offsets[name]
                and item["next_offset"]==offsets[name]+len(data),"whole lossless reconciliation streams")
            offsets[name]=item["next_offset"];streams[name].extend(data);last[name]=item
    for name in offsets:
        need(last[name]["eof"] is True and last[name]["size"]==offsets[name]
            and status["log_bytes"][name]==dict(seen=offsets[name],stored=offsets[name])
            and status["log_synced"][name] is True and status["log_truncated"][name] is False
            and status["log_errors"][name] is None,"whole terminal and durable reconciliation output")
    keys=("status","worker_id","commit","tree","branch","remote_after","push_performed",
        "original_failure_not_rewritten","full29920_qualification_claimed")
    expected=(json.dumps({k:report[k] for k in keys},sort_keys=True)+"\n").encode()
    need(bytes(streams["stdout"])==expected and bytes(streams["stderr"])==b"","whole actual reconciler summary exactly equals the complete report")
    return dict(job_id=job["id"],file=W.identity(path),request=q)
def main():
    parser=argparse.ArgumentParser(description=__doc__,add_help=False)
    for n in ("driver","reconciliation","authority"):parser.add_argument("--"+n,type=Path,required=True)
    args,rest=parser.parse_known_args()
    need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"isolated explicit publication continuation")
    original=args.driver.resolve(strict=True);raw=original.read_bytes()
    need(hashlib.sha256(raw).hexdigest()==DRIVER_SHA,"whole unchanged original publication coordinator")
    W=types.ModuleType("original_full_batch_publication");W.__file__=str(original)
    exec(compile(raw,str(original),"exec",dont_inherit=True,optimize=0),W.__dict__)
    need(len(rest)==14 and len(set(rest[::2]))==7,"exact original publication CLI")
    values=dict(zip(rest[::2],rest[1::2]))
    need(set(values)=={"--repository","--record","--output","--publisher","--parent","--branch","--worker-id"},"unchanged original publication flags")
    report=W.document(W.read(args.reconciliation));proof=authority(W,args.authority,report)
    i=int(values["--worker-id"]);record=Path(values["--record"]).resolve(strict=True)
    need(report["schema"]=="heptatorch.boundary215.prepared-publication-reconciliation.v1"
        and report["status"]=="PASS_EXACT_ORIGINAL_PREPARED_COMMIT_RECONCILED_AND_READ_BACK"
        and report["source"]["sha256"]==RECONCILER_SHA
        and report["worker_id"]==i and report["remote_after"]==report["commit"]==values["--parent"]
        and report["branch"]==values["--branch"] and report["original_failure_not_rewritten"] is True
        and report["shared_worktree_not_modified"] is True and report["native_executed"] is False
        and report["full29920_qualification_claimed"] is False,"same exact completed prepared commit, without rewriting the old failure")
    for path,pin in report["original_control_files"].items():need(W.identity(path)==pin,"all original failed publication controls remain unchanged")
    owner=Path(report["original_owner_output"]).resolve(strict=True)
    need(Path(values["--output"]).absolute()!=owner and not Path(values["--output"]).absolute().is_relative_to(owner),"separate new continuation output")
    meta=report["batch_metadata"];expected=[n for n in range(1,484) if (n-1)%8==i]
    batch_indices=[item["batch"] for item in meta["batches"]]
    need(meta["part"]==1 and len(batch_indices)==len(set(batch_indices)) and batch_indices==sorted(batch_indices)
        and set(batch_indices).issubset(expected),"whole original reconciled first raw part")
    for item in meta["batches"]:need(W.verified_batch(record,item["batch"])==item,"same whole decompressed original batch archive and immutable checkpoint")
    manifest=W.document(W.read(owner/"part-0001/input-manifest.json"))
    need(manifest["files"]==W.document(W.read(owner/"part-0001/push/prepared.json"))["files"],"whole exact first raw part input list")
    resumed_part=dict(part=1,commit=report["commit"],tree=report["tree"],parent=report["parent"],
        batches=batch_indices,cases=meta["cases"],files=manifest["files"],
        input_manifest=W.identity(owner/"part-0001/input-manifest.json"),
        publisher_report=W.identity(args.reconciliation),publisher_process=W.identity(args.authority),
        origin="exact-original-prepared-commit-reconciled",
        original_failed_owner_report=W.identity(owner/"report.json"),original_failure_not_rewritten=True)
    resume=dict(batches=batch_indices,part=resumed_part,proof=dict(
        schema="heptatorch.boundary215.explicit-publication-continuation.v1",
        original_driver=W.identity(original),reconciliation=W.identity(args.reconciliation),
        reconciliation_authority=proof,original_failed_owner=str(owner),starting_remote_commit=report["commit"],
        original_failure_not_rewritten=True,original_batch_archive_verifier_unmodified=True))
    replacements=[
      ("parent=args.parent;published=[];parts=[];pending={};began=time.monotonic();last_wait=0",
       "parent=args.parent;published=list(RESUME['batches']);parts=[RESUME['part']];pending={};began=time.monotonic();last_wait=0"),
      ("no_raw_evidence_deleted=True)","no_raw_evidence_deleted=True,explicit_resumption=RESUME['proof'])"),
    ]
    adapted=raw.decode()
    for before,after in replacements:
        need(adapted.count(before)==1 and after not in adapted,"one exact explicit publication continuation substitution")
        adapted=adapted.replace(before,after)
    inverse=adapted
    for before,after in reversed(replacements):inverse=inverse.replace(after,before)
    need(inverse.encode()==raw,"entire original archive verification, grouping and publisher body recover by exact inverse")
    resume["proof"]["adapter"]=dict(substitutions=len(replacements),adapted_sha256=hashlib.sha256(adapted.encode()).hexdigest(),
        entire_original_inverse_sha256=hashlib.sha256(inverse.encode()).hexdigest())
    module=types.ModuleType("explicit_resumed_full_batch_publication");module.__file__=str(Path(__file__).resolve());module.RESUME=resume
    exec(compile(adapted,str(Path(__file__).resolve())+"::exact-original-body","exec",dont_inherit=True,optimize=0),module.__dict__)
    sys.argv=[str(Path(__file__).resolve()),*rest]
    module.main()
if __name__=="__main__":main()
