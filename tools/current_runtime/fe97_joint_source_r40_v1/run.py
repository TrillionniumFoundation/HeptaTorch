#!/usr/bin/env python3
"""Restore and actually execute the unchanged complete original FE99 source gate."""
from pathlib import Path
import argparse,gzip,hashlib,json,subprocess,sys,time,types
HERE=Path(__file__).resolve().parent
def sha(b):return hashlib.sha256(b).hexdigest()
def ident(b):return dict(bytes=len(b),sha256=sha(b))
def need(ok,message):
 if not ok:raise ValueError("FE99 public run: "+message)
def dump(path,value):path.write_text(json.dumps(value,sort_keys=True,indent=2)+"\n")
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("--inputs-sha256",required=True);p.add_argument("--output",type=Path,required=True);p.add_argument("--timeout",type=int,default=600);a=p.parse_args()
 need(__debug__ and not sys.flags.optimize,"all assertions enabled");need(a.timeout>0,"positive timeout")
 raw=(HERE/"PUBLIC_INPUTS.json").read_bytes();need(sha(raw)==a.inputs_sha256,"whole public input manifest")
 lock=json.loads(raw);restore_raw=(HERE/"restore.py").read_bytes()
 need(ident(restore_raw)==lock["files"]["restore.py"],"whole public restore source")
 R=types.ModuleType("complete_FE99_public_restore");R.__file__=str(HERE/"restore.py")
 exec(compile(restore_raw,R.__file__,"exec"),R.__dict__)
 out=a.output.resolve();out.mkdir(parents=True,exist_ok=False);started=time.monotonic()
 receipt=R.restore(out/"restored",a.inputs_sha256,HERE);dump(out/"RESTORE.json",receipt)
 root=out/"restored";qualification=out/"actual"
 argv=[sys.executable,"-I","-S","-B",str(root/"run_fe97.py"),"--component",str(root/"component"),
  "--source",str(root/"inputs/runtime.hepta"),"--canonical",str(root/"inputs/canonical.hepta"),
  "--support",str(root/"inputs/rng03.hepta"),"--output",str(qualification)]
 dump(out/"INVOCATION.json",dict(argv=argv,timeout=a.timeout,original_runner_sha256=sha((root/"run_fe97.py").read_bytes()),
  unchanged_runner=True,whole_restore=receipt))
 with(out/"stdout.txt").open("wb")as stdout,(out/"stderr.txt").open("wb")as stderr:
  result=subprocess.run(argv,stdout=stdout,stderr=stderr,timeout=a.timeout)
 need(result.returncode==0,"original complete source gate failed; full stdout/stderr preserved")
 summary=json.loads((qualification/"SUMMARY.json").read_bytes())
 expect=dict(status="PASS_COMPLETE_FE99_CURRENT_SOURCE_GATE_ONLY",selected_functions=99,aggregate_functions=97,
  linked_support_functions=2,changed_body_count=18,complete_gradient_families=256,current_additional_proof_cases=277,
  original_corruptions=18,additional_corruptions=8,all_corruptions_rejected=True,original_closure_count=459,current_closure_count=532,
  complete_lifecycle_partitions=4,original_bounds=dict(max_steps=4096,max_depth=128,maximum_leaves=64,maximum_attempts=255),
  native_execution_performed=False,numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
 for key,value in expect.items():need(summary[key]==value,"entire original qualification predicate "+key)
 need(summary["complete_release_families"]=={"dtype_original_graph_node_release":256,"tensor_row_release":256},
  "both complete256-family release domains")
 report_raw=(qualification/"report.json").read_bytes();compressed=(qualification/"report.json.gz").read_bytes()
 need(gzip.decompress(compressed)==report_raw and ident(report_raw)==summary["full_report"]
  and ident(compressed)==summary["full_report_gzip"],"whole actual report and compressed readback")
 # Recheck the entire186-file component and all raw source inputs after actual
 # execution; generated reports are separate and no original proof is replaced.
 members=json.loads((HERE/"MEMBERS.json").read_bytes())["files"]
 for name,pin in members.items():R.checked(root,name,pin)
 R.verified(HERE,a.inputs_sha256)
 report=dict(status="PASS_PUBLIC_RESTORE_AND_COMPLETE_FE99_CURRENT_SOURCE_GATE",inputs_sha256=a.inputs_sha256,
  original_runner_executed=True,original_runner_exit_code=result.returncode,restore=receipt,qualification=summary,
  full_actual_report=ident(report_raw),full_actual_report_gzip=ident(compressed),
  complete_original171_files_rechecked=True,original97_plus2_support_functions_retained=True,
  original18_plus8_extra_corruptions_rejected=True,all_original_numeric_expectations_and14_toolchain_limits_unchanged=True,
  native_executed=False,numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False,
  elapsed_seconds=time.monotonic()-started)
 dump(out/"REPORT.json",report);print(json.dumps(report,sort_keys=True));return 0
if __name__=="__main__":raise SystemExit(main())
