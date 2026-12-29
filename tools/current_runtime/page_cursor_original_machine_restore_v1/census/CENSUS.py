import ast,hashlib,json,os,resource,signal,sys,time,types
from pathlib import Path
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(r):return {k:r[k]for k in("bytes","sha256")}
def unique(items):
 d={}
 for k,v in items:need(k not in d,"duplicate JSON key");d[k]=v
 return d
def parse(b):return json.loads(b,object_pairs_hook=unique)
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def whole(r):
 b=r["whole_utf8"].encode();need(pin(b)==ident(r),"whole inverse side");return b
def inverse(x,expected):
 a,b=whole(x["before"]),whole(x["after"]);need(b==expected,"exact candidate")
 v=a;positions=[]
 for e in x["edits"]:
  f,t=e["before"].encode(),e["after"].encode()
  need(v.count(f)==1 and pin(v)==e["whole_before"],"unique whole forward")
  at=v.index(f);need(at==e["offset"],"exact offset");positions.append(at)
  v=v[:at]+t+v[at+len(f):];need(pin(v)==e["whole_after"],"whole forward output")
 need(v==b,"whole forward")
 for e,at in reversed(list(zip(x["edits"],positions))):
  f,t=e["before"].encode(),e["after"].encode();need(v[at:at+len(t)]==t,"reverse span")
  v=v[:at]+f+v[at+len(t):];need(pin(v)==e["whole_before"],"whole reverse")
 need(v==a,"entire inverse")
 return dict(before=pin(a),after=pin(b),edits=len(positions))
def metadata(x,expected,key):
 a,b=whole(x["before"]),whole(x["after"]);need(b==expected,"whole metadata after")
 before,restored=parse(a),parse(b)
 for field in x[key]:
  parts=field.split("/");old,current=before,restored
  for k in parts[:-1]:old,current=old[k],current[k]
  if parts[-1]in old:current[parts[-1]]=old[parts[-1]]
  else:current.pop(parts[-1])
 need(enc(restored)==enc(before),"only declared complete metadata fields")
 return dict(before=pin(a),after=pin(b),fields=x[key])
def put(p,b):
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"whole new file readback");return dict(path=str(p),**pin(b))
def module(name,b):
 ast.parse(b);m=types.ModuleType(name);m.__file__=name;exec(compile(b,name,"exec"),m.__dict__);return m

import re,stat,traceback,zlib
ROOT=Path("/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1")
BUDGET=dict(cpu_seconds=15,alarm_seconds=30,timeout_seconds=35,memory_max_bytes=536870912)
READS={}
READ_CALLS=0
CALLER={"bytes":9664,"sha256":"c7dbd032cfb9e8388d32814248a6008cdfaa80d5b191fe211c59e04aad2a37ff"}
FACT={"bytes":236395,"sha256":"3c0b2f9ba9106bd99b58ab7df3515d6bd49b928646c40fac101d5f835c26a6d2"}
ALIASES={"bytes":871023,"sha256":"1d995af43b0759dbb6076d3fad60298de203acee5670d8e4d71439508ee61442"}
BINDER={"bytes":53906,"sha256":"3be622ef405022b2eb9425e64fa89a0adf8c61c62a989e84c88eac936f5e6309"}
MACHINE={"bytes":9546,"sha256":"45ffaf2d797df9f2423f09b643ddc2225500cec2a4401a7fbaabe7057ff45bd2"}
MACHINE_REQUEST={"bytes":5527,"sha256":"ff21d1c9c662302d1902429a5a15644c22b169d1dc77be79151dc302c1a632fc"}
def stable_read(r):
 global READ_CALLS
 need(type(r)is dict and all(k in r for k in("path","bytes","sha256")),"full source input")
 p=Path(r["path"]);need(p.is_absolute()and str(p)==r["path"]and ".."not in p.parts and type(r["bytes"])is int and r["bytes"]>=0,"absolute regular input")
 parent=os.open("/",os.O_RDONLY|os.O_DIRECTORY)
 try:
  for part in p.parts[1:-1]:
   child=os.open(part,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW,dir_fd=parent);os.close(parent);parent=child
  fd=os.open(p.name,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK,dir_fd=parent)
  try:
   before=os.fstat(fd);need(stat.S_ISREG(before.st_mode)and before.st_nlink==1 and before.st_size==r["bytes"],"whole ordinary pinned input")
   with os.fdopen(fd,"rb",closefd=False)as f:b=f.read(r["bytes"]+1)
   after=os.fstat(fd);named=os.stat(p.name,dir_fd=parent,follow_symlinks=False)
   stamp=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink,s.st_mode,s.st_uid,s.st_gid)
   need(stamp(before)==stamp(after)==stamp(named)and pin(b)==ident(r),"whole stable input bytes and directory entry")
  finally:os.close(fd)
 finally:os.close(parent)
 prior=READS.get(r["path"]);rr=dict(path=r["path"],**pin(b))
 need(prior is None or prior["row"]==rr,"one immutable identity per physical input")
 READS[r["path"]]=dict(row=rr,calls=1 if prior is None else prior["calls"]+1);READ_CALLS+=1
 return b
