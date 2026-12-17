#!/usr/bin/env python3
"""Compose native typed clone-to-view traversal from the entire exact2748 parent.

HIA owns validation, allocation, view VJP, retained gradients, leaf accumulation,
and collection. This Python program only emits and checks complete source.
"""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
PREFIX = 'cloneview2748_'
PARENT = dict(bytes=9091888, sha256='012feec6f14295ed7e05c9e41daf28423413f58096433230cb989a16f14d0d27')
DSL = dict(bytes=50301, sha256='22d882f38c00fed7d62746eb9d5c7f59826d900a4ba9f0cd84e7d7998a7c1e77')
CHECKER = dict(bytes=9493, sha256='9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7')
FUNCTION = re.compile(rb'^fn (\w+)\([^\n]*\n.*?^end\n', re.M | re.S)
CALL = re.compile(rb'"function":"(\w+)"')
WRAPPERS = {
    'typedclone2696_child_view_unsupported': 'child_view_admit',
    'typedview2732_view_structure': 'view_structure',
    'typedclone2696_source_valid': 'source_chain',
    'typedview2732_view_valid': 'view_valid',
    'u1542_rankn_adview_base_valid': 'base_dispatch',
    'u1542_rankn_adview_descriptor_valid': 'descriptor_dispatch',
    'u1542_rankn_adview_public_state_valid': 'public_state_dispatch',
    'typedclone2696_backward': 'clone_backward',
    'typed_autograd217_backward': 'view_backward',
    'tensor_row_release': 'row_release',
    'dtype_original_graph_node_release': 'graph_release',
    'tvjp216_admit': 'vjp216_admit',
    'typed_vjp214_admit': 'vjp214_admit',
    'typed_vjp215_admit': 'vjp215_admit',
    'tvjp213_admit': 'vjp213_admit',
    'typed_autograd217_gradient_valid': 'gradient_valid_empty',
    'typedclone2696_retained_fill': 'retained_fill_empty',
    'graph_collect_since': 'gc_collect_ascending',
}


def need(ok, message):
    if not ok:
        raise ValueError(message)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def functions(raw):
    matches = list(FUNCTION.finditer(raw))
    result = {m[1].decode(): m[0] for m in matches}
    need(len(result) == len(matches) == len(re.findall(rb'^fn ', raw, re.M)),
         'all unique complete native functions')
    return result


def module(name, path, expected):
    raw = path.read_bytes()
    need(pin(raw) == expected, 'whole fixed source module ' + str(path))
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    need(path.read_bytes() == raw, 'whole source module unchanged')
    return result


