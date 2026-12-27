"""Compose three independently tested HIA increments without compilation."""
import ast,hashlib,itertools,json,os,pathlib,re,stat,sys,types
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
inputs={}
def read(e):
 p=pathlib.Path(e["path"]);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"regular absolute input")
 with p.open("rb")as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"single-link input");b=f.read();z=os.fstat(f.fileno())
 need(all(getattr(a,k)==getattr(z,k)==getattr(p.lstat(),k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable bytes")
 need(pin(b)=={k:e[k]for k in("bytes","sha256")},"complete pin "+str(p));inputs[str(p)]=e;return b
def mod(e,n):
 m=types.ModuleType(n);m.__file__=e["path"];sys.modules[n]=m;exec(compile(read(e),e["path"],"exec"),m.__dict__);return m
raw=sys.stdin.buffer.read();q=json.loads(raw);O=pathlib.Path(q["output"]);need(not O.exists(),"fresh isolated output");O.mkdir(parents=True)
def put(n,b):
 p=O/n;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"full output reread");return dict(path=str(p),**pin(b))
def obj(n,x):return put(n,enc(x))
put("CONTROLLER.py",sys.orig_argv[-1].encode());put("REQUEST.raw.json",raw)
def audit(event,args):
 if event in("subprocess.Popen","os.system","os.fork","os.forkpty")or event.startswith(("socket.connect","os.exec","os.spawn")):raise AssertionError("source-only")
sys.addaudithook(audit)
indices={"parent":json.loads(read(q["parent_index"]))}
for name,e in q["candidate_indices"].items():
 indices[name]=json.loads(read(e));need(indices[name]["parent_index"]==q["parent_index"],"one original parent")
groups={label:{g:{n:read(e)for n,e in I[g].items()}for g in("source82","client14","canonical_client14")}for label,I in indices.items()}
I=indices["parent"];base=groups["parent"]["source82"];P="tools/current_runtime/source/";RT=P+"runtime.hepta";MF=P+"manifest.json";BL="tools/current_runtime/build.py"
for label,g in groups.items():
 need([len(g[k])for k in("source82","client14","canonical_client14")]==[82,14,14],"complete source/client populations")
 need(indices[label]["limits"]==q["limits"]and indices[label]["unit_count"]==64,"original64/14")
 need(all(g[k]==groups["parent"][k]for k in("client14","canonical_client14")),"28 client files unchanged")
M=mod(I["source82"][BL],"fixed_combined_views_builder");need(M.LIMITS==q["limits"]and len(M.LIMITS)==14,"original builder limits")
T=mod(q["high_transform"],"high_transform");V=mod(q["high_verifier"],"high_verifier");S=json.loads(read(q["high_spec"]))
LQ=json.loads(read(q["low_request"]));need(len(LQ["replacements"])==5 and not LQ["client_fragments"],"five low functions")
FT=mod(q["f64_transform"],"f64_transform");FV=mod(q["f64_verifier"],"f64_verifier");FA=mod(q["f64_application"],"f64_application")
root=pathlib.Path(I["source82"][MF]["path"]).parent
def low(src):
 q=LQ;builder=M;rp=RT;mp=MF;prefix=P
 old=builder.parse_source(src[rp]);manifest=json.loads(src[mp])
 changed=dict(src);changes={};owners=set()
 for n,row in q["replacements"].items():
  b=old["definitions"][n];a=row["after_utf8"].encode();owner=row["owner"]
  need(b==row["before_utf8"].encode() and pin(b)==row["before"] and pin(a)==row["after"],"complete replacement endpoints "+n)
  need(owner in src and builder.parse_source(src[owner],unit=True)["definitions"][n]==b,"fixed owner body "+n)
  for p in(rp,owner):
   need(changed[p].count(b)==1,"one complete original function "+n);changed[p]=changed[p].replace(b,a,1)
  changes[n]=(b,a,owner);owners.add(owner)
 need(set(changes)==set(q["expected_function_names"]) and len(changes)==5,"exact five low F32 transpose metadata functions")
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
 manifest["name"]+="_low_f32_transpose_saved_axes_r47_v1"
 manifest["runtime"].update(sha256=pin(changed[rp])["sha256"],**{k:new[k] for k in("functions","blocks","instructions")})
 for row in manifest["units"]:row["sha256"]=pin(changed[prefix+row["path"]])["sha256"]
 changed[mp]=enc(manifest)

 full_inverse=dict(changed);full_inverse[mp]=src[mp]
 for owner,decls in added_imports.items():
  for decl in decls:
   need(full_inverse[owner].count(decl)==1,"final low import inverse");full_inverse[owner]=full_inverse[owner].replace(decl,b"",1)
 for b,a,owner in changes.values():
  for p in(rp,owner):need(full_inverse[p].count(a)==1,"final low whole inverse");full_inverse[p]=full_inverse[p].replace(a,b,1)
 need(full_inverse==src,"final low82 inverse including derived manifest")
 return changed
proofs={}
def forward(name,src):
 if name=="high":
  result=T.apply(src,S,M);proofs.setdefault("high",[]).append(V.verify(src,result,S,M));need(T.apply(result,S,M,True)==src,"high82 inverse");return result
 if name=="low":return low(src)
 result,p=FA.apply(src,M,FT,FV,root,q["limits"]);proofs.setdefault("f64",[]).append(p);need(FA.inverse(result,src,M,FT,FV,root,q["limits"])==src,"F64 complete82 inverse");return result
for name in("high","low","f64"):need(forward(name,base)==groups[name]["source82"],"whole independently executed "+name+" candidate")
old=M.parse_source(base[RT]);combined=None;orders=[]
for order in itertools.permutations(("high","low","f64")):
 src=base
 for name in order:src=forward(name,src)
 if combined is None:combined=src
 else:need(src==combined,"all six complete82 compositions identical")
 orders.append(dict(order=list(order),all82_identical=True,each_component_inverse=True))
parsed=M.parse_source(combined[RT]);changes=set(S["functions"])|set(LQ["replacements"])|{FT.NAME};need(len(changes)==8,"eight distinct existing functions")
need({n for n in old["definitions"]if old["definitions"][n]!=parsed["definitions"][n]}==changes,"only eight existing bodies")
need(set(parsed["definitions"])-set(old["definitions"])=={S["helper"]["name"]},"one helper")
need(all(parsed["signatures"][n]==v for n,v in old["signatures"].items()),"all existing ABI/effects")
owners=set(S["unit_envelopes"])|{r["owner"]for r in LQ["replacements"].values()}|{FA.OWNER}
need(len(owners)==8 and {n for n in combined if combined[n]!=base[n]}==owners|{RT,MF},"eight disjoint owners and derived aggregate/manifest")
after={"source82":combined,"client14":groups["parent"]["client14"],"canonical_client14":groups["parent"]["canonical_client14"]};written={}
for g,files in after.items():
 written[g]={}
 for n,b in files.items():
  if g!="source82":ast.parse(b,n)
  written[g][n]=put("assembly/"+g+"/"+n,b)
newroot=pathlib.Path(written["source82"][MF]["path"]).parent
def bind(p,h):
 b=p.read_bytes();need(pin(b)["sha256"]==h,"typed whole source");return b
_,units,summary=M.check_sources(json.loads(combined[MF]),newroot,bind)
ext=sum(sum(x.decode()not in u["definitions"]for x in M.CALL.findall(body))for e,b,u in units for body in u["definitions"].values())
counts={k:parsed[k]for k in("functions","blocks","instructions")};counts.update(external_calls=ext,unit_count=len(units))
need(counts==dict(functions=4444,blocks=45435,instructions=214980,external_calls=25001,unit_count=64),"exact combined counts")
idx=dict(schema="heptatorch.combined-view-f64-static.r47.v1",status="STATIC_ONLY",parent_index=q["parent_index"],components=q["candidate_indices"],limits=q["limits"],actual_cold=None,actual_native=None,actual_source=None,**written,**counts);ip=obj("STATIC_SOURCE_INDEX.json",idx)
for e in list(inputs.values()):read(e)
for g,entries in written.items():
 for n,e in entries.items():need(read(e)==after[g][n],"all110 output bytes reread")
facts=dict(status="PASS_SIX_ORDER_SOURCE_COMPOSITION_ONLY",source_index=ip,counts=counts,orders=orders,changed_functions=sorted(changes),new_helpers=[S["helper"]["name"]],changed_owners=sorted(owners),all28_clients_unchanged=True,all82_component_outputs_equal_original_candidates=True,all_original14_limits=q["limits"],compiler_executed=False,native_executed=False,full_SOURCE_admission=None,full_PyTorch_qualification=None)
pp=obj("INDEPENDENT_COMPONENT_PROOFS.json",proofs);rp=obj("REPORT.json",dict(**facts,proofs=pp,watched_inputs=inputs,module_dependencies=summary["module_dependencies"]))
hp=obj("HANDOFF.json",dict(**facts,report=rp,proofs=pp,controller=dict(path=str(O/"CONTROLLER.py"),**pin(sys.orig_argv[-1].encode())),request=dict(path=str(O/"REQUEST.raw.json"),**pin(raw))))
print(json.dumps(dict(status=facts["status"],handoff=hp,report=rp,source_index=ip,counts=counts)),flush=True)
