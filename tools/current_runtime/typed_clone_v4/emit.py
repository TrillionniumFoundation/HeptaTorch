#!/usr/bin/env python3
"""Emit genuine Half/BFloat16 CloneBackward chains from exact2696 HIA.

This typed clone kernel admits contiguous rank5..64 leaves and retained clone
chains, with at most256 leaf elements. Nonleaf gradients allocate fresh storage
on each accumulation. Clone-of-view paths remain outside this candidate. Existing F32 paths retain
their complete bodies under aliases. All numeric work executes in HIA.
"""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
PARENT_SHA256 = '2d4c1bc3e5625eceef39f07e37349c5d2cb8ecc1934be05de29ba33e0e32377a'
PARENT_FUNCTIONS = 2696
PREFIX = 'typedclone2696_'
DSL = HERE / 'basis-hia-dsl.py'
DSL_SHA256 = '22d882f38c00fed7d62746eb9d5c7f59826d900a4ba9f0cd84e7d7998a7c1e77'
FUNCTION = re.compile(r'^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n', re.M)
WRAPPERS = {name: PREFIX + suffix for name, suffix in (
    ('rankn_clone_ad_source_valid', 'source_dispatch'),
    ('rankn_clone_ad_copy_valid', 'copy_dispatch'),
    ('rankn_clone_ad_node_valid', 'node_dispatch'),
    ('rankn_clone_ad_allocate_admit', 'allocate_dispatch'),
    ('rankn_clone_ad_backward', 'backward_dispatch'),
    ('rankn_clone_ad_command', 'command_dispatch'),
    ('u1542_rankn_adview_base_valid', 'base_dispatch'),
    ('clonelifetime2667_gc_tensor_row_release', 'collector_dispatch'),
    ('cloneretain2611_clone_target_valid', 'f32_retained_dispatch'),
    ('private_tensor', 'private_dispatch'),
    ('rankn_descriptor_valid', 'descriptor_dispatch'),
    ('u1542_rankn_adview_or_original_descriptor_valid', 'release_descriptor_dispatch'),
    ('stridedretain60025_target_valid', 'retained_target_dispatch'),
    ('stridedretain60025_retain', 'retained_enable_dispatch'),
    ('stridedretain60025_grad_get', 'retained_get_dispatch'),
)}
ALIASES = {name: PREFIX + 'previous_' + name for name in WRAPPERS}


def need(value, rule):
    if not value:
        raise ValueError(rule)


