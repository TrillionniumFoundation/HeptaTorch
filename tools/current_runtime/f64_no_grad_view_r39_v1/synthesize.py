import hashlib,json,os,re,stat,sys,types,difflib
from pathlib import Path
if not __debug__:raise SystemExit("assertions required")
q=json.load(sys.stdin);root=Path(q["root"])
if root.exists():raise ValueError("fresh output required")
root.mkdir(mode=0o700)
P=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
watched={};originals={};outputs={}
def require(ok,m):
 if not ok:raise ValueError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def enc(x):return (json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
def read(p,expected=None,watch=True):
 p=Path(p);require(p.is_absolute() and not any(x.is_symlink()for x in(p,*p.parents)),"non-symlink absolute path")
 fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
 with os.fdopen(fd,"rb")as f:
  st=os.fstat(f.fileno());a={k:str(getattr(st,k))for k in P};require(stat.S_ISREG(st.st_mode)and st.st_nlink==1,"regular single link");raw=f.read()
  require(a=={k:str(getattr(os.fstat(f.fileno()),k))for k in P},"changed while open")
 require(a=={k:str(getattr(p.lstat(),k))for k in P},"path changed")
 s={"bytes":len(raw),"sha256":sha(raw),"physical":a}
 if expected is not None:require(s["sha256"]==expected,"SHA differs "+str(p))
 if watch:
  require(str(p)not in watched or watched[str(p)]==s,"input changed");watched[str(p)]=s;originals[str(p)]=raw
 return raw,s
def write(p,raw):
 p=Path(p);p.parent.mkdir(mode=0o700,parents=True,exist_ok=True);require(not any(x.is_symlink()for x in(p,*p.parents)),"output symlink")
 fd=os.open(p,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
 with os.fdopen(fd,"wb")as f:require(f.write(raw)==len(raw),"short write");f.flush();os.fsync(f.fileno())
 back,s=read(p,watch=False);require(back==raw,"full output mismatch");outputs[str(p)]=s;return s
write(root/"request.json",enc(q));write(root/"synthesize.py",q["script"].encode())
base=Path(q["basis"]);bpath=base.parent/"build.py";braw,_=read(bpath,q["builder_sha256"])
B=types.ModuleType("fixed_builder");B.__file__=str(bpath);exec(compile(braw,str(bpath),"exec"),B.__dict__)
require(B.LIMITS==q["limits"],"14 limits changed")
mraw,_=read(base/"manifest.json",q["manifest_sha256"]);manifest=json.loads(mraw)
raw,oldunits,oldsummary=B.check_sources(manifest,base,lambda p,expected:read(p,expected)[0])
require(sha(raw)==q["runtime_sha256"] and oldsummary["functions"]==3889 and len(oldunits)==35,"basis census")
runtime=B.parse_source(raw);defs=runtime["definitions"];newdefs=dict(defs)
require(len(q["changes"])==10,"exactly ten function replacements")
for name,delta in q["changes"].items():
 old=delta["old"].encode();new=delta["new"].encode()
 require(defs[name]==old and sha(old)==delta["old_sha256"],"full old function differs "+name)
 current=old
 for x in delta["literals"]:
  before=x["old"].encode();after=x["new"].encode();require(current.count(before)==1,"forward literal count");current=current.replace(before,after)
 require(current==new,"new body differs")
 for x in reversed(delta["literals"]):
  before=x["old"].encode();after=x["new"].encode();require(current.count(after)==1,"inverse literal count");current=current.replace(after,before)
 require(current==old,"full function inverse")
 newdefs[name]=new
 write(root/"old"/(name+".hepta"),old);write(root/"new"/(name+".hepta"),new)
newruntime=raw
for name,delta in q["changes"].items():
 old=delta["old"].encode();new=delta["new"].encode();require(newruntime.count(old)==1,"runtime unique body");newruntime=newruntime.replace(old,new)
inverse=newruntime
for name,delta in reversed(list(q["changes"].items())):inverse=inverse.replace(delta["new"].encode(),delta["old"].encode())
require(inverse==raw,"complete runtime inverse")
parsed=B.parse_source(newruntime);require(parsed["definitions"]==newdefs,"complete aggregate body set")
headers={n:B.HEADER.match(body)[0].rsplit(b" entry(",1)[0]+b" external()\n"for n,body in newdefs.items()}
for entry,unitraw,unit in oldunits:
 for name in unit["exports"]:
  if name not in headers:headers[name]=B.HEADER.match(unit["definitions"][name])[0].rsplit(b" entry(",1)[0]+b" external()\n"
order={e["name"]:list(u["definitions"])for e,_,u in oldunits}
helper="to_view_edge_flag_at";require(helper in order["scan3920v1_04"],"helper old placement")
def census(units):
 rows=[]
 for e,ur,u in units:
  calls=[n.decode()for body in u["definitions"].values()for n in B.CALL.findall(body)]
  external=sum(n not in u["definitions"]for n in calls)
  rows.append({"name":e["name"],"functions":u["functions"],"function_table":len(u["signatures"]),"blocks":u["blocks"],"instructions":u["instructions"],"source_bytes":len(ur),"calls":len(calls),"external_calls":external})
 return {"units":rows,"external_calls":sum(x["external_calls"]for x in rows),"all_calls":sum(x["calls"]for x in rows)}
oldcensus=census(oldunits);require(oldcensus["external_calls"]==32688,"full basis external call count")
attempts=[];chosen=None
for capacity_name in ("taddr",):
 destination="f64_view_dag_low_v1"
 require(capacity_name in order["scan3920v1_03"],"capacity source placement")
 placements={n:list(v)for n,v in order.items()};placements["scan3920v1_04"].remove(helper);placements["scan3920v1_03"].remove(capacity_name);placements[destination]+=[helper,capacity_name]
 newraws={};newmanifest=json.loads(mraw);newmanifest.pop("expected_native_sha256",None);newmanifest["name"]+= "-f64-no-grad-view-v6"
 for e,oldraw,u in oldunits:
  name=e["name"]
  if name in B.SUPPORT:newraws[e["path"]]=oldraw;continue
  names=placements[name]
  if names==order[name] and all(newdefs[n]==defs[n]for n in names):newraws[e["path"]]=oldraw;continue
  bodies=[newdefs[n]for n in names]
  local=set(names);targets={t.decode()for body in bodies for t in B.CALL.findall(body)}-local
  oldimports={m[1].decode():m[0]for m in B.HEADER.finditer(oldraw)if m[5]==b"external()"}
  declared_names=[n for n in oldimports if n not in local]
  declared_names+=sorted(targets-set(declared_names))
  declared=b"".join(oldimports[n]if n in oldimports else headers[n]for n in declared_names)
  header=oldraw.split(b"\n",1)[0]+b"\n"
  candidate=header+b"exports("+",".join(names).encode()+b")\n"+declared+b"".join(bodies)
  newraws[e["path"]]=candidate
 newmanifest["runtime"]={"path":"runtime.hepta","sha256":sha(newruntime),"functions":parsed["functions"],"blocks":parsed["blocks"],"instructions":parsed["instructions"]}
 for e in newmanifest["units"]:
  e["sha256"]=sha(newraws[e["path"]])
  if e["name"]not in B.SUPPORT:e.pop("expected_object_sha256",None)
 virtual={**newraws,"runtime.hepta":newruntime}
 def bind(p,expected):
  b=virtual[str(Path(p).relative_to(base))];require(sha(b)==expected,"virtual pin");return b
 try:
  nr,nu,ns=B.check_sources(newmanifest,base,bind);nc=census(nu)
  require(nc["external_calls"]<=32768,"external call cap")
  require(ns["functions"]==3889 and ns["units_planned"]==35 and ns["global_exports"]==3900,"new census")
  attempts.append({"helper_destination":destination,"capacity_function":capacity_name,"status":"PASS","census":nc})
  if chosen is None or nc["external_calls"]<chosen[5]["external_calls"]:chosen=(destination,newmanifest,newraws,nu,ns,nc,capacity_name)
 except Exception as error:
  attempts.append({"helper_destination":destination,"capacity_function":capacity_name,"status":"FAIL","error_type":type(error).__name__,"error":str(error)})
write(root/"placement-attempts.json",enc(attempts))
require(chosen is not None,"bounded three-placement source plans rejected")
destination,newmanifest,newraws,newunits,newsummary,newcensus,capacity_name=chosen
candidate=root/"candidate";source=candidate/"tools/current_runtime/source"
write(candidate/"tools/current_runtime/build.py",braw)
inspector=base.parents[2]/"tools/stack_budget/inspect_stack.py";ir,_=read(inspector,B.INSPECTOR);write(candidate/"tools/stack_budget/inspect_stack.py",ir)
write(source/"runtime.hepta",newruntime);nmraw=enc(newmanifest);write(source/"manifest.json",nmraw)
write(root/"inverse/runtime.hepta",raw);write(root/"inverse/manifest.json",mraw)
changed_units=[];unchanged_units=[]
for e,oldraw,u in oldunits:
 new=newraws[e["path"]];write(source/e["path"],new)
 if oldraw!=new:
  changed_units.append(e["name"]);write(root/"inverse"/e["path"],oldraw)
 else:unchanged_units.append(e["name"])
 for n,body in B.parse_source(new,unit=True)["definitions"].items():
  if e["name"]not in B.SUPPORT:require(body==newdefs[n],"emitted full body differs")
 oldsupport=e["name"]in B.SUPPORT
 if oldsupport:require(new==oldraw,"support changed")
write(root/"literal-edits.json",enc(q["changes"]))
patch="".join("".join(difflib.unified_diff(c["old"].splitlines(True),c["new"].splitlines(True),fromfile="old/"+n+".hepta",tofile="new/"+n+".hepta"))for n,c in q["changes"].items()).encode()
write(root/"source.patch",patch)
function_rows={n:{"old":{"bytes":len(defs[n]),"sha256":sha(defs[n])},"new":{"bytes":len(newdefs[n]),"sha256":sha(newdefs[n])},"inverse":True}for n in q["changes"]}
changed_function_placements={n:next(e["name"]for e,_,u in newunits if n in u["definitions"])for n in q["changes"]}

for p,old in originals.items():
 current,state=read(p,watch=False);require(current==old and state==watched[p],"input final identity differs "+p)
for p,state in outputs.items():require(read(p,watch=False)[1]==state,"output final identity differs "+p)
report={"schema":"heptatorch.f64-no-grad-view-source.v1","status":"PASS_COMPLETE_SOURCE_BODY_DAG_LIMITS_AND_INVERSE","basis":oldsummary,"target":newsummary,"runtime":{"path":str(source/"runtime.hepta"),"bytes":len(newruntime),"sha256":sha(newruntime)},"manifest":{"path":str(source/"manifest.json"),"bytes":len(nmraw),"sha256":sha(nmraw)},"changes":function_rows,"changed_function_placements":changed_function_placements,"changed_functions":10,"unchanged_core_functions":3879,"capacity_move":{"name":capacity_name,"from":"scan3920v1_03","to":destination,"body_bytes":len(defs[capacity_name]),"body_sha256":sha(defs[capacity_name]),"body_unchanged":True},"helper_move":{"name":helper,"from":"scan3920v1_04","to":destination,"body_bytes":len(defs[helper]),"body_sha256":sha(defs[helper]),"body_unchanged":True},"changed_units":changed_units,"unchanged_units":unchanged_units,"all_35_original_unit_paths_preserved":True,"all_support_bytes_unchanged":True,"full_runtime_inverse":True,"all_changed_unit_inverse_saved":True,"limits":B.LIMITS,"limits_unchanged":True,"basis_call_census":oldcensus,"target_call_census":newcensus,"external_call_cap":32768,"external_call_headroom":32768-newcensus["external_calls"],"placement_attempts":attempts,"inputs":watched,"outputs":outputs,"all_input_and_output_bytes_and_nine_physical_fields_unchanged":True,"native_compiled":False,"runtime_qualified":False,"full_pytorch_rewrite_complete":False}
rp=root/"source-report.json";rp.write_bytes(enc(report));rr=rp.read_bytes()
print(json.dumps({"status":report["status"],"report":{"path":str(rp),"bytes":len(rr),"sha256":sha(rr)},"runtime":report["runtime"],"manifest":report["manifest"],"changed_functions":10,"helper_move":report["helper_move"],"capacity_move":report["capacity_move"],"changed_units":changed_units,"changed_function_placements":changed_function_placements,"source_external_calls":newcensus["external_calls"],"headroom":report["external_call_headroom"],"functions":newsummary["functions"],"blocks":newsummary["blocks"],"instructions":newsummary["instructions"],"units":35},sort_keys=True),flush=True)
