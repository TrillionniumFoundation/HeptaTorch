import hashlib,json,resource,signal,time,zlib
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15)
R=Path("/home/qq/HeptaTorch-work/owner-memory-format-extension-r70-v1")
D=R/"actual-readonly-postbackward140-candidate-v3"
OUT=R/"postbackward140-candidate-static-trace-v2";OUT.mkdir(exist_ok=False)
start=time.monotonic();cpu=time.process_time()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def ident(p):return tuple(str(getattr(p.stat(),k))for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns","st_mode"))
inputs=[]
def read(p,w):
 a=ident(p);b=p.read_bytes();assert ident(p)==a and not p.is_symlink();assert all(pin(b)[k]==v for k,v in w.items())
 inputs.append(dict(path=str(p),content=pin(b),physical_decimal_strings=a));return b
def write(name,obj):
 b=(json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+"\n").encode();p=OUT/name
 with p.open("xb")as f:assert f.write(b)==len(b)
 assert p.read_bytes()==b;return dict(path=str(p),content=pin(b))
rawreport=read(D/"REPORT.json",dict(bytes=16541,sha256="6b44a47a29f29da7000c4fb91f6ed4ce545349a089d263e35531c75dc7ca1123"))
r=json.loads(rawreport);assert r["status"]=="RECORDED_CANDIDATE_GLOBAL_AUDIT_PREFIX_UNTIL_READONLY_WRITE_GUARD"
assert r["Owner_mutation"]is False and r["new_native_processes"]==0 and r["all_input_bytes_and_physical_after_equal"]is True
packed=read(Path(r["observations"][0]["trace"]["path"]),r["observations"][0]["trace"]["content"])
expected=r["observations"][0]["decoded"]
z=zlib.decompressobj(31);h=hashlib.sha256();g=hashlib.sha1(b"blob "+str(expected["bytes"]).encode()+b"\0")
total=0;carry=b"";in_events=False;ended_events=False;event_lines=[];event_count=0;stack=[];selected=[];calls=[];writes=[];nines=[];terrors=[]
def event(e):
 global event_count
 i=event_count;event_count+=1
 kind=e["event"];name=e["function"]
 if kind=="enter":
  parent=stack[-1]["function"]if stack else None
  stack.append(dict(function=name,arguments=e["arguments"],parent=parent,index=i))
  if name=="terror":terrors.append(dict(index=i,event=e))
 elif kind in("return","exception"):
  assert stack and stack[-1]["function"]==name
  call=stack.pop()
  if call["parent"]=="halfclone2806_global_dtype_audit":
   calls.append(dict(enter_index=call["index"],terminal_index=i,function=name,arguments=call["arguments"],terminal=kind,result=e.get("result"),error=e.get("message")))
 if name=="halfclone2806_global_dtype_audit"or(name=="to_view_audit"and kind in("enter","return","exception")):
  selected.append(dict(index=i,event=e))
 if kind=="operation"and name=="halfclone2806_global_dtype_audit"and e["op"]=="select"and e["result"]==9:nines.append(dict(index=i,event=e))
 if kind=="production_write_rejected_without_mutation":writes.append(dict(index=i,event=e,call_stack=[x["function"]for x in stack]))
def line(s):
 global in_events,ended_events,event_lines
 if not in_events and not ended_events:
  if s==b'  "events": [\n':in_events=True
  return
 if in_events:
  if s==b"  ],\n":
   assert not event_lines;in_events=False;ended_events=True;return
  if not event_lines:assert s==b"    {\n"
  event_lines.append(s)
  if s in(b"    },\n",b"    }\n"):
   b=b"".join(event_lines).strip()
   if b.endswith(b","):b=b[:-1]
   event(json.loads(b));event_lines=[]
def decoded(chunk):
 global total,carry
 total+=len(chunk);h.update(chunk);g.update(chunk);carry+=chunk
 complete_lines=carry.split(b"\n");carry=complete_lines.pop()
 for a in complete_lines:line(a+b"\n")
for at in range(0,len(packed),65536):decoded(z.decompress(packed[at:at+65536]))
decoded(z.flush())
assert z.eof and not z.unused_data and not z.unconsumed_tail and not carry and ended_events and not event_lines
assert total==expected["bytes"]and h.hexdigest()==expected["sha256"]and g.hexdigest()==expected["git_blob_sha"]
assert not stack and len(writes)==1 and not terrors and not nines
assert "to_view_audit"in writes[0]["call_stack"]
def observed(name,node):
 return any(x["function"]==name and x["arguments"][-1]==node and x["terminal"]=="return"and x["result"]==1 for x in calls)
assert observed("halfclone2806_binding_valid",1)
assert observed("normalization_cast_graph_r46_v1",1)and observed("normalization_cast_graph_r46_v1",8)
source=read(R/"postbackward-audit-repair-v1/result-v1/package/source82/tools/current_runtime/source/runtime.hepta",dict(bytes=16424047,sha256="edfffb250db30637cc35ead1a326c23c1047956a53710a2286b045a0fde0c9e6"))
a=source.index(b"fn halfclone2806_global_dtype_audit(");b=source.index(b"\nfn ",a)+1;body=source[a:b]
assert pin(body)["sha256"]=="cfcde8c39a16a835b7fb957e630e9c7923eb303ec9c8be95f014f0cca70be4a2"
report=dict(schema="heptatorch.lowp-contiguous32.candidate140.complete-stream-trace-analysis.v2",status="PASS_NEW_SCOPED_BRANCH_AND_ALL_PRIOR_CHECKS_TO_ORIGINAL_TO_VIEW_WRITE",all_trace_bytes=total,all_trace_events=event_count,trace=expected,original_readonly_report=pin(rawreport),selected_complete_global_events=selected,complete_direct_global_calls=calls,global_select9_events=nines,terror_calls=terrors,first_original_write= writes[0],full_changed_body=dict(content=pin(body),text=body.decode()),inputs=inputs,Owner_unmodified=True,HIA_or_native_executed_by_this_reader=False,whole_public53_or_global_return_qualified=False,old_global_scratch_write_remains_blocked=True,CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,maxrss_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,limits=dict(CPU_seconds=10,wall_seconds=15,address_space_bytes=268435456))
assert report["CPU_seconds"]<=10 and report["wall_seconds"]<=15
p=write("REPORT.json",report)
print(json.dumps(dict(status=report["status"],report=p,events=event_count,global_calls=len(calls),first_write_stack=writes[0]["call_stack"],CPU_seconds=report["CPU_seconds"],wall_seconds=report["wall_seconds"])))
