import argparse,hashlib,io,json,os,stat,struct,subprocess,sys,types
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

ap=argparse.ArgumentParser(description="Apply the complete native stateful SGD delta to the published complex-query cumulative source.")
for key in("parent","client14","output"):ap.add_argument("--"+key,type=Path,required=True)
ap.add_argument("--inputs-sha256",required=True);args=ap.parse_args()
S=Path(__file__).absolute().parent;B=args.parent.absolute();J=args.client14.absolute();O=args.output.absolute()
need(not O.exists()and B not in O.parents and O not in B.parents,"fresh independent source output")
I=json.loads(bind(S/"SOURCE_INPUTS.json",args.inputs_sha256))
need(I["schema"]=="heptatorch.cumulative-stateful-sgd.source-inputs.r44.v1","source input schema")
for name,p in I["files"].items():
 need(not Path(name).is_absolute()and".."not in Path(name).parts,"relative package input");bind(S/name,p)
BASE=json.loads(bind(S/"BASE.json"));E=json.loads(bind(S/"EXPECTED.json"));DELTA=json.loads(bind(S/"DELTA.json"))
SG=json.loads(bind(S/"SOURCE_ORIGIN.json"))
need(SG["status"]=="PASS_SOURCE_ONLY"and SG["functions"]==4065 and SG["external_calls_after"]==20560 and len(SG["new_helpers"])==17,"qualified cumulative source origin")
R={"candidate":str(B),"client14":str(J),"functions":BASE["functions"],"source_external_calls":BASE["external_calls"],"source60":BASE["source60"],"limits":BASE["limits"],"client14_proof":BASE["parent_client14_proof"]}
def ref(rel):
 need(rel in I["files"],"bound source file");return{"path":str(S/rel),**I["files"][rel]}
q={"root":str(O),"controller":bind(Path(__file__).absolute()).decode(),"parent_report":ref("BASE.json"),"sgd_handoff":ref("SOURCE_ORIGIN.json"),
 "old_function":ref(DELTA["old_function"]),"new_function":ref(DELTA["new_function"]),
 "helpers":[{"name":r["name"],**ref(r["path"])}for r in DELTA["helpers"]],
 "client_files":BASE["client14"],"old_optimizer":ref(DELTA["old_optimizer"]),"new_optimizer":ref(DELTA["new_optimizer"]),"optimizer_derivation":ref(DELTA["optimizer_derivation"])}
need(R["functions"]==4048 and R["source_external_calls"]==20487 and members(B)==sorted(R["source60"]),"exact published 7a32 parent")
before={n:bind(B/n,p)for n,p in R["source60"].items()};need(len(before)==60,"complete source60")
rel="tools/current_runtime/source/";builder_path=B/"tools/current_runtime/build.py"
m=types.ModuleType("cumulative_sgd_builder");m.__file__=str(builder_path);exec(compile(before["tools/current_runtime/build.py"],str(builder_path),"exec"),m.__dict__)
man=json.loads(before[rel+"manifest.json"]);runtime,units,summary=m.check_sources(man,B/rel,bind);old=m.parse_source(runtime)
need(old["functions"]==4048 and len(units)==42 and m.LIMITS==R["limits"] and len(m.LIMITS)==14,"all original limits")
name="sgd_scalar64_command_v1";old_fn=bind(q["old_function"]["path"],q["old_function"]);new_fn=bind(q["new_function"]["path"],q["new_function"])
need(old["definitions"][name]==old_fn and m.signature(m.HEADER.match(old_fn))==m.signature(m.HEADER.match(new_fn)),"same exact old wrapper and ABI")
helpers={}
for row in q["helpers"]:
 body=bind(row["path"],row);need(pin(body)==SG["new_helpers"][row["name"]]["body"],"same independently qualified helper");p=m.parse_source(b"hia-asm.v1 hepta.hia.program.v8 r44_sgd_helper_check\n"+body);need(list(p["definitions"])==[row["name"]] and not p["imports"],"whole single helper")
 need(row["name"]not in old["definitions"] and row["name"]not in helpers,"new unique helper");helpers[row["name"]]=body
need(len(helpers)==17,"exact17 new helpers")
def rebuild(raw,definitions,replacements):
 pieces=[];cursor=0
 for fn,body in definitions.items():
  begin=raw.find(body,cursor);need(begin>=cursor,"ordered whole function "+fn)
  pieces.extend((raw[cursor:begin],replacements.get(fn,body)));cursor=begin+len(body)
 pieces.append(raw[cursor:]);return b"".join(pieces)
