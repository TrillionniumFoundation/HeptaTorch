"""Read all48 real Torch observations and both complete physical Oracle custody phases."""
import gzip,json,sys
from pathlib import Path
import binding,cases
OUTER=dict(bytes=5436,sha256="bbb9be4b740a0b9369da67d415ed5b2b3323e135d06d5ad133c4898736a377f8")
REPORT=dict(bytes=6053,sha256="045d92737a5a57b256eda68c430b896a4b83fa8c49de743b223bacdc3ca1be26")
OBSERVATIONS=dict(bytes=7629,sha256="7bee30fd50c55a38cd33935ccb474aa7a1fa30f811d581761e331dd3557eddda")
def read_reference(path):
 root=Path(path).resolve(strict=True);before=binding.tree(root)
 outer=json.loads(binding.read(root/"report.json",OUTER))
 report=json.loads(binding.read(root/"reference/report.json",REPORT))
 compressed=binding.read(root/"reference/observations.jsonl.gz",OBSERVATIONS)
 binding.need(outer["status"]=="PASS_FRESH48_EMPTY_SGD_REFERENCE_AND_COMPLETE_ORACLE_CUSTODY"
  and [outer[k] for k in ("actual_cases","actual_events","actual_backwards","actual_errors")]==[48,144,0,0]
  and outer["complete_original_Oracle_inputs_unchanged"] and outer["all_producers_unchanged"],"whole actual physical reference capture")
 binding.need(report["status"]=="PASS_ACTUAL_PINNED_TORCH_REFERENCE"
  and [report[k] for k in ("cases","calls","success_calls","error_calls")]==[48,144,144,0]
  and report["torch_executed"] and not report["native_executed"]
  and report["observations_sha256"]==OBSERVATIONS["sha256"],"whole independent actual reference")
 samples=cases.cases()
 binding.need(report["cases_sha256"]==cases.digest(samples),"entire exact literal input population")
 decoded=gzip.decompress(compressed);lines=decoded.splitlines()
 binding.need(len(lines)==48 and decoded.endswith(b"\n"),"all48 complete actual observations")
 rows=[json.loads(line) for line in lines];model=binding.original_model()
 for sample,row in zip(samples,rows):
  binding.need(row["id"]==sample["id"] and row["input_sha256"]==cases.digest(sample)
   and row["calls"]==row["actual_sgd_calls"]==3 and row["actual_Torch_executed"] and not row["native_executed"]
   and not row["expected_values_versions_layouts_calculated_by_host"],"actual case identity and three real SGD calls")
  initial=row["initial"]
  binding.need(initial["gradient"] is None and initial["alias_gradient"] is None,"both actual gradients absent")
  for name in ("parameter","alias"):model.reference_value(initial[name])
  parameter,alias=initial["parameter"],initial["alias"];recipe,snapshot=sample["recipe"],parameter["snapshot"]
  binding.need(all(snapshot[k]==recipe[k] for k in ("shape","strides","offset","physical_hex"))
   and parameter["identity"]["requires_grad"]==sample["requires_grad"],"literal complete input")
  binding.need(alias["identity"]["storage_impl"]==parameter["identity"]["storage_impl"]
   and alias["identity"]["tensor_impl"]!=parameter["identity"]["tensor_impl"]
   and not alias["identity"]["requires_grad"] and alias["snapshot"]==parameter["snapshot"],"whole actual detached shared-storage alias")
  binding.need(len(row["results"])==3,"complete per-case event population")
  for action,event in zip(sample["actions"],row["results"]):
   binding.need(event["action"]==action and event["status"]=="success" and event["native_status"]==0
    and event["returned_none"] and event["optimizer_state_empty"] and event["before"]==event["after"]==initial,
    "every actual no-op preserves every field")
  binding.need(row["alias_after_parameter_release"]==alias,"complete alias survives parameter release")
 physical=[json.loads(binding.read(root/("oracle-"+phase)/"report.json")) for phase in ("before","after")]
 for phase in physical:
  binding.need(phase["status"]=="PASS_ORIGINAL_ELEVEN_ALL12567_CURRENT_MEMBERS_AND_COMPLETE_PROCESS_CUSTODY"
   and phase["complete_installed_members"]==12567 and phase["original_wheel_members"]==13337
   and phase["all_inputs_unchanged"] and phase["Torch_imports"]==0,"complete original eleven checks, wheel and installation custody")
 for key in ("loaded_members","whole_wheel","inputs","original_eleven_checks","original_installation_report","actual_dependency_metadata_effects"):
  binding.need(physical[0][key]==physical[1][key],"all original Oracle physical inputs before/after: "+key)
 binding.need(report["loaded_members_before"]==report["loaded_members_after"]==physical[0]["loaded_members"],"same actual full fixed Oracle members")
 for name,digest in report["source_files"].items():
  binding.read(binding.ROOT/name,digest);binding.read(root/"reference/producer"/name,digest)
 for label,process in outer["processes"].items():
  binding.need(process["started"] and process["exit_code"]==0 and process["stdout_EOF"]
   and process["stderr_EOF"] and process["stderr_bytes"]==0 and not process["forced_cleanup"]
   and not any(process.get(k) for k in ("error","execution_error","timed_out","resource_violation","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup")),
   "all original reference process predicates: "+label)
  binding.need(binding.read(root/"processes"/label/"runner.stderr")==b"","complete actual empty stderr")
 binding.need(before==binding.tree(root),"entire raw reference tree unchanged")
 binding.need("torch" not in sys.modules and "numpy" not in sys.modules,"pure reference reader imports no Torch or NumPy")
 return samples,rows,dict(outer=OUTER,report=REPORT,observations=OBSERVATIONS,all_files=before,cases=48,actual_sgd_calls=144,
  complete_original_eleven_checks=True,complete_before_after_Oracle_members=True,no_actual_reference_recapture=True)
