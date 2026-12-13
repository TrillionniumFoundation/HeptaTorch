#!/usr/bin/env python3
"""Full independent replay of all6756 fixed I64 nonzero(as_tuple=False) cases."""
import argparse,ast,difflib,hashlib,importlib.util,json,math,os,sys,time,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
PRODUCER=HERE.with_name("rankn_i64_nonzero_qualification1457_v1")
PRODUCER_CONTRACT="2967305e4ce61ca619fd344f91183ee4cc1c09e72e906f3df69747a5e88c7714"
PRODUCER_ADMIT="66fff3a4769a3c4db7a809fecf64c377f8eb367fbbad622fcfedd699c9cb0f99"
def need(ok,message):
    if not ok:raise AssertionError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def dump(path,value):
    with Path(path).open("x")as stream:json.dump(value,stream,sort_keys=True,indent=2,allow_nan=False);stream.write("\n")
def load(path,name,pin=None):
    raw=Path(path).read_bytes();need(pin is None or sha(raw)==pin,"full source "+str(path))
    spec=importlib.util.spec_from_file_location(name,path);module=importlib.util.module_from_spec(spec)
    sys.modules[name]=module;exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),module.__dict__);return module
def source_lineage():
    return load(HERE/"lineage.py","nonzero159_whole_parent80_request_inverse","d6db2613c340edda92541fe62d6cda433ab27ef2f69773e3a1b4e65040430431")
