#!/usr/bin/env python3
"""Bind the complete frozen typed clone kernels to the exact common2712 image.

The donor kernels are used as complete HIA bodies. They are not regenerated
against a different parent and no donor runtime qualification is transferred.
Every donor clone is inverted to its complete original body; every direct
dependency is compared with the current image. The one deliberate difference
is the current overlap-aware backward dispatcher, preserved by the composer.
"""
import hashlib
import importlib.util
import json
from pathlib import Path
import re
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
DONOR = HERE.parent / 'typed_clone_v4'
PARENT = dict(bytes=8929615, sha256='5dacf7e4e8d4b70ff6e24c5993843a4373c2f89d631fab194f2b2261c0559026')
DONOR_INPUTS = {
    'emit.py': (24594, 'f765caf4fe4d1777b5260e8bd040e25b1814edf6ec2e704616d315fafe3eadc1'),
    'emission.json': (24791, '51d1ed5f486f48e2dc9b93a2db9be9d6f90c45a9d96e0a1093042bdeaa5af479'),
    'compose.py': (9471, '86b8a265946d80bb32b24e66807f1fe363f7dc523d9db2736776b6a209be24aa'),
    'basis-hia-dsl.py': (50301, '22d882f38c00fed7d62746eb9d5c7f59826d900a4ba9f0cd84e7d7998a7c1e77'),
    'basis-source-checker.py': (9493, '9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7'),
    'kernels.hepta': (91349, 'a739b05879e83ebc140f4c9ea4972f9028cd133a6f394c8cf3903dc19ba90b75'),
}
CURRENT_BACKWARD = dict(bytes=4405, sha256='2e32a8629004d4b0d2951ffec4a482b109fb7ecf1df4a47da7da720f391cdc5b')
DONOR_BACKWARD = dict(bytes=2426, sha256='dd927646ec6267b6fa359e20224c31ac8227f09d52349bed594bebe0da93d959')
FUNCTION = re.compile(rb'^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n', re.M)
CALL = re.compile(rb'"function":"([A-Za-z_][A-Za-z0-9_]*)"')


def need(value, rule):
    if not value:
        raise ValueError(rule)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def functions(raw):
    matches = list(FUNCTION.finditer(raw))
    result = {m[1].decode(): m[0] for m in matches}
    need(len(result) == len(matches), 'unique complete function definitions')
    return result


def read_donor(capture):
    raw = {}
    for name, (size, digest) in DONOR_INPUTS.items():
        raw[name] = capture(DONOR / name)
        need(identity(raw[name]) == dict(bytes=size, sha256=digest), ('entire frozen donor input', name))
    return raw


