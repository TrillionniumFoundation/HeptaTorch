"""Admit complete fresh native batches from the interrupted frozen recovery v1."""
import collections
import hashlib
import io
import math
from pathlib import Path
import sys
import tarfile

BATCH_FIELDS={
 "schema","status","batch","mode","child","files","evidence_root","current_physical_files",
 "source_sha256","native_sha256","actual_reference_lines","before_admission","recovery_admission",
 "native_seconds","pure_replay_seconds","original_capture_and_ReplaySession_unmodified",
 "original_boundary_gate_unmodified","all_original_Owner_release_predicates_used",
 "all_raw_files_consumed","actual_gradient_words_compared",
 "native_input_storage_bytes_and_versions_unchanged",
 "exact_original_request_response_EOF_and_native_exit_revalidated","old_worker_success_claimed",
 "new_native_process_executed","pure_replay_spawned_children","capacity_admission",
}
TRUE_FIELDS=(
 "original_capture_and_ReplaySession_unmodified","original_boundary_gate_unmodified",
 "all_original_Owner_release_predicates_used","all_raw_files_consumed",
 "actual_gradient_words_compared","native_input_storage_bytes_and_versions_unchanged",
 "exact_original_request_response_EOF_and_native_exit_revalidated","new_native_process_executed",
)
JOB_IDS=("1a275cde46d-10ced-1a9cc","1a275cef99b-10ced-1a9ce")

def prior_inventory(c):
    return dict(recovery=c.prior_files,admission=c.B.identity(c.admission_path),
        original_producer=c.producer_files,original_parallel=c.parallel,
        complete_original_byte_inverse=c.parallel_admission)

def bind_history(c,path,args):
    B=c.B;doc=B.document(B.read(path))
    B.need(doc["schema"]=="heptatorch.boundary215.interrupted-recovery-evidence.v1"
        and doc["status"]=="BOTH_RECOVERY_V1_WORKERS_FAILED_ENOSPC"
        and doc["source_commit"]=="72ef8f284ca07696f6b109a5ca4251821f0cf249"
        and doc["whole_workers_qualified"] is False and len(doc["workers"])==2,
        "complete historical interrupted recovery remains failed")
    quiet=doc["quiescence"]
    B.need(quiet["status"]=="READ_ONLY_EXACT_RECOVERY_SOURCE_JOB_IDENTITIES"
        and [row["job_id"] for row in quiet["rows"]]==list(JOB_IDS),
        "exact interrupted recovery own unit observation")
    for i,row in enumerate(doc["workers"]):
        B.need(row["worker"]==i and row["job_id"]==JOB_IDS[i],"both failed original recovery identities")
        state=B.document(row["status_raw"]["content"][0]["text"])
        B.need(state["job_id"]==JOB_IDS[i] and state["state"]=="failed" and state["exit_code"]==1
            and state["output_complete"] is True and state["output_durable"] is True
            and state["terminal_publication_confirmed"] is True
            and not state["cancelled"] and not state["timed_out"],
            "actual whole failed terminal authority preserved")
        streams={}
        for channel in ("stdout","stderr"):
            chunks=[];offset=0;size=None;last=False
            for raw in row["pages_raw"]:
                page=B.document(raw["content"][0]["text"]);B.need(page["job_id"]==JOB_IDS[i],"exact failed stream identity")
                part=page[channel]
                if part["offset"]!=offset:continue
                chunk=bytes.fromhex(part["bytes_hex"])
                B.need(chunk==part["text"].encode() and part["next_offset"]==offset+len(chunk),
                    "entire original failed stream chunk")
                if size is None:size=part["size"]
                B.need(part["size"]==size,"stable entire failed stream")
                chunks.append(chunk);offset+=len(chunk);last=part["eof"]
                if last:break
            streams[channel]=b"".join(chunks)
            meta=state["log_bytes"][channel]
            B.need(last and offset==size==meta["stored"]==meta["seen"]
                and state["log_errors"][channel] is None and state["log_synced"][channel] is True
                and state["log_truncated"][channel] is False,"complete untruncated actual failed process output")
        B.need(b"No space left on device" in streams["stderr"],"actual ENOSPC remains the historical failure")
        q=quiet["rows"][i];u=q["unit_state"];request=q["request"]
        B.need(q["query_exit_code"]==0 and u["LoadState"]=="not-found"
            and u["ActiveState"]=="inactive" and u["SubState"]=="dead"
            and u["MainPID"]==u["ControlPID"]=="0" and u["ControlGroup"]=="",
            "previous recovery own runtime units are currently absent")
        actual_args=request["args"]
        expected=["-I","-S","-B",str(c.prior_driver/"run.py"),
            "--first",str(Path(args.first).resolve(strict=True)),
            "--parallel-driver",str(c.driver),"--admission",str(c.admission_path),
            "--old-record",str(Path(args.old_record).resolve(strict=True).parent.parent/("worker-"+str(i))/"record"),
            "--repository",str(Path(args.repository).resolve(strict=True)),
            "--binary",str(Path(args.binary).resolve(strict=True)),
            "--build-report",str(Path(args.build_report).resolve(strict=True)),
            "--reference",str(Path(args.reference).resolve(strict=True)),
            "--incident",str(Path(args.incident).resolve(strict=True)),
            "--quiescence",str(Path(args.quiescence).resolve(strict=True)),
            "--control-filesystem",str(Path(args.control_filesystem).resolve(strict=True)),
            "--output",str(Path(args.previous_record).resolve(strict=True).parent.parent/("worker-"+str(i))),
            "--worker-id",str(i)]
        B.need(request["executable"]==str(Path(sys.executable).resolve()) and actual_args==expected
            and request["job_id"]==JOB_IDS[i] and request["timeout_seconds"]==180000
            and request["cpu_quota_percent"]==200 and request["memory_max_bytes"]==4294967296
            and request["nice"]==5 and request["cwd"] is None and request["env"]=={},
            "whole exact failed v1 recovery request and resource identity")
    B.need(args.worker_id in (0,1)
        and Path(args.previous_record).resolve(strict=True).parent.name=="worker-"+str(args.worker_id),
        "this added admission covers only the two actual interrupted recovery workers")
    return dict(incident=B.identity(path),source_files=c.prior_files,job_ids=list(JOB_IDS),
        actual_failed_exit_codes=[1,1],both_original_failures_preserved=True,
        original_complete_worker_success_claimed=False)

