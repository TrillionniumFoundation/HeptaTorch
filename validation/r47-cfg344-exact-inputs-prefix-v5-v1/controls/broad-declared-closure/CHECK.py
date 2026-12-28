import collections,hashlib,json,os,pathlib,resource,signal,stat,sys,time,traceback
P=pathlib.Path
QPATH="/home/qq/HeptaTorch-work/r47-cfg344-current-closure-v1-REQUEST.json"
QPIN={"bytes":9918,"sha256":"4716158cfbfe38afe5c837d4b4d13e73bc8a02620b8f48e6cbbcd100a55053fc","git_blob_sha1":"3951486f09c7abfad87e3500160c11eabfb7cde0"}
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,ensure_ascii=False)+"\n").encode()
def pairs(items):
 out={}
 for k,v in items:
  if k in out:raise ValueError("duplicate JSON key "+k)
  out[k]=v
 return out
qb=P(QPATH).read_bytes()
assert pin(qb)=={k:QPIN[k]for k in("bytes","sha256")}
q=json.loads(qb,object_pairs_hook=pairs)
assert q["schema"]=="r47.cfg344.current-declared-reference-closure.v1"
resource.setrlimit(resource.RLIMIT_AS,(q["limits"]["address_space_bytes"],)*2)
resource.setrlimit(resource.RLIMIT_CPU,(q["limits"]["cpu_seconds"],q["limits"]["cpu_seconds"]+1))
def timed(sig,frame):raise TimeoutError("readonly declared-reference closure limit")
signal.signal(signal.SIGALRM,timed);signal.signal(signal.SIGXCPU,timed)
signal.alarm(q["limits"]["wall_alarm_seconds"])
start=time.monotonic();out=P(q["output"]);out.mkdir(parents=True,exist_ok=False)
pending=collections.deque();nodes={};edges=[];failures=[];stats=[];parsed_json=0;bytes_read=0;complete=False;fatal=None
def identity(e):
 return isinstance(e,dict)and isinstance(e.get("bytes"),int)and not isinstance(e.get("bytes"),bool)and e["bytes"]>=0 and isinstance(e.get("sha256"),str)and len(e["sha256"])==64 and all(c in "0123456789abcdef"for c in e["sha256"])
def add(e,origin,location):
 if not identity(e)or not isinstance(e.get("path"),str)or not e["path"].startswith("/"):return
 path=e["path"];expected={k:e[k]for k in("bytes","sha256")}
 edges.append({"source":origin,"json_pointer":location,"target":path,"expected":expected})
 if path not in nodes:
  nodes[path]={"path":path,"expected":[expected],"state":"PENDING"};pending.append(path)
 elif expected not in nodes[path]["expected"]:
  nodes[path]["expected"].append(expected)
  failures.append({"kind":"CONFLICTING_DECLARED_PINS","path":path,"expected":nodes[path]["expected"][:]})
def walk(o,origin,location=""):
 if isinstance(o,dict):
  add(o,origin,location)
  for k,v in o.items():
   loc=location+"/"+str(k).replace("~","~0").replace("/","~1")
   if isinstance(k,str)and k.startswith("/")and identity(v):
    add(dict(v,path=k),origin,loc)
   if isinstance(v,(dict,list)):walk(v,origin,loc)
 elif isinstance(o,list):
  for i,v in enumerate(o):
   if isinstance(v,(dict,list)):walk(v,origin,location+"/"+str(i))
