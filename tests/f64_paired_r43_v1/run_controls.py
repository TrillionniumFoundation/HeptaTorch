"""Pair no-grad, saved-version, graph-release and owned-gradient controls.

The immutable layout16 observation is the oracle for every successful forward
and backward. Error postconditions are independently explicit and complete.
Every public wrapper is held, released, revoked, and the whole wire is replayed.
"""
import argparse
from fractions import Fraction
import hashlib
import importlib
import importlib.util
import json
from pathlib import Path
import struct
import sys
import traceback

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('fixed_layout16', HERE / 'frozen16/native.py')
fixed = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fixed)
need, save, pin = fixed.need, fixed.save, fixed.pin


def construct(backend, case, seeds=True):
    def make(record, tracked):
        root = backend.tensor(fixed.OBSERVER.values(record['physical_hex']),
                              record['root_shape'], tracked)
        tensor = root if record['identity'] else backend.as_strided(
            root, record['shape'], record['strides'], record['offset'])
        return root, tensor
    left_root, left = make(case['left'], True)
    if case['right_source'] == 'same_object':
        right_root, right = left_root, left
    elif case['right_source'] == 'same_leaf_new_view':
        right_root = left_root
        record = case['right']
        right = backend.as_strided(right_root, record['shape'], record['strides'], record['offset'])
    else:
        need(case['right_source'] == 'separate_leaf', 'explicit parent relation')
        right_root, right = make(case['right'], True)
    inputs = {'left': left, 'right': right, 'left_root': left_root, 'right_root': right_root}
    return inputs, [make(record, False)[1] for record in case['seeds']] if seeds else []


def no_grad(api, session, case):
    b = fixed.NativeBackend(api, session)
    tensors, _ = construct(b, case, False)
    before = {name: b.snapshot(value) for name, value in tensors.items()}
    need(api.is_grad_enabled(), 'enabled entry mode')
    with api.no_grad():
        output = b.multiply(tensors['left'], tensors['right'])
        need(not api.is_grad_enabled(), 'disabled nested native operation mode')
    need(api.is_grad_enabled(), 'mode restored')
    expected = dict(fixed.REFERENCE[case['id']]['forward']['output'])
    expected.update(requires_grad=False, is_leaf=True)
    actual = b.describe(output)
    need(actual == expected, 'full frozen forward metadata, layout, physical and logical bytes under no-grad')
    need(all(value.grad is None for value in tensors.values()) and output.grad is None,
         'no gradient bindings from no-grad multiply')
    need({name: b.snapshot(value) for name, value in tensors.items()} == before,
         'complete input metadata and values preserved')
    stable = b.snapshot(output)
    with api.no_grad():
        tensors['left_root'].fill_(11.)
        if tensors['right_root'] is not tensors['left_root']:
            tensors['right_root'].fill_(-9.)
    need(b.snapshot(output) == stable, 'independent output storage survives both input mutations')
    for value in reversed(list(tensors.values())):
        if not value._released:
            value.release()
    need(b.snapshot(output) == stable, 'output survives all input public releases')
    need(session.audit(), 'no-grad owned storage audit')
    return {'forward': actual, 'input_metadata_unchanged': True,
            'independent_after_mutation_and_input_release': True,
            'mode_restored': True, 'trace': b.progress}


def exact_add(left, right):
    out = []
    for a, b in zip(left, right, strict=True):
        value = Fraction.from_float(a) + Fraction.from_float(b)
        rounded = float(value)
        need(Fraction.from_float(rounded) == value, 'dyadic controls are exact')
        out.append(rounded)
    return out


def error_status(operation, expected):
    try:
        operation()
    except Exception as error:
        chain, seen = [], set()
        current = error
        while current is not None and id(current) not in seen:
            seen.add(id(current))
            chain.append({'type': type(current).__name__, 'message': str(current),
                          'status': getattr(current, 'status', None)})
            current = current.__cause__ if current.__cause__ is not None else current.__context__
        need(any(item['status'] == expected for item in chain), 'exact native refusal status')
        return chain
    raise AssertionError('required refusal unexpectedly succeeded')


