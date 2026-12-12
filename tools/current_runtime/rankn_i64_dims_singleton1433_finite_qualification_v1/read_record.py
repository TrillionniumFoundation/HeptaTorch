#!/usr/bin/env python3
"""Independent complete replay of own1433 original96+fixed3 and original117/8."""
import argparse,hashlib,importlib.util,json,math,os,sys,time,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent;PRODUCER=HERE
PRODUCER_ADMIT="92ed978e3dc036910ee181ec41183153cd5c749161c5bd088014c102b5195704"
def need(ok,message):
    if not ok:raise AssertionError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def dump(path,value):
    with Path(path).open("x")as stream:json.dump(value,stream,sort_keys=True,indent=2,allow_nan=False);stream.write("\n")
def load(path,name,pin=None):
    raw=Path(path).read_bytes();need(pin is None or sha(raw)==pin,"full source "+str(path))
    spec=importlib.util.spec_from_file_location(name,path);module=importlib.util.module_from_spec(spec)
    sys.modules[name]=module;exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),module.__dict__);return module

def verify_sources(expected):
 admit=load(HERE/"admit.py","finite1433_pure_local_admit",PRODUCER_ADMIT)
 contract,_=admit.verify_local(expected)
 return contract
def execution_guard(event,args):
    denied=("subprocess.","socket.","ctypes.","os.exec","os.spawn","os.posix_spawn")
    if event in("os.fork","os.forkpty","os.system")or event.startswith(denied):
        raise AssertionError("pure replay forbids process/network/foreign execution: "+event)
    if event=="import"and str(args[0]).split(".")[0]=="torch":
        raise AssertionError("pure replay never imports Torch")
    if event=="open"and isinstance(args[0],(str,bytes,os.PathLike)):
        p=os.fsdecode(args[0]);need(not(p=="/proc"or p.startswith("/proc/")),"pure replay never reads process memory")

