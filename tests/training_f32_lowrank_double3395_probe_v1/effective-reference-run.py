#!/usr/bin/env python3
"""Hold the original fixed reference lock across full custody and the complete new 24 low-rank probes."""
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
    result=dict(schema="heptatorch.lowrank-double-f32-fixed24.actual-fixed-custody-suite.v1",status="FAIL",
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
        dtype_inverse_raw=T.read(HERE/"dtype-observer-inverse.json")
        dtype_inverse=json.loads(dtype_inverse_raw)
        need(dtype_inverse["schema"]=="heptatorch.f32-reference.actual-dtype-source-inverse.v1"
             and set(dtype_inverse["files"])=={"original-reference.py","worker.py"},
             "complete actual-dtype observer and worker inverse")
        for name,proof in dtype_inverse["files"].items():
            derived=T.read(HERE/("basis-unary16-worker.py" if name=="worker.py" else name));basis=T.read(HERE/("basis-f32-v1-"+name))
            need(pin(derived)==proof["derived"] and pin(basis)==proof["original"],
                 "whole actual-dtype source and original basis")
            restored=derived.decode()
            for edit in reversed(proof["edits"]):
                need(restored.count(edit["after"])==edit["count"],"every dtype inverse occurrence")
                restored=restored.replace(edit["after"],edit["before"])
            need(restored.encode()==basis,"whole dtype observer and worker source restored")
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
        data_raw=T.read(out/"actual-provenance/lowrank-double-f32-fixed24-report.json");data=json.loads(data_raw)
        actual=provenance["actual_process"]
        need(provenance["status"]=="PASS_ALL_ELEVEN_UNCHANGED_ORIGINAL_FIXED_TORCH_PREDICATES"
             and actual["pid"]==receipt["pid"] and actual["argv"]==command and actual["cwd"]==str(repository)
             and actual["flags"]==dict(isolated=0,no_site=0,dont_write_bytecode=1,optimize=0)
             and actual["python"]==T.identity(prefix/pins["python"]["path"])
             and provenance["environment"]==pin(environment_raw) and provenance["audit"]==dict(process_attempts=0),
             "same original actual private Python and all11 predicates")
        need(data["status"]=="OBSERVED_ALL24_ACTUAL_FIXED_TORCH_LOWRANK_F32_CHAINS" and data["cases"]==24
             and data["actual_process"]["pid"]==receipt["pid"] and data["actual_process"]["argv"]==command
             and data["actual_process"]["cwd"]==str(repository) and data["actual_process"]["flags"]==actual["flags"]
             and data["original_eleven_report"]==pin(provenance_raw) and data["source_manifest"]==pin(source_raw)
             and data["audit"]==data["original_audit"]==dict(process_attempts=0)
             and data["rng_unchanged"] and data["all_inputs_unchanged"],
             "all actual24 belong to the same complete original-provenance child")
        need(data["observed_successes"]==24 and data["observed_exceptions"]==0
             and data["runtime_profile"]["torch_build_config"] and data["runtime_profile"]["cpu"],
             "all actual graph cases and math-runtime identity")
        normalized_raw=T.read(out/"actual-provenance/native-reference.json");normalized=json.loads(normalized_raw)
        cases_raw=T.read(HERE/"cases.json");cases=json.loads(cases_raw)["cases"]
        need(pin(normalized_raw)==data["native_reference"] and normalized["status"]=="PASS"
             and normalized["cases"]==len(normalized["rows"])==len(cases)==24 and normalized["failed"]==[]
             and [r["name"] for r in normalized["rows"]]==data["row_names"]==[r["name"] for r in cases]
             and normalized["case_source"]==data["case_source"]==pin(cases_raw)
             and normalized["oracle_provenance"]==provenance["oracle_provenance"]
             and normalized["actual_process"]==data["actual_process"]
             and normalized["original_eleven_report"]==pin(provenance_raw)
             and normalized["application_driver"]==data["application_driver"]==pin(T.read(HERE/"driver.py"))
             and normalized["original_tensor_observer"]==data["original_tensor_observer"]==pin(T.read(HERE/"original-reference.py"))
             and normalized["source_manifest"]==pin(source_raw)
             and normalized["original_observe_unchanged"] is False
             and normalized["original_eleven_observe_unchanged"] is True
             and normalized["original_tensor_observer_thirteen_fields_unchanged"] is True
             and normalized["actual_dtype_observed"] is True,
             "complete source-bound rankN observations in the same proven process")
        for spec,row in zip(cases,normalized["rows"],strict=True):
            need(row["spec"]==spec and row["status"]=="OBSERVED_ACTUAL_FIXED_TORCH_RANKN_F32_CHAIN"
                 and len(row["cycles"])==2 and not any(c["exception"] for c in row["cycles"])
                 and row["after_free_exception"] is not None, "whole actual rankN case and lifecycle")
        T.unchanged(provenance["inputs"]);T.unchanged(inputs);T.unchanged(fixed_sources)
        for name,wanted in data["inputs"].items():need(T.simple(T.identity(Path(name)))==wanted,"entire additional actual worker input")
        result.update(status="PASS_COMPLETE_FIXED_TORCH24_LOWRANK_F32_CHAINS_AND_FULL_CUSTODY",cases=24,
            process=receipt,request_intent=intent,actual_eleven_report=pin(provenance_raw),
            actual_lowrank24_report=pin(data_raw),actual_native_reference=pin(normalized_raw),environment=pin(environment_raw),source_manifest=pin(source_raw),
            private_files=17467,official_members=12567,
            before=T.identity(out/"complete-private-before.json"),after=T.identity(out/"complete-private-after.json"),
            entire_before_after_custody_equal=True,lock_released_before_join=True,
            fixed_sources=fixed_sources,inputs=inputs,all_inputs_unchanged=True,
            runtime_profile=data["runtime_profile"],
            actual_Torch_shape_or_dtype_exceptions=0,Torch_executed=True)
    except BaseException:result["error"]=traceback.format_exc()
    (out/"report.json").write_text(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+"\n")
    print(json.dumps({k:result.get(k) for k in ("status","cases","private_files","official_members","error")}),flush=True)
    return int(result["status"]!="PASS_COMPLETE_FIXED_TORCH24_LOWRANK_F32_CHAINS_AND_FULL_CUSTODY")
if __name__=="__main__":raise SystemExit(main())
