#!/usr/bin/env python3
import copy,hashlib,json,os,re,resource,signal,stat,time
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(1073741824,1073741824));signal.alarm(120)
ROOT=Path("/tmp/heptatorch-source147-archive-recovery-v4");OUT=ROOT/"smallint-union-source-recovery-v1";OUT.mkdir(exist_ok=False)
def need(v,m):
 if not v:raise RuntimeError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(v):return {k:v[k]for k in("bytes","sha256")}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def pairs(rows):
 d={}
 for k,v in rows:need(k not in d,"unique JSON key");d[k]=v
 return d
def parse(b):return json.loads(b,object_pairs_hook=pairs)
def fields(s):return dict(dev=s.st_dev,ino=s.st_ino,mode=s.st_mode,nlink=s.st_nlink,uid=s.st_uid,gid=s.st_gid,size=s.st_size,mtime_ns=s.st_mtime_ns,ctime_ns=s.st_ctime_ns)
reads=[]
def read(p,expected):
 fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  before=fields(os.fstat(fd));need(stat.S_ISREG(before["mode"]),"ordinary input");chunks=[]
  while True:
   b=os.read(fd,1048576)
   if not b:break
   chunks.append(b)
  after=fields(os.fstat(fd));need(before==after==fields(os.lstat(p)),"unchanged full nine fields")
 finally:os.close(fd)
 b=b"".join(chunks);need(len(b)==before["size"]and pin(b)==expected,"full input byte identity and EOF")
 reads.append(dict(path=str(p),**pin(b),before=before,after=after));return b
