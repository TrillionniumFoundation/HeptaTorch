"""Read an already terminated original344 partial run. No HIA, model or native execution."""
import collections,hashlib,json,os,resource,signal,stat,struct,sys,time
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(30,30));resource.setrlimit(resource.RLIMIT_AS,(1073741824,1073741824));signal.alarm(60)
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def meta(s):return {k:getattr(s,k)for k in("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")}
def whole(p,retain=False):
 p=Path(p);assert p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents))
 with p.open("rb")as f:
  a=meta(os.fstat(f.fileno()));assert stat.S_ISREG(a["st_mode"])and a["st_nlink"]==1
  h=hashlib.sha256();n=0;chunks=[]
  while True:
   b=f.read(1048576)
   if not b:break
   h.update(b);n+=len(b)
   if retain:chunks.append(b)
  assert a==meta(os.fstat(f.fileno()))==meta(p.stat())and n==a["st_size"]
 row=dict(path=str(p),bytes=n,sha256=h.hexdigest(),physical=a)
 return (row,b"".join(chunks))if retain else row
def put(p,b):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 if type(b)is not bytes:b=enc(b)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 row,back=whole(p,True);assert back==b
 return {k:row[k]for k in("path","bytes","sha256")}
def no_exec(event,args):
 if event in("subprocess.Popen","os.system","os.fork","os.forkpty")or event.startswith(("socket.connect","os.exec","os.spawn")):raise RuntimeError("record-only observation")
sys.addaudithook(no_exec)
qraw=sys.argv[1].encode();Q=json.loads(qraw);root=Path(Q["root"]);out=Path(Q["output"])
assert root.is_dir()and not out.exists()and root not in out.parents and out not in root.parents
out.mkdir(parents=True);started=time.time_ns();clock=time.monotonic_ns();cpu=time.process_time_ns()
put(out/"SOURCE.py",sys.argv[2].encode());put(out/"INPUTS.raw.json",qraw)
selection_pin,selection_raw=whole(Q["selection"]["path"],True)
assert {k:selection_pin[k]for k in("bytes","sha256")}=={k:Q["selection"][k]for k in("bytes","sha256")}
selection=json.loads(selection_raw)["original_case_ids"];assert len(selection)==344 and len(set(selection))==344
inventory=[whole(p)for p in sorted(root.rglob("*"))if p.is_file()]
assert len({r["path"]for r in inventory})==len(inventory)
index={r["path"]:r for r in inventory}
def parse_file(p):
 p=Path(p)
 if not p.exists():return dict(exists=False)
 row,b=whole(p,True);assert row==index[str(p)]
 try:v=json.loads(b);return dict(exists=True,artifact={k:row[k]for k in("path","bytes","sha256")},value=v)
 except (ValueError,UnicodeError)as e:return dict(exists=True,artifact={k:row[k]for k in("path","bytes","sha256")},parse_error=dict(type=type(e).__name__,message=str(e)))
