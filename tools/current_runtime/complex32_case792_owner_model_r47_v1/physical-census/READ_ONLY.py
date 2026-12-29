import hashlib,json,os,re,resource,signal,stat,sys,time,types
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(15,15));resource.setrlimit(resource.RLIMIT_AS,(1073741824,1073741824));signal.alarm(60)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
seen={}
def read(q):
 p=Path(q["path"]);fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  a=os.fstat(fd);assert stat.S_ISREG(a.st_mode)and a.st_nlink==1
  with os.fdopen(fd,"rb",closefd=False)as f:b=f.read()
  z=os.fstat(fd);assert(a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(z.st_dev,z.st_ino,z.st_size,z.st_mtime_ns,z.st_ctime_ns)
 finally:os.close(fd)
 assert pin(b)=={k:q[k]for k in("bytes","sha256")};seen[str(p)]=pin(b);return b
started=time.monotonic();Q=json.load(sys.stdin);D=Path(Q["output"]);D.mkdir(parents=True,exist_ok=False)
I=json.loads(read(Q["source_index"]));mapping=json.loads(read(Q["physical_inputs"]));raws={}
for g,c in(("source82",82),("client14",14),("canonical_client14",14)):
 assert len(mapping[g])==c and set(mapping[g])==set(I[g])
 raws[g]={}
 for n,p in mapping[g].items():
  assert all(p[k]==I[g][n][k]for k in("bytes","sha256"));raws[g][n]=read(p)
M=types.ModuleType("frozen_builder");br=raws["source82"]["tools/current_runtime/build.py"];M.__file__=mapping["source82"]["tools/current_runtime/build.py"]["path"];exec(compile(br,M.__file__,"exec"),M.__dict__)
SROOT=Path(mapping["source82"]["tools/current_runtime/source/manifest.json"]["path"]).parent
by_path={mapping[g][n]["path"]:b for g in raws for n,b in raws[g].items()}
def bind(p,expected):
 b=by_path[str(p)];assert hashlib.sha256(b).hexdigest()==expected;return b
manifest=json.loads(raws["source82"]["tools/current_runtime/source/manifest.json"]);parent,units,summary=M.check_sources(manifest,SROOT,bind)
Craw=read(Q["candidate_runtime"]);C=M.parse_source(Craw);P=M.parse_source(parent)
changed={n for n in P["definitions"]if C["definitions"].get(n)!=P["definitions"][n]};added=set(C["definitions"])-set(P["definitions"]);assert len(changed)==13 and added=={"normalization_cast_complex32_leaf_r47_v1"}
owners={n:e["name"]for e,b,u in units for n in u["definitions"]if e["name"]not in M.SUPPORT}
providers={n:e["name"]for e,b,u in units for n in u["exports"]}
def body_info(b):return dict(**pin(b),blocks=len(re.findall(rb"^block ",b,re.M)),instructions=b.count(b" = "),calls=sorted({x.decode()for x in M.CALL.findall(b)}))
F={n:dict(owner=owners.get(n),original=None if n in added else body_info(P["definitions"][n]),candidate=body_info(C["definitions"][n]))for n in sorted(changed|added)}
U={}
for e,b,u in units:
 defs={n:C["definitions"].get(n,v)if e["name"]not in M.SUPPORT else v for n,v in u["definitions"].items()}
 allcalls=set().union(*[{x.decode()for x in M.CALL.findall(v)}for v in defs.values()])
 missing=allcalls-set(defs)-set(u["imports"])
 U[e["name"]]=dict(original=pin(b),definition_count=len(defs),signature_count=len(u["signatures"]),original_blocks=u["blocks"],original_instructions=u["instructions"],candidate_blocks=sum(body_info(v)["blocks"]for v in defs.values()),candidate_instructions=sum(body_info(v)["instructions"]for v in defs.values()),changed_functions=sorted(set(defs)&changed),imports=sorted(u["imports"]),missing_imports=sorted(missing),unused_original_imports=sorted(set(u["imports"])-set().union(*u["calls"].values())),source_bytes_without_helper=len(b)+sum(len(defs[n])-len(v)for n,v in u["definitions"].items()))
helper=next(iter(added));helperinfo=body_info(C["definitions"][helper]);callers=[n for n,x in U.items()if helper in x["missing_imports"]]
def acyclic(d):
 done=set()
 while len(done)<len(d):
  ready={n for n,v in d.items()if n not in done and v<=done}
  if not ready:return False
  done|=ready
 return True
placements=[]
for e,b,u in units:
 name=e["name"]
 if name in M.SUPPORT:continue
 deps={n:set(x)for n,x in summary["module_dependencies"].items()};issues=[];numbers={}
 for n,row in U.items():
  missing=set(row["missing_imports"])
  if n==name:missing.discard(helper);missing|=set(helperinfo["calls"])-set(u["definitions"])-set(u["imports"])
  for callee in missing:
   p=name if callee==helper else providers[callee]
   if p!=n:deps[n].add(p)
  signatures=row["signature_count"]+len(missing)+(1 if n==name else 0)
  instructions=row["candidate_instructions"]+(helperinfo["instructions"]if n==name else 0)
  blocks=row["candidate_blocks"]+(helperinfo["blocks"]if n==name else 0)
  if signatures>256 or instructions>8192 or blocks>2560:issues.append(dict(unit=n,signatures=signatures,instructions=instructions,blocks=blocks))
  if n==name or missing:numbers[n]=dict(signatures=signatures,instructions=instructions,blocks=blocks,added_imports=sorted(missing))
 cyclefree=acyclic(deps)
 placements.append(dict(owner=name,acyclic=cyclefree,capacity_failures=issues,feasible_without_removing_existing_imports=cyclefree and not issues,affected=numbers))
R=dict(schema="r47.complex32.readonly.physical64-layout-census.v1",status="PASS_COMPLETE_INPUT_IDENTITY_AND_LAYOUT_DIAGNOSTICS_ONLY",inputs=seen,original_summary=summary,original_limits=M.LIMITS,functions=F,units=U,new_helper=helperinfo,helper_callers=callers,helper_callees_with_provider={n:providers[n]for n in helperinfo["calls"]},placements=placements,feasible_owners=[p["owner"]for p in placements if p["feasible_without_removing_existing_imports"]],candidate_runtime=pin(Craw),no_candidate_files_written=True,source_gate_executed=False,compiler_executed=False,native_executed=False,elapsed_seconds=time.monotonic()-started,limits=dict(cpu=resource.getrlimit(resource.RLIMIT_CPU),address_space=resource.getrlimit(resource.RLIMIT_AS),wall_seconds=60))
p=D/"REPORT.json";out=enc(R)
with p.open("xb")as f:f.write(out)
assert p.read_bytes()==out
print(json.dumps(dict(status=R["status"],elapsed_seconds=R["elapsed_seconds"],report=dict(path=str(p),**pin(out)),helper_callers=callers,helper_providers=R["helper_callees_with_provider"],feasible_owners=R["feasible_owners"],changed_units={n:{k:r[k]for k in("signature_count","candidate_instructions","candidate_blocks","changed_functions","missing_imports","unused_original_imports")}for n,r in U.items()if r["changed_functions"]}),sort_keys=True),flush=True)