appended=b"".join(helpers.values());new_runtime=rebuild(runtime,old["definitions"],{name:new_fn})+appended;parsed=m.parse_source(new_runtime)
need(list(parsed["definitions"])==list(old["definitions"])+list(helpers) and parsed["functions"]==4065,"exact old positions and17 appended helpers")
reverse_runtime=rebuild(new_runtime[:-len(appended)],{n:parsed["definitions"][n]for n in old["definitions"]},{name:old_fn})
need(reverse_runtime==runtime,"whole monolithic source inverse")
all_defs={n:b for e,raw,p in units for n,b in p["definitions"].items()};all_defs.update(helpers);all_defs[name]=new_fn
old_owners={n:e["name"]for e,raw,p in units if e["name"]not in m.SUPPORT for n in p["definitions"]}
need(old_owners[name]=="scan3920v1_28","explicit single source owner")
source_owner="scan3920v1_28";target_owner="scan3920v1_24"
unit_after={};unit_inverse={};unit_derivations={};calls_before=0;calls_after=0

for e,raw,p in units:
 calls_before+=sum(v.decode()in p["imports"]for v in m.CALL.findall(raw))
 if e["name"]not in(source_owner,target_owner):
  unit_after[e["name"]]=raw;unit_inverse[e["name"]]=raw;calls_after+=sum(v.decode()in p["imports"]for v in m.CALL.findall(raw));continue
 prefix_end=min(raw.index(b)for b in p["definitions"].values());prefix=raw[:prefix_end];definitions=dict(p["definitions"])
 if e["name"]==source_owner:
  need(definitions.pop(name)==old_fn,"remove exact moved wrapper");bodies=rebuild(raw[prefix_end:],p["definitions"],{name:b""})
 else:
  need(name not in definitions and not set(helpers)&set(definitions),"new destination definitions")
  definitions[name]=new_fn;definitions.update(helpers);bodies=raw[prefix_end:]+new_fn+appended
 lines=[v for v in prefix.splitlines(keepends=True)if v.startswith(b"exports(")]
 need(len(lines)==1 and lines[0].endswith(b")\n"),"one complete exports line")
 export_names=lines[0][8:-2].decode().split(",")
 need(len(export_names)==len(set(export_names)) and set(export_names)==set(p["exports"]),"exact old exports")
 new_exports=[n for n in export_names if n!=name] if e["name"]==source_owner else export_names+[name]+list(helpers)
 new_prefix=prefix.replace(lines[0],("exports("+",".join(new_exports)+")\n").encode(),1)
 expected_imports=dict(p["imports"]);removed={};added={}
 for fn in sorted(set(definitions)&set(expected_imports)):
  declarations=[v for v in prefix.splitlines(keepends=True)if v.startswith(("fn "+fn+"(").encode())and b" external()"in v]
  need(len(declarations)==1 and new_prefix.count(declarations[0])==1,"remove exact newly local import")
  removed[fn]=declarations[0];new_prefix=new_prefix.replace(declarations[0],b"",1);del expected_imports[fn]
 used={v.decode()for v in m.CALL.findall(bodies)}
 for fn in sorted(used-set(definitions)-set(expected_imports)):
  need(fn in all_defs,"existing whole callee ABI")
  declaration=all_defs[fn].splitlines()[0].split(b" entry(",1)[0]+b" external()\n"
  expected_imports[fn]=m.signature(m.HEADER.match(declaration));added[fn]=declaration;new_prefix+=declaration
 updated=new_prefix+bodies;np=m.parse_source(updated,unit=True)
 need(list(np["definitions"])==list(definitions) and np["imports"]==expected_imports and set(np["exports"])==set(new_exports),"complete explicit unit changes")
 for fn,body in definitions.items():need(np["definitions"][fn]==body,"whole function source equality")
 inverse_bodies=updated[len(new_prefix):]
 if e["name"]==source_owner:
  at=raw[prefix_end:].index(old_fn);inverse_bodies=inverse_bodies[:at]+old_fn+inverse_bodies[at:]
 else:
  suffix=new_fn+appended;need(inverse_bodies.endswith(suffix),"complete appended suffix");inverse_bodies=inverse_bodies[:-len(suffix)]
 inverse=prefix+inverse_bodies;need(inverse==raw,"entire unit inverse")
 unit_after[e["name"]]=updated;unit_inverse[e["name"]]=inverse;calls_after+=sum(v.decode()in np["imports"]for v in m.CALL.findall(updated))
 unit_derivations[e["name"]]={"before":pin(raw),"after":pin(updated),"old_definitions":list(p["definitions"]),"new_definitions":list(np["definitions"]),"old_exports":export_names,"new_exports":new_exports,"added_imports":{n:b.decode()for n,b in added.items()},"removed_imports":{n:b.decode()for n,b in removed.items()},"prefix_before":pin(prefix),"prefix_after":pin(new_prefix),"definitions_and_imports":len(np["definitions"])+len(np["imports"]),"whole_unit_inverse":True}