def verify_sources(expected):
    return source_lineage().verify_sources(expected)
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
    sys.addaudithook(execution_guard)
    contract=verify_sources(a.expected_contract_sha256)
    need(a.expected_native_job_id==contract["native_job_id"],"explicit unique159 actual native job")
    replay=load(HERE/"replay.py","nonzero159_complete_recorded_sessions",contract["local_inputs"]["replay.py"]["sha256"])
    E=replay.E
    a.output.mkdir(parents=True,exist_ok=False);started=time.monotonic();stage="source-and-reference"
    try:
        admit=load(PRODUCER/"admit.py","nonzero159_pure_original_admit",PRODUCER_ADMIT)
        profile,ledger,pc=admit.admit(PRODUCER_CONTRACT)
        reference,recipes,expected=admit.reference_binding(pc,ledger)
        gate=admit.module(PRODUCER/"gate.py","nonzero159_pure_original_gate",pc["local_inputs"]["gate.py"]["sha256"],ledger)
        native=gate.native;wire,observe=native.framework()
        record_report=E.jsonfile(a.record/"report.json",a.expected_native_report_sha256)
        exact_request=source_lineage().verify_actual_identity(a,contract,E)
        authority=E.verify_finished_native_authority(a.authority,a.expected_authority_sha256,a.expected_native_job_id,
                     record_report,a.record,PRODUCER,PRODUCER_CONTRACT,admit.NATIVE)
        catalog=E.jsonfile(a.record/"records.json",record_report["records_sha256"])
        need(set(catalog)=={"schema","files"}and catalog["schema"]=="heptatorch.rankn-i64-nonzero159-on1457.complete-record-census.v1",
             "whole original pre-report evidence census")
        census=catalog["files"];need(type(census)is dict and len(census)==record_report["record_files"]==contract["native_record_files"],"all original members")
        for name,row in census.items():E.inside(a.record,name);E.validate_file_record(row)
        boundary=load(HERE/"boundary.py","nonzero159_external_authority_boundary",contract["local_inputs"]["boundary.py"]["sha256"])
        names,boundary_binding=boundary.bind(a.record,a.authority,census,E)
        def bound(name):
            need(name in census,"root record bound")
            row=census[name];path=E.inside(a.record,name);raw=E.read(path,row["sha256"])
            E.compare_file_record(E.FILES[str(path)],row);return raw
        need(json.loads(bound("source-proof.json"))==E.json_roundtrip(profile),"whole fresh source/build proof")
        need(json.loads(bound("reference-binding.json"))==E.json_roundtrip(reference),"whole fixed reference provenance")
        before=json.loads(bound("inputs-before.json"));after=json.loads(bound("inputs-after.json"))
        need(before==after and set(before)==set(ledger),"all original inputs unchanged and full fresh domain")
        for path,row in before.items():
            E.validate_file_record(row)
            need({k:row[k]for k in("bytes","sha256","mode")}=={k:ledger[path][k]for k in("bytes","sha256","mode")},
                 "all actual source/reference bytes and modes equal fresh bound inputs")
        processes=json.loads(bound("native-processes.json"))
        need(set(processes)=={"schema","processes"}and processes["schema"]=="heptatorch.rankn-i64-nonzero159-on1457.native-processes.v1",
             "whole process table schema")
        process_rows=processes["processes"]
        need(type(process_rows)is list and len(process_rows)==6757
             and [r["name"]for r in process_rows]==["geometry-%04d"%i for i in range(6756)]+["protocol-controls"],
             "exact6756 numerical children followed by protocol child")
        owner_manifest=json.loads(bound("owner-manifest.json"))
        need(set(owner_manifest)=={"schema","objects"}and owner_manifest["schema"]=="heptatorch.rankn-i64-nonzero159-on1457.complete-owner-manifest.v1",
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
        for group in admit.reference_groups(expected):
            index=group[0]["spec"]["geometry"]["index"];name="geometry-%04d"%index;stage=name
            need(index==len(reconstructed_processes),"every original geometry exactly once")
            session,run=replay_child(process_rows[index])
            state=gate.begin_geometry(run,group[0],totals)
            for batch in gate.batches(group):
                results=gate.execute_batch(state,run,batch,totals)
                for row in results:
                    need(row["index"]==last+1,"every case remains in original order")
                    row["process"]=name
                    try:raw,observed=next(actual)
                    except StopIteration:raise AssertionError("actual stream truncated before fixed denominator")
                    replay.compare_actual_row(raw,observed,row);last+=1
            final=gate.finish_geometry(state,run,totals);finish_child(session,run,final,index)
            if index%16==0 or index==6755:
                print(json.dumps(dict(stage="pure159",geometries=index+1,cases=totals["cases"],
                                     success=totals["success"],rejected=totals["rejected"])),flush=True)
        try:next(actual)
        except StopIteration:pass
        else:raise AssertionError("extra actual result beyond fixed reference")
        E.compare_file_record(E.FILES[str(a.record/"actual.jsonl")],actual_pin)
        need(last==6755 and totals["cases"]==6756 and totals["geometries"]==6756
             and totals["success"]==6756 and totals["rejected"]==0
             and totals["output_releases"]==6756 and totals["input_releases"]==6756
             and totals["full_owner_refusals"]==0 and totals["successful_batches"]==contract["successful_batches"]==6756
             and totals["by_operation"]==reference["counts"]["by_operation"],"complete original numeric denominator and lifetimes")
        need(totals["by_error_type"]=={},"the complete fixed nonzero reference contains no rejected cases")
        measured=reference["measured_output_census"];categories=measured["classes"]
        need(totals["output_initial_versions"]==measured["initial_versions"],"every actual initial Version population")
        need(totals["output_layout_categories"]==dict(scalar_input=categories["rank:0"],
             empty_input=categories["empty_input"],nnz_zero=categories["nnz0"],nnz_one=categories["nnz1"],
             nnz_multiple=categories["nnz_many"],zero_output_elements=categories["zero_output_elements"],
             noncontiguous_output=sum(x["cases"]for x in measured["measured_output_geometries"]if not x["contiguous"])),
             "whole observed layout categories reconstructed independently from native captures")
        stage="protocol-controls";session,run=replay_child(process_rows[6756])
        final=gate.protocol_controls(run,recipes.geometries(),totals);finish_child(session,run,final,None)
        need(totals["protocol_refusals"]==59 and totals["late_failure_transactions"]==8,"all original protocol/late rollback controls")
        need(E.canonical(dict(schema=processes["schema"],processes=reconstructed_processes))
             ==bound("native-processes.json"),"complete regenerated process manifest")
        need(E.canonical(dict(schema=owner_manifest["schema"],objects=reconstructed_objects))
             ==bound("owner-manifest.json"),"complete regenerated Owner manifest")
        timing=json.loads(bound("timing.json"))
        need(set(timing)=={"seconds"}and type(timing["seconds"])in(int,float)
             and math.isfinite(timing["seconds"])and timing["seconds"]>=0,"separate observed timing only")
        expected_report=dict(schema="heptatorch.rankn-i64-nonzero159-on1457.native-qualification.v1",
          status="PASS_ALL6756_FIXED_I64_NONZERO_AND_SEPARATE_PROTOCOL_OWNER_CONTROLS",
          source_contract_sha256=PRODUCER_CONTRACT,source_sha256=admit.SOURCE,functions=1457,
          build_sha256=admit.BUILD,native_sha256=admit.NATIVE,source_proof_sha256=census["source-proof.json"]["sha256"],
          reference_binding_sha256=census["reference-binding.json"]["sha256"],
          reference_report_sha256=admit.REF_REPORT,reference_observations_sha256=admit.OBS_SHA,
          counts=totals,native_processes=len(reconstructed_processes),
          frames=sum(x["frames"]for x in reconstructed_processes),
          owner_observations=sum(x["owner_observations"]for x in reconstructed_processes),
          owner_objects=len(reconstructed_objects),rollback_bytes=sum(x["rollback_bytes"]for x in reconstructed_processes),
          readonly_bytes=sum(x["readonly_bytes"]for x in reconstructed_processes),
          actual_sha256=actual_pin["sha256"],records_sha256=record_report["records_sha256"],record_files=len(census),
          all_bound_inputs_unchanged=True,original_session_timeout_seconds=120,
          late_failures_included_in_protocol_refusals=True,postresult_mutation_qualified=False,
          measured_reference_census_sha256=admit.CENSUS_REPORT,
          native_executed=True,Torch_executed_here=False,HIA_interpreter_used=False,OOM_qualified=False,
          numerical_expectations_from_actual_fixed_reference_only=True,
          all_complete_request_response_and_owner_bytes_retained=True,full_upstream_contract_qualified=False)
        need(record_report==expected_report,"entire native report reconstructed without omitted fields")
        seen={Path(path).relative_to(a.record).as_posix()for path in E.FILES if a.record in Path(path).parents}
        need(seen==names and E.file_census(a.record)==names,
             "every original native record read completely and no extra member")
        final_names,final_boundary=boundary.bind(a.record,a.authority,census,E)
        need(final_names==names and final_boundary==boundary_binding,"external authority boundary unchanged")
        for name,row in census.items():E.compare_file_record(E.FILES[str(a.record/name)],row)
        admit.finish_inputs(ledger)
        verify_sources(a.expected_contract_sha256)
        dump(a.output/"source-proof.json",profile);dump(a.output/"reference-binding.json",reference)
        dump(a.output/"native-authority-verification.json",authority)
        dump(a.output/"exact-reviewed-native-request.json",exact_request)
        dump(a.output/"bound-H-authority-location.json",boundary_binding)
        dump(a.output/"complete-evidence-files.json",E.FILES)
        dump(a.output/"fresh-input-census.json",ledger)
        dump(a.output/"timing.json",dict(seconds=time.monotonic()-started))
        report=dict(schema="heptatorch.rankn-i64-nonzero159-on1457.independent-pure.v1",
          status="PASS_COMPLETE6756_REPLAY_AND_ALL_PHYSICAL_EVIDENCE",
          pure_contract_sha256=a.expected_contract_sha256,producer_contract_sha256=PRODUCER_CONTRACT,
          source_sha256=admit.SOURCE,functions=1457,build_sha256=admit.BUILD,native_sha256=admit.NATIVE,
          actual_native_job_id=a.expected_native_job_id,actual_native_report_sha256=a.expected_native_report_sha256,
          actual_authority_sha256=a.expected_authority_sha256,reference_observations_sha256=admit.OBS_SHA,
          counts=totals,native_processes=len(reconstructed_processes),frames=expected_report["frames"],
          owner_observations=expected_report["owner_observations"],owner_objects=len(reconstructed_objects),
          rollback_bytes=expected_report["rollback_bytes"],readonly_bytes=expected_report["readonly_bytes"],
          record_files=len(census),out_of_band_H_transport_entries=0,external_H_authority_binding=boundary_binding,
          all_complete_requests_responses_owners_consumed=True,
          fixed_reference_order_and_whole_report_reconstructed=True,
          entire_actual_request_equals_reviewed_intent=True,reviewed_native_intent_sha256=contract["reviewed_native_intent_sha256"],
          complete_parent20_and_previous20_and16_and_original80_source_inverse_verified=True,historical_parent_controls=302,new_parent_controls_executed=0,
          all_source_and_record_bytes_modes_unchanged=True,native_executed_here=False,
          subprocess_executed_here=False,Torch_executed_here=False,HIA_interpreter_used=False,
          late_failures_included_in_protocol_refusals=True,postresult_mutation_qualified=False,
          measured_reference_census_sha256=admit.CENSUS_REPORT,
          OOM_qualified=False,full_upstream_contract_qualified=False)
        dump(a.output/"report.json",report);print(json.dumps(report,sort_keys=True),flush=True)
    except BaseException:
        dump(a.output/"failure.json",dict(status="FAIL_COMPLETE_I64_NONZERO_PURE",stage=stage,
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