def stamp(s):return {"device":s.st_dev,"inode":s.st_ino,"size":s.st_size,"mtime_ns":s.st_mtime_ns,"ctime_ns":s.st_ctime_ns,"nlink":s.st_nlink,"mode":stat.S_IMODE(s.st_mode)}
def consume(path):
 global parsed_json,bytes_read
 row=nodes[path]
 if not(any(path.startswith(root)for root in q["allowed_roots"])or path in q["additional_fixed_paths"]):
  row["state"]="OUTSIDE_EXPLICIT_SCOPE";failures.append({"kind":row["state"],"path":path});return
 try:
  s0=os.lstat(path)
  if not stat.S_ISREG(s0.st_mode):raise ValueError("not a regular non-symlink file")
  sha=hashlib.sha256();data=[];first=True;looks_json=path.endswith(".json")
  fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW)
  with os.fdopen(fd,"rb")as f:
   assert stamp(os.fstat(f.fileno()))==stamp(s0)
   count=0
   while True:
    b=f.read(4*1024*1024)
    if not b:break
    if first:
     looks_json=looks_json or b.lstrip().startswith((b"{",b"["))
     first=False
    sha.update(b);count+=len(b)
    if looks_json:data.append(b)
   s1=os.fstat(f.fileno())
  assert stamp(s0)==stamp(s1)==stamp(os.lstat(path)),"input changed during whole read"
  actual={"bytes":count,"sha256":sha.hexdigest()};bytes_read+=count
  row.update(actual=actual,stat_before=stamp(s0),stat_after_read=stamp(s1))
  if any(e!=actual for e in row["expected"]):
   row["state"]="PIN_MISMATCH";failures.append({"kind":row["state"],"path":path,"expected":row["expected"],"actual":actual});return
  row["state"]="PASS_FULL_PIN";stats.append((path,stamp(s1)))
  if looks_json:
   raw=b"".join(data)
   try:obj=json.loads(raw,object_pairs_hook=pairs)
   except (ValueError,UnicodeError)as e:
    if path.endswith(".json"):
     row["state"]="INVALID_DECLARED_JSON";failures.append({"kind":row["state"],"path":path,"error":str(e)})
    else:row["json_probe"]="not a single JSON document"
   else:
    row["json_parsed"]=True;parsed_json+=1;walk(obj,path)
 except (FileNotFoundError,NotADirectoryError)as e:
  row["state"]="MISSING";row["error"]={"type":type(e).__name__,"text":str(e)}
  failures.append({"kind":"MISSING","path":path,"expected":row["expected"]})
 except (TimeoutError,MemoryError):raise
 except Exception as e:
  row["state"]="READ_ERROR";row["error"]={"type":type(e).__name__,"text":str(e)}
  failures.append({"kind":"READ_ERROR","path":path,"error":row["error"]})
try:
 for i,e in enumerate(q["seeds"]):add(e,QPATH,"/seeds/"+str(i))
 while pending:consume(pending.popleft())
 complete=True
 for path,old in stats:
  try:now=stamp(os.lstat(path))
  except Exception as e:failures.append({"kind":"INPUT_MISSING_AT_FINAL_STAT","path":path,"error":str(e)});continue
  if now!=old:failures.append({"kind":"INPUT_CHANGED_AT_FINAL_STAT","path":path,"before":old,"after":now})
except BaseException as e:fatal={"type":type(e).__name__,"text":str(e),"traceback":traceback.format_exc()}
finally:signal.alarm(0)
counts=dict(collections.Counter(v["state"]for v in nodes.values()))
r={"schema":"r47.cfg344.complete-declared-reference-closure-result.v1","status":"PASS_COMPLETE_DECLARED_REFERENCE_PIN_CLOSURE"if complete and not failures and fatal is None else"FAIL_COMPLETE_DECLARED_REFERENCE_PIN_CLOSURE","request":{"path":QPATH,**pin(qb)},"script":{"path":str(P(__file__).absolute()),**pin(P(__file__).read_bytes())},"scope":q["scope"],"limits":q["limits"],"cgroup_claim":False,"source_executed":False,"compiler_executed":False,"native_executed":False,"reference_executed":False,"old_prefix_failure":q["old_prefix_failure"],"declared_closure_fully_walked":complete,"referenced_paths":len(nodes),"reference_edges":len(edges),"parsed_json_files":parsed_json,"whole_bytes_read":bytes_read,"counts":counts,"fatal":fatal,"failures":failures,"nodes":[nodes[k]for k in sorted(nodes)],"edges":edges,"elapsed_seconds":time.monotonic()-start}
rb=enc(r);dest=out/"REPORT.json"
with dest.open("xb")as f:f.write(rb);f.flush();os.fsync(f.fileno())
assert dest.read_bytes()==rb
h={"status":r["status"],"report":{"path":str(dest),**pin(rb)},"counts":counts,"referenced_paths":len(nodes),"elapsed_seconds":r["elapsed_seconds"],"fatal":fatal,"native_executed":False}
hb=enc(h)
with(out/"HANDOFF.json").open("xb")as f:f.write(hb);f.flush();os.fsync(f.fileno())
print(json.dumps(h,sort_keys=True),flush=True)
raise SystemExit(0 if r["status"].startswith("PASS_")else 1)