STAMP_FIELDS=("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns","st_nlink","st_mode","st_uid","st_gid")
def snapshot(path):
 p=Path(path);need(p.is_absolute()and str(p)==path and ".."not in p.parts,"canonical snapshot path")
 parent=os.open("/",os.O_RDONLY|os.O_DIRECTORY)
 try:
  for part in p.parts[1:-1]:
   child=os.open(part,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW,dir_fd=parent);os.close(parent);parent=child
  value=os.stat(p.name,dir_fd=parent,follow_symlinks=False)
  need(stat.S_ISREG(value.st_mode)and value.st_nlink==1,"ordinary single-link snapshot")
  return {k:getattr(value,k)for k in STAMP_FIELDS}
 finally:os.close(parent)
def error_value(e):
 return dict(type=type(e).__name__,message=str(e),errno=getattr(e,"errno",None),filename=getattr(e,"filename",None))
def observation(row):
 try:
  before=snapshot(row["path"])
  data=stable_read(row)
  after=snapshot(row["path"])
  need(before==after,"entire original read enclosed by identical nine-field snapshots")
  return dict(status="PRESENT_AND_EXACT",actual_pin=pin(data),stat_before=before,stat_after=after)
 except FileNotFoundError as e:return dict(status="MISSING",error=error_value(e))
 except (OSError,ValueError)as e:return dict(status="CONFLICT",error=error_value(e))
