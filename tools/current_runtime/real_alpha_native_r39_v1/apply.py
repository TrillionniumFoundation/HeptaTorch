import collections,difflib,hashlib,importlib.util,json,os,re,stat,sys,time,traceback
from pathlib import Path
import argparse
if sys.flags.optimize:
 raise SystemExit("run with Python assertions enabled; no output created")
ap=argparse.ArgumentParser(allow_abbrev=False,description="Reconstruct the complete pinned native real-alpha source from the warning basis.")
ap.add_argument("--basis",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);args=ap.parse_args()
B=Path(os.path.abspath(args.basis));O=Path(os.path.abspath(args.output));PACK=Path(__file__).absolute().parent
if O.exists()or O.is_symlink():raise SystemExit("output must be absent")
if any(x.is_symlink()for x in(O.parent,*O.parents)):raise SystemExit("output parent must not be symlinked")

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
 if expected is not None:need(sha(raw)==expected,"whole source hash mismatch "+str(p))
 row={"bytes":len(raw),"sha256":sha(raw),"physical":before};need(str(p)not in watched or watched[str(p)]==row,"source changed between reads");watched[str(p)]=row;return raw
def put(p,b):
 p=O/p;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:need(f.write(b)==len(b),"full write");f.flush();os.fsync(f.fileno())
 p.chmod(0o600);need(p.read_bytes()==b,"full readback");row={"path":str(p),"bytes":len(b),"sha256":sha(b),"physical":ph(p)};outputs[str(p)]={k:v for k,v in row.items()if k!="path"};return row
def safe_member(name):
 need(isinstance(name,str)and name and chr(92)not in name,"safe source member")
 p=Path(name);need(not p.is_absolute()and str(p)==name and all(x not in("..",".","")for x in p.parts),"normalized source member")
 return PACK/p
contract=json.loads(read(PACK/"SOURCE_INPUTS.json","b5053fd073e4adb090dab1cff94884c8b5e49b8586abf2778c2e5db6c61268c9"))
need(contract["schema"]=="heptatorch.real-alpha496.portable-source-inputs.r39.v1","source contract schema")
for row in contract["files"]:
 b=read(safe_member(row["path"]),row["sha256"]);need(len(b)==row["bytes"],"complete package member size")
inp=json.loads(read(PACK/"SOURCE_META.json"))
for section in("old","replaced","added"):
 inp[section]={name:read(safe_member(path)).decode("utf-8")for name,path in inp[section].items()}
read(B/"tools/current_runtime/source/manifest.json","35746baa1598ffb148da3daecb8f04d9d8311ea1979a2593af0fa937874819ef")
read(B/"tools/current_runtime/source/runtime.hepta","04ec01b52323a926099945184e20ecd4f8d20455b006c83996b9ed1aabdaef57")
O.mkdir(mode=0o700,exist_ok=False)

