#!/usr/bin/env python3
"""Project statically reachable core bodies for the unchanged public Owner ABI."""
import argparse,hashlib,importlib.util,json,re
from pathlib import Path
HERE=Path(__file__).resolve().parent
BUILDER=HERE/'capacity/frozen-builder/tools/current_runtime/integrated_is_set_to1317_v1/build_portable.py'
SUPPORT=BUILDER.parent
STATIC_OPS=frozenset('bit.and bit.or bit.xor bool.and bool.not bool.or borrow.mut borrow.read buffer.copy_range buffer.fill_range buffer.len buffer.load buffer.move_within buffer.store buffer.try_new call compare.eq compare.ge compare.gt compare.le compare.lt compare.ne const int.add.checked int.add.wrap int.cast int.div.checked int.mul.checked int.mul.wrap int.rem.checked int.shl.checked int.shr.checked int.sub.wrap loan.end owner.drop select'.split())
PINS={'builder':(18770,'46cd0f9365409c04cec2d79c4154183febd50e386aa47b72d9db607050d1bb71'),'owners':(20509,'7270186475f7cabcf7ebd35d70b7a17f47e1d7335cc50fb9e5d72da04ece3806'),'rng03':(23515,'7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865')}
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def need(v,m):
 if not v:raise ValueError(m)
def check_pin(name,raw):need((len(raw),hashlib.sha256(raw).hexdigest())==PINS[name],'complete unchanged '+name)
def graph(B,source,owners,rng):
 modules={'core':B.parse_source(source),'owners':B.parse_source(owners,unit=True),'rng03':B.parse_source(rng,unit=True)};definitions={};exported={};edges={}
 for module,parsed in modules.items():
  for name,body in parsed['definitions'].items():definitions[module,name]=body
  exports=parsed['definitions'] if module=='core' else parsed['exports']
  for name in exports:
   need(name not in exported,'unique global function export');exported[name]=(module,name)
 for key,body in definitions.items():
  module,name=key;targets=[];calls=B.CALL.findall(body)
  operations={x.decode() for x in re.findall(rb' = ([a-zA-Z0-9_.]+)\(',body)};need(operations<=STATIC_OPS,'no indirect calls or function-address operations')
  need(len(calls)==len(re.findall(rb' = call\(',body)),'every call has one complete static target')
  for raw in calls:
   target=raw.decode();local=(module,target)
   need(local in definitions or target in exported,'complete static call resolution')
   targets.append(local if local in definitions else exported[target])
  edges[key]=targets
 roots=[('owners',n) for n in modules['owners']['exports']]+[('rng03',n) for n in modules['rng03']['exports']]
 need(set(n for m,n in roots if m=='owners')=={'step','close'},'complete fixed public native Owner exports')
 reached=set();pending=list(roots)
 while pending:
  key=pending.pop()
  if key in reached:continue
  need(key in definitions,'defined public root');reached.add(key);pending.extend(edges[key])
 return modules,definitions,edges,roots,reached
