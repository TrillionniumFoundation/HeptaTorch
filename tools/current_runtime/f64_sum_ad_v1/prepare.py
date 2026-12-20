"""Extract exact prior functions and emit the declared F64 sum source changes.

This prepares reviewable HIA source; it does not compile, alter a runtime, or
claim that the resulting source has passed the native acceptance matrix.
"""
from pathlib import Path
import argparse
import hashlib
import json
import re


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def extract(source, name):
    match = re.search(r"^fn " + re.escape(name) + r"\([^\n]+ entry\([^\n]+\n.*?^end\n", source, re.M | re.S)
    if match is None:
        raise ValueError("missing definition: " + name)
    return match[0]


REDUCE_ENTRY = '''block b0(v0:mutbuf,v1:u64,v2:u64)
  sum_valid:u64 = call(v0,v2) {"function":"valid"}
  sum_zero:u64 = const() {"value":0}
  sum_alive:bool = compare.ne(sum_valid,sum_zero)
  branch sum_alive sum_classify(v0,v1,v2) b1(v0)
block sum_classify(sum_s:mutbuf,sum_op:u64,sum_x:u64)
  sum_dtype:u64 = call(sum_s,sum_x) {"function":"tensor_dtype"}
  sum_dtype_tag:u64 = const() {"value":4}
  sum_is_f64:bool = compare.eq(sum_dtype,sum_dtype_tag)
  sum_op_tag:u64 = const() {"value":7}
  sum_is_sum:bool = compare.eq(sum_op,sum_op_tag)
  sum_selected:bool = bool.and(sum_is_f64,sum_is_sum)
  branch sum_selected sum_admit(sum_s,sum_x) sum_legacy(sum_s,sum_op,sum_x)
block sum_admit(sum_as:mutbuf,sum_ax:u64)
  sum_source_valid:u64 = call(sum_as,sum_ax) {"function":"f64ad_node_valid"}
  sum_one:u64 = const() {"value":1}
  sum_source_ok:bool = compare.eq(sum_source_valid,sum_one)
  branch sum_source_ok sum_allocate(sum_as,sum_ax) sum_unsupported(sum_as)
block sum_allocate(sum_alloc_s:mutbuf,sum_alloc_x:u64)
  sum_source_p:u64 = call(sum_alloc_s,sum_alloc_x) {"function":"dptr"}
  sum_requires_offset:u64 = const() {"value":32}
  sum_requires_at:u64 = int.add.wrap(sum_source_p,sum_requires_offset)
  sum_requires:u64 = call(sum_alloc_s,sum_requires_at) {"function":"getw"}
  sum_scalar:u64 = const() {"value":0}
  sum_shape:u64 = const() {"value":128}
  sum_owner:u64 = const() {"value":1}
  sum_f64:u64 = const() {"value":4}
  sum_result:u64 = call(sum_alloc_s,sum_scalar,sum_shape,sum_requires,sum_owner,sum_f64) {"function":"typed_descriptor"}
  sum_allocated:bool = compare.ne(sum_result,sum_scalar)
  branch sum_allocated sum_count(sum_alloc_s,sum_alloc_x,sum_source_p,sum_result) b1(sum_alloc_s)
block sum_count(sum_cs:mutbuf,sum_cx:u64,sum_cp:u64,sum_cy:u64)
  sum_count_offset:u64 = const() {"value":8}
  sum_count_at:u64 = int.add.wrap(sum_cp,sum_count_offset)
  sum_elements:u64 = call(sum_cs,sum_count_at) {"function":"getw"}
  sum_start:u64 = const() {"value":0}
  jump sum_loop(sum_cs,sum_cx,sum_cy,sum_elements,sum_start,sum_start)
block sum_loop(sum_ls:mutbuf,sum_lx:u64,sum_ly:u64,sum_ln:u64,sum_li:u64,sum_acc:u64)
  sum_more:bool = compare.lt(sum_li,sum_ln)
  branch sum_more sum_element(sum_ls,sum_lx,sum_ly,sum_ln,sum_li,sum_acc) sum_store(sum_ls,sum_lx,sum_ly,sum_acc)
block sum_element(sum_es:mutbuf,sum_ex:u64,sum_ey:u64,sum_en:u64,sum_ei:u64,sum_eacc:u64)
  sum_word:u64 = call(sum_es,sum_ex,sum_ei) {"function":"tget"}
  sum_add:u64 = const() {"value":1}
  sum_left_first:u64 = const() {"value":0}
  sum_next_acc:u64 = call(sum_eacc,sum_word,sum_add,sum_left_first) {"function":"half_addsub_f64"}
  sum_next_index:u64 = int.add.wrap(sum_ei,sum_add)
  jump sum_loop(sum_es,sum_ex,sum_ey,sum_en,sum_next_index,sum_next_acc)
block sum_store(sum_ss:mutbuf,sum_sx:u64,sum_sy:u64,sum_value:u64)
  sum_index:u64 = const() {"value":0}
  sum_address:u64 = call(sum_ss,sum_sy,sum_index) {"function":"taddr"}
  sum_width:u64 = const() {"value":8}
  sum_stored:u64 = call(sum_ss,sum_address,sum_width,sum_value) {"function":"typed_store"}
  sum_operation:u64 = const() {"value":7}
  sum_recorded:u64 = call(sum_ss,sum_sy,sum_operation,sum_sx,sum_index) {"function":"record"}
  ret(sum_recorded)
block sum_unsupported(sum_us:mutbuf)
  sum_code:u64 = const() {"value":7}
  sum_error:u64 = call(sum_us,sum_code) {"function":"terror"}
  ret(sum_error)
'''


