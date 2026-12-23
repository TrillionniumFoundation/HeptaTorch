import hashlib,io,json,os,re,stat,sys,types
from pathlib import Path
q=json.load(sys.stdin)
F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watch={}
def need(v,m):
 if not v:raise AssertionError(m)
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def read(p):
 p=Path(p);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"direct absolute path")
 with os.fdopen(os.open(p,os.O_RDONLY|os.O_NOFOLLOW),"rb")as f:
  st=os.fstat(f.fileno());need(stat.S_ISREG(st.st_mode)and st.st_nlink==1,"ordinary single-link file")
  ph={k:str(getattr(st,k))for k in F};b=f.read();need(ph=={k:str(getattr(os.fstat(f.fileno()),k))for k in F},"open stable")
 need(ph=={k:str(getattr(p.lstat(),k))for k in F}and len(b)==st.st_size,"path stable")
 return b,{**pin(b),"physical":ph}
def bind(p,expected=None):
 b,v=read(p)
 if expected is not None:
  if isinstance(expected,str):need(v["sha256"]==expected,"fixed SHA "+str(p))
  else:need(pin(b)=={k:expected[k]for k in("bytes","sha256")},"fixed bytes/SHA "+str(p))
 if str(p)in watch:need(watch[str(p)]==v,"input identity unchanged")
 watch[str(p)]=v;return b
O=Path(q["output"]);O.parent.mkdir(mode=0o700,exist_ok=True);O.mkdir(mode=0o700,exist_ok=False);os.umask(0o077)
def put(n,b):
 p=O/n;p.parent.mkdir(parents=True,mode=0o700,exist_ok=True)
 with p.open("xb")as f:need(f.write(b)==len(b),"complete write");f.flush();os.fsync(f.fileno())
 rb,v=read(p);need(rb==b,"complete readback");watch[str(p)]=v;return{"path":str(p),**v}
def members(root):
 rows=[]
 for dr,ds,fs in os.walk(root,followlinks=False):
  for n in ds:need(not(Path(dr)/n).is_symlink(),"ordinary directory")
  for n in fs:rows.append(str((Path(dr)/n).relative_to(root)))
 return sorted(rows)
put("controller.py",q["controller"].encode());put("request.json",enc(q))
B=Path(q["basis"]);bp=B/"tools/current_runtime/build.py";bb=bind(bp,q["builder"])
m=types.ModuleType("fixed_source_builder");m.__file__=str(bp);exec(compile(bb,str(bp),"exec"),m.__dict__)
S=B/"tools/current_runtime/source";mr=bind(S/"manifest.json",q["manifest"]);man=json.loads(mr)
runtime,units,summary=m.check_sources(man,S,bind);need(pin(runtime)==q["runtime"]and summary["functions"]==3966 and len(units)==42,"complete native parent")
need(m.LIMITS==q["cold_request"]["limits"]and len(m.LIMITS)==14,"all fourteen limits unchanged")
bind(q["client_source_proof"]["path"],q["client_source_proof"])
bc=json.loads(bind(q["basis_cold"]["path"],q["basis_cold"]))
need(bc["status"]=="PASS_ONE_COLD_BUILD"and bc["actual_elf_external_calls"]==32305 and bc["native_compiler_and_linker_processes"]==43 and bc["objects_reused"]is False,"qualified f68 parent cold")
need(bc["products"]["cold1"]["whole_products"]["runtime.hepta"]==q["runtime"],"qualified parent runtime binding")
old=m.parse_source(runtime);changed=runtime;patches={};deltas=[]
for row in q["patches"]:
 name=row["function"];before=row["before"]["text"].encode();after=row["after"]["text"].encode()
 for label,raw in(("before",before),("after",after)):
  need(hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==row[label]["git_blob"],"complete external Git object "+name+" "+label)
 need(name not in patches and old["definitions"][name]==before and changed.count(before)==1,"entire exact prior function")
 need(m.signature(m.HEADER.match(before))==m.signature(m.HEADER.match(after)),"unchanged complete function ABI")
 changed=changed.replace(before,after,1);patches[name]=(before,after)
 deltas.append({"function":name,"before":put("patch/"+name+".before.hepta",before),"after":put("patch/"+name+".after.hepta",after),"external_commit":row["commit"],"git_before":row["before"]["git_blob"],"git_after":row["after"]["git_blob"]})
