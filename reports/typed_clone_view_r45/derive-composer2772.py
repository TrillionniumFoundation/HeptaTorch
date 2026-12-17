from pathlib import Path
import hashlib,json,ast
old=Path('compose-clone-view2769-v7.py').read_bytes();assert hashlib.sha256(old).hexdigest()=='76bdd18c4dddb8191639c689e76ab0436338072c1ecbcf4b92bd00053e47bd26'
s=old.decode();edits=[]
def edit(a,b):
 global s
 assert s.count(a)==1 and b not in s,(a,s.count(a));s=s.replace(a,b);edits.append(dict(before=a,after=b,count=1))
edit("    'tvjp213_admit': 'vjp213_admit',\n","    'tvjp213_admit': 'vjp213_admit',\n    'typed_autograd217_gradient_valid': 'gradient_valid_empty',\n")
anchor="    # The local child check intentionally contains no ancestor or owner census.\n"
add="""    # The full gradient descriptor/ownership validator remains; its final
    # layout check uses the existing identical nonempty check plus empty layout.
    derive('typed_autograd217_gradient_valid', 'gradient_valid_empty', [(
        b'{"function":"u1555_rankn_typed_view_vjp_base_contiguous"}',
        b'{"function":"strided60015_contiguous"}',
    )])

"""
edit(anchor,add+anchor)
anchor="    f = dsl.Function('consume_seed', dsl.args('s', 'seed', 'floor'))\n"
add="""    # Two varying extent-two zero-stride axes are reduced in reverse
    # dimension order, exactly reusing the existing typed sum-pair rounding.
    # All other axes must be singleton; the full view validator runs below.
    f = dsl.Function('zero_square', dsl.args('s', 'view'))
    s, view = f.start
    p = f.call('dptr', s, view)
    count, rank = f.load(s, p, 8), f.load(s, p, 0)
    shape, strides = f.call('rankn_shape_base', s, view), f.call('rankn_stride_base', s, view)
    f.branch(f.op('compare.eq', count, f.const(4)), 'loop', [s, rank, shape, strides, f.const(0)], 'zero', [])
    s, rank, shape, strides, axis = f.block('loop', dsl.args('s', 'rank', 'shape', 'strides', 'axis'))
    f.branch(f.op('compare.lt', axis, rank), 'axis', [s, rank, shape, strides, axis], 'one', [])
    s, rank, shape, strides, axis = f.block('axis', dsl.args('s', 'rank', 'shape', 'strides', 'axis'))
    delta = f.op('int.mul.wrap', axis, f.const(8))
    size = f.call('getw', s, f.op('int.add.wrap', shape, delta))
    stride = f.call('getw', s, f.op('int.add.wrap', strides, delta))
    singleton = f.op('compare.eq', size, f.const(1))
    pair = f.op('bool.and', f.op('compare.eq', size, f.const(2)), f.op('compare.eq', stride, f.const(0)))
    f.branch(f.op('bool.or', singleton, pair), 'loop',
             [s, rank, shape, strides, f.op('int.add.wrap', axis, f.const(1))], 'zero', [])
    dsl.result(f, 'one', 1)
    dsl.result(f, 'zero', 0)
    add(f)

    f = dsl.Function('special_view_vjp', dsl.args('s', 'view', 'base', 'seed'))
    s, view, base, seed = f.start
    p = f.call('dptr', s, view)
    count = f.load(s, p, 8)
    square = f.own('zero_square', s, view)
    special = f.op('bool.or', f.op('compare.eq', count, f.const(0)), f.op('compare.eq', square, f.const(1)))
    f.branch(special, 'validate', [s, view, base, seed, count], 'previous', [s, view, base, seed])
    s, view, base, seed = f.block('previous', dsl.args('s', 'view', 'base', 'seed'))
    f.ret(f.call('tvjp216_tensor', s, view, base, seed))
    s, view, base, seed, count = f.block('validate', dsl.args('s', 'view', 'base', 'seed', 'count'))
    checks = [
        f.call('typedview2732_view_valid', s, view),
        f.call('u1542_rankn_adview_base_valid', s, base),
        f.call('strided60015_contiguous', s, base),
        f.call('typed_autograd217_gradient_valid', s, seed, f.const(0)),
        f.call('typed_autograd217_shape_equal', s, view, seed),
    ]
    ok = f.op('compare.eq', checks[0], f.const(1))
    for check in checks[1:]:
        ok = f.op('bool.and', ok, f.op('compare.eq', check, f.const(1)))
    f.branch(ok, 'allocate', [s, view, base, seed, count], 'bad', [s])
    s, view, base, seed, count = f.block('allocate', dsl.args('s', 'view', 'base', 'seed', 'count'))
    result = f.call('u1555_rankn_typed_view_vjp_output', s, base)
    f.branch(f.op('compare.ne', result, f.const(0)), 'empty', [s, view, base, seed, count, result], 'zero', [])
    s, view, base, seed, count, result = f.block('empty', dsl.args('s', 'view', 'base', 'seed', 'count', 'result'))
    f.branch(f.op('compare.eq', count, f.const(0)), 'done', [result], 'bounds', [s, view, base, seed, result])
    s, view, base, seed, result = f.block('bounds', dsl.args('s', 'view', 'base', 'seed', 'result'))
    bp, vp = f.call('dptr', s, base), f.call('dptr', s, view)
    base_data, view_data, base_count = f.load(s, bp, 16), f.load(s, vp, 16), f.load(s, bp, 8)
    relative = f.op('int.sub.wrap', view_data, base_data)
    width = f.const(2)
    fits = f.op('bool.and', f.op('compare.ge', view_data, base_data),
                f.op('compare.lt', relative, f.op('int.mul.wrap', base_count, width)))
    aligned = f.op('compare.eq', f.op('int.rem.checked', relative, width), f.const(0))
    f.branch(f.op('bool.and', fits, aligned), 'sum', [s, seed, result, relative], 'bad', [s])
    s, seed, result, relative = f.block('sum', dsl.args('s', 'seed', 'result', 'relative'))
    dtype = f.call('tensor_dtype', s, seed)
    values = []
    for i in range(4):
        at = f.call('u1524_rankn_fill_address', s, seed, f.const(i))
        values.append(f.call('typed_load', s, at, f.const(2)))
    first = f.call('typed_vjp215_sum_pair', values[0], values[1], dtype)
    second = f.call('typed_vjp215_sum_pair', values[2], values[3], dtype)
    total = f.call('typed_vjp215_sum_pair', first, second, dtype)
    error = f.call('getw', s, f.const(0))
    f.branch(f.op('compare.eq', error, f.const(0)), 'store', [s, result, relative, total], 'zero', [])
    s, result, relative, total = f.block('store', dsl.args('s', 'result', 'relative', 'total'))
    rp = f.call('dptr', s, result)
    result_data = f.load(s, rp, 16)
    stored = f.call('typed_store', s, f.op('int.add.wrap', result_data, relative), f.const(2), total)
    error = f.call('getw', s, f.const(0))
    f.branch(f.op('compare.eq', error, f.const(0)), 'done', [result], 'zero', [])
    result, = f.block('done', [('result', 'u64')])
    f.ret(result)
    dsl.result(f, 'zero', 0)
    dsl.error(f, 'bad', 9)
    add(f)

"""
edit(anchor,add+anchor)
edit("    derive(original_vjp, 'view_contribution', [(old_tail, new_tail)])\n",
"""    derive(original_vjp, 'view_contribution', [
        (old_tail, new_tail),
        (b'{"function":"u1555_rankn_typed_view_vjp_base_contiguous"}',
         b'{"function":"strided60015_contiguous"}'),
        (b'{"function":"tvjp216_tensor"}',
         b'{"function":"cloneview2748_special_view_vjp"}'),
    ])
""")
edit("len(aliases) == 15 and len(helpers) == 6, 'exact fifteen replacements and six helpers'","len(aliases) == 16 and len(helpers) == 8, 'exact sixteen replacements and eight helpers'")
edit("len(after) == 2769","len(after) == 2772")
edit("== 2733, 'all2733 untouched whole parent functions identical'","== 2732, 'all2732 untouched whole parent functions identical'")
edit("heptatorch.typed-clone-view2769.source.v6","heptatorch.typed-clone-view2772.source.v8")
edit("parent_functions=2748,functions=2769","parent_functions=2748,functions=2772")
edit("unchanged_parent_functions=2733","unchanged_parent_functions=2732")
inverse=s
for e in reversed(edits):assert inverse.count(e['after'])==1;inverse=inverse.replace(e['after'],e['before'])
assert inverse.encode()==old
ast.parse(s);compile(s,'compose-clone-view2772-v8.py','exec')
Path('compose-clone-view2772-v8.py').write_text(s)
pin=lambda x:dict(bytes=len(x),sha256=hashlib.sha256(x).hexdigest())
r=dict(status='PASS_COMPLETE_COMPOSER_INVERSE_SOURCE_ONLY',before=pin(old),after=pin(s.encode()),edits=edits,whole_original_inverse=True,empty_view_vjp=True,two_expanded_extent_two_axes=True,all_old_rounding_helpers_unchanged=True)
Path('compose2772-inverse.json').write_text(json.dumps(r,sort_keys=True,indent=2)+'\n');print(json.dumps({k:v for k,v in r.items() if k!='edits'}))

