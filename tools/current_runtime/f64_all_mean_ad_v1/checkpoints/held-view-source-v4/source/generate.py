"""Generate exact complete-function F64 mean successors from source 36e91.

This file changes four existing functions, adds none, and retains the original
F32 reduction bodies and existing F64 sum path. It writes no repository refs.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re

BASIS = '36e91ef9c68841ced1b990c5408b280c41ecede770f32f0314c5f42daf7081f5'
PINS = {
    'reduce': 'a58a4941fa4096bd77530cd59f9932077594ba70a0642def0c03dabf568c1534',
    'f64ad_backward': '9604b75700899ebe54b928ed3745ede2568139e83df76bc04a0bf1b6b10ebb93',
    'f64ad_node_valid': 'd796c3953574a9c826a9783526d9c7464301612cc492b358280511844fcd01a0',
    'typedclone2711_previous_tensor_row_release': '6cf896a14bb2f4915196c53170890aecabf88a52f14744f7bc448c78afe29a8b',
}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def replace_once(source, old, new):
    assert source.count(old) == 1, old
    return source.replace(old, new)


def extract(source, name):
    match = re.search(r'^fn ' + name + r'\(', source, re.M)
    assert match
    return source[match.start():source.index('\nend\n', match.start()) + 5]


def make_reduce(old):
    prefix = '''fn reduce(v0:mutbuf,v1:u64,v2:u64) -> (u64) effects(read,write,trap) entry(b0)
block b0(v0:mutbuf,v1:u64,v2:u64)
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
  mean_op_tag:u64 = const() {"value":8}
  mean_is_mean:bool = compare.eq(sum_op,mean_op_tag)
  mean_reduction:bool = bool.or(sum_is_sum,mean_is_mean)
  sum_selected:bool = bool.and(sum_is_f64,mean_reduction)
  branch sum_selected mean_bound_select(sum_s,sum_op,sum_x,mean_is_mean) sum_legacy(sum_s,sum_op,sum_x)
block mean_bound_select(mean_bs:mutbuf,mean_bop:u64,mean_bx:u64,mean_selected:bool)
  branch mean_selected mean_bound(mean_bs,mean_bop,mean_bx) dirty_sum(mean_bs,mean_bop,mean_bx)
block mean_bound(mean_s:mutbuf,mean_op:u64,mean_x:u64)
  mean_p:u64 = call(mean_s,mean_x) {"function":"dptr"}
  mean_rank:u64 = call(mean_s,mean_p) {"function":"getw"}
  mean_rank_limit:u64 = const() {"value":4}
  mean_rank_ok:bool = compare.le(mean_rank,mean_rank_limit)
  mean_count_offset:u64 = const() {"value":8}
  mean_count_at:u64 = int.add.wrap(mean_p,mean_count_offset)
  mean_count:u64 = call(mean_s,mean_count_at) {"function":"getw"}
  mean_count_limit:u64 = const() {"value":256}
  mean_count_ok:bool = compare.le(mean_count,mean_count_limit)
  mean_bounds_ok:bool = bool.and(mean_rank_ok,mean_count_ok)
  branch mean_bounds_ok dirty_sum(mean_s,mean_op,mean_x) sum_unsupported(mean_s)
block sum_admit(sum_as:mutbuf,sum_aop:u64,sum_ax:u64)
  sum_source_valid:u64 = call(sum_as,sum_ax) {"function":"f64ad_node_valid"}
  sum_one:u64 = const() {"value":1}
  sum_source_ok:bool = compare.eq(sum_source_valid,sum_one)
  branch sum_source_ok sum_allocate(sum_as,sum_aop,sum_ax) sum_unsupported(sum_as)
block sum_allocate(sum_alloc_s:mutbuf,sum_alloc_op:u64,sum_alloc_x:u64)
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
  branch sum_allocated sum_count(sum_alloc_s,sum_alloc_op,sum_alloc_x,sum_source_p,sum_result) b1(sum_alloc_s)
block sum_count(sum_cs:mutbuf,sum_cop:u64,sum_cx:u64,sum_cp:u64,sum_cy:u64)
  sum_count_offset:u64 = const() {"value":8}
  sum_count_at:u64 = int.add.wrap(sum_cp,sum_count_offset)
  sum_elements:u64 = call(sum_cs,sum_count_at) {"function":"getw"}
  sum_start:u64 = const() {"value":0}
  jump sum_loop(sum_cs,sum_cop,sum_cx,sum_cy,sum_elements,sum_start,sum_start)
block sum_loop(sum_ls:mutbuf,sum_lop:u64,sum_lx:u64,sum_ly:u64,sum_ln:u64,sum_li:u64,sum_acc:u64)
  sum_more:bool = compare.lt(sum_li,sum_ln)
  branch sum_more sum_element(sum_ls,sum_lop,sum_lx,sum_ly,sum_ln,sum_li,sum_acc) mean_finish(sum_ls,sum_lop,sum_lx,sum_ly,sum_ln,sum_acc)
block sum_element(sum_es:mutbuf,sum_eop:u64,sum_ex:u64,sum_ey:u64,sum_en:u64,sum_ei:u64,sum_eacc:u64)
  sum_word:u64 = call(sum_es,sum_ex,sum_ei) {"function":"tget"}
  sum_add:u64 = const() {"value":1}
  sum_left_first:u64 = const() {"value":0}
  sum_next_acc:u64 = call(sum_eacc,sum_word,sum_add,sum_left_first) {"function":"half_addsub_f64"}
  sum_next_index:u64 = int.add.wrap(sum_ei,sum_add)
  jump sum_loop(sum_es,sum_eop,sum_ex,sum_ey,sum_en,sum_next_index,sum_next_acc)
block mean_finish(mean_fs:mutbuf,mean_fop:u64,mean_fx:u64,mean_fy:u64,mean_fn:u64,mean_acc:u64)
  mean_tag:u64 = const() {"value":8}
  mean_divide:bool = compare.eq(mean_fop,mean_tag)
  branch mean_divide mean_average(mean_fs,mean_fop,mean_fx,mean_fy,mean_fn,mean_acc) sum_store(mean_fs,mean_fop,mean_fx,mean_fy,mean_acc)
block mean_average(mean_as:mutbuf,mean_aop:u64,mean_ax:u64,mean_ay:u64,mean_an:u64,mean_aa:u64)
  mean_denominator:u64 = call(mean_an) {"function":"integer_i64_to_f64"}
  mean_value:u64 = call(mean_aa,mean_denominator) {"function":"half_div_f64"}
  jump sum_store(mean_as,mean_aop,mean_ax,mean_ay,mean_value)
block sum_store(sum_ss:mutbuf,sum_sop:u64,sum_sx:u64,sum_sy:u64,sum_value:u64)
  sum_index:u64 = const() {"value":0}
  sum_address:u64 = call(sum_ss,sum_sy,sum_index) {"function":"taddr"}
  sum_width:u64 = const() {"value":8}
  sum_stored:u64 = call(sum_ss,sum_address,sum_width,sum_value) {"function":"typed_store"}
  sum_recorded:u64 = call(sum_ss,sum_sy,sum_sop,sum_sx,sum_index) {"function":"record"}
  ret(sum_recorded)
'''
    unchanged = old[old.index('block sum_unsupported('):old.index('block dirty_sum(')]
    dirty = '''block dirty_sum(dirty_sum_r0_s:mutbuf,dirty_sum_op:u64,dirty_sum_r0_node:u64)
  dirty_sum_call0_result:u64 = call(dirty_sum_r0_s,dirty_sum_r0_node) {"function":"to_view_refresh"}
  dirty_sum_call0_one:u64 = const() {"value":1}
  dirty_sum_call0_ok:bool = compare.eq(dirty_sum_call0_result,dirty_sum_call0_one)
  branch dirty_sum_call0_ok sum_admit(dirty_sum_r0_s,dirty_sum_op,dirty_sum_r0_node) b1(dirty_sum_r0_s)
end
'''
    return prefix + unchanged + dirty


def make_backward(old):
    result = replace_once(old,
        '  sum_selected:bool = compare.eq(sum_op,sum_tag)\n',
        '''  sum_is_sum:bool = compare.eq(sum_op,sum_tag)
  mean_tag:u64 = const() {"value":8}
  mean_is_mean:bool = compare.eq(sum_op,mean_tag)
  sum_selected:bool = bool.or(sum_is_sum,mean_is_mean)
''')
    result = replace_once(result,
        '  jump sum_broadcast_loop(sum_cs,sum_cn,sum_cg,sum_cretain,sum_cparent,sum_cb,sum_count,sum_seed_word,sum_index_zero,sum_broadcast_count_remaining)\n',
        '''  mean_node_p:u64 = call(sum_cs,sum_cn) {"function":"dptr"}
  mean_kind_off:u64 = const() {"value":40}
  mean_kind_at:u64 = int.add.wrap(mean_node_p,mean_kind_off)
  mean_kind:u64 = call(sum_cs,mean_kind_at) {"function":"getw"}
  mean_kind_tag:u64 = const() {"value":8}
  mean_broadcast_selected:bool = compare.eq(mean_kind,mean_kind_tag)
  branch mean_broadcast_selected mean_broadcast_divide(sum_cs,sum_cn,sum_cg,sum_cretain,sum_cparent,sum_cb,sum_count,sum_seed_word,sum_broadcast_count_remaining) sum_broadcast_loop(sum_cs,sum_cn,sum_cg,sum_cretain,sum_cparent,sum_cb,sum_count,sum_seed_word,sum_index_zero,sum_broadcast_count_remaining)
block mean_broadcast_divide(mean_s:mutbuf,mean_n:u64,mean_g:u64,mean_retain:u64,mean_parent:u64,mean_broadcast:u64,mean_count:u64,mean_seed:u64,mean_remaining:u64)
  mean_denominator:u64 = call(mean_count) {"function":"integer_i64_to_f64"}
  mean_input_word:u64 = call(mean_seed,mean_denominator) {"function":"half_div_f64"}
  mean_index:u64 = const() {"value":0}
  jump sum_broadcast_loop(mean_s,mean_n,mean_g,mean_retain,mean_parent,mean_broadcast,mean_count,mean_input_word,mean_index,mean_remaining)
''')
    # The original sum_cg/mean_g stays untouched and reaches f64binaryad_retain.
    assert 'call(sum_rs,sum_rn,sum_rg) {"function":"f64binaryad_retain"}' in result
    return result


def make_valid(old):
    result = replace_once(old,
        '  sum_operation_ok:bool = compare.eq(sum_operation,sum_operation_expected)\n',
        '''  sum_operation_is_sum:bool = compare.eq(sum_operation,sum_operation_expected)
  mean_operation_expected:u64 = const() {"value":8}
  mean_operation_ok:bool = compare.eq(sum_operation,mean_operation_expected)
  sum_operation_ok:bool = bool.or(sum_operation_is_sum,mean_operation_ok)
''')


    result = replace_once(result,
        'sum_binding(sum_fs,sum_fn,sum_p,sum_parent,sum_fremaining)',
        'sum_binding(sum_fs,sum_fn,sum_p,sum_parent,sum_fremaining,sum_operation)')
    result = replace_once(result,
        'block sum_binding(sum_bs:mutbuf,sum_bn:u64,sum_bp:u64,sum_bparent:u64,sum_bremaining:u64)',
        'block sum_binding(sum_bs:mutbuf,sum_bn:u64,sum_bp:u64,sum_bparent:u64,sum_bremaining:u64,mean_bkind:u64)')
    result = replace_once(result,
        'sum_storage(sum_bs,sum_bp,sum_bparent,sum_bremaining)',
        'sum_storage(sum_bs,sum_bp,sum_bparent,sum_bremaining,mean_bkind)')
    result = replace_once(result,
        'block sum_storage(sum_os:mutbuf,sum_op:u64,sum_other:u64,sum_oremaining:u64)',
        'block sum_storage(sum_os:mutbuf,sum_op:u64,sum_other:u64,sum_oremaining:u64,mean_okind:u64)')
    result = replace_once(result,
        '  branch sum_owner_ok sum_parent_prior(sum_os,sum_other,sum_oremaining) sum_no()\n',
        '''  branch sum_owner_ok mean_parent_select(sum_os,sum_other,sum_other_p,sum_oremaining,mean_okind) sum_no()
block mean_parent_select(mean_ps:mutbuf,mean_parent:u64,mean_pp:u64,mean_premaining:u64,mean_pkind:u64)
  mean_ptag:u64 = const() {"value":8}
  mean_check_bound:bool = compare.eq(mean_pkind,mean_ptag)
  branch mean_check_bound mean_parent_bounds(mean_ps,mean_parent,mean_pp,mean_premaining) sum_parent_prior(mean_ps,mean_parent,mean_premaining)
block mean_parent_bounds(mean_cs:mutbuf,mean_cparent:u64,mean_cp:u64,mean_cremaining:u64)
  mean_crank:u64 = call(mean_cs,mean_cp) {"function":"getw"}
  mean_crank_limit:u64 = const() {"value":4}
  mean_crank_ok:bool = compare.le(mean_crank,mean_crank_limit)
  mean_coff:u64 = const() {"value":8}
  mean_cat:u64 = int.add.wrap(mean_cp,mean_coff)
  mean_cnumel:u64 = call(mean_cs,mean_cat) {"function":"getw"}
  mean_cbound:u64 = const() {"value":256}
  mean_cnumel_ok:bool = compare.le(mean_cnumel,mean_cbound)
  mean_cbounded:bool = bool.and(mean_crank_ok,mean_cnumel_ok)
  branch mean_cbounded sum_parent_prior(mean_cs,mean_cparent,mean_cremaining) sum_no()
''')
    return result


def make_release(old):
    result = replace_once(old,
        '  supported_kind:bool = bool.or(sum_prior_supported_kind,sum_selected)\n',
        '''  mean_release_operation:u64 = const() {"value":8}
  mean_release_selected:bool = compare.eq(v16,mean_release_operation)
  mean_release_reduction:bool = bool.or(sum_selected,mean_release_selected)
  supported_kind:bool = bool.or(sum_prior_supported_kind,mean_release_reduction)
''')
    result = replace_once(result,
        '  branch v55 validate(classify_s,classify_node) legacy(classify_s,classify_node)\n',
        '''  branch v55 validate(classify_s,classify_node) held_f64_view(classify_s,classify_node,v13,v16,v52,v44)
block held_f64_view(hv_s:mutbuf,hv_node:u64,hv_p:u64,hv_kind:u64,hv_bounded_live_refs:bool,hv_requires:bool)
  hv_view_tag:u64 = const() {"value":44}
  hv_is_view:bool = compare.eq(hv_kind,hv_view_tag)
  hv_tracked:bool = bool.and(hv_bounded_live_refs,hv_requires)
  hv_selected:bool = bool.and(hv_tracked,hv_is_view)
  branch hv_selected held_view_private(hv_s,hv_node,hv_p) legacy(hv_s,hv_node)
block held_view_private(hp_s:mutbuf,hp_node:u64,hp_p:u64)
  hp_public_offset:u64 = const() {"value":200}
  hp_public_at:u64 = int.add.wrap(hp_p,hp_public_offset)
  hp_public:u64 = call(hp_s,hp_public_at) {"function":"getw"}
  hp_zero:u64 = const() {"value":0}
  hp_private:bool = compare.eq(hp_public,hp_zero)
  branch hp_private validate(hp_s,hp_node) bad(hp_s)
''')
    return result


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--basis', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    raw = args.basis.read_bytes()
    assert sha(raw) == BASIS
    source = raw.decode()
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / 'before').mkdir()
    (args.output / 'after').mkdir()
    transformed = source
    pairs = []
    for name, transform in [('reduce', make_reduce), ('f64ad_backward', make_backward),
                            ('f64ad_node_valid', make_valid),
                            ('typedclone2711_previous_tensor_row_release', make_release)]:
        old = extract(source, name)
        assert sha(old.encode()) == PINS[name]
        new = transform(old)
        assert new.startswith('fn ' + name + '(') and new.endswith('\nend\n')
        transformed = replace_once(transformed, old, new)
        row = dict(function=name)
        for key, body in [('before', old), ('after', new)]:
            relative = key + '/' + name + '.hepta'
            (args.output / relative).write_text(body)
            row[key] = dict(path=relative, bytes=len(body.encode()), sha256=sha(body.encode()))
        pairs.append(row)
    restored = transformed
    for row in reversed(pairs):
        old = (args.output / row['before']['path']).read_text()
        new = (args.output / row['after']['path']).read_text()
        restored = replace_once(restored, new, old)
    assert restored.encode() == raw
    assert args.basis.read_bytes() == raw
    report = dict(schema='heptatorch.f64.mean.delta.v1', status='PASS_COMPLETE_FUNCTION_INVERSE_ONLY',
        basis_source_sha256=BASIS, result_source_sha256=sha(transformed.encode()),
        result_source_bytes=len(transformed.encode()), changes=pairs, added_functions=0,
        complete_source_inverse=True, rank_limit=4, count_limit=256,
        original_sum_and_f32_paths_retained=True, native_executed=False,
        source33_qualified=False, original35_qualified=False, full_pytorch_rewrite_complete=False)
    (args.output / 'source-change.json').write_text(json.dumps(report, indent=2, sort_keys=True) + '\n')
    print(json.dumps({key: report[key] for key in ('status', 'result_source_sha256', 'result_source_bytes')}))


if __name__ == '__main__':
    main()
