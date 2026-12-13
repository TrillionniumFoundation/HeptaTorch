#!/usr/bin/env python3
"""Read-only lossless verification of the completed SOURCE13bd7 evidence; no product imports."""
import hashlib,json,stat,sys
from pathlib import Path

def need(ok, message):
    if not ok: raise AssertionError(message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def git(raw):
    return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()

raw=Path(sys.argv[1]).read_bytes()
need(sha(raw)==sys.argv[2],"complete fixed verification input")
v=json.loads(raw)
files=v["artifact_files"]
need(set(files)=={"complete-source-proof.json","fixed-reference-binding.json","fresh-source-inputs.json","whole-reference-batch-plan.json","timing.json","report.json"},"six exact artifacts")
info={x["name"]:json.loads(x["raw"]) for x in v["artifact_info_raw"]}
for name,f in files.items():
    b=f["text"].encode()
    need(len(b)==f["bytes"]==info[name]["size"] and sha(b)==f["sha256"]==info[name]["sha256"] and git(b)==f["git_blob_sha1"],"whole artifact "+name)
    need(f["path"]==info[name]["path"] and f["version"]==info[name]["version"] and f["mode"]==info[name]["mode"]==384 and info[name]["metadata"]["link_count"]==1,"actual artifact identity "+name)
source={f["name"]:f for f in v["source_files"]}
need(len(source)==20,"complete20 source")
for name,f in source.items():
    b=f["text"].encode()
    need(len(b)==f["bytes"] and sha(b)==f["sha256"] and git(b)==f["git_blob_sha1"],"complete source "+name)
c=json.loads(source["source-contract.json"]["text"])
need(source["source-contract.json"]["sha256"]=="c6c4a87abc4281345478a639a1d615f017c89b2d7ca4ef508a6035667e65ff38","actual pure contract")
need(set(c["local_inputs"])==set(source)-{"source-contract.json"},"19 local inputs plus contract")
for name,p in c["local_inputs"].items():
    need(p=={k:source[name][k] for k in ("bytes","sha256","mode")},"whole local source mode "+name)
a=json.loads(v["authority_text"])
need(set(a)=={"schema","job_id","request","launch_raw","terminal_raw","output_pages_raw"} and a["schema"]=="heptatorch.original-H-authority.v1","original six-field authority")
need(a["request"]==v["approved_request"],"whole approved SOURCE request")
job="1a26f9907cb-10ced-13bd7"
need(a["job_id"]==job,"unique SOURCE identity")
launch=json.loads(a["launch_raw"]);terminal=json.loads(a["terminal_raw"])
need(launch["job"]["id"]==job and launch["job"]["launch_state"]=="launched" and launch["reused"] is False,"unique actual launch")
for k in ("args","cwd","executable","idempotency_key"):
    need(launch["job"][k]==a["request"][k],"whole launch field "+k)
need(terminal["job_id"]==job and terminal["state"]=="succeeded" and terminal["exit_code"]==0,"actual terminal0")
need(terminal["output_complete"] and terminal["output_durable"] and terminal["terminal_publication_confirmed"] and not terminal["timed_out"] and not terminal["cancelled"] and not terminal["automatic_retry"],"complete terminal")
streams={k:bytearray() for k in ("stdout","stderr")}
last={}
for raw_page in a["output_pages_raw"]:
    page=json.loads(raw_page)
    need(page["job_id"]==job,"whole page identity")
    for k in streams:
        x=page[k];b=bytes.fromhex(x["bytes_hex"])
        need(x["offset"]==len(streams[k]) and x["next_offset"]==len(streams[k])+len(b) and b.decode()==x["text"],"lossless stream offset/text "+k)
        need(x["size"]==terminal["log_bytes"][k]["stored"]==terminal["log_bytes"][k]["seen"],"full stream size "+k)
        streams[k].extend(b);last[k]=x
for k,b in streams.items():
    need(last[k]["eof"] and len(b)==terminal["log_bytes"][k]["stored"] and terminal["log_synced"][k] and not terminal["log_truncated"][k] and terminal["log_errors"][k] is None,"complete durable EOF "+k)
need(len(streams["stdout"])==68176 and not streams["stderr"] and len(a["output_pages_raw"])==5,"actual original5 pages")
report=json.loads(files["report.json"]["text"])
need(json.loads(streams["stdout"])==report,"lossless original stdout equals whole physical report")
for k in ("native_executed","Torch_executed","HIA_interpreter_used","subprocess_executed","numerical_records_replayed","native_qualification_transferred"):
    need(report[k] is False,"SOURCE-only boundary "+k)
need(report["new_negative_controls"]==len(report["negative_controls"])==419 and report["mutation_proxy_counter_format_refusals"]==38,"actual new rejection denominator")
need(report["historical_controls_reexecuted"]==0 and report["producer_proxy_controls_not_executed_here"]==115,"no borrowed/reexecuted historical controls")
for k,n in {"historical_parent_negative_controls":302,"historical_immediate_parent_negative_controls":188,"historical_combined1457_parent_negative_controls":283,"historical_masked160_parent_negative_controls":370}.items():
    need(report[k]==n,"preserved historical field "+k)
for k,n in {"case_count":38472,"group_count":1603,"processes":1604,"complete_parent_files":20,"complete_producer_files":195,"success":30464,"rejected":8008,"successful_batches":1507,"protocol_refusals":85,"late_failure_transactions":8,"snapshot_fields":17,"native_record_files":38577,"reference_snapshots":1114288,"actual_native_snapshot_comparisons":1382024,"planned_native_snapshot_comparisons":1382024}.items():
    need(report[k]==n,"actual report binding "+k)
need(report["pure_contract_sha256"]==source["source-contract.json"]["sha256"] and report["producer_contract_sha256"]==c["producer_contract_sha256"],"complete source contracts")
need(report["reference_exception_to_abi"]==c["reference_exception_to_abi"],"unchanged status mapping")
need(report["positive_whole_request"]["request"]==json.loads(source["reviewed-native-intent.json"]["text"])["request"] and report["positive_whole_request"]["entire_actual_request_equals_reviewed_intent"],"whole native original request")
need(report["positive_actual_native_authority"]["job_id"]==c["native_job_id"]=="1a26f48866c-10ced-136c5" and report["positive_actual_native_authority"]["authority_sha256"]==c["native_actual_authority_sha256"] and report["positive_actual_native_authority"]["complete_durable_EOF"],"actual native authority")
need(report["strict_external_authority_boundary"]["authority_is_native_record"] is False and report["strict_external_authority_boundary"]["out_of_band_H_transport_entries"]==0,"sealed native record")
plan=json.loads(files["whole-reference-batch-plan.json"]["text"])
need(files["whole-reference-batch-plan.json"]["text"]==source["fixed-reference-batch-census.json"]["text"],"whole actual batch plan equals frozen census")
need(len(plan["groups"])==1603 and [g["index"] for g in plan["groups"]]==list(range(1603)),"all ordered groups")
sums={k:sum(g[k] for g in plan["groups"]) for k in ("cases","success","rejected","successful_batches","rejection_batches")}
need(sums=={"cases":38472,"success":30464,"rejected":8008,"successful_batches":1507,"rejection_batches":8008},"independent complete batch sums")
need(plan["by_error_type"]=={"RuntimeError":8008} and plan["by_refusal_status"]=={"2":7888,"7":120},"exact reference error/status counts")
reference=json.loads(files["fixed-reference-binding.json"]["text"])
need(reference["counts"]["observed"]==38472 and reference["counts"]["success"]==30464 and reference["counts"]["rejected"]==8008 and reference["counts"]["reference_snapshots"]==1114288,"whole reference binding")
ledger=json.loads(files["fresh-source-inputs.json"]["text"])
producer=json.loads(source["producer-source-contract.json"]["text"])
prefix="/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_masked_scatter_qualification_v2/"
expected=dict(producer["local_inputs"])
expected["source-contract.json"]={k:source["producer-source-contract.json"][k] for k in ("bytes","sha256","mode")}
need(len(expected)==195 and {p[len(prefix):] for p in ledger if p.startswith(prefix)}==set(expected),"all195 current producer identities")
for name,p in expected.items():
    row=ledger[prefix+name]
    need({k:row[k] for k in ("bytes","sha256","mode")}==p,"complete producer input "+name)
for path,row in ledger.items():
    m=row["physical_metadata"]
    need(len(m)==7 and all(type(x) is int for x in m) and m[2]==row["bytes"] and stat.S_IMODE(m[3])==row["mode"] and m[6]==1,"lossless original physical metadata "+path)
proof=json.loads(files["complete-source-proof.json"]["text"])
need(proof["functions"]==1475 and proof["native_sha256"]=="b9c7bb426d132b72589b9b7367a2dbcf482aebc28c4d90576d61e6c20f65988c" and proof["source_sha256"]=="a79cd671067a8dfcb6f8b5623e7a9c44eb58cd11ef03bd50e40d259cd7a27b1a","own complete source/cold binding")
result=dict(status="PASS_COMPLETE_ORIGINAL_H_SIX_ARTIFACTS_20_SOURCE_AND_195_LEDGER_LOSSLESS_VERIFICATION",
 input_sha256=sha(raw),job_id=job,source_files=20,source_artifacts=6,full_H_artifact_bodies=5,
 known_complete_batch_body_bound_by_actual_full_file_info=1,source_body_transport_boundary="19 full H bodies plus one complete frozen body bound to actual full SHA/size/mode/version",
 stdout_bytes=len(streams["stdout"]),stdout_sha256=sha(streams["stdout"]),stderr_bytes=0,original_H_pages=5,
 source_new_negative_controls=419,proxy_counter_format_refusals=38,historical_controls_reexecuted=0,
 producer_complete_ledger_entries=195,total_ledger_entries=len(ledger),lossless_integer_metadata=True,
 batch_sums=sums,group_count=1603,reference_snapshots=1114288,actual_native_snapshot_comparisons=1382024,
 new_SOURCE_or_product_executed=False,new_tests_executed=False,numerical_records_replayed=False)
Path(sys.argv[3]).write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
print(json.dumps(result,sort_keys=True))
