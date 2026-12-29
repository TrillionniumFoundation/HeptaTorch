"""Conservative, module-resolved query write inventory; not a bypass proof."""
import argparse
import collections
import hashlib
import json
from pathlib import Path
import re


FUNCTION = re.compile(r'^fn (\w+)\([^\n]*entry\((\w+)\)\n.*?^end\n', re.M | re.S)
BLOCK = re.compile(r'^block (\w+)\(([^\n]*)\)\n(.*?)(?=^block |^end\n)', re.M | re.S)
OP = re.compile(r'^\s+(.+?) = ([\w.]+)\(([^)]*)\)(?: (\{.*\}))?$')
EDGE = re.compile(r'(\w+)\(([^()]*)\)')
UNKNOWN = None


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def split(value):
    return value.split(',') if value else []


def constant_operation(op, args, attrs):
    if op == 'const':
        return attrs['value']
    if any(x is UNKNOWN for x in args):
        return UNKNOWN
    if op == 'int.cast':
        # The collector's out argument is u64 throughout; no narrowing is
        # needed in its proof. Unknown is conservative for general casts.
        return UNKNOWN
    if op == 'int.add.wrap': return (args[0] + args[1]) & ((1 << 64) - 1)
    if op == 'int.sub.wrap': return (args[0] - args[1]) & ((1 << 64) - 1)
    if op == 'int.mul.wrap': return (args[0] * args[1]) & ((1 << 64) - 1)
    if op == 'bit.and': return args[0] & args[1]
    if op == 'bit.or': return args[0] | args[1]
    if op == 'bool.and': return bool(args[0] and args[1])
    if op == 'bool.or': return bool(args[0] or args[1])
    if op == 'bool.not': return not args[0]
    if op == 'compare.eq': return args[0] == args[1]
    if op == 'compare.ne': return args[0] != args[1]
    if op == 'compare.lt': return args[0] < args[1]
    if op == 'compare.le': return args[0] <= args[1]
    if op == 'compare.gt': return args[0] > args[1]
    if op == 'compare.ge': return args[0] >= args[1]
    if op == 'select': return args[1] if args[0] else args[2]
    return UNKNOWN


def blocks(source):
    result = {}
    for match in BLOCK.finditer(source):
        params = [x.split(':')[0] for x in split(match[2])]
        result[match[1]] = (params, match[3].splitlines())
    return result


def constant_flow(source, entry_values):
    """Forward meet: equal constants survive, disagreements become unknown.

    Unmodelled operations and all call results are unknown. Unknown branches
    explore both successors. There is no inference that a successful sample
    makes a branch impossible.
    """
    header = FUNCTION.match(source)
    assert header
    entry = header[2]
    graph = blocks(source)
    assert len(entry_values) == len(graph[entry][0])
    incoming = {entry: tuple(entry_values)}
    pending = collections.deque([entry])
    visited = set()
    operations = {}
    edges = set()
    while pending:
        name = pending.popleft()
        params, lines = graph[name]
        env = dict(zip(params, incoming[name]))
        visited.add(name)
        for ordinal, line in enumerate(lines):
            match = OP.match(line)
            if match:
                targets = [x.split(':')[0] for x in split(match[1])]
                operands = split(match[3])
                values = [env[x] for x in operands]
                attrs = json.loads(match[4]) if match[4] else {}
                value = constant_operation(match[2], values, attrs)
                for target in targets:
                    if target != '_': env[target] = value
                operations[(name, ordinal)] = {'block': name, 'line': line.strip(),
                                                'operation': match[2], 'args': values,
                                                'attributes': attrs}
                continue
            term = line.strip()
            if term.startswith('branch '):
                condition = term.split()[1]
                branches = EDGE.findall(term)
                assert len(branches) == 2
                selected = branches if env[condition] is UNKNOWN else [branches[0 if env[condition] else 1]]
            elif term.startswith('jump '):
                selected = EDGE.findall(term)
                assert len(selected) == 1
            else:
                assert term.startswith(('ret(', 'trap')), term
                selected = []
            for target, raw_args in selected:
                values = tuple(env[x] for x in split(raw_args))
                assert len(values) == len(graph[target][0])
                edges.add((name, target))
                if target in incoming:
                    old = incoming[target]
                    merged = tuple(a if a == b else UNKNOWN for a, b in zip(old, values))
                    if old == merged: continue
                    incoming[target] = merged
                else:
                    incoming[target] = values
                pending.append(target)
    return {'reached_blocks': sorted(visited),
            'unreached_blocks': sorted(set(graph) - visited),
            'edges': [list(x) for x in sorted(edges)],
            'operations': list(operations.values())}