def reduce_source(old):
    header, rest = old.split("\n", 1)
    exact = "block b0(v0:mutbuf,v1:u64,v2:u64)"
    assert rest.startswith(exact)
    entry, tail = rest.split('\nblock ', 1)
    entry = entry.replace('block b0(', 'block sum_legacy(', 1)
    for old_name, new_name in [('v0','sum_legacy_s'),('v1','sum_legacy_op'),('v2','sum_legacy_x')]:
        entry = re.sub(r'\b' + old_name + r'\b', new_name, entry)
    return header + "\n" + REDUCE_ENTRY + entry + '\nblock ' + tail


def sum_validator():
    lines = ['''block sum_geometry(sum_s:mutbuf,sum_node:u64)
  sum_geometry_result:u64 = call(sum_s,sum_node) {"function":"f64ad_geometry"}
  sum_one:u64 = const() {"value":1}
  sum_geometry_ok:bool = compare.eq(sum_geometry_result,sum_one)
  branch sum_geometry_ok sum_fields(sum_s,sum_node) sum_no()
block sum_fields(sum_fs:mutbuf,sum_fn:u64)
  sum_p:u64 = call(sum_fs,sum_fn) {"function":"dptr"}
  sum_zero:u64 = const() {"value":0}
''']
    # Every unused graph, view, Saved, offset and dtype auxiliary field remains
    # zero for an owning scalar sum. Gradient binding fields are checked below.
    zeros = [24,56,80,88,160,168,176,184,232,248,256,264,272,280,288,
             296,328,344,352,368,376,408,416,424,432,440,448,456,464,
             472,480,488,496,504,512,520,528,536,544,552,560,568,584,
             592,600,608,616,624,632,640,648,656,664]
    prior = 'sum_zero'
    for offset in zeros:
        lines.append(f'''  sum_off_{offset}:u64 = const() {{"value":{offset}}}
  sum_at_{offset}:u64 = int.add.wrap(sum_p,sum_off_{offset})
  sum_word_{offset}:u64 = call(sum_fs,sum_at_{offset}) {{"function":"getw"}}
  sum_unused_{offset}:u64 = bit.or({prior},sum_word_{offset})
''')
        prior = 'sum_unused_' + str(offset)
    lines.append(f'  sum_unused_ok:bool = compare.eq({prior},sum_zero)\n')
    prior_condition = 'sum_unused_ok'
    for offset, value, label in [(0,0,'rank'),(8,1,'numel'),(32,1,'requires'),(40,7,'operation'),(72,1,'edge')]:
        if offset:
            lines.append(f'  sum_{label}_off:u64 = const() {{"value":{offset}}}\n  sum_{label}_at:u64 = int.add.wrap(sum_p,sum_{label}_off)\n')
            at = 'sum_' + label + '_at'
        else:
            at = 'sum_p'
        lines.append(f'''  sum_{label}:u64 = call(sum_fs,{at}) {{"function":"getw"}}
  sum_{label}_expected:u64 = const() {{"value":{value}}}
  sum_{label}_ok:bool = compare.eq(sum_{label},sum_{label}_expected)
  sum_through_{label}:bool = bool.and({prior_condition},sum_{label}_ok)
''')
        prior_condition = 'sum_through_' + label
    lines.append('''  sum_parent_off:u64 = const() {"value":48}
  sum_parent_at:u64 = int.add.wrap(sum_p,sum_parent_off)
  sum_parent:u64 = call(sum_fs,sum_parent_at) {"function":"getw"}
  sum_parent_positive:bool = compare.gt(sum_parent,sum_zero)
  sum_parent_earlier:bool = compare.lt(sum_parent,sum_fn)
  sum_parent_bounds:bool = bool.and(sum_parent_positive,sum_parent_earlier)
  sum_fields_ok:bool = bool.and(sum_through_edge,sum_parent_bounds)
  sum_saved_refs_off:u64 = const() {"value":312}
  sum_saved_refs_at:u64 = int.add.wrap(sum_p,sum_saved_refs_off)
  sum_saved_refs:u64 = call(sum_fs,sum_saved_refs_at) {"function":"getw"}
  sum_strong_refs_off:u64 = const() {"value":208}
  sum_strong_refs_at:u64 = int.add.wrap(sum_p,sum_strong_refs_off)
  sum_strong_refs:u64 = call(sum_fs,sum_strong_refs_at) {"function":"getw"}
  sum_refs_ok:bool = compare.le(sum_saved_refs,sum_strong_refs)
  sum_all_fields:bool = bool.and(sum_fields_ok,sum_refs_ok)
  branch sum_all_fields sum_binding(sum_fs,sum_fn,sum_p,sum_parent) sum_no()
block sum_binding(sum_bs:mutbuf,sum_bn:u64,sum_bp:u64,sum_bparent:u64)
  sum_binding_result:u64 = call(sum_bs,sum_bn) {"function":"f64ad_binding_valid"}
  sum_binding_one:u64 = const() {"value":1}
  sum_binding_ok:bool = compare.eq(sum_binding_result,sum_binding_one)
  branch sum_binding_ok sum_parent_check(sum_bs,sum_bp,sum_bparent) sum_no()
block sum_parent_check(sum_ps:mutbuf,sum_pp:u64,sum_parent_node:u64)
  sum_parent_valid:u64 = call(sum_ps,sum_parent_node) {"function":"f64ad_node_valid"}
  sum_parent_one:u64 = const() {"value":1}
  sum_parent_ok:bool = compare.eq(sum_parent_valid,sum_parent_one)
  branch sum_parent_ok sum_storage(sum_ps,sum_pp,sum_parent_node) sum_no()
block sum_storage(sum_os:mutbuf,sum_op:u64,sum_other:u64)
  sum_other_p:u64 = call(sum_os,sum_other) {"function":"dptr"}
  sum_storage_off:u64 = const() {"value":216}
  sum_storage_at:u64 = int.add.wrap(sum_op,sum_storage_off)
  sum_storage_id:u64 = call(sum_os,sum_storage_at) {"function":"getw"}
  sum_other_storage_at:u64 = int.add.wrap(sum_other_p,sum_storage_off)
  sum_other_storage:u64 = call(sum_os,sum_other_storage_at) {"function":"getw"}
  sum_storage_distinct:bool = compare.ne(sum_storage_id,sum_other_storage)
  sum_version_off:u64 = const() {"value":224}
  sum_version_at:u64 = int.add.wrap(sum_op,sum_version_off)
  sum_version_id:u64 = call(sum_os,sum_version_at) {"function":"getw"}
  sum_other_version_at:u64 = int.add.wrap(sum_other_p,sum_version_off)
  sum_other_version:u64 = call(sum_os,sum_other_version_at) {"function":"getw"}
  sum_version_distinct:bool = compare.ne(sum_version_id,sum_other_version)
  sum_owner_ok:bool = bool.and(sum_storage_distinct,sum_version_distinct)
  branch sum_owner_ok yes() sum_no()
block sum_no()
  sum_failure:u64 = const() {"value":0}
  ret(sum_failure)
''')
    text = ''.join(lines)
    # A bounded, decreasing walk admits nested sums without a source call
    # graph cycle. Reuse the complete previous validator for non-sum parents.
    text = text.replace('block sum_geometry(sum_s:mutbuf,sum_node:u64)\n', '''block sum_geometry(sum_bound_s:mutbuf,sum_bound_node:u64,sum_bound_remaining:u64)
  sum_bound_zero:u64 = const() {"value":0}
  sum_bound_available:bool = compare.gt(sum_bound_remaining,sum_bound_zero)
  branch sum_bound_available sum_geometry_check(sum_bound_s,sum_bound_node,sum_bound_remaining) sum_no()
block sum_geometry_check(sum_s:mutbuf,sum_node:u64,sum_remaining:u64)
''', 1)
    replacements = [
        ('sum_fields(sum_s,sum_node)', 'sum_fields(sum_s,sum_node,sum_remaining)'),
        ('block sum_fields(sum_fs:mutbuf,sum_fn:u64)', 'block sum_fields(sum_fs:mutbuf,sum_fn:u64,sum_fremaining:u64)'),
        ('sum_binding(sum_fs,sum_fn,sum_p,sum_parent)', 'sum_binding(sum_fs,sum_fn,sum_p,sum_parent,sum_fremaining)'),
        ('block sum_binding(sum_bs:mutbuf,sum_bn:u64,sum_bp:u64,sum_bparent:u64)', 'block sum_binding(sum_bs:mutbuf,sum_bn:u64,sum_bp:u64,sum_bparent:u64,sum_bremaining:u64)'),
        ('sum_parent_check(sum_bs,sum_bp,sum_bparent)', 'sum_storage(sum_bs,sum_bp,sum_bparent,sum_bremaining)'),
        ('block sum_storage(sum_os:mutbuf,sum_op:u64,sum_other:u64)', 'block sum_storage(sum_os:mutbuf,sum_op:u64,sum_other:u64,sum_oremaining:u64)'),
        ('branch sum_owner_ok yes() sum_no()', 'branch sum_owner_ok sum_parent_prior(sum_os,sum_other,sum_oremaining) sum_no()'),
    ]
    for before, after in replacements:
        assert text.count(before) == 1, before
        text = text.replace(before, after, 1)
    start = text.index('block sum_parent_check(')
    end = text.index('block sum_storage(', start)
    text = text[:start] + text[end:]
    text = text.replace('block sum_no()\n', '''block sum_parent_prior(sum_prs:mutbuf,sum_prnode:u64,sum_prremaining:u64)
  sum_prior_valid:u64 = call(sum_prs,sum_prnode) {"function":"f64leafviewad_previous_node_valid_v1"}
  sum_prior_one:u64 = const() {"value":1}
  sum_prior_ok:bool = compare.eq(sum_prior_valid,sum_prior_one)
  branch sum_prior_ok yes() sum_parent_view(sum_prs,sum_prnode,sum_prremaining)
block sum_parent_view(sum_pvs:mutbuf,sum_pvnode:u64,sum_pvremaining:u64)
  sum_previous_view:u64 = call(sum_pvs,sum_pvnode) {"function":"f64leafviewad_selected_v1"}
  sum_previous_one:u64 = const() {"value":1}
  sum_previous_ok:bool = compare.eq(sum_previous_view,sum_previous_one)
  branch sum_previous_ok yes() sum_parent_next(sum_pvs,sum_pvnode,sum_pvremaining)
block sum_parent_next(sum_nxs:mutbuf,sum_nxnode:u64,sum_nxremaining:u64)
  sum_budget_one:u64 = const() {"value":1}
  sum_budget_next:u64 = int.sub.wrap(sum_nxremaining,sum_budget_one)
  jump sum_geometry(sum_nxs,sum_nxnode,sum_budget_next)
block sum_no()
''', 1)
    return text


