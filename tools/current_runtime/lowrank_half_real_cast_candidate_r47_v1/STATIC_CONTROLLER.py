import ast,base64,hashlib,json,os,re,stat,sys,types
from pathlib import Path
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def ident(e):return {k:e[k] for k in("bytes","sha256")}
def unique(pairs):
 d={}
 for k,v in pairs:need(k not in d,"duplicate JSON key");d[k]=v
 return d
def parse(b):return json.loads(b,object_pairs_hook=unique)
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
inputs={}
def read(e):
 p=Path(PATH_RELOCATION.get(e["path"],e["path"]));need(not any(x.is_symlink() for x in(p,*p.parents)),"regular input")
 with p.open("rb") as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode),"regular source");b=f.read();z=os.fstat(f.fileno())
 need(all(getattr(a,k)==getattr(z,k)==getattr(p.stat(),k) for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable source")
 need(pin(b)==ident(e),"complete input identity "+str(p))
 if str(p) in inputs:need(inputs[str(p)]==e,"stable repeated identity")
 inputs[str(p)]=e;return b
def write(p,b):
 p=Path(p);need(not any(x.is_symlink() for x in(p,*p.parents)),"regular output");p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb") as f:f.write(b);f.flush();os.fsync(f.fileno())
 e={"path":str(p),**pin(b)};need(read(e)==b,"whole output readback");return e
need(len(sys.argv)==2,"one fixed request")
q=parse(Path(sys.argv[1]).read_bytes());need(q["schema"]=="heptatorch.lowrank-half-real-cast.request.v1","request schema")
read(q["controller"]);I=parse(read(q["parent_source_index"]));need(I["unit_count"]==64 and I["limits"]==q["limits"],"unchanged 64 units and 14 bounds")
before={}
for group in("source82","client14","canonical_client14"):
 need(len(I[group])==(82 if group=="source82" else 14),"complete source/client population")
 before[group]={}
 for name,e in I[group].items():
  p=Path(name);need(not p.is_absolute() and ".." not in p.parts,"relative member")
  before[group][name]=read(e)
src=before["source82"];prefix="tools/current_runtime/source/";rp=prefix+"runtime.hepta";mp=prefix+"manifest.json";bp="tools/current_runtime/build.py"
need(pin(src[bp])==q["builder"],"fixed typed builder");ast.parse(src[bp]);builder=types.ModuleType("fixed_graph_builder");builder.__file__=I["source82"][bp]["path"];exec(compile(src[bp],builder.__file__,"exec"),builder.__dict__)
need(builder.LIMITS==q["limits"],"unchanged builder limits")
old=builder.parse_source(src[rp]);manifest=parse(src[mp])
for k in("functions","blocks","instructions"):need(old[k]==I[k],"parent aggregate count "+k)
for n,e in q["bound_dependencies"].items():need(pin(old["definitions"][n])==ident(e),"full dependency identity "+n)
unit_definitions={}
for rel,data in src.items():
 if "/units/" not in rel or Path(rel).stem in builder.SUPPORT:continue
 parsed_unit=builder.parse_source(data,unit=True)
 for name in parsed_unit["definitions"]:
  need(name not in unit_definitions,"one full defining owner")
  unit_definitions[name]=rel
changed=dict(src);changes={};owners=set()
for n,row in q["replacements"].items():
 b=old["definitions"][n];a=row["after_utf8"].encode();owner=unit_definitions[n]
 need(b==row["before_utf8"].encode() and pin(b)==row["before"] and pin(a)==row["after"],"complete replacement endpoints "+n)
 need(owner in src and builder.parse_source(src[owner],unit=True)["definitions"][n]==b,"fixed owner body "+n)
 for p in(rp,owner):
  need(changed[p].count(b)==1,"one complete original function "+n);changed[p]=changed[p].replace(b,a,1)
 changes[n]=(b,a,owner);owners.add(owner)
need(set(changes)==set(q["expected_function_names"]) and len(changes)==15,"exact nine real-cast, four owned-graph, one half accumulation and one shared classification bodies")
new=builder.parse_source(changed[rp]);need(new["signatures"]==old["signatures"],"public runtime ABI unchanged")
need(set(new["definitions"])==set(old["definitions"]),"no missing or synthesized runtime function")
need({n for n in old["definitions"] if old["definitions"][n]!=new["definitions"][n]}==set(changes),"all unrelated whole functions unchanged")
added_imports={}
for owner in owners:
 oldunit=builder.parse_source(src[owner],unit=True)
 calls={m.decode() for m in re.findall(rb'"function"\s*:\s*"([^"]+)"',changed[owner])}
 missing=calls-set(oldunit["signatures"]);decls=[]
 for n in sorted(missing):
  need(n in old["definitions"],"existing aggregate callee")
  h=old["definitions"][n].split(b"\n",1)[0]
  decl=re.sub(rb" entry\([^\n]+\)$",b" external()",h)+b"\n"
  need(decl!=h+b"\n","existing HIA signature")
  decls.append(decl)
 if decls:
  marker=changed[owner].index(b"\nfn ")+1
  changed[owner]=changed[owner][:marker]+b"".join(decls)+changed[owner][marker:]
 added_imports[owner]=decls
 newunit=builder.parse_source(changed[owner],unit=True)
 need(newunit["exports"]==oldunit["exports"],"owner exports unchanged")
 need(all(newunit["signatures"][n]==v for n,v in oldunit["signatures"].items()),"all existing owner signatures/effects unchanged")
 need(set(newunit["imports"])-set(oldunit["imports"])==missing,"only required imports")
inverse=dict(changed)
for owner,decls in added_imports.items():
 for decl in decls:
  need(inverse[owner].count(decl)==1,"unique import inverse");inverse[owner]=inverse[owner].replace(decl,b"",1)
for b,a,owner in changes.values():
 for p in(rp,owner):need(inverse[p].count(a)==1,"unique whole inverse");inverse[p]=inverse[p].replace(a,b,1)
need(inverse==src,"complete source82 inverse before derived manifest")

need(all(builder.parse_source(changed[p],unit=True)["signatures"][n]==old["signatures"][n] for n,(_,_,p) in changes.items()),"every changed function preserves complete ABI")
for n,row in q["replacements"].items():
 f=row["before_utf8"]
 for ed in row["exact_edits"]:
  need(f.count(ed["before"])==1,"unique ordered function edit");f=f.replace(ed["before"],ed["after"],1)
 need(f==row["after_utf8"],"exact function forward")
 for ed in reversed(row["exact_edits"]):
  need(f.count(ed["after"])==1,"unique ordered function reverse");f=f.replace(ed["after"],ed["before"],1)
 need(f==row["before_utf8"],"exact function reverse")
need(q["scope"]["real_types"]==[0,4,5,6] and q["scope"]["new_source_types"]==[5,6] and q["scope"]["new_max_rank"]==4,"fixed new public route scope")
need(q["scope"]["complex_float8_tracked_cast"]=="OPEN" and q["scope"]["half_views"]=="OPEN","no unexecuted domain claim")

manifest["name"]+="_lowrank_half_real_cast_owned_graph_r47_v1"
manifest["runtime"].update(sha256=pin(changed[rp])["sha256"],**{k:new[k] for k in("functions","blocks","instructions")})
for row in manifest["units"]:row["sha256"]=pin(changed[prefix+row["path"]])["sha256"]
changed[mp]=enc(manifest)
cp=q["client_patch"];name=cp["relative_path"];cb=before["client14"][name];ca=cp["after_utf8"].encode()
need(cb==cp["before_utf8"].encode() and pin(cb)==cp["before"] and pin(ca)==cp["after"],"complete matching client endpoints")
ast.parse(ca);need(len(q["client_fragments"])==4,"preserved byte-import error, half literal admission and bounded owned-node transport")
reconstructed=ca
for f in reversed(q["client_fragments"]):
 a=f["after"].encode();b=f["before"].encode();need(reconstructed.count(a)==1,"unique client inverse fragment");reconstructed=reconstructed.replace(a,b,1)
need(reconstructed==cb,"full client inverse; no numerical client computation")
after={"source82":changed,"client14":dict(before["client14"]),"canonical_client14":dict(before["canonical_client14"])}
after["client14"][name]=ca
need(after["canonical_client14"]==before["canonical_client14"],"entire historical canonical client unchanged")
for group in("client14","canonical_client14"):
 for b in after[group].values():ast.parse(b)
out=Path(q["output"]);need(not out.exists(),"fresh separate candidate");out.mkdir(parents=True)
indices={};logical={}
for group,directory in(("source82","source82"),("client14","client14"),("canonical_client14","canonical-client14")):
 indices[group]={};logical[group]={}
 for name,b in after[group].items():
  indices[group][name]=write(out/"assembly"/directory/name,b);logical[group][name]=pin(b)
def bind(p,digest):
 b=p.read_bytes();need(hashlib.sha256(b).hexdigest()==digest,"typed complete source bind");return b
_,units,checked=builder.check_sources(manifest,out/"assembly"/"source82"/prefix,bind)
need(checked["units_planned"]==64 and checked["functions"]==I["functions"],"complete unchanged function and unit counts")
external=sum(sum(m.decode() not in u["definitions"] for m in re.findall(rb'"function"\s*:\s*"([^"]+)"',b)) for _,b,u in units)
for group in before:
 for n,e in I[group].items():need(read(e)==before[group][n],"frozen parent unchanged")
 for n,e in indices[group].items():need(read(e)==after[group][n],"complete candidate readback")
inverses={n:{"owner":o,"before":pin(b),"after":pin(a),"whole_before_base64":base64.b64encode(b).decode(),"whole_after_base64":base64.b64encode(a).decode()} for n,(b,a,o) in changes.items()}
fi=write(out/"COMPLETE_FUNCTION_FORWARD_INVERSE.json",enc(inverses))
ci=write(out/"COMPLETE_CLIENT_FORWARD_INVERSE.json",enc({"relative_path":cp["relative_path"],"before":pin(cb),"after":pin(ca),"whole_before_base64":base64.b64encode(cb).decode(),"whole_after_base64":base64.b64encode(ca).decode()}))
mi=write(out/"MANIFEST_FORWARD_INVERSE.json",enc({"before":pin(src[mp]),"after":pin(changed[mp]),"before_utf8":src[mp].decode(),"after_utf8":changed[mp].decode(),"added_imports":{o:[d.decode() for d in ds] for o,ds in added_imports.items()}}))
lf=write(out/"assembly"/"ASSEMBLED_FILES.json",enc(logical))
counts={k:new[k] for k in("functions","blocks","instructions")};counts.update(external_calls=external,unit_count=64)
index={"schema":"heptatorch.lowrank-half-real-cast.source-index.v1","status":"STATIC_CANDIDATE_ONLY","parent_index":q["parent_source_index"],**indices,"limits":q["limits"],**counts,"actual_cold":None,"actual_native":None,"actual_source":None}
ix=write(out/"STATIC_SOURCE_INDEX.json",enc(index))
report={"schema":"heptatorch.lowrank-half-real-cast.static.v1","status":"STATIC_COMPLETE_REQUIRES_ACTUAL_NATIVE_QUALIFICATION","controller":q["controller"],"parent_index":q["parent_source_index"],"parent_native":q["parent_native"],"source_index":ix,"logical_index":lf,"counts":counts,"fixed_limits":q["limits"],"changed_functions":list(changes),"unchanged_functions":len(old["definitions"])-len(changes),"changed_owners":sorted(owners),"whole_source_inverse":True,"whole_functions":fi,"whole_client":ci,"manifest_inverse":mi,"matching_client_literal_half_admission_and_preserved_integer_grad_errors":True,"owned_half_graph_scope":{"dtype":[5,6],"rank_max":4,"node_kind":[0,64162]},"canonical_client14_unchanged":True,"module_dependencies":checked["module_dependencies"],"actual_cold":False,"actual_native":False,"actual_full_SOURCE":False,"full_PyTorch_qualification":False}
rf=write(out/"REPORT.json",enc(report));hf=write(out/"HANDOFF.json",enc({**report,"report":rf}))
print(json.dumps({"status":report["status"],"source_index":ix,"report":rf,"handoff":hf,"counts":counts,"canonical_client14_unchanged":True}),flush=True)
