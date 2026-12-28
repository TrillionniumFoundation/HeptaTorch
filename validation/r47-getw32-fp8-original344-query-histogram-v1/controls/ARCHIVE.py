"""Archive existing immutable report bytes; no model/native execution."""
import base64,hashlib,json,os,resource,signal,stat,sys,time,zlib
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(30)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(e):
 p=Path(e["path"]);assert p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents))
 with p.open("rb")as f:
  s=os.fstat(f.fileno());a=tuple(getattr(s,k)for k in("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns"));assert stat.S_ISREG(s.st_mode)and s.st_nlink==1;b=f.read()
  for t in(os.fstat(f.fileno()),p.stat()):assert a==tuple(getattr(t,k)for k in("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns"))
 assert pin(b)=={k:e[k]for k in("bytes","sha256")};return b
def put(p,b):
 if type(b)is not bytes:b=enc(b)
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b;return dict(path=str(p),**pin(b))
def guard(event,args):
 if event in("subprocess.Popen","os.system","os.fork","os.forkpty")or event.startswith(("socket.connect","os.exec","os.spawn")):raise RuntimeError("archive only")
sys.addaudithook(guard)
qraw=sys.argv[1].encode();Q=json.loads(qraw);source=sys.argv[2].encode();assert pin(source)==Q["source"]
O=Path(Q["output"]);O.mkdir(parents=True,exist_ok=False);t=time.time_ns();cpu=time.process_time_ns()
put(O/"SOURCE.py",source);put(O/"INPUTS.raw.json",qraw)
H=json.loads(read(Q["handoff"]));raw=read(H["report"]);R=json.loads(raw)
assert R["status"]=="PASS_RECORD_ONLY_HISTOGRAM_AND_STATIC_CLIENT_CUSTODY"and R["original344_numerical_qualification"]is None
packed=zlib.compress(raw,9);transport=base64.b64encode(packed)+b"\n";p=put(O/"COMPLETE_HISTOGRAM_REPORT.json.zlib.b64",transport)
d=zlib.decompressobj();back=d.decompress(packed)+d.flush();assert d.eof and not d.unused_data and not d.unconsumed_tail and back==raw
cb=read(H["complete28"]["file"]);assert cb.endswith(b"\n")and b"\n"not in cb[:-1]and b"\r"not in cb
cp=base64.b64decode(cb[:-1],validate=True);assert pin(cp)==H["complete28"]["packed"]
d=zlib.decompressobj();decoded=d.decompress(cp)+d.flush();assert d.eof and not d.unused_data and not d.unconsumed_tail and pin(decoded)==H["complete28"]["decoded"]
C=json.loads(decoded);I=json.loads(C["source_index_whole_utf8"]);assert C["source_index"]==R["source_index"]
assert pin(C["source_index_whole_utf8"].encode())=={k:R["source_index"][k]for k in("bytes","sha256")}
modules={}
for role in("client14","canonical_client14"):
 assert len(C["groups"][role])==14
 for rel,x in C["groups"][role].items():
  b=x["whole_utf8"].encode();assert x["file"]==I[role][rel]and pin(b)=={k:I[role][rel][k]for k in("bytes","sha256")}
  if rel in("heptatorch/_native.py","heptatorch/_grad_mode.py","heptatorch/_hooks.py","heptatorch/__init__.py"):modules[role+"/"+rel]=put(O/"static-inputs"/role/rel,b)
selection={k:v for k,v in R.items()if k not in("watched_inputs","per_case_complete_capture_ranges")}
selection["complete_original_report"]=H["report"];selection["watched_input_count"]=len(R["watched_inputs"])
selection["complete_original_case_ranges_pin"]=pin(enc(R["per_case_complete_capture_ranges"]))
summary=put(O/"SUMMARY.json",selection)
report=dict(schema="r47.timeout-histogram.exact-archive.v1",status="PASS_EXACT_ARCHIVE_ONLY",original_handoff=Q["handoff"],whole_original_report=H["report"],report_transport=dict(file=p,packed=pin(packed),decoded=pin(raw)),client_transport=H["complete28"],summary=summary,modules=modules,all28_verified=True,models_executed=False,native_executed=False,original_files_modified=False,numerical_qualification=None,started_ns=t,finished_ns=time.time_ns(),cpu_ns=time.process_time_ns()-cpu,resource=dict(cpu_seconds=10,address_space_bytes=268435456,wall_alarm_seconds=30))
rp=put(O/"REPORT.json",report);print(json.dumps(dict(report=rp,summary=summary,transport=report["report_transport"],modules=modules,cpu_ns=report["cpu_ns"]),sort_keys=True),flush=True)