def error_case(api, session, case, scenario):
    b = fixed.NativeBackend(api, session)
    tensors, seeds = construct(b, case)
    for value in tensors.values():
        value.retain_grad()
    output = b.multiply(tensors['left'], tensors['right'])
    output.retain_grad()
    need(b.describe(output) == fixed.REFERENCE[case['id']]['forward']['output'],
         'complete original forward before errors')
    output_before = b.snapshot(output)
    held, events = [], []
    summed = [0.] * 6
    success_count = 2 if scenario.startswith('freed') else 1 if scenario.endswith('warm') else 0
    for stage in range(success_count):
        output.backward(seeds[stage], retain_graph=(stage == 0))
        actual = {name: b.describe(value.grad) for name, value in tensors.items()}
        reference = fixed.REFERENCE[case['id']]['backwards'][stage]['gradients']
        need(actual == {name: reference[name] for name in tensors},
             'all successful parent gradients equal complete frozen Torch fields')
        need(b.describe(output.grad) == reference['output'], 'complete successful retained output gradient')
        summed = exact_add(summed, list(struct.unpack('<6d', seeds[stage].to_bytes())))
        held.append((output.grad, b.snapshot(output.grad)))
    if scenario == 'freed_reset_none':
        output.grad = None
        need(output.grad is None and output.retains_grad, 'reset removes only retained binding')
        summed = [0.] * 6
    parents = {name: (value.grad, b.snapshot(value.grad)) for name, value in tensors.items()}
    expected_status = 5 if scenario.startswith('freed') else 6
    if expected_status == 6:
        target = tensors['left_root' if scenario.startswith('left') else 'right_root']
        version = target.metadata().version
        with api.no_grad():
            target.fill_(11.)
        need(target.metadata().version == version + 1, 'one saved input Version mutation')
    for seed in seeds:
        error = error_status(lambda: output.backward(seed, retain_graph=True), expected_status)
        for name, value in tensors.items():
            previous, snapshot = parents[name]
            need(value.grad is previous and b.snapshot(value.grad) == snapshot,
                 'failed backward preserves every parent gradient object and all fields')
        summed = exact_add(summed, list(struct.unpack('<6d', seed.to_bytes())))
        retained = output.grad
        need(retained is not None and retained.to_bytes() == struct.pack('<6d', *summed),
             'retained output captures each incoming seed before saved-state refusal')
        need(retained.metadata().version == 0 and not retained.requires_grad,
             'each retained result owns a fresh zero-version detached tensor')
        for old, snapshot in held:
            need(b.snapshot(old) == snapshot, 'all externally held old retained gradients preserved')
            need(old.metadata().storage_id != retained.metadata().storage_id,
                 'new retained result cannot share old held gradient storage')
        held.append((retained, b.snapshot(retained)))
        need(b.snapshot(output) == output_before, 'errors preserve complete forward output')
        need(session.audit(), 'saved-state refusal preserves complete ownership audit')
        events.append({'status': expected_status, 'error_chain': error,
                       'retained_gradient': b.describe(retained)})
    return {'scenario': scenario, 'successful_prefix': success_count,
            'error_events': events, 'parents_unchanged_on_error': True,
            'held_retained_gradients_unchanged': True, 'trace': b.progress}


