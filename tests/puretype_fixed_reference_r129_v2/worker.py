#!/usr/bin/env python3
"""Observe complete ScalarType products after unchanged original11 in the same actual private Python."""
import sys
AUDIT=dict(process_attempts=0)
def audit(event,args):
    if event in ("subprocess.Popen","os.system","os.fork","os.forkpty","os.posix_spawn","os.posix_spawnp") or event.startswith(("os.exec","os.spawn")):
        AUDIT["process_attempts"]+=1
        raise RuntimeError("the actual pure-type reference cannot start any process")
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
    need(index["schema"]=="heptatorch.complete-scalartype.reference-source.r129.v2","fixed reference source contract")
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
    observe=load(package/"observe.py","unchanged_puretype_original_eleven")
    # The original parser accepts precisely these same three arguments. sys.argv
    # and sys.orig_argv remain the actual worker command; no script identity is fabricated.
    code=observe.main()
    need(code==0,"actual original eleven predicates")
    original_report_raw=read(a.output/"report.json");original_report=json.loads(original_report_raw)
    need(original_report["status"]=="PASS_ALL_ELEVEN_UNCHANGED_ORIGINAL_FIXED_TORCH_PREDICATES"
         and original_report["actual_process"]["pid"]==os.getpid()
         and original_report["actual_process"]["argv"]==original_argv,"same actual process for original provenance and pure-type enumeration")
    torch=sys.modules["torch"]
    result=dict(schema="heptatorch.complete-scalartype.actual-fixed-Torch.r129.v2",status="FAIL",error=None,
        actual_process=dict(pid=os.getpid(),argv=original_argv,entry_argv=entry_argv,cwd=str(Path.cwd().resolve()),
         flags={k:getattr(sys.flags,k) for k in ("isolated","no_site","dont_write_bytecode","optimize")}),
        original_eleven_report=pin(original_report_raw),source_manifest=manifest,
        Torch_executed=True,native_executed=False,host_expected_numeric_values_computed=False,
        native_qualified=False,rows=[])
    try:
        cases_raw=read(HERE/"type-plan.json")
        need(pin(cases_raw)=={"bytes":12982,"sha256":"eee96f8c30f92eda2f41262fb61ff8bacc69d64ecda0bf29ef8d1d783205babf"}, "entire fixed 48-native-enum, 47-public-dtype and argument-boundary plan")
        plan=json.loads(cases_raw)
        driver_raw=read(HERE/"observe-types.py")
        need(pin(driver_raw)=={"bytes":10269,"sha256":"d0ca93a843445c2f4929c428189cd950e64997ab77c63adc549d885d8ca96a33"}, "complete direct actual-observation code")
        driver=load(HERE/"observe-types.py","puretype_actual_observer")
        rng_before=bytes(torch.get_rng_state().tolist())
        observations=driver.observe(torch,HERE,plan)
        need(observations["cases"]==len(observations["rows"])==16554
             and observations["enum_count"]==47
             and observations["native_enum_count"]==48
             and observations["native_enum_pairs_per_operator"]==2304
             and observations["native_enum_values"]==list(range(48))
             and observations["native_answers_calculated"] is False
             and observations["formal_native_qualification"] is False,
             "complete two-schema native/public/type-boundary observation")
        result.update(observations)
        result["case_source"]=pin(cases_raw)
        result["observation_driver"]=pin(driver_raw)
        rng_after=bytes(torch.get_rng_state().tolist())
        need(rng_before==rng_after,"all actual CPU RNG bytes unchanged")
        need(torch.backends.cpu.get_cpu_capability()=="AVX2" and torch.get_num_threads()==1,"original CPU capability and single thread")
        need(AUDIT==observe.AUDIT==dict(process_attempts=0),"both earliest source and original process audits")
        need(source()==(manifest,inputs),"all reference source files unchanged")
        observe.common.unchanged(original_report["inputs"])
        need(list(sys.orig_argv)==original_argv and list(sys.argv)==entry_argv,"actual argv unchanged")
        need(read(a.output/"report.json")==original_report_raw,"entire original provenance report unchanged")
        result.update(status="OBSERVED_COMPLETE_SCALARTYPE_FIXED_TORCH",cases=16554,
           observed_successes=sum(r["status"]=="RETURNED" for r in result["rows"]),
           observed_exceptions=sum(r["status"]=="RAISED" for r in result["rows"]),
           rng_before_hex=rng_before.hex(),rng_after_hex=rng_after.hex(),rng_unchanged=True,
           actual_cpu_capability="AVX2",torch_threads=1,all_inputs_unchanged=True,inputs=inputs,
           audit=AUDIT,original_audit=observe.AUDIT)
    except BaseException:result["error"]=traceback.format_exc()
    if result["status"]=="OBSERVED_COMPLETE_SCALARTYPE_FIXED_TORCH":
        normalized=dict(schema="heptatorch.complete-scalartype.reference.r129.v2",status="PASS",
            cases=16554,rows=result["rows"],case_source=result["case_source"],
            enum_count=result["enum_count"],native_enum_count=result["native_enum_count"],
            native_enum_values=result["native_enum_values"],
            native_enum_pairs_per_operator=result["native_enum_pairs_per_operator"],
            undefined_enum_value=result["undefined_enum_value"],num_options_sentinel=result["num_options_sentinel"],
            schemas=result["schemas"],overloads=result["overloads"],
            dtype_namespace=result["dtype_namespace"],
            provenance=original_report["oracle_provenance"],
            original_oracle=pin(read(Path(environment["reference_repository"])/"tests/pytorch_oracle.py")),
            original_eleven_report=pin(original_report_raw),actual_process=result["actual_process"],
            source_manifest=manifest,observation_driver=result["observation_driver"],
            actual_Torch_executed=True,native_executed=False,full_pytorch_rewrite_complete=False)
        normalized_raw=(json.dumps(normalized,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
        with (a.output/"native-reference.json").open("xb") as f:f.write(normalized_raw)
        result["native_reference"]=pin(normalized_raw)
    (a.output/"types-report.json").write_text(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+"\n")
    print(json.dumps({k:result.get(k) for k in ("status","cases","observed_successes","observed_exceptions","error")}),flush=True)
    return int(result["status"]!="OBSERVED_COMPLETE_SCALARTYPE_FIXED_TORCH")
if __name__=="__main__":raise SystemExit(main())
