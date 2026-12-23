import hashlib,json,os,stat,sys,types
from pathlib import Path
q=json.load(sys.stdin);STAT_KEYS=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watch={}
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p):
 p=Path(p);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"direct path")
 with os.fdopen(os.open(p,os.O_RDONLY|os.O_NOFOLLOW),"rb")as f:
  st=os.fstat(f.fileno());need(stat.S_ISREG(st.st_mode)and st.st_nlink==1,"single regular file");ph={k:str(getattr(st,k))for k in STAT_KEYS};b=f.read();need(ph=={k:str(getattr(os.fstat(f.fileno()),k))for k in STAT_KEYS},"open stable")
 need(ph=={k:str(getattr(p.lstat(),k))for k in STAT_KEYS}and len(b)==st.st_size,"path stable");return b,{**pin(b),"physical":ph}
def bind(p,expected=None):
 b,v=read(p)
 if isinstance(expected,str):need(pin(b)["sha256"]==expected,"bound digest "+str(p))
 elif expected is not None:need(pin(b)=={k:expected[k]for k in("bytes","sha256")},"bound input "+str(p))
 if str(p)in watch:need(watch[str(p)]==v,"same physical input")
 watch[str(p)]=v;return b
def members(p):
 out=[]
 for d,ds,fs in os.walk(p,followlinks=False):
  for name in ds:need(not(Path(d)/name).is_symlink(),"direct directory")
  out.extend(str((Path(d)/name).relative_to(p))for name in fs)
 return sorted(out)

import copy,re
O=Path(q["output"]);B=Path(q["base"]);need(not O.exists(),"fresh source")
P=json.loads(bind(q["parent"]["path"],q["parent"]));C=json.loads(bind(q["client_proof"]["path"],q["client_proof"]))
before={n:bind(B/n,p)for n,p in P["after"].items()};need(len(before)==60 and members(B)==sorted(before),"complete parent60")
rel="tools/current_runtime/source/";bp=B/"tools/current_runtime/build.py";m=types.ModuleType("builder");m.__file__=str(bp);exec(compile(before["tools/current_runtime/build.py"],str(bp),"exec"),m.__dict__)
man=json.loads(before[rel+"manifest.json"]);runtime,units,summary=m.check_sources(man,B/rel,bind);parsed=m.parse_source(runtime);defs=parsed["definitions"]
changes={n:{"before":v["before"].encode(),"after":v["after"].encode()}for n,v in q["changes"].items()}
need(set(changes)=={"complex_component_command_v1","complex_command_refusal_v1"},"exact two changed functions")
helper="complex_sum_all_r46_v1";extra=q["helper"].encode();need(helper not in defs,"new helper")
nr=runtime
for n,c in changes.items():
 need(defs[n]==c["before"] and runtime.count(c["before"])==1,"whole exact before")
 check=m.parse_source(b"hia-asm.v1 hepta.hia.program.v8 changed_check\n"+c["after"])
 need(set(check["definitions"])=={n}and m.signature(m.HEADER.match(c["before"]))==m.signature(m.HEADER.match(c["after"])),"complete unchanged ABI")
 nr=nr.replace(c["before"],c["after"],1)
nr+=extra;np=m.parse_source(nr);need(np["functions"]==4069 and list(np["definitions"])==list(defs)+[helper],"whole4069 order")
undo=nr[:-len(extra)]
for c in changes.values():undo=undo.replace(c["after"],c["before"],1)
need(undo==runtime,"whole runtime inverse")
for n,b in defs.items():need(np["definitions"][n]==changes.get(n,{}).get("after",b),"all complete runtime bodies")
def external(body):return body.split(b"\n",1)[0].split(b" entry(",1)[0]+b" external()\n"
nm=copy.deepcopy(man);nm["name"]="cumulative4069-complex-sum-r46-v2";nm["runtime"].update(sha256=pin(nr)["sha256"],**{k:np[k]for k in("functions","blocks","instructions")})
over={rel+"runtime.hepta":nr};owner_map={};unused="f64ad_geometry";decl=external(extra)
for e,raw,p in units:
 local=[n for n in changes if n in p["definitions"]];u=raw
 for n in local:
  need(p["definitions"][n]==changes[n]["before"],"whole existing module body");owner_map[n]=e["name"];u=u.replace(changes[n]["before"],changes[n]["after"],1)
 wrapper="complex_component_command_v1"in local;removed=None
 if wrapper:
  used=set(x.decode()for x in m.CALL.findall(raw));need(unused in p["imports"]and unused not in used,"unused import verified")
  removed=re.search(rb"^fn f64ad_geometry\([^\n]* external\(\)\n",raw,re.M).group()
  u=u.replace(removed,b"",1);where=u.index(b"fn ");u=u[:where]+decl+u[where:]
 up=m.parse_source(u,unit=True);need(len(up["definitions"])+len(up["imports"])<=256,"same module budget")
 need(list(up["definitions"])==list(p["definitions"])and up["exports"]==p["exports"],"same definitions and exports")
 need(set(up["imports"])==(set(p["imports"])-{unused}|{helper}if wrapper else set(p["imports"])),"exact imports")
 back=u.replace(decl,b"",1)if wrapper else u
 for n in local:back=back.replace(changes[n]["after"],changes[n]["before"],1)
 if wrapper:
  where=raw.index(removed);back=back[:where]+removed+back[where:]
 need(back==raw,"complete physical unit inverse")
 if u!=raw:
  over[rel+e["path"]]=u
  for ne in nm["units"]:
   if ne["name"]==e["name"]:ne["sha256"]=pin(u)["sha256"]
