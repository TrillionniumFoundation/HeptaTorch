#!/usr/bin/env python3
"""Carry a fixed successor's complete bodies into the proved31 layout, preserving all limits."""
from pathlib import Path
from collections import Counter,defaultdict
import argparse,hashlib,importlib.util,json,os,re,stat,sys,time
CURRENT=dict(bytes=11711768,sha256='c1419a962f49451cbe6ed3351fb139344ca159454fe7ec8b742c7969331b6424')
CURRENT_FUNCTIONS=3720
OLD=dict(bytes=11699917,sha256='73f9fc8fab5c74dad2ba6f11bfe2fb26a2cb56d43a367d9d8195b765b5f86045')
OLD_MANIFEST=dict(bytes=5569,sha256='22b2e25bfd062ad422ba3f3434da2ec1b67f8a17f69a5f3d579af241b59ef7d4')
OLD_REPORT=dict(bytes=829280,sha256='71535705ff49f811746e20a5a61059c9d126cd4140c04f0389afb1ea0e8ba44b')
BUILDER=dict(bytes=18770,sha256='46cd0f9365409c04cec2d79c4154183febd50e386aa47b72d9db607050d1bb71')
CAPACITY=dict(bytes=9154,sha256='a630e0770b048f593296d257bfe91cde8d15a758cfe3bcca0b2cf0f6051ab563')
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def js(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def need(v,m):
 if not v:raise ValueError(m)
def module(path,name):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated original source semantics')
 p=argparse.ArgumentParser(allow_abbrev=False)
 for n in('parent','parent-report','original','refined','repacked','runtime','basis','output'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();need(not a.output.exists(),'new successor source output');os.umask(0o022);a.output.mkdir(parents=True,exist_ok=False)
 started=time.monotonic();ledger={};raws={};audit=dict(process_attempts=0,Torch_import_attempts=0)
 def hook(event,args):
  if event in('subprocess.Popen','os.system','os.posix_spawn','os.fork','os.forkpty','socket.connect'):
   audit['process_attempts']+=1;raise RuntimeError('source-only execution refuses process/network')
  if event=='import'and args and str(args[0]).split('.')[0]=='torch':
   audit['Torch_import_attempts']+=1;raise RuntimeError('source-only execution refuses Torch')
 sys.addaudithook(hook)
 def ident(s):return[s.st_dev,s.st_ino,s.st_size,stat.S_IMODE(s.st_mode),s.st_nlink,s.st_mtime_ns,s.st_ctime_ns]
 def read(path,expected=None):
  path=Path(path).absolute();s=path.lstat()
  need(path.resolve(strict=True)==path and stat.S_ISREG(s.st_mode)and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==420,'ordinary complete source mode')
  raw=path.read_bytes();need(ident(s)==ident(path.lstat())and len(raw)==s.st_size,'stable full source')
  if expected is not None:
   if isinstance(expected,str):need(pin(raw)['sha256']==expected,'full expected SHA')
   else:need(pin(raw)=={k:expected[k]for k in('bytes','sha256')},'full expected pin')
  key=str(path);row=dict(**pin(raw),mode=420,physical_identity=ident(s))
  need(key not in ledger or(ledger[key]==row and raws[key]==raw),'stable repeated input')
  ledger[key]=row;raws[key]=raw;return raw
 builder=a.basis/'frozen-builder/tools/current_runtime/integrated_is_set_to1317_v1/build_portable.py';capacity=a.basis/'partition.py'
 read(builder,BUILDER);read(capacity,CAPACITY);read(Path(__file__))
 B=module(builder,'carry31_original_B');C=module(capacity,'carry31_original_C')
 mr=read(a.parent/'manifest.json',OLD_MANIFEST);m=json.loads(mr);old,units,old_checked=B.check_sources(m,a.parent,read)
 need(pin(old)==OLD and len(units)==31 and old_checked['functions']==3716,'complete exact parent31')
 previous=read(a.parent_report,OLD_REPORT);proof=json.loads(previous)
 need(proof['status']=='PASS_ALL_ORIGINAL_SOURCE_LIMITS_AND_31_COMPLETE_UNITS_ONLY'and proof['units']==31 and proof['external_calls']==31858 and proof['original_limits']==B.LIMITS,'complete actual parent proof')
 for path,row in proof['inputs'].items():
  read(path,row);need(ledger[str(Path(path).absolute())]==row,'every actual parent physical input remains exact')
 oldcore=B.parse_source(old)['definitions'];parent_units=[(e['name'],b)for e,b,_ in units]
 original_sets={}
 for label,directory in [('original',a.original),('refined',a.refined),('input',a.repacked)]:
  raw=read(directory/'manifest.json');mm=json.loads(raw);rr,uu,ss=B.check_sources(mm,directory,read)
  need(rr==old and len(uu)==32 and ss['functions']==3716,'all original32 source populations')
  original_sets[label]=[(e['name'],b)for e,b,_ in uu]
 prefix=original_sets['input'][1][0].rsplit('_',1)[0]
 refined=original_sets['refined']
 def exact_original(runtime,rng,owners,want):
  need(runtime==old and rng==refined[0][1]and owners==refined[-1][1]and want==prefix,'complete original DP inputs');return refined
 packed,packed_report=C.pack(old,refined[0][1],refined[-1][1],prefix,B,exact_original)
 need(packed==original_sets['input'] and B.json_bytes(packed_report)==read(a.repacked/'unchanged-capacity-algorithm-report.json'),'entire original failed32 DP reproduced')
 rng=B.parse_source(parent_units[0][1],unit=True);external=set(rng['exports'])
 olddecl={n:re.sub(rb' entry\(\w+\)$',b' external()',(rng['definitions'][n]if n in external else oldcore[n]).split(b'\n')[0])+b'\n'for n in set(oldcore)|external}
 inverses={}
 for label,oldunits in original_sets.items():
  need(oldunits[0]==parent_units[0]and oldunits[-1]==parent_units[-1],'all original support units exact')
  rows=[]
  for name,body in oldunits[1:-1]:
   parsed=B.parse_source(body,unit=True);names=list(parsed['definitions']);imports=sorted(parsed['imports'])
   restored=f"hia-asm.v1 hepta.hia.program.v8 {name}\nexports({','.join(names)})\n".encode()+b''.join(olddecl[t]for t in imports)+b''.join(oldcore[n]for n in names)
   need(restored==body,'complete old unit inverse '+label+'/'+name)
   rows.append(dict(name=name,original=pin(body),whole_inverse=True))
  need(len(rows)==30,'all30 old core units');inverses[label]=rows
 old_order=[n for _,body in original_sets['input'][1:-1]for n in B.parse_source(body,unit=True)['definitions']]
 old_position={n:i for i,n in enumerate(old_order)}
 old_calls={n:Counter(t.decode()for t in B.CALL.findall(oldcore[n]))for n in old_order}
 old_metrics={n:(oldcore[n].count(b' = '),len(re.findall(rb'^block ',oldcore[n],re.M)),len(oldcore[n]))for n in old_order}
 old_names=[name for name,_ in original_sets['input'][1:-1]]
 def replay_detail(group,index):
  local=sorted(group,key=old_position.__getitem__);imports=set().union(*(set(old_calls[n])for n in local))-group if group else set()
  header=f"hia-asm.v1 hepta.hia.program.v8 {old_names[index]}\nexports({','.join(local)})\n".encode()
  values=dict(source_bytes=len(header)+sum(len(olddecl[t])for t in imports)+sum(old_metrics[n][2]for n in local),functions=len(group|imports),instructions=sum(old_metrics[n][0]for n in local),blocks=sum(old_metrics[n][1]for n in local))
  call_count=sum(c for n in local for t,c in old_calls[n].items()if t not in group)
  need(values['instructions']<=7000 and all(values[k]<=B.LIMITS[k]for k in values),'each original complete moved-unit limit')
  return values,call_count
 replay=[set(B.parse_source(b,unit=True)['definitions'])for _,b in original_sets['input'][1:-1]]
 replay_cost=proof['original_external_calls'];need(replay_cost==31757 and len(proof['moves'])==111,'exact original move census')
 move_recheck=[]
 for index,row in enumerate(proof['moves']):
  n=row['function'];src=row['source'];dst=row['destination']
  need(type(src)is int and type(dst)is int and 0<=src<30 and 0<=dst<30 and src!=dst,'exact original move unit domain')
  need(pin(oldcore[n])==row['body']and n in replay[src]and n not in replay[dst],'whole original move identity')
  _,old_src_calls=replay_detail(replay[src],src);_,old_dst_calls=replay_detail(replay[dst],dst)
  replay[src].remove(n);replay[dst].add(n)
  src_values,src_calls=replay_detail(replay[src],src);dst_values,dst_calls=replay_detail(replay[dst],dst)
  delta=src_calls+dst_calls-old_src_calls-old_dst_calls
  need(src_values==row['source_metrics']and dst_values==row['destination_metrics']and delta==row['external_call_delta'],'every original source/destination metric and external-call delta')
  replay_cost+=delta;need(replay_cost<=32768,'each original move remains within global patch capacity')
  replay_units={fn:u for u,g in enumerate(replay)for fn in g}
  need(all(t not in oldcore or replay_units[t]<=replay_units[fn]for fn in old_order for t in old_calls[fn]),'every original intermediate module DAG')
  move_recheck.append(dict(index=index,function=n,source=src,destination=dst,external_calls=replay_cost,all_metrics_equal=True,whole_body_equal=True,module_DAG=True))
 need(replay_cost==31858 and [g for g in replay if g]==[set(B.parse_source(b,unit=True)['definitions'])for _,b in parent_units[1:-1]],'all111 actual moves and every metric reconstruct exact parent31')
 current=read(a.runtime,CURRENT);core=B.parse_source(current)['definitions']
 need(len(core)==CURRENT_FUNCTIONS and set(oldcore)<=set(core),'exact successor complete population with no silently removed old function')
 added=sorted(set(core)-set(oldcore));changed=sorted(n for n in oldcore if oldcore[n]!=core[n])
 need(all(oldcore[n].split(b'\n')[0]==core[n].split(b'\n')[0]for n in oldcore),'every original function ABI unchanged')
 delta=dict(added=[dict(name=n,body=pin(core[n]))for n in added],changed=[dict(name=n,before=pin(oldcore[n]),after=pin(core[n]))for n in changed],unchanged=len(oldcore)-len(changed))
 calls={n:Counter(t.decode()for t in B.CALL.findall(body))for n,body in core.items()};users=defaultdict(Counter)
 for n,targets in calls.items():
  for t,count in targets.items():
   need(t in core or t in external,'every complete successor call resolved')
   if t in core:users[t][n]+=count
 order=[];visiting=set();seen=set()
 def visit(n):
  if n in seen:return
  need(n not in visiting,'whole successor call DAG acyclic');visiting.add(n)
  for t in calls[n]:
   if t in core:visit(t)
  visiting.remove(n);seen.add(n);order.append(n)
 for n in core:visit(n)
 need(len(order)==len(core),'complete successor topological order');position={n:i for i,n in enumerate(order)}
 added=sorted(added,key=position.__getitem__)
 decl={n:re.sub(rb' entry\(\w+\)$',b' external()',(rng['definitions'][n]if n in external else core[n]).split(b'\n')[0])+b'\n'for n in set(core)|external}
 metrics={n:(core[n].count(b' = '),len(re.findall(rb'^block ',core[n],re.M)),len(core[n]))for n in core}
 names=[n for n,_ in parent_units[1:-1]]
 groups0=[set(B.parse_source(b,unit=True)['definitions'])for _,b in parent_units[1:-1]]
 def detail(group,i):
  local=sorted(group,key=position.__getitem__);imports=set().union(*(set(calls[n])for n in local))-group if group else set()
  header=f"hia-asm.v1 hepta.hia.program.v8 {names[i]}\nexports({','.join(local)})\n".encode()
  values=dict(source_bytes=len(header)+sum(len(decl[t])for t in imports)+sum(metrics[n][2]for n in local),functions=len(group|imports),instructions=sum(metrics[n][0]for n in local),blocks=sum(metrics[n][1]for n in local))
  limits={k:(7000 if k=='instructions'else B.LIMITS[k])for k in values}
  excess=sum(max(0,values[k]-limits[k])/limits[k]for k in values)
  cost=sum(c for n in local for t,c in calls[n].items()if t not in group)
  return dict(valid=all(values[k]<=limits[k]for k in values),metrics=values,cost=cost,excess=excess,local=local,imports=imports,header=header)
 support_calls=0
 for _,body in(parent_units[0],parent_units[-1]):
  q=B.parse_source(body,unit=True);support_calls+=sum(t.decode()in q['imports']for t in B.CALL.findall(body))
 def all_details(gs):return[detail(g,i)for i,g in enumerate(gs)]
 def cost(ds):return support_calls+sum(d['cost']for d in ds)
 def mapping(gs):return{n:i for i,g in enumerate(gs)for n in g}
 def dag(unit):return all(t not in core or unit[t]<=unit[n]for n in core for t in calls[n])
 assignments=[];best=None;trials=0
 def place(index,groups,history):
  nonlocal best,trials
  if best is not None and best[0]==0:return
  unit=mapping(groups)
  if index==len(added):
   trials+=1;ds=all_details(groups)
   if not dag(unit):return
   score=sum(d['excess']for d in ds)
   if cost(ds)>32768:score+=(cost(ds)-32768)/32768
   item=(score,cost(ds),[set(g)for g in groups],list(history))
   if best is None or item[:2]<best[:2]:best=item
   return
  n=added[index];low=max((unit[t]for t in calls[n]if t in unit),default=0);high=min((unit[u]for u in users[n]if u in unit),default=len(groups)-1)
  choices=[]
  for dst in range(low,high+1):
   d=detail(groups[dst]|{n},dst);old_d=detail(groups[dst],dst)
   choices.append((d['excess'],d['cost']-old_d['cost'],d['metrics']['functions'],dst))
  for _,_,_,dst in sorted(choices):
   groups[dst].add(n);history.append(dict(function=n,destination=dst,body=pin(core[n])))
   place(index+1,groups,history);history.pop();groups[dst].remove(n)
   if best is not None and best[0]==0:return
 place(0,[set(g)for g in groups0],[])
 need(best is not None,'old31 module DAG can carry the actual new helper dependencies')
 _,_,groups,placements=best;moves=[];initial_details=all_details(groups)
 for iteration in range(512):
  ds=all_details(groups);current_cost=cost(ds);bad=[i for i,d in enumerate(ds)if not d['valid']]
  if not bad and current_cost<=32768:break
  unit=mapping(groups);choices=[]
  candidates=bad if bad else range(len(groups))
  for src in candidates:
   for n in sorted(groups[src],key=position.__getitem__):
    if len(groups[src])==1:continue
    low=max((unit[t]for t in calls[n]if t in core),default=0);high=min((unit[u]for u in users[n]),default=len(groups)-1)
    source=detail(groups[src]-{n},src)
    for dst in range(low,high+1):
     if dst==src:continue
     target=detail(groups[dst]|{n},dst)
     if not target['valid']:continue
     new_cost=current_cost+source['cost']+target['cost']-ds[src]['cost']-ds[dst]['cost']
     if new_cost>32768 and current_cost<=32768:continue
     if bad and source['excess']>=ds[src]['excess']:continue
     if not bad and new_cost>=current_cost:continue
     score=(source['excess']-ds[src]['excess'],new_cost-current_cost,target['metrics']['functions'],position[n],src,dst)
     choices.append((score,n,src,dst,new_cost,source,target))
  if not choices:break
  _,n,src,dst,new_cost,source,target=min(choices,key=lambda x:x[0])
  groups[src].remove(n);groups[dst].add(n)
  moves.append(dict(function=n,source=src,destination=dst,body=pin(core[n]),external_calls_after=new_cost,source_metrics=source['metrics'],destination_metrics=target['metrics']))
 final_details=all_details(groups);unit=mapping(groups)
 if not all(d['valid']for d in final_details)or cost(final_details)>32768:
  (a.output/'capacity-failure.json').write_bytes(js(dict(status='SUCCESSOR31_REQUIRES_FURTHER_WHOLE_FUNCTION_REPAIR',source=CURRENT,added=added,delta=delta,placements=placements,moves=moves,units=[dict(name=names[i],**d['metrics'],valid=d['valid'])for i,d in enumerate(final_details)],external_calls=cost(final_details),inputs=ledger,audit=audit)))
  raise SystemExit(2)
 need(len(groups)==29 and all(groups)and set(unit)==set(core)and dag(unit),'complete unchanged31 acyclic namespaces')
 after=[parent_units[0]]
 for i,g in enumerate(groups):
  d=final_details[i];body=d['header']+b''.join(decl[t]for t in sorted(d['imports']))+b''.join(core[n]for n in d['local'])
  B.parse_source(body,unit=True);after.append((names[i],body))
 after.append(parent_units[-1])
 out=a.output/'partition';(out/'units').mkdir(parents=True);(out/'runtime.hepta').write_bytes(current)
 manifest=dict(m,name='fixed_successor_complete_31_unit_carry_v1',runtime=dict(m['runtime'],sha256=pin(current)['sha256'],functions=len(core),instructions=sum(metrics[n][0]for n in core),blocks=sum(metrics[n][1]for n in core)),units=[])
 for name,body in after:
  path='units/'+name+'.hepta';(out/path).write_bytes(body);manifest['units'].append(dict(name=name,path=path,sha256=B.sha(body)))
 mr=B.json_bytes(manifest);(out/'manifest.json').write_bytes(mr)
 actual,uu,checked=B.check_sources(manifest,out,B.read_file);need(actual==current and len(uu)==31 and checked['functions']==CURRENT_FUNCTIONS,'whole current original parser and source limits')
 actual_calls=0
 for _,body in after:
  imports=B.parse_source(body,unit=True)['imports'];actual_calls+=sum(t.decode()in imports for t in B.CALL.findall(body))
 need(actual_calls==cost(final_details)and actual_calls<=32768,'exact all current call operands')
 parent_inverse=[]
 for name,body in parent_units[1:-1]:
  q=B.parse_source(body,unit=True);ns=list(q['definitions']);ims=sorted(q['imports'])
  restored=f"hia-asm.v1 hepta.hia.program.v8 {name}\nexports({','.join(ns)})\n".encode()+b''.join(olddecl[t]for t in ims)+b''.join(oldcore[n]for n in ns)
  need(restored==body,'complete immutable parent31 unit inverse')
  parent_inverse.append(dict(name=name,before=pin(body),whole_inverse=True))
 for path,body in list(raws.items()):need(read(path)==body,'all complete actual inputs unchanged')
 result=dict(schema='heptatorch.successor-fixed-31-unit-carry.v1',status='PASS_COMPLETE_SUCCESSOR_BODIES_ALL_ORIGINAL_LIMITS_AND_31_UNITS_ONLY',source=CURRENT,parent_source=OLD,parent_report=OLD_REPORT,parent_manifest=OLD_MANIFEST,manifest=pin(mr),functions=len(core),units=31,external_calls=actual_calls,headroom=32768-actual_calls,original_limits=B.LIMITS,additional_instruction_limit=7000,global_patch_capacity=32768,source_check=checked,body_delta=delta,new_helper_placements=placements,whole_function_relief=moves,complete_helper_assignment_trials=trials,all_original_111_moves_replayed=True,complete_original_move_recheck=move_recheck,all90_original32_unit_inverses=inverses,all29_parent31_unit_inverses=parent_inverse,initial_unit_metrics=[d['metrics']for d in initial_details],final_unit_metrics=[d['metrics']for d in final_details],all_support_bytes_unchanged=True,all_actual_input_bytes_modes_and_identities_unchanged=True,inputs=ledger,audit=audit,native_executed=False,numerical_qualification_granted=False,elapsed=time.monotonic()-started)
 (a.output/'report.json').write_bytes(js(result))
 print(json.dumps({k:result[k]for k in('status','source','units','external_calls','headroom','elapsed')},sort_keys=True),flush=True)
if __name__=='__main__':main()