reverse=changed
for name,(before,after)in reversed(list(patches.items())):
 need(reverse.count(after)==1,"unique complete reverse function");reverse=reverse.replace(after,before,1)
need(reverse==runtime,"entire aggregate three-function inverse")
parsed=m.parse_source(changed);need(set(parsed["definitions"])==set(old["definitions"])and parsed["functions"]==3966,"function population retained")
need({n for n,b in old["definitions"].items()if parsed["definitions"][n]!=b}==set(patches),"only the three entire functions changed")
owners={e["name"]:list(p["definitions"])for e,b,p in units if e["name"]not in m.SUPPORT}
where={n:u for u,ns in owners.items()for n in ns};need(where["r41_selfmul_forward"]=="scan3920v1_08","same native forward owner")
capacity=json.loads(bind(q["capacity_ownership"]["path"],q["capacity_ownership"]));retained={v["function"]for v in capacity["moves"]}
need(len(retained)==934 and retained<=where.keys(),"all original934 functions retained")
need(where["scalar_previous_command_argument"]=="scan3920v1_22","prior one-function capacity repair retained")
newman=json.loads(mr);newman["name"]="f64-selfmul-layout-compat-r43-v1";newman["runtime"]["sha256"]=pin(changed)["sha256"]
for k in("functions","blocks","instructions"):newman["runtime"][k]=parsed[k]
relative="tools/current_runtime/source/";overrides={relative+man["runtime"]["path"]:changed};unit_proofs=[];external_before=external_after=0;changed_units=[];added_imports={}
headers={}
for e,b,p in units:
 for n in p["exports"]:headers[n]=m.HEADER.match(p["definitions"][n])[0]
for e,b,p in units:
 external_before+=sum(c.decode()in p["imports"]for c in m.CALL.findall(b));v=b;local=set(p["definitions"])
 if local&set(patches):
  suffix=b"".join(p["definitions"].values());need(b.endswith(suffix),"entire original declaration prefix");prefix=b[:-len(suffix)]
  needed={x.decode()for n in local for x in m.CALL.findall(parsed["definitions"][n])}-local-set(p["imports"])
  declarations=[]
  for n in sorted(needed):
   need(n in headers,"original exported callee");decl=re.sub(rb"entry\([A-Za-z_]\w*\)\n$",b"external()\n",headers[n]);need(decl.endswith(b"external()\n"),"complete added declaration");declarations.append(decl)
  v=prefix+b"".join(declarations)+b"".join(parsed["definitions"][n]for n in p["definitions"]);added_imports[e["name"]]=sorted(needed)
  np=m.parse_source(v,unit=True)
  need(list(np["definitions"])==list(p["definitions"])and set(np["imports"])==set(p["imports"])|needed,"all original declarations and owner order retained")
  need(all(np["imports"][n]==sig for n,sig in p["imports"].items()),"all original import ABIs")
  need({n for n in p["definitions"]if p["definitions"][n]!=np["definitions"][n]}==local&set(patches),"only explicit owner bodies changed")
  restored=prefix+b"".join(old["definitions"][n]for n in p["definitions"]);need(restored==b,"complete unit inverse")
  changed_units.append(e["name"]);unit_proofs.append({"name":e["name"],"before":put("patch/units-before/"+e["name"]+".hepta",b),"after":put("patch/units-after/"+e["name"]+".hepta",v),"original_declaration_prefix_byte_identical":True,"added_imports":sorted(needed),"definition_order_byte_identical":True})
 else:np=p
 external_after+=sum(call.decode()in np["imports"]for call in m.CALL.findall(v))
 overrides[relative+e["path"]]=v
 for ne in newman["units"]:
  if ne["name"]==e["name"]:ne["sha256"]=pin(v)["sha256"]
