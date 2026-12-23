import hashlib,json,os,re,stat,sys,types
from pathlib import Path
q=json.load(sys.stdin);P=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
def need(v,m):
 if not v:raise ValueError(m)
def read(p):
 p=Path(p);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"unlinked absolute path")
 with os.fdopen(os.open(p,os.O_RDONLY|os.O_NOFOLLOW),"rb")as f:
  a=os.fstat(f.fileno());s={k:str(getattr(a,k))for k in P};need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular single-link");b=f.read();need(s=={k:str(getattr(os.fstat(f.fileno()),k))for k in P},"open changed")
 need(s=={k:str(getattr(p.lstat(),k))for k in P},"path changed")
 return b,{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"physical":s}
watch={}
def bind(p,h):
 b,s=read(p);need(s["sha256"]==h,"pin "+str(p));watch[str(p)]=s;return b
def put(p,b):
 p=Path(p);p.parent.mkdir(mode=0o700,parents=True,exist_ok=True);need(not any(x.is_symlink()for x in(p,*p.parents)),"unlinked output")
 with p.open("xb")as f:need(f.write(b)==len(b),"full write");f.flush();os.fsync(f.fileno())
 a,s=read(p);need(a==b,"readback");return s
def js(x):return(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
R=Path(q["parent"]);S=R/"candidate/tools/current_runtime/source";O=Path(q["output"]);need(not O.exists(),"new output")
bp=R/"candidate/tools/current_runtime/build.py";bb=bind(bp,q["builder_sha256"]);m=types.ModuleType("numeric_placement");m.__file__=str(bp);exec(compile(bb,str(bp),"exec"),m.__dict__)
mr=bind(S/"manifest.json",q["manifest_sha256"]);man=json.loads(mr);runtime,pu,summary=m.check_sources(man,S,bind)
need(hashlib.sha256(runtime).hexdigest()==q["runtime_sha256"]and len(pu)==41 and summary["functions"]==3941 and m.LIMITS==q["limits"],"fixed parent")
core=set(m.parse_source(runtime)["definitions"]);defs={};owners={};groups={};headers={};protected=set(m.SUPPORT);support_calls=0
for ent,b,p in pu:
 n=ent["name"];headers[n]=re.match(rb"hia-asm.v1 hepta.hia.program.v8 [^\n]+\n",b).group();groups[n]=list(p["definitions"])
 if n in protected:support_calls+=sum(x.decode()in p["imports"]for x in m.CALL.findall(b))
 for f,v in p["definitions"].items():
  if n in protected and f not in p["exports"]:continue
  need(f not in defs,"duplicate global provider");defs[f]=v;owners[f]=n
original=dict(owners);original_defs=dict(defs);calls={f:tuple(c.decode()for c in m.CALL.findall(b))for f,b in defs.items()}
def emit(n):
 fs=groups[n];used={c for f in fs for c in calls[f]};imports=sorted(used-set(fs));need(all(f in defs for f in imports),"unresolved");decl=[]
 for f in imports:
  h=defs[f].splitlines(keepends=True)[0];need(b" entry("in h,"provider");decl.append(h.split(b" entry(")[0]+b" external()\n")
 return headers[n]+b"exports("+",".join(fs).encode()+b")\n"+b"".join(decl)+b"".join(defs[f]for f in fs)
def count():return support_calls+sum(sum(owners[c]!=owners[f]for c in calls[f])for f in core)
before=count();need(before==32759,"parent census");moves=[];total=0;skips=[]

new_unit="numeric_capacity_partition_r40_v1";base_unit="scan3920v1_00"
base=set(groups[base_unit]);incoming_base={};incoming_by_unit={n:{}for n in groups}
for n,fs in groups.items():
 if n in protected:continue
 for f in fs:
  for c in calls[f]:incoming_by_unit[n][c]=incoming_by_unit[n].get(c,0)+1
admissions=[]
for f in core-base:
 cs=calls[f]
 if cs and {owners[c]for c in cs}=={base_unit}:
  gain=len(cs)-incoming_by_unit[owners[f]].get(f,0)
  if gain>0:admissions.append((-gain,defs[f].count(b" = "),f))
leaders=[f for _,_,f in sorted(admissions)[:5]];keep=set()
for f in leaders:keep.update(calls[f])
pending=list(keep)
while pending:
 f=pending.pop()
 for c in calls[f]:
  if c in base and c not in keep:keep.add(c);pending.append(c)
need(keep<=base and keep and keep!=base,"nontrivial closed primitive layer")
relocated=[f for f in groups[base_unit]if f not in keep]
groups[base_unit]=[f for f in groups[base_unit]if f in keep];groups[new_unit]=relocated
headers[new_unit]=("hia-asm.v1 hepta.hia.program.v8 "+new_unit+"\n").encode()
for f in relocated:owners[f]=new_unit
m.parse_source(emit(base_unit),unit=True);m.parse_source(emit(new_unit),unit=True)
total=before-count();moves.append({"kind":"closed_dependency_layer_split","from":base_unit,"to":new_unit,"functions":relocated,"kept_primitives":sorted(keep),"admission_candidates":leaders,"saved_calls":total,"moved_instructions":sum(defs[f].count(b" = ")for f in relocated)})

while total<q["target_saved_calls"]and len(moves)<q["max_moves"]:
 incoming={n:{}for n in groups}
 for n,fs in groups.items():
  if n in protected:continue
  for f in fs:
   for c in calls[f]:incoming[n][c]=incoming[n].get(c,0)+1
 options=[]
 for f in sorted(core):
  source=owners[f];cs=calls[f]
  if source in protected or not cs or f in cs:continue
  ts={owners[c]for c in cs}
  if len(ts)!=1:continue
  target=next(iter(ts))
  if target==source or target in protected:continue
  saved=len(cs)-incoming[source].get(f,0)+incoming[target].get(f,0)
  if saved>0:options.append((-saved/max(1,defs[f].count(b" = ")),-saved,len(defs[f]),f,source,target))
 changed=False
 for score,neg,size,f,source,target in sorted(options):
  oldsource=list(groups[source]);oldtarget=list(groups[target]);groups[source].remove(f);groups[target].append(f);owners[f]=target
  try:
   sp=m.parse_source(emit(source),unit=True);tp=m.parse_source(emit(target),unit=True);need(sp["definitions"],"empty core")
  except Exception as e:
   owners[f]=source;groups[source]=oldsource;groups[target]=oldtarget;skips.append({"function":f,"from":source,"to":target,"reason":str(e)});continue
  now=count();saved=before-total-now;need(saved==-neg and saved>0,"exact savings");total+=saved
  moves.append({"function":f,"from":source,"to":target,"bytes":len(defs[f]),"sha256":hashlib.sha256(defs[f]).hexdigest(),"saved_calls":saved,"target_instructions":tp["instructions"],"target_signatures":len(tp["signatures"])});changed=True;break
 if not changed:break
O.mkdir(mode=0o700);put(O/"controller.py",q["driver_source"].encode());put(O/"request.json",js(q));D=O/"candidate/tools/current_runtime/source";nm=json.loads(mr);nm["name"]="rankn-f64-numeric-resume3-placement-base-v4";changes=[]
for ent,raw,p in pu:
 n=ent["name"];new=raw if n in protected else emit(n);np=m.parse_source(new,unit=True);need(all(np["definitions"][f]==(p["definitions"][f]if n in protected else defs[f])for f in np["definitions"]),"body changed");st=put(D/ent["path"],new)
 for e in nm["units"]:
  if e["name"]==n:e["sha256"]=st["sha256"]
 changes.append({"unit":n,"before":ent["sha256"],"after":st["sha256"],"functions_before":list(p["definitions"]),"functions_after":list(np["definitions"]),"imports_before":sorted(p["imports"]),"imports_after":sorted(np["imports"])})
part=emit(new_unit);partstate=put(D/"units"/(new_unit+".hepta"),part);nm["units"].insert(-1,{"name":new_unit,"path":"units/"+new_unit+".hepta","sha256":partstate["sha256"]})
changes.append({"unit":new_unit,"before":None,"after":partstate["sha256"],"functions_before":[],"functions_after":groups[new_unit],"imports_before":[],"imports_after":sorted(m.parse_source(part,unit=True)["imports"])})
put(D/nm["runtime"]["path"],runtime);mp=put(D/"manifest.json",js(nm));put(O/"candidate/tools/current_runtime/build.py",bb)
stack=bind(R/"candidate/tools/stack_budget/inspect_stack.py",q["stack_sha256"]);put(O/"candidate/tools/stack_budget/inspect_stack.py",stack)
nr,nu,ns=m.check_sources(nm,D,bind);need(nr==runtime,"runtime bytes changed");after=sum(sum(c.decode()in p["imports"]for c in m.CALL.findall(b))for e,b,p in nu)
need(after==before-total==count()and after<=32768,"census mismatch");need(defs==original_defs,"function bytes changed")
for path,s in watch.items():need(read(path)[1]==s,"accepted input changed")
plan=put(O/"owner-plan.json",js({"schema":"heptatorch.numeric.owner-plan.r40.v1","original":{f:original[f]for f in sorted(core)},"candidate":{f:owners[f]for f in sorted(core)},"moves":moves}))
report={"schema":"heptatorch.numeric.placement-source.r40.v1","status":"PASS_SOURCE_ONLY","runtime_qualified":False,"full_pytorch_rewrite_complete":False,"runtime_unchanged":True,"runtime":nm["runtime"],"manifest":mp,"functions":3941,"units":42,"all_whole_function_bodies_and_signatures_unchanged":True,"external_calls_before":before,"external_calls_after":after,"saved_external_calls":total,"headroom":32768-after,"moves":moves,"module_changes":changes,"limits":m.LIMITS,"source_summary":ns,"owner_plan":plan,"input_states":watch,"capacity_refusals":skips}
rp=put(O/"report.json",js(report));print(json.dumps({"status":report["status"],"output":str(O),"report":rp,"manifest":mp,"moves":len(moves),"saved_calls":total,"external_calls":after,"headroom":32768-after,"functions":3941,"units":42,"plan":plan}),flush=True)
