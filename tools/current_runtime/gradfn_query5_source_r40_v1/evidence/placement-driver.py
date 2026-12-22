import collections,difflib,hashlib,heapq,importlib.util,json,os,re,stat,sys,time,traceback
from pathlib import Path
if not(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode):raise SystemExit("isolated unoptimized execution")
q=json.load(sys.stdin);R=Path(q["basis"]);B=R/"tools/current_runtime/source";O=Path(q["root"])
if O.exists()or any(p.is_symlink()for p in(O,*O.parents)):raise ValueError("fresh non-symlink output")
P=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watched={};outputs={}
def need(x,m):
 if not x:raise AssertionError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def js(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def ph(p):return{k:str(getattr(p.stat(),k))for k in P}
def read(p,expected=None):
 p=Path(p);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"absolute non-symlink source")
 before=ph(p);st=p.stat();need(stat.S_ISREG(st.st_mode)and st.st_nlink==1,"single regular file")
 raw=p.read_bytes();need(ph(p)==before,"source identity changed")
 row={"bytes":len(raw),"sha256":sha(raw),"physical":before}
 if expected is not None:
  if isinstance(expected,str):need(row["sha256"]==expected,"whole source hash "+str(p))
  else:
   for k in("bytes","sha256","physical"):
    if k in expected:need(row[k]==expected[k],"exact source "+k+" "+str(p))
 need(str(p)not in watched or watched[str(p)]==row,"source changed between reads");watched[str(p)]=row;return raw
def put(p,b):
 p=O/p;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:need(f.write(b)==len(b),"full write");f.flush();os.fsync(f.fileno())
 p.chmod(0o600);need(p.read_bytes()==b,"full readback");row={"path":str(p),"bytes":len(b),"sha256":sha(b),"physical":ph(p)};outputs[str(p)]={k:v for k,v in row.items()if k!="path"};return row
def function_dag(mapping):
 waiting={n:len(set(cs))for n,cs in mapping.items()};incoming2={n:set()for n in mapping}
 for n,cs in mapping.items():
  for t in cs:need(t in mapping,"every scoped target declared");incoming2[t].add(n)
 ready=[n for n,k in waiting.items()if not k];heapq.heapify(ready);order=[]
 while ready:
  n=heapq.heappop(ready);order.append(n)
  for p in sorted(incoming2[n]):
   waiting[p]-=1
   if waiting[p]==0:heapq.heappush(ready,p)
 need(len(order)==len(mapping),"scoped function call cycle")
 return order
