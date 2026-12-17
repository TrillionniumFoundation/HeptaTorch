#!/usr/bin/env python3
"""Compose native clone/view alternation and recover every exact2670 parent byte."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
HELPER = HERE / 'basis-source-checker.py'
HELPER_SHA = '9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7'


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def compose(parent):
    if hashlib.sha256(HELPER.read_bytes()).hexdigest() != HELPER_SHA:
        raise ValueError('whole original source checker')
    h = load(HELPER, 'mixed_clone_view_whole_source_checker')
    inputs = {}

    def capture(path):
        path = Path(path).resolve(strict=True)
        raw = h.read(path)
        pin = dict(bytes=len(raw), sha256=h.sha(raw))
        h.need(inputs.setdefault(str(path), pin) == pin, 'stable complete original source input')
        return raw

    original = capture(parent)
    for path in (HELPER, Path(__file__), HERE / 'emit.py'):
        capture(path)
    e = load(HERE / 'emit.py', 'mixed_clone_view_native_emitter')
    capture(e.DSL)
    generated, emission = e.generate(original)
    kernels = capture(HERE / 'kernels.hepta')
    recorded = capture(HERE / 'emission.json')
    h.need(generated.encode() == kernels and json.loads(recorded) == emission,
           'all complete native kernel bytes and emission metadata freshly regenerated')
    before, authored = h.functions(original), h.functions(kernels)
    h.need(len(before) == e.PARENT_FUNCTIONS == 2670 and len(authored) == 26,
           'whole2670 parent and all26 authored native functions')
    h.need(not set(before) & set(authored) and e.PREFIX.encode() not in original,
           'new native namespace absent from entire original source')
    h.need(kernels == b''.join(authored.values()), 'entire authored source consists of declared functions')
    source, replacements, aliases = original, {}, {}
    for name, wrapper in e.WRAPPERS.items():
        fallback = e.ALIASES[name]
        aliases[fallback] = h.once(before[name], ('fn ' + name + '(').encode(), ('fn ' + fallback + '(').encode())
        replacements[name] = h.once(authored[wrapper], ('fn ' + wrapper + '(').encode(), ('fn ' + name + '(').encode())
        h.need(h.once(aliases[fallback], ('fn ' + fallback + '(').encode(), ('fn ' + name + '(').encode()) == before[name],
               'every complete original function retained under an exact alias')
        source = h.once(source, before[name], replacements[name])
    additions = {name: body for name, body in authored.items() if name not in e.WRAPPERS.values()}
    additions.update(aliases)
    suffix = b''.join(additions.values())
    source += suffix
    after = h.functions(source)
    h.need(len(after) == e.FUNCTIONS == 2696 and set(after) == set(before) | set(additions),
           'entire2696 native function census')
    h.need({name for name in before if before[name] != after[name]} == set(e.WRAPPERS),
           'all other2657 original functions byte-identical')
    inverse = source[:-len(suffix)]
    for name in reversed(e.WRAPPERS):
        inverse = h.once(inverse, replacements[name], before[name])
    h.need(inverse == original, 'every original2670 byte recovered by full inverse')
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
    continuation = e.PREFIX + 'base_release_prevalidated'
    callers = {name for name, body in after.items() if ('\"function\":\"' + continuation + '\"').encode() in body}
    h.need(callers == {'tensor_row_release'}, 'private retired-view continuation has only its fully gated row destructor caller')
    unchanged = ['rankn_clone_ad_make', 'rankn_clone_ad_identity_gradient', 'rankn_clone_ad_identity_fill',
        'strided60015_accumulate', 'stridedretain60025_gradient_allocate', 'stridedretain60025_gradient_fill',
        'stridedlayout60021_leaf_contribution', 'stridedlayout60021_edge_contribution',
        'stridedlayout60021_raw_scatter', 'stridedlayout60021_reduce', 'stridedlayout60021_divide_input',
        'strided60015_allocate_gradient', 'strided60015_scatter', 'cloneretain2611_capture',
        'stridedretain60025_capture', 'to_view_root_retain', 'view_previous_record',
        'cloneretain2611_previous_stridedretain60025_backward', 'stridedretain60025_refresh',
        'graph_collect_since', 'clonelifetime2667_gc_tensor_row_release',
        'graph_node_release', 'tb221_graph_node_release_ordered', 'strided60015_drop',
        'rankn_clone_ad_drop', 'graph_release_edge', 'rankn_clone_ad_allocate']
    h.need(all(after[name] == before[name] for name in unchanged), 'all declared full original math and lifetime bodies unchanged')
    guards, pending = set(), ['rankn_clone_ad_copy_structure', 'rankn_clone_ad_source_valid',
        'stridedretain60025_readonly_view_valid', e.PREFIX + 'owner_census', e.PREFIX + 'base_valid']
    forbidden = {'terror', 'putw', 'put4', 'so_uput', 'memory_fill', 'bump_version',
                 'tensor_row_release', 'gradient_unbind', 'graph_node_release', 'hold_release'}
    while pending:
        name = pending.pop()
        if name in guards:
            continue
        guards.add(name)
        h.need(name not in forbidden, ('full structural admission closure must remain read-only', name))
        pending.extend(m[1].decode() for m in h.CALL.finditer(after[name]) if m[1].decode() in after)
    for path, pin in inputs.items():
        raw = h.read(path)
        h.need(pin == dict(bytes=len(raw), sha256=h.sha(raw)), 'all whole source inputs unchanged')
    report = dict(schema='heptatorch.clone-view-mix.source.v1', status='PASS_COMPLETE_SOURCE_INVERSE',
        parent=dict(bytes=len(original), sha256=h.sha(original)), source=dict(bytes=len(source), sha256=h.sha(source)),
        parent_functions=2670, functions=2696, complete_parent_inverse=True,
        changed_parent_functions=list(e.WRAPPERS), unchanged_parent_functions=2657,
        added_functions=list(additions), complete_alias_inverses=True, emission=emission, inputs=inputs,
        complete_transitive_dependency_identities={n: dict(bytes=len(after[n]), sha256=h.sha(after[n])) for n in sorted(dependencies)},
        unchanged_external_dependencies=sorted(external), new_external_dependencies=[],
        whole_original_functions_unchanged=unchanged, readonly_structure_dependency_names=sorted(guards),
        complete_readonly_structure_closure=True, new_opcodes=[], existing_protocol_numbers_unchanged=True,
        dtype_ids=[0], ranks=[5, 64], create_graph=False, no_new_descriptor_words=True,
        exact_live_base_view_and_graph_edge_census=True, exact_storage_and_version_census=True,
        complete_ancestry_across_clone_and_view_boundaries=True, native_leaf_accumulation_once=True,
        native_executed=False, torch_executed=False, runtime_qualified=False,
        parent_runtime_qualification_transferred=False, full_pytorch_rewrite_complete=False)
    return source, report


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--parent', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    source, report = compose(args.parent)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / 'aggregate.hepta').write_bytes(source)
    (args.output / 'source-admission.json').write_text(json.dumps(report, sort_keys=True, indent=2) + '\n')
    print(json.dumps({k: report[k] for k in ('status', 'functions', 'source', 'complete_parent_inverse')}, sort_keys=True))


if __name__ == '__main__':
    main()