def put(n,b):
 p=OUT/n
 with p.open("xb")as f:f.write(b)
 need(p.read_bytes()==b,"complete output readback");return dict(path=str(p),**pin(b),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def endpoint(v):
 b=v["text"].encode();need(pin(b)==ident(v),"entire endpoint identity");return b
def once(raw,a,b):
 need(raw.count(a)==1,"one complete preimage");r=raw.replace(a,b,1);need(r.count(b)==1 and r.replace(b,a,1)==raw,"one complete exact inverse");return r
def chain(row):
 a=endpoint(row["before"]);target=endpoint(row["after"]);b=a
 for e in row["exact_edits"]:b=once(b,e["before"].encode(),e["after"].encode())
 need(b==target,"entire function forward")
 for e in reversed(row["exact_edits"]):b=once(b,e["after"].encode(),e["before"].encode())
 need(b==a,"entire function reverse")
start=time.monotonic();report=dict(schema="heptatorch.source147.original134-and-smallint132-exact-recovery.v1",status="FAILED",SOURCE_executed=False,models_executed=False,native_executed=False,historical_entities_recreated=False,full_SOURCE_admission=False,resource=dict(cpu_seconds=90,alarm_seconds=120,memory_max_bytes=1073741824))
try:
 inp=ROOT/"original13-recovered-v2/members/inputs/current"
 relation=parse(read(inp/"COMPLETE_SOURCE_RELATION.json",dict(bytes=5854320,sha256="9e9343ad024be2db2105ccaef2f1b25040852469e2e059dca33c47801babdc5f")))
 raw147=read(inp/"OWNER147_UNION_SPEC.json",dict(bytes=5745332,sha256="e910dcfc2ca990b5c4b10da2e6f5c5731f76874e1787368501eb0524164e0181"));u147=parse(raw147);need(enc(u147)==raw147,"original canonical147 encoding")
 official=parse(read(ROOT/"ORIGINAL_SMALLINT_CONSTRUCTION_REPORT.json",dict(bytes=173701,sha256="a7367b30c1e5c32b57067b59c6e88dbe821e71148acaead54315eb92a3de723f")))
 factory=read(Path("/workspace/heptatorch-source32-current147-integration-v1/components/semantic/COPY_PHASE64_FACTORY.original.py"),dict(bytes=54235,sha256="7ee05dc5700c721f991f488abe0475c8f2f6db215016e09ad1167691cc6cc8ed"))
 bridge=read(inp/"CURRENT110_OWNER_SEMANTIC_BRIDGE.py",dict(bytes=69653,sha256="b0435ea43d237913bb40d362b8d52d95b8428607455788c3f077dcb365bfc1e8"));need(bridge[:len(factory)]==factory,"complete exact original factory prefix retained")
 original130=parse(read(ROOT/"current-owner130-recovered-v1/bodies/4e0d8a46df1a40740c6559a3cfd10afd36eaff06434f4aeec4589c3fafd8779a",dict(bytes=4818497,sha256="4e0d8a46df1a40740c6559a3cfd10afd36eaff06434f4aeec4589c3fafd8779a")))
 semantic130=read(ROOT/"current-owner130-recovered-v1/bodies/901c73a26cd66327b16b2ca4f32d5ae9879d3f28e977ae5eb28c782777e75998",dict(bytes=15728856,sha256="901c73a26cd66327b16b2ca4f32d5ae9879d3f28e977ae5eb28c782777e75998"))
 need(len(u147["functions"])==147 and len(u147["new_helpers"])==14 and len(relation["all134_original_prefix_relations"])==134,"entire147/134/14 populations")
 for row in u147["functions"].values():chain(row)
 for row in u147["new_helpers"].values():endpoint(row)
 u134=copy.deepcopy(u147);u134["functions"]={};prefixes=[]
 for r in relation["all134_original_prefix_relations"]:
  name=r["function"];current=u147["functions"][name];need(pin(enc(current))==r["after"]and len(current["exact_edits"])==r["current_edits"],"whole current prefix row")
  old=copy.deepcopy(current);old["exact_edits"]=old["exact_edits"][:r["original_edits"]];body=endpoint(old["before"])
  for e in old["exact_edits"]:body=once(body,e["before"].encode(),e["after"].encode())
  old["after"]=dict(pin(body),text=body.decode());chain(old);need(pin(enc(old))==r["before"],"whole original134 row pin")
  u134["functions"][name]=old;prefixes.append(dict(function=name,original_row=pin(enc(old)),current_row=pin(enc(current)),retained_edits=len(old["exact_edits"]),extended_edits=len(current["exact_edits"])-len(old["exact_edits"])))
 need(set(u147["functions"])-set(u134["functions"])==set(relation["new_union_functions"])and len(relation["new_union_functions"])==13,"exact13 original additions removed")
 u134["current_semantic"]=relation["previous_semantic"];u134["owner_function_rows"]=134
 for k in("current110_previous_original134_union","all_previous134_function_prefixes_retained","current110_complete18_changed_functions"):del u134[k]
 raw134=enc(u134);need(pin(raw134)==relation["previous134_union"]==dict(bytes=4894889,sha256="d88a7f347054cc752fa92323960d557cc57266cb5adcc9c4fe6e45797006201d"),"complete independent original134 fixed bytes")
 forward=copy.deepcopy(u134)
 for r in relation["complete18_physical_and_semantic_rows"]:
  n=r["function"];a=endpoint(r["prior"]);b=endpoint(r["current"])
  if n in forward["functions"]:
   row=forward["functions"][n];need(endpoint(row["after"])==a,"original134 complete source endpoint");row["exact_edits"].append(dict(before=a.decode(),after=b.decode()));row["after"]=dict(pin(b),text=b.decode())
  else:forward["functions"][n]=dict(before=dict(pin(a),text=a.decode()),after=dict(pin(b),text=b.decode()),exact_edits=[dict(before=a.decode(),after=b.decode())])
 forward["functions"]=dict(sorted(forward["functions"].items()));forward["current_semantic"]=relation["current_semantic"];forward["owner_function_rows"]=147;forward["current110_previous_original134_union"]=pin(raw134);forward["all_previous134_function_prefixes_retained"]=True;forward["current110_complete18_changed_functions"]=[r["function"]for r in relation["complete18_physical_and_semantic_rows"]]
 need(enc(forward)==raw147,"entire original134 to147 forward returns original bytes")
 changed=official["changed_functions"];need(changed==["rankn_typed_classify_common_tensor","rankn_typed_classify_layout"],"both complete original classifier names")
 extra=set(u134["functions"])-set(original130["functions"]);copy_names=extra-set(changed)
 need(extra==set(changed)|{"hardswish_inplace_phase64_r46_v1","rankn_to_copy_command"}and len(copy_names)==2,"exact original130 plus two classifier and two copy rows")
 u132=copy.deepcopy(u134)
 for n in copy_names:del u132["functions"][n]
 u132["current_semantic"]=official["current_semantic_runtime"];u132["owner_function_rows"]=132
 for k in("copy_phase64_previous_smallint_union","all_previous132_function_prefixes_retained","copy_phase64_complete_physical_binding"):del u132[k]
 raw132=enc(u132);need(pin(raw132)==ident(official["outputs"]["union"])==dict(bytes=4854109,sha256="e75c50615693171e5a9d54aaf856dd7d0dc5f63da8d0cdc21c6f7997a30208e8"),"complete independent original132 union bytes")
 reverse132=copy.deepcopy(u132)
 for n in copy_names:reverse132["functions"][n]=copy.deepcopy(u134["functions"][n])
 reverse132["current_semantic"]=u134["current_semantic"];reverse132["owner_function_rows"]=134
 for k in("copy_phase64_previous_smallint_union","all_previous132_function_prefixes_retained","copy_phase64_complete_physical_binding"):reverse132[k]=u134[k]
 need(enc(reverse132)==raw134,"whole original132 to134 return identity")
 need(u132["new_helpers"]==u134["new_helpers"]==original130["new_helpers"]and all(u132["functions"][n]==r for n,r in original130["functions"].items()),"all130 original rows and14 helpers retained byte-for-byte")
 semantic=semantic130;steps=[]
 for n in changed:
  row=u132["functions"][n];a=endpoint(row["before"]);b=endpoint(row["after"]);chain(row);at=semantic.index(a);before=pin(semantic);semantic=once(semantic,a,b);steps.append(dict(function=n,offset=at,before=before,after=pin(semantic),removed=pin(a),inserted=pin(b)))
 need(pin(semantic)==official["current_semantic_runtime"]and len(re.findall(rb"(?m)^fn ",semantic))==4470,"complete original smallint semantic and population")
 inverse=semantic
 for s in reversed(steps):
  row=u132["functions"][s["function"]];need(pin(inverse)==s["after"],"whole semantic inverse start");inverse=once(inverse,endpoint(row["after"]),endpoint(row["before"]));need(pin(inverse)==s["before"],"whole semantic inverse end")
 need(inverse==semantic130,"full source inverse returns original130")
 report.update(status="PASS",outputs=dict(union134=put("COMPLETE_ORIGINAL134_UNION.json",raw134),union132=put("COMPLETE_ORIGINAL132_UNION.json",raw132),semantic132=put("COMPLETE_SMALLINT132_SEMANTIC.hepta",semantic)),complete134_prefixes=prefixes,complete147_function_chains_verified=147,all14_helpers_unchanged=True,original130_function_rows_unchanged=130,exact_source_steps=steps,full_union147_134_inverse=True,full_union134_132_inverse=True,full_semantic130_132_inverse=True,original_smallint_physical_target=official["current_physical_runtime"],producer_code_executed=False)
except BaseException as e:report.update(error_type=type(e).__name__,error=str(e))
finally:
 u=resource.getrusage(resource.RUSAGE_SELF);report.update(reads=reads,elapsed_seconds=time.monotonic()-start,user_cpu_seconds=u.ru_utime,system_cpu_seconds=u.ru_stime,maximum_rss_kib=u.ru_maxrss);put("REPORT.json",enc(report))
print(json.dumps({k:report.get(k)for k in("status","error","elapsed_seconds","maximum_rss_kib","outputs")},sort_keys=True))
raise SystemExit(0 if report["status"]=="PASS"else 1)