def verify(B,parent,projected,owners,rng,removed):
 modules,definitions,edges,roots,reached=graph(B,parent,owners,rng);original=modules['core']['definitions'];kept=B.parse_source(projected)['definitions'];names=list(original);expected={n for n in names if ('core',n) in reached}
 need(set(kept)==expected,'retain exactly the complete reachable core closure');need(set(removed)==set(original)-expected,'complete unreachable removal list')
 for name,body in kept.items():need(body==original[name],'whole reachable function body unchanged')
 for name,body in removed.items():need(body==original[name],'whole removed original body retained')
 header=parent[:parent.index(b'fn ')];need(header+b''.join(original.values())==parent,'complete original grammar and byte partition')
 restored=header+b''.join(kept[n] if n in kept else removed[n] for n in names);need(restored==parent,'complete whole-source removal inverse')
 need(projected==header+b''.join(original[n] for n in names if n in expected),'preserve original order and every nonremoved byte')
 need(('rng03','getr') in definitions and ('core','getr') in definitions,'both distinct local getr definitions')
 need(all(target[0]=='rng03' for key,targets in edges.items() if key[0]=='rng03' for target in targets if target[1]=='getr'),'local support name precedence retained')
 return dict(roots=['::'.join(k) for k in roots],reachable=['::'.join(k) for k in sorted(reached)],parent_functions=len(original),functions=len(kept),removed_functions=len(removed),removed_bytes=sum(len(b) for b in removed.values()),full_original_inverse=True,all_reachable_bodies_byte_identical=True,all_support_modules_unchanged=True,all_named_calls_resolved=True,local_function_namespaces_preserved=True)
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--source',type=Path,required=True);ap.add_argument('--source-sha256',required=True);ap.add_argument('--output',type=Path,required=True);ap.add_argument('--builder',type=Path,required=True);a=ap.parse_args();global BUILDER,SUPPORT;BUILDER=a.builder.resolve();SUPPORT=BUILDER.parent;original=a.source.read_bytes();need(pin(original)['sha256']==a.source_sha256,'complete original source identity')
 builder=BUILDER.read_bytes();owners=(SUPPORT/'owners.hepta').read_bytes();rng=(SUPPORT/'rng03.hepta').read_bytes()
 for name,raw in [('builder',builder),('owners',owners),('rng03',rng)]:check_pin(name,raw)
 spec=importlib.util.spec_from_file_location('unchanged_complete_source_builder',BUILDER);B=importlib.util.module_from_spec(spec);spec.loader.exec_module(B)
 modules,definitions,edges,roots,reached=graph(B,original,owners,rng);core=modules['core']['definitions'];removed={n:b for n,b in core.items() if ('core',n) not in reached};header=original[:original.index(b'fn ')]
 projected=header+b''.join(b for n,b in core.items() if n not in removed);proof=verify(B,original,projected,owners,rng,removed);refused=[]
 def negative(name,parent=original,candidate=projected,discarded=None):
  try:verify(B,parent,candidate,owners,rng,removed if discarded is None else discarded)
  except (ValueError,AssertionError,KeyError):refused.append(name);return
  raise ValueError('negative control accepted '+name)
 live=next(n for n in core if n not in removed);negative('remove-publicly-reachable-body',candidate=projected.replace(core[live],b'',1),discarded={**removed,live:core[live]})
 dead=next(iter(removed));negative('discard-missing-original',discarded={n:b for n,b in removed.items() if n!=dead})
 negative('alter-retained-body',candidate=projected.replace(b'effects(',b'effects(trap,',1))
 negative('reinsert-unreachable-body',candidate=projected+removed[dead],discarded={n:b for n,b in removed.items() if n!=dead})
 negative('mutate-removal-body',discarded={**removed,dead:removed[dead]+b'\n'})
 a.output.mkdir(parents=True,exist_ok=False);(a.output/'removed').mkdir();(a.output/'aggregate.hepta').write_bytes(projected)
 for name,body in removed.items():(a.output/'removed'/(name+'.hepta')).write_bytes(body)
 report=dict(schema='heptatorch.owner-static-reachability.v1',status='PASS_COMPLETE_SOURCE_PROJECTION_ONLY',source=pin(original),projected=pin(projected),proof=proof,negative_controls=refused,original_order=list(core),removed={n:pin(b) for n,b in removed.items()},unchanged_builder=pin(builder),unchanged_owners=pin(owners),unchanged_rng=pin(rng),compiler_executed=False,native_executed=False,numerical_qualification_granted=False,whole_pytorch_rewrite_complete=False)
 (a.output/'report.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n');print(json.dumps({k:report[k] for k in ('status','source','projected','negative_controls')}|{k:proof[k] for k in ('parent_functions','functions','removed_functions','removed_bytes')}))
if __name__=='__main__':raise SystemExit(main())
