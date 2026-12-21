"""Run frozen ordinary F64 reductions within a DAG with complete public wire traces."""
import argparse
import dataclasses
from fractions import Fraction
import hashlib
import importlib
import json
import math
import os
from pathlib import Path
import struct
import sys
import traceback

FIXTURE = 'b860a9520a5ad7a1b717ed5c98a70c825ba20ed8151a67d3cdca4894bad7a29a'


def identity(path):
    s = path.lstat()
    raw = path.read_bytes()
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest(),
            'physical': {key: getattr(s, key) for key in ('st_dev', 'st_ino', 'st_size', 'st_mode',
                                                       'st_nlink', 'st_mtime_ns', 'st_ctime_ns')}}


def save(path, value):
    raw = (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + '\n').encode()
    with path.open('xb') as f:
        f.write(raw); f.flush(); os.fsync(f.fileno())


def snapshot(tensor):
    metadata = tensor.metadata()
    raw = tensor.to_bytes()
    result = dataclasses.asdict(metadata)
    result.update(dtype=metadata.dtype.value, shape=list(metadata.shape), strides=list(metadata.strides),
                  raw_hex=raw.hex(), values=[x if math.isfinite(x) else {'class': 'nan' if math.isnan(x) else 'infinity', 'sign': math.copysign(1.0, x)} for x in struct.unpack('<' + 'd' * (len(raw)//8), raw)])
    assert metadata.dtype.value == 4 and len(raw) == metadata.numel * 8
    return result


def capture_case(ht, session, case, row, fixture):
    tensors, released = {}, set()
    row['phases'] = []
    def phase(name):
        row['phases'].append(name)
    def tensor(values, shape, requires=False):
        raw = b''.join(struct.pack('<d', float(Fraction(value))) for value in values)
        return session.from_bytes(raw, shape, dtype=ht.float64, requires_grad=requires)
    def state():
        result = {}
        for name, value in tensors.items():
            if name in released:
                continue
            grad = value.grad
            result[name] = {'tensor': snapshot(value), 'gradient': None if grad is None else snapshot(grad)}
        return result
    def compare(observed, expected, scale=1):
        checks = 0
        for name, item in observed.items():
            math_item = expected[name]
            value = item['tensor']
            assert value['shape'] == math_item['shape'], (name, 'shape', value['shape'])
            assert value['requires_grad'] == math_item['requires_grad'], (name, 'requires_grad')
            assert value['dtype'] == 4
            assert value['strides'] == math_item['strides'], (name, 'strides', value['strides'], math_item['strides'])
            assert value['storage_offset_bytes'] == math_item['storage_offset'], (name, 'offset')
            assert value['is_leaf'] == math_item['is_leaf'], (name, 'is_leaf')
            assert len(value['values']) == len(math_item['value']['values'])
            for actual, wanted in zip(value['values'], math_item['value']['values']):
                assert math.isclose(actual, wanted, rel_tol=fixture['rtol'], abs_tol=fixture['atol']), (name, 'value', actual, wanted)
                checks += 1
            node = next(n for n in case['nodes'] if n['name'] == name)
            wanted_gradient = math_item['gradient'] if node['kind'] == 'leaf' or name in case['retain_nodes'] else None
            gradient = item['gradient']
            if wanted_gradient is None:
                assert gradient is None, (name, 'unexpected gradient', gradient)
                checks += 1
                continue
            assert gradient is not None, (name, 'missing gradient')
            assert gradient['shape'] == math_item['shape'] and gradient['dtype'] == 4
            assert gradient['requires_grad'] is False and gradient['is_leaf'] is True
            assert gradient['strides'] == math_item['gradient_strides'], (name, 'gradient strides', gradient['strides'], math_item['gradient_strides'])
            assert gradient['storage_offset_bytes'] == 0, (name, 'gradient offset')
            assert len(gradient['values']) == len(wanted_gradient['values'])
            for actual, wanted in zip(gradient['values'], wanted_gradient['values']):
                assert math.isclose(actual, wanted*scale, rel_tol=fixture['rtol'], abs_tol=fixture['atol']), (name, 'gradient', actual, wanted*scale)
                checks += 1
        return checks
    def refusal(action):
        prior = state()
        frame_before = session.native._attempted
        try:
            action()
        except ht.NativeError as error:
            observed = {'type': type(error).__name__, 'status': error.status, 'message': str(error)}
        else:
            raise AssertionError('bounded refusal was accepted')
        assert observed['status'] == case['expected_refusal_status'], observed
        frame_after = session.native._attempted
        after = state()
        assert prior == after, 'refused operation changed a tensor or gradient'
        row['refusal'] = {'exception': observed, 'before': prior, 'after': after,
                          'attempted_frames_before': frame_before, 'attempted_frames_after': frame_after,
                          'unchanged': True}
        assert session.audit()
    def reuse(count, label):
        observations=[]
        for index in range(count):
            phase(label+':'+str(index))
            temporary=tensor([19,23],[2])
            metadata=temporary.metadata()
            observations.append({'handle':temporary._handle,'storage_id':metadata.storage_id,
                                 'version_id':metadata.version_id,'shape':list(metadata.shape)})
            temporary.release()
            assert session.audit()
        reused=[]
        for kind in ('handle','storage_id','version_id'):
            seen={}
            for item in observations:
                handle=item[kind];slot=handle & ((1<<24)-1);generation=handle>>32
                if slot in seen and seen[slot]!=generation:reused.append({'family':kind,'slot':slot,'before_generation':seen[slot],'after_generation':generation})
                seen[slot]=generation
        assert reused, 'ordinary released slots were not observed to be reused'
        row.setdefault('slot_reuse',[]).append({'label':label,'observations':observations,'reused':reused})
    if case.get('reuse_before_graph'):
        reuse(case['reuse_before_graph'],'reuse_before_graph')
    for node in case['nodes']:
        if case.get('reuse_between_nodes'):
            reuse(case['reuse_between_nodes'],'reuse_before_'+node['name'])
        name, kind = node['name'], node['kind']
        phase('construct:' + name)
        if kind == 'leaf':
            value = tensor(node['values'], node['shape'], node['requires_grad'])
        elif kind == 'transpose':
            assert node['order'] == [1, 0]
            value = tensors[node['parent']].transpose(0, 1)
        elif kind in ('sum', 'mean'):
            value = getattr(tensors[node['parent']], kind)()
        else:
            left, right = tensors[node['left']], tensors[node['right']]
            value = {'add': lambda: left+right, 'sub': lambda: left-right,
                     'mul': lambda: left*right, 'div': lambda: left/right}[kind]()
        tensors[name] = value
    for name in case['retain_nodes']:
        phase('retain:' + name)
        tensors[name].retain_grad()
    if case['mode'] == 'unsupported_empty_mean':
        row['constructed'] = state()
        assert session.audit()
        phase('refuse_empty_mean_binary_use')
        left, right = tensors[case['refusal_left']], tensors[case['refusal_right']]
        refusal({'add': lambda: left+right, 'sub': lambda: left-right, 'mul': lambda: left*right, 'div': lambda: left/right}[case['operation']])
        row['checks'] = 1
        return
    target = tensors[case['target']]
    output_shape = case['expected'][case['target']]['shape']
    seed = tensor(case['seed'], output_shape)
    row['constructed'] = state()
    assert all(item['gradient'] is None for item in row['constructed'].values())
    assert session.audit()
    mode = case['mode']
    if mode == 'release_order':
        row['release_audits'] = []
        for name in case['release_order']:
            phase('release:' + name)
            tensors[name].release(); released.add(name)
            row['release_audits'].append({'name': name, 'audit': session.audit()})
        row['checks'] = len(row['release_audits'])
        return
    if mode == 'stale_saved':
        phase('mutate_nograd_saved_constant')
        tensors[case['mutate_node']].fill_(case['mutate_value'])
        row['after_mutation'] = state()
        assert all(x == case['mutate_value'] for x in row['after_mutation'][case['mutate_node']]['tensor']['values'])
        phase('refuse_stale_saved')
        refusal(lambda: target.backward(seed))
        row['checks'] = 1
        return
    if mode == 'freed_saved':
        phase('consume_saved:'+case['consume_node'])
        consumed=case['consume_node']
        tensors[consumed].backward(tensor(case['consume_seed'],case['expected'][consumed]['shape']))
        row['after_inner_backward'] = state()
        row['checks'] = compare(row['after_inner_backward'], case['expected_before_refusal'])
        phase('refuse_freed_inner_saved')
        refusal(lambda: target.backward(seed))
        return
    if mode == 'seed_error':
        phase('refuse_wrong_seed_shape')
        bad_seed = tensor([1], [1])
        refusal(lambda: target.backward(bad_seed))
    elif mode == 'capacity':
        phase('refuse_seventeenth_worklist_node')
        refusal(lambda: target * tensors[case['capacity_rhs']])
    elif mode == 'release_many':
        for name in case['release_names']:
            phase('release:'+name)
            tensors[name].release();released.add(name)
            assert session.audit()
        if case.get('reuse_after_release'):
            reuse(case['reuse_after_release'],'reuse_after_release')
    phase('backward')
    if mode == 'implicit':
        target.backward()
    elif mode in ('sum', 'mean'):
        reduction = target.sum() if mode == 'sum' else target.mean()
        row['reduction'] = snapshot(reduction)
        reduction.backward()
    elif mode in ('repeat','repeat_nosaved'):
        target.backward(seed, retain_graph=True)
        row['first_backward'] = state()
        row['first_checks'] = compare(row['first_backward'], case['expected'])
        assert session.audit()
        phase('second_backward')
        target.backward(seed)
        if mode == 'repeat_nosaved':
            phase('third_backward_without_saved')
            target.backward(seed)
    else:
        target.backward(seed)
    row['result'] = state()
    row['checks'] = compare(row['result'], case['expected'], 3 if mode == 'repeat_nosaved' else 2 if mode == 'repeat' else 1)
    for name, before in row['constructed'].items():
        if name not in released:
            assert row['result'][name]['tensor'] == before['tensor'], (name, 'forward tensor changed')
    if mode == 'repeat':
        phase('refuse_repeated_freed_saved')
        refusal(lambda: target.backward(seed))
    assert session.audit()


def main():
    p = argparse.ArgumentParser(allow_abbrev=False)
    for name in ('profile', 'fixture', 'output'):
        p.add_argument('--' + name, required=True, type=Path)
    a = p.parse_args()
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
    profile = json.loads(a.profile.read_bytes())
    assert identity(a.fixture)['sha256'] == FIXTURE
    fixture = json.loads(a.fixture.read_bytes())
    assert fixture['case_count'] == len(fixture['cases']) == 65
    bindings = Path(profile['bindings'])
    modules = sorted(bindings.glob('*.py'))
    assert len(modules) == len(profile['modules']) == 11
    for path in modules:
        assert identity(path)['sha256'] == profile['modules'][path.name]['sha256']
        assert identity(path)['bytes'] == profile['modules'][path.name]['bytes']
    for key in ('image', 'runtime', 'build'):
        pin = identity(Path(profile[key]['path']))
        assert all(pin[field] == profile[key][field] for field in ('bytes', 'sha256'))
    paths = modules + [Path(profile[key]['path']) for key in ('image', 'runtime', 'build')] + [a.profile, a.fixture, Path(__file__)]
    before = {str(path.resolve()): identity(path) for path in paths}
    a.output.mkdir(parents=True, exist_ok=False)
    save(a.output / 'inputs-before.json', before)
    sys.path.insert(0, str(bindings.parent))
    ht = importlib.import_module('heptatorch')
    assert Path(ht.__file__).resolve().parent == bindings.resolve()
    rows, terminals = [], []
    for case in fixture['cases']:
        folder = a.output / case['id']; folder.mkdir()
        row = {'id': case['id'], 'mode': case['mode']}
        session = ht.TensorSession(profile['image']['path'], expected_sha256=profile['image']['sha256'],
                                   trace_directory=folder / 'trace')
        try:
            with session:
                try:
                    capture_case(ht, session, case, row, fixture)
                    row['status'] = 'PASS'
                except Exception as error:
                    row.update(status='FAIL', exception_type=type(error).__name__,
                               message=str(error), traceback=traceback.format_exc())
                    if hasattr(error, 'status'):
                        row['native_status'] = error.status
                try:
                    row['audit_before_close'] = session.audit()
                except Exception as error:
                    row.update(status='FAIL', audit_exception={'type': type(error).__name__, 'message': str(error)})
        except Exception as error:
            row.update(status='FAIL', close_exception={'type': type(error).__name__, 'message': str(error)})
        transport = json.loads((folder / 'trace/transport.json').read_bytes())
        valid_terminal = (transport['exit_code'] == 0 and transport['clean_eof'] and transport['process_stopped']
                          and transport['error'] is None and not transport['cleanup_errors']
                          and not transport['automatic_request_retry']
                          and transport['attempted_frames'] == transport['completed_frames']
                          and (folder / 'trace/stderr.bin').read_bytes() == b''
                          and (folder / 'trace/stdout-after-responses.bin').read_bytes() == b''
                          and transport['binary_before'] == transport['binary_after']
                          == {key: profile['image'][key] for key in ('bytes', 'sha256')})
        row['terminal_valid'] = valid_terminal
        row['frames'] = transport['completed_frames']
        if not valid_terminal:
            row['status'] = 'FAIL'
        save(folder / 'result.json', row)
        rows.append(row)
        terminals.append({'id': case['id'], 'frames': row['frames'], 'valid': valid_terminal})
    after = {str(path.resolve()): identity(path) for path in paths}
    save(a.output / 'inputs-after.json', after)
    assert before == after
    success = sum(row['status'] == 'PASS' for row in rows)
    report = {'schema': 'heptatorch.f64-reduction-dag.capture.v1',
              'status': 'PASS' if success == len(rows) else 'FAIL', 'passed': success, 'cases': len(rows),
              'sessions': len(rows), 'frames': sum(row['frames'] for row in rows),
              'all_terminals_valid': all(t['valid'] for t in terminals),
              'all_inputs_unchanged': before == after, 'fixture_sha256': FIXTURE,
              'profile': profile, 'results': rows, 'native_terminals': terminals,
              'torch_executed': False, 'source33_qualified': False, 'original35_qualified': False}
    save(a.output / 'report.json', report)
    print(json.dumps({key: report[key] for key in ('status', 'passed', 'cases', 'sessions', 'frames',
                                                  'all_terminals_valid', 'all_inputs_unchanged')}), flush=True)
    return 0 if success == len(rows) else 1


if __name__ == '__main__':
    raise SystemExit(main())
