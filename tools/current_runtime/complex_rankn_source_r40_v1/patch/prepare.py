import hashlib,json,os,stat,sys,types
from pathlib import Path,PurePosixPath
raw_request=sys.stdin.buffer.read();d=json.loads(raw_request)
P=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
def require(v,m):
 if not v:raise ValueError(m)
def no_links(p):
 require(p.is_absolute() and not any(q.is_symlink() for q in (p,*p.parents)),"absolute non-symlink path required")
def read(p):
 no_links(p)
 with os.fdopen(os.open(p,os.O_RDONLY|os.O_NOFOLLOW),"rb") as f:
  st=os.fstat(f.fileno());a={k:str(getattr(st,k)) for k in P}
  require(stat.S_ISREG(st.st_mode) and st.st_nlink==1,"single-link regular file required")
  raw=f.read();require(a=={k:str(getattr(os.fstat(f.fileno()),k)) for k in P},"open identity changed")
 require(a=={k:str(getattr(p.lstat(),k)) for k in P},"path identity changed")
 return raw,{"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest(),"physical":a}
def write(p,raw):
 no_links(p);p.parent.mkdir(parents=True,mode=0o700,exist_ok=True);no_links(p.parent)
 with os.fdopen(os.open(p,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600),"wb") as f:
  require(f.write(raw)==len(raw),"short write");f.flush();os.fsync(f.fileno())
 actual,state=read(p);require(actual==raw,"full byte readback differs");return state
def enc(x):return (json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
def pin(s):return {k:s[k] for k in ("bytes","sha256")}
watched={}
def bind(p,expected):
 raw,s=read(p);require(s["sha256"]==expected,"sha256 mismatch: "+str(p));watched[str(p)]=s;return raw
def save(p,raw):
 s=write(p,raw);watched[str(p)]=s;return s
def child(base,name):
 n=PurePosixPath(name);require(not n.is_absolute() and ".." not in n.parts and str(n)==name,"invalid relative source path")
 return base.joinpath(*n.parts)
root=Path(d["root"]);parent=Path(d["parent"]);candidate=root/"candidate";source=parent/"candidate/tools/current_runtime/source";out=candidate/"tools/current_runtime/source";patch=root/"source-patch-v1"
require(not candidate.exists() and not patch.exists(),"new source candidate required")
mp=source/"manifest.json";manifest_raw=bind(mp,d["manifest_sha256"]);manifest=json.loads(manifest_raw)
builderp=parent/"candidate/tools/current_runtime/build.py";builderraw=bind(builderp,d["builder_sha256"])
m=types.ModuleType("complex_rankn_fixed_builder");m.__file__=str(builderp);exec(compile(builderraw,str(builderp),"exec"),m.__dict__)
parent_runtime,parent_units,parent_summary=m.check_sources(manifest,source,bind)
parent_parsed=m.parse_source(parent_runtime)
require(parent_parsed["functions"]==3941 and len(parent_units)==41,"unexpected parent census")
require(set(manifest)=={"schema","name","runtime","units"} and all(set(e)=={"name","path","sha256"} for e in manifest["units"]),"unexpected parent image/object assertion")
def external_count(units):
 return sum(sum(t.decode() in u["imports"] for t in m.CALL.findall(raw)) for _,raw,u in units)
require(external_count(parent_units)==32766,"parent external call census changed")
stackp=parent/"candidate/tools/stack_budget/inspect_stack.py";stackraw=bind(stackp,d["stack_sha256"])
pr=parent/"report.json";parent_report=bind(pr,d["parent_report_sha256"])
require(json.loads(parent_report)["status"]=="PASS","parent source report did not pass")
patch.mkdir(mode=0o700);save(patch/"prepare.py",d["driver_source"].encode());save(patch/"request.json",raw_request)
new_runtime=parent_runtime;new_definitions={};patch_items=[]
for row in d["changes"]:
 name=row["name"];old=parent_parsed["definitions"][name];require(hashlib.sha256(old).hexdigest()==row["expected_sha256"],"old function changed "+name)
 new=old
 for r in row["replacements"]:
  before=r["old"].encode();after=r["new"].encode();require(before!=after and new.count(before)==1,"literal replacement not unique")
  new=new.replace(before,after,1)
 require(new!=old and new.splitlines()[0]==old.splitlines()[0],"interface changed")
 require(m.CALL.findall(new)==m.CALL.findall(old),"call sequence changed "+name)
 inverse=new
 for r in reversed(row["replacements"]):
  before=r["old"].encode();after=r["new"].encode();require(inverse.count(after)==1,"inverse replacement not unique");inverse=inverse.replace(after,before,1)
 require(inverse==old and new_runtime.count(old)==1,"whole-function inverse differs")
 new_runtime=new_runtime.replace(old,new,1);new_definitions[name]=new
 oldst=save(patch/"old"/(name+".hepta"),old);newst=save(patch/"new"/(name+".hepta"),new)
 patch_items.append({"name":name,"old":pin(oldst),"new":pin(newst),"same_interface":True,"same_ordered_callees":True,"literal_replacements":row["replacements"],"full_inverse_matches_parent":True})
new_parsed=m.parse_source(new_runtime)
require(new_parsed["signatures"]==parent_parsed["signatures"] and new_parsed["calls"]==parent_parsed["calls"],"runtime interface/callee set changed")
require({n for n,v in new_parsed["definitions"].items() if v!=parent_parsed["definitions"][n]}==set(new_definitions),"unrequested function change")
new_manifest=json.loads(manifest_raw);new_manifest["name"]="complex-rankn-literal-native-r40-v1"
new_manifest["runtime"].update(sha256=hashlib.sha256(new_runtime).hexdigest(),**{k:new_parsed[k] for k in ("functions","blocks","instructions")})
save(child(out,manifest["runtime"]["path"]),new_runtime)
owners={n:[] for n in new_definitions}
for entry,raw,parsed in parent_units:
 changed=raw
 for name,new in new_definitions.items():
  if name in parsed["definitions"]:
   old=parent_parsed["definitions"][name];require(changed.count(old)==1,"unit function not unique");changed=changed.replace(old,new,1);owners[name].append(entry["name"])
 check=m.parse_source(changed,unit=True)
 require(check["signatures"]==parsed["signatures"] and check["exports"]==parsed["exports"] and check["imports"]==parsed["imports"],"unit ABI/imports changed")
 for e in new_manifest["units"]:
  if e["name"]==entry["name"]:e["sha256"]=hashlib.sha256(changed).hexdigest()
 save(child(out,entry["path"]),changed)
require(all(len(v)==1 for v in owners.values()),"whole-function owner coverage differs")
save(out/"manifest.json",enc(new_manifest))
save(candidate/"tools/current_runtime/build.py",builderraw);save(candidate/"tools/stack_budget/inspect_stack.py",stackraw)
new_raw,units,summary=m.check_sources(new_manifest,out,bind)
calls=external_count(units);require(calls==32766 and m.LIMITS==d["limits"],"external call/limits changed")
inverse=new_runtime
for name,new in new_definitions.items():
 require(inverse.count(new)==1,"whole inverse not unique");inverse=inverse.replace(new,parent_parsed["definitions"][name],1)
require(inverse==parent_runtime,"aggregate inverse does not match parent")
save(patch/"changes.json",enc({"schema":"heptatorch.complex.rankn.literal.whole-functions.r40.v1","parent_runtime":manifest["runtime"],"candidate_runtime":new_manifest["runtime"],"owners":owners,"functions":patch_items,"external_call_delta":0,"full_aggregate_inverse_matches_parent":True}))
for path,expected in watched.items():require(read(Path(path))[1]==expected,"accepted file identity changed: "+path)
report={"schema":"heptatorch.complex.rankn.literal.source.r40.v1","status":"PASS","source_only":True,"native_executed":False,"runtime_qualified":False,"full_pytorch_rewrite_complete":False,"all17_full_rewrite_gates":"HOLD","accepted_inputs_unchanged":True,"source_summary":summary,"external_calls":{"parent":32766,"union":calls,"delta":0,"headroom":32768-calls},"limits":m.LIMITS,"changed_functions":list(new_definitions),"owners":owners,"same_function_signatures_imports_exports_and_callees":True,"full_inverse_matches_parent":True,"accepted_inputs":[{"path":p,**pin(s),"identity":[s["physical"][k] for k in P]} for p,s in sorted(watched.items())]}
rp=root/"source-report.json";rs=write(rp,enc(report))
print(json.dumps({"status":"PASS_SOURCE_ONLY","report":{"path":str(rp),**pin(rs)},"runtime":{**new_manifest["runtime"],"bytes":len(new_runtime)},"manifest":pin(read(out/"manifest.json")[1]),"source_summary":{k:summary[k] for k in ("functions","blocks","instructions","units_planned")},"external_calls":calls,"headroom":32768-calls,"owners":owners,"accepted_files":len(watched)},sort_keys=True))
