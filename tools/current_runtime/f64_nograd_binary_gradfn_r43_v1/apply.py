import argparse,hashlib,io,json,os,stat,sys,types
from pathlib import Path
q={};F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watch={}
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p):
 p=Path(p);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"direct path")
 with os.fdopen(os.open(p,os.O_RDONLY|os.O_NOFOLLOW),"rb")as f:
  st=os.fstat(f.fileno());need(stat.S_ISREG(st.st_mode)and st.st_nlink==1,"single regular file");ph={k:str(getattr(st,k))for k in F};b=f.read();need(ph=={k:str(getattr(os.fstat(f.fileno()),k))for k in F},"open stable")
 need(ph=={k:str(getattr(p.lstat(),k))for k in F}and len(b)==st.st_size,"path stable")
 return b,{**pin(b),"physical":ph}
def bind(p,expected=None):
 b,v=read(p)
 if expected is not None:need(v["sha256"]==expected if isinstance(expected,str)else pin(b)=={k:expected[k]for k in("bytes","sha256")},"bound input "+str(p))
 if str(p)in watch:need(watch[str(p)]==v,"bound identity stable")
 watch[str(p)]=v;return b
def members(p):
 out=[]
 for d,ds,fs in os.walk(p,followlinks=False):
  for n in ds:need(not(Path(d)/n).is_symlink(),"direct directory")
  out.extend(str((Path(d)/n).relative_to(p))for n in fs)
 return sorted(out)
ap=argparse.ArgumentParser(description="Apply the exact full60 native and public14 source delta.")
ap.add_argument("--parent",type=Path,required=True);ap.add_argument("--output",type=Path,required=True)
ap.add_argument("--inputs-sha256",required=True);args=ap.parse_args()
S=Path(__file__).absolute().parent;B=args.parent.absolute();O=args.output.absolute()
need(not O.exists()and not any(x.is_symlink()for x in(O,*O.parents)),"fresh direct output")
need(B!=O and B not in O.parents and O not in B.parents,"independent source roots")
index=json.loads(bind(S/"SOURCE_INPUTS.json",args.inputs_sha256));need(index["schema"]=="heptatorch.f64-nograd.public-source-inputs.r43.v1","source input schema")
for name,p in index["files"].items():
 need(not Path(name).is_absolute()and ".."not in Path(name).parts,"source relative member");bind(S/name,p)
expected=json.loads(bind(S/"EXPECTED.json"));patches=json.loads(bind(S/"NATIVE_PATCHES.json"))
for patch in patches:
 patch["before"]=bind(S/patch["before_file"],patch["before_pin"]).decode()
 patch["after"]=bind(S/patch["after_file"],patch["after_pin"]).decode()
q={"root":str(O),"parent":str(B),"files":json.loads(bind(S/"PARENT60.json")),"patches":patches,
 "cold_request":{"limits":expected["limits"]},"controller":bind(S/"apply.py").decode()}
O=Path(q["root"]);O.mkdir(parents=True,mode=0o700,exist_ok=False);os.umask(0o077)
def put(n,b):
 p=O/n;p.parent.mkdir(parents=True,mode=0o700,exist_ok=True)
 with p.open("xb")as f:need(f.write(b)==len(b),"whole write");f.flush();os.fsync(f.fileno())
 rb,v=read(p);need(rb==b,"whole readback");watch[str(p)]=v;return {"path":str(p),**v}
put("controller.py",q["controller"].encode());put("request.json",enc(q))
B=Path(q["parent"]);need(members(B)==sorted(q["files"])and len(q["files"])==60,"complete frozen60")
before={n:bind(B/n,p)for n,p in q["files"].items()}
bp=B/"tools/current_runtime/build.py";m=types.ModuleType("exact_builder");m.__file__=str(bp);exec(compile(bind(bp,q["files"]["tools/current_runtime/build.py"]),str(bp),"exec"),m.__dict__)
rel="tools/current_runtime/source/";man=json.loads(before[rel+"manifest.json"]);runtime,units,summary=m.check_sources(man,B/rel,bind);old=m.parse_source(runtime)
need(old["functions"]==3969 and len(units)==42 and len(m.LIMITS)==14 and m.LIMITS==q["cold_request"]["limits"],"original population and limits")
need(pin(runtime)==q["files"][rel+"runtime.hepta"],"complete pinned paired baseline")
patches=q["patches"];patch_bodies={};changed=runtime
for patch in patches:
 name=patch["function"];a=patch["before"].encode();b=patch["after"].encode();need(pin(a)==patch["before_pin"]and pin(b)==patch["after_pin"]and old["definitions"][name]==a and name not in patch_bodies,"whole function basis")
 need(m.signature(m.HEADER.match(a))==m.signature(m.HEADER.match(b)),"same ABI")
 v=a
 for e in patch["edits"]:
  x,y=e["before"].encode(),e["after"].encode();need(v.count(x)==1,"forward site");v=v.replace(x,y,1)
 need(v==b,"complete forward")
 for e in reversed(patch["edits"]):
  x,y=e["before"].encode(),e["after"].encode();need(v.count(y)==1,"reverse site");v=v.replace(y,x,1)
 need(v==a,"complete inverse");need(changed.count(a)==1,"one aggregate site");changed=changed.replace(a,b,1);patch_bodies[name]=(a,b)
