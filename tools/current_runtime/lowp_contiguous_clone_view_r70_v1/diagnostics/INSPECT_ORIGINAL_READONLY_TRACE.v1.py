import gzip,hashlib,json,resource,signal,zlib
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15)
D=Path("/home/qq/HeptaTorch-work/owner-memory-format-extension-r70-v1/actual-readonly-first97-v1")
p=D/"half_dtype_audit.trace.json.gz";packed=p.read_bytes();assert len(packed)==1639895 and hashlib.sha256(packed).hexdigest()=="41d1b1952dc8f3b93e53efe09125d27d7ce120f7751701890000a2c6731d70a7"
z=zlib.decompressobj(31);h=hashlib.sha256();count=0
for at in range(0,len(packed),65536):
 b=z.decompress(packed[at:at+65536]);h.update(b);count+=len(b)
b=z.flush();h.update(b);count+=len(b);assert z.eof and not z.unused_data and not z.unconsumed_tail and count==36824448 and h.hexdigest()=="169bebf4f5cfd07572b9307334265c0104743f6164cdb1e79ceb820fa4fca61f"
names={"half_dtype_audit","f64_dtype_audit","scalar_previous_dtype_audit","halfclone2806_global_dtype_audit","history_audit","halfmmad2962_node_valid","halfclone2806_node_valid","halfclone2806_clone_structure","u1542_rankn_adview_admit","native_half_cast_fill_audit_r47_v1","halfad2774_geometry","typed_autograd217_gradient_structure","adam_rankn_lowp_dtype_fallback_v1","rankn_adview_admit","halfmmad2962_previous_u1542_rankn_adview_admit"}
out=[];in_events=False;buf=None;event_count=0
with gzip.open(p,"rt",encoding="utf-8")as f:
 for line in f:
  if not in_events:
   if line=='  "events": [\n':in_events=True
   continue
  if line=="  ],\n":assert buf is None;break
  if line=="    {\n":assert buf is None;buf=[line];continue
  assert buf is not None;buf.append(line)
  if line in("    },\n","    }\n"):
   raw="".join(buf).rstrip();raw=raw[:-1]if raw.endswith(",")else raw;e=json.loads(raw);event_count+=1
   if e["event"]in("enter","return","exception")and(e["function"]in names or e["event"]=="exception"):out.append(e)
   buf=None
assert in_events and buf is None
j={"schema":"heptatorch.lowp-contiguous32.existing-readonly-trace-inspection.v1","all_original_trace_bytes_checked":True,"new_VM_executed":False,"native_executed":False,"events_total":event_count,"selected_events":out,"original_trace_SHA256":h.hexdigest(),"original_readonly_guard_failure_preserved":True}
raw=(json.dumps(j,sort_keys=True,indent=2)+"\n").encode();o=D/"READONLY_TRACE_INSPECTION.json"
with o.open("xb")as f:assert f.write(raw)==len(raw)
assert o.read_bytes()==raw
print(json.dumps({"path":str(o),"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest(),"events_total":event_count,"selected_events":len(out)}))
