#!/usr/bin/env python3
"""Complete fixed60 replay from original frames and Owner bytes; no native or Torch execution."""
import argparse,ast,difflib,hashlib,importlib.util,json,math,os,sys,time,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
PRODUCER=HERE.with_name("tensor_where_unified1524_fixed60_qualification_v2")
PRODUCER_CONTRACT="f3c70753216c8c67eff0eceb4531b5e18ac03748e306100c73cb6f3d6cfa78e0"
PRODUCER_ADMIT="aa2542bff0c83fd7609f7560a531ab77324c911cce8e93c88ed6199499c91d53"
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
    return load(HERE/"lineage.py","fixed60_complete_actual_lineage","6da1611cebffb8ef2acf52be13d2b0f858f76d9ecff6c4d066038235b3c4f52a")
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

def project_group_process(process,replay):
    """Exact one-key bijection; the original ReplaySession decoder is unchanged."""
    expected=(replay.PROCESS_FIELDS-{"geometry_index"})|{"group_index"}
    need(type(process)is dict and set(process)==expected,"exact masked child process fields")
    index=process["group_index"]
    need((type(index)is int and 0<=index<60 and index!=40)or index is None,"exact original finite case ordinal")
    need(process["name"]==process["path"]==("protocol-controls"if index is None else"case-%04d"%index),
         "exact finite child name and path")
    projected=dict(process);del projected["group_index"];projected["geometry_index"]=index
    restored=dict(projected);del restored["geometry_index"];restored["group_index"]=index
    need(restored==process,"full group process projection is reversible")
    return projected

def replay_group_session(replay,record,row,census,native_sha256):
    session=replay.ReplaySession(record,project_group_process(row,replay),census,native_sha256)
    session.masked_group_row=row
    return session

def reconstruct_group_process(session,run,final,group_index):
    previous=session.check_reconstruction(run,final,group_index)
    need("group_index"not in previous and "geometry_index"in previous,"original decoder process layout")
    result=dict(previous);index=result.pop("geometry_index");result["group_index"]=index
    need(result==session.masked_group_row,"all original group summary fields and final audit reconstructed")
    return result

