import hashlib,io,json,os,stat,sys,types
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
B=Path(q["parent"]);need(members(B)==sorted(q["files"])and len(q["files"])==60,"complete frozen60")
before={n:bind(B/n,p)for n,p in q["files"].items()}
bp=B/"tools/current_runtime/build.py";m=types.ModuleType("exact_builder");m.__file__=str(bp);exec(compile(bind(bp,q["files"]["tools/current_runtime/build.py"]),str(bp),"exec"),m.__dict__)
rel="tools/current_runtime/source/";man=json.loads(before[rel+"manifest.json"]);runtime,units,summary=m.check_sources(man,B/rel,bind);old=m.parse_source(runtime)
need(old["functions"]==4009 and len(units)==42 and len(m.LIMITS)==14 and m.LIMITS==q["cold_request"]["limits"],"original population and limits")
patches=[];patch_bodies={};changed=runtime;aliases={}
getw=old["definitions"]["getw"];getw_target=b'{"function":"getw"}'
unit_by_name={e["name"]:(e,raw,p)for e,raw,p in units}
for unit,rule in sorted(q["local_aliases"].items()):
 alias=rule["alias"];e,raw,p=unit_by_name[unit];need(alias in p["definitions"],"preexisting local alias")
 ab=p["definitions"][alias];need(ab==getw.replace(b"fn getw(",("fn "+alias+"(").encode(),1),"exact whole helper body equality after function-name rename")
 need(m.signature(m.HEADER.match(getw))==m.signature(m.HEADER.match(ab)),"exact helper ABI/effects")
 alias_target=('{"function":"'+alias+'"}').encode();changed_calls=0
 for name,body in p["definitions"].items():
  count=sum(t==b"getw"for t in m.CALL.findall(body));need(count==body.count(getw_target),"only real call attributes")
  if not count:continue
  value=body.replace(getw_target,alias_target)
  need(m.signature(m.HEADER.match(body))==m.signature(m.HEADER.match(value)),"identical caller ABI")
  need(value.count(b" = ")==body.count(b" = ")and value.count(b"\nblock ")==body.count(b"\nblock "),"identical instruction and block counts")
  need(old["definitions"][name]==body and changed.count(body)==1 and name not in patch_bodies,"one complete aggregate owner")
  changed=changed.replace(body,value,1);patch_bodies[name]=(body,value);changed_calls+=count
  patches.append({"function":name,"before_pin":pin(body),"after_pin":pin(value),"calls_rebound":count,"owner":unit,"scope":"Retarget existing getw call attributes to the preexisting byte-identical local helper "+alias+"; all other caller bytes and instruction structure are unchanged.","whole_inverse":True})
 need(changed_calls==rule["expected_calls"],"exact bounded call population")
 aliases[unit]={"alias":alias,"getw":pin(getw),"alias_body":pin(ab),"identical_body_after_name_rename":True,"calls_rebound":changed_calls}
parsed=m.parse_source(changed);need(list(parsed["definitions"])==list(old["definitions"])and {n for n in old["definitions"]if old["definitions"][n]!=parsed["definitions"][n]}==set(patch_bodies),"only exact whole functions changed")
reverse=changed
for name,(a,b)in reversed(list(patch_bodies.items())):need(reverse.count(b)==1,"aggregate inverse site");reverse=reverse.replace(b,a,1)
need(reverse==runtime,"whole aggregate inverse")
owners={n:e["name"]for e,raw,p in units if e["name"]not in m.SUPPORT for n in p["definitions"]};affected={owners[n]for n in patch_bodies}
newman=json.loads(enc(man));newman["name"]="native-local-getw-r43-v1";newman["runtime"].update(sha256=pin(changed)["sha256"],**{k:parsed[k]for k in("functions","blocks","instructions")})
overrides={rel+"runtime.hepta":changed};calls_before=calls_after=0;target_units=[];import_lines_by_path={};added_imports={}
for e,raw,p in units:
 v=raw
 if e["name"]in affected:
  for name,(a,b)in patch_bodies.items():
   if owners[name]==e["name"]:need(v.count(a)==1,"one original unit body");v=v.replace(a,b,1)
  expected_imports=dict(p["imports"]);extra=b""
  for name,line in sorted(q.get("unit_imports",{}).get(e["name"],{}).items()):
   need(name in old["definitions"]and name not in p["imports"]and owners[name]!=e["name"],"new explicit existing-symbol import")
   expected_imports[name]=m.signature(m.HEADER.match(old["definitions"][name]));extra+=line.encode()
  if extra:
   first=m.HEADER.search(v);need(first is not None,"first local definition");v=v[:first.start()]+extra+v[first.start():];import_lines_by_path[rel+e["path"]]=extra;added_imports[e["name"]]=q["unit_imports"][e["name"]]
  np=m.parse_source(v,unit=True);need(list(np["definitions"])==list(p["definitions"])and np["imports"]==expected_imports and np["exports"]==p["exports"],"all owner positions/export ABIs and exact added import signatures retained")
  reverse_unit=v
  for name,(a,b)in reversed(list(patch_bodies.items())):
   if owners[name]==e["name"]:need(reverse_unit.count(b)==1,"unit inverse site");reverse_unit=reverse_unit.replace(b,a,1)
  if extra:need(reverse_unit.count(extra)==1,"unit import inverse");reverse_unit=reverse_unit.replace(extra,b"",1)
  need(reverse_unit==raw,"whole unit inverse");overrides[rel+e["path"]]=v;target_units.append(e["path"])
  put("patch/"+e["name"]+".before.hepta",raw);put("patch/"+e["name"]+".after.hepta",v)
 else:np=p
 calls_before+=sum(x.decode()in p["imports"]for x in m.CALL.findall(raw));calls_after+=sum(x.decode()in np["imports"]for x in m.CALL.findall(v))
 for ne in newman["units"]:
  if ne["name"]==e["name"]:ne["sha256"]=pin(v)["sha256"]
