#!/usr/bin/env python3
"""Compose complete frozen typed kernels into common2712 and invert every parent byte."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
HELPER = HERE.parent / 'typed_clone_v4' / 'basis-source-checker.py'
HELPER_SHA = '9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7'


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def need(value, rule):
    if not value:
        raise ValueError(rule)


def compose(parent, expected_parent_sha256='5dacf7e4e8d4b70ff6e24c5993843a4373c2f89d631fab194f2b2261c0559026'):
    need(expected_parent_sha256 == '5dacf7e4e8d4b70ff6e24c5993843a4373c2f89d631fab194f2b2261c0559026',
         'the common2712 parent identity cannot be overridden')
    if hashlib.sha256(HELPER.read_bytes()).hexdigest() != HELPER_SHA:
        raise ValueError('whole original source checker')
    h = load(HELPER, 'typed_clone_whole_source_checker')
    inputs = {}

    def capture(path):
        path = Path(path).resolve(strict=True)
        raw = h.read(path)
        pin = dict(bytes=len(raw), sha256=h.sha(raw))
        h.need(inputs.setdefault(str(path), pin) == pin, 'stable complete original source input')
        return raw

    original = capture(parent)
    for path in (HELPER, Path(__file__), HERE / 'bridge.py', HERE / 'source-derivation.json'):
        capture(path)
    bridge = load(HERE / 'bridge.py', 'typed_clone_common2712_bridge')
    e, kernels, bridge_report = bridge.admit(original, capture)
    emission = bridge_report['donor_emission']
    derivation = json.loads(capture(HERE / 'source-derivation.json'))
    inverse_compose = capture(Path(__file__)).decode()
    for edit in reversed(derivation['edits']):
        h.need(inverse_compose.count(edit['after']) == edit['count'], 'whole integration composer inverse count')
        inverse_compose = inverse_compose.replace(edit['after'], edit['before'])
    h.need(inverse_compose.encode() == capture(bridge.DONOR / 'compose.py'),
           'entire original typed source composer recovered without omitting any predicate')
    before, authored = h.functions(original), h.functions(kernels)
    h.need(len(before) == 2712 and len(authored) == 38,
           'entire2712 parent and all38 integrated typed native functions')
    h.need(not set(before) & set(authored) and e.PREFIX.encode() not in original,
           'new native namespace absent from entire original source')
    h.need(kernels == b''.join(authored.values()), 'complete authored source consists of declared functions')
    source, replacements, aliases = original, {}, {}
    for name, wrapper in e.WRAPPERS.items():
        fallback = e.ALIASES[name]
        aliases[fallback] = h.once(before[name], ('fn ' + name + '(').encode(), ('fn ' + fallback + '(').encode())
        replacements[name] = h.once(authored[wrapper], ('fn ' + wrapper + '(').encode(), ('fn ' + name + '(').encode())
        h.need(h.once(aliases[fallback], ('fn ' + fallback + '(').encode(), ('fn ' + name + '(').encode()) == before[name],
               'every whole modified original function preserved under an exact alias')
        source = h.once(source, before[name], replacements[name])
    additions = {name: body for name, body in authored.items() if name not in e.WRAPPERS.values()}
    additions.update(aliases)
    suffix = b''.join(additions.values())
    source += suffix
    after = h.functions(source)
    h.need(len(after) == 2750 and set(after) == set(before) | set(additions),
           'entire2750 native function census')
    h.need({name for name in before if before[name] != after[name]} == set(e.WRAPPERS),
           'all2697 other original functions remain byte-identical')
    inverse = source[:-len(suffix)]
    for name in reversed(e.WRAPPERS):
        inverse = h.once(inverse, replacements[name], before[name])
    h.need(inverse == original, 'every original2712 byte recovered by full inverse')
    h.need(h.external(before) == h.external(after), 'all original external machine dependencies preserved')
    for name, body in {**additions, **replacements}.items():
        h.check_function(name, body)
        h.need(all(m[1].decode() in after for m in h.CALL.finditer(body)), 'all native direct callees bound')
        edges = {}
        for block in re.split(rb'(?=^block )', body, flags=re.M)[1:]:
            label = re.match(rb'block (\w+)\(', block)[1]
            edges[label] = {target for line in block.splitlines() if line.startswith((b'  jump ', b'  branch '))
                            for target in re.findall(rb'(\w+)\([^()]*\)', line)}
        pending, visited = [re.search(rb'entry\((\w+)\)', body)[1]], set()
        while pending:
            label = pending.pop()
            if label not in visited:
                visited.add(label)
                pending.extend(edges[label])
        h.need(visited == set(edges), ('all native blocks reachable', name, sorted(set(edges) - visited)))
    ordered, active = set(), []

    def visit(name):
        if name in active:
            raise ValueError(('native direct-call cycle', active[active.index(name):] + [name]))
        if name in ordered or name not in after:
            return
        active.append(name)
        for m in h.CALL.finditer(after[name]):
            visit(m[1].decode())
        active.pop()
        ordered.add(name)

    for name in after:
        visit(name)
    h.need(len(ordered) == len(after), 'entire native direct-call graph is acyclic')
    dependencies, pending, external = set(), list(additions) + list(replacements), set()
    while pending:
        name = pending.pop()
        for m in h.CALL.finditer(after[name]):
            callee = m[1].decode()
            if callee not in after:
                h.need(callee in h.external(before), 'only exact inherited machine dependencies')
                external.add(callee)
            elif callee not in dependencies:
                dependencies.add(callee)
                pending.append(callee)
    unchanged = ['rankn_clone_ad_make', 'rankn_clone_ad_allocate', 'rankn_clone_common_fill',
        'rankn_clone_common_store', 'rankn_clone_ad_identity_gradient', 'rankn_clone_ad_identity_fill',
        'typed_autograd217_accumulate', 'typed_autograd217_gradient_valid', 'typed_autograd217_binding_valid',
        'typed_autograd217_grad_get', 'rankn_half_arithmetic_fill', 'tb220_clear_grad',
        'u1542_rankn_adview_geometry_valid', 'rankn_previous_public_node', 'rankn_previous_private_tensor',
        'rankn_clone_ad_drop', 'graph_node_release', 'graph_release_edge',
        'tensor_row_release', 'dtype_original_graph_node_release', 'tb221_graph_node_release_ordered',
        'strided60015_header', 'strided60015_accumulate', 'cloneretain2611_capture']
    h.need(all(after[name] == before[name] for name in unchanged), 'all declared full original math and lifetime bodies unchanged')
    guards, pending = set(), [e.PREFIX + name for name in (
        'header', 'copy_structure', 'source_valid', 'copy_valid', 'leaf_valid', 'leaf_census', 'owner_census')] + ['private_tensor', 'typed_autograd217_gradient_valid']
    forbidden = {'terror', 'putw', 'put4', 'so_uput', 'memory_fill', 'bump_version',
                 'tensor_row_release', 'gradient_unbind', 'graph_node_release', 'hold_release'}
    while pending:
        name = pending.pop()
        if name in guards:
            continue
        guards.add(name)
        h.need(name not in forbidden, ('full typed structural closure remains read-only', name))
        pending.extend(m[1].decode() for m in h.CALL.finditer(after[name]) if m[1].decode() in after)
    for path, pin in inputs.items():
        raw = h.read(path)
        h.need(pin == dict(bytes=len(raw), sha256=h.sha(raw)), 'all whole source inputs unchanged')
    report = dict(schema='heptatorch.typed-clone.common2712-source.v1', status='PASS_COMPLETE_SOURCE_INVERSE',
        parent=dict(bytes=len(original), sha256=h.sha(original)), source=dict(bytes=len(source), sha256=h.sha(source)),
        parent_functions=2712, functions=2750, complete_parent_inverse=True,
        changed_parent_functions=list(e.WRAPPERS), unchanged_parent_functions=2697,
        added_functions=list(additions), complete_alias_inverses=True, emission=emission, inputs=inputs, bridge=bridge_report,
        complete_transitive_dependency_identities={n: dict(bytes=len(after[n]), sha256=h.sha(after[n])) for n in sorted(dependencies)},
        unchanged_external_dependencies=sorted(external), new_external_dependencies=[],
        whole_original_functions_unchanged=unchanged, readonly_structure_dependency_names=sorted(guards),
        complete_readonly_structure_closure=True, new_opcodes=[], existing_protocol_numbers_unchanged=True,
        dtype_ids=[5, 6], ranks=[5, 64], maximum_leaf_elements=256, create_graph=False,
        no_new_descriptor_words=True, exact_live_graph_edge_census=True, exact_storage_and_version_census=True,
        intermediate_retained_gradients_admitted=True, clone_of_view_admitted=False,
        complete_clone_ancestry=True, native_leaf_accumulation_once=True,
        native_executed=False, torch_executed=False, runtime_qualified=False,
        parent_runtime_qualification_transferred=False, full_pytorch_rewrite_complete=False)
    return source, report


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--parent', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    options = parser.parse_args()
    source, report = compose(options.parent)
    options.output.mkdir(parents=True, exist_ok=False)
    (options.output / 'aggregate.hepta').write_bytes(source)
    (options.output / 'source-admission.json').write_text(json.dumps(report, sort_keys=True, indent=2) + '\n')
    print(json.dumps({k: report[k] for k in ('status', 'functions', 'source', 'complete_parent_inverse')}, sort_keys=True))


if __name__ == '__main__':
    main()