need(calls_before==20487 and calls_after<=32768,"actual source relocations")

newman=json.loads(enc(man));newman["name"]="cumulative-complex-query-f32-sum-stateful-sgd-r44-v1"
newman["runtime"].update(sha256=pin(new_runtime)["sha256"],**{k:parsed[k]for k in("functions","blocks","instructions")})
for entry in newman["units"]:entry["sha256"]=pin(unit_after[entry["name"]])["sha256"]
newmr=enc(newman);overrides={rel+"runtime.hepta":new_runtime,rel+"manifest.json":newmr}
for e,raw,p in units:
 if unit_after[e["name"]]!=raw:overrides[rel+e["path"]]=unit_after[e["name"]]
need(set(overrides)=={rel+"runtime.hepta",rel+"manifest.json",rel+"units/"+source_owner+".hepta",rel+"units/"+target_owner+".hepta"},"exact four source files")
O.mkdir(parents=True,mode=0o700);os.umask(0o077)
def put(n,b):
 p=O/n;p.parent.mkdir(parents=True,mode=0o700,exist_ok=True)
 with p.open("xb")as f:need(f.write(b)==len(b),"whole durable write");f.flush();os.fsync(f.fileno())
 actual,v=read(p);need(actual==b,"whole output readback");watch[str(p)]=v;return {"path":str(p),**pin(b)}
put("CONTROLLER.py",q["controller"].encode());put("REQUEST.json",enc(q))
for n,b in before.items():put("candidate/"+n,overrides.get(n,b))
A=O/"candidate";need(members(A)==sorted(before),"complete output60");nr,nu,ns=m.check_sources(newman,A/rel,bind)
need(nr==new_runtime and ns["functions"]==4065 and ns["units_planned"]==42 and ns["global_exports"]==summary["global_exports"]+17,"original source validator accepts complete candidate")
new_owners={n:e["name"]for e,raw,p in nu if e["name"]not in m.SUPPORT for n in p["definitions"]}
need({n:(old_owners[n],new_owners[n])for n in old_owners if old_owners[n]!=new_owners[n]}=={name:(source_owner,target_owner)},"exactly one explicit owner move")
for fn in old["definitions"]:
 if fn!=name:need(parsed["definitions"][fn]==old["definitions"][fn],"all other4047 whole functions unchanged")
for e,raw,p in nu:
 oldp=next(up for oe,ur,up in units if oe["name"]==e["name"])
 kept=[n for n in oldp["definitions"]if n!=name]
 need([n for n in p["definitions"]if n in kept]==kept,"all unmoved old relative positions")
restored=json.loads(newmr);restored["name"]=man["name"];restored["runtime"]=man["runtime"]
for entry,oldentry in zip(restored["units"],man["units"]):
 need(entry["name"]==oldentry["name"],"same unit order");entry["sha256"]=oldentry["sha256"]
reverse_manifest=enc(restored);need(reverse_manifest==before[rel+"manifest.json"],"complete manifest inverse")
for n,b in before.items():
 inverse=reverse_manifest if n==rel+"manifest.json" else reverse_runtime if n==rel+"runtime.hepta" else next((unit_inverse[e["name"]]for e,raw,p in units if rel+e["path"]==n),overrides.get(n,b))
 need(inverse==b,"complete file inverse "+n);put("reverse-source/"+n,inverse)
put("patch/functions/"+name+".before.hepta",old_fn);put("patch/functions/"+name+".after.hepta",new_fn)
for fn,body in helpers.items():put("patch/new/"+fn+".hepta",body)
for e,raw,p in units:
 if e["name"]in unit_derivations:put("patch/units/"+e["name"]+".before.hepta",raw);put("patch/units/"+e["name"]+".after.hepta",unit_after[e["name"]])
put("UNIT_DERIVATIONS.json",enc(unit_derivations))
put("FUNCTION_CENSUS.json",enc({fn:{"before_owner":old_owners.get(fn),"owner":new_owners[fn],"before":pin(old["definitions"][fn])if fn in old["definitions"]else None,"after":pin(body)}for fn,body in parsed["definitions"].items()}))

CP=Path(R["client14"]);need(members(CP)==sorted(q["client_files"]) and len(q["client_files"])==14,"whole active14 population")
client_before={n:bind(CP/n,p)for n,p in q["client_files"].items()};optim="heptatorch/optim.py"
old_optim=bind(q["old_optimizer"]["path"],q["old_optimizer"]);new_optim=bind(q["new_optimizer"]["path"],q["new_optimizer"])
D=json.loads(bind(q["optimizer_derivation"]["path"],q["optimizer_derivation"]));need(client_before[optim]==old_optim,"exact old public optimizer")
need(D["whole_before"].encode()==old_optim and D["whole_after"].encode()==new_optim,"complete module derivation inputs")
forward=old_optim
for edit in D["edits"]:
 a,b=edit["before"].encode(),edit["after"].encode();need(edit["count"]==1 and forward.count(a)==1,"exact unique optimizer edit");forward=forward.replace(a,b,1)