def main(a):
    need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,
         "isolated no-site no-pyc assertions-enabled interpreter")
    need(a.record.is_dir()and not a.output.exists()and a.output!=a.record and a.record not in a.output.parents,
         "separate new pure output")
    need(a.authority!=a.record and a.record not in a.authority.parents,
         "original raw H authority is external to the complete immutable native census")
    contract=verify_sources(a.expected_contract_sha256)
    replay=load(HERE/"replay.py","finite1433_complete_recorded_sessions",contract["local_inputs"]["replay.py"]["sha256"])
    E=replay.E
    sys.addaudithook(execution_guard)
    a.output.mkdir(parents=True,exist_ok=False);started=time.monotonic();stage="source-and-reference"
    try:
        admit=load(HERE/"admit.py","finite1433_pure_current_admit",PRODUCER_ADMIT)
        profile,ledger,pc=admit.admit(a.expected_contract_sha256)
        reference,recipes,expected=admit.reference_binding(pc,ledger)
        gate=admit.module(admit.OLD/"gate.py","finite1433_pure_original_gate",pc["original_gate_sha256"],ledger)
        native=gate.native;wire,observe=native.framework()
        record_report=E.jsonfile(a.record/"report.json",a.expected_native_report_sha256)
        authority=E.verify_finished_native_authority(a.authority,a.expected_authority_sha256,a.expected_native_job_id,
                     record_report,a.record,PRODUCER,a.expected_contract_sha256,admit.NATIVE)
        catalog=E.jsonfile(a.record/"records.json",record_report["records_sha256"])
        need(set(catalog)=={"schema","files"}and catalog["schema"]=="heptatorch.singleton1433.finite99.complete-record-census.v1",
             "whole original pre-report evidence census")
        census=catalog["files"];need(type(census)is dict and len(census)==record_report["record_files"],"all original members")
        for name,row in census.items():E.inside(a.record,name);E.validate_file_record(row)
        names=set(census)|{"records.json","report.json"}
        need(E.file_census(a.record)==names,"no omitted or extra native artifact; H authority is external")
        def bound(name):
            need(name in census,"root record bound")
            row=census[name];path=E.inside(a.record,name);raw=E.read(path,row["sha256"])
            E.compare_file_record(E.FILES[str(path)],row);return raw
        need(json.loads(bound("source-proof.json"))==E.json_roundtrip(profile),"whole fresh source/build proof")
        need(json.loads(bound("reference-binding.json"))==E.json_roundtrip(reference),"whole fixed reference provenance")
        need(bound("selection.json")==E.canonical(expected),"all complete original selected records and namespaces")
        before=json.loads(bound("inputs-before.json"));after=json.loads(bound("inputs-after.json"))
        need(before==after and set(before)==set(ledger),"all original inputs unchanged and full fresh domain")
        for path,row in before.items():
            E.validate_file_record(row)
            need({k:row[k]for k in("bytes","sha256","mode")}=={k:ledger[path][k]for k in("bytes","sha256","mode")},
                 "all actual source/reference bytes and modes equal fresh bound inputs")
        processes=json.loads(bound("native-processes.json"))
        need(set(processes)=={"schema","processes"}and processes["schema"]=="heptatorch.singleton1433.finite99.native-processes.v1",
             "whole process table schema")
        process_rows=processes["processes"]
        process_names=["selected-%03d-original-%06d"%(i,item["row"]["spec"]["index"])for i,item in enumerate(expected)]
        need(type(process_rows)is list and len(process_rows)==100
             and [r["name"]for r in process_rows]==process_names+["protocol-controls"],
             "exact99 independently selected children followed by original protocol child")
        owner_manifest=json.loads(bound("owner-manifest.json"))
        need(set(owner_manifest)=={"schema","objects"}and owner_manifest["schema"]=="heptatorch.singleton1433.finite99.complete-owner-manifest.v1",
             "whole complete Owner manifest schema")
        actual_pin=census["actual.jsonl"]
        need(actual_pin["sha256"]==record_report["actual_sha256"],"actual stream bound by report")
        actual=E.iter_jsonline_records(a.record/"actual.jsonl",actual_pin["sha256"],actual_pin["bytes"])
        totals=gate.counters();reconstructed_processes=[];reconstructed_objects=[];last=-1
        def replay_child(row):
            session=replay.ReplaySession(a.record,row,census,admit.NATIVE)
            run=native.CapturedRun(wire,observe,admit.D/"heptatorch",a.record/row["name"],session=session,persist=False)
            return session,run
        def finish_child(session,run,final,geometry_index):
            run.finish();reconstructed_processes.append(session.check_reconstruction(run,final,geometry_index))
            for item in run.owner_objects.values():
                reconstructed_objects.append(dict(item,path=session.row["name"]+"/"+item["file"]))
        for ordinal,item in enumerate(expected):
            fixed=item["row"];index=fixed["spec"]["geometry"]["index"];name=process_names[ordinal];stage=name
            need(item["selection_index"]==ordinal==len(reconstructed_processes),"every selected original exactly once")
            session,run=replay_child(process_rows[ordinal])
            state=gate.begin_geometry(run,fixed,totals)
            results=gate.execute_batch(state,run,[fixed],totals)
            need(len(results)==1 and results[0]["index"]==fixed["spec"]["index"],"original indices remain unchanged")
            row=results[0];row.update(process=name,selection_index=ordinal,
                  reference_namespace=item["reference_namespace"],selection_mode=item["mode"])
            try:raw,observed=next(actual)
            except StopIteration:raise AssertionError("actual stream truncated before fixed99")
            replay.compare_actual_row(raw,observed,row);last=ordinal
            final=gate.finish_geometry(state,run,totals);finish_child(session,run,final,index)
            if ordinal%16==0 or ordinal==98:
                print(json.dumps(dict(stage="pure1433-finite99",completed=ordinal+1,cases=totals["cases"],
                                     success=totals["success"],rejected=totals["rejected"])),flush=True)
        try:next(actual)
        except StopIteration:pass
        else:raise AssertionError("extra actual result beyond fixed99")
        E.compare_file_record(E.FILES[str(a.record/"actual.jsonl")],actual_pin)
        need(last==98 and totals["cases"]==totals["geometries"]==totals["success"]==99
             and totals["rejected"]==0 and totals["output_releases"]==totals["input_releases"]==99
             and totals["full_owner_refusals"]==0 and totals["successful_batches"]==99
             and totals["by_operation"]==reference["selected_counts"],"complete selected numeric denominator and lifetimes")
        stage="protocol-controls";session,run=replay_child(process_rows[99])
        final=gate.protocol_controls(run,recipes.geometries(),totals);finish_child(session,run,final,None)
        need(totals["protocol_refusals"]==117 and totals["late_failure_transactions"]==8,"all original protocol/late rollback controls")
        need(E.canonical(dict(schema=processes["schema"],processes=reconstructed_processes))
             ==bound("native-processes.json"),"complete regenerated process manifest")
        need(E.canonical(dict(schema=owner_manifest["schema"],objects=reconstructed_objects))
             ==bound("owner-manifest.json"),"complete regenerated Owner manifest")
        timing=json.loads(bound("timing.json"))
        need(set(timing)=={"seconds"}and type(timing["seconds"])in(int,float)
             and math.isfinite(timing["seconds"])and timing["seconds"]>=0,"separate observed timing only")
        expected_report=dict(schema="heptatorch.singleton1433.finite99.native-qualification.v1",
          status="PASS_ORIGINAL96_PLUS_FIXED3_AND_ORIGINAL117_PROTOCOL_8_LATE_TRANSACTIONS",
          source_contract_sha256=a.expected_contract_sha256,source_sha256=admit.SOURCE,functions=1433,
          build_sha256=admit.BUILD,native_sha256=admit.NATIVE,source_proof_sha256=census["source-proof.json"]["sha256"],
          reference_binding_sha256=census["reference-binding.json"]["sha256"],
          reference_report_sha256=admit.REF_REPORT,reference_observations_sha256=admit.OBS_SHA,
          selected_reference_sha256=census["selection.json"]["sha256"],
          supplemental_reference_sha256=reference["supplemental_reference"]["observations_sha256"],
          original_reference_cases=135318,selected_original_cases=96,selected_supplemental_cases=3,
          counts=totals,native_processes=len(reconstructed_processes),
          frames=sum(x["frames"]for x in reconstructed_processes),
          owner_observations=sum(x["owner_observations"]for x in reconstructed_processes),
          owner_objects=len(reconstructed_objects),rollback_bytes=sum(x["rollback_bytes"]for x in reconstructed_processes),
          readonly_bytes=sum(x["readonly_bytes"]for x in reconstructed_processes),
          actual_sha256=actual_pin["sha256"],records_sha256=record_report["records_sha256"],record_files=len(census),
          all_bound_inputs_unchanged=True,original_session_timeout_seconds=120,
          native_executed=True,Torch_executed_here=False,HIA_interpreter_used=False,OOM_qualified=False,
          numerical_expectations_from_actual_fixed_reference_only=True,
          all_complete_request_response_and_owner_bytes_retained=True,full_upstream_contract_qualified=False,
          full135318_native_qualified=False,other_candidate_qualification_transferred=False)
        need(record_report==expected_report,"entire native report reconstructed without omitted fields")
        seen={Path(path).relative_to(a.record).as_posix()for path in E.FILES if a.record in Path(path).parents}
        need(seen==names and E.file_census(a.record)==names,"every original native file read completely through exact EOF")
        for name,row in census.items():E.compare_file_record(E.FILES[str(a.record/name)],row)
        admit.finish_inputs(ledger);verify_sources(a.expected_contract_sha256)
        dump(a.output/"source-proof.json",profile);dump(a.output/"reference-binding.json",reference)
        dump(a.output/"native-authority-verification.json",authority)
        dump(a.output/"complete-evidence-files.json",E.FILES);dump(a.output/"fresh-input-census.json",ledger)
        dump(a.output/"timing.json",dict(seconds=time.monotonic()-started))
        report=dict(schema="heptatorch.singleton1433.finite99.independent-pure.v1",
          status="PASS_COMPLETE_ORIGINAL96_PLUS_FIXED3_AND117_8_PHYSICAL_REPLAY",
          source_contract_sha256=a.expected_contract_sha256,source_sha256=admit.SOURCE,functions=1433,
          build_sha256=admit.BUILD,native_sha256=admit.NATIVE,
          actual_native_job_id=a.expected_native_job_id,actual_native_report_sha256=a.expected_native_report_sha256,
          actual_authority_sha256=a.expected_authority_sha256,reference_observations_sha256=admit.OBS_SHA,
          original_reference_cases=135318,selected_original_cases=96,selected_supplemental_cases=3,
          counts=totals,native_processes=len(reconstructed_processes),frames=expected_report["frames"],
          owner_observations=expected_report["owner_observations"],owner_objects=len(reconstructed_objects),
          rollback_bytes=expected_report["rollback_bytes"],readonly_bytes=expected_report["readonly_bytes"],
          record_files=len(census),authority_outside_native_record=True,all_complete_requests_responses_owners_consumed=True,
          fixed_reference_order_and_whole_report_reconstructed=True,all_source_and_record_bytes_modes_unchanged=True,
          native_executed_here=False,subprocess_executed_here=False,Torch_executed_here=False,HIA_interpreter_used=False,
          OOM_qualified=False,full_upstream_contract_qualified=False,full135318_native_qualified=False,
          other_candidate_qualification_transferred=False)
        dump(a.output/"report.json",report);print(json.dumps(report,sort_keys=True),flush=True)
    except BaseException:
        dump(a.output/"failure.json",dict(status="FAIL_COMPLETE_FINITE99_PURE",stage=stage,
          traceback=traceback.format_exc(),original_record_unchanged=True,native_executed_here=False))
        raise
if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--record",type=lambda x:Path(x).absolute(),required=True)
    p.add_argument("--authority",type=lambda x:Path(x).absolute(),required=True)
    p.add_argument("--expected-contract-sha256",required=True)
    p.add_argument("--expected-native-job-id",required=True)
    p.add_argument("--expected-native-report-sha256",required=True)
    p.add_argument("--expected-authority-sha256",required=True)
    p.add_argument("--output",type=lambda x:Path(x).absolute(),required=True)
    main(p.parse_args())
