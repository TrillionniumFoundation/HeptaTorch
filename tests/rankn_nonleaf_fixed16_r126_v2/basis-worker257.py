#!/usr/bin/env python3
"""Run unchanged original11 and the original 257 numeric cases under the fixed wheel in the same actual private Python."""
import sys
AUDIT=dict(process_attempts=0)
def audit(event,args):
    if event in ("subprocess.Popen","os.system","os.fork","os.forkpty","os.posix_spawn","os.posix_spawnp") or event.startswith(("os.exec","os.spawn")):
        AUDIT["process_attempts"]+=1
        raise RuntimeError("the actual matmul reference cannot start any process")
sys.addaudithook(audit)
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import stat
import traceback
HERE=Path(__file__).resolve().parent
def need(v,m):
    if not v:raise ValueError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(p):
    p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and not p.is_symlink(),"ordinary complete source")
    raw=p.read_bytes();b=p.lstat()
    need(all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")),"stable source")
    return raw
def load(p,name):
    spec=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def source():
    raw=read(HERE/"source-index.json");index=json.loads(raw)
    need(index["schema"]=="heptatorch.f64-fixed257-target-profile.reference-source.v1","fixed reference source contract")
    need(set(p.name for p in HERE.iterdir())==set(index["files"])|{"source-index.json"},"exact complete reference package")
    rows={}
    for name,wanted in index["files"].items():
        p=HERE/name;actual=pin(read(p));need(actual==wanted,"full reference source "+name);rows[str(p)]=actual
    rows[str(HERE/"source-index.json")]=pin(raw)
    return pin(raw),rows
def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("--environment",type=Path,required=True);p.add_argument("--environment-sha256",required=True)
    p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    original_argv=list(sys.orig_argv);entry_argv=list(sys.argv)
    need(__debug__ and {k:getattr(sys.flags,k) for k in ("isolated","no_site","dont_write_bytecode","optimize")}
         ==dict(isolated=0,no_site=0,dont_write_bytecode=1,optimize=0),"real ordinary -B private Torch child")
    need("torch" not in sys.modules,"original eleven observation precedes any Torch import")
    manifest,inputs=source()
    raw=read(a.environment);need(pin(raw)["sha256"]==a.environment_sha256,"whole actual environment")
    environment=json.loads(raw);package=Path(environment["root"]).parent/"fixed_torch_ci_v2"
    original=read(package/"observe.py")
    need(pin(original)==dict(bytes=7112,sha256="c16cdfffe3ac83bfc3bdc481b87d6af306f52044258b8ce99002e41efb648ddd"),"whole unchanged original eleven collector")
    observe=load(package/"observe.py","unchanged_matmul_original_eleven")
    # The original parser accepts precisely these same three arguments. sys.argv
    # and sys.orig_argv remain the actual worker command; no script identity is fabricated.
    code=observe.main()
    need(code==0,"actual original eleven predicates")
    original_report_raw=read(a.output/"report.json");original_report=json.loads(original_report_raw)
    need(original_report["status"]=="PASS_ALL_ELEVEN_UNCHANGED_ORIGINAL_FIXED_TORCH_PREDICATES"
         and original_report["actual_process"]["pid"]==os.getpid()
         and original_report["actual_process"]["argv"]==original_argv,"same actual process for original provenance and matmul")
    torch=sys.modules["torch"]
    result=dict(schema="heptatorch.f64-fixed257-target-profile.actual-fixed-Torch.v1",status="FAIL",error=None,
        actual_process=dict(pid=os.getpid(),argv=original_argv,entry_argv=entry_argv,cwd=str(Path.cwd().resolve()),
          flags={k:getattr(sys.flags,k) for k in ("isolated","no_site","dont_write_bytecode","optimize")}),
        original_eleven_report=pin(original_report_raw),source_manifest=manifest,
        Torch_executed=True,native_executed=False,host_expected_numeric_values_computed=False,
        native_qualified=False,groups={})
    try:
        driver_raw=read(HERE/"original-reference.py")
        driver=load(HERE/"original-reference.py","unchanged_original_numeric_reference")
        profile=load(HERE/"runtime-profile.py","actual_fixed257_runtime_profile")
        rng_before=bytes(torch.get_rng_state().tolist())
        runtime_profile=profile.environment(torch)
        for group,count in (("numeric92",92),("boundaries153",153),("nonfinite12",12)):
            cases_raw=read(HERE/(group+".json"));plan=json.loads(cases_raw)
            need(len(plan["cases"])==count,"complete unchanged original population "+group)
            rows=[driver.execute(torch,spec) for spec in plan["cases"]]
            failures=[]
            for spec,row in zip(plan["cases"],rows):
                refused=bool(spec["guard"] and spec["guard"]["status"])
                if bool(row["cycles"][0]["exception"]) != refused:
                    failures.append(row["name"])
                if not refused and (len(row["cycles"]) != 3 or any(c["exception"] for c in row["cycles"])
                                    or row["after_free_exception"] is None):
                    failures.append(row["name"])
            normalized=dict(schema="heptatorch.f64-unary-input-matmul.reference.v1",
                status="FAIL" if failures else "PASS",cases=len(rows),failed=failures,rows=rows,
                case_source=pin(cases_raw),oracle_provenance=original_report["oracle_provenance"],
                original_oracle_source=pin(read(Path(environment["reference_repository"])/"tests/pytorch_oracle.py")),
                original_eleven_report=pin(original_report_raw),actual_process=result["actual_process"],
                original_reference_driver=pin(driver_raw),source_manifest=manifest,
                runtime_profile=runtime_profile,cpu_capability="AVX2",threads=1,
                original_execute_and_observe_unchanged=True,actual_PyTorch_reference_executed=True,
                native_executed=False,full_pytorch_rewrite_complete=False)
            normalized_raw=(json.dumps(normalized,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
            with (a.output/(group+"-reference.json")).open("xb") as f:f.write(normalized_raw)
            result["groups"][group]=dict(status=normalized["status"],cases=count,failed=failures,
                case_source=pin(cases_raw),reference=pin(normalized_raw),
                row_names=[r["name"] for r in rows],actual_pid=os.getpid())
            need(not failures,"all unchanged original error-polarity predicates "+group)
        rng_after=bytes(torch.get_rng_state().tolist())
        need(rng_before==rng_after,"all actual CPU RNG bytes unchanged")
        need(torch.backends.cpu.get_cpu_capability()=="AVX2" and torch.get_num_threads()==1,"original CPU capability and single thread")
        need(AUDIT==observe.AUDIT==dict(process_attempts=0),"both earliest source and original process audits")
        need(source()==(manifest,inputs),"all reference source files unchanged")
        observe.common.unchanged(original_report["inputs"])
        need(list(sys.orig_argv)==original_argv and list(sys.argv)==entry_argv,"actual argv unchanged")
        need(read(a.output/"report.json")==original_report_raw,"entire original provenance report unchanged")
        result.update(status="OBSERVED_ALL257_ACTUAL_FIXED_TORCH_NUMERIC_CASES",cases=257,
            observed_successes=sum(g["cases"] for g in result["groups"].values()),observed_exceptions=0,
            original_reference_driver=pin(driver_raw),runtime_profile=runtime_profile,
            rng_before_hex=rng_before.hex(),rng_after_hex=rng_after.hex(),rng_unchanged=True,
            actual_cpu_capability="AVX2",torch_threads=1,all_inputs_unchanged=True,inputs=inputs,
            audit=AUDIT,original_audit=observe.AUDIT)
    except BaseException:result["error"]=traceback.format_exc()
    (a.output/"fixed257-target-profile-report.json").write_text(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+"\n")
    print(json.dumps({k:result.get(k) for k in ("status","cases","observed_successes","observed_exceptions","error")}),flush=True)
    return int(result["status"]!="OBSERVED_ALL257_ACTUAL_FIXED_TORCH_NUMERIC_CASES")
if __name__=="__main__":raise SystemExit(main())
