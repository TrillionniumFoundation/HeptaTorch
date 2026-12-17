#!/usr/bin/env python3
"""Compose two bounded native F64 rank-N matmul layers without recursive admission."""
import hashlib

PREFIX = 'ranknf64double_'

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


    def replace_body(name, f):
        body = f.done().replace('fn ' + f.name + '(', 'fn ' + name + '(', 1)
        if name in replaced:
            raise ValueError('one entire replacement ' + name)
        replaced[name] = body
        inverses.append(dict(kind='whole_body', name=name, original=pin(old[name]),
            derived=pin(body), complete_original=old[name], whole_inverse=True))

    # Freeze the complete direct-leaf inner matmul predicate and its held-node
    # variant against the pre-prefix input predicate. The public input wrapper
    # can then admit this layer without creating a recursive call graph.
    leaf_input = 'ranknf64prefix_previous_ranknmmad3128_input'
    clone('ranknf64suffix_previous_ranknmmad3128_node', 'inner_direct',
        calls={'ranknmmad3128_input': leaf_input})
    clone('ranknf64suffix_matmul_held_body', 'inner_held',
        calls={'ranknmmad3128_input': leaf_input})
    clone('ranknmmad3128_node', 'inner_node', calls={
        'ranknf64suffix_previous_ranknmmad3128_node': PREFIX + 'inner_direct',
        'ranknf64suffix_matmul_held_body': PREFIX + 'inner_held'})

    f = F('inner', args('s', 'node')); s, node = f.start
    valid = f.own('inner_node', s, node)
    f.branch(f.op('compare.eq', valid, f.const(1)), 'dtype', [s, node], 'zero', [])
    s, node = f.block('dtype', args('s', 'node')); p = f.call('dptr', s, node)
    f.ret(yes(f, allof(f, f.op('compare.eq', f.load(s, p, 576), f.const(4)),
                         f.op('compare.gt', f.load(s, p), f.const(4)))))
    result(f, 'zero', 0); add(f)

    f = F('input', args('s', 'node')); s, node = f.start
    prior = f.own('previous_ranknmmad3128_input', s, node)
    f.branch(f.op('compare.eq', prior, f.const(1)), 'one', [], 'inner', [s, node])
    s, node = f.block('inner', args('s', 'node')); f.ret(f.own('inner', s, node))
    result(f, 'one', 1); wrap('ranknmmad3128_input', f)

    # Before any leaf gradient changes, check every Saved set of the outer
    # matmul and both inner matmuls or unary-prefix inputs.
    f = F('input_preflight', args('s', 'node')); s, node = f.start
    inner = f.own('inner', s, node)
    f.branch(f.op('compare.eq', inner, f.const(1)), 'matmul', [s, node], 'prefix', [s, node])
    s, node = f.block('matmul', args('s', 'node'))
    f.ret(f.call('ranknf64prefix_previous_ranknf64suffix_preflight', s, node))
    s, node = f.block('prefix', args('s', 'node'))
    f.ret(f.call('ranknf64prefix_preflight', s, node)); add(f)

    # The full existing preflight is preserved byte for byte except its two
    # immediate input checks. Their default remains the whole prefix checker.
    before = '"function":"ranknf64prefix_preflight"'
    after = '"function":"' + PREFIX + 'input_preflight"'
    body = old['ranknf64suffix_preflight']
    if body.count(before) != 2 or after in body:
        raise ValueError('both complete outer preflight input callsites')
    current = body.replace(before, after)
    if current.replace(after, before) != body:
        raise ValueError('whole preflight inverse')
    replaced['ranknf64suffix_preflight'] = current
    inverses.append(dict(kind='whole_callsite', name='ranknf64suffix_preflight',
        original=pin(body), derived=pin(current), complete_original=body,
        edits=[dict(before=before, after=after, occurrences=2)], whole_inverse=True))

    # Each input derivative is freshly produced by the outer native matmul.
    # Inner backward reads that derivative as a seed and never adopts it.
    f = F('single_backward', args('s', 'node', 'gradient', 'retain'))
    s, node, gradient, retain = f.start
    f.branch(f.op('compare.eq', gradient, f.const(0)), 'one', [], 'kind', [s, node, gradient, retain])
    s, node, gradient, retain = f.block('kind', args('s', 'node', 'gradient', 'retain'))
    selected = f.own('inner', s, node)
    f.branch(f.op('compare.eq', selected, f.const(1)), 'matmul', [s, node, gradient, retain],
        'prefix', [s, node, gradient, retain])
    s, node, gradient, retain = f.block('matmul', args('s', 'node', 'gradient', 'retain'))
    done = f.call('ranknf64prefix_previous_ranknmmad3128_backward', s, node, gradient, retain)
    f.branch(f.op('compare.eq', done, f.const(1)), 'clear', [s, gradient], 'zero', [])
    s, gradient = f.block('clear', args('s', 'gradient'))
    f.put(s, f.call('dptr', s, gradient), 200, f.const(0)); f.jump('one', [])
    s, node, gradient, retain = f.block('prefix', args('s', 'node', 'gradient', 'retain'))
    done = f.call('ranknf64prefix_input_backward', s, node, f.const(0), gradient, f.const(0))
    f.branch(f.op('compare.eq', done, f.const(1)), 'policy', [s, node, retain], 'zero', [])
    s, node, retain = f.block('policy', args('s', 'node', 'retain'))
    f.branch(f.op('compare.eq', retain, f.const(0)), 'release', [s, node], 'one', [])
    s, node = f.block('release', args('s', 'node'))
    f.ret(f.call('ranknf64prefix_release', s, node))
    result(f, 'one', 1); result(f, 'zero', 0); add(f)

    # Merge a shared immediate inner before its VJP, and otherwise advance
    # larger descriptor ids first. Inner matmuls have only direct leaf/plain
    # inputs, so they cannot depend on each other. Shared leaf contributions
    # use the entire existing accumulation and binding implementation.
    f = F('pair_backward', args('s', 'left', 'right', 'lg', 'rg', 'retain'))
    s, left, right, lg, rg, retain = f.start
    shared = allof(f, f.op('compare.eq', left, right),
        f.op('compare.ne', lg, f.const(0)), f.op('compare.ne', rg, f.const(0)))
    f.branch(shared, 'merge', [s, left, lg, rg, retain], 'order', [s, left, right, lg, rg, retain])
    s, node, lg, rg, retain = f.block('merge', args('s', 'node', 'lg', 'rg', 'retain'))
    done = f.call('ranknmmad3128_accumulate_fill', s, lg, rg, lg, f.const(1))
    f.branch(f.op('compare.eq', done, f.const(1)), 'merged', [s, node, lg, rg, retain], 'zero', [])
    s, node, lg, rg, retain = f.block('merged', args('s', 'node', 'lg', 'rg', 'retain'))
    f.put(s, f.call('dptr', s, rg), 200, f.const(0))
    f.ret(f.own('single_backward', s, node, lg, retain))
    s, left, right, lg, rg, retain = f.block('order', args('s', 'left', 'right', 'lg', 'rg', 'retain'))
    choose_left = f.op('compare.gt', left, right)
    first, first_g = f.choose(choose_left, left, right), f.choose(choose_left, lg, rg)
    second, second_g = f.choose(choose_left, right, left), f.choose(choose_left, rg, lg)
    done = f.own('single_backward', s, first, first_g, retain)
    f.branch(f.op('compare.eq', done, f.const(1)), 'second', [s, second, second_g, retain], 'zero', [])
    s, node, gradient, retain = f.block('second', args('s', 'node', 'gradient', 'retain'))
    f.ret(f.own('single_backward', s, node, gradient, retain))
    result(f, 'zero', 0); add(f)

    before = 'call(accumulate_s,accumulate_a,accumulate_b,accumulate_ga,accumulate_gb) {"function":"ranknmmad3128_accumulate_pair"}'
    after = 'call(accumulate_s,accumulate_a,accumulate_b,accumulate_ga,accumulate_gb,accumulate_retain) {"function":"' + PREFIX + 'pair_backward"}'
    clone('ranknf64prefix_previous_ranknmmad3128_backward', 'outer_backward_body',
        changes=[(before, after)])

    f = F('backward', args('s', 'node', 'seed', 'retain')); s, node, seed, retain = f.start
    valid = f.call('ranknmmad3128_node', s, node)
    f.branch(f.op('compare.eq', valid, f.const(1)), 'parents', [s, node, seed, retain],
        'previous', [s, node, seed, retain])
    s, node, seed, retain = f.block('parents', args('s', 'node', 'seed', 'retain'))
    p = f.call('dptr', s, node)
    selected = f.op('bool.or',
        f.op('compare.eq', f.own('inner', s, f.load(s, p, 48)), f.const(1)),
        f.op('compare.eq', f.own('inner', s, f.load(s, p, 56)), f.const(1)))
    f.branch(selected, 'retain', [s, node, seed, retain], 'previous', [s, node, seed, retain])
    s, node, seed, retain = f.block('retain', args('s', 'node', 'seed', 'retain'))
    f.branch(f.op('compare.le', retain, f.const(1)), 'seed', [s, node, seed, retain], 'bad', [s])
    s, node, seed, retain = f.block('seed', args('s', 'node', 'seed', 'retain'))
    checked = f.call('ranknmmad3128_seed', s, node, seed)
    f.branch(f.op('compare.eq', checked, f.const(1)), 'preflight', [s, node, seed, retain], 'zero', [])
    s, node, seed, retain = f.block('preflight', args('s', 'node', 'seed', 'retain'))
    checked = f.call('ranknf64suffix_preflight', s, node)
    f.branch(f.op('compare.eq', checked, f.const(1)), 'execute', [s, node, seed, retain], 'zero', [])
    s, node, seed, retain = f.block('execute', args('s', 'node', 'seed', 'retain'))
    f.ret(f.own('outer_backward_body', s, node, seed, retain))
    s, node, seed, retain = f.block('previous', args('s', 'node', 'seed', 'retain'))
    f.ret(f.own('previous_ranknmmad3128_backward', s, node, seed, retain))
    result(f, 'zero', 0); error(f, 'bad', 7); wrap('ranknmmad3128_backward', f)

    # The existing outer partial/fill guards call this predicate. Extend their
    # refusal boundary to new double-matmul roots and their unary suffixes,
    # while retaining the complete prefix-family classification.
    f = F('contains', args('s', 'node')); s, node = f.start
    prior = f.own('previous_ranknf64prefix_contains', s, node)
    f.branch(f.op('compare.eq', prior, f.const(1)), 'one', [], 'graph', [s, node])
    s, node = f.block('graph', args('s', 'node'))
    valid = f.call('ranknf64suffix_graph', s, node)
    f.branch(f.op('compare.eq', valid, f.const(1)), 'loop', [s, node], 'zero', [])
    s, node = f.block('loop', args('s', 'node')); p = f.call('dptr', s, node)
    kind = f.load(s, p, 40)
    f.branch(f.op('compare.eq', kind, f.const(25)), 'matmul', [s, p], 'leaf', [s, p, kind])
    s, p, kind = f.block('leaf', args('s', 'p', 'kind'))
    f.branch(f.op('compare.eq', kind, f.const(0)), 'zero', [], 'parent', [s, p])
    s, p = f.block('parent', args('s', 'p')); f.jump('loop', [s, f.load(s, p, 48)])
    s, p = f.block('matmul', args('s', 'p'))
    selected = f.op('bool.or',
        f.op('compare.eq', f.own('inner', s, f.load(s, p, 48)), f.const(1)),
        f.op('compare.eq', f.own('inner', s, f.load(s, p, 56)), f.const(1)))
    f.ret(yes(f, selected)); result(f, 'one', 1); result(f, 'zero', 0); wrap('ranknf64prefix_contains', f)
    return new, replaced, inverses
