#!/usr/bin/env python3
"""Real HIA tracked high-rank view and F64 selfmul regression tests.

Python arithmetic supplies test expectations only. Tensor computation and
autograd, ownership, version checks and audits execute in the native image.
"""
import argparse
import hashlib
import importlib
import json
from pathlib import Path
import struct
import sys
import traceback


def need(value, label):
    if not value:
        raise AssertionError(label)


def packed(dtype, values):
    return struct.pack('<' + str(len(values)) + dtype.format, *values)


def literal(session, dtype, shape, values, tracked=False):
    return session.from_bytes(packed(dtype, values), shape, dtype=dtype,
                              requires_grad=tracked)


def exact(tensor, values, label):
    need(tensor is not None, label + ': tensor present')
    need(tensor.to_bytes() == packed(tensor.dtype, values), label + ': exact bytes')


def refusal(api, action, status):
    try:
        action()
    except api.NativeError as error:
        need(error.status == status, 'exact native refusal status')
    else:
        raise AssertionError('native refusal required')


def public_backward_refusal6(api, action):
    try:
        action()
    except RuntimeError as error:
        need(type(error) is RuntimeError, 'exact public RuntimeError boundary')
        need(type(error.__context__) is api.NativeError,
             'original protocol exception retained as context')
        need(error.__context__.status == 6, 'exact native refusal status')
        need(str(error) == str(error.__context__), 'complete native message unchanged')
        need(error.__cause__ is None and error.__suppress_context__,
             'explicit from None exception display contract')
    else:
        raise AssertionError('native refusal required')


def geometry(rank, kind):
    prefix = (1,) * (rank - 2)
    root = prefix + ((1, 3) if kind == 'broadcast' else (2, 3))
    view = prefix + ((3, 2) if kind == 'transpose' else (2, 3))
    strides = ((3,) * (rank - 2) + (0, 1) if kind == 'broadcast' else
               (6,) * (rank - 2) + ((1, 3) if kind == 'transpose' else (3, 1)))
    return root, view, strides


def alias_case(api, session, dtype, rank, kind):
    root_shape, view_shape, strides = geometry(rank, kind)
    values = (2., 3., 4.) if kind == 'broadcast' else (2., 3., 4., 5., 6., 7.)
    root = literal(session, dtype, root_shape, values, True)
    view = root.as_strided(view_shape, strides, 0)
    view.retain_grad()
    left, right = root.metadata(), view.metadata()
    need(left.storage_id == right.storage_id and left.version_id == right.version_id,
         'native storage and version are shared')
    need(right.requires_grad and not right.is_leaf, 'tracked view records an edge')
    need(right.shape == view_shape and right.strides == strides, 'exact view geometry')
    expected = ((2., 3., 4., 2., 3., 4.) if kind == 'broadcast' else
                (2., 5., 3., 6., 4., 7.) if kind == 'transpose' else values)
    exact(view, expected, 'view logical values')
    before = root.metadata(), root.to_bytes(), view.metadata(), view.to_bytes()
    refusal(api, lambda: root.as_strided(view_shape, strides, 20), 2)
    need(before == (root.metadata(), root.to_bytes(), view.metadata(), view.to_bytes()),
         'invalid geometry leaves existing objects unchanged')
    seed_values = (1., 2., 3., 4., 5., 6.)
    seed = literal(session, dtype, view_shape, seed_values)
    wanted = ((5., 7., 9.) if kind == 'broadcast' else
              (1., 3., 5., 2., 4., 6.) if kind == 'transpose' else seed_values)
    view.backward(seed, retain_graph=True)
    held = root.grad
    exact(held, wanted, 'first root gradient')
    exact(view.grad, seed_values, 'first retained view gradient')
    view.backward(seed)
    need(root.grad is held, 'existing root gradient binding is stable')
    exact(held, tuple(2 * x for x in wanted), 'second root gradient')
    exact(view.grad, tuple(2 * x for x in seed_values), 'second retained view gradient')
    view.release()
    need(session.audit(), 'view release ownership audit')


