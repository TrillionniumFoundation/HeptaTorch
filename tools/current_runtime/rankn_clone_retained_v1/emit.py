#!/usr/bin/env python3
"""Native F32 direct-leaf clone gradient retention; whole frozen2611 inverses."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
PARENT_SHA256 = '46ec791293fafe7e96aa8bc8894a1caec8e9d8ab70334d18c86633cee8bdc8c0'
PARENT_FUNCTIONS = 2611
FUNCTIONS = 2622
PREFIX = 'cloneretain2611_'
DSL = HERE.parent / 'rankn_strided_autograd_v1/emit.py'
DSL_SHA256 = '22d882f38c00fed7d62746eb9d5c7f59826d900a4ba9f0cd84e7d7998a7c1e77'
FUNCTION = re.compile(r'^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n', re.M)
WRAPPERS = {
    'rankn_clone_ad_copy_structure': PREFIX + 'copy_structure',
    'rankn_clone_ad_backward': PREFIX + 'backward',
    'stridedretain60024_target_valid': PREFIX + 'target_valid',
    'stridedretain60024_retain': PREFIX + 'retain',
    'stridedretain60024_command': PREFIX + 'command',
    'stridedretain60024_backward': PREFIX + 'retained_backward',
}
ALIASES = {name: PREFIX + 'previous_' + name for name in WRAPPERS}


def need(value, rule):
    if not value:
        raise ValueError(rule)


def identity(raw):
    if isinstance(raw, str):
        raw = raw.encode()
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def generate(parent_raw):
    need(identity(parent_raw)['sha256'] == PARENT_SHA256, 'entire exact frozen unified2611 source')
    source = parent_raw.decode()
    matches = list(FUNCTION.finditer(source))
    original = {m[1]: m[0] for m in matches}
    need(len(matches) == len(original) == PARENT_FUNCTIONS and PREFIX not in source,
         'all original2611 unique functions and absent new namespace')
    raw_dsl = DSL.read_bytes()
    need(identity(raw_dsl)['sha256'] == DSL_SHA256, 'entire frozen native HIA emission primitives')
    spec = importlib.util.spec_from_file_location('clone_retained_exact_hia_dsl', DSL)
    dsl = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(dsl)

    class Function(dsl.Function):
        def __init__(self, suffix, arguments):
            super().__init__(suffix, arguments)
            self.name = PREFIX + suffix

        def own(self, suffix, *values):
            return self.call(PREFIX + suffix, *values)

    args, bodies, inverses = dsl.args, {}, []

    def add(f):
        need(f.name not in bodies, 'unique complete native function')
        bodies[f.name] = f.done()

    def clone(name, suffix, changes):
        before = original[name]
        after = before
        edits = []
        emitted = PREFIX + suffix
        for left, right, count in [('fn ' + name + '(', 'fn ' + emitted + '(', 1), *changes]:
            need(after.count(left) == count and left != right and right not in after,
                 ('exact native specialization', name, left, after.count(left), count))
            after = after.replace(left, right)
            edits.append(dict(before=left, after=right, count=count))
        inverse = after
        for edit in reversed(edits):
            need(inverse.count(edit['after']) == edit['count'], 'whole original inverse cardinality')
            inverse = inverse.replace(edit['after'], edit['before'])
        need(inverse == before and emitted not in bodies, 'every original function byte recovered')
        bodies[emitted] = after
        inverses.append(dict(original_name=name, emitted_name=emitted, original=identity(before),
                             emitted=identity(after), edits=edits, complete_original_inverse=True))

    def call(before, after, count=1):
        return ('"function":"' + before + '"', '"function":"' + after + '"', count)

    # Only the three existing gradient binding words leave the zero census.
    # The complete old layout, parent, dtype, owner and geometry checks remain.
    clone('rankn_clone_ad_copy_structure', 'core_structure', [
        ('  v97:u64 = bit.or(v93,v96)\n', '  v97:u64 = bit.or(v93,v5)\n', 1),
        ('  v109:u64 = bit.or(v105,v108)\n', '  v109:u64 = bit.or(v105,v5)\n', 1),
        ('  v113:u64 = bit.or(v109,v112)\n', '  v113:u64 = bit.or(v109,v5)\n', 1),
    ])
    f = Function('copy_structure', args('s', 'node')); s, node = f.start
    structure = f.own('core_structure', s, node)
    f.branch(f.op('compare.eq', structure, f.const(1)), 'binding', [s, node], 'zero', [])
    s, node = f.block('binding', args('s', 'node'))
    valid = f.call('strided60015_binding_valid', s, node)
    f.branch(f.op('compare.eq', valid, f.const(1)), 'row', [s, node], 'zero', [])
    s, node = f.block('row', args('s', 'node'))
    row = f.call('stridedretain60024_readonly_row', s, node)
    f.branch(f.op('compare.ne', row, f.const(0)), 'flag', [s, node, row], 'zero', [])
    s, node, row = f.block('flag', args('s', 'node', 'row'))
    enabled = f.call('so_uget', s, f.op('int.add.wrap', row, f.const(56)))
    bound = f.load(s, f.call('dptr', s, node), 384)
    bounded = f.op('compare.le', enabled, f.const(1))
    coherent = f.op('bool.or', f.op('compare.eq', bound, f.const(0)),
                    f.op('compare.eq', enabled, f.const(1)))
    f.ret(f.choose(f.op('bool.and', bounded, coherent), f.const(1), f.const(0)))
    dsl.result(f, 'zero', 0); add(f)

    # Do not recursively enter the leaf census in the structural predicate.
    f = Function('clone_target_valid', args('s', 'node')); s, node = f.start
    valid = f.call('rankn_clone_ad_copy_valid', s, node)
    f.branch(f.op('compare.eq', valid, f.const(1)), 'parent', [s, node], 'zero', [])
    s, node = f.block('parent', args('s', 'node'))
    parent_node = f.load(s, f.call('dptr', s, node), 48)
    f.ret(f.call('strided60015_leaf_valid', s, parent_node))
    dsl.result(f, 'zero', 0); add(f)

    f = Function('nonleaf_target_valid', args('s', 'node')); s, node = f.start
    view = f.call('stridedretain60024_view_valid', s, node)
    f.branch(f.op('compare.eq', view, f.const(1)), 'one', [], 'clone', [s, node])
    s, node = f.block('clone', args('s', 'node'))
    f.ret(f.own('clone_target_valid', s, node)); dsl.result(f, 'one', 1); add(f)

    f = Function('target_valid', args('s', 'node')); s, node = f.start
    previous = f.call(ALIASES['stridedretain60024_target_valid'], s, node)
    f.branch(f.op('compare.eq', previous, f.const(1)), 'one', [], 'clone', [s, node])
    s, node = f.block('clone', args('s', 'node'))
    f.ret(f.own('clone_target_valid', s, node)); dsl.result(f, 'one', 1); add(f)
    clone('stridedretain60024_retain', 'retain', [
        call('stridedretain60024_view_valid', PREFIX + 'nonleaf_target_valid'),
    ])

    # Reuse original native contiguous copy/sum and retain -> switch -> release.
    clone('stridedretain60024_capture', 'capture', [
        call('stridedretain60024_view_valid', PREFIX + 'clone_target_valid'),
    ])
    clone('rankn_clone_ad_backward', 'backward', [
        ('  v31:u64 = call(parent_s,v28) {"function":"strided60015_leaf_valid"}\n'
         '  v32:u64 = const() {"value":1}\n'
         '  v33:bool = compare.eq(v31,v32)\n'
         '  branch v33 identity(parent_s,v28,parent_seed,v30) view(parent_s,v28,parent_seed,v30)\n',
         '  cr_flag:u64 = call(parent_s,parent_node) {"function":"retained_enabled"}\n'
         '  cr_zero:u64 = const() {"value":0}\n'
         '  cr_disabled:bool = compare.eq(cr_flag,cr_zero)\n'
         '  branch cr_disabled retained_ready(parent_s,v28,parent_seed,v30) retained_capture(parent_s,parent_node,v28,parent_seed,v30)\n'
         'block retained_capture(rc_s:mutbuf,rc_node:u64,rc_parent:u64,rc_seed:u64,rc_begin:u64)\n'
         '  rc_result:u64 = call(rc_s,rc_node,rc_seed) {"function":"' + PREFIX + 'capture"}\n'
         '  rc_one:u64 = const() {"value":1}\n'
         '  rc_good:bool = compare.eq(rc_result,rc_one)\n'
         '  branch rc_good retained_ready(rc_s,rc_parent,rc_seed,rc_begin) zero()\n'
         'block retained_ready(rr_s:mutbuf,rr_parent:u64,rr_seed:u64,rr_begin:u64)\n'
         '  v31:u64 = call(rr_s,rr_parent) {"function":"strided60015_leaf_valid"}\n'
         '  v32:u64 = const() {"value":1}\n'
         '  v33:bool = compare.eq(v31,v32)\n'
         '  branch v33 identity(rr_s,rr_parent,rr_seed,rr_begin) view(rr_s,rr_parent,rr_seed,rr_begin)\n', 1),
    ])

    # Preserve the original retained-view last-public-reference cleanup. Clone
    # deletion uses its already ordered original graph destruction route.
    f = Function('drop', args('s', 'handle')); s, handle = f.start
    node = f.call('rankn_clone_ad_lookup', s, handle)
    f.branch(f.op('compare.ne', node, f.const(0)), 'classify', [s, handle, node], 'zero', [])
    s, handle, node = f.block('classify', args('s', 'handle', 'node'))
    copy = f.call('rankn_clone_ad_copy_valid', s, node)
    f.branch(f.op('compare.eq', copy, f.const(1)), 'clone', [s, handle], 'previous', [s, handle])
    s, handle = f.block('clone', args('s', 'handle'))
    f.ret(f.call('rankn_clone_ad_drop', s, handle))
    s, handle = f.block('previous', args('s', 'handle'))
    f.ret(f.call('strided60015_drop', s, handle)); dsl.result(f, 'zero', 0); add(f)

    # Widen only this explicit endpoint, preserving old60015/60016 view routing.
    clone('stridedretain60024_command', 'command', [
        call('strided60015_lookup', 'rankn_clone_ad_lookup', 2),
        call('strided60015_drop', PREFIX + 'drop'),
    ])
    f = Function('retained_backward', args('s', 'node', 'seed', 'retain')); s, node, seed, retain = f.start
    valid = f.own('clone_target_valid', s, node)
    f.branch(f.op('compare.eq', valid, f.const(1)), 'clone', [s, node, seed, retain], 'previous', [s, node, seed, retain])
    s, node, seed, retain = f.block('clone', args('s', 'node', 'seed', 'retain'))
    f.ret(f.call('rankn_clone_ad_backward', s, node, seed, retain))
    s, node, seed, retain = f.block('previous', args('s', 'node', 'seed', 'retain'))
    f.ret(f.call(ALIASES['stridedretain60024_backward'], s, node, seed, retain)); add(f)

    generated = ''.join(bodies.values())
    calls = set(re.findall(r'"function":"([^"]+)"', generated))
    need(calls <= set(original) | set(bodies) | set(ALIASES.values()), 'all native direct dependencies bound')
    need(len(bodies) == FUNCTIONS - PARENT_FUNCTIONS == 11 and DSL.read_bytes() == raw_dsl,
         'all eleven native additions and unchanged emission primitives')
    report = dict(schema='heptatorch.rankn-clone-retained.native-emission.v1',
        status='SOURCE_ONLY_NATIVE_CLONE_RETAINED_GRADIENT_WITH_COMPLETE_PARENT_IDENTITIES',
        parent=identity(parent_raw), parent_functions=PARENT_FUNCTIONS, functions=FUNCTIONS,
        kernels=identity(generated), emitted_functions={k: identity(v) for k, v in bodies.items()},
        complete_function_inverses=inverses, wrappers=WRAPPERS, aliases=ALIASES,
        original_hia_dsl=identity(raw_dsl), dtype_ids=[0], ranks=[5, 64],
        direct_contiguous_leaf_parent=True, clone_chains=False, create_graph=False,
        existing_clone_and_retained_protocols_preserved=True, new_opcodes=[],
        old_leaf_gradient_math_unchanged=True, native_retained_gradient_copy_and_out_of_place_sum=True,
        no_new_descriptor_words=True, readonly_copy_structure_uses_checked_row_lookup=True,
        native_executed=False, torch_executed=False, runtime_qualified=False)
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
