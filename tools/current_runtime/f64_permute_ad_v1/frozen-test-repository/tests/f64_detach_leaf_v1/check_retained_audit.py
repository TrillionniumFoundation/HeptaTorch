"""Native audit purity and direct-backward boundaries for retained F64 roots."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys
import traceback

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'bindings/python'))
import heptatorch as ht

HELPER = Path(__file__).with_name('check_derived_views.py')
spec = importlib.util.spec_from_file_location('derived_view_probes', HELPER)
p = importlib.util.module_from_spec(spec)
spec.loader.exec_module(p)
v = p.v


def complete_visible_state(watched):
    result = {}
    for name, tensor in watched.items():
        metadata = tensor.metadata()
        native = tensor._session.native
        if tensor._rankn:
            commands = [(147, 1, 2, tensor._handle), (96, tensor._handle, 2)]
        else:
            commands = [(13, tensor._handle), (96, tensor._handle, 0)]
        # The rank-N descriptor command is versioned and occupies its own frame.
        rows = [native.command(*command) for command in commands]
        result[name] = {
            'tensor': v.tensor_snapshot(tensor),
            'complete_public_descriptors': [
                {'opcode': row.opcode, 'value': row.value, 'payload_hex': row.payload.hex()}
                for row in rows],
        }
    return result


def audit_once(session, watched, active, gradient):
    v.need(active.grad is gradient, 'actual gradient binding before audit')
    before = complete_visible_state(watched)
    try:
        v.need(session.audit(), 'native audit acknowledgement')
        status = 0
    except ht.NativeError as error:
        status = error.status
        v.need(status == 9, 'exact audit obligation refusal')
    after = complete_visible_state(watched)
    v.need(before == after,
           'audit success/refusal preserves every complete public descriptor, value and Version')
    v.need(active.grad is gradient, 'audit preserves the actual native gradient binding')
    return {'native_status': status, 'before': before, 'after': after,
            'all_visible_state_unchanged': True}


def operation(session, route, independent):
    root = session.tensor([[2., 3., 4.], [5., 6., 7.]], dtype=ht.float64)
    view, unused = p.make_view(session, root, route)
    active = view if independent else root
    active.requires_grad_(True)
    active.grad = session.full(active.shape, 11., dtype=ht.float64)
    gradient = active.grad
    seed = session.ones(view.shape, dtype=ht.float64)
    watched = {'root': root, 'view': view, 'gradient': gradient, 'seed': seed}
    audits = [audit_once(session, watched, active, gradient),
              audit_once(session, watched, active, gradient)]
    disposition = 'independent_leaf_audit'
    backward_status = None
    if not independent:
        before_backward = complete_visible_state(watched)
        try:
            view.backward(seed)
        except ht.NativeError as error:
            backward_status = error.status
            v.need(backward_status in (5, 7), 'direct derived-view backward explicitly refuses')
            v.need(complete_visible_state(watched) == before_backward and root.grad is gradient,
                   'refused direct backward preserves all complete descriptors and root gradient')
            disposition = 'direct_backward_unsupported_cleanly'
        else:
            backward_status = 0
            expected = ([11., 12., 11., 12., 11., 11.]
                        if route == 'as_strided111' else [12.] * 6)
            v.need(root.grad is not None and root.grad.to_bytes() == v.data(expected, ht.float64),
                   'accepted direct derived-view backward accumulates the exact root gradient')
            watched['gradient'] = root.grad
            disposition = 'direct_backward_supported_exact'
        audits.append(audit_once(session, watched, active, watched['gradient']))
    return {'disposition': disposition, 'direct_backward_status': backward_status,
            'audits': audits, 'all_audits_passed': all(row['native_status'] == 0 for row in audits),
            'all_visible_audit_states_unchanged': all(row['all_visible_state_unchanged'] for row in audits)}


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--binary', type=Path, required=True)
    parser.add_argument('--sha256', required=True)
    parser.add_argument('--runtime-source', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    native = v.pin(args.binary.read_bytes())
    v.need(native['sha256'] == args.sha256, 'pinned native image')
    paths = [Path(__file__), HELPER, p.HELPER, args.runtime_source]
    paths.extend(sorted((ROOT / 'bindings/python/heptatorch').glob('*.py')))
    sources = {str(path): v.pin(path.read_bytes()) for path in paths}
    args.output.mkdir(parents=True, exist_ok=False)
    rows = []
    for independent in (False, True):
        for route in ('as_strided111', 'transpose159', 'strided60014'):
            name = ('independent_leaf_' if independent else 'derived_view_') + route
            row = {'case': name, 'status': 'FAIL'}
            try:
                with ht.TensorSession(args.binary, expected_sha256=args.sha256,
                                      trace_directory=args.output / name, timeout=120) as session:
                    try:
                        row['observed'] = operation(session, route, independent)
                        v.need(row['observed']['all_audits_passed'], 'all native audits pass')
                        row['status'] = 'PASS'
                    except BaseException:
                        row['error'] = traceback.format_exc()
                row['frames'] = v.check_trace(args.output / name, native)
            except BaseException:
                row['transport_error'] = traceback.format_exc()
            v.save(args.output / (name + '.json'), row)
            rows.append(row)
            print(json.dumps({key: value for key, value in row.items() if key != 'observed'},
                             sort_keys=True), flush=True)
    unchanged = (v.pin(args.binary.read_bytes()) == native and
                 all(v.pin(path.read_bytes()) == sources[str(path)] for path in paths))
    report = {
        'schema': 'heptatorch.f64-audit-purity-probe.v1',
        'status': 'PASS' if unchanged and all(row['status'] == 'PASS' for row in rows) else 'FAIL',
        'total': len(rows), 'passed': sum(row['status'] == 'PASS' for row in rows),
        'frames': sum(row.get('frames', 0) for row in rows),
        'native': native, 'source_identity': sources, 'all_inputs_unchanged': unchanged,
        'cases': [{key: value for key, value in row.items() if key != 'observed'} for row in rows],
        'internal_616_directly_exposed': False,
        'visible_descriptor_opcodes': [13, 96, 147],
        'scope': 'repeated exact audit results, complete public descriptor payloads, alias data, Versions and actual gradient bindings',
        'all_tensor_operations_native': True, 'torch_or_numpy_executed': False,
        'full_pytorch_qualification': False,
    }
    v.save(args.output / 'report.json', report)
    print(json.dumps({key: report[key] for key in ('status', 'total', 'passed', 'frames')}), flush=True)
    return 0 if report['status'] == 'PASS' else 1


if __name__ == '__main__':
    raise SystemExit(main())
