import json,sys,os,hashlib,stat,types,re,time
from pathlib import Path
from collections import Counter,defaultdict
root=Path(__file__).resolve().parent
basis=Path('/var/tmp/HeptaTorch-joint3892-exact-source-capsule-r36-v1/basis')
def sha(b):return hashlib.sha256(b).hexdigest()
def jb(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def save(p,b,mode=0o600):
 if not isinstance(b,bytes):b=jb(b)
 p.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
 with p.open('xb')as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
 p.chmod(mode);assert p.read_bytes()==b
def phy(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not p.is_symlink()
 return {k:str(getattr(s,k))for k in('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns','st_uid','st_gid')}
bound={}
def bind(p,expected=None):
 before=phy(p);b=p.read_bytes();assert phy(p)==before
 if expected is not None:assert sha(b)==expected,str(p)
 if p in bound:assert bound[p]['bytes']==b and bound[p]['physical']==before
 else:bound[p]={'bytes':b,'physical':before}
 return b
bp=basis/'tools/current_runtime/build.py';br=bind(bp,'7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46')
B=types.ModuleType('unchanged_original_builder');B.__file__=str(bp);exec(compile(br,str(bp),'exec'),B.__dict__)
assert B.LIMITS==DATA['limits']and len(B.LIMITS)==14
sr=basis/'tools/current_runtime/source';mr=bind(sr/'manifest.json','8d263e03c241d21e0653b1fb243bd2cf92a3a77e6f3f5cbe5358d987189b5c6e');manifest=json.loads(mr)
runtime,units,summary=B.check_sources(manifest,sr,bind)
assert sha(runtime)=='d6ef8b87520105966c4745358956ac2eea9886f7e4094ef20343428562072dbc'and summary['functions']==3847
inspector=bind(basis/'tools/stack_budget/inspect_stack.py','71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92')
by_unit={e['name']:(e,raw,p)for e,raw,p in units};core_units=[u for u in by_unit if u not in B.SUPPORT]
deps={k:set(v)for k,v in summary['module_dependencies'].items()};order=[]
while len(order)<len(units):
 ready=sorted(n for n,d in deps.items()if n not in order and d<=set(order));assert ready
 order.extend(ready)
rank={n:i for i,n in enumerate(order)}
definitions=B.parse_source(runtime)['definitions'];where={f:u for u in core_units for f in by_unit[u][2]['definitions']}
assert len(where)==len(definitions)==3847
original_where=dict(where);members={u:set(by_unit[u][2]['definitions'])for u in core_units};providers={f:u for u,(_,_,p)in by_unit.items()for f in p['exports']}
provider_bodies={f:p['definitions'][f]for _,_,p in units for f in p['exports']}
imports_bytes={}
for f,body in provider_bodies.items():
 m=B.HEADER.match(body);assert m
 imports_bytes[f]=b'fn '+m[1]+b'('+m[2]+b') -> ('+m[3]+b') effects('+m[4]+b') external()\n'
out={f:Counter(x.decode()for x in B.CALL.findall(b))for f,b in definitions.items()}
for u in B.SUPPORT:
 _,_,p=by_unit[u];out['@'+u]=Counter(x.decode()for body in p['definitions'].values()for x in B.CALL.findall(body)if x.decode()in p['imports'])
 for f in p['imports']:out['@'+u].setdefault(f,0)
incoming=defaultdict(Counter)
for f,cc in out.items():
 for g,w in cc.items():incoming[g][f]+=w
def loc(f,assign=None):
 if assign and f in assign:return assign[f]
 return where[f]if f in where else (f[1:]if f.startswith('@')else providers[f])
def cost():
 return sum(w for f,cc in out.items()for g,w in cc.items()if loc(f)!=loc(g))
before_calls=cost();assert before_calls==32707,before_calls
stats={f:{'instructions':b.count(b' = '),'blocks':len(re.findall(rb'^block ',b,re.M)),'bytes':len(b)}for f,b in definitions.items()}
headers={u:raw[:raw.index(b'\n')+1]for u,(_,raw,_)in by_unit.items()}
def metrics(u,local):
 ext=set()
 for f in local:ext.update(out[f])
 ext-=local
 return {'functions':len(local)+len(ext),'definitions':len(local),'imports':len(ext),'blocks':sum(stats[f]['blocks']for f in local),'instructions':sum(stats[f]['instructions']for f in local),'source_bytes':len(headers[u])+len(b'exports('+b','.join(f.encode()for f in sorted(local))+b')\n')+sum(len(imports_bytes[f])for f in ext)+sum(stats[f]['bytes']for f in local)}
def legal_metrics(m):
 return m['definitions']>0 and all(m[k]<=B.LIMITS[k]for k in('functions','blocks','instructions','source_bytes'))
def evaluate(assign):
 if not assign or any(f not in where or u not in members for f,u in assign.items()):return None
 edges=set()
 for f in assign:
  edges.update((f,g)for g in out[f]);edges.update((g,f)for g in incoming[f])
 gain=0
 for f,g in edges:
  a,b=loc(f,assign),loc(g,assign)
  if rank[b]>rank[a]:return None
  gain+=out[f][g]*(int(loc(f)!=loc(g))-int(a!=b))
 if gain<=0:return None
 affected=set(assign.values())|{where[f]for f in assign};new={u:set(members[u])for u in affected}
 for f,u in assign.items():new[where[f]].remove(f);new[u].add(f)
 mm={u:metrics(u,fs)for u,fs in new.items()}
 if not all(legal_metrics(m)for m in mm.values()):return None
 return gain,new,mm
moves=[];calls=before_calls;start=time.monotonic();deadline=start+420;target=4096
def apply(assign,result,kind):
 global calls
 gain,new,mm=result;records=[{'name':f,'from':where[f],'to':u,'body_sha256':sha(definitions[f])}for f,u in sorted(assign.items())]
 for u,fs in new.items():members[u]=fs
 for f,u in assign.items():where[f]=u
 calls-=gain;moves.append({'kind':kind,'gain':gain,'calls_after':calls,'functions':records})
def candidates(f):
 return sorted(({loc(g)for g in out[f]}|{loc(g)for g in incoming[f]})&set(core_units),key=lambda u:(rank[u],u))
seeds=sorted(definitions,key=lambda f:(-sum(out[f].values())-sum(incoming[f].values()),f))
for passno in range(24):
 changed=0
 for f in seeds:
  if 32768-calls>=target or time.monotonic()>deadline:break
  best=None;assignment=None
  for u in candidates(f):
   if u==where[f]:continue
   result=evaluate({f:u})
   if result and(best is None or result[0]>best[0]):best=result;assignment={f:u}
  if best is not None:apply(assignment,best,'single-function');changed+=1
 assert cost()==calls
 print(json.dumps({'phase':'single','pass':passno,'moves':changed,'calls':calls,'headroom':32768-calls,'seconds':time.monotonic()-start}),flush=True)
 if not changed or 32768-calls>=target or time.monotonic()>deadline:break
def closure(f,u):
 direction=-1 if rank[u]<rank[where[f]]else 1;group={f};pending=[f]
 while pending:
  x=pending.pop();neighbors=out[x]if direction<0 else incoming[x]
  for y in neighbors:
   yu=loc(y)
   needed=rank[yu]>rank[u]if direction<0 else rank[yu]<rank[u]
   if not needed or y in group:continue
   if y not in where:return None
   group.add(y);pending.append(y)
   if len(group)>32:return None
 return {x:u for x in group if where[x]!=u}
for roundno in range(64):
 if 32768-calls>=target or time.monotonic()>deadline:break
 best=None;assignment=None
 hot=sorted(definitions,key=lambda f:(-sum(w for g,w in out[f].items()if loc(g)!=where[f])-sum(w for g,w in incoming[f].items()if loc(g)!=where[f]),f))[:384]
 for f in hot:
  if time.monotonic()>deadline:break
  for u in candidates(f):
   if u==where[f]:continue
   assign=closure(f,u)
   if not assign or len(assign)<2:continue
   result=evaluate(assign)
   if result and(best is None or(result[0],-len(assign))>(best[0],-len(assignment))):best=result;assignment=assign
 if best is None:break
 apply(assignment,best,'closure-group');assert cost()==calls
 print(json.dumps({'phase':'closure','round':roundno,'functions':len(assignment),'gain':best[0],'calls':calls,'headroom':32768-calls,'seconds':time.monotonic()-start}),flush=True)
assert calls==cost()and calls<before_calls
candidate=root/'candidate';source=candidate/'tools/current_runtime/source'
save(candidate/'tools/current_runtime/build.py',br);save(candidate/'tools/stack_budget/inspect_stack.py',inspector)
save(source/'runtime.hepta',runtime);save(root/'before-manifest.json',mr)
new_manifest=json.loads(mr);new_manifest['name']+='-whole-function-call-partition-r36-v1';new_manifest.pop('expected_native_sha256',None)
unit_records=[];inverse=[];changed_units=[]
for entry in new_manifest['units']:
 u=entry['name'];old_e,old_raw,old_p=by_unit[u]
 if u in B.SUPPORT:raw=old_raw
 else:
  ordered=[f for f in old_p['definitions']if where[f]==u]+sorted(f for f in members[u]if original_where[f]!=u)
  assert set(ordered)==members[u]
  ext=set().union(*(set(out[f])for f in ordered))-set(ordered)
  raw=headers[u]+b'exports('+b','.join(f.encode()for f in ordered)+b')\n'+b''.join(imports_bytes[f]for f in sorted(ext))+b''.join(definitions[f]for f in ordered)
  p=B.parse_source(raw,unit=True);assert p['definitions']=={f:definitions[f]for f in ordered}
  first=next(iter(old_p['definitions'].values()));prefix=old_raw[:old_raw.index(first)]
  reconstructed=prefix+b''.join(definitions[f]for f in old_p['definitions']);assert reconstructed==old_raw
  rel='inverse-prefixes/'+u+'.bin';save(root/rel,prefix)
  inverse.append({'unit':u,'original_sha256':sha(old_raw),'prefix':rel,'function_order':list(old_p['definitions']),'exact_inverse_verified':True})
 if raw!=old_raw:changed_units.append(u);entry.pop('expected_object_sha256',None)
 entry['sha256']=sha(raw);save(source/entry['path'],raw)
 unit_records.append({'name':u,'before_sha256':sha(old_raw),'after_sha256':sha(raw),'changed':raw!=old_raw,'before':{'functions':len(old_p['signatures']),'definitions':len(old_p['definitions']),'imports':len(old_p['imports']),'blocks':old_p['blocks'],'instructions':old_p['instructions'],'source_bytes':len(old_raw)},'after':metrics(u,members[u])if u in members else None})
new_mr=jb(new_manifest);save(source/'manifest.json',new_mr)
r2,u2,s2=B.check_sources(new_manifest,source,bind);assert r2==runtime and s2['complete_core_bodies_matched']==3847
all_after={f:b for e,_,p in u2 if e['name']not in B.SUPPORT for f,b in p['definitions'].items()};assert all_after==definitions
for rec in inverse:
 raw=(root/rec['prefix']).read_bytes()+b''.join(all_after[f]for f in rec['function_order'])
 assert sha(raw)==rec['original_sha256']
for p,r in bound.items():assert phy(p)==r['physical']and p.read_bytes()==r['bytes'],str(p)
save(root/'moves.json',moves);save(root/'inverse.json',inverse);save(root/'units.json',unit_records)
report={'schema':'heptatorch.whole-function-call-partition.v1','status':'PASS_SOURCE_PARTITION_NATIVE_NOT_RUN','basis':str(basis),'candidate':str(candidate),'runtime':{'bytes':len(runtime),'sha256':sha(runtime)},'manifest':{'bytes':len(new_mr),'sha256':sha(new_mr),'path':str(source/'manifest.json')},'all3847_core_bodies_unchanged':True,'all29_original_core_unit_bytes_recovered_by_inverse':True,'support_units_byte_identical':True,'all14_limits_unchanged':True,'limits':B.LIMITS,'calls_before':before_calls,'calls_after':calls,'call_headroom':32768-calls,'call_reduction':before_calls-calls,'placement_changes':sum(where[f]!=original_where[f]for f in where),'accepted_moves':len(moves),'changed_units':changed_units,'all_sources_bytes_and_physical_unchanged':True,'module_dependencies':s2['module_dependencies'],'fixed_topological_order':order,'elapsed_seconds':time.monotonic()-start,'search_exhaustiveness_claimed':False,'native_execution':False,'source33_original35_default_promoted':False,'full_PyTorch_rewrite_complete':False}
save(root/'report.json',report);print(json.dumps(report,sort_keys=True),flush=True)
