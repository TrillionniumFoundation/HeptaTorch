#!/usr/bin/env python3
"""Inactive own1524 fixed60 adapter: original48 plus separate12 actual conversion/layout observations."""
import argparse,hashlib,importlib.util,json,stat,sys,time,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
ADMISSION_BOUND=True
EXPECTED_ADMIT_SHA='7ff771cda9ab2e0f66ba1d20c4df1a625e524f1f59863780308b048ecc347a39'
def load_admit():
    if not ADMISSION_BOUND or EXPECTED_ADMIT_SHA is None:
        raise AssertionError("own1524 SOURCE/cold and exact dual-reference admission are not frozen; inactive draft")
    p=HERE/"admit.py";raw=p.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=EXPECTED_ADMIT_SHA:raise AssertionError("whole source/build/reference admission")
    spec=importlib.util.spec_from_file_location("where60_admission",p);m=importlib.util.module_from_spec(spec)
    sys.modules[spec.name]=m;exec(compile(raw,str(p),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def dump(path,value):
    with Path(path).open("x")as stream:json.dump(value,stream,indent=2,sort_keys=True,allow_nan=False);stream.write("\n")
def main(a):
    admit=load_admit();need=admit.need
    need(not sys.flags.optimize and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "original isolated unoptimized pure Python observer")
    need(a.expected_native_sha256==admit.NATIVE,"mandatory exact new native image")
    a.output.mkdir(parents=True,exist_ok=False);active=None;stage="admission";totals=None
    started=time.monotonic()
    try:
        profile,ledger,c=admit.admit(a.expected_contract_sha256)
        reference,bound=admit.reference_binding(c,ledger)
        gate=admit.module(HERE/"gate.py","where60_frozen_gate",c["local_inputs"]["gate.py"]["sha256"],ledger)
        native=gate.native;wire,observe=native.framework();totals=gate.counters()
        dump(a.output/"source-proof.json",profile);dump(a.output/"reference-binding.json",reference)
        dump(a.output/"inputs-before.json",ledger)
        dump(a.output/"fixed60-scope.json",dict(entries=bound["entries"],plan=bound["plan"],origins=bound["origins"]))
        processes=[];owners=[];last_index=-1
        def finish_run(run,name,group_index,final):
            run.finish()
            need(run.session.exit_code==0,"actual child clean exit")
            paths=("observations.json","events.json","owner-objects.json","transport/requests.frames.bin",
                   "transport/responses.frames.bin","transport/transport.json")
            files={p:admit.file_digest(run.path/p)for p in paths}
            row=dict(name=name,path=name,group_index=group_index,frames=run.session.frames,
              owner_observations=len(run.owners),owner_objects=len(run.owner_objects),exit_code=run.session.exit_code,
              native_sha256=run.session.binary_sha256,rollback_bytes=run.rollback_bytes,
              readonly_bytes=run.readonly_bytes,files=files,final=final)
            processes.append(row)
            for item in run.owner_objects.values():owners.append(dict(item,path=name+"/"+item["file"]))
            return row
        with(a.output/"actual.jsonl").open("x")as stream:
            for index,(original,projected)in enumerate(zip(bound["original"],bound["projected"])):
                need(index==last_index+1,"all original48 then separate12 rows, including original constructor40, stay ordered")
                if projected is None:
                    row=admit.cases.original_only_record(bound,index)
                    stream.write(json.dumps(row,sort_keys=True,allow_nan=False)+"\n")
                    last_index=index;stream.flush();continue
                name="case-%04d"%index;stage=name
                active=native.CapturedRun(wire,observe,admit.D/"heptatorch",a.output/name)
                state=gate.begin_geometry(active,[projected],totals)
                stage=name+"/operation"
                values=gate.execute_batch(state,active,[projected],totals)
                need(len(values)==1,"exactly one original case result per matrix child");result=values[0]
                need(result["index"]==index,"no case omitted, reordered, relabelled or duplicated")
                result.update(process=name,qualification_scope=projected["qualification_scope"],
                  original_record_line_sha256=projected["original_record_line_sha256"],
                  original_spec_sha256=admit.digest(original["spec"]),
                  reference_corpus=bound["origins"][index]["corpus"],
                  reference_case_index=bound["origins"][index]["reference_case_index"],
                  numerical_parity_qualified=projected["qualification_scope"]in("SAME_DTYPE_NUMERICAL_COMPARISON","PROMOTION_NUMERICAL_COMPARISON"))
                stream.write(json.dumps(result,sort_keys=True,allow_nan=False)+"\n");last_index=index
                final=gate.finish_geometry(state,active,totals)
                finish_run(active,name,index,final);active=None;stream.flush()
                print(json.dumps(dict(stage="finite_where162",original_index=index,executed_cases=totals["cases"],
                    numerical_success=totals["success"],matching_broadcast_refusals=totals["rejected"],
                    promotion_numerical_successes=totals["dtype_promotion_successes"],
                    unsupported_promotion_refusals=totals["dtype_promotion_refusals"])),flush=True)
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
        stage="independent-protocol-controls";name="protocol-controls"
        active=native.CapturedRun(wire,observe,admit.D/"heptatorch",a.output/name)
        final=gate.protocol_controls(active,bound,totals)
        finish_run(active,name,None,final);active=None
        need(totals["protocol_refusals"]==82 and totals["protocol_acceptances"]==1
             and totals["protocol_outputs"]==totals["protocol_output_releases"]==1
             and totals["late_failure_transactions"]==8 and len(processes)==60,
             "59 matrix children plus one protocol child; unchanged83 requests=82 refusals+1 acceptance,8late included")
        admit.finish_inputs(ledger);dump(a.output/"inputs-after.json",ledger)
        dump(a.output/"native-processes.json",dict(schema="heptatorch.where1524.fixed60-native-processes.v1",processes=processes))
        dump(a.output/"owner-manifest.json",dict(schema="heptatorch.where1524.fixed60-complete-owner-manifest.v1",objects=owners))
        dump(a.output/"timing.json",dict(seconds=time.monotonic()-started))
        census={p.relative_to(a.output).as_posix():admit.file_digest(p)for p in sorted(a.output.rglob("*"))if p.is_file()}
        dump(a.output/"records.json",dict(schema="heptatorch.where1524.fixed60-complete-record-census.v1",files=census))
        report=dict(schema="heptatorch.where1524.fixed60-native-qualification.v1",
          status="PASS_FIXED57_WHERE_NUMERICAL_2_BROADCAST_1_REFERENCE_ONLY_CONSTRUCTOR_REFERENCE48_PLUS12_PRESERVED",
          source_contract_sha256=a.expected_contract_sha256,source_sha256=admit.SOURCE,functions=admit.FUNCTIONS,
          build_sha256=admit.BUILD,native_sha256=admit.NATIVE,source_proof_sha256=admit.file_digest(a.output/"source-proof.json")["sha256"],
          reference_binding_sha256=admit.file_digest(a.output/"reference-binding.json")["sha256"],
          reference_report_sha256=admit.REF_REPORT,reference_observations_sha256=admit.OBS_SHA,
          conversion_reference_report_sha256=admit.CONVERSION_REF_REPORT,
          conversion_reference_observations_sha256=admit.CONVERSION_OBS_SHA,
          counts=totals,scope_plan=bound["plan"],reference_origins=bound["origins"],
          reference_only_indices=[40],unsupported_promotion_indices=[],promotion_numerical_indices=[46,47]+list(range(48,60)),
          numerical_reference_indices=[i for i,p in enumerate(bound["projected"])if p is not None and p["qualification_scope"]in("SAME_DTYPE_NUMERICAL_COMPARISON","PROMOTION_NUMERICAL_COMPARISON")],
          mutation_proxy_contract=c["mutation_proxy"],native_processes=len(processes),frames=sum(p["frames"]for p in processes),
          owner_observations=sum(p["owner_observations"]for p in processes),owner_objects=len(owners),
          rollback_bytes=sum(p["rollback_bytes"]for p in processes),readonly_bytes=sum(p["readonly_bytes"]for p in processes),
          actual_sha256=admit.file_digest(a.output/"actual.jsonl")["sha256"],
          records_sha256=admit.file_digest(a.output/"records.json")["sha256"],record_files=len(census),
          all_bound_inputs_unchanged=True,original_session_timeout_seconds=120,
          native_executed=True,Torch_executed_here=False,HIA_interpreter_used=False,OOM_qualified=False,
          numerical_expectations_from_actual_fixed_reference_only=True,
          all_complete_request_response_and_owner_bytes_retained=True,full_upstream_contract_qualified=False,
          all48_upstream_compatible=False,all60_upstream_compatible=False,
          original48_observations_unchanged=True,additional12_observations_unchanged=True)
        dump(a.output/"report.json",report);print(json.dumps(report,sort_keys=True),flush=True)
    except BaseException:
        exit_code=active.failure()if active is not None else None
        dump(a.output/"failure.json",dict(status="FAIL_WHERE_FIXED60_NATIVE_QUALIFICATION",stage=stage,counts=totals,
             child_exit_code=exit_code,traceback=traceback.format_exc(),original_reference_unchanged=True))
        raise
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--expected-contract-sha256",required=True)
    p.add_argument("--expected-native-sha256",required=True)
    p.add_argument("--output",type=lambda x:Path(x).resolve(),required=True);main(p.parse_args())
