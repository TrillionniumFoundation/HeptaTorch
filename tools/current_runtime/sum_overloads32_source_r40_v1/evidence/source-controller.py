import os,sys,json,hashlib,stat,re,types,collections,difflib,traceback
from pathlib import Path
q=json.load(sys.stdin);O=Path(q["root"]);os.umask(0o077)
if not(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize):raise SystemExit("isolated source builder")
if O.exists()or not O.is_absolute():raise SystemExit("new absolute candidate root")
O.mkdir(parents=True,mode=0o700)
P9=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");inputs={};outputs={}
def ph(s):return{k:str(getattr(s,k))for k in P9}
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def js(x):return(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
def need(v,m):
 if not v:raise AssertionError(m)
def read(p,expected=None):
 p=Path(p);s=p.lstat();need(p.is_absolute()and stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not any(x.is_symlink()for x in(p,*p.parents)),"direct single-link input")
 b=p.read_bytes();st={**pin(b),"physical":ph(s)};need(ph(s)==ph(p.lstat()),"stable input")
 if expected:
  for k in("bytes","sha256"):
   if k in expected:need(st[k]==expected[k],"exact input "+str(p))
 if str(p)in inputs:need(inputs[str(p)]==st,"input readback")
 inputs[str(p)]=st;return b
def put(rel,b):
 p=O/rel;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:need(f.write(b)==len(b),"complete write");f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"complete output readback");outputs[str(p)]={**pin(b),"physical":ph(p.lstat())};return{"path":str(p),**pin(b)}
