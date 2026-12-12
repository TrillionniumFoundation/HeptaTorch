"""Pure full-entry coverage of all40 legacy fixtures; no native, OS allocator, or new oracle."""
from pathlib import Path
import hashlib,importlib.util,json,lzma,re,struct,sys,traceback
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
N=B/"tensor-rankn-geometry-draft-v1/legacy17-native-v4"
DIAG=B/"tensor-rankn-geometry-draft-v1/legacy17-v4-first-positive-diagnosis-v1"
I=B/"rankn1347-controlled-owner-baseline-model-v1"
ENGINE=B/"continuation-inputs/model-rrelu-saved-order-entry-v4.py"
ENGINE_SHA="9d28371731ef4310ef5c43fe2e86d7da043abbc2ffa19e18555f37bb61a80894"
MANIFEST_SHA="5e2fe3823dddd76076c9caff74fc52c39369eb4f97ee2348182ab4f140b1a6be"
REPORT_SHA="4c98c4ca6f3430f2abf777c64da54cf2d5d480f94313dea5087ce6a3259094c5"
def check(s,c,gate,rows,w,O,bind):
 need=s.need;sha=s.sha;O=Path(O);O.mkdir(exist_ok=False)
 report=json.loads(bind(DIAG/"report.json",REPORT_SHA))
 manifest=json.loads(bind(DIAG/"input-manifest.json",MANIFEST_SHA))
 def oldread(p):
  row=manifest[str(p)];raw=bind(p,row["sha256"]);need(len(raw)==row["bytes"],"whole original failed input extent");return raw
 def frames(raw,magic):
  out=[];at=0
  while at<len(raw):
   need(at+16<=len(raw),"whole original frame header");m,n=struct.unpack_from("<8sQ",raw,at);at+=16
   need(m==magic and 32<=n<=1048576 and at+n<=len(raw),"original frame bounds")
   out.append(raw[at:at+n]);at+=n
  need(at==len(raw),"all original frame bytes");return out
 requests=frames(oldread(N/"native-000/requests.frames.bin"),b"HTOWNR01")
 responses=frames(oldread(N/"native-000/responses.frames.bin"),b"HTOWNS01")
 events=[json.loads(x)for x in oldread(N/"native-000/owner-events.jsonl").splitlines()]
 need(len(requests)==len(responses)==len(events)==report["frames"]==929,"entire failed prefix frame census")
 cache={}
 def owner(row):
  if row["sha256"]not in cache:
   packed=oldread(N/row["path"]);raw=lzma.decompress(packed)
   need(len(packed)==row["compressed_bytes"]and sha(packed)==row["compressed_sha256"]and len(raw)==row["bytes"]==row["length"]and sha(raw)==row["sha256"],"complete unmodified native Owner")
   cache[row["sha256"]]=raw
  return dict(pointer=row["pointer"],length=row["length"],live=row["live"],bytes=cache[row["sha256"]])
 for i,(q,r,event)in enumerate(zip(requests,responses,events),1):
  need(event["frame"]==i and event["request_sha256"]==sha(q)and event["response_sha256"]==sha(r)and event["request_bytes"]==len(q)and event["response_bytes"]==len(r),"all original requests and responses pinned")
  owner(event["before"]);owner(event["after"])
 need(events[-1]==report["final_event"]and requests[-1].hex()==report["final_request_hex"]and responses[-1].hex()==report["final_response_hex"],"actual failed frame identity")
 first=next(i for i,e in enumerate(events)if e["phase"]=="legacy-00-fixture-00-setup")
 baseline=owner(events[first]["before"])
 init_status,init_records=w.parse(responses[0]);drop_status,drop_records=w.parse(responses[1])
 need(first==2 and struct.unpack_from("<Q",requests[0],32)[0]==97 and init_status==drop_status==0 and len(init_records)==len(drop_records)==1 and struct.unpack_from("<8Q",requests[1],32)==(41,init_records[0]["value"],0,0,0,0,0,0) and owner(events[1]["after"])==baseline,"actual fixed count initializer is97-create then41-release, not an assumed audit command")
 ir=json.loads(bind(I/"report.json","43a236a82367373b80c6a836d1e62091045a1b31d03ea96ca03e822d06c594d6"))
 engine=bind(I/"engine1347.py",ir["engine_derived_sha256"]);original=bind(ENGINE,ENGINE_SHA)
 before=b'need(len(bodies)==1177,"complete runtime functions")';after=b'need(len(bodies)==1347,"complete runtime functions")'
 need(original.count(before)==engine.count(after)==1 and original.replace(before,after)==engine and engine.replace(after,before)==original,"entire original actual-entry engine byte inverse")
 inverse=json.loads(bind(I/"engine-whole-inverse.json"));need(inverse["original_text"].encode()==original and inverse["derived_sha256"]==sha(engine),"complete preserved engine inverse")
 m=s.load(I/"engine1347.py","rankn_legacy_actual_source_entry_engine",sha(engine),bind)
 source=bind(s.S/"aggregate.hepta",s.SOURCE_SHA)
 owners=bind(s.D/"partition/units/owners.hepta","eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e")
 body=next(x.group(0)for x in re.finditer(rb"(?ms)^fn step_impl[(].*?^end\n",owners))
 failed=b"""block failed(of:mutbuf,originalf:buffer,trialf:buffer,statusf:u64,rw_failed:mutbuf)
  _ = owner.drop(trialf)
  sizef:u64 = call(of,statusf) {"function":"reply_error"}
  resultf:u32 = int.cast(sizef) {"mode":"wrap"}
  ret(originalf,resultf)
"""
 need(body.count(failed)==1,"exact real error normalization and original-Owner rollback block")
 state=s.helpers(bind);original_wire=w;w=state["ctx"]["wire"]
 need(Path(w.__file__)==Path(original_wire.__file__)and bind(Path(w.__file__),sha(Path(w.__file__).read_bytes()))==bind(Path(original_wire.__file__),sha(Path(original_wire.__file__).read_bytes())),"one exact frozen wire implementation with Session and Payload from the same module instance")
 packet_rows=[];function_pins={};primitive_pins={};all_model_reports=[]
 class Session(w.Session):
  def __init__(self,start,folder):
   self.folder=folder;folder.mkdir();self.start=dict(start);self.e=m.make_engine(source,start["bytes"],requests[-1],folder)
   self.frames=0;self.refusals=0;self.phase="source-model";self.finished=False;self.exit_code=None;self.pid=0
   need(self.e["run"]("so_audit",[1],None)==0 and bytes(self.e["buffers"][1])==start["bytes"],"actual HIA so_audit validates the exact captured baseline without any write")
  def owner(self):
   raw=bytes(self.e["buffers"][1]);return dict(pointer=self.start["pointer"],length=len(raw),live=self.start["live"],bytes=raw)
  def exchange(self,request):
   old=bytes(self.e["buffers"][1]);raw=m.run_entry(self.e,request);status=struct.unpack_from("<Q",raw,24)[0]
   if status:
    # Explicitly model only the fixed outer transaction's error normalization; no allocator/growth claim.
    need(self.e["run"]("native_targeted_grad_commit_error",[3,2,len(raw)],None)==0,"no semantic-error commit selected by these legacy format/handle failures")
    amount=self.e["run"]("reply_error",[2,status],None);need(amount==32,"real HIA canonical error extent")
    raw=bytes(self.e["buffers"][2][:amount]);self.e["buffers"][1][:]=old;self.refusals+=1
   self.frames+=1
   qs=struct.unpack_from("<8Q",request,32);rs=w.parse(raw)
   packet_rows.append(dict(phase=self.phase,frame=self.frames,opcode=qs[0],request_sha256=sha(request),response_sha256=sha(raw),outer_status=rs[0],record_fields=[sorted(x)for x in rs[1]],record_payload_lengths=[len(x["payload"])for x in rs[1]]))
   need(len(self.e["buffers"][1])==self.start["length"],"existing actual Owner capacity only; no modeled OS growth")
   return raw
  def finish(self):
   need(not self.finished,"one pure model finish");self.finished=True;self.exit_code=0
   record=m.engine_record(self.e)
   for name,pin in record["actual_HIA_functions"].items():
    need(name not in function_pins or function_pins[name]==pin,"one frozen function identity");function_pins[name]=pin
   primitive_pins.update(record["explicit_IO_boundaries"]);s.dump(self.folder/"engine-execution.json",record)
  def poll(self):return self.exit_code
 # First reproduce the true malformed positive exactly, including the actual outer error and whole Owner.
 original_session=Session(owner(events[-1]["before"]),O/"failed-original")
 oldresponse=original_session.exchange(requests[-1])
 need(oldresponse==responses[-1]and original_session.owner()==owner(events[-1]["after"]),"complete original failed response and all699024 Owner bytes reproduced")
 original_session.finish()
 oldpayload=struct.unpack_from("<10Q",requests[-1],96)
 need(oldpayload==(1,0,1,0,0,0,1,0,0,0),"actual wrongly ordered old geometry bytes")
 first_error=m.engine_record(original_session.e)["first_error"]
 need(first_error and first_error["requested_error"]==2 and any(x["name"]=="public_f64_empty_strided_view"and x["block"]=="b22"for x in first_error["stack"]),"actual unused-axis shape/stride check causes status2")
 corrected=bytearray(requests[-1]);struct.pack_into("<10Q",corrected,96,1,1,0,0,0,1,0,0,0,0)
 corrected_session=Session(owner(events[-1]["before"]),O/"corrected-same-owner")
 newresponse=corrected_session.exchange(bytes(corrected));newrecord=gate.legal_response(w,newresponse,111)[0]
 need(newrecord["value"]>0 and len(newrecord["payload"])==0,"unchanged success predicate on correctly encoded positive")
 meta=gate.legal_response(w,corrected_session.exchange(w.packet([(13,newrecord["value"],0)])),13)[0]
 # Original wire.meta is used; its exact fixed payload schema is checked independently below.
 decoded=w.meta(meta)
 need(decoded["rank"]==1 and decoded["numel"]==1 and decoded["shape"]==[1,0,0,0]and decoded["strides"]==[1,0,0,0]and decoded["storage_offset"]==0,"one-element strided-view geometry from frozen payload ABI")
 corrected_session.finish()
 allcounts=gate.counters();families=[];failures=[]
 for family in rows:
  session=Session(baseline,O/("family-%02d"%family["index"]))
  try:
   result=gate.execute(state,session,family,allcounts)
   need(result["index"]==family["index"]and len(result["fixtures"])==len(family["baselines"]),"all actual result constructors executed")
   families.append(result)
   print(json.dumps(dict(stage="complete-HIA-source-entry-family",family=family["index"],fixtures=len(result["fixtures"]),frames=session.frames)),flush=True)
  except Exception:
   failure=dict(family=family["index"],phase=session.phase,frames=session.frames,traceback=traceback.format_exc())
   failures.append(failure);s.dump(session.folder/"failure.json",failure)
   print(json.dumps(dict(stage="complete-HIA-source-entry-family-failed",family=family["index"],phase=session.phase,frames=session.frames)),flush=True)
  finally:session.finish()
 s.dump(O/"all-family-failures.json",failures);s.dump(O/"all-families.json",families);s.dump(O/"all-packets.json",packet_rows)
 need(not failures and len(families)==17,"every original family must fully pass; source-only diagnostics do not convert failures to acceptance")
 gate.final_check(rows,allcounts,w)
 need(allcounts["cases"]==17 and allcounts["extended_fixtures"]==40 and allcounts["expected_legacy_refusals"]==112,"all fixed family/fixture/refusal domains")
 for path,row in m.watched.items():bind(Path(path),row["sha256"])
 result=dict(status="PASS_ALL40_FIXED_FIXTURES_AND_ALL17_REPORT_BRANCHES_THROUGH_COMPLETE_HIA_ENTRY_MODEL_ONLY",counters=allcounts,modeled_packets=len(packet_rows),failed_original_job="1a268edcaf4-10ced-cc8a",failed_original_payload=list(oldpayload),corrected_payload=list(struct.unpack_from("<10Q",corrected,96)),original_native_frames_verified=929,original_complete_Owner_files=len(cache),source_sha256=s.SOURCE_SHA,
  native_executed=False,Torch_executed=False,OS_allocator_or_owner_growth_executed=False,qualification_transferred=False,outer_error_boundary_sha256=sha(body),engine_sha256=sha(engine),actual_HIA_functions=function_pins,explicit_IO_boundaries=primitive_pins)
 s.dump(O/"all-families.json",families);s.dump(O/"all-packets.json",packet_rows);s.dump(O/"report.json",result)
 return result
