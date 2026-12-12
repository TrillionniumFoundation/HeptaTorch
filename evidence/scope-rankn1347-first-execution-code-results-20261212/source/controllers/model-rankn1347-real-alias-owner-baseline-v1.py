#!/usr/bin/env python3
"""Bind actual alias Owners and replay a whole real audit frame through unchanged HIA."""
from pathlib import Path
import hashlib,importlib.util,json,lzma,re,struct,sys,time,traceback
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");C=B/"continuation-inputs";T=B/"HeptaTorch/tools/current_runtime"
N=B/"tensor-rankn-geometry-draft-v1/alias-native2268-v1";S=B/"tensor-rankn-geometry-draft-v1/source-v2"
O=B/"rankn1347-controlled-owner-baseline-model-v1"
SOURCE="b89a3cc39b88e5575c55b318c643ed599760b25d875026b6c1406918b0e8bc94"
ENGINE=C/"model-rrelu-saved-order-entry-v4.py";ENGINE_SHA="9d28371731ef4310ef5c43fe2e86d7da043abbc2ffa19e18555f37bb61a80894"
watched={}
def sha(b):return hashlib.sha256(b).hexdigest()
def need(v,m):
 if not v:raise AssertionError(m)
def read(p,pin=None):
 p=Path(p);a=p.stat();b=p.read_bytes();z=p.stat()
 need((a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(z.st_dev,z.st_ino,z.st_size,z.st_mtime_ns,z.st_ctime_ns)and len(b)==a.st_size and(pin is None or sha(b)==pin),"whole stable input "+str(p))
 x=dict(bytes=len(b),sha256=sha(b));need(str(p)not in watched or watched[str(p)]==x,"one whole identity");watched[str(p)]=x;return b
def dump(p,v):
 with p.open("x")as f:json.dump(v,f,sort_keys=True,indent=2,allow_nan=False);f.write("\n")
def owner(info):
 packed=read(N/info["path"],info["compressed_sha256"]);raw=lzma.decompress(packed)
 need(len(packed)==info["compressed_bytes"]and len(raw)==info["bytes"]and sha(raw)==info["sha256"],"complete actual captured Owner");return raw
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"pure bounded source model")
 O.mkdir(exist_ok=False);stage="read";started=time.monotonic()
 try:
  report=json.loads(read(N/"report.json","1a377c8759e0d40be21d06b6dbe50836e92fb76124db07a38982d0aac0c9df07"))
  actual=[json.loads(x)for x in read(N/"actual.jsonl",report["actual_sha256"]).splitlines()]
  need(len(actual)==2268 and report["source_sha256"]==SOURCE,"complete actual alias census")
  row=next(x for x in actual if x["dtype"]==0 and x["rank"]==5 and all(x["before"]["identities"][k]["geometry_hold"]>0 for k in("source","first","second")))
  processes=json.loads(read(N/"native-processes.json",report["native_processes_sha256"]));process=processes[row["index"]//16]
  folder=N/process["path"];events=[json.loads(x)for x in read(folder/"owner-events.jsonl",process["owner_events_sha256"]).splitlines()]
  requests=read(folder/"requests.frames.bin",process["requests_sha256"]);responses=read(folder/"responses.frames.bin",process["responses_sha256"])
  frames=[];qi=ri=0
  for index,event in enumerate(events,1):
   need(qi+16<=len(requests)and ri+16<=len(responses),"whole transport headers")
   qm,qn=struct.unpack_from("<8sQ",requests,qi);rm,rn=struct.unpack_from("<8sQ",responses,ri);qi+=16;ri+=16
   need(qm==b"HTOWNR01"and rm==b"HTOWNS01","original transport envelopes")
   request=requests[qi:qi+qn];response=responses[ri:ri+rn];qi+=qn;ri+=rn
   need(len(request)==qn==event["request_bytes"]and len(response)==rn==event["response_bytes"]and event["frame"]==index and sha(request)==event["request_sha256"]and sha(response)==event["response_sha256"],"every complete original batch frame")
   if row["first_frame"]<=index<=row["last_frame"]:
    frames.append(dict(event=event,request_hex=request.hex(),response_hex=response.hex(),opcode=struct.unpack_from("<Q",request,32)[0]))
  need(qi==len(requests)and ri==len(responses)and len(events)==process["frames"],"entire actual child streams consumed")
  phase="case-%04d-alias-mutator"%row["index"]
  selected=next(f for f in frames if f["event"]["phase"]==phase and f["opcode"]==53)
  request=bytes.fromhex(selected["request_hex"]);response=bytes.fromhex(selected["response_hex"])
  before=owner(selected["event"]["before"]);after=owner(selected["event"]["after"])
  need(before==after,"actual successful audit preserves every Owner byte")
  (O/"actual-before-owner.bin").write_bytes(before);(O/"actual-after-owner.bin").write_bytes(after)
  (O/"actual-audit-request.bin").write_bytes(request);(O/"actual-audit-response.bin").write_bytes(response)
  dump(O/"selected-complete-case.json",dict(actual=row,process=process,frames=frames,baseline_frame=selected))
  raw=read(ENGINE,ENGINE_SHA);old=b'need(len(bodies)==1177,"complete runtime functions")';new=b'need(len(bodies)==1347,"complete runtime functions")'
  need(raw.count(old)==1,"unique declaration count binding");adapted=raw.replace(old,new)
  need(adapted.count(new)==1 and adapted.replace(new,old)==raw,"whole original engine byte inverse")
  (O/"engine1347.py").write_bytes(adapted);dump(O/"engine-whole-inverse.json",dict(original_path=str(ENGINE),original_sha256=ENGINE_SHA,original_text=raw.decode(),derived_sha256=sha(adapted),old=old.decode(),new=new.decode(),native_executed=False))
  sp=importlib.util.spec_from_file_location("rankn_actual1347_entry_engine",O/"engine1347.py");m=importlib.util.module_from_spec(sp);sys.modules[sp.name]=m
  exec(compile(adapted,str(O/"engine1347.py"),"exec",dont_inherit=True,optimize=0),m.__dict__)
  candidate=read(S/"aggregate.hepta",SOURCE);stage="whole-actual-audit-entry"
  e=m.make_engine(candidate,before,request,O);observed=m.run_entry(e,request)
  need(observed==response and bytes(e["buffers"][1])==after,"complete actual native response and complete Owner reproduced")
  stage="direct-audit";zero=e["run"]("so_audit",[1],None)
  need(zero==0 and bytes(e["buffers"][1])==after,"internal so_audit0 and no physical changes")
  roles={}
  for name,identity in row["before"]["identities"].items():
   handle=identity["public_handle"];node=e["run"]("rankn_lookup",[1,handle],None)
   need(node>0,"actual complete rankN lookup")
   ptr=e["run"]("dptr",[1,node],None);phys=e["run"]("object_address",[1,ptr],None)
   words=list(struct.unpack_from("<84Q",after,phys));hold=words[13]if words[0]>4 else 0
   slots=struct.unpack_from("<Q",after,139264+16)[0]
   def slot(kind,token):return 139264+128+((kind-1)*slots+(token&0xffffff)-1)*64
   geometry=None
   if hold:
    hr=slot(6,hold);storage=struct.unpack_from("<Q",after,hr+16)[0];sr=slot(2,storage);base=139264+144+552*slots+struct.unpack_from("<Q",after,sr+16)[0]
    geometry=dict(hold=hold,hold_physical=hr,storage=storage,storage_physical=sr,buffer_physical=base,bytes=words[14])
   roles[name]=dict(handle=handle,node=node,descriptor_physical=phys,descriptor_words=words,geometry=geometry)
  need(bytes(e["buffers"][1])==after,"all actual lookups leave full Owner unchanged")
  dump(O/"roles.json",roles);dump(O/"engine-execution.json",m.engine_record(e))
  for p,x in m.watched.items():read(Path(p),x["sha256"])
  for p,x in list(watched.items()):read(Path(p),x["sha256"])
  dump(O/"input-inventory.json",watched)
  result=dict(status="PASS_ACTUAL_ALIAS_AUDIT_ENTRY_AND_WHOLE_OWNER_MODEL",source_sha256=SOURCE,case_index=row["index"],frame=selected["event"]["frame"],
   complete_batch_frames=len(events),complete_selected_case_frames=len(frames),Owner_bytes=len(after),Owner_sha256=sha(after),response_sha256=sha(response),
   direct_so_audit_return=zero,outer_status=struct.unpack_from("<Q",response,24)[0],record_value=struct.unpack_from("<Q",response,48)[0],
   engine_original_sha256=ENGINE_SHA,engine_derived_sha256=sha(adapted),roles_sha256=sha((O/"roles.json").read_bytes()),
   native_executed=False,Torch_executed=False,OS_allocator_or_growth_executed=False,controlled_negative_cases_executed=0,source_mutants_executed=0,seconds=time.monotonic()-started)
  dump(O/"report.json",result);print(json.dumps(dict(report=result,report_sha256=sha((O/"report.json").read_bytes()))),flush=True)
 except BaseException:
  dump(O/"failure.json",dict(status="FAIL_MODEL",stage=stage,traceback=traceback.format_exc(),native_executed=False,Torch_executed=False));raise
if __name__=="__main__":main()
