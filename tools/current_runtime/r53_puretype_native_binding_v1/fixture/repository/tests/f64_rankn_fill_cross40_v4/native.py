#!/usr/bin/env python3
"""Observe all literal forty rank-N fill cases with the complete original Owner reader."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import stat
import struct
import sys
import traceback

HERE = Path(__file__).resolve().parent
CASE_SHA = '1906502d4a96158f4b42ef2e10d8e10420f2c24e3dba0091f55da224ea352565'
OWNER_SHA = '8d08af02cb71ecdf82bcb1ae3e17fe21e83480d474097297e1787cdd66b1ac80'
BASIS_SHA = '9f806291266d2eb6fbb00a9eed671a23c9a6f44b565e8ed1890ad1f9de14270f'
PUBLIC_FIELDS = ('dtype', 'element_size', 'shape', 'strides', 'numel', 'storage_offset',
                 'storage_bytes', 'version', 'requires_grad', 'is_leaf', 'is_view',
                 'retains_grad', 'logical_hex', 'storage_hex')


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def read(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and not path.is_symlink() and before.st_nlink == 1,
         'ordinary complete input ' + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    need(len(raw) == before.st_size and all(getattr(before, key) == getattr(after, key)
         for key in ('st_dev', 'st_ino', 'st_mode', 'st_size', 'st_mtime_ns', 'st_ctime_ns')),
         'stable entire input ' + str(path))
    return raw


def save(path, value):
    path.write_text(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n')


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def check_fill(before, after, value):
    need(before['dtype'] == after['dtype'] == 4 and before['element_size'] == 8,
         'this independent literal fill scope is F64')
    packed = struct.pack('<d', value)
    physical = bytearray.fromhex(before['storage_hex'])
    for index in range(before['numel']):
        rest = index
        offset = before['storage_offset']
        for dimension, step in reversed(list(zip(before['shape'], before['strides']))):
            offset += (rest % dimension) * step
            rest //= dimension
        need(rest == 0 and 0 <= offset * 8 <= len(physical) - 8,
             'each literal fill address belongs to the original complete physical Storage')
        physical[offset * 8:(offset + 1) * 8] = packed
    expected = dict(before, version=before['version'] + 1,
                    logical_hex=(packed * before['numel']).hex(), storage_hex=physical.hex())
    need(after == expected,
         'one Version increment and only the literal addressed bytes change; full descriptor and geometry preserved')


def case(binary, out, spec, O):
    n = O.Observer(binary, out, O.wire, O.memory, O.life)
    row = dict(name=spec['name'], spec=spec, status='FAIL', error=None, snapshots={},
               fills=[], guards=[], gradient_cycles=[], backward_attempts=0,
               successful_backward_operations=0, saved_version_refusals=0, freed_graph_refusals=0)
    handles, released, nodes, held = [], set(), {}, {}

    def audit(stage):
        need(n.one((53,))['value'] == 1, 'complete original native Owner audit at ' + stage)
        row.setdefault('live_owner_audits', []).append(stage)

    def no_binding(name):
        node = O.memory.Memory(n.after['bytes']).node(nodes[name])
        need(node[45] == node[48] == node[49] == 0,
             'no partial gradient binding, descriptor, or incarnation for ' + name)

    def gradients(stage):
        group = {}
        for name in ('a', 'b'):
            if not spec[name]['requires']:
                no_binding(name)
                group[name] = None
                continue
            if name not in held:
                token = n.one((91, nodes[name]))['value']
                need(token != 0 and token not in handles, 'one actual held public gradient token')
                held[name] = token
                handles.insert(0, token)
            observed = n.tensor(held[name])
            memory = O.memory.Memory(n.after['bytes'])
            leaf, grad = memory.node(nodes[name]), memory.node(held[name])
            tensor_row = memory.row(1, held[name])
            need(leaf[45] == 1 and leaf[48] == tensor_row[6] and leaf[49] == grad[40]
                 and grad[50] == 1, 'same held gradient descriptor and incarnation remain privately bound')
            need(observed['shape'] == spec[name]['shape'] and observed['dtype'] == 4
                 and not observed['requires_grad'] and observed['is_leaf'] and not observed['is_view'],
                 'complete public gradient geometry and flags')
            group[name] = observed
        row['gradient_cycles'].append(dict(stage=stage, tensors=group))

    def backward(retain, stage, expected):
        row['backward_attempts'] += 1
        status, records = n.issue(O.wire.packet([(57, nodes['y'], nodes['seed'], retain)]), stage)
        need(status == expected, 'exact declared backward status at ' + stage)
        if status == 0:
            need(len(records) == 1 and records[0]['opcode'] == 57 and not records[0]['payload'],
                 'one actual successful original backward response')
            row['successful_backward_operations'] += 1
        else:
            need(not records, 'backward refusal has no result records and complete Owner rollback')
            need(status in (6, 7), 'saved Version and freed graph remain distinct statuses')
            row['saved_version_refusals' if status == 6 else 'freed_graph_refusals'] += 1
        return status

    try:
        a, acquired = n.create(spec['a'])
        nodes['a'] = a
        handles += acquired
        observed = n.tensor(a)
        O.P.literal(spec['a'], observed)
        row['snapshots']['input_a'] = observed
        initial = O.life.capture(O.memory, n.after['bytes'])
        row['lifetime_before_graph'] = initial
        if spec['kind'] == 'graph':
            for name in ('b', 'seed'):
                token, acquired = n.create(spec[name])
                nodes[name] = token
                handles += acquired
                observed = n.tensor(token)
                O.P.literal(spec[name], observed)
                row['snapshots']['input_b' if name == 'b' else 'seed'] = observed
            nodes['y'] = n.one((32, a, nodes['b']))['value']
            handles.insert(0, nodes['y'])
            observed = n.tensor(nodes['y'])
            row['snapshots']['output'] = observed
            need(observed['shape'] == spec['output_shape'] and observed['dtype'] == 4
                 and observed['requires_grad'] and not observed['is_leaf'] and not observed['is_view'],
                 'complete literal high-rank matmul output geometry and graph flags')
            audit('live_graph_before_fill')
            if spec['first_backward'] != 'none':
                need(spec['first_backward'] in ('retain', 'release'), 'literal first backward domain')
                backward(int(spec['first_backward'] == 'retain'), 'before_fill', 0)
                gradients('before_fill')
                audit('private_and_held_gradients_before_fill')
            target = nodes[spec['target']]
        else:
            need(spec['kind'] == 'leaf', 'complete literal kinds')
            target = a
        before = n.tensor(target)
        row['snapshots']['target_before'] = before
        for index, value in enumerate(spec['fill_values']):
            word = struct.unpack('<Q', struct.pack('<d', value))[0]
            command = (201, 1, 1, target, word, 1, 0, 0)
            status, records = n.issue(O.wire.packet([command]), 'no_grad_fill_' + str(index))
            need(status == 0 and len(records) == 1 and records[0]['opcode'] == 201
                 and records[0]['value'] == 1 and not records[0]['payload'],
                 'actual accepted original opcode201 F64 no-grad fill')
            after = n.tensor(target)
            check_fill(before, after, value)
            row['fills'].append(dict(value=value, status=status, snapshot=after))
            before = after
            if index == 0:
                guards = [('no_grad_noncanonical', 5, 2, 7), ('version', 1, 2, 7),
                          ('action', 2, 2, 7), ('reserved6', 6, 1, 7), ('reserved7', 7, 1, 7)]
                if before['requires_grad']:
                    guards.append(('requires_grad_without_no_grad', 5, 0, 5))
                for label, position, replacement, expected in guards:
                    wrong = list(command)
                    wrong[position] = replacement
                    status, records = n.issue(O.wire.packet([wrong]), 'fill_guard_' + label)
                    need(status == expected and not records, 'exact fill refusal domain ' + label)
                    need(n.tensor(target) == before,
                         'all fields, private geometry, and physical bytes unchanged after refused fill ' + label)
                    row['guards'].append(dict(label=label, observed_status=status,
                                              expected_status=expected, complete_Owner_rollback=True))
        if spec['kind'] == 'graph':
            expected = spec['expected_backward_status']
            previous_held = row['gradient_cycles'][-1]['tensors'] if held else None
            row['backward_status'] = backward(0, 'after_fill', expected)
            if expected == 0:
                gradients('after_fill')
            elif held:
                gradients('after_refused_backward')
                need(row['gradient_cycles'][-1]['tensors'] == previous_held,
                     'every held gradient byte, descriptor, Version, and layout unchanged after refusal')
            else:
                no_binding('a')
                no_binding('b')
            final = n.tensor(target)
            row['snapshots']['target_after_backward'] = final
            need({k: v for k, v in final.items() if k != 'node_words'}
                 == {k: v for k, v in before.items() if k != 'node_words'},
                 'backward preserves every public target field and complete registered geometry')
            audit('after_fill_backward_boundary')
        for token in handles:
            if token not in released:
                n.release(token)
                released.add(token)
        audit('all_public_handles_released')
        row['final_complete_lifetime'] = O.life.finish(O.memory, n.after['bytes'], initial)
        row['status'] = 'PASS_COMPLETE_RANKN_FILL40_CASE'
    except BaseException:
        row['error'] = traceback.format_exc()
    finally:
        for token in handles:
            if token not in released:
                try:
                    n.release(token)
                    released.add(token)
                except BaseException:
                    row.setdefault('cleanup_errors', []).append(traceback.format_exc())
                    break
        try:
            n.finish()
        except BaseException:
            row['finish_error'] = traceback.format_exc()
            row['status'] = 'FAIL'
        row['frames'] = len(n.frames)
        row['complete_Owner_endpoints'] = 2 * len(n.frames)
        row['actual_pid'] = n.s.pid
        row['native_exit_code'] = n.s.exit_code
        if row['native_exit_code'] != 0:
            row['status'] = 'FAIL'
        save(out / 'report.json', row)
    return row


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'actual Python -I -S -B with assertions enabled')
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--identity', type=Path, required=True)
    parser.add_argument('--identity-sha256', required=True)
    parser.add_argument('--source-index-sha256', required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    index_raw = read(HERE / 'source-index.json')
    need(pin(index_raw)['sha256'] == args.source_index_sha256, 'entire externally frozen observer index')
    index = json.loads(index_raw)
    files = {p.relative_to(HERE).as_posix() for p in HERE.rglob('*') if p.is_file()}
    need(files == set(index['files']) | {'source-index.json'}, 'complete observer package census')
    inputs = {str(HERE / 'source-index.json'): pin(index_raw)}
    for name, expected in index['files'].items():
        need(pin(read(HERE / name)) == expected, 'entire observer input ' + name)
        inputs[str(HERE / name)] = expected
    need(pin(read(HERE / 'owner.py'))['sha256'] == OWNER_SHA
         and pin(read(HERE / 'observer-basis-pins.json'))['sha256'] == BASIS_SHA,
         'the exact complete original Owner implementation and all nineteen unchanged dependencies')
    plan_raw = read(HERE / 'cases.json')
    plan = json.loads(plan_raw)
    need(pin(plan_raw)['sha256'] == CASE_SHA and len(plan['cases']) == 40
         and plan['population'] == dict(graph=24, leaf=16, ranks=[5, 64]),
         'all forty original literal cases and both complete rank populations')
    identity_raw = read(args.identity)
    need(pin(identity_raw)['sha256'] == args.identity_sha256, 'entire externally frozen actual image identity')
    identity = json.loads(identity_raw)
    inputs[str(args.identity)] = pin(identity_raw)
    bound = {}
    for name in ('source', 'native', 'build_report'):
        item = identity[name]
        path = Path(item['path'])
        need(path.is_absolute(), 'absolute identity input ' + name)
        raw = read(path)
        need(pin(raw) == {k: item[k] for k in ('bytes', 'sha256')}, 'whole actual identity input ' + name)
        inputs[str(path)] = pin(raw)
        bound[name] = raw
    build = json.loads(bound['build_report'])
    need(build['status'] == 'PASS_NATIVE_BUILD_ONLY' and build['functions'] == identity['functions']
         and build['source_sha256'] == pin(bound['source'])['sha256']
         and build['native_sha256'] == pin(bound['native'])['sha256']
         and not build['objects_reused'] and build['all_inputs_unchanged'] and build['link_exit'] == 0,
         'the same complete actual cold build, source, and native image')
    O = load(HERE / 'owner.py', 'rankn_fill40_complete_original_owner')
    need(O.INVERSE['whole_original_inverse'], 'whole original observer inverse remains enforced')
    args.output.mkdir(parents=True, exist_ok=False)
    rows = []
    for i, spec in enumerate(plan['cases']):
        row = case(Path(identity['native']['path']), args.output / ('%02d' % i), spec, O)
        rows.append(row)
        print(json.dumps(dict(index=i, name=spec['name'], status=row['status'], frames=row['frames'])), flush=True)
    for name, expected in inputs.items():
        need(pin(read(name)) == expected, 'all complete observer and native inputs unchanged ' + name)
    failed = [r['name'] for r in rows if r['status'] != 'PASS_COMPLETE_RANKN_FILL40_CASE']
    report = dict(schema='heptatorch.f64-rankn-fill40.actual-native-owner.v4',
                  status='PASS_ALL40_RANKN_FILL_AND_COMPLETE_OWNER' if not failed else 'FAIL_RANKN_FILL40',
                  cases=40, rows=rows, failed_cases=failed, inputs=inputs, identity=identity,
                  frames=sum(r['frames'] for r in rows),
                  complete_Owner_endpoints=sum(r['complete_Owner_endpoints'] for r in rows),
                  successful_fills=sum(len(r['fills']) for r in rows),
                  guard_refusals=sum(len(r['guards']) for r in rows),
                  backward_attempts=sum(r['backward_attempts'] for r in rows),
                  successful_backward_operations=sum(r['successful_backward_operations'] for r in rows),
                  saved_version_refusals=sum(r['saved_version_refusals'] for r in rows),
                  freed_graph_refusals=sum(r['freed_graph_refusals'] for r in rows),
                  observer_inverse=O.INVERSE, public_fields=list(PUBLIC_FIELDS),
                  source_index=pin(index_raw), cases_input=pin(plan_raw),
                  native_executed=True, Torch_executed=False, independent_numeric_oracle_join=False,
                  host_expected_backward_numeric_values_computed=False, full_pytorch_rewrite_complete=False)
    if not failed:
        need([report[k] for k in ('successful_fills', 'guard_refusals', 'backward_attempts',
                                 'successful_backward_operations', 'saved_version_refusals', 'freed_graph_refusals')]
             == [56, 238, 30, 14, 14, 2], 'the exact complete literal success and refusal population')
    save(args.output / 'report.json', report)
    print(json.dumps({k: report[k] for k in ('status', 'cases', 'failed_cases', 'frames',
          'complete_Owner_endpoints', 'successful_fills', 'guard_refusals', 'backward_attempts')}), flush=True)
    return int(bool(failed))


if __name__ == '__main__':
    raise SystemExit(main())