def validator_source(old):
    exact = '  ret(view_result)\n'
    assert old.count(exact) == 1
    changed = old.replace(exact, '''  sum_view_one:u64 = const() {"value":1}
  sum_view_ok:bool = compare.eq(view_result,sum_view_one)
  branch sum_view_ok yes() sum_geometry(view_s,view_node,view_node)
''', 1)
    return changed[:-4] + sum_validator() + 'end\n'


BACKWARD_ENTRY = '''block start(start_s:mutbuf,start_node:u64,start_seed:u64,start_retain:u64)
  sum_admitted:u64 = call(start_s,start_node) {"function":"f64ad_node_valid"}
  sum_yes:u64 = const() {"value":1}
  sum_admitted_ok:bool = compare.eq(sum_admitted,sum_yes)
  branch sum_admitted_ok sum_classify(start_s,start_node,start_seed,start_retain) sum_previous(start_s,start_node,start_seed,start_retain)
block sum_classify(sum_s:mutbuf,sum_node:u64,sum_seed:u64,sum_retain:u64)
  sum_p:u64 = call(sum_s,sum_node) {"function":"dptr"}
  sum_op_off:u64 = const() {"value":40}
  sum_op_at:u64 = int.add.wrap(sum_p,sum_op_off)
  sum_op:u64 = call(sum_s,sum_op_at) {"function":"getw"}
  sum_tag:u64 = const() {"value":7}
  sum_selected:bool = compare.eq(sum_op,sum_tag)
  branch sum_selected sum_flags(sum_s,sum_node,sum_seed,sum_retain,sum_p) sum_previous(sum_s,sum_node,sum_seed,sum_retain)
block sum_flags(sum_fs:mutbuf,sum_fn:u64,sum_fseed:u64,sum_fretain:u64,sum_fp:u64)
  sum_flag_limit:u64 = const() {"value":1}
  sum_flag_ok:bool = compare.le(sum_fretain,sum_flag_limit)
  branch sum_flag_ok sum_seed_kind(sum_fs,sum_fn,sum_fseed,sum_fretain,sum_fp) sum_flag_error(sum_fs)
block sum_seed_kind(sum_ks:mutbuf,sum_kn:u64,sum_kseed:u64,sum_kretain:u64,sum_kp:u64)
  sum_no_seed:u64 = const() {"value":0}
  sum_implicit:bool = compare.eq(sum_kseed,sum_no_seed)
  branch sum_implicit sum_seed_make(sum_ks,sum_kn,sum_kseed,sum_kretain,sum_kp) sum_explicit(sum_ks,sum_kn,sum_kseed,sum_kretain,sum_kp)
block sum_explicit(sum_es:mutbuf,sum_en:u64,sum_eseed:u64,sum_eretain:u64,sum_ep:u64)
  sum_seed_live:u64 = call(sum_es,sum_eseed) {"function":"valid"}
  sum_seed_shape:u64 = call(sum_es,sum_en,sum_eseed) {"function":"gradient_shape_matches"}
  sum_seed_zero:u64 = const() {"value":0}
  sum_seed_one:u64 = const() {"value":1}
  sum_seed_live_ok:bool = compare.ne(sum_seed_live,sum_seed_zero)
  sum_seed_shape_ok:bool = compare.eq(sum_seed_shape,sum_seed_one)
  sum_seed_ok:bool = bool.and(sum_seed_live_ok,sum_seed_shape_ok)
  branch sum_seed_ok sum_seed_make(sum_es,sum_en,sum_eseed,sum_eretain,sum_ep) sum_shape_error(sum_es)
block sum_seed_make(sum_ms:mutbuf,sum_mn:u64,sum_mseed:u64,sum_mretain:u64,sum_mp:u64)
  sum_gradient:u64 = call(sum_ms,sum_mn,sum_mseed) {"function":"f64ad_seed"}
  sum_make_zero:u64 = const() {"value":0}
  sum_made:bool = compare.ne(sum_gradient,sum_make_zero)
  branch sum_made sum_parent(sum_ms,sum_mn,sum_gradient,sum_mretain,sum_mp) sum_zero()
block sum_parent(sum_ps:mutbuf,sum_pn:u64,sum_pg:u64,sum_pretain:u64,sum_pp:u64)
  sum_parent_off:u64 = const() {"value":48}
  sum_parent_at:u64 = int.add.wrap(sum_pp,sum_parent_off)
  sum_parent_node:u64 = call(sum_ps,sum_parent_at) {"function":"getw"}
  sum_parent_p:u64 = call(sum_ps,sum_parent_node) {"function":"dptr"}
  sum_requires_off:u64 = const() {"value":32}
  sum_requires_at:u64 = int.add.wrap(sum_parent_p,sum_requires_off)
  sum_parent_requires:u64 = call(sum_ps,sum_requires_at) {"function":"getw"}
  sum_parent_no_grad:u64 = const() {"value":0}
  sum_parent_disabled:bool = compare.eq(sum_parent_requires,sum_parent_no_grad)
  branch sum_parent_disabled sum_retained(sum_ps,sum_pn,sum_pg) sum_broadcast_allocate(sum_ps,sum_pn,sum_pg,sum_pretain,sum_parent_node,sum_parent_p)
block sum_broadcast_allocate(sum_as:mutbuf,sum_an:u64,sum_ag:u64,sum_aretain:u64,sum_aparent:u64,sum_ap:u64)
  sum_broadcast:u64 = call(sum_as,sum_aparent) {"function":"f64ad_empty_like"}
  sum_broadcast_zero:u64 = const() {"value":0}
  sum_broadcast_ok:bool = compare.ne(sum_broadcast,sum_broadcast_zero)
  branch sum_broadcast_ok sum_broadcast_count(sum_as,sum_an,sum_ag,sum_aretain,sum_aparent,sum_ap,sum_broadcast) sum_zero()
block sum_broadcast_count(sum_cs:mutbuf,sum_cn:u64,sum_cg:u64,sum_cretain:u64,sum_cparent:u64,sum_cp:u64,sum_cb:u64)
  sum_count_off:u64 = const() {"value":8}
  sum_count_at:u64 = int.add.wrap(sum_cp,sum_count_off)
  sum_count:u64 = call(sum_cs,sum_count_at) {"function":"getw"}
  sum_index_zero:u64 = const() {"value":0}
  sum_seed_word:u64 = call(sum_cs,sum_cg,sum_index_zero) {"function":"tget"}
  jump sum_broadcast_loop(sum_cs,sum_cn,sum_cg,sum_cretain,sum_cparent,sum_cb,sum_count,sum_seed_word,sum_index_zero)
block sum_broadcast_loop(sum_ls:mutbuf,sum_ln:u64,sum_lg:u64,sum_lretain:u64,sum_lparent:u64,sum_lb:u64,sum_lcount:u64,sum_lword:u64,sum_li:u64)
  sum_more:bool = compare.lt(sum_li,sum_lcount)
  branch sum_more sum_broadcast_element(sum_ls,sum_ln,sum_lg,sum_lretain,sum_lparent,sum_lb,sum_lcount,sum_lword,sum_li) sum_recurse(sum_ls,sum_ln,sum_lg,sum_lretain,sum_lparent,sum_lb)
block sum_broadcast_element(sum_bs:mutbuf,sum_bn:u64,sum_bg:u64,sum_bretain:u64,sum_bparent:u64,sum_bb:u64,sum_bcount:u64,sum_bword:u64,sum_bi:u64)
  sum_address:u64 = call(sum_bs,sum_bb,sum_bi) {"function":"taddr"}
  sum_width:u64 = const() {"value":8}
  sum_stored:u64 = call(sum_bs,sum_address,sum_width,sum_bword) {"function":"typed_store"}
  sum_next_one:u64 = const() {"value":1}
  sum_next:u64 = int.add.wrap(sum_bi,sum_next_one)
  jump sum_broadcast_loop(sum_bs,sum_bn,sum_bg,sum_bretain,sum_bparent,sum_bb,sum_bcount,sum_bword,sum_next)
block sum_recurse(sum_rs:mutbuf,sum_rn:u64,sum_rg:u64,sum_rretain:u64,sum_rparent:u64,sum_rb:u64)
  sum_parent_backward:u64 = call(sum_rs,sum_rparent,sum_rb,sum_rretain) {"function":"f64ad_backward"}
  sum_parent_success:u64 = const() {"value":1}
  sum_parent_complete:bool = compare.eq(sum_parent_backward,sum_parent_success)
  branch sum_parent_complete sum_retained(sum_rs,sum_rn,sum_rg) sum_zero()
block sum_retained(sum_ts:mutbuf,sum_tn:u64,sum_tg:u64)
  sum_retained_result:u64 = call(sum_ts,sum_tn,sum_tg) {"function":"f64binaryad_retain"}
  ret(sum_retained_result)
block sum_shape_error(sum_ss:mutbuf)
  sum_shape_code:u64 = const() {"value":2}
  sum_shape_result:u64 = call(sum_ss,sum_shape_code) {"function":"terror"}
  ret(sum_shape_result)
block sum_flag_error(sum_flags_s:mutbuf)
  sum_flags_code:u64 = const() {"value":4}
  sum_flags_result:u64 = call(sum_flags_s,sum_flags_code) {"function":"terror"}
  ret(sum_flags_result)
block sum_zero()
  sum_failure:u64 = const() {"value":0}
  ret(sum_failure)
'''


