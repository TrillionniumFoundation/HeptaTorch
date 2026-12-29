import base64,hashlib,json,os,re,resource,signal,struct,sys,time,zlib
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(15,15))
resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912))
signal.alarm(30)
START=time.monotonic_ns();CPU=time.process_time_ns()
QRAW=sys.argv[1].encode();Q=json.loads(QRAW);CODE=sys.argv[2].encode()
OUT=Path(Q["output"]);ROOT=Path(Q["root"]);FILES={};RAW={}
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,ensure_ascii=True)+"\n").encode()
def stat(s):return {"device":s.st_dev,"inode":s.st_ino,"bytes":s.st_size,"mtime_ns":s.st_mtime_ns,"ctime_ns":s.st_ctime_ns}
def put(name,b):
 p=OUT/name;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"whole output readback")
 return dict(path=str(p),**pin(b))
def small(path,expected=None,optional=False):
 p=Path(path)
 if optional and not p.exists():return None
 a=p.stat();need(p.is_file()and a.st_size<=8388608,"bounded metadata")
 b=p.read_bytes();c=p.stat();need(stat(a)==stat(c)and len(b)==a.st_size,"stable metadata")
 d=dict(path=str(p),**pin(b),stat=stat(c))
 if expected is not None:need({k:d[k]for k in("path","bytes","sha256")}==expected,"fixed entire input "+str(p))
 FILES[str(p)]=d;RAW[str(p)]=b.decode();return b
def fixed(e):return small(e["path"],e)
def optional(p):
 b=small(p,optional=True)
 return None if b is None else json.loads(b)
def lines(p):
 if not p.exists():return None
 a=p.stat();need(a.st_size<=1073741824,"bounded index")
 h=hashlib.sha256();tail=b"";count=size=0
 with p.open("rb")as f:
  while True:
   b=f.read(1048576)
   if not b:break
   h.update(b);size+=len(b);count+=b.count(b"\n");tail=(tail+b)[-16384:]
 z=p.stat();need(stat(a)==stat(z)and size==a.st_size,"stable index")
 off=size-len(tail);cut=tail.find(b"\n")+1 if off else 0
 need(not off or cut>0,"whole line in suffix")
 rows=[];whole=[];partial=b""
 for b in tail[cut:].splitlines(keepends=True):
  if not b.endswith(b"\n"):partial=b;continue
  v=json.loads(b);need(type(v["frame"])is int,"typed frame ordinal");rows.append(v);whole.append(b.decode())
 need(rows and rows[-1]["frame"]==count,"last frame matches complete-line count")
 need(all(y["frame"]==x["frame"]+1 for x,y in zip(rows,rows[1:])),"consecutive suffix")
 d=dict(path=str(p),bytes=size,sha256=h.hexdigest(),stat=stat(z));FILES[str(p)]=d
 return {"file":d,"complete_lines":count,"last_frame":rows[-1]["frame"],"tail":{"offset":off,**pin(tail),"base64":base64.b64encode(tail).decode()},"rows":rows,"whole_rows_utf8":whole,"trailing_incomplete_utf8":partial.decode()}
