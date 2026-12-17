#!/usr/bin/env python3
"""Observe exact public nonleaf chains without predicting any native values."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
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
    def guard_scope(token, scope_seed, scope_name):
        before_tensor = o.tensor(token)
        need(o.tensor(scope_seed)['shape'] == before_tensor['shape'],
             'negative partial seed has the actual root shape')
        for label, command in (
                ('partial-retain0', (58, token, scope_seed, 0)),
                ('partial-retain1', (58, token, scope_seed, 1)),
                ('fill-no-grad', (201, 1, 1, token, 0, 1, 0, 0))):
            before_owner = o.after['bytes']
            status, results = o.issue(O.wire.packet([command]), scope_name + '-' + label)
            need(status == 7 and results == [], 'explicit bounded graph-domain refusal')
            need(o.after['bytes'] == before_owner, 'every complete Owner byte rolled back')
            row.setdefault('guard_refusals', []).append(dict(
                scope=scope_name, operation=label, status=status,
                before=pin(before_owner), after=pin(o.after['bytes']),
                complete_Owner_rollback_verified=True))
            need(o.tensor(token) == before_tensor, 'entire guarded Tensor unchanged')
        need(o.one((53,))['value'] == 1, 'complete Owner audit after negative guards')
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
                if (spec['name'].endswith(('_tanh_matmul', '_sigmoid_matmul')) or
                        (spec['name'].endswith('_matmul_matmul') and operation['name'] == 'y')):
                    scope_seed = seed
                    if operation['kind'] == 'unary':
                        literal_seed = {**spec['inputs'][operation['a']], 'requires': 0}
                        scope_seed = create('guard-seed-' + operation['name'], literal_seed)
                        O.P.literal(literal_seed, o.tensor(scope_seed))
                    guard_scope(token, scope_seed, operation['kind'] + '-root')
                    if operation['kind'] == 'matmul':
                        suffix = o.one((170, 1, 15, token))['value']
                        need(suffix != 0, 'actual extra unary suffix for transitive boundary')
                        handles.append(suffix)
                        guard_scope(suffix, seed, 'suffix-over-two-matmul' if spec['name'].endswith('_matmul_matmul') else 'suffix-over-prefix-matmul')
                        release(suffix)
                        need(o.tensor(token) == observed['tensor'],
                             'whole original matmul restored after extra suffix release')
                    if scope_seed != seed:
                        release(scope_seed)
            row['operations'].append(observed)
        row['forward_chain_completed'] = reached
        if reached:
            status, results = o.issue(O.wire.packet([(57, last, seed, 0)]), 'ordinary-backward')
            row['backward'] = dict(status=status, executed=True,
                complete_Owner_rollback_verified=bool(status))
            if status == 0:
                need(len(results) == 1 and results[0]['value'] == 1,
                     'ordinary backward exact original success')
                gradients = {}
                for name, value in spec['inputs'].items():
                    if not value['requires']:
                        continue
                    g = o.one((91, tokens[name]))['value']
                    if g:
                        handles.append(g)
                        gradients[name] = o.tensor(g)
                    else:
                        gradients[name] = None
                row['gradients'] = gradients
                for name, value in spec['inputs'].items():
                    if value['requires']:
                        need(o.one((92, tokens[name], 0))['value'] == 1,
                             'clear complete leaf gradient binding')
                need(o.one((53,))['value'] == 1, 'complete Owner after backward and clear')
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
    need(len(plan['cases']) == 16, 'complete literal highrank chain probe population')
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
    report = dict(schema='heptatorch.rankn-nonleaf-f64.actual-gap-probe.v1',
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
