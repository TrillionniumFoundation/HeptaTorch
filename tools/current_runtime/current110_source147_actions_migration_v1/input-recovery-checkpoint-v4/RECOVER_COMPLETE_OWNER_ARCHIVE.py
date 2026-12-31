#!/usr/bin/env python3
import argparse,base64,hashlib,json,os,resource,signal,stat,time,zlib
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(90,90))
resource.setrlimit(resource.RLIMIT_AS,(1073741824,1073741824))
signal.alarm(120)
def need(v,m):
 if not v:raise RuntimeError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)+"\n").encode()
def pairs(rows):
 d={}
 for k,v in rows:
  need(k not in d,"duplicate JSON field")
  d[k]=v
 return d
def parse(b):return json.loads(b,object_pairs_hook=pairs,parse_constant=lambda x:(_ for _ in ()).throw(ValueError(x)))
def fields(s):return dict(dev=s.st_dev,ino=s.st_ino,mode=s.st_mode,nlink=s.st_nlink,uid=s.st_uid,gid=s.st_gid,size=s.st_size,mtime_ns=s.st_mtime_ns,ctime_ns=s.st_ctime_ns)
reads=[]
def read(p,expected=None,git=None):
 fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  before=fields(os.fstat(fd));need(stat.S_ISREG(before["mode"]),"ordinary input")
  blocks=[]
  while True:
   b=os.read(fd,1048576)
   if not b:break
   blocks.append(b)
  after=fields(os.fstat(fd))
 finally:os.close(fd)
 b=b"".join(blocks);need(before==after and len(b)==before["size"],"nine fields and complete EOF")
 if expected:need(pin(b)=={k:expected[k]for k in ("bytes","sha256")},"whole input pin")
 actual_git=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
 if git:need(actual_git==git,"whole input Git identity")
 reads.append(dict(path=str(p),**pin(b),git_blob_sha=actual_git,before=before,after=after))
 return b
def unwrap(r):
 need(r["isError"]is False and len(r["content"])==1 and r["content"][0]["type"]=="text","original complete success response")
 return parse(r["content"][0]["text"])
