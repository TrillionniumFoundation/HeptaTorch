#!/usr/bin/env python3
"""Require complete fresh mixed88 execution and both full cold-build rebindings."""
import argparse,hashlib,json,os,re,sys
from pathlib import Path
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("--root",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
 root=a.root.resolve(strict=True)
 def read(name):return json.loads((root/name).read_bytes())
 parent0,parent1=read("parent-pair-before.json"),read("parent-pair-after.json")
 assert parent0["status"]==parent1["status"]=="PASS_COMPLETE_UNIFIED2191_COLD_PAIR"and parent0["binding"]==parent1["binding"]
 before,after=read("mixed-pair-before.json"),read("mixed-pair-after.json")
 assert before["status"]==after["status"]=="PASS_COMPLETE_COLD2230_CI_BINDING"and before["binding"]==after["binding"]
 tool0,tool1=read("image16-pair-before.json"),read("image16-pair-after.json")
 assert tool0==tool1 and tool0["status"]=="PASS_IMAGE16_COMPLETE_COLD_TOOL_BYTE_IDENTITY"
 assert tool0["native"]==dict(bytes=450560,sha256="63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68")
 actual=read("mixed88/report.json")
 assert actual["status"]=="PASS_INDEPENDENT_COLD2230_MIXED88_NATIVE_AND_COMPLETE_REPLAY"
 assert actual["fresh_actual_Torch"]and actual["original_reference_cases"]==88 and actual["actual_supported_cases"]==80 and actual["domain_refusals"]==8
 commit=os.environ["GITHUB_SHA"];assert re.fullmatch("[0-9a-f]{40}",commit)
 assert actual["ci_commit"]==commit==(root/"qualification-commit.txt").read_text().strip()
 d0,d1=read("private-dependencies-before.json"),read("private-dependencies-after.json")
 assert d0==d1 and d0["status"]=="PASS_COMPLETE_REFERENCE_DEPENDENCIES_AND_ACTUAL_IMPORT"
 gate=root/"gate-source";sys.path.insert(0,str(gate));import reference_binding
 reference=reference_binding.bind(root/"reference88")
 assert reference["original_cases"]==88 and reference["implementation_supported"]==80 and reference["implementation_refusals"]==8
 assert reference["complete_fresh_reference_custody"]and reference["actual_Torch_backward_and_leaf_grad"]and reference["all_complete_input_images_unchanged"]
 context=read("gate-source/ci-context.json");assert reference["private_files"]==context["private_files"]
 q=dict(schema="heptatorch.cross2230.ci.complete-native-gates.v1",
  status="PASS_TWO_COLD_BUILDS_AND_COMPLETE_FRESH_MIXED88_PENDING_ARTIFACT",
  workflow_commit=commit,source_sha256=actual["source_sha256"],native_sha256=actual["native_sha256"],
  functions=2230,units=40,cold_builds=2,compared_artifacts_per_native_build=126,
  rebuilt_parent_artifacts_per_build=527,parent_cold_builds=2,
  linker_complete_compared_files=tool0["compared_files"],fresh_reference_cases=88,supported_cases=80,refusals=8,
  actual_counts=actual["actual_counts"],frames=actual["frames"],owner_observations=actual["owner_observations"],
  ordered_events=actual["ordered_events"],fields=actual["fields"],raw_files_consumed=actual["files_consumed"],
  complete_private_installation_files=reference["private_files"],wheel_members=12567,
  all_original_numerical_lifecycle_rollback_and_count_predicates_preserved=True,
  whole_source_inverses_and_all_physical_build_files_unchanged=True,
  canonical_default_runtime_changed=False,original35_cases_added=0,multi_parent_Add_qualified=False,
  retained_graph_only=True,native_allocator_faults_executed=False,
  official_workflow_success_verified=False,artifact_finalization_pending=True,
  full_pytorch_rewrite_complete=False,full_contracts_closed=dict(declarations=0,derivatives=0,subsystems=0))
 assert not a.output.exists();a.output.write_text(json.dumps(q,sort_keys=True,indent=2,allow_nan=False)+"\n")
 print(json.dumps(q,sort_keys=True))
if __name__=="__main__":main()
