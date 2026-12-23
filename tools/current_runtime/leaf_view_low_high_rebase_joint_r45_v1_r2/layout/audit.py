#!/usr/bin/env python3
"""Read-only reproduction and exact whole-function placement audit for the r45 rebase proposal."""
import collections,hashlib,json,re,sys,types
from pathlib import Path
R=Path('/home/qq/heptatorch-c491-r41-recovery/HeptaTorch')
S=R/'build/source-f64-leaf-view-children-r45-v1-r4'
P=R/'tools/current_runtime/f64_leaf_view_rebase_r45_v1'
O=R/'build/rebase-capacity-layout-audit-r45-v1'
SR=S/'tools/current_runtime/source'
def need(v,m):
 if not v:raise ValueError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def js(v):return(json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+'\n').encode('ascii')
ap=R/'tools/current_runtime/rankn_f64_complex_joint_r41_v1/apply.py'
ar=ap.read_bytes();need(sha(ar)=='006bfdd497bd5b709479f683818c776d149c2b40481958fd2f47ff845b443283','original fixed applier')
A=types.ModuleType('fixed_io');A.__file__=str(ap);exec(compile(ar,str(ap),'exec'),A.__dict__)
watch={}
def read(p,pin=None):
 b,s=A.read(p)
 if isinstance(pin,str):need(sha(b)==pin,'fixed digest '+str(p))
 elif pin:need({'bytes':len(b),'sha256':sha(b)}=={k:pin[k]for k in ('bytes','sha256')},'fixed complete pin '+str(p))
 if str(p)in watch:need(watch[str(p)]==(b,s),'stable repeat '+str(p))
 watch[str(p)]=(b,s);return b
read(ap,'006bfdd497bd5b709479f683818c776d149c2b40481958fd2f47ff845b443283')
read(P/'generate.py','0fe6ad26a904a60ba826d2422f82d78bc038ae8255e780ab7456c9672ff42832')
patch=json.loads(read(P/'PATCH.json','f981dbe4fa80a9d03590b286678ab4c510689ebdfc3bd089b58c162e15174f3f'))
br=read(S/'tools/current_runtime/build.py','7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46')
B=types.ModuleType('fixed_builder');B.__file__=str(S/'tools/current_runtime/build.py');exec(compile(br,B.__file__,'exec'),B.__dict__)
mr=read(SR/'manifest.json',patch['basis_manifest_sha256']);manifest=json.loads(mr)
runtime,units,bc=B.check_sources(manifest,SR,read)
need(sha(runtime)==patch['basis_runtime_sha256'],'fixed aggregate')
bp=B.parse_source(runtime);defs=dict(bp['definitions']);changed=[];added=[]
for name,item in patch['functions'].items():
 old=None if item['before']is None else read(P/item['before']['path'],item['before'])
 new=read(P/item['after']['path'],item['after'])
 pnew=B.parse_source(runtime.split(b'\n',1)[0]+b'\n'+new)
 need(pnew['definitions']=={name:new},'complete one-function proposal '+name)
 if old is None:need(name not in defs,'added absent');added.append(name)
 else:need(defs[name]==old and old!=new,'exact original before '+name);changed.append(name)
 defs[name]=new
