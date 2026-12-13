#!/usr/bin/env python3
"""Complete same1457 opcode158 source/actual-reference/recorded-Owner controls; no native."""
from pathlib import Path
import hashlib,json,subprocess,sys,time
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");Q=Path("/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_count_nonzero_qualification1457_v1")
O=Path("/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-zero1457-op158-qualification-source-v1");CONTRACT="a6acd8a10478166950aa07484e69ee3fb8c4b5cbccc67fe75dfeb47ac3802e1f"
def need(x,m):
 if not x:raise AssertionError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def dump(p,x):
 with p.open("x")as f:json.dump(x,f,indent=2,sort_keys=True,allow_nan=False);f.write("\n")
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"original Python observer flags")
 PREVIOUS_CONTROLLER_PATH=Path("/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/run-scope-count-nonzero158-full-source-controls-v1.py");PREVIOUS_CONTROLLER_BYTES=PREVIOUS_CONTROLLER_PATH.read_bytes()
 complete_own=Path(__file__).read_bytes();complete_inverse=json.loads(Path(__file__).with_name("run-runtime-zero1457-op158-full-source-controls-v1-derivation.json").read_bytes())
 need(sha(PREVIOUS_CONTROLLER_BYTES)=="e9af6fcfe1dd746df71614e1971faaeb4ea71a1701ee5c2182a8dd2e2e8b1322"and sha(complete_own)==complete_inverse["derived_sha256"],"whole actual previous and new SOURCE controller")
 previous_text=complete_own.decode()
 for e in reversed(complete_inverse["edits"]):
  need(previous_text.count(e["after"])==e["count"],"entire combined SOURCE controller inverse occurrence")
  previous_text=previous_text.replace(e["after"],e["before"])
 need(previous_text.encode()==PREVIOUS_CONTROLLER_BYTES,"complete original operation SOURCE controller recovered")
 reproduced=PREVIOUS_CONTROLLER_BYTES.decode()
 for e in complete_inverse["edits"]:
  need(reproduced.count(e["before"])==e["count"],"entire combined SOURCE controller forward occurrence")
  reproduced=reproduced.replace(e["before"],e["after"])
 need(reproduced.encode()==complete_own,"complete new SOURCE controller independently reproduced")
 preceding_inverse_raw=Path("/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/run-scope-count-nonzero158-full-source-controls-v1-derivation.json").read_bytes()
 need(sha(preceding_inverse_raw)=="8339af1af8e34b8b53d09b66c0352ac95701cabd46863f76e4df5dcf2c023548","whole original158 to155 SOURCE derivation")
 preceding_inverse=json.loads(preceding_inverse_raw);ancestor=(B/"continuation-inputs/run-scope-cumsum155-full-source-controls-v1.py").read_bytes()
 need(sha(ancestor)=="a85393aea997ba59477ff17f3fae334c7d910519c535c7ccd0d9a595ac84cc4d"
      and preceding_inverse["after"]["sha256"]==sha(PREVIOUS_CONTROLLER_BYTES)
      and preceding_inverse["before"]["sha256"]==sha(ancestor),"whole original158 and155 SOURCE origins")
 ancestor_text=PREVIOUS_CONTROLLER_BYTES.decode()
 for e in reversed(preceding_inverse["edits"]):
  need(ancestor_text.count(e["after"])==e["count"],"complete original158 SOURCE inverse occurrence")
  ancestor_text=ancestor_text.replace(e["after"],e["before"])
 need(ancestor_text.encode()==ancestor,"entire original155 SOURCE controller also recovered")
 need(sha((Q/"source-contract.json").read_bytes())==CONTRACT,"exact frozen complete156-source contract")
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
   need(result["negative_count"]==95 and result["inherited_refusal_controls"]==73 and result["added_refusal_controls"]==22 and result["counts"]["cases"]==82274 and result["counts"]["geometries"]==1494 and result["counts"]["success"]==55382 and result["counts"]["rejected"]==26892 and result["planned_protocol_refusals"]==151 and result["planned_late_transactions"]==8,"full None/int/list-axis source/actual-reference controls")
  elif key=="arena":need(result["all_original_135_owner_observations"]==135 and result["negative_controls"]==45,"all actual old Owner source controls")
  else:need(result["synthetic_negative_controls"]==39 and result["synthetic_positive_controls"]==3,"all unchanged growth boundaries")
  print(json.dumps(dict(stage=key,status="PASS",report_sha256=sha((O/key/"report.json").read_bytes()))),flush=True)
 need(sha((Q/"source-contract.json").read_bytes())==CONTRACT,"frozen source unchanged")
 result=dict(status="PASS_COMPLETE_OP158_ON1457_SOURCE_REFERENCE_AND_OBSERVER_CONTROLS_ONLY",contract_sha256=CONTRACT,source_sha256="b4f2174954bd943ad3cbede39a5caa516a794eb810dea760a3681712bcfc64c5",native_sha256="d04effe8f59f6cb36a02b4a285751cf375ff5f267a5fedfb653a862a557b0837",source_files=len(c["local_inputs"])+1,source_rejections=95,inherited_source_rejections=73,new_count_source_rejections=22,recorded_owner_observations=135,arena_rejections=45,growth_rejections=39,growth_positives=3,reference_cases=82274,geometries=1494,planned_protocol_rejections=151,planned_late_failure_transactions=8,processes=jobs,native_executed=False,Torch_executed=False,HIA_interpreted=False,native_qualification_transferred=False)
 dump(O/"report.json",result);(O/"controller.py").write_bytes(Path(__file__).read_bytes());print(json.dumps(result,sort_keys=True),flush=True)
if __name__=="__main__":main()