put("run.py",q["script"].encode());put("request.json",js(q))
try:
 parent=Path(q["basis"]);src=parent/"tools/current_runtime/source";target=O/"candidate/tools/current_runtime/source"
 br=read(parent/"tools/current_runtime/build.py",{"bytes":18797,"sha256":"7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"})
 B=types.ModuleType("fixed_builder");B.__file__=str(O/"candidate/tools/current_runtime/build.py");exec(compile(br,B.__file__,"exec"),B.__dict__)
 need(B.LIMITS==q["limits"],"same fourteen limits")
 mr=read(src/"manifest.json",q["manifest"]);M=json.loads(mr);rr=read(src/M["runtime"]["path"],q["runtime"])
 parentraw,oldunits,oldsummary=B.check_sources(M,src,lambda p,expected:read(p,{"sha256":expected}))
 parsed=B.parse_source(rr);need(parsed["functions"]==3941,"complete parent functions")
 newruntime=rr;patches=[];body_changes=[]
 for name,delta in q["changes"].items():
  old=delta["old"].encode();new=delta["new"].encode()
  need(parsed["definitions"][name]==old and rr.count(old)==1,"exact old whole function "+name)
  forward=old
  for edit in delta["literals"]:
   need(forward.count(edit["old"].encode())==1,"unique literal forward");forward=forward.replace(edit["old"].encode(),edit["new"].encode(),1)
  need(forward==new,"complete literal forward")
  backward=new
  for edit in reversed(delta["literals"]):
   need(backward.count(edit["new"].encode())==1,"unique literal reverse");backward=backward.replace(edit["new"].encode(),edit["old"].encode(),1)
  need(backward==old,"complete literal reverse")
  need(B.CALL.findall(old)==B.CALL.findall(new),"same ordered static calls")
  newruntime=newruntime.replace(old,new,1);put("old/"+name+".hepta",old);put("new/"+name+".hepta",new)
  body_changes.append({"name":name,"old":pin(old),"new":pin(new),"ordered_calls_identical":True})
  patches.extend(difflib.unified_diff(old.decode().splitlines(True),new.decode().splitlines(True),fromfile="old/"+name+".hepta",tofile="new/"+name+".hepta"))
 N=json.loads(mr);N["name"]="sum_overloads32_real_native_r40_v1";np=B.parse_source(newruntime)
 need(np["definitions"].keys()==parsed["definitions"].keys(),"function set retained")
 need(all(np["definitions"][n]==b for n,b in parsed["definitions"].items()if n not in q["changes"]),"all other whole function bodies exact")
 N["runtime"]={**N["runtime"],"sha256":B.sha(newruntime),**{k:np[k]for k in("functions","blocks","instructions")}}
 blobs={str(target/"runtime.hepta"):newruntime};changed_units=[];inverse_files=[]
 for entry,raw,unit in oldunits:
  fresh=raw
  for name,delta in q["changes"].items():
   if name in unit["definitions"]:
    need(unit["definitions"][name]==delta["old"].encode()and fresh.count(delta["old"].encode())==1,"unit exact old body")
    fresh=fresh.replace(delta["old"].encode(),delta["new"].encode(),1)
  row=next(e for e in N["units"]if e["name"]==entry["name"])
  row["sha256"]=B.sha(fresh)
  if fresh!=raw:
   row.pop("expected_object_sha256",None);changed_units.append(entry["name"])
  blobs[str(target/entry["path"])]=fresh
  put("inverse-parent/tools/current_runtime/source/"+entry["path"],raw)
  inverse=fresh
  for name,delta in reversed(list(q["changes"].items())):
   if name in unit["definitions"]:inverse=inverse.replace(delta["new"].encode(),delta["old"].encode(),1)
  need(inverse==raw,"full unit inverse")
 nr=js(N);blobs[str(target/"manifest.json")]=nr
 def bind(p,expected):
  raw=blobs[str(p)];need(B.sha(raw)==expected,"in-memory target pin");return raw
 _,units,summary=B.check_sources(N,target,bind)
 providers={}
 for e,raw,u in units:
  for name in u["exports"]:need(name not in providers,"unique provider");providers[name]=e["name"]
 graph={};external=0;details=[]
 for e,raw,u in units:
  count=0
  for name,body in u["definitions"].items():
   key=name if name in u["exports"]else"@"+e["name"]+":"+name;targets=[]
   for called_b in B.CALL.findall(body):
    called=called_b.decode()
    if called in u["definitions"]:
     dest=called if called in u["exports"]else"@"+e["name"]+":"+called
    else:
     need(called in providers and called in u["imports"],"declared resolved callee");dest=called;count+=1
    targets.append(dest)
   graph[key]=set(targets)
  external+=count;details.append({"name":e["name"],"functions":u["functions"],"function_table":len(u["signatures"]),"blocks":u["blocks"],"instructions":u["instructions"],"bytes":len(raw),"external_calls":count,"source_sha256":B.sha(raw)})
 need(external==32768,"exact source external calls including private support")
 need(all(v<=graph.keys()for v in graph.values()),"complete scoped graph")
 incoming={n:0 for n in graph}
 for vs in graph.values():
  for n in vs:incoming[n]+=1
 todo=[n for n,v in incoming.items()if v==0];seen=0
 while todo:
  n=todo.pop();seen+=1
  for c in graph[n]:
   incoming[c]-=1
   if incoming[c]==0:todo.append(c)
 need(seen==len(graph),"scoped function DAG")
 inverse=newruntime
 for name,d in reversed(list(q["changes"].items())):inverse=inverse.replace(d["new"].encode(),d["old"].encode(),1)
 need(inverse==rr,"complete aggregate inverse")
 put("inverse-parent/tools/current_runtime/source/runtime.hepta",rr);put("inverse-parent/tools/current_runtime/source/manifest.json",mr)
 inspector=read(parent/"tools/stack_budget/inspect_stack.py",{"sha256":"71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92"})
 for rel,raw in (("tools/current_runtime/build.py",br),("tools/stack_budget/inspect_stack.py",inspector)):
  put("candidate/"+rel,raw);put("inverse-parent/"+rel,raw)
 for p,b in blobs.items():put(str(Path(p).relative_to(O)),b)
 put("source.patch","".join(patches).encode());put("literal-edits.json",js({n:v["literals"]for n,v in q["changes"].items()}))
 evidence=[]
 for name in q["origin_names"]:
  need(name in parsed["definitions"],"actual creation or consumer source");evidence.append(put("origin-evidence/"+name+".hepta",parsed["definitions"][name]))
 put("ABI-extension.json",js(q["abi"]))
 put("scope.json",js(q["scope"]))

 for p,s in list(inputs.items()):read(p,s)
 for p,s in outputs.items():
  path=Path(p);need(pin(path.read_bytes())=={k:s[k]for k in("bytes","sha256")}and ph(path.lstat())==s["physical"],"new output stable")
 report={"schema":"heptatorch.sum-overloads32.complete-source.r40.v1","status":"PASS_COMPLETE_SOURCE_BODY_DAG_LIMITS_AND_INVERSE","basis":str(parent),"runtime":{"path":str(target/"runtime.hepta"),**pin(newruntime)},"manifest":{"path":str(target/"manifest.json"),**pin(nr)},"target":{k:np[k]for k in("functions","blocks","instructions")},"limits":B.LIMITS,"unit_details":details,"source_external_calls_including_support":external,"external_call_headroom":32768-external,"scoped_function_nodes":len(graph),"scoped_function_edges":sum(map(len,graph.values())),"module_dependencies":summary["module_dependencies"],"changed_functions":body_changes,"unchanged_functions":3941-len(body_changes),"changed_units":changed_units,"support_complete_bytes_unchanged":True,"all_function_placements_unchanged":True,"all_static_call_sequences_unchanged":True,"all_parent_files_complete_inverse":True,"inputs":inputs,"outputs":outputs,"origin_evidence":evidence,"scope":q["scope"],"native_executed":False,"Torch_executed":False,"full_pytorch_rewrite_complete":False,"all_17_gates":"HOLD"}
 rp=put("source-report.json",js(report));print(json.dumps({"status":report["status"],"report":rp,"runtime":report["runtime"],"manifest":report["manifest"],"target":report["target"],"changed_units":changed_units,"source_external_calls":external,"unit_peak_instructions":max(x["instructions"]for x in details),"origin_evidence":evidence}),flush=True)
except BaseException:
 put("failure.json",js({"status":"FAIL","traceback":traceback.format_exc()}));raise
