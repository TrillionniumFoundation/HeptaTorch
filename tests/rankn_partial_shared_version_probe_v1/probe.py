#!/usr/bin/env python3
"""Observe exact public nonleaf chains without predicting any native values."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import sys
import traceback

HERE = Path(__file__).resolve().parent
def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module
O = load(HERE / 'owner.py', 'unchanged_rankn_whole_owner')
need, pin, save = O.P.need, O.pin, O.P.save

def observe(binary, output, spec):
    o = O.Observer(binary, output, O.wire, O.memory, O.life)
    row = dict(name=spec['name'], spec=spec, status='FAIL_OBSERVATION',
               operations=[], backward=None, error=None)
    handles = []
    tokens = {}
    def create(name, value):
        token, created = o.create(value)
        tokens[name] = token
        handles.extend(created)
        return token
    def release(token):
        if token in handles:
            o.release(token)
            handles.remove(token)
    try:
        need(o.one((53,))['value'] == 1, 'original complete Owner audit before inputs')
        row['inputs'] = {}
        for name, value in spec['inputs'].items():
            token = create(name, value)
            actual = o.tensor(token)
            O.P.literal(value, actual)
            row['inputs'][name] = actual
        seed = create('seed', spec['seed'])
        row['seed'] = o.tensor(seed)
        initial = O.life.capture(O.memory, o.after['bytes'])
        row['initial_lifetime'] = initial
        reached = True
        last = None
        for operation in spec['operations']:
            if not reached:
                row['operations'].append(dict(operation=operation, executed=False,
                    reason='prior public operation refused; no fabricated result handle'))
                continue
            if operation['kind'] == 'matmul':
                command = (32, tokens[operation['a']], tokens[operation['b']])
            elif operation['entry'] == 170:
                command = (170, 1, operation['operation'], tokens[operation['a']])
            else:
                command = (3, operation['operation'], tokens[operation['a']])
            status, results = o.issue(O.wire.packet([command]), operation['name'])
            observed = dict(operation=operation, executed=True, status=status)
            if status:
                observed['complete_Owner_rollback_verified'] = True
                reached = False
            else:
                need(len(results) == 1 and results[0]['opcode'] == command[0],
                     'one complete original public response')
                token = results[0]['value']
                need(token != 0, 'actual public result handle')
                tokens[operation['name']] = token
                handles.append(token)
                last = token
                observed['tensor'] = o.tensor(token)
                need(o.one((53,))['value'] == 1, 'complete Owner after successful graph operation')
            row['operations'].append(observed)
        row['forward_chain_completed'] = reached
        if reached:
            operations = {v['name']: v for v in spec['operations']}
            need(all(v['requires'] == 1 for v in spec['inputs'].values()),
                 'exact frozen all-required literal graph population')
            ready = [spec['operations'][-1]['name']]
            visited, leaves = set(), set()
            while ready:
                name = ready.pop()
                if name in visited:
                    continue
                visited.add(name)
                if name in spec['inputs']:
                    leaves.add(name)
                else:
                    operation = operations[name]
                    ready.append(operation['a'])
                    if operation['kind'] == 'matmul':
                        ready.append(operation['b'])
            expected = [0, len(visited), len(leaves), 0]
            last_operation = spec['operations'][-1]
            root_kind = 25 if last_operation['kind'] == 'matmul' else last_operation['operation']
            row['literal_reachable_nodes'] = sorted(visited)
            row['literal_required_leaves'] = sorted(leaves)
            status, results = o.issue(O.wire.packet([(58, last, seed, 1)]), 'first-retained-partial58')
            row['backward'] = dict(status=status, executed=True,
                value=results[0]['value'] if status == 0 else None,
                payload=list(struct.unpack('<4Q', results[0]['payload'])) if status == 0 else None,
                complete_Owner_rollback_verified=bool(status))
            if status == 0:
                need(len(results) == 1 and results[0]['opcode'] == 58 and results[0]['value'] == 0 and
                     row['backward']['payload'] == expected,
                     'partial58 visits every actual required graph node and distinct leaf exactly once')
                gradients = {}
                held_handles = {}
                for name, value in spec['inputs'].items():
                    if not value['requires']:
                        continue
                    g = o.one((91, tokens[name]))['value']
                    if g:
                        handles.append(g)
                        held_handles[name] = g
                        gradients[name] = o.tensor(g)
                    else:
                        gradients[name] = None
                row['gradients'] = gradients
                for name, value in spec['inputs'].items():
                    if value['requires']:
                        need(o.one((92, tokens[name], 0))['value'] == 1,
                             'clear complete leaf gradient binding')
                need(o.one((53,))['value'] == 1, 'complete Owner after backward and clear')
                status2, results2 = o.issue(O.wire.packet([(58, last, seed, 0)]),
                                             'second-freeing-partial58')
                row['second_backward'] = dict(status=status2, executed=True,
                    value=results2[0]['value'] if status2 == 0 else None,
                    payload=list(struct.unpack('<4Q', results2[0]['payload'])) if status2 == 0 else None,
                    complete_Owner_rollback_verified=bool(status2))
                need(status2 == 0 and len(results2) == 1 and results2[0]['opcode'] == 58 and
                     results2[0]['value'] == 0 and row['second_backward']['payload'] == expected,
                     'second partial58 consumes every ready node in the retained graph')
                second_gradients = {}
                for name, value in spec['inputs'].items():
                    if not value['requires']:
                        continue
                    g = o.one((91, tokens[name]))['value']
                    if g:
                        handles.append(g)
                        second_gradients[name] = o.tensor(g)
                    else:
                        second_gradients[name] = None
                row['second_gradients'] = second_gradients
                row['held'] = {name: o.tensor(token) for name, token in held_handles.items()}
                for name, value in spec['inputs'].items():
                    if value['requires']:
                        need(o.one((92, tokens[name], 0))['value'] == 1,
                             'clear the complete second-cycle leaf gradient binding')
                need(o.one((53,))['value'] == 1, 'whole Owner after second backward and clear')
                before_freed = o.after['bytes']
                status3, results3 = o.issue(O.wire.packet([(58, last, seed, 0)]),
                                             'after-freed-partial58')
                need(status3 == 0 and len(results3) == 1 and results3[0]['opcode'] == 58 and
                     results3[0]['value'] == 10 and
                     list(struct.unpack('<4Q', results3[0]['payload'])) == [10, 0, 0, root_kind],
                     'freed graph partial58 returns runtime10, no visited nodes, and its actual root kind')
                need(o.after['bytes'] == before_freed, 'freed-graph partial result preserves every Owner byte')
                row['after_free'] = dict(status=status3, value=results3[0]['value'],
                    payload=list(struct.unpack('<4Q', results3[0]['payload'])), before=pin(before_freed),
                    after=pin(o.after['bytes']), complete_Owner_equal=True)
                before_transactional = o.after['bytes']
                status4, results4 = o.issue(O.wire.packet([(57, last, seed, 0)]),
                                             'after-freed-existing-transactional57')
                need(status4 == 7 and results4 == [] and o.after['bytes'] == before_transactional,
                     'the unchanged existing ordinary57 ABI still completely rolls back')
                row['transactional_after_free'] = dict(status=status4, before=pin(before_transactional),
                    after=pin(o.after['bytes']), complete_Owner_rollback_verified=True)
        for token in list(reversed(handles)):
            release(token)
        need(o.one((53,))['value'] == 1, 'original full active Owner after all releases')
        row['final_lifetime'] = O.life.finish(O.memory, o.after['bytes'], initial)
        row['status'] = 'PASS_COMPLETE_OBSERVATION_ONLY'
    except BaseException:
        row['error'] = traceback.format_exc()
    finally:
        for token in list(reversed(handles)):
            try:
                release(token)
            except BaseException:
                row.setdefault('cleanup_errors', []).append(traceback.format_exc())
                break
        try:
            o.finish()
        except BaseException:
            row['finish_error'] = traceback.format_exc()
            row['status'] = 'FAIL_OBSERVATION'
        row.update(frames=len(o.frames), complete_Owner_endpoints=2 * len(o.frames),
                   actual_pid=o.s.pid, native_exit_code=o.s.exit_code)
        if o.s.exit_code != 0:
            row['status'] = 'FAIL_OBSERVATION'
        save(output / 'report.json', row)
    return row

def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and
         sys.flags.dont_write_bytecode, 'actual isolated observer with assertions')
    parser = argparse.ArgumentParser(allow_abbrev=False)
    for name in ['build', 'output']:
        parser.add_argument('--' + name, type=Path, required=True)
    parser.add_argument('--identity', type=Path, required=True)
    args = parser.parse_args()
    source = (args.build / 'runtime.hepta').read_bytes()
    image = (args.build / 'heptatorch').read_bytes()
    build_raw = (args.build / 'build.json').read_bytes()
    build = json.loads(build_raw)
    identity_raw = args.identity.read_bytes()
    identity = json.loads(identity_raw)
    need(pin(source) == identity['source'] and pin(image) == identity['native'],
         'exact selected image and complete source identity')
    need(build['status'] == 'PASS_NATIVE_BUILD_ONLY' and
         build['source_sha256'] == pin(source)['sha256'] and
         build['native_sha256'] == pin(image)['sha256'] and
         not build['objects_reused'] and build['all_inputs_unchanged'],
         'exact cold build metadata, with no transferred numerical qualification')
    inputs = {p.relative_to(HERE).as_posix(): pin(p.read_bytes())
              for p in HERE.rglob('*') if p.is_file()}
    plan_raw = (HERE / 'cases.json').read_bytes()
    plan = json.loads(plan_raw)
    need(len(plan['cases']) == 20 and sum(c['mode'] == 'shared' for c in plan['cases']) == 12 and sum(c['mode'] == 'version6' for c in plan['cases']) == 8, 'complete frozen shared and version6 population')
    args.output.mkdir(parents=True, exist_ok=False)
    rows = []
    for index, spec in enumerate(plan['cases']):
        row = observe(args.build / 'heptatorch', args.output / ('%03d' % index), spec)
        rows.append(row)
        print(json.dumps(dict(index=index, name=row['name'], status=row['status'],
            operations=[dict(executed=x['executed'], status=x.get('status'))
                        for x in row['operations']], error=row['error'])), flush=True)
    for name, expected in inputs.items():
        need(pin((HERE / name).read_bytes()) == expected, 'whole unchanged observer source ' + name)
    need((args.build / 'runtime.hepta').read_bytes() == source and
         (args.build / 'heptatorch').read_bytes() == image and
         (args.build / 'build.json').read_bytes() == build_raw and
         args.identity.read_bytes() == identity_raw,
         'whole original image and identity reread unchanged')
    failed = [r['name'] for r in rows if r['status'] != 'PASS_COMPLETE_OBSERVATION_ONLY']
    incomplete = [r['name'] for r in rows if not r.get('forward_chain_completed') or
                  not r['backward'] or r['backward']['status'] != 0]
    report = dict(schema='heptatorch.rankn-partial58-shared-version.actual-probe.v1',
        status='PASS_COMPLETE_OBSERVATION_ONLY' if not failed else 'FAIL_OBSERVATION',
        observation_failed=failed, functionality_incomplete=incomplete, cases=len(rows),
        rows=rows, source=pin(source), native=pin(image), build=pin(build_raw),
        plan=pin(plan_raw), inputs=inputs, original_basis=O.PINS,
        observer_inverse=O.INVERSE, native_executed=True, Torch_executed=False,
        numerical_reference_compared=False, full_pytorch_rewrite_complete=False,
        frames=sum(r['frames'] for r in rows),
        complete_Owner_endpoints=sum(r['complete_Owner_endpoints'] for r in rows))
    save(args.output / 'report.json', report)
    print(json.dumps({k: report[k] for k in ['status', 'cases', 'observation_failed',
        'functionality_incomplete', 'frames', 'complete_Owner_endpoints']}), flush=True)
    return int(bool(failed))

def observe_version(binary, output, spec):
    o = O.Observer(binary, output, O.wire, O.memory, O.life)
    row = dict(name=spec['name'], spec=spec, status='FAIL_OBSERVATION',
               operations=[], backward=None, error=None)
    handles = []
    tokens = {}
    def create(name, value):
        token, created = o.create(value)
        tokens[name] = token
        handles.extend(created)
        return token
    def release(token):
        if token in handles:
            o.release(token)
            handles.remove(token)
    try:
        need(o.one((53,))['value'] == 1, 'original complete Owner audit before inputs')
        row['inputs'] = {}
        for name, value in spec['inputs'].items():
            token = create(name, value)
            actual = o.tensor(token)
            O.P.literal(value, actual)
            row['inputs'][name] = actual
        seed = create('seed', spec['seed'])
        row['seed'] = o.tensor(seed)
        root_seed = create('root_seed', spec['root_seed'])
        row['root_seed'] = o.tensor(root_seed)
        initial = O.life.capture(O.memory, o.after['bytes'])
        row['initial_lifetime'] = initial
        reached = True
        last = None
        for operation in spec['operations']:
            if not reached:
                row['operations'].append(dict(operation=operation, executed=False,
                    reason='prior public operation refused; no fabricated result handle'))
                continue
            if operation['kind'] == 'matmul':
                command = (32, tokens[operation['a']], tokens[operation['b']])
            elif operation['entry'] == 170:
                command = (170, 1, operation['operation'], tokens[operation['a']])
            else:
                command = (3, operation['operation'], tokens[operation['a']])
            status, results = o.issue(O.wire.packet([command]), operation['name'])
            observed = dict(operation=operation, executed=True, status=status)
            if status:
                observed['complete_Owner_rollback_verified'] = True
                reached = False
            else:
                need(len(results) == 1 and results[0]['opcode'] == command[0],
                     'one complete original public response')
                token = results[0]['value']
                need(token != 0, 'actual public result handle')
                tokens[operation['name']] = token
                handles.append(token)
                last = token
                observed['tensor'] = o.tensor(token)
                need(o.one((53,))['value'] == 1, 'complete Owner after successful graph operation')
            row['operations'].append(observed)
        row['forward_chain_completed'] = reached
        if reached:
            root = tokens[spec['held_root']]
            def gradients():
                values = {}
                for name, value in spec['inputs'].items():
                    if not value['requires']:
                        continue
                    g = o.one((91, tokens[name]))['value']
                    if g:
                        handles.append(g)
                        values[name] = o.tensor(g)
                        release(g)
                    else:
                        values[name] = None
                need(o.one((53,))['value'] == 1, 'complete Owner after each entire gradient census')
                return values
            def graph_state():
                raw = o.after['bytes']
                captured = O.life.capture(O.memory, raw)
                memory = O.memory.Memory(raw)
                nodes = {}
                for name in [spec['held_root'], spec['operations'][-1]['name']]:
                    node = memory.row(1, tokens[name])[6]
                    words = captured['complete_descriptor_words'][str(node)]
                    nodes[name] = dict(node=node, incarnation=words[40], kind=words[5],
                        incoming=words[26], saved_left=words[35], saved_right=words[36],
                        saved_output=words[37], released=words[41], complete_words=words)
                return dict(nodes=nodes, complete_lifetime=captured, Owner=pin(raw))
            def partial(target, incoming, retain, label):
                before = o.after['bytes']
                status, results = o.issue(O.wire.packet([(58, target, incoming, retain)]), label)
                value, payload = None, None
                if status == 0:
                    need(len(results) == 1 and results[0]['opcode'] == 58 and
                         len(results[0]['payload']) == 32, 'one original complete partial58 result')
                    value = results[0]['value']
                    payload = list(struct.unpack('<4Q', results[0]['payload']))
                return dict(status=status, value=value, payload=payload, executed=True,
                    before=pin(before), after=pin(o.after['bytes']),
                    complete_Owner_equal=(before == o.after['bytes']),
                    complete_Owner_rollback_verified=bool(status))
            mutation = spec['mutation']
            need(mutation['kind'] == 'fill' and mutation['no_grad'] == 1,
                 'explicit unchanged public no-grad fill protocol')
            word = struct.unpack('<Q', struct.pack('<d', mutation['value']))[0]
            result = o.one((201, 1, 1, tokens[mutation['input']], word, 1, 0, 0))
            row['mutation'] = dict(operation=mutation, value=result['value'])
            row['inputs_after_mutation'] = {name:o.tensor(tokens[name]) for name in spec['inputs']}
            need(row['inputs_after_mutation'][mutation['input']]['version'] ==
                 row['inputs'][mutation['input']]['version'] + 1,
                 'one actual native no-grad input version increment')
            row['before_partial'] = graph_state()
            old_root = row['before_partial']['nodes'][spec['held_root']]
            need(old_root['kind'] == 25 and old_root['incoming'] > 0 and
                 old_root['saved_left'] and old_root['saved_right'] and old_root['released'] == 0,
                 'actual held root has unreleased Saved operands after the version mutation')
            child_is_matmul = spec['operations'][-1]['kind'] == 'matmul'
            child_name = spec['operations'][-1]['name']
            child_kind = 25 if child_is_matmul else spec['operations'][-1]['operation']
            expected = [6, 2, 1, 25] if child_is_matmul else [6, 1, 0, 25]
            first = partial(last, seed, spec['partial_retain'], 'late-version6-first-child-partial58')
            row['first_error'] = first
            row['backward'] = dict(status=first['status'], value=first['value'], executed=True)
            need(first['status'] == 0 and first['value'] == 6 and first['payload'] == expected,
                 'ready child and earlier leaves commit before the later Saved version6 failure')
            if child_is_matmul or not spec['partial_retain']:
                need(not first['complete_Owner_equal'], 'earlier leaf or Saved commits remain after version6')
            first['gradients'] = gradients()
            row['after_first_error'] = graph_state()
            same_root = row['after_first_error']['nodes'][spec['held_root']]
            need((same_root['node'],same_root['incarnation'],same_root['incoming'],
                  same_root['saved_left'],same_root['saved_right'],same_root['released']) ==
                 (old_root['node'],old_root['incarnation'],old_root['incoming'],
                  old_root['saved_left'],old_root['saved_right'],0),
                 'failing root preserves every original Saved handle and graph identity')
            child = row['after_first_error']['nodes'][child_name]
            need(child['released'] == 1 - spec['partial_retain'],
                 'visited child Saved follows explicit retain policy before the later version error')
            root = partial(tokens[spec['held_root']], root_seed, 0, 'early-version6-root-partial58')
            row['root_error'] = root
            need(root['status'] == 0 and root['value'] == 6 and root['payload'] == [6, 0, 0, 25]
                 and root['complete_Owner_equal'],
                 'root Saved version6 fails before visiting any node and preserves every Owner byte')
            root['gradients'] = gradients()
            second = partial(last, seed, spec['partial_retain'], 'second-version6-child-partial58')
            row['second_error'] = second
            if spec['partial_retain']:
                need(second['status'] == 0 and second['value'] == 6 and second['payload'] == expected,
                     'retained child revisits ready nodes and commits earlier leaf contribution again')
            else:
                need(second['status'] == 0 and second['value'] == 10 and
                     second['payload'] == [10, 0, 0, child_kind] and second['complete_Owner_equal'],
                     'consumed child returns runtime10 without changing any Owner byte')
            second['gradients'] = gradients()
            row['after_second_error'] = graph_state()
            row['root_seed_after'] = o.tensor(root_seed)
            row['seed_after'] = o.tensor(seed)
            for name,value in spec['inputs'].items():
                if value['requires']:
                    need(o.one((92, tokens[name], 0))['value'] == 1,
                         'clear every partial leaf binding after all version-error phases')
            need(o.one((53,))['value'] == 1, 'complete Owner after version-error tests and leaf clear')
        for token in list(reversed(handles)):
            release(token)
        need(o.one((53,))['value'] == 1, 'original full active Owner after all releases')
        row['final_lifetime'] = O.life.finish(O.memory, o.after['bytes'], initial)
        row['status'] = 'PASS_COMPLETE_OBSERVATION_ONLY'
    except BaseException:
        row['error'] = traceback.format_exc()
    finally:
        for token in list(reversed(handles)):
            try:
                release(token)
            except BaseException:
                row.setdefault('cleanup_errors', []).append(traceback.format_exc())
                break
        try:
            o.finish()
        except BaseException:
            row['finish_error'] = traceback.format_exc()
            row['status'] = 'FAIL_OBSERVATION'
        row.update(frames=len(o.frames), complete_Owner_endpoints=2 * len(o.frames),
                   actual_pid=o.s.pid, native_exit_code=o.s.exit_code)
        if o.s.exit_code != 0:
            row['status'] = 'FAIL_OBSERVATION'
        save(output / 'report.json', row)
    return row

observe_shared_original = observe

def observe(binary, output, spec):
    if spec['mode'] == 'shared':
        return observe_shared_original(binary, output, spec)
    need(spec['mode'] == 'version6', 'exact declared shared or version6 scope')
    return observe_version(binary, output, spec)

if __name__ == '__main__':
    raise SystemExit(main())
