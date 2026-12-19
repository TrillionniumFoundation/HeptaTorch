#!/usr/bin/env python3
"""Verify complete archived source/helper/J controls and actual E/R refusals."""
from pathlib import Path
import argparse,hashlib,json
PHYSICAL=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def raw(p):return Path(p).read_bytes()
def js(p):return json.loads(raw(p))
def unwrap(x):
 if isinstance(x,dict) and x.get("status")=="fulfilled" and "value" in x:return unwrap(x["value"])
 if isinstance(x,dict) and "content" in x:
  assert not x.get("isError")
  if x.get("structuredContent") is not None:return unwrap(x["structuredContent"])
  return unwrap(json.loads(next(c["text"] for c in x["content"] if c["type"]=="text")))
 return x
def phase(base):
 t=js(base/"terminal.json")
 assert t["started"] and t["exit_code"]==0 and t["timeout_seconds"]==1200
 assert t["stdout_EOF"] and t["stderr_EOF"] and not t["forced_cleanup"]
 assert t["cleanup_errors"]==t["running_descendants_after_cleanup"]==t["terminated_process_groups"]==[]
 assert t["elapsed_seconds"]<1200
 assert js(base/"runner.json")==t
 for stream in ("stdout","stderr"):
  b=raw(base/("runner."+stream));assert pin(b)==dict(bytes=t[stream+"_bytes"],sha256=t[stream+"_sha256"])
 assert raw(base/"runner.stderr")==b""
 return t
def simple(root,name,want):
 t=js(root/(name+"-terminal.json"));assert t["exit_code"]==want
 for stream in ("stdout","stderr"):assert pin(raw(root/(name+"."+stream)))==t[stream]
 return t
def status(p,job,code):
 x=unwrap(js(p));assert x["job_id"]==job and x["exit_code"]==code
 assert x["output_complete"] and x["output_durable"] and x["terminal_publication_confirmed"]
 assert not x["timed_out"] and not x["cancelled"]
 assert all(x["log_synced"].values()) and not any(x["log_truncated"].values())
 assert all(v is None for v in x["log_errors"].values())
 return x
def negatives(x):
 count=0
 if isinstance(x,dict):
  for k,v in x.items():
   if k.endswith("negative_controls") and isinstance(v,list):
    assert all(isinstance(c,dict) and c["rejected"] is True for c in v);count+=len(v)
   else:count+=negatives(v)
 elif isinstance(x,list):
  for v in x:count+=negatives(v)
 return count
