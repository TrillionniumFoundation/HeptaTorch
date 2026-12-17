#!/usr/bin/env python3
"""Emit native clone/view alternation with exact base, edge and owner censuses."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
PARENT_SHA256 = '549ddc0f1296e69e09c80df52c396213e4f0b0c20c659b6e5066d808bc326d4b'
PARENT_FUNCTIONS = 2670
PREFIX = 'clonemix2670_'
DSL = HERE / 'basis-hia-dsl.py'
DSL_SHA256 = '22d882f38c00fed7d62746eb9d5c7f59826d900a4ba9f0cd84e7d7998a7c1e77'
FUNCTION = re.compile(r'^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n', re.M)
WRAPPERS = {name: PREFIX + suffix for name, suffix in (
    ('dtype_original_graph_node_release', 'graph_release'),
    ('tensor_row_release', 'tensor_release'),
    ('rankn_adview_common_private_base', 'private_base'),
    ('clonechain2662_core_structure', 'core_structure'),
    ('stridedchain2414_incoming_valid', 'incoming_valid'),
    ('stridedretain60025_root_structure', 'root_structure'),
    ('stridedretain60025_readonly_root_structure', 'readonly_root_structure'),
    ('stridedretain60025_parent_valid', 'parent_valid'),
    ('stridedretain60025_make', 'make'),
    ('rankn_clone_ad_source_valid', 'source_valid'),
    ('stridedretain60025_chain_contribution', 'chain_contribution'),
    ('rankn_clone_ad_backward', 'backward'),
    ('stridedretain60025_backward', 'retained_backward'),
)}
ALIASES = {name: PREFIX + 'previous_' + name for name in WRAPPERS}
FUNCTIONS = 2696


def need(value, rule):
    if not value:
        raise ValueError(rule)


def identity(raw):
    if isinstance(raw, str):
        raw = raw.encode()
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def generate(parent_raw):
    need(identity(parent_raw)['sha256'] == PARENT_SHA256, 'whole exact frozen2670 parent')
    source = parent_raw.decode()
    matches = list(FUNCTION.finditer(source))
    original = {match[1]: match[0] for match in matches}
    need(len(matches) == len(original) == PARENT_FUNCTIONS and PREFIX not in source,
         'entire parent function inventory and absent new namespace')
    raw_dsl = DSL.read_bytes()
    need(identity(raw_dsl)['sha256'] == DSL_SHA256, 'entire frozen native construction primitives')
    spec = importlib.util.spec_from_file_location('clone_mix_frozen_hia_dsl', DSL)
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
        need(f.name not in bodies, 'unique complete authored native function')
        bodies[f.name] = f.done()

    def clone(name, emitted, changes):
        before = original[name]
        after, edits = before, []
        for left, right, count in [('fn ' + name + '(', 'fn ' + emitted + '(', 1), *changes]:
            need(left != right and after.count(left) == count and right not in after,
                 ('whole counted native edit', name, left, after.count(left), count))
            after = after.replace(left, right)
            edits.append(dict(before=left, after=right, count=count))
        inverse = after
        for edit in reversed(edits):
            need(inverse.count(edit['after']) == edit['count'], 'whole counted native inverse')
            inverse = inverse.replace(edit['after'], edit['before'])
        need(inverse == before and emitted not in bodies, 'every complete original function byte recovered')
        bodies[emitted] = after
        inverses.append(dict(original_name=name, emitted_name=emitted, original=identity(before),
                             emitted=identity(after), edits=edits, complete_original_inverse=True))

    def all_of(f, values):
        value = values[0]
        for other in values[1:]:
            value = f.op('bool.and', value, other)
        return value

    # The selector is not admission. Every selected node must subsequently pass
    # its complete copy/ancestry predicate or the exact owner census below.
    f = Function('clone_selected', dsl.args('s', 'node'))
    s, node = f.start
    end = f.call('getw', s, f.const(8))
    bounded = all_of(f, [f.op('compare.gt', node, f.const(0)), f.op('compare.lt', node, end)])
    f.branch(bounded, 'fields', [s, node], 'zero', [])
    s, node = f.block('fields', dsl.args('s', 'node'))
    p = f.call('dptr', s, node)
    rank = f.load(s, p)
    selected = all_of(f, [f.op('compare.ge', rank, f.const(5)), f.op('compare.le', rank, f.const(64)),
        f.op('compare.eq', f.load(s, p, 40), f.const(17)),
        f.op('compare.eq', f.load(s, p, 32), f.const(1)),
        f.op('compare.eq', f.load(s, p, 576), f.const(0)),
        f.op('compare.eq', f.load(s, p, 304), f.const(1)),
        f.op('compare.eq', f.load(s, p, 240), f.const(1))])
    f.ret(f.choose(selected, f.const(1), f.const(0)))
    dsl.result(f, 'zero', 0)
    add(f)

    # This clone-only nonrecursive base predicate is private to the census's
    # full child validation, which has already matched child.base == clone.
    # Calling leaf_valid here would recurse through the leaf's clone census.
    # Normal view admission calls the complete base_valid below.
    f = Function('base_header_valid', dsl.args('s', 'node'))
    s, node = f.start
    selected = f.own('clone_selected', s, node)
    f.branch(f.op('compare.eq', selected, f.const(1)), 'header', [s, node], 'zero', [])
    s, node = f.block('header', dsl.args('s', 'node'))
    f.ret(f.call('strided60015_header', s, node))
    dsl.result(f, 'zero', 0)
    add(f)
    clone('stridedretain60025_readonly_root_structure', PREFIX + 'child_view_structure', [
        ('"function":"strided60015_leaf_valid"', '"function":"' + PREFIX + 'base_header_valid"', 1)])

    # All references are counted from the real live descriptor population.
    # A view contributes one base reference plus its independent graph edge.
    # Only the clone and its fully checked ViewInfo descendants may own this
    # clone's Storage and Version; unrelated aliases remain outside admission.
    f = Function('owner_census', dsl.args('s', 'node'))
    s, node = f.start
    selected = f.own('clone_selected', s, node)
    f.branch(f.op('compare.eq', selected, f.const(1)), 'header', [s, node], 'zero', [])
    s, node = f.block('header', dsl.args('s', 'node'))
    header = f.call('strided60015_header', s, node)
    f.branch(f.op('compare.eq', header, f.const(1)), 'prepare', [s, node], 'zero', [])
    s, node = f.block('prepare', dsl.args('s', 'node'))
    p = f.call('dptr', s, node)
    bounded = all_of(f, [f.op('compare.le', f.load(s, p, 208), f.const(0xffffffff)),
        f.op('compare.le', f.load(s, p, 600), f.const(0xffffffff)),
        f.op('compare.eq', f.load(s, p, 88), f.const(0))])
    end = f.call('getw', s, f.const(8))
    initial = [s, node, p, end, f.const(1), f.const(0), f.const(0), f.const(0), f.const(0)]
    f.branch(bounded, 'scan', initial, 'zero', [])
    scan_args = dsl.args('s', 'node', 'p', 'end', 'index', 'views', 'stores', 'versions', 'edges')
    state = f.block('scan', scan_args)
    s, node, p, end, index, views, stores, versions, edges = state
    f.branch(f.op('compare.lt', index, end), 'descriptor', state, 'owners', [s, node, p, views, stores, versions, edges])
    state = f.block('descriptor', scan_args)
    s, node, p, end, index, views, stores, versions, edges = state
    q = f.call('dptr', s, index)
    f.branch(f.op('compare.eq', f.load(s, q, 304), f.const(1)), 'live', [*state, q], 'next', state)
    state = f.block('live', [*scan_args, ('q', 'u64')])
    s, node, p, end, index, views, stores, versions, edges, q = state
    row_live = f.op('compare.eq', f.load(s, q, 240), f.const(1))
    same_storage = all_of(f, [row_live, f.op('compare.eq', f.load(s, q, 216), f.load(s, p, 216))])
    same_version = all_of(f, [row_live, f.op('compare.eq', f.load(s, q, 224), f.load(s, p, 224))])
    stores = f.op('int.add.wrap', stores, f.choose(same_storage, f.const(1), f.const(0)))
    versions = f.op('int.add.wrap', versions, f.choose(same_version, f.const(1), f.const(0)))
    state = [s, node, p, end, index, views, stores, versions, edges, q]
    base = f.load(s, q, 640)
    f.branch(f.op('compare.eq', base, node), 'view', state, 'parents', state)
    state = f.block('view', [*scan_args, ('q', 'u64')])
    s, node, p, end, index, views, stores, versions, edges, q = state
    valid = f.own('child_view_structure', s, index)
    full = all_of(f, [f.op('compare.eq', valid, f.const(1)),
        f.op('compare.eq', f.load(s, q, 240), f.const(1)),
        f.op('compare.eq', f.load(s, q, 664), f.const(1))])
    f.branch(full, 'parents', [s, node, p, end, index, f.op('int.add.wrap', views, f.const(1)), stores, versions, edges, q], 'zero', [])
    state = f.block('parents', [*scan_args, ('q', 'u64')])
    s, node, p, end, index, views, stores, versions, edges, q = state
    grad = f.op('compare.eq', f.load(s, q, 32), f.const(1))
    f.branch(grad, 'edge_count', state[:-1], 'next', state[:-1])
    state = f.block('edge_count', scan_args)
    s, node, p, end, index, views, stores, versions, edges = state
    count = f.call('gradient_parent_count', s, index)
    f.jump('edge_loop', [*state, count, f.const(0)])
    edge_args = [*scan_args, ('count', 'u64'), ('position', 'u64')]
    state = f.block('edge_loop', edge_args)
    s, node, p, end, index, views, stores, versions, edges, count, position = state
    f.branch(f.op('compare.lt', position, count), 'edge', state, 'next', state[:9])
    state = f.block('edge', edge_args)
    s, node, p, end, index, views, stores, versions, edges, count, position = state
    target = f.call('graph_parent_at', s, index, position)
    edges = f.op('int.add.wrap', edges, f.choose(f.op('compare.eq', target, node), f.const(1), f.const(0)))
    next_edge = [s, node, p, end, index, views, stores, versions, edges, count, f.op('int.add.wrap', position, f.const(1))]
    f.branch(f.op('compare.le', edges, f.load(s, p, 208)), 'edge_loop', next_edge, 'zero', [])
    state = f.block('next', scan_args)
    s, node, p, end, index, views, stores, versions, edges = state
    f.jump('scan', [s, node, p, end, f.op('int.add.wrap', index, f.const(1)), views, stores, versions, edges])
    s, node, p, views, stores, versions, edges = f.block('owners', dsl.args('s', 'node', 'p', 'views', 'stores', 'versions', 'edges'))
    sr = f.call('so_storage_live', s, f.load(s, p, 216))
    vr = f.call('so_version_live', s, f.load(s, p, 224))
    live = all_of(f, [f.op('compare.ne', sr, f.const(0)), f.op('compare.ne', vr, f.const(0))])
    f.branch(live, 'finish', [s, p, views, stores, versions, edges, sr, vr], 'zero', [])
    s, p, views, stores, versions, edges, sr, vr = f.block('finish', dsl.args('s', 'p', 'views', 'stores', 'versions', 'edges', 'sr', 'vr'))
    expected = f.op('int.add.wrap', views, f.const(1))
    checks = [f.op('compare.eq', views, f.load(s, p, 600)),
        f.op('compare.eq', stores, expected), f.op('compare.eq', versions, expected),
        f.op('compare.eq', f.op('int.add.wrap', edges, views), f.load(s, p, 208)),
        f.op('compare.eq', f.call('so_uget', s, f.at(sr, 40)), stores),
        f.op('compare.eq', f.call('so_uget', s, f.at(vr, 24)), versions)]
    f.ret(f.choose(all_of(f, checks), f.const(1), f.const(0)))
    dsl.result(f, 'zero', 0)
    add(f)

    clone('clonechain2662_core_structure', WRAPPERS['clonechain2662_core_structure'], [
        ('  v213:u64 = bit.or(v209,v212)\n', '  v213:u64 = bit.or(v209,v5)\n', 1),
        ('  v355:u64 = const() {"value":1}\n',
         '  mix_view_offset:u64 = const() {"value":600}\n'
         '  mix_view_address:u64 = int.add.wrap(rows_p,mix_view_offset)\n'
         '  mix_view_count:u64 = call(rows_s,mix_view_address) {"function":"getw"}\n'
         '  mix_one:u64 = const() {"value":1}\n'
         '  v355:u64 = int.add.wrap(mix_view_count,mix_one)\n', 1),
        ('  v361:bool = compare.eq(v359,v360)\n', '  v361:bool = compare.eq(v359,v355)\n', 1),
        ('  ret(v366)\n',
         '  mix_core_ok:bool = compare.eq(v366,v364)\n'
         '  branch mix_core_ok exact_census(rows_s,rows_p) no()\n'
         'block exact_census(mix_s:mutbuf,mix_p:u64)\n'
         '  mix_node_offset:u64 = const() {"value":64}\n'
         '  mix_node_address:u64 = int.add.wrap(mix_p,mix_node_offset)\n'
         '  mix_node:u64 = call(mix_s,mix_node_address) {"function":"getw"}\n'
         '  mix_census:u64 = call(mix_s,mix_node) {"function":"' + PREFIX + 'owner_census"}\n'
         '  ret(mix_census)\n', 1)])

    f = Function('incoming_valid', dsl.args('s', 'node'))
    s, node = f.start
    family = f.call('ua_family', s)
    legacy = f.op('bool.or', f.op('compare.eq', family, f.const(217)), f.op('compare.eq', family, f.const(220)))
    f.branch(legacy, 'previous', [s, node], 'classify', [s, node])
    s, node = f.block('classify', dsl.args('s', 'node'))
    selected = f.own('clone_selected', s, node)
    f.branch(f.op('compare.eq', selected, f.const(1)), 'census', [s, node], 'previous', [s, node])
    s, node = f.block('census', dsl.args('s', 'node'))
    f.ret(f.own('owner_census', s, node))
    s, node = f.block('previous', dsl.args('s', 'node'))
    f.ret(f.call(ALIASES['stridedchain2414_incoming_valid'], s, node))
    add(f)

    # Resolve a clone view base only after complete clone/ancestry admission;
    # retain the original private pointer generation and Tensor-row checks.
    f = Function('private_base', dsl.args('s', 'node', 'generation'))
    s, node, generation = f.start
    previous = f.call(ALIASES['rankn_adview_common_private_base'], s, node, generation)
    f.branch(f.op('compare.ne', previous, f.const(0)), 'accepted', [previous], 'clone', [s, node, generation])
    s, node, generation = f.block('clone', dsl.args('s', 'node', 'generation'))
    valid = f.call('rankn_clone_ad_copy_valid', s, node)
    f.branch(f.op('compare.eq', valid, f.const(1)), 'private', [s, node, generation], 'zero', [])
    s, node, generation = f.block('private', dsl.args('s', 'node', 'generation'))
    f.ret(f.call('rankn_previous_private_tensor', s, node, generation))
    pointer, = f.block('accepted', dsl.args('pointer'))
    f.ret(pointer)
    dsl.result(f, 'zero', 0)
    add(f)

    # Selection is private to destruction. It grants no structural exemption.
    # Ordinary descriptors and the original typed families keep their exact path.
    f = Function('mixed_view_selected', dsl.args('s', 'node'))
    s, node = f.start
    end = f.call('getw', s, f.const(8))
    bounded = all_of(f, [f.op('compare.gt', node, f.const(0)), f.op('compare.lt', node, end)])
    f.branch(bounded, 'fields', [s, node], 'zero', [])
    s, node = f.block('fields', dsl.args('s', 'node'))
    p = f.call('dptr', s, node)
    rank = f.load(s, p)
    selected = all_of(f, [f.op('compare.ge', rank, f.const(5)), f.op('compare.le', rank, f.const(64)),
        f.op('compare.eq', f.load(s, p, 40), f.const(44)),
        f.op('compare.eq', f.load(s, p, 32), f.const(1)),
        f.op('compare.eq', f.load(s, p, 576), f.const(0)),
        f.op('compare.eq', f.load(s, p, 304), f.const(1)),
        f.op('compare.eq', f.load(s, p, 240), f.const(1)),
        f.op('compare.eq', f.load(s, p, 664), f.const(1))])
    f.branch(selected, 'base', [s, p], 'zero', [])
    s, p = f.block('base', dsl.args('s', 'p'))
    f.ret(f.own('clone_selected', s, f.load(s, p, 640)))
    dsl.result(f, 'zero', 0)
    add(f)

    # The original complete row destructor validates the live ViewInfo before
    # dropping its Tensor, geometry and owner refs. This private continuation is
    # reachable only after that exact validation and successful row destruction.
    # The base no longer has a live child Tensor at this point; retain every
    # original base-held, pointer, generation and live-row check while releasing
    # the now-retired view's still-held base reference.
    clone('to_view_base_release', PREFIX + 'base_release_prevalidated', [
        ('"function":"rankn_adview_common_private_base"', '"function":"rankn_previous_private_tensor"', 1)])

    for suffix, previous, mode in (
        ('graph_release', 'dtype_original_graph_node_release', 'graph'),
        ('tensor_release', 'tensor_row_release', 'tensor')):
        f = Function(suffix, dsl.args('s', 'node'))
        s, node = f.start
        family = f.call('ua_family', s)
        legacy = f.op('bool.or', f.op('compare.eq', family, f.const(217)),
                      f.op('compare.eq', family, f.const(220)))
        f.branch(legacy, 'previous', [s, node], 'select', [s, node])
        s, node = f.block('select', dsl.args('s', 'node'))
        selected = f.own('mixed_view_selected', s, node)
        f.branch(f.op('compare.eq', selected, f.const(1)), 'ready', [s, node], 'previous', [s, node])
        s, node = f.block('ready', dsl.args('s', 'node'))
        p = f.call('dptr', s, node)
        ready = all_of(f, [f.op('compare.eq', f.load(s, p, 200), f.const(0)),
                          f.op('compare.eq', f.load(s, p, 208), f.const(0))])
        f.branch(ready, 'validate', [s, node, p], 'previous', [s, node])
        s, node, p = f.block('validate', dsl.args('s', 'node', 'p'))
        complete = f.call('stridedretain60025_readonly_view_valid', s, node)
        f.branch(f.op('compare.eq', complete, f.const(1)), 'base_valid', [s, node, p], 'bad', [s])
        s, node, p = f.block('base_valid', dsl.args('s', 'node', 'p'))
        base = f.load(s, p, 640)
        valid = f.call('rankn_clone_ad_copy_valid', s, base)
        f.branch(f.op('compare.eq', valid, f.const(1)), 'release', [s, node], 'bad', [s])
        s, node = f.block('release', dsl.args('s', 'node'))
        if mode == 'graph':
            # The view's public drop legitimately clears its retain flag. Its
            # clone base still requires Tensor-before-parent-edge destruction.
            f.ret(f.call('tb221_graph_node_release_ordered', s, node))
        else:
            result = f.call('retained_row_release_original', s, node)
            ok = all_of(f, [f.op('compare.eq', result, f.const(1)),
                f.op('compare.eq', f.call('getw', s, f.const(0)), f.const(0))])
            f.branch(ok, 'release_base', [s, node], 'zero', [])
            s, node = f.block('release_base', dsl.args('s', 'node'))
            f.ret(f.own('base_release_prevalidated', s, node))
            dsl.result(f, 'zero', 0)
        s, node = f.block('previous', dsl.args('s', 'node'))
        f.ret(f.call(ALIASES[previous], s, node))
        dsl.error(f, 'bad', 9)
        add(f)

    f = Function('base_valid', dsl.args('s', 'node'))
    s, node = f.start
    leaf = f.call('strided60015_leaf_valid', s, node)
    f.branch(f.op('compare.eq', leaf, f.const(1)), 'one', [], 'clone', [s, node])
    s, node = f.block('clone', dsl.args('s', 'node'))
    f.ret(f.call('rankn_clone_ad_copy_structure', s, node))
    dsl.result(f, 'one', 1)
    add(f)
    for name in ('stridedretain60025_root_structure', 'stridedretain60025_readonly_root_structure'):
        clone(name, WRAPPERS[name], [
            ('"function":"strided60015_leaf_valid"', '"function":"' + PREFIX + 'base_valid"', 1)])
    clone('stridedretain60025_chain_contribution', WRAPPERS['stridedretain60025_chain_contribution'], [
        ('"function":"strided60015_leaf_valid"', '"function":"' + PREFIX + 'base_valid"', 1)])

    f = Function('source_valid', dsl.args('s', 'node'))
    s, node = f.start
    f.jump('loop', [s, node])
    s, node = f.block('loop', dsl.args('s', 'node'))
    leaf = f.call('strided60015_leaf_valid', s, node)
    f.branch(f.op('compare.eq', leaf, f.const(1)), 'one', [], 'clone', [s, node])
    s, node = f.block('clone', dsl.args('s', 'node'))
    valid = f.call('rankn_clone_ad_copy_structure', s, node)
    f.branch(f.op('compare.eq', valid, f.const(1)), 'parent', [s, node], 'view', [s, node])
    s, node = f.block('parent', dsl.args('s', 'node'))
    p = f.call('dptr', s, node)
    f.jump('loop', [s, f.load(s, p, 48)])
    s, node = f.block('view', dsl.args('s', 'node'))
    valid = f.call('stridedretain60025_readonly_view_valid', s, node)
    f.branch(f.op('compare.eq', valid, f.const(1)), 'base', [s, node], 'previous', [s, node])
    s, node = f.block('base', dsl.args('s', 'node'))
    p = f.call('dptr', s, node)
    count = f.load(s, p, 8)
    base = f.load(s, p, 640)
    f.branch(f.op('compare.le', count, f.const(4096)), 'loop', [s, base], 'zero', [])
    s, node = f.block('previous', dsl.args('s', 'node'))
    f.ret(f.call('clonechain2662_previous_rankn_clone_ad_source_valid', s, node))
    dsl.result(f, 'one', 1)
    dsl.result(f, 'zero', 0)
    add(f)

    f = Function('parent_valid', dsl.args('s', 'node'))
    s, node = f.start
    old = f.call(ALIASES['stridedretain60025_parent_valid'], s, node)
    f.branch(f.op('compare.eq', old, f.const(1)), 'one', [], 'clone', [s, node])
    s, node = f.block('clone', dsl.args('s', 'node'))
    f.ret(f.call('rankn_clone_ad_copy_valid', s, node))
    dsl.result(f, 'one', 1)
    add(f)

    # Refresh an existing view before allocating the new alias. The generic
    # record call then creates its graph edge without observing a half-built
    # ViewInfo child during the clone's complete owner census.
    f = Function('parent_prepare', dsl.args('s', 'node'))
    s, node = f.start
    valid = f.call('stridedretain60025_parent_valid', s, node)
    f.branch(f.op('compare.eq', valid, f.const(1)), 'classify', [s, node], 'zero', [])
    s, node = f.block('classify', dsl.args('s', 'node'))
    selected = f.own('clone_selected', s, node)
    f.branch(f.op('compare.eq', selected, f.const(1)), 'one', [], 'view', [s, node])
    s, node = f.block('view', dsl.args('s', 'node'))
    f.ret(f.call('stridedretain60025_refresh', s, node))
    dsl.result(f, 'one', 1)
    dsl.result(f, 'zero', 0)
    add(f)
    clone('stridedretain60025_make', PREFIX + 'make_mixed', [
        ('"function":"stridedretain60025_parent_valid"', '"function":"' + PREFIX + 'parent_prepare"', 1),
        ('"function":"stridedretain60025_record"', '"function":"view_previous_record"', 1)])
    f = Function('make', dsl.args('r', 's', 'parent', 'geometry', 'bytes'))
    r, s, parent, geometry, size = f.start
    valid = f.call('stridedretain60025_parent_valid', s, parent)
    f.branch(f.op('compare.eq', valid, f.const(1)), 'classify', [r, s, parent, geometry, size], 'previous', [r, s, parent, geometry, size])
    r, s, parent, geometry, size = f.block('classify', dsl.args('r', 's', 'parent', 'geometry', 'bytes'))
    clone_parent = f.own('clone_selected', s, parent)
    f.branch(f.op('compare.eq', clone_parent, f.const(1)), 'mixed', [r, s, parent, geometry, size], 'base', [r, s, parent, geometry, size])
    r, s, parent, geometry, size = f.block('base', dsl.args('r', 's', 'parent', 'geometry', 'bytes'))
    p = f.call('dptr', s, parent)
    base = f.load(s, p, 640)
    selected = f.own('clone_selected', s, base)
    f.branch(f.op('compare.eq', selected, f.const(1)), 'mixed', [r, s, parent, geometry, size], 'previous', [r, s, parent, geometry, size])
    r, s, parent, geometry, size = f.block('mixed', dsl.args('r', 's', 'parent', 'geometry', 'bytes'))
    f.ret(f.own('make_mixed', r, s, parent, geometry, size))
    r, s, parent, geometry, size = f.block('previous', dsl.args('r', 's', 'parent', 'geometry', 'bytes'))
    f.ret(f.call(ALIASES['stridedretain60025_make'], r, s, parent, geometry, size))
    add(f)

    f = Function('retire_private_seed', dsl.args('s', 'seed', 'external'))
    s, seed, external = f.start
    f.branch(f.op('compare.ne', seed, external), 'retire', [s, seed], 'one', [])
    s, seed = f.block('retire', dsl.args('s', 'seed'))
    p = f.call('dptr', s, seed)
    f.put(s, p, 200, f.const(0))
    f.jump('one')
    dsl.result(f, 'one', 1)
    add(f)

    # Existing native VJP kernels and retained-gradient kernels are reused
    # verbatim. This control flow crosses each clone/view boundary once and
    # relinquishes only its own temporary seed after its final read.
    f = Function('propagate', dsl.args('s', 'node', 'seed', 'external'))
    s, node, seed, external = f.start
    f.jump('clone', [s, node, seed, external])
    s, node, seed, external = f.block('clone', dsl.args('s', 'node', 'seed', 'external'))
    captured = f.call('cloneretain2611_capture', s, node, seed)
    f.branch(f.op('compare.eq', captured, f.const(1)), 'parent', [s, node, seed, external], 'zero', [])
    s, node, seed, external = f.block('parent', dsl.args('s', 'node', 'seed', 'external'))
    p = f.call('dptr', s, node)
    parent = f.load(s, p, 48)
    selected = f.own('clone_selected', s, parent)
    f.branch(f.op('compare.eq', selected, f.const(1)), 'clone', [s, parent, seed, external], 'terminal', [s, parent, seed, external])
    s, parent, seed, external = f.block('terminal', dsl.args('s', 'parent', 'seed', 'external'))
    leaf = f.call('strided60015_leaf_valid', s, parent)
    f.branch(f.op('compare.eq', leaf, f.const(1)), 'leaf', [s, parent, seed, external], 'view', [s, parent, seed, external])
    s, parent, seed, external = f.block('leaf', dsl.args('s', 'parent', 'seed', 'external'))
    contribution = f.call('rankn_clone_ad_identity_gradient', s, parent, seed)
    f.branch(f.op('compare.ne', contribution, f.const(0)), 'leaf_retire', [s, parent, seed, external, contribution], 'zero', [])
    s, parent, seed, external, contribution = f.block('leaf_retire', dsl.args('s', 'parent', 'seed', 'external', 'contribution'))
    f.own('retire_private_seed', s, seed, external)
    f.ret(f.call('strided60015_accumulate', s, parent, contribution))
    s, view, seed, external = f.block('view', dsl.args('s', 'view', 'seed', 'external'))
    valid = f.call('stridedretain60025_readonly_view_valid', s, view)
    f.branch(f.op('compare.eq', valid, f.const(1)), 'allocate', [s, view, seed, external], 'bad', [s])
    s, view, seed, external = f.block('allocate', dsl.args('s', 'view', 'seed', 'external'))
    canonical = f.call('stridedretain60025_gradient_allocate', s, view)
    f.branch(f.op('compare.ne', canonical, f.const(0)), 'fill', [s, view, seed, external, canonical], 'zero', [])
    s, view, seed, external, canonical = f.block('fill', dsl.args('s', 'view', 'seed', 'external', 'canonical'))
    filled = f.call('stridedretain60025_gradient_fill', s, seed, f.const(0), canonical)
    f.branch(f.op('compare.eq', filled, f.const(1)), 'contribute', [s, view, seed, external, canonical], 'zero', [])
    s, view, seed, external, canonical = f.block('contribute', dsl.args('s', 'view', 'seed', 'external', 'canonical'))
    f.own('retire_private_seed', s, seed, external)
    p = f.call('dptr', s, view)
    base = f.load(s, p, 640)
    contribution = f.call('stridedretain60025_chain_contribution', s, view, canonical)
    f.own('retire_private_seed', s, canonical, f.const(0))
    f.branch(f.op('compare.ne', contribution, f.const(0)), 'resume', [s, base, contribution, external], 'zero', [])
    s, base, contribution, external = f.block('resume', dsl.args('s', 'base', 'contribution', 'external'))
    selected = f.own('clone_selected', s, base)
    f.branch(f.op('compare.eq', selected, f.const(1)), 'clone', [s, base, contribution, external], 'accumulate', [s, base, contribution])
    s, base, contribution = f.block('accumulate', dsl.args('s', 'base', 'contribution'))
    f.ret(f.call('strided60015_accumulate', s, base, contribution))
    dsl.result(f, 'zero', 0)
    dsl.error(f, 'bad', 9)
    add(f)

    old = original['rankn_clone_ad_backward']
    begin = old.index('block parent(')
    end = old.index('block zero()')
    replacement = (
        'block parent(parent_s:mutbuf,parent_node:u64,parent_seed:u64)\n'
        '  mix_begin_offset:u64 = const() {"value":8}\n'
        '  mix_begin:u64 = call(parent_s,mix_begin_offset) {"function":"getw"}\n'
        '  mix_done:u64 = call(parent_s,parent_node,parent_seed,parent_seed) {"function":"' + PREFIX + 'propagate"}\n'
        '  mix_done_one:u64 = const() {"value":1}\n'
        '  mix_done_ok:bool = compare.eq(mix_done,mix_done_one)\n'
        '  branch mix_done_ok finish(parent_s,mix_begin) zero()\n'
        'block finish(mix_finish_s:mutbuf,mix_finish_begin:u64)\n'
        '  mix_finished:u64 = call(mix_finish_s,mix_finish_begin) {"function":"finish_command"}\n'
        '  ret(mix_finished)\n')
    # The old corrupt block was reachable only from its replaced tail.
    clone('rankn_clone_ad_backward', WRAPPERS['rankn_clone_ad_backward'], [
        (old[begin:old.rindex('end\n')], replacement + old[end:old.index('block corrupt(')], 1)])

    f = Function('accumulate_or_propagate', dsl.args('s', 'root', 'contribution'))
    s, root, contribution = f.start
    selected = f.own('clone_selected', s, root)
    f.branch(f.op('compare.eq', selected, f.const(1)), 'validate', [s, root, contribution], 'leaf', [s, root, contribution])
    s, root, contribution = f.block('validate', dsl.args('s', 'root', 'contribution'))
    valid = f.call('rankn_clone_ad_copy_valid', s, root)
    f.branch(f.op('compare.eq', valid, f.const(1)), 'clone', [s, root, contribution], 'bad', [s])
    s, root, contribution = f.block('clone', dsl.args('s', 'root', 'contribution'))
    f.ret(f.own('propagate', s, root, contribution, f.const(0)))
    s, root, contribution = f.block('leaf', dsl.args('s', 'root', 'contribution'))
    f.ret(f.call('strided60015_accumulate', s, root, contribution))
    dsl.error(f, 'bad', 9)
    add(f)
    clone('cloneretain2611_previous_stridedretain60025_backward', PREFIX + 'view_backward', [
        ('"function":"strided60015_accumulate"', '"function":"' + PREFIX + 'accumulate_or_propagate"', 1)])
    clone('stridedretain60025_backward', WRAPPERS['stridedretain60025_backward'], [
        ('"function":"cloneretain2611_previous_stridedretain60025_backward"', '"function":"' + PREFIX + 'view_backward"', 1)])

    generated = ''.join(bodies.values())
    calls = set(re.findall(r'"function":"([^"]+)"', generated))
    need(calls <= set(original) | set(bodies) | set(ALIASES.values()), 'all native direct calls bound')
    need(len(bodies) == FUNCTIONS - PARENT_FUNCTIONS and DSL.read_bytes() == raw_dsl,
         ('all complete new functions and frozen HIA primitives', len(bodies), FUNCTIONS))
    report = dict(schema='heptatorch.clone-view-mix.native-emission.v1',
        status='SOURCE_ONLY_NATIVE_CLONE_VIEW_MIX_WITH_COMPLETE_PARENT_IDENTITIES',
        parent=identity(parent_raw), parent_functions=PARENT_FUNCTIONS, functions=FUNCTIONS,
        kernels=identity(generated), emitted_functions={name: identity(body) for name, body in bodies.items()},
        complete_function_inverses=inverses, wrappers=WRAPPERS, aliases=ALIASES,
        original_hia_dsl=identity(raw_dsl), dtype_ids=[0], ranks=[5, 64], create_graph=False,
        exact_base_view_graph_storage_and_version_census=True,
        no_unvalidated_incoming_reference_exemption=True,
        full_ancestry_walk_across_clone_view_boundaries=True,
        native_retained_gradients_and_one_terminal_leaf_accumulation=True,
        private_temporary_seeds_retired_after_last_read=True,
        original_math_kernels_unchanged=True, old_family217_220_incoming_path_unchanged=True,
        mixed_view_tensor_before_parent_edge_release=True,
        private_base_release_requires_complete_live_view_and_clone_validation=True,
        public_structural_validators_never_accept_transitional_retired_rows=True,
        new_opcodes=[], no_new_descriptor_words=True, host_tensor_arithmetic=False,
        native_executed=False, torch_executed=False, runtime_qualified=False,
        full_pytorch_rewrite_complete=False)
    return generated, report


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--parent', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    kernels, report = generate(args.parent.read_bytes())
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / 'kernels.hepta').write_text(kernels)
    (args.output / 'emission.json').write_text(json.dumps(report, sort_keys=True, indent=2) + '\n')
    print(json.dumps(dict(status=report['status'], functions=FUNCTIONS, kernels=report['kernels']), sort_keys=True))


if __name__ == '__main__':
    main()
