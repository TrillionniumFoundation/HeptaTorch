#!/usr/bin/env python3
"""Recover complete fixed original bytes from immutable historical texts and pages."""
import base64,binascii,gc,hashlib,json,os,resource,signal,stat,time,zlib
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(1073741824,1073741824));signal.alarm(120)
ROOT=Path("/tmp/heptatorch-source147-history-input-recovery-v8");OUT=ROOT/"recovered-v1";OUT.mkdir(exist_ok=False);(OUT/"bodies").mkdir()
START=time.monotonic();reads=[];recoveries={};groups={};decoded_seen=set();json_seen=set();canonical_seen=set()
stats=dict(input_original_bytes=0,json_documents=0,JSON_parse_refusals=0,JSON_nodes=0,strings=0,canonical_objects=0,base64_values=0,binary_pages=0,strict_zlib_streams=0,zlib_refusals=0,decoded_work_bytes=0)
MAX_DECODE=67108864;MAX_WORK=536870912
def need(v,m):
 if not v:raise RuntimeError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def git(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def pairs(rows):
 d={}
 for k,v in rows:
  if k in d:raise ValueError("duplicate JSON key")
  d[k]=v
 return d
def parse(b):return json.loads(b,object_pairs_hook=pairs,parse_constant=lambda s:(_ for _ in ()).throw(ValueError("nonfinite JSON")))
def enc(v,ascii=False):return(json.dumps(v,sort_keys=True,indent=2,ensure_ascii=ascii,allow_nan=False)+"\n").encode()
def fields(s):return dict(dev=s.st_dev,ino=s.st_ino,mode=s.st_mode,nlink=s.st_nlink,uid=s.st_uid,gid=s.st_gid,size=s.st_size,mtime_ns=s.st_mtime_ns,ctime_ns=s.st_ctime_ns)
def read(p,expected=None,cap=536870912,role="input"):
 fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  before=fields(os.fstat(fd));need(stat.S_ISREG(before["mode"])and before["size"]<=cap,"ordinary bounded file");blocks=[]
  while True:
   b=os.read(fd,1048576)
   if not b:break
   blocks.append(b)
  after=fields(os.fstat(fd))
 finally:os.close(fd)
 raw=b"".join(blocks);need(before==after and len(raw)==before["size"],"whole EOF and nine stable actual fields")
 pval=pin(raw)
 if expected:need(pval==expected,"complete frozen input identity")
 record=dict(path=str(p),role=role,**pval,before=before,after=after)
 reads.append(record);return raw,record
def save_candidate(raw,origin):
 if len(raw)not in sizes:return
 p=pin(raw);target=targets.get(p["sha256"])
 if target is None or target["bytes"]!=len(raw)or p["sha256"]in initial_known:return
 if p["sha256"]in recoveries:
  if len(recoveries[p["sha256"]]["origins"])<12:recoveries[p["sha256"]]["origins"].append(origin)
  return
 path=OUT/"bodies"/p["sha256"]
 with path.open("xb")as f:need(f.write(raw)==len(raw),"complete new byte write")
 actual,obs=read(path,p,role="actual_recovered_output")
 need(actual==raw,"complete newly materialized byte inverse")
 recoveries[p["sha256"]]=dict(**p,path=str(path),computed_git_blob_sha=git(raw),raw_Git_upload_claimed=False,fixed_paths=target["paths"],origins=[origin],actual_current_observation=obs,historical_entity_claimed=False)
def consume(raw,origin,depth=0):
 need(depth<=32,"bounded carrier decode lineage")
 save_candidate(raw,origin)
 h=hashlib.sha256(raw).hexdigest()
 if h in decoded_seen:return
 decoded_seen.add(h)
 stats["decoded_work_bytes"]+=len(raw);need(stats["decoded_work_bytes"]<=MAX_WORK,"bounded complete decode workload")
 if len(raw)>=2 and raw[0]==120 and ((raw[0]<<8)+raw[1])%31==0:
  try:
   z=zlib.decompressobj();out=z.decompress(raw,MAX_DECODE+1)
  except zlib.error:
   stats["zlib_refusals"]+=1
  else:
   if z.eof and not z.unused_data and not z.unconsumed_tail and len(out)<=MAX_DECODE:
    stats["strict_zlib_streams"]+=1
    consume(out,dict(parent=origin,operation="strict one-stream zlib inverse",compressed=pin(raw),decoded=pin(out)),depth+1)
   else:stats["zlib_refusals"]+=1
 try:text=raw.decode("utf-8")
 except UnicodeDecodeError:return
 stripped=text.strip()
 if len(stripped)>1 and stripped[0]in "[{"and stripped[-1]in "]}":
  try:obj=parse(raw)
  except (ValueError,RecursionError):
   stats["JSON_parse_refusals"]+=1;return
  if h in json_seen:return
  json_seen.add(h);stats["json_documents"]+=1;walk(obj,origin,(),0,True,depth)
def base64_value(value,origin,owner,decode_depth):
 if not isinstance(value,str):return
 try:raw=base64.b64decode(value,validate=True)
 except (binascii.Error,ValueError):return
 if base64.b64encode(raw).decode()!=value:return
 stats["base64_values"]+=1
 if "chunk_sha256"in owner:need(hashlib.sha256(raw).hexdigest()==owner["chunk_sha256"],"complete declared original binary chunk")
 required={"path","version","size","offset","next_offset","eof","chunk_sha256"}
 if required<=set(owner):
  need(type(owner["size"])is int and type(owner["offset"])is int and type(owner["next_offset"])is int and type(owner["eof"])is bool and isinstance(owner["path"],str)and isinstance(owner["version"],str),"original binary page fields")
  size=owner["size"];at=owner["offset"];end=owner["next_offset"]
  need(0<=at<=end<=size and end-at==len(raw)and owner["eof"]is(end==size),"original complete page range and EOF")
  key=(owner["path"],owner["version"],size);group=groups.setdefault(key,{})
  if at in group:need(group[at]["raw"]==raw and group[at]["next_offset"]==end and group[at]["eof"]==owner["eof"],"duplicate original page exact equality")
  else:group[at]=dict(raw=raw,next_offset=end,eof=owner["eof"],origin=origin,sha256=owner["chunk_sha256"])
  stats["binary_pages"]+=1
 consume(raw,dict(parent=origin,operation="canonical base64 inverse",decoded=pin(raw)),decode_depth+1)
B64_KEYS={"data_base64","base64","zlib_base64","base64_zlib","compressed_base64","data_b64","payload_base64","compressed_zlib_base64"}
def walk(value,origin,path,depth,root,decode_depth):
 stats["JSON_nodes"]+=1;need(stats["JSON_nodes"]<=5000000 and depth<=128,"bounded complete JSON traversal")
 if isinstance(value,str):
  stats["strings"]+=1;raw=value.encode();o=dict(source=origin,JSON_path=list(path),operation="complete exact JSON string value")
  save_candidate(raw,o)
  stripped=value.strip()
  if len(stripped)>1 and stripped[0]in "[{"and stripped[-1]in "]}":consume(raw,o,decode_depth+1)
 elif isinstance(value,list):
  for i,x in enumerate(value):walk(x,origin,path+(i,),depth+1,False,decode_depth)
 elif isinstance(value,dict):
  if root or isinstance(value.get("schema"),str):
   canonical=enc(value);ch=hashlib.sha256(canonical).hexdigest()
   if ch not in canonical_seen:
    canonical_seen.add(ch);stats["canonical_objects"]+=1
    save_candidate(canonical,dict(source=origin,JSON_path=list(path),operation="canonical encoding of complete provided JSON subtree; accepted only by independent fixed whole identity",integer_precision="Python arbitrary precision"))
    if not canonical.isascii():save_candidate(enc(value,True),dict(source=origin,JSON_path=list(path),operation="ASCII canonical encoding of complete provided JSON subtree; fixed whole identity required",integer_precision="Python arbitrary precision"))
  for k,x in value.items():
   if k in B64_KEYS:base64_value(x,dict(source=origin,JSON_path=list(path+(k,))),value,decode_depth)
   elif k in("data","payload")and isinstance(value.get("encoding"),str)and"base64"in value["encoding"]:base64_value(x,dict(source=origin,JSON_path=list(path+(k,))),value,decode_depth)
   walk(x,origin,path+(k,),depth+1,False,decode_depth)
report=dict(schema="heptatorch.source147.complete-historical-original-byte-extraction.v1",status="FAILED",SOURCE_executed=False,models_executed=False,native_executed=False,H_workload_started=False,historical_entities_recreated=False,full_SOURCE_admission=False,raw_source_programs_executed=False)
try:
 spec_raw,_=read(ROOT/"COMPLETE_V14_INSTALL_SPEC.json",dict(bytes=1175961,sha256="44308695b7ba6954c036043c22b1c82b60306f133d4f1a8f76f82c9dac86b356"))
 spec=parse(spec_raw);targets={}
 for r in spec["fixed_inputs"]:
  e=targets.setdefault(r["sha256"],dict(bytes=r["bytes"],sha256=r["sha256"],paths=[]));need(e["bytes"]==r["bytes"],"one fixed byte identity");e["paths"].append(r["path"])
 need(len(spec["fixed_inputs"])==2564 and len(targets)==1215,"complete original fixed population")
 known_raw,_=read(ROOT/"KNOWN735_SHA256.json",dict(bytes=51453,sha256="a43d2681b38e32d3815dac7e754f2f02b75d42e8b0dd0a2c2ae573fbd9f0df72"))
 initial_known=set(parse(known_raw));need(len(initial_known)==735 and initial_known<=set(targets),"exact initial known735")
 sizes={x["bytes"]for h,x in targets.items()if h not in initial_known}
 mr,_=read(ROOT/"COMPLETE_HISTORY_SOURCE_INPUTS.json",dict(bytes=110448,sha256="ff62fdb75a50357daf48f956bbf682159add2f30d730e383d66c4dcb5c2cecfb"));manifest=parse(mr)
 need(manifest["unique_original_bodies"]==len(manifest["files"])==287 and manifest["complete_original_bytes"]==53507257,"all complete historical inputs")
 verified=[]
 for i,row in enumerate(manifest["files"]):
  need(row["transport_member"]=="wrappers/"+row["git_blob_sha"]+".json"and len(row["git_blob_sha"])==40 and all(x in"0123456789abcdef"for x in row["git_blob_sha"]),"closed local transport member")
  wr,_=read(ROOT/row["transport_member"],cap=row["bytes"]*6+8192)
  w=parse(wr);need(set(w)=={"schema","source","raw_utf8"}and w["schema"]=="heptatorch.lossless-original-Git-text.v1","exact wrapper representation")
  raw=w["raw_utf8"].encode();p=pin(raw)
  need(p==dict(bytes=row["bytes"],sha256=row["sha256"])and git(raw)==row["git_blob_sha"]and w["source"]==dict(p,git_blob_sha=row["git_blob_sha"]),"whole original Git text inverse")
  stats["input_original_bytes"]+=len(raw);verified.append(dict(git_blob_sha=row["git_blob_sha"],**p,paths=row["paths"]))
  consume(raw,dict(source_Git_blob=row["git_blob_sha"],whole_original=p,repository_paths=row["paths"]))
  del wr,w,raw;gc.collect()
  if (i+1)%40==0:print(json.dumps(dict(progress=i+1,total=287,recovered=len(recoveries),decoded_work_bytes=stats["decoded_work_bytes"])),flush=True)
 need(stats["input_original_bytes"]==53507257,"complete original corpus bytes")
 completed_pages=[];incomplete_pages=[]
 for (path,version,size),pages in list(groups.items()):
  at=0;parts=[];origins=[];complete=True
  for offset,row in sorted(pages.items()):
   if offset!=at:complete=False;break
   parts.append(row["raw"]);at=row["next_offset"];origins.append(dict(offset=offset,next_offset=at,sha256=row["sha256"],eof=row["eof"],origin=row["origin"]))
  if not complete or at!=size or not origins or origins[-1]["eof"]is not True:
   incomplete_pages.append(dict(path=path,version=version,declared_bytes=size,available_offsets=sorted(pages)));continue
  body=b"".join(parts);need(len(body)==size,"complete original page assembly")
  record=dict(path=path,version=version,**pin(body),pages=origins);completed_pages.append(record)
  consume(body,dict(operation="complete same-version original binary page chain",page_chain=record))
 new_hashes=set(recoveries);now=initial_known|new_hashes
 report.update(status="PASS_COMPLETE_INPUTS_AND_EXACT_RECOVERED_BYTES",input_manifest=pin(mr),verified_originals=verified,complete_original_files=len(verified),complete_original_bytes=53507257,complete_page_chains=completed_pages,incomplete_page_chains_not_claimed=incomplete_pages,recovered=list(recoveries.values()),new_unique_bodies=len(new_hashes),new_unique_bytes=sum(targets[h]["bytes"]for h in new_hashes),cumulative_recovered=len(now),cumulative_recovered_bytes=sum(targets[h]["bytes"]for h in now),remaining_unique_bodies=len(set(targets)-now),remaining_unique_bytes=sum(targets[h]["bytes"]for h in set(targets)-now),complete_declared_Git_corpus_read=True,scope="Exact supplied original byte recovery. Missing carriers and undeclared encodings remain open; no claim of all-repository donor exhaustion.",canonical_subtrees_use_arbitrary_precision_original_integers=True)
except BaseException as e:report.update(error_type=type(e).__name__,error=str(e),recovered=list(recoveries.values()))
finally:
 u=resource.getrusage(resource.RUSAGE_SELF);report.update(stats=stats,reads=reads,elapsed_seconds=time.monotonic()-START,maxrss_kib=u.ru_maxrss,CPU_limit=list(resource.getrlimit(resource.RLIMIT_CPU)),AS_limit=list(resource.getrlimit(resource.RLIMIT_AS)))
 with(OUT/"REPORT.json").open("xb")as f:f.write(enc(report))
print(json.dumps({k:report.get(k)for k in("status","error","elapsed_seconds","new_unique_bodies","new_unique_bytes","cumulative_recovered","remaining_unique_bytes")},sort_keys=True),flush=True)
raise SystemExit(0 if report["status"]=="PASS_COMPLETE_INPUTS_AND_EXACT_RECOVERED_BYTES"else 1)