need(forward==new_optim,"whole optimizer forward derivation")
rr=D["reverse_replacement"];need(rr["count"]==1 and rr["before"].encode()==new_optim and rr["after"].encode()==old_optim,"whole module inverse")
need(new_optim.replace(rr["before"].encode(),rr["after"].encode(),1)==old_optim,"actual complete optimizer inverse")
client_after={**client_before,optim:new_optim}
for n,b in client_after.items():put("client14/"+n,b);put("reverse-client14/"+n,old_optim if n==optim else b)
need(members(O/"client14")==sorted(client_before) and members(O/"reverse-client14")==sorted(client_before),"both complete14 populations")
for n,b in client_before.items():need(bind(O/"reverse-client14"/n)==b,"whole client14 inverse")
changed_client=[n for n in client_before if client_before[n]!=client_after[n]]
need(changed_client==[optim],"only whole optimizer module changed")
client_proof={"status":"PASS_SINGLE_OPTIM_MODULE_EXACT14_INVERSE","modules_before":{n:pin(b)for n,b in client_before.items()},"modules_after":{n:pin(b)for n,b in client_after.items()},"changed_modules":changed_client,"whole14_inverse":True,"other13_modules_unchanged":True,"parent_client14_proof":R["client14_proof"],"optimizer_derivation":q["optimizer_derivation"]}
cp=put("CLIENT14_PROOF.json",enc(client_proof));after={n:pin(bind(A/n))for n in before}
proof={"schema":"heptatorch.cumulative-complex-sum-stateful-sgd.full-source-inverse.r44.v1","status":"PASS_SOURCE_ONLY","candidate":str(A),"client14":str(O/"client14"),"parent_source":q["parent_report"],"sgd_source_handoff":q["sgd_handoff"],"before":{n:pin(b)for n,b in before.items()},"after":after,"source60":after,"runtime":{"path":str(A/rel/"runtime.hepta"),**pin(new_runtime)},"manifest":{"path":str(A/rel/"manifest.json"),**pin(newmr)},"original_functions":4048,"functions":4065,"unit_count":42,"new_helpers":{n:{"owner":target_owner,"body":pin(b)}for n,b in helpers.items()},"changed_functions":[name],"changed_files":sorted(overrides),"owner_moves":{name:{"before":source_owner,"after":target_owner}},"all_other4047_function_bodies_and_owners_unchanged":True,"all_unmoved_relative_positions_unchanged":True,"all_original_monolithic_positions_unchanged":True,"whole_function_inverse":True,"whole_runtime_inverse":True,"complete60_inverse":True,"physical_reverse60":str(O/"reverse-source"),"all_original_global_exports_retained":True,"all14_limits_unchanged":True,"all13_source_ACK_modules_unchanged":True,"limits":m.LIMITS,"external_calls_before":calls_before,"external_calls_after":calls_after,"source_external_calls":calls_after,"external_call_headroom":32768-calls_after,"unit_derivations":unit_derivations,"source_summary":ns,"summary":ns,"client14_proof":cp,"all_other13_client_modules_unchanged":True,"client14_changed_modules":changed_client,"native_executed":False,"full_pytorch_rewrite_complete":False}
need(after==E["source60"]and {n:pin(b)for n,b in client_after.items()}==E["client14"],"all qualified source60 and active14 exact bytes")
need(calls_after==E["external_calls"]==20560 and proof["functions"]==E["functions"]==4065 and m.LIMITS==E["limits"],"exact cumulative population and unchanged14 limits")
sp=put("SOURCE_PROOF.json",enc(proof))
need(members(B)==sorted(before) and members(A)==sorted(before),"both source60 populations stable")
for p,v in watch.items():need(read(p)[1]==v,"all source inputs and produced bytes/all9 stable")
put("ALL_INPUTS.json",enc(watch))
print(json.dumps({"status":"PASS_CUMULATIVE_SGD_SOURCE_ONLY","source_proof":sp,"client14_proof":cp,"functions":4065,"units":42,"external_calls":calls_after,"new_helpers":17,"changed_functions":[name],"owner_moves":proof["owner_moves"],"changed_client_modules":changed_client,"native_executed":False,"full_pytorch_rewrite_complete":False},sort_keys=True),flush=True)