def backward_source(old):
    header, rest = old.split("\n", 1)
    exact = "block start(start_s:mutbuf,start_node:u64,start_seed:u64,start_retain:u64)"
    assert rest.startswith(exact)
    entry, tail = rest.split('\nblock ', 1)
    entry = entry.replace('block start(', 'block sum_previous(', 1)
    for name in ('start_s','start_node','start_seed','start_retain'):
        entry = re.sub(r'\b' + name + r'\b', 'legacy_' + name, entry)
    current = BACKWARD_ENTRY
    current = current.replace(exact, '''block start(start_s:mutbuf,start_node:u64,start_seed:u64,start_retain:u64)
  jump sum_dispatch(start_s,start_node,start_seed,start_retain,start_node)
block sum_dispatch(start_s:mutbuf,start_node:u64,start_seed:u64,start_retain:u64,sum_remaining:u64)''', 1)
    # Carry the finite decreasing sum-chain budget through each local block.
    block_names = ('sum_classify','sum_flags','sum_seed_kind','sum_explicit',
                   'sum_seed_make','sum_parent','sum_broadcast_allocate',
                   'sum_broadcast_count','sum_broadcast_loop',
                   'sum_broadcast_element','sum_recurse')
    block_budgets = {name: name + '_remaining' for name in block_names}
    sections = re.split(r'(?=^block )', current, flags=re.M)
    for index, section in enumerate(sections):
        match = re.match(r'block (\w+)\(([^\n]*)\)\n', section)
        if not match:
            continue
        name = match[1]
        budget = 'sum_remaining' if name == 'sum_dispatch' else block_budgets.get(name)
        if name == 'sum_dispatch':
            for parameter in ('start_s','start_node','start_seed','start_retain'):
                section = re.sub(r'\b' + parameter + r'\b', 'dispatch_' + parameter, section)
        if name in block_budgets:
            declaration = match[0].rstrip('\n')
            section = declaration[:-1] + ',' + budget + ':u64)\n' + section[len(match[0]):]
        if budget:
            for target in block_names:
                section = re.sub(r'(?<!block )\b' + target + r'\(([^\n()]*)\)',
                                 lambda m: target + '(' + m[1] + ',' + budget + ')', section)
        sections[index] = section
    current = ''.join(sections)
    old_recurse = '''  sum_parent_backward:u64 = call(sum_rs,sum_rparent,sum_rb,sum_rretain) {"function":"f64ad_backward"}
  sum_parent_success:u64 = const() {"value":1}
  sum_parent_complete:bool = compare.eq(sum_parent_backward,sum_parent_success)
  branch sum_parent_complete sum_retained(sum_rs,sum_rn,sum_rg) sum_zero()
'''
    new_recurse = '''  sum_current_retained:u64 = call(sum_rs,sum_rn,sum_rg) {"function":"f64binaryad_retain"}
  sum_parent_success:u64 = const() {"value":1}
  sum_retained_ok:bool = compare.eq(sum_current_retained,sum_parent_success)
  sum_budget_zero:u64 = const() {"value":0}
  sum_budget_available:bool = compare.gt(sum_recurse_remaining,sum_budget_zero)
  sum_continue:bool = bool.and(sum_retained_ok,sum_budget_available)
  branch sum_continue sum_next(sum_rs,sum_rparent,sum_rb,sum_rretain,sum_recurse_remaining) sum_zero()
block sum_next(sum_next_s:mutbuf,sum_next_node:u64,sum_next_seed:u64,sum_next_retain:u64,sum_next_remaining:u64)
  sum_decrement:u64 = const() {"value":1}
  sum_remaining_next:u64 = int.sub.wrap(sum_next_remaining,sum_decrement)
  jump sum_dispatch(sum_next_s,sum_next_node,sum_next_seed,sum_next_retain,sum_remaining_next)
'''
    assert current.count(old_recurse) == 1
    current = current.replace(old_recurse, new_recurse, 1)
    # Every selected sum has rank zero, numel one and parent < node by the
    # validator. A zero budget still refuses explicitly before allocating.
    old_flags = '  branch sum_flag_ok sum_seed_kind(sum_fs,sum_fn,sum_fseed,sum_fretain,sum_fp,sum_flags_remaining) sum_flag_error(sum_fs)\n'
    new_flags = '''  sum_remaining_zero:u64 = const() {"value":0}
  sum_remaining_valid:bool = compare.gt(sum_flags_remaining,sum_remaining_zero)
  sum_flags_valid:bool = bool.and(sum_flag_ok,sum_remaining_valid)
  branch sum_flags_valid sum_seed_kind(sum_fs,sum_fn,sum_fseed,sum_fretain,sum_fp,sum_flags_remaining) sum_flag_error(sum_fs)
'''
    assert current.count(old_flags) == 1
    current = current.replace(old_flags, new_flags, 1)
    return header + "\n" + current + entry + '\nblock ' + tail


