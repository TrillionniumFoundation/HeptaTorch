#!/usr/bin/env python3
"""Retire the native view seed and preserve an exactly validated live clone row."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
PARENT_SHA256 = '5462728450f13f7a12ba596a58953d9367985d9140b337f3479c39998ac1cc13'
PARENT_FUNCTIONS = 2667
FUNCTIONS = 2670
PREFIX = 'clonelifetime2667_'
DSL = HERE / 'basis-hia-dsl.py'
DSL_SHA256 = '22d882f38c00fed7d62746eb9d5c7f59826d900a4ba9f0cd84e7d7998a7c1e77'
FUNCTION = re.compile(r'^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n', re.M)
WRAPPERS = {
    'rankn_clone_ad_backward': PREFIX + 'backward',
    'graph_collect_since': PREFIX + 'collect_since',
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
    need(identity(parent_raw)['sha256'] == PARENT_SHA256, 'entire exact frozen2667 source')
    source = parent_raw.decode()
    matches = list(FUNCTION.finditer(source))
    original = {match[1]: match[0] for match in matches}
    need(len(matches) == len(original) == PARENT_FUNCTIONS and PREFIX not in source,
         'all complete2667 function bodies and absent lifetime namespace')
    raw_dsl = DSL.read_bytes()
    need(identity(raw_dsl)['sha256'] == DSL_SHA256, 'entire fixed HIA construction primitives')
    spec = importlib.util.spec_from_file_location('clone_lifetime_frozen_hia_dsl', DSL)
    dsl = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(dsl)
    bodies, inverses = {}, []

    def clone(name, changes):
        before = original[name]
        emitted = WRAPPERS[name]
        after = before
        edits = []
        for left, right, count in [('fn ' + name + '(', 'fn ' + emitted + '(', 1), *changes]:
            need(after.count(left) == count and right not in after and left != right,
                 ('whole counted native lifetime edit', name, left, after.count(left), count))
            after = after.replace(left, right)
            edits.append(dict(before=left, after=right, count=count))
        inverse = after
        for edit in reversed(edits):
            need(inverse.count(edit['after']) == edit['count'], 'whole native inverse cardinality')
            inverse = inverse.replace(edit['after'], edit['before'])
        need(inverse == before and emitted not in bodies, 'every original native function byte recovered')
        bodies[emitted] = after
        inverses.append(dict(original_name=name, emitted_name=emitted,
                             original=identity(before), emitted=identity(after),
                             edits=edits, complete_original_inverse=True))

    # The existing retained-view contribution borrows its external seed. Here
    # that seed is a new private canonical copy, so relinquish its temporary
    # protocol owner after its last read. Existing finish_command performs GC.
    before = '  jump accumulate(view_contribution_s,v83,v84,view_contribution_begin)\n'
    after = (
        '  lifetime_seed_descriptor:u64 = call(view_contribution_s,view_contribution_canonical) {"function":"dptr"}\n'
        '  lifetime_seed_public_offset:u64 = const() {"value":200}\n'
        '  lifetime_seed_public_address:u64 = int.add.wrap(lifetime_seed_descriptor,lifetime_seed_public_offset)\n'
        '  lifetime_seed_retired:u64 = const() {"value":0}\n'
        '  lifetime_seed_write:u64 = call(view_contribution_s,lifetime_seed_public_address,lifetime_seed_retired) {"function":"putw"}\n'
        + before)
    clone('rankn_clone_ad_backward', [(before, after, 1)])
    clone('graph_collect_since', [
        ('"function":"tensor_row_release"', '"function":"' + PREFIX + 'gc_tensor_row_release"', 2),
    ])

    class Function(dsl.Function):
        def __init__(self, suffix, arguments):
            super().__init__(suffix, arguments)
            self.name = PREFIX + suffix

    # Called only at the two existing collector release sites. Every other
    # tensor_row_release caller, and every nonclone here, retains its old path.
    # A raw op tag or positive reference count alone never grants retention.
    f = Function('gc_tensor_row_release', dsl.args('s', 'node'))
    s, node = f.start
    family = f.call('ua_family', s)
    legacy = f.op('bool.or', f.op('compare.eq', family, f.const(217)),
                  f.op('compare.eq', family, f.const(220)))
    f.branch(legacy, 'previous', [s, node], 'bounded', [s, node])
    s, node = f.block('bounded', dsl.args('s', 'node'))
    limit = f.call('getw', s, f.const(8))
    bounded = f.op('bool.and', f.op('compare.gt', node, f.const(0)),
                   f.op('compare.lt', node, limit))
    f.branch(bounded, 'classify', [s, node], 'previous', [s, node])
    s, node = f.block('classify', dsl.args('s', 'node'))
    descriptor = f.call('dptr', s, node)
    rank = f.load(s, descriptor, 0)
    conditions = [
        f.op('compare.ge', rank, f.const(5)),
        f.op('compare.le', rank, f.const(64)),
        f.op('compare.eq', f.load(s, descriptor, 40), f.const(17)),
        f.op('compare.eq', f.load(s, descriptor, 32), f.const(1)),
        f.op('compare.eq', f.load(s, descriptor, 576), f.const(0)),
        f.op('compare.eq', f.load(s, descriptor, 240), f.const(1)),
        f.op('compare.eq', f.load(s, descriptor, 304), f.const(1)),
        f.op('compare.eq', f.load(s, descriptor, 200), f.const(0)),
        f.op('compare.gt', f.load(s, descriptor, 208), f.const(0)),
    ]
    selected = conditions[0]
    for condition in conditions[1:]:
        selected = f.op('bool.and', selected, condition)
    f.branch(selected, 'validate', [s, node], 'previous', [s, node])
    s, node = f.block('validate', dsl.args('s', 'node'))
    complete = f.call('rankn_clone_ad_copy_valid', s, node)
    f.branch(f.op('compare.eq', complete, f.const(1)), 'incoming', [s, node], 'corrupt', [s])
    s, node = f.block('incoming', dsl.args('s', 'node'))
    census = f.call('stridedchain2414_incoming_valid', s, node)
    f.branch(f.op('compare.eq', census, f.const(1)), 'one', [], 'corrupt', [s])
    s, node = f.block('previous', dsl.args('s', 'node'))
    f.ret(f.call('tensor_row_release', s, node))
    dsl.result(f, 'one', 1)
    dsl.error(f, 'corrupt', 9)
    bodies[f.name] = f.done()

    generated = ''.join(bodies.values())
    calls = set(re.findall(r'"function":"([^"]+)"', generated))
    need(calls <= set(original) | set(bodies) | set(ALIASES.values()), 'all native lifetime dependencies bound')
    need(len(bodies) == FUNCTIONS - PARENT_FUNCTIONS == 3 and DSL.read_bytes() == raw_dsl,
         'all three complete additions and unchanged HIA primitives')
    report = dict(schema='heptatorch.rankn-clone-chain-lifetime.native-emission.v1',
        status='SOURCE_ONLY_NATIVE_CLONE_LIFETIME_WITH_COMPLETE_PARENT_IDENTITIES',
        parent=identity(parent_raw), parent_functions=PARENT_FUNCTIONS, functions=FUNCTIONS,
        kernels=identity(generated), emitted_functions={name: identity(body) for name, body in bodies.items()},
        complete_function_inverses=inverses, wrappers=WRAPPERS, aliases=ALIASES,
        original_hia_dsl=identity(raw_dsl), dtype_ids=[0], ranks=[5, 64], create_graph=False,
        collector_only_two_existing_row_release_sites=True,
        collector_clone_retention_requires_complete_copy_valid=True,
        collector_clone_retention_requires_exact_incoming_census=True,
        nonclone_collector_and_all_direct_row_release_calls_unchanged=True,
        canonical_seed_retired_only_after_last_native_contribution_read=True,
        existing_view_gradient_math_and_leaf_accumulation_unchanged=True,
        original_backward_admission_seed_shape_finite_blocks_unchanged=True,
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
