import hashlib,json,os,re,stat,sys,types
from pathlib import Path
q=json.load(sys.stdin);F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watch={}
def need(v,m):
 if not v:raise AssertionError(m)
def js(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p):
 p=Path(p);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"unlinked")
 with os.fdopen(os.open(p,os.O_RDONLY|os.O_NOFOLLOW),"rb")as f:
  a=os.fstat(f.fileno());ph={k:str(getattr(a,k))for k in F};need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular single link");b=f.read();need(ph=={k:str(getattr(os.fstat(f.fileno()),k))for k in F},"open changed")
 need(ph=={k:str(getattr(p.lstat(),k))for k in F}and len(b)==a.st_size,"path changed")
 return b,{"path":str(p),"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"physical":ph}
def bind(p,h):
 b,s=read(p);need(s["sha256"]==h,"fixed pin "+str(p));watch[str(p)]=s;return b
def put(rel,b):
 p=O/rel;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:need(f.write(b)==len(b),"full write");f.flush();os.fsync(f.fileno())
 rb,r=read(p);need(rb==b,"readback");return r
O=Path(q["output"]);O.mkdir(mode=0o700,parents=True,exist_ok=False);os.umask(0o077)
put("controller.py",q["driver_source"].encode());put("request.json",js(q))
B=Path(q["base"]);S=B/"candidate/tools/current_runtime/source";bp=B/"candidate/tools/current_runtime/build.py";bb=bind(bp,q["builder_sha256"]);m=types.ModuleType("numeric_builder");m.__file__=str(bp);exec(compile(bb,str(bp),"exec"),m.__dict__)
mr=bind(S/"manifest.json",q["manifest_sha256"]);man=json.loads(mr);runtime,units,summary=m.check_sources(man,S,bind)
need(hashlib.sha256(runtime).hexdigest()==q["runtime_sha256"]and len(units)==42 and m.LIMITS==q["limits"],"capacity qualified base")
rp=m.parse_source(runtime);core=dict(rp["definitions"]);before=dict(core);all_defs={};groups={};headers={};owners={};protected=set(m.SUPPORT)
for e,b,p in units:
 n=e["name"];groups[n]=list(p["definitions"]);headers[n]=b.splitlines(keepends=True)[0]
 for f,body in p["definitions"].items():
  if n in protected and f not in p["exports"]:continue
  need(f not in all_defs,"provider unique");all_defs[f]=body;owners[f]=n
sp=q["structure"];sr=bind(sp["path"],sp["sha256"]);sd=m.parse_source(sr)["definitions"];need(set(sd)==set(core),"structure exact population")
changed=sorted(f for f in core if core[f]!=sd[f]);need(changed==sorted(q["structure_functions"]),"exact six structural functions")
deltas=[]
def replace(f,new,kind):
 global runtime
 old=core[f];need(old.splitlines()[0]==new.splitlines()[0],"signature unchanged "+f);need(runtime.count(old)==1,"unique wholebody "+f)
 runtime=runtime.replace(old,new);core[f]=new;all_defs[f]=new
 op=put("patch/old/"+f+".hepta",old);np=put("patch/new/"+f+".hepta",new)
 deltas.append({"function":f,"kind":kind,"old":op,"new":np,"old_calls":[c.decode()for c in m.CALL.findall(old)],"new_calls":[c.decode()for c in m.CALL.findall(new)]})
for f in changed:replace(f,sd[f],"structural")
seed=q["seed"];new=bind(seed["path"],seed["sha256"]);need(hashlib.sha256(core["strided60015_gradient_valid"]).hexdigest()==seed["old_sha256"],"seed old");replace("strided60015_gradient_valid",new,"structural_seed")
for f,item in sorted(q["patches"].items()):
 old=item["old_text"].encode();need(core[f]==old and hashlib.sha256(old).hexdigest()==item["old"]["sha256"],"numeric exact old "+f);bind(item["old"]["path"],item["old"]["sha256"]);replace(f,item["new_text"].encode(),"numeric")
specialization_proof=[]
for name,spec in q.get("helper_sources",{}).items():
 old=bind(spec["old"]["path"],spec["old"]["sha256"]);need(old==spec["old_text"].encode()and old==before[spec["original"]],"accepted helper body")
 text=old.decode()
 for oldname,newname in q["helper_renames"].items():text=text.replace(oldname,newname)
 if spec["raw"]:
  def raw_value(match):
   p=match.group(1)
   return "  "+p+"_numeric_delta:u64 = int.mul.wrap("+p+"_index,"+p+"_stride)\n  "+p+"_numeric_address:u64 = int.add.wrap("+p+"_base,"+p+"_numeric_delta)\n  "+p+"_numeric_eight:u64 = const() {\"value\":8}\n  "+p+"_value:u64 = call("+p+"_s,"+p+"_numeric_address,"+p+"_numeric_eight) {\"function\":\"typed_load\"}\n"
  text=re.sub(r'  (b\d+)_value:u64 = call\(\1_s,\1_base,\1_index,\1_stride,\1_node,\1_seed,\1_side,\1_order\) \{"function":"f64bcast_value_v2"\}\n',raw_value,text)
  text=re.sub(r',b\d+_(?:node|seed|side|order)(?::u64)?',"",text)
  need('"function":"f64bcast_value_v2"'not in text,"raw specialization fully resolved")
 need(text==q["new_functions"][name],"exact helper specialization")
 op=put("patch/helper-original/"+spec["original"]+".hepta",old)
 specialization_proof.append({"original":spec["original"],"new":name,"old":op,"raw_zero_mode_specialization":spec["raw"],"new_sha256":hashlib.sha256(text.encode()).hexdigest(),"rename_mapping":q["helper_renames"]})
helper_proof=put("patch/helper-specializations.json",js(specialization_proof))

newnames=[]
for f,text in sorted(q["new_functions"].items()):
 need(f not in all_defs,"new function unique");body=text.encode();core[f]=body;all_defs[f]=body;owners[f]="alpha_view_partition_r40_v1";groups[owners[f]].append(f);runtime+=body;newnames.append(f);put("patch/new/"+f+".hepta",body)
need(len(m.parse_source(runtime)["definitions"])==3941+len(newnames),"exact aggregate definitions")
inverse=runtime
for f in newnames:need(inverse.endswith(core[f])or inverse.count(core[f])==1,"unique new");inverse=inverse.replace(core[f],b"")
for row in reversed(deltas):f=row["function"];inverse=inverse.replace(core[f],before[f])
need(inverse==bind(S/man["runtime"]["path"],q["runtime_sha256"]),"complete inverse base")
calls={f:tuple(c.decode()for c in m.CALL.findall(body))for f,body in all_defs.items()}
def emit(n):
 fs=groups[n];imports=sorted({c for f in fs for c in calls[f]}-set(fs));decl=[]
 for f in imports:
  need(f in all_defs,"resolved "+f);h=all_defs[f].splitlines(keepends=True)[0];decl.append(h.split(b" entry(")[0]+b" external()\n")
 return headers[n]+b"exports("+",".join(fs).encode()+b")\n"+b"".join(decl)+b"".join(all_defs[f]for f in fs)
newman=json.loads(mr);newman["name"]="rankn-f64-numeric-resume3-v5";
counts=m.parse_source(runtime)
for key in("functions","blocks","instructions"):newman["runtime"][key]=counts[key]
newman["runtime"]["sha256"]=hashlib.sha256(runtime).hexdigest();put("candidate/tools/current_runtime/source/"+newman["runtime"]["path"],runtime)
errors=[];unitstats=[];graph={};external=sum(sum(owners[c]!=owners[f]for c in calls[f])for f in core)+sum(sum(c.decode()in p["imports"]for c in m.CALL.findall(b))for e,b,p in units if e["name"]in protected)
for e,old,p in units:
 n=e["name"];body=old if n in protected else emit(n);pin=put("candidate/tools/current_runtime/source/"+e["path"],body)
 for ne in newman["units"]:
  if ne["name"]==n:ne["sha256"]=pin["sha256"]
 try:
  parsed=m.parse_source(body,unit=True);unitstats.append({"unit":n,"instructions":parsed["instructions"],"signatures":len(parsed["signatures"]),"bytes":len(body)})
 except Exception as exc:errors.append({"unit":n,"error":str(exc)})
 graph[n]=sorted({owners[c]for f in groups[n]if f in core for c in calls[f]if owners[c]!=n})if n not in protected else sorted({owners[c]for c in p["imports"]})
mp=put("candidate/tools/current_runtime/source/manifest.json",js(newman));put("candidate/tools/current_runtime/build.py",bb);stack=bind(B/"candidate/tools/stack_budget/inspect_stack.py",q["stack_sha256"]);put("candidate/tools/stack_budget/inspect_stack.py",stack)
try:
 nr,nu,ns=m.check_sources(newman,O/"candidate/tools/current_runtime/source",bind);need(nr==runtime,"aggregate equal");need(external<=32768,"external calls cap")
except Exception as exc:errors.append({"complete_builder":str(exc)});ns=None
for name in("f64bcast_partial_v2","rankn_fill_tensor"):
 put("inspection/"+name+".hepta",core[name])
for p,s in watch.items():need(read(p)[1]==s,"all input bytes and nine fields unchanged")
report={"schema":"heptatorch.f64-numeric.source.r40.v1","status":"SOURCE_DRAFT"if errors else"PASS_SOURCE_ONLY","runtime_qualified":False,"runtime":{"bytes":len(runtime),"sha256":hashlib.sha256(runtime).hexdigest()},"manifest":mp,"functions":len(core),"units":len(units),"deltas":deltas,"new_functions":newnames,"helper_specializations":helper_proof,"wholebody_inverse":True,"source_external_calls":external,"limits":m.LIMITS,"unit_stats":unitstats,"module_graph":graph,"errors":errors,"source_summary":ns,"input_states":watch}
rp=put("report.json",js(report));print(json.dumps({"report":rp,"status":report["status"],"runtime":report["runtime"],"manifest":mp,"source_external_calls":external,"errors":errors}),flush=True)