def optional_seal(c,record,batch,report_path,input_path,decision_path,report,expected_inventory):
    B=c.B;name=batch["name"];cp_path=record/"checkpoints"/(name+".json")
    manifest_path=record/"manifests"/(name+".json");archive_path=record/"sealed"/(name+".tar.gz")
    result=dict(whole_previous_seal_verified=False,new_seal_required=True)
    try:
        cp=B.document(B.read(cp_path));manifest=B.document(B.read(manifest_path));archive=cp["archive"]
        B.need(cp["schema"]=="heptatorch.boundary215.recovery-checkpoint.v1"
            and cp["status"]==report["status"] and cp["batch"]==batch and cp["mode"]=="fresh-native"
            and cp["source_sha256"]==B.SOURCE_SHA and cp["native_sha256"]==B.NATIVE_SHA
            and cp["producer_inventory"]==expected_inventory
            and cp["reference_observations"]==dict(bytes=182408746,sha256=B.OBSERVATIONS_SHA)
            and cp["batch_report"]=="reports/"+name+".json"
            and cp["batch_report_identity"]==B.identity(report_path)
            and cp["actual_counts"]==report["child"]["final"]["actual_counts"]
            and cp["frames"]==report["child"]["frames"]
            and cp["owner_observations"]==report["child"]["owner_observations"]
            and cp["ordered_events"]==report["child"]["final"]["ordered_events"]
            and cp["original_worker_failure_preserved"] is True and cp["pure_replay_spawned_children"]==0,
            "whole previous fresh native checkpoint")
        expected={k:B.file_record(record/k) for k in report["files"]}
        for p in (input_path,report_path,decision_path):expected[str(p.relative_to(record))]=B.file_record(p)
        B.need(manifest==dict(schema="heptatorch.boundary215.recovery-archive-files.v1",files=expected,
            original_native_files=report["files"],original_native_record=str(record),
            original_file_metadata_retained_without_fabricating_old_worker_success=True),
            "all previous original native files and complete source/input/report/decision archive census")
        B.need(archive["file"]=="sealed/"+name+".tar.gz"
            and archive["manifest"]=="manifests/"+name+".json"
            and archive["manifest_identity"]==B.identity(manifest_path)
            and archive["every_member_reopened_and_verified"] is True,"exact whole previous seal")
        raw=B.read(archive_path)
        B.need(len(raw)==archive["bytes"] and B.sha(raw)==archive["sha256"]
            and hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==archive["git_blob_sha1"],
            "entire previous compressed archive bytes")
        expected[str(manifest_path.relative_to(record))]=B.file_record(manifest_path)
        B.need(archive["files"]==len(expected)
            and archive["uncompressed_bytes"]==sum(p["bytes"] for p in expected.values()),
            "complete previous archive member denominator")
        seen=set()
        with tarfile.open(fileobj=io.BytesIO(raw),mode="r:gz") as tar:
            for member in tar:
                B.need(member.isfile() and member.name in expected and member.name not in seen,"unique regular explicit previous archive member")
                data=tar.extractfile(member).read();pin=expected[member.name]
                B.need(len(data)==member.size==pin["bytes"] and B.sha(data)==pin["sha256"]
                    and member.mode==pin["mode"],"every previous whole archive member independently read")
                seen.add(member.name)
        B.need(seen==set(expected),"whole previous archive population")
        result.update(whole_previous_seal_verified=True,checkpoint=B.identity(cp_path),
            archive=B.identity(archive_path),manifest=B.identity(manifest_path))
    except Exception as error:result.update(reason_type=type(error).__name__,reason=str(error))
    return result

