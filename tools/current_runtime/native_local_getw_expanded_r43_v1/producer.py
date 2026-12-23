import argparse,hashlib,io,json,os,stat,struct,subprocess,sys,types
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

B=Path(q["parent"]);O=Path(q["root"]);need(not O.exists(),"fresh candidate");need(members(B)==sorted(q["files"])and len(q["files"])==60,"complete60 parent")
before={n:bind(B/n,p)for n,p in q["files"].items()};bp=B/"tools/current_runtime/build.py"
m=types.ModuleType("exact_expansion_builder");m.__file__=str(bp);exec(compile(before["tools/current_runtime/build.py"],str(bp),"exec"),m.__dict__)
rel="tools/current_runtime/source/";man=json.loads(before[rel+"manifest.json"]);runtime,units,old_summary=m.check_sources(man,B/rel,bind);old=m.parse_source(runtime)
need(old["functions"]==q["original_functions"]and len(units)==42 and m.LIMITS==q["limits"]and len(m.LIMITS)==14,"exact original population and limits")
getw=old["definitions"]["getw"];aliases={n for n,b in old["definitions"].items()if b.replace(("fn "+n+"(").encode(),b"fn getw(",1)==getw}
need(sorted(aliases)==q["existing_aliases"],"all complete identical aliases")
owners={n:e["name"]for e,raw,p in units if e["name"]not in m.SUPPORT for n in p["definitions"]}
plan={r["unit"]:r for r in q["plans"]};need(len(plan)==len(q["plans"])and not set(plan)&set(m.SUPPORT),"unique core unit plan")
need(all(all(r["preliminary_within_limits"].values())for r in plan.values()),"only eligible plan")
patches={};new_helpers={};unit_after={};unit_inverse={};unit_derivations={};new_runtime=runtime;calls_before=calls_after=rebound=0
for e,raw,p in units:
 calls_before+=sum(x.decode()in p["imports"]for x in m.CALL.findall(raw))
 if e["name"]not in plan:
  unit_after[e["name"]]=raw;unit_inverse[e["name"]]=raw;calls_after+=sum(x.decode()in p["imports"]for x in m.CALL.findall(raw));continue
 r=plan[e["name"]];alias=r["alias"];new=r["new_helper"];need((alias not in old["definitions"])if new else(alias in p["definitions"]and alias in aliases),"exact local helper choice")
 local=sorted(aliases&set(p["definitions"]));need(new==(not local)and(alias==("r43_local_getw_"+e["name"])if new else alias==local[0]),"canonical helper choice")
 incoming={name:sum(t.decode()==name for t in m.CALL.findall(raw))for name in aliases if name not in p["definitions"]};incoming={n:c for n,c in incoming.items()if c}
 need(incoming==r["incoming"]and sum(incoming.values())==r["calls_rebound"],"exact full caller population")
 helper=getw.replace(b"fn getw(",("fn "+alias+"(").encode(),1);need(m.signature(m.HEADER.match(helper))==m.signature(m.HEADER.match(getw)),"same complete helper ABI")
 if new:need(alias not in new_helpers,"unique new helper");new_helpers[alias]={"body":helper,"owner":e["name"]}
 else:need(p["definitions"][alias]==helper,"complete existing helper equality")
 prefix_end=min(raw.index(b)for b in p["definitions"].values());prefix=raw[:prefix_end];new_prefix=prefix
 export_lines=[line for line in prefix.splitlines(keepends=True)if line.startswith(b"exports(")]
 need(len(export_lines)==1 and export_lines[0].endswith(b")\n"),"whole export declaration")
 old_exports=export_lines[0];new_exports=old_exports[:-2]+b","+alias.encode()+b")\n"if new else old_exports
 if new:need(new_prefix.count(old_exports)==1,"one export line");new_prefix=new_prefix.replace(old_exports,new_exports,1)
 used_after=({x.decode()for x in m.CALL.findall(raw)}-set(incoming))|{alias}|({x.decode()for x in m.CALL.findall(helper)}if new else set())
 removed={};added={};expected_imports=dict(p["imports"])
 for name in r["removed_unused_imports"]:
  need(name in p["imports"]and name not in used_after,"actually unused import")
  lines=[line for line in prefix.splitlines(keepends=True)if line.startswith(("fn "+name+"(").encode())and b" external()"in line];need(len(lines)==1 and new_prefix.count(lines[0])==1,"whole unused import declaration")
  removed[name]=lines[0];new_prefix=new_prefix.replace(lines[0],b"",1);del expected_imports[name]
 for name in r["new_imports"]:
  need(new and name not in p["imports"]and name not in p["definitions"]and name in old["definitions"],"new existing-symbol dependency")
  line=old["definitions"][name].splitlines()[0].split(b" entry(",1)[0]+b" external()\n";need(m.signature(m.HEADER.match(line))==m.signature(m.HEADER.match(old["definitions"][name])),"exact imported ABI/effects")
  expected_imports[name]=m.signature(m.HEADER.match(line));added[name]=line;new_prefix+=line
 bodies=raw[prefix_end:];local_patches=[];unit_calls=0
 for name,body in p["definitions"].items():
  value=body;changes={}
  for target in sorted(incoming):
   token=('{"function":"'+target+'"}').encode();count=sum(t.decode()==target for t in m.CALL.findall(value));need(count==value.count(token),"all call attrs canonical")
   if count:changes[target]=count;value=value.replace(token,('{"function":"'+alias+'"}').encode())
  if not changes:continue
  need(old["definitions"][name]==body and bodies.count(body)==1 and name not in patches,"unique complete old function owner")
  need(m.signature(m.HEADER.match(body))==m.signature(m.HEADER.match(value))and body.count(b" = ")==value.count(b" = ")and body.count(b"\nblock ")==value.count(b"\nblock "),"same caller ABI instructions blocks")
  bodies=bodies.replace(body,value,1);patches[name]={"before":body,"after":value,"owner":e["name"],"targets":changes,"alias":alias};local_patches.append(name);unit_calls+=sum(changes.values())
 need(unit_calls==r["calls_rebound"],"whole unit call count");rebound+=unit_calls
 v=new_prefix+bodies+(helper if new else b"");np=m.parse_source(v,unit=True)
 need(list(np["definitions"])==list(p["definitions"])+([alias]if new else [])and np["imports"]==expected_imports,"all original function positions and exact import delta")
 need(set(np["exports"])==set(p["exports"])|({alias}if new else set()),"all original exports plus exactly local helper")
 reverse=v
 if new:need(reverse.endswith(helper),"complete appended helper");reverse=reverse[:-len(helper)]
 need(reverse.startswith(new_prefix),"whole module prefix");reverse=prefix+reverse[len(new_prefix):]
 for name in reversed(local_patches):
  row=patches[name];need(reverse.count(row["after"])==1,"unique whole unit function inverse");reverse=reverse.replace(row["after"],row["before"],1)
 need(reverse==raw,"entire unit inverse")
 unit_after[e["name"]]=v;unit_inverse[e["name"]]=reverse;calls_after+=sum(x.decode()in np["imports"]for x in m.CALL.findall(v))
 unit_derivations[e["name"]]={"alias":alias,"new_helper":new,"calls_rebound":unit_calls,"original_functions":list(p["definitions"]),"changed_functions":local_patches,"removed_unused_imports":{n:b.decode()for n,b in removed.items()},"added_imports":{n:b.decode()for n,b in added.items()},"exports_before":sorted(p["exports"]),"exports_after":sorted(np["exports"]),"prefix_before":pin(prefix),"prefix_after":pin(new_prefix),"whole_unit_inverse":True,"before":pin(raw),"after":pin(v)}