def wire(p,magic,selected):
 if not p.exists():return None
 a=p.stat();need(a.st_size<=1073741824,"bounded wire")
 h=hashlib.sha256();ordinal=off=0;found={};partial=None
 with p.open("rb")as f:
  while True:
   head=f.read(16)
   if not head:break
   h.update(head)
   if len(head)!=16:
    partial={"offset":off,"kind":"partial_header","base64":base64.b64encode(head).decode()};off+=len(head);break
   mark,n=struct.unpack("<8sQ",head);need(mark==magic and n<=67108864,"wire marker and bounded body")
   body=f.read(n);h.update(body)
   if len(body)!=n:
    partial={"offset":off,"kind":"partial_body","expected":n,"actual":len(body),"available":pin(head+body)};off+=16+len(body);break
   ordinal+=1
   if ordinal in selected:
    b=head+body;r={"frame":ordinal,"offset":off,"container":pin(b),"body":pin(body),"whole_container_hex":b.hex()}
    if magic==b"HTOWNR01"and len(body)>=40 and body[:8]in(b"HTORCH03",b"HTINSP01"):
     words=struct.unpack("<"+"Q"*(len(body)//8),body[:len(body)//8*8])
     r["request"]={"magic":body[:8].decode(),"opcode":words[4],"words_u64_decimal":[str(w)for w in words],"query96_mode":words[6]if words[4]==96 and len(words)>6 else None,"query96_action":words[7]if words[4]==96 and len(words)>7 else None}
    found[str(ordinal)]=r
   off+=16+n
 z=p.stat();need(stat(a)==stat(z)and off==a.st_size,"stable whole wire")
 d=dict(path=str(p),bytes=off,sha256=h.hexdigest(),stat=stat(z));FILES[str(p)]=d
 return {"file":d,"complete_containers":ordinal,"incomplete_suffix":partial,"selected":found}
def trace(p):
 idx=lines(p/"frames.jsonl")
 if idx is None:return None
 chosen=idx["rows"][-12:];sel={r["frame"]for r in chosen}
 req=wire(p/"requests.frames.bin",b"HTOWNR01",sel);rsp=wire(p/"responses.frames.bin",b"HTOWNS01",sel)
 need(req is not None,"index requires requests")
 for r in chosen:
  f=str(r["frame"]);need(f in req["selected"]and req["selected"][f]["container"]==r["request"],"whole indexed request")
  if "response"in r:need(rsp is not None and f in rsp["selected"]and rsp["selected"][f]["container"]==r["response"],"whole indexed response")
 completed=[r["frame"]for r in idx["rows"]if "response"in r];counts={}
 for r in req["selected"].values():
  op=r.get("request",{}).get("opcode")
  if op is not None:counts[str(op)]=counts.get(str(op),0)+1
 return {"index":idx,"requests":req,"responses":rsp,"last_completed_frame":max(completed)if completed else None,"selected_opcode_counts_only":counts}
def cid(label):
 m=re.match(r"^case-([0-9]+)(?:-|$)",label)
 return int(m.group(1))if m else None
def neighbours(rows,frame):
 left=[(i,r)for i,r in enumerate(rows)if r["frame"]<=frame];right=[(i,r)for i,r in enumerate(rows)if r["frame"]>frame]
 return [{"index":i,"row":r,"case_id":cid(r["label"])}for i,r in left[-3:]+right[:3]]
def main():
 need(pin(CODE)==Q["source"],"executed code complete identity")
 need(Q["limits"]=={"cpu_seconds":15,"memory_bytes":536870912,"alarm_seconds":30},"unchanged diagnostic limits")
 need(not OUT.exists()and OUT.parent==ROOT,"fresh isolated output");OUT.mkdir()
 sp=put("SOURCE.py",CODE);qp=put("INPUTS.raw.json",QRAW)
 receipt=json.loads(fixed(Q["receipt"]));unit=json.loads(fixed(Q["unit_after"]))
 need(receipt["timeout_seconds"]==1200 and receipt["memory_max_bytes"]==4294967296 and receipt["output_complete"]is True,"original gate")
 props=dict(x.split("=",1)for x in unit["stdout"].splitlines())
 need(unit["exit_code"]==0 and props["Result"]=="timeout"and props["MainPID"]=="0"and props["ControlGroup"]==""and props["MemoryMax"]=="4294967296"and props["RuntimeMaxUSec"]=="20min","original inactive timeout unit")
 parent=json.loads(fixed(Q["parent_request"]));layout=json.loads(fixed(parent["layout"]))
 fixed(parent["driver"]);worker=fixed(parent["original_worker"]);inner=json.loads(fixed(parent["inner_request"]));fixed(inner["owner_dependencies"]["observer"])
 need(parent["contract"]["population"]==3043 and parent["contract"]["tasks"]==24 and parent["contract"]["maximum_live_task_processes"]==6,"original population")
 need(layout["whole_original_worker_utf8"].encode()==worker,"entire original worker")
 tasks=layout["tasks"];need(len(tasks)==24 and [v for t in tasks for v in t["case_ids"]]==list(range(3043)),"entire ordered partition")
 for i,t in enumerate(tasks):need(t["ordinal"]==i and t["case_ids"]==list(range(i*128,min((i+1)*128,3043))),"original batch")
 mapping=json.loads(fixed(Q["locator_map"]));mp=mapping["members"][inner["plan"]["path"]]
 need(mp["original"]==inner["plan"]and mp["current"]==Q["plan_current"],"explicit exact plan locator")
 need(mp["current"]["bytes"]==mp["original"]["bytes"]and mp["current"]["sha256"]==mp["original"]["sha256"],"whole plan unchanged")
 plan=json.loads(fixed(Q["plan_current"]))
 need(len(plan["cases"])==3043 and [c["id"]for c in plan["cases"]]==list(range(3043)),"all original case identities")
 taskroot=ROOT/"native-v1/canonical/parallel-tasks"
 need(sorted(p.name for p in taskroot.iterdir()if p.is_dir())==["%04d"%i for i in Q["task_ordinals"]]and Q["task_ordinals"]==list(range(6)),"only six original dispatched tasks")
 results=[];proof_tasks=[]
 for i in Q["task_ordinals"]:
  tr=taskroot/("%04d"%i);t=tasks[i];q=json.loads(small(tr/"TASK_REQUEST.json"))
  need(q["ordinal"]==i and q["case_ids"]==t["case_ids"]and q["original_complete_population"]==3043 and q["all_original_case_body_bytes_unchanged"]is True,"entire task request")
  batch=tr/"batches/0000";native=batch/"native";replay=batch/"replay"
  nt=optional(native/"transport.json");rt=optional(replay/"transport.json");summary=optional(native/"owners/SUMMARY.json")
  ob=small(native/"owners/index.json",optional=True);owners=[]if ob is None else json.loads(ob)
  if summary is not None:need(ob is not None and summary["index"]==pin(ob)and summary["full_owner_reads"]==len(owners),"Owner summary complete index identity")
  need(all(type(r["frame"])is int and r["frame"]>=0 for r in owners)and all(a["frame"]<=b["frame"]for a,b in zip(owners,owners[1:])),"Owner frame ordering")
  need(all(cid(r["label"])is None or cid(r["label"])in t["case_ids"]for r in owners),"Owner case belongs to exact task")
  ct=trace(native);rept=trace(replay)
  closed=nt is not None and nt["exit_code"]==0 and nt["clean_eof"]is True and nt["process_stopped"]is True and nt["error"]is None and nt["cleanup_errors"]==[]
  if closed:
   need(ct is not None and ct["requests"]["incomplete_suffix"]is None and ct["responses"]is not None and ct["responses"]["incomplete_suffix"]is None,"closed capture whole frames")
   need(nt["attempted_frames"]==nt["completed_frames"]==ct["index"]["last_frame"]==ct["requests"]["complete_containers"]==ct["responses"]["complete_containers"],"complete original capture counts")
   need(nt["binary_before"]==nt["binary_after"]=={k:inner["native"][k]for k in("bytes","sha256")},"captured exact current native")
   for name,v in(("frames.jsonl",ct["index"]),("requests.frames.bin",ct["requests"]),("responses.frames.bin",ct["responses"])):
    need(nt[name]=={k:v["file"][k]for k in("bytes","sha256")},"terminal whole stream identity")
  rr=optional(replay/"full-owner-replay.json")
  if rr is not None:
   need(rr["expected_reads"]==len(owners)and rr["reads"]==len(rr["records"])<=len(owners),"persisted replay Owner count")
   for a,b in zip(rr["records"],owners):need(a["frame"]==b["frame"]and a["sha256"]==b["sha256"]and a["bytes"]==b["length"]and a["equal"]is True,"actually persisted full Owner comparison")
  stopped=None if rept is None else rept["index"]["last_frame"];context=[]if stopped is None else neighbours(owners,stopped)
  affected=sorted({r["case_id"]for r in context if r["case_id"]is not None});intervals=[]
  labels={r["label"]:r for r in owners}
  for c in t["case_ids"]:
   before=labels.get("case-%d-before"%c);after=labels.get("case-%d-after"%c);released=labels.get("case-%d-released"%c)
   if before is not None and released is not None and stopped is not None and before["frame"]<stopped<=released["frame"]:
    intervals.append({"case_id":c,"before":before["frame"],"after":None if after is None else after["frame"],"released":released["frame"],"case":plan["cases"][c]})
  result={"ordinal":i,"case_range":[t["case_ids"][0],t["case_ids"][-1]],"capture_complete_terminal":closed,"capture_frames":None if ct is None else ct["index"]["last_frame"],"capture_owner_records":len(owners),"capture_owner_all_eight_tables":None if summary is None else summary["all_eight_tables_checked"],"replay_last_frame":stopped,"replay_last_completed_frame":None if rept is None else rept["last_completed_frame"],"replay_last_record":None if rept is None else rept["index"]["rows"][-1],"owner_replay_record_exists":rr is not None,"owner_replay_persisted_reads":None if rr is None else rr["reads"],"owner_case_context":context,"request_case_intervals":intervals,"neighbour_case_ids":affected,"case_mapping_scope":"Original capture Owner frame boundaries only; the replay frame does not imply its Owner comparison completed.","capture_selected_opcode_counts":None if ct is None else ct["selected_opcode_counts_only"],"replay_selected_opcode_counts":None if rept is None else rept["selected_opcode_counts_only"],"missing_task_final_outputs":[n for n in("REPORT.json","OBSERVATIONS.json","DIFFERENCES.json","EVIDENCE.json")if not(tr/n).exists()],"qualification":None}
  results.append(result);proof_tasks.append({"summary":result,"request":q,"capture":ct,"replay":rept,"capture_terminal":nt,"replay_terminal":rt,"owner_summary":summary,"owner_index":owners,"owner_replay":rr,"context_cases":[plan["cases"][c]for c in affected]})
 proof={"schema":"r47.fp8-query8106.original3043.partial-location-proof.v1","scope":"READ_ONLY_EXISTING_SIX_TASKS","inputs":Q,"all_original_small_file_utf8":RAW,"all_read_file_identities":FILES,"tasks":proof_tasks,"new_native_or_model_executed":False,"qualification":None}
 raw=enc(proof);packed=zlib.compress(raw,1);d=zlib.decompressobj();restored=d.decompress(packed)
 need(d.eof and not d.unused_data and not d.unconsumed_tail and restored==raw,"complete proof lossless")
 pp=put("COMPLETE_PROOF.json.zlib",packed);b64=base64.b64encode(packed).decode();parts=[]
 for n,at in enumerate(range(0,len(b64),61440)):parts.append(put("parts/%04d.b64"%n,(b64[at:at+61440]+"\n").encode()))
 report={"schema":"r47.fp8-query8106.original3043.partial-location-report.v1","status":"PASS_READONLY_PARTIAL_LOCATION_ONLY","source":sp,"inputs":qp,"original_service_timeout":True,"original_population":3043,"original_tasks":24,"inspected_tasks":6,"results":results,"proof":{"compressed":pp,"decoded":pin(raw),"parts":parts},"files_read":len(FILES),"original_files_modified":False,"new_native_executed":False,"new_model_executed":False,"full3043_qualification":None,"matching_executed":False,"timing":{"wall_ns":time.monotonic_ns()-START,"cpu_ns":time.process_time_ns()-CPU},"limits":Q["limits"]}
 rp=put("REPORT.json",enc(report));hp=put("HANDOFF.json",enc({"status":report["status"],"report":rp,"proof":report["proof"],"full3043_qualification":None,"matching_executed":False,"source":sp,"inputs":qp}))
 print(json.dumps({"status":report["status"],"report":rp,"handoff":hp,"full3043_qualification":None,"tasks":[{"ordinal":r["ordinal"],"capture_frames":r["capture_frames"],"replay_last_frame":r["replay_last_frame"],"case_ids":[c["case_id"]for c in r["request_case_intervals"]]}for r in results]},sort_keys=True),flush=True)
main()
