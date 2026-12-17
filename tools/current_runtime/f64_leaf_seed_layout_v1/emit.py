#!/usr/bin/env python3
"""Restore exact direct-leaf dense strides only on a new unbound F64 gradient."""
import hashlib
import re

PARENT = '5dacf7e4e8d4b70ff6e24c5993843a4373c2f89d631fab194f2b2261c0559026'
ORIGINAL = 'f64ad_seed'
ALIAS = 'f64seedlayout_original_seed'

WRAPPER = 'fn f64ad_seed(start_s:mutbuf,start_target:u64,start_seed:u64) -> (u64) effects(read,write,trap) entry(start)\nblock start(start_s:mutbuf,start_target:u64,start_seed:u64)\n  v1:u64 = call(start_s,start_target) {"function":"dptr"}\n  v2:u64 = const() {"value":384}\n  v3:u64 = int.add.wrap(v1,v2)\n  v4:u64 = call(start_s,v3) {"function":"getw"}\n  v5:u64 = const() {"value":392}\n  v6:u64 = int.add.wrap(v1,v5)\n  v7:u64 = call(start_s,v6) {"function":"getw"}\n  v8:u64 = const() {"value":8}\n  v9:u64 = call(start_s,v8) {"function":"getw"}\n  v10:u64 = call(start_s,start_target,start_seed) {"function":"f64seedlayout_original_seed"}\n  v11:u64 = const() {"value":0}\n  v12:bool = compare.ne(v10,v11)\n  branch v12 prior(start_s,start_target,v10,v4,v7,v9) zero()\nblock prior(prior_s:mutbuf,prior_target:u64,prior_result:u64,prior_gradient:u64,prior_incarnation:u64,prior_next:u64)\n  v13:u64 = const() {"value":0}\n  v14:bool = compare.eq(prior_gradient,v13)\n  v15:bool = compare.eq(prior_incarnation,v13)\n  v16:bool = bool.and(v14,v15)\n  branch v16 kind(prior_s,prior_target,prior_result,prior_next) done(prior_result)\nblock kind(kind_s:mutbuf,kind_target:u64,kind_result:u64,kind_next:u64)\n  v17:u64 = call(kind_s,kind_target) {"function":"dptr"}\n  v18:u64 = const() {"value":40}\n  v19:u64 = int.add.wrap(v17,v18)\n  v20:u64 = call(kind_s,v19) {"function":"getw"}\n  v21:u64 = const() {"value":0}\n  v22:bool = compare.eq(v20,v21)\n  branch v22 dense(kind_s,kind_target,kind_result,kind_next,v17) done(kind_result)\nblock dense(dense_s:mutbuf,dense_target:u64,dense_result:u64,dense_next:u64,dense_tp:u64)\n  v23:u64 = call(dense_s,dense_target) {"function":"is_dense"}\n  v24:u64 = const() {"value":1}\n  v25:bool = compare.eq(v23,v24)\n  branch v25 fresh(dense_s,dense_result,dense_next,dense_tp) done(dense_result)\nblock fresh(fresh_s:mutbuf,fresh_result:u64,fresh_next:u64,fresh_tp:u64)\n  v26:bool = compare.eq(fresh_result,fresh_next)\n  v27:u64 = const() {"value":8}\n  v28:u64 = call(fresh_s,v27) {"function":"getw"}\n  v29:u64 = const() {"value":1}\n  v30:u64 = int.add.wrap(fresh_next,v29)\n  v31:bool = compare.eq(v28,v30)\n  v32:bool = bool.and(v26,v31)\n  v33:u64 = const() {"value":384}\n  v34:u64 = int.add.wrap(fresh_tp,v33)\n  v35:u64 = call(fresh_s,v34) {"function":"getw"}\n  v36:u64 = const() {"value":392}\n  v37:u64 = int.add.wrap(fresh_tp,v36)\n  v38:u64 = call(fresh_s,v37) {"function":"getw"}\n  v39:u64 = const() {"value":0}\n  v40:bool = compare.eq(v35,v39)\n  v41:bool = compare.eq(v38,v39)\n  v42:bool = bool.and(v40,v41)\n  v43:bool = bool.and(v32,v42)\n  branch v43 geometry(fresh_s,fresh_result,fresh_tp) bad(fresh_s)\nblock geometry(geometry_s:mutbuf,geometry_result:u64,geometry_tp:u64)\n  v44:u64 = call(geometry_s,geometry_result) {"function":"dptr"}\n  v45:u64 = call(geometry_s,geometry_tp) {"function":"getw"}\n  v46:u64 = call(geometry_s,v44) {"function":"getw"}\n  v47:bool = compare.eq(v45,v46)\n  v48:u64 = const() {"value":4}\n  v49:bool = compare.le(v45,v48)\n  v50:bool = bool.and(v47,v49)\n  v51:u64 = const() {"value":232}\n  v52:u64 = int.add.wrap(v44,v51)\n  v53:u64 = call(geometry_s,v52) {"function":"getw"}\n  v54:u64 = const() {"value":0}\n  v55:bool = compare.eq(v53,v54)\n  v56:bool = bool.and(v50,v55)\n  branch v56 validate(geometry_s,geometry_result,geometry_tp,v44,v45,v54) bad(geometry_s)\nblock validate(validate_s:mutbuf,validate_result:u64,validate_tp:u64,validate_yp:u64,validate_rank:u64,validate_i:u64)\n  v57:bool = compare.lt(validate_i,validate_rank)\n  branch v57 axis(validate_s,validate_result,validate_tp,validate_yp,validate_rank,validate_i) ready(validate_s,validate_result,validate_tp,validate_yp,validate_rank)\nblock axis(axis_s:mutbuf,axis_result:u64,axis_tp:u64,axis_yp:u64,axis_rank:u64,axis_i:u64)\n  v58:u64 = const() {"value":8}\n  v59:u64 = int.mul.wrap(axis_i,v58)\n  v60:u64 = const() {"value":96}\n  v61:u64 = int.add.wrap(v60,v59)\n  v62:u64 = int.add.wrap(axis_tp,v61)\n  v63:u64 = int.add.wrap(axis_yp,v61)\n  v64:u64 = call(axis_s,v62) {"function":"getw"}\n  v65:u64 = call(axis_s,v63) {"function":"getw"}\n  v66:bool = compare.eq(v64,v65)\n  v67:u64 = const() {"value":128}\n  v68:u64 = int.add.wrap(v67,v59)\n  v69:u64 = int.add.wrap(axis_tp,v68)\n  v70:u64 = int.add.wrap(axis_yp,v68)\n  v71:u64 = call(axis_s,v69) {"function":"getw"}\n  v72:u64 = call(axis_s,v70) {"function":"getw"}\n  v73:bool = compare.eq(v71,v72)\n  v74:u64 = const() {"value":1}\n  v75:bool = compare.le(v64,v74)\n  v76:bool = bool.or(v73,v75)\n  v77:bool = bool.and(v66,v76)\n  v78:u64 = int.add.wrap(axis_i,v74)\n  branch v77 validate(axis_s,axis_result,axis_tp,axis_yp,axis_rank,v78) bad(axis_s)\nblock ready(ready_s:mutbuf,ready_result:u64,ready_tp:u64,ready_yp:u64,ready_rank:u64)\n  v79:u64 = const() {"value":0}\n  jump copy(ready_s,ready_result,ready_tp,ready_yp,ready_rank,v79)\nblock copy(copy_s:mutbuf,copy_result:u64,copy_tp:u64,copy_yp:u64,copy_rank:u64,copy_i:u64)\n  v80:bool = compare.lt(copy_i,copy_rank)\n  branch v80 write(copy_s,copy_result,copy_tp,copy_yp,copy_rank,copy_i) done(copy_result)\nblock write(write_s:mutbuf,write_result:u64,write_tp:u64,write_yp:u64,write_rank:u64,write_i:u64)\n  v81:u64 = const() {"value":8}\n  v82:u64 = int.mul.wrap(write_i,v81)\n  v83:u64 = const() {"value":128}\n  v84:u64 = int.add.wrap(v83,v82)\n  v85:u64 = int.add.wrap(write_tp,v84)\n  v86:u64 = int.add.wrap(write_yp,v84)\n  v87:u64 = call(write_s,v85) {"function":"getw"}\n  v88:u64 = call(write_s,v86,v87) {"function":"putw"}\n  v89:u64 = const() {"value":1}\n  v90:u64 = int.add.wrap(write_i,v89)\n  jump copy(write_s,write_result,write_tp,write_yp,write_rank,v90)\nblock done(done_result:u64)\n  ret(done_result)\nblock bad(bad_s:mutbuf)\n  v91:u64 = const() {"value":9}\n  v92:u64 = call(bad_s,v91) {"function":"terror"}\n  ret(v92)\nblock zero()\n  v93:u64 = const() {"value":0}\n  ret(v93)\nend\n'


