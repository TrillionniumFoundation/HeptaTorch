#!/usr/bin/env python3
"""Run unchanged original11 and all forty detach boundaries in the same actual private Python."""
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
    need(index["schema"]=="heptatorch.rankn-detach-boundary40.reference-source.v1","fixed reference source contract")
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
    result=dict(schema="heptatorch.rankn-detach-boundary40.actual-fixed-Torch.v1",status="FAIL",error=None,
        actual_process=dict(pid=os.getpid(),argv=original_argv,entry_argv=entry_argv,cwd=str(Path.cwd().resolve()),
          flags={k:getattr(sys.flags,k) for k in ("isolated","no_site","dont_write_bytecode","optimize")}),
        original_eleven_report=pin(original_report_raw),source_manifest=manifest,
        Torch_executed=True,native_executed=False,host_expected_numeric_values_computed=False,
        native_qualified=False,rows=[])
    try:
        cases_raw=read(HERE/"cases.json");plan=json.loads(cases_raw)
        need(pin(cases_raw)==dict(bytes=58094,sha256="da0d3f27bd55ab6b9ebd5e2fd702747bda827a42f73a86b0e4a8c793ca039dc7"), "whole literal native/reference case source")
        need(len(plan["cases"])==40 and len({row["name"] for row in plan["cases"]})==40,
             "all forty unique frozen literal rank-N detach boundaries")
        driver_raw=read(HERE/"reference40.py")
        driver=load(HERE/"reference40.py","actual_rankn_detach_boundary40_reference")
        rng_before=bytes(torch.get_rng_state().tolist())
        for index,spec in enumerate(plan["cases"]):
            row=driver.reference_case(torch,spec)
            need(row["spec"]==spec and row["status"]=="OBSERVED_COMPLETE_RANKN_DETACH_BOUNDARY40_CASE","whole actual boundary40 case")
            if spec["kind"]=="layout":
                expected={"a_initial","detached","a_after_first_fill","d_after_first_fill","d_enabled","second_detached",
                          "a_after_second_fill","d_after_second_fill","d2_after_second_fill","second_alias_after_source_release"}
                need(row["detach_operations"]==2 and row["requires_grad_enables"]==1 and len(row["fills"])==2
                     and not row["backward_results"],"both actual layout alias mutations")
            else:
                expected={"a_initial","b_initial","seed","output_before","detached","source_after_fill","alias_after_fill",
                          "output_after_backward","alias_before_source_release","alias_after_source_release"}
                if spec["kind"]=="output_alias_mutation":expected.update(("gradient_a","held_original_gradient_after_release"))
                elif spec["kind"]=="freed_output":
                    expected.update(("original_gradient_before_detach","original_gradient_after_refused_backward",
                        "alias_enabled","new_graph","new_gradient_d","original_gradient_after_new_backward",
                        "held_original_gradient_after_release","held_new_gradient_after_release"))
                need(row["detach_operations"]==1 and row["requires_grad_enables"]==int(spec["kind"]=="freed_output")
                     and len(row["fills"])==1,"complete actual graph alias mutations")
                wanted=[0,7,0] if spec["kind"]=="freed_output" else [spec["expected_backward_status"]]
                need([x["status"] for x in row["backward_results"]]==wanted,"every actual saved-state outcome")
            need(set(row["snapshots"])==expected and all(len(v)==14 for v in row["snapshots"].values())
                 and row["source_release_groups"]==1,"all actual fourteen-field observations and releases")
            row["actual_pid"]=os.getpid();row["index"]=index
            result["rows"].append(row)
        rng_after=bytes(torch.get_rng_state().tolist())
        need(rng_before==rng_after,"all actual CPU RNG bytes unchanged")
        need(torch.backends.cpu.get_cpu_capability()=="AVX2" and torch.get_num_threads()==1,"original CPU capability and single thread")
        need(AUDIT==observe.AUDIT==dict(process_attempts=0),"both earliest source and original process audits")
        need(source()==(manifest,inputs),"all reference source files unchanged")
        observe.common.unchanged(original_report["inputs"])
        need(list(sys.orig_argv)==original_argv and list(sys.argv)==entry_argv,"actual argv unchanged")
        need(read(a.output/"report.json")==original_report_raw,"entire original provenance report unchanged")
        statuses=[x["status"] for row in result["rows"] for x in row["backward_results"]]
        need(sum(row["detach_operations"] for row in result["rows"])==64
             and sum(row["requires_grad_enables"] for row in result["rows"])==28
             and sum(len(row["fills"]) for row in result["rows"])==64
             and len(statuses)==24 and statuses.count(0)==12 and statuses.count(6)==8 and statuses.count(7)==4
             and sum(row["source_release_groups"] for row in result["rows"])==40,
             "all literal actual detach fill backward saved/freed exception and release operations")
        need(sum(len(row["snapshots"]) for row in result["rows"])==440,"all440 complete actual public snapshots")
        result.update(status="OBSERVED_ALL40_ACTUAL_FIXED_TORCH_RANKN_DETACH_BOUNDARIES",cases=40,
           observed_successes=len(result["rows"]),observed_exceptions=0,
           detach_operations=64,requires_grad_enables=28,backward_attempts=24,successful_backward_operations=12,saved_version_exceptions=8,freed_graph_exceptions=4,actual_no_grad_mutations=64,source_release_groups=40,case_source=pin(cases_raw),
           literal_case_source=pin(cases_raw),application_driver=pin(driver_raw),
           rng_before_hex=rng_before.hex(),rng_after_hex=rng_after.hex(),rng_unchanged=True,
           actual_cpu_capability="AVX2",torch_threads=1,all_inputs_unchanged=True,inputs=inputs,
           audit=AUDIT,original_audit=observe.AUDIT)
    except BaseException:result["error"]=traceback.format_exc()
    if result["status"]=="OBSERVED_ALL40_ACTUAL_FIXED_TORCH_RANKN_DETACH_BOUNDARIES":
        normalized=dict(schema="heptatorch.rankn-detach-boundary40.reference.v1",status="PASS",
            cases=40,rows=result["rows"],case_source=result["case_source"],
            provenance=original_report["oracle_provenance"],
            original_oracle=pin(read(Path(environment["reference_repository"])/"tests/pytorch_oracle.py")),
            original_eleven_report=pin(original_report_raw),actual_process=result["actual_process"],
            source_manifest=manifest,application_driver=result["application_driver"],
            actual_Torch_executed=True,native_executed=False,full_pytorch_rewrite_complete=False)
        normalized_raw=(json.dumps(normalized,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
        with (a.output/"native-reference.json").open("xb") as f:f.write(normalized_raw)
        result["native_reference"]=pin(normalized_raw)
    (a.output/"elementary-matmul-report.json").write_text(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+"\n")
    print(json.dumps({k:result.get(k) for k in ("status","cases","observed_successes","observed_exceptions","error")}),flush=True)
    return int(result["status"]!="OBSERVED_ALL40_ACTUAL_FIXED_TORCH_RANKN_DETACH_BOUNDARIES")
if __name__=="__main__":raise SystemExit(main())
