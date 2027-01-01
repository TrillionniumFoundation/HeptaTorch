#!/usr/bin/env python3
"""Whole-read actual error traces and their unchanged HIA source; no model execution."""
import gzip,hashlib,json,os,re,resource,signal,stat,sys,time,zlib
from pathlib import Path
ROOT=Path("/tmp/heptatorch-where-composed7cd235-v1")
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2)+"\n").encode()
def read(p,w):
 assert not p.is_symlink()
 with p.open("rb") as f:
  a=os.fstat(f.fileno());b=f.read();z=os.fstat(f.fileno())
 fields=lambda s:[s.st_dev,s.st_ino,s.st_mode,s.st_uid,s.st_gid,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
 assert stat.S_ISREG(a.st_mode) and a.st_nlink==1 and fields(a)==fields(z)==fields(p.stat()) and len(b)==a.st_size and pin(b)==w
 return b,fields(a)
start=time.monotonic();cpu=time.process_time();resource.setrlimit(resource.RLIMIT_CPU,(30,30));resource.setrlimit(resource.RLIMIT_AS,(536870912,)*2);signal.alarm(60)
spec=json.loads(sys.stdin.buffer.read());runtime,physical=read(ROOT/"model-source/runtime.hepta",spec["runtime"])
defs={m[1]:m[0] for m in re.finditer(r"^fn ([A-Za-z0-9_]+)\([^\n]*\n.*?^end\n",runtime.decode(),re.M|re.S)};assert len(defs)==4483
names=["u1524_rankn_where_promoted_dtype","u1524_rankn_where_tensor","u1524_rankn_masked_select_admit","u1524_rankn_checked_broadcast_shape"]
out=ROOT/"error-boundary-source-review-composed-v1";out.mkdir(exist_ok=False)
rows=[]
for i in(20,21):
 case=ROOT/"actual"/("case-composed-v1-%02d"%i);raw,identity=read(case/"REPORT.json",spec["reports"][str(i)]);r=json.loads(raw)
 filename="candidate-where.trace.json.gz";traw,ti=read(case/filename,r["files"][filename]["stored"]);d=zlib.decompressobj(31);body=d.decompress(traw,67108865)
 assert len(body)<=67108864 and d.eof and not d.unused_data and not d.unconsumed_tail and pin(body)==r["files"][filename]["decoded"]
 trace=json.loads(body);frame=next(x for x in r["phases"]if x["name"]=="candidate-where")
 assert trace["first_trap"] is None and frame["first_trap"] is None and frame["header"]==[200,2 if i==20 else 7,0,0]
 assert r["oracle"]["status"]=="RAISED" and r["oracle"]["exception"]["type"]=="RuntimeError" and r["oracle"]["all_input_metadata_storage_versions_equal"] and all(v["whole_input_intervals_preserved"]for v in r["versions"])
 relevant=[n for n in trace["calls"] if any(t in n for t in("where","broadcast_shape","masked_select_admit"))]
 rows.append(dict(index=i,actual_report=pin(raw),report_physical_fields=identity,complete_trace_stored=pin(traw),complete_trace_decoded=pin(body),trace_physical_fields=ti,whole_gzip_CRC_ISIZE_EOF=True,actual_header=frame["header"],fixed_Torch_exception=r["oracle"]["exception"],first_trap=None,input_storage_descriptor_version_intervals_preserved=True,relevant_call_counts={n:trace["calls"][n]for n in relevant},relevant_blocks=[b for b in trace["blocks"]if b[0]in relevant],relevant_ordered_returns=[x for x in trace["returns"]if x["function"]in relevant]))
 for n in relevant:
  if n not in names:names.append(n)
sources=[]
for n in names:
 assert n in defs,n;b=defs[n].encode();(out/(n+".hepta")).write_bytes(b)
 sources.append(dict(name=n,path=str(out/(n+".hepta")),**pin(b),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()))
report=dict(status="PASS_WHOLE_ACTUAL_ERROR_TRACE_AND_SOURCE_EXTRACTION",runtime=pin(runtime),runtime_physical_fields=physical,cases=rows,sources=sources,model_or_native_executed=False,error_category_equivalence_requires_independent_source_review=True,Python_exception_message_ABI_equivalence_claimed=False,CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start)
raw=enc(report);(out/"REPORT.json").write_bytes(raw);signal.alarm(0);print(json.dumps(dict(status=report["status"],report=pin(raw),sources=len(sources))),flush=True)