def load_emitter():
    spec = importlib.util.spec_from_file_location('typed_clone_frozen_donor_emitter', DONOR / 'emit.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def admit(parent, capture):
    need(identity(parent) == PARENT, 'entire fixed common2712 parent')
    donor = read_donor(capture)
    e = load_emitter()
    emission = json.loads(donor['emission.json'])
    kernels = donor['kernels.hepta']
    before, authored = functions(parent), functions(kernels)
    need(len(before) == 2712 and len(authored) == emission['functions'] == 36,
         'complete common and donor function censuses')
    need(emission['parent'] == dict(bytes=8951677, sha256=e.PARENT_SHA256), 'original donor lineage remains explicit')
    need(emission['parent_functions'] == e.PARENT_FUNCTIONS == 2696 and emission['successor_functions'] == 2732,
         'original donor census remains unchanged')
    need(emission['source'] == identity(kernels), 'whole frozen native kernel source')
    need(kernels == b''.join(authored.values()), 'all complete donor kernel source belongs to functions')
    need(len(e.WRAPPERS) == len(e.ALIASES) == 15 and len(set(e.WRAPPERS.values())) == 15,
         'all original donor wrappers and aliases')
    need(set(e.WRAPPERS) - set(before) == {'clonelifetime2667_gc_tensor_row_release'}
         and set(e.WRAPPERS.values()) <= set(authored), 'exact reviewed collector lineage difference')
    need(not set(before) & set(authored) and e.PREFIX.encode() not in parent, 'new namespace in entire current image')
    inverse_rows = []
    seen_original, seen_emitted = set(), set()
    for row in emission['complete_clone_inverses']:
        name, emitted = row['original_name'], row['emitted_name']
        need(name not in seen_original and emitted not in seen_emitted, 'unique complete donor clone inverses')
        seen_original.add(name)
        seen_emitted.add(emitted)
        raw = authored[emitted]
        need(identity(raw) == row['emitted'], ('complete emitted clone identity', emitted))
        inverse = raw
        for edit in reversed(row['edits']):
            left, right, count = edit['before'].encode(), edit['after'].encode(), edit['count']
            need(left != right and count > 0 and inverse.count(right) == count,
                 ('whole counted donor clone inverse', emitted))
            inverse = inverse.replace(right, left)
        need(identity(inverse) == row['original'], ('entire original donor clone recovered', name))
        need(list(functions(inverse)) == [name], 'whole inverse is the original complete function')
        forward = inverse
        for edit in row['edits']:
            left, right, count = edit['before'].encode(), edit['after'].encode(), edit['count']
            need(forward.count(left) == count and right not in forward, 'entire counted donor clone forward transform')
            forward = forward.replace(left, right)
        need(forward == raw, 'entire donor clone roundtrip')
        inverse_rows.append(dict(original_name=name, emitted_name=emitted,
                                 donor_original=identity(inverse), emitted=identity(raw),
                                 current=identity(before[name]) if name in before else None,
                                 donor_source_equals_current=(before.get(name) == inverse),
                                 complete_original_inverse=True, complete_forward_roundtrip=True))
    need(len(inverse_rows) == 15, 'all fifteen complete donor clones inverted')
    used = {m[1].decode() for body in authored.values() for m in CALL.finditer(body)}
    donor_original_calls = used - set(authored) - set(e.ALIASES.values())
    need(donor_original_calls == set(emission['dependencies']), 'all complete direct inherited dependencies accounted for')
    changed, same = [], []
    for name, pin in emission['dependencies'].items():
        need(name in before, ('all current direct native dependencies bound', name))
        current = identity(before[name])
        if current != pin:
            need(name == 'rankn_clone_ad_backward' and pin == DONOR_BACKWARD and current == CURRENT_BACKWARD,
                 ('only reviewed overlap-aware common dispatcher may differ', name))
            changed.append(dict(name=name, donor=pin, current=current, current_whole_body_preserved=True))
        else:
            same.append(name)
    need(len(same) == 52 and len(changed) == 1, 'all fifty-three full dependency comparisons')

    # Integrate the complete kernels through the actual common entry points.
    # Collector admission is used only at the two existing graph collector
    # release sites. Direct tensor_row_release callers keep their full original
    # semantics, including current F64 lifetime admission.
    bodies, edits, rebuilt = dict(authored), [], []

    def rename(body, old, new):
        left, right = ('fn ' + old + '(').encode(), ('fn ' + new + '(').encode()
        need(body.count(left) == 1 and right not in body, 'whole function declaration rename')
        return body.replace(left, right)

    def edit(name, old, new, count=1):
        left, right = ('"function":"' + old + '"').encode(), ('"function":"' + new + '"').encode()
        raw = bodies[name]
        need(left != right and raw.count(left) == count and right not in raw,
             ('whole counted integration call edit', name, old, count))
        bodies[name] = raw.replace(left, right)
        need(bodies[name].count(right) == count and bodies[name].replace(right, left) == raw,
             'whole integration call inverse')
        edits.append(dict(function=name, before=left.decode(), after=right.decode(), count=count,
                          original=identity(raw), integrated=identity(bodies[name]), whole_inverse=True))

    def from_current(name, helper):
        bodies[helper] = rename(before[name], name, helper)
        need(rename(bodies[helper], helper, name) == before[name], 'entire current function recovered')
        rebuilt.append(dict(original_name=name, helper=helper, original=identity(before[name]),
                            renamed=identity(bodies[helper]), complete_original_inverse=True))

    prefix = e.PREFIX
    edit(prefix + 'collector_dispatch', e.ALIASES['clonelifetime2667_gc_tensor_row_release'], 'tensor_row_release')
    collector = prefix + 'graph_collect_dispatch'
    from_current('graph_collect_since', collector)
    edit(collector, 'tensor_row_release', prefix + 'collector_dispatch', 2)

    # Common2712 has overlap-aware F32 leaf lookup and gradient publication.
    # Derive the public command from that full body before adding typed leaves.
    command = prefix + 'command_dispatch'
    from_current('rankn_clone_ad_command', command)
    edit(command, 'cloneoverlap_leaf_actions_valid', prefix + 'command_leaf_valid')
    edit(command, 'cloneoverlap_grad_get', prefix + 'command_grad_get')
    edit(prefix + 'command_leaf_valid', 'strided60015_leaf_valid', 'cloneoverlap_leaf_actions_valid')
    edit(prefix + 'command_grad_get', 'strided60015_grad_get', 'cloneoverlap_grad_get')
    edit(prefix + 'f32_retained_dispatch', e.ALIASES['rankn_clone_ad_copy_valid'],
         e.ALIASES['cloneretain2611_clone_target_valid'])

    retained_leaf = prefix + 'retained_leaf_valid'
    bodies[retained_leaf] = rename(bodies[prefix + 'command_leaf_valid'], prefix + 'command_leaf_valid', retained_leaf)
    edit(retained_leaf, 'cloneoverlap_leaf_actions_valid', 'retainedlayout_leaf_valid')
    retained = prefix + 'retained_enable_dispatch'
    from_current('stridedretain60025_retain', retained)
    edit(retained, 'retainedlayout_leaf_valid', retained_leaf)

    wrappers = {('graph_collect_since' if name == 'clonelifetime2667_gc_tensor_row_release' else name):
                (collector if name == 'clonelifetime2667_gc_tensor_row_release' else helper)
                for name, helper in e.WRAPPERS.items()}
    aliases = {name: prefix + 'previous_' + name for name in wrappers}
    need(len(bodies) == 38 and len(wrappers) == len(aliases) == 15, 'all complete integrated native functions')
    need(set(wrappers) <= set(before) and set(wrappers.values()) <= set(bodies), 'all actual common wrapper entry points')
    need(all(b'clonelifetime2667_' not in body for body in bodies.values()), 'donor-only collector dependency eliminated')
    integrated = b''.join(bodies.values())
    integrated_emitter = SimpleNamespace(PREFIX=prefix, WRAPPERS=wrappers, ALIASES=aliases)
    report = dict(status='PASS_COMPLETE_FROZEN_TYPED_KERNEL_BRIDGE_TO_COMMON2712_SOURCE_ONLY',
                  common_parent=PARENT, donor_emission=emission,
                  complete_donor_clone_inverses=inverse_rows,
                  unchanged_direct_dependencies=sorted(same), changed_direct_dependencies=changed,
                  frozen_donor_inputs_unchanged=True, donor_parent_not_substituted=True,
                  integration_edits=edits, complete_current_function_inverses=rebuilt,
                  integrated_kernels=identity(integrated), integrated_functions=38,
                  collector_only_two_existing_row_release_sites=True,
                  direct_tensor_row_release_body_and_callers_unchanged=True,
                  current_overlap_command_and_retained_predicates_preserved=True,
                  native_executed=False, Torch_executed=False,
                  runtime_qualified=False, donor_runtime_qualification_transferred=False)
    return integrated_emitter, integrated, report