def analyze(root):
    manifest_bytes = (root / 'manifest.json').read_bytes()
    manifest = json.loads(manifest_bytes)
    assert len(manifest['units']) == 64
    runtime_bytes = (root / manifest['runtime']['path']).read_bytes()
    assert digest(runtime_bytes) == manifest['runtime']['sha256']
    definitions, exports, unit_pins = {}, {}, {}
    for unit in manifest['units']:
        raw = (root / unit['path']).read_bytes()
        assert digest(raw) == unit['sha256'], unit['path']
        text = raw.decode()
        exported = re.search(r'^exports\((.*)\)$', text, re.M).group(1).split(',')
        unit_pins[unit['name']] = {'bytes': len(raw), 'sha256': digest(raw)}
        for match in FUNCTION.finditer(text):
            key = unit['name'] + ':' + match[1]
            assert key not in definitions
            definitions[key] = match[0]
            if match[1] in exported:
                assert match[1] not in exports
                exports[match[1]] = key

    def resolve(caller, name):
        local = caller.split(':')[0] + ':' + name
        return local if local in definitions else exports[name]

    root_key = exports['native_f32_graph_external_owner_r46_v1']
    closure, queue = set(), [root_key]
    calls = []
    while queue:
        key = queue.pop()
        if key in closure: continue
        closure.add(key)
        for name in re.findall(r'"function":"([^"]+)"', definitions[key]):
            resolved = resolve(key, name)
            calls.append({'caller': key, 'callee': resolved})
            queue.append(resolved)
    mutating_primitives = []
    putw_calls = []
    operation_counts = collections.Counter()
    for key in sorted(closure):
        for name, (_, lines) in blocks(definitions[key]).items():
            constants = {}
            for line in lines:
                match = OP.match(line)
                if not match: continue
                op = match[2]
                operation_counts[op] += 1
                operands = split(match[3])
                attrs = json.loads(match[4]) if match[4] else {}
                value = constant_operation(op, [constants.get(x) for x in operands], attrs)
                for out in split(match[1]): constants[out.split(':')[0]] = value
                if op == 'call' and attrs['function'] == 'putw':
                    putw_calls.append({'function': key, 'block': name,
                                       'line': line.strip(), 'constant_destination': constants.get(operands[1])})
                if op in ('buffer.store', 'buffer.copy_range', 'buffer.fill_range', 'buffer.resize', 'buffer.try_resize',
                          'buffer.new', 'buffer.try_new', 'owner.drop') or op.startswith('syscall'):
                    mutating_primitives.append({'function': key, 'block': name, 'line': line.strip()})

    collector_proofs = []
    for name in ('f64dag_collect_v1', 'normalization_activation_collect32_r46_v1'):
        key = exports[name]
        sites = []
        for caller in sorted(closure):
            for block, (_, lines) in blocks(definitions[caller]).items():
                constants = {}
                for line in lines:
                    match = OP.match(line)
                    if not match: continue
                    operands = split(match[3]); attrs = json.loads(match[4]) if match[4] else {}
                    value = constant_operation(match[2], [constants.get(x) for x in operands], attrs)
                    for out in split(match[1]): constants[out.split(':')[0]] = value
                    if match[2] == 'call' and resolve(caller, attrs['function']) == key:
                        assert len(operands) == 6 and constants.get(operands[5]) == 0
                        sites.append({'caller': caller, 'block': block, 'line': line.strip(), 'out': 0})
        assert len(sites) == 1
        flow = constant_flow(definitions[key], [UNKNOWN] * 5 + [0])
        reached_putw = [x for x in flow['operations'] if x['operation'] == 'call' and x['attributes']['function'] == 'putw']
        assert not reached_putw
        assert 'store' in flow['unreached_blocks']
        nonzero_flow = constant_flow(definitions[key], [UNKNOWN] * 5 + [1])
        nonzero_putw = [x for x in nonzero_flow['operations'] if x['operation'] == 'call' and x['attributes']['function'] == 'putw']
        assert len(nonzero_putw) == 4 and 'store' in nonzero_flow['reached_blocks']
        collector_proofs.append({'function': key, 'sites_in_root_closure': sites,
                                 'out_zero_flow': {k: v for k, v in flow.items() if k != 'operations'},
                                 'reachable_putw_calls': reached_putw,
                                 'out_one_negative_control_reachable_putw_count': len(nonzero_putw)})
    assert all(x['function'].split(':')[1] == 'putw' for x in mutating_primitives)
    known_operations = {'buffer.load', 'buffer.store', 'call', 'const', 'select', 'bit.and', 'bit.or', 'bit.xor',
                        'bool.and', 'bool.or', 'bool.not', 'compare.eq', 'compare.ne', 'compare.lt', 'compare.le',
                        'compare.gt', 'compare.ge', 'int.add.checked', 'int.add.wrap', 'int.cast', 'int.div.checked',
                        'int.mul.checked', 'int.mul.wrap', 'int.rem.checked', 'int.shl.checked', 'int.shr.checked',
                        'int.sub.checked', 'int.sub.wrap'}
    assert not set(operation_counts) - known_operations, set(operation_counts) - known_operations
    collector_keys = {x['function'] for x in collector_proofs}
    remaining_writes = [x for x in putw_calls if x['function'] not in collector_keys]
    assert {x['constant_destination'] for x in remaining_writes} == {0, 4016}
    return {'schema': 'r47.query96.module-resolved-write-inventory.v1',
            'source_root': str(root), 'manifest_sha256': digest(manifest_bytes),
            'runtime': manifest['runtime'], 'units': unit_pins,
            'query_root': root_key, 'closure_count': len(closure),
            'closure': {key: {'bytes': len(definitions[key].encode()), 'sha256': digest(definitions[key].encode())} for key in sorted(closure)},
            'calls': calls, 'operation_counts': dict(sorted(operation_counts.items())),
            'mutating_primitives': mutating_primitives, 'putw_callers': putw_calls,
            'collector_out_zero_proofs': collector_proofs,
            'remaining_putw_word_offsets_after_collector_pruning': [0, 4016],
            'query_is_read_only': False, 'full_entry_write_inventory_complete': False,
            'transaction_bypass_qualified': False,
            'qualification': 'The external-owner query closure can write error/saved-failure state. This inventory does not justify transaction bypass or establish trap-free execution.'}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--source-root', required=True, type=Path)
    ap.add_argument('--output', required=True, type=Path)
    args = ap.parse_args()
    result = analyze(args.source_root)
    args.output.write_text(json.dumps(result, sort_keys=True, indent=2) + '\n')
    print(json.dumps({k: result[k] for k in ('closure_count', 'query_is_read_only', 'transaction_bypass_qualified')}))


if __name__ == '__main__': main()