def need(ok, message):
    if not ok:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def functions(raw):
    found = list(re.finditer(rb'^fn ([A-Za-z_][A-Za-z_0-9]*)\([^\n]*\n[\s\S]*?^end\n', raw, re.M))
    result = {match[1].decode():match[0] for match in found}
    need(len(result) == len(found) == len(re.findall(rb'^fn ', raw, re.M)), 'complete unique HIA function census')
    return result


def rename(body, old, new):
    a, b = ('fn '+old+'(').encode(), ('fn '+new+'(').encode()
    need(body.count(a) == 1 and b not in body, 'one declaration-only full-body alias inverse')
    return body.replace(a, b, 1)


def generate(parent):
    need(sha(parent) == PARENT, 'fixed actual common2712 source')
    old = functions(parent)
    need(len(old) == 2712 and ALIAS not in old, 'complete parent and new private alias')
    original = old[ORIGINAL]
    alias = rename(original, ORIGINAL, ALIAS)
    need(rename(alias, ALIAS, ORIGINAL) == original, 'every original seed byte retained')
    wrapper = WRAPPER.encode()
    kernels = wrapper + alias
    need(set(functions(kernels)) == {ORIGINAL, ALIAS}, 'one replacement and one whole alias')
    return kernels, dict(schema='heptatorch.f64-leaf-seed-layout.emission.v1',
        parent_sha256=PARENT, functions=2713, replaced_function=ORIGINAL, added_alias=ALIAS,
        old_body_sha256=sha(original), alias_body_sha256=sha(alias), wrapper_sha256=sha(wrapper),
        kernels_sha256=sha(kernels), whole_original_seed_declaration_inverse=True,
        operation_discriminator_offset=40, direct_leaf_operation=0,
        non_overlapping_dense_classifier='is_dense', mutation='restore all target strides after full active-axis validation',
        explicit_and_implicit_direct_seed_paths_covered=True,
        only_initial_or_cleared_gradient_binding=True, whole_old_version_behavior_preserved=True,
        new_descriptor_index_and_counter_checked=True, all_nontrivial_axis_strides_checked_before_any_write=True,
        old_binding_still_null_before_new_contribution_return=True,
        nondense_nonleaf_and_existing_gradient_paths_preserved=True,
        geometry_dtype_admission_and_existing_accumulation_bodies_unchanged=True,
        new_public_opcode=False, native_executed=False, numerical_qualification_granted=False)
