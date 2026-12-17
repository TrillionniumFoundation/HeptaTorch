#!/usr/bin/env python3
"""Extend F64 rank-N leaf unary chains through a terminal matmul in native HIA.

Every complete prior function and specialization has an exact inverse. Native
predicates, Saved preflight, topological gradient merging and release execute
in HIA. Python only emits and validates complete source text.
"""
import hashlib

PREFIX = 'ranknf64prefix_'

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

    # Only actual high-rank F64 leaves can terminate the new unary prefix.
    f = F('leaf', args('s', 'node')); s, node = f.start
    valid = f.call('ranknmmad3128_leaf', s, node)
    f.branch(f.op('compare.eq', valid, f.const(1)), 'dtype', [s, node], 'zero', [])
    s, node = f.block('dtype', args('s', 'node')); p = f.call('dptr', s, node)
    f.ret(yes(f, allof(f, f.op('compare.eq', f.load(s, p, 576), f.const(4)),
                         f.op('compare.gt', f.load(s, p), f.const(4)))))
    result(f, 'zero', 0); add(f)

    # Every unary local body retains the existing Saved, geometry, incoming
    # census and strictly decreasing parent id predicates. No matmul is
    # accepted as a terminal here, avoiding a recursive admission call graph.
    f = F('chain', args('s', 'node')); s, node = f.start
    local = f.call('ranknf64suffix_local', s, node)
    f.branch(f.op('compare.eq', local, f.const(1)), 'parent', [s, node], 'zero', [])
    s, node = f.block('parent', args('s', 'node'))
    parent = f.load(s, f.call('dptr', s, node), 48)
    f.jump('check', [s, parent])
    s, node = f.block('check', args('s', 'node'))
    leaf = f.own('leaf', s, node)
    f.branch(f.op('compare.eq', leaf, f.const(1)), 'one', [], 'unary', [s, node])
    s, node = f.block('unary', args('s', 'node'))
    local = f.call('ranknf64suffix_local', s, node)
    f.branch(f.op('compare.eq', local, f.const(1)), 'parent', [s, node], 'zero', [])
    result(f, 'one', 1); result(f, 'zero', 0); add(f)

    for name, alternative in (
        ('ranknmmad3128_input', 'chain'),
        ('ranknf64suffix_chain', 'chain'),
        ('ranknf64suffix_graph', 'leaf')):
        f = F('dispatch_' + name, args('s', 'node')); s, node = f.start
        previous = f.own('previous_' + name, s, node)
        f.branch(f.op('compare.eq', previous, f.const(1)), 'one', [], 'prefix', [s, node])
        s, node = f.block('prefix', args('s', 'node')); f.ret(f.own(alternative, s, node))
        result(f, 'one', 1); wrap(name, f)

    # Invoked only for a complete admitted input/graph. Version failures are
    # checked across both input chains before any leaf binding is changed.
    f = F('preflight', args('s', 'node')); s, node = f.start
    f.jump('loop', [s, node])
    s, node = f.block('loop', args('s', 'node')); p = f.call('dptr', s, node)
    f.branch(f.op('compare.eq', f.load(s, p, 40), f.const(0)), 'one', [], 'live', [s, p])
    s, p = f.block('live', args('s', 'p'))
    f.branch(f.op('compare.eq', f.load(s, p, 328), f.const(0)), 'saved', [s, p], 'bad', [s])
    s, p = f.block('saved', args('s', 'p'))
    checked = f.call('graph_saved_check', s, f.load(s, p, 296))
    f.branch(f.op('compare.eq', checked, f.const(1)), 'parent', [s, p], 'zero', [])
    s, p = f.block('parent', args('s', 'p')); f.jump('loop', [s, f.load(s, p, 48)])
    result(f, 'one', 1); result(f, 'zero', 0); error(f, 'bad', 7); add(f)

    f = F('full_preflight', args('s', 'node')); s, node = f.start
    f.jump('loop', [s, node])
    s, node = f.block('loop', args('s', 'node')); p = f.call('dptr', s, node)
    f.branch(f.op('compare.eq', f.load(s, p, 40), f.const(0)), 'one', [], 'live', [s, node, p])
    s, node, p = f.block('live', args('s', 'node', 'p'))
    f.branch(f.op('compare.eq', f.load(s, p, 328), f.const(0)), 'kind', [s, node, p], 'bad', [s])
    s, node, p = f.block('kind', args('s', 'node', 'p'))
    f.branch(f.op('compare.eq', f.load(s, p, 40), f.const(25)), 'matmul', [s, node, p], 'unary', [s, p])
    s, p = f.block('unary', args('s', 'p'))
    checked = f.call('graph_saved_check', s, f.load(s, p, 296))
    f.branch(f.op('compare.eq', checked, f.const(1)), 'parent', [s, p], 'zero', [])
    s, p = f.block('parent', args('s', 'p')); f.jump('loop', [s, f.load(s, p, 48)])
    s, node, p = f.block('matmul', args('s', 'node', 'p'))
    checked = f.own('previous_ranknf64suffix_preflight', s, node)
    f.branch(f.op('compare.eq', checked, f.const(1)), 'left', [s, p], 'zero', [])
    s, p = f.block('left', args('s', 'p'))
    checked = f.own('preflight', s, f.load(s, p, 48))
    f.branch(f.op('compare.eq', checked, f.const(1)), 'right', [s, p], 'zero', [])
    s, p = f.block('right', args('s', 'p')); f.ret(f.own('preflight', s, f.load(s, p, 56)))
    result(f, 'one', 1); result(f, 'zero', 0); error(f, 'bad', 7); wrap('ranknf64suffix_preflight', f)

    # Shared prefix nodes may be encountered through both matmul input chains.
    # Each live Saved set is released once; the second traversal observes the
    # release performed by the first traversal within this same backward.
    f = F('release', args('s', 'node')); s, node = f.start
    f.jump('loop', [s, node])
    s, node = f.block('loop', args('s', 'node')); p = f.call('dptr', s, node)
    f.branch(f.op('compare.eq', f.load(s, p, 40), f.const(0)), 'one', [], 'live', [s, node, p])
    s, node, p = f.block('live', args('s', 'node', 'p')); parent = f.load(s, p, 48)
    f.branch(f.op('compare.eq', f.load(s, p, 328), f.const(0)), 'release', [s, node, parent], 'loop', [s, parent])
    s, node, parent = f.block('release', args('s', 'node', 'parent'))
    released = f.call('release_backward_saved_body', s, node)
    f.branch(f.op('compare.eq', released, f.const(1)), 'loop', [s, parent], 'zero', [])
    result(f, 'one', 1); result(f, 'zero', 0); add(f)

    f = F('release_suffix', args('s', 'node')); s, node = f.start
    f.jump('loop', [s, node])
    s, node = f.block('loop', args('s', 'node')); p = f.call('dptr', s, node)
    kind = f.load(s, p, 40)
    terminal = f.op('bool.or', f.op('compare.eq', kind, f.const(0)), f.op('compare.eq', kind, f.const(25)))
    f.branch(terminal, 'one', [], 'release', [s, node, p])
    s, node, p = f.block('release', args('s', 'node', 'p')); parent = f.load(s, p, 48)
    released = f.call('release_backward_saved_body', s, node)
    f.branch(f.op('compare.eq', released, f.const(1)), 'loop', [s, parent], 'zero', [])
    result(f, 'one', 1); result(f, 'zero', 0); replace_body('ranknf64suffix_release_suffix', f)

    # At most two unary input chains are live. Always advance the larger id,
    # merging equal frontiers before running their VJP or updating a leaf.
    # All gradients here are new private contributions made by this backward.
    f = F('input_backward', args('s', 'left', 'right', 'lg', 'rg'))
    s, left, right, lg, rg = f.start
    left = f.choose(f.op('compare.ne', lg, f.const(0)), left, f.const(0))
    right = f.choose(f.op('compare.ne', rg, f.const(0)), right, f.const(0))
    f.jump('loop', [s, left, right, lg, rg])
    s, left, right, lg, rg = f.block('loop', args('s', 'left', 'right', 'lg', 'rg'))
    done = f.op('compare.eq', f.op('bit.or', left, right), f.const(0))
    f.branch(done, 'one', [], 'same', [s, left, right, lg, rg])
    s, left, right, lg, rg = f.block('same', args('s', 'left', 'right', 'lg', 'rg'))
    f.branch(f.op('compare.eq', left, right), 'merge', [s, left, lg, rg], 'order', [s, left, right, lg, rg])
    s, node, lg, rg = f.block('merge', args('s', 'node', 'lg', 'rg'))
    merged = f.call('ranknmmad3128_accumulate_fill', s, lg, rg, lg, f.const(1))
    f.branch(f.op('compare.eq', merged, f.const(1)), 'merged', [s, node, lg, rg], 'zero', [])
    s, node, lg, rg = f.block('merged', args('s', 'node', 'lg', 'rg'))
    f.put(s, f.call('dptr', s, rg), 200, f.const(0))
    f.jump('loop', [s, node, f.const(0), lg, f.const(0)])
    s, left, right, lg, rg = f.block('order', args('s', 'left', 'right', 'lg', 'rg'))
    choose_left = f.op('compare.gt', left, right)
    node, gradient = f.choose(choose_left, left, right), f.choose(choose_left, lg, rg)
    side = f.choose(choose_left, f.const(0), f.const(1))
    gp = f.call('dptr', s, gradient)
    owned = allof(f, f.op('compare.eq', f.call('ranknmmad3128_gradient', s, gradient, f.const(0)), f.const(1)),
        f.op('compare.eq', f.call('ranknmmad3128_shape_equal', s, node, gradient), f.const(1)),
        f.op('compare.eq', f.load(s, gp, 400), f.const(0)),
        f.op('compare.le', f.load(s, gp, 200), f.const(1)))
    f.branch(owned, 'kind', [s, left, right, lg, rg, node, gradient, side], 'bad', [s])
    s, left, right, lg, rg, node, gradient, side = f.block('kind', args('s', 'left', 'right', 'lg', 'rg', 'node', 'gradient', 'side'))
    p = f.call('dptr', s, node)
    f.branch(f.op('compare.eq', f.load(s, p, 40), f.const(0)), 'leaf',
        [s, left, right, lg, rg, node, gradient, side], 'unary',
        [s, left, right, lg, rg, node, gradient, side, p])
    s, left, right, lg, rg, node, gradient, side = f.block('leaf', args('s', 'left', 'right', 'lg', 'rg', 'node', 'gradient', 'side'))
    f.put(s, f.call('dptr', s, gradient), 200, f.const(1))
    accumulated = f.call('ranknmmad3128_accumulate', s, node, gradient)
    f.branch(f.op('compare.eq', accumulated, f.const(1)), 'next',
        [s, left, right, lg, rg, side, f.const(0), f.const(0)], 'zero', [])
    s, left, right, lg, rg, node, gradient, side, p = f.block('unary', args('s', 'left', 'right', 'lg', 'rg', 'node', 'gradient', 'side', 'p'))
    parent = f.load(s, p, 48)
    next_gradient = f.call('ranknf64suffix_step', s, node, gradient)
    f.branch(f.op('compare.ne', next_gradient, f.const(0)), 'clear',
        [s, left, right, lg, rg, side, parent, next_gradient, gradient], 'zero', [])
    s, left, right, lg, rg, side, parent, next_gradient, gradient = f.block('clear', args('s', 'left', 'right', 'lg', 'rg', 'side', 'parent', 'next_gradient', 'gradient'))
    f.put(s, f.call('dptr', s, gradient), 200, f.const(0))
    f.jump('next', [s, left, right, lg, rg, side, parent, next_gradient])
    s, left, right, lg, rg, side, parent, gradient = f.block('next', args('s', 'left', 'right', 'lg', 'rg', 'side', 'parent', 'gradient'))
    choose_left = f.op('compare.eq', side, f.const(0))
    f.jump('loop', [s, f.choose(choose_left, parent, left), f.choose(choose_left, right, parent),
        f.choose(choose_left, gradient, lg), f.choose(choose_left, rg, gradient)])
    result(f, 'one', 1); result(f, 'zero', 0); error(f, 'bad', 9); add(f)

    clone('ranknmmad3128_backward', 'matmul_backward_body', calls={
        'ranknmmad3128_accumulate_pair': PREFIX + 'input_backward'})

    f = F('matmul_backward', args('s', 'node', 'seed', 'retain')); s, node, seed, retain = f.start
    valid = f.call('ranknmmad3128_node', s, node)
    f.branch(f.op('compare.eq', valid, f.const(1)), 'parents', [s, node, seed, retain], 'previous', [s, node, seed, retain])
    s, node, seed, retain = f.block('parents', args('s', 'node', 'seed', 'retain')); p = f.call('dptr', s, node)
    left, right = f.load(s, p, 48), f.load(s, p, 56)
    prefix = f.op('bool.or',
        f.op('compare.eq', f.own('chain', s, left), f.const(1)),
        f.op('compare.eq', f.own('chain', s, right), f.const(1)))
    f.branch(prefix, 'preflight', [s, node, seed, retain, left, right], 'previous', [s, node, seed, retain])
    s, node, seed, retain, left, right = f.block('preflight', args('s', 'node', 'seed', 'retain', 'left', 'right'))
    checked = f.call('ranknf64suffix_preflight', s, node)
    f.branch(f.op('compare.eq', checked, f.const(1)), 'backward', [s, node, seed, retain, left, right], 'zero', [])
    s, node, seed, retain, left, right = f.block('backward', args('s', 'node', 'seed', 'retain', 'left', 'right'))
    done = f.own('matmul_backward_body', s, node, seed, retain)
    f.branch(f.op('compare.eq', done, f.const(1)), 'policy', [s, retain, left, right], 'zero', [])
    s, retain, left, right = f.block('policy', args('s', 'retain', 'left', 'right'))
    f.branch(f.op('compare.eq', retain, f.const(0)), 'release_left', [s, left, right], 'one', [])
    s, left, right = f.block('release_left', args('s', 'left', 'right'))
    done = f.own('release', s, left)
    f.branch(f.op('compare.eq', done, f.const(1)), 'release_right', [s, right], 'zero', [])
    s, right = f.block('release_right', args('s', 'right')); f.ret(f.own('release', s, right))
    s, node, seed, retain = f.block('previous', args('s', 'node', 'seed', 'retain'))
    f.ret(f.own('previous_ranknmmad3128_backward', s, node, seed, retain))
    result(f, 'one', 1); result(f, 'zero', 0); wrap('ranknmmad3128_backward', f)

    # A public unary prefix can itself be the backward root. Its first step
    # makes a private derivative even for an external or implicit seed.
    f = F('prefix_backward', args('s', 'node', 'seed', 'retain')); s, node, seed, retain = f.start
    selected = f.own('chain', s, node)
    f.branch(f.op('compare.eq', selected, f.const(1)), 'admit', [s, node, seed, retain], 'previous', [s, node, seed, retain])
    s, node, seed, retain = f.block('admit', args('s', 'node', 'seed', 'retain'))
    accepted = allof(f, f.op('compare.le', retain, f.const(1)),
        f.op('compare.eq', f.call('ranknmmad3128_seed', s, node, seed), f.const(1)))
    f.branch(accepted, 'preflight', [s, node, seed, retain], 'zero', [])
    s, node, seed, retain = f.block('preflight', args('s', 'node', 'seed', 'retain'))
    checked = f.own('preflight', s, node)
    f.branch(f.op('compare.eq', checked, f.const(1)), 'begin', [s, node, seed, retain], 'zero', [])
    s, node, seed, retain = f.block('begin', args('s', 'node', 'seed', 'retain'))
    startnode = f.call('getw', s, f.const(8))
    f.jump('loop', [s, node, node, seed, retain, startnode])
    s, root, node, seed, retain, startnode = f.block('loop', args('s', 'root', 'node', 'seed', 'retain', 'startnode'))
    p = f.call('dptr', s, node)
    f.branch(f.op('compare.eq', f.load(s, p, 40), f.const(0)), 'leaf',
        [s, root, node, seed, retain, startnode], 'unary', [s, root, node, seed, retain, startnode, p])
    s, root, node, seed, retain, startnode, p = f.block('unary', args('s', 'root', 'node', 'seed', 'retain', 'startnode', 'p'))
    parent = f.load(s, p, 48); gradient = f.call('ranknf64suffix_step', s, node, seed)
    f.branch(f.op('compare.ne', gradient, f.const(0)), 'loop',
        [s, root, parent, gradient, retain, startnode], 'zero', [])
    s, root, node, seed, retain, startnode = f.block('leaf', args('s', 'root', 'node', 'seed', 'retain', 'startnode'))
    f.put(s, f.call('dptr', s, seed), 200, f.const(1))
    done = f.call('ranknmmad3128_accumulate', s, node, seed)
    f.branch(f.op('compare.eq', done, f.const(1)), 'policy', [s, root, retain, startnode], 'zero', [])
    s, root, retain, startnode = f.block('policy', args('s', 'root', 'retain', 'startnode'))
    f.branch(f.op('compare.eq', retain, f.const(0)), 'release', [s, root, startnode], 'finish', [s, startnode])
    s, root, startnode = f.block('release', args('s', 'root', 'startnode'))
    done = f.own('release', s, root)
    f.branch(f.op('compare.eq', done, f.const(1)), 'finish', [s, startnode], 'zero', [])
    s, startnode = f.block('finish', args('s', 'startnode')); f.ret(f.call('finish_command', s, startnode))
    s, node, seed, retain = f.block('previous', args('s', 'node', 'seed', 'retain'))
    f.ret(f.own('previous_ranknf64suffix_backward', s, node, seed, retain))
    result(f, 'zero', 0); wrap('ranknf64suffix_backward', f)

    # Precisely identify new prefix reachability. Existing leaf-only matmul
    # roots and their old unary suffixes remain in their previous domains.
    f = F('contains', args('s', 'node')); s, node = f.start
    graph = f.call('ranknf64suffix_graph', s, node)
    f.branch(f.op('compare.eq', graph, f.const(1)), 'loop', [s, node, f.const(0)], 'zero', [])
    s, node, seen = f.block('loop', args('s', 'node', 'seen')); p = f.call('dptr', s, node)
    kind = f.load(s, p, 40)
    f.branch(f.op('compare.eq', kind, f.const(25)), 'matmul', [s, p], 'leaf', [s, p, kind, seen])
    s, p, kind, seen = f.block('leaf', args('s', 'p', 'kind', 'seen'))
    f.branch(f.op('compare.eq', kind, f.const(0)), 'terminal', [seen], 'parent', [s, p])
    seen, = f.block('terminal', args('seen')); f.ret(seen)
    s, p = f.block('parent', args('s', 'p')); f.jump('loop', [s, f.load(s, p, 48), f.const(1)])
    s, p = f.block('matmul', args('s', 'p'))
    selected = f.op('bool.or',
        f.op('compare.eq', f.own('chain', s, f.load(s, p, 48)), f.const(1)),
        f.op('compare.eq', f.own('chain', s, f.load(s, p, 56)), f.const(1)))
    f.ret(yes(f, selected)); result(f, 'zero', 0); add(f)

    # The old partial backward body and its protocol counts describe an older
    # graph domain. Preserve its complete fallback, but explicitly refuse the
    # new prefix family before any graph, Saved or gradient mutation.
    f = F('partial_scope', args('s', 'o', 'at', 'handle', 'seed_handle', 'retain'))
    s, o, at, handle, seed_handle, retain = f.start
    size_raw = f.emit('usize', 'buffer.len', o)
    size = f.emit('u64', 'int.cast', size_raw, attrs={'mode':'wrap'})
    room = allof(f, f.op('compare.le', retain, f.const(1)),
        f.op('compare.le', at, size),
        f.op('compare.ge', f.op('int.sub.wrap', size, at), f.const(32)))
    f.branch(room, 'lookup', [s, o, at, handle, seed_handle, retain],
        'previous', [s, o, at, handle, seed_handle, retain])
    s, o, at, handle, seed_handle, retain = f.block('lookup', args('s', 'o', 'at', 'handle', 'seed_handle', 'retain'))
    node = f.call('rankn_previous_public_node', s, handle)
    f.branch(f.op('compare.ne', node, f.const(0)), 'scope',
        [s, o, at, handle, seed_handle, retain, node], 'previous', [s, o, at, handle, seed_handle, retain])
    s, o, at, handle, seed_handle, retain, node = f.block('scope', args('s', 'o', 'at', 'handle', 'seed_handle', 'retain', 'node'))
    selected = f.own('contains', s, node)
    f.branch(f.op('compare.eq', selected, f.const(1)), 'bad', [s],
        'previous', [s, o, at, handle, seed_handle, retain])
    s, o, at, handle, seed_handle, retain = f.block('previous', args('s', 'o', 'at', 'handle', 'seed_handle', 'retain'))
    f.ret(f.own('previous_partial_command', s, o, at, handle, seed_handle, retain))
    error(f, 'bad', 7); wrap('partial_command', f)

    # The same explicit boundary prevents transitive admission through old
    # fill predicates. A later union must retain this guard as its outer scope
    # until the new graph family has its own fill/Saved/Owner qualification.
    f = F('fill_scope', args('s', 'node')); s, node = f.start
    selected = f.own('contains', s, node)
    f.branch(f.op('compare.eq', selected, f.const(1)), 'bad', [s], 'previous', [s, node])
    s, node = f.block('previous', args('s', 'node'))
    f.ret(f.own('previous_u1524_rankn_fill_admit', s, node))
    error(f, 'bad', 7); wrap('u1524_rankn_fill_admit', f)

    # Valid new prefix roots must reach the explicit unsupported-domain result
    # before the older descriptor-only lookup can misclassify them as corrupt.
    # This entry refuses the bounded family; it does not admit new mutators.
    f = F('fill_lookup_scope', args('s', 'handle')); s, handle = f.start
    node = f.call('rankn_previous_public_node', s, handle)
    f.branch(f.op('compare.ne', node, f.const(0)), 'scope', [s, handle, node],
        'previous', [s, handle])
    s, handle, node = f.block('scope', args('s', 'handle', 'node'))
    selected = f.own('contains', s, node)
    f.branch(f.op('compare.eq', selected, f.const(1)), 'bad', [s],
        'previous', [s, handle])
    s, handle = f.block('previous', args('s', 'handle'))
    f.ret(f.own('previous_u1524_rankn_fill_lookup', s, handle))
    error(f, 'bad', 7); wrap('u1524_rankn_fill_lookup', f)
    return new, replaced, inverses