def rebuild_whole_functions(raw,definitions,replacements):
 pieces=[];cursor=0
 for name,body in definitions.items():
  begin=raw.find(body,cursor);need(begin>=cursor,"ordered complete function body "+name)
  pieces.extend((raw[cursor:begin],replacements.get(name,body)));cursor=begin+len(body)
 pieces.append(raw[cursor:]);return b"".join(pieces)
new_runtime=rebuild_whole_functions(runtime,old["definitions"],{n:r["after"]for n,r in patches.items()})
appended=b"".join(v["body"]for v in new_helpers.values());new_runtime+=appended;parsed=m.parse_source(new_runtime)
need(list(parsed["definitions"])==list(old["definitions"])+list(new_helpers),"only appended helper functions")
need(len(new_helpers)==q["expected_new_helpers"]and parsed["functions"]==q["expected_functions"],"exact new function population")
reverse=new_runtime[:-len(appended)]if appended else new_runtime
reverse=rebuild_whole_functions(reverse,{n:parsed["definitions"][n]for n in old["definitions"]},{n:r["before"]for n,r in patches.items()})
need(reverse==runtime,"entire runtime inverse")
need(calls_before==q["external_calls_before"]and rebound==q["expected_rebound"]and calls_after==q["expected_external_calls"]and calls_after<=32768,"exact source relocation reduction")
newman=json.loads(enc(man));newman["name"]="native-local-getw-expanded-r43-v1";newman["runtime"].update(sha256=pin(new_runtime)["sha256"],**{k:parsed[k]for k in("functions","blocks","instructions")})
for e in newman["units"]:e["sha256"]=pin(unit_after[e["name"]])["sha256"]
newmr=enc(newman);overrides={rel+"runtime.hepta":new_runtime,rel+"manifest.json":newmr}
for e,raw,p in units:
 if unit_after[e["name"]]!=raw:overrides[rel+e["path"]]=unit_after[e["name"]]
O.mkdir(parents=True,mode=0o700,exist_ok=False);os.umask(0o077)
def put(n,b):
 p=O/n;p.parent.mkdir(parents=True,mode=0o700,exist_ok=True)
 with p.open("xb")as f:need(f.write(b)==len(b),"whole write");f.flush();os.fsync(f.fileno())
 actual,v=read(p);need(actual==b,"whole readback");watch[str(p)]=v;return{"path":str(p),**pin(b)}