need(calls_before==q["external_calls_before"]and calls_after==calls_before-sum(r["expected_calls"]for r in q["local_aliases"].values())and calls_after<=32768,"exact source relocation reduction")
newmr=enc(newman);overrides[rel+"manifest.json"]=newmr
for n,raw in before.items():put("candidate/"+n,overrides.get(n,raw))
A=O/"candidate";need(members(A)==sorted(before),"complete candidate membership");nr,nu,ns=m.check_sources(newman,A/rel,bind);need(nr==changed and ns["functions"]==4009 and ns["units_planned"]==42,"original whole checker")
after={n:bind(A/n)for n in before}
need([n for n in sorted(before)if before[n]!=after[n]]==sorted([rel+"runtime.hepta",rel+"manifest.json"]+[rel+n for n in target_units]),"exact source changed files")
restored=json.loads(newmr);restored["name"]=man["name"];restored["runtime"]=man["runtime"]
for e,original in zip(restored["units"],man["units"]):need(e["name"]==original["name"],"unit order");e["sha256"]=original["sha256"]
need(enc(restored)==before[rel+"manifest.json"],"complete manifest inverse")
for n,raw in after.items():
 reverse=enc(restored)if n==rel+"manifest.json"else raw
 if n in import_lines_by_path:
  extra=import_lines_by_path[n];need(reverse.count(extra)==1,"whole file import inverse");reverse=reverse.replace(extra,b"",1)
 if n==rel+"runtime.hepta"or n in[rel+x for x in target_units]:
  for name,(a,b)in reversed(list(patch_bodies.items())):
   if b in reverse:need(reverse.count(b)==1,"file inverse site");reverse=reverse.replace(b,a,1)
 need(reverse==before[n],"complete file inverse "+n);put("reverse-source/"+n,reverse)
for name,(a,b)in patch_bodies.items():put("patch/"+name+".before.hepta",a);put("patch/"+name+".after.hepta",b)
put("patch/DERIVATION.json",enc(patches))
put("patch/manifest.before.json",before[rel+"manifest.json"]);put("patch/manifest.after.json",newmr)
put("FUNCTION_CENSUS.json",enc({n:{"before":pin(old["definitions"][n]),"after":pin(body),"owner":owners[n]}for n,body in parsed["definitions"].items()}))
proof={"schema":"heptatorch.native-local-getw.full60-source-inverse.r43.v1","status":"PASS_SOURCE_ONLY","changed_functions":list(patch_bodies),"whole_function_inverse":True,"whole_runtime_inverse":True,"identical_local_aliases":aliases,"complete60_inverse":True,"changed_files":[n for n in sorted(before)if before[n]!=after[n]],"all_owner_positions_unchanged":True,"all_exports_unchanged":True,"added_imports":added_imports,"all13_ACK_modules_unchanged":True,"all14_limits_unchanged":True,"before":{n:pin(raw)for n,raw in before.items()},"after":{n:pin(raw)for n,raw in after.items()},"source_summary":ns,"external_calls_before":calls_before,"external_calls_after":calls_after,"scopes":{p["function"]:p["scope"]for p in patches},"native_executed":False,"full_pytorch_rewrite_complete":False}
put("SOURCE_PROOF.json",enc(proof))
CP=Path(q["client_parent"]);need(members(CP)==sorted(q["client_files"])and len(q["client_files"])==14,"whole14 client parent")
client_before={n:bind(CP/n,p)for n,p in q["client_files"].items()};client_after=dict(client_before)
for patch in q["client_patches"]:
 name=patch["path"];a=patch["before"].encode();b=patch["after"].encode();need(client_before[name]==a and pin(a)==patch["before_pin"]and pin(b)==patch["after_pin"],"whole client before and after")
 value=a
 for edit in patch["edits"]:
  x,y=edit["before"].encode(),edit["after"].encode();need(value.count(x)==1,"client forward site");value=value.replace(x,y,1)
 need(value==b,"complete client forward")
 for edit in reversed(patch["edits"]):
  x,y=edit["before"].encode(),edit["after"].encode();need(value.count(y)==1,"client inverse site");value=value.replace(y,x,1)
 need(value==a,"complete client inverse");compile(b,str(CP/name),"exec");client_after[name]=b
 put("client-patch/"+Path(name).name+".before",a);put("client-patch/"+Path(name).name+".after",b)
for name,raw in client_after.items():put("client14/"+name,raw)
need(members(O/"client14")==sorted(client_before),"whole14 client output")
client_proof={"schema":"heptatorch.native-local-getw.client14-inverse.r43.v1","status":"PASS_SOURCE_ONLY","before":{n:pin(b)for n,b in client_before.items()},"after":{n:pin(b)for n,b in client_after.items()},"changed":[n for n in sorted(client_before)if client_before[n]!=client_after[n]],"whole14_inverse":True,"patches":q["client_patches"],"native_executed":False}
client_proof_file=put("CLIENT14_PROOF.json",enc(client_proof))
for p,s in watch.items():need(read(p)[1]==s,"all original and new inputs stable")
print(json.dumps({"status":"PASS_SOURCE_ONLY","source_proof":{"path":str(O/"SOURCE_PROOF.json"),**pin(read(O/"SOURCE_PROOF.json")[0])},"runtime":pin(changed),"manifest":pin(newmr),"functions":4009,"units":42,"external_calls":calls_after,"changed_functions":list(patch_bodies),"changed_units":target_units,"added_imports":added_imports,"client_proof":client_proof_file,"client_after":client_proof["after"]},sort_keys=True),flush=True)
