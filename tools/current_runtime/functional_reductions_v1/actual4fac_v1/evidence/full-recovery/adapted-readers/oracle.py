import hashlib,json,os,struct
from pathlib import Path
R=Path('/tmp/HeptaTorch-functional-reductions-package-v2/full-recovery-v2/originals')
OUT=Path('/tmp/HeptaTorch-functional-reductions-package-v2/full-recovery-v2')
def read(p):return p.read_bytes()
def sha(b):return hashlib.sha256(b).hexdigest()
def j(p):return json.loads(read(p))
def sdk(p):
 x=j(p)
 assert not x.get("isError",False)
 assert x.get("structuredContent")is None
 texts=[r["text"]for r in x["content"]if r["type"]=="text"]
 assert len(texts)==1
 return json.loads(texts[0])
summaries=[]
for version in(1,2):
 root=R/("remote-oracle-v"+str(version));manifest=j(root/"readback-manifest.json")
 assert len(manifest)==8
 for row in manifest:
  b=read(root/row["name"]);assert len(b)==row["size"] and sha(b)==row["sha256"]
 request=j(root/"request.json");start=sdk(root/"start-sdk.json");status=sdk(root/"status-sdk.json");streams=sdk(root/"streams-sdk.json")
 assert start["job"]["id"]==status["job_id"]==streams["job_id"]
 assert start["job"]["args"]==request["args"]
 assert request["args"][-1].encode()==read(root/"executed-oracle.py")
 assert request["stdin"].encode()==read(root/"cases.json")
 expected_exit=1 if version==1 else 0
 assert status["exit_code"]==expected_exit and status["state"]==("failed"if version==1 else"succeeded")
 assert status["output_complete"] and status["output_durable"] and status["terminal_publication_confirmed"] and not status["timed_out"]
 for channel in("stdout","stderr"):
  stream=streams[channel];b=bytes.fromhex(stream["bytes_hex"])
  assert stream["offset"]==0 and stream["eof"]
  assert b==stream["text"].encode() and len(b)==stream["size"]==stream["next_offset"]==status["log_bytes"][channel]["seen"]==status["log_bytes"][channel]["stored"]
  assert status["log_synced"][channel] and not status["log_truncated"][channel] and status["log_errors"][channel]is None
 assert streams["stderr"]["size"]==0
 report=j(root/"report.json");assert json.loads(streams["stdout"]["text"])==report
 cases=j(root/"cases-result.json");probes=j(root/"probes-result.json");fixture=j(root/"cases.json")
 assert report["cases"]==len(cases)==len(fixture["cases"])==74
 assert report["probes"]==len(probes)==len(fixture["probes"])
 assert report["passed_cases"]==sum(x["status"]=="PASS"for x in cases)
 assert report["passed_probes"]==sum(x["status"]=="PASS"for x in probes)
 assert [x["id"]for x in cases+probes if x["status"]!="PASS"]==report["failures"]
 for name,key in(("cases-result.json","cases_result"),("probes-result.json","probes_result"),("cases.json","fixture")):
  b=read(root/name);assert report[key]=={"bytes":len(b),"sha256":sha(b)}
 assert read(root/"inputs-before.json")==read(root/"inputs-after.json")
 before=j(root/"inputs-before.json");assert before[0]==j(root/"interpreter-before.json")[0]
 assert before[3]["sha256"]==sha(read(root/"cases.json")) and before[4]["sha256"]==sha(read(root/"executed-oracle.py"))
 assert report["complete_installed_distribution_qualified"]is False
 summaries.append({"version":version,"job_id":status["job_id"],"exit_code":expected_exit,"cases":len(cases),"passed_cases":report["passed_cases"],"probes":len(probes),"passed_probes":report["passed_probes"],"complete_terminal_and_streams_verified":True,"complete_original_files_verified":8,"report_sha256":sha(read(root/"report.json"))})
original=j(R/"remote-oracle-v1/cases.json");canonical=j(R/"remote-oracle-v2/cases.json")
assert read(R/"remote-oracle-v1/cases.json")==read(R/"cases.json")
assert read(R/"remote-oracle-v2/cases.json")==read(R/"cases-canonical-v1.json")
changed=[]
for old,new in zip(original["cases"],canonical["cases"]):
 if old!=new:
  assert old["op"]in("sum","mean") and old["kwargs"]=={"keepdim":True}
  assert new["kwargs"]=={"keepdim":True,"dim":None}
  undo=dict(new);undo["kwargs"]=old["kwargs"];assert undo==old;changed.append(old["id"])
assert len(changed)==8
assert j(R/"remote-oracle-v1/report.json")["failures"]==changed
assert canonical["probes"][:10]==original["probes"] and len(canonical["probes"])==18
for row in j(R/"remote-oracle-v1/cases-result.json"):
 if row["id"]in changed:assert row["status"]=="FAIL" and row["exception"]=="TypeError"
assert j(R/"remote-oracle-v2/report.json")["failures"]==[]
result={"status":"PASS_COMPLETE_TWO_RUN_TORCH_READBACK","executions":summaries,"canonical_call_changes":changed,"numeric_expectations_changed":False,"original_failed_Torch_run_preserved":True,"both_16_original_files_complete":True,"new_native_execution_by_reader":False,"new_Torch_execution_by_reader":False,"full_installed_distribution_qualified":False,"source33_qualified":False,"original35_qualified":False}
with (OUT/"oracle-review.json").open("x")as f:json.dump(result,f,indent=2,sort_keys=True);f.write("\n");f.flush();os.fsync(f.fileno())
print(json.dumps(result),flush=True)