need(changed==patch['changed_functions'] and added==patch['added_functions'],'same ordered changes')
header=runtime[:runtime.index(next(iter(bp['definitions'].values())))]
candidate=header+b''.join(defs[n]for n in list(bp['definitions'])+sorted(added))
need({'bytes':len(candidate),'sha256':sha(candidate)}==patch['expected_target_runtime'],'fixed complete candidate')
cp=B.parse_source(candidate)
need(cp['functions']==4005,'aggregate functions')
need(all(cp['signatures'][n]==v for n,v in bp['signatures'].items()),'original ABI')
need({n for n,b in bp['definitions'].items()if cp['definitions'][n]!=b}==set(changed),'only specified whole bodies changed')
inv=dict(cp['definitions'])
for n in added:inv.pop(n)
for n in changed:inv[n]=bp['definitions'][n]
need(header+b''.join(inv[n]for n in bp['definitions'])==runtime,'aggregate complete inverse')
un={e['name']:(e,raw,up)for e,raw,up in units}
original_owners={n:e['name']for e,raw,up in units if e['name']not in B.SUPPORT for n in up['definitions']}
owners0=dict(original_owners);owners0.update(patch['new_owners'])
complete={n:b for e,raw,up in units for n,b in up['definitions'].items()};complete.update(cp['definitions'])
support_providers={n:e['name']for e,raw,up in units if e['name']in B.SUPPORT for n in up['exports']}
callsets={n:{c.decode('ascii')for c in B.CALL.findall(b)}for n,b in cp['definitions'].items()}
callcount={n:collections.Counter(c.decode('ascii')for c in B.CALL.findall(b))for n,b in cp['definitions'].items()}
bodymetrics={n:{'source_bytes':len(b),'blocks':len(re.findall(rb'^block ',b,re.M)),'instructions':b.count(b' = ')}for n,b in cp['definitions'].items()}
def layout(moves,render=False):
 owners=dict(owners0)
 for n,dest in moves.items():
  need(n in original_owners and dest in un and dest not in B.SUPPORT,'whole original function move')
  owners[n]=dest
 providers=dict(support_providers);providers.update(owners)
 result={};data={};deps={};totalcalls=0
 for e,raw,up in units:
  unit=e['name'];inc=sorted(n for n in moves if owners[n]==unit and original_owners[n]!=unit);out=sorted(n for n in moves if original_owners[n]==unit and owners[n]!=unit)
  ns=[n for n in up['definitions']if owners.get(n,unit)==unit]+inc+[n for n in sorted(added)if owners[n]==unit]
  relevant=[n for n in changed if owners[n]==unit];new_owned=[n for n in added if owners[n]==unit]
  im=list(up['imports']);missing=[];target=raw;rebuilt=False
  if relevant or new_owned or inc or out:
   need(unit not in B.SUPPORT,'support unchanged')
   external=set().union(*(callsets[n]for n in ns))-set(ns)
   missing=sorted(external-set(up['imports']))
   if new_owned or missing or inc or out:
    rebuilt=True;im=[n for n in up['imports']if n not in ns]+missing
    prefix=raw.split(b'\n',1)[0]+b'\n'+('exports('+','.join(ns)+')\n').encode('ascii')
    for name in im:
     h=complete[name].split(b'\n',1)[0];at=h.rfind(b' entry(');need(at>0,'full original callee header '+name);prefix+=h[:at]+b' external()\n'
    size=len(prefix)+sum(bodymetrics[n]['source_bytes']for n in ns)
    blocks=sum(bodymetrics[n]['blocks']for n in ns)
    instr=sum(bodymetrics[n]['instructions']for n in ns)
    if render:target=prefix+b''.join(cp['definitions'][n]for n in ns)
   else:
    size=len(raw)+sum(len(cp['definitions'][n])-len(bp['definitions'][n])for n in relevant)
    blocks=up['blocks']+sum(bodymetrics[n]['blocks']-len(re.findall(rb'^block ',bp['definitions'][n],re.M))for n in relevant)
    instr=up['instructions']+sum(bodymetrics[n]['instructions']-bp['definitions'][n].count(b' = ')for n in relevant)
    if render:
     for n in relevant:need(target.count(bp['definitions'][n])==1,'unique body');target=target.replace(bp['definitions'][n],cp['definitions'][n],1)
  else:size=len(raw);blocks=up['blocks'];instr=up['instructions']
  deps[unit]=set(providers[n]for n in im)
  counts={'source_bytes':size,'functions':len(ns)+len(im),'blocks':blocks,'instructions':instr}
  violations={k:{'actual':v,'limit':B.LIMITS[k]}for k,v in counts.items()if v>B.LIMITS[k]}
  if unit not in B.SUPPORT:ec=sum(sum(v for c,v in callcount[n].items()if c in set(im))for n in ns)
  else:ec=sum(c.decode()in up['imports']for c in B.CALL.findall(raw))
  totalcalls+=ec
  result[unit]={'local_functions':len(ns),'imports':len(im),'signatures':len(ns)+len(im),'metrics':counts,'violations':violations,'dependencies':sorted(deps[unit]),'external_calls':ec,'new_imports':missing,'functions_moved_in':inc,'functions_moved_out':out,'rebuilt':rebuilt}
  if render:
   need(len(target)==size and target.count(b' = ')==instr and len(re.findall(rb'^block ',target,re.M))==blocks,'render matches independent metrics '+unit)
   data[e['path']]=target
 resolved=set();levels=[]
 while len(resolved)<len(un):
  ready={n for n,ds in deps.items()if n not in resolved and ds<=resolved}
  if not ready:break
  levels.append(sorted(ready));resolved|=ready
 return {'units':result,'external_calls':totalcalls,'dag_acyclic':len(resolved)==len(un),'dag_unresolved':sorted(set(un)-resolved),'topological_levels':levels},data
initial,data=layout({},True)
initial['original_parser_failures']={}
for e,raw,up in units:
 try:B.parse_source(data[e['path']],unit=True)
 except Exception as ex:initial['original_parser_failures'][e['name']]={'type':type(ex).__name__,'message':str(ex)}
basecounts={}
for e,raw,up in units:
 basecounts[e['name']]={'local_functions':len(up['definitions']),'imports':len(up['imports']),'signatures':len(up['signatures']),'source_bytes':len(raw),'blocks':up['blocks'],'instructions':up['instructions'],'dependencies':bc['module_dependencies'][e['name']]}
A.write(O/'initial-layout.json',js({'basis':basecounts,'candidate':initial}))
failing=[n for n,v in initial['units'].items()if v['violations']]
need(failing,'actual pinned bound reproduced')
print(json.dumps({'stage':'initial-layout','failing_units':{n:initial['units'][n]for n in failing},'parser_failures':initial['original_parser_failures'],'external_calls':initial['external_calls']},sort_keys=True),flush=True)
incoming=collections.defaultdict(set)
for n,calls in callsets.items():
 for c in calls:incoming[c].add(n)
