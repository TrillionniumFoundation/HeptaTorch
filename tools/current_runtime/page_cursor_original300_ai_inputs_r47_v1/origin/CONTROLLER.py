"""Read every original postcheck source entity and pack only missing original bytes.
No HIA interpreter, model, compiler, linker or native program is executed.
"""
import base64,hashlib,json,os,resource,signal,stat,sys,time,traceback,zlib
from pathlib import Path
FIELDS=("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")
RESOURCE={"cpu_seconds":15,"alarm_seconds":30,"address_space_bytes":536870912}
OLD_ALIAS={"bytes":718161,"sha256":"f1be88c451485b51ac6ea91c4b79a65b3cfc09d5ef1eaa6469bc206b3b30e1cc"}
OLD_REPORT={"bytes":140633,"sha256":"5347dd349e2896bbd58e36fec03a3e2f6d26deae5496135d1985a54f9b7b3e49"}
def need(v,m):
 if not v:raise AssertionError(m)
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)+"\n").encode()
def pin(b):
 need(type(b)is bytes,"entire byte input")
 return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(r):
 need(type(r)is dict and type(r.get("bytes"))is int and r["bytes"]>=0 and type(r.get("sha256"))is str
  and len(r["sha256"])==64 and all(x in"0123456789abcdef"for x in r["sha256"]),"whole exact identity")
 return {k:r[k]for k in("bytes","sha256")}
def pairs(xs):
 d={}
 for k,v in xs:need(k not in d,"duplicate JSON key");d[k]=v
 return d
def parse(b):return json.loads(b,object_pairs_hook=pairs)
def path(x):
 p=Path(x);need(type(x)is str and p.is_absolute()and str(p)==x and not x.startswith("//")and".."not in p.parts,"normalized absolute input")
 return p
def entity(s):return {k:getattr(s,k)for k in FIELDS}
def complete_entity(s):
 return dict(entity(s),st_mode=s.st_mode,st_nlink=s.st_nlink,st_uid=s.st_uid,st_gid=s.st_gid)
def entity_row(x):
 need(type(x)is dict and set(x)==set(FIELDS)and all(type(v)is int and v>=0 for v in x.values())
  and x["st_ino"]>0,"complete original integer entity fields")
 return x
def read(p,e=None,physical=None):
 p=path(str(p));need(not any(x.is_symlink()for x in(p,*p.parents)),"no symbolic input or parent")
 fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  a=os.fstat(fd);need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"single regular source entity")
  with os.fdopen(fd,"rb",closefd=False)as f:b=f.read()
  z=os.fstat(fd);last=p.stat()
  need(complete_entity(a)==complete_entity(z)==complete_entity(last),"same complete actual entity throughout full read")
 finally:os.close(fd)
 need(e is None or pin(b)==ident(e),"entire original source contents "+str(p))
 if physical is not None:need(entity(a)==entity_row(physical),"original source entity remains independently verifiable "+str(p))
 return b,complete_entity(a)
def put(p,b):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 need(not p.exists(),"create-only output")
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 back,_=read(p);need(back==b,"whole durable output")
 return dict(path=str(p),**pin(b))
