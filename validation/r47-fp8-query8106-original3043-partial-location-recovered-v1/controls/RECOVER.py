import base64,hashlib,json,os,resource,signal,sys,time,zlib
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(15,15))
resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912))
signal.alarm(30)
T=time.monotonic_ns();C=time.process_time_ns()
QRAW=sys.argv[1].encode();Q=json.loads(QRAW);CODE=sys.argv[2].encode()
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,ensure_ascii=True)+"\n").encode()
def need(v,s):
 if not v:raise AssertionError(s)
def read(e):
 p=Path(e["path"]);a=p.stat();b=p.read_bytes();z=p.stat()
 need((a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(z.st_dev,z.st_ino,z.st_size,z.st_mtime_ns,z.st_ctime_ns),"stable complete recovery input")
 need(pin(b)=={k:e[k]for k in("bytes","sha256")},"fixed complete input")
 return b
def phase(name):print(json.dumps({"phase":name,"wall_ns":time.monotonic_ns()-T,"cpu_ns":time.process_time_ns()-C},sort_keys=True),flush=True)
need(pin(CODE)==Q["source"],"exact current code")
old_code=read(Q["original_source"]);old_q=read(Q["original_input"])
packed=read(Q["proof"]);phase("original_small_inputs_and_existing_proof_read")
d=zlib.decompressobj();raw=d.decompress(packed,67108865)
need(len(raw)<=67108864 and d.eof and not d.unused_data and not d.unconsumed_tail,"complete bounded existing proof")
p=json.loads(raw)
need(p["schema"]=="r47.fp8-query8106.original3043.partial-location-proof.v1"and p["scope"]=="READ_ONLY_EXISTING_SIX_TASKS"and p["inputs"]==json.loads(old_q)and pin(old_code)==p["inputs"]["source"],"original proof source/input linkage")
need(p["new_native_or_model_executed"]is False and p["qualification"]is None,"diagnostic qualification boundary")
need([t["summary"]["ordinal"]for t in p["tasks"]]==list(range(6)),"exact six tasks")
for path,text in p["all_original_small_file_utf8"].items():
 need(pin(text.encode())=={k:p["all_read_file_identities"][path][k]for k in("bytes","sha256")},"every embedded whole original metadata identity")
phase("complete_proof_and_embedded_originals_verified")
rows=[]
for t in p["tasks"]:
 s=t["summary"];r=t["replay"];frame=s["replay_last_frame"]
 req=None if r is None else r["requests"]["selected"].get(str(frame))
 need(s["qualification"]is None,"no original task qualification")
 if r is not None:
  need(r["index"]["rows"][-1]==s["replay_last_record"]and frame==r["index"]["last_frame"],"exact last frame")
  need(req is not None and req["container"]==s["replay_last_record"]["request"],"last whole request matches original index")
  b=bytes.fromhex(req["whole_container_hex"]);need(pin(b)==req["container"],"last complete request hex identity")
 rows.append({"ordinal":s["ordinal"],"case_range":s["case_range"],"capture_complete_terminal":s["capture_complete_terminal"],"capture_frames":s["capture_frames"],"capture_owner_records":s["capture_owner_records"],"replay_last_frame":frame,"replay_last_completed_frame":s["replay_last_completed_frame"],"replay_last_record":s["replay_last_record"],"request":None if req is None else req.get("request"),"request_container":None if req is None else req["container"],"owner_replay_record_exists":s["owner_replay_record_exists"],"owner_replay_persisted_reads":s["owner_replay_persisted_reads"],"request_case_intervals":s["request_case_intervals"],"owner_case_context":s["owner_case_context"],"neighbour_case_ids":s["neighbour_case_ids"],"case_mapping_scope":s["case_mapping_scope"],"capture_selected_opcode_counts":s["capture_selected_opcode_counts"],"replay_selected_opcode_counts":s["replay_selected_opcode_counts"],"missing_task_final_outputs":s["missing_task_final_outputs"],"qualification":None})
out=Path(Q["output"]);need(not out.exists(),"new recovery directory");out.mkdir()
def put(name,b):
 dest=out/name
 with dest.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(dest.read_bytes()==b,"complete recovery output readback")
 return dict(path=str(dest),**pin(b))
sp=put("SOURCE.py",CODE);qp=put("INPUTS.raw.json",QRAW)
report={"schema":"r47.fp8-query8106.partial-location.recovered-existing-proof.v1","status":"PASS_READONLY_EXISTING_PARTIAL_PROOF_RECOVERY_ONLY","original_diagnostic_v1":{"exit_code":-14,"report_not_produced":True,"qualification":None,"original_source":Q["original_source"],"original_input":Q["original_input"],"compressed_proof":Q["proof"],"decoded_proof":pin(raw)},"new_read_scope":"The existing 1.26 MB compressed diagnostic proof and two original diagnostic input files only. No capture stream or native process was read or executed again.","source":sp,"inputs":qp,"results":rows,"original_population":3043,"original_service_timeout":True,"matching_executed":False,"full3043_qualification":None,"limits":{"cpu_seconds":15,"memory_bytes":536870912,"alarm_seconds":30},"resources":{"wall_ns":time.monotonic_ns()-T,"cpu_ns":time.process_time_ns()-C,"maxrss_kib":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}}
rp=put("REPORT.json",enc(report));phase("recovery_report_written")
hp=put("HANDOFF.json",enc({"status":report["status"],"report":rp,"existing_compressed_proof":Q["proof"],"decoded_proof":pin(raw),"full3043_qualification":None}))
print(json.dumps({"status":report["status"],"report":rp,"handoff":hp,"rows":[{"task":r["ordinal"],"capture":r["capture_frames"],"replay":r["replay_last_frame"],"cases":[c["case_id"]for c in r["request_case_intervals"]],"last_opcode":None if r["request"]is None else r["request"]["opcode"]}for r in rows]},sort_keys=True),flush=True)
