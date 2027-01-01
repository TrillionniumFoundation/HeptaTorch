#!/usr/bin/env python3
"""Narrow audit integration for the existing public rank-N Half gradient contract.

This extends only two previously failing edges in half_dtype_audit.  It does not
alter the original cast/view predicate or any successful original audit edge.
"""

HELPER = '''fn r57_rankn_half_bound_leaf_audit_v1(s:mutbuf,node:u64) -> (u64) effects(read,write,trap) entry(start)
block start(s:mutbuf,node:u64)
  status_offset:u64 = const() {"value":0}
  status:u64 = call(s,status_offset) {"function":"getw"}
  clean:bool = compare.eq(status,status_offset)
  branch clean leaf(s,node) no()
block leaf(leaf_s:mutbuf,leaf_node:u64)
  leaf_valid:u64 = call(leaf_s,leaf_node) {"function":"gradient_leaf_state_r53_v1"}
  leaf_one:u64 = const() {"value":1}
  leaf_ok:bool = compare.eq(leaf_valid,leaf_one)
  branch leaf_ok metadata(leaf_s,leaf_node) no()
block metadata(meta_s:mutbuf,meta_node:u64)
  pointer:u64 = call(meta_s,meta_node) {"function":"dptr"}
  dtype_offset:u64 = const() {"value":576}
  dtype_at:u64 = int.add.wrap(pointer,dtype_offset)
  dtype:u64 = call(meta_s,dtype_at) {"function":"getw"}
  half:u64 = const() {"value":5}
  bfloat:u64 = const() {"value":6}
  is_half:bool = compare.eq(dtype,half)
  is_bfloat:bool = compare.eq(dtype,bfloat)
  low_precision:bool = bool.or(is_half,is_bfloat)
  branch low_precision fields(meta_s,pointer) no()
block fields(field_s:mutbuf,field_pointer:u64)
  count_offset:u64 = const() {"value":8}
  count_at:u64 = int.add.wrap(field_pointer,count_offset)
  count:u64 = call(field_s,count_at) {"function":"getw"}
  requires_offset:u64 = const() {"value":32}
  requires_at:u64 = int.add.wrap(field_pointer,requires_offset)
  requires:u64 = call(field_s,requires_at) {"function":"getw"}
  kind_offset:u64 = const() {"value":40}
  kind_at:u64 = int.add.wrap(field_pointer,kind_offset)
  kind:u64 = call(field_s,kind_at) {"function":"getw"}
  root_offset:u64 = const() {"value":664}
  root_at:u64 = int.add.wrap(field_pointer,root_offset)
  root:u64 = call(field_s,root_at) {"function":"getw"}
  binding_offset:u64 = const() {"value":384}
  binding_at:u64 = int.add.wrap(field_pointer,binding_offset)
  binding:u64 = call(field_s,binding_at) {"function":"getw"}
  zero:u64 = const() {"value":0}
  one:u64 = const() {"value":1}
  nonempty:bool = compare.gt(count,zero)
  requires_one:bool = compare.eq(requires,one)
  plain:bool = compare.eq(kind,zero)
  no_view_root:bool = compare.eq(root,zero)
  bound:bool = compare.gt(binding,zero)
  scope0:bool = bool.and(nonempty,requires_one)
  scope1:bool = bool.and(scope0,plain)
  scope2:bool = bool.and(scope1,no_view_root)
  scope3:bool = bool.and(scope2,bound)
  branch scope3 census(field_s,binding) no()
block census(census_s:mutbuf,census_binding:u64)
  census_valid:u64 = call(census_s,census_binding) {"function":"rankn_half_binding_census_r54_v1"}
  ret(census_valid)
block no()
  rejected:u64 = const() {"value":0}
  ret(rejected)
end
'''


def generate(original):
    name = "half_dtype_audit"
    before = original[name]
    first_old = "  branch hcl_ok view_state(hcls,hcln,hclp) invalid()\n"
    first_new = '''  branch hcl_ok view_state(hcls,hcln,hclp) public_bound_leaf(hcls,hcln,hclp)
block public_bound_leaf(pbl_s:mutbuf,pbl_index:u64,pbl_pointer:u64)
  pbl_valid:u64 = call(pbl_s,pbl_index) {"function":"r57_rankn_half_bound_leaf_audit_v1"}
  pbl_one:u64 = const() {"value":1}
  pbl_ok:bool = compare.eq(pbl_valid,pbl_one)
  branch pbl_ok view_state(pbl_s,pbl_index,pbl_pointer) invalid()
'''
    second_old = "  branch rhg_ok next(rhp_s,rhp_index) invalid()\n"
    second_new = '''  branch rhg_ok next(rhp_s,rhp_index) public_bound_geometry(rhp_s,rhp_index)
block public_bound_geometry(pbg_s:mutbuf,pbg_index:u64)
  pbg_valid:u64 = call(pbg_s,pbg_index) {"function":"r57_rankn_half_bound_leaf_audit_v1"}
  pbg_one:u64 = const() {"value":1}
  pbg_ok:bool = compare.eq(pbg_valid,pbg_one)
  branch pbg_ok next(pbg_s,pbg_index) invalid()
'''
    assert before.count(first_old) == before.count(second_old) == 1
    after = before.replace(first_old, first_new, 1).replace(second_old, second_new, 1)
    assert after.replace(second_new, second_old, 1).replace(first_new, first_old, 1) == before
    helper_name = "r57_rankn_half_bound_leaf_audit_v1"
    assert helper_name not in original
    return {name: after}, {helper_name: HELPER}
