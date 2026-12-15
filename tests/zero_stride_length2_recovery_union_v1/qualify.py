#!/usr/bin/env python3
"""Qualify first64 and eight actually successful recovery workers as one exact union."""
import argparse
import collections
import hashlib
import json
from pathlib import Path
import sys
import types

HERE=Path(__file__).resolve().parent
FILES=("README.md","qualify.py","authority.py")
SUPPORT_SHA="068b5f842b2294710b7728db23fcb1e6999c5681f9dc302d65bb1262a4367397"
PINS_V1={
 "README.md":"50d13f18a04ccea1f77df57af193a7a3defb157566d0a6e24ff31c86d860fb6d",
 "binding.py":"a896d41dc236b3903876611026c5ba9ffb26ccff3414415804bfb2e854250215",
 "live.py":"1754d9951ebb6ec6625b5056816d932bc2dd1cc97524c19bf230355ecf821229",
 "run.py":"5771565b1830e9c964d337d192c11185810e847588061dc9e68a6eadfe44eabf",
}
PINS_V2={
 "README.md":"6c0355b9af6c31ab9b70330a45ad3d293038989d170def06defeabececabac4f",
 "binding.py":"d9a32c2e4d0285728177b5444e4c2372d7da4bf8f724f8474a3a1d2f26676679",
 "live.py":"750fe71f2ff3907278ae9580b6a7c77f0808d8193812e4659a4a1c9172f88d37",
 "run.py":"c271d238d37ce76aa05958043e218c0707f39e16ee87b11305194dfac5793c08",
 "admission.py":"0ef0bec65e55de8b1edbc83fb958710208b3b73bb2706b7bcbeb63a835908872",
}
QUIESCENCE_PROBE_STDIN="import json,subprocess\nfrom pathlib import Path\nj=\"1a275cfb83a-10ced-1a9e0\"\np=subprocess.run([\"systemctl\",\"--user\",\"show\",\"hepta-runtime-job-\"+j+\".service\",\"--property=LoadState,ActiveState,SubState,MainPID,ControlPID,ControlGroup\"],stdout=subprocess.PIPE,stderr=subprocess.PIPE)\ns=dict(x.split(\"=\",1) for x in p.stdout.decode().splitlines() if \"=\" in x)\ngroups=[]\nfor root in (Path(\"/sys/fs/cgroup/user.slice/user-1000.slice\"),):\n if root.exists():\n  for d in root.rglob(\"*\"+j+\"*\"):\n   if d.is_dir():groups.append({\"path\":str(d),\"pids\":(d/\"cgroup.procs\").read_text() if (d/\"cgroup.procs\").exists() else None})\nprint(json.dumps({\"job_id\":j,\"query_exit_code\":p.returncode,\"unit_state\":s,\"groups\":groups,\"previous_output_exists\":Path(\"/data/heptatorch-1b03-sum2-native215-recovery-v1/worker-3\").exists()},sort_keys=True),flush=True)\n"
ARGUMENTS=("first","parallel-driver","admission","old-record","repository","binary","build-report",
    "reference","incident","quiescence","control-filesystem")
V2_ARGUMENTS=("prior-driver","previous-record","previous-incident")
FINAL_KEYS=("status","worker_id","completed_cases","completed_batches","recovered_original_cases",
    "fresh_native_cases","frames","owner_observations","full29920_qualification_complete")
EXPECTED_COUNTS=dict(snapshots=388960,AD_base_snapshots=134640,AD_view_snapshots=134640,
    noAD_snapshots=119680,readonly_query_packets=149600,committed_views=29920,exported_gradients=29920,
    domain_refusals=0,late_vjp_rollbacks=29920,base_first_orders=14960,view_first_orders=14960,
    tensors_created=119680,tensors_released=119680)

