#!/usr/bin/env python3
"""Exact three-body HIA correction for Adam moment view/private holds and original view-root resolution."""
import hashlib
TARGETS=("owned_rankn_adam_counts","owned_rankn_adam_basic","rankn_adview_common_private_base")
CALLEES=("owned_rankn_adam_plain",)
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def derive(original):
 need(set(original)==set(TARGETS),"exact three original complete bodies")
 result=dict(original);rows=[]
 def change(name,before,after):
  b=result[name];u=before.encode();v=after.encode()
  need(b.count(u)==1,"unique exact whole source hunk "+name)
  result[name]=b.replace(u,v,1);rows.append(dict(function=name,before=before,after=after))
 change(TARGETS[0],
  '  total:u64 = call(s,total_at) {"function":"selfmul_getw_capacity_pub4_v1"}\n',
  '  total:u64 = call(s,total_at) {"function":"selfmul_getw_capacity_pub4_v1"}\n'
  '  held_offset:u64 = const() {"value":600}\n'
  '  held_at:u64 = int.add.wrap(p,held_offset)\n'
  '  held_count:u64 = call(s,held_at) {"function":"selfmul_getw_capacity_pub4_v1"}\n'
  '  held_bounded:bool = compare.le(held_count,limit)\n')
 change(TARGETS[0],
  '  expected:u64 = int.add.wrap(subtotal,grad_count)\n',
  '  referenced:u64 = int.add.wrap(subtotal,grad_count)\n'
  '  expected:u64 = int.add.wrap(referenced,held_count)\n')
 change(TARGETS[0],
  '  accepted:bool = bool.and(header_ok,exact)\n',
  '  exact_counts:bool = bool.and(exact,held_bounded)\n'
  '  accepted:bool = bool.and(header_ok,exact_counts)\n')
 change(TARGETS[1],
  '  _ident165:u64 = bit.or(_ident161,_ident164)\n',
  '  _ident165:u64 = bit.or(_ident161,_ident8)\n')
 change(TARGETS[2],
  '  branch ng_root_ok private(ng_root_s,ng_root_node,ng_root_generation) zero()\n',
  '  branch ng_root_ok private(ng_root_s,ng_root_node,ng_root_generation) adam_plain(ng_root_s,ng_root_node,ng_root_generation)\nblock adam_plain(ah_s:mutbuf,ah_node:u64,ah_generation:u64)\n  ah_valid:u64 = call(ah_s,ah_node) {"function":"owned_rankn_adam_plain"}\n  ah_one:u64 = const() {"value":1}\n  ah_ok:bool = compare.eq(ah_valid,ah_one)\n  branch ah_ok private(ah_s,ah_node,ah_generation) zero()\n')
 reverse=dict(result)
 for r in reversed(rows):
  n=r["function"];u=r["before"].encode();v=r["after"].encode()
  need(reverse[n].count(v)==1,"unique reverse hunk");reverse[n]=reverse[n].replace(v,u,1)
 need(reverse==original,"complete exact three-body inverse")
 for n in TARGETS:
  need(original[n].split(b"\n",1)[0]==result[n].split(b"\n",1)[0],"original whole ABI and effects")
 need(result[TARGETS[1]].count(b' = call(')==original[TARGETS[1]].count(b' = call('),"all basic calls preserved")
 need(sum(v.count(b" = ")for v in result.values())-sum(v.count(b" = ")for v in original.values())==9,"nine total extra operations")
 return result,dict(schema="heptatorch.adam-held-view.three-complete-source-bodies.v2",changes=rows,bodies=[dict(name=n,before_text=original[n].decode(),after_text=result[n].decode(),before=pin(original[n]),after=pin(result[n]))for n in TARGETS],whole_inverse_exact=True,new_functions=0,new_blocks=1,new_operations=9,public_ABI_unchanged=True,all_basic_reads_and_order_unchanged=True,new_count_equation="total208=graph88+private312+gradient400+held600",held_bound=4294967295,all_other_reference_writes_and_identity_validators_unchanged=True,source_qualification_only=True,arbitrary_corrupt_Owner_qualification=False)
