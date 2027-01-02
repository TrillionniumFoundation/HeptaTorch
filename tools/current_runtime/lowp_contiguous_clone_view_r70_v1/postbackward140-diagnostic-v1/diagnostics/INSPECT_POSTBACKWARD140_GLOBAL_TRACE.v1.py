import gzip,hashlib,json,lzma,re,resource,signal,struct,time,zlib
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15)
R=Path("/home/qq/HeptaTorch-work/owner-memory-format-extension-r70-v1")
D=R/"actual-readonly-postbackward140-global-v2"
OUT=R/"postbackward140-static-trace-analysis-v1";OUT.mkdir(exist_ok=False)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def stable(p):
 s=p.stat();return tuple(str(getattr(s,k))for k in("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns"))
inputs=[]
def read(p,expected):
 before=stable(p);b=p.read_bytes();assert stable(p)==before and not p.is_symlink();assert all(pin(b)[k]==v for k,v in expected.items());inputs.append(dict(path=str(p),content=pin(b),physical_decimal_strings=before));return b
start=time.monotonic()
packed=read(D/"00-half_dtype_audit.trace.json.gz",dict(bytes=583543,sha256="524a50c4c6b2cec7dc502f68a626a08c5c01ca1f9a4069ee19fbb04c6e335f57"))
z=zlib.decompressobj(31);raw=z.decompress(packed)+z.flush();assert z.eof and not z.unused_data and not z.unconsumed_tail
assert pin(raw)["bytes"]==12813907 and pin(raw)["sha256"]=="d3cea2c06df6ba6e6385ec0c37049649ff9509ffd81f1b709757209af2b253bf"
trace=json.loads(raw);assert trace["failure"]["message"]=="read-only diagnostic reached a production write"and trace["production_stores"]==[]
names={"half_dtype_audit","f64_dtype_audit","scalar_previous_dtype_audit","halfclone2806_global_dtype_audit","history_audit","native_half_cast_fill_audit_r47_v1","u1542_rankn_adview_admit","adam_rankn_lowp_dtype_fallback_v1","to_view_audit"}
selected=[];first_nine=None;guarded=[]
for i,e in enumerate(trace["events"]):
 if e["event"]in("enter","return","exception")and e["function"]in names:selected.append(dict(index=i,event=e))
 if e["event"]=="operation"and e["function"]=="halfclone2806_global_dtype_audit":
  selected.append(dict(index=i,event=e))
  if first_nine is None and e["op"]=="select"and e["result"]==9:first_nine=dict(index=i,event=e)
 if e["event"]=="production_write_rejected_without_mutation":guarded.append(dict(index=i,event=e))
old=json.loads(read(R/"actual-lawful-prefix1-v1/case-010/owners/census-0000.json",dict(bytes=3965,sha256="edebe95e6c326394774193f02ac505f02e64db3cca3312e39a6d9f0d28162933")))
new=json.loads(read(R/"actual-lawful-postbackward140-v1/case-010/owners/census-0000.json",dict(bytes=6362,sha256="b8a80ef350e101e76c0407c79a5e795852fd95769e105e73404f50a2349be47a")))
diff=[]
for node in sorted(set(old["all_live_descriptors84"])|set(new["all_live_descriptors84"]),key=int):
 a=old["all_live_descriptors84"].get(node);b=new["all_live_descriptors84"].get(node)
 if a is None or b is None:diff.append(dict(node=node,before=None if a is None else list(map(str,a)),after=None if b is None else list(map(str,b))))
 else:
  fields=[dict(offset=i*8,before_decimal=str(x),after_decimal=str(y))for i,(x,y)in enumerate(zip(a,b))if x!=y]
  if fields:diff.append(dict(node=node,changed_fields=fields))
source=read(R/"clone-view-repair-v1/result-v1/package/source82/tools/current_runtime/source/runtime.hepta",dict(bytes=16419917,sha256="4a70fd0cf6c233ed2219ec055addd887294e25dda02699be5d9a0fc870d6b533"))
matches=list(re.finditer(rb"^fn ([A-Za-z0-9_]+)\(",source,re.M));bodies={m[1].decode():source[m.start():(matches[i+1].start()if i+1<len(matches)else len(source))].decode()for i,m in enumerate(matches)}
selected_bodies={name:bodies[name]for name in sorted(names)}
def write(name,j):
 b=(json.dumps(j,sort_keys=True,indent=2)+"\n").encode();p=OUT/name
 with p.open("xb")as f:assert f.write(b)==len(b)
 assert p.read_bytes()==b;return dict(path=str(p),content=pin(b))
body_record=write("COMPLETE_GLOBAL_SOURCE_CONTEXT.json",selected_bodies)
report=dict(schema="heptatorch.lowp-contiguous32.postbackward140.static-full-trace-analysis.v1",status="PASS_COMPLETE_EXISTING_TRACE_AND_DESCRIPTOR_COMPARISON",original_trace=pin(raw),all_trace_events=len(trace["events"]),first_global_select_nine=first_nine,selected_original_events=selected,production_write_guard_events=guarded,whole_owner_field_differences_decimal=diff,complete_source=body_record,inputs=inputs,no_HIA_or_native_execution=True,Owner_unmodified=True,global_HIA_return_not_observed=True,original_global_write_guard_preserved=True,wall_seconds=time.monotonic()-start)
p=write("REPORT.json",report);print(json.dumps(dict(report=p,first_global_select_nine=first_nine,descriptor_changed_nodes=[x["node"]for x in diff],selected_events=len(selected),guard_events=len(guarded))))
