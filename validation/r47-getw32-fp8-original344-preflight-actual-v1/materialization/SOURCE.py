import ast,base64,hashlib,json,lzma,os,resource,signal,stat,sys,time,traceback,zlib
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(30,30));resource.setrlimit(resource.RLIMIT_AS,(1073741824,1073741824));signal.alarm(90)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def need(v,m):
 if not v:raise AssertionError(m)
def read(e):
 p=Path(e["path"]);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"ordinary path")
 with p.open("rb")as f:a=os.fstat(f.fileno());b=f.read();z=os.fstat(f.fileno())
 need(a.st_nlink==1 and stat.S_ISREG(a.st_mode)and all(getattr(a,k)==getattr(z,k)==getattr(p.stat(),k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable file")
 need(pin(b)=={k:e[k]for k in("bytes","sha256")},"whole pin "+str(p));return b
def put(p,b):
 if not isinstance(b,bytes):b=enc(b)
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 e=dict(path=str(p),**pin(b));need(read(e)==b,"full output");return e
raw=sys.argv[1].encode();Q=json.loads(raw);O=Path(Q["output"]);O.mkdir(parents=True,exist_ok=False)
put(O/"SOURCE.py",sys.orig_argv[-2].encode());put(O/"INPUTS.json",raw)
R=dict(status="STARTING",native_executed=False,compiler_executed=False,models_executed=False);start=time.time_ns();cpu=time.process_time_ns()
try:
 items={}
 for e in Q["transports"]:
  data=json.loads(read(e))
  for n,v in data["files"].items():need(n not in items,"unique transfer path");items[n]=v.encode()
 need(set(items)==set(Q["files"]),"closed transferred files")
 for n,b in items.items():
  need(str(Path(n))==n and not Path(n).is_absolute()and".."not in Path(n).parts,"relative path")
  need(pin(b)==Q["files"][n],"transfer full identity")
 need(all(n.startswith(("controls/","inputs/","compressed/"))for n in items),"known transfer scopes")
 manifest=json.loads(items["controls/MANIFEST.json"]);lock=json.loads(items["controls/LOCK.json"])
 cn={n[9:]for n in items if n.startswith("controls/")}
 need(cn==set(manifest["files"])|{"MANIFEST.json","LOCK.json"} and len(cn)==lock["closed_member_count"],"closed controls")
 need(pin(items["controls/MANIFEST.json"])==lock["manifest"],"manifest lock")
 for n,e in manifest["files"].items():need(pin(items["controls/"+n])==e,"manifest full file")
 C=Path(Q["controls"]);I=Path(Q["inputs"])
 need(not C.exists()and not I.exists(),"fresh controls and inputs")
 def verify_inverse(v):
  s=v["whole_before_utf8"].encode();need(pin(s)=={k:v["before"][k]for k in("bytes","sha256")},"inverse before")
  for e in v["exact_edits"]:a=e["before"].encode();b=e["after"].encode();need(s.count(a)==1,"exact old span");s=s.replace(a,b,1)
  need(s==v["whole_after_utf8"].encode()and pin(s)=={k:v["after"][k]for k in("bytes","sha256")},"whole forward")
  for e in reversed(v["exact_edits"]):a=e["after"].encode();b=e["before"].encode();need(s.count(a)==1,"exact inverse span");s=s.replace(a,b,1)
  need(s==v["whole_before_utf8"].encode(),"whole reverse")
 ci=json.loads(items["controls/COMPLETE_CONTROLLER_FORWARD_INVERSE.json"]);verify_inverse(ci)
 verify_inverse(json.loads(items["controls/PARENT_WORKER_INCREMENT_INVERSE.json"]))
 verify_inverse(json.loads(items["controls/COMPLETE_BINDING_FORWARD_INVERSE.json"]))
 oi=json.loads(items["controls/COMPLETE_OPERATOR_FORWARD_INVERSE.json"])
 for n,v in oi["files"].items():verify_inverse(v);need(items["controls/operator/"+n]==v["whole_after_utf8"].encode(),"operator exact after")
 worker=items["controls/NATIVE_ORIGINAL344.py"];need(worker==ci["whole_after_utf8"].encode(),"current worker")
 def definition(b,n):
  matches=[x for x in ast.parse(b).body if isinstance(x,(ast.FunctionDef,ast.ClassDef))and x.name==n];need(len(matches)==1,"unique definition")
  x=matches[0];return b"".join(b.splitlines(keepends=True)[x.lineno-1:x.end_lineno])
 for n,e in ci["original_functions"].items():
  a=definition(ci["whole_before_utf8"].encode(),n);b=definition(worker,n);need(a==b and pin(b)==e,"all14 exact functions")
 need(len(ci["original_functions"])==14,"all original functions")
 old=json.loads(items["controls/PARENT_WORKER_INCREMENT_INVERSE.json"])["whole_before_utf8"].encode()
 boundary=b"batch_size=128;expected_native_sessions="
 need(old.count(boundary)==worker.count(boundary)==1 and old[old.index(boundary):]==worker[worker.index(boundary):],"complete unchanged numerical tail")
 runtime=json.loads(items["controls/CURRENT_RUNTIME.json"])
 need(runtime==Q["runtime"]and list(sys.version_info[:3])==runtime["version"]and sys.implementation.name==runtime["implementation"],"current interpreter version")
 need(read(runtime["python"])==Path(sys.executable).read_bytes()and str(Path(sys.executable).resolve())==runtime["python"]["path"],"current binary")
 ast_names=[]
 for n,b in items.items():
  if n.startswith("controls/")and n.endswith(".py"):ast.parse(b,n);compile(b,n,"exec");ast_names.append(n)
 def document_inverse(v,actual):
  a=v["whole_before_utf8"].encode();b=v["whole_after_utf8"].encode()
  need(pin(a)==v["before"]and pin(b)==v["after"]and b==actual,"complete document endpoints")
  x=json.loads(a);y=json.loads(b);changed={k for k in x.keys()|y.keys()if x.get(k)!=y.get(k)}
  need(changed==set(v["changed_fields"]),"exact changed fields")
  restored=dict(y)
  for k in changed:
   if k in x:restored[k]=x[k]
   else:restored.pop(k)
  need(restored==x,"document reverse")
 for role in("canonical","matching"):
  qr=items["controls/"+role+"/REQUEST.json"];q=json.loads(qr);lr=items["controls/"+role+"/LAUNCH.json"];l=json.loads(lr)
  document_inverse(json.loads(items["controls/"+role+"/REQUEST_FULL_INVERSE.json"]),qr)
  document_inverse(json.loads(items["controls/"+role+"/LAUNCH_FULL_INVERSE.json"]),lr)
  oldq=json.loads(json.loads(items["controls/"+role+"/REQUEST_FULL_INVERSE.json"])["whole_before_utf8"])
  need(q["client_kind"]==role and q["ready"]is True and q["current_runtime"]==runtime,"role/current runtime")
  for k in("original_resources","original344_selection","original_request","original_worker"):need(q[k]==oldq[k],"original population/resources unchanged")
  need(q["original_resources"]=={"timeout_seconds":1200,"memory_max_bytes":4294967296,"cwd":"/home/qq/HeptaTorch-work","env":{"PYTHONHASHSEED":"0"},"batch_size":128,"native_timeout_seconds":30,"replay_timeout_seconds":10},"all original runtime budgets")
  for k,n in(("worker","NATIVE_ORIGINAL344.py"),("controller_inverse","COMPLETE_CONTROLLER_FORWARD_INVERSE.json"),("current_binding","SOURCE_COLD_CLIENT_BINDING.py"),("endpoint","ENDPOINT.json")):
   need(q[k]==dict(path=str(C/n),**pin(items["controls/"+n])),"current control cross pin")
  need(l["args"]==["-I","-S","-B",str(C/"NATIVE_ORIGINAL344.py")]and l["stdin"]==qr.decode(),"complete launch args/stdin")
  need(l["executable"]==runtime["invocation_path"]and l["cwd"]==runtime["cwd"]and l["env"]==runtime["env"],"current exact launch context")
  need(l["timeout_seconds"]==1200 and l["memory_max_bytes"]==4294967296 and l["nice"]==0 and l["cpu_quota_percent"]is None,"original total limits")
  need(q["read_rebindings"]==json.loads(items["controls/INPUT_PATH_PROJECTION.json"])["members"],"full finite input map")
 written={}
 for n,b in items.items():
  base=C if n.startswith("controls/")else I if n.startswith("inputs/")else Path(Q["compressed"])
  rel=n.split("/",1)[1];written[n]=put(base/rel,b)
 decoded={}
 for name,m in Q["compressed_members"].items():
  chunks=[]
  for part in m["parts"]:
   n=part if isinstance(part,str)else part["file"];b=items["compressed/"+n]
   if isinstance(part,dict):need(pin(b)=={k:part[k]for k in("bytes","sha256")},"original part identity")
   payload=b[:-1]if b.endswith(b"\n")else b
   chunk=base64.b64decode(payload,validate=True);need(base64.b64encode(chunk)==payload,"canonical part");chunks.append(chunk)
  compressed=b"".join(chunks);need(pin(compressed)==m["compressed"],"whole compressed original")
  if m["codec"]=="xz+base64-parts":
   d=lzma.LZMADecompressor();data=d.decompress(compressed,max_length=m["decoded"]["bytes"]+1)
   need(d.eof and not d.unused_data,"complete xz member")
  else:
   need(m["codec"]=="zlib+base64","known codec");d=zlib.decompressobj();data=d.decompress(compressed,m["decoded"]["bytes"]+1)
   need(d.eof and not d.unused_data and not d.unconsumed_tail,"complete zlib member");data+=d.flush()
  need(pin(data)==m["decoded"],"complete original decoded bytes")
  decoded[name]=put(I/m["output"],data);del data,compressed,chunks
 projection=json.loads(items["controls/INPUT_PATH_PROJECTION.json"])
 for oldpath,row in projection["members"].items():
  need(row["original"]["path"]==oldpath and {k:row["original"][k]for k in("bytes","sha256")}=={k:row["current"][k]for k in("bytes","sha256")},"only input locator projection")
  read(row["current"])
 R.update(status="PASS_EXACT_ORIGINAL344_CONTROL_MATERIALIZATION_ONLY",files=written,decoded_original_members=decoded,ast_files=ast_names,original_functions=ci["original_functions"],controller_edits=len(ci["exact_edits"]),historical_locator_count=len(projection["members"]),current_runtime=runtime,original_limits=dict(timeout_seconds=1200,memory_max_bytes=4294967296,batch_size=128,native_timeout_seconds=30,replay_timeout_seconds=10),prefix_executed=False,source_index=Q["endpoint"]["source_index"],native=Q["endpoint"]["native"])
except BaseException as e:R.update(status="FAIL_EXACT_ORIGINAL344_CONTROL_MATERIALIZATION",error=dict(type=type(e).__name__,text=str(e),traceback=traceback.format_exc()))
R.update(started_time_ns=start,finished_time_ns=time.time_ns(),process_cpu_ns=time.process_time_ns()-cpu)
rp=put(O/"REPORT.json",R);hp=put(O/"HANDOFF.json",dict(status=R["status"],report=rp,native_executed=False,compiler_executed=False,models_executed=False))
print(json.dumps(dict(status=R["status"],report=rp,handoff=hp),sort_keys=True),flush=True)
raise SystemExit(0 if R["status"].startswith("PASS_")else 1)