def source(B,path,pins):
    path=Path(path).resolve(strict=True)
    B.need({str(p.relative_to(path)) for p in path.rglob("*") if p.is_file()}==set(pins),"whole fixed recovery source population")
    for name,pin in pins.items():B.need(B.identity(path/name)["sha256"]==pin,"whole fixed recovery source file: "+name)
    return {name:B.identity(path/name) for name in pins}

def first64(c,U,first,build,reference,lines,plan):
    B=c.B;record=first/"record";process=first/"processes/first";producer=first/"producer"
    outer=B.document(B.read(first/"first.json"));phase=B.document(B.read(record/"phase-first.json"))
    manifest=B.document(B.read(first/"producer-manifest.json"))
    B.need(c.C.raw_reader.E.file_census(producer)==set(manifest)
        and {name:B.identity(producer/name) for name in manifest}==manifest,"whole actual original first64 producer manifest")
    B.need(outer["status"]=="PASS_SUPERVISED_FIRST64_BOUNDARY_BATCH_ONLY"
        and phase["status"]=="PASS_FIXED_FIRST64_NATIVE_REPLAY_BATCH_ONLY"
        and outer["producer_files"]==manifest and phase["producer_files"]==c.producer_files
        and outer["source_sha256"]==phase["source_sha256"]==B.SOURCE_SHA
        and outer["native_sha256"]==phase["native_sha256"]==B.NATIVE_SHA
        and outer["full29920_qualification_complete"] is False and phase["full29920_qualification_complete"] is False,
        "actual independently successful original first64 only")
    B.need(phase["build"]==build and phase["reference"]==reference
        and all(phase[key] is True for key in ("full_build_bound_before_and_after",
            "complete_private_reference_bound_before_and_after","all_completed_batches_sealed","all_completed_batches_pure_replayed")),
        "first64 complete actual original before/after source/build/reference custody")
    return outer,phase,manifest,process

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("first","recovery-v1-source","recovery-v2-source","parallel-driver","admission",
                 "repository","binary","build-report","reference","workers-manifest","output"):
        parser.add_argument("--"+name,type=Path,required=True)
    args=parser.parse_args()
    if not (sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize):
        raise AssertionError("isolated complete union reader")
    first=args.first.resolve(strict=True);producer=first/"producer"
    path=producer/"boundary/support.py";raw=path.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=SUPPORT_SHA:raise AssertionError("whole frozen boundary support")
    B=types.ModuleType("recovery_union_support");B.__file__=str(path)
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),B.__dict__)
    B.need({str(p.relative_to(HERE)) for p in HERE.rglob("*") if p.is_file()}==set(FILES),"whole independent union source population")
    own={name:B.identity(HERE/name) for name in FILES}
    U=B.load(HERE/"authority.py","recovery_union_exact_authority",own["authority.py"]["sha256"])
    v1=args.recovery_v1_source.resolve(strict=True);v2=args.recovery_v2_source.resolve(strict=True)
    pins1=source(B,v1,PINS_V1);pins2=source(B,v2,PINS_V2)
    R1=B.load(v1/"binding.py","recovery_union_frozen_binding_v1",PINS_V1["binding.py"])
    R2=B.load(v2/"binding.py","recovery_union_frozen_binding_v2",PINS_V2["binding.py"])
    c1=R1.context(producer,args.parallel_driver,args.admission)
    c2=R2.context(producer,args.parallel_driver,args.admission,v1)
    contexts={1:(R1,c1,v1),2:(R2,c2,v2)}
    inventories={1:R1.inventory(c1),2:R2.inventory(c2)}
    repository=args.repository.resolve(strict=True);binary=args.binary.resolve(strict=True)
    build_path=args.build_report.resolve(strict=True);reference_path=args.reference.resolve(strict=True)
    manifest_path=args.workers_manifest.resolve(strict=True);manifest_identity=B.identity(manifest_path)
    manifest=B.document(B.read(manifest_path))
    B.need(manifest["schema"]=="heptatorch.boundary215.accepted-recovery-workers.v1"
        and [x["worker_id"] for x in manifest["workers"]]==list(range(8)),"all eight exact accepted recovery assignments")
    output=args.output.absolute();output.mkdir(parents=True,exist_ok=False)
    B.need(output.resolve().is_relative_to(Path("/data")),"all new union output uses the data filesystem")
    report=dict(schema="heptatorch.boundary215.complete-recovered-union.v1",status="RUNNING",
        source_sha256=B.SOURCE_SHA,native_sha256=B.NATIVE_SHA,total_cases=29920,total_batches=484,
        reader_files=own,recovery_v1_source=pins1,recovery_v2_source=pins2,workers_manifest=manifest_identity,
        native_spawned_by_union_reader=0,torch_imported_by_union_reader=False,
        full29920_qualification_complete=False,full_pytorch_rewrite_complete=False,
        automatic_backward=False,exhaustive_all_inputs_or_all_geometries_proof=False)
    consumed={}
    def stable(path):
        p=Path(path).resolve(strict=True);pin=B.file_record(p)
        if str(p) in consumed:B.need(consumed[str(p)]==pin,"already consumed whole evidence file unchanged")
        else:consumed[str(p)]=pin
        return pin
    try:
        build=c1.C.bind_build(repository,build_path,binary)
        lines,reference,specs=B.bind_reference(reference_path,producer/"model.py");plan=B.batches(specs)
        all_totals=collections.Counter();seen_batches={};seen_cases=set();archives=[];processes=[];jobs=set()
        outer,phase,producer_manifest,first_process=first64(c1,U,first,build,reference,lines,plan)
        expected=[str(Path(sys.executable).resolve()),"-I","-S","-B",str(producer/"boundary/live.py"),
            "--producer",str(producer),"--repository",str(repository),"--binary",str(binary),
            "--build-report",str(build_path),"--reference",str(reference_path),"--record",str(first/"record"),"--phase","first"]
        U.supervisor(B,first_process,expected,7200)
        B.need(outer["phase_report"]==B.identity(first/"record/phase-first.json")
            and outer["process_receipt"]==B.identity(first_process/"runner.json")
            and outer["complete_process_tree_and_streams"] is True
            and len(phase["checkpoints"])==1 and phase["checkpoints"][0]["batch"]==plan[0],
            "whole actual first64 phase and supervisor identity")
        admitted=c1.A.admit(first/"record",plan[0],boundary=c1.B,replay=c1.C.raw_reader,
            producer_files=c1.producer_files,parallel_admission=c1.parallel_admission,reference_lines=lines)
        B.need(admitted["kind"]=="REPLAY_EXISTING_COMPLETE_NATIVE_BATCH"
            and admitted["optional_checkpoint_seal"]["complete_original_seal_verified"] is True,
            "all complete original first64 raw/native/Owner/EOF and every sealed member independently verified")
        first_counts=U.terminal(B,c1.A,admitted["child"],plan[0],lines)
        B.need(outer["completed_cases"]==phase["completed_cases"]==64
            and outer["completed_batches"]==phase["completed_batches"]==1
            and outer["actual_counts"]==phase["actual_counts"]==dict(first_counts)
            and outer["frames"]==phase["frames"]==960
            and outer["owner_observations"]==phase["owner_observations"]==3328,"entire original first64 denominator")
        all_totals.update(first_counts);seen_batches[0]=plan[0];seen_cases.update(plan[0]["indices"])
        archives.append(dict(batch=0,cases=64,record=str(first/"record"),archive=phase["checkpoints"][0]["archive"],
            original_first64=True,every_member_independently_verified=True))
        processes.append(dict(worker_id=None,root=str(first),receipt=B.identity(first_process/"runner.json"),
            actual_exit_code=0,completed_cases=64,completed_batches=1))
        for path in (first/"first.json",first/"record/phase-first.json",first_process/"runner.json",
                     first_process/"runner.stdout",first_process/"runner.stderr"):stable(path)

        recovery_totals=collections.Counter()
        for entry in manifest["workers"]:
            i=entry["worker_id"];version=entry["version"]
            B.need(version==(2 if i in (0,1) else 1),"exact two interrupted and six original recovery source versions")
            R,c,driver=contexts[version];inventory=inventories[version]
            names=ARGUMENTS+(V2_ARGUMENTS if version==2 else ())
            B.need(set(entry)=={"worker_id","version","output","paths","authority"}
                and set(entry["paths"])==set(names),"entire explicit worker invocation manifest")
            values={name:Path(value).resolve(strict=True) for name,value in entry["paths"].items()}
            common={"first":first,"parallel-driver":args.parallel_driver.resolve(strict=True),
                "admission":args.admission.resolve(strict=True),"repository":repository,
                "binary":binary,"build-report":build_path,"reference":reference_path}
            B.need(all(values[name]==value for name,value in common.items()),"all workers share one actual source, image and complete reference")
            if version==2:B.need(values["prior-driver"]==v1,"exact frozen v1 dependency for the two additive workers")
            root=Path(entry["output"]).resolve(strict=True);record=root/"record";process=root/"process"
            B.need(root.is_relative_to(Path("/data")),"all new recovery output uses data filesystem")
            kwargs={name.replace("-","_"):value for name,value in values.items()};kwargs["worker_id"]=i
            history=R.bind_history(c,values["incident"],values["quiescence"],types.SimpleNamespace(**kwargs))
            outer_path=root/"report.json";phase_path=record/"report.json"
            outer=B.document(B.read(outer_path));phase=B.document(B.read(phase_path))
            before_path=record/"before-admission.json";after_path=record/"after-admission.json"
            before=B.document(B.read(before_path));after=B.document(B.read(after_path))
            B.need(outer["schema"]=="heptatorch.boundary215.recovery-supervised.v1"
                and outer["status"]=="PASS_SUPERVISED_ASSIGNED_NATIVE215_RECOVERY_AND_ALL_RAW_REPLAYS"
                and phase["schema"]=="heptatorch.boundary215.recovery-worker.v1"
                and phase["status"]=="PASS_ALL_ASSIGNED_BATCHES_WITH_EXPLICIT_RECOVERY_AND_COMPLETE_REPLAYS"
                and outer["worker_id"]==phase["worker_id"]==i and outer["workers"]==phase["workers"]==8
                and outer["source_sha256"]==phase["source_sha256"]==B.SOURCE_SHA
                and outer["native_sha256"]==phase["native_sha256"]==B.NATIVE_SHA
                and outer["producer_inventory"]==phase["producer_inventory"]==inventory
                and outer["history"]==phase["history"]==history
                and outer["full29920_qualification_complete"] is False and phase["full29920_qualification_complete"] is False,
                "one complete actual successful new recovery subset with honest scope")
            B.need(outer["old_worker_success_claimed"] is False
                and outer["old_failed_workers_not_requalified"] is True
                and phase["old_failed_worker_is_not_marked_successful"] is True
                and all(phase[key] is True for key in ("full_fresh_build_and_reference_bound_before_and_after",
                    "all_complete_original_and_fresh_batches_pure_replayed","all_new_archives_every_member_verified",
                    "old_failure_and_unknown_reports_not_modified","original24_not_modified"))
                and phase["build"]==before["build"]==after["build"]==build
                and phase["reference"]==before["reference"]==after["reference"]==reference
                and before["producer_inventory"]==after["producer_inventory"]==inventory
                and before["history"]==after["history"]==history
                and before["status"]=="PASS_COMPLETE_FRESH_BEFORE_BINDING"
                and after["status"]=="PASS_COMPLETE_FRESH_AFTER_BINDING"
                and before["all29920_literal_schemas_checked"] is True
                and phase["before_admission"]==B.identity(before_path)
                and phase["after_admission"]==B.identity(after_path),"whole fresh before/after build/source/reference and replay custody")
            B.need(outer["phase_report"]==B.identity(phase_path)
                and outer["process_receipt"]==B.identity(process/"runner.json")
                and outer["first_report"]==B.identity(first/"first.json")
                and outer["complete_process_tree_and_streams"] is True
                and outer["all_original_numerical_Owner_predicates_retained"] is True,
                "whole actual new phase/first64/process receipt binding")
            expected_inner=[str(Path(sys.executable).resolve()),"-I","-S","-B",str(driver/"live.py")]
            expected_outer=["-I","-S","-B",str(driver/"run.py")]
            for name in names:
                expected_inner.extend(["--"+name,str(values[name])]);expected_outer.extend(["--"+name,str(values[name])])
            expected_inner.extend(["--record",str(record),"--worker-id",str(i)])
            expected_outer.extend(["--output",str(root),"--worker-id",str(i)])
            U.supervisor(B,process,expected_inner,172800)
            expected_stdout=B.read(process/"runner.stdout")+(json.dumps({key:outer[key] for key in FINAL_KEYS},sort_keys=True)+"\n").encode()
            authority_path=Path(entry["authority"]).resolve(strict=True)
            actual_authority=U.authority(B,authority_path,expected_outer,expected_stdout)
            B.need(actual_authority["job_id"] not in jobs,"distinct actual successful new worker identities")
            jobs.add(actual_authority["job_id"])
            assigned=[batch for batch in plan if batch["index"]>0 and (batch["index"]-1)%8==i]
            checkpoints=phase["checkpoints"]
            B.need(before["assigned_batches"]==assigned and len(checkpoints)==len(assigned)
                and [x["batch"] for x in checkpoints]==assigned,"whole exact assigned original case set and order")
            phase_counts=collections.Counter();origins=collections.Counter()
            for batch,checkpoint in zip(assigned,checkpoints):
                index=batch["index"];name=batch["name"];count=len(batch["indices"])
                B.need(index not in seen_batches and not seen_cases.intersection(batch["indices"]),"no repeated native batch or case in the accepted union")
                cp_path=record/"checkpoints"/(name+".json")
                B.need(B.document(B.read(cp_path))==checkpoint
                    and checkpoint["schema"]=="heptatorch.boundary215.recovery-checkpoint.v1"
                    and checkpoint["status"]=="PASS_COMPLETE_NATIVE_BATCH_UNDER_NEW_RECOVERY_REPLAY"
                    and checkpoint["producer_inventory"]==inventory
                    and checkpoint["reference_observations"]==reference["observations"]
                    and checkpoint["source_sha256"]==B.SOURCE_SHA and checkpoint["native_sha256"]==B.NATIVE_SHA
                    and checkpoint["original_worker_failure_preserved"] is True
                    and checkpoint["pure_replay_spawned_children"]==0,"entire immutable complete native/replay checkpoint")
                report_path=record/checkpoint["batch_report"]
                B.need(checkpoint["batch_report"]=="reports/"+name+".json"
                    and checkpoint["batch_report_identity"]==B.identity(report_path),"whole exact accepted batch report")
                item=B.document(B.read(report_path))
                fields=set(c2.V.BATCH_FIELDS)|({"capture_origin"} if version==2 else set())
                B.need(set(item)==fields and item["schema"]=="heptatorch.boundary215.recovered-complete-batch.v1"
                    and item["status"]==checkpoint["status"] and item["batch"]==batch
                    and item["mode"]==checkpoint["mode"] and item["source_sha256"]==B.SOURCE_SHA
                    and item["native_sha256"]==B.NATIVE_SHA and item["before_admission"]==B.identity(before_path)
                    and item["old_worker_success_claimed"] is False and item["pure_replay_spawned_children"]==0
                    and all(item[key] is True for key in c2.V.TRUE_FIELDS if key!="new_native_process_executed"),
                    "whole unchanged original numerical/Owner/replay predicates for every complete batch")
                input_path=record/"inputs"/(name+".jsonl")
                B.need(B.read(input_path)==b"".join(lines[j] for j in batch["indices"])
                    and item["actual_reference_lines"]==B.identity(input_path),"all exact actual fresh reference rows")
                decision_path=record/"decisions"/(name+".json");decision=B.document(B.read(decision_path))
                B.need(item["recovery_admission"]==B.identity(decision_path) and decision["batch"]==batch,
                    "whole actual complete-raw admission decision")
                if item["mode"]=="old-complete-replayed":
                    B.need(decision["kind"]=="REPLAY_EXISTING_COMPLETE_NATIVE_BATCH"
                        and decision["original_record"]==item["evidence_root"]
                        and decision["child"]==item["child"] and decision["files"]==item["files"]
                        and decision["original_worker_requalified"] is False
                        and decision["native_executed"] is False and decision["pure_numerical_replay_executed"] is False
                        and decision["new_complete_build_reference_custody_required"] is True
                        and item["new_native_process_executed"] is False and item["native_seconds"] is None,
                        "entire old complete native child recovered solely through the new original pure replay")
                    origin=decision.get("capture_origin","original-parallel")
                    B.need(origin in ("original-parallel","interrupted-recovery-v1-fresh-native"),"explicit accepted historical native capture")
                else:
                    B.need(item["mode"]=="fresh-native" and decision["kind"]=="FRESH_NATIVE_REQUIRED"
                        and decision["partial_native_session_reused"] is False and decision["old_evidence_mutated"] is False
                        and item["new_native_process_executed"] is True and item["evidence_root"]==str(record)
                        and type(item["native_seconds"]) in (int,float) and item["native_seconds"]>=0,
                        "only an incomplete prior batch leads to a wholly fresh actual native session")
                    origin="current-recovery-v2-fresh-native" if version==2 else "current-recovery-v1-fresh-native"
                if version==2:B.need(item["capture_origin"]==checkpoint["capture_origin"]==origin,"explicit additive recovery origin")
                B.need(type(item["pure_replay_seconds"]) in (int,float) and item["pure_replay_seconds"]>=0,
                    "actual complete original numerical replay duration")
                raw_root=Path(item["evidence_root"]).resolve(strict=True)
                native=U.native_files(c,raw_root,item["child"],item["files"],item["current_physical_files"])
                if item["mode"]=="old-complete-replayed":
                    B.need(native["complete_original_transport"]==decision["original_native_transport"]
                        and native["files"]==decision["all_complete_raw_files_verified"],"same full accepted original native EOF/transport/raw census")
                counts=U.terminal(B,c.A,item["child"],batch,lines)
                B.need(checkpoint["actual_counts"]==dict(counts)
                    and checkpoint["frames"]==15*count and checkpoint["owner_observations"]==52*count
                    and checkpoint["ordered_events"]==67*count,"all unchanged batch counters")
                sealed=U.archive(B,record,batch,checkpoint,item)
                archives.append(dict(batch=index,worker_id=i,cases=count,mode=item["mode"],capture_origin=origin,
                    checkpoint=B.identity(cp_path),batch_report=B.identity(report_path),**sealed))
                origins[origin]+=count;phase_counts.update(counts)
                seen_batches[index]=batch;seen_cases.update(batch["indices"])
                for p in (cp_path,report_path,input_path,decision_path,record/checkpoint["archive"]["file"],
                          record/checkpoint["archive"]["manifest"]):stable(p)
            completed=sum(len(batch["indices"]) for batch in assigned)
            recovered=origins["original-parallel"]+origins["interrupted-recovery-v1-fresh-native"]
            fresh=completed-recovered
            B.need(outer["completed_cases"]==phase["completed_cases"]==completed
                and outer["completed_batches"]==phase["completed_batches"]==len(assigned)
                and outer["recovered_original_cases"]==phase["recovered_original_cases"]==recovered
                and outer["fresh_native_cases"]==phase["fresh_native_cases"]==fresh
                and outer["actual_counts"]==phase["actual_counts"]==dict(phase_counts)
                and outer["frames"]==phase["frames"]==15*completed
                and outer["owner_observations"]==phase["owner_observations"]==52*completed
                and outer["ordered_events"]==phase["ordered_events"]==67*completed,
                "entire outer and inner worker denominator exactly equals all accepted raw cases")
            if version==2:
                B.need(phase["recovered_original_parallel_cases"]==origins["original-parallel"]
                    and phase["recovered_interrupted_recovery_cases"]==origins["interrupted-recovery-v1-fresh-native"],
                    "explicit additional capture origins retain their separate totals")
            all_totals.update(phase_counts);recovery_totals.update(origins)
            processes.append(dict(worker_id=i,version=version,output=str(root),authority=actual_authority,
                outer=B.identity(outer_path),phase=B.identity(phase_path),receipt=B.identity(process/"runner.json"),
                completed_cases=completed,completed_batches=len(assigned),capture_origins=dict(origins)))
            for p in (outer_path,phase_path,before_path,after_path,process/"runner.json",
                      process/"runner.stdout",process/"runner.stderr",authority_path):stable(p)
            B.need(R.inventory(c)==inventory and R.bind_history(c,values["incident"],values["quiescence"],
                types.SimpleNamespace(**kwargs))==history,"whole source and historical failure records remain unchanged")

        fence_path=Path(manifest["retired_unknown_evidence"]).resolve(strict=True)
        fence_doc=B.document(B.read(fence_path))
        B.need(fence_doc["schema"]=="heptatorch.boundary215.retired-unknown-replacement.v1"
            and fence_doc["original_job_id"]=="1a275cfb83a-10ced-1a9e0"
            and fence_doc["replacement_worker_id"]==3,"exact historical unknown launch remains separately preserved")
        fence=B.document(fence_doc["retirement_raw"]["content"][0]["text"])
        quiet=fence_doc["current_quiescence"];unit=quiet["unit_state"]
        qrequest=fence_doc["quiescence_request"]
        qlaunch=B.document(fence_doc["quiescence_launch_raw"]["content"][0]["text"])
        qstatus=B.document(fence_doc["quiescence_status_raw"]["content"][0]["text"])
        qstream=B.document(fence_doc["quiescence_stream_raw"]["content"][0]["text"])
        qjob=qlaunch["job"];qout=qstream["stdout"];qerr=qstream["stderr"];qraw=bytes.fromhex(qout["bytes_hex"])
        B.need(qrequest["host"]==qjob["host"]=="desktop"
            and qrequest["executable"]==qjob["executable"]=="/usr/bin/python3.12"
            and qrequest["args"]==qjob["args"]==["-I","-S","-B","-"]
            and qrequest["stdin"]==QUIESCENCE_PROBE_STDIN
            and qrequest["idempotency_key"]==qjob["idempotency_key"]
            and qjob["launch_state"]=="launched" and qjob["launch_error"] is None
            and qlaunch["launch"]["ok"] is True and qlaunch["local_record_pending"] is False
            and qstatus["job_id"]==qstream["job_id"]==qjob["id"]
            and qstatus["state"]=="succeeded" and qstatus["exit_code"]==0
            and qstatus["output_complete"] is True and qstatus["terminal_publication_confirmed"] is True
            and qout["offset"]==0 and qout["eof"] is True
            and qout["next_offset"]==qout["size"]==len(qraw)
            and qraw==qout["text"].encode() and B.document(qraw)==quiet
            and qerr["offset"]==qerr["next_offset"]==qerr["size"]==0
            and qerr["eof"] is True and qerr["bytes_hex"]==qerr["text"]=="",
            "whole exact actual read-only quiescence probe source, invocation, successful exit and full output")

        B.need(fence["job_id"]==fence_doc["original_job_id"] and fence["state"]=="retired_unobserved"
            and fence["future_original_launch_fenced"] is True
            and fence["historical_execution_outcome"]=="unknown"
            and fence["original_request_must_not_be_replayed"] is True
            and fence["fence_sha256"]=="6624f780286235238476d891e3e9c122e4ed51a59d5cfe99351c65d10ab9a21d"
            and fence_doc["original_job_id"] not in jobs
            and quiet["job_id"]==fence_doc["original_job_id"] and quiet["query_exit_code"]==0
            and quiet["groups"]==[] and quiet["previous_output_exists"] is False
            and unit["LoadState"]=="not-found" and unit["ActiveState"]=="inactive" and unit["SubState"]=="dead"
            and unit["MainPID"]==unit["ControlPID"]=="0" and unit["ControlGroup"]=="",
            "old unknown identity is formally fenced and was independently observed quiescent before replacement")
        accepted3=next(item for item in processes if item["worker_id"]==3)
        B.need(fence_doc["replacement_job_id"]==accepted3["authority"]["job_id"]
            and fence_doc["replacement_output"]==accepted3["output"],"exact new independent replacement identity")
        stable(fence_path)
        B.need(sorted(seen_batches)==list(range(484)) and sorted(seen_cases)==list(range(29920))
            and [seen_batches[i] for i in range(484)]==plan,"all484 original batches and all29920 original cases exactly once")
        B.need(dict(all_totals)==EXPECTED_COUNTS and len(processes)==9 and len(jobs)==8,
            "complete exact original numerical/Owner/snapshot/rollback/release denominators")
        B.need(c1.C.bind_build(repository,build_path,binary)==build,"whole actual source/image ancestry unchanged after full union")
        _,after_reference,after_specs=B.bind_reference(reference_path,producer/"model.py")
        B.need(after_reference==reference and after_specs==specs
            and source(B,v1,PINS_V1)==pins1 and source(B,v2,PINS_V2)==pins2
            and R1.inventory(c1)==inventories[1] and R2.inventory(c2)==inventories[2]
            and B.identity(manifest_path)==manifest_identity
            and {name:B.identity(HERE/name) for name in FILES}==own,
            "whole fresh reference, original/inherited source, both recovery producers and union source unchanged")
        for path,pin in consumed.items():B.need(B.file_record(Path(path))==pin,"all accepted archive/control evidence physically unchanged throughout whole union")
        B.need("torch" not in sys.modules,"whole union imports no Torch")
        report.update(status="PASS_ALL_29920_BOUNDARY215_NATIVE_AND_COMPLETE_RECOVERED_RAW_REPLAYS",
            completed_cases=29920,completed_batches=484,frames=448800,owner_observations=1555840,
            ordered_events=2004640,actual_counts=dict(all_totals),capture_origins=dict(recovery_totals),
            original_first64_cases=64,processes=processes,archives=sorted(archives,key=lambda x:x["batch"]),
            build=build,reference=reference,retired_unknown_evidence=B.identity(fence_path),
            full29920_qualification_complete=True,original24_not_modified=True,
            every_accepted_worker_actual_exit_zero_and_complete_streams=True,
            every_worker_complete_fresh_before_and_after_custody=True,
            every_case_uses_unchanged_original_numerical_Owner_replay_predicates=True,
            every_actual_native_protocol_EOF_and_complete_CAS_verified=True,
            every_archive_member_fully_decompressed_and_compared=True,
            every_gradient_matches_whole_actual_fresh_reference=True,
            full_union_build_and_reference_bound_before_and_after=True,
            all_original_failed_and_unknown_workers_remain_failed_or_unknown=True)
    except BaseException as error:
        report.update(status="FAIL_COMPLETE_RECOVERED_UNION",error_type=type(error).__name__,error=str(error));raise
    finally:B.save(output/"report.json",report)
    print(json.dumps({key:report[key] for key in ("status","completed_cases","completed_batches","frames",
        "owner_observations","ordered_events","actual_counts","capture_origins","full29920_qualification_complete")},
        sort_keys=True),flush=True)
if __name__=="__main__":main()
