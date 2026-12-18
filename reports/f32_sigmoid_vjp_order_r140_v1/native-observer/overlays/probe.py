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
            opcode = spec['backward_opcode']
            need(opcode in (57, 58), 'explicit original ordinary or partial backward ABI')
            operations = {v['name']: v for v in spec['operations']}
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
            def backward(retain, label):
                status, results = o.issue(O.wire.packet([(opcode, last, seed, retain)]), label)
                result = dict(status=status, executed=True, opcode=opcode,
                    value=results[0]['value'] if status == 0 else None,
                    payload=list(struct.unpack('<4Q', results[0]['payload']))
                        if status == 0 and opcode == 58 else None,
                    complete_payload_hex=results[0]['payload'].hex() if status == 0 else None,
                    complete_Owner_rollback_verified=bool(status))
                if status == 0:
                    need(len(results) == 1 and results[0]['opcode'] == opcode and
                         results[0]['value'] == (0 if opcode == 58 else 1),
                         'complete original backward success response')
                    if opcode == 58:
                        need(result['payload'] == expected,
                             'every required graph node and distinct leaf visited exactly once')
                return result
            row['backward'] = backward(1, 'first-retained-backward')
            if row['backward']['status'] == 0:
                gradients, held_handles = {}, {}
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
                             'clear complete first-cycle gradient binding')
                need(o.one((53,))['value'] == 1, 'complete Owner after first backward and clear')
                row['second_backward'] = backward(0, 'second-freeing-backward')
                need(row['second_backward']['status'] == 0,
                     'second original backward consumes the retained graph')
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
                             'clear complete second-cycle gradient binding')
                need(o.one((53,))['value'] == 1, 'whole Owner after second backward and clear')
                before_freed = o.after['bytes']
                status3, results3 = o.issue(O.wire.packet([(opcode, last, seed, 0)]),
                                             'after-freed-backward')
                if opcode == 58:
                    need(status3 == 0 and len(results3) == 1 and results3[0]['opcode'] == 58 and
                         results3[0]['value'] == 10 and
                         list(struct.unpack('<4Q', results3[0]['payload'])) == [10, 0, 0, root_kind],
                         'freed partial58 returns runtime10, zero visited nodes and exact root kind')
                else:
                    need(status3 == 7 and results3 == [],
                         'freed ordinary57 retains the original transaction ABI')
                need(o.after['bytes'] == before_freed,
                     'freed graph backward preserves every original Owner byte')
                row['after_free'] = dict(status=status3,
                    value=results3[0]['value'] if status3 == 0 else None,
                    payload=list(struct.unpack('<4Q', results3[0]['payload'])) if status3 == 0 else None,
                    before=pin(before_freed), after=pin(o.after['bytes']), complete_Owner_equal=True)
                before_transactional = o.after['bytes']
                status4, results4 = o.issue(O.wire.packet([(57, last, seed, 0)]),
                                             'after-freed-original-transactional57')
                need(status4 == 7 and results4 == [] and o.after['bytes'] == before_transactional,
                     'original ordinary57 after-free ABI still rolls back every Owner byte')
                row['transactional_after_free'] = dict(status=status4, before=pin(before_transactional),
                    after=pin(o.after['bytes']), complete_Owner_rollback_verified=True)
        if not reached or row['backward']['status']:
            row['uncommitted_gradients'] = {}
            for name, value in spec['inputs'].items():
                if value['requires']:
                    g = o.one((91, tokens[name]))['value']
                    need(g == 0, 'refused original forward or backward leaves no gradient binding')
                    row['uncommitted_gradients'][name] = None
        row['seed_after'] = o.tensor(seed)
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
    need(plan['schema'] == 'heptatorch.lowrank-f32-sigmoid-order.literal-probes.r140.v1' and len(plan['cases']) == 16,
         'complete frozen low-rank sigmoid population')
    need({(c['elements'], c['backward_opcode']) for c in plan['cases']} ==
         {(n, b) for n in (1, 2, 7, 8, 9, 16, 32, 64) for b in (57, 58)} and
         all(c['rank'] == len(c['inputs']['a']['shape']) and 1 <= c['rank'] <= 4 and
             len(c['operations']) == 1 and c['operations'][0] ==
             dict(a='a', entry=3, kind='unary', name='y', operation=14) and
             c['seed']['dtype'] == 0 and c['inputs']['a']['dtype'] == 0
             for c in plan['cases']), 'exact low-rank sigmoid population and both original backward ABIs')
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
    report = dict(schema='heptatorch.lowrank-f32-sigmoid-order.retained-both-backward.actual-probe.r140.v1',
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
