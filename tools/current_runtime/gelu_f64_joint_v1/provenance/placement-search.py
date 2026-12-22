#!/usr/bin/env python3
"""Compose qualified GELU/F64 bodies and admit a whole-function partition."""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import re
import shutil
import types

GELU_SOURCE = 'abb35ea4dcf32735269d58fdb5bc58d147ee112e367425696767943f6f6bc7f0'
GELU_MANIFEST = '12ead1f5ec63dc6e49053f6c1f43f50dae172c00aa6a75e46c733527577d01d8'
F64_SOURCE = '79519d09441065ea08160087a9cace1c6710243825a42c831b529b44cefde897'
BUILDER = '7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46'
REPLACED = 'f64binary_broadcast_vjp_v1'
OLD_BODY = 'c221eab0c0378d12f98ce09dbc7ebc7d5ee1ceb1430907e22d4effa9f30f73d1'
NEW_BODY = 'd062764378efb333e48e6dd64fae9a79fae2bf9b7581118aa0f0b62ff80ba797'
PHYSICAL = ('st_dev', 'st_ino', 'st_mode', 'st_nlink', 'st_uid', 'st_gid',
            'st_size', 'st_mtime_ns', 'st_ctime_ns')

def sha(data):
    return hashlib.sha256(data).hexdigest()

def encode(value):
    return (json.dumps(value, indent=2, sort_keys=True) + '\n').encode()

