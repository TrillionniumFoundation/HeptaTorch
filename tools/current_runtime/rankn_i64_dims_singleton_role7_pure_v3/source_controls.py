#!/usr/bin/env python3
"""Complete inverse and actual25-frame transport-initialization controls; no tensor replay or native execution."""
from pathlib import Path
import copy,hashlib,importlib.util,json,sys,types
HERE=Path(__file__).resolve().parent
ORIGINAL=HERE.parent/"rankn_i64_dims_singleton_role7_v1"
ACTUAL=Path("/home/qq/heptatorch-work/20261210-96be4b2d/rankn152-singleton1411-original-role7-native-v2")
NATIVE_REPORT_SHA="a8676ed08ca39afdc92fa376c71118f087b7b83d01a7aa6f5560764b0e283633"
PROCESS_SHA="77609b84925779c4d2d9d967acf1e55f55a068d03f642b7710e164f7c6d3cdbe"
def need(v,m):
 if not v:raise AssertionError(m)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def dump(path,value):
 with path.open("x")as f:json.dump(value,f,sort_keys=True,indent=2,allow_nan=False);f.write("\n")
def load(path,name,pin=None):
 raw=path.read_bytes();need(pin is None or sha(raw)==pin,"whole source binding")
 m=importlib.util.module_from_spec(importlib.util.spec_from_file_location(name,path));sys.modules[name]=m
 exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def check(output):
 output.mkdir(parents=True,exist_ok=False)
 c_raw=(HERE/"source-contract.json").read_bytes();c=json.loads(c_raw)
 for name,pin in c["local_inputs"].items():need(sha((HERE/name).read_bytes())==pin,"all new complete source identities")
 old={name:(ORIGINAL/name).read_bytes()for name in c["original_inputs"]}
 need(len(old)==22 and {str(f.relative_to(ORIGINAL))for f in ORIGINAL.rglob("*")if f.is_file()}==set(old),"complete frozen22 source census")
 for name,row in c["original_inputs"].items():need(len(old[name])==row["bytes"]and sha(old[name])==row["sha256"]and(HERE/"origins/original-22"/name).read_bytes()==old[name],"whole original22 bytes")
 der=json.loads((HERE/"binding-derivation.json").read_bytes());inverses=[]
 for name,row in der["files"].items():
  current=(HERE/name).read_bytes();restored=current
  for edit in reversed(row["edits"]):
   after=edit["after"].encode();before=edit["before"].encode()
   need(restored.count(after)==edit["count"],"complete inverse occurrences")
   restored=restored.replace(after,before)
  need(restored==old[row["original_name"]]==row["original_complete_text"].encode()and sha(restored)==row["original_sha256"],"complete original file inverse")
  inverses.append(dict(name=name,current_sha256=sha(current),original_sha256=sha(restored),edits=len(row["edits"]),whole_byte_equal=True))
 reader=load(HERE/"read_record.py","role7_new_pure_transport_control_reader",c["local_inputs"]["read_record.py"])
 s=reader.boot(c["original_native_source_contract_sha256"])
 need(reader.pure_binding(s,sha(c_raw))==c,"actual explicit pure source binding")
 wrong_digest_rejected=False
 try:reader.pure_binding(s,"0"*64)
 except AssertionError:wrong_digest_rejected=True
 need(wrong_digest_rejected,"incorrect external pure contract digest refused")
 physical=load(HERE/"physical_replay.py","role7_new_pure_transport_control_physical",c["local_inputs"]["physical_replay.py"])
 oldphysical=load(ORIGINAL/"physical_replay.py","role7_original_failed_transport_physical",c["original_physical_reader_sha256"])
 need(physical.SOURCE==s.SOURCE_SHA==c["source_sha256"]and physical.NATIVE==s.NATIVE_SHA==c["native_sha256"],"literal identities chosen from independent admitted contract")
 report=physical.jsonfile(ACTUAL/"report.json",NATIVE_REPORT_SHA);processes=physical.jsonfile(ACTUAL/"native-processes.json",PROCESS_SHA)
 need(report["native_sha256"]==c["native_sha256"]and report["source_contract_sha256"]==c["original_native_source_contract_sha256"]and report["frames"]==25 and len(processes)==1,"actual complete native scope")
 process=processes[0];directory=ACTUAL/process["path"]
 mapping={"requests.frames.bin":"requests_sha256","responses.frames.bin":"responses_sha256","owner-events.jsonl":"owner_events_sha256","transport.json":"transport_sha256","native-terminal.json":"terminal_sha256"}
 base={name:physical.read(directory/name,process[key])for name,key in mapping.items()}
 wire=types.SimpleNamespace(Session=object);Replay=physical.replay_class(wire);OriginalReplay=oldphysical.replay_class(wire)
 baseline=Replay(directory,process,None)
 need(baseline.frames==0 and len(baseline.requests)==len(baseline.responses)==len(baseline.events)==25,"all25 envelopes and event headers; zero frames replayed")
 for i,row in enumerate(baseline.transport["rows"]):need(row==dict(frame=i+1,pid=process["pid"],response_bytes=len(baseline.responses[i]),stdin_open=True),"all25 original transport rows exactly match complete response envelope lengths")
 old_refused=False
 try:OriginalReplay(directory,process,None)
 except AssertionError as e:
  need(str(e)=="complete actual native transport receipt","same old native identity failure");old_refused=True
 need(old_refused,"unchanged original reader reproduces real e61c failure on actual receipts")
 def encode(o):return(json.dumps(o,sort_keys=True,indent=2)+"\n").encode()
 def mutate_record(name,field,value,remove=False,extra=False):
  rows=dict(base);obj=json.loads(rows[name])
  if remove:obj.pop(field)
  else:obj[field]=value
  rows[name]=encode(obj);return rows,dict(process),True
 def tr(field,value=None,remove=False):return mutate_record("transport.json",field,value,remove)
 def term(field,value):return mutate_record("native-terminal.json",field,value)
 variants=[
  ("transport-missing-pid",tr("pid",remove=True)),("transport-extra-field",tr("unknown",0)),
  ("transport-wrong-pid",tr("pid",process["pid"]+1)),("transport-wrong-count",tr("frames",26)),
  ("transport-old1409-image",tr("executable_sha256",oldphysical.NATIVE)),("transport-nonzero-exit",tr("exit_code",1)),
  ("transport-response-after-EOF",tr("responses_before_stdin_eof",False)),("transport-EOF-integer-not-true",tr("responses_before_stdin_eof",1)),
  ("transport-missing-row",tr("rows",baseline.transport["rows"][:-1])),("transport-extra-row",tr("rows",baseline.transport["rows"]+[baseline.transport["rows"][-1]])),
  ("terminal-wrong-pid",term("pid",process["pid"]+1)),("terminal-wrong-count",term("frames",26)),
  ("terminal-nonzero-exit",term("exit_code",1)),("terminal-old1409-image",term("executable_sha256",oldphysical.NATIVE)),
  ("terminal-stdin-open",term("stdin_closed",False)),("terminal-stdout-not-EOF",term("stdout_EOF_observed_by_frozen_finish",False)),
  ("terminal-stderr-not-EOF",term("stderr_EOF_observed_by_frozen_finish",False)),("terminal-wrong-finish-source",term("frozen_finish_source_sha256","0"*64)),
  ("terminal-wrong-Owner-events-SHA",term("owner_events_sha256","0"*64)),("terminal-wrong-Owner-events-length",term("owner_events_bytes",len(base["owner-events.jsonl"])+1))]
 bad_process=dict(process);bad_process["frames"]=26;variants.append(("process-wrong-frame-count",(dict(base),bad_process,True)))
 bad_process=dict(process);bad_process["pid"]+=1;variants.append(("process-wrong-pid",(dict(base),bad_process,True)))
 rows=dict(base);rows["requests.frames.bin"]=rows["requests.frames.bin"][:-1];variants.append(("request-stream-truncated",(rows,dict(process),True)))
 rows=dict(base);rows["responses.frames.bin"]=b"X"+rows["responses.frames.bin"][1:];variants.append(("response-envelope-wrong-tag",(rows,dict(process),True)))
 rows=dict(base);rows["owner-events.jsonl"]=b"\n".join(rows["owner-events.jsonl"].splitlines()[:-1])+b"\n";variants.append(("missing-Owner-event",(rows,dict(process),True)))
 rows,proc,_=tr("pid",process["pid"]+1);variants.append(("transport-digest-mismatch",(rows,proc,False)))
 need(len(variants)==26 and len({name for name,_ in variants})==26,"all26 actual transport negative domains")
 records=[]
 for ordinal,(label,(rows,proc,rehash))in enumerate(variants):
  fixture=output/("control-%02d"%ordinal);fixture.mkdir()
  for name,raw in rows.items():
   (fixture/name).write_bytes(raw)
   if rehash:proc[mapping[name]]=sha(raw)
  try:Replay(fixture,proc,None)
  except (AssertionError,ValueError,KeyError,TypeError)as e:
   record=dict(index=ordinal,label=label,refused=True,exception=type(e).__name__,reason=str(e),actual_baseline_report_sha256=NATIVE_REPORT_SHA,files={n:dict(bytes=len(raw),sha256=sha(raw))for n,raw in rows.items()},process=proc)
   dump(fixture/"result.json",record);records.append(record)
  else:
   dump(fixture/"result.json",dict(index=ordinal,label=label,refused=False));raise AssertionError("invalid actual transport accepted: "+label)
 for name,raw in old.items():need((ORIGINAL/name).read_bytes()==raw,"all22 immutable inputs remain unchanged")
 result=dict(status="PASS_ROLE7_EXPLICIT_PURE_BINDING_AND_REAL25_FRAME_TRANSPORT_SOURCE_CONTROLS_ONLY",whole_original22_bytes=True,whole_file_inverses=inverses,actual_transport_initialization_positive=1,actual_complete_transport_rows=25,negative_transport_controls=len(records),original_failed_reader_refusal=1,wrong_external_pure_contract_refusal=1,native_or_Torch_executed=False,Owner_tensor_predicates_replayed=False,frames_consumed=0,old_pure_failure_retained=True,records=records)
 dump(output/"report.json",result);return result
