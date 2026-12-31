#!/usr/bin/env python3
"""Recover whole fixed source bytes through existing declared complete inverses."""
import argparse,hashlib,json,os,resource,signal,stat,time
from pathlib import Path
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)+"\n").encode()
def fields(s):return [getattr(s,k)for k in FIELDS]
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"whole new readback "+str(p))
 return dict(path=str(p),**pin(b))
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--root",required=True);ap.add_argument("--output",required=True);a=ap.parse_args()
 resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(1073741824,1073741824));signal.alarm(120)
 root=Path(a.root).resolve();out=Path(a.output).resolve();out.mkdir(parents=True,exist_ok=False)
 started=time.monotonic();reads=[];steps=[];outputs=[]
 def read(p,want):
  need(p.is_file()and not p.is_symlink(),"ordinary source input")
  with p.open("rb")as f:
   before=os.fstat(f.fileno());b=f.read();after=os.fstat(f.fileno())
   need(stat.S_ISREG(before.st_mode)and fields(before)==fields(after)==fields(p.stat()),"complete stable nine-field read")
  need(pin(b)==want,"complete fixed input pin "+str(p));reads.append(dict(path=str(p),**pin(b),before=fields(before),after=fields(after)))
  return b
 qraw=read(root/"prepared/MATERIALIZATION_REQUEST.v14.json",dict(bytes=18949,sha256="6935a21f45bf0e13fcbbe24116f24563ae67cd647e140f1754771a09a0271e1f"));q=json.loads(qraw)
 def member(name):return read(root/"original-values"/name,q["bundle_members"][name])
 relation=json.loads(member("inputs/current/COMPLETE_SOURCE_RELATION.json"));union=json.loads(member("inputs/current/OWNER147_UNION_SPEC.json"));current=member("inputs/current/CURRENT_SEMANTIC_VIEW.hepta")
 spec=json.loads(read(root/"derived-values/metadata/INSTALL_SPEC.json",q["spec"]));fixed={}
 for row in spec["fixed_inputs"]:fixed.setdefault((row["bytes"],row["sha256"]),[]).append(row["path"])
 need(len(spec["fixed_inputs"])==2564 and len(fixed)==1215,"complete unchanged fixed population")
 pool={}
 def add(b):
  p=pin(b);k=(p["bytes"],p["sha256"])
  if k in pool:need(pool[k]==b,"identical full body for repeated pin")
  else:pool[k]=b
 def visit(v):
  if type(v)is dict:
   if type(v.get("text"))is str and type(v.get("bytes"))is int and type(v.get("sha256"))is str:
    b=v["text"].encode();need(pin(b)=={k:v[k]for k in("bytes","sha256")},"complete declared function body");add(b)
   for x in v.values():visit(x)
  elif type(v)is list:
   for x in v:visit(x)
 visit(relation["complete18_physical_and_semantic_rows"]);visit(relation["complete33_projections"]);visit(union)
 def body(p):
  k=(p["bytes"],p["sha256"]);need(k in pool,"complete inserted body available: "+str(p));return pool[k]
 def apply(raw,definition,forward):
  name="complete_current147_positioned_inverse"if definition is relation["complete_current147_positioned_inverse"]else"complete_original134_positioned_inverse"
  need(definition["full_forward_inverse"]is True,"declared complete forward/inverse")
  need(pin(raw)==(definition["whole_after"]if forward else definition["whole_before"]),"whole inverse entry")
  sequence=definition["steps"]if forward else list(reversed(definition["steps"]))
  for i,row in enumerate(sequence):
   before=row["before"]if forward else row["after"];after=row["after"]if forward else row["before"]
   removed=row["removed"]if forward else row.get("inserted",pin(b""));inserted=row.get("inserted",pin(b""))if forward else row["removed"]
   need(pin(raw)==before,"whole positioned step before")
   at=row["offset"];need(type(at)is int and 0<=at<=len(raw)and at+removed["bytes"]<=len(raw),"exact bounded original byte offset")
   old=raw[at:at+removed["bytes"]];need(pin(old)==removed,"exact original removed bytes");add(old)
   new=b""if inserted==pin(b"")else body(inserted);changed=raw[:at]+new+raw[at+len(old):]
   need(pin(changed)==after,"whole positioned step after");need(changed[:at]+old+changed[at+len(new):]==raw,"complete step byte inverse")
   steps.append(dict(relation=name,direction="declared_inverse"if forward else"reverse_declared_inverse",index=i,function=row["name"],kind=row["kind"],offset=at,before=before,after=after,removed=removed,inserted=inserted,whole_inverse_equal=True));raw=changed
  need(pin(raw)==(definition["whole_before"]if forward else definition["whole_after"]),"whole positioned endpoint")
  return raw
 def record(name,b,want):
  need(pin(b)==want,"entire recovered endpoint "+name);p=put(out/"bodies"/(want["sha256"]+".hepta"),b)
  outputs.append(dict(name=name,**p,fixed_paths=fixed.get((want["bytes"],want["sha256"]),[]),whole_expected_original_bytes_equal=True))
 def physical(raw,field,want,name):
  for row in reversed(relation["complete33_projections"]):
   old=row["semantic"]["text"].encode();new=row[field]["text"].encode()
   need(pin(old)=={k:row["semantic"][k]for k in("bytes","sha256")}and pin(new)=={k:row[field][k]for k in("bytes","sha256")},"complete declared projection body")
   need(raw.count(old)==1,"one full semantic function occurrence")
   at=raw.index(old);before=pin(raw);changed=raw[:at]+new+raw[at+len(old):];need(changed[:at]+old+changed[at+len(new):]==raw,"whole physical projection inverse")
   steps.append(dict(relation="complete33_projections",endpoint=name,function=row["function"],offset=at,before=before,after=pin(changed),removed=pin(old),inserted=pin(new),whole_inverse_equal=True));raw=changed
  need(pin(raw)==want,"complete physical whole-file endpoint")
  return raw
 need(pin(current)==relation["current_semantic"],"entire current semantic starting point")
 baseline=apply(current,relation["complete_current147_positioned_inverse"],True);record("original4456_baseline",baseline,relation["original4456_baseline"])
 previous=apply(baseline,relation["complete_original134_positioned_inverse"],False);record("previous_semantic",previous,relation["previous_semantic"])
 record("current_physical",physical(current,"actual_physical",relation["current_physical"],"current_physical"),relation["current_physical"])
 record("previous_physical",physical(previous,"actual_physical",relation["previous_physical"],"previous_physical"),relation["previous_physical"])
 for row in reads:need(fields(Path(row["path"]).stat())==row["after"],"all original entities remain unchanged")
 report=dict(schema="heptatorch.source147.complete-positioned-source-byte-recovery.v1",status="PASS_ALL_WHOLE_POSITIONED_AND_PROJECTION_INVERSES",reads=reads,steps=steps,outputs=outputs,complete_fixed_population=2564,complete_unique_fixed_bodies=1215,recovered_endpoints=len(outputs),recovered_bytes=sum(r["bytes"]for r in outputs),elapsed_seconds=time.monotonic()-started,resource=dict(cpu_seconds=90,wall_seconds=120,address_space_bytes=1073741824),original_input_programs_executed=False,models_executed=False,native_executed=False,SOURCE_executed=False,historical_entities_recreated=False,full_SOURCE_admission=None)
 put(out/"REPORT.json",enc(report));print(json.dumps({k:report[k]for k in("schema","status","recovered_endpoints","recovered_bytes","elapsed_seconds","full_SOURCE_admission")},sort_keys=True))
if __name__=="__main__":main()
