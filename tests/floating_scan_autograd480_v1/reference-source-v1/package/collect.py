#!/usr/bin/env python3
"""Run the unchanged eleven predicates, then complete CPU floating cumulative-scan autograd observations."""
import sys
AUDIT={"process_attempts":0}
def audit(event,args):
    if event in ("subprocess.Popen","os.system","os.fork","os.forkpty","os.posix_spawn","os.posix_spawnp") or event.startswith(("os.exec","os.spawn")):
        AUDIT["process_attempts"]+=1
        raise RuntimeError("reference collector cannot launch a process: "+event)
sys.addaudithook(audit)
import argparse,hashlib,importlib.util,json,os,struct,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
PACKAGE=Path("/data/heptatorch-fixed215-r33-gh-transport-v4/fixed_torch_ci_v2")
def pin(raw):return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def need(value,message):
    if not value:raise ValueError(message)
def f32(x):return struct.unpack("<f",struct.pack("<f",x))[0]
def frombits(x):return struct.unpack("<f",struct.pack("<I",x))[0]
def main():
    ap=argparse.ArgumentParser(allow_abbrev=False)
    ap.add_argument("--environment",type=Path,required=True)
    ap.add_argument("--environment-sha256",required=True)
    ap.add_argument("--output",type=Path,required=True)
    a=ap.parse_args()
    original=PACKAGE/"observe.py"
    need(pin(original.read_bytes())=={"bytes":7112,"sha256":"c16cdfffe3ac83bfc3bdc481b87d6af306f52044258b8ce99002e41efb648ddd"},"complete original observer")
    spec=importlib.util.spec_from_file_location("scan_ad_unchanged_original_eleven",original)
    O=importlib.util.module_from_spec(spec);spec.loader.exec_module(O)
    # The unchanged original parser accepts precisely these same three options.
    # Real sys.orig_argv, sys.argv, executable, flags and physical module paths
    # are never replaced. Its actual report correctly identifies this worker.
    need(O.main()==0,"actual unchanged eleven predicates")
    import torch
    T=O.common
    provenance_raw=T.read(a.output/"report.json");provenance=json.loads(provenance_raw)
    source_raw=T.read(HERE/"source-index.json");source=json.loads(source_raw)
    input_rows={}
    for name,want in source["files"].items():
        p=HERE/name;T.read(p,want);input_rows[str(p)]=T.identity(p)
    input_rows[str(HERE/"source-index.json")]=T.identity(HERE/"source-index.json")
    raw=T.read(HERE/"cases.json");specs=dict(cases=T.module(HERE/"expand.py","scan_ad_expand_cases",source["files"]["expand.py"]).expand(json.loads(raw)));plan=json.loads(T.read(HERE/"reference-plan.json"))
    before_rng=torch.get_rng_state().clone()
    report={"schema":"heptatorch.scan-ad-public480.actual-fixed-reference.v1","status":"FAIL",
       "original_eleven_report":pin(provenance_raw),"source_manifest":pin(source_raw),"case_source":pin(raw),
       "actual_process":provenance["actual_process"],"native_executed":False,
       "full_pytorch_rewrite_complete":False,"rows":[]}
    try:
        D=T.module(HERE/"driver.py","scan_ad_complete_reference_driver",source["files"]["driver.py"])
        for case in specs["cases"]:
            report["rows"].append(D.execute(torch,case))
        need(len(report["rows"])==plan["expected_case_count"]==480 and all(row["status"]=="PASS_COMPLETE_REFERENCE_OBSERVATION" for row in report["rows"]),"all new240 geometries independently observed for both scan operations")
        need(sum(row["successful_backward"] for row in report["rows"])==plan["expected_backward_success"]==928,"all real two-pass backward calls")
        need(sum(row["saved_error_count"] for row in report["rows"])==plan["expected_saved_errors"]==16,"all real Saved version refusals")
        need(sum(row["snapshot_count"] for row in report["rows"])==plan["expected_snapshot_count"]==5976,"all complete frozen snapshots")
        report["original_tensor_fields"]=plan["original_tensor_fields"]
        report["observer"]=source["files"]["driver.py"]
        need(torch.equal(before_rng,torch.get_rng_state()),"reference does not alter RNG")
        need(AUDIT==O.AUDIT=={"process_attempts":0},"no original or extended worker process creation")
        need(list(sys.orig_argv)==provenance["actual_process"]["argv"] and os.getpid()==provenance["actual_process"]["pid"],"actual same original process")
        need(torch.backends.cpu.get_cpu_capability()=="AVX2" and torch.get_num_threads()==1,"original CPU settings")
        T.unchanged(input_rows);T.unchanged(provenance["inputs"])
        report.update(status="OBSERVED_FIXED_TORCH_SCAN_AD_PUBLIC480",cases=len(report["rows"]),
            snapshots=sum(row["snapshot_count"] for row in report["rows"]),successful_backward=sum(row["successful_backward"] for row in report["rows"]),saved_error_count=sum(row["saved_error_count"] for row in report["rows"]),audit=AUDIT,original_audit=O.AUDIT,
            rng_unchanged=True,inputs_unchanged=True,inputs=input_rows,
            runtime_profile={"torch_version":str(torch.__version__),"torch_git_version":str(torch.version.git_version),"torch_build_config":torch.__config__.show(),
                             "cpu_capability":torch.backends.cpu.get_cpu_capability(),"threads":torch.get_num_threads()})
    except BaseException:report["error"]=traceback.format_exc()
    T.save(a.output/"scan-ad-report.json",report)
    print(json.dumps({k:report.get(k) for k in ("status","cases","snapshots","error")}),flush=True)
    return int(report["status"]!="OBSERVED_FIXED_TORCH_SCAN_AD_PUBLIC480")
if __name__=="__main__":raise SystemExit(main())
