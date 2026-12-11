#!/usr/bin/env python3
"""Original fixed36 actual reference, complete source snapshots and original H authority."""
import json,stat
from pathlib import Path
BASE=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
ORIGINAL=BASE/"softmax-normalization-axis-reference-v1"
AUTH=BASE/"softmax-axis36-native-draft-v1/original-reference-authority-v1"
OBSERVATIONS="cd82dae641277b6d6ce195a89c229e33d75f54a5f47270c2bd9ea542be0934d0"
REPORT="11dbd23b492189313cd51b31761fd0a2ecd82bc13f4b638226015b20d63ace9c"
MANIFEST="6b50cff88ffe1e13ee3ab4cec65413047a207799159a53bb8e131b0799a1cc75"
CASES="4cce630263ce774682edf22632ceb1949ac2f2640754780faa35dc03407c6546"
def need(value,message):
 if not value:raise AssertionError(message)
def read(bind,contract,gate):
 for spelling,row in contract["reference_inputs"].items():
  path=Path(spelling);raw=bind(path,row["sha256"])
  need(len(raw)==row["bytes"] and stat.S_IMODE(path.stat().st_mode)==row["mode"],"entire original reference file and physical mode")
 terminal=json.loads(bind(AUTH/"authoritative-terminal.json","4a5035a4ac86720737c071f7c9c95bf67ef269a18e6a210147707019c99c9343"))
 output=json.loads(bind(AUTH/"authoritative-output.json","7c23438a54370ac67be42cab0e4f4fc651dc89bb0ef5bb9ddba0e711a00ff34a"))
 need(terminal["job_id"]==output["job_id"]=="1a264f5d2ec-10ced-8db8" and
  terminal["state"]=="succeeded" and terminal["exit_code"]==0,"actual original reference8db8 completed")
 for name in("output_complete","output_durable","terminal_publication_confirmed"):need(terminal[name]is True,"complete original authority "+name)
 need(terminal["timed_out"]is terminal["cancelled"]is False and
  terminal["log_errors"]==dict(stdout=None,stderr=None) and
  terminal["log_synced"]==dict(stdout=True,stderr=True) and
  terminal["log_truncated"]==dict(stdout=False,stderr=False),"durable complete original reference streams")
 for channel in("stdout","stderr"):
  row=output[channel];raw=bytes.fromhex(row["bytes_hex"])
  need(row["offset"]==0 and row["eof"]is True and row["size"]==row["next_offset"]==len(raw) and
   row["text"].encode()==raw and terminal["log_bytes"][channel]==dict(seen=len(raw),stored=len(raw)),
   "complete original reference "+channel)
 need(output["stderr"]["size"]==0,"original reference stderr empty")
 report=json.loads(bind(ORIGINAL/"report.json",REPORT))
 need(json.loads(output["stdout"]["text"].splitlines()[-1])==report,"original task actually emitted the entire original reference report")
 need(report["status"]=="PASS_FIXED36_ADDITIONAL_AXIS_REFERENCE_ONLY" and report["cases"]==36 and
  report["native_executed"]is report["compiler_executed"]is False and
  report["source_binding_only"]is report["original1576_40_110_unchanged"]is True and
  report["source_sha256"]=="da2a9974906d5ffb55d370ad96796ab2a11c53c12420ced7e8693f4e53ef34c9" and
  report["observations_sha256"]==OBSERVATIONS and report["source_manifest_sha256"]==MANIFEST and
  report["actual_same_values_and_inner1_different_words"]is True,"original reference scope; no result transfer to native")
 custody=report["original_eleven_and_complete12567_before_after"]
 need(custody["installed_before_members"]==custody["installed_after_members"]==12567 and
  len(custody["original_eleven_checks"])==11 and all(value is True for value in custody["original_eleven_checks"].values()),
  "all original official12567 before/after and11 checks")
 sources=json.loads(bind(ORIGINAL/"source-input-manifest.json",MANIFEST))
 for spelling,row in sources.items():
  path=Path(spelling);snapshot=ORIGINAL/row["snapshot"]
  need(snapshot.resolve(strict=True).is_relative_to(ORIGINAL),"source snapshot inside original reference")
  raw=bind(snapshot,row["sha256"])
  need(bind(path,row["sha256"])==raw and len(raw)==row["bytes"] and
   stat.S_IMODE(path.stat().st_mode)==row["mode"],"complete original reference source and actual mode")
 rows=json.loads(bind(ORIGINAL/"observations.json",OBSERVATIONS))
 cases=json.loads(bind(ORIGINAL/"cases.json",CASES))
 need(len(rows)==len(cases)==36 and [row["specification"]for row in rows]==cases,"all original ordered36 cases and observations")
 for index,row in enumerate(rows):gate.validate(row,index)
 need(sum(row["specification"]["op"]=="softmax"for row in rows)==18 and
  sum(row["specification"]["requires_grad"]for row in rows)==18,"both18 entry routes and18 differentiable outputs")
 need(rows[0]["specification"]["shape"]==[2,3] and rows[4]["specification"]["shape"]==[2,3,1] and
  rows[0]["specification"]["dim"]==rows[4]["specification"]["dim"]==1 and
  rows[0]["inner_size"]==rows[4]["inner_size"]==1 and rows[0]["last_axis"]is True and rows[4]["last_axis"]is False and
  rows[0]["output"]["words"]!=rows[4]["output"]["words"],"fixed singleton-tail axis distinction remains exact")
 return rows
