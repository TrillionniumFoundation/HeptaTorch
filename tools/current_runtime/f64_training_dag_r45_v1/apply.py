import hashlib,json,os,stat,sys,types
from pathlib import Path
q={};STAT_KEYS=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watch={}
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

import argparse
ap=argparse.ArgumentParser(description="Apply the ten complete HIA F64 training DAG function changes.")
for key in("parent","client14","output"):ap.add_argument("--"+key,type=Path,required=True)
ap.add_argument("--inputs-sha256",required=True);args=ap.parse_args()
S=Path(__file__).absolute().parent;B=args.parent.absolute();J=args.client14.absolute();O=args.output.absolute()
need(not O.exists()and B not in O.parents and O not in B.parents,"fresh independent source output")
I=json.loads(bind(S/"SOURCE_INPUTS.json",args.inputs_sha256))
need(I["schema"]=="heptatorch.f64-training-dag.source-inputs.r45.v1","fixed source schema")
for name,p in I["files"].items():
 need(not Path(name).is_absolute()and".."not in Path(name).parts,"relative source entry");bind(S/name,p)
BASE=json.loads(bind(S/"BASE.json"));E=json.loads(bind(S/"EXPECTED.json"));DELTA=json.loads(bind(S/"DELTA.json"))
P={"candidate":str(B),"functions":BASE["functions"],"external_calls_after":BASE["external_calls"],"after":BASE["source60"],"limits":BASE["limits"]}
need(len(DELTA["functions"])==10,"ten complete existing functions")
q={"root":str(O),"parent":{"path":str(S/"BASE.json"),**pin(bind(S/"BASE.json"))},"name":DELTA["manifest_name"],
"changes":{n:bind(S/p["after"]).decode()for n,p in DELTA["functions"].items()},
"controller":bind(Path(__file__).absolute()).decode(),"rationale":DELTA["rationale"]}

need(P["functions"]==4065 and P["external_calls_after"]==20560 and members(B)==sorted(P["after"]),"exact original4065 source60")
before={n:bind(B/n,p)for n,p in P["after"].items()};rel="tools/current_runtime/source/"
bp=B/"tools/current_runtime/build.py";m=types.ModuleType("patch_builder");m.__file__=str(bp);exec(compile(before["tools/current_runtime/build.py"],str(bp),"exec"),m.__dict__)
man=json.loads(before[rel+"manifest.json"]);runtime,units,summary=m.check_sources(man,B/rel,bind);old=m.parse_source(runtime)
for name,row in DELTA["functions"].items():need(old["definitions"][name]==bind(S/row["before"]),"complete original function bytes")
changes={n:text.encode()for n,text in q["changes"].items()}
for name,new in changes.items():
 need(name in old["definitions"],"existing function")
 one=m.parse_source(b"hia-asm.v1 hepta.hia.program.v8 r44_patch_check\n"+new)
 need(list(one["definitions"])==[name]and not one["imports"]and m.signature(m.HEADER.match(new))==m.signature(m.HEADER.match(old["definitions"][name])),"same complete ABI")
def rebuild(raw,defs,repl):
 out=[];at=0
 for name,body in defs.items():
  i=raw.find(body,at);need(i>=at,"ordered whole body");out.extend((raw[at:i],repl.get(name,body)));at=i+len(body)
 out.append(raw[at:]);return b"".join(out)
nr=rebuild(runtime,old["definitions"],changes);np=m.parse_source(nr)
need(list(np["definitions"])==list(old["definitions"])and np["functions"]==4065,"complete same function positions")
need(rebuild(nr,np["definitions"],{n:old["definitions"][n]for n in changes})==runtime,"whole runtime inverse")
for n in old["definitions"]:
 if n not in changes:need(np["definitions"][n]==old["definitions"][n],"all other complete bodies unchanged")
overrides={rel+"runtime.hepta":nr};reverses={rel+"runtime.hepta":runtime};units_delta={};all_after={}
for e,raw,p in units:
 selected={n:changes[n]for n in p["definitions"]if n in changes};updated=rebuild(raw,p["definitions"],selected)if selected else raw;parsed=m.parse_source(updated,unit=True)
 need(parsed["imports"]==p["imports"]and parsed["exports"]==p["exports"]and list(parsed["definitions"])==list(p["definitions"]),"same unit ABI, owners and positions")
 need(set(v.decode()for v in m.CALL.findall(updated))<=set(parsed["definitions"])|set(parsed["imports"]),"all calls declared")
 all_after[e["name"]]=updated
 if selected:
  inverse=rebuild(updated,parsed["definitions"],{n:p["definitions"][n]for n in selected});need(inverse==raw,"complete unit inverse")
  path=rel+e["path"];overrides[path]=updated;reverses[path]=inverse;units_delta[e["name"]]={"before":pin(raw),"after":pin(updated),"functions":list(selected)}
