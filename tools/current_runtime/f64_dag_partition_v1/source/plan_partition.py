"""Plan whole-function moves under unchanged source and module limits."""
import collections
import hashlib
import json
from pathlib import Path
import types

R = Path(__file__).resolve().parents[1]
BASIS = Path('/tmp/HeptaTorch-complex-fill-native-v1/materialized-v1/candidate')


def main():
    path = BASIS / 'tools/current_runtime/build.py'
    raw = path.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == '7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46'
    B = types.ModuleType('original_builder'); B.__file__ = str(path)
    exec(compile(raw, str(path), 'exec'), B.__dict__)
    source = BASIS / 'tools/current_runtime/source'
    manifest = json.loads((source / 'manifest.json').read_bytes())
    def read(p, want=None):
        raw = Path(p).read_bytes()
        if want is not None: assert hashlib.sha256(raw).hexdigest() == want
        return raw
    runtime, units, _ = B.check_sources(manifest, source, read)
    definitions = B.parse_source(runtime)['definitions']
    calls = {n: collections.Counter(x.decode() for x in B.CALL.findall(body)) for n, body in definitions.items()}
    stats = {n: B.parse_source(b'hia-asm.v1 hepta.hia.program.v8 one\n' + body) for n, body in definitions.items()}
    original = {n: e['name'] for e, _, p in units if e['name'] not in B.SUPPORT for n in p['definitions']}
    exports = {n: e['name'] for e, _, p in units for n in p['exports']}
    core = sorted(set(original.values()))
    support = {e['name']: {callee for targets in p['calls'].values() for callee in targets if callee not in p['definitions']}
               for e, _, p in units if e['name'] in B.SUPPORT}
    current = dict(original)
    initial = json.loads((R / 'partition-request-v2.json').read_bytes())
    fixed = {r['function'] for r in initial['moves']}
    for row in initial['moves']: current[row['function']] = row['to']

    def metrics(placement):
        by = {u: set() for u in core}
        for n, u in placement.items(): by[u].add(n)
        result = {}
        for u, local in by.items():
            targets = set().union(*(calls[n].keys() for n in local)) - local
            result[u] = {'unit': u, 'definitions': len(local), 'signatures': len(local) + len(targets),
                         'instructions': sum(stats[n]['instructions'] for n in local),
                         'blocks': sum(stats[n]['blocks'] for n in local),
                         'external_calls': sum(v for n in local for c, v in calls[n].items() if c not in local)}
        return result, by

    def acyclic(placement):
        providers = dict(exports); providers.update(placement)
        deps = {e['name']: set() for e, _, _ in units}
        for n, cs in calls.items():
            u = placement[n]
            deps[u].update(providers[c] for c in cs if providers[c] != u)
        for u, cs in support.items(): deps[u].update(providers[c] for c in cs)
        pending = dict(deps)
        while pending:
            ready = {u for u, ds in pending.items() if not ds.intersection(pending)}
            if not ready: return False
            for u in ready: pending.pop(u)
        return True

    assert acyclic(current)
    history = []
    while True:
        before, by = metrics(current)
        over = [u for u in core if before[u]['signatures'] > 256]
        if not over: break
        source_unit = max(over, key=lambda u: before[u]['signatures'])
        local = by[source_unit]
        called = set().union(*(calls[n].keys() for n in local))
        candidates = sorted(local - called - fixed, key=lambda n: (stats[n]['instructions'], n))
        best = None
        for name in candidates:
            for target in core:
                if target == source_unit: continue
                trial = dict(current); trial[name] = target
                candidate, _ = metrics(trial)
                t = candidate[target]
                if t['signatures'] > 256 or t['instructions'] > 8192 or t['blocks'] > 2560: continue
                if candidate[source_unit]['signatures'] >= before[source_unit]['signatures']: continue
                if sum(r['external_calls'] for r in candidate.values()) > 32768: continue
                if not acyclic(trial): continue
                score = (sum(r['external_calls'] for r in candidate.values()), candidate[target]['signatures'], stats[name]['instructions'], name, target)
                if best is None or score < best[0]: best = (score, name, target, trial, candidate)
        if best is None: raise RuntimeError('No single whole-function capacity move for ' + source_unit)
        _, name, target, current, after = best
        history.append({'function': name, 'from': source_unit, 'to': target,
                        'source_before': before[source_unit], 'source_after': after[source_unit],
                        'target_before': before[target], 'target_after': after[target]})
        print(json.dumps(history[-1], sort_keys=True), flush=True)
    final, _ = metrics(current)
    assert acyclic(current)
    moves = [{'function': n, 'from': original[n], 'to': current[n]} for n in definitions if current[n] != original[n]]
    request = {'name': 'partition-v4', 'basis_runtime_sha256': hashlib.sha256(runtime).hexdigest(), 'modified': {}, 'added': {}, 'moves': moves}
    report = {'status': 'STATIC_PLAN_WITHIN_ORIGINAL_ENVELOPES', 'moves': moves, 'additional_whole_moves': history,
              'units': list(final.values()), 'external_calls': sum(r['external_calls'] for r in final.values()),
              'runtime_bytes_unchanged': True, 'native_executed': False}
    for filename, value in [('partition-request-v4.json', request), ('partition-plan-v4.json', report)]:
        with (R / filename).open('x') as f: json.dump(value, f, indent=2, sort_keys=True); f.write('\n')
    print(json.dumps({'moves': len(moves), 'additional': len(history), 'external_calls': report['external_calls']}), flush=True)


if __name__ == '__main__': main()
