#!/usr/bin/env python3
"""The complete four original CELU reference studies, with no case filtering."""
import json,stat
from pathlib import Path
REGISTRY_SHA="31356b155fe0e0e91777217e06009f1056c31bd8a91c072f8f50f621a5aa4d3e"
STUDIES={
 "main":("celu-reference-execution-v1","369b2f26102f7f19659296fcfe78bb459d7631e1d74b66821e97e27c88095782","03abdbd1ac5b81e38374b754398a2d5be7aeddec23c7b1c03111d5d0c2e5809f"),
 "empty":("celu-empty-reference-execution-v1","574987ef9cbf9a6a7616269b37a00159e2a31c348ecd1276ce49646a8d64c713","075d5d047239c96422da7915baf6537b24e872c118aa4e04682c16579106ccea"),
 "reciprocal":("celu-reciprocal-reference-execution-v1","06fdb65d540bc35497edfaacbee15d9971b341606a216d2fd56e51c4d21993ed","a0f34b6c53fe5a23cebc992f84a0da96377c3f2b0b7e1c5ab15c4029ec375b7d"),
 "priority":("celu-error-priority-execution-v1","c6d4edfe50795ea069771a48feaaa7b3c84825598ed54148f7ec57486eea682d","0c4cc365acf3f884e76f5b1e1331eb816c750e2ff831a05af859b655d9f34bb6")}
def read(bind,directory,cases,contract):
 directory=Path(directory).resolve(strict=True)
 registry=json.loads(bind(directory/"study-registry-v2.json",REGISTRY_SHA))
 assert registry["schema"]=="heptatorch.celu.fixed-reference-studies.v2" and registry["native_executed"] is False
 assert registry["native_qualification_granted"] is False and len(registry["studies"])==4
 result={};counts={}
 for name,(folder,report_sha,observations_sha) in STUDIES.items():
  entry=next(x for x in registry["studies"] if x["report_path"]==folder+"/report.json")
  assert entry["report_sha256"]==report_sha
  terminal=json.loads(entry["authoritative_status_tool_result"]["content"][0]["text"])
  assert terminal["state"]=="succeeded" and terminal["exit_code"]==0 and terminal["output_complete"] is True
  assert terminal["output_durable"] is terminal["terminal_publication_confirmed"] is True
  assert terminal["timed_out"] is terminal["cancelled"] is terminal["automatic_retry"] is False
  assert terminal["log_synced"]==dict(stdout=True,stderr=True) and terminal["log_truncated"]==dict(stdout=False,stderr=False)
  assert terminal["log_errors"]==dict(stdout=None,stderr=None)
  root=directory/folder;report=json.loads(bind(root/"report.json",report_sha))
  assert report["schema"]=="heptatorch.celu-fixed-reference.study.v1" and report["cases"]==cases.STUDIES[name][2]
  assert report["source_sha256"]==cases.STUDIES[name][1]
  assert report["observations_sha256"]==observations_sha and report["cases_sha256"]==cases.STUDIES[name][3]
  assert report["native_executed"] is report["numerical_native_qualification"] is False
  assert report["forward_uses_double_reciprocal"] is report["backward_uses_reciprocal_of_F32_alpha"] is True
  custody=report["oracle_custody"]
  assert custody["installed_before_members"]==custody["installed_after_members"]==12567
  assert len(custody["original_eleven_checks"])==11 and all(v is True for v in custody["original_eleven_checks"].values())
  specs=json.loads(bind(root/"cases.json",report["cases_sha256"]))
  observations=json.loads(bind(root/"observations.json",observations_sha))
  assert specs==cases.original_specifications(name) and len(specs)==len(observations)==report["cases"]
  actual_counts={}
  for spec,observed in zip(specs,observations):
   assert observed["specification"]==spec
   key=observed["status"]+":"+observed.get("error",{}).get("phase","complete")
   actual_counts[key]=actual_counts.get(key,0)+1
   if name!="priority":counts[key]=counts.get(key,0)+1
  assert actual_counts==report["observed_counts"]
  if name=="priority":
   assert report["status"]=="PASS_FIXED_REFERENCE_SAVED_VERSION_ERROR_PRIORITY_ONLY"
   assert report["all_twelve_error_priorities_and_post_failure_public_states_checked"] is True
   assert sum(o["observed_priority"]=="saved-input-version" for o in observations)==4
   assert sum(o["observed_priority"]=="checked-backward-coefficient-conversion" for o in observations)==8
   assert all(o["pre_backward"]==o["post_backward"] for o in observations)
  else:
   assert report["status"]=="PASS_COMPLETE_FIXED_REFERENCE_STUDY_ONLY"
   assert report["all_successful_forward_and_backward_words_and_layouts_compared_to_explicit_target_elu_decomposition"] is True
  pins=contract["frozen_reference"]["source_metadata"][name]
  manifest=json.loads(bind(root/"source-input-manifest.json",pins["source-input-manifest.json"]))
  bind(root/"oracle-provenance.json",pins["oracle-provenance.json"])
  for spelling,record in manifest.items():
   snapshot=bind(root/record["snapshot"],record["sha256"])
   original=bind(Path(spelling),record["sha256"])
   assert snapshot==original and len(snapshot)==record["bytes"]
   assert stat.S_IMODE(Path(spelling).stat().st_mode)==record["mode"]
  result[name]=dict(report=report,cases=specs,observations=observations,terminal=terminal,directory=str(root))
 assert counts=={"OBSERVED_SUCCESS:complete":1224,"OBSERVED_REFERENCE_REFUSAL:forward":336,"OBSERVED_REFERENCE_REFUSAL:backward":40}
 assert contract["frozen_reference"]["registry_sha256"]==REGISTRY_SHA
 return dict(studies=result,directory=str(directory),matrix_observed_counts=counts,full_original_cases=1612)