parsed=m.parse_source(changed);need(list(parsed["definitions"])==list(old["definitions"])and {n for n in old["definitions"]if old["definitions"][n]!=parsed["definitions"][n]}==set(patch_bodies),"only exact whole functions changed")
reverse=changed
for name,(a,b)in reversed(list(patch_bodies.items())):need(reverse.count(b)==1,"aggregate inverse site");reverse=reverse.replace(b,a,1)
need(reverse==runtime,"whole aggregate inverse")
owners={n:e["name"]for e,raw,p in units if e["name"]not in m.SUPPORT for n in p["definitions"]};affected={owners[n]for n in patch_bodies}
newman=json.loads(enc(man));newman["name"]="f64-nograd-and-binary-gradfn-on-paired-r43-v2";newman["runtime"].update(sha256=pin(changed)["sha256"],**{k:parsed[k]for k in("functions","blocks","instructions")})
overrides={rel+"runtime.hepta":changed};calls_before=calls_after=0;target_units=[]
for e,raw,p in units:
 v=raw
 if e["name"]in affected:
  for name,(a,b)in patch_bodies.items():
   if owners[name]==e["name"]:need(v.count(a)==1,"one original unit body");v=v.replace(a,b,1)
  np=m.parse_source(v,unit=True);need(list(np["definitions"])==list(p["definitions"])and np["imports"]==p["imports"]and np["exports"]==p["exports"],"all owner positions and import/export ABIs retained")
  reverse_unit=v
  for name,(a,b)in reversed(list(patch_bodies.items())):
   if owners[name]==e["name"]:need(reverse_unit.count(b)==1,"unit inverse site");reverse_unit=reverse_unit.replace(b,a,1)
  need(reverse_unit==raw,"whole unit inverse");overrides[rel+e["path"]]=v;target_units.append(e["path"])
  put("patch/"+e["name"]+".before.hepta",raw);put("patch/"+e["name"]+".after.hepta",v)
 else:np=p
 calls_before+=sum(x.decode()in p["imports"]for x in m.CALL.findall(raw));calls_after+=sum(x.decode()in np["imports"]for x in m.CALL.findall(v))
 for ne in newman["units"]:
  if ne["name"]==e["name"]:ne["sha256"]=pin(v)["sha256"]
need(calls_before==32396 and calls_after<=32768,"actual source relocation capacity")
newmr=enc(newman);overrides[rel+"manifest.json"]=newmr
for n,raw in before.items():put("candidate/"+n,overrides.get(n,raw))
A=O/"candidate";need(members(A)==sorted(before),"complete candidate membership");nr,nu,ns=m.check_sources(newman,A/rel,bind);need(nr==changed and ns["functions"]==3969 and ns["units_planned"]==42,"original whole checker")
after={n:bind(A/n)for n in before}
need([n for n in sorted(before)if before[n]!=after[n]]==sorted([rel+"runtime.hepta",rel+"manifest.json"]+[rel+n for n in target_units]),"exact source changed files")
restored=json.loads(newmr);restored["name"]=man["name"];restored["runtime"]=man["runtime"]
for e,original in zip(restored["units"],man["units"]):need(e["name"]==original["name"],"unit order");e["sha256"]=original["sha256"]
need(enc(restored)==before[rel+"manifest.json"],"complete manifest inverse")
for n,raw in after.items():
 reverse=enc(restored)if n==rel+"manifest.json"else raw
 if n==rel+"runtime.hepta"or n in[rel+x for x in target_units]:
  for name,(a,b)in reversed(list(patch_bodies.items())):
   if b in reverse:need(reverse.count(b)==1,"file inverse site");reverse=reverse.replace(b,a,1)
 need(reverse==before[n],"complete file inverse "+n);put("reverse-source/"+n,reverse)
for name,(a,b)in patch_bodies.items():put("patch/"+name+".before.hepta",a);put("patch/"+name+".after.hepta",b)
put("patch/DERIVATION.json",enc(patches))
put("patch/manifest.before.json",before[rel+"manifest.json"]);put("patch/manifest.after.json",newmr)
put("FUNCTION_CENSUS.json",enc({n:{"before":pin(old["definitions"][n]),"after":pin(body),"owner":owners[n]}for n,body in parsed["definitions"].items()}))
proof={"schema":"heptatorch.f64-nograd.full60-source-inverse.r43.v1","status":"PASS_SOURCE_ONLY","changed_functions":list(patch_bodies),"whole_function_inverse":True,"whole_runtime_inverse":True,"complete60_inverse":True,"changed_files":[n for n in sorted(before)if before[n]!=after[n]],"all_owner_positions_unchanged":True,"all13_ACK_modules_unchanged":True,"all14_limits_unchanged":True,"before":{n:pin(raw)for n,raw in before.items()},"after":{n:pin(raw)for n,raw in after.items()},"source_summary":ns,"external_calls_before":calls_before,"external_calls_after":calls_after,"scopes":{p["function"]:p["scope"]for p in patches},"native_executed":False,"full_pytorch_rewrite_complete":False}
put("SOURCE_PROOF.json",enc(proof))
need(proof["after"]==expected["source60"]and calls_after==expected["external_calls"],"exact qualified source60 and relocation count")
for name,p in expected["client14"].items():put("client/heptatorch/"+name,bind(S/("client/heptatorch/"+name),p))
need(len(expected["client14"])==14 and members(O/"client/heptatorch")==sorted(expected["client14"]),"complete public14")
for root in(B,A,O/"reverse-source"):need(members(root)==sorted(before),"all source memberships")
for p,s in watch.items():need(read(p)[1]==s,"all inputs bytes and nine fields stable")
put("INPUTS.json",enc(watch))
print(json.dumps({"status":"PASS_COMPLETE60_SOURCE_INVERSE_AND_PUBLIC14","candidate":str(A),
 "client":str(O/"client"),"functions":3969,"units":42,"external_calls":calls_after,
 "native_executed":False,"full_pytorch_rewrite_complete":False}),flush=True)
