"""Read all complete reconciliation files; no native, Torch or network execution."""
import hashlib,json,stat
from pathlib import Path
R=Path(__file__).resolve().parent
def load(p):return json.loads(p.read_bytes())
def sha(b):return hashlib.sha256(b).hexdigest()
def sdk(p):
 x=load(p);assert not x.get("isError",False)
 assert x.get("structuredContent")is None
 text=[v["text"]for v in x["content"]if v["type"]=="text"]
 assert len(text)==1
 return json.loads(text[0])
def physical(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode) and s.st_nlink==1
 return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
manifest=load(R/"FILES.json");before={}
actual={str(p.relative_to(R))for p in R.rglob("*")if p.is_file()}
assert actual=={x["path"]for x in manifest["files"]}|{"FILES.json"}
for row in manifest["files"]:
 name=row["path"];assert name and not name.startswith("/") and ".."not in Path(name).parts
 p=R/name;a=physical(p);b=p.read_bytes();assert a==physical(p)
 assert len(b)==row["bytes"] and sha(b)==row["sha256"]
 assert hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==row["git_blob"]
 assert stat.S_IMODE(a[2])==0o644
 before[name]=(a,b)
report=load(R/"REPORT.json");O=R/"original-shape-oracle"
request=load(O/"oracle-start-request.json");start=sdk(O/"oracle-start-response.json")
status=sdk(R/"sdk/old-shape-status-sdk.json");streams=sdk(R/"sdk/old-shape-streams-sdk.json")
assert start["job"]["id"]==status["job_id"]==streams["job_id"]==report["old_shape_job"]["id"]
assert request["host"]==start["job"]["host"]==report["old_shape_job"]["host"]=="ai395"
assert request["args"]==start["job"]["args"]
assert request["args"][-1].encode()==(O/"executed-oracle.py").read_bytes()
assert request["stdin"].encode()==(O/"request-input.json").read_bytes()
assert load(O/"request-input.json")["cases_source"].encode()==(O/"cases.py").read_bytes()
assert status["state"]=="succeeded" and status["exit_code"]==0 and not status["timed_out"]
assert status["output_complete"] and status["output_durable"] and status["terminal_publication_confirmed"]
for channel in("stdout","stderr"):
 s=streams[channel];b=bytes.fromhex(s["bytes_hex"])
 assert s["offset"]==0 and s["eof"]
 assert b==s["text"].encode() and len(b)==s["size"]==s["next_offset"]==status["log_bytes"][channel]["seen"]==status["log_bytes"][channel]["stored"]
 assert status["log_synced"][channel] and not status["log_truncated"][channel] and status["log_errors"][channel]is None
assert streams["stdout"]["size"]==1533 and streams["stderr"]["size"]==0
original_report=load(O/"report.json");assert json.loads(streams["stdout"]["text"])==original_report
assert original_report["cases"]==72 and original_report["case_errors"]==0
assert original_report["complete_installed_distribution_qualified"]is False
assert (O/"inputs-before.json").read_bytes()==(O/"inputs-after.json").read_bytes()
assert len(load(O/"cases-result.json"))==72 and len(load(O/"probes-result.json"))==18
for name,key in(("cases-result.json","cases_result"),("probes-result.json","probes_result")):
 b=(O/name).read_bytes();assert original_report[key]=={"bytes":len(b),"sha256":sha(b)}
for expected,suffix in zip(report["remote_reference_inputs"],("interpreter","wheel")):
 info=sdk(R/("sdk/missing-"+suffix+"-info-sdk.json"))
 assert info["path"]==expected["path"] and info["size"]==expected["bytes"] and info["sha256"]==expected["sha256"] and info["mode"]==expected["mode"]
 assert info["metadata"]["link_count"]==1
 fields=info["version"].split(":");assert len(fields)==5 and int(fields[2])==expected["bytes"]
for name,(a,b)in before.items():assert physical(R/name)==a and (R/name).read_bytes()==b
print(json.dumps({"status":"PASS_COMPLETE_REMOTE_REFERENCE_RECONCILIATION_DATA","files":len(actual),"original_shape_cases":72,"original_shape_argument_observations":18,"old_authoritative_exit":0,"complete_original_stdout_bytes":1533,"remote_complete_file_measurements":2,"new_native_execution":False,"new_Torch_execution":False,"source33_qualified":False,"original35_qualified":False,"default_promoted":False},sort_keys=True))

