"""Preserve typed scan gradients and admit exact existing F32 generic bindings."""
from hia_emit import Function, S, N, U


def generic_bound():
    f = Function('scangrad_v1_generic_bound', [S, N], 'g')
    v = f.block('start', [S, N])
    zero = f.constant(0)
    selected = f.call('scanad3845_selected', v['s'], v['node'])
    ready = f.both(f.compare('eq', selected, f.constant(1)),
                   f.compare('eq', f.global_read(v['s'], 0), zero))
    f.branch(ready, 'node', [v['s'], v['node']], 'zero', [])

    v = f.block('node', [S, N])
    p = f.call('dptr', v['s'], v['node'])
    gradient = f.read(v['s'], p, 384)
    generation = f.read(v['s'], p, 392)
    zero = f.constant(0)
    one = f.constant(1)
    checks = [f.compare('eq', f.read(v['s'], p, 576), zero),
              f.compare('le', f.read(v['s'], p), f.constant(4)),
              f.compare('eq', f.read(v['s'], p, 32), one),
              f.compare('eq', f.read(v['s'], p, 360), one),
              f.compare('gt', gradient, zero),
              f.compare('lt', gradient, f.global_read(v['s'], 8)),
              f.compare('ne', gradient, v['node']),
              f.compare('gt', generation, zero)]
    f.branch(f.both(*checks), 'identity', [v['s'], v['node'], gradient, generation], 'zero', [])

    args = [S, N, U('gradient'), U('generation')]
    v = f.block('identity', args)
    pointer = f.call('rankn_previous_private_tensor', v['s'], v['gradient'], v['generation'])
    valid = f.compare('ne', pointer, f.constant(0))
    f.branch(valid, 'gradient', [v['s'], v['node'], v['gradient'], pointer], 'zero', [])

    args = [S, N, U('gradient'), U('pointer')]
    v = f.block('gradient', args)
    zero = f.constant(0)
    one = f.constant(1)
    checks = [f.compare('eq', f.read(v['s'], v['pointer'], 576), zero),
              f.compare('le', f.read(v['s'], v['pointer']), f.constant(4)),
              f.compare('eq', f.read(v['s'], v['pointer'], 32), zero),
              f.compare('eq', f.read(v['s'], v['pointer'], 40), zero),
              f.compare('ge', f.read(v['s'], v['pointer'], 400), one)]
    for offset in (360, 384, 392):
        checks.append(f.compare('eq', f.read(v['s'], v['pointer'], offset), zero))
    f.branch(f.both(*checks), 'representation', [v['s'], v['node'], v['gradient']], 'zero', [])

    args = [S, N, U('gradient')]
    v = f.block('representation', args)
    typed = f.call('scanad3845_gradient', v['s'], v['gradient'], f.constant(0))
    f.branch(f.compare('eq', typed, f.constant(0)), 'legacy', [v['s'], v['node'], v['gradient']], 'zero', [])

    v = f.block('legacy', args)
    valid = f.call('scanad3845_previous_descriptor_valid', v['s'], v['gradient'])
    f.branch(f.compare('eq', valid, f.constant(1)), 'shape', [v['s'], v['node'], v['gradient']], 'zero', [])

    v = f.block('shape', args)
    equal = f.call('ranknmmad3128_shape_equal', v['s'], v['node'], v['gradient'])
    f.ret(equal)
    f.zero()
    return f.finish()


def gradient_kind():
    f = Function('scangrad_v1_gradient', [S, N, U('gradient')], 'k')
    v = f.block('start', [S, N, U('gradient')])
    typed = f.call('scanad3845_gradient', v['s'], v['gradient'], f.constant(0))
    f.branch(f.compare('eq', typed, f.constant(1)), 'yes', [], 'generic', [v['s'], v['node'], v['gradient']])
    v = f.block('generic', [S, N, U('gradient')])
    selected = f.call('scanad3845_selected', v['s'], v['node'])
    f.branch(f.compare('eq', selected, f.constant(1)), 'binding', [v['s'], v['node'], v['gradient']], 'zero', [])
    v = f.block('binding', [S, N, U('gradient')])
    p = f.call('dptr', v['s'], v['node'])
    bound = f.read(v['s'], p, 384)
    f.branch(f.compare('eq', bound, v['gradient']), 'validate', [v['s'], v['node']], 'zero', [])
    v = f.block('validate', [S, N])
    f.ret(f.call('scangrad_v1_generic_bound', v['s'], v['node']))
    f.block('yes', [])
    f.ret(f.constant(1))
    f.zero()
    return f.finish()


def build(originals):
    helpers = {name: body for name, body in (
        ('scangrad_v1_generic_bound', generic_bound()),
        ('scangrad_v1_gradient', gradient_kind()),
    )}
    replacements, inverses = {}, []
    before = originals['scanad3845_binding']
    old = '  a22:u64 = call(s_bound,g_bound,a21) {"function":"scanad3845_gradient"}'
    new = '  a22:u64 = call(s_bound,leaf_bound,g_bound) {"function":"scangrad_v1_gradient"}'
    assert before.count(old) == 1
    after = before.replace(old, new, 1)
    assert after.replace(new, old, 1) == before
    replacements['scanad3845_binding'] = after
    inverses.append(dict(function='scanad3845_binding', edits=[dict(before=old, after=new)]))

    before = originals['gradient_get_public']
    old = '  branch a6 get(select_s,select_node) previous(select_s,select_handle)'
    new = '''  branch a6 representation(select_s,select_handle,select_node) previous(select_s,select_handle)
block representation(rep_s:mutbuf,rep_handle:u64,rep_node:u64)
  rep_generic:u64 = call(rep_s,rep_node) {"function":"scangrad_v1_generic_bound"}
  rep_one:u64 = const() {"value":1}
  rep_old:bool = compare.eq(rep_generic,rep_one)
  branch rep_old previous(rep_s,rep_handle) get(rep_s,rep_node)'''
    assert before.count(old) == 1
    after = before.replace(old, new, 1)
    assert after.replace(new, old, 1) == before
    replacements['gradient_get_public'] = after
    inverses.append(dict(function='gradient_get_public', edits=[dict(before=old, after=new)]))
    return helpers, replacements, inverses