def compose(parent_path):
    parent_raw = parent_path.read_bytes()
    need(pin(parent_raw) == PARENT, 'whole exact2748 parent')
    before = functions(parent_raw)
    need(len(before) == 2748 and PREFIX.encode() not in parent_raw,
         'fresh complete parent function population')
    dsl = module('clone_view2748_dsl', HERE / 'basis-hia-dsl.py', DSL)
    dsl.PREFIX = PREFIX
    checker_path = HERE / 'tools/current_runtime/typed_view_retained2743_v2/basis-source-checker.py'
    checker = module('clone_view2748_checker', checker_path, CHECKER)
    emitted, derivations = {}, []

    def add(function):
        raw = function.done().encode()
        need(function.name not in emitted and function.name not in before, 'fresh native helper')
        emitted[function.name] = raw

    def alias(name):
        return PREFIX + 'previous_' + name

    def derive(name, suffix, edits):
        old = before[name]
        new = old
        counted = []
        for a, b in [(('fn ' + name + '(').encode(), ('fn ' + PREFIX + suffix + '(').encode()), *edits]:
            need(a and b and a != b and a in new and b not in new, ('unambiguous source edit', name, a))
            count = new.count(a)
            new = new.replace(a, b)
            counted.append(dict(before=a.decode(), after=b.decode(), count=count))
        recovered = new
        for edit in reversed(counted):
            a, b = edit['before'].encode(), edit['after'].encode()
            need(recovered.count(b) == edit['count'], 'whole counted source inverse')
            recovered = recovered.replace(b, a)
        need(recovered == old, 'whole original helper recovered')
        emitted[PREFIX + suffix] = new
        derivations.append(dict(original=name, successor=PREFIX + suffix, before=pin(old),
                                after=pin(new), edits=counted, complete_original_inverse=True))

    # The old VJP admission equated the base opcode to zero. A clone is a
    # legal base only after the whole typed leaf/clone ownership and geometry
    # validator accepts it. Every other VJP bound/shape/alias predicate stays.
    for old_admit, new_admit in (('tvjp216_admit','vjp216_admit'),
                                ('typed_vjp214_admit','vjp214_admit'),
                                ('typed_vjp215_admit','vjp215_admit'),
                                ('tvjp213_admit','vjp213_admit')):
        derive(old_admit, new_admit, [(
            b'  av46:bool = compare.eq(av44,av45)\n',
            b'  cloneview_base_valid:u64 = call(av19,av21) {"function":"u1542_rankn_adview_base_valid"}\n'
            b'  cloneview_positive:u64 = const() {"value":1}\n'
            b'  av46:bool = compare.eq(cloneview_base_valid,cloneview_positive)\n',
        )])

    # The full gradient descriptor/ownership validator remains; its final
    # layout check uses the existing identical nonempty check plus empty layout.
    derive('typed_autograd217_gradient_valid', 'gradient_valid_empty', [(
        b'{"function":"u1555_rankn_typed_view_vjp_base_contiguous"}',
        b'{"function":"strided60015_contiguous"}',
    )])

    # The local child check intentionally contains no ancestor or owner census.
    # Its parent header, complete view geometry, Storage, Version, incarnation,
    # saved-version, retained-binding and row checks remain. A separate exact
    # clone owner census counts this child. The complete source walk then checks
    # every ancestor with full ownership. This breaks validator call recursion.
    derive('typedview2732_view_structure', 'child_local_structure', [
        (b'{"function":"typedclone2696_leaf_valid"}', b'{"function":"typedclone2696_header"}'),
    ])
    f = dsl.Function('child_view_admit', dsl.args('s', 'node'))
    s, node = f.start
    chosen = f.call('typedview2732_view_selected', s, node)
    f.branch(f.op('compare.eq', chosen, f.const(1)), 'local', [s, node], 'previous', [s, node])
    s, node = f.block('local', dsl.args('s', 'node'))
    valid = f.own('child_local_structure', s, node)
    f.branch(f.op('compare.eq', valid, f.const(1)), 'bounds', [s, node], 'zero', [])
    s, node = f.block('bounds', dsl.args('s', 'node'))
    p = f.call('dptr', s, node)
    count, parent = f.load(s, p, 8), f.load(s, p, 48)
    bounded = f.op('compare.le', count, f.const(4096))
    older = f.op('bool.and', f.op('compare.gt', parent, f.const(0)), f.op('compare.lt', parent, node))
    f.ret(f.choose(f.op('bool.and', bounded, older), f.const(1), f.const(0)))
    s, node = f.block('previous', dsl.args('s', 'node'))
    f.ret(f.call(alias('typedclone2696_child_view_unsupported'), s, node))
    dsl.result(f, 'zero', 0)
    add(f)

    # Dense nonoverlapping clone bases retain the exact same-shape clone object,
    # gradient binding, Storage/Version and all incoming-owner census checks.
    f = dsl.Function('base_structure', dsl.args('s', 'node'))
    s, node = f.start
    leaf = f.call('typedclone2696_leaf_valid', s, node)
    f.branch(f.op('compare.eq', leaf, f.const(1)), 'one', [], 'copy', [s, node])
    s, node = f.block('copy', dsl.args('s', 'node'))
    valid = f.call('typedclone2696_copy_structure', s, node)
    f.branch(f.op('compare.eq', valid, f.const(1)), 'layout', [s, node], 'zero', [])
    s, node = f.block('layout', dsl.args('s', 'node'))
    p = f.call('dptr', s, node)
    count = f.load(s, p, 8)
    dense = f.call('rankn_i64_default_dense', s, node)
    unique = f.call('rankn_as_strided_vjp_nonoverlap', s, node)
    layout_ok = f.op('bool.and', f.op('compare.eq', dense, f.const(1)),
                     f.op('compare.eq', unique, f.const(1)))
    ok = f.op('bool.and', f.op('compare.le', count, f.const(256)), layout_ok)
    f.ret(f.choose(ok, f.const(1), f.const(0)))
    dsl.result(f, 'one', 1)
    dsl.result(f, 'zero', 0)
    add(f)

    derive('typedview2732_view_structure', 'view_structure', [
        (b'{"function":"typedclone2696_leaf_valid"}',
         ('{"function":"' + PREFIX + 'base_structure"}').encode()),
    ])
    derive('typedview2732_view_valid', 'view_step', [
        (b'{"function":"typedclone2696_leaf_valid"}',
         ('{"function":"' + PREFIX + 'base_structure"}').encode()),
    ])

    # One decreasing-node loop validates every copy and view in the complete
    # chain. No recursive HIA call is needed. Each view keeps its original exact
    # root==immediate-parent requirement and its full incoming-edge census.
    f = dsl.Function('source_chain', dsl.args('s', 'node'))
    s, node = f.start
    f.jump('walk', [s, node])
    s, node = f.block('walk', dsl.args('s', 'node'))
    leaf = f.call('typedclone2696_leaf_valid', s, node)
    f.branch(f.op('compare.eq', leaf, f.const(1)), 'one', [], 'copy', [s, node])
    s, node = f.block('copy', dsl.args('s', 'node'))
    copied = f.call('typedclone2696_copy_structure', s, node)
    f.branch(f.op('compare.eq', copied, f.const(1)), 'parent', [s, node], 'view', [s, node])
    s, node = f.block('view', dsl.args('s', 'node'))
    viewed = f.own('view_step', s, node)
    f.branch(f.op('compare.eq', viewed, f.const(1)), 'parent', [s, node], 'zero', [])
    s, node = f.block('parent', dsl.args('s', 'node'))
    p = f.call('dptr', s, node)
    parent = f.load(s, p, 48)
    progress = f.op('bool.and', f.op('compare.gt', parent, f.const(0)), f.op('compare.lt', parent, node))
    f.branch(progress, 'walk', [s, parent], 'zero', [])
    dsl.result(f, 'one', 1)
    dsl.result(f, 'zero', 0)
    add(f)

    f = dsl.Function('view_valid', dsl.args('s', 'node'))
    s, node = f.start
    selected = f.call('typedview2732_view_selected', s, node)
    f.branch(f.op('compare.eq', selected, f.const(1)), 'chain', [s, node], 'zero', [])
    s, node = f.block('chain', dsl.args('s', 'node'))
    f.ret(f.call('typedclone2696_source_valid', s, node))
    dsl.result(f, 'zero', 0)
    add(f)

    f = dsl.Function('base_dispatch', dsl.args('s', 'node'))
    s, node = f.start
    selected = f.call('typedclone2696_clone_selected', s, node)
    f.branch(f.op('compare.eq', selected, f.const(1)), 'structure', [s, node], 'previous', [s, node])
    s, node = f.block('structure', dsl.args('s', 'node'))
    valid = f.own('base_structure', s, node)
    f.branch(f.op('compare.eq', valid, f.const(1)), 'chain', [s, node], 'zero', [])
    s, node = f.block('chain', dsl.args('s', 'node'))
    f.ret(f.call('typedclone2696_source_valid', s, node))
    s, node = f.block('previous', dsl.args('s', 'node'))
    f.ret(f.call(alias('u1542_rankn_adview_base_valid'), s, node))
    dsl.result(f, 'zero', 0)
    add(f)


    # Public view lookup previously classified every non-leaf opcode as a view.
    # A typed clone is opcode17. It must pass its complete copy/ancestor census
    # before alias construction, and view/public state must use the complete
    # mixed chain instead of direct-leaf edge-count assumptions.
    f = dsl.Function('descriptor_dispatch', dsl.args('s', 'node'))
    s, node = f.start
    copied = f.call('typedclone2696_clone_selected', s, node)
    f.branch(f.op('compare.eq', copied, f.const(1)), 'chain', [s, node], 'previous', [s, node])
    s, node = f.block('chain', dsl.args('s', 'node'))
    f.ret(f.call('typedclone2696_copy_valid', s, node))
    s, node = f.block('previous', dsl.args('s', 'node'))
    f.ret(f.call(alias('u1542_rankn_adview_descriptor_valid'), s, node))
    add(f)

    f = dsl.Function('public_state_dispatch', dsl.args('s', 'node'))
    s, node = f.start
    copied = f.call('typedclone2696_clone_selected', s, node)
    viewed = f.call('typedview2732_view_selected', s, node)
    selected = f.op('bool.or', f.op('compare.eq', copied, f.const(1)),
                    f.op('compare.eq', viewed, f.const(1)))
    f.branch(selected, 'chain', [s, node], 'leaf', [s, node])
    s, node = f.block('chain', dsl.args('s', 'node'))
    f.ret(f.call('typedclone2696_source_valid', s, node))
    s, node = f.block('leaf', dsl.args('s', 'node'))
    leaf = f.call('typedclone2696_leaf_valid', s, node)
    f.branch(f.op('compare.eq', leaf, f.const(1)), 'one', [], 'previous', [s, node])
    s, node = f.block('previous', dsl.args('s', 'node'))
    f.ret(f.call(alias('u1542_rankn_adview_public_state_valid'), s, node))
    dsl.result(f, 'one', 1)
    add(f)

    # Derive an intermediate contribution from the whole original direct-view
    # backward. Native VJP arithmetic and Version bump remain. A noncontiguous
    # dense base keeps the contiguous logical output produced by tvjp213; only
    # an actually contiguous base has its original strides copied to the result.
    original_vjp = 'typedretain2743_previous_typed_autograd217_backward'
    body = before[original_vjp]
    begin = body.index(b'block accumulate(s_ok3:mutbuf,')
    end = body.index(b'block bad(s_bad:mutbuf)', begin)
    old_tail = body[begin:end]
    new_tail = (b'block accumulate(s_ok3:mutbuf,root_ok3:u64,seed_ok3:u64,base_ok3:u64,'
                b'floor_ok3:u64,contribution_ok3:u64)\n  ret(contribution_ok3)\n')
    derive(original_vjp, 'view_contribution', [
        (old_tail, new_tail),
        (b'{"function":"u1555_rankn_typed_view_vjp_base_contiguous"}',
         b'{"function":"rankn_i64_default_dense"}'),
        (b'{"function":"tvjp216_tensor"}',
         b'{"function":"cloneview2748_special_view_vjp"}'),
        (b'  branch nonempty_root relayout(s_inspect,root_inspect,seed_inspect,base_inspect,floor_inspect,contribution_inspect) versioned(s_inspect,root_inspect,seed_inspect,base_inspect,floor_inspect,contribution_inspect)\n',
         b'  branch nonempty_root inspect_base_layout(s_inspect,root_inspect,seed_inspect,base_inspect,floor_inspect,contribution_inspect) versioned(s_inspect,root_inspect,seed_inspect,base_inspect,floor_inspect,contribution_inspect)\nblock inspect_base_layout(canonical_s:mutbuf,canonical_root:u64,canonical_seed:u64,canonical_base:u64,canonical_floor:u64,canonical_contribution:u64)\n  original_canonical:u64 = call(canonical_s,canonical_base) {"function":"u1555_rankn_typed_view_vjp_base_contiguous"}\n  canonical_one:u64 = const() {"value":1}\n  original_layout_contiguous:bool = compare.eq(original_canonical,canonical_one)\n  branch original_layout_contiguous relayout(canonical_s,canonical_root,canonical_seed,canonical_base,canonical_floor,canonical_contribution) versioned(canonical_s,canonical_root,canonical_seed,canonical_base,canonical_floor,canonical_contribution)\n'),
    ])

    # Only an intermediate allocated within this exact command may lose its
    # temporary public reference. The caller has already copied all its values;
    # external seeds and bound retained gradients are never consumed.
    # Two varying extent-two zero-stride axes are reduced in reverse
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
        f.call('rankn_i64_default_dense', s, base),
        f.call('rankn_as_strided_vjp_nonoverlap', s, base),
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
    # The result is a fresh contiguous logical gradient. The base may be a
    # preserved transposed clone, so its selected physical address must first
    # be inverted through the complete validated, bounded NOD layout.
    f.branch(f.op('bool.and', fits, aligned), 'map',
             [s, base, seed, result, view_data, base_count, f.const(0)], 'bad', [s])
    s, base, seed, result, target, count, index = f.block('map',
        dsl.args('s', 'base', 'seed', 'result', 'target', 'count', 'index'))
    f.branch(f.op('compare.lt', index, count), 'address',
             [s, base, seed, result, target, count, index], 'bad', [s])
    s, base, seed, result, target, count, index = f.block('address',
        dsl.args('s', 'base', 'seed', 'result', 'target', 'count', 'index'))
    address = f.call('u1524_rankn_fill_address', s, base, index)
    error = f.call('getw', s, f.const(0))
    f.branch(f.op('compare.eq', error, f.const(0)), 'match',
             [s, base, seed, result, target, count, index, address], 'zero', [])
    s, base, seed, result, target, count, index, address = f.block('match',
        dsl.args('s', 'base', 'seed', 'result', 'target', 'count', 'index', 'address'))
    f.branch(f.op('compare.eq', address, target), 'sum',
             [s, seed, result, f.op('int.mul.wrap', index, f.const(2))], 'map',
             [s, base, seed, result, target, count, f.op('int.add.wrap', index, f.const(1))])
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

    # A validated empty gradient has no values to copy/add. The old generic
    # copy routine rejects zero available storage before its empty loop.
    # Preserve that routine for every nonempty input and validate all empty
    # input/output/previous descriptors, dtypes and shapes before this no-op.
    f = dsl.Function('retained_fill_empty', dsl.args('s', 'incoming', 'previous', 'output'))
    s, incoming, previous, output = f.start
    p = f.call('dptr', s, incoming)
    count = f.load(s, p, 8)
    f.branch(f.op('compare.eq', count, f.const(0)), 'validate', [s, incoming, previous, output],
             'old', [s, incoming, previous, output])
    s, incoming, previous, output = f.block('old', dsl.args('s', 'incoming', 'previous', 'output'))
    f.ret(f.call(alias('typedclone2696_retained_fill'), s, incoming, previous, output))
    s, incoming, previous, output = f.block('validate', dsl.args('s', 'incoming', 'previous', 'output'))
    inputs = f.call('typed_autograd217_gradient_valid', s, incoming, f.const(0))
    outputs = f.call('typed_autograd217_gradient_valid', s, output, f.const(0))
    shape = f.call('typed_autograd217_shape_equal', s, incoming, output)
    ok = f.op('bool.and', f.op('compare.eq', inputs, f.const(1)),
              f.op('bool.and', f.op('compare.eq', outputs, f.const(1)), f.op('compare.eq', shape, f.const(1))))
    f.branch(ok, 'previous', [s, incoming, previous], 'bad', [s])
    s, incoming, previous = f.block('previous', dsl.args('s', 'incoming', 'previous'))
    f.branch(f.op('compare.eq', previous, f.const(0)), 'one', [], 'previous_valid', [s, incoming, previous])
    s, incoming, previous = f.block('previous_valid', dsl.args('s', 'incoming', 'previous'))
    valid = f.call('typed_autograd217_gradient_valid', s, previous, f.const(0))
    shape = f.call('typed_autograd217_shape_equal', s, incoming, previous)
    ok = f.op('bool.and', f.op('compare.eq', valid, f.const(1)), f.op('compare.eq', shape, f.const(1)))
    f.branch(ok, 'one', [], 'bad', [s])
    dsl.result(f, 'one', 1)
    dsl.error(f, 'bad', 9)
    add(f)

    f = dsl.Function('consume_seed', dsl.args('s', 'seed', 'floor'))
    s, seed, floor = f.start
    f.branch(f.op('compare.lt', seed, floor), 'one', [], 'owned', [s, seed, floor])
    s, seed, floor = f.block('owned', dsl.args('s', 'seed', 'floor'))
    valid = f.call('typed_autograd217_gradient_valid', s, seed, f.const(0))
    f.branch(f.op('compare.eq', valid, f.const(1)), 'unbound', [s, seed], 'corrupt', [s])
    s, seed = f.block('unbound', dsl.args('s', 'seed'))
    p = f.call('dptr', s, seed)
    public, saved, held = f.load(s, p, 200), f.load(s, p, 400), f.load(s, p, 208)
    ok = f.op('bool.and', f.op('compare.eq', public, f.const(1)),
              f.op('bool.and', f.op('compare.eq', saved, f.const(0)),
                   f.op('compare.eq', held, f.const(0))))
    f.branch(ok, 'release', [s, p], 'corrupt', [s])
    s, p = f.block('release', dsl.args('s', 'p'))
    f.put(s, p, 200, f.const(0))
    f.ret(f.const(1))
    dsl.result(f, 'one', 1)
    dsl.error(f, 'corrupt', 9)
    add(f)

    f = dsl.Function('chain_backward', dsl.args('s', 'node', 'seed'))
    s, node, seed = f.start
    valid = f.call('typedclone2696_source_valid', s, node)
    f.branch(f.op('compare.eq', valid, f.const(1)), 'seed', [s, node, seed], 'unsupported', [s])
    s, node, seed = f.block('seed', dsl.args('s', 'node', 'seed'))
    seed_ok = f.call('typed_autograd217_gradient_valid', s, seed, f.const(0))
    shape_ok = f.call('typed_autograd217_shape_equal', s, node, seed)
    ok = f.op('bool.and', f.op('compare.eq', seed_ok, f.const(1)),
              f.op('compare.eq', shape_ok, f.const(1)))
    f.branch(ok, 'metadata', [s, node, seed], 'shape_error', [s])
    s, node, seed = f.block('metadata', dsl.args('s', 'node', 'seed'))
    seed_pointer = f.call('dptr', s, seed)
    seed_saved = f.load(s, seed_pointer, 400)
    floor = f.call('getw', s, f.const(8))
    f.branch(f.op('compare.eq', seed_saved, f.const(0)), 'walk', [s, node, seed, floor], 'unsupported', [s])
    s, node, seed, floor = f.block('walk', dsl.args('s', 'node', 'seed', 'floor'))
    leaf = f.call('typedclone2696_leaf_valid', s, node)
    f.branch(f.op('compare.eq', leaf, f.const(1)), 'leaf', [s, node, seed, floor],
             'copy', [s, node, seed, floor])
    s, node, seed, floor = f.block('copy', dsl.args('s', 'node', 'seed', 'floor'))
    copied = f.call('typedclone2696_copy_structure', s, node)
    f.branch(f.op('compare.eq', copied, f.const(1)), 'capture_copy', [s, node, seed, floor],
             'view', [s, node, seed, floor])
    s, node, seed, floor = f.block('capture_copy', dsl.args('s', 'node', 'seed', 'floor'))
    captured = f.call('typedclone2696_retained_capture', s, node, seed)
    f.branch(f.op('compare.eq', captured, f.const(1)), 'parent', [s, node, seed, floor], 'zero', [])
    s, node, seed, floor = f.block('view', dsl.args('s', 'node', 'seed', 'floor'))
    viewed = f.own('view_step', s, node)
    f.branch(f.op('compare.eq', viewed, f.const(1)), 'capture_view', [s, node, seed, floor], 'corrupt', [s])
    s, node, seed, floor = f.block('capture_view', dsl.args('s', 'node', 'seed', 'floor'))
    captured = f.call('typedretain2743_view_capture', s, node, seed)
    f.branch(f.op('compare.eq', captured, f.const(1)), 'view_vjp', [s, node, seed, floor], 'zero', [])
    s, node, seed, floor = f.block('view_vjp', dsl.args('s', 'node', 'seed', 'floor'))
    contribution = f.own('view_contribution', s, node, seed)
    f.branch(f.op('compare.ne', contribution, f.const(0)), 'consume_view_seed',
             [s, node, seed, contribution, floor], 'zero', [])
    s, node, seed, contribution, floor = f.block('consume_view_seed', dsl.args('s', 'node', 'seed', 'contribution', 'floor'))
    consumed = f.own('consume_seed', s, seed, floor)
    f.branch(f.op('compare.eq', consumed, f.const(1)), 'parent', [s, node, contribution, floor], 'zero', [])
    s, node, seed, floor = f.block('parent', dsl.args('s', 'node', 'seed', 'floor'))
    p = f.call('dptr', s, node)
    parent = f.load(s, p, 48)
    progress = f.op('bool.and', f.op('compare.gt', parent, f.const(0)), f.op('compare.lt', parent, node))
    f.branch(progress, 'walk', [s, parent, seed, floor], 'corrupt', [s])
    s, node, seed, floor = f.block('leaf', dsl.args('s', 'node', 'seed', 'floor'))
    contribution = f.call('typedclone2696_identity_gradient', s, node, seed)
    f.branch(f.op('compare.ne', contribution, f.const(0)), 'consume_leaf_seed',
             [s, node, seed, contribution, floor], 'zero', [])
    s, node, seed, contribution, floor = f.block('consume_leaf_seed', dsl.args('s', 'node', 'seed', 'contribution', 'floor'))
    consumed = f.own('consume_seed', s, seed, floor)
    f.branch(f.op('compare.eq', consumed, f.const(1)), 'accumulate', [s, node, contribution, floor], 'zero', [])
    s, node, gradient, floor = f.block('accumulate', dsl.args('s', 'node', 'gradient', 'floor'))
    accumulated = f.call('typed_autograd217_accumulate', s, node, gradient)
    f.branch(f.op('compare.eq', accumulated, f.const(1)), 'finish', [s, floor], 'zero', [])
    s, floor = f.block('finish', dsl.args('s', 'floor'))
    f.ret(f.call('finish_command', s, floor))
    dsl.result(f, 'zero', 0)
    dsl.error(f, 'unsupported', 7)
    dsl.error(f, 'shape_error', 2)
    dsl.error(f, 'corrupt', 9)
    add(f)

    f = dsl.Function('clone_backward', dsl.args('s', 'node', 'seed', 'retain'))
    s, node, seed, retain = f.start
    valid = f.call('typedclone2696_copy_valid', s, node)
    ok = f.op('bool.and', f.op('compare.eq', valid, f.const(1)), f.op('compare.le', retain, f.const(1)))
    f.branch(ok, 'backward', [s, node, seed], 'unsupported', [s])
    s, node, seed = f.block('backward', dsl.args('s', 'node', 'seed'))
    f.ret(f.own('chain_backward', s, node, seed))
    dsl.error(f, 'unsupported', 7)
    add(f)

    f = dsl.Function('view_backward', dsl.args('s', 'root', 'seed'))
    s, root, seed = f.start
    selected = f.call('typedview2732_view_selected', s, root)
    f.branch(f.op('compare.eq', selected, f.const(1)), 'backward', [s, root, seed], 'previous', [s, root, seed])
    s, root, seed = f.block('backward', dsl.args('s', 'root', 'seed'))
    f.ret(f.own('chain_backward', s, root, seed))
    s, root, seed = f.block('previous', dsl.args('s', 'root', 'seed'))
    f.ret(f.call(alias('typed_autograd217_backward'), s, root, seed))
    add(f)


    # A released view of a typed leaf or clone validates the complete pair before
    # removing its row. Reuse the original Storage/Version row destructor and
    # existing prevalidated base-hold release in that order, so the parent is
    # not incorrectly revalidated during the intentional transient refcount.
    f = dsl.Function('row_release', dsl.args('s', 'node'))
    s, node = f.start
    selected = f.call('typedview2732_view_selected', s, node)
    f.branch(f.op('compare.eq', selected, f.const(1)), 'base', [s, node], 'previous', [s, node])
    s, node = f.block('base', dsl.args('s', 'node'))
    p = f.call('dptr', s, node)
    root = f.load(s, p, 640)
    copied = f.call('u1542_rankn_adview_base_valid', s, root)
    f.branch(f.op('compare.eq', copied, f.const(1)), 'dead', [s, node, p], 'previous', [s, node])
    s, node, p = f.block('dead', dsl.args('s', 'node', 'p'))
    public, held = f.load(s, p, 200), f.load(s, p, 208)
    dead = f.op('bool.and', f.op('compare.eq', public, f.const(0)),
                f.op('compare.eq', held, f.const(0)))
    f.branch(dead, 'validate', [s, node], 'previous', [s, node])
    s, node = f.block('validate', dsl.args('s', 'node'))
    valid = f.call('typedview2732_view_valid', s, node)
    f.branch(f.op('compare.eq', valid, f.const(1)), 'row', [s, node], 'corrupt', [s])
    s, node = f.block('row', dsl.args('s', 'node'))
    released = f.call('retained_row_release_original', s, node)
    error = f.call('getw', s, f.const(0))
    okay = f.op('bool.and', f.op('compare.eq', released, f.const(1)),
                f.op('compare.eq', error, f.const(0)))
    f.branch(okay, 'hold', [s, node], 'zero', [])
    s, node = f.block('hold', dsl.args('s', 'node'))
    f.ret(f.call('clonemix2670_base_release_prevalidated', s, node))
    s, node = f.block('previous', dsl.args('s', 'node'))
    f.ret(f.call(alias('tensor_row_release'), s, node))
    dsl.result(f, 'zero', 0)
    dsl.error(f, 'corrupt', 9)
    add(f)


    # Keep all parent edges live until the typed view's row and base hold have
    # been released. The existing ordered collector is reused byte-for-byte.
    f = dsl.Function('graph_release', dsl.args('s', 'node'))
    s, node = f.start
    viewed = f.call('typedview2732_view_selected', s, node)
    f.branch(f.op('compare.eq', viewed, f.const(1)), 'base', [s, node], 'previous', [s, node])
    s, node = f.block('base', dsl.args('s', 'node'))
    p = f.call('dptr', s, node)
    base = f.load(s, p, 640)
    copied = f.call('u1542_rankn_adview_base_valid', s, base)
    f.branch(f.op('compare.eq', copied, f.const(1)), 'dead', [s, node, p], 'previous', [s, node])
    s, node, p = f.block('dead', dsl.args('s', 'node', 'p'))
    public, held = f.load(s, p, 200), f.load(s, p, 208)
    dead = f.op('bool.and', f.op('compare.eq', public, f.const(0)),
                f.op('compare.eq', held, f.const(0)))
    f.branch(dead, 'validate', [s, node], 'previous', [s, node])
    s, node = f.block('validate', dsl.args('s', 'node'))
    valid = f.call('typedview2732_view_valid', s, node)
    f.branch(f.op('compare.eq', valid, f.const(1)), 'ordered', [s, node], 'corrupt', [s])
    s, node = f.block('ordered', dsl.args('s', 'node'))
    f.ret(f.call('tb221_graph_node_release_ordered', s, node))
    s, node = f.block('previous', dsl.args('s', 'node'))
    f.ret(f.call(alias('dtype_original_graph_node_release'), s, node))
    dsl.error(f, 'corrupt', 9)
    add(f)

    # Visit older ancestors before newly queued descendants in the initial
    # scan. The complete queue drain and every ownership validator remain.
    derive('graph_collect_since', 'gc_collect_ascending', [
        (b'  v5:u64 = int.sub.wrap(v3,v4)\n  jump b1(v0,v1,v5)\n',
         b'  gc_start_above_one:bool = compare.gt(v1,v4)\n'
         b'  v5:u64 = select(gc_start_above_one,v1,v4)\n'
         b'  jump b1(v0,v3,v5)\n'),
        (b'  v9:bool = compare.ge(v8,v7)\n', b'  v9:bool = compare.lt(v8,v7)\n'),
        (b'  v119:u64 = int.sub.wrap(v116,v118)\n', b'  v119:u64 = int.add.wrap(v116,v118)\n'),
    ])
    drain_start = b'block b19(v121:mutbuf,v124:u64)\n'
    need(before['graph_collect_since'].split(drain_start, 1)[1] ==
         emitted[PREFIX + 'gc_collect_ascending'].split(drain_start, 1)[1],
         'entire original collector queue drain unchanged')

    replacements, aliases = {}, {}
    for old_name, suffix in WRAPPERS.items():
        fresh = PREFIX + suffix
        replacements[old_name] = emitted[fresh].replace(('fn ' + fresh + '(').encode(),
                                                       ('fn ' + old_name + '(').encode(), 1)
        aliases[alias(old_name)] = before[old_name].replace(('fn ' + old_name + '(').encode(),
                                                           ('fn ' + alias(old_name) + '(').encode(), 1)
    helpers = {n:b for n,b in emitted.items() if n not in {PREFIX + s for s in WRAPPERS.values()}}
    need(len(replacements) == len(aliases) == 18 and len(helpers) == 8, 'exact eighteen replacements and eight helpers')
    changed = parent_raw
    for name, replacement in replacements.items():
        need(changed.count(before[name]) == 1, 'unique whole function replacement')
        changed = changed.replace(before[name], replacement, 1)
    appended = b''.join(helpers.values()) + b''.join(aliases.values())
    source = changed + appended
    after = functions(source)
    need(len(after) == 2774 and set(after) == set(before) | set(helpers) | set(aliases), 'exact entire successor population')
    need(sum(before[n] == after[n] for n in before) == 2730, 'all2730 untouched whole parent functions identical')
    recovered = source[:-len(appended)]
    for name, replacement in reversed(list(replacements.items())):
        need(recovered.count(replacement) == 1, 'unique inverse replacement')
        recovered = recovered.replace(replacement, before[name], 1)
    need(recovered == parent_raw, 'entire9091888-byte original parent inverse')
    need(checker.external(after) == checker.external(before), 'no new external function dependency')
    checked = dict(replacements, **helpers, **aliases)
    for name, body in checked.items():
        checker.check_function(name, body)
        labels, edges, current = {}, {}, None
        for line in body.decode().splitlines():
            if line.startswith('block '):
                current = line.split('(', 1)[0][6:]
                labels[current] = True
                edges[current] = []
            elif line.startswith(('  branch ', '  jump ')):
                edges[current].extend(re.findall(r'(\w+)\(', line))
        entry = re.search(rb' entry\((\w+)\)', body)[1].decode()
        seen, todo = set(), [entry]
        while todo:
            node = todo.pop()
            need(node in labels, 'every native branch target exists')
            if node not in seen:
                seen.add(node)
                todo.extend(edges[node])
        need(seen == set(labels), ('every new/aliased native block reachable', name, set(labels) - seen))
    graph = {n:{x.decode() for x in CALL.findall(b) if x.decode() in after} for n,b in after.items()}
    active, visited, trail = set(), set(), []
    def visit(name):
        need(name not in active, ('native call cycle', trail + [name]))
        if name in visited:
            return
        active.add(name);trail.append(name)
        for target in sorted(graph[name]):
            visit(target)
        trail.pop();active.remove(name);visited.add(name)
    for name in graph:
        visit(name)
    signatures = {n:len(re.match(rb'fn \w+\(([^\n]*)\) -> ', b)[1].split(b','))
                  if re.match(rb'fn \w+\(([^\n]*)\) -> ', b)[1] else 0 for n,b in after.items()}
    for name, body in checked.items():
        for line in body.splitlines():
            if b' = call(' not in line:
                continue
            m = re.search(rb' = call\(([^()]*)\) \{"function":"(\w+)"\}$', line)
            need(m is not None, 'whole native call syntax')
            target, arity = m[2].decode(), len(m[1].split(b',')) if m[1] else 0
            need(target in signatures and signatures[target] == arity, ('whole call arity', name, target))
    roots = [PREFIX + 'child_local_structure', PREFIX + 'base_structure', PREFIX + 'view_step',
             'typedclone2696_source_valid', 'typedview2732_view_valid']
    readonly, todo = set(), list(roots)
    forbidden = {'putw','so_uput','terror','alloc','malloc','bump_version','free_node','tensor_row_release'}
    while todo:
        name = todo.pop()
        if name in readonly:
            continue
        need(name not in forbidden, ('selected admission mutates state', name))
        readonly.add(name);todo.extend(graph[name])
        need(not re.search(rb' = (?:buffer\.(?:store|fill|copy)|owner\.(?:alloc|drop))', after[name]),
             ('selected admission has mutation intrinsic', name))
    unchanged_math = ['tvjp216_tensor','typed_autograd217_accumulate','typedclone2696_identity_gradient',
                      'typedclone2696_retained_capture','typedretain2743_view_capture',
                      'rankn_clone_common_fill','rankn_clone_common_store','gradient_unbind',
                      'retained_row_release_original','clonemix2670_base_release_prevalidated',
                      'graph_node_release','tb221_graph_node_release_ordered','finish_command']
    for name in unchanged_math:
        need(after[name] == before[name], 'whole arithmetic/ownership helper unchanged: ' + name)
    need(parent_path.read_bytes() == parent_raw, 'whole parent unchanged after emission')
    report = dict(schema='heptatorch.typed-clone-view2774.source.v12',status='PASS_COMPLETE_SOURCE_INVERSE',
                  parent=PARENT,source=pin(source),source_sha256=pin(source)['sha256'],source_bytes=len(source),
                  parent_functions=2748,functions=2774,changed_parent_functions=list(replacements),
                  unchanged_parent_functions=2730,complete_parent_inverse=True,
                  whole_original_inverse_bytes=len(recovered),helpers=list(helpers),aliases=list(aliases),
                  complete_original_function_derivations=derivations,all_new_blocks_reachable=True,
                  whole_native_callgraph_acyclic=True,all_new_direct_call_arities_verified=True,
                  readonly_roots=roots,readonly_closure=sorted(readonly),
                  unchanged_mathematical_and_lifetime_functions=unchanged_math,
                  direct_clone_to_view=True,alternating_clone_and_direct_view_chain=True,
                  dense_nonoverlapping_view_base_limit=256,initial_gc_scan_ascending=True,
                  original_queue_drain_unchanged=True,typed_leaf_view_ordered_release=True,special_vjp_dense_base_logical_index=True,view_element_limit=4096,dtype_ids=[5,6],rank_min=5,rank_max=64,
                  graph_retain_false_semantics_extended=False,higher_order_AD=False,
                  new_descriptor_fields=False,new_opcodes=False,new_external_dependencies=False,
                  native_executed=False,runtime_qualified=False,numerical_qualifications_transferred=False,
                  full_pytorch_rewrite_complete=False)
    return source, b''.join(emitted.values()), report


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'actual isolated Python with assertions')
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--parent', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    source, kernels, report = compose(args.parent)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output/'aggregate.hepta').write_bytes(source)
    (args.output/'kernels.hepta').write_bytes(kernels)
    for name in ('source-admission.json','emission.json'):
        (args.output/name).write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
    print(json.dumps({k:report[k] for k in ('status','functions','source_sha256',
          'complete_parent_inverse','whole_native_callgraph_acyclic','all_new_blocks_reachable')},sort_keys=True))


if __name__ == '__main__':
    main()