def identity(raw):
    if isinstance(raw, str):
        raw = raw.encode()
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def generate(parent_raw):
    need(identity(parent_raw)['sha256'] == PARENT_SHA256, 'entire exact2696 parent')
    source = parent_raw.decode()
    matches = list(FUNCTION.finditer(source))
    original = {m[1]: m[0] for m in matches}
    need(len(matches) == len(original) == PARENT_FUNCTIONS and PREFIX not in source,
         'entire parent function census and new namespace')
    need(identity(DSL.read_bytes())['sha256'] == DSL_SHA256, 'whole original native DSL')
    spec = importlib.util.spec_from_file_location('typed_clone_exact_hia_dsl', DSL)
    dsl = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(dsl)
    bodies, inverses = {}, []

    class Function(dsl.Function):
        def __init__(self, suffix, arguments):
            super().__init__(suffix, arguments)
            self.name = PREFIX + suffix

        def own(self, suffix, *values):
            return self.call(PREFIX + suffix, *values)

    def add(f):
        need(f.name not in bodies, 'unique complete authored function')
        bodies[f.name] = f.done()

    def clone(name, suffix, changes=()):
        before = original[name]
        emitted = PREFIX + suffix
        after, edits = before, []
        for left, right, count in [('fn ' + name + '(', 'fn ' + emitted + '(', 1), *changes]:
            need(left != right and after.count(left) == count and right not in after,
                 ('whole counted source change', name, left, after.count(left), count))
            after = after.replace(left, right)
            edits.append(dict(before=left, after=right, count=count))
        inverse = after
        for edit in reversed(edits):
            need(inverse.count(edit['after']) == edit['count'], 'whole counted inverse')
            inverse = inverse.replace(edit['after'], edit['before'])
        need(inverse == before and emitted not in bodies, 'entire original native function recovered')
        bodies[emitted] = after
        inverses.append(dict(original_name=name, emitted_name=emitted, original=identity(before),
                             emitted=identity(after), edits=edits, complete_original_inverse=True))

    def calls(before, after, count=1):
        return ('"function":"' + before + '"', '"function":"' + after + '"', count)

    def both(f, *values):
        value = values[0]
        for other in values[1:]:
            value = f.op('bool.and', value, other)
        return value

    # Reuse complete pointer, incarnation, private Hold, Storage and Version
    # admission. Only the two explicit dtype literals change in the header.
    clone('strided60015_header', 'header', [
        ('av14:u64 = const() {"value":0}', 'av14:u64 = const() {"value":5}', 1),
        ('av16:u64 = const() {"value":0}', 'av16:u64 = const() {"value":6}', 1)])
    clone('clonemix2670_clone_selected', 'clone_selected', [
        ('  v26:u64 = const() {"value":0}\n  v27:bool = compare.eq(v25,v26)',
         '  typed_half:u64 = const() {"value":5}\n  typed_bf16:u64 = const() {"value":6}\n'
         '  typed_is_half:bool = compare.eq(v25,typed_half)\n'
         '  typed_is_bf16:bool = compare.eq(v25,typed_bf16)\n'
         '  v27:bool = bool.or(typed_is_half,typed_is_bf16)', 1)])
    # A selected typed clone is never an admission by itself. Its complete
    # structure and ancestry are checked separately before every public use.
    f = Function('child_view_unsupported', dsl.args('s', 'node'))
    f.ret(f.const(0))
    add(f)
    clone('clonemix2670_owner_census', 'owner_census', [
        calls('clonemix2670_clone_selected', PREFIX + 'clone_selected'),
        calls('strided60015_header', PREFIX + 'header'),
        calls('clonemix2670_child_view_structure', PREFIX + 'child_view_unsupported')])
    clone('clonechain2662_core_structure', 'core_structure', [
        calls('strided60015_header', PREFIX + 'header'),
        calls('strided60015_shape_equal', 'typed_autograd217_shape_equal'),
        calls('clonemix2670_owner_census', PREFIX + 'owner_census'),
        ('  v293:u64 = const() {"value":0}',
         '  typed_dtype_offset:u64 = const() {"value":576}\n'
         '  typed_dtype_address:u64 = int.add.wrap(parent_p,typed_dtype_offset)\n'
         '  v293:u64 = call(parent_s,typed_dtype_address) {"function":"getw"}', 1),
        ('v349:u64 = const() {"value":4}', 'v349:u64 = const() {"value":2}', 1)])
    clone('rankn_clone_ad_copy_structure', 'copy_structure', [
        calls('clonechain2662_core_structure', PREFIX + 'core_structure'),
        calls('strided60015_binding_valid', 'typed_autograd217_binding_valid'),
        calls('stridedchain2414_incoming_valid', PREFIX + 'owner_census')])
    clone('rankn_clone_ad_leaf_structure_without_view_bound', 'leaf_structure', [
        calls('strided60015_header', PREFIX + 'header')])
    # The new typed leaf predicate also needs to admit the zero-child initial
    # leaf. Its independent edge/root totals remain exact; zero is a valid
    # clone count and still cannot exceed the counted actual graph edges.
    clone('rankn_clone_ad_leaf_census', 'leaf_census', [
        calls('rankn_clone_ad_copy_structure', PREFIX + 'copy_structure'),
        ('v118:bool = compare.gt(done_copies,v117)',
         'v118:bool = compare.le(done_copies,done_edges)', 1)])
    clone('strided60015_leaf_valid', 'leaf_valid', [
        calls('strided60015_leaf_structure', PREFIX + 'leaf_structure_census'),
        calls('strided60015_binding_valid', 'typed_autograd217_binding_valid')])
    f = Function('leaf_structure_census', dsl.args('s', 'node'))
    s, node = f.start
    valid = f.own('leaf_structure', s, node)
    f.branch(f.op('compare.eq', valid, f.const(1)), 'census', [s, node], 'zero', [])
    s, node = f.block('census', dsl.args('s', 'node'))
    f.ret(f.own('leaf_census', s, node))
    dsl.result(f, 'zero', 0)
    add(f)

    f = Function('source_valid', dsl.args('s', 'node'))
    s, node = f.start
    f.jump('loop', [s, node])
    s, node = f.block('loop', dsl.args('s', 'node'))
    leaf = f.own('leaf_valid', s, node)
    f.branch(f.op('compare.eq', leaf, f.const(1)), 'one', [], 'copy', [s, node])
    s, node = f.block('copy', dsl.args('s', 'node'))
    copied = f.own('copy_structure', s, node)
    f.branch(f.op('compare.eq', copied, f.const(1)), 'parent', [s, node], 'zero', [])
    s, node = f.block('parent', dsl.args('s', 'node'))
    p = f.call('dptr', s, node)
    f.jump('loop', [s, f.load(s, p, 48)])
    dsl.result(f, 'one', 1)
    dsl.result(f, 'zero', 0)
    add(f)
    clone('rankn_clone_ad_copy_valid', 'copy_valid', [
        calls('rankn_clone_ad_copy_structure', PREFIX + 'copy_structure'),
        calls('rankn_clone_ad_source_valid', PREFIX + 'source_valid')])

    # Identity VJP uses the real seed's typed words and the leaf's gradient
    # layout. This is the complete original byte-copy implementation, with
    # dtype taken from the validated leaf and its explicit byte width changed.
    clone('rankn_clone_ad_identity_gradient', 'identity_gradient', [
        ('  v25:u64 = call(prepare_s,v24,prepare_rank,prepare_count,prepare_count,v24,prepare_geometry,v14,v24) {"function":"rankn_make_descriptor"}',
         '  typed_gradient_dtype:u64 = call(prepare_s,prepare_leaf) {"function":"tensor_dtype"}\n'
         '  v25:u64 = call(prepare_s,typed_gradient_dtype,prepare_rank,prepare_count,prepare_count,v24,prepare_geometry,v14,v24) {"function":"rankn_make_descriptor"}', 1),
        ('v35:u64 = const() {"value":4}', 'v35:u64 = const() {"value":2}', 1)])

    # Read-only extension dispatchers: complete F32 admission runs unchanged;
    # the new typed kernel is independent of the global base validator, so
    # private gradient lookup cannot introduce a recursive admission cycle.
    for original_name, suffix, helper in (
        ('rankn_clone_ad_source_valid', 'source_dispatch', 'source_valid'),
        ('rankn_clone_ad_copy_valid', 'copy_dispatch', 'copy_valid'),
        ('rankn_clone_ad_node_valid', 'node_dispatch', 'source_valid'),
        ('u1542_rankn_adview_base_valid', 'base_dispatch', 'leaf_valid')):
        f = Function(suffix, dsl.args('s', 'node'))
        s, node = f.start
        previous = f.call(ALIASES[original_name], s, node)
        f.branch(f.op('compare.eq', previous, f.const(1)), 'one', [], 'typed', [s, node])
        s, node = f.block('typed', dsl.args('s', 'node'))
        f.ret(f.own(helper, s, node))
        dsl.result(f, 'one', 1)
        add(f)
    f = Function('allocate_dispatch', dsl.args('s', 'node'))
    s, node = f.start
    typed = f.own('source_valid', s, node)
    f.branch(f.op('compare.eq', typed, f.const(1)), 'one', [], 'gradient', [s, node])
    s, node = f.block('gradient', dsl.args('s', 'node'))
    gradient = f.call('typed_autograd217_gradient_valid', s, node, f.const(0))
    f.branch(f.op('compare.eq', gradient, f.const(1)), 'one', [], 'previous', [s, node])
    s, node = f.block('previous', dsl.args('s', 'node'))
    f.ret(f.call(ALIASES['rankn_clone_ad_allocate_admit'], s, node))
    dsl.result(f, 'one', 1)
    add(f)

    f = Function('command_leaf_valid', dsl.args('s', 'node'))
    s, node = f.start
    old = f.call('strided60015_leaf_valid', s, node)
    f.branch(f.op('compare.eq', old, f.const(1)), 'one', [], 'typed', [s, node])
    s, node = f.block('typed', dsl.args('s', 'node'))
    f.ret(f.own('leaf_valid', s, node))
    dsl.result(f, 'one', 1)
    add(f)
    f = Function('command_grad_get', dsl.args('s', 'node'))
    s, node = f.start
    typed = f.own('leaf_valid', s, node)
    f.branch(f.op('compare.eq', typed, f.const(1)), 'typed', [s, node], 'previous', [s, node])
    s, node = f.block('typed', dsl.args('s', 'node'))
    f.ret(f.call('typed_autograd217_grad_get', s, node))
    s, node = f.block('previous', dsl.args('s', 'node'))
    f.ret(f.call('strided60015_grad_get', s, node))
    add(f)
    clone('rankn_clone_ad_command', 'command_dispatch', [
        calls('strided60015_leaf_valid', PREFIX + 'command_leaf_valid'),
        calls('strided60015_grad_get', PREFIX + 'command_grad_get')])
    # Retained typed clones keep the complete original row flag/binding/edge
    # checks. Their numerical capture uses independent two-byte dtype kernels.
    f = Function('f32_retained_dispatch', dsl.args('s', 'node'))
    s, node = f.start
    typed = f.own('copy_valid', s, node)
    f.branch(f.op('compare.eq', typed, f.const(1)), 'one', [], 'previous', [s, node])
    s, node = f.block('previous', dsl.args('s', 'node'))
    f.ret(f.call(ALIASES['rankn_clone_ad_copy_valid'], s, node))
    dsl.result(f, 'one', 1)
    add(f)

    f = Function('retained_target_dispatch', dsl.args('s', 'node'))
    s, node = f.start
    typed = f.own('source_valid', s, node)
    f.branch(f.op('compare.eq', typed, f.const(1)), 'one', [], 'previous', [s, node])
    s, node = f.block('previous', dsl.args('s', 'node'))
    f.ret(f.call(ALIASES['stridedretain60025_target_valid'], s, node))
    dsl.result(f, 'one', 1)
    add(f)
    clone('stridedretain60025_retain', 'retained_enable_dispatch', [
        calls('strided60015_leaf_valid', PREFIX + 'command_leaf_valid')])
    clone('stridedretain60025_grad_get', 'retained_grad_get', [
        calls('stridedretain60025_target_valid', PREFIX + 'source_valid'),
        calls('strided60015_publish', 'typed_autograd217_publish')])
    f = Function('retained_get_dispatch', dsl.args('s', 'node'))
    s, node = f.start
    typed = f.own('source_valid', s, node)
    f.branch(f.op('compare.eq', typed, f.const(1)), 'typed', [s, node], 'previous', [s, node])
    s, node = f.block('typed', dsl.args('s', 'node'))
    f.ret(f.own('retained_grad_get', s, node))
    s, node = f.block('previous', dsl.args('s', 'node'))
    f.ret(f.call(ALIASES['stridedretain60025_grad_get'], s, node))
    add(f)

    f = Function('retained_gradient_structure', dsl.args('s', 'node'))
    s, node = f.start
    f.ret(f.call('typed_autograd217_gradient_valid', s, node, f.const(0)))
    add(f)
    clone('stridedretain60025_gradient_allocate', 'retained_allocate', [
        ('  v24:u64 = call(prepare_s,v23,prepare_rank,prepare_count,prepare_count,v23,prepare_geometry,v14,v23) {"function":"rankn_make_descriptor"}',
         '  typed_dtype:u64 = call(prepare_s,prepare_view) {"function":"tensor_dtype"}\n'
         '  v24:u64 = call(prepare_s,typed_dtype,prepare_rank,prepare_count,prepare_count,v23,prepare_geometry,v14,v23) {"function":"rankn_make_descriptor"}', 1)])
    f = Function('retained_fill', dsl.args('s', 'incoming', 'previous', 'output'))
    s, incoming, previous, output = f.start
    f.branch(f.op('compare.eq', previous, f.const(0)), 'copy', [s, incoming, output],
             'add', [s, incoming, previous, output])
    s, incoming, output = f.block('copy', dsl.args('s', 'incoming', 'output'))
    f.ret(f.call('rankn_clone_common_fill', s, incoming, incoming, output, f.const(1)))
    s, incoming, previous, output = f.block('add', dsl.args('s', 'incoming', 'previous', 'output'))
    f.ret(f.call('rankn_half_arithmetic_fill', s, previous, incoming, output, f.const(1)))
    add(f)
    clone('cloneretain2611_capture', 'retained_capture', [
        calls('cloneretain2611_clone_target_valid', PREFIX + 'copy_valid'),
        calls('strided60015_gradient_structure', PREFIX + 'retained_gradient_structure'),
        calls('strided60015_shape_equal', 'typed_autograd217_shape_equal'),
        calls('stridedretain60025_gradient_allocate', PREFIX + 'retained_allocate'),
        calls('stridedretain60025_gradient_fill', PREFIX + 'retained_fill'),
        calls('strided60015_binding_valid', 'typed_autograd217_binding_valid')])

    f = Function('backward', dsl.args('s', 'node', 'seed', 'retain'))
    s, node, seed, retain = f.start
    valid = f.own('copy_valid', s, node)
    f.branch(both(f, f.op('compare.eq', valid, f.const(1)), f.op('compare.le', retain, f.const(1))),
             'seed', [s, node, seed], 'unsupported', [s])
    s, node, seed = f.block('seed', dsl.args('s', 'node', 'seed'))
    valid = f.call('typed_autograd217_gradient_valid', s, seed, f.const(0))
    shape = f.call('typed_autograd217_shape_equal', s, node, seed)
    f.branch(both(f, f.op('compare.eq', valid, f.const(1)), f.op('compare.eq', shape, f.const(1))),
             'seed_metadata', [s, node, seed], 'shape_error', [s])
    s, node, seed = f.block('seed_metadata', dsl.args('s', 'node', 'seed'))
    p = f.call('dptr', s, seed)
    floor = f.call('getw', s, f.const(8))
    f.branch(f.op('compare.eq', f.load(s, p, 400), f.const(0)), 'walk', [s, node, seed, floor], 'unsupported', [s])
    s, node, seed, floor = f.block('walk', dsl.args('s', 'node', 'seed', 'floor'))
    leaf = f.own('leaf_valid', s, node)
    f.branch(f.op('compare.eq', leaf, f.const(1)), 'contribution', [s, node, seed, floor], 'next_clone', [s, node, seed, floor])
    s, node, seed, floor = f.block('next_clone', dsl.args('s', 'node', 'seed', 'floor'))
    valid = f.own('copy_structure', s, node)
    f.branch(f.op('compare.eq', valid, f.const(1)), 'capture', [s, node, seed, floor], 'corrupt', [s])
    s, node, seed, floor = f.block('capture', dsl.args('s', 'node', 'seed', 'floor'))
    captured = f.own('retained_capture', s, node, seed)
    f.branch(f.op('compare.eq', captured, f.const(1)), 'parent', [s, node, seed, floor], 'zero', [])
    s, node, seed, floor = f.block('parent', dsl.args('s', 'node', 'seed', 'floor'))
    p = f.call('dptr', s, node)
    f.jump('walk', [s, f.load(s, p, 48), seed, floor])
    s, leaf, seed, floor = f.block('contribution', dsl.args('s', 'leaf', 'seed', 'floor'))
    gradient = f.own('identity_gradient', s, leaf, seed)
    f.branch(f.op('compare.ne', gradient, f.const(0)), 'accumulate', [s, leaf, gradient, floor], 'zero', [])
    s, leaf, gradient, floor = f.block('accumulate', dsl.args('s', 'leaf', 'gradient', 'floor'))
    done = f.call('typed_autograd217_accumulate', s, leaf, gradient)
    f.branch(f.op('compare.eq', done, f.const(1)), 'finish', [s, floor], 'zero', [])
    s, floor = f.block('finish', dsl.args('s', 'floor'))
    f.ret(f.call('finish_command', s, floor))
    dsl.result(f, 'zero', 0)
    dsl.error(f, 'unsupported', 7)
    dsl.error(f, 'shape_error', 2)
    dsl.error(f, 'corrupt', 9)
    add(f)
    f = Function('backward_dispatch', dsl.args('s', 'node', 'seed', 'retain'))
    s, node, seed, retain = f.start
    typed = f.own('clone_selected', s, node)
    f.branch(f.op('compare.eq', typed, f.const(1)), 'typed', [s, node, seed, retain], 'previous', [s, node, seed, retain])
    s, node, seed, retain = f.block('typed', dsl.args('s', 'node', 'seed', 'retain'))
    f.ret(f.own('backward', s, node, seed, retain))
    s, node, seed, retain = f.block('previous', dsl.args('s', 'node', 'seed', 'retain'))
    f.ret(f.call(ALIASES['rankn_clone_ad_backward'], s, node, seed, retain))
    add(f)
    # A private clone with true incoming references must keep its Tensor row.
    # Exact structure, complete ancestry and incoming/owner census are all
    # checked before this narrowly selected collector preservation return.
    f = Function('collector_dispatch', dsl.args('s', 'node'))
    s, node = f.start
    typed = f.own('clone_selected', s, node)
    f.branch(f.op('compare.eq', typed, f.const(1)), 'private', [s, node], 'previous', [s, node])
    s, node = f.block('private', dsl.args('s', 'node'))
    p = f.call('dptr', s, node)
    preserve = both(f, f.op('compare.eq', f.load(s, p, 200), f.const(0)),
                    f.op('compare.gt', f.load(s, p, 208), f.const(0)))
    f.branch(preserve, 'validate', [s, node], 'previous', [s, node])
    s, node = f.block('validate', dsl.args('s', 'node'))
    valid = f.own('copy_valid', s, node)
    f.branch(f.op('compare.eq', valid, f.const(1)), 'census', [s, node], 'corrupt', [s])
    s, node = f.block('census', dsl.args('s', 'node'))
    count = f.own('owner_census', s, node)
    f.branch(f.op('compare.eq', count, f.const(1)), 'one', [], 'corrupt', [s])
    s, node = f.block('previous', dsl.args('s', 'node'))
    f.ret(f.call(ALIASES['clonelifetime2667_gc_tensor_row_release'], s, node))
    dsl.result(f, 'one', 1)
    dsl.error(f, 'corrupt', 9)
    add(f)

    # Typed clone backward creates a genuine private rank-N typed gradient.
    # The legacy private lookup only admits this layout under family217. Keep
    # its entire body first; the extension repeats original physical lifetime
    # validation before the complete existing typed gradient predicate. No
    # global family selector, descriptor word, or numerical kernel is changed.
    f = Function('private_dispatch', dsl.args('s', 'node', 'generation'))
    s, node, generation = f.start
    previous = f.call(ALIASES['private_tensor'], s, node, generation)
    f.branch(f.op('compare.ne', previous, f.const(0)), 'accepted', [previous],
             'physical', [s, node, generation])
    s, node, generation = f.block('physical', dsl.args('s', 'node', 'generation'))
    pointer = f.call('rankn_previous_private_tensor', s, node, generation)
    f.branch(f.op('compare.ne', pointer, f.const(0)), 'typed', [s, node, pointer], 'zero', [])
    s, node, pointer = f.block('typed', dsl.args('s', 'node', 'pointer'))
    valid = f.call('typed_autograd217_gradient_valid', s, node, f.const(1))
    f.branch(f.op('compare.eq', valid, f.const(1)), 'accepted', [pointer], 'zero', [])
    pointer, = f.block('accepted', dsl.args('pointer'))
    f.ret(pointer)
    dsl.result(f, 'zero', 0)
    add(f)

    # The same full typed-gradient structure must remain recognizable after
    # ordinary publication and while releasing its last owned Tensor row. The
    # inherited validators may report an error for other legacy metadata, so
    # select a fully validated typed gradient before invoking the old bodies.
    for original_name, suffix in (
        ('rankn_descriptor_valid', 'descriptor_dispatch'),
        ('u1542_rankn_adview_or_original_descriptor_valid', 'release_descriptor_dispatch')):
        f = Function(suffix, dsl.args('s', 'node'))
        s, node = f.start
        gradient = f.call('typed_autograd217_gradient_valid', s, node, f.const(0))
        f.branch(f.op('compare.eq', gradient, f.const(1)), 'one', [], 'previous', [s, node])
        s, node = f.block('previous', dsl.args('s', 'node'))
        f.ret(f.call(ALIASES[original_name], s, node))
        dsl.result(f, 'one', 1)
        add(f)

    kernels = ''.join(bodies.values())
    need(set(WRAPPERS.values()) <= set(bodies), 'all exact wrapper bodies present')
    names = re.findall(r'^fn (\w+)\(', kernels, re.M)
    need(len(names) == len(set(names)) == len(bodies), 'all whole generated native functions')
    declared = set(original) | set(names) | set(ALIASES.values())
    direct = set(re.findall(r'"function":"([^"]+)"', kernels))
    need(direct <= declared, ('all direct native callees declared', sorted(direct - declared)))
    return kernels, dict(status='PASS_COMPLETE_TYPED_CLONE_SOURCE_EMISSION_ONLY',
        parent=identity(parent_raw), parent_functions=PARENT_FUNCTIONS,
        functions=len(names), successor_functions=PARENT_FUNCTIONS + len(names),
        source=identity(kernels), complete_clone_inverses=inverses,
        dependencies={name: identity(original[name]) for name in sorted(direct & set(original))},
        dtype_ids=[5, 6], rank_min=5, rank_max=64, maximum_leaf_elements=256,
        native_clone_operation=17, typed_identity_copy=True, typed_leaf_accumulation_once=True,
        intermediate_retained_gradients_admitted=True, clone_of_view_admitted=False,
        complete_owner_and_edge_census=True, graph_ancestry_strictly_decreasing=True,
        native_compiled=False, native_executed=False, torch_executed=False,
        parent_runtime_qualification_transferred=False, full_pytorch_rewrite_complete=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--parent', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    options = parser.parse_args()
    kernels, report = generate(options.parent.read_bytes())
    options.output.mkdir(parents=True, exist_ok=False)
    (options.output / 'kernels.hepta').write_text(kernels)
    (options.output / 'emission.json').write_text(json.dumps(report, sort_keys=True, indent=2) + '\n')
    print(json.dumps({k: report[k] for k in ('status', 'functions', 'successor_functions', 'source')}, sort_keys=True))


if __name__ == '__main__':
    main()
