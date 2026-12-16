#!/usr/bin/env python3
"""Native F32 clone-chain traversal and retention; whole frozen2662 inverses."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
PARENT_SHA256 = '7297311e3b25100760c316b68fc5a7d5d0247bb0157f2239eac9ab0885165853'
PARENT_FUNCTIONS = 2662
FUNCTIONS = 2667
PREFIX = 'clonechain2662_'
DSL = HERE / 'basis-hia-dsl.py'
DSL_SHA256 = '22d882f38c00fed7d62746eb9d5c7f59826d900a4ba9f0cd84e7d7998a7c1e77'
FUNCTION = re.compile(r'^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n', re.M)
WRAPPERS = {
    'rankn_clone_ad_copy_structure': PREFIX + 'copy_structure',
    'rankn_clone_ad_source_valid': PREFIX + 'source_valid',
    'cloneretain2611_clone_target_valid': PREFIX + 'target_valid',
    'rankn_clone_ad_backward': PREFIX + 'backward',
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
    need(identity(parent_raw)['sha256'] == PARENT_SHA256, 'entire exact frozen unified2662 source')
    source = parent_raw.decode()
    matches = list(FUNCTION.finditer(source))
    original = {m[1]: m[0] for m in matches}
    need(len(matches) == len(original) == PARENT_FUNCTIONS and PREFIX not in source,
         'all original2662 unique functions and absent new namespace')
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

    # Replace the old zero-incoming-reference requirement with the inherited
    # exact incoming-edge census. Leaf-only +88 and all other old checks stay.
    clone('cloneretain2611_core_structure', 'core_structure', [
        ('  v41:u64 = bit.or(v37,v40)\n', '  v41:u64 = bit.or(v37,v5)\n', 1),
    ])
    clone('rankn_clone_ad_copy_structure', 'copy_structure', [
        call('cloneretain2611_core_structure', PREFIX + 'core_structure'),
        ('  ret(v27)\n',
         '  chain_incoming:u64 = call(flag_s,flag_node) {"function":"stridedchain2414_incoming_valid"}\n'
         '  chain_coherent:u64 = bit.and(v27,chain_incoming)\n'
         '  ret(chain_coherent)\n', 1),
    ])

    # Every clone core proves strictly descending parent index and incarnation.
    # This iterative walk has no arbitrary clone-depth cap or recursive census.
    # The existing bounded retained-view admission remains unchanged.
    f = Function('source_valid', args('s', 'node')); s, node = f.start
    f.jump('loop', [s, node])
    s, node = f.block('loop', args('s', 'node'))
    old = f.call(ALIASES['rankn_clone_ad_source_valid'], s, node)
    f.branch(f.op('compare.eq', old, f.const(1)), 'one', [], 'retained_view', [s, node])
    s, node = f.block('retained_view', args('s', 'node'))
    view = f.call('stridedretain60025_readonly_view_valid', s, node)
    f.branch(f.op('compare.eq', view, f.const(1)), 'bounded_view', [s, node], 'clone', [s, node])
    s, node = f.block('bounded_view', args('s', 'node'))
    count = f.load(s, f.call('dptr', s, node), 8)
    f.ret(f.choose(f.op('compare.le', count, f.const(4096)), f.const(1), f.const(0)))
    s, node = f.block('clone', args('s', 'node'))
    valid = f.call('rankn_clone_ad_copy_structure', s, node)
    f.branch(f.op('compare.eq', valid, f.const(1)), 'parent', [s, node], 'zero', [])
    s, node = f.block('parent', args('s', 'node'))
    parent = f.load(s, f.call('dptr', s, node), 48)
    f.jump('loop', [s, parent])
    dsl.result(f, 'one', 1); dsl.result(f, 'zero', 0); add(f)

    f = Function('target_valid', args('s', 'node')); s, node = f.start
    f.ret(f.call('rankn_clone_ad_copy_valid', s, node)); add(f)

    # Preserve the complete original admission/seed/shape/finite prefix. The
    # successful tail now captures each clone and accumulates the leaf once.
    # Views use original retained-chain VJP after a native canonical seed copy.
    f = Function('backward_tail', [])
    f.lines, f.labels, f.edges, f.count = [], {}, [], 50
    s, node, seed = f.block('parent', args('s', 'node', 'seed'))
    begin = f.call('getw', s, f.const(8))
    f.jump('capture_loop', [s, node, seed, begin])
    s, node, seed, begin = f.block('capture_loop', args('s', 'node', 'seed', 'begin'))
    capture = f.call('cloneretain2611_capture', s, node, seed)
    f.branch(f.op('compare.eq', capture, f.const(1)), 'ancestor', [s, node, seed, begin], 'zero', [])
    s, node, seed, begin = f.block('ancestor', args('s', 'node', 'seed', 'begin'))
    parent = f.load(s, f.call('dptr', s, node), 48)
    parent_op = f.load(s, f.call('dptr', s, parent), 40)
    f.branch(f.op('compare.eq', parent_op, f.const(17)), 'capture_loop', [s, parent, seed, begin],
             'terminal', [s, parent, seed, begin])
    s, parent, seed, begin = f.block('terminal', args('s', 'parent', 'seed', 'begin'))
    leaf = f.call('strided60015_leaf_valid', s, parent)
    f.branch(f.op('compare.eq', leaf, f.const(1)), 'identity', [s, parent, seed, begin],
             'view', [s, parent, seed, begin])
    s, parent, seed, begin = f.block('identity', args('s', 'parent', 'seed', 'begin'))
    contribution = f.call('rankn_clone_ad_identity_gradient', s, parent, seed)
    f.jump('accumulate', [s, parent, contribution, begin])
    s, parent, seed, begin = f.block('view', args('s', 'parent', 'seed', 'begin'))
    view = f.call('stridedretain60025_readonly_view_valid', s, parent)
    f.branch(f.op('compare.eq', view, f.const(1)), 'view_allocate', [s, parent, seed, begin], 'corrupt', [s])
    s, parent, seed, begin = f.block('view_allocate', args('s', 'parent', 'seed', 'begin'))
    canonical = f.call('stridedretain60025_gradient_allocate', s, parent)
    f.branch(f.op('compare.ne', canonical, f.const(0)), 'view_fill', [s, parent, seed, begin, canonical], 'zero', [])
    s, parent, seed, begin, canonical = f.block('view_fill', args('s', 'parent', 'seed', 'begin', 'canonical'))
    filled = f.call('stridedretain60025_gradient_fill', s, seed, f.const(0), canonical)
    f.branch(f.op('compare.eq', filled, f.const(1)), 'view_contribution', [s, parent, begin, canonical], 'zero', [])
    s, parent, begin, canonical = f.block('view_contribution', args('s', 'parent', 'begin', 'canonical'))
    root = f.load(s, f.call('dptr', s, parent), 640)
    contribution = f.call('stridedretain60025_chain_contribution', s, parent, canonical)
    f.jump('accumulate', [s, root, contribution, begin])
    s, root, contribution, begin = f.block('accumulate', args('s', 'root', 'contribution', 'begin'))
    f.branch(f.op('compare.ne', contribution, f.const(0)), 'bind', [s, root, contribution, begin], 'zero', [])
    s, root, contribution, begin = f.block('bind', args('s', 'root', 'contribution', 'begin'))
    bound = f.call('strided60015_accumulate', s, root, contribution)
    f.branch(f.op('compare.eq', bound, f.const(1)), 'finish', [s, begin], 'zero', [])
    s, begin = f.block('finish', args('s', 'begin'))
    f.ret(f.call('finish_command', s, begin))
    dsl.result(f, 'zero', 0); dsl.error(f); dsl.error(f, 'shape', 2); dsl.error(f, 'corrupt', 9)
    for label, count in f.edges:
        need(f.labels.get(label) == count, 'all new native tail block arguments')
    new_tail = '\n'.join(f.lines) + '\nend\n'
    old_tail = original['rankn_clone_ad_backward'].split('block parent(', 1)[1]
    clone('rankn_clone_ad_backward', 'backward', [('block parent(' + old_tail, new_tail, 1)])
    prefix_old = original['rankn_clone_ad_backward'].split('block parent(', 1)[0]
    prefix_new = bodies[PREFIX + 'backward'].split('block parent(', 1)[0]
    need(prefix_new.replace('fn ' + PREFIX + 'backward(', 'fn rankn_clone_ad_backward(', 1) == prefix_old,
         'entire original backward admission seed shape and finite blocks unchanged')

    generated = ''.join(bodies.values())
    calls = set(re.findall(r'"function":"([^"]+)"', generated))
    need(calls <= set(original) | set(bodies) | set(ALIASES.values()), 'all native direct dependencies bound')
    need(len(bodies) == FUNCTIONS - PARENT_FUNCTIONS == 5 and DSL.read_bytes() == raw_dsl,
         'all five native additions and unchanged emission primitives')
    report = dict(schema='heptatorch.rankn-clone-chain.native-emission.v1',
        status='SOURCE_ONLY_NATIVE_CLONE_CHAIN_WITH_COMPLETE_PARENT_IDENTITIES',
        parent=identity(parent_raw), parent_functions=PARENT_FUNCTIONS, functions=FUNCTIONS,
        kernels=identity(generated), emitted_functions={k: identity(v) for k, v in bodies.items()},
        complete_function_inverses=inverses, wrappers=WRAPPERS, aliases=ALIASES,
        original_hia_dsl=identity(raw_dsl), dtype_ids=[0], ranks=[5, 64], create_graph=False,
        iterative_clone_ancestor_admission=True, strict_descending_parent_and_incarnation=True,
        exact_incoming_graph_reference_census=True, old_leaf_only_edge_counter_zero_preserved=True,
        complete_backward_admission_seed_shape_finite_prefix_unchanged=True,
        native_each_clone_retained_capture_once=True, native_leaf_accumulation_once=True,
        native_view_seed_canonicalization=True, original_view_edge_math_unchanged=True,
        existing_clone_and_retained_protocols_preserved=True, new_opcodes=[],
        old_leaf_gradient_math_unchanged=True, native_retained_gradient_copy_and_out_of_place_sum=True,
        no_new_descriptor_words=True, native_executed=False, torch_executed=False,
        runtime_qualified=False, full_pytorch_rewrite_complete=False)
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

