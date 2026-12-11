#!/usr/bin/env python3
"""Exact original Softmin references, original source snapshots and raw H authorities."""
import hashlib,json,stat
from pathlib import Path
BASE=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
MAIN=BASE/"softmin-native-draft-v1/reference-execution-v1"
ALIAS=BASE/"softmin-native-draft-v1/targeted-return-reference-execution-v1"
PINS={
 "main_report":"684fc10043065f0ee05e2df283166d8c6469a3f44ffb5a7e64e98ed94bf45abc",
 "main_manifest":"dbdbd951bf77aa80bdad5efc37d637b458316643e575abb7c1678bde9dfe0c65",
 "main_authority":"f3a0a0b6baa30df6e3b597b54dceb3b54ee73ec4b4cc57ab5304bd6fbcf60c02",
 "main_output":"a9d8b93e1fe711884c1b4769aee94819f60737f39541f94060c81d931a894386",
 "main_observations":"ea1aaefb0662c42691fd2526f1224b6c3de3ea78b4fa1cee4eaa3fedc7e89d0f",
 "life_observations":"f272a2362e45019e76fec538c9305ee697378074483a1e38aac8320e492f36c5",
 "alias_report":"2b2e2ceb8475cf7561689739eec4dfebcf074c9ea927be5388a6897a2d917b6a",
 "alias_manifest":"2588a70bbb1c6fd0592d9bef610b53d5626c02ae38c7d1b7ed55eea29609f16f",
 "alias_authority":"57427cc9d500c6dcf2b75d8f609fd2a61487d94e48be52564d25f9aa685f3b8f",
 "alias_output":"a5b60c1b06299f82c6bf3d8a40ecb20400e60c0cf981decdf0ae9533668c839c",
 "alias_observations":"99f3064ed6a95c6e99b33b9b59bfaacfff14072a207ffac3bf7a9baafd5af76d"}
def need(ok,message):
 if not ok:raise AssertionError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def custody(value):
 need(value["installed_before_members"]==value["installed_after_members"]==12567 and
  len(value["original_eleven_checks"])==11 and all(v is True for v in value["original_eleven_checks"].values()),
  "all original official 12567 members before/after and eleven checks")
def authority(bind,root,kind,job):
 status=json.loads(bind(root/"authoritative-terminal.json",PINS[kind+"_authority"]))
 output=json.loads(bind(root/"authoritative-output.json",PINS[kind+"_output"]))
 need(status["job_id"]==output["job_id"]==job and status["state"]=="succeeded" and status["exit_code"]==0,
  "one actual completed original reference task")
 for k in("output_complete","output_durable","terminal_publication_confirmed"):need(status[k]is True,"actual durable "+k)
 for k in("timed_out","cancelled"):need(status[k]is False,"no original "+k)
 need(status["log_errors"]=={"stdout":None,"stderr":None} and status["log_synced"]=={"stdout":True,"stderr":True} and status["log_truncated"]=={"stdout":False,"stderr":False},"all original log streams durable, complete and error free")
 for role in("stdout","stderr"):
  row=output[role];raw=bytes.fromhex(row["bytes_hex"])
  need(row["offset"]==0 and row["eof"]is True and row["next_offset"]==row["size"]==len(raw) and
   row["text"].encode()==raw and status["log_bytes"][role]=={"seen":len(raw),"stored":len(raw)},"complete original raw "+role)
 need(output["stderr"]["size"]==0,"original strict reference stderr empty")
def source_snapshots(bind,root,kind):
 rows=json.loads(bind(root/"source-input-manifest.json",PINS[kind+"_manifest"]))
 for spelling,row in rows.items():
  path=Path(spelling);snapshot=root/row["snapshot"]
  need(snapshot.resolve(strict=True).is_relative_to(root),"captured source path inside original execution")
  raw=bind(snapshot,row["sha256"])
  need(bind(path,row["sha256"])==raw and len(raw)==row["bytes"] and stat.S_IMODE(path.stat().st_mode)==row["mode"],
   "complete original executed source and physical mode")
 return rows
def read(bind,cases):
 main=json.loads(bind(MAIN/"report.json",PINS["main_report"]))
 aliases=json.loads(bind(ALIAS/"report.json",PINS["alias_report"]))
 need(main["status"]=="PASS_COMPLETE_FIXED_REFERENCE_WORDS_LAYOUT_GRAD_FN_SAVED_AND_LIFECYCLE_ONLY" and
  main["cases"]==1576 and main["lifecycle_cases"]==110 and main["matrix"]==cases.summary() and
  main["native_executed"]is False and main["native_qualification"]is False,"full original main reference scope")
 need(aliases["status"]=="OBSERVED_ALL_FORTY_ORIGINALS_AND_FIVE_TARGETED_RETURN_REFERENCE_LIFETIMES_ONLY" and
  aliases["cases"]==40 and aliases["targeted_return_cases"]==5 and aliases["whole_original_observations_restored"]is True and
  aliases["old_reference_unchanged"]is True and aliases["native_executed"]is False,"full original Saved and return scope")
 authority(bind,MAIN,"main","1a263c1ab1b-10ced-767e")
 authority(bind,ALIAS,"alias","1a2649099b8-10ced-86c3")
 custody(main["original_eleven_and_complete12567_before_after"]);custody(aliases["complete_original_custody"])
 source_snapshots(bind,MAIN,"main");source_snapshots(bind,ALIAS,"alias")
 for name,pin in main["outputs"].items():bind(MAIN/name,pin)
 rows=json.loads(bind(MAIN/"observations.json",PINS["main_observations"]))
 life=json.loads(bind(MAIN/"lifecycle-observations.json",PINS["life_observations"]))
 alias=json.loads(bind(ALIAS/"observations.json",PINS["alias_observations"]))
 need(len(rows)==1576 and len(life)==110 and len(alias)==40,"all frozen complete denominators")
 need([r["specification"]for r in rows]==cases.specifications() and
  [r["specification"]for r in life]==cases.lifecycle_specifications(),"complete ordered original generated cases")
 need([r["specification"]for r in alias]==json.loads(bind(ALIAS/"cases.json")),"all original forty specifications")
 previous=BASE/"softmin-native-draft-v1/saved-alias-reference-execution-v1/observations.json"
 restored=[{k:v for k,v in row.items()if k not in("return_reference_observations","post_reference_ownership")}for row in alias]
 need(restored==json.loads(bind(previous,aliases["original_observations_sha256"])),"all forty original observations restored")
 need(sum("post_reference_ownership"in row for row in alias)==5,"all five additive seed return lifetimes")
 return dict(main=rows,lifecycle=life,aliases=alias,reports=dict(main=main,aliases=aliases))