candidates=[]
for unit in failing:
 for n in un[unit][2]['definitions']:
  callers=sorted(c for c in incoming[n]if owners0[c]==unit and c!=n)
  if callers:continue
  for dest in un:
   if dest in B.SUPPORT or dest==unit:continue
   trial,_=layout({n:dest})
   if any(v['violations']for v in trial['units'].values())or not trial['dag_acyclic']or trial['external_calls']>32768:continue
   score=(trial['external_calls'],sum(v['signatures']for v in trial['units'].values()),len(cp['definitions'][n]),n,dest)
   candidates.append((score,{'function':n,'before':unit,'after':dest,'callers':sorted(incoming[n]),'callees':sorted(callsets[n]),'body':{'bytes':len(cp['definitions'][n]),'sha256':sha(cp['definitions'][n]),'unchanged_from_basis':cp['definitions'][n]==bp['definitions'][n]},'layout':trial}))
candidates.sort(key=lambda x:x[0])
A.write(O/'one-move-options.json',js({'count':len(candidates),'options':[{'score':list(s),'move':{k:v for k,v in c.items()if k!='layout'},'moved_units':{u:c['layout']['units'][u]for u in (c['before'],c['after'])},'external_calls':c['layout']['external_calls']}for s,c in candidates]}))
print(json.dumps({'stage':'search','one_move_valid_options':len(candidates),'best':None if not candidates else {k:v for k,v in candidates[0][1].items()if k!='layout'}},sort_keys=True),flush=True)
report={'schema':'heptatorch.r45-rebase-unit-placement-readonly-audit.v1','status':'DIAGNOSED_NO_SINGLE_MOVE'if not candidates else'PASS_WHOLE_FUNCTION_MOVE_SOURCE_ONLY','basis_runtime':{'bytes':len(runtime),'sha256':sha(runtime)},'candidate_runtime':{'bytes':len(candidate),'sha256':sha(candidate)},'fixed_limits':B.LIMITS,'units':len(un),'original_functions':bp['functions'],'candidate_functions':cp['functions'],'original_external_calls':sum(sum(c.decode()in up['imports']for c in B.CALL.findall(raw))for _,raw,up in units),'unmoved_candidate_external_calls':initial['external_calls'],'failing_units':failing,'complete_aggregate_inverse':True,'unchanged_other_original_functions':bp['functions']-len(changed),'new_functions':added,'native_executions':0,'basis_or_proposal_writes':0}
if candidates:
 best=candidates[0][1];moves={best['function']:best['after']};final,fdata=layout(moves,True)
 tm=json.loads(mr);tm['name']='f64-leaf-view-rebase-r45-v1';tm['runtime'].update(sha256=sha(candidate),functions=cp['functions'],blocks=cp['blocks'],instructions=cp['instructions']);fdata['runtime.hepta']=candidate
 for ent in tm['units']:ent['sha256']=sha(fdata[ent['path']])
 def mem(path,digest):
  raw=fdata[str(path.relative_to(SR))];need(sha(raw)==digest,'memory pin');return raw
 _,fu,fc=B.check_sources(tm,SR,mem)
 actualcalls=sum(sum(c.decode()in up['imports']for c in B.CALL.findall(raw))for _,raw,up in fu)
 need(actualcalls==final['external_calls']and actualcalls<=32768,'actual source calls')
 need(len(fu)==len(un),'unit count unchanged')
 for e,raw,up in fu:
  for n,body in up['definitions'].items():
   if e['name']not in B.SUPPORT:need(body==cp['definitions'][n],'complete function byte identity '+n)
 need(all(fdata[e['path']]==raw for e,raw,up in units if e['name']in B.SUPPORT),'two exact support units')
 moveplan={best['function']:{'before':best['before'],'after':best['after']}}
 proof={'moves':moveplan,'original_generator_required_change':'version expected_moves to the exact pair; keep its full import preservation and unit_order algorithm','candidate_runtime':report['candidate_runtime'],'candidate_manifest':{'bytes':len(js(tm)),'sha256':sha(js(tm))},'original_checker':fc,'actual_external_calls':actualcalls,'headroom':32768-actualcalls,'body':best['body'],'all_moved_and_unmoved_candidate_function_bodies_exact':True,'full_module_dependencies':fc['module_dependencies'],'layout':final}
 A.write(O/'MOVE_PLAN.json',js(proof));A.write(O/'manifest-proposed.json',js(tm))
 report.update({'move_plan':moveplan,'candidate_manifest':proof['candidate_manifest'],'after_external_calls':actualcalls,'after_headroom':32768-actualcalls,'original_builder_check_sources':'PASS','module_dag_acyclic':True,'after_max_signatures':max(x['signatures']for x in final['units'].values()),'after_max_instructions':max(x['metrics']['instructions']for x in final['units'].values())})
for p,(raw,phys)in watch.items():need(A.read(Path(p))==(raw,phys),'all complete input bytes and nine fields unchanged '+p)
report['inputs']={p:s for p,(_,s)in watch.items()};report['all_inputs_unchanged']=True
A.write(O/'report.json',js(report))
print(json.dumps({k:v for k,v in report.items()if k!='inputs'},sort_keys=True),flush=True)