def checked_row(x):
 need(type(x)is dict and set(x)=={"path","bytes","sha256"},"complete original logical row")
 path(x["path"]);ident(x);return x
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"original strict Python flags")
 need(len(sys.argv)==3,"controller request and its exact SHA256")
 resource.setrlimit(resource.RLIMIT_CPU,(15,15));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));signal.alarm(30)
 request_raw,request_entity=read(sys.argv[1]);need(pin(request_raw)["sha256"]==sys.argv[2],"whole request")
 q=parse(request_raw);need(q["schema"]=="r47.ai-source.original300-origin-and27-transport-request.v1"and q["resource"]==RESOURCE,"fixed request and original I/O budget")
 out=path(q["output"]);need(not out.exists(),"fresh origin output");out.mkdir(parents=True)
 started=time.monotonic();cpu=time.process_time();observations=[];inputs=[]
 report=dict(schema="r47.ai-source.original300-origin-and27-transport-result.v1",status="RUNNING",resource=RESOURCE,
  SOURCE_executed=False,HIA_interpreter_executed=False,model_executed=False,compiler_executed=False,native_executed=False,full_SOURCE_admission=None)
 try:
  need(q["source_work_root"]=="/home/qian-qi/HeptaTorch-work","authorized complete original source namespace")
  old_alias_raw=q["complete_old_aliases_utf8"].encode();need(pin(old_alias_raw)==OLD_ALIAS==ident(q["complete_old_aliases"]),"entire immutable old857 alias document")
  aliases=parse(old_alias_raw);old=aliases["aliases"]
  need(len(old)==857 and sum(x["logical"]["bytes"]for x in old)==185126694,"all old857 rows retained")
  amap={};by_pin={}
  for a in old:
   need(set(a)=={"logical","actual","complete_bytes_equal","evidence"}and a["complete_bytes_equal"]is True,"original complete alias shape")
   logical,actual=checked_row(a["logical"]),checked_row(a["actual"])
   need(ident(logical)==ident(actual)and logical["path"]not in amap,"unchanged bijective old logical identity")
   amap[logical["path"]]=a;by_pin.setdefault((logical["bytes"],logical["sha256"]),[]).append(a)
  fixed={}
  for name,r in q["fixed_inputs"].items():
   checked_row(r);b,s=read(r["path"],r);fixed[name]=b;inputs.append(dict(name=name,row=r,entity=s))
  need(pin(fixed["previous_report"])==OLD_REPORT,"complete original actual postcheck")
  previous=parse(fixed["previous_report"]);need(previous["status"]=="PASS_PHYSICAL_SEVEN_AND_EXACT32_PROJECTED_FP8_MODELS","original actual completed result")
  population=previous["all_inputs"];need(type(population)is dict and len(population)==300 and sum(x["bytes"]for x in population.values())==97308752,"complete original300/97308752B")
  need(set(previous)==set(q["previous_report_keys"]),"no unknown original report field")
  model_contract=parse(fixed["model_contract"])
  need(model_contract["whole_source_budget"]=={"timeout_seconds":180,"memory_max_bytes":2147483648}
   and model_contract["readonly_model_recheck_budget"]=={"cpu_seconds":30,"address_space_bytes":2147483648,"alarm_seconds":90},"original source and postcheck budgets")
  missing=[];payloads=[];retained={};seen=set();first={}
  for p,r in population.items():
   need(p.startswith(q["source_work_root"]+"/")and p not in seen,"one authorized original source path");seen.add(p)
   need(set(r)=={"bytes","sha256","physical"},"complete original source row has no unknown fields")
   ident(r);entity_row(r["physical"]);need(r["physical"]["st_size"]==r["bytes"],"source entity size and bytes agree")
   b,s=read(p,r,r["physical"]);first[p]=s
   logical=dict(path=p,**ident(r))
   if p in amap:
    need(amap[p]["logical"]==logical,"already bound original path remains exact")
    route="existing_logical_alias";donor=amap[p]["actual"]
   else:
    candidates=sorted(by_pin.get((r["bytes"],r["sha256"]),[]),key=lambda x:x["actual"]["path"])
    donor=candidates[0]["actual"]if candidates else None;route="new_logical_existing_bytes"if donor else"new_exact_payload"
    missing.append(dict(logical=logical,route=route,donor=donor))
    if donor is None:payloads.append(dict(logical=logical,data_base64=base64.b64encode(b).decode()))
   observations.append(dict(logical=logical,original_expected_entity=r["physical"],observed_source_entity=s,route=route,donor=donor))
   if p in(model_contract["physical_index"]["path"],model_contract["completed_binding"]["path"]):retained[p]=b
  need(len(missing)==189 and sum(x["logical"]["bytes"]for x in missing)==64455843,"entire missing189 scope")
  need(len(payloads)==27 and sum(x["logical"]["bytes"]for x in payloads)==28058595,"exact original27 transport population")
  binding=parse(retained[model_contract["completed_binding"]["path"]]);physical=parse(retained[model_contract["physical_index"]["path"]])
  need(binding["schema"]=="r47.getw32-fp8.full-physical-model-binding.v1"and len(binding["complete_control_inputs"])==276,"complete original binding")
  for p,r in binding["complete_control_inputs"].items():
   need(p in population and population[p]==r,"all276 original entity predicates match the completed actual report")
  def covers(r):
   checked_row(r);need(r["path"]in population and ident(population[r["path"]])==ident(r),"every complete fixed reference is in original300")
  covers(model_contract["physical_index"]);covers(model_contract["completed_binding"])
  for group,count in(("source82",82),("client14",14),("canonical_client14",14)):
   need(len(physical[group])==count,"complete modeled physical110")
   for r in physical[group].values():covers(r)
  for name in("model_controls","observer_inputs","launches"):
   for r in binding[name].values():covers(r)
  covers(binding["model_reference_runtime"])
  old_request=parse(fixed["original_postcheck_request"]);covers(old_request["binding"]);covers(old_request["original_V10_proof"]["compressed"])
  for p,r in population.items():
   b,s=read(p,r,r["physical"]);need(s==first[p],"same original source entity on complete final read")
  for item in inputs:
   b,s=read(item["row"]["path"],item["row"]);need(b==fixed[item["name"]]and s==item["entity"],"all original controls unchanged")
  b,s=read(sys.argv[1]);need(b==request_raw and s==request_entity,"request unchanged")
  packed_value=dict(schema="r47.ai-source.original-missing27-exact-bytes.v1",source_report=q["fixed_inputs"]["previous_report"],files=payloads)
  decoded=enc(packed_value);compressed=zlib.compress(decoded,6)
  need(zlib.decompress(compressed)==decoded,"entire exact one-stream transport roundtrip")
  reread=parse(zlib.decompress(compressed))
  need(len(reread["files"])==27,"entire transport population roundtrip")
  for item in reread["files"]:
   raw=base64.b64decode(item["data_base64"],validate=True);need(pin(raw)==ident(item["logical"]),"each complete original payload roundtrip")
  transport=put(out/"MISSING27_PAYLOAD.json.zlib",compressed);transport["decoded"]=pin(decoded)
  custody=dict(schema="r47.ai-source.original300-source-entity-custody.v1",status="PASS_ALL300_ORIGINAL_SOURCE_ENTITIES_AND_BYTES",
   source_work_root=q["source_work_root"],previous_report=q["fixed_inputs"]["previous_report"],previous_report_utf8=fixed["previous_report"].decode(),
   original_model_contract=q["fixed_inputs"]["model_contract"],complete_old_aliases=q["complete_old_aliases"],
   complete_file_count=300,complete_bytes=97308752,all276_original_control_entities_equal=True,all110_modeled_paths_covered=True,
   all_source_entities_checked_before_and_after=True,all_source_bytes_checked_before_and_after=True,all_inputs_unchanged=True,
   rows=observations,additional_aliases=missing,transport=transport,original_control_reads=inputs,
   original_entity_fields=list(FIELDS),actual_source_host=dict(uname=list(os.uname()),uid=os.getuid(),gid=os.getgid()),
   source_checks_are_actual_reads=True,AI_copy_checks_pending=True,full_SOURCE_admission=None)
  custody_row=put(out/"SOURCE_ENTITY_CUSTODY.json",enc(custody))
  report.update(status="PASS_ORIGINAL300_SOURCE_ENTITIES_AND_EXACT27_TRANSPORT_ONLY",custody=custody_row,transport=transport,
   complete_original_inputs=300,complete_original_bytes=97308752,old_alias_count=857,additional_alias_count=189,
   existing_logical_aliases=111,new_logical_existing_bytes=162,new_exact_payloads=27,new_payload_bytes=28058595,
   all_original_source_entities_verified=True,all_inputs_unchanged=True,all276_original_entity_predicates_verified=True,
   no_original_file_modified=True,AI_materialization_executed=False)
 except BaseException as e:
  report.update(status="FAIL_ORIGINAL_SOURCE_ENTITY_OR_TRANSPORT_CHECK",error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc()),
   observed_count=len(observations),source_entity_blocker_preserved=True)
  put(out/"PARTIAL_SOURCE_OBSERVATIONS.json",enc(observations))
 finally:
  report.update(elapsed_seconds=time.monotonic()-started,cpu_seconds=time.process_time()-cpu,maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
  rr=put(out/"REPORT.json",enc(report));print(json.dumps(dict(status=report["status"],report=rr),sort_keys=True),flush=True)
 return 0 if report["status"]=="PASS_ORIGINAL300_SOURCE_ENTITIES_AND_EXACT27_TRANSPORT_ONLY"else 1
if __name__=="__main__":raise SystemExit(main())