def no_grad_case(api, session, dtype, rank):
    root_shape, view_shape, strides = geometry(rank, 'transpose')
    root = literal(session, dtype, root_shape, (2., 3., 4., 5., 6., 7.), True)
    with api.no_grad():
        view = root.as_strided(view_shape, strides, 0)
        need(view.requires_grad and view.is_leaf, 'no_grad view has no tracked edge')
        with api.enable_grad():
            tracked = root.as_strided(view_shape, strides, 0)
            need(tracked.requires_grad and not tracked.is_leaf, 'nested enabled view has edge')
        need(not api.is_grad_enabled(), 'nested context restores no_grad')
    need(api.is_grad_enabled(), 'outer context restores enabled mode')
    need(root.metadata().storage_id == view.metadata().storage_id == tracked.metadata().storage_id,
         'both alias modes share native storage')
    tracked.backward(session.ones(view_shape, dtype=dtype))
    exact(root.grad, (1.,) * 6, 'enabled view propagates to root')
    need(view.grad is None, 'unused no_grad view has no gradient')
    view.release()
    tracked.release()
    need(session.audit(), 'both view lifetimes released')


def sibling_case(api, session, rank, transition):
    dtype = api.float64
    root_shape, view_shape, strides = geometry(rank, 'transpose')
    values = (2., 3., 4., 5., 6., 7.)
    root = literal(session, dtype, root_shape, values, True)
    if transition == 'create_after_output':
        output = root * root
    if transition == 'broadcast':
        view_shape, strides = root_shape, (6,) * (rank - 2) + (0, 1)
    elif transition == 'dense':
        view_shape, strides = root_shape, (6,) * (rank - 2) + (3, 1)
    sibling = root.as_strided(view_shape, strides, 0)
    sibling.retain_grad()
    if transition == 'release_before_output':
        sibling.release()
    if transition != 'create_after_output':
        output = root * root
    output.retain_grad()
    exact(output, tuple(x * x for x in values), 'selfmul forward')
    need(output.requires_grad and not output.is_leaf, 'tracked selfmul output')
    with api.no_grad():
        plain = root * root
    need(not plain.requires_grad and plain.is_leaf, 'selfmul no_grad suppression')
    exact(plain, tuple(x * x for x in values), 'selfmul no_grad forward')
    need(plain.metadata().storage_id != root.metadata().storage_id, 'independent output storage')
    first, second = (1., 2., 3., 4., 5., 6.), (.5, -1., 2., -2., 4., -4.)
    seed1 = literal(session, dtype, root_shape, first)
    seed2 = literal(session, dtype, root_shape, second)
    output.backward(seed1, retain_graph=True)
    held = root.grad
    exact(held, tuple(2 * x * g for x, g in zip(values, first)), 'first selfmul root gradient')
    exact(output.grad, first, 'first retained output gradient')
    if transition == 'release_between_backward':
        sibling.release()
    output.backward(seed2)
    need(root.grad is held, 'selfmul root gradient binding remains stable')
    exact(held, tuple(2 * x * (a + b) for x, a, b in zip(values, first, second)),
          'second selfmul root gradient')
    exact(output.grad, tuple(a + b for a, b in zip(first, second)), 'second output gradient')
    if not sibling._released:
        need(sibling.grad is None, 'unused live sibling never receives gradient')
    preserved = held.metadata(), held.to_bytes()
    refusal(api, lambda: output.backward(seed1, retain_graph=True), 5)
    refusal(api, lambda: output.backward(seed2, retain_graph=True), 5)
    need(preserved == (held.metadata(), held.to_bytes()), 'freed refusal preserves root gradient')
    need(session.audit(), 'selfmul graph lifetime audit')