def require(condition, message):
    if not condition:
        raise ValueError(message)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--gelu-parent', type=Path, required=True)
    parser.add_argument('--f64-source', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    parent = args.gelu_parent.resolve()
    source = parent / 'tools/current_runtime/source'
    output = args.output.absolute()
    require(not output.exists(), 'output must be new')
    bound = {}
    def bind(path, expected=None):
        path = Path(path)
        info = path.stat()
        before = tuple(getattr(info, key) for key in PHYSICAL)
        require(not path.is_symlink() and info.st_nlink == 1, 'regular single-link input required')
        data = path.read_bytes()
        after = path.stat()
        require(before == tuple(getattr(after, key) for key in PHYSICAL), 'input changed while reading')
        require(expected is None or sha(data) == expected, 'input digest differs: ' + str(path))
        if path in bound:
            require(bound[path] == (before, data), 'input changed between reads')
        bound[path] = (before, data)
        return data
    builder_path = parent / 'tools/current_runtime/build.py'
    builder_bytes = bind(builder_path, BUILDER)
    builder = types.ModuleType('fixed_original_builder')
    builder.__file__ = str(builder_path)
    exec(compile(builder_bytes, str(builder_path), 'exec'), builder.__dict__)
    old_manifest_bytes = bind(source / 'manifest.json', GELU_MANIFEST)
    old_manifest = json.loads(old_manifest_bytes)
    old_runtime, unit_rows, summary = builder.check_sources(old_manifest, source, bind)
    require(sha(old_runtime) == GELU_SOURCE and summary['functions'] == 3853, 'GELU parent differs')
    old_definitions = builder.parse_source(old_runtime)['definitions']
    f64_raw = bind(args.f64_source.resolve(), F64_SOURCE)
    f64 = builder.parse_source(f64_raw)['definitions']
    added = [name for name in f64 if name.startswith('f64bcast_')]
    require(len(added) == 5 and not set(added) & set(old_definitions), 'F64 helper set differs')
    require(sha(old_definitions[REPLACED]) == OLD_BODY and sha(f64[REPLACED]) == NEW_BODY,
            'F64 before/after body differs')
    definitions = dict(old_definitions)
    definitions[REPLACED] = f64[REPLACED]
    definitions.update({name: f64[name] for name in added})
    require(len(definitions) == 3858, 'composed function count differs')
    runtime = old_runtime.split(b'\n', 1)[0] + b'\n' + b''.join(definitions.values())
    parsed_runtime = builder.parse_source(runtime)
    by_unit = {entry['name']: (entry, raw, parsed) for entry, raw, parsed in unit_rows}
    core = [name for name in by_unit if name not in builder.SUPPORT]
    members = {unit: set(by_unit[unit][2]['definitions']) for unit in core}
    where = {name: unit for unit in core for name in members[unit]}
    initial_unit = where[REPLACED]
    for name in added:
        where[name] = initial_unit
        members[initial_unit].add(name)
    original_where = dict(where)
    providers = {name: unit for unit, (_, _, parsed) in by_unit.items() for name in parsed['exports']}
    bodies = {name: parsed['definitions'][name] for _, _, parsed in unit_rows for name in parsed['exports']}
    bodies.update(definitions)
    external_headers = {}
    for name, body in bodies.items():
        match = builder.HEADER.match(body)
        external_headers[name] = (b'fn ' + match[1] + b'(' + match[2] + b') -> (' + match[3]
                                  + b') effects(' + match[4] + b') external()\n')
    calls = {name: Counter(target.decode() for target in builder.CALL.findall(body))
             for name, body in definitions.items()}
    for unit in builder.SUPPORT:
        parsed = by_unit[unit][2]
        calls['@' + unit] = Counter(target.decode() for body in parsed['definitions'].values()
                                   for target in builder.CALL.findall(body)
                                   if target.decode() in parsed['imports'])
    incoming = defaultdict(Counter)
    for name, targets in calls.items():
        for target, count in targets.items():
            incoming[target][name] += count
    dependencies = {name: set(values) for name, values in summary['module_dependencies'].items()}
    order = []
    while len(order) < len(by_unit):
        ready = sorted(name for name, needed in dependencies.items()
                       if name not in order and needed <= set(order))
        require(bool(ready), 'cyclic parent modules')
        order.extend(ready)
    rank = {name: index for index, name in enumerate(order)}
    stats = {name: {'instructions': body.count(b' = '),
                    'blocks': len(re.findall(rb'^block ', body, re.M)), 'bytes': len(body)}
             for name, body in definitions.items()}
    headers = {unit: raw[:raw.index(b'\n') + 1] for unit, (_, raw, _) in by_unit.items()}
    def location(name, assignment=None):
        if assignment and name in assignment:
            return assignment[name]
        if name in where:
            return where[name]
        return name[1:] if name.startswith('@') else providers[name]
    def metrics(unit, local):
        external = set().union(*(set(calls[name]) for name in local)) - local
        return {
            'functions': len(local) + len(external), 'definitions': len(local),
            'imports': len(external),
            'blocks': sum(stats[name]['blocks'] for name in local),
            'instructions': sum(stats[name]['instructions'] for name in local),
            'source_bytes': len(headers[unit]) + len(b'exports(' + b','.join(
                name.encode() for name in sorted(local)) + b')\n')
                + sum(len(external_headers[name]) for name in external)
                + sum(stats[name]['bytes'] for name in local),
        }
    def legal(metric):
        return metric['definitions'] > 0 and all(metric[key] <= builder.LIMITS[key]
            for key in ('functions', 'blocks', 'instructions', 'source_bytes'))
    initial_metrics = {unit: metrics(unit, local) for unit, local in members.items()}
    initial_calls = sum(count for name, targets in calls.items() for target, count in targets.items()
                        if location(name) != location(target))
    require(all(rank[location(target)] <= rank[location(name)]
                for name, targets in calls.items() for target in targets),
            'composed function graph breaks the original module order')
    require([unit for unit in core if not legal(initial_metrics[unit])] == [initial_unit],
            'expected only the VJP unit to require capacity repair')
    def closure(seed, destination):
        earlier = rank[destination] < rank[where[seed]]
        group, pending = {seed}, [seed]
        while pending:
            name = pending.pop()
            neighbors = calls[name] if earlier else incoming[name]
            for neighbor in neighbors:
                unit = location(neighbor)
                needed = rank[unit] > rank[destination] if earlier else rank[unit] < rank[destination]
                if not needed or neighbor in group:
                    continue
                if neighbor not in where:
                    return None
                group.add(neighbor)
                pending.append(neighbor)
                if len(group) > 128:
                    return None
        return {name: destination for name in group if where[name] != destination}
    def evaluate(assignment):
        if not assignment:
            return None
        affected = set(assignment.values()) | {where[name] for name in assignment}
        if initial_unit not in affected:
            return None
        local = {unit: set(members[unit]) for unit in affected}
        edges = set()
        for name, destination in assignment.items():
            local[where[name]].remove(name)
            local[destination].add(name)
            edges.update((name, target) for target in calls[name])
            edges.update((caller, name) for caller in incoming[name])
        metric = {unit: metrics(unit, names) for unit, names in local.items()}
        if not all(legal(value) for value in metric.values()):
            return None
        change = 0
        for name, target in edges:
            first, second = location(name, assignment), location(target, assignment)
            if rank[second] > rank[first]:
                return None
            change += calls[name][target] * (int(first != second) - int(location(name) != location(target)))
        count = initial_calls + change
        if count >= 32768:
            return None
        return count, local, metric
    candidates, seen = [], set()
    for seed in sorted(members[initial_unit]):
        for destination in core:
            if destination == where[seed]:
                continue
            assignment = closure(seed, destination)
            if not assignment:
                continue
            key = tuple(sorted(assignment.items()))
            if key in seen:
                continue
            seen.add(key)
            result = evaluate(assignment)
            if result is None:
                continue
            count, local, metric = result
            owner = location(REPLACED, assignment)
            owner_metric = metric.get(owner, initial_metrics[owner])
            score = (count, owner_metric['functions'], len(assignment), key)
            candidates.append((score, assignment, result))
    require(bool(candidates), 'no admitted directional closure repairs the composed unit')
    candidates.sort(key=lambda item: item[0])
    _, assignment, result = candidates[0]
    final_calls, replacement_members, changed_metrics = result
    for unit, names in replacement_members.items():
        members[unit] = names
    for name, destination in assignment.items():
        where[name] = destination
    require(all(legal(metrics(unit, names)) for unit, names in members.items()), 'final unit budget differs')
    require(all(rank[location(target)] <= rank[location(name)]
                for name, targets in calls.items() for target in targets), 'final module order differs')
    require(final_calls == sum(count for name, targets in calls.items() for target, count in targets.items()
                               if location(name) != location(target)), 'final call count differs')
    output.mkdir(parents=True)
    basis = output / 'basis'
    shutil.copytree(parent, basis)
    target_source = basis / 'tools/current_runtime/source'
    new_manifest = json.loads(old_manifest_bytes)
    new_manifest['name'] += '-f64-scalar-broadcast-joint-v1'
    new_manifest['runtime'] = {'path': 'runtime.hepta', 'sha256': sha(runtime),
                               **{key: parsed_runtime[key] for key in ('functions', 'blocks', 'instructions')}}
    new_manifest.pop('expected_native_sha256', None)
    changed_units, inverse, unit_records = [], [], []
    for entry in new_manifest['units']:
        unit = entry['name']
        _, old_raw, old_parsed = by_unit[unit]
        if unit in builder.SUPPORT:
            raw = old_raw
        else:
            ordered = [name for name in old_parsed['definitions'] if where[name] == unit]
            ordered += [name for name in definitions if where[name] == unit and name not in ordered]
            require(set(ordered) == members[unit], 'emitted unit membership differs')
            external = set().union(*(set(calls[name]) for name in ordered)) - set(ordered)
            raw = (headers[unit] + b'exports(' + b','.join(name.encode() for name in ordered) + b')\n'
                   + b''.join(external_headers[name] for name in sorted(external))
                   + b''.join(definitions[name] for name in ordered))
            # Preserve complete bytes when no body, declaration, or placement changed.
            if ordered == list(old_parsed['definitions']) and REPLACED not in ordered:
                raw = old_raw
            first = next(iter(old_parsed['definitions'].values()))
            prefix = old_raw[:old_raw.index(first)]
            recovered = prefix + b''.join(old_definitions[name] for name in old_parsed['definitions'])
            require(recovered == old_raw, 'complete GELU parent unit inverse differs')
            inverse.append({'unit': unit, 'prefix_hex': prefix.hex(),
                            'function_order': list(old_parsed['definitions']), 'sha256': sha(old_raw)})
        if raw != old_raw:
            changed_units.append(unit)
            entry.pop('expected_object_sha256', None)
        entry['sha256'] = sha(raw)
        (target_source / entry['path']).write_bytes(raw)
        unit_records.append({'name': unit, 'before_sha256': sha(old_raw), 'after_sha256': sha(raw),
                             'metrics': metrics(unit, members[unit]) if unit in members else None})
    (target_source / 'runtime.hepta').write_bytes(runtime)
    manifest_bytes = encode(new_manifest)
    (target_source / 'manifest.json').write_bytes(manifest_bytes)
    checked_runtime, checked_units, checked_summary = builder.check_sources(new_manifest, target_source, bind)
    after_bodies = {name: body for entry, _, parsed in checked_units
                    if entry['name'] not in builder.SUPPORT for name, body in parsed['definitions'].items()}
    require(checked_runtime == runtime and after_bodies == definitions,
            'full composed body inverse differs after emission')
    require(all(after_bodies[name] == body for name, body in old_definitions.items() if name != REPLACED),
            'an existing GELU-parent function changed unexpectedly')
    require(all(after_bodies[name] == f64[name] for name in added + [REPLACED]),
            'a qualified F64 body changed during composition')
    recovered_runtime = (old_runtime.split(b'\n', 1)[0] + b'\n'
                         + b''.join(old_definitions[name] if name == REPLACED else after_bodies[name]
                                    for name in old_definitions))
    require(recovered_runtime == old_runtime, 'whole GELU aggregate inverse differs')
    for item in inverse:
        recovered = bytes.fromhex(item['prefix_hex']) + b''.join(
            old_definitions[name] if name == REPLACED else after_bodies[name]
            for name in item['function_order'])
        require(sha(recovered) == item['sha256'], 'whole GELU unit inverse differs')
    for path, (physical, data) in list(bound.items()):
        require(bind(path) == data, 'input/output bytes changed')
    selected = [{'name': name, 'from': original_where[name], 'to': where[name],
                 'body_sha256': sha(definitions[name])} for name in sorted(assignment)]
    candidate_records = []
    for score, proposal, proposed_result in candidates:
        candidate_records.append({'external_calls': score[0], 'moved_functions': len(proposal),
                                  'assignment': proposal, 'metrics': proposed_result[2]})
    report = {
        'schema': 'heptatorch.gelu-f64-whole-function-composition.v1',
        'status': 'PASS_COMPOSED_SOURCE_DAG_AND_COMPLETE_INVERSES',
        'runtime': new_manifest['runtime'],
        'manifest_sha256': sha(manifest_bytes), 'units': 31,
        'gelu_parent_runtime_sha256': GELU_SOURCE, 'gelu_parent_manifest_sha256': GELU_MANIFEST,
        'f64_qualified_runtime_sha256': F64_SOURCE,
        'qualified_f64_bodies_preserved': added + [REPLACED],
        'unchanged_gelu_parent_bodies': 3852, 'whole_gelu_runtime_inverse': sha(recovered_runtime),
        'whole_gelu_unit_inverses': len(inverse), 'limits': builder.LIMITS,
        'topological_order': order, 'original_topological_order_preserved': True,
        'unadmitted_composition_unit_metrics': initial_metrics[initial_unit],
        'unadmitted_composition_external_calls': initial_calls,
        'admitted_external_calls': final_calls, 'call_headroom': 32768 - final_calls,
        'selected_whole_function_moves': selected,
        'checked_directional_closures': len(seen), 'admitted_placement_choices': len(candidates),
        'changed_units': changed_units, 'unit_metrics': unit_records,
        'all_inputs_bytes_and_nine_physical_fields_unchanged': True,
        'native_executed': False, 'compiler_executed': False,
        'full_pytorch_rewrite_complete': False,
    }
    (output / 'source-report.json').write_bytes(encode(report))
    (output / 'admitted-placements.json').write_bytes(encode(candidate_records))
    (output / 'gelu-unit-inverse.json').write_bytes(encode(inverse))
    (output / 'parent-manifest.json').write_bytes(old_manifest_bytes)
    print(json.dumps({key: report[key] for key in
                      ('status', 'runtime', 'manifest_sha256', 'admitted_external_calls', 'call_headroom',
                       'selected_whole_function_moves', 'admitted_placement_choices', 'changed_units')}, sort_keys=True))


if __name__ == '__main__':
    main()
