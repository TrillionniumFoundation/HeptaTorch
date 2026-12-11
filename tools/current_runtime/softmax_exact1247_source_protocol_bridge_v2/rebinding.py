#!/usr/bin/env python3
"""Complete immediate byte inverse for the separately authorized SOURCE recovery."""
import json
from pathlib import Path
OLD_DIRECTORY=Path("/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/softmax_exact1247_source_protocol_bridge_v1")
OLD_JOB="1a2654939e4-10ced-9428"
NEW_JOB="1a2658f0f51-10ced-9794"
NEW_CONTROLLER=Path("/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/run-softmax-exact1247-source-recovery-v1.py")
NEW_CONTROLLER_SHA="a887d384147ce852a9fa707ecba2f38459dc6dda795aca4c3607d3532a6b83d0"
NEW_OUTPUT=Path("/home/qq/heptatorch-work/20261210-96be4b2d/softmax-exact1247-source-v2/recovery-v1")
ORIGINALS={"project.py":{"bytes":10428,"sha256":"b06f215aaac09c2140fa67fc1562cbad83c7645c49a4d3b43aed68b1c0ef7fc8"},"completion.py":{"bytes":9202,"sha256":"6731a7a160f8c8c69b072f00552385675cc9a5f60f705da23847adafa9ad4929"},"adapter_controls.py":{"bytes":6008,"sha256":"859098c07fdbad80608b4b3a22e230ffcb310c40afcf2ef000cb2da27723ecf6"},"seal.py":{"bytes":3393,"sha256":"6d9e2278e1efe5615d173f677166edda75b95d5deef57fcfec2b641c65d5926d"},"README.md":{"bytes":2639,"sha256":"4a46404a954a0dfb441affa919d2f138c6068bdd466740c4e3d4f3a514cea342"},"origin/project.py":{"bytes":5796,"sha256":"c0be18ed46dd106b636439af1fd604df9c046da327bd5fe7aefafbe0a5ea9aba"},"origin/adapter_controls.py":{"bytes":3792,"sha256":"63663f01d373740494a085f2866b0d66dd1a3973ddbc9e8bb459a3161fd2d162"},"derivation.json":{"bytes":28201,"sha256":"47774ada7d07f009f625881484b5278f490986825932490dd7c395390b369a04"}}
def check(p):
 raw=p.read(p.HERE/"source-rebinding.json");value=json.loads(raw)
 p.need(type(value)is dict and set(value)=={"schema","old_directory","old_job_id","new_job_id","new_controller","new_controller_sha256","new_output","source_sha256","functions","files","old_unknown_result_used","native_executed","numerical_qualification_transferred"},"complete explicit source-recovery declaration")
 p.need(value["schema"]=="heptatorch.exact1247.complete-source-recovery-rebinding.v2"
  and value["old_directory"]==str(OLD_DIRECTORY)and value["old_job_id"]==OLD_JOB
  and value["new_job_id"]==p.SOURCE_JOB==NEW_JOB
  and value["new_controller"]==str(p.CONTROLLER)==str(NEW_CONTROLLER)
  and value["new_controller_sha256"]==p.CONTROLLER_SHA==NEW_CONTROLLER_SHA
  and value["new_output"]==str(p.SOURCE_OUT)==str(NEW_OUTPUT)
  and value["source_sha256"]==p.SOURCE and type(value["functions"])is int and value["functions"]==p.FUNCTIONS==1247,"separate exact real recovery job and unchanged mathematical source")
 p.need(value["old_unknown_result_used"]is value["native_executed"]is value["numerical_qualification_transferred"]is False,"an old unknown SOURCE cannot grant completion")
 p.need(type(value["files"])is dict and set(value["files"])==set(ORIGINALS),"all eight original prepared bridge roles")
 changes=0
 for name,fixed in ORIGINALS.items():
  row=value["files"][name]
  p.need(type(row)is dict and set(row)=={"original_sha256","original_bytes","derived_sha256","derived_bytes","edits"}
   and row["original_sha256"]==fixed["sha256"]and row["original_bytes"]==fixed["bytes"],"whole fixed original bridge file "+name)
  original=p.read(p.HERE/"previous9428"/name,row["original_sha256"])
  derived=p.read(p.HERE/name,row["derived_sha256"])
  p.need(len(original)==row["original_bytes"]and len(derived)==row["derived_bytes"]and type(row["edits"])is list,"complete original and derived byte lengths")
  text=derived.decode()
  for edit in reversed(row["edits"]):
   p.need(type(edit)is dict and set(edit)=={"before","after","count"}and type(edit["count"])is int and edit["count"]>0
    and type(edit["before"])is str and type(edit["after"])is str and edit["before"] and edit["after"]and text.count(edit["after"])==edit["count"],"every whole explicit rebinding inverse anchor")
   text=text.replace(edit["after"],edit["before"],edit["count"]);changes+=1
  p.need(text.encode()==original,"entire prepared SOURCE9428 file restored without any old completion credit")
 return dict(status="PASS_COMPLETE8_PREPARED_BRIDGE_SOURCE_REBINDING_ONLY",files=8,inverse_edits=changes,
  old_source_job_id=OLD_JOB,new_source_job_id=NEW_JOB,old_unknown_result_used=False,
  actual_source_completion_admitted=False,native_executed=False,numerical_qualification_transferred=False)