def main():
 p=argparse.ArgumentParser();p.add_argument("--source-helper",required=True);p.add_argument("--refusals",required=True);p.add_argument("--current-originals",required=True);p.add_argument("--output",required=True);a=p.parse_args()
 c=Path(a.source_helper);r=Path(a.refusals);j=Path(a.current_originals)
 payload=js(c/"readback-payload.json")
 assert len(payload["files"])==len(payload["pins"])==54
 for n,s in payload["files"].items():
  b=raw(c/n);assert b==s.encode();assert pin(b)=={k:payload["pins"][n][k] for k in ("bytes","sha256")}
 origins=js(c/"origins.json")
 for row in origins["files"]:assert pin(raw(c/row["member"]))=={k:row[k] for k in ("bytes","sha256")}
 sg=js(c/"originals/actual-source-gate/source-check.json")
 assert sg["source_files"]==38 and sg["whole_admission_edits"]==26 and sg["whole_source_evidence_edits"]==3
 assert sg["audit"]==dict(process_attempts=0,Torch_import_attempts=0)
 assert sg["original14_limits_unchanged"] and sg["original_actual31_unit_preflight_reader_unchanged"] and sg["whole_original_cli_unchanged"]
 assert sg["exact_new_complete_core_bodies"]==3634 and sg["exact_new_external_call_count"]==31568
 assert not sg["native_executed"] and not sg["Torch_executed"] and not sg["numeric_qualification_granted"]
 all_source_negatives=negatives(sg)
 source_phase=phase(c/"originals/actual-source-gate/control")
 helper_phase=phase(c/"originals/context-successor-v2/source-control")
 hp=js(c/"originals/context-successor-v2/actual-helper-controls/report.json")
 assert hp["whole_forward_and_reverse"] and hp["source_and_native_originals_untouched"] and hp["original_failure_field_was_not_logged"]
 assert not hp["producer_executed"] and not hp["Torch_executed"]
 assert {v["field"] for v in hp["negative_controls"]}==set(PHYSICAL) and all(v["rejected"] for v in hp["negative_controls"])
 before=hp["probe"]["before"];after=hp["probe"]["after"]
 assert all(before[k]==after[k] for k in PHYSICAL)
 assert before["st_atime_ns"]!=after["st_atime_ns"] and set(hp["probe"]["changed_fields"])=={"st_atime","st_atime_ns"}
 assert pin(raw(c/"originals/context-successor-v2/actual-helper-controls/private-read-probe.txt"))==hp["probe"]["body"]
 dg=js(c/"originals/context-successor-v2/complete11-report-read-diagnostic.json")
 assert len(dg["reports"])==11 and dg["no_original_stat_or_file_modified"] and dg["original9131_failure_field_not_logged"]
 for row in dg["reports"]:
  assert row["all9_nonaccess_physical_fields_equal"] and row["whole_bytes_second_read_equal"]
  assert all(row["before"][k]==row["middle"][k]==row["after"][k] for k in PHYSICAL)
 old=simple(c/"originals/actual-current-J-v1","context",1)
 new=simple(c/"originals/actual-current-J-v2","context",0)
 assert old["argv"][:4]==new["argv"][:4] and old["argv"][5:]==new["argv"][5:] and old["argv"][4]!=new["argv"][4]
 assert raw(c/"originals/actual-current-J-v1/context.stdout")==b""
 assert b"stable actual report" in raw(c/"originals/actual-current-J-v1/context.stderr")
 for pre,name in (("originals/actual-current-J-v2","monitor"),("originals/context-successor-v2","source-monitor"),("originals/context-successor-v2","current-controller")):
  simple(c/pre,name,0)
 assert raw(c/"originals/actual-current-J-v2/control/terminal.json")==raw(j/"control/terminal.json")
 current_phase=phase(j/"control")
 assert pin(raw(j/"admission.json"))==dict(bytes=3249894,sha256="58814b0b77d3fc0de6f78347e5dde1572c70c2fcfe540ee420ff1898461e826f")
 source_status=status(c/"recovery/actual-source43-status-original.json","1a28f0d5db1-774e-910a",0)
 failed_status=status(c/"recovery/original9131-status-original.json","1a28f110436-774e-9131",1)
 current_status=status(c/"recovery/current91b4-authoritative-status-original.json","1a28f1ee6f0-774e-91b4",0)
 streams=unwrap(js(c/"recovery/current91b4-complete-streams-original.json"))
 assert streams["job_id"]==current_status["job_id"]
 for stream in ("stdout","stderr"):
  s=streams[stream];b=bytes.fromhex(s["bytes_hex"]);assert s["eof"] and s["offset"]==0 and s["next_offset"]==s["size"]==len(b)
  assert b==raw(c/("originals/context-successor-v2/current-controller."+stream))
  assert current_status["log_bytes"][stream]["seen"]==current_status["log_bytes"][stream]["stored"]==len(b)
 rp=js(r/"originals/actual/report.json")
 assert rp["status"]=="PASS_ORIGINAL_CURRENT_E_AND_WHOLE_R_REFUSALS_ONLY"
 assert rp["negative_control_count"]==len(rp["negative_controls"])==67 and len(rp["positive_controls"])==4
 assert all(x["rejected"] for x in rp["negative_controls"])
 assert len({x["name"] for x in rp["negative_controls"]})==67
 assert len([x for x in rp["negative_controls"] if x["name"].startswith("original-limit-")])==14
 assert rp["all14_original_limits_have_refusals"] and rp["all_bound_originals_bytes_and9_physical_fields_unchanged"] and rp["whole_original_R_AST_executed_without_edits"]
 assert rp["audit"]==dict(process_attempts=0,Torch_import_attempts=0)
 for k in ("native_executed","Torch_executed","new_admission_executed","numerical_qualification_granted","original35_qualified"):assert rp[k] is False
 assert rp["original_phase_limit"]==1200
 ref_phase=phase(r/"originals/control");simple(r/"originals","monitor",0)
 refstatus=status(r/"recovery/authoritative-wait-original.json","1a28f2ee339-774e-9241",0)
 assert refstatus["log_bytes"]["stdout"]["stored"]==len(raw(r/"originals/monitor.stdout"))==2654
 assert refstatus["log_bytes"]["stderr"]["stored"]==len(raw(r/"originals/monitor.stderr"))==0
 assert pin(raw(r/"check_refusals.py"))==dict(bytes=11635,sha256="33db1982b16acec4a50637998cc14486b3236660090b793f7adb48165e738877")
 out={"status":"PASS_COMPLETE_ARCHIVED_SOURCE_HELPER_FAILURE_AND_E_READER_CONTROLS",
 "complete_source_helper_files":54,"actual_raw_origin_files":len(origins["files"]),"source38_gate":pin(raw(c/"originals/actual-source-gate/source-check.json")),
 "source_nested_negative_controls":all_source_negatives,"helper_private_physical_refusals":9,"complete_original_report_double_reads":11,
 "historical9131_failure_before_J_preserved":True,"original_failure_changed_field_not_logged":True,
 "actual_current_J":pin(raw(j/"admission.json")),"current_phase_seconds":current_phase["elapsed_seconds"],
 "E_whole_R_negative_controls":67,"E_whole_R_positive_controls":4,"actual_E_report":pin(raw(r/"originals/actual/report.json")),
 "original_phase_limit":1200,"source_helper_and_refusal_phase_seconds":[source_phase["elapsed_seconds"],helper_phase["elapsed_seconds"],ref_phase["elapsed_seconds"]],
 "authoritative_original_jobs":[source_status["job_id"],failed_status["job_id"],current_status["job_id"],refstatus["job_id"]],
 "native_executed":False,"Torch_executed":False,"J_reexecuted":False,"numeric_qualification_granted":False}
 dest=Path(a.output);dest.parent.mkdir(parents=True,exist_ok=True)
 data=(json.dumps(out,sort_keys=True,indent=2)+"\n").encode()
 with dest.open("xb") as f:f.write(data)
 dest.chmod(0o644);print(json.dumps({"status":out["status"],"report":pin(data)},sort_keys=True))
if __name__=="__main__":main()