O.mkdir(mode=0o700);os.umask(0o077)
try:
 put("run.py",q["script"].encode());put("request.json",js(q))
 er=q["engine_original"].encode();need(len(er)==48903 and sha(er)=="6b3bed9934c6f4b13699a450b8307570a47236db0fd3f0ab2d3b9ba1653dc6f7","exact original scoped placement engine")
 put("original-placement-driver.py",er);put("placement-driver.patch","".join(difflib.unified_diff(er.decode().splitlines(True),q["script"].splitlines(True),fromfile="original/integration-placement-v5.py",tofile="query5/placement.py")).encode())
 srraw=read(q["source_report"]["path"],q["source_report"]);sr=json.loads(srraw)
 need(sr["status"]=="PASS_SOURCE_AND_ISOLATED_COMPILE" and sr["functions_before"]==3941 and sr["functions_after"]==3941 and sr["unchanged_complete_functions"]==3933 and sr["callsite_delta"]==18 and not sr["runtime_executed"] and not sr["joint_placement_qualified"],"exact query5 source-only contract")
 put("originals/query5-source-report.json",srraw)
 br=read(R/"tools/current_runtime/build.py",q["builder"])
 bp=O/"candidate/tools/current_runtime/build.py";put("candidate/tools/current_runtime/build.py",br);spec=importlib.util.spec_from_file_location("fixed_query5_builder",bp);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
 need(m.LIMITS==q["limits"]==sr["all14_limits"],"fourteen unchanged fixed limits")
 mr=read(B/"manifest.json",q["basis_manifest"]);manifest=json.loads(mr,object_pairs_hook=m.unique_object)
 raw,units,base_summary=m.check_sources(manifest,B,read)
 need(len(raw)==q["basis_runtime"]["bytes"] and sha(raw)==q["basis_runtime"]["sha256"] and len(units)==41 and base_summary["functions"]==3941,"exact qualified41 source")
 put("inverse-parent/manifest.json",mr);put("inverse-parent/runtime.hepta",raw)
 old=m.parse_source(raw);fs=old["definitions"]
 candidate=read(q["aggregate"]["path"],q["aggregate"]);need(sr["runtime"]==q["aggregate"],"stage runtime identity")
 cp=m.parse_source(candidate);nf=cp["definitions"];need(set(nf)==set(fs)and cp["signatures"]==old["signatures"],"same whole-function population and signatures")
 changed=sr["changed_functions"];need(set(changed)==set(q["changed_names"])and len(changed)==8,"exact eight changed bodies")
 inverse=candidate
 for n,rows in changed.items():
  a=read(rows["old"]["path"],rows["old"]);b=read(rows["new"]["path"],rows["new"])
  need(a==fs[n]and b==nf[n]and inverse.count(b)==1,"stage old/new exact whole bodies");inverse=inverse.replace(b,a,1)
  put("source-delta/old/"+n+".hepta",a);put("source-delta/new/"+n+".hepta",b)
 need(inverse==raw,"full aggregate inverse to qualified41")
 need(all((fs[n]!=nf[n])==(n in changed)for n in nf),"only eight functions changed")
 put("source-delta/inverse-runtime.hepta",inverse);put("source-delta/literal-edits.json",read(sr["literal_inverse"]["path"],sr["literal_inverse"]));put("ABI.json",read(sr["ABI"]["path"],sr["ABI"]))
 for n,body in nf.items():
  h=m.HEADER.match(body);entry=h[5][6:-1];ma=re.search(rb"^block "+re.escape(entry)+rb"\(([^\n]*)\)$",body,re.M);need(ma is not None and ma[1]==h[2],"exact entry names/types "+n)
  ssa=[]
  for line in body.decode().splitlines():
   if line.startswith("block "):part=line[line.index("(")+1:-1]
   elif " = "in line:part=line.split(" = ",1)[0]
   else:continue
   ssa.extend(re.findall(r"\b([A-Za-z_][A-Za-z_0-9]*):[A-Za-z_][A-Za-z_0-9]*",part))
  need(len(ssa)==len(set(ssa)),"all SSA names unique "+n)
 original={e["name"]:(e,ur,u)for e,ur,u in units};names=[e["name"]for e,ur,u in units];records={};ownership={};provider={};headers={};orders={}
 core_owner={n:e["name"]for e,ur,u in units if e["name"]not in m.SUPPORT for n in u["definitions"]}
 need(set(core_owner)==set(nf),"complete current41 core ownership")
 initial_ownership=dict(core_owner);added=[];inp={"seed_moves":[]}
 for e,ur,u in units:
  unit=e["name"];orders[unit]=list(u["definitions"]);put(Path("inverse-parent")/e["path"],ur)
  for n in u["exports"]:
   need(n not in provider,"unique public export")
   provider[n]=("@"+unit+":"+n)if unit in m.SUPPORT else n
   body=u["definitions"][n]if unit in m.SUPPORT else nf[n];ma=m.HEADER.match(body);headers[n]=body[:ma.start(5)]+b"external()"+body[ma.end(5):ma.end()]
  for n,body in u["definitions"].items():
   key=("@"+unit+":"+n)if unit in m.SUPPORT else n
   need(key not in records,"unique scoped definition")
   records[key]={"name":n,"body":body if unit in m.SUPPORT else nf[n],"support":unit in m.SUPPORT,"origin":unit};ownership[key]=unit
 need(set(nf)<=set(provider)and len(records)==3969,"all core exports and scoped support records")
 def resolve(origin,target):
  if origin in m.SUPPORT and target in original[origin][2]["definitions"]:return"@"+origin+":"+target
  need(target in provider,"declared global target "+target);return provider[target]
 calls={f:collections.Counter(resolve(row["origin"],x.decode())for x in m.CALL.findall(row["body"]))for f,row in records.items()}
 incoming={f:collections.Counter()for f in records}
 for f,cs in calls.items():
  for t,k in cs.items():incoming[t][f]+=k
 fn_order=function_dag(calls);node_count=len(fn_order);edge_count=sum(map(len,calls.values()));need(node_count==3969,"complete new scoped function DAG")
 baseline_calls=sum(1 for e,ur,u in units for body in u["definitions"].values()for t in m.CALL.findall(body)if t.decode()not in u["definitions"]);need(baseline_calls==32768,"qualified41 actual source-inclusive call census")
 def total():return sum(k for f,cs in calls.items()for t,k in cs.items()if ownership[f]!=ownership[t])
 initial_calls=total();metrics={f:(row["body"].count(b" = "),len(re.findall(rb"^block ",row["body"],re.M)),len(row["body"]))for f,row in records.items()}
 spare="gradfn_query5_partition_r40_v1";need(spare not in names,"new isolated partition unit");names.insert(-1,spare);orders[spare]=[]
 unit_defs={u:{f for f,v in ownership.items()if v==u}for u in names}
 edges=collections.Counter();extra=collections.defaultdict(set)
 for f,cs in calls.items():
  for t,k in cs.items():
   if ownership[f]!=ownership[t]:edges[ownership[f],ownership[t]]+=k
 preserved_unused={}
 for u in original:
  actual={t.decode()for body in original[u][2]["definitions"].values()for t in m.CALL.findall(body)}
  preserved_unused[u]=sorted(set(original[u][2]["imports"])-actual)
  for imported in preserved_unused[u]:
   target=provider[imported];extra[target].add(u)
   if u!=ownership[target]:edges[u,ownership[target]]+=1
 def acyclic():
  deps={u:set()for u in names}
  for(a,b),k in edges.items():
   if k>0:deps[a].add(b)
  resolved=set()
  while len(resolved)<len(names):
   ready={u for u,ds in deps.items()if u not in resolved and ds<=resolved}
   if not ready:return False
   resolved|=ready
  return True
 put("initial-graph.json",js({"calls":initial_calls,"baseline_calls":baseline_calls,"acyclic":acyclic(),"function_nodes":node_count,"function_edges":edge_count,"dependencies":{u:sorted(b for(a,b),k in edges.items()if a==u and k>0)for u in names},"unused_imports":preserved_unused,"seed_placement":core_owner}))
 print(json.dumps({"initial_support_correct_graph":{"calls":initial_calls,"baseline_calls":baseline_calls,"acyclic":acyclic(),"functions":len(nf),"units":len(units),"support_scoped_records":sum(r["support"]for r in records.values()),"preserved_unused_imports":sum(map(len,preserved_unused.values()))}},sort_keys=True),flush=True)
 def stats_reference(u):
  if not unit_defs[u]:return{"instructions":0,"blocks":0,"source_bytes":0,"functions":0,"imports":[],"locals":[]}
  if u in m.SUPPORT:
   e,b,p=original[u];return{"instructions":p["instructions"],"blocks":p["blocks"],"source_bytes":len(b),"functions":len(p["signatures"]),"imports":list(p["imports"]),"locals":list(p["definitions"])}
  keys=unit_defs[u];local=[f for f in orders[u]if f in keys];local +=[f for f in nf if f in keys and f not in local]
  required={records[t]["name"]for f in keys for t in calls[f]if ownership[t]!=u}
  required|={records[t]["name"]for t,users in extra.items()if u in users and ownership[t]!=u}
  prev=list(original[u][2]["imports"])if u in original else []
  imports=[n for n in prev if n in required]+sorted(required-set(prev))
  first=original[u][1].split(b"\n",1)[0]+b"\n"if u in original else b"hia-asm.v1 hepta.hia.program.v8 "+u.encode()+b"\n"
  byte_count=len(first)+len(b"exports("+",".join(local).encode()+b")\n")+sum(len(headers[n])for n in imports)+sum(metrics[f][2]for f in keys)
  return{"instructions":sum(metrics[f][0]for f in keys),"blocks":sum(metrics[f][1]for f in keys),"source_bytes":byte_count,"functions":len(keys)+len(imports),"imports":imports,"locals":local}
 definition_rank={n:i for i,n in enumerate(nf)};unit_stat_basis={}
 def stats(u):
  if not unit_defs[u]:return{"instructions":0,"blocks":0,"source_bytes":0,"functions":0,"imports":[],"locals":[]}
  if u in m.SUPPORT:
   e,b,p=original[u];return{"instructions":p["instructions"],"blocks":p["blocks"],"source_bytes":len(b),"functions":len(p["signatures"]),"imports":list(p["imports"]),"locals":list(p["definitions"])}
  keys=unit_defs[u]
  if u not in unit_stat_basis:
   frozen=frozenset(keys);target_counts=collections.Counter()
   for f in frozen:target_counts.update(calls[f])
   unit_stat_basis[u]=(frozen,target_counts,tuple(sum(metrics[f][j]for f in frozen)for j in range(3)))
  frozen,target_counts,sums=unit_stat_basis[u];removed=frozen-keys;added=keys-frozen;counter=target_counts.copy()
  for f in removed:counter.subtract(calls[f])
  for f in added:counter.update(calls[f])
  need(all(k>=0 for k in counter.values()),"nonnegative complete source target counts")
  local=[f for f in orders[u]if f in keys];present=set(local);local+=sorted(keys-present,key=definition_rank.__getitem__)
  required={records[t]["name"]for t,k in counter.items()if k and ownership[t]!=u}
  required|={records[t]["name"]for t,users in extra.items()if u in users and ownership[t]!=u}
  prev=list(original[u][2]["imports"])if u in original else []
  imports=[n for n in prev if n in required]+sorted(required-set(prev))
  first=original[u][1].split(b"\n",1)[0]+b"\n"if u in original else b"hia-asm.v1 hepta.hia.program.v8 "+u.encode()+b"\n"
  measured=tuple(sums[j]-sum(metrics[f][j]for f in removed)+sum(metrics[f][j]for f in added)for j in range(3))
  byte_count=len(first)+len(b"exports("+",".join(local).encode()+b")\n")+sum(len(headers[n])for n in imports)+measured[2]
  return{"instructions":measured[0],"blocks":measured[1],"source_bytes":byte_count,"functions":len(keys)+len(imports),"imports":imports,"locals":local}
 def overflow(st):return sum(max(st[k]-m.LIMITS[k],0)*w for k,w in(("functions",100000),("instructions",100),("blocks",100),("source_bytes",1)))
 current={u:stats(u)for u in names};initial_stats={u:{k:v for k,v in st.items()if k not in("locals","imports")}for u,st in current.items()}
 need(all(st==stats_reference(u)for u,st in current.items()),"accelerated initial metrics equal original function")
 def change_for(f,old,dest):
  change=collections.Counter()
  def shift(a,b,k,x,y):
   if a!=b:change[a,b]-=k
   if x!=y:change[x,y]+=k
  for t,k in calls[f].items():
   if t!=f:shift(old,ownership[t],k,dest,ownership[t])
  for t,k in incoming[f].items():
   if t!=f:shift(ownership[t],old,k,ownership[t],dest)
  for u in extra[f]:shift(u,old,1,u,dest)
  return change
 def try_move(f,dest):
  old=ownership[f];change=change_for(f,old,dest);edges.update(change);ownership[f]=dest;unit_defs[old].remove(f);unit_defs[dest].add(f)
  a,b=stats(old),stats(dest);ok=acyclic()
  unit_defs[dest].remove(f);unit_defs[old].add(f);ownership[f]=old;edges.subtract(change)
  return ok,a,b,change
 moves=list(inp["seed_moves"]);started=time.monotonic();rejected=collections.Counter()
 def commit_move(f,dest,a,b,change,reason):
  old=ownership[f];before=total();edges.update(change);ownership[f]=dest;unit_defs[old].remove(f);unit_defs[dest].add(f);current[old]=a;current[dest]=b
  need(a==stats_reference(old)and b==stats_reference(dest),"accepted single move exact original metrics");need(acyclic(),"accepted graph cycle");now=total();row={"function":f,"from":old,"to":dest,"reason":reason,"external_calls_before":before,"external_calls_after":now,"old_unit_functions":a["functions"],"new_unit_functions":b["functions"]};moves.append(row);print(json.dumps({"accepted_move":row},sort_keys=True),flush=True)
 # Replay only the recorded, fully checked v1 moves; keep that failed attempt immutable.
 for row in q.get("resume_moves",[]):
  fs2=row.get("functions",[row.get("function")]);olds=row["from"]if isinstance(row["from"],list)else[row["from"]];dests=row["to"]if isinstance(row["to"],list)else[row["to"]]
  need(len(fs2)==len(olds)==len(dests)and all(f in records and not records[f]["support"]and ownership[f]==u for f,u in zip(fs2,olds)),"exact recorded move parent")
  destmap=dict(zip(fs2,dests));affected={(f,t)for f in fs2 for t in calls[f]}|{(t,f)for f in fs2 for t in incoming[f]};change=collections.Counter()
  for a,b in affected:
   k=calls[a][b];u,v=ownership[a],ownership[b];x,y=destmap.get(a,u),destmap.get(b,v)
   if u!=v:change[u,v]-=k
   if x!=y:change[x,y]+=k
  for f in fs2:
   for u in extra[f]:
    if u!=ownership[f]:change[u,ownership[f]]-=1
    if u!=destmap[f]:change[u,destmap[f]]+=1
  edges.update(change)
  for f,u,v in zip(fs2,olds,dests):unit_defs[u].remove(f);unit_defs[v].add(f);ownership[f]=v
  for u in set(olds+dests):current[u]=stats(u)
  need(acyclic()and total()==row["external_calls_after"],"recorded move full DAG and support-inclusive count")
  moves.append({**row,"replayed_exact_original_move":True})
 if q.get("resume_moves"):need(total()==q["resume_calls"]and not any(overflow(st)for st in current.values())and all(st==stats_reference(u)for u,st in current.items()),"fixed actual prior terminal placement with exact original metrics")
 # Complete finite search graph for independent in-memory placement proposals.
 bridge_keys=list(records);bridge_index={f:i for i,f in enumerate(bridge_keys)};bridge_unit_index={u:i for i,u in enumerate(names)}
 bridge_functions=[]
 for f in bridge_keys:
  row=records[f];header=headers.get(row["name"],b"");cross=any(ownership[t]!=ownership[f]for t in incoming[f])
  need(not cross or len(header)>0,"every cross-unit callee header retained")
  bridge_functions.append([metrics[f][0],metrics[f][1],metrics[f][2],len(header),len(row["name"]),int(row["support"]),bridge_unit_index[ownership[f]],[[bridge_index[t],k]for t,k in calls[f].items()]])
 bridge_units=[]
 for u in names:
  first=original[u][1].split(b"\n",1)[0]+b"\n"if u in original else b"hia-asm.v1 hepta.hia.program.v8 "+u.encode()+b"\n"
  st=current[u];bridge_units.append([u,int(u in m.SUPPORT),len(first),st["instructions"],st["blocks"],st["source_bytes"],st["functions"]])
 bridge_raw=json.dumps({"schema":"heptatorch.complete-fixed-placement-search-graph.r40.v1","aggregate":q["aggregate"],"seed":q["seed"],"functions":bridge_functions,"names":bridge_keys,"units":bridge_units,"extra_imports":[[bridge_index[f],[bridge_unit_index[u]for u in users]]for f,users in extra.items()if users],"limits":m.LIMITS,"initial_calls":total(),"scoped_functions":3969,"distinct_call_edges":sum(map(len,calls.values())),"module_acyclic":acyclic()},separators=(",",":"),sort_keys=True,allow_nan=False).encode()
 bridge_parts=[]
 for off in range(0,len(bridge_raw),60000):
  path="search-bridge/part-"+str(len(bridge_parts)+1).zfill(3)+".txt";pin=put(path,bridge_raw[off:off+60000]);bridge_parts.append({k:v for k,v in pin.items()if k!="physical"})
 bridge_pin=put("search-bridge/index.json",js({"schema":"heptatorch.complete-fixed-placement-search-graph-index.r40.v1","bytes":len(bridge_raw),"sha256":sha(bridge_raw),"parts":bridge_parts,"frozen_source_body_changes":0}))
 print(json.dumps({"fixed_search_graph":{"bytes":len(bridge_raw),"sha256":sha(bridge_raw),"parts":len(bridge_parts),"index":{k:v for k,v in bridge_pin.items()if k!="physical"}}},sort_keys=True),flush=True)
 def group_trial(group,dest):
  group={f for f in group if ownership[f]!=dest}
  need(all(f in records and not records[f]["support"]for f in group),"whole core group")
  if not group:return None
  srcs={ownership[f]for f in group}
  if any(unit_defs[u]<=group and preserved_unused.get(u)for u in srcs):return None
  oldmap={f:ownership[f]for f in group};affected={(f,t)for f in group for t in calls[f]}|{(t,f)for f in group for t in incoming[f]};change=collections.Counter();delta=0
  for a,b in affected:
   k=calls[a][b];u,v=ownership[a],ownership[b];x=dest if a in group else u;y=dest if b in group else v
   delta+=k*(int(x!=y)-int(u!=v))
   if u!=v:change[u,v]-=k
   if x!=y:change[x,y]+=k
  for f in group:
   for u in extra[f]:
    if u!=ownership[f]:change[u,ownership[f]]-=1
    if u!=dest:change[u,dest]+=1
  edges.update(change)
  for f,u in oldmap.items():unit_defs[u].remove(f);unit_defs[dest].add(f);ownership[f]=dest
  try:
   sts={u:stats(u)for u in srcs|{dest}};valid_caps=not any(overflow(st)for st in sts.values());valid_dag=acyclic();component=set()
   if not valid_dag:
    deps={u:set()for u in names}
    for(a,b),k in edges.items():
     if k>0:deps[a].add(b)
    def accessible(graph,v):
     found=set();stack=[v]
     while stack:
      u=stack.pop()
      for t in graph[u]:
       if t not in found:found.add(t);stack.append(t)
     return found
    reverse_deps={u:set()for u in names}
    for u,targets in deps.items():
     for t in targets:reverse_deps[t].add(u)
    component=(accessible(deps,dest)&accessible(reverse_deps,dest))|{dest}
   return{"group":group,"dest":dest,"oldmap":oldmap,"change":change,"delta":delta,"stats":sts,"caps":valid_caps,"dag":valid_dag,"component":component}
  finally:
   for f,u in oldmap.items():unit_defs[dest].remove(f);unit_defs[u].add(f);ownership[f]=u
   edges.subtract(change)
 def group_commit(trial,reason):
  before=total();group=trial["group"];dest=trial["dest"];oldmap=trial["oldmap"];need(trial["caps"]and trial["dag"]and trial["delta"]<0,"strict admissible whole group")
  edges.update(trial["change"])
  for f,u in oldmap.items():unit_defs[u].remove(f);unit_defs[dest].add(f);ownership[f]=dest
  for u,st in trial["stats"].items():current[u]=st
  need(all(st==stats_reference(u)for u,st in trial["stats"].items()),"accepted group exact original metrics")
  need(acyclic()and not any(overflow(st)for st in current.values())and total()==before+trial["delta"],"committed exact group DAG capacity and call census")
  row={"functions":sorted(group),"from":[oldmap[f]for f in sorted(group)],"to":[dest for f in sorted(group)],"reason":reason,"external_calls_before":before,"external_calls_after":total(),"external_calls_removed":-trial["delta"],"whole_function_bodies_unchanged":True}
  moves.append(row);print(json.dumps({"accepted_group":row},sort_keys=True),flush=True)
  put("search-progress-"+str(len(moves)).zfill(3)+".json",js({"calls":total(),"moves":moves,"ownership":{f:u for f,u in ownership.items()if not records[f]["support"]},"unit_stats":{u:{k:v for k,v in st.items()if k not in("locals","imports")}for u,st in current.items()}}))
 # Repair the recorded module SCC using complete groups, preserving every import.
 if not acyclic():
  def components_now():
   deps={u:set()for u in names}
   for(a,b),k in edges.items():
    if k>0:deps[a].add(b)
   ix={};low={};stack=[];active=set();result=[];serial=[0]
   def walk(v):
    ix[v]=low[v]=serial[0];serial[0]+=1;stack.append(v);active.add(v)
    for w in deps[v]:
     if w not in ix:walk(w);low[v]=min(low[v],low[w])
     elif w in active:low[v]=min(low[v],ix[w])
    if low[v]==ix[v]:
     found=[]
     while True:
      w=stack.pop();active.remove(w);found.append(w)
      if w==v:break
     if len(found)>1:result.append(set(found))
   for u in names:
    if u not in ix:walk(u)
   return result
  components=components_now();before_overflow=sum(overflow(st)for st in current.values())
  original_provider={n:u for u,(_,_,p)in original.items()for n in p["exports"]}
  original_edges={(u,original_provider[n])for u,(_,_,p)in original.items()for n in p["imports"]}
  cycle_edges=[(u,v)for(u,v),k in edges.items()if k>0 and any(u in c and v in c for c in components)]
  cycle_edges.sort(key=lambda edge:(edge in original_edges,edges[edge],edge))
  seeds=[];cycle_details=[]
  for u,v in cycle_edges:
   callers={f for f in unit_defs[u]if not records[f]["support"]and any(ownership[t]==v for t in calls[f])}
   callees={t for f in unit_defs[u]for t in calls[f]if ownership[t]==v and not records[t]["support"]}
   callees|={t for t,users in extra.items()if u in users and ownership[t]==v and not records[t]["support"]}
   cycle_details.append({"from":u,"to":v,"count":edges[u,v],"new_module_edge":(u,v)not in original_edges,"callers":sorted(callers),"callees":sorted(callees)})
   for label,group in(("callers",callers),("callees",callees)):
    if group:seeds.append((u+"->"+v+":"+label,group,[u,v]))
  seeds.append(("all_six_new_history_helpers",set(added),[]))
  for c in components:
   for f in sorted({f for u in c for f in unit_defs[u]if not records[f]["support"]}):
    for t in calls[f]:
     if ownership[t]in c and ownership[t]!=ownership[f]and not records[t]["support"]:seeds.append(("pair:"+f+":"+t,{f,t},[ownership[f],ownership[t]]))
  put("cycle-edge-analysis.json",js({"components":[sorted(c)for c in components],"edges":cycle_details,"original_overflow":before_overflow,"seed_groups":len(seeds),"unused_imports":{u:v for u,v in preserved_unused.items()if v}}))
  print(json.dumps({"cycle_group_initial":{"components":[sorted(c)for c in components],"introduced_edges":[x for x in cycle_details if x["new_module_edge"]],"seed_groups":len(seeds),"unused_imports":{u:v for u,v in preserved_unused.items()if v}}},sort_keys=True),flush=True)
  cycle_trials=collections.Counter();best=None;seen=set();bounded_stop=False
  for label,seed,preferred in seeds:
   if best is not None and best[0][0]==0:break
   for dest in list(dict.fromkeys(preferred+[spare]+[u for c in components for u in sorted(c)]+names)):
    if dest in m.SUPPORT:continue
    for direction in("callees","callers"):
     group=set(seed)
     for closure_round in range(12):
      if time.monotonic()-started>=min(q["search_seconds"]-120,240):
       bounded_stop=True;break
      actual=frozenset(f for f in group if ownership[f]!=dest);identity=(dest,actual)
      if not actual or identity in seen:break
      seen.add(identity);trial=group_trial(group,dest);cycle_trials["trials"]+=1
      if trial is None:break
      after_overflow=before_overflow-sum(overflow(current[u])for u in trial["stats"])+sum(overflow(st)for st in trial["stats"].values())
      if trial["dag"]:
       cycle_trials["acyclic"]+=1
       rank=(after_overflow,trial["delta"],len(actual),sum(metrics[f][0]for f in actual),dest,tuple(sorted(actual)))
       if best is None or rank<best[0]:best=(rank,trial,label,direction)
       break
      component=trial["component"]
      if len(component)<=1:break
      affected=group|unit_defs[dest]
      if direction=="callees":more={t for h in affected for t in calls[h]if not records[t]["support"]and ownership[t]in component and ownership[t]!=dest}
      else:more={t for h in affected for t in incoming[h]if not records[t]["support"]and ownership[t]in component and ownership[t]!=dest}
      more-=group
      if not more:break
      group|=more
      if sum(metrics[f][0]for f in group if ownership[f]!=dest)+current[dest]["instructions"]>m.LIMITS["instructions"]*2 or len(group)>384:cycle_trials["bounded_group_size"]+=1;break
     if bounded_stop:break
    if bounded_stop:break
   if bounded_stop:break
  put("cycle-group-search.json",js({"trials":dict(cycle_trials),"bounded_stop":bounded_stop,"best_rank":list(best[0][:-1])if best else None,"best_source":best[2:]if best else None,"complete_body_changes":0}))
  need(best is not None,"no whole-group acyclic repair")
  rank,trial,label,direction=best;before=total();group=trial["group"];dest=trial["dest"];oldmap=trial["oldmap"]
  edges.update(trial["change"])
  for f,u in oldmap.items():unit_defs[u].remove(f);unit_defs[dest].add(f);ownership[f]=dest
  for u,st in trial["stats"].items():current[u]=st
  need(acyclic()and total()==before+trial["delta"]and all(st==stats_reference(u)for u,st in trial["stats"].items()),"cycle group exact original metrics and DAG")
  row={"functions":sorted(group),"from":[oldmap[f]for f in sorted(group)],"to":[dest for f in sorted(group)],"reason":"repair original module SCC by complete function group","source":label,"closure":direction,"external_calls_before":before,"external_calls_after":total(),"remaining_overflow_score":rank[0],"whole_function_bodies_unchanged":True}
  moves.append(row);print(json.dumps({"accepted_cycle_group":row},sort_keys=True),flush=True)
 need(acyclic(),"cycle repaired before capacity and call placement")
 while any(overflow(st)for st in current.values()):
  need(time.monotonic()-started<q["search_seconds"] and len(moves)<len(q.get("resume_moves",[]))+128,"bounded capacity placement exhausted")
  bad={u for u,st in current.items()if overflow(st)};options=[]
  for u in sorted(bad):
   for f in sorted(unit_defs[u]):
    if records[f]["support"]or len(unit_defs[u])<=1:continue
    for dest in names:
     if dest==u or dest in m.SUPPORT:continue
     ok,a,b,change=try_move(f,dest)
     if not ok:continue
     before=overflow(current[u])+overflow(current[dest]);after=overflow(a)+overflow(b)
     if after>=before or overflow(b)>overflow(current[dest]):continue
     delta=sum(k*((ownership[t]!=dest)-(ownership[t]!=u))for t,k in calls[f].items()if t!=f)+sum(k*((ownership[t]!=dest)-(ownership[t]!=u))for t,k in incoming[f].items()if t!=f)
     options.append((after-before,delta,f,dest,a,b,change))
  need(options,"no strict capacity-improving whole-function move")
  _,_,f,dest,a,b,change=min(options,key=lambda x:(x[0],x[1],x[2],x[3]));commit_move(f,dest,a,b,change,"strict capacity repair")
 while total()>32768 and len(moves)<len(q.get("resume_moves",[]))+128:
  need(time.monotonic()-started<q["search_seconds"],"bounded call placement exhausted")
  candidates=[]
  for f,row in records.items():
   if row["support"]:continue
   old=ownership[f]
   if len(unit_defs[old])<=1:continue
   cnt=collections.Counter()
   for t,k in calls[f].items():
    if t!=f:cnt[ownership[t]]+=k
   for t,k in incoming[f].items():
    if t!=f:cnt[ownership[t]]+=k
   for dest,k in cnt.items():
    gain=k-cnt[old]
    if dest!=old and dest not in m.SUPPORT and gain>0:candidates.append((-gain,f,dest))
  accepted=False
  for neg,f,dest in sorted(candidates):
   ok,a,b,change=try_move(f,dest)
   if not ok:rejected["cycle"]+=1;continue
   if overflow(a)or overflow(b):rejected["fixed capacity"]+=1;continue
   before=total();commit_move(f,dest,a,b,change,"external call reduction");need(total()==before+neg,"exact call delta");accepted=True;break
  if not accepted:break
 # Exact whole-function exchanges, with all support-local names kept scoped.
 pair_stats={"considered":0,"acyclic":0,"capacity_valid":0}
 def pair_change(f,g,a,b):
  dests={f:b,g:a};affected={(f,t)for t in calls[f]}|{(g,t)for t in calls[g]}|{(t,f)for t in incoming[f]}|{(t,g)for t in incoming[g]}
  change=collections.Counter()
  for s,t in affected:
   k=calls[s][t];u,v=ownership[s],ownership[t];x,y=dests.get(s,u),dests.get(t,v)
   if u!=v:change[u,v]-=k
   if x!=y:change[x,y]+=k
  for f2 in (f,g):
   for unit in extra[f2]:
    change[unit,ownership[f2]]-=1;change[unit,dests[f2]]+=1
  return change
 while total()>32768 and len(moves)<len(q.get("resume_moves",[]))+128:
  need(time.monotonic()-started<q["search_seconds"],"bounded whole-function pair search exhausted")
  strength={}
  for f,row in records.items():
   cnt=collections.Counter()
   for t,k in calls[f].items():
    if t!=f:cnt[ownership[t]]+=k
   for t,k in incoming[f].items():
    if t!=f:cnt[ownership[t]]+=k
   strength[f]=cnt
  pairs=[];seen=set()
  for f,row in records.items():
   if row["support"]:continue
   a=ownership[f];fm=metrics[f]
   for b,k in strength[f].items():
    gain=k-strength[f][a]
    if b==a or b in m.SUPPORT or gain<=0:continue
    for g in unit_defs[b]:
     if records[g]["support"]:continue
     ident=tuple(sorted((f,g)))
     if ident in seen:continue
     seen.add(ident);gm=metrics[g];net=gain+strength[g][a]-strength[g][b]-2*(calls[f][g]+calls[g][f])
     if net<=0:continue
     if any(current[a][key]-fm[j]+gm[j]>m.LIMITS[key]or current[b][key]-gm[j]+fm[j]>m.LIMITS[key]for j,key in((0,"instructions"),(1,"blocks"))):continue
     pairs.append((-net,f,g,a,b))
  found=False
  for neg,f,g,a,b in sorted(pairs):
   need(time.monotonic()-started<q["search_seconds"],"bounded whole-function pair trial exhausted");pair_stats["considered"]+=1
   change=pair_change(f,g,a,b);edges.update(change)
   if not acyclic():edges.subtract(change);continue
   pair_stats["acyclic"]+=1;ownership[f]=b;ownership[g]=a;unit_defs[a].remove(f);unit_defs[a].add(g);unit_defs[b].remove(g);unit_defs[b].add(f)
   sa,sb=stats(a),stats(b)
   if overflow(sa)or overflow(sb):
    unit_defs[a].remove(g);unit_defs[a].add(f);unit_defs[b].remove(f);unit_defs[b].add(g);ownership[f]=a;ownership[g]=b;edges.subtract(change);continue
   pair_stats["capacity_valid"]+=1;current[a]=sa;current[b]=sb;need(sa==stats_reference(a)and sb==stats_reference(b),"accepted pair exact original metrics");now=total();need(acyclic(),"accepted pair cycle")
   row={"functions":[f,g],"from":[a,b],"to":[b,a],"reason":"whole-function exchange","external_calls_after":now,"external_calls_removed":-neg,"source_signatures":[sa["functions"],sb["functions"]],"source_instructions":[sa["instructions"],sb["instructions"]]};moves.append(row);print(json.dumps({"accepted_pair":row},sort_keys=True),flush=True);found=True;break
  if not found:break
 def reduce_singles_after_group():
  while total()>32768 and len(moves)<len(q.get("resume_moves",[]))+128:
   need(time.monotonic()-started<q["search_seconds"],"bounded call placement exhausted")
   candidates=[]
   for f,row in records.items():
    if row["support"]:continue
    old=ownership[f]
    if len(unit_defs[old])<=1:continue
    cnt=collections.Counter()
    for t,k in calls[f].items():
     if t!=f:cnt[ownership[t]]+=k
    for t,k in incoming[f].items():
     if t!=f:cnt[ownership[t]]+=k
    for dest,k in cnt.items():
     gain=k-cnt[old]
     if dest!=old and dest not in m.SUPPORT and gain>0:candidates.append((-gain,f,dest))
   accepted=False
   for neg,f,dest in sorted(candidates):
    ok,a,b,change=try_move(f,dest)
    if not ok:rejected["cycle"]+=1;continue
    if overflow(a)or overflow(b):rejected["fixed capacity"]+=1;continue
    before=total();commit_move(f,dest,a,b,change,"external call reduction");need(total()==before+neg,"exact call delta");accepted=True;break
   if not accepted:break
 # Bounded complete groups include fan-in/fan-out and both module-SCC directions.
 group_search={"rounds":[],"edge_seed_limit":16384,"fan_group_limit":8192,"max_added_spares":12,"exhaustive":False};group_spares=[u for u in names if u==spare or u.startswith(spare+"_extra_")]
 while total()>32768:
  reduce_singles_after_group()
  if total()<=32768:break
  need(time.monotonic()-started<q["search_seconds"],"bounded whole-function group search exhausted")
  if all(unit_defs[u]for u in group_spares)and len(group_spares)<12:
   new=spare+"_extra_"+str(len(group_spares));need(new not in names and len(names)<m.LIMITS["objects"],"unchanged fixed object cap")
   names.insert(-1,new);orders[new]=[];unit_defs[new]=set();current[new]=stats(new);group_spares.append(new)
  fan_seeds={}
  for f,row in records.items():
   if row["support"]:continue
   for direction,neighbors in(("fanin",incoming[f]),("fanout",calls[f])):
    by_unit=collections.defaultdict(set)
    for t,k in neighbors.items():
     if t!=f and not records[t]["support"]and ownership[t]!=ownership[f]:by_unit[ownership[t]].add(t)
    for unit,neighbors_set in by_unit.items():
     group=frozenset({f}|neighbors_set)
     if len(group)>64 or sum(metrics[t][0]for t in group)>m.LIMITS["instructions"]:continue
     internal=sum(k for s in group for t,k in calls[s].items()if t in group and ownership[s]!=ownership[t])
     if internal>1:fan_seeds[group]=max(internal,fan_seeds.get(group,0))
  ordered_fan=sorted(fan_seeds,key=lambda group:(-fan_seeds[group],sum(metrics[f][0]for f in group),tuple(sorted(group))))[:8192]
  pair_seeds={frozenset((f,t)):calls[f][t]+calls[t][f]for f,row in records.items()if not row["support"]for t,k in calls[f].items()if f!=t and not records[t]["support"]and ownership[f]!=ownership[t]}
  ordered_pair=sorted(pair_seeds,key=lambda group:(-pair_seeds[group],sum(metrics[f][0]for f in group),tuple(sorted(group))))[:16384]
  ordered=ordered_fan+[group for group in ordered_pair if group not in fan_seeds];seen_groups=set();best=None;counts=collections.Counter()
  for seed in ordered:
   if best is not None and(-best[1]["delta"]>=min(16,total()-32768)or counts["seed_candidates_examined"]>=512):break
   counts["seed_candidates_examined"]+=1
   need(time.monotonic()-started<q["search_seconds"],"bounded expanded group seed search exhausted")
   weights=collections.Counter()
   for f in seed:
    for t,k in calls[f].items():
     if t not in seed:weights[ownership[t]]+=k
    for t,k in incoming[f].items():
     if t not in seed:weights[ownership[t]]+=k
   nearby=[u for u,k in weights.most_common()if u not in m.SUPPORT][:4]
   sources=sorted({ownership[f]for f in seed})
   for dest in list(dict.fromkeys(group_spares+sources+nearby)):
    if dest in m.SUPPORT:continue
    for direction in("callees","callers"):
     group=set(seed)
     for cycle_round in range(24):
      moved=frozenset(x for x in group if ownership[x]!=dest);identity=(direction,dest,moved)
      if not moved or identity in seen_groups:counts["duplicate_group"]+=1;break
      seen_groups.add(identity)
      if sum(metrics[x][0]for x in moved)+current[dest]["instructions"]>m.LIMITS["instructions"]:counts["instruction_preflight"]+=1;break
      trial=group_trial(group,dest);counts["trials"]+=1
      if trial is None:break
      if not trial["caps"]:counts["fixed_capacity_rejected"]+=1;break
      if trial["dag"]:
       counts["acyclic"]+=1
       if trial["delta"]<0:
        key=(trial["delta"],len(trial["group"]),sum(metrics[x][0]for x in trial["group"]),dest,tuple(sorted(trial["group"])))
        if best is None or key<best[0]:best=(key,trial,direction)
       break
      if direction=="callees":additions={t for h in(trial["group"]|unit_defs[dest])for t in calls[h]if t not in group and not records[t]["support"]and ownership[t]in trial["component"]and ownership[t]!=dest}
      else:additions={t for h in(trial["group"]|unit_defs[dest])for t in incoming[h]if t not in group and not records[t]["support"]and ownership[t]in trial["component"]and ownership[t]!=dest}
      if not additions:counts["cycle_rejected"]+=1;break
      group|=additions
      if len(group)>256:counts["group_size_rejected"]+=1;break
  row={"before":total(),"fan_seeds":len(ordered_fan),"pair_seeds":len(ordered_pair),"counts":dict(counts),"spares":list(group_spares),"best_gain":-best[1]["delta"]if best else None,"direction":best[2]if best else None};group_search["rounds"].append(row)
  print(json.dumps({"group_search_round":row},sort_keys=True),flush=True)
  if best is not None:group_commit(best[1],"strict exact whole-function reduction using "+best[2]+" closure");continue
  break
 put("whole-group-search.json",js(group_search))
 put("terminal-placement.json",js({"calls":total(),"moves":moves,"ownership":{f:u for f,u in ownership.items()if not records[f]["support"]},"unit_stats":{u:{k:v for k,v in st.items()if k not in("locals","imports")}for u,st in current.items()}}))
 print(json.dumps({"pair_search":pair_stats,"external_calls":total(),"seconds":time.monotonic()-started},sort_keys=True),flush=True)
 calls_final=total();need(calls_final<=32768,"exact all-support external call overflow")
 need(not any(overflow(st)for st in current.values()),"fixed per-unit capacity overflow")
 removed_empty_core_units=[u for u in names if u not in m.SUPPORT and not unit_defs[u]]
 for empty_unit in removed_empty_core_units:names.remove(empty_unit)
 need(len(names)<=m.LIMITS["objects"],"original fixed object count cap")
 def build_unit(u):
  if u in m.SUPPORT:return original[u][1]
  st=current[u];first=original[u][1].split(b"\n",1)[0]+b"\n"if u in original else b"hia-asm.v1 hepta.hia.program.v8 "+u.encode()+b"\n"
  return first+b"exports("+",".join(st["locals"]).encode()+b")\n"+b"".join(headers[n]for n in st["imports"])+b"".join(nf[n]for n in st["locals"])
 entries=[];details=[]
 for u in names:
  b=build_unit(u);p=m.parse_source(b,unit=True);entry=dict(original[u][0])if u in original else{"name":u,"path":"units/"+u+".hepta"}
  oldb=original[u][1]if u in original else None;entry["sha256"]=sha(b)
  need(set(preserved_unused.get(u,[]))<=set(p["imports"]),"every original unused import retained")
  if b!=oldb:entry.pop("expected_object_sha256",None)
  need(p["instructions"]==current[u]["instructions"]and p["blocks"]==current[u]["blocks"]and len(p["signatures"])==current[u]["functions"],"accelerated metrics equal fixed parser")
  entries.append(entry);put(Path("candidate/tools/current_runtime/source")/entry["path"],b);details.append({"name":u,"source_unchanged":b==oldb,"source_bytes":len(b),"definitions":p["functions"],"signatures":len(p["signatures"]),"imports":len(p["imports"]),"blocks":p["blocks"],"instructions":p["instructions"]})
 newmanifest={**manifest,"name":manifest["name"]+"-native-gradfn-query5-r40-v1","runtime":{"path":"runtime.hepta","sha256":sha(candidate),"functions":cp["functions"],"blocks":cp["blocks"],"instructions":cp["instructions"]},"units":entries};newmanifest.pop("expected_native_sha256",None)
 runtime_pin=put("candidate/tools/current_runtime/source/runtime.hepta",candidate);mp=put("candidate/tools/current_runtime/source/manifest.json",js(newmanifest))
 ir=read(R/"tools/stack_budget/inspect_stack.py",m.INSPECTOR);put("candidate/tools/stack_budget/inspect_stack.py",ir)
 fixed_runtime,fixed_units,summary=m.check_sources(newmanifest,O/"candidate/tools/current_runtime/source",read)
 need(fixed_runtime==candidate and all(summary[k]==cp[k]for k in("functions","blocks","instructions")),"exact final fixed parser and module DAG")
 parsed=m.parse_source(fixed_runtime);need(parsed["definitions"]==nf,"all3941 target bodies unchanged by placement")
 emitted={}
 for e,ur,u in fixed_units:
  for n,body in u["definitions"].items():
   key=("@"+e["name"]+":"+n)if e["name"]in m.SUPPORT else n
   need(key not in emitted and body==records[key]["body"],"all emitted scoped bodies exact");emitted[key]=body
  if e["name"]in m.SUPPORT:need(ur==original[e["name"]][1],"support full units unchanged")
 need(set(emitted)==set(records),"all scoped bodies covered")
 actual_source_calls=sum(1 for e,ur,u in fixed_units for body in u["definitions"].values()for t in m.CALL.findall(body)if t.decode()not in u["definitions"])
 need(actual_source_calls==calls_final and actual_source_calls<=32768,"emitted support-inclusive source relocation census")
 global_exports={n:(e["name"],n)for e,ur,u in fixed_units for n in u["exports"]};emitted_graph={}
 for e,ur,u in fixed_units:
  for n,body in u["definitions"].items():emitted_graph[(e["name"],n)]={(e["name"],t.decode())if t.decode()in u["definitions"]else global_exports[t.decode()]for t in m.CALL.findall(body)}
 final_fn_order=function_dag(emitted_graph);need(len(final_fn_order)==node_count and sum(map(len,emitted_graph.values()))==edge_count,"final complete scoped function DAG")
 put("function-dag-order.json",js([list(x)for x in final_fn_order]))
 for e,ur,u in units:need(read(O/"inverse-parent"/e["path"])==ur,"all41 original units exact inverse")
 need(read(O/"inverse-parent/runtime.hepta")==raw and read(O/"inverse-parent/manifest.json")==mr,"complete original source inverse")
 final_reverse=fixed_runtime
 for n in changed:
  need(final_reverse.count(nf[n])==1,"whole body unique");final_reverse=final_reverse.replace(nf[n],fs[n],1)
 need(final_reverse==raw,"final placed runtime whole-source inverse")
 moved=[{"name":n,"before":initial_ownership[n],"after":ownership[n],"body_sha256":sha(nf[n])}for n in nf if initial_ownership[n]!=ownership[n]]
 put("placement.json",js({"schema":"heptatorch.gradfn-query5.whole-function-placement.r40.v1","seed":q["seed"],"initial_unit_stats":initial_stats,"moves":moves,"all_support_count_before":initial_calls,"all_support_count_after":calls_final,"whole_function_moves":moved,"final_ownership":{f:u for f,u in ownership.items()if not records[f]["support"]},"core_whole_bodies_changed_by_placement":0,"support_whole_bytes_changed":0}))
 for path,row in list(watched.items()):before=dict(row);read(path,row["sha256"]);need(watched[path]==before,"all input bytes and9 unchanged")
 for path,row in outputs.items():p=Path(path);b=p.read_bytes();need(ph(p)==row["physical"]and len(b)==row["bytes"]and sha(b)==row["sha256"],"all output bytes and9 unchanged")
 report={"schema":"heptatorch.gradfn-query5.complete-source-placement.r40.v1","status":"PASS_COMPLETE_SOURCE_BODY_DAG_LIMITS_AND_INVERSE","parent_source_report":q["source_report"],"basis":base_summary,"target":summary,"runtime":runtime_pin,"manifest":mp,"source_external_calls_including_support":calls_final,"source_call_headroom":32768-calls_final,"initial_source_calls_including_support":initial_calls,"baseline_source_calls_including_support":baseline_calls,"moves":moves,"whole_functions_moved":moved,"core_whole_functions_unchanged_by_placement":3941,"changed_functions_from_parent":sorted(changed),"all3933_other_parent_functions_unchanged":True,"scoped_whole_functions_unchanged_by_placement":node_count,"function_dag_nodes":node_count,"function_dag_edges":edge_count,"function_dag_acyclic":True,"module_dag_acyclic":True,"all41_original_units_saved_for_exact_inverse":True,"removed_empty_core_units":removed_empty_core_units,"accelerated_stats_crosschecked_at_every_accepted_move":True,"complete_aggregate_inverse":final_reverse==raw,"complete_manifest_and_units_inverse":True,"support_private_names_scoped":True,"unused_import_declarations_preserved":preserved_unused,"support_units_full_bytes_unchanged":True,"limits":m.LIMITS,"unit_details":details,"inputs":watched,"outputs":outputs.copy(),"all_input_and_output_bytes_and_nine_physical_fields_unchanged":True,"native_build_executed":False,"numerical_qualification":False,"actual_new_elf_census_pending":True,"all17_full_rewrite_gates":"HOLD","defaults_changed":False}
 rp=put("source-report.json",js(report));print(json.dumps({"status":report["status"],"report":rp,"manifest":mp,"runtime":runtime_pin,"functions":cp["functions"],"blocks":cp["blocks"],"instructions":cp["instructions"],"units":len(fixed_units),"calls":calls_final,"headroom":32768-calls_final,"moves":len(moves),"moved_whole_functions":len(moved)},sort_keys=True),flush=True)
except BaseException:
 failure={"status":"FAIL_SOURCE_PLACEMENT","traceback":traceback.format_exc(),"inputs":watched,"outputs":outputs.copy(),"native_executed":False}
 if "ownership"in globals():failure["ownership"]={f:u for f,u in ownership.items()if not records[f]["support"]};failure["moves"]=globals().get("moves",[]);failure["calls"]=total();failure["unit_stats"]={u:{k:v for k,v in st.items()if k not in("locals","imports")}for u,st in globals().get("current",{}).items()}
 put("failure.json",js(failure));raise
