"""Probe synchronized F64 views without treating flag propagation as an AD edge.

This is an independent follow-up diagnostic.  It does not alter the fixed
32 Saved/Version cases or the fixed eight alias-mutation regressions.
"""
import argparse
import importlib.util
import json
from pathlib import Path
import sys
import traceback

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'bindings/python'))
import heptatorch as ht
from heptatorch import _rankn
from heptatorch._native import Payload

HELPER = ROOT / 'tests/f64_detach_leaf_v1/check_versions.py'
spec = importlib.util.spec_from_file_location('version_checks', HELPER)
v = importlib.util.module_from_spec(spec)
spec.loader.exec_module(v)


def make_view(session, root, route):
    if route == 'as_strided111':
        return root.as_strided((2,), (2,), 1), [11., 17., 11., 21., 11., 11.]
    if route == 'transpose159':
        return root.transpose(0, 1), [15., 17., 19., 21., 23., 25.]
    meta = root.metadata()
    config = _rankn.geometry((3, 2), (1, 3), ht.float64, 0,
                             meta.storage_bytes // ht.float64.itemsize)
    view = session._wrap(session.native.command(
        60014, 1, 1, root._handle, Payload(config), len(config)), rankn=True)
    return view, [15., 17., 19., 21., 23., 25.]


def derived_view_ad(session, route):
    root = session.tensor([[2., 3., 4.], [5., 6., 7.]], dtype=ht.float64)
    view, expected = make_view(session, root, route)
    root.requires_grad_(True)
    v.need(root.requires_grad and view.requires_grad, 'root flag reaches the derived view')
    v.need(root.metadata().storage_id == view.metadata().storage_id and
           root.metadata().version_id == view.metadata().version_id,
           'derived view remains a native Storage/Version alias')
    root.grad = session.full(root.shape, 11., dtype=ht.float64)
    gradient = root.grad
    watched = {'root': root, 'view': view, 'gradient': gradient}
    before = v.snapshots(watched)
    try:
        output = view * view
    except ht.NativeError as error:
        v.need(error.status in (5, 7), 'unsupported AD view has a native admission refusal')
        v.need(v.snapshots(watched) == before and root.grad is gradient,
               'arithmetic refusal preserves all aliases and existing root gradient')
        return {'disposition': 'unsupported_cleanly', 'refusal_stage': 'multiply',
                'native_status': error.status, 'expected_root_gradient': expected,
                'observed': before}
    v.need(output.requires_grad, 'accepted tracked view arithmetic keeps differentiation')
    seed = session.ones(output.shape, dtype=ht.float64)
    watched.update(output=output, seed=seed)
    before_backward = v.snapshots(watched)
    try:
        output.backward(seed)
    except ht.NativeError as error:
        v.need(error.status in (5, 7), 'unsupported view backward has an admission refusal')
        v.need(v.snapshots(watched) == before_backward and root.grad is gradient,
               'backward refusal preserves values, Versions and existing gradients')
        return {'disposition': 'unsupported_cleanly', 'refusal_stage': 'backward',
                'native_status': error.status, 'expected_root_gradient': expected,
                'observed': before_backward}
    v.need(root.grad is not None and root.grad.to_bytes() == v.data(expected, ht.float64),
           'accepted tracked view computes the complete exact root gradient')
    return {'disposition': 'supported_exact', 'expected_root_gradient': expected,
            'observed': v.snapshots({'root': root, 'view': view, 'gradient': root.grad})}


def independent_leaf_guard(session, route):
    root = session.tensor([[2., 3., 4.], [5., 6., 7.]], dtype=ht.float64)
    view, unused = make_view(session, root, route)
    view.requires_grad_(True)
    v.need(view.requires_grad and not root.requires_grad,
           'explicitly enabled view is an independent leaf')
    view.grad = session.full(view.shape, 13., dtype=ht.float64)
    gradient = view.grad
    watched = {'root': root, 'view': view, 'gradient': gradient}
    before = v.snapshots(watched)
    v.refuses(5, lambda: root.requires_grad_(True))
    v.need(v.snapshots(watched) == before and view.grad is gradient,
           'root toggle refuses to convert an independent leaf into a derived edge')
    return {'disposition': 'independent_leaf_preserved', 'native_status': 5,
            'observed': before}


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--binary', type=Path, required=True)
    parser.add_argument('--sha256', required=True)
    parser.add_argument('--runtime-source', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    native = v.pin(args.binary.read_bytes())
    v.need(native['sha256'] == args.sha256, 'pinned native image')
    paths = [Path(__file__), HELPER, args.runtime_source]
    paths.extend(sorted((ROOT / 'bindings/python/heptatorch').glob('*.py')))
    sources = {str(path): v.pin(path.read_bytes()) for path in paths}
    args.output.mkdir(parents=True, exist_ok=False)
    cases = []
    for operation in (derived_view_ad, independent_leaf_guard):
        for route in ('as_strided111', 'transpose159', 'strided60014'):
            name = operation.__name__ + '_' + route
            row = {'case': name, 'status': 'FAIL'}
            try:
                with ht.TensorSession(args.binary, expected_sha256=args.sha256,
                                      trace_directory=args.output / name, timeout=120) as session:
                    try:
                        row.update(operation(session, route))
                        v.need(session.audit(), 'complete native object obligations')
                        row['status'] = 'PASS'
                    except BaseException:
                        row['error'] = traceback.format_exc()
                row['frames'] = v.check_trace(args.output / name, native)
            except BaseException:
                row['transport_error'] = traceback.format_exc()
            v.save(args.output / (name + '.json'), row)
            cases.append(row)
            print(json.dumps({k: value for k, value in row.items() if k != 'observed'},
                             sort_keys=True), flush=True)
    unchanged = (v.pin(args.binary.read_bytes()) == native and
                 all(v.pin(path.read_bytes()) == sources[str(path)] for path in paths))
    report = {
        'schema': 'heptatorch.f64-derived-view-ad-probe.v1',
        'status': 'PASS' if unchanged and all(row['status'] == 'PASS' for row in cases) else 'FAIL',
        'total': len(cases), 'passed': sum(row['status'] == 'PASS' for row in cases),
        'frames': sum(row.get('frames', 0) for row in cases),
        'native': native, 'source_identity': sources, 'all_inputs_unchanged': unchanged,
        'cases': [{k: value for k, value in row.items() if k != 'observed'} for row in cases],
        'qualification': 'PASS establishes exact differentiation or explicit atomic refusal; unsupported_cleanly is not AD support',
        'all_tensor_operations_native': True, 'torch_or_numpy_executed': False,
        'full_pytorch_qualification': False,
    }
    v.save(args.output / 'report.json', report)
    print(json.dumps({k: report[k] for k in ('status', 'total', 'passed', 'frames')}), flush=True)
    return 0 if report['status'] == 'PASS' else 1


if __name__ == '__main__':
    raise SystemExit(main())