need(set(owner_map)==set(changes),"unique owners for both changes")
calls=set(x.decode()for x in m.CALL.findall(extra));imports=sorted(calls-{helper});need(set(imports)<=set(defs),"resolved helper imports")
unit_name="complex_sum_r46_v1";unit=("hia-asm.v1 hepta.hia.program.v8 "+unit_name+"\nexports("+helper+")\n").encode()+b"".join(external(defs[n])for n in imports)+extra
up=m.parse_source(unit,unit=True);need(set(up["definitions"])=={helper}and len(up["definitions"])+len(up["imports"])<=256,"whole helper module")
nm["units"].insert(len(nm["units"])-1,{"name":unit_name,"path":"units/"+unit_name+".hepta","sha256":pin(unit)["sha256"]})
over[rel+"manifest.json"]=enc(nm);newpath=rel+"units/"+unit_name+".hepta"
O.mkdir(parents=True)
def put(n,b):
 p=O/n;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(read(p)[0]==b,"full physical write readback");return{"path":str(p),**pin(b)}
for n,b in before.items():put("candidate/"+n,over.get(n,b));put("reverse-source/"+n,b)
put("candidate/"+newpath,unit)
Cdir=Path(C["candidate_client"]);clients={n:bind(Cdir/n,p)for n,p in C["client_after"].items()};need(len(clients)==14 and members(Cdir)==sorted(clients),"complete client14")
for n,b in clients.items():put("client14/"+n,b)
need(members(O/"candidate")==sorted(set(before)|{newpath})and members(O/"reverse-source")==sorted(before),"whole61-to60 memberships")
ar,au,asm=m.check_sources(nm,O/"candidate"/rel,bind);need(ar==nr and asm["functions"]==4069 and len(au)==43,"unchanged original source gate")
ca=sum(x.decode()in p["imports"]for e,raw,p in au for x in m.CALL.findall(raw));need(ca<=32768 and m.LIMITS==P["limits"],"unchanged14 limits")
old_units={e["name"]:p for e,raw,p in units}
for e,raw,p in au:
 if e["name"]==unit_name:need(p["definitions"]=={helper:extra},"complete helper module")
 else:
  prior=old_units[e["name"]];need(list(p["definitions"])==list(prior["definitions"]),"same owner order")
  for n,b in p["definitions"].items():
   expected=changes[n]["after"]if n in changes and owner_map[n]==e["name"]else prior["definitions"][n]
   need(b==expected,"all complete module bodies")
 for n,b in p["definitions"].items():
  if n in p["exports"]and n in np["definitions"]:need(b==np["definitions"][n],"exported whole runtime/module bodies")
patch={n:{"before":put("patch/"+n+".before.hepta",c["before"]),"after":put("patch/"+n+".after.hepta",c["after"])}for n,c in changes.items()}
patch[helper]={"new":put("patch/"+helper+".hepta",extra)}
put("CONTROLLER.py",q["controller"].encode());put("REQUEST.json",enc(q));after={n:pin(bind(O/"candidate"/n))for n in members(O/"candidate")}
proof={"schema":"heptatorch.complex-global-sum.r46.v2","status":"PASS_SOURCE_ONLY","candidate":str(O/"candidate"),"client14":str(O/"client14"),"parent":q["parent"],"client_parent":q["client_proof"],"before":P["after"],"after":after,"client_after":C["client_after"],"runtime":{"path":str(O/"candidate"/rel/"runtime.hepta"),**pin(nr)},"manifest":{"path":str(O/"candidate"/rel/"manifest.json"),**pin(over[rel+"manifest.json"])},"functions":4069,"unit_count":43,"external_calls_before":P["external_calls_after"],"external_calls_after":ca,"limits":m.LIMITS,"changes":patch,"modified_existing_functions":sorted(changes),"existing_function_owners":owner_map,"new_helper_owner":unit_name,"removed_unused_import":unused,"whole61_to60_inverse":True,"all_other_function_bodies_ABIs_owners_unchanged":True,"client14_unchanged":True,"retained_prior_failure":q["retained_prior_failure"],"native_executed":False,"full_pytorch_rewrite_complete":False}
for path,v in list(watch.items()):need(read(path)[1]==v,"all bound physical inputs stable")
ref=put("SOURCE_PROOF.json",enc(proof));put("ALL_INPUTS.json",enc(watch))
print(json.dumps({"status":proof["status"],"proof":ref,"functions":4069,"units":43,"external_calls":ca,"runtime":proof["runtime"],"patch":patch,"owners":owner_map},sort_keys=True))