def release_source(old):
    exact = '  supported_kind:bool = bool.or(f64inplacead_old_supported,f64inplacead_selected)\n'
    assert old.count(exact) == 1
    return old.replace(exact, '''  sum_prior_supported_kind:bool = bool.or(f64inplacead_old_supported,f64inplacead_selected)
  sum_operation:u64 = const() {"value":7}
  sum_selected:bool = compare.eq(v16,sum_operation)
  supported_kind:bool = bool.or(sum_prior_supported_kind,sum_selected)
''', 1)


def argument_source(old):
    exact = '  branch typed_detach_enforce b9(v72,v73,v76) b10(v72,v76,typed_detach_enforce)\n'
    assert old.count(exact) == 1
    return old.replace(exact, '''  sum_opcode:u64 = const() {"value":4}
  sum_command:bool = compare.eq(v73,sum_opcode)
  sum_dtype_selected:bool = bool.and(sum_command,v123)
  branch sum_dtype_selected sum_argument_validate(v72,v73,v76) sum_argument_legacy(v72,v73,v76,typed_detach_enforce)
block sum_argument_validate(sum_avs:mutbuf,sum_avopcode:u64,sum_avnode:u64)
  sum_avvalid:u64 = call(sum_avs,sum_avnode) {"function":"f64ad_node_valid"}
  sum_avone:u64 = const() {"value":1}
  sum_avok:bool = compare.eq(sum_avvalid,sum_avone)
  branch sum_avok b13(sum_avs,sum_avnode) b9(sum_avs,sum_avopcode,sum_avnode)
block sum_argument_legacy(sum_als:mutbuf,sum_alopcode:u64,sum_alnode:u64,sum_alenforce:bool)
  branch sum_alenforce b9(sum_als,sum_alopcode,sum_alnode) b10(sum_als,sum_alnode,sum_alenforce)
''', 1)


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--source', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    raw = args.source.read_bytes()
    source = raw.decode('utf-8')
    args.output.mkdir(parents=True, exist_ok=False)
    transformations = [
        ('reduce', 'scan3920v1_19', reduce_source),
        ('f64ad_node_valid', 'scan3920v1_03', validator_source),
        ('f64ad_backward', 'scan3920v1_18', backward_source),
        ('typedclone2711_previous_tensor_row_release', 'scan3920v1_04', release_source),
        ('unifiedhalf2876_previous_command_argument', 'scan3920v1_19', argument_source),
    ]
    changes = []
    current = source
    for name, unit, transform in transformations:
        original = extract(source, name)
        replacement = transform(original)
        assert original.splitlines()[0] == replacement.splitlines()[0]
        assert current.count(original) == 1
        current = current.replace(original, replacement, 1)
        old_name, new_name = name + '-original.hepta', name + '-replacement.hepta'
        (args.output / old_name).write_text(original)
        (args.output / new_name).write_text(replacement)
        changes.append(dict(function=name, unit=unit, original_file=old_name,
                            replacement_file=new_name,
                            original_sha256=sha(original.encode()),
                            replacement_sha256=sha(replacement.encode())))
    spec = dict(
        schema='heptatorch.native.f64-sum-ad.source-change.v1',
        original_projected_runtime_sha256=sha(raw),
        replacement_projected_runtime_sha256=sha(current.encode()),
        edits=changes,
        added_imports=[dict(unit='scan3920v1_19', provider='scan3920v1_09',
                           function='half_addsub_f64',
                           declaration='fn half_addsub_f64(a:u64,b:u64,operation:u64,right_first:u64) -> (u64) effects(read,write,trap) external()')],
        added_functions=[], added_exports=[], reused_operation_kind=7,
        status='SOURCE_PREPARED_NOT_YET_NATIVE_VERIFIED',
    )
    (args.output / 'source-change.json').write_text(json.dumps(spec, sort_keys=True, indent=2) + '\n')
    print(json.dumps(spec, sort_keys=True, indent=2))


if __name__ == '__main__':
    main()
