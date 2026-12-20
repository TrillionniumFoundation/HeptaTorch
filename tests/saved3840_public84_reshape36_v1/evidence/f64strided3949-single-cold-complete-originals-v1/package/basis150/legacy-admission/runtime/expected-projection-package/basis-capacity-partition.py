#!/usr/bin/env python3
"""Pack unchanged HIA bodies under the original global linker patch capacity."""
from collections import Counter
from pathlib import Path
import hashlib,importlib.util,json,re,sys,time,types
HERE=Path(__file__).resolve().parent
ORIGINAL=HERE/'frozen-builder/tools/current_runtime/integrated_is_set_to1317_v1/partition_portable.py'
ORIGINAL_SHA='b82846dd36ffb9d6891e6da69fd97288efcbe11706a5f69f86f8f381ca5b5da9'
BUILD_SHA='46cd0f9365409c04cec2d79c4154183febd50e386aa47b72d9db607050d1bb71'
PATCH_CAPACITY=32768
def need(value,message):
 if not value:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def pack(runtime,rng,owners,prefix,B,original_partition):
 parsed=B.parse_source(runtime);core=parsed['definitions'];original=original_partition(runtime,rng,owners,prefix)
 ordered=[n for _,raw in original[1:-1] for n in B.parse_source(raw,unit=True)['definitions']]
 assert len(ordered)==len(set(ordered))==len(core)
 position={n:i for i,n in enumerate(ordered)};support=B.parse_source(rng,unit=True);external=set(support['exports'])
 decl={n:re.sub(rb' entry\(\w+\)$',b' external()',(support['definitions'][n] if n in external else core[n]).split(b'\n')[0])+b'\n' for n in set(core)|external}
 calls={n:Counter(x.decode() for x in B.CALL.findall(core[n])) for n in ordered}
 assert all(t in external or position[t]<position[n] for n in ordered for t in calls[n])
 metrics={n:(core[n].count(b' = '),len(re.findall(rb'^block ',core[n],re.M))) for n in ordered}
 n=len(ordered);best=[None]*(n+1);parent=[None]*(n+1);best[0]=(0,0);started=time.monotonic();edges=0;graph=[[] for _ in range(n)]
 for i in range(n):
  assert best[i] is not None
  local=set();imports=set();bodybytes=exportbytes=instructions=blocks=outside=0
  for j in range(i,n):
   name=ordered[j];local.add(name);imports.discard(name);imports.update(t for t in calls[name] if t not in local)
   instructions+=metrics[name][0];blocks+=metrics[name][1];bodybytes+=len(core[name]);exportbytes+=len(name)+(j>i)
   outside+=sum(c for t,c in calls[name].items() if t not in local)
   size=len(('hia-asm.v1 hepta.hia.program.v8 '+prefix+'_00\nexports(').encode())+exportbytes+2+bodybytes+sum(len(decl[t]) for t in imports)
   if instructions>7000:break  # Additional conservative object-emission budget; every original limit remains checked below.
   if any(v>B.LIMITS[k] for k,v in [('instructions',instructions),('blocks',blocks),('functions',len(local|imports)),('source_bytes',size)]):break
   edges+=1;graph[i].append((j+1,outside));score=(best[i][0]+outside,best[i][1]+1)
   if best[j+1] is None or score<best[j+1]:best[j+1]=score;parent[j+1]=i
 fixed_cost=sum(sum(t.decode() in B.parse_source(raw,unit=True)['imports'] for t in B.CALL.findall(raw)) for _,raw in (original[0],original[-1]));infinite=10**12;distance=[infinite]*(n+1);distance[0]=0;backs=[];frontier=[]
 for count in range(1,B.LIMITS['objects']-1):
  next_distance=[infinite]*(n+1);back=[None]*(n+1)
  for start,value in enumerate(distance[:-1]):
   if value==infinite:continue
   for end,cost in graph[start]:
    proposal=value+cost
    if proposal<next_distance[end]:next_distance[end]=proposal;back[end]=start
  backs.append(back);frontier.append(dict(core_units=count,external_calls=None if next_distance[n]==infinite else next_distance[n]+fixed_cost))
  distance=next_distance
  if distance[n]+fixed_cost<=PATCH_CAPACITY:break
 else:raise ValueError('no source partition under all original capacities')
 best[n]=(distance[n],count);ends=[];cursor=n
 for index in reversed(range(count)):
  start=backs[index][cursor];assert start is not None;ends.append((start,cursor));cursor=start
 assert cursor==0
 ends.reverse();assert len(ends)+2<=B.LIMITS['objects'];units=[('rng03',rng)]
 for index,(i,j) in enumerate(ends):
  names=ordered[i:j];imports=set().union(*(set(calls[n]) for n in names))-set(names);name=f'{prefix}_{index:02d}'
  raw=(f"hia-asm.v1 hepta.hia.program.v8 {name}\nexports({','.join(names)})\n".encode()+b''.join(decl[t] for t in sorted(imports))+b''.join(core[t] for t in names))
  B.parse_source(raw,unit=True);units.append((name,raw))
 units.append(('owners',owners))
 def census(seq):
  rows=[]
  for name,raw in seq:
   u=B.parse_source(raw,unit=True);c=sum(t.decode() in u['imports'] for t in B.CALL.findall(raw))
   rows.append(dict(name=name,bytes=len(raw),sha256=B.sha(raw),functions=u['functions'],signatures=len(u['signatures']),blocks=u['blocks'],instructions=u['instructions'],external_calls=c))
  return sum(r['external_calls'] for r in rows),rows
 oldcost,oldrows=census(original);newcost,newrows=census(units)
 assert newcost==best[-1][0]+fixed_cost and newcost<=PATCH_CAPACITY
 report=dict(schema='heptatorch.complete-source-partition-capacity.v1',status='PASS_SOURCE_ONLY',source=pin(runtime),functions=len(core),original_units=len(original),units=len(units),original_external_call_sites=oldcost,external_call_sites=newcost,global_patch_capacity=PATCH_CAPACITY,conservative_instruction_ceiling=7000,all_original_unit_limits_preserved=True,original_unit_limits=B.LIMITS,whole_aggregate_bytes_unchanged=True,all_complete_function_bodies_unchanged=True,original_topological_order_unchanged=True,unchanged_support_sources=True,objective=['minimum_unit_count_under_original_capacity','minimum_external_call_sites_at_that_count'],candidate_edges=edges,frontier=frontier,boundaries=ends,original_source_units=oldrows,source_units=newrows,actual_object_relocation_count_verified=False,compiler_executed=False,linker_executed=False,native_executed=False,numerical_qualification_granted=False)
 return units,report

