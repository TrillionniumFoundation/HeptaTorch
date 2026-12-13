#!/usr/bin/env python3
"""Inactive full38472 three-input driver; no execution until exact SOURCE/cold admission is bound."""
import argparse,hashlib,importlib.util,json,stat,sys,time,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
def load_admit():
    p=HERE/"admit.py";raw=p.read_bytes()
    if hashlib.sha256(raw).hexdigest()!="bc3a933417ce38b20a7c5ed14686a301276682f181f78f674898c042dcea6538":raise AssertionError("whole source/build/reference admission")
    spec=importlib.util.spec_from_file_location("masked161_admission",p);m=importlib.util.module_from_spec(spec)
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
        reference,recipes,expected=admit.reference_binding(c,ledger)
        gate=admit.module(HERE/"gate.py","masked161_frozen_gate",c["local_inputs"]["gate.py"]["sha256"],ledger)
        native=gate.native;wire,observe=native.framework();totals=gate.counters()
        dump(a.output/"source-proof.json",profile);dump(a.output/"reference-binding.json",reference)
        dump(a.output/"inputs-before.json",ledger)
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
            for group in admit.reference_groups(expected):
                group_index=group[0]["spec"]["index"]//24
                need(group_index==len(processes)and len(group)==24,"all1603 complete independent24-case groups")
                name="inputs-%04d"%group_index;stage=name
                active=native.CapturedRun(wire,observe,admit.D/"heptatorch",a.output/name)
                state=gate.begin_geometry(active,group,totals)
                for batch in gate.batches(group):
                    stage=name+"/case-%06d"%batch[0]["spec"]["index"]
                    result=gate.execute_batch(state,active,batch,totals)
                    for row in result:
                        need(row["index"]==last_index+1,"no case omitted, reordered or duplicated")
                        row["process"]=name
                        stream.write(json.dumps(row,sort_keys=True,allow_nan=False)+"\n");last_index+=1
                final=gate.finish_geometry(state,active,totals)
                finish_run(active,name,group_index,final);active=None;stream.flush()
                if group_index%16==0 or group_index==1602:
                    print(json.dumps(dict(stage="native161",groups=group_index+1,cases=totals["cases"],
                        success=totals["success"],rejected=totals["rejected"])),flush=True)
        need(totals["cases"]==totals["input_triples"]==38472 and totals["groups"]==1603 and last_index==38471
             and totals["success"]==30464 and totals["rejected"]==8008,"all actual fixed three-input reference cases")
        need(totals["by_operation"]==reference["counts"]["by_operation"],"all original operation success/refusal counts")
        need(totals["by_error_type"]=={"RuntimeError":8008}
             and totals["by_error_category"]=={"broadcast":4980,"source_short":2664,"source_dtype":240,"mask_dtype":120,"canonical_stride_overflow":4},
             "all fixed original messages retain their separate measured exception categories and ABI mapping")
        need(totals["by_bindings"]==c["reference_bindings"],"every original three-input object/storage binding")
        need(totals["output_releases"]==30464 and totals["input_releases"]==112022
             and totals["full_owner_refusals"]==8008,"complete public lifetimes and every original refusal")
        need(totals["mutation_aliases"]==totals["mutation_alias_releases"]==totals["output_mutations"]==30464
             and totals["empty_outputs"]==c["reference_empty_output_cases"]==4376,
             "every successful output, including every empty result, mutated and independently released")
        need(totals["input_version_aliases"]==totals["input_version_alias_releases"]==totals["input_version_mutations"]==91392
             and totals["raw_bool_characterization_cases"]==3136,
             "all three original empty-input Version witnesses and every raw-Bool layout/tail observation")
        need(totals["successful_batches"]==1507 and totals["complete_snapshot_comparisons"]==1382024,
             "all original1260168 captures plus121856 proxy captures; reference1114288 is unchanged")
        need(totals["mutation_proxy_aliases"]==totals["mutation_proxy_alias_releases"]==totals["mutation_proxy_mutations"]==30464
             and totals["mutation_proxy_snapshot_comparisons"]==121856
             and totals["complete_snapshot_comparisons"]-totals["mutation_proxy_snapshot_comparisons"]==1260168
             and totals["mutation_proxy_input_witness_checks"]==60928
             and totals["mutation_proxy_lifetime_audits"]==1507
             and totals["mutation_proxy_frames"]==4521 and totals["mutation_proxy_owner_observations"]==16577,
             "every temporary proxy has exact additional full frames, Owner observations, shared Version and complete release")
        need(totals["by_release_order"]==c["reference_release_order"]
             and sum(totals["by_release_order"].values())==30464,"complete original interleaved output/alias release orders")
        stage="independent-protocol-controls";name="protocol-controls"
        active=native.CapturedRun(wire,observe,admit.D/"heptatorch",a.output/name)
        final=gate.protocol_controls(active,recipes,totals)
        finish_run(active,name,None,final);active=None
        need(totals["protocol_refusals"]==85 and totals["late_failure_transactions"]==8
             and len(processes)==1604,"complete fixed protocol population; eight late failures are included in85")
        admit.finish_inputs(ledger);dump(a.output/"inputs-after.json",ledger)
        dump(a.output/"native-processes.json",dict(schema="heptatorch.masked-scatter1475.native-processes.v1",processes=processes))
        dump(a.output/"owner-manifest.json",dict(schema="heptatorch.masked-scatter1475.complete-owner-manifest.v1",objects=owners))
        dump(a.output/"timing.json",dict(seconds=time.monotonic()-started))
        census={p.relative_to(a.output).as_posix():admit.file_digest(p)for p in sorted(a.output.rglob("*"))if p.is_file()}
        dump(a.output/"records.json",dict(schema="heptatorch.masked-scatter1475.complete-record-census.v1",files=census))
        report=dict(schema="heptatorch.masked-scatter1475.native-qualification.v2",
          status="PASS_ALL38472_FIXED_MASKED_SCATTER_AND_SEPARATE_PROTOCOL_OWNER_CONTROLS",
          source_contract_sha256=a.expected_contract_sha256,source_sha256=admit.SOURCE,functions=admit.FUNCTIONS,
          build_sha256=admit.BUILD,native_sha256=admit.NATIVE,source_proof_sha256=admit.file_digest(a.output/"source-proof.json")["sha256"],
          reference_binding_sha256=admit.file_digest(a.output/"reference-binding.json")["sha256"],
          reference_report_sha256=admit.REF_REPORT,reference_observations_sha256=admit.OBS_SHA,
          counts=totals,mutation_proxy_contract=c["mutation_proxy"],native_processes=len(processes),frames=sum(p["frames"]for p in processes),
          owner_observations=sum(p["owner_observations"]for p in processes),owner_objects=len(owners),
          rollback_bytes=sum(p["rollback_bytes"]for p in processes),readonly_bytes=sum(p["readonly_bytes"]for p in processes),
          actual_sha256=admit.file_digest(a.output/"actual.jsonl")["sha256"],
          records_sha256=admit.file_digest(a.output/"records.json")["sha256"],record_files=len(census),
          all_bound_inputs_unchanged=True,original_session_timeout_seconds=120,
          native_executed=True,Torch_executed_here=False,HIA_interpreter_used=False,OOM_qualified=False,
          numerical_expectations_from_actual_fixed_reference_only=True,
          all_complete_request_response_and_owner_bytes_retained=True,full_upstream_contract_qualified=False)
        dump(a.output/"report.json",report);print(json.dumps(report,sort_keys=True),flush=True)
    except BaseException:
        exit_code=active.failure()if active is not None else None
        dump(a.output/"failure.json",dict(status="FAIL_MASKED_SCATTER_NATIVE_QUALIFICATION",stage=stage,counts=totals,
             child_exit_code=exit_code,traceback=traceback.format_exc(),original_reference_unchanged=True))
        raise
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--expected-contract-sha256",required=True)
    p.add_argument("--expected-native-sha256",required=True)
    p.add_argument("--output",type=lambda x:Path(x).resolve(),required=True);main(p.parse_args())
