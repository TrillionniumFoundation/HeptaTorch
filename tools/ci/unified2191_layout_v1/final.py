#!/usr/bin/env python3
"""Require every fresh layout gate and both complete cold bindings before artifact upload."""
import argparse,hashlib,json,os,re
from pathlib import Path
def main():
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument("--root",type=Path,required=True);p.add_argument("--output",type=Path,required=True)
 a=p.parse_args();root=a.root.resolve(strict=True)
 def read(name):return json.loads((root/name).read_bytes())
 before=read("cold-pair-before.json");after=read("cold-pair-after.json")
 assert before["status"]==after["status"]=="PASS_COMPLETE_UNIFIED2191_COLD_PAIR"
 assert before["binding"]==after["binding"]
 actual=read("layout/driver-report.json")
 assert actual["status"]=="PASS_UNIFIED2191_CI_LAYOUT_SCOPE" and not actual["failures"]
 assert not actual["input_changes_before"] and not actual["input_changes_after"]
 assert actual["independent_ci_job"] is True
 commit=os.environ["GITHUB_SHA"];assert re.fullmatch("[0-9a-f]{40}",commit)
 assert (root/"qualification-commit.txt").read_text().strip()==actual["ci_commit"]==commit
 private_before=read("private-dependencies-before.json");private_after=read("private-dependencies-after.json")
 assert private_before==private_after and private_before["status"]=="PASS_COMPLETE_REFERENCE_DEPENDENCIES_AND_ACTUAL_IMPORT"
 expected=dict(repeat2004=2004,boundary432=432,expand2814=2814,unfold1800=1800)
 assert all(actual["gates"][name]["cases"]==count for name,count in expected.items())
 assert sum(actual["references"][name]["cases"] for name in
  ("repeat-reference","boundary-reference","expand-reference","unfold-reference"))==6912
 assert actual["gates"]["isolation8"]["cases"]==8 and actual["gates"]["integration36"]["cases"]==36
 assert actual["gates"]["repeat-controls"]["counts"]==dict(protocol_refusals=210,dimension_cap_successes=12,
  dimension_cap_refusals=12,autograd_refusals=26,actual_allocation_failures=6,same_child_recoveries=6)
 replay=actual["expand_complete_owner_storage_replay"]
 assert replay["status"]=="PASS_COMPLETE_OWNER_STORAGE_READBACK"
 assert actual["reference_before"]==actual["reference_after"]
 assert actual["private_inventory_before"]==actual["private_inventory_after"]
 receipts=actual["executions"];assert len(receipts)==15
 for name,r in receipts.items():
  assert r["started"] and r["exit_code"]==0 and r["stdout_EOF"] and r["stderr_EOF"]
  assert not r.get("timed_out") and not r["forced_cleanup"] and not r["cleanup_errors"] and r["stderr_bytes"]==0
  for channel in("stdout","stderr"):
   raw=(root/"layout"/(name+"-execution")/("runner."+channel)).read_bytes()
   assert len(raw)==r[channel+"_bytes"] and hashlib.sha256(raw).hexdigest()==r[channel+"_sha256"]
 q=dict(schema="heptatorch.unified2191.layout-ci.numerical-gates.v1",
  status="PASS_COLD_PAIR_AND_COMPLETE_FRESH_LAYOUT_GATES_PENDING_ARTIFACT",
  workflow_commit=os.environ.get("GITHUB_SHA"),runtime_native_sha256=before["runtime_native_sha256"],
  runtime_source_sha256=before["runtime_source_sha256"],source_files=491,cold_builds=2,
  artifacts_per_build=527,final_compile_link_processes=82,final_original_compile_streams=164,
  native_matrix_cases=7050,fresh_actual_torch_cases=6912,isolation_cases=8,integration_cases=36,
  complete_outer_processes=15,complete_outer_streams=30,private_files=actual["private_installation_files_unchanged"],
  full_owner_replay=replay,official_workflow_success_verified=False,artifact_finalization_pending=True,
  original35_cases_added=0,cross_family_mixed_graph_qualified=False,full_pytorch_rewrite_complete=False)
 assert not a.output.exists()
 a.output.write_text(json.dumps(q,sort_keys=True,indent=2)+"\n")
 print(json.dumps(q,sort_keys=True))
if __name__=="__main__":main()
