#!/usr/bin/env python3
"""Exact2769 initial GC scan proposal. No validator or numerical observer edits."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import sys

PARENT = {'bytes': 9169473, 'sha256': '6bc98dcd001c60ea1944fe42cb4481b1d70cc2b976f823aeb81a32042266afae'}
CHECKER = {'bytes': 9493, 'sha256': '9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7'}
NAME = 'graph_collect_since'
ALIAS = 'gcscan2769_previous_graph_collect_since'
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
    need(pin(parent) == PARENT, 'complete exact2769 predecessor')
    before = functions(parent)
    need(len(before) == 2769 and ALIAS not in before, 'exact predecessor population and fresh alias')
    original = before[NAME]
    edits = [
        (
            b'  v5:u64 = int.sub.wrap(v3,v4)\n  jump b1(v0,v1,v5)\n',
            b'  gc_start_above_one:bool = compare.gt(v1,v4)\n'
            b'  v5:u64 = select(gc_start_above_one,v1,v4)\n'
            b'  jump b1(v0,v3,v5)\n',
        ),
        (b'  v9:bool = compare.ge(v8,v7)\n', b'  v9:bool = compare.lt(v8,v7)\n'),
        (b'  v119:u64 = int.sub.wrap(v116,v118)\n', b'  v119:u64 = int.add.wrap(v116,v118)\n'),
    ]
    changed = original
    records = []
    for old, new in edits:
        need(old != new and changed.count(old) == 1 and new not in changed, 'unique exact collector edit')
        changed = changed.replace(old, new, 1)
        records.append({'before': old.decode(), 'after': new.decode(), 'count': 1})
    inverse = changed
    for old, new in reversed(edits):
        need(inverse.count(new) == 1, 'unique inverse edit')
        inverse = inverse.replace(new, old, 1)
    need(inverse == original, 'entire old collector inverse')
    drain = b'block b19(v121:mutbuf,v124:u64)\n'
    need(original.split(drain, 1)[1] == changed.split(drain, 1)[1], 'entire original queue drain unchanged')
    alias = original.replace(('fn ' + NAME + '(').encode(), ('fn ' + ALIAS + '(').encode(), 1)
    source = parent.replace(original, changed, 1) + alias
    after = functions(source)
    need(len(after) == 2770 and set(after) == set(before) | {ALIAS}, 'one modified function plus one exact alias')
    need(all(after[n] == before[n] for n in before if n != NAME), 'all2768 other predecessor functions unchanged')
    recovered = source[:-len(alias)].replace(changed, original, 1)
    need(recovered == parent, 'entire9169473-byte predecessor recovered')
    raw_checker = a.checker.read_bytes()
    need(pin(raw_checker) == CHECKER, 'complete pinned checker source')
    spec = importlib.util.spec_from_file_location('gcscan2769_source_checker', a.checker)
    checker = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(checker)
    need(a.checker.read_bytes() == raw_checker, 'checker unchanged')
    need(checker.external(after) == checker.external(before), 'unchanged external dependencies')
    for name in (NAME, ALIAS):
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
        need(seen == labels, 'all original and successor blocks reachable')
        need(CALL.findall(body) == CALL.findall(original), 'every original direct call retained in identical source order')
    graph = {n: {v.decode() for v in CALL.findall(body) if v.decode() in after} for n, body in after.items()}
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
    evidence_names = [NAME, 'graph_collect', 'gradient_gc_enqueue', 'retained_gc_enqueue_original',
                      'clonelifetime2667_gc_tensor_row_release', 'typedclone2696_core_structure',
                      'typedclone2696_owner_census', 'typedclone2696_child_view_unsupported',
                      'cloneview2748_child_local_structure', 'typedview2732_view_structure',
                      'u1542_rankn_adview_drop_tensor', 'rankn_clone_ad_drop',
                      'finish_command', 'retained_release_reservations', 'scalar_previous_typed_descriptor']
    evidence = {name: {'pin': pin(before[name]), 'whole_function': before[name].decode()} for name in evidence_names}
    report = {
        'schema': 'heptatorch.gc-initial-scan-ascending.source.v1',
        'status': 'PASS_COMPLETE_SOURCE_INVERSE_ONLY', 'parent': PARENT, 'source': pin(source),
        'parent_functions': 2769, 'functions': 2770, 'changed': [NAME], 'aliases': [ALIAS],
        'unchanged_whole_functions': 2768, 'edits': records, 'entire_predecessor_inverse': True,
        'original_queue_drain_byte_identical': True,
        'all_structure_and_pointer_generation_validators_byte_identical': True,
        'all_owner_count_and_gradient_arithmetic_functions_byte_identical': True,
        'all_blocks_reachable': True, 'whole_callgraph_acyclic': True,
        'all_original_direct_calls_and_source_order_preserved': True,
        'scan_interval': '[max(first,1), original_node_end)',
        'scan_direction': 'ascending instead of descending',
        'normal_typed_descriptor_allocation': 'scalar_previous_typed_descriptor uses prior getw(8) as node ID and commits getw(8)=node+1',
        'known_failure_mechanism': 'the old descending pass queues a higher-ID child before a lower-ID private ancestor owner census; queued child metadata conflicts with unchanged zero-field predicates',
        'scope_limit': 'Removes that initial-pass ordering conflict only. Existing queued-descendant or multiple-terminal queue configurations are not qualified by this source proof. Native normal-API regression is required.',
        'native_executed': False, 'runtime_qualified': False, 'qualification_transferred': False,
    }
    a.output.mkdir(parents=True, exist_ok=False)
    (a.output / 'aggregate.hepta').write_bytes(source)
    (a.output / 'original-collector.hepta').write_bytes(original)
    (a.output / 'successor-collector.hepta').write_bytes(changed)
    (a.output / 'previous-collector-alias.hepta').write_bytes(alias)
    (a.output / 'complete-source-evidence.json').write_text(json.dumps(evidence, sort_keys=True, indent=2) + '\n')
    (a.output / 'source-admission.json').write_text(json.dumps(report, sort_keys=True, indent=2) + '\n')
    print(json.dumps(report, sort_keys=True))


if __name__ == '__main__':
    main()

