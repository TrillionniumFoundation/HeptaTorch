import hashlib,io,json,os,re,stat,sys,types
from pathlib import Path
q=json.load(sys.stdin);F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watch={}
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
O=Path(q["root"]);O.mkdir(parents=True,mode=0o700,exist_ok=False);os.umask(0o077)
def put(n,b):
 p=O/n;p.parent.mkdir(parents=True,mode=0o700,exist_ok=True)
 with p.open("xb")as f:need(f.write(b)==len(b),"whole write");f.flush();os.fsync(f.fileno())
 rb,v=read(p);need(rb==b,"whole readback");watch[str(p)]=v;return {"path":str(p),**v}
put("controller.py",q["controller"].encode());put("request.json",enc(q))
B=Path(q["parent"]);need(members(B)==sorted(q["files"])and len(q["files"])==60,"complete parent60")
before={n:bind(B/n,p)for n,p in q["files"].items()};rel="tools/current_runtime/source/"
bp=B/"tools/current_runtime/build.py";m=types.ModuleType("exact_builder");m.__file__=str(bp);exec(compile(before["tools/current_runtime/build.py"],str(bp),"exec"),m.__dict__)
man=json.loads(before[rel+"manifest.json"]);runtime,units,summary=m.check_sources(man,B/rel,bind);old=m.parse_source(runtime)
need(old["functions"]==3969 and len(units)==42 and len(m.LIMITS)==14,"complete parent population")
dm=types.ModuleType("current_partition_derivation");dm.__file__=str(O/"derive.py");exec(compile(q["derive"],dm.__file__,"exec"),dm.__dict__);updates=dm.derive(B)
raw=updates["incoming_merge_edge"];prefix,suffix=raw.split(b"block silu_route(",1);original_prefix=prefix
identifiers=set(re.findall(rb"\b([A-Za-z_][A-Za-z_0-9]*):(?:mutbuf|readbuf|u64|bool)\b",prefix))
for name in sorted(identifiers,key=len,reverse=True):prefix=re.sub(rb"\b"+name+rb"\b",b"pg_r43_"+name,prefix)
restored=prefix
for name in sorted(identifiers,key=len,reverse=True):restored=re.sub(rb"\bpg_r43_"+name+rb"\b",name,restored)
need(restored==original_prefix,"new incoming gate namespace inverse");updates["incoming_merge_edge"]=prefix+b"block silu_route("+suffix)
need(len(updates)==9,"exact nine modified functions")
added={n:t.encode()for n,t in q["helpers"].items()};need(len(added)==5 and not(set(added)&set(old["definitions"])),"five new helpers")
defs=dict(old["definitions"])
for name,new in updates.items():
 original=defs[name];need(m.signature(m.HEADER.match(original))==m.signature(m.HEADER.match(new)),"same ABI")
 defs[name]=new;put("functions/"+name+".before.hepta",original);put("functions/"+name+".after.hepta",new)
