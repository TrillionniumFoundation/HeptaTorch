import collections,hashlib,json,mmap,os,pathlib,resource,signal,stat,time,traceback
P=pathlib.Path
QP="/home/qq/HeptaTorch-work/r47-cfg344-current-required-v2-REQUEST.json"
QH={"bytes":719022,"sha256":"6876a098cb1c55aadb258f48ead946ef91dc5faf0e245278c5ea32e15d8b0f13","git_blob_sha1":"ba7037941335b745d8be2ef4ac751db7cbe56664"}
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(o):return(json.dumps(o,sort_keys=True,indent=2,ensure_ascii=False)+"\n").encode()
def unique(items):
 d={}
 for k,v in items:
  if k in d:raise ValueError("duplicate key "+k)
  d[k]=v
 return d
def same(s):return(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink,stat.S_IMODE(s.st_mode))
def full(e,retain=False):
 s=os.lstat(e["path"]);assert stat.S_ISREG(s.st_mode),"not regular"
 h=hashlib.sha256();n=0;parts=[];fd=os.open(e["path"],os.O_RDONLY|os.O_NOFOLLOW)
 with os.fdopen(fd,"rb")as f:
  assert same(s)==same(os.fstat(f.fileno()))
  while True:
   b=f.read(4*1024*1024)
   if not b:break
   h.update(b);n+=len(b)
   if retain:parts.append(b)
  assert same(s)==same(os.fstat(f.fileno()))==same(os.lstat(e["path"])),"changed during read"
 actual={"bytes":n,"sha256":h.hexdigest()}
 assert actual=={k:e[k]for k in("bytes","sha256")},("complete identity",e["path"],actual,e)
 return b"".join(parts)if retain else actual
qb=full(dict(path=QP,**QH),True);q=json.loads(qb,object_pairs_hook=unique)
resource.setrlimit(resource.RLIMIT_AS,(4294967296,)*2);resource.setrlimit(resource.RLIMIT_CPU,(120,121))
def deadline(sig,frame):raise TimeoutError("fixed readonly classifier limit")
signal.signal(signal.SIGALRM,deadline);signal.signal(signal.SIGXCPU,deadline);signal.alarm(180)
start=time.monotonic();out=P(q["output"]);out.mkdir(parents=True,exist_ok=False)
rows=[];bad=[];fatal=None;classification={};current=[];conflicts=[];complete=False
try:
 full(q["source_closure"])
 with open(q["source_closure"]["path"],"rb")as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ)as mm:
  def top(name,next_name):
   a=("\n  "+json.dumps(name)+": ").encode();b=(",\n  "+json.dumps(next_name)+": ").encode()
   i=mm.find(a);assert i>=0 and mm.find(a,i+len(a))<0,("topkey",name)
   j=mm.find(b,i+len(a));assert j>i
   return json.loads(mm[i+len(a):j],object_pairs_hook=unique)
  assert top("declared_closure_fully_walked","edges")is True
  failures=top("failures","fatal")
  classification["failure_kinds"]=dict(collections.Counter(x["kind"]for x in failures))
  conflicts=[x for x in failures if x["kind"]=="CONFLICTING_DECLARED_PINS"]
  del failures
  nodes=top("nodes","old_prefix_failure")
  assert len(nodes)==112088
  classification["all_node_states"]=dict(collections.Counter(x["state"]for x in nodes))
  bytask=collections.Counter()
  for row in nodes:
   if row["state"]!="PASS_FULL_PIN":
    path=row["path"];key=path.split("/HeptaTorch-work/",1)[1].split("/",1)[0]if"/HeptaTorch-work/"in path else"/".join(path.split("/")[:5])
    bytask[(key,row["state"])]+=1
   if any(row["path"].startswith(p)for p in q["current_namespaces"]):current.append(row)
  classification["nonpass_by_task"]=[{"task":k[0],"state":k[1],"count":n}for k,n in sorted(bytask.items())]
  classification["current_namespace_states"]=dict(collections.Counter(x["state"]for x in current))
  del nodes
 execution=json.loads(full(q["current_request"],True),object_pairs_hook=unique)
 rebindings=execution["read_rebindings"]
 def mapped(e):
  row=rebindings.get(e["path"])
  if row is None:return e,None
  assert row["original"]==e
  assert {k:row["original"][k]for k in("bytes","sha256")}=={k:row["current"][k]for k in("bytes","sha256")}
  return row["current"],row
 original=json.loads(full(mapped(execution["original_request"])[0],True),object_pairs_hook=unique)
 required={}
 def add(e,reason):
  e={k:e[k]for k in("path","bytes","sha256")};key=(e["path"],e["bytes"],e["sha256"])
  required.setdefault(key,{"entry":e,"reasons":[]})["reasons"].append(reason)
 for e in q["required_fixed_pins"]:add(e,"fixed original source/cold/control JSON pin")
 for e in q["original65_derived_pins"]:add(e,"unchanged current cold verify original65 constructed read path")
 for row in current:
  if len(row["expected"])==1:add(dict(path=row["path"],**row["expected"][0]),"declared current cold/native-control namespace")
  else:bad.append({"reason":"current namespace has conflicting declared pins","row":row})
 for key in("fixed_reference_controller","strict_comparer","common"):
  add(original[key],"unchanged original worker explicit required read: "+key)
 for key,e in original["owner_dependencies"].items():add(e,"unchanged original worker owner dependency: "+key)
 source_i=json.loads(full(json.loads(full(execution["endpoint"],True))["source_index"],True))
 for group in("source82","client14","canonical_client14"):
  for name,e in source_i[group].items():add(e,"current complete110 member "+group+"/"+name)
 full(q["original_prefix"]);full(q["current_cold_binding"]);J=json.loads(full(q["original65_build"],True))
 root=P(q["original65_build"]["path"]).parent;reconstructed=[]
 for unit,p in zip(J["units"],J["processes"][:64]):
  assert unit["name"]==p["name"];name=unit["name"]
  reconstructed.extend([{"path":str(root/(name+".hepta")),"bytes":p["input_bytes"],"sha256":p["input_sha256"]},{"path":str(root/(name+".o")),"bytes":unit["object_bytes"],"sha256":unit["object_sha256"]},{"path":str(root/(name+".stderr")),"bytes":p["stderr_bytes"],"sha256":p["stderr_sha256"]}])
 p=J["processes"][-1]
 reconstructed.extend([{"path":str(root/"link.request.bin"),"bytes":p["input_bytes"],"sha256":p["input_sha256"]},{"path":str(root/"link.stderr"),"bytes":p["stderr_bytes"],"sha256":p["stderr_sha256"]},{"path":str(root/"heptatorch"),"bytes":J["native_bytes"],"sha256":J["native_sha256"]}])
 assert reconstructed==q["original65_derived_pins"]
 for k,row in sorted(required.items()):
  e=row["entry"]
  try:
   target,mapping=mapped(e);actual=full(target)
   rows.append({**row,"physical_entry":target,"explicit_existing_rebinding":mapping,"actual":actual,"state":"PASS_FULL_PIN"})
  except Exception as err:
   z={**row,"state":"FAIL","error":{"type":type(err).__name__,"text":str(err)}};rows.append(z);bad.append(z)
 complete=True
