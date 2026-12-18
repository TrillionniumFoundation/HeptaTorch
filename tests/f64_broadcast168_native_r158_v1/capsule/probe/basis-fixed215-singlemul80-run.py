#!/usr/bin/env python3
"""Hold the original fixed reference lock across full custody and all80 new F64 multiplication probes."""
import argparse
import fcntl
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import traceback
HERE=Path(__file__).resolve().parent
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def load(p,name):
    s=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"actual isolated reference supervisor")
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("--environment",type=Path,required=True);p.add_argument("--environment-sha256",required=True)
    p.add_argument("--source-manifest-sha256",required=True);p.add_argument("--output",type=Path,required=True)
    a=p.parse_args();out=a.output.absolute();out.mkdir(parents=True,exist_ok=False)
    result=dict(schema="heptatorch.f64-singlemul80-r157.actual-fixed-custody-suite.v1",status="FAIL",
       error=None,native_executed=False,native_qualified=False,full_pytorch_rewrite_complete=False)
    try:
        environment_raw=a.environment.read_bytes()
        need(pin(environment_raw)["sha256"]==a.environment_sha256,"entire fixed actual environment")
        environment=json.loads(environment_raw);package=Path(environment["root"]).parent/"fixed_torch_ci_v2"
        basis=package/"run.py"
        need(pin(basis.read_bytes())==dict(bytes=7674,sha256="3e9906ce56ac98d9c498fbefb3576663bf9745f8d387291e3905666189c3512c"),"whole original fixed custody coordinator")
        original=load(basis,"matmul_whole_original_reference_coordinator");T=original.common
        fixed_sources=T.source_manifest(package,environment["source_manifest_sha256"])
        source_raw=T.read(HERE/"source-index.json")
        need(pin(source_raw)["sha256"]==a.source_manifest_sha256,"explicit complete reference source manifest")
        index=json.loads(source_raw)
        need(set(x.name for x in HERE.iterdir())==set(index["files"])|{"source-index.json"},"exact full source package")
        inputs={str(HERE/"source-index.json"):T.identity(HERE/"source-index.json"),
                str(a.environment):T.identity(a.environment)}
        for name,wanted in index["files"].items():
            path=HERE/name;T.read(path,wanted);inputs[str(path)]=T.identity(path)
        load(HERE/"source-proof.py","double_matmul_complete_source_proof").verify(HERE)
        derivation=load(HERE/"driver.py","singlemul80_complete_original_collector_derivation").DERIVATION
        need(derivation["complete_original_collect_inverse"] and derivation["original_values_Versions_layouts_and_lifetime_observers_unchanged"]
             and derivation["host_numeric_expected_values_computed"] is False,"whole original F64 collector except explicit operation, graph name and unsaved-action seed routing")
        pins=T.load_pins(package)
        custody=T.module(package/"custody.py","matmul_original_complete_custody",
            dict(bytes=8581,sha256="80e9de0b88855db7318d02499c12fe31b58b4d2d42542ff3602103f3a3666189"))
        process=T.module(package/"basis-process.py","matmul_unchanged_original_supervisor",
            dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"))
        prefix=Path(environment["private_prefix"]).resolve(strict=True)
        repository=Path(environment["reference_repository"]).resolve(strict=True)
        command=[str(prefix/pins["python"]["path"]),"-B",str(HERE/"worker.py"),
            "--environment",str(a.environment.resolve()),"--environment-sha256",a.environment_sha256,
            "--output",str(out/"actual-provenance")]
        directory=out/"process";directory.mkdir()
        intent=dict(argv=command,cwd=str(repository),timeout_seconds=1200)
        T.save(directory/"request-intent.json",intent)
        lock_path=prefix/"strict-oracle.lock";lock_before=T.identity(lock_path)
        need(lock_before["nlink"]==1,"exact one existing reference lock")
        receipt=None
        with lock_path.open("r+b") as lock:
            fcntl.flock(lock,fcntl.LOCK_EX)
            before=custody.verify(a.environment,a.environment_sha256)
            T.save(out/"complete-private-before.json",before);del before
            try:receipt=process.execute(command,directory,1200,cwd=repository,mirror_stderr=False)
            except BaseException:result["actual_process_error"]=traceback.format_exc()
            finally:
                after=custody.verify(a.environment,a.environment_sha256)
                T.save(out/"complete-private-after.json",after);del after
            original.equal_files(out/"complete-private-before.json",out/"complete-private-after.json")
            need(T.identity(lock_path)==lock_before,"original lock file unchanged")
        need(receipt is not None and T.complete_receipt(receipt,command) and not result.get("actual_process_error"),
             "whole actual child completed without cleanup or error")
        need(json.loads(T.read(directory/"runner.json"))==receipt
             and json.loads(T.read(directory/"request-intent.json"))==intent,"exact whole actual request and process")
        for channel in ("stdout","stderr"):
            need(T.simple(T.identity(directory/("runner."+channel)))==dict(bytes=receipt[channel+"_bytes"],sha256=receipt[channel+"_sha256"]),
                 "complete actual child streams")
        need(T.read(directory/"runner.stderr")==b"","clean actual reference stderr")
        provenance_raw=T.read(out/"actual-provenance/report.json");provenance=json.loads(provenance_raw)
        data_raw=T.read(out/"actual-provenance/singlemul80-report.json");data=json.loads(data_raw)
        actual=provenance["actual_process"]
        need(provenance["status"]=="PASS_ALL_ELEVEN_UNCHANGED_ORIGINAL_FIXED_TORCH_PREDICATES"
             and actual["pid"]==receipt["pid"] and actual["argv"]==command and actual["cwd"]==str(repository)
             and actual["flags"]==dict(isolated=0,no_site=0,dont_write_bytecode=1,optimize=0)
             and actual["python"]==T.identity(prefix/pins["python"]["path"])
             and provenance["environment"]==pin(environment_raw) and provenance["audit"]==dict(process_attempts=0),
             "same original actual private Python and all11 predicates")
        need(data["status"]=="OBSERVED_ALL80_ACTUAL_FIXED_TORCH_F64_MULTIPLICATION" and data["cases"]==80
             and data["actual_process"]["pid"]==receipt["pid"] and data["actual_process"]["argv"]==command
             and data["actual_process"]["cwd"]==str(repository) and data["actual_process"]["flags"]==actual["flags"]
             and data["original_eleven_report"]==pin(provenance_raw) and data["source_manifest"]==pin(source_raw)
             and data["audit"]==data["original_audit"]==dict(process_attempts=0)
             and data["rng_unchanged"] and data["all_inputs_unchanged"],
             "all actual80 belong to the same complete original-provenance child")
        need(data["observed_successes"]==80 and data["observed_exceptions"]==0
             and data["actual_events"]==240 and data["actual_backward_calls"]==204
             and data["runtime_profile"]["torch_build_config"] and data["runtime_profile"]["cpu"],
             "all actual graph cases and math-runtime identity")
        normalized_raw=T.read(out/"actual-provenance/native-reference.json");normalized=json.loads(normalized_raw)
        cases_raw=T.read(HERE/"cases.json");cases=json.loads(cases_raw)
        case_module=load(HERE/"cases.py","singlemul80_entire_original_literal_input_guards")
        need(pin(normalized_raw)==data["native_reference"] and normalized["status"]=="PASS"
             and normalized["cases"]==len(normalized["rows"])==len(cases)==80 and normalized["failed"]==[]
             and normalized["events"]==240 and normalized["backwards"]==204
             and data["row_names"]==[r["name"] for r in cases]
             and cases==case_module.cases()
             and normalized["case_source"]==data["case_source"]==pin(cases_raw)
             and normalized["oracle_provenance"]==provenance["oracle_provenance"]
             and normalized["actual_process"]==data["actual_process"]
             and normalized["original_eleven_report"]==pin(provenance_raw)
             and normalized["application_driver"]==data["application_driver"]==pin(T.read(HERE/"driver.py"))
             and normalized["original_tensor_observer"]==data["original_tensor_observer"]==pin(T.read(HERE/"original-snapshot.py"))
             and normalized["source_manifest"]==pin(source_raw)
             and normalized["original_eleven_observe_unchanged"] is True
             and normalized["original_tensor_observer_functions_unchanged"] is True
             and normalized["original_f64_collector_only_operation_graph_name_and_action_seed_routing_changed"] is True
             and normalized["collector_derivation"]==data["collector_derivation"]==derivation
             and normalized["host_expected_numeric_values_computed"] is False,
             "complete source-bound multiplication observations in the same proven process")
        for spec,row in zip(cases,normalized["rows"],strict=True):
            need(row["id"]==spec["id"] and row["input_sha256"]==case_module.digest(spec)
                 and row["scope"]==spec["scope"] and row["calls"]==len(spec["actions"])
                 and [e["action"] for e in row["results"]]==spec["actions"]
                 and sum(e["status"]=="error" for e in row["results"])==spec["error_events"]
                 and all(e["status"]==("error" if e["action"] in ("backward_saved_error","backward_freed_error") else "success") for e in row["results"])
                 and row["actual_backward_calls"]==sum(x.startswith("backward_") for x in spec["actions"])
                 and row["actual_mutation_calls"]==sum(x.startswith("mutate_") for x in spec["actions"])
                 and row["held_seeds_before"]==row["held_seeds_after"]
                 and row["actual_Torch_executed"] is True and row["native_executed"] is False
                 and row["expected_gradient_values_versions_layouts_calculated_by_host"] is False,
                 "whole actual multiplication case, original repeated backwards and literal lifetime")
        T.unchanged(provenance["inputs"]);T.unchanged(inputs);T.unchanged(fixed_sources)
        for name,wanted in data["inputs"].items():need(T.simple(T.identity(Path(name)))==wanted,"entire additional actual worker input")
        result.update(status="PASS_COMPLETE_FIXED_TORCH80_F64_MULTIPLICATION_AND_FULL_CUSTODY",cases=80,
            process=receipt,request_intent=intent,actual_eleven_report=pin(provenance_raw),
            actual_singlemul80_report=pin(data_raw),actual_native_reference=pin(normalized_raw),environment=pin(environment_raw),source_manifest=pin(source_raw),
            private_files=17467,official_members=12567,
            before=T.identity(out/"complete-private-before.json"),after=T.identity(out/"complete-private-after.json"),
            entire_before_after_custody_equal=True,lock_released_before_join=True,
            fixed_sources=fixed_sources,inputs=inputs,all_inputs_unchanged=True,
            runtime_profile=data["runtime_profile"],
            actual_Torch_shape_or_dtype_exceptions=0,Torch_executed=True)
    except BaseException:result["error"]=traceback.format_exc()
    (out/"report.json").write_text(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+"\n")
    print(json.dumps({k:result.get(k) for k in ("status","cases","private_files","official_members","error")}),flush=True)
    return int(result["status"]!="PASS_COMPLETE_FIXED_TORCH80_F64_MULTIPLICATION_AND_FULL_CUSTODY")
if __name__=="__main__":raise SystemExit(main())
