#!/usr/bin/env python3
"""Complete masked161 three-input source/reference/recorded-Owner controls; no native."""
from pathlib import Path
import hashlib,json,subprocess,sys,time
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");Q=B/"HeptaTorch/tools/current_runtime/tensor_masked_scatter_qualification_v2"
O=B/"masked-scatter1475-legal-proxy-qualification-source-v1";CONTRACT="fba90c7791e18291d984d1cd73346eb36428ad64f5e1f83428726d48433de796"
def need(x,m):
 if not x:raise AssertionError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def dump(p,x):
 with p.open("x")as f:json.dump(x,f,indent=2,sort_keys=True,allow_nan=False);f.write("\n")
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"original Python observer flags")
 need(sha((Q/"source-contract.json").read_bytes())==CONTRACT,"exact frozen complete195-source proxy contract")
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
   need(result["schema"]=="heptatorch.masked-scatter1475.qualification-source-controls.v2"
        and result["status"]=="PASS_COMPLETE_DRIVER_SOURCE_BUILD_REFERENCE_AND_CAPTURE_CONTROLS_ONLY"
        and result["source_contract_sha256"]==CONTRACT
        and result["source_sha256"]=="a79cd671067a8dfcb6f8b5623e7a9c44eb58cd11ef03bd50e40d259cd7a27b1a"
        and result["native_sha256"]=="b9c7bb426d132b72589b9b7367a2dbcf482aebc28c4d90576d61e6c20f65988c"
        and result["negative_count"]==700 and result["inherited_generic_refusal_controls"]==59
        and result["additional_masked_scatter_refusal_controls"]==526
        and result["control_sections"]=={"inherited_snapshot_wire_authority_input":59,
          "complete_source_pagination":82,"command_specification":12,"exception_mapping":30,
          "complete_reference_lifetimes":348,"six_dtype_query_metadata":54,"legal_mutation_proxy":115}
        and result["six_dtype_metadata_positive_controls"]==6
        and result["counts"]=={"cases":38472,"groups":1603,"success":30464,"rejected":8008,
          "success_batches":1507,"rejection_batches":8008,"metadata_snapshots":1114288,
          "input_public_references":112022,"raw_bool_characterization_cases":3136}
        and result["reference_exception_counts"]=={"RuntimeError":8008}
        and result["reference_status_counts"]=={"2":7888,"7":120}
        and result["exception_status_map"]=={"mask_dtype":7,"broadcast":2,"source_short":2,
          "source_dtype":2,"canonical_stride_overflow":2}
        and result["actual_reference_snapshot_count"]==1114288
        and result["planned_native_snapshot_comparisons"]==1382024
        and result["preserved_original_native_snapshot_comparisons"]==1260168
        and result["additional_proxy_snapshot_comparisons"]==121856
        and result["additional_mutation_proxy_refusal_controls"]==115
        and result["proxy_plan_cases"]==30464
        and result["proxy_source_controls"]["negative_count"]==115
        and result["proxy_source_controls"]["positive_requests_count"]==9
        and result["proxy_source_controls"]["positive_reference_row_transitions"]==4
        and result["proxy_source_controls"]["actual_reference_successes"]==30464
        and result["proxy_source_controls"]["actual_Storage_Version_lifetime_qualified"]is False
        and result["planned_native_snapshots_are_actual_results"]is False
        and result["planned_protocol_refusals"]==85 and result["planned_late_transactions"]==8
        and result["late_failures_included_in_protocol_total"]is True
        and result["protocol_plan_is_not_native_or_Owner_evidence"]is True
        and result["masked160_Run_complete_unchanged"]is True
        and result["original_Run_complete_inverse"]is True
        and result["complete_six_dtype_and_Version_metadata_body_inverse"]is True
        and result["original_build_admission_complete_inverse"]is True
        and result["reference_complete_sources_unchanged"]is True
        and result["all_inputs_unchanged"]is True
        and result["native_executed"]is False and result["Torch_executed"]is False
        and result["interpreter_used"]is False and result["native_qualification_transferred"]is False
        and len(c["local_inputs"])+1==195,"complete three-input source/reference/counts and unchanged observer controls")
  elif key=="arena":need(result["all_original_135_owner_observations"]==135 and result["negative_controls"]==45,"all actual old Owner source controls")
  else:need(result["synthetic_negative_controls"]==39 and result["synthetic_positive_controls"]==3,"all unchanged growth boundaries")
  print(json.dumps(dict(stage=key,status="PASS",report_sha256=sha((O/key/"report.json").read_bytes()))),flush=True)
 need(sha((Q/"source-contract.json").read_bytes())==CONTRACT,"frozen source unchanged")
 result=dict(status="PASS_COMPLETE_MASKED_SCATTER161_LEGAL_PROXY_SOURCE_REFERENCE_AND_OBSERVER_CONTROLS_ONLY",
  contract_sha256=CONTRACT,
  source_sha256="a79cd671067a8dfcb6f8b5623e7a9c44eb58cd11ef03bd50e40d259cd7a27b1a",
  native_sha256="b9c7bb426d132b72589b9b7367a2dbcf482aebc28c4d90576d61e6c20f65988c",
  source_files=len(c["local_inputs"])+1,source_rejections=700,inherited_generic_source_rejections=59,
  additional_mutation_proxy_source_rejections=115,original585_controls_preserved=True,
  new_masked_scatter_source_rejections=526,recorded_owner_observations=135,arena_rejections=45,
  growth_rejections=39,growth_positives=3,reference_cases=38472,case_groups=1603,
  reference_successes=30464,reference_refusals=8008,metadata_snapshots=1114288,
  planned_native_snapshot_comparisons=1382024,planned_native_snapshots_are_actual_results=False,
  preserved_original_snapshot_comparisons=1260168,additional_proxy_snapshot_comparisons=121856,
  input_public_references=112022,raw_bool_characterization_cases=3136,
  reference_exception_counts={"RuntimeError":8008},reference_status_counts={"2":7888,"7":120},
  successful_batches=1507,rejection_batches=8008,planned_protocol_rejections=85,
  planned_late_failure_transactions=8,late_failures_included_in_protocol_total=True,
  processes=jobs,native_executed=False,Torch_executed=False,HIA_interpreted=False,
  native_qualification_transferred=False)
 dump(O/"report.json",result);(O/"controller.py").write_bytes(Path(__file__).read_bytes());print(json.dumps(result,sort_keys=True),flush=True)
if __name__=="__main__":main()
