#!/usr/bin/env python3
"""Correct only first Half/BFloat16 leaf clone-gradient copy versions, preserving the complete2832 parent."""
import argparse,hashlib,json,re
from pathlib import Path
PARENT=dict(bytes=9392484,sha256='97117653d39b2d82601edc0bd0b43ae9234edbd4ae03606921ccd3d0b701a7c7')
TARGET='halfclone2806_accumulate'
ALIAS='halfclone2832_previous_accumulate'
BEFORE='''block first(first_s:mutbuf,first_node:u64,first_contribution:u64)
  v4:u64 = call(first_s,first_node,first_contribution) {"function":"halfclone2806_assign"}
  ret(v4)
'''
AFTER='''block first(first_s:mutbuf,first_node:u64,first_contribution:u64)
  first_p:u64 = call(first_s,first_node) {"function":"dptr"}
  first_opoff:u64 = const() {"value":40}
  first_opat:u64 = int.add.wrap(first_p,first_opoff)
  first_op:u64 = call(first_s,first_opat) {"function":"getw"}
  first_zero:u64 = const() {"value":0}
  first_leaf:bool = compare.eq(first_op,first_zero)
  branch first_leaf first_leaf_check(first_s,first_node,first_contribution) first_assign(first_s,first_node,first_contribution)
block first_leaf_check(copy_s:mutbuf,copy_node:u64,copy_gradient:u64)
  copy_one:u64 = const() {"value":1}
  copy_can:u64 = call(copy_s,copy_gradient,copy_one) {"function":"version_can_bump"}
  copy_valid:bool = compare.eq(copy_can,copy_one)
  branch copy_valid first_leaf_bump(copy_s,copy_node,copy_gradient) bad(copy_s)
block first_leaf_bump(copy_s2:mutbuf,copy_node2:u64,copy_gradient2:u64)
  copy_bumped:u64 = call(copy_s2,copy_gradient2) {"function":"bump_version"}
  copy_expect:u64 = const() {"value":1}
  copy_success:bool = compare.eq(copy_bumped,copy_expect)
  branch copy_success first_assign(copy_s2,copy_node2,copy_gradient2) zero()
block first_assign(first_s2:mutbuf,first_node2:u64,first_contribution2:u64)
  v4:u64 = call(first_s2,first_node2,first_contribution2) {"function":"halfclone2806_assign"}
  ret(v4)
'''
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):
 if isinstance(b,str):b=b.encode()
 return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def functions(s):
 matches=list(re.finditer(r'^fn (\w+)\([^\n]*\n[\s\S]*?^end\n',s,re.M))
 result={m[1]:m[0] for m in matches};need(len(result)==len(matches),'all unique complete function bodies');return result
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--parent',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 raw=a.parent.read_bytes();need(pin(raw)==PARENT,'entire exact2832 HIA')
 text=raw.decode();old=functions(text);need(len(old)==2832 and ALIAS not in text,'entire parent census and fresh alias')
 before=old[TARGET];need(before.count(BEFORE)==1 and AFTER not in before,'unique complete first-assignment block')
 after=before.replace(BEFORE,AFTER)
 alias=before.replace('fn '+TARGET+'(','fn '+ALIAS+'(',1)
 need(after.replace(AFTER,BEFORE)==before and alias.replace('fn '+ALIAS+'(','fn '+TARGET+'(',1)==before,'complete old function inverse')
 need(text.count(before)==1,'unique complete body in whole parent')
 emitted=text.replace(before,after)+alias
 recovered=emitted[:-len(alias)].replace(after,before)
 need(recovered.encode()==raw,'whole2832 source recovered byte for byte')
 current=functions(emitted);need(len(current)==2833 and all(current[n]==body for n,body in old.items() if n!=TARGET),'all other2831 functions untouched')
 def calls(bodies):
  arities={n:0 if not re.match(r'^fn \w+\(([^)]*)\)',b)[1] else len(re.match(r'^fn \w+\(([^)]*)\)',b)[1].split(',')) for n,b in bodies.items()}
  edges={n:set() for n in bodies};outside={}
  for n,b in bodies.items():
   for m in re.finditer(r'\bcall\(([^\n)]*)\) \{"function":"(\w+)"\}',b):
    count=0 if not m[1] else len(m[1].split(','));target=m[2]
    if target in bodies:need(count==arities[target],('exact call arity',n,target));edges[n].add(target)
    else:outside.setdefault(target,set()).add(count)
  active=set();done=set()
  def visit(n):
   need(n not in active,('call cycle',n))
   if n in done:return
   active.add(n)
   for target in edges[n]:visit(target)
   active.remove(n);done.add(n)
  for n in bodies:visit(n)
  return {k:sorted(v) for k,v in outside.items()}
 outside=calls(current);need(outside==calls(old),'all external dependencies unchanged')
 a.output.mkdir(parents=True,exist_ok=False)
 (a.output/'aggregate.hepta').write_bytes(emitted.encode())
 (a.output/'complete-delta.hepta').write_text(after+alias)
 report=dict(schema='heptatorch.halfclone2833.leaf-copy-version-source.v1',status='PASS_COMPLETE_SOURCE_INVERSE',
  parent=pin(raw),source=pin(emitted),functions=len(current),added_functions=1,changed_functions=[TARGET],
  original_unchanged_functions=2831,complete_parent_inverse=True,whole_parent_inverse=True,
  changed_originals=[TARGET],whole_changed_original_bodies={TARGET:before},
  changes=[dict(function=TARGET,original=pin(before),derived=pin(after),before=BEFORE,after=AFTER,count=1)],
  original_alias=dict(name=ALIAS,pin=pin(alias)),all_native_call_arities_and_DAG_checked=True,
  external_dependencies=outside,readonly_admission_bodies_unchanged=True,native_executed=False,
  full_pytorch_rewrite_complete=False,scope='Only first new low-rank Half/BFloat16 leaf-gradient copy gets its actual copy version bump. Retained gradients keep their out-of-place version0; existing leaf in-place sums are untouched. Full same-image108 qualification remains required.')
 (a.output/'source-admission.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
 print(json.dumps({k:report[k] for k in ('status','parent','source','functions','changed_functions','complete_parent_inverse')},sort_keys=True),flush=True)
if __name__=='__main__':main()