need(external_before==32305 and external_after<=32768 and set(changed_units)=={where[n]for n in patches},"complete call census and exact affected units")
newmr=enc(newman);overrides[relative+"manifest.json"]=newmr
for n,r in q["client_modules"].items():bind(B/"client/heptatorch"/n,r)
index=bind(B/"CLIENT_INPUTS.json",q["client_index"]);need(json.loads(index)==q["client_modules"],"plain13 client index")
need(sorted(p.name for p in(B/"client/heptatorch").iterdir())==sorted(q["client_modules"]),"exact13 membership")
bind(B/"tools/stack_budget/inspect_stack.py","71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92")
expected=sorted({"CLIENT_INPUTS.json","tools/current_runtime/build.py","tools/stack_budget/inspect_stack.py",relative+"manifest.json",relative+man["runtime"]["path"]}|{relative+e["path"]for e,b,p in units}|{"client/heptatorch/"+n for n in q["client_modules"]})
need(len(expected)==60 and members(B)==expected,"exact parent60 members")
before60={n:bind(B/n)for n in expected}
for n,b in before60.items():put("candidate/"+n,overrides.get(n,b))
A=O/"candidate";need(members(A)==expected,"complete candidate60")
nr,nu,ns=m.check_sources(newman,A/"tools/current_runtime/source",bind);need(nr==changed and ns["functions"]==3966 and ns["units_planned"]==42,"complete fourteen limits plus DAG")
newowners={e["name"]:list(p["definitions"])for e,b,p in nu if e["name"]not in m.SUPPORT};need(newowners==owners,"all3966 owner positions unchanged")
after60={n:bind(A/n)for n in expected};restored=json.loads(newmr);restored["name"]=man["name"]
for k in("sha256","functions","blocks","instructions"):restored["runtime"][k]=man["runtime"][k]
for e,old_e in zip(restored["units"],man["units"]):
 need(e["name"]==old_e["name"],"same42 ordering");e["sha256"]=old_e["sha256"]
need(enc(restored)==mr,"entire manifest inverse")
inverse60={relative+"manifest.json":enc(restored),relative+man["runtime"]["path"]:reverse}
for e,b,p in units:
 if e["name"]in changed_units:
  suffix=b"".join(p["definitions"].values());prefix=b[:-len(suffix)];inverse60[relative+e["path"]]=prefix+b"".join(m.parse_source(reverse)["definitions"][n]for n in p["definitions"])
for n,b in after60.items():
 rev=inverse60.get(n,b);need(rev==before60[n],"full60 exact inverse "+n);put("reverse-source/"+n,rev)