def admit(c,record,batch,lines,build,reference,history):
    B=c.B;R=c.C.raw_reader;A=c.A
    A._context(B,R,c.producer_files,c.parallel_admission)
    expected_rows=A._batch(B,batch,lines)
    root=Path(record).resolve(strict=True)
    result=dict(schema="heptatorch.boundary215.interrupted-recovery-native-admission.v1",
        batch=batch,original_record=str(root),capture_origin="interrupted-recovery-v1-fresh-native",
        native_executed=False,pure_numerical_replay_executed=False,
        original_worker_requalified=False,new_complete_build_reference_custody_required=True)
    remembered=dict(R.E.FILES);R.E.FILES.clear()
    try:
        index=batch["index"];name=batch["name"]
        B.need(index>0 and root.parent.name=="worker-"+str((index-1)%8),
            "exact original eight-way batch assignment")
        before_path=root/"before-admission.json";before=B.document(B.read(before_path))
        expected_inventory=prior_inventory(c)
        original_history={key:value for key,value in history.items() if key!="interrupted_recovery"}
        B.need(before["status"]=="PASS_COMPLETE_FRESH_BEFORE_BINDING"
            and before["build"]==build and before["reference"]==reference
            and before["producer_inventory"]==expected_inventory and before["history"]==original_history
            and before["all29920_literal_schemas_checked"] is True
            and batch in before["assigned_batches"],"whole actual previous v1 before-custody and frozen source census")
        report_path=root/"reports"/(name+".json");report_identity=B.identity(report_path)
        report=B.document(B.read(report_path))
        B.need(set(report)==BATCH_FIELDS and report["schema"]=="heptatorch.boundary215.recovered-complete-batch.v1"
            and report["status"]=="PASS_COMPLETE_NATIVE_BATCH_UNDER_NEW_RECOVERY_REPLAY"
            and report["batch"]==batch and report["mode"]=="fresh-native"
            and report["evidence_root"]==str(root) and report["source_sha256"]==B.SOURCE_SHA
            and report["native_sha256"]==B.NATIVE_SHA and all(report[k] is True for k in TRUE_FIELDS)
            and report["old_worker_success_claimed"] is False
            and type(report["pure_replay_spawned_children"]) is int and report["pure_replay_spawned_children"]==0,
            "whole exact successful previous fresh native batch, retaining every original predicate")
        for key in ("native_seconds","pure_replay_seconds"):
            B.need(type(report[key]) in (int,float) and math.isfinite(report[key]) and report[key]>=0,"actual finite previous native/replay durations")
        B.need(report["before_admission"]==B.identity(before_path),"whole previous before-admission bytes")
        decision_path=root/"decisions"/(name+".json");decision=B.document(B.read(decision_path))
        B.need(report["recovery_admission"]==B.identity(decision_path)
            and decision["kind"]=="FRESH_NATIVE_REQUIRED" and decision["batch"]==batch
            and decision["partial_native_session_reused"] is False and decision["old_evidence_mutated"] is False,
            "the previous process executed an entire fresh native session")
        input_path=root/"inputs"/(name+".jsonl");raw=B.read(input_path)
        B.need(raw==b"".join(lines[i] for i in batch["indices"])
            and report["actual_reference_lines"]==B.identity(input_path),"all complete actual reference rows")
        child=report["child"];files=report["files"]
        B.need(type(files) is dict and files and child["name"]==child["path"]==name
            and child["geometry_index"]==index,"entire previous native child")
        session=R.ReplaySession(root,child,files,B.NATIVE_SHA)
        expected_files={name+"/"+p for p in R.PRINCIPAL}
        expected_files.update(name+"/"+item["file"] for item in session.objects.values())
        B.need(set(files)==expected_files and report["current_physical_files"]==files,
            "all six principals and every actual Owner CAS object")
        for relative,pin in files.items():
            R.E.validate_file_record(pin);path=R.E.inside(root,relative)
            B.need(B.file_record(path)==pin,"every complete previous original physical file unchanged")
            R.E.compare_file_record(R.E.file_digest(path,pin["sha256"]),pin)
        for key,item in session.objects.items():
            R.E.decode_gzip(R.E.inside(root/name,item["file"]),item["bytes"],key,
                item["compressed_bytes"],item["compressed_sha256"],64<<20)
        final=child["final"];count=len(batch["indices"])
        B.need(set(final)==A.FINAL_FIELDS and final["all_cases_passed"] is True
            and final["batch_index"]==index and final["case_indices"]==batch["indices"]
            and [x["index"] for x in final["cases"]]==batch["indices"]
            and final["frames"]==child["frames"]==15*count
            and final["owner_observations"]==child["owner_observations"]==52*count
            and final["ordered_events"]==67*count,"complete original actual native/Owner/event terminal")
        totals=collections.Counter()
        for item in final["cases"]:
            i=item["index"];row=expected_rows[i]
            B.need(item["reference_raw_identity"]==dict(bytes=len(lines[i]),sha256=B.sha(lines[i]))
                and item["actual_gradient_sha256"]==B.sha(bytes.fromhex(row["outputs"]["gradient"]["logical_raw"]))
                and item["frames"]==15 and item["owners"]==52 and item["events"]==67
                and item["full_reference_words_and_input_preservation"] is True
                and item["complete_Owner_rollback_and_reclamation"] is True,
                "whole original native case, gradient, input, Owner, rollback and release predicates")
            totals.update(item["counts"])
        B.need(dict(totals)==final["actual_counts"],"all original per-case counters")
        optional=optional_seal(c,root,batch,report_path,input_path,decision_path,report,expected_inventory)
        B.need(B.identity(report_path)==report_identity and B.read(input_path)==raw
            and all(B.file_record(root/name)==pin for name,pin in files.items()),
            "whole previous batch/report/reference/physical records unchanged")
        result.update(kind="REPLAY_EXISTING_COMPLETE_NATIVE_BATCH",
            reason="Complete previous fresh native child/EOF and all raw/reference bytes verified; new complete unchanged numerical replay is still mandatory.",
            original_batch_report=report,child=child,files=files,input_path=str(input_path),
            input_identity=B.identity(input_path),original_batch_report_path=str(report_path),
            original_batch_report_identity=report_identity,optional_checkpoint_seal=optional,
            original_native_transport=session.transport,all_complete_raw_files_verified=len(files),
            previous_before_admission=B.identity(before_path),previous_source_inventory=expected_inventory)
    except Exception as error:
        result.update(kind="FRESH_NATIVE_REQUIRED",reason_type=type(error).__name__,reason=str(error),
            partial_native_session_reused=False,old_evidence_mutated=False)
    finally:R.E.FILES.clear();R.E.FILES.update(remembered)
    return result
