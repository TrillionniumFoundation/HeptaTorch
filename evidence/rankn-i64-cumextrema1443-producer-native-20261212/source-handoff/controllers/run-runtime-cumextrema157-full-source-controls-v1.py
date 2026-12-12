#!/usr/bin/env python3
"""Complete cumextrema157 producer source/actual-reference/recorded-Owner controls; no native."""
from pathlib import Path
import hashlib,json,subprocess,sys,time
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");Q=B/"HeptaTorch/tools/current_runtime/rankn_i64_cumextrema_qualification_v2"
O=B/"rankn-i64-cumextrema1443-qualification-source-v1";CONTRACT="c92fc7fb0dc712066ac88bc24c267aa0dd71afbb03725c83128f4c86d183253b"
def need(x,m):
 if not x:raise AssertionError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def dump(p,x):
 with p.open("x")as f:json.dump(x,f,indent=2,sort_keys=True,allow_nan=False);f.write("\n")
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"original Python observer flags")
 inverse_path=Path(__file__).with_name("run-runtime-cumextrema157-full-source-controls-v1-derivation.json")
 inverse=json.loads(inverse_path.read_bytes());own=Path(__file__).read_bytes();restored=own.decode()
 original_path=B/"continuation-inputs/run-runtime-cumprod156-full-source-controls-v1.py";original=original_path.read_bytes()
 need(sha(original)=="6d345c0ffc8d453f515c04e18db8469c5b3273e700fd18bda026d3df2df7c99d"and sha(own)==inverse["derived_sha256"],"whole original/new source controller pins")
 for edit in reversed(inverse["edits"]):
  need(restored.count(edit["after"])==edit["count"],"whole source controller inverse occurrence");restored=restored.replace(edit["after"],edit["before"])
 need(restored.encode()==original,"entire original source controller recovered")
 need(sha((Q/"source-contract.json").read_bytes())==CONTRACT,"exact frozen complete161-source contract")
 c=json.loads((Q/"source-contract.json").read_bytes());O.mkdir(parents=True,exist_ok=False)
 jobs=[]
 for stem,key in(("source_controls","main"),("arena_controls","arena"),("page_growth_controls","page-growth")):
  p=Q/(stem+".py");need(sha(p.read_bytes())==c["local_inputs"][p.name]["sha256"],"whole fixed control module")
  args=[sys.executable,"-I","-S","-B",str(p),"--expected-contract-sha256",CONTRACT,"--output",str(O/key)]
  start=time.monotonic();run=subprocess.run(args,cwd=str(Q),capture_output=True,timeout=7200,check=False)
  (O/(key+".stdout")).write_bytes(run.stdout);(O/(key+".stderr")).write_bytes(run.stderr)
  row=dict(name=key,argv=args,exit_code=run.returncode,stdout_bytes=len(run.stdout),stdout_sha256=sha(run.stdout),stderr_bytes=len(run.stderr),stderr_sha256=sha(run.stderr),seconds=time.monotonic()-start,timeout_seconds=7200)
  jobs.append(row);dump(O/(key+"-process.json"),row)
  need(run.returncode==0 and not run.stderr,"complete actual source stage "+key)
  result=json.loads((O/key/"report.json").read_bytes())
  need(json.loads(run.stdout.decode().splitlines()[-1])==result,"whole actual source report equals process output")
  if key=="main":
   need(result["negative_count"]==73 and result["paired_negative_count"]==40
    and len(result["paired_positive_controls"])==5 and result["total_new_executed_negative_controls"]==113
    and result["counts"]["cases"]==43264 and result["counts"]["geometries"]==1691
    and result["counts"]["success"]==29736 and result["counts"]["rejected"]==13528
    and result["counts"]["success_batches"]==c["successful_batches"]==3093
    and result["counts"]["metadata_snapshots"]==146000
    and result["original_Run_complete_inverse_verified"]is True
    and result["only_native_metadata_change_is_observed_version"]is True
    and result["planned_protocol_refusals"]==139 and result["planned_late_transactions"]==8,
    "all original and paired source/actual-reference controls")
  elif key=="arena":need(result["all_original_135_owner_observations"]==135 and result["negative_controls"]==45,"all actual old Owner source controls")
  else:need(result["synthetic_negative_controls"]==39 and result["synthetic_positive_controls"]==3,"all unchanged growth boundaries")
  print(json.dumps(dict(stage=key,status="PASS",report_sha256=sha((O/key/"report.json").read_bytes()))),flush=True)
 need(sha((Q/"source-contract.json").read_bytes())==CONTRACT,"frozen source unchanged")
 result=dict(status="PASS_COMPLETE_CUMEXTREMA157_SOURCE_REFERENCE_AND_OBSERVER_CONTROLS_ONLY",contract_sha256=CONTRACT,source_sha256="fc9e8c678e01c83ed104b486931b0ca2ba7dfb0ee5c4e1709171857ced452af0",native_sha256="bd9a336ee1beb5903b500a1fdd34f2800e2ffee95dc381b1f62398398258e830",source_files=len(c["local_inputs"])+1,source_rejections=73,paired_source_rejections=40,paired_source_positives=5,recorded_owner_observations=135,arena_rejections=45,growth_rejections=39,growth_positives=3,reference_cases=43264,geometries=1691,successful_paired_batches=3093,planned_protocol_rejections=139,planned_late_failure_transactions=8,processes=jobs,native_executed=False,Torch_executed=False,HIA_interpreted=False,native_qualification_transferred=False)
 dump(O/"report.json",result);(O/"controller.py").write_bytes(Path(__file__).read_bytes());print(json.dumps(result,sort_keys=True),flush=True)
if __name__=="__main__":main()