def run_one(api, binary, digest, root, item):
    directory = root / 'cases' / item['id']
    row = {'id': item['id'], 'status': 'FAIL', 'lifetime': 'FAIL', 'wire_replay': False}
    session, original_wrap, owned, errors = None, None, [], []
    try:
        session = api.TensorSession(binary, expected_sha256=digest,
                                    trace_directory=directory / 'native', timeout=15)
        original_wrap = session._wrap
        def wrap(response, *, rankn=False):
            previous = session._tensors.get(response.value)
            result = original_wrap(response, rankn=rankn)
            if previous is None:
                owned.append(result)
            return result
        session._wrap = wrap
        row['observation'] = (no_grad(api, session, item['case']) if item['kind'] == 'no_grad'
                              else error_case(api, session, item['case'], item['scenario']))
        row['status'] = 'PASS'
    except Exception as error:
        row['error'] = fixed.error_record(error, True)
    finally:
        def cleanup(label, operation):
            try:
                operation()
            except Exception as error:
                errors.append({'step': label, 'error': fixed.error_record(error)})
        if session is None:
            errors.append({'step': 'session', 'error': 'session unavailable'})
        else:
            cleanup('audit_before_release', lambda: need(session.audit(), 'audit before cleanup'))
            for tensor in reversed(owned):
                if not tensor._released:
                    cleanup('release_' + str(tensor._handle), tensor.release)
            cleanup('audit_after_release', lambda: need(session.audit(), 'audit after cleanup'))
            for handle in sorted({value._handle for value in owned}):
                cleanup('revoked_' + str(handle), lambda handle=handle: fixed.refusal(
                    api, lambda: session.native.command(96, handle, 4), 1, 'public handle revoked'))
            session._wrap = original_wrap
            cleanup('close', session.close)
        row['owned_wrappers'] = len(owned)
        row['cleanup_errors'] = errors
        row['lifetime'] = 'PASS' if not errors else 'FAIL'
    try:
        transport = json.loads((directory / 'native/transport.json').read_text())
        need(transport['clean_eof'] and transport['exit_code'] == 0, 'clean native EOF and exit')
        row['transport'] = transport
        row['replayed_frames'] = fixed.BASE.replay(binary, digest, directory / 'replay',
                                                  directory / 'native', api.NativeSession, api.NativeError)
        replay = json.loads((directory / 'replay/transport.json').read_text())
        need(replay['clean_eof'] and replay['exit_code'] == 0, 'clean replay EOF and exit')
        row['wire_replay'] = True
    except Exception as error:
        row['replay_error'] = fixed.error_record(error, True)
    if row['lifetime'] != 'PASS' or not row['wire_replay']:
        row['status'] = 'FAIL'
    save(directory / 'result.json', row)
    print(json.dumps({key: row[key] for key in ('id', 'status', 'lifetime', 'wire_replay')}), flush=True)
    return row


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--client', type=Path, required=True)
    p.add_argument('--binary', type=Path, required=True)
    p.add_argument('--expected-image-sha256', required=True)
    p.add_argument('--output', type=Path, required=True)
    a = p.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         'unoptimized isolated Python controller')
    binary, client = a.binary.resolve(strict=True), a.client.resolve(strict=True)
    need(pin(binary.read_bytes())['sha256'] == a.expected_image_sha256, 'native image pin')
    input_paths = [binary, Path(__file__).resolve()] + sorted((client / 'heptatorch').glob('*.py'))
    input_paths += sorted(x for x in (HERE / 'frozen16').rglob('*') if x.is_file())
    before = {str(path): pin(path.read_bytes()) for path in input_paths}
    sys.path.insert(0, str(client))
    api = importlib.import_module('heptatorch')
    need(Path(api.__file__).resolve() == client / 'heptatorch/__init__.py', 'explicit test client imported')
    a.output.mkdir(parents=True, exist_ok=False)
    plan = [{'id': case['id'] + '-no-grad', 'kind': 'no_grad', 'case': case} for case in fixed.plan()]
    for case in fixed.plan():
        if case['kind'] in ('contiguous_distinct', 'same_leaf_permuted_aliases'):
            for scenario in ('left_cold', 'right_cold', 'left_warm', 'right_warm', 'freed', 'freed_reset_none'):
                plan.append({'id': case['id'] + '-' + scenario, 'kind': 'error',
                             'case': case, 'scenario': scenario})
    need(len(plan) == 40, 'complete predetermined population: 16 no-grad plus 24 errors')
    save(a.output / 'plan.json', plan)
    save(a.output / 'inputs-before.json', before)
    rows = [run_one(api, binary, a.expected_image_sha256, a.output, item) for item in plan]
    after = {str(path): pin(path.read_bytes()) for path in input_paths}
    need(before == after, 'all source, client, oracle and image bytes unchanged')
    save(a.output / 'inputs-after.json', after)
    passed = sum(row['status'] == 'PASS' for row in rows)
    report = {'status': 'PASS' if passed == len(rows) else 'FAILURES_PRESERVED', 'cases': len(rows),
              'passed': passed, 'failed': len(rows) - passed, 'image': pin(binary.read_bytes()),
              'no_grad_cases': 16, 'error_cases': 24,
              'lifetime_passed': sum(row['lifetime'] == 'PASS' for row in rows),
              'wire_replay_passed': sum(row['wire_replay'] for row in rows),
              'source_inputs_unchanged': before == after,
              'oracle': 'Frozen exact Torch16 successful observations; independently explicit saved-state, ownership, no-grad and dyadic error postconditions',
              'current_torch_execution': False, 'full_pytorch_rewrite_complete': False,
              'results': [{key: row[key] for key in ('id', 'status', 'lifetime', 'wire_replay')} for row in rows]}
    save(a.output / 'report.json', report)
    print(json.dumps({key: report[key] for key in ('status', 'cases', 'passed', 'failed')}), flush=True)
    if passed != len(rows):
        raise SystemExit(2)


if __name__ == '__main__':
    main()
