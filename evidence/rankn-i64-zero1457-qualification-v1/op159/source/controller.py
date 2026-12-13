#!/usr/bin/env python3
"""Complete same1457 opcode159 source/actual-reference/recorded-Owner controls; no native."""
from pathlib import Path
import hashlib,json,subprocess,sys,time
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");Q=Path("/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_nonzero_qualification1457_v1")
O=Path("/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-zero1457-op159-qualification-source-v1");CONTRACT="2967305e4ce61ca619fd344f91183ee4cc1c09e72e906f3df69747a5e88c7714"
def need(x,m):
 if not x:raise AssertionError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def dump(p,x):
 with p.open("x")as f:json.dump(x,f,indent=2,sort_keys=True,allow_nan=False);f.write("\n")
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"original Python observer flags")
 PREVIOUS_CONTROLLER_PATH=Path("/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/run-runtime-nonzero159-full-source-controls-v1.py");PREVIOUS_CONTROLLER_BYTES=PREVIOUS_CONTROLLER_PATH.read_bytes()
 complete_own=Path(__file__).read_bytes();complete_inverse=json.loads(Path(__file__).with_name("run-runtime-zero1457-op159-full-source-controls-v1-derivation.json").read_bytes())
 need(sha(PREVIOUS_CONTROLLER_BYTES)=="126668d8726e3acba1c453c20f236f94e941e1afd39a395decdbbd7a94da1d32"and sha(complete_own)==complete_inverse["derived_sha256"],"whole actual previous and new SOURCE controller")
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
 inverse_path=PREVIOUS_CONTROLLER_PATH.with_name("run-runtime-nonzero159-full-source-controls-v1-derivation.json")
 inverse=json.loads(inverse_path.read_bytes());own=PREVIOUS_CONTROLLER_BYTES;restored=own.decode()
 original_path=B/"continuation-inputs/run-runtime-cumprod156-full-source-controls-v1.py";original=original_path.read_bytes()
 need(sha(original)=="6d345c0ffc8d453f515c04e18db8469c5b3273e700fd18bda026d3df2df7c99d"and sha(own)==inverse["derived_sha256"],"whole original/new source controller pins")
 for edit in reversed(inverse["edits"]):
  need(restored.count(edit["after"])==edit["count"],"whole source controller inverse occurrence");restored=restored.replace(edit["after"],edit["before"])
 need(restored.encode()==original,"entire original source controller recovered")
 inherited_path=original_path.with_name("run-runtime-cumprod156-full-source-controls-v1-derivation.json")
 inherited_bytes=inherited_path.read_bytes()
 need(sha(inherited_bytes)=="124d053d708f9e9d1c6bbb5a80940c667515c2f17056f6338bc1bcce61cdd3e2","complete inherited156 controller derivation")
 inherited=json.loads(inherited_bytes);ancestor=(B/"continuation-inputs/run-scope-cumsum155-full-source-controls-v1.py").read_bytes();restored_ancestor=original.decode()
 need(sha(ancestor)=="a85393aea997ba59477ff17f3fae334c7d910519c535c7ccd0d9a595ac84cc4d"and inherited["derived_sha256"]==sha(original),"full155/156 actual source-controller origins")
 for e in reversed(inherited["edits"]):
  need(restored_ancestor.count(e["after"])==e["count"],"complete inherited156 inverse occurrence");restored_ancestor=restored_ancestor.replace(e["after"],e["before"])
 need(restored_ancestor.encode()==ancestor,"complete original155 source controller also recovered")
 need(sha((Q/"source-contract.json").read_bytes())==CONTRACT,"exact frozen complete171-source contract")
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
   need(result["negative_count"]==73 and result["counts"]==dict(cases=6756,geometries=6756,success=6756,rejected=0,success_batches=6756,rejection_batches=0,metadata_snapshots=20268) and result["planned_protocol_refusals"]==59 and result["planned_late_transactions"]==8 and result["late_failures_included_in_protocol_refusals"]is True and result["reference_exception_counts"]=={} and result["exception_status_map"]=={} and result["unclassified_reference_exception_hardstop"]is True,"full measured nonzero source/actual-reference controls")
  elif key=="arena":need(result["all_original_135_owner_observations"]==135 and result["negative_controls"]==45,"all actual old Owner source controls")
  else:need(result["synthetic_negative_controls"]==39 and result["synthetic_positive_controls"]==3,"all unchanged growth boundaries")
  print(json.dumps(dict(stage=key,status="PASS",report_sha256=sha((O/key/"report.json").read_bytes()))),flush=True)
 need(sha((Q/"source-contract.json").read_bytes())==CONTRACT,"frozen source unchanged")
 result=dict(status="PASS_COMPLETE_OP159_ON1457_SOURCE_REFERENCE_AND_OBSERVER_CONTROLS_ONLY",contract_sha256=CONTRACT,source_sha256="b4f2174954bd943ad3cbede39a5caa516a794eb810dea760a3681712bcfc64c5",native_sha256="d04effe8f59f6cb36a02b4a285751cf375ff5f267a5fedfb653a862a557b0837",source_files=len(c["local_inputs"])+1,source_rejections=73,recorded_owner_observations=135,arena_rejections=45,growth_rejections=39,growth_positives=3,reference_cases=6756,geometries=6756,success=6756,rejected=0,successful_batches=6756,metadata_snapshots=20268,planned_protocol_rejections=59,planned_late_failure_transactions=8,late_failures_included_in_protocol_refusals=True,processes=jobs,native_executed=False,Torch_executed=False,HIA_interpreted=False,native_qualification_transferred=False)
 dump(O/"report.json",result);(O/"controller.py").write_bytes(Path(__file__).read_bytes());print(json.dumps(result,sort_keys=True),flush=True)
if __name__=="__main__":main()