except BaseException as e:fatal={"type":type(e).__name__,"text":str(e),"traceback":traceback.format_exc()}
finally:signal.alarm(0)
R={"schema":"r47.cfg344.current-required-pins-and-history-classification.v1","status":"PASS_FIXED_REQUIRED_PIN_PREFLIGHT_ONLY"if complete and not bad and fatal is None else"FAIL_FIXED_REQUIRED_PIN_PREFLIGHT_ONLY","source_closure":q["source_closure"],"whole_recursive_census_stays_failed":True,"classification":classification,"all_declared_pin_conflicts":conflicts,"current_namespace_nonpass":[x for x in current if x["state"]!="PASS_FULL_PIN"],"required_rows":rows,"required_failures":bad,"error":fatal,"elapsed_seconds":time.monotonic()-start,"native_executed":False,"compiler_executed":False,"source_executed":False,"original_complete_prefix_pass":None,"original_controls_changed":False,"existing_input_rebindings_changed":False,"request":{"path":QP,**pin(qb)},"script":{"path":str(P(__file__).absolute()),**pin(P(__file__).read_bytes())},"limits":{"address_space_bytes":4294967296,"cpu_seconds":120,"wall_alarm_seconds":180},"cgroup_claim":False}
rb=enc(R);rp=out/"REPORT.json"
with rp.open("xb")as f:f.write(rb);f.flush();os.fsync(f.fileno())
assert rp.read_bytes()==rb
h={"status":R["status"],"report":{"path":str(rp),**pin(rb)},"elapsed_seconds":R["elapsed_seconds"],"required":len(rows),"required_failures":len(bad),"conflicts":len(conflicts),"error":fatal,"classification":classification}
hb=enc(h)
with(out/"HANDOFF.json").open("xb")as f:f.write(hb);f.flush();os.fsync(f.fileno())
print(json.dumps({k:v for k,v in h.items()if k!="classification"},sort_keys=True),flush=True)
raise SystemExit(0 if R["status"].startswith("PASS_")else 1)