try:
 put("run.py",read(PACK/"apply.py"));put("input.json",js(inp))
 br=read(PACK/"fixed/build.py","7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46")
 spec=importlib.util.spec_from_file_location("alpha_fixed_parser",PACK/"fixed/build.py");m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
 base_source=B/"tools/current_runtime/source";mr=read(base_source/"manifest.json","35746baa1598ffb148da3daecb8f04d9d8311ea1979a2593af0fa937874819ef");manifest=json.loads(mr,object_pairs_hook=m.unique_object)
 raw,units,base_summary=m.check_sources(manifest,base_source,read);need(sha(raw)=="04ec01b52323a926099945184e20ecd4f8d20455b006c83996b9ed1aabdaef57"and len(units)==34,"fixed warning source")
 fs=m.parse_source(raw)["definitions"];need(len(fs)==3884,"fixed original body count")
 old=inp["old"];replaced=inp["replaced"];added=inp["added"];need(set(old)==set(replaced)and not(set(added)&set(fs)),"exact changed function domains")
 candidate=raw;changes=[]
 for n in replaced:
  ob=old[n].encode();nb=replaced[n].encode();need(fs[n]==ob and raw.count(ob)==1,"complete old body "+n)
  candidate=candidate.replace(ob,nb,1);changes.append({"name":n,"old":put(Path("old")/(n+".hepta"),ob),"new":put(Path("new")/(n+".hepta"),nb)})
 for n in inp["added_order"]:candidate+=added[n].encode();put(Path("added")/(n+".hepta"),added[n].encode())
 cp=m.parse_source(candidate);nf=cp["definitions"];need(set(nf)==set(fs)|set(added),"exact aggregate names")
 need(all(nf[n]==(replaced[n].encode()if n in replaced else fs[n])for n in fs),"all complete old bodies")
 need(all(nf[n]==added[n].encode()for n in added),"all complete new bodies")
 inverse=candidate
 for n in reversed(inp["added_order"]):need(inverse.endswith(added[n].encode()),"new inverse order");inverse=inverse[:-len(added[n].encode())]
 for n in reversed(list(replaced)):need(inverse.count(replaced[n].encode())==1,"new body inverse uniqueness");inverse=inverse.replace(replaced[n].encode(),old[n].encode(),1)
 need(inverse==raw,"whole aggregate exact inverse")
 assignments=inp["assignments"];need(set(assignments)==set(added),"added exact initial assignments")
 original={e["name"]:(e,ur,u)for e,ur,u in units};names=[e["name"]for e,ur,u in units];records={};ownership={};provider={};headers={};orders={}
 for e,ur,u in units:
  unit=e["name"];orders[unit]=list(u["definitions"])
  for n in u["exports"]:
   provider[n]=("@"+unit+":"+n)if unit in m.SUPPORT else n
   body=u["definitions"][n];ma=m.HEADER.match(body);headers[n]=body[:ma.start(5)]+b"external()"+body[ma.end(5):ma.end()]
  for n,body in u["definitions"].items():
   key=("@"+unit+":"+n)if unit in m.SUPPORT else n
   records[key]={"name":n,"body":body if unit in m.SUPPORT else nf[n],"support":unit in m.SUPPORT,"origin":unit};ownership[key]=unit
 for n in added:
  body=nf[n];ma=m.HEADER.match(body);headers[n]=body[:ma.start(5)]+b"external()"+body[ma.end(5):ma.end()];provider[n]=n
  records[n]={"name":n,"body":body,"support":False,"origin":assignments[n]};ownership[n]=assignments[n]
 for mv in inp["seed_moves"]:
  functions=mv.get("functions",[mv.get("function")]);starts=mv["from"]if isinstance(mv["from"],list)else[mv["from"]];ends=mv["to"]if isinstance(mv["to"],list)else[mv["to"]]
  need(all(ownership[f]==u for f,u in zip(functions,starts)),"exact retained seed move")
  for f,u in zip(functions,ends):ownership[f]=u
 def resolve(origin,target):
  if origin in m.SUPPORT and target in original[origin][2]["definitions"]:return"@"+origin+":"+target
  need(target in provider,"declared global target "+target);return provider[target]
 calls={f:collections.Counter(resolve(row["origin"],x.decode())for x in m.CALL.findall(row["body"]))for f,row in records.items()}
 incoming={f:collections.Counter()for f in records}
 for f,cs in calls.items():
  for t,k in cs.items():incoming[t][f]+=k
 baseline_calls=sum(1 for e,ur,u in units for body in u["definitions"].values()for t in m.CALL.findall(body)if t.decode()not in u["definitions"]);need(baseline_calls==32711,"all-support baseline exact ELF calls")
 def total():return sum(k for f,cs in calls.items()for t,k in cs.items()if ownership[f]!=ownership[t])
 initial_calls=total();metrics={f:(row["body"].count(b" = "),len(re.findall(rb"^block ",row["body"],re.M)),len(row["body"]))for f,row in records.items()}
 spare="real_alpha_partition_r39_v1";names.insert(-1,spare);orders[spare]=[]
 unit_defs={u:{f for f,v in ownership.items()if v==u}for u in names}
 edges=collections.Counter();extra=collections.defaultdict(set)
 for f,cs in calls.items():
  for t,k in cs.items():
   if ownership[f]!=ownership[t]:edges[ownership[f],ownership[t]]+=k
 for u in m.SUPPORT:
  actual={records[t]["name"]for f in unit_defs[u]for t in calls[f]}
  for imported in set(original[u][2]["imports"])-actual:
   target=provider[imported];extra[target].add(u);edges[u,ownership[target]]+=1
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
 need(acyclic(),"initial exact module dependencies cyclic")
 def stats(u):
  if not unit_defs[u]:return{"instructions":0,"blocks":0,"source_bytes":0,"functions":0,"imports":[],"locals":[]}
  if u in m.SUPPORT:
   e,b,p=original[u];return{"instructions":p["instructions"],"blocks":p["blocks"],"source_bytes":len(b),"functions":len(p["signatures"]),"imports":list(p["imports"]),"locals":list(p["definitions"])}
  keys=unit_defs[u];local=[f for f in orders[u]if f in keys];local +=[f for f in nf if f in keys and f not in local]
  required={records[t]["name"]for f in keys for t in calls[f]if ownership[t]!=u}
  prev=list(original[u][2]["imports"])if u in original else []
  imports=[n for n in prev if n in required]+sorted(required-set(prev))
  first=original[u][1].split(b"\n",1)[0]+b"\n"if u in original else b"hia-asm.v1 hepta.hia.program.v8 "+u.encode()+b"\n"
  byte_count=len(first)+len(b"exports("+",".join(local).encode()+b")\n")+sum(len(headers[n])for n in imports)+sum(metrics[f][2]for f in keys)
  return{"instructions":sum(metrics[f][0]for f in keys),"blocks":sum(metrics[f][1]for f in keys),"source_bytes":byte_count,"functions":len(keys)+len(imports),"imports":imports,"locals":local}
 def overflow(st):return sum(max(st[k]-m.LIMITS[k],0)*w for k,w in(("functions",100000),("instructions",100),("blocks",100),("source_bytes",1)))
 current={u:stats(u)for u in names};initial_stats={u:{k:v for k,v in st.items()if k not in("locals","imports")}for u,st in current.items()}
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
  need(acyclic(),"accepted graph cycle");now=total();row={"function":f,"from":old,"to":dest,"reason":reason,"external_calls_before":before,"external_calls_after":now,"old_unit_functions":a["functions"],"new_unit_functions":b["functions"]};moves.append(row);print(json.dumps({"accepted_move":row},sort_keys=True),flush=True)
 while any(overflow(st)for st in current.values()):
  need(time.monotonic()-started<240 and len(moves)<40,"bounded capacity placement exhausted")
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
 while total()>32768 and len(moves)<40:
  need(time.monotonic()-started<240,"bounded call placement exhausted")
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
 while total()>32768 and len(moves)<40:
  need(time.monotonic()-started<240,"bounded whole-function pair search exhausted")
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
   need(time.monotonic()-started<240,"bounded whole-function pair trial exhausted");pair_stats["considered"]+=1
   change=pair_change(f,g,a,b);edges.update(change)
   if not acyclic():edges.subtract(change);continue
   pair_stats["acyclic"]+=1;ownership[f]=b;ownership[g]=a;unit_defs[a].remove(f);unit_defs[a].add(g);unit_defs[b].remove(g);unit_defs[b].add(f)
   sa,sb=stats(a),stats(b)
   if overflow(sa)or overflow(sb):
    unit_defs[a].remove(g);unit_defs[a].add(f);unit_defs[b].remove(f);unit_defs[b].add(g);ownership[f]=a;ownership[g]=b;edges.subtract(change);continue
   pair_stats["capacity_valid"]+=1;current[a]=sa;current[b]=sb;now=total();need(acyclic(),"accepted pair cycle")
   row={"functions":[f,g],"from":[a,b],"to":[b,a],"reason":"whole-function exchange","external_calls_after":now,"external_calls_removed":-neg,"source_signatures":[sa["functions"],sb["functions"]],"source_instructions":[sa["instructions"],sb["instructions"]]};moves.append(row);print(json.dumps({"accepted_pair":row},sort_keys=True),flush=True);found=True;break
  if not found:break
 print(json.dumps({"pair_search":pair_stats,"external_calls":total(),"seconds":time.monotonic()-started},sort_keys=True),flush=True)
 calls_final=total();need(calls_final<=32768,"exact all-support external call overflow")
 need(not any(overflow(st)for st in current.values()),"fixed per-unit capacity overflow")
 if not unit_defs[spare]:names.remove(spare)
 def build_unit(u):
  if u in m.SUPPORT:return original[u][1]
  st=current[u];first=original[u][1].split(b"\n",1)[0]+b"\n"if u in original else b"hia-asm.v1 hepta.hia.program.v8 "+u.encode()+b"\n"
  return first+b"exports("+",".join(st["locals"]).encode()+b")\n"+b"".join(headers[n]for n in st["imports"])+b"".join(nf[n]for n in st["locals"])
 entries=[];details=[]
 for u in names:
  b=build_unit(u);p=m.parse_source(b,unit=True);entry=dict(original[u][0])if u in original else{"name":u,"path":"units/"+u+".hepta"}
  oldb=original[u][1]if u in original else None;entry["sha256"]=sha(b)
  if b!=oldb:entry.pop("expected_object_sha256",None)
  need(p["instructions"]==current[u]["instructions"]and p["blocks"]==current[u]["blocks"]and len(p["signatures"])==current[u]["functions"],"exact cheap metrics/fixed parser equality")
  entries.append(entry);put(Path("repository/tools/current_runtime/source")/entry["path"],b);details.append({"name":u,"source_unchanged":b==oldb,"source_bytes":len(b),"definitions":p["functions"],"signatures":len(p["signatures"]),"imports":len(p["imports"]),"blocks":p["blocks"],"instructions":p["instructions"]})
 newmanifest={**manifest,"name":manifest["name"]+"-real-alpha-native-reduction-v9","runtime":{"path":"runtime.hepta","sha256":sha(candidate),"functions":cp["functions"],"blocks":cp["blocks"],"instructions":cp["instructions"]},"units":entries};newmanifest.pop("expected_native_sha256",None)
 put("repository/tools/current_runtime/source/runtime.hepta",candidate);mp=put("repository/tools/current_runtime/source/manifest.json",js(newmanifest));put("repository/tools/current_runtime/build.py",br)
 ip=PACK/"fixed/inspect_stack.py";put("repository/tools/stack_budget/inspect_stack.py",read(ip,m.INSPECTOR))
 fixed_runtime,fixed_units,summary=m.check_sources(newmanifest,O/"repository/tools/current_runtime/source",read);need(fixed_runtime==candidate and summary["functions"]==len(fs)+len(added),"final exact parser full DAG")
 put("source.patch","".join(difflib.unified_diff(raw.decode().splitlines(True),candidate.decode().splitlines(True),fromfile="basis/runtime.hepta",tofile="candidate/runtime.hepta")).encode())
 put("placement.json",js({"initial_unit_stats":initial_stats,"moves":moves,"all_support_count_before":initial_calls,"all_support_count_after":calls_final,"final_ownership":{f:u for f,u in ownership.items()if not records[f]["support"]}}))
 for path,row in list(watched.items()):need(read(path,row["sha256"])==Path(path).read_bytes()and watched[path]==row,"full final input guard")
 for path,row in outputs.items():need(ph(Path(path))==row["physical"]and len(Path(path).read_bytes())==row["bytes"]and sha(Path(path).read_bytes())==row["sha256"],"full final output guard")
 report={"schema":"heptatorch.real-alpha496.native-source.r39.v9","status":"PASS_COMPLETE_SOURCE_BODY_DAG_LIMITS_AND_INVERSE","basis":base_summary,"target":summary,"runtime":{"bytes":len(candidate),"sha256":sha(candidate)},"manifest":mp,"replaced_functions":changes,"added_functions":list(added),"initial_assignments":assignments,"moves":moves,"unchanged_original_bodies":len(fs)-len(replaced),"full_aggregate_inverse":True,"support_units_full_bytes_unchanged":True,"limits":m.LIMITS,"source_external_calls_including_support":calls_final,"source_call_headroom":32768-calls_final,"basis_actual_elf_calls":baseline_calls,"unit_details":details,"native_build_executed":False,"numerical_qualification":False,"clone_scope":inp["clone_fix"],"reduction_scope":inp["reduction_fix"],"inputs":watched,"outputs":outputs,"all_input_and_output_bytes_and_nine_physical_fields_unchanged":True}
 rp=put("source-report.json",js(report));print(json.dumps({"status":report["status"],"report":{k:v for k,v in rp.items()if k!="physical"},"manifest":{k:v for k,v in mp.items()if k!="physical"},"runtime":report["runtime"],"functions":summary["functions"],"units":len(fixed_units),"calls":calls_final,"headroom":32768-calls_final,"moves":moves},sort_keys=True),flush=True)
except BaseException:
 put("failure.json",js({"status":"FAIL","traceback":traceback.format_exc()}));raise
