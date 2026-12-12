#!/usr/bin/env python3
"""Execute the exact original96 plus independent3 on own1433; original117/8 controls."""
import argparse,hashlib,importlib.util,json,stat,sys,time,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
def load_admit():
    p=HERE/"admit.py";raw=p.read_bytes()
    if hashlib.sha256(raw).hexdigest()!="92ed978e3dc036910ee181ec41183153cd5c749161c5bd088014c102b5195704":raise AssertionError("whole source/build/reference admission")
    spec=importlib.util.spec_from_file_location("dims152_admission",p);m=importlib.util.module_from_spec(spec)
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
        gate=admit.module(admit.OLD/"gate.py","dims152_frozen_gate",c["original_gate_sha256"],ledger)
        native=gate.native;wire,observe=native.framework();totals=gate.counters()
        dump(a.output/"source-proof.json",profile);dump(a.output/"reference-binding.json",reference)
        dump(a.output/"selection.json",expected)
        dump(a.output/"inputs-before.json",ledger)
        processes=[];owners=[];last_index=-1
        def finish_run(run,name,geometry_index,final):
            run.finish()
            need(run.session.exit_code==0,"actual child clean exit")
            paths=("observations.json","events.json","owner-objects.json","transport/requests.frames.bin",
                   "transport/responses.frames.bin","transport/transport.json")
            files={p:admit.file_digest(run.path/p)for p in paths}
            row=dict(name=name,path=name,geometry_index=geometry_index,frames=run.session.frames,
              owner_observations=len(run.owners),owner_objects=len(run.owner_objects),exit_code=run.session.exit_code,
              native_sha256=run.session.binary_sha256,rollback_bytes=run.rollback_bytes,
              readonly_bytes=run.readonly_bytes,files=files,final=final)
            processes.append(row)
            for item in run.owner_objects.values():owners.append(dict(item,path=name+"/"+item["file"]))
            return row
        with(a.output/"actual.jsonl").open("x")as stream:
            for ordinal,item in enumerate(expected):
                fixed=item["row"];geometry_index=fixed["spec"]["geometry"]["index"]
                need(item["selection_index"]==ordinal==len(processes),"every explicit selection exactly once")
                name="selected-%03d-original-%06d"%(ordinal,fixed["spec"]["index"]);stage=name
                active=native.CapturedRun(wire,observe,admit.D/"heptatorch",a.output/name)
                state=gate.begin_geometry(active,fixed,totals)
                result=gate.execute_batch(state,active,[fixed],totals)
                need(len(result)==1 and result[0]["index"]==fixed["spec"]["index"],"original spec index is never renumbered")
                row=result[0];row.update(process=name,selection_index=ordinal,
                  reference_namespace=item["reference_namespace"],selection_mode=item["mode"])
                stream.write(json.dumps(row,sort_keys=True,allow_nan=False)+"\n");last_index=ordinal
                final=gate.finish_geometry(state,active,totals)
                finish_run(active,name,geometry_index,final);active=None;stream.flush()
                if ordinal%16==0 or ordinal==98:
                    print(json.dumps(dict(stage="native1433-finite99",completed=ordinal+1,cases=totals["cases"],
                        success=totals["success"],rejected=totals["rejected"])),flush=True)
        need(totals["cases"]==totals["geometries"]==totals["success"]==99 and last_index==98
             and totals["rejected"]==0,"all96+3 actual fixed numerical references")
        need(totals["by_operation"]==reference["selected_counts"],"all selected original operation counts")
        need(totals["output_releases"]==totals["input_releases"]==totals["successful_batches"]==99
             and totals["full_owner_refusals"]==0,"complete finite public lifetimes")
        stage="independent-protocol-controls";name="protocol-controls"
        active=native.CapturedRun(wire,observe,admit.D/"heptatorch",a.output/name)
        final=gate.protocol_controls(active,recipes.geometries(),totals)
        finish_run(active,name,None,final);active=None
        need(totals["protocol_refusals"]==117 and totals["late_failure_transactions"]==8,"complete fixed protocol control population")
        admit.finish_inputs(ledger);dump(a.output/"inputs-after.json",ledger)
        dump(a.output/"native-processes.json",dict(schema="heptatorch.singleton1433.finite99.native-processes.v1",processes=processes))
        dump(a.output/"owner-manifest.json",dict(schema="heptatorch.singleton1433.finite99.complete-owner-manifest.v1",objects=owners))
        dump(a.output/"timing.json",dict(seconds=time.monotonic()-started))
        census={p.relative_to(a.output).as_posix():admit.file_digest(p)for p in sorted(a.output.rglob("*"))if p.is_file()}
        dump(a.output/"records.json",dict(schema="heptatorch.singleton1433.finite99.complete-record-census.v1",files=census))
        report=dict(schema="heptatorch.singleton1433.finite99.native-qualification.v1",
          status="PASS_ORIGINAL96_PLUS_FIXED3_AND_ORIGINAL117_PROTOCOL_8_LATE_TRANSACTIONS",
          source_contract_sha256=a.expected_contract_sha256,source_sha256=admit.SOURCE,functions=1433,
          build_sha256=admit.BUILD,native_sha256=admit.NATIVE,source_proof_sha256=admit.file_digest(a.output/"source-proof.json")["sha256"],
          reference_binding_sha256=admit.file_digest(a.output/"reference-binding.json")["sha256"],
          reference_report_sha256=admit.REF_REPORT,reference_observations_sha256=admit.OBS_SHA,
          selected_reference_sha256=admit.file_digest(a.output/"selection.json")["sha256"],
          supplemental_reference_sha256=reference["supplemental_reference"]["observations_sha256"],
          original_reference_cases=135318,selected_original_cases=96,selected_supplemental_cases=3,
          counts=totals,native_processes=len(processes),frames=sum(p["frames"]for p in processes),
          owner_observations=sum(p["owner_observations"]for p in processes),owner_objects=len(owners),
          rollback_bytes=sum(p["rollback_bytes"]for p in processes),readonly_bytes=sum(p["readonly_bytes"]for p in processes),
          actual_sha256=admit.file_digest(a.output/"actual.jsonl")["sha256"],
          records_sha256=admit.file_digest(a.output/"records.json")["sha256"],record_files=len(census),
          all_bound_inputs_unchanged=True,original_session_timeout_seconds=120,
          native_executed=True,Torch_executed_here=False,HIA_interpreter_used=False,OOM_qualified=False,
          numerical_expectations_from_actual_fixed_reference_only=True,
          all_complete_request_response_and_owner_bytes_retained=True,full_upstream_contract_qualified=False,
          full135318_native_qualified=False,other_candidate_qualification_transferred=False)
        dump(a.output/"report.json",report);print(json.dumps(report,sort_keys=True),flush=True)
    except BaseException:
        exit_code=active.failure()if active is not None else None
        dump(a.output/"failure.json",dict(status="FAIL_I64_DIMENSIONS_NATIVE_QUALIFICATION",stage=stage,counts=totals,
             child_exit_code=exit_code,traceback=traceback.format_exc(),original_reference_unchanged=True))
        raise
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--expected-contract-sha256",required=True)
    p.add_argument("--expected-native-sha256",required=True)
    p.add_argument("--output",type=lambda x:Path(x).resolve(),required=True);main(p.parse_args())
