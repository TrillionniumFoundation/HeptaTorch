#!/usr/bin/env python3
"""Eliminate a complete function unit with explicit two-function capacity relief under unchanged limits."""
from pathlib import Path
from collections import Counter,defaultdict
import argparse,hashlib,importlib.util,json,os,random,re,stat,sys,time
SOURCE=dict(bytes=11699917,sha256='73f9fc8fab5c74dad2ba6f11bfe2fb26a2cb56d43a367d9d8195b765b5f86045')
BUILDER=dict(bytes=18770,sha256='46cd0f9365409c04cec2d79c4154183febd50e386aa47b72d9db607050d1bb71')
CAPACITY=dict(bytes=9154,sha256='a630e0770b048f593296d257bfe91cde8d15a758cfe3bcca0b2cf0f6051ab563')
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def js(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def need(v,m):
 if not v:raise ValueError(m)
def module(path,name):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated checked source search')
 p=argparse.ArgumentParser(allow_abbrev=False)
 for n in('input','refined','original','runtime','basis','output'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();need(not a.output.exists(),'new independent source partition');os.umask(0o022);a.output.mkdir(parents=True,exist_ok=False)
 started=time.monotonic();ledger={};raws={}
 def read(path,expected=None):
  path=Path(path).absolute();s=path.lstat();ident=lambda x:[x.st_dev,x.st_ino,x.st_size,stat.S_IMODE(x.st_mode),x.st_nlink,x.st_mtime_ns,x.st_ctime_ns]
  need(path.resolve(strict=True)==path and stat.S_ISREG(s.st_mode)and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==420,'complete ordinary source input')
  raw=path.read_bytes();need(ident(s)==ident(path.lstat())and len(raw)==s.st_size,'stable complete source')
  if expected is not None:need(pin(raw)['sha256']==(expected if isinstance(expected,str)else expected['sha256']),'whole frozen source SHA')
  key=str(path);row=dict(**pin(raw),mode=420,physical_identity=ident(s));need(key not in ledger or(ledger[key]==row and raws[key]==raw),'same complete source input')
  ledger[key]=row;raws[key]=raw;return raw
 builder=a.basis/'frozen-builder/tools/current_runtime/integrated_is_set_to1317_v1/build_portable.py'
 capacity=a.basis/'partition.py';need(pin(read(builder))==BUILDER and pin(read(capacity))==CAPACITY,'whole original algorithms')
 B=module(builder,'evacuate_original_B');C=module(capacity,'evacuate_original_C');read(Path(__file__))
 runtime=read(a.runtime,SOURCE);need(pin(runtime)==SOURCE,'whole exact current aggregate')
 core=B.parse_source(runtime)['definitions'];need(len(core)==3716,'whole3716 function population')
 captures={}
 for label,directory in [('input',a.input),('refined',a.refined),('original',a.original)]:
  raw=read(directory/'manifest.json');manifest=json.loads(raw);checked_runtime,units,summary=B.check_sources(manifest,directory,read)
  need(checked_runtime==runtime and len(units)==32 and summary['functions']==3716,'entire original32 source namespace')
  captures[label]=(raw,manifest,[(e['name'],b)for e,b,_ in units],summary)
 before=captures['input'][2];refined=captures['refined'][2]
 prefix=before[1][0].rsplit('_',1)[0]
 def exact_original(r,rng,owners,want):
  need(r==runtime and rng==refined[0][1]and owners==refined[-1][1]and want==prefix,'exact complete refined input order');return refined
 reproduced,capacity_result=C.pack(runtime,refined[0][1],refined[-1][1],prefix,B,exact_original)
 need(reproduced==before,'entire failed32 DP units actually reproduced')
 capacity_raw=read(a.input/'unchanged-capacity-algorithm-report.json')
 need(B.json_bytes(capacity_result)==capacity_raw and capacity_result['units']==32 and capacity_result['external_call_sites']==31757,'whole unchanged failed32 capacity report')
 original_raw=read(a.original/'partition.json');original_report=json.loads(original_raw)
 need(original_report['partition_capacity']['source']==SOURCE and original_report['partition_capacity']['units']==32
  and original_report['partition_capacity']['global_patch_capacity']==32768
  and original_report['partition_capacity']['conservative_instruction_ceiling']==7000
  and original_report['partition_capacity']['original_unit_limits']==B.LIMITS,'all original unit limits')
 rng=B.parse_source(before[0][1],unit=True);external=set(rng['exports'])
 order=[n for _,body in before[1:-1]for n in B.parse_source(body,unit=True)['definitions']]
 need(len(order)==len(set(order))==len(core),'unique all complete functions')
 position={n:i for i,n in enumerate(order)}
 calls={n:Counter(t.decode()for t in B.CALL.findall(core[n]))for n in order};users=defaultdict(Counter)
 for n,targets in calls.items():
  for t,count in targets.items():
   need(t in external or position[t]<position[n],'complete acyclic function order')
   if t in core:users[t][n]+=count
 decl={n:re.sub(rb' entry\(\w+\)$',b' external()',(rng['definitions'][n]if n in external else core[n]).split(b'\n')[0])+b'\n'for n in set(core)|external}
 metrics={n:(core[n].count(b' = '),len(re.findall(rb'^block ',core[n],re.M)),len(core[n]))for n in order}
 base_groups=[set(B.parse_source(raw,unit=True)['definitions'])for _,raw in before[1:-1]]
 fixed=sum(sum(t.decode()in B.parse_source(raw,unit=True)['imports']for t in B.CALL.findall(raw))for _,raw in(before[0],before[-1]))
 def detail(group,name):
  local=sorted(group,key=position.__getitem__);imports=set().union(*(set(calls[n])for n in local))-group if group else set()
  ins=sum(metrics[n][0]for n in local);blocks=sum(metrics[n][1]for n in local)
  header=f"hia-asm.v1 hepta.hia.program.v8 {name}\nexports({','.join(local)})\n".encode()
  size=len(header)+sum(len(decl[t])for t in imports)+sum(metrics[n][2]for n in local)
  values=dict(source_bytes=size,functions=len(group|imports),instructions=ins,blocks=blocks)
  valid=(not group)or(ins<=7000 and all(values[k]<=B.LIMITS[k]for k in values))
  cost=sum(c for n in local for t,c in calls[n].items()if t not in group)
  return valid,cost,values,local,imports,header
 def total(groups):return fixed+sum(detail(g,before[i+1][0])[1]for i,g in enumerate(groups))
 need(total(base_groups)==31757,'whole original actual external call count')
 candidates=sorted(range(len(base_groups)),key=lambda i:(len(base_groups[i]),sum(metrics[n][0]for n in base_groups[i]),i))
 trace=[];success=None
 for variant in range(6):
  for target in [22,16,18,23]:
   groups=[set(g)for g in base_groups];unit={n:i for i,g in enumerate(groups)for n in g};moves=[];cost=31757;rng_random=random.Random(1000003*variant+target)
   while groups[target]:
    cache={};choices=[]
    for n in sorted(groups[target],key=position.__getitem__):
     low=max((unit[t]for t in calls[n]if t in core),default=0);high=min((unit[u]for u in users[n]),default=len(groups)-1)
     src_after=groups[target]-{n};src=detail(src_after,before[target+1][0]);old_src=detail(groups[target],before[target+1][0])
     if not src[0]:continue
     for dst in range(low,high+1):
      if dst==target:continue
      dest=detail(groups[dst]|{n},before[dst+1][0])
      if not dest[0]:continue
      old_dst=cache.setdefault(dst,detail(groups[dst],before[dst+1][0]))
      change=src[1]+dest[1]-old_src[1]-old_dst[1]
      if cost+change>32768:continue
      signatures=dest[2]['functions'];removed=old_src[2]['functions']-src[2]['functions']
      mode=variant%6
      scores=[(change,-removed,signatures,abs(dst-target),position[n],dst),
       (-removed,change,signatures,abs(dst-target),position[n],dst),
       (-metrics[n][0],change,signatures,abs(dst-target),position[n],dst),
       (signatures,change,-removed,abs(dst-target),position[n],dst),
       (abs(dst-target),change,-removed,signatures,position[n],dst),
       (rng_random.random(),change,-removed,signatures,position[n],dst)]
      score=scores[mode]if variant<6 else(scores[mode][0],rng_random.random(),*scores[mode][1:])
      choices.append((score,n,dst,change,src[2],dest[2]))
    if not choices:
     pairs=[];old_src=detail(groups[target],before[target+1][0])
     for n in sorted(groups[target],key=position.__getitem__):
      low=max((unit[t]for t in calls[n]if t in core),default=0);high=min((unit[u]for u in users[n]),default=len(groups)-1)
      src=detail(groups[target]-{n},before[target+1][0])
      if not src[0]:continue
      for dst in range(low,high+1):
       if dst==target:continue
       old_dst=detail(groups[dst],before[dst+1][0])
       for u in sorted(groups[dst],key=position.__getitem__):
        incoming=detail((groups[dst]-{u})|{n},before[dst+1][0])
        if not incoming[0]:continue
        low_u=max((unit[t]for t in calls[u]if t in core),default=0)
        high_u=min((unit[v]for v in users[u]),default=len(groups)-1)
        departed=detail(groups[dst]-{u},before[dst+1][0])
        if not departed[0]:continue
        for other in range(low_u,high_u+1):
         if other in(target,dst):continue
         displaced=detail(groups[other]|{u},before[other+1][0])
         if not displaced[0]:continue
         def future(v):return dst if v==n else other if v==u else unit[v]
         if any(t in core and future(t)>dst for t in calls[n])or any(future(v)<dst for v in users[n]):continue
         if any(t in core and future(t)>other for t in calls[u])or any(future(v)<other for v in users[u]):continue
         old_other=detail(groups[other],before[other+1][0])
         first_delta=departed[1]+displaced[1]-old_dst[1]-old_other[1]
         delta=src[1]+incoming[1]+displaced[1]-old_src[1]-old_dst[1]-old_other[1]
         if cost+first_delta>32768 or cost+delta>32768:continue
         score=(delta,incoming[2]['functions']+displaced[2]['functions'],abs(dst-target)+abs(other-dst),position[n],position[u],dst,other)
         pairs.append((score,n,u,dst,other,delta,first_delta,departed[2],displaced[2],src[2],incoming[2]))
     if not pairs:break
     _,n,u,dst,other,delta,first_delta,departed_metrics,displaced_metrics,source_metrics,incoming_metrics=min(pairs,key=lambda x:x[0])
     groups[dst].remove(u);groups[other].add(u);unit[u]=other;cost+=first_delta
     moves.append(dict(function=u,source=dst,destination=other,external_call_delta=first_delta,body=pin(core[u]),source_metrics=departed_metrics,destination_metrics=displaced_metrics,reason='whole-function capacity relief'))
     groups[target].remove(n);groups[dst].add(n);unit[n]=dst;cost+=delta-first_delta
     moves.append(dict(function=n,source=target,destination=dst,external_call_delta=delta-first_delta,body=pin(core[n]),source_metrics=source_metrics,destination_metrics=incoming_metrics,reason='evacuate target after whole-function relief'))
     need(cost==total(groups)and cost<=32768,'complete explicit two-move call accounting')
     print(json.dumps(dict(target=target,variant=variant,remaining=len(groups[target]),relieved_function=u,evacuated_function=n,calls=cost,elapsed=time.monotonic()-started),sort_keys=True),flush=True)
     continue
    _,n,dst,change,sm,dm=min(choices,key=lambda x:x[0])
    groups[target].remove(n);groups[dst].add(n);unit[n]=dst;cost+=change
    moves.append(dict(function=n,source=target,destination=dst,external_call_delta=change,body=pin(core[n]),source_metrics=sm,destination_metrics=dm))
   row=dict(variant=variant,target=target,remaining=len(groups[target]),remaining_functions=sorted(groups[target]),moves=len(moves),external_calls=cost,elapsed=time.monotonic()-started);trace.append(row)
   print(json.dumps(row,sort_keys=True),flush=True)
   if not groups[target]:
    success=(groups,moves,target,variant,cost);break
  if success:break
 if success is None:
  (a.output/'search-failure.json').write_bytes(js(dict(status='SOURCE_VALID_31_UNIT_TARGET_NOT_MET',trace=trace,inputs=ledger,source=SOURCE,native_executed=False)))
  raise SystemExit(2)
 groups,moves,target,variant,cost=success;groups=[g for g in groups if g]
 need(len(groups)==29,'exact29 current core units')
 unit={n:i for i,g in enumerate(groups)for n in g};need(set(unit)==set(core),'all original3716 exports')
 need(all(t not in core or unit[t]<=unit[n]for n in order for t in calls[n]),'all module edges acyclic and ordered')
 after=[before[0]]
 for i,g in enumerate(groups):
  name=f'{prefix}_{i:02d}';valid,_,values,local,imports,header=detail(g,name);need(valid and g,'every original source constraint')
  raw=header+b''.join(decl[t]for t in sorted(imports))+b''.join(core[n]for n in local);B.parse_source(raw,unit=True)
  after.append((name,raw))
 after.append(before[-1]);need(len(after)==31 and after[0]==before[0]and after[-1]==before[-1],'support untouched and31 total units')
 out=a.output/'partition';(out/'units').mkdir(parents=True);(out/'runtime.hepta').write_bytes(runtime)
 manifest=dict(captures['input'][1],name='complete_whole_function_evacuated3920_v1',units=[])
 for name,raw in after:
  path='units/'+name+'.hepta';(out/path).write_bytes(raw);manifest['units'].append(dict(name=name,path=path,sha256=B.sha(raw)))
 (out/'manifest.json').write_bytes(B.json_bytes(manifest));checked_runtime,checked_units,checked=B.check_sources(manifest,out,B.read_file)
 need(checked_runtime==runtime,'whole final runtime unchanged')
 actual_calls=0
 for _,raw in after:
  final_unit=B.parse_source(raw,unit=True)
  actual_calls+=sum(t.decode()in final_unit['imports']for t in B.CALL.findall(raw))
 need(actual_calls==cost and cost<=32768,'whole final original patch capacity')
 inverses={}
 for label,(_,_,units,_)in captures.items():
  rows=[]
  for name,raw in units[1:-1]:
   parsed=B.parse_source(raw,unit=True);names=list(parsed['definitions']);imports=sorted(parsed['imports'])
   restored=f"hia-asm.v1 hepta.hia.program.v8 {name}\nexports({','.join(names)})\n".encode()+b''.join(decl[t]for t in imports)+b''.join(core[n]for n in names)
   need(restored==raw,'entire original unit inverse '+label+'/'+name)
   rows.append(dict(name=name,original=pin(raw),original_order=names,original_imports=imports,whole_inverse=True))
  need(units[0]==after[0]and units[-1]==after[-1],'all old support bodies identical');inverses[label]=rows
 for path,raw in list(raws.items()):need(read(path)==raw,'every complete input unchanged')
 result=dict(schema='heptatorch.whole-function-evacuation3920.v1',status='PASS_ALL_ORIGINAL_SOURCE_LIMITS_AND_31_COMPLETE_UNITS_ONLY',source=SOURCE,functions=3716,
  original_units=32,units=31,original_external_calls=31757,external_calls=cost,headroom=32768-cost,global_patch_capacity=32768,additional_instruction_limit=7000,
  original_limits=B.LIMITS,original_capacity_report=pin(capacity_raw),whole_original_DP_reproduced=True,
  manifest=pin(B.json_bytes(manifest)),source_check=checked,whole_original_unit_inverse=inverses,moves=moves,successful_target=target,successful_variant=variant,
  aggregate_and_all_function_bytes_unchanged=True,support_unchanged=True,unique_all_exports=True,module_DAG_acyclic=True,trace=trace,inputs=ledger,
  all_input_physical_identities_unchanged=True,native_executed=False,numerical_qualification_granted=False,elapsed=time.monotonic()-started)
 (a.output/'report.json').write_bytes(js(result));print(json.dumps({k:result[k]for k in('status','units','external_calls','headroom','successful_target','successful_variant','elapsed')},sort_keys=True),flush=True)
if __name__=='__main__':main()
