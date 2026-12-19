from pathlib import Path
import base64,gzip,hashlib,json,os,stat,struct
R=Path("/tmp/HeptaTorch-native-python-tensor3838-v1")
O=Path("/tmp/HeptaTorch-native-python-tensor3838-complete-records-v1")
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def identity(s):return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_uid,s.st_gid,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink()and s.st_nlink==1,"ordinary original")
 b=p.read_bytes();t=p.lstat();again=p.read_bytes();u=p.lstat()
 need(identity(s)==identity(t)==identity(u)and b==again and len(b)==s.st_size,"stable complete original")
 return b,identity(s),stat.S_IMODE(s.st_mode)
def encoded(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def save(p,b):
 with p.open("xb")as f:f.write(b)
 p.chmod(0o644);need(p.read_bytes()==b,"complete archive readback")
outer_raw=read(R/"report.json")[0]
need(pin(outer_raw)==dict(bytes=3987,sha256="aeb375ba7452adc321ef247f004e95f4876cc9415bc508369188470152c8e9b5"),"fixed complete actual outer result")
outer=json.loads(outer_raw)
need(outer["status"]=="PASS","actual success")
native=outer["native"]
actual_raw=read(R/"actual/report.json")[0]
need(pin(actual_raw)==outer["actual_report"],"whole inner result")
actual=json.loads(actual_raw)
need(actual["status"]=="PASS"and actual["passed"]==actual["total"]==21,"all original Tensor cases")
need([c["case"]for c in actual["cases"]]==["factory","f64_raw","integral","empty_scalar","scalar_graph","retained_backward","seeded_backward","gradient_binding","matrix_backward","f64_binary","f64_matrix","views","reductions","unary","modules","sgd","caller_refusals","lifetime","multi_frame_read","concurrent","cross_session"],"unchanged case list")
for c in actual["cases"]:
 need(c["status"]=="PASS"and json.loads(read(R/"actual"/(c["case"]+".json"))[0])==c,"complete original case result")
 need(pin(read(R/"actual"/c["case"]/"transport.json")[0])==c["transport"],"whole actual case transport")
def frames(raw,magic):
 offset=0;result=[]
 while offset<len(raw):
  need(offset+16<=len(raw),"complete owned header")
  found,size=struct.unpack_from("<8sQ",raw,offset)
  need(found==magic and size<=1048576 and offset+16+size<=len(raw),"owned frame extent")
  result.append(raw[offset:offset+16+size]);offset+=16+size
 need(offset==len(raw),"whole frame stream")
 return result
paths=[R/"report.json",R/"actual/report.json",R/"source-payload.json"]+[R/"actual"/(c["case"]+".json")for c in actual["cases"]]
sessions=[]
for name,expected_count in [(("actual/"+c["case"]),c["frames"])for c in actual["cases"]]+[("actual/cross_session/peer",2),("example",15)]:
 d=R/name
 transport=json.loads(read(d/"transport.json")[0])
 need(transport["clean_eof"]and transport["process_stopped"]and transport["exit_code"]==0 and not transport["cleanup_errors"]and transport["binary_before"]==transport["binary_after"]==native and transport["attempted_frames"]==transport["completed_frames"]==expected_count,"complete native terminal")
 for filename in ("requests.frames.bin","responses.frames.bin","frames.jsonl","stderr.bin","stdout-after-responses.bin","transport.json"):
  paths.append(d/filename)
 for filename in ("requests.frames.bin","responses.frames.bin","frames.jsonl"):
  need(pin(read(d/filename)[0])==transport[filename],"complete transport stream binding")
 need(read(d/"stderr.bin")[0]==read(d/"stdout-after-responses.bin")[0]==b"","clean original EOF streams")
 requests=frames(read(d/"requests.frames.bin")[0],b"HTOWNR01")
 responses=frames(read(d/"responses.frames.bin")[0],b"HTOWNS01")
 events=[json.loads(line)for line in read(d/"frames.jsonl")[0].splitlines()]
 need(len(requests)==len(responses)==len(events)==expected_count,"every exact frame")
 for i,(request,response,event)in enumerate(zip(requests,responses,events),1):
  need(event["frame"]==i and pin(request)==event["request"]and pin(response)==event["response"],"whole frame digest binding")
  magic,version,count,status=struct.unpack_from("<8s3Q",response,16)
  need(magic==b"HTORSP03"and version==3 and status==event["status"],"actual public response status")
  if status:need(count==0 and len(response)==48,"atomic refusal has no trial results")
 sessions.append(dict(path=name,frames=expected_count))
for phase in outer["phases"]:
 control=R/(phase["name"]+"-control")
 need({p.name for p in control.iterdir()}=={"request-intent.json","runner.json","terminal.json","runner.stdout","runner.stderr"},"whole phase control set")
 paths.extend(sorted(control.iterdir()))
 terminal=phase["terminal"]
 for stream in("stdout","stderr"):
  raw=read(control/("runner."+stream))[0]
  need(len(raw)==terminal[stream+"_bytes"]and pin(raw)["sha256"]==terminal[stream+"_sha256"],"complete original phase stream")
 need(terminal["exit_code"]==0 and terminal["stdout_EOF"]and terminal["stderr_EOF"]and not terminal["forced_cleanup"]and not terminal["cleanup_errors"],"successful unchanged phase")
files=[];rows=[]
for name,p in sorted({str(p.relative_to(R)):p for p in paths}.items()):
 raw,physical,mode=read(p);row=dict(path=name,mode=mode,**pin(raw))
 files.append(dict(**row,data_base64=base64.b64encode(raw).decode()))
 rows.append(dict(**row,original_physical_identity=physical))
envelope=encoded(dict(schema="heptatorch.native-python-tensor-original-records.v1",files=files))
packed=gzip.compress(envelope,mtime=0)
need(gzip.decompress(packed)==envelope,"full gzip")
O.mkdir(exist_ok=False);save(O/"complete-records.json.gz",packed)
index=dict(schema="heptatorch.native-python-tensor-original-index.v1",source_root=str(R),original_job="1a28f63169e-774e-9417",files=rows,archive=pin(packed),envelope=pin(envelope),original_files=len(rows),original_bytes=sum(r["bytes"]for r in rows),sessions=sessions,actual_frames=358,native=native,all_original_frames_complete=True,new_native_executed=False,new_Torch_executed=False,original84_qualified=False,original35_qualified=False,full_frontend_qualified=False)
save(O/"index.json",encoded(index))
report=dict(status="PASS_COMPLETE_NATIVE_TENSOR_ORIGINAL_RECORD_ARCHIVE",original_files=len(rows),original_bytes=index["original_bytes"],sessions=23,frames=358,archive=index["archive"],index=pin(encoded(index)),new_native_executed=False)
save(O/"report.json",encoded(report));print(json.dumps(report,sort_keys=True),flush=True)
