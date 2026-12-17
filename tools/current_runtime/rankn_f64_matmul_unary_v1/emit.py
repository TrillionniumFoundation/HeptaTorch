#!/usr/bin/env python3
"""Emit native F64 unary suffixes over the existing rank-N leaf matmul graph.

Every scalar operation, Saved check, reference transition, and VJP executes in
HIA. This producer never computes Tensor values. The direct-leaf input predicate
and partial backward remain unchanged. Each edited body has a complete inverse.
"""
import hashlib

PREFIX = 'ranknf64suffix_'

def pin(value):
    raw = value.encode() if isinstance(value, str) else value
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def emit(B, old):
    B.PREFIX = PREFIX
    F, args, result, error = B.Function, B.args, B.result, B.error
    new, replaced, inverses = {}, {}, []
    def add(f):
        if f.name in old or f.name in new:
            raise ValueError('unique new function ' + f.name)
        new[f.name] = f.done()
    def allof(f, *values):
        value = values[0]
        for other in values[1:]:
            value = f.op('bool.and', value, other)
        return value
    def yes(f, value):
        return f.choose(value, f.const(1), f.const(0))
    def clean(f, s, p, fields):
        value = f.const(0)
        for field in fields:
            value = f.op('bit.or', value, f.load(s, p, field))
        return f.op('compare.eq', value, f.const(0))
    def clone(name, suffix, changes=(), calls=None):
        target = PREFIX + suffix
        body = old[name]
        edits = [('fn ' + name + '(', 'fn ' + target + '(')]
        edits += [('"function":"' + a + '"', '"function":"' + b + '"')
                  for a, b in (calls or {}).items()]
        edits += list(changes)
        log = []
        for before, after in edits:
            count = body.count(before)
            if not count or after in body:
                raise ValueError(('whole specialization', name, before, count))
            body = body.replace(before, after)
            log.append(dict(before=before, after=after, occurrences=count))
        restored = body
        for item in reversed(log):
            if restored.count(item['after']) != item['occurrences']:
                raise ValueError('whole inverse count ' + name)
            restored = restored.replace(item['after'], item['before'])
        if restored != old[name] or target in old or target in new:
            raise ValueError('complete specialization inverse ' + name)
        new[target] = body
        inverses.append(dict(kind='whole_specialization', name=name, new_name=target,
            original=pin(old[name]), derived=pin(body), complete_original=old[name],
            edits=log, whole_inverse=True))
        return target
    def wrap(name, f):
        previous = clone(name, 'previous_' + name)
        body = f.done().replace('fn ' + f.name + '(', 'fn ' + name + '(', 1)
        if previous not in body or name in replaced:
            raise ValueError('complete original fallback ' + name)
        replaced[name] = body
        inverses.append(dict(kind='whole_dispatch', name=name, previous_name=previous,
            original=pin(old[name]), derived=pin(body), complete_original=old[name],
            whole_inverse=True))
    def change(name, edits):
        body = old[name]
        log = []
        for before, after in edits:
            if body.count(before) != 1 or after in body:
                raise ValueError('one complete callsite ' + name)
            body = body.replace(before, after)
            log.append(dict(before=before, after=after))
        inverse = body
        for item in reversed(log):
            inverse = inverse.replace(item['after'], item['before'])
        if inverse != old[name] or name in replaced:
            raise ValueError('whole original edited function inverse ' + name)
        replaced[name] = body
        inverses.append(dict(kind='whole_callsite', name=name, original=pin(old[name]),
            derived=pin(body), complete_original=old[name], edits=log, whole_inverse=True))

    # Only the unary output Saved field296 moves from the zero mask to an
    # explicit complete Storage/Version/range predicate below. Field312 and
    # every other previous geometry and graph restriction remain unchanged.
    clone('ranknmmad3128_geometry', 'geometry', changes=[
        ('  v206:u64 = bit.or(v202,v205)\n', '  v206:u64 = bit.or(v202,v150)\n')])
    clone('ranknmmad3128_basic', 'basic', calls={
        'ranknmmad3128_geometry': PREFIX + 'geometry'}, changes=[
        ('  v49:u64 = bit.or(v45,v48)\n',
         '  suffix_saved_zero:u64 = const() {"value":0}\n'
         '  v49:u64 = bit.or(v45,suffix_saved_zero)\n')])

    # A matmul result can now have incoming unary edges. Preserve every old
    # direct-leaf parent, shape, Saved and binding check; additionally require
    # the unchanged whole-runtime incoming edge census, including duplicates.
    clone('ranknmmad3128_node', 'matmul_held_body', changes=[
        ('  v16:u64 = bit.or(v12,v15)\n',
         '  suffix_incoming_zero:u64 = const() {"value":0}\n'
         '  v16:u64 = bit.or(v12,suffix_incoming_zero)\n')])
    f = F('node_dispatch', args('s', 'node')); s, node = f.start
    previous = f.own('previous_ranknmmad3128_node', s, node)
    f.branch(f.op('compare.eq', previous, f.const(1)), 'one', [], 'held', [s, node])
    s, node = f.block('held', args('s', 'node'))
    full = f.own('matmul_held_body', s, node)
    f.branch(f.op('compare.eq', full, f.const(1)), 'census', [s, node], 'zero', [])
    s, node = f.block('census', args('s', 'node')); p = f.call('dptr', s, node)
    accepted = allof(f, f.op('compare.eq', f.load(s, p, 576), f.const(4)),
        f.op('compare.gt', f.load(s, p, 208), f.const(0)),
        f.op('compare.eq', f.call('stridedchain2414_incoming_valid', s, node), f.const(1)))
    f.ret(yes(f, accepted)); result(f, 'one', 1); result(f, 'zero', 0)
    wrap('ranknmmad3128_node', f)

    f = F('local', args('s', 'node')); s, node = f.start
    valid = f.call('rankn_previous_valid', s, node)
    f.branch(f.op('compare.eq', valid, f.const(1)), 'basic', [s, node], 'zero', [])
    s, node = f.block('basic', args('s', 'node')); full = f.own('basic', s, node)
    f.branch(f.op('compare.eq', full, f.const(1)), 'fields', [s, node], 'zero', [])
    s, node = f.block('fields', args('s', 'node')); p = f.call('dptr', s, node)
    rank, op, parent = f.load(s, p), f.load(s, p, 40), f.load(s, p, 48)
    released = f.load(s, p, 328)
    selected = f.op('bool.or', f.op('compare.eq', op, f.const(14)),
                              f.op('compare.eq', op, f.const(15)))
    accepted = allof(f, selected, clean(f, s, p, (56,80,88,232,280,288,360,384,392,400)),
        f.op('compare.gt', rank, f.const(4)), f.op('compare.le', rank, f.const(64)),
        f.op('compare.eq', f.load(s, p, 576), f.const(4)),
        f.op('compare.eq', f.load(s, p, 32), f.const(1)),
        f.op('compare.eq', f.load(s, p, 72), f.const(1)),
        f.op('compare.le', released, f.const(1)),
        f.op('compare.gt', parent, f.const(0)), f.op('compare.lt', parent, node))
    f.branch(accepted, 'parent', [s, node, parent, released], 'zero', [])
    s, node, parent, released = f.block('parent', args('s', 'node', 'parent', 'released'))
    full = f.own('basic', s, parent)
    f.branch(f.op('compare.eq', full, f.const(1)), 'identity',
             [s, node, parent, released], 'zero', [])
    s, node, parent, released = f.block('identity', args('s', 'node', 'parent', 'released'))
    p, pp = f.call('dptr', s, node), f.call('dptr', s, parent)
    accepted = allof(f, f.op('compare.eq', f.load(s, pp, 32), f.const(1)),
        f.op('compare.ne', f.load(s, p, 216), f.load(s, pp, 216)),
        f.op('compare.ne', f.load(s, p, 224), f.load(s, pp, 224)),
        f.op('compare.eq', f.call('ranknmmad3128_shape_equal', s, node, parent), f.const(1)),
        f.op('compare.eq', f.call('ranknmmad3128_saved_side', s,
            f.load(s, p, 296), node, f.const(1), released), f.const(1)),
        f.op('compare.eq', f.call('stridedchain2414_incoming_valid', s, node), f.const(1)))
    f.ret(yes(f, accepted)); result(f, 'zero', 0); add(f)

    # Iterative strictly decreasing descriptor ids end only at the existing
    # fully validated F64 direct-leaf matmul, never at an arbitrary leaf/view.
    f = F('chain', args('s', 'node')); s, node = f.start
    local = f.own('local', s, node)
    f.branch(f.op('compare.eq', local, f.const(1)), 'parent', [s, node], 'zero', [])
    s, node = f.block('parent', args('s', 'node'))
    parent = f.load(s, f.call('dptr', s, node), 48)
    f.jump('check', [s, parent])
    s, node = f.block('check', args('s', 'node'))
    mm = f.call('ranknmmad3128_node', s, node)
    f.branch(f.op('compare.eq', mm, f.const(1)), 'matmul_dtype', [s, node], 'unary', [s, node])
    s, node = f.block('matmul_dtype', args('s', 'node')); p = f.call('dptr', s, node)
    f.ret(yes(f, allof(f, f.op('compare.eq', f.load(s, p, 576), f.const(4)),
                         f.op('compare.gt', f.load(s, p), f.const(4)))))
    s, node = f.block('unary', args('s', 'node')); local = f.own('local', s, node)
    f.branch(f.op('compare.eq', local, f.const(1)), 'parent', [s, node], 'zero', [])
    result(f, 'zero', 0); add(f)

    f = F('graph', args('s', 'node')); s, node = f.start
    mm = f.call('ranknmmad3128_node', s, node)
    f.branch(f.op('compare.eq', mm, f.const(1)), 'matmul', [s, node], 'unary', [s, node])
    s, node = f.block('matmul', args('s', 'node')); p = f.call('dptr', s, node)
    f.ret(yes(f, allof(f, f.op('compare.eq', f.load(s, p, 576), f.const(4)),
                         f.op('compare.gt', f.load(s, p), f.const(4)))))
    s, node = f.block('unary', args('s', 'node')); f.ret(f.own('chain', s, node)); add(f)

    f = F('any_dispatch', args('s', 'node')); s, node = f.start
    original = f.own('previous_ranknmmad3128_any', s, node)
    f.branch(f.op('compare.eq', original, f.const(1)), 'one', [], 'unary', [s, node])
    s, node = f.block('unary', args('s', 'node')); f.ret(f.own('chain', s, node))
    result(f, 'one', 1); wrap('ranknmmad3128_any', f)

    f = F('held', args('s', 'node')); s, node = f.start
    plain = f.call('ranknmmad3128_plain', s, node)
    f.branch(f.op('compare.eq', plain, f.const(1)), 'one', [], 'graph', [s, node])
    s, node = f.block('graph', args('s', 'node')); f.ret(f.own('graph', s, node))
    result(f, 'one', 1); add(f)
    change('tensor_row_release', [
        ('"function":"ranknmmad3128_plain"', '"function":"' + PREFIX + 'held"')])

    f = F('allocate_admit', args('s', 'node')); s, node = f.start
    accepted = f.own('graph', s, node)
    f.branch(f.op('compare.eq', accepted, f.const(1)), 'one', [], 'bad', [s])
    result(f, 'one', 1); error(f, 'bad', 7); add(f)
    clone('ranknmmad3128_allocate', 'step_allocate', calls={
        'ranknmmad3128_allocate_admit': PREFIX + 'allocate_admit'})
    clone('rankn_f64_unary_tensor', 'forward', calls={
        'rankn_f64_binary_admit': PREFIX + 'allocate_admit',
        'rankn_f64_unary_fill': PREFIX + 'forward_fill'})
    clone('rankn_f64_unary_fill', 'forward_fill', calls={
        'rankn_f64_unary_value': PREFIX + 'forward_word'})
    f = F('forward_word', args('operation', 'word')); op, word = f.start
    f.branch(f.op('compare.eq', op, f.const(15)), 'tanh', [word], 'sigmoid', [word])
    word, = f.block('tanh', args('word')); f.ret(f.call('f64ad_precise_tanh_word', word))
    word, = f.block('sigmoid', args('word')); f.ret(f.call('trans64_2448_word', word, f.const(14)))
    add(f)

    f = F('make', args('s', 'node', 'operation')); s, node, op = f.start
    output = f.own('forward', s, node, node, op)
    f.branch(f.op('compare.ne', output, f.const(0)), 'record', [s, node, op, output], 'zero', [])
    s, node, op, output = f.block('record', args('s', 'node', 'operation', 'output'))
    f.put(s, f.call('dptr', s, output), 32, f.const(1))
    recorded = f.call('ranknmmad3128_record', s, output, op, node, f.const(0))
    f.branch(f.op('compare.eq', recorded, output), 'validate', [s, output], 'zero', [])
    s, output = f.block('validate', args('s', 'output')); valid = f.own('chain', s, output)
    f.branch(f.op('compare.eq', valid, f.const(1)), 'done', [output], 'bad', [s])
    output, = f.block('done', args('output')); f.ret(output)
    result(f, 'zero', 0); error(f, 'bad', 9); add(f)

    f = F('dispatch', args('s', 'left', 'right', 'operation')); s, left, right, op = f.start
    selected = allof(f, f.op('compare.eq', left, right),
        f.op('bool.or', f.op('compare.eq', op, f.const(14)), f.op('compare.eq', op, f.const(15))))
    f.branch(selected, 'admit', [s, left, right, op], 'previous', [s, left, right, op])
    s, left, right, op = f.block('admit', args('s', 'left', 'right', 'operation'))
    accepted = f.own('graph', s, left)
    f.branch(f.op('compare.eq', accepted, f.const(1)), 'make', [s, left, op], 'previous', [s, left, right, op])
    s, node, op = f.block('make', args('s', 'node', 'operation')); f.ret(f.own('make', s, node, op))
    s, left, right, op = f.block('previous', args('s', 'left', 'right', 'operation'))
    f.ret(f.call('rankn_f64_unary_tensor', s, left, right, op)); add(f)

    f = F('lookup', args('s', 'handle')); s, handle = f.start
    node = f.call('rankn_previous_public_node', s, handle)
    f.branch(f.op('compare.ne', node, f.const(0)), 'graph', [s, handle, node], 'zero', [])
    s, handle, node = f.block('graph', args('s', 'handle', 'node')); valid = f.own('graph', s, node)
    f.branch(f.op('compare.eq', valid, f.const(1)), 'done', [node], 'previous', [s, handle])
    node, = f.block('done', args('node')); f.ret(node)
    s, handle = f.block('previous', args('s', 'handle')); f.ret(f.call('rankn_lookup', s, handle))
    result(f, 'zero', 0); add(f)
    change('rankn_f64_unary_command', [
        ('"function":"rankn_lookup"', '"function":"' + PREFIX + 'lookup"'),
        ('"function":"rankn_f64_unary_tensor"', '"function":"' + PREFIX + 'dispatch"')])

    # Every Saved version throughout the unary suffix and terminal matmul is
    # checked before allocating a derivative or updating any leaf gradient.
    f = F('preflight', args('s', 'node')); s, node = f.start
    f.jump('loop', [s, node])
    s, node = f.block('loop', args('s', 'node')); p = f.call('dptr', s, node)
    f.branch(f.op('compare.eq', f.load(s, p, 328), f.const(0)), 'kind', [s, node, p], 'bad', [s])
    s, node, p = f.block('kind', args('s', 'node', 'p'))
    f.branch(f.op('compare.eq', f.load(s, p, 40), f.const(25)), 'matmul', [s, node, p], 'unary', [s, node, p])
    s, node, p = f.block('unary', args('s', 'node', 'p'))
    checked = f.call('graph_saved_check', s, f.load(s, p, 296))
    f.branch(f.op('compare.eq', checked, f.const(1)), 'parent', [s, p], 'zero', [])
    s, p = f.block('parent', args('s', 'p')); f.jump('loop', [s, f.load(s, p, 48)])
    s, node, p = f.block('matmul', args('s', 'node', 'p'))
    checked = f.call('graph_saved_check', s, f.load(s, p, 280))
    f.branch(f.op('compare.eq', checked, f.const(1)), 'right', [s, p], 'zero', [])
    s, p = f.block('right', args('s', 'p')); f.ret(f.call('graph_saved_check', s, f.load(s, p, 288)))
    result(f, 'zero', 0); error(f, 'bad', 7); add(f)

    f = F('step', args('s', 'node', 'seed')); s, node, seed = f.start
    output = f.own('step_allocate', s, node, node, f.const(0))
    f.branch(f.op('compare.ne', output, f.const(0)), 'begin', [s, node, seed, output], 'zero', [])
    s, node, seed, output = f.block('begin', args('s', 'node', 'seed', 'output'))
    p = f.call('dptr', s, node); count, op = f.load(s, p, 8), f.load(s, p, 40)
    f.jump('loop', [s, node, seed, output, count, op, f.const(0)])
    s, node, seed, output, count, op, index = f.block('loop', args('s', 'node', 'seed', 'output', 'count', 'operation', 'index'))
    f.branch(f.op('compare.lt', index, count), 'seed', [s, node, seed, output, count, op, index], 'finish', [s, output])
    s, node, seed, output, count, op, index = f.block('seed', args('s', 'node', 'seed', 'output', 'count', 'operation', 'index'))
    f.branch(f.op('compare.eq', seed, f.const(0)), 'implicit', [s, node, seed, output, count, op, index],
             'explicit', [s, node, seed, output, count, op, index])
    s, node, seed, output, count, op, index = f.block('implicit', args('s', 'node', 'seed', 'output', 'count', 'operation', 'index'))
    f.jump('value', [s, node, seed, output, count, op, index, f.const(4607182418800017408)])
    s, node, seed, output, count, op, index = f.block('explicit', args('s', 'node', 'seed', 'output', 'count', 'operation', 'index'))
    gradient = f.call('ranknmmad3128_linear_word', s, seed, index)
    f.jump('value', [s, node, seed, output, count, op, index, gradient])
    s, node, seed, output, count, op, index, gradient = f.block('value', args('s', 'node', 'seed', 'output', 'count', 'operation', 'index', 'gradient'))
    value = f.call('ranknmmad3128_linear_word', s, node, index)
    derivative = f.call('f64ad_vjp_word', op, gradient, value)
    stored = f.call('ranknmm_restore_v1_store', s, output, index, derivative, f.const(4))
    f.branch(f.op('compare.eq', stored, f.const(1)), 'loop',
             [s, node, seed, output, count, op, f.op('int.add.wrap', index, f.const(1))], 'zero', [])
    s, output = f.block('finish', args('s', 'output'))
    f.put(s, f.call('dptr', s, output), 200, f.const(0))
    valid = f.call('ranknmmad3128_gradient', s, output, f.const(0))
    f.branch(f.op('compare.eq', valid, f.const(1)), 'done', [output], 'bad', [s])
    output, = f.block('done', args('output')); f.ret(output)
    result(f, 'zero', 0); error(f, 'bad', 9); add(f)

    f = F('release_suffix', args('s', 'node')); s, node = f.start
    f.jump('loop', [s, node])
    s, node = f.block('loop', args('s', 'node')); p = f.call('dptr', s, node)
    f.branch(f.op('compare.eq', f.load(s, p, 40), f.const(25)), 'one', [], 'release', [s, node, p])
    s, node, p = f.block('release', args('s', 'node', 'p')); parent = f.load(s, p, 48)
    released = f.call('release_backward_saved_body', s, node)
    f.branch(f.op('compare.eq', released, f.const(1)), 'loop', [s, parent], 'zero', [])
    result(f, 'one', 1); result(f, 'zero', 0); add(f)

    f = F('backward', args('s', 'node', 'seed', 'retain')); s, node, seed, retain = f.start
    accepted = f.call('ranknmmad3128_seed', s, node, seed)
    f.branch(f.op('compare.eq', accepted, f.const(1)), 'preflight', [s, node, seed, retain], 'zero', [])
    s, node, seed, retain = f.block('preflight', args('s', 'node', 'seed', 'retain'))
    checked = f.own('preflight', s, node)
    f.branch(f.op('compare.eq', checked, f.const(1)), 'begin', [s, node, seed, retain], 'zero', [])
    s, node, seed, retain = f.block('begin', args('s', 'node', 'seed', 'retain'))
    startnode = f.call('getw', s, f.const(8))
    f.jump('loop', [s, node, node, seed, retain, startnode])
    s, root, node, seed, retain, startnode = f.block('loop', args('s', 'root', 'node', 'seed', 'retain', 'startnode'))
    p = f.call('dptr', s, node)
    f.branch(f.op('compare.eq', f.load(s, p, 40), f.const(25)), 'matmul',
             [s, root, node, seed, retain, startnode], 'unary', [s, root, node, seed, retain, startnode, p])
    s, root, node, seed, retain, startnode, p = f.block('unary', args('s', 'root', 'node', 'seed', 'retain', 'startnode', 'p'))
    parent = f.load(s, p, 48); gradient = f.own('step', s, node, seed)
    f.branch(f.op('compare.ne', gradient, f.const(0)), 'loop',
             [s, root, parent, gradient, retain, startnode], 'zero', [])
    s, root, node, seed, retain, startnode = f.block('matmul', args('s', 'root', 'node', 'seed', 'retain', 'startnode'))
    done = f.call('ranknmmad3128_backward', s, node, seed, retain)
    f.branch(f.op('compare.eq', done, f.const(1)), 'policy', [s, root, retain, startnode], 'zero', [])
    s, root, retain, startnode = f.block('policy', args('s', 'root', 'retain', 'startnode'))
    f.branch(f.op('compare.eq', retain, f.const(0)), 'release', [s, root, startnode], 'finish', [s, startnode])
    s, root, startnode = f.block('release', args('s', 'root', 'startnode'))
    released = f.own('release_suffix', s, root)
    f.branch(f.op('compare.eq', released, f.const(1)), 'finish', [s, startnode], 'zero', [])
    s, startnode = f.block('finish', args('s', 'startnode')); f.ret(f.call('finish_command', s, startnode))
    result(f, 'zero', 0); add(f)

    f = F('backward_command', args('s', 'handle', 'seedhandle', 'retain')); s, handle, seedhandle, retain = f.start
    f.branch(f.op('compare.le', retain, f.const(1)), 'lookup', [s, handle, seedhandle, retain], 'bad', [s])
    s, handle, seedhandle, retain = f.block('lookup', args('s', 'handle', 'seedhandle', 'retain'))
    node = f.call('rankn_previous_public_node', s, handle)
    f.branch(f.op('compare.ne', node, f.const(0)), 'select', [s, handle, seedhandle, retain, node], 'zero', [])
    s, handle, seedhandle, retain, node = f.block('select', args('s', 'handle', 'seedhandle', 'retain', 'node'))
    selected = f.own('chain', s, node)
    f.branch(f.op('compare.eq', selected, f.const(1)), 'seed', [s, node, seedhandle, retain],
             'previous', [s, handle, seedhandle, retain])
    s, node, seedhandle, retain = f.block('seed', args('s', 'node', 'seedhandle', 'retain'))
    f.branch(f.op('compare.eq', seedhandle, f.const(0)), 'execute', [s, node, f.const(0), retain],
             'explicit', [s, node, seedhandle, retain])
    s, node, seedhandle, retain = f.block('explicit', args('s', 'node', 'seedhandle', 'retain'))
    seed = f.call('rankn_previous_public_node', s, seedhandle)
    f.branch(f.op('compare.ne', seed, f.const(0)), 'execute', [s, node, seed, retain], 'zero', [])
    s, node, seed, retain = f.block('execute', args('s', 'node', 'seed', 'retain'))
    f.ret(f.own('backward', s, node, seed, retain))
    s, handle, seedhandle, retain = f.block('previous', args('s', 'handle', 'seedhandle', 'retain'))
    f.ret(f.own('previous_backward_command', s, handle, seedhandle, retain))
    result(f, 'zero', 0); error(f, 'bad', 7); wrap('backward_command', f)
    return new, replaced, inverses