def main(a):
    need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,
         "isolated no-site no-pyc assertions-enabled interpreter")
    need(a.record.is_dir()and not a.output.exists()and a.output!=a.record and a.record not in a.output.parents,
         "separate new pure output")
    sys.addaudithook(execution_guard)
    L=source_lineage();contract=L.verify_sources(a.expected_contract_sha256);bindings=L.BINDINGS
    need(str(a.output)==bindings["pure_output"]and a.record not in a.source_authority.parents
         and a.output not in a.source_authority.parents,"one exact pure output and external actual SOURCE authority")
    replay=load(HERE/"replay.py","where60_original_complete_record_decoder",contract["local_inputs"]["replay.py"]["sha256"])
    E=replay.E
    A=load(HERE/"authority.py","where60_append_only_original_H",contract["local_inputs"]["authority.py"]["sha256"])
    source_activation=A.pure_source_activation(a.source_authority,a.expected_source_authority_sha256,
                                              a.expected_contract_sha256,bindings,E)
    a.output.mkdir(parents=True,exist_ok=False);started=time.monotonic();stage="source-and-reference"
    try:
        admit=load(PRODUCER/"admit.py","where60_pure_unchanged_producer_admit",PRODUCER_ADMIT)
        profile,ledger,c=admit.admit(PRODUCER_CONTRACT)
        reference,bound=admit.reference_binding(c,ledger)
        gate=admit.module(PRODUCER/"gate.py","where60_pure_unchanged_gate",c["local_inputs"]["gate.py"]["sha256"],ledger)
        native=gate.native;wire,observe=native.framework()
        record_report=E.jsonfile(a.record/"report.json",a.expected_native_report_sha256)
        exact_request=L.verify_actual_identity(a,contract,E)
        authority=A.native(a.authority,a.expected_authority_sha256,record_report,bindings,E)
        catalog=E.jsonfile(a.record/"records.json",record_report["records_sha256"])
        need(set(catalog)=={"schema","files"}and catalog["schema"]=="heptatorch.where1524.fixed60-complete-record-census.v1",
             "whole original pre-report record census")
        census=catalog["files"]
        need(type(census)is dict and len(census)==record_report["record_files"]==1480,"all1480 original captured members")
        for name,row in census.items():E.inside(a.record,name);E.validate_file_record(row)
        boundary=load(HERE/"boundary.py","where60_unchanged_exact_record_boundary",contract["local_inputs"]["boundary.py"]["sha256"])
        names,boundary_binding=boundary.bind(a.record,a.authority,census,E)
        def bound_file(name):
            need(name in census,"root record bound")
            row=census[name];path=E.inside(a.record,name);raw=E.read(path,row["sha256"])
            E.compare_file_record(E.FILES[str(path)],row);return raw
        need(json.loads(bound_file("source-proof.json"))==E.json_roundtrip(profile),"whole fresh SOURCE and build proof")
        need(json.loads(bound_file("reference-binding.json"))==E.json_roundtrip(reference),"whole original dual reference provenance")
        scope=json.loads(bound_file("fixed60-scope.json"));L.verify_reference_bound(bound,scope)
        before=json.loads(bound_file("inputs-before.json"));after=json.loads(bound_file("inputs-after.json"))
        need(before==after and set(before)==set(ledger)and len(before)==3349,"all3349 native inputs and complete fresh domain")
        for path,row in before.items():
            E.validate_file_record(row)
            need({k:row[k]for k in("bytes","sha256","mode")}=={k:ledger[path][k]for k in("bytes","sha256","mode")},
                 "every original source/reference byte and mode remains exact; current metadata is fresh")
        process_table=json.loads(bound_file("native-processes.json"))
        need(set(process_table)=={"schema","processes"}and process_table["schema"]=="heptatorch.where1524.fixed60-native-processes.v1",
             "complete original child table")
        process_rows=process_table["processes"];indices=[i for i in range(60)if i!=40]
        need(type(process_rows)is list and len(process_rows)==60
             and [r["name"]for r in process_rows]==["case-%04d"%i for i in indices]+["protocol-controls"]
             and all(type(r["group_index"])is int and r["group_index"]==i for r,i in zip(process_rows[:-1],indices))
             and process_rows[-1]["group_index"]is None,"exact59 case children and one unchanged protocol child")
        by_name={r["name"]:r for r in process_rows}
        owner_manifest=json.loads(bound_file("owner-manifest.json"))
        need(set(owner_manifest)=={"schema","objects"}
             and owner_manifest["schema"]=="heptatorch.where1524.fixed60-complete-owner-manifest.v1",
             "whole original Owner manifest")
        actual_pin=census["actual.jsonl"]
        need(actual_pin["sha256"]==record_report["actual_sha256"],"entire actual row stream bound by native report")
        actual=E.iter_jsonline_records(a.record/"actual.jsonl",actual_pin["sha256"],actual_pin["bytes"])
        totals=gate.counters();processes=[];owners=[];last_index=-1
        def replay_child(name):
            session=replay_group_session(replay,a.record,by_name[name],census,admit.NATIVE)
            run=native.CapturedRun(wire,observe,admit.D/"heptatorch",a.record/name,session=session,persist=False)
            need(run.session.session is session and run.persist_files is False,"original EventSession wraps only recorded replay")
            return session,run
        def finish_child(session,run,final,index):
            run.finish()
            need(run.session.exit_code==0,"complete recorded child EOF")
            processes.append(reconstruct_group_process(session,run,final,index))
            for item in run.owner_objects.values():owners.append(dict(item,path=session.row["name"]+"/"+item["file"]))
        def compare_row(row):
            try:raw,observed=next(actual)
            except StopIteration:raise AssertionError("actual stream truncated before complete60 denominator")
            replay.compare_actual_row(raw,observed,row)
        for index,(original,projected)in enumerate(zip(bound["original"],bound["projected"])):
            need(index==last_index+1,"all original48 then separate12 rows remain in exact order")
            if projected is None:
                compare_row(admit.cases.original_only_record(bound,index));last_index=index;continue
            name="case-%04d"%index;stage=name;session,run=replay_child(name)
            state=gate.begin_geometry(run,[projected],totals)
            values=gate.execute_batch(state,run,[projected],totals)
            need(len(values)==1,"one complete original case result per matrix child");result=values[0]
            need(result["index"]==index,"no reference case omitted, reordered, relabelled or duplicated")
            result.update(process=name,qualification_scope=projected["qualification_scope"],
              original_record_line_sha256=projected["original_record_line_sha256"],
              original_spec_sha256=admit.digest(original["spec"]),
              reference_corpus=bound["origins"][index]["corpus"],
              reference_case_index=bound["origins"][index]["reference_case_index"],
              numerical_parity_qualified=projected["qualification_scope"]in("SAME_DTYPE_NUMERICAL_COMPARISON","PROMOTION_NUMERICAL_COMPARISON"))
            compare_row(result);last_index=index
            final=gate.finish_geometry(state,run,totals);finish_child(session,run,final,index)
            print(json.dumps(dict(stage="pure_fixed60",original_index=index,executed_cases=totals["cases"],
                numerical_success=totals["success"],matching_broadcast_refusals=totals["rejected"],
                promotion_numerical_successes=totals["dtype_promotion_successes"])),flush=True)
        try:next(actual)
        except StopIteration:pass
        else:raise AssertionError("extra actual record beyond original60")
        E.compare_file_record(E.FILES[str(a.record/"actual.jsonl")],actual_pin)
        need(totals["cases"]==totals["input_triples"]==totals["groups"]==59 and last_index==59
             and totals["success"]==57 and totals["rejected"]==2 and totals["dtype_promotion_refusals"]==0
             and totals["dtype_promotion_successes"]==14,
             "all original48 plus12 observed accounted as57 numerical+2 broadcast+1 reference-only constructor")
        need(totals["by_operation"]=={"where.self":{"success":57,"rejected":2}}
             and totals["by_error_type"]=={"RuntimeError":2}and totals["by_error_category"]=={"broadcast":2},
             "only the two original observed broadcast exceptions count as operator refusals")
        need(totals["by_bindings"]==bound["plan"]["by_bindings"],"every original triple binding is retained")
        need(totals["output_releases"]==57 and totals["input_releases"]==174 and totals["full_owner_refusals"]==2,
             "every numerical output/input public reference released; both original complete-Owner refusals")
        need(totals["mutation_aliases"]==totals["mutation_alias_releases"]==totals["output_mutations"]==57
             and totals["empty_outputs"]==5 and totals["output_elements"]==1004,
             "every supported finite output including empty keeps all observed values/layout/lifetimes")
        need(totals["input_version_aliases"]==totals["input_version_alias_releases"]==totals["input_version_mutations"]==171
             and totals["raw_bool_characterization_cases"]==9,"all original input Version witnesses and opaque raw Bool cases")
        need(totals["successful_batches"]==57 and totals["complete_snapshot_comparisons"]==2469,
             "2241 original-path repeated captures plus228 physical-proxy captures; separate reference1587+420 unchanged")
        need(totals["mutation_proxy_aliases"]==totals["mutation_proxy_alias_releases"]==totals["mutation_proxy_mutations"]==57
             and totals["mutation_proxy_snapshot_comparisons"]==228
             and totals["complete_snapshot_comparisons"]-totals["mutation_proxy_snapshot_comparisons"]==2241
             and totals["mutation_proxy_input_witness_checks"]==114
             and totals["mutation_proxy_lifetime_audits"]==57
             and totals["mutation_proxy_frames"]==171 and totals["mutation_proxy_owner_observations"]==627,
             "each dense physical proxy has exact frames, full Owner captures, refcounts, Version and release")
        need(totals["by_release_order"]==bound["plan"]["release_orders"]
             =={"alias_then_output":29,"output_then_alias":28},"both original supported output/alias release orders and all12 new orders")
        stage="independent-protocol-controls";session,run=replay_child("protocol-controls")
        final=gate.protocol_controls(run,bound,totals);finish_child(session,run,final,None)
        need(totals["protocol_refusals"]==82 and totals["protocol_acceptances"]==1
             and totals["protocol_outputs"]==totals["protocol_output_releases"]==1
             and totals["late_failure_transactions"]==8 and len(processes)==60,
             "59 matrix children plus one protocol child; unchanged83 requests=82 refusals+1 acceptance,8late included")
        need(E.canonical(dict(schema=process_table["schema"],processes=processes))==bound_file("native-processes.json"),
             "entire original child manifest reconstructed, including every final full Owner audit")
        need(E.canonical(dict(schema=owner_manifest["schema"],objects=owners))==bound_file("owner-manifest.json"),
             "every original Owner CAS object and complete manifest reconstructed")
        timing=json.loads(bound_file("timing.json"))
        need(set(timing)=={"seconds"}and type(timing["seconds"])in(int,float)
             and math.isfinite(timing["seconds"])and timing["seconds"]>=0,"original timing kept separate from parity")
        expected_report=dict(schema="heptatorch.where1524.fixed60-native-qualification.v1",
          status="PASS_FIXED57_WHERE_NUMERICAL_2_BROADCAST_1_REFERENCE_ONLY_CONSTRUCTOR_REFERENCE48_PLUS12_PRESERVED",
          source_contract_sha256=PRODUCER_CONTRACT,source_sha256=admit.SOURCE,functions=admit.FUNCTIONS,
          build_sha256=admit.BUILD,native_sha256=admit.NATIVE,source_proof_sha256=census["source-proof.json"]["sha256"],
          reference_binding_sha256=census["reference-binding.json"]["sha256"],
          reference_report_sha256=admit.REF_REPORT,reference_observations_sha256=admit.OBS_SHA,
          conversion_reference_report_sha256=admit.CONVERSION_REF_REPORT,
          conversion_reference_observations_sha256=admit.CONVERSION_OBS_SHA,
          counts=totals,scope_plan=bound["plan"],reference_origins=bound["origins"],
          reference_only_indices=[40],unsupported_promotion_indices=[],promotion_numerical_indices=[46,47]+list(range(48,60)),
          numerical_reference_indices=[i for i,p in enumerate(bound["projected"])if p is not None and p["qualification_scope"]in("SAME_DTYPE_NUMERICAL_COMPARISON","PROMOTION_NUMERICAL_COMPARISON")],
          mutation_proxy_contract=c["mutation_proxy"],native_processes=len(processes),frames=sum(p["frames"]for p in processes),
          owner_observations=sum(p["owner_observations"]for p in processes),owner_objects=len(owners),
          rollback_bytes=sum(p["rollback_bytes"]for p in processes),readonly_bytes=sum(p["readonly_bytes"]for p in processes),
          actual_sha256=actual_pin["sha256"],
          records_sha256=record_report["records_sha256"],record_files=len(census),
          all_bound_inputs_unchanged=True,original_session_timeout_seconds=120,
          native_executed=True,Torch_executed_here=False,HIA_interpreter_used=False,OOM_qualified=False,
          numerical_expectations_from_actual_fixed_reference_only=True,
          all_complete_request_response_and_owner_bytes_retained=True,full_upstream_contract_qualified=False,
          all48_upstream_compatible=False,all60_upstream_compatible=False,
          original48_observations_unchanged=True,additional12_observations_unchanged=True)
        need(record_report==expected_report,"entire original native report reconstructed with no omitted field")
        need(totals==bindings["native"]["counts"]and len(processes)==60 and expected_report["frames"]==1888
             and expected_report["owner_observations"]==5389 and len(owners)==1111,
             "all actual current native counters independently reconstructed")
        seen={Path(path).relative_to(a.record).as_posix()for path in E.FILES if a.record in Path(path).parents}
        need(seen==names and E.file_census(a.record)==names,"every original native member read; exact1482 population")
        final_names,final_boundary=boundary.bind(a.record,a.authority,census,E)
        need(final_names==names and final_boundary==boundary_binding,"whole record boundary remains unchanged")
        for name,row in census.items():E.compare_file_record(E.FILES[str(a.record/name)],row)
        admit.finish_inputs(ledger);L.verify_sources(a.expected_contract_sha256)
        dump(a.output/"source-proof.json",profile);dump(a.output/"reference-binding.json",reference)
        dump(a.output/"native-authority-verification.json",authority)
        dump(a.output/"pure-SOURCE-authority-verification.json",source_activation)
        dump(a.output/"exact-reviewed-native-request.json",exact_request)
        dump(a.output/"bound-H-authority-location.json",boundary_binding)
        dump(a.output/"reconstructed-native-report.json",expected_report)
        dump(a.output/"complete-evidence-files.json",E.FILES)
        dump(a.output/"fresh-input-census.json",ledger)
        dump(a.output/"timing.json",dict(seconds=time.monotonic()-started))
        report=dict(schema="heptatorch.where1524.fixed60-independent-pure.v1",
          status="PASS_COMPLETE60_FIXED_REFERENCE_AND_ALL_ORIGINAL_NATIVE_RECORDS",
          pure_contract_sha256=a.expected_contract_sha256,producer_contract_sha256=PRODUCER_CONTRACT,
          source_sha256=admit.SOURCE,functions=admit.FUNCTIONS,build_sha256=admit.BUILD,native_sha256=admit.NATIVE,
          actual_native_job_id=a.expected_native_job_id,actual_native_report_sha256=a.expected_native_report_sha256,
          actual_authority_sha256=a.expected_authority_sha256,actual_pure_SOURCE=source_activation,
          counts=totals,scope_plan=bound["plan"],reference_origins=bound["origins"],reference_only_indices=[40],
          promotion_numerical_indices=[46,47]+list(range(48,60)),
          reference_observations_sha256=admit.OBS_SHA,conversion_reference_observations_sha256=admit.CONVERSION_OBS_SHA,
          native_processes=len(processes),frames=expected_report["frames"],owner_observations=expected_report["owner_observations"],
          owner_objects=len(owners),rollback_bytes=expected_report["rollback_bytes"],readonly_bytes=expected_report["readonly_bytes"],
          record_files=len(census),declared_native_files=len(names),external_H_authority_binding=boundary_binding,
          all_complete_requests_responses_owners_consumed=True,whole_original_report_reconstructed=True,
          entire_actual_request_equals_reviewed_intent=True,reviewed_native_intent_sha256=bindings["native"]["intent"]["sha256"],
          parent_source_files=20,producer_source_files=267,four_complete_decoders_unchanged=True,
          all_source_and_record_bytes_modes_unchanged=True,native_executed_here=False,
          subprocess_executed_here=False,Torch_executed_here=False,HIA_interpreter_used=False,
          original_failed16d87_preserved=True,all48_upstream_compatible=False,all60_upstream_compatible=False,
          OOM_qualified=False,full_upstream_contract_qualified=False)
        dump(a.output/"report.json",report);print(json.dumps(report,sort_keys=True),flush=True)
    except BaseException:
        dump(a.output/"failure.json",dict(status="FAIL_FIXED60_PURE_REPLAY",stage=stage,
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
    p.add_argument("--source-authority",type=lambda x:Path(x).absolute(),required=True)
    p.add_argument("--expected-source-authority-sha256",required=True)
    p.add_argument("--output",type=lambda x:Path(x).absolute(),required=True)
    main(p.parse_args())