def payload(body):
 r=dict(pin(body))
 if len(body)<=8192:r["whole_hex"]=body.hex();r["u64_words_decimal"]=[str(x[0])for x in struct.iter_unpack("<Q",body[:len(body)//8*8])]
 else:r.update(whole_hex=None,prefix128_hex=body[:128].hex(),suffix128_hex=body[-128:].hex(),full_bytes_retained_in_original_container=True)
 return r
def container(p,magic):
 p=Path(p)
 if not p.exists():return dict(exists=False)
 size=p.stat().st_size;count=0;offset=0;last=[];tail=None
 with p.open("rb")as f:
  while offset<size:
   head=f.read(16)
   if len(head)!=16:tail=dict(offset=offset,reason="incomplete_header",**pin(head));break
   m,n=struct.unpack("<8sQ",head)
   if m!=magic:tail=dict(offset=offset,reason="unexpected_magic",header_hex=head.hex());break
   if n>size-offset-16:
    remaining=f.read();tail=dict(offset=offset,reason="incomplete_payload",declared_bytes=n,available_payload=pin(remaining),header_hex=head.hex());break
   b=f.read(n);assert len(b)==n
   count+=1;last.append(dict(ordinal=count,offset=offset,container_bytes=16+n,container_sha256=hashlib.sha256(head+b).hexdigest(),payload=payload(b)));last=last[-4:];offset+=16+n
 assert whole(p)==index[str(p)]
 return dict(exists=True,artifact={k:index[str(p)][k]for k in("path","bytes","sha256")},complete_frames=count,complete_bytes=offset,complete_eof=offset==size,tail=tail,last_complete_frames=last)
def frame_index(p):
 p=Path(p)
 if not p.exists():return dict(exists=False)
 rows=0;first=None;last=[];invalid=[];status=collections.Counter()
 with p.open("rb")as f:
  for i,line in enumerate(f):
   try:v=json.loads(line)
   except (ValueError,UnicodeError)as e:invalid.append(dict(line=i+1,raw=pin(line),error=type(e).__name__));continue
   rows+=1
   if first is None:first=v
   last.append(v);last=last[-6:]
   if type(v)is dict and "status"in v:status[str(v["status"])]+=1
 assert whole(p)==index[str(p)]
 return dict(exists=True,artifact={k:index[str(p)][k]for k in("path","bytes","sha256")},complete_json_records=rows,invalid_records=invalid,status_histogram=dict(status),first_record=first,last_records=last)
def same_prefix(a,b):
 if not a.exists()or not b.exists():return None
 maximum=min(a.stat().st_size,b.stat().st_size);at=0;different=None
 with a.open("rb")as x,b.open("rb")as y:
  while at<maximum:
   n=min(1048576,maximum-at);p=x.read(n);q=y.read(n);assert len(p)==len(q)==n
   if p!=q:different=at+next(i for i in range(n)if p[i]!=q[i]);break
   at+=n
 return dict(common_prefix_bytes=maximum if different is None else different,first_difference=different,equal_complete_files=different is None and a.stat().st_size==b.stat().st_size,native_bytes=a.stat().st_size,replay_bytes=b.stat().st_size)
batches=[];released=[];latest=None
for batch in sorted((root/"batches").glob("*")):
 if not batch.is_dir():continue
 states=[];invalid=[]
 for p in sorted((batch/"native"/"owners").glob("census-*.json")):
  try:
   row,body=whole(p,True);assert row==index[str(p)];v=json.loads(body)
   record=dict(artifact={k:row[k]for k in("path","bytes","sha256")},label=v.get("label"),frame=v.get("frame"),next_node=v.get("next_node"),physical=row["physical"])
   states.append(record);latest=(record,body)
   label=v.get("label")
   if type(label)is str and label.startswith("case-")and label.endswith("-released"):released.append(int(label[5:-9]))
  except (ValueError,UnicodeError)as e:invalid.append(dict(path=str(p),error=type(e).__name__,message=str(e)))
 side={}
 for name in("native","replay"):
  d=batch/name
  side[name]=dict(requests=container(d/"requests.frames.bin",b"HTOWNR01"),responses=container(d/"responses.frames.bin",b"HTOWNS01"),frame_index=frame_index(d/"frames.jsonl"),transport=parse_file(d/"transport.json"),owner_summary=parse_file(d/"owners"/"SUMMARY.json"),full_owner_replay=parse_file(d/"full-owner-replay.json"))
 batches.append(dict(batch=batch.name,census_files=len(states),invalid_census=invalid,first_census=None if not states else states[0],last_census=states[-8:],sides=side,wire_prefix={name:same_prefix(batch/"native"/name,batch/"replay"/name)for name in("requests.frames.bin","responses.frames.bin")}))
assert released==selection[:len(released)]
inv=put(out/"COMPLETE_EXISTING_FILE_INDEX.json",dict(schema="r47.failed-original344.complete-existing-file-index.v1",files=inventory,files_count=len(inventory),bytes=sum(r["bytes"]for r in inventory),all_existing_files_fully_hashed=True))
last_copy=None if latest is None else put(out/"LAST_COMPLETE_CENSUS.json",latest[1])
R=dict(schema="r47.original344.canonical-timeout-partial-readback.v1",status="COMPLETE_EXISTING_PARTIAL_RECORDS_READ_ONLY",scope="No numerical verdict is reconstructed from checkpoint labels.",fixed_selection=Q["selection"],original_population=344,complete_file_index=inv,batches=batches,completed_released_case_ids=released,completed_released_cases=len(released),completed_released_ids_are_exact_selection_prefix=True,last_complete_census=last_copy,final_numerical_artifacts={n:parse_file(root/n)for n in("REPORT.json","OBSERVATIONS.json","DIFFERENCES.json","EVIDENCE.json","AUTOGRAD_OWNER_CHECKPOINTS.json")},original_limits_unchanged=True,original_files_modified=False,compiler_executed=False,model_executed=False,native_executed=False,native344_qualification=None,matching_executed=False,started_ns=started,finished_ns=time.time_ns(),elapsed_ns=time.monotonic_ns()-clock,cpu_ns=time.process_time_ns()-cpu,maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,resource=dict(cpu_seconds=30,address_space_bytes=1073741824,alarm_seconds=60))
rp=put(out/"REPORT.json",R);hp=put(out/"HANDOFF.json",dict(schema=R["schema"],report=rp,index=inv,last_census=last_copy,native344_qualification=None))
print(json.dumps(dict(report=rp,handoff=hp,existing_files=len(inventory),completed_released_cases=len(released),last_census=None if latest is None else latest[0],batches=[dict(batch=x["batch"],sides={k:dict(requests=v["requests"].get("complete_frames"),responses=v["responses"].get("complete_frames"),transport_exists=v["transport"]["exists"])for k,v in x["sides"].items()})for x in batches]),sort_keys=True),flush=True)
