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
            row['before_partial'] = graph_state()
            old_root = row['before_partial']['nodes'][spec['held_root']]
            need(old_root['kind'] == 25 and old_root['incoming'] > 0 and
                 old_root['saved_left'] and old_root['saved_right'] and old_root['released'] == 0,
                 'actual direct matmul is held by the already constructed child')
            first = partial(root, root_seed, spec['partial_retain'], 'held-root-partial58')
            row['first_partial'] = first
            row['backward'] = dict(status=first['status'], executed=True)
            need(first['status'] == first['value'] == 0 and first['payload'] == [0, 3, 2, 0],
                 'held direct matmul visits itself and its two distinct required leaves')
            first['gradients'] = gradients()
            row['after_partial'] = graph_state()
            new_root = row['after_partial']['nodes'][spec['held_root']]
            need(new_root['node'] == old_root['node'] and new_root['incarnation'] == old_root['incarnation']
                 and new_root['incoming'] == old_root['incoming'],
                 'same held root incarnation and incoming edges after partial58')
            need(new_root['released'] == 1 - spec['partial_retain'],
                 'Saved release follows exact partial retain choice')
            need((new_root['saved_left'], new_root['saved_right']) ==
                 ((old_root['saved_left'], old_root['saved_right']) if spec['partial_retain'] else (0, 0)),
                 'all original root Saved handles retained or released together')
            child_is_matmul = spec['operations'][-1]['kind'] == 'matmul'
            child_kind = 25 if child_is_matmul else spec['operations'][-1]['operation']
            child = partial(last, seed, 0, 'held-child-ready-queue-partial58')
            row['child_backward'] = child
            if spec['partial_retain']:
                expected = [0, 5, 3, 0] if child_is_matmul else [0, 4, 2, 0]
                need(child['status'] == child['value'] == 0 and child['payload'] == expected,
                     'child partial58 consumes each ready node and every distinct required leaf')
            else:
                expected = [10, 2, 1, 25] if child_is_matmul else [10, 1, 0, 25]
                need(child['status'] == 0 and child['value'] == 10 and child['payload'] == expected,
                     'child partial58 commits earlier ready nodes before the freed-root runtime10')
                need(not child['complete_Owner_equal'],
                     'visited child Saved and committed leaves persist across the later runtime10')
            child['gradients'] = gradients()
            row['after_child'] = graph_state()
            freed = partial(root, root_seed, 0, 'after-freed-held-root-partial58')
            row['after_free_root'] = freed
            need(freed['status'] == 0 and freed['value'] == 10 and freed['payload'] == [10, 0, 0, 25],
                 'freed held-root partial58 keeps original committed runtime10 protocol')
            need(freed['complete_Owner_equal'], 'no node visited and every Owner byte unchanged for freed root')
            freed['gradients'] = gradients()
            child_freed = partial(last, seed, 0, 'after-freed-child-ready-queue-partial58')
            need(child_freed['status'] == 0 and child_freed['value'] == 10 and
                 child_freed['payload'] == [10, 0, 0, child_kind] and child_freed['complete_Owner_equal'],
                 'already visited child partial58 reports its own freed kind without changing any Owner byte')
            child_freed['gradients'] = gradients()
            row['after_free_child'] = child_freed
            row['after_freed'] = graph_state()
            row['root_seed_after'] = o.tensor(root_seed)
            row['seed_after'] = o.tensor(seed)
            for name, value in spec['inputs'].items():
                if value['requires']:
                    need(o.one((92, tokens[name], 0))['value'] == 1,
                         'clear every actual leaf gradient after all held-root phases')
            need(o.one((53,))['value'] == 1, 'complete Owner after held-root tests and leaf clear')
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
    need(len(plan['cases']) == 8, 'complete frozen held-root partial58 population')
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
    report = dict(schema='heptatorch.rankn-held-partial58.ready-queue-child.actual-probe.v1',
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

if __name__ == '__main__':
    raise SystemExit(main())