newman=json.loads(enc(man));newman["name"]=q["name"];newman["runtime"].update(sha256=pin(nr)["sha256"],**{k:np[k]for k in("functions","blocks","instructions")})
for e in newman["units"]:e["sha256"]=pin(all_after[e["name"]])["sha256"]
overrides[rel+"manifest.json"]=enc(newman)
inverse_man=json.loads(overrides[rel+"manifest.json"]);inverse_man["name"]=man["name"];inverse_man["runtime"]=man["runtime"]
for entry,prior in zip(inverse_man["units"],man["units"]):need(entry["name"]==prior["name"],"same unit order");entry["sha256"]=prior["sha256"]
reverses[rel+"manifest.json"]=enc(inverse_man);need(reverses[rel+"manifest.json"]==before[rel+"manifest.json"],"complete manifest inverse")
O.mkdir(parents=True)
def put(name,b):
 p=O/name;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(read(p)[0]==b,"full durable write");return{"path":str(p),**pin(b)}
put("CONTROLLER.py",q["controller"].encode());put("REQUEST.json",enc(q))
for name,raw in before.items():
 put("candidate/"+name,overrides.get(name,raw))
 new=bind(O/"candidate"/name);reverse=reverses.get(name,new);need(reverse==raw,"complete60 actual inverse");put("reverse-source/"+name,reverse)
A=O/"candidate";ar,au,ast=m.check_sources(newman,A/rel,bind);need(ar==nr and ast["functions"]==4065 and len(au)==42 and ast["global_exports"]==summary["global_exports"],"original source checker and exports")
calls_before=sum(v.decode()in p["imports"]for e,raw,p in units for v in m.CALL.findall(raw));calls_after=sum(v.decode()in p["imports"]for e,raw,p in au for v in m.CALL.findall(raw))
need(calls_before==20560 and calls_after<=32768 and m.LIMITS==P["limits"],"source call budget and all14 limits")
after={n:pin(bind(A/n))for n in before};patches={}
for name in changes:patches[name]={"before":put("patch/"+name+".before.hepta",old["definitions"][name]),"after":put("patch/"+name+".after.hepta",changes[name])}
need(members(A)==members(O/"reverse-source")==sorted(before),"complete source memberships")

need(after==E["source60"]and calls_after==E["external_calls"]==20555 and m.LIMITS==E["limits"],"exact qualified source60 and all14 limits")
need(members(J)==sorted(BASE["client14"])and len(BASE["client14"])==14,"complete client14 population")
for name,p in BASE["client14"].items():
 raw=bind(J/name,p);need(pin(raw)==E["client14"][name],"unchanged client14")
 put("client14/"+name,raw);put("reverse-client14/"+name,raw)
need(members(O/"client14")==members(O/"reverse-client14")==sorted(BASE["client14"]),"full physical client14 inverse")
for p,v in watch.items():need(read(p)[1]==v,"all source bytes and nine fields stable")
proof={"schema":"heptatorch.f64.training-dag.r45.v1","status":"PASS_SOURCE_ONLY","candidate":str(A),"before":P["after"],"after":after,"source60":after,"runtime":{"path":str(A/rel/"runtime.hepta"),**pin(nr)},"manifest":{"path":str(A/rel/"manifest.json"),**pin(overrides[rel+"manifest.json"])},"functions":4065,"unit_count":42,"limits":m.LIMITS,"changed_functions":patches,"unit_derivations":units_delta,"complete60_inverse":True,"whole_runtime_inverse":True,"all_other_function_bodies_unchanged":True,"all_ABIs_imports_exports_owners_positions_unchanged":True,"external_calls_before":calls_before,"external_calls_after":calls_after,"parent":q["parent"],"native_executed":False,"full_pytorch_rewrite_complete":False,"rationale":q["rationale"]}
proof.update(client14=str(O/"client14"),client14_unchanged=True,whole14_inverse=True,client14_modules=E["client14"])
ref=put("SOURCE_PROOF.json",enc(proof));put("ALL_INPUTS.json",enc(watch))
print(json.dumps({"status":proof["status"],"source":ref,"changed_functions":list(changes),"calls":calls_after,"patches":patches},sort_keys=True),flush=True)
