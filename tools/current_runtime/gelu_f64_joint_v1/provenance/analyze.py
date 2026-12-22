#!/usr/bin/env python3
"""Enumerate whole-function moves without changing any source input."""
import argparse
import collections
import itertools
import json
from pathlib import Path
import re

FUNCTION = re.compile(r'^fn ([^(]+)\([^\n]* entry\([^\n]*\)\n.*?^end\n', re.M | re.S)
CALL = re.compile(r'"function":"([^"]+)"')


def read_units(root):
    manifest = json.loads((root / 'manifest.json').read_text())
    units, bodies, owners, calls, metrics = {}, {}, {}, {}, {}
    for unit in manifest['units']:
        if unit['name'] in ('owners', 'rng03'):
            continue
        raw = (root / unit['path']).read_text()
        functions = {m.group(1): m.group(0) for m in FUNCTION.finditer(raw)}
        units[unit['name']] = set(functions)
        for name, body in functions.items():
            if name in bodies:
                raise ValueError('duplicate definition: ' + name)
            bodies[name] = body
            owners[name] = unit['name']
            calls[name] = collections.Counter(CALL.findall(body))
            metrics[name] = (
                len(re.findall(r'^  [^\n]* = ', body, re.M)),
                len(re.findall(r'^block ', body, re.M)), len(body),
            )
    return manifest, units, bodies, owners, calls, metrics


def inspect(root):
    manifest, units, bodies, owners, calls, metrics = read_units(root)

    def stats(names):
        dependencies = set().union(*(set(calls[n]) for n in names))
        return {
            'definitions': len(names), 'imports': len(dependencies - names),
            'functions': len(names) + len(dependencies - names),
            'instructions': sum(metrics[n][0] for n in names),
            'blocks': sum(metrics[n][1] for n in names),
            'definition_bytes': sum(metrics[n][2] for n in names),
        }

    def cross(names):
        return sum(count for name in names for target, count in calls[name].items()
                   if target not in names)

    def fits(stat):
        return (stat['functions'] <= 256 and stat['instructions'] <= 8192
                and stat['blocks'] <= 2560 and stat['definition_bytes'] < 1000000)

    source = 'scan3920v1_09'
    before = stats(units[source])
    clusters = [{name} for name in sorted(units[source])]
    new_helpers = {name for name in units[source] if name.startswith('f64bcast_')}
    seed_cluster = new_helpers | {'f64binary_broadcast_vjp_v1'}
    outgoing = set().union(*(set(calls[name]) for name in seed_cluster)) & units[source]
    incoming = {name for name in units[source] if set(calls[name]) & seed_cluster}
    neighbors = sorted((outgoing | incoming) - seed_cluster)
    if len(neighbors) > 10:
        raise ValueError('unexpectedly large cluster neighborhood: ' + str(neighbors))
    for count in range(len(neighbors) + 1):
        for addition in itertools.combinations(neighbors, count):
            clusters.append(seed_cluster | set(addition))
    candidates = []
    for cluster in clusters:
        source_names = units[source] - cluster
        source_after = stats(source_names)
        if source_after['functions'] >= before['functions'] or not fits(source_after):
            continue
        for target, names in units.items():
            if target in (source, 'owners', 'rng03'):
                continue
            target_names = names | cluster
            target_after = stats(target_names)
            if not fits(target_after):
                continue
            change = cross(source_names) + cross(target_names) - cross(units[source]) - cross(names)
            candidates.append({
                'functions': sorted(cluster), 'source': source, 'destination': target,
                'freed_source_function_slots': before['functions'] - source_after['functions'],
                'external_call_change': change, 'source_after': source_after,
                'destination_after': target_after,
            })
    candidates.sort(key=lambda x: (x['external_call_change'], -x['freed_source_function_slots']))
    owner_external_calls = 0
    for opaque in manifest['units']:
        if opaque['name'] not in ('rng03', 'owners'):
            continue
        owner_text = (root / opaque['path']).read_text()
        owner_definitions = {match.group(1) for match in FUNCTION.finditer(owner_text)}
        owner_external_calls += sum(name not in owner_definitions for name in CALL.findall(owner_text))
    return {
        'base_source_stats': before,
        'cluster_neighbors': neighbors,
        'baseline_external_calls': sum(cross(names) for names in units.values()) + owner_external_calls,
        'opaque_owner_external_calls': owner_external_calls,
        'base_units': {name: stats(names) for name, names in units.items()},
        'candidates': candidates,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--source', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    result = inspect(args.source)
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + '\n')
    print(json.dumps({'base': result['base_source_stats'],
                      'candidates': result['candidates'][:20]}, indent=2))


if __name__ == '__main__':
    main()
