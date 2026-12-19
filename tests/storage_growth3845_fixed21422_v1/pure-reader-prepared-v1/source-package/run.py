#!/usr/bin/env python3
"""Replay all original21422 public outputs against the complete actual fixed Torch stream."""
import argparse,hashlib,itertools,json,os,sys,time,traceback
from pathlib import Path
import importlib.util
spec=importlib.util.spec_from_file_location("pure_support",Path(__file__).resolve().parent/"pure_support.py")
P=importlib.util.module_from_spec(spec);sys.modules[spec.name]=P;spec.loader.exec_module(P)
def main(a):
    P.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,"unchanged isolated pure observer")
    os.umask(0o022);out=Path(a.output);out.mkdir(parents=True,exist_ok=False)
    started=time.monotonic();ledger=P.Ledger();stage="source";counts=None
    try:
        S,source=P.source_check(ledger,a.source_index_sha256)
        binding=S.bind(a);P.save(out/"native-admission-binding.json",binding)
        N,A,wire,observe,G=S.framework()
        recipes=S.load(P.HERE/"basis3845/basis1437/cases.py","fixed21422_original_recipes")
        fixed=recipes.rows()
        P.need(len(fixed)==21422 and recipes.digest(fixed)=="478214f1c42265269c755f244bfdd05690ce846808f9a666951a38f376ae3244","complete original unmodified input order")
        R=P.load(P.HERE/"reference_binding.py","new_actual21422_reference_binding")
        reference=R.bind(a,ledger,recipes,fixed);P.save(out/"reference-binding.json",reference)
        native=Path(a.native_root).resolve(strict=True)
        report_raw=ledger.read(native/"report.json",dict(bytes=2770,sha256="8794d076adca034ccbfe4222dcb04deb7575fada7164170a7ea8ddd4adaf3b1b"))
        original=json.loads(report_raw)
        P.need(original["status"]=="PASS_ALL21422_ORIGINAL_INPUTS_WITH_INDEPENDENT_INTEGER_ORACLE"
          and original["native"]==S.NATIVE and original["source"]==S.SOURCE
          and original["complete_admission"]==binding["admission"],"entire actual native report matches full physical current admission")
        old_binding=json.loads(ledger.read(native/"binding.json"))
        P.need(old_binding==binding,"whole actual native source and physical binding remains unchanged")
        ledger.read(native/"oracle-source-check.json")
        old_processes=json.loads(ledger.read(native/"processes.json"));old_owners=json.loads(ledger.read(native/"owners.json"))
        ledger.inspect(native/"actual.jsonl")
        M=P.load(P.HERE/"saved_session.py","fixed21422_saved_session")
        scope=dict(REF=Path(a.reference_root),OBS_BYTES=124717557,
          OBS_SHA="6d0732291b4cd7baebbeafe78196bbcefc1d4c039251f396a9f039b4a4617087",
          hashlib=hashlib,json=json,need=P.need)
        source["whole_reference_iterator_functions"]=P.whole_definitions(
          ledger.read(P.HERE/"basis3845/basis1437/admit.py").decode(),["metadata","reference_groups"],scope,
          str(P.HERE/"basis3845/basis1437/admit.py"))
        counts=G.counters();processes=[];owners=[];last=-1;message_edits=0;rows_verified=0
        with(native/"actual.jsonl").open("rb")as recorded,(out/"actual-fixed.jsonl").open("x")as actual_stream,(out/"reference-origin-inverses.jsonl").open("x")as inverse_stream:
            for group in scope["reference_groups"](fixed):
                index=group[0]["spec"]["geometry"]["index"];name="geometry-%04d"%index;stage=name
                P.need(index==len(processes),"all1666 complete geometry captures in order")
                saved=M.SavedSession(native/name,S.NATIVE["sha256"],ledger.read)
                run=N.CapturedRun(wire,observe,Path(a.binary),native/name,session=saved,persist=False)
                state=G.begin_geometry(run,group[0],counts)
                for batch in G.batches(group):
                    result=G.execute_batch(state,run,batch,counts)
                    P.need(len(result)==len(batch),"complete batch result population")
                    for row,fixed_row in zip(result,batch):
                        P.need(row["index"]==last+1,"no original case skipped")
                        row["process"]=name;old_raw=recorded.readline();P.need(old_raw.endswith(b"\n"),"whole original native result line")
                        old=json.loads(old_raw);proof=P.verify_recorded_result(row,old,fixed_row)
                        P.need(P.pin(old_raw)==proof["recorded"],"original full row serialization unchanged")
                        message_edits+=len(proof["exception_message_origin_edit"]);rows_verified+=1;last=row["index"]
                        actual_stream.write(json.dumps(row,sort_keys=True,allow_nan=False)+"\n")
                        inverse_stream.write(json.dumps(proof,sort_keys=True,allow_nan=False)+"\n")
                final=G.finish_geometry(state,run,counts);run.finish();replay=saved.verify_captured_run(run)
                process=S.process_record(run,name);process["final"]=final
                P.need(process==old_processes[index],"whole original native process/final Owner report")
                processes.append(process)
                for item in run.owner_objects.values():owners.append(dict(item,path=name+"/"+item["file"]))
                P.save(out/"replay"/(name+".json"),replay)
                if index%32==0 or index==1665:
                    print(json.dumps(dict(stage="pure-fixed21422",geometries=index+1,cases=counts["cases"]),sort_keys=True),flush=True)
            P.need(recorded.read()==b"","complete original actual stream has no trailing records")
        P.need(counts==original["counts"]and last==21421 and rows_verified==21422 and message_edits==6664,
          "every original count and explicit prior reference-message origin edit")
        P.need(counts["by_operation"]==reference["counts"]["by_operation"]and counts["by_error_type"]=={"IndexError":6664},
          "complete fixed Torch success/error populations")
        P.need(processes==old_processes and owners==old_owners and len(processes)==1666 and len(owners)==8330,
          "entire original process and Owner manifests")
        P.need(sum(r["frames"]for r in processes)==13328 and sum(r["owner_observations"]for r in processes)==51646,
          "all original public frames and Owner observations")
        expected_files={"report.json","binding.json","oracle-source-check.json","processes.json","owners.json","actual.jsonl"}
        expected_files|={str(Path(p).relative_to(native))for p in ledger.rows if Path(p).is_relative_to(native)and Path(p).parts[len(native.parts)].startswith("geometry-")}
        P.need({p.relative_to(native).as_posix()for p in native.rglob("*")if p.is_file()}==expected_files,"complete native raw population")
        stage="original-protocol-controls"
        protocol_root=Path(a.protocol_root).resolve(strict=True)
        protocol_raw=ledger.read(protocol_root/"report.json",dict(bytes=72086,sha256="e1f51a16420b5c12f210f32dc0ea669783bc7522e45781afcd719789aa3d4964"))
        old_protocol=json.loads(protocol_raw)
        P.need(old_protocol["native"]==S.NATIVE and old_protocol["source"]==S.SOURCE
          and old_protocol["complete_admission"]==binding["admission"],"same actual current protocol report")
        P.need(json.loads(ledger.read(protocol_root/"binding.json"))==binding,"whole protocol actual physical binding")
        module=P.load(P.HERE/"basis3845/run_protocol.py","whole_original_protocol_domain_adapter")
        saved=M.SavedSession(protocol_root/"protocol",S.NATIVE["sha256"],ledger.read)
        run=module.run_class(N)(wire,observe,Path(a.binary),protocol_root/"protocol",session=saved,persist=False)
        protocol_counts=G.counters()
        final=G.protocol_controls(run,recipes.geometries(),protocol_counts);run.finish();replay=saved.verify_captured_run(run)
        P.need(protocol_counts["protocol_refusals"]==140 and protocol_counts["late_failure_transactions"]==8
          and run.legacy_controls==old_protocol["controls"]and final==old_protocol["complete_cleanup"]
          and S.process_record(run,"protocol")==old_protocol["process"],"all whole original protocol and cleanup records")
        P.need(len(run.domain_changes)==31 and run.extra_frames==42 and len(run.legacy_controls)==140
          and old_protocol["retained_original_refusals"]==109
          and old_protocol["original_140_unchanged_expectations_passed"]is False,"preserve exact explicit new float-domain scope")
        P.save(out/"protocol-replay.json",dict(counts=protocol_counts,complete_replay=replay,controls=run.legacy_controls,
          complete_cleanup=final,changed_domains=run.domain_changes,extra_public_frames=run.extra_frames))
        P.need({p.relative_to(protocol_root).as_posix()for p in protocol_root.rglob("*")if p.is_file()}
          =={str(Path(p).relative_to(protocol_root))for p in ledger.rows if Path(p).is_relative_to(protocol_root)},
          "whole protocol raw population")
        stage="all-inputs-final"
        ledger.recheck();S.recheck(binding["inputs"])
        P.need(P.AUDIT==dict(process_attempts=0,Torch_import_attempts=0),"pure process/Torch audit")
        P.save(out/"inputs.json",ledger.rows)
        P.save(out/"source-proof.json",source)
        output_files={}
        for p in sorted(out.rglob("*")):
            if p.is_file():output_files[p.relative_to(out).as_posix()]=P.pin(p.read_bytes())
        result=dict(schema="heptatorch.storagegrowth3845.fixed21422.complete-pure.v1",
          status="PASS_COMPLETE21422_FIXED_TORCH_AND_EXPLICIT_PROTOCOL_SAVED_NATIVE_REPLAY",
          native=S.NATIVE,source=S.SOURCE,complete_admission=binding["admission"],reference=reference,
          source_proof=P.pin((out/"source-proof.json").read_bytes()),counts=counts,
          numerical_processes=1666,numerical_frames=13328,protocol_frames=replay["frames"],
          owner_objects=len(owners),owner_observations=51646,original_input_count=21422,
          complete_snapshot_fields=17,complete_snapshot_comparisons=24754,
          complete_actual_native_result_rows=rows_verified,exact_exception_origin_edits=message_edits,
          original_protocol_cases=140,unchanged_protocol_refusals=109,explicit_float_domain_changes=31,
          retained_late_refusals=7,old_late_input_cases=8,original_140_unchanged_expectations_passed=False,
          all_actual_raw_bytes_and_physical_identities_rechecked=True,
          all_original_native_mathematical_and_physical_result_fields_equal=True,
          numerical_expectations_from_actual_fixed_Torch_only=True,
          original_reference_and_native_reports_unchanged=True,original_session_timeout_seconds=120,
          original_full_matrix_budget_seconds=7200,native_executed_here=False,Torch_executed_here=False,
          audit=P.AUDIT,files=output_files,whole_PyTorch_rewrite_complete=False,
          elapsed_seconds=time.monotonic()-started)
        P.save(out/"report.json",result)
        print(json.dumps({k:v for k,v in result.items()if k not in("reference","files")},sort_keys=True),flush=True)
    except BaseException:
        P.save(out/"failure.json",dict(status="FAIL_COMPLETE_FIXED21422_PURE_REPLAY",stage=stage,counts=counts,
          audit=P.AUDIT,traceback=traceback.format_exc(),native_reexecuted=False,Torch_executed=False))
        raise
if __name__=="__main__":
    p=argparse.ArgumentParser()
    for name in("source-index-sha256","native-root","protocol-root","binary","admission","admission-sha256",
                "official-anchor","reference-root","reference-transfer","reference-transfer-sha256","output"):
        p.add_argument("--"+name,required=True)
    main(p.parse_args())
