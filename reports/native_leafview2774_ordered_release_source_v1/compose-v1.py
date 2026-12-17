#!/usr/bin/env python3
"""Exact2774 typed leaf/view ordered release successor; complete predecessor inverse."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import sys

PARENT = {'bytes': 9193587, 'sha256': '6eeb0dbf9da41709b47c228afdb5009dce45f6a282c141e2f8fe0a6b8b209b0d'}
CHECKER = {'bytes': 9493, 'sha256': '9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7'}
NAMES = ('dtype_original_graph_node_release', 'tensor_row_release')
ALIASES = {name: 'leafview2774_previous_' + name for name in NAMES}
OLD = b'  v8:u64 = call(base_s,v7) {"function":"typedclone2696_clone_selected"}\n'
NEW = b'  v8:u64 = call(base_s,v7) {"function":"u1542_rankn_adview_base_valid"}\n'
FUNCTION = re.compile(rb'^fn (\w+)\([^\n]*\n.*?^end\n', re.M | re.S)
CALL = re.compile(rb'"function":"(\w+)"')

def need(value, why):
    if not value:
        raise ValueError(why)

def pin(raw):
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}

def functions(raw):
    matches = list(FUNCTION.finditer(raw))
    result = {m[1].decode(): m[0] for m in matches}
    need(len(result) == len(matches) == len(re.findall(rb'^fn ', raw, re.M)), 'complete unique functions')
    return result

def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'actual isolated Python and enabled assertions')
    p = argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument('--parent', type=Path, required=True)
    p.add_argument('--checker', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    a = p.parse_args()
    parent = a.parent.read_bytes()
    need(pin(parent) == PARENT, 'complete exact2774 predecessor')
    before = functions(parent)
    need(len(before) == 2774 and not (set(ALIASES.values()) & set(before)), 'exact predecessor and fresh aliases')
    changed, aliases, records = {}, {}, []
    source = parent
    for name in NAMES:
        original = before[name]
        need(original.count(OLD) == 1 and NEW not in original, 'one whole selector call')
        successor = original.replace(OLD, NEW, 1)
        need(successor.count(NEW) == 1 and successor.replace(NEW, OLD, 1) == original,
             'whole function exact inverse')
        changed[name] = successor
        aliases[name] = original.replace(('fn ' + name + '(').encode(), ('fn ' + ALIASES[name] + '(').encode(), 1)
        need(source.count(original) == 1, 'unique whole old function')
        source = source.replace(original, successor, 1)
        old_calls, new_calls = CALL.findall(original), CALL.findall(successor)
        need(len(old_calls) == len(new_calls), 'same full direct call count')
        diff = [(i, left.decode(), right.decode()) for i, (left, right) in enumerate(zip(old_calls, new_calls)) if left != right]
        need(diff == [(2, 'typedclone2696_clone_selected', 'u1542_rankn_adview_base_valid')],
             'only the source-proven base selector call changes')
        records.append({'function': name, 'alias': ALIASES[name], 'before': OLD.decode(), 'after': NEW.decode(),
                        'count': 1, 'original': pin(original), 'successor': pin(successor), 'direct_call_diff': diff})
    alias_tail = b''.join(aliases[name] for name in NAMES)
    source += alias_tail
    after = functions(source)
    need(len(after) == 2776 and set(after) == set(before) | set(ALIASES.values()), 'two modified functions and two whole aliases')
    need(all(after[name] == before[name] for name in before if name not in NAMES),
         'all2772 other predecessor functions unchanged')
    recovered = source[:-len(alias_tail)]
    for name in reversed(NAMES):
        need(recovered.count(changed[name]) == 1, 'unique full inverse body')
        recovered = recovered.replace(changed[name], before[name], 1)
    need(recovered == parent, 'entire9193587-byte predecessor recovered')
    raw_checker = a.checker.read_bytes()
    need(pin(raw_checker) == CHECKER, 'whole pinned source checker')
    spec = importlib.util.spec_from_file_location('leafview2774_source_checker', a.checker)
    checker = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(checker)
    need(a.checker.read_bytes() == raw_checker, 'checker unchanged')
    need(checker.external(after) == checker.external(before), 'unchanged external dependencies')
    for name in (*NAMES, *ALIASES.values()):
        body = after[name]
        checker.check_function(name, body)
        labels, edges, current = set(), {}, None
        for line in body.decode().splitlines():
            if line.startswith('block '):
                current = line.split('(', 1)[0][6:]
                labels.add(current)
                edges[current] = []
            elif line.startswith(('  branch ', '  jump ')):
                edges[current].extend(re.findall(r'(\w+)\(', line))
        entry = re.search(rb' entry\((\w+)\)', body)[1].decode()
        seen, todo = set(), [entry]
        while todo:
            at = todo.pop()
            need(at in labels, 'all branch targets exist')
            if at not in seen:
                seen.add(at)
                todo.extend(edges[at])
        need(seen == labels, 'all changed and alias blocks reachable')
    graph = {name: {v.decode() for v in CALL.findall(body) if v.decode() in after} for name, body in after.items()}
    active, visited = set(), set()
    def visit(name):
        need(name not in active, 'whole native callgraph contains no cycle')
        if name in visited:
            return
        active.add(name)
        for child in sorted(graph[name]):
            visit(child)
        active.remove(name)
        visited.add(name)
    for name in graph:
        visit(name)
    need(a.parent.read_bytes() == parent, 'whole original source unchanged')
    evidence_names = [
        *NAMES, 'graph_node_release', 'tb221_graph_node_release_ordered',
        'ua2019_dtype_original_graph_node_release', 'cloneview2748_previous_dtype_original_graph_node_release',
        'clonemix2670_previous_dtype_original_graph_node_release', 'stridedretain60025_previous_graph_node_release',
        'rankn_clone_ad_previous_dtype_original_graph_node_release', 'stridedlayout60021_previous_graph_node_release',
        'stridedchain2414_previous_graph_node_release', 'strided60015_header',
        'stridedretain60025_root_structure', 'stridedretain60025_root_valid',
        'stridedretain60025_chain_depth', 'u1542_rankn_adview_base_valid',
        'cloneview2748_previous_u1542_rankn_adview_base_valid', 'typedclone2696_leaf_valid',
        'typedclone2696_leaf_structure_census', 'typedclone2696_leaf_census',
        'typedview2732_view_valid', 'typedclone2696_source_valid', 'retained_row_release_original',
        'clonemix2670_base_release_prevalidated', 'rankn_previous_private_tensor',
        'rankn_adview_common_private_base', 'to_view_base_release', 'node_release', 'graph_release_edge']
    evidence = {name: {'pin': pin(before[name]), 'whole_function': before[name].decode()} for name in evidence_names}
    report = {
        'schema': 'heptatorch.typed-leaf-view-ordered-release.source.v1',
        'status': 'PASS_COMPLETE_SOURCE_INVERSE_ONLY', 'parent': PARENT, 'source': pin(source),
        'parent_functions': 2774, 'functions': 2776, 'changed': list(NAMES), 'aliases': list(ALIASES.values()),
        'unchanged_whole_functions': 2772, 'edits': records, 'entire_predecessor_inverse': True,
        'all_original_structure_pointer_generation_and_count_validators_byte_identical': True,
        'all_arithmetic_and_queue_functions_byte_identical': True,
        'all_blocks_reachable': True, 'whole_callgraph_acyclic': True,
        'selection': 'selected typed rank5..64 view + complete base valid + public=0 and held=0 + entire typedview source valid',
        'release': 'existing ordered tensor-row-first then graph edges; existing pointer/generation/held checked base release after row',
        'known_source_mechanism': 'typed leaf-base view misses the clone-selected wrappers; legacy F32-only headers reject dtype5/6 and legacy graph release drops parent edge before whole retained row/census validation',
        'original_evidence': [
            {'case': '020-dtype5-rank5-VCVC-slice', 'stage': 'drop-graph-1', 'status': 9,
             'whole_owner_bytes': 699024, 'before_and_after_sha256': '4546d4dd042c2e9d794ae06ca04c293087217a027c26188373fda2cbfcc1835f'},
            {'case': '021-dtype5-rank5-VCVC-transpose', 'stage': 'drop-graph-4', 'status': 9,
             'whole_owner_bytes': 699024, 'before_and_after_sha256': 'c9cebaf963fa21253fa10329660fb60ae356dd28438ecd2431c89e2b49b9a8d5'}],
        'scope_limit': 'Source proposal only. Actual exact2774 failures preserved. New whole-image native normal-API regression is still required.',
        'native_executed': False, 'runtime_qualified': False, 'qualification_transferred': False,
    }
    a.output.mkdir(parents=True, exist_ok=False)
    (a.output / 'aggregate.hepta').write_bytes(source)
    for name in NAMES:
        (a.output / ('original-' + name + '.hepta')).write_bytes(before[name])
        (a.output / ('successor-' + name + '.hepta')).write_bytes(changed[name])
        (a.output / ('previous-' + name + '.hepta')).write_bytes(aliases[name])
    (a.output / 'complete-source-evidence.json').write_text(json.dumps(evidence, sort_keys=True, indent=2) + '\n')
    (a.output / 'source-admission.json').write_text(json.dumps(report, sort_keys=True, indent=2) + '\n')
    print(json.dumps(report, sort_keys=True))

if __name__ == '__main__':
    main()