put("controller.py",q["controller"].encode());put("request.json",enc(q));put("PLAN.json",enc(q["plans"]))
for name,b in before.items():put("candidate/"+name,overrides.get(name,b))
A=O/"candidate";need(members(A)==sorted(before),"exact source60");nr,nu,ns=m.check_sources(newman,A/rel,bind)
need(nr==new_runtime and ns["functions"]==q["expected_functions"]and ns["units_planned"]==42 and ns["global_exports"]==old_summary["global_exports"]+len(new_helpers),"complete unchanged native source validator")
for e,raw,p in nu:
 oldp=next(v[2]for v in units if v[0]["name"]==e["name"]);need(list(p["definitions"])[:len(oldp["definitions"])]==list(oldp["definitions"]),"all original owner positions")
 need(set(oldp["exports"])<=set(p["exports"]),"all original exports preserved")
restored=json.loads(newmr);restored["name"]=man["name"];restored["runtime"]=man["runtime"]
for e,oldentry in zip(restored["units"],man["units"]):need(e["name"]==oldentry["name"],"same unit order");e["sha256"]=oldentry["sha256"]
need(enc(restored)==before[rel+"manifest.json"],"complete manifest inverse")
for name,b in before.items():
 inverse=enc(restored)if name==rel+"manifest.json"else runtime if name==rel+"runtime.hepta"else next((unit_inverse[e["name"]]for e,raw,p in units if rel+e["path"]==name),overrides.get(name,b))
 need(inverse==b,"complete file inverse "+name);put("reverse-source/"+name,inverse)
for name,row in patches.items():
 put("patch/functions/"+name+".before.hepta",row["before"]);put("patch/functions/"+name+".after.hepta",row["after"])
for name,row in new_helpers.items():put("patch/helpers/"+name+".hepta",row["body"])
for e,raw,p in units:
 if e["name"]in plan:put("patch/units/"+e["name"]+".before.hepta",raw);put("patch/units/"+e["name"]+".after.hepta",unit_after[e["name"]])
put("UNIT_DERIVATIONS.json",enc(unit_derivations));put("FUNCTION_CENSUS.json",enc({n:{"owner":owners.get(n,new_helpers.get(n,{}).get("owner")),"before":pin(old["definitions"][n])if n in old["definitions"]else None,"after":pin(b)}for n,b in parsed["definitions"].items()}))
after={n:pin(bind(A/n))for n in before}
proof={"schema":"heptatorch.native-local-getw-expanded.full60-source-inverse.r43.v1","status":"PASS_SOURCE_ONLY","before":{n:pin(b)for n,b in before.items()},"after":after,"original_functions":q["original_functions"],"functions":parsed["functions"],"new_helpers":{n:{"owner":v["owner"],"body":pin(v["body"]),"identical_getw_body_after_declaration_rename":True}for n,v in new_helpers.items()},"changed_functions":list(patches),"changed_files":sorted(overrides),"whole_function_inverse":True,"whole_runtime_inverse":True,"complete60_inverse":True,"all_original_owner_positions_unchanged":True,"all_original_exports_unchanged":True,"only_new_helper_exports":True,"all_exports_unchanged":False,"all14_limits_unchanged":True,"all13_ACK_modules_unchanged":True,"external_calls_before":calls_before,"external_calls_after":calls_after,"calls_rebound":rebound,"added_external_calls":len(new_helpers),"new_instructions":len(new_helpers)*14,"new_blocks":len(new_helpers)*4,"units":unit_derivations,"source_summary":ns,"native_executed":False,"full_pytorch_rewrite_complete":False}
sp=put("SOURCE_PROOF.json",enc(proof))
CP=Path(q["client_parent"]);need(members(CP)==sorted(q["client_files"])and len(q["client_files"])==14,"all14 public modules");client={n:bind(CP/n,p)for n,p in q["client_files"].items()}
for n,b in client.items():put("client14/"+n,b)
need(members(O/"client14")==sorted(client),"entire public14 unchanged")
put("CLIENT14_PROOF.json",enc({"status":"PASS_ALL14_UNCHANGED","before":q["client_files"],"after":{n:pin(b)for n,b in client.items()},"whole14_inverse":True}))
for path,v in watch.items():need(read(path)[1]==v,"all input and produced bytes and9fields stable")
print(json.dumps({"status":"PASS_SOURCE_ONLY","source_proof":sp,"functions":parsed["functions"],"units":42,"new_helpers":len(new_helpers),"changed_functions":len(patches),"calls_rebound":rebound,"added_external_calls":len(new_helpers),"external_calls":calls_after,"runtime":pin(new_runtime),"manifest":pin(newmr),"complete60_inverse":True,"all_original_exports_and_owner_positions_unchanged":True,"all14_client_unchanged":True,"all14_limits_unchanged":True},sort_keys=True),flush=True)