def alarm_handler(_signum,_frame):raise TimeoutError("complete455 census finite wall budget")
def main():
 started=time.monotonic();cpu=time.process_time()
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"original isolated interpreter flags")
 raw=sys.stdin.buffer.read(65537);need(len(raw)<=65536,"complete bounded request");q=parse(raw)
 need(set(q)=={"schema","ready","driver","original_caller","fact","aliases","binder","machine","machine_request","output","resource"}and q["schema"]=="r47.original32.original-machine455-exact-census.v1"and q["ready"]is True,"closed ready request")
 need(q["resource"]==BUDGET,"original bounded pure-I/O budget")
 for key in("driver","original_caller","fact","aliases","binder","machine","machine_request"):
  r=q[key];need(set(r)=={"path","bytes","sha256"}and type(r["bytes"])is int and r["bytes"]>=0 and re.fullmatch("[0-9a-f]{64}",r["sha256"])is not None,"closed complete input row")
 need(Path(__file__)==Path(q["driver"]["path"])and Path(q["driver"]["path"]).parent==ROOT,"exact census driver")
 need(q["output"]==str(ROOT/"original32-machine455-closure-census-v1"),"fixed fresh census output")
 resource.setrlimit(resource.RLIMIT_CPU,(15,15));signal.signal(signal.SIGALRM,alarm_handler);signal.alarm(30)
 fixed={k:stable_read(q[k])for k in("driver","original_caller","fact","aliases","binder","machine","machine_request")}
 need(pin(fixed["original_caller"])==CALLER and pin(fixed["fact"])==FACT and pin(fixed["aliases"])==ALIASES and pin(fixed["binder"])==BINDER and pin(fixed["machine"])==MACHINE and pin(fixed["machine_request"])==MACHINE_REQUEST,"all original fixed bytes")
 original=fixed["original_caller"]
 need(original[:original.index(b"\nimport re,stat,traceback,zlib")]==fixed["driver"][:fixed["driver"].index(b"\nimport re,stat,traceback,zlib")],"entire original helpers remain byte-identical")
 left=original[original.index(b"def stable_read(r):"):original.index(b"def alarm_handler")]
 right=fixed["driver"][fixed["driver"].index(b"def stable_read(r):"):fixed["driver"].index(b"STAMP_FIELDS=")]
 need(left==right,"complete original nine-field stable reader retained")
 fact=parse(fixed["fact"]);aliases=parse(fixed["aliases"])
 rows=fact["watched_inputs"]
 need(type(rows)is dict and len(rows)==455 and sum(r["bytes"]for r in rows.values())==160757645,"complete original455 population and byte extent")
 need(aliases["schema"]=="r47.ai-source.complete-original300-input-aliases.v2"and len(aliases["aliases"])==1046 and sum(x["logical"]["bytes"]for x in aliases["aliases"])==249582537,"complete original1046 alias extent")
 amap={}
 for row in aliases["aliases"]:
  logical,actual=row["logical"],row["actual"]
  need(logical["path"]not in amap and ident(logical)==ident(actual)and row["complete_bytes_equal"]is True,"unique complete authenticated alias identity")
  amap[logical["path"]]=row
 plan=[]
 for path,row in rows.items():
  need(path==row["path"]and set(row)in({"path","bytes","sha256"},{"path","bytes","sha256","decoded"}),"original complete machine row")
  selected=amap.get(path)
  if selected is not None:
   need(row==selected["logical"],"whole logical expected identity precedes actual file selection")
   delegated=selected["actual"]
  else:delegated=row
  plan.append(dict(original=row,delegated=delegated,authenticated_alias=selected))
 need(sum(p["authenticated_alias"]is not None for p in plan)==2,"exact two original delegated machine inputs")
 out=Path(q["output"]);need(not out.exists()and not out.is_symlink(),"fresh census output");out.mkdir()
 observed=[]
 for ordinal,item in enumerate(plan):
  observed.append(dict(ordinal=ordinal,**item,first=observation(item["delegated"])))
 for item in observed:
  last=observation(item["delegated"]);item["final"]=last
  need(last==item["first"],"unchanged full bytes/entity or identical failure across complete census "+item["original"]["path"])
 for key,value in fixed.items():need(stable_read(q[key])==value,"complete fixed input final read "+key)
 counts={name:sum(x["first"]["status"]==name for x in observed)for name in("PRESENT_AND_EXACT","MISSING","CONFLICT")}
 gaps=[dict(ordinal=x["ordinal"],original=x["original"],delegated=x["delegated"],result=x["first"])for x in observed if x["first"]["status"]!="PRESENT_AND_EXACT"]
 custody=put(out/"COMPLETE455_INPUT_CUSTODY.json",enc(dict(schema="r47.original32.machine455-complete-read-custody.v1",original_fact=q["fact"],aliases=q["aliases"],original_fixed_inputs={k:q[k]for k in fixed},original_reader=pin(left),all455=observed,counts=counts,all_complete_reads_repeated=True,actual_nine_stat_fields=list(STAMP_FIELDS),original32_executed=False,full_SOURCE_admission=None)))
 report=dict(schema="r47.original32.machine455-census-report.v1",status="PASS_COMPLETE455_CENSUS_WITH_GAPS"if gaps else"PASS_COMPLETE455_INPUTS_PRESENT",input_count=len(observed),input_bytes=160757645,aliases_used=2,counts=counts,gaps=gaps,custody=custody,original_caller=q["original_caller"],binder=q["binder"],machine=q["machine"],machine_request=q["machine_request"],actual_complete_read_calls=READ_CALLS,all_fixed_inputs_finally_reread=True,all455_double_observations_identical=True,restoration_performed=False,original32_executed=False,compiler_executed=False,native_executed=False,full_SOURCE_admission=None,resource=BUDGET,elapsed_seconds=time.monotonic()-started,cpu_seconds=time.process_time()-cpu)
 rp=put(out/"REPORT.json",enc(report));signal.alarm(0);print(json.dumps(dict(status=report["status"],report=rp,counts=counts),sort_keys=True))
if __name__=="__main__":main()