for name,body in added.items():need(list(m.parse_source(b"hia-asm.v1 hepta.hia.program.v8 one\n"+body)["definitions"])==[name],"helper body");defs[name]=body;put("functions/"+name+".hepta",body)
first=runtime.split(b"\n",1)[0]+b"\n";changed=first+b"".join(defs.values());parsed=m.parse_source(changed)
need(list(parsed["definitions"])==list(old["definitions"])+list(added),"all original aggregate positions")
reverse=first+b"".join(old["definitions"][n]if n in updates else body for n,body in defs.items()if n not in added);need(reverse==runtime,"complete runtime inverse")
owners={n:e["name"]for e,raw,p in units if e["name"]not in m.SUPPORT for n in p["definitions"]}
placements={"partition_group_tensor_v1":owners["selection_view_tensor_v1"],"partition_group_child_v1":owners["selection_view_tensor_v1"],"partition_group_refresh_guard_v1":owners["to_view_refresh"],"partition_group_complete_v1":owners["history_original_partial_check_node"],"partition_group_merge_v1":owners["incoming_merge_edge"]}
bodies={n:body for e,raw,p in units for n,body in p["definitions"].items()};bodies.update(defs)
newman=json.loads(enc(man));newman["name"]="f32-partition-groups-on-nograd-r43-v1";newman.pop("expected_native_sha256",None)
newman["runtime"].update(sha256=pin(changed)["sha256"],**{k:parsed[k]for k in("functions","blocks","instructions")})
overrides={rel+"runtime.hepta":changed};unit_proof={};calls_before=calls_after=0
for entry,raw,p in units:
 local=dict(p["definitions"]);local.update({n:body for n,body in updates.items()if n in local})
 here={n:body for n,body in added.items()if placements[n]==entry["name"]};local.update(here)
 if here or any(n in updates for n in p["definitions"]):
  first_name=next(iter(p["definitions"]));header=raw[:raw.index(p["definitions"][first_name])]
  original_export=b"exports("+",".join(p["exports"]).encode()+b")\n"
  replacement_export=b"exports("+",".join(p["exports"]+list(here)).encode()+b")\n"
  need(header.count(original_export)==1,"one export header");header=header.replace(original_export,replacement_export,1)
  targets={x.decode()for body in local.values()for x in m.CALL.findall(body)}-set(local);missing=sorted(targets-set(p["imports"]))
  for name in missing:
   h=m.HEADER.match(bodies[name]);need(h is not None,"known callee")
   header+=b"fn "+h[1]+b"("+h[2]+b") -> ("+h[3]+b") effects("+h[4]+b") external()\n"
  new=header+b"".join(local.values())
  try:np=m.parse_source(new,unit=True)
  except Exception as ex:raise AssertionError(entry["name"]+": "+str(ex))
  need(list(np["definitions"])==list(p["definitions"])+list(here),"all old local positions")
  need(np["exports"]==p["exports"]+list(here),"all old exports retained")
  need(list(np["imports"])==list(p["imports"])+missing,"all old imports retained")
  old_header=raw[:raw.index(p["definitions"][first_name])]
  backward=old_header+b"".join(p["definitions"][n]if n in updates else b for n,b in local.items()if n not in here)
  need(backward==raw,"whole unit inverse");overrides[rel+entry["path"]]=new
  unit_proof[entry["name"]]={"before":pin(raw),"after":pin(new),"added":list(here),"new_imports":missing,"complete_inverse":True,"functions":np["functions"],"blocks":np["blocks"],"instructions":np["instructions"],"signature_count":len(np["signatures"])}
  put("units/"+entry["name"]+".before.hepta",raw);put("units/"+entry["name"]+".after.hepta",new)
 else:new=raw;np=p
 calls_before+=sum(x.decode()in p["imports"]for x in m.CALL.findall(raw))
 calls_after+=sum(x.decode()in np["imports"]for x in m.CALL.findall(new))
 for ne in newman["units"]:
  if ne["name"]==entry["name"]:
   ne["sha256"]=pin(new)["sha256"]
   if new!=raw:ne.pop("expected_object_sha256",None)
need(calls_before==32404 and calls_after<=32768,"unchanged relocation capacity")
newmr=enc(newman);overrides[rel+"manifest.json"]=newmr
for name,raw in before.items():put("candidate/"+name,overrides.get(name,raw))
A=O/"candidate";need(members(A)==sorted(before),"full60 output membership")
nr,nu,ns=m.check_sources(newman,A/rel,bind);need(nr==changed and ns["functions"]==3974 and ns["units_planned"]==42,"complete source checker")
restored=json.loads(newmr);restored["name"]=man["name"];restored["runtime"]=man["runtime"];restored["units"]=man["units"]
if "expected_native_sha256"in man:restored["expected_native_sha256"]=man["expected_native_sha256"]
need(enc(restored)==before[rel+"manifest.json"],"whole manifest inverse")
for name,raw in before.items():put("reverse-source/"+name,raw)
for p,s in watch.items():need(read(p)[1]==s,"all bytes and nine fields stable")
proof={"schema":"heptatorch.f32-partition-source.r43.v1","status":"PASS_SOURCE_ONLY","before":{n:pin(b)for n,b in before.items()},"after":{n:pin(overrides.get(n,b))for n,b in before.items()},"changed_functions":list(updates),"added_functions":list(added),"all3969_owner_positions_retained":True,"complete60_inverse":True,"unit_derivation":unit_proof,"placements":placements,"source_summary":ns,"external_calls_before":calls_before,"external_calls_after":calls_after,"limits":m.LIMITS,"native_executed":False,"default_promoted":False,"full_pytorch_rewrite_complete":False}
put("SOURCE_PROOF.json",enc(proof));put("DERIVE.py",q["derive"].encode());put("INPUTS.json",enc(watch))
print(json.dumps({"status":"PASS_SOURCE_ONLY","root":str(O),"functions":3974,"units":42,"external_calls":calls_after,"changed_units":unit_proof,"runtime":pin(changed),"manifest":pin(newmr)},sort_keys=True),flush=True)
