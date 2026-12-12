#!/usr/bin/env python3
"""Complete cumsum155 producer source/actual-reference/recorded-Owner controls; no native."""
from pathlib import Path
import hashlib,json,subprocess,sys,time
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");Q=B/"HeptaTorch/tools/current_runtime/rankn_i64_cumsum_qualification_v1"
O=B/"rankn-i64-cumsum1431-qualification-source-v1";CONTRACT="1a059a84f6105a6a6861cc7a428ebb23286c92b274e783a592d574b8612dff25"
def need(x,m):
 if not x:raise AssertionError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def dump(p,x):
 with p.open("x")as f:json.dump(x,f,indent=2,sort_keys=True,allow_nan=False);f.write("\n")
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"original Python observer flags")
 need(sha((Q/"source-contract.json").read_bytes())==CONTRACT,"exact frozen complete133-source contract")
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
   need(result["negative_count"]==73 and result["counts"]["cases"]==21422 and result["counts"]["geometries"]==1666 and result["counts"]["success"]==14758 and result["counts"]["rejected"]==6664 and result["planned_protocol_refusals"]==140 and result["planned_late_transactions"]==8,"full required-axis source/actual-reference controls")
  elif key=="arena":need(result["all_original_135_owner_observations"]==135 and result["negative_controls"]==45,"all actual old Owner source controls")
  else:need(result["synthetic_negative_controls"]==39 and result["synthetic_positive_controls"]==3,"all unchanged growth boundaries")
  print(json.dumps(dict(stage=key,status="PASS",report_sha256=sha((O/key/"report.json").read_bytes()))),flush=True)
 need(sha((Q/"source-contract.json").read_bytes())==CONTRACT,"frozen source unchanged")
 result=dict(status="PASS_COMPLETE_CUMSUM155_SOURCE_REFERENCE_AND_OBSERVER_CONTROLS_ONLY",contract_sha256=CONTRACT,source_sha256="64fc2b62ff5d0057be6b5718b62fc72faad097876ad5f41fcdd6adb34823034a",native_sha256="380feee2d87cc256b748b2504f0a13447572feeb40013a74618a170531168502",source_files=len(c["local_inputs"])+1,source_rejections=73,recorded_owner_observations=135,arena_rejections=45,growth_rejections=39,growth_positives=3,reference_cases=21422,geometries=1666,planned_protocol_rejections=140,planned_late_failure_transactions=8,processes=jobs,native_executed=False,Torch_executed=False,HIA_interpreted=False,native_qualification_transferred=False)
 dump(O/"report.json",result);(O/"controller.py").write_bytes(Path(__file__).read_bytes());print(json.dumps(result,sort_keys=True),flush=True)
if __name__=="__main__":main()