def derive(original):
 need(pin(original)==dict(bytes=7800,sha256=ORIGINAL_SHA),'whole original frozen partition source')
 start=original.index(b'def partition(runtime, rng, owners, prefix):\n');stop=original.index(b'\n\ndef main():',start)
 before=original[start:stop]
 after=b'''def partition(runtime, rng, owners, prefix):
    units, report = _CAPACITY_PACK(runtime, rng, owners, prefix, build, _ORIGINAL_PARTITION)
    _CAPACITY_REPORT.clear()
    _CAPACITY_REPORT.update(report)
    _CAPACITY_REPORT['complete_original_partition_source_inverse'] = True
    _CAPACITY_REPORT['partition_derivation'] = _CAPACITY_DERIVATION
    return units
'''
 marker=b'    runtime, rng, owners = [inputs[p.resolve()] for p in (args.runtime, args.rng, args.owners)]\n'
 report_marker=b'    (out / "partition.json").write_bytes(build.json_bytes(report))\n'
 edits=[(before,after),(marker,b'    inputs.update(_CAPACITY_INPUTS)\n'+marker),
        (report_marker,b'    report["partition_capacity"] = _CAPACITY_REPORT\n'+report_marker)]
 derived=original;records=[]
 for old,new in edits:
  need(derived.count(old)==1,'single full partition derivation context')
  records.append(dict(before=old.decode('ascii'),after=new.decode('ascii'),occurrences=1,
                      offset_before=derived.index(old),offset_after=derived.index(old)))
  derived=derived.replace(old,new,1)
 recovered=derived
 for old,new in reversed(edits):
  need(recovered.count(new)==1,'single complete inverse partition context');recovered=recovered.replace(new,old,1)
 need(recovered==original,'whole original7800-byte source inverse')
 proof=dict(schema='heptatorch.partition-capacity.complete-source-derivation.v1',original=pin(original),derived=pin(derived),
   complete_original_file_inverse=True,original_outer_source_manifest_body_ABI_DAG_and_unit_checks_preserved=True,
   all_original_limits_preserved=True,linker_patch_capacity_unchanged=PATCH_CAPACITY,
   new_source_planner_frozen_in_wrapper=True,edits=records)
 return derived,proof

def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated checked source partition')
 original=ORIGINAL.read_bytes();derived,proof=derive(original)
 inverse_path=HERE/'partition-inverse.json';inverse_raw=inverse_path.read_bytes()
 need(json.loads(inverse_raw)==proof,'whole frozen source derivation')
 build_raw=(ORIGINAL.parent/'build_portable.py').read_bytes()
 need(hashlib.sha256(build_raw).hexdigest()==BUILD_SHA,'whole original frozen source checker')
 spec=importlib.util.spec_from_file_location('capacity_whole_original_partition',ORIGINAL)
 basis=importlib.util.module_from_spec(spec);spec.loader.exec_module(basis)
 wrapper=Path(__file__).resolve();wrapper_raw=wrapper.read_bytes()
 module=types.ModuleType('capacity_complete_original_partition_outer');module.__file__=str(ORIGINAL)
 module.__dict__.update(_CAPACITY_PACK=pack,_ORIGINAL_PARTITION=basis.partition,_CAPACITY_REPORT={},
    _CAPACITY_DERIVATION=proof,_CAPACITY_INPUTS={wrapper:wrapper_raw,inverse_path:inverse_raw})
 exec(compile(derived,str(ORIGINAL)+':whole-capacity-partition-derivation','exec',dont_inherit=True,optimize=0),module.__dict__)
 result=module.main()
 need(ORIGINAL.read_bytes()==original and wrapper.read_bytes()==wrapper_raw and inverse_path.read_bytes()==inverse_raw and
      (ORIGINAL.parent/'build_portable.py').read_bytes()==build_raw,'all complete partition inputs unchanged')
 return result

if __name__=='__main__':raise SystemExit(main())
