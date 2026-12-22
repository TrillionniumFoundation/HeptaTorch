"""Construct the query-4 native version candidate with full source and client inverses."""
import hashlib,json,os,re,stat,sys,traceback,types
from pathlib import Path
d=json.load(sys.stdin)
O=Path(d["root"])
os.umask(0o077)
P=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
inputs={};outputs={}
def need(x,m):
 if not x:raise AssertionError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def js(x):return (json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
def no_links(p):
 need(p.is_absolute() and not any(x.is_symlink() for x in (p,*p.parents)),"absolute unlinked path")
def state(st):return {k:str(getattr(st,k)) for k in P}
def read(p,pin=None):
 p=Path(p);no_links(p)
 fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
 with os.fdopen(fd,"rb") as f:
  st=os.fstat(f.fileno());a=state(st)
  need(stat.S_ISREG(st.st_mode) and st.st_nlink==1,"regular single link input")
  b=f.read();need(state(os.fstat(f.fileno()))==a,"descriptor changed")
 need(state(p.lstat())==a,"path changed")
 s={"bytes":len(b),"sha256":sha(b),"physical":a}
 if pin is not None:
  if isinstance(pin,str):need(s["sha256"]==pin,"input SHA differs "+str(p))
  else:
   for k in ("bytes","sha256"):
    if k in pin:need(s[k]==pin[k],"input "+k+" differs "+str(p))
 return b,s
def bind(p,pin=None):
 p=Path(p);b,s=read(p,pin)
 need(str(p) not in inputs or inputs[str(p)]==s,"input identity changed")
 inputs[str(p)]=s;return b
def put(p,b,mode=0o600):
 p=Path(p);no_links(p);p.parent.mkdir(parents=True,mode=0o700,exist_ok=True);no_links(p.parent)
 fd=os.open(p,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,mode)
 with os.fdopen(fd,"wb") as f:
  need(f.write(b)==len(b),"short write");f.flush();os.fsync(f.fileno())
 rb,s=read(p);need(rb==b,"whole output readback")
 outputs[str(p)]=s;return s
def module(path,raw,name):
 m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m;exec(compile(raw,str(path),"exec"),m.__dict__);return m
no_links(O);O.mkdir(mode=0o700,exist_ok=False)
try:
 put(O/"controller.py",d["source"].encode());put(O/"input.json",js(d))
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"isolated unoptimized execution")
 builder=d["builder"];br=builder["text"].encode();need(len(br)==builder["bytes"] and sha(br)==builder["sha256"],"builder pin")
 bp=O/"candidate/tools/current_runtime/build.py";put(bp,br);B=module(bp,br,"fixed_version_builder")
 need(B.LIMITS==d["limits"],"all fixed compiler limits")
 ip=d["inspector"];ir=bind(ip["path"],ip);put(O/"candidate/tools/stack_budget/inspect_stack.py",ir)
 base=O/"baseline/source";target=O/"candidate/tools/current_runtime/source"
 mr=bind(d["manifest"]["path"],d["manifest"]);m=json.loads(mr,object_pairs_hook=B.unique_object)
 rr=bind(d["runtime"]["path"],d["runtime"]);need(m["runtime"]["sha256"]==sha(rr),"manifest runtime")
 put(base/"manifest.json",mr);put(base/m["runtime"]["path"],rr)
 unit_original={}
 for e in m["units"]:
  raw=bind(Path(d["cold_directory"])/(e["name"]+".hepta"),e["sha256"])
  put(base/e["path"],raw);unit_original[e["name"]]=raw
 def base_bind(p,pin=None):return read(p,pin)[0]
 _,base_units,base_summary=B.check_sources(m,base,base_bind)
 old=B.parse_source(rr);nr=rr;changes=d["changes"];need(len(changes)==5 and len({x["name"] for x in changes})==5,"exact five whole functions")
 functions=[]
 for c in changes:
  name=c["name"];before=c["before"].encode();after=c["after"].encode()
  need(len(before)==c["before_bytes"] and sha(before)==c["before_sha256"] and len(after)==c["after_bytes"] and sha(after)==c["after_sha256"],"whole function pins")
  need(old["definitions"].get(name)==before and nr.count(before)==1,"exact original whole function")
  checked=B.parse_source(b"hia-asm.v1 hepta.hia.program.v8 version_function_check\n"+after)
  need(set(checked["definitions"])=={name} and checked["signatures"][name]==old["signatures"][name],"same whole function signature/effects")
  test=before
  for ed in c["edits"]:
   a=ed["old"].encode();b=ed["new"].encode();need(test.count(a)==1,"unique forward literal");test=test.replace(a,b)
  need(test==after,"whole function forward literals")
  for ed in reversed(c["edits"]):
   a=ed["old"].encode();b=ed["new"].encode();need(test.count(b)==1,"unique inverse literal");test=test.replace(b,a)
  need(test==before,"whole function inverse")
  nr=nr.replace(before,after)
  put(O/("functions/before/"+name+".hepta"),before);put(O/("functions/after/"+name+".hepta"),after)
  functions.append({k:c[k] for k in ("name","before_bytes","before_sha256","after_bytes","after_sha256","edits")})
 new=B.parse_source(nr);need(set(new["definitions"])==set(old["definitions"]),"same function population")
 changed={x["name"] for x in changes}
 need(all(new["definitions"][n]==raw for n,raw in old["definitions"].items() if n not in changed),"every unselected whole function unchanged")
 inv=nr
 for c in reversed(changes):
  a=c["before"].encode();b=c["after"].encode();need(inv.count(b)==1,"aggregate inverse unique");inv=inv.replace(b,a)
 need(inv==rr,"aggregate inverse full bytes")
 put(target/m["runtime"]["path"],nr)
 nm=json.loads(mr);nm["name"]+="-native-version-query4-r40-v5"
 nm["runtime"].update(sha256=sha(nr),**{k:new[k] for k in ("functions","blocks","instructions")})
 nm.pop("expected_native_sha256",None);ownership={};unit_changes=[];external=0
 old_external=0
 for e,raw,unit in base_units:
  old_external+=sum(1 for callee in B.CALL.findall(raw) if callee.decode() not in unit["definitions"])
  for n in unit["definitions"]:ownership[n]=e["name"]
 for e in nm["units"]:
  oldraw=unit_original[e["name"]];ur=oldraw;oldunit=B.parse_source(oldraw,unit=True);added_imports=[]
  for c in changes:
   if c["name"] in oldunit["definitions"]:
    a=c["before"].encode();b=c["after"].encode();need(ur.count(a)==1,"unit whole body unique");ur=ur.replace(a,b)
  calls={x.decode() for x in B.CALL.findall(ur)}
  missing=calls-oldunit["signatures"].keys()
  for n in sorted(missing):
   need(n in new["definitions"],"new native callee exists")
   first=new["definitions"][n].split(b"\n",1)[0]+b"\n"
   decl=re.sub(rb"entry\([A-Za-z_][A-Za-z_0-9]*\)\n$",b"external()\n",first)
   need(decl!=first and decl.count(b"external()")==1,"exact external signature")
   end=ur.find(b")\n",ur.find(b"exports("))+2;need(end>2,"unit exports")
   ur=ur[:end]+decl+ur[end:];added_imports.append(decl.decode())
  parsed=B.parse_source(ur,unit=True)
  external+=sum(1 for callee in B.CALL.findall(ur) if callee.decode() not in parsed["definitions"])
  rewind=ur
  for decl in reversed(added_imports):
   need(rewind.count(decl.encode())==1,"new declaration inverse");rewind=rewind.replace(decl.encode(),b"")
  for c in reversed(changes):
   if c["name"] in oldunit["definitions"]:
    need(rewind.count(c["after"].encode())==1,"unit inverse unique");rewind=rewind.replace(c["after"].encode(),c["before"].encode())
  need(rewind==oldraw,"full unit inverse")
  put(target/e["path"],ur);e["sha256"]=sha(ur)
  if ur!=oldraw:
   e.pop("expected_object_sha256",None)
   unit_changes.append({"name":e["name"],"before":{"bytes":len(oldraw),"sha256":sha(oldraw)},"after":{"bytes":len(ur),"sha256":sha(ur)},"added_import_declarations":added_imports})
 need(old_external==32767 and external<=32768,"fixed external-call ceiling")
 put(target/"manifest.json",js(nm))
 _,target_units,target_summary=B.check_sources(nm,target,base_bind)
 client=d["client"];need(len(client)==13,"all thirteen fixed modules")
 ccs=d["client_changes"];need({c["path"] for c in ccs}=={"_tensor.py","_native.py"} and len(ccs)==2,"exact two client modules");client_after={}
 for name,pin in client.items():
  raw=pin["text"].encode();need(len(raw)==pin["bytes"] and sha(raw)==pin["sha256"],"client source pin")
  put(O/("baseline/client/heptatorch/"+name),raw)
  if name in {c["path"] for c in ccs}:
   cc=next(c for c in ccs if c["path"]==name)
   need(raw==cc["before"].encode(),"whole client baseline")
   patched=raw
   for ed in cc["edits"]:
    a=ed["old"].encode();b=ed["new"].encode();need(patched.count(a)==1,"client literal unique");patched=patched.replace(a,b)
   need(patched==cc["after"].encode() and len(patched)==cc["after_bytes"] and sha(patched)==cc["after_sha256"],"whole client forward")
   reverse=patched
   for ed in reversed(cc["edits"]):reverse=reverse.replace(ed["new"].encode(),ed["old"].encode())
   need(reverse==raw,"whole client inverse");raw=patched
  compile(raw,"heptatorch/"+name,"exec")
  st=put(O/("candidate/client/heptatorch/"+name),raw);client_after[name]={k:st[k] for k in ("bytes","sha256")}
 put(O/"CLIENT_INPUTS.json",js(client_after));put(O/"changes.json",js({"functions":functions,"client":[{k:c[k] for k in c if k not in ("before","after")} for c in ccs],"units":unit_changes}))
 for p,s in list(inputs.items()):need(read(p)[1]==s,"input complete identity unchanged")
 for p,s in list(outputs.items()):need(read(p)[1]==s,"output complete identity unchanged")
 report={"schema":"heptatorch.native-version-source.r40.v1","status":"PASS_COMPLETE_SOURCE_BODY_DAG_LIMITS_AND_INVERSE",
 "target":target_summary,"base":base_summary,"source_external_calls":external,"base_external_calls":old_external,
 "limits":B.LIMITS,"changed_functions":functions,"changed_units":unit_changes,"ownership":{n:ownership[n] for n in changed},
 "unselected_whole_functions_unchanged":len(old["definitions"])-len(changes),"client_modules":client_after,
 "inputs":inputs,"outputs":outputs.copy(),"inverse_complete_runtime_and_units":True,"inverse_complete_client":True,
 "native_executed":False,"Torch_executed":False,"runtime_qualified":False,"full_pytorch_rewrite_complete":False}
 st=put(O/"source-report.json",js(report))
 for directory,dirs,files in os.walk(O,topdown=False):
  fd=os.open(directory,os.O_RDONLY|os.O_DIRECTORY);os.fsync(fd);os.close(fd)
 print(json.dumps({"status":report["status"],"report":{"path":str(O/"source-report.json"),**{k:st[k] for k in ("bytes","sha256")}},"target":target_summary,"external_calls":external,"changed_units":unit_changes,"ownership":report["ownership"]},sort_keys=True),flush=True)
except BaseException:
 put(O/"failure.json",js({"status":"FAIL_SOURCE_ONLY","traceback":traceback.format_exc(),"inputs":inputs,"outputs":outputs.copy(),"native_executed":False}));raise