def saved_case(api, session, rank, warm):
    dtype = api.float64
    root_shape, view_shape, strides = geometry(rank, 'transpose')
    root = literal(session, dtype, root_shape, (2., 3., 4., 5., 6., 7.), True)
    sibling = root.as_strided(view_shape, strides, 0)
    sibling.retain_grad()
    output = root * root
    output.retain_grad()
    seed = session.ones(root_shape, dtype=dtype)
    if warm:
        output.backward(seed, retain_graph=True)
    held = root.grad
    before = None if held is None else (held.metadata(), held.to_bytes())
    version = root.metadata().version
    with api.no_grad():
        need(sibling.fill_(9.) is sibling, 'fill preserves public object')
    need(root.metadata().version == version + 1, 'shared native version increments')
    exact(root, (9.,) * 6, 'sibling mutation reaches root storage')
    for _ in range(2):
        public_backward_refusal6(api, lambda: output.backward(seed, retain_graph=True))
        need(root.grad is held, 'SavedVersion refusal preserves root binding')
        need(before == (None if held is None else (held.metadata(), held.to_bytes())),
             'SavedVersion refusal preserves root gradient')
        need(sibling.grad is None, 'unused sibling stays without gradient')
        need(session.audit(), 'SavedVersion refusal preserves ownership')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--client', type=Path, required=True)
    parser.add_argument('--binary', type=Path, required=True)
    parser.add_argument('--expected-sha256', required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--case', action='append')
    args = parser.parse_args()
    client, binary = args.client.resolve(strict=True), args.binary.resolve(strict=True)
    need(hashlib.sha256(binary.read_bytes()).hexdigest() == args.expected_sha256,
         'exact native binary identity')
    sys.path.insert(0, str(client))
    api = importlib.import_module('heptatorch')
    need(Path(api.__file__).resolve() == client / 'heptatorch/__init__.py', 'requested client imported')
    args.output.mkdir(parents=True, exist_ok=False)
    cases = []
    for dtype in (api.float32, api.float64):
        for rank in (5, 64):
            for kind in ('dense', 'transpose', 'broadcast'):
                cases.append((f'alias-{dtype.name}-rank{rank}-{kind}', alias_case, (dtype, rank, kind)))
            cases.append((f'no-grad-{dtype.name}-rank{rank}', no_grad_case, (dtype, rank)))
    for rank in (5, 64):
        for transition in ('dense', 'transpose', 'broadcast', 'release_before_output',
                           'release_between_backward', 'create_after_output'):
            cases.append((f'selfmul-rank{rank}-{transition}', sibling_case, (rank, transition)))
        for warm in (False, True):
            cases.append((f"saved-rank{rank}-{'warm' if warm else 'cold'}", saved_case, (rank, warm)))
    if args.case:
        need(set(args.case) <= {name for name, _, _ in cases}, 'known cases')
        cases = [case for case in cases if case[0] in args.case]
    rows = []
    for name, action, arguments in cases:
        api.set_grad_enabled(True)
        trace = args.output / name
        session = api.TensorSession(binary, expected_sha256=args.expected_sha256, trace_directory=trace)
        row = {'case': name, 'status': 'FAIL'}
        try:
            action(api, session, *arguments)
            need(api.is_grad_enabled(), 'mode restored after case')
            need(session.audit(), 'final audit')
            row['status'] = 'PASS'
        except Exception as error:
            row['error'] = {'type': type(error).__name__, 'message': str(error),
                            'traceback': traceback.format_exc()}
        finally:
            session.close()
            transport = json.loads((trace / 'transport.json').read_text())
            clean = (transport['clean_eof'] and transport['process_stopped'] and
                     transport['exit_code'] == 0 and not transport['cleanup_errors'] and
                     transport['attempted_frames'] == transport['completed_frames'] and
                     transport['binary_before'] == transport['binary_after'])
            row['clean_transport'] = bool(clean)
            row['frames'] = transport['completed_frames']
            if not clean:
                row['status'] = 'FAIL'
            rows.append(row)
    result = {'schema': 'heptatorch.live-strided-selfmul.r43.v1',
              'binary_sha256': args.expected_sha256, 'client': str(client), 'cases': rows,
              'total': len(rows), 'passed': sum(row['status'] == 'PASS' for row in rows),
              'clean_transports': sum(row['clean_transport'] for row in rows)}
    (args.output / 'report.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps({k: v for k, v in result.items() if k != 'cases'}))
    for row in rows:
        if row['status'] != 'PASS':
            print(json.dumps(row))
    return 0 if result['passed'] == result['total'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