def put(root,name,b):
 p=root/name;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b)
 return dict(path=str(p),**pin(b),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
a=argparse.ArgumentParser();a.add_argument("--root",required=True);a.add_argument("--artifact",choices=["current_owner130_source","prior_e09_owner_source"],required=True);a.add_argument("--output",required=True);v=a.parse_args()
root=Path(v.root);out=Path(v.output);out.mkdir(parents=True,exist_ok=False);start=time.monotonic();report=dict(schema="heptatorch.source147.complete-owner-archive-byte-recovery.v1",status="FAILED",artifact=v.artifact,resource=dict(cpu_seconds=90,alarm_seconds=120,memory_max_bytes=1073741824),SOURCE_executed=False,models_executed=False,native_executed=False,historical_entities_recreated=False,full_SOURCE_admission=None)
try:
 ledger=parse(read(root/"ORIGINAL_OWNER_ARCHIVE_LEDGER.json",git="b201f9d7fa47f8bb74dcdf79bed311f05ec0f489"))
 art=next(x for x in ledger["artifacts"]if x["id"]==v.artifact)
 spec=parse(read(root/"COMPLETE_V14_INSTALL_SPEC.json",dict(bytes=1175961,sha256="44308695b7ba6954c036043c22b1c82b60306f133d4f1a8f76f82c9dac86b356"),"09be5082637612411e6461d6d2c94d5802f18652"))
 targets={}
 for r in spec["fixed_inputs"]:
  old=targets.setdefault(r["sha256"],dict(bytes=r["bytes"],sha256=r["sha256"],paths=[]));need(old["bytes"]==r["bytes"],"one fixed byte identity");old["paths"].append(r["path"])
 need(len(targets)==1215 and len(spec["fixed_inputs"])==2564,"original complete input population")
 compressed=bytearray();read_calls=[];before_info=None;after_info=None
 source_dir=root/("current-owner130-envelopes"if v.artifact=="current_owner130_source"else"prior-owner-envelopes")
 for i,p in enumerate(art["parts"]):
  e=parse(read(source_dir/("PART%03d.json"%i),p["envelope"],p["envelope"]["sha"]))
  need(e["part_index"]==i and e["part_count"]==art["part_count"]and e["offset"]==len(compressed)and e["bytes"]==p["bytes"]and e["sha256"]==p["sha256"]and e["artifact"]==art["artifact"]and e["declared_decoded"]==art["declared_decoded"]and e["expected_version"]==art["expected_version"],"all exact original envelope bindings")
  if e["whole_file_info"]is not None:
   info=unwrap(e["whole_file_info"]);need(before_info is None or before_info==info,"one original before observation");before_info=info
  if e["whole_file_info_after"]is not None:
   info=unwrap(e["whole_file_info_after"]);need(after_info is None or after_info==info,"one original after observation");after_info=info
  whole_part=bytearray()
  for call in e["raw_complete_read_calls"]:
   req=call["request"];r=unwrap(call["response"]);at=len(compressed)+len(whole_part)
   need(call["offset"]==at and req==dict(expected_version=art["expected_version"],host="ai395",limit=65536,offset=at,path=art["artifact"]["path"]),"original request sequence")
   b=base64.b64decode(r["data_base64"],validate=True);need(base64.b64encode(b).decode()==r["data_base64"],"canonical original base64")
   need(r["offset"]==at and r["next_offset"]==at+len(b)and len(b)==min(65536,art["artifact"]["bytes"]-at)and r["chunk_sha256"]==hashlib.sha256(b).hexdigest()and r["path"]==art["artifact"]["path"]and r["size"]==art["artifact"]["bytes"]and r["version"]==art["expected_version"]and r["eof"]is(at+len(b)==art["artifact"]["bytes"]),"all original full read predicates")
   read_calls.append(dict(offset=at,next_offset=r["next_offset"],bytes=len(b),sha256=r["chunk_sha256"],eof=r["eof"]));whole_part.extend(b)
  need(pin(whole_part)==dict(bytes=p["bytes"],sha256=p["sha256"]),"whole transported part");compressed.extend(whole_part)
 need(before_info is not None and before_info==after_info and before_info["version"]==art["expected_version"]and before_info["size"]==art["artifact"]["bytes"]and before_info["sha256"]==art["artifact"]["sha256"],"complete original before and after observations")
 need(pin(compressed)=={k:art["artifact"][k]for k in ("bytes","sha256")},"complete compressed source")
 z=zlib.decompressobj();decoded=z.decompress(compressed,art["declared_decoded"]["bytes"]+1)
 need(z.eof and not z.unused_data and not z.unconsumed_tail and pin(decoded)==art["declared_decoded"],"complete one zlib stream inverse")
 whole=put(out,"COMPLETE_DECODED.json",decoded);obj=parse(decoded);del decoded,compressed,z
 recovered={};sizes={x["bytes"]for x in targets.values()};seen=set();nodes=0;characters=0
 def walk(x,path=(),depth=0):
  global nodes,characters
  nodes+=1;need(nodes<=2000000 and depth<=60,"bounded complete object traversal")
  if isinstance(x,str):
   if x in seen:return
   seen.add(x);characters+=len(x);need(characters<=268435456,"bounded complete text population")
   b=x.encode("utf-8")
   if len(b)in sizes:
    h=hashlib.sha256(b).hexdigest();r=targets.get(h)
    if r and r["bytes"]==len(b)and h not in recovered:recovered[h]=dict(**put(out,"bodies/"+h,b),fixed_paths=r["paths"],origin=dict(complete_archive=whole,json_pointer=list(path),operation="exact UTF8 string"))
  elif isinstance(x,dict):
   for k,y in x.items():walk(y,path+(k,),depth+1)
  elif isinstance(x,list):
   for i,y in enumerate(x):walk(y,path+(i,),depth+1)
 walk(obj)
 report.update(status="PASS",artifact_identity=art["artifact"],declared_decoded=art["declared_decoded"],whole_decoded=whole,original_before=before_info,original_after=after_info,original_read_calls=read_calls,complete_source_keys=list(obj),complete_source_top_types={k:dict(type=type(x).__name__,length=len(x)if isinstance(x,(str,list,dict))else None)for k,x in obj.items()},recovered=list(recovered.values()),recovered_unique=len(recovered),recovered_bytes=sum(x["bytes"]for x in recovered.values()),traversed_nodes=nodes,unique_strings=len(seen),complete_string_characters=characters)
except BaseException as e:
 report.update(error_type=type(e).__name__,error=str(e))
finally:
 report.update(reads=reads,elapsed_seconds=time.monotonic()-start,maximum_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
 put(out,"REPORT.json",enc(report))
print(json.dumps(dict(status=report["status"],output=str(out),elapsed_seconds=report["elapsed_seconds"],recovered=report.get("recovered_unique"),error=report.get("error")),sort_keys=True))
raise SystemExit(0 if report["status"]=="PASS"else 1)