need(members(O/"reverse-source")==expected,"reverse60 membership")
changed_files=[n for n in expected if before60[n]!=after60[n]]
need(changed_files==sorted([relative+"runtime.hepta",relative+"manifest.json"]+[relative+e["path"]for e,b,p in units if e["name"]in changed_units]),"only complete runtime, manifest and explicit owner units changed")
full={"schema":"heptatorch.selfmul-layout.full60-inverse.r43.v1","status":"PASS_FULL60_FORWARD_AND_REVERSE","files":60,"before":{n:pin(b)for n,b in before60.items()},"after":{n:pin(b)for n,b in after60.items()},"reverse":{n:pin(read(O/"reverse-source"/n)[0])for n in expected},"changed_files":changed_files,"all_13_client_modules_unchanged":True,"owner_moves":[],"original934_destinations_retained":True,"prior_scalar_owner_move_retained":True,"all_limits_unchanged":True}
put("FULL60_INVERSE.json",enc(full))
function_census={n:{"before":pin(b),"after":pin(parsed["definitions"][n]),"owner":where[n],"changed":b!=parsed["definitions"][n]}for n,b in old["definitions"].items()}
put("FUNCTION_CENSUS.json",enc(function_census))
source={"schema":"heptatorch.selfmul-layout.native-source.r43.v1","status":"PASS_SOURCE_ONLY","runtime":pin(changed),"manifest":pin(newmr),"functions":3966,"units":42,"source_summary":ns,"limits":m.LIMITS,"whole_runtime_inverse":True,"full60_forward_inverse":full,"owner_map_before":owners,"owner_map_after":newowners,"all_existing_owner_positions_unchanged":True,"owner_moves":[],"all_prior_934_capacity_owner_moves_retained":True,"prior_scalar_owner_move_retained":True,"external_before":external_before,"external_after":external_after,"headroom":32768-external_after,"changed_units":changed_units,"unit_inverse":unit_proofs,"functions_changed":list(patches),"deltas":deltas,"added_imports":added_imports,"native_executed":False,"runtime_qualified":False,"full_pytorch_rewrite_complete":False}
put("SOURCE_PROOF.json",enc(source));put("patch/manifest.before.json",mr);put("patch/manifest.after.json",newmr)
cp=Path(q["cold_driver"]["path"]);original=bind(cp,q["cold_driver"]).decode();cold=original
edits=[["heptatorch.nograd-selfmul.source-qualified.r42.v1","heptatorch.selfmul-layout.source-qualified.r43.v1"],["heptatorch.nograd-selfmul-one-cold.r42.v1","heptatorch.selfmul-layout-one-cold.r43.v1"]]
for a,b in edits:need(cold.count(a)==1,"exact cold schema");cold=cold.replace(a,b,1)
reverse=cold
for a,b in reversed(edits):need(reverse.count(b)==1,"exact cold inverse");reverse=reverse.replace(b,a,1)
need(reverse==original,"entire original cold controller inverse");compile(cold,"cold-plan.py","exec")
coldpin=put("source-qualification-v1/cold-plan.py",cold.encode());put("source-qualification-v1/cold-derivation.json",enc({"before":pin(original.encode()),"after":pin(cold.encode()),"edits":edits,"whole_inverse":True}))
d=json.loads(json.dumps(q["cold_request"]));d.update(root=str(O),runtime={**pin(changed),**{k:parsed[k]for k in("functions","blocks","instructions")}},manifest=pin(newmr),units=42,source_external_calls=external_after)
qualified={"schema":"heptatorch.selfmul-layout.source-qualified.r43.v1","status":"PASS","source_only":True,"native_executed":False,"runtime_qualified":False,"full_pytorch_rewrite_complete":False,"accepted_inputs_unchanged":True,"source_summary":ns,"external_calls":{"parent":external_before,"union":external_after,"delta":external_after-external_before,"headroom":32768-external_after},"limits":m.LIMITS,"wholebody_inverse":True,"accepted_inputs":[{"path":p,**{k:v[k]for k in("bytes","sha256")},"identity":[v["physical"][k]for k in F]}for p,v in sorted(watch.items())]}
for p,v in watch.items():need(read(p)[1]==v,"all accepted source inputs stable")
reportpin=put("source-qualification-v1/report.json",enc(qualified));d["source_report"]={k:reportpin[k]for k in("path","bytes","sha256")};d["driver_files"]={str(cp):watch[str(cp)],coldpin["path"]:{k:coldpin[k]for k in("bytes","sha256","physical")}}
print(json.dumps({"status":"PASS_SOURCE_ONLY","runtime":pin(changed),"calls":external_after,"functions":3966,"owners_unchanged":True}),flush=True)
sys.stdin=io.StringIO(json.dumps(d));exec(compile(cold,coldpin["path"],"exec"),{"__name__":"__main__","__file__":coldpin["path"]})
for root in(B,A,O/"reverse-source"):need(members(root)==expected,"all60 unchanged after native cold")
need(sorted(p.name for p in(A/"client/heptatorch").iterdir())==sorted(q["client_modules"]),"all13 after cold")
for p,v in watch.items():need(read(p)[1]==v,"all input bytes and nine fields after cold")
put("SOURCE_AFTER_COLD.json",enc({"status":"PASS_ALL60_AND_CLIENT13_AFTER_COLD","inputs":watch,"source_proof":pin(read(O/"SOURCE_PROOF.json")[0]),"all60_membership_unchanged":True,"all_input_bytes_and_nine_physical_fields_unchanged":True}))
print(json.dumps({"status":"PASS_NATIVE_COLD_AND_FULL60_INVERSE","candidate":str(A),"files":60,"client_modules":13}),flush=True)
