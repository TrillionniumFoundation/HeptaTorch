#!/usr/bin/env python3
"""Hold the original fixed Torch lock across complete custody and ordinary MSE Storage observations."""
import argparse,fcntl,hashlib,importlib.util,json,sys,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
def need(v,m):
    if not v:raise ValueError(m)
def pin(raw):return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def load(path,name):
    spec=importlib.util.spec_from_file_location(name,path);obj=importlib.util.module_from_spec(spec);spec.loader.exec_module(obj);return obj
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"actual isolated supervisor")
    ap=argparse.ArgumentParser(allow_abbrev=False)
    ap.add_argument("--environment",type=Path,required=True)
    ap.add_argument("--environment-sha256",required=True)
    ap.add_argument("--source-manifest-sha256",required=True)
    ap.add_argument("--output",type=Path,required=True)
    a=ap.parse_args();out=a.output.absolute();out.mkdir(parents=True,exist_ok=False)
    result={"schema":"heptatorch.public-storage-flags32.fixed-custody.v1","status":"FAIL",
            "native_executed":False,"native_qualified":False,"full_pytorch_rewrite_complete":False}
    try:
        raw=a.environment.read_bytes()
        need(pin(raw)=={"bytes":1837,"sha256":a.environment_sha256} and a.environment_sha256=="b239fe224759fa0ebd8c2974e856ef0810df6f146a3af00b0aaee3310265d241","fixed complete actual environment")
        env=json.loads(raw);package=Path("/data/heptatorch-fixed215-r33-gh-transport-v4/fixed_torch_ci_v2")
        basis=package/"run.py"
        need(pin(basis.read_bytes())=={"bytes":7674,"sha256":"3e9906ce56ac98d9c498fbefb3576663bf9745f8d387291e3905666189c3512c"},"whole original coordinator")
        original=load(basis,"amsgrad_original_reference_coordinator");T=original.common
        need(raw==T.read(HERE/"environment-identity.json"),"whole fixed generation3 environment identity")
        fixed_sources=T.source_manifest(package,env["source_manifest_sha256"])
        source_raw=T.read(HERE/"source-index.json")
        need(pin(source_raw)["sha256"]==a.source_manifest_sha256,"explicit complete new reference source index")
        source=json.loads(source_raw)
        need({p.name for p in HERE.iterdir()}==set(source["files"])|{"source-index.json"},"exact complete reference package")
        inputs={str(HERE/"source-index.json"):T.identity(HERE/"source-index.json"),str(a.environment):T.identity(a.environment)}
        for name,want in source["files"].items():
            path=HERE/T.safe(name);T.read(path,want);inputs[str(path)]=T.identity(path)
        pins=T.load_pins(package)
        custody=T.module(package/"custody.py","amsgrad_original_custody",{"bytes":8581,"sha256":"80e9de0b88855db7318d02499c12fe31b58b4d2d42542ff3602103f3a3666189"})
        process=T.module(package/"basis-process.py","amsgrad_original_process",{"bytes":9586,"sha256":"36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"})
        prefix=Path(env["private_prefix"]).resolve(strict=True);repository=Path(env["reference_repository"]).resolve(strict=True)
        command=[str(prefix/pins["python"]["path"]),"-B",str(HERE/"collect.py"),"--environment",str(a.environment.resolve()),
                 "--environment-sha256",a.environment_sha256,"--output",str(out/"actual-provenance")]
        directory=out/"process";directory.mkdir()
        intent={"argv":command,"cwd":str(repository),"timeout_seconds":1200};T.save(directory/"request-intent.json",intent)
        lock_path=prefix/"strict-oracle.lock";lock_before=T.identity(lock_path)
        need(lock_before["nlink"]==1,"exact existing original private lock")
        receipt=None
        with lock_path.open("r+b") as lock:
            fcntl.flock(lock,fcntl.LOCK_EX)
            before=custody.verify(a.environment,a.environment_sha256);T.save(out/"complete-private-before.json",before);del before
            try:receipt=process.execute(command,directory,1200,cwd=repository,mirror_stderr=False)
            except BaseException:result["actual_process_error"]=traceback.format_exc()
            finally:
                after=custody.verify(a.environment,a.environment_sha256);T.save(out/"complete-private-after.json",after);del after
            original.equal_files(out/"complete-private-before.json",out/"complete-private-after.json")
            need(T.identity(lock_path)==lock_before,"original full lock unchanged")
        need(receipt is not None and T.complete_receipt(receipt,command) and not result.get("actual_process_error"),"complete original child terminal")
        need(json.loads(T.read(directory/"runner.json"))==receipt and json.loads(T.read(directory/"request-intent.json"))==intent,"entire actual original request and receipt")
        for channel in ("stdout","stderr"):
            need(T.simple(T.identity(directory/("runner."+channel)))=={"bytes":receipt[channel+"_bytes"],"sha256":receipt[channel+"_sha256"]},"full original child stream")
        provenance_raw=T.read(out/"actual-provenance/report.json");provenance=json.loads(provenance_raw)
        data_raw=T.read(out/"actual-provenance/mse-storage-flags-report.json");data=json.loads(data_raw)
        actual=provenance["actual_process"]
        need(provenance["status"]=="PASS_ALL_ELEVEN_UNCHANGED_ORIGINAL_FIXED_TORCH_PREDICATES"
             and actual["pid"]==receipt["pid"] and actual["argv"]==command and actual["cwd"]==str(repository)
             and actual["flags"]=={"isolated":0,"no_site":0,"dont_write_bytecode":1,"optimize":0}
             and actual["python"]==T.identity(prefix/pins["python"]["path"]) and provenance["environment"]==pin(raw)
             and provenance["audit"]=={"process_attempts":0},"same actual private Python and all eleven predicates")
        cases_raw=T.read(HERE/"cases.json");plan=json.loads(cases_raw);cases=plan["cases"]
        need(data["status"]=="OBSERVED_FIXED_TORCH_MSE_STORAGE_FLAGS32" and data["cases"]==len(cases)==len(data["rows"])==plan["expected_case_count"]==32
             and data["snapshots"]==sum(row["snapshot_count"] for row in data["rows"])==plan["expected_snapshot_count"]==96
             and data["actual_process"]==actual and data["original_eleven_report"]==pin(provenance_raw)
             and data["case_source"]==pin(cases_raw) and data["source_manifest"]==pin(source_raw)
             and data["rng_unchanged"] and data["inputs_unchanged"] and data["audit"]==data["original_audit"]=={"process_attempts":0},
             "complete actual independent leaf observations in original proven process")
        for wanted,observed in zip(cases,data["rows"],strict=True):
            need(observed["spec"]==wanted and observed["name"]==wanted["name"] and observed["status"]=="PASS_COMPLETE_REFERENCE_OBSERVATION"
                 and observed["snapshot_count"]==wanted["expected_snapshot_count"] and
                 observed["node_order"]==wanted["node_order"] and set(observed["nodes"])==set(wanted["node_order"]),"every complete declared independent Tensor graph")
            requested=dict(wanted["determinism"],warn_only=data["deterministic_state_before"]["warn_only"])
            need(observed["determinism_before"]==observed["determinism_after"]==data["deterministic_state_before"]
                 and observed["determinism_requested"]==observed["determinism_entered"]==observed["determinism_observed"]==requested
                 and observed["deterministic_state_restored"] and observed["deterministic_state_stable"]
                 and observed["deterministic_fill_requested"]==(wanted["determinism"]["algorithms"] and wanted["determinism"]["fill_uninitialized_memory"]),
                 "entire declared and actually observed deterministic state, including restoration")
            for name,value in observed["nodes"].items():
                need(set(value)==set(plan["original_tensor_fields"]) and type(value["is_leaf"]) is bool and type(value["is_view"]) is bool,
                     "all actual original fields including independent Torch leaf/view booleans")
        need(data["original_tensor_fields"]==plan["original_tensor_fields"] and len(data["original_tensor_fields"])==14
             and data["observer"]==source["files"]["observer.py"] and data["runtime_profile"]["cpu_capability"]=="AVX2"
             and data["runtime_profile"]["threads"]==1,"original fourteen fields and actual CPU observations")
        need(data["deterministic_state_before"]==data["deterministic_state_after"]==data["runtime_profile"]["deterministic_state"],"complete original state restored before custody recheck")
        T.unchanged(provenance["inputs"]);T.unchanged(data["inputs"]);T.unchanged(inputs);T.unchanged(fixed_sources)
        result.update(status="PASS_FIXED_TORCH_MSE_STORAGE_FLAGS32_AND_FULL_CUSTODY",cases=32,snapshots=data["snapshots"],
            process=receipt,request_intent=intent,actual_eleven_report=pin(provenance_raw),actual_leaf_semantics_report=pin(data_raw),
            environment=pin(raw),source_manifest=pin(source_raw),private_files=17467,official_members=12567,
            before=T.identity(out/"complete-private-before.json"),after=T.identity(out/"complete-private-after.json"),
            entire_before_after_custody_equal=True,lock_released_before_native_join=True,fixed_sources=fixed_sources,
            inputs=inputs,all_inputs_unchanged=True,runtime_profile=data["runtime_profile"],Torch_executed=True,
            HIA_expected_fields_used=False,native_qualified=False,original14_qualified=False)
    except BaseException:result["error"]=traceback.format_exc()
    (out/"report.json").write_text(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+"\n")
    print(json.dumps({k:result.get(k) for k in ("status","cases","snapshots","error")}),flush=True)
    return int(result["status"]!="PASS_FIXED_TORCH_MSE_STORAGE_FLAGS32_AND_FULL_CUSTODY")
if __name__=="__main__":raise SystemExit(main())
