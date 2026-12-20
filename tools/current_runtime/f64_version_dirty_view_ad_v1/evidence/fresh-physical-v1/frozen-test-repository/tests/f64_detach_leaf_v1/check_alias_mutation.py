"""Additional native alias regressions; original 50+32 cases are unchanged."""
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

VERSION_CHECKS = Path(__file__).with_name('check_versions.py')
spec = importlib.util.spec_from_file_location('alias_version_checks', VERSION_CHECKS)
v = importlib.util.module_from_spec(spec)
spec.loader.exec_module(v)


def rankn_parameter(session, rank=5):
    shape = (1,) * (rank - 1) + (2,)
    parameter = session.from_bytes(v.data([2., 3.], ht.float32), shape,
                                   dtype=ht.float32, requires_grad=True)
    parameter.grad = session.from_bytes(v.data([7., 11.], ht.float32), shape,
                                        dtype=ht.float32)
    return parameter


def rankn_bound_fill(session, rank):
    parameter = rankn_parameter(session, rank)
    alias, gradient = parameter.detach(), parameter.grad
    watched = {'parameter': parameter, 'alias': alias, 'gradient': gradient}
    before = v.snapshots(watched)
    v.refuses(5, lambda: session.native.request([v.fill_command(parameter, 8., 0)]))
    v.need(v.snapshots(watched) == before, 'rank-N grad-mode fill refusal is atomic')
    v.fill(parameter, 8.)
    v.need(parameter.to_bytes() == alias.to_bytes() == v.data([8., 8.], ht.float32), 'rank-N fill uses shared native Storage')
    v.need(parameter.metadata().version == alias.metadata().version == before['parameter']['metadata']['version'] + 1, 'rank-N shared Version increments once')
    v.need(parameter.grad is gradient and v.tensor_snapshot(gradient) == before['gradient'], 'rank-N gradient binding and bytes survive fill')
    return v.snapshots(watched)


def rankn_frame_rollback(session):
    parameter = rankn_parameter(session)
    alias, gradient = parameter.detach(), parameter.grad
    output = parameter.cumprod(-1)
    seed = session.ones(parameter.shape)
    watched = {'parameter': parameter, 'alias': alias, 'gradient': gradient,
               'output': output, 'seed': seed}
    before = v.snapshots(watched)
    v.refuses(6, lambda: session.native.request([
        v.fill_command(parameter, 8.), (57, output._handle, seed._handle, 0)]))
    v.need(v.snapshots(watched) == before, 'rank-N failed compound frame rolls back data, Version and gradients')
    output.backward(seed)
    v.need(parameter.grad.to_bytes() == v.data([11., 13.], ht.float32), 'rank-N original Saved graph remains usable after rollback')
    current_gradient = parameter.grad
    watched['gradient'] = current_gradient
    fresh = parameter.cumprod(-1)
    watched['fresh'] = fresh
    v.fill(parameter, 8.)
    after = v.snapshots(watched)
    v.refuses(6, lambda: fresh.backward(seed))
    v.need(v.snapshots(watched) == after, 'rank-N direct Saved mutation preserves every gradient on refusal')
    v.need(parameter.grad is current_gradient, 'rank-N refusal preserves the actual gradient binding')
    return after


def f64_base(session):
    return session.tensor([[2., 3., 4.], [5., 6., 7.]], dtype=ht.float64)


def f64_leaf_view(session, transposed):
    base = f64_base(session)
    shape, strides, offset = ((3, 2), (1, 3), 0) if transposed else ((2,), (2,), 1)
    values = [2., 5., 3., 6., 4., 7.] if transposed else [3., 5.]
    expected_gradient = [4., 10., 6., 12., 8., 14.] if transposed else [6., 10.]
    view = base.as_strided(shape, strides, offset).requires_grad_()
    v.need(view.is_leaf and view.requires_grad and not base.requires_grad, 'F64 view is an independent native leaf')
    v.need(view.metadata().storage_id == base.metadata().storage_id and view.metadata().version_id == base.metadata().version_id, 'F64 view preserves Storage and Version')
    v.need(view.to_bytes() == v.data(values, ht.float64), 'native noncontiguous view geometry')
    before = v.snapshots({'base': base, 'view': view})
    v.refuses(5, lambda: session.native.request([v.fill_command(view, 8., 0)]))
    v.need(v.snapshots({'base': base, 'view': view}) == before, 'F64 view owner repair preserves the mutation guard')
    view.requires_grad_(False)
    v.need(not view.requires_grad, 'independent leaf-view disable')
    view.requires_grad_(True)
    output = view * view
    seed = session.ones(shape, dtype=ht.float64)
    if not transposed:
        base.release()
    output.backward(seed)
    v.need(view.grad.to_bytes() == v.data(expected_gradient, ht.float64), 'F64 noncontiguous view receives exact explicit-seed gradient')
    fresh = view * view
    watched = {'view': view, 'gradient': view.grad, 'output': fresh, 'seed': seed}
    v.fill(view, 8.)
    after = v.snapshots(watched)
    v.refuses(6, lambda: fresh.backward(seed))
    v.need(v.snapshots(watched) == after, 'F64 leaf view stale Saved refusal preserves the existing gradient')
    return after


def derived_views(session, multiple):
    base = f64_base(session)
    views = [base.as_strided((2,), (2,), 1)]
    if multiple:
        views.append(base.transpose(0, 1))
        meta = base.metadata()
        config = _rankn.geometry((3, 2), (1, 3), ht.float64, 0,
                                 meta.storage_bytes // ht.float64.itemsize)
        views.append(session._wrap(session.native.command(
            60014, 1, 1, base._handle, Payload(config), len(config)), rankn=True))
    for view in views:
        v.need(not view.requires_grad and view.is_leaf, 'derived F64 views start without history')
        v.need(view.metadata().storage_id == base.metadata().storage_id and view.metadata().version_id == base.metadata().version_id, 'every native view is an actual alias')
    return base, views


def f64_root_toggle(session, multiple):
    base, views = derived_views(session, multiple)
    initial = base.metadata()
    for flag in (True, False, True):
        base.requires_grad_(flag)
        v.need(base.requires_grad == flag and all(view.requires_grad == flag for view in views), 'F64 root transition synchronizes each existing derived view')
        v.need(base.metadata().version == initial.version and all(view.metadata().version == initial.version for view in views), 'requires transition preserves mutation Versions')
    if multiple:
        views.pop(1).release()
        base.requires_grad_(False)
        base.requires_grad_(True)
        v.need(all(view.requires_grad for view in views), 'released child is removed from exact root retain count')
    base.requires_grad_(False)
    watched = {'base': base, **{f'view{i}': view for i, view in enumerate(views)}}
    before = v.snapshots(watched)
    v.refuses(7, lambda: session.native.request([(90, base._handle, 1), (90, base._handle, 2)]))
    v.need(v.snapshots(watched) == before, 'failed flag frame rolls back the root and every derived-view flag')
    base.requires_grad_(True)
    base.backward(session.ones(base.shape, dtype=ht.float64))
    v.need(base.grad.to_bytes() == v.data([1.] * 6, ht.float64), 'root with retained views receives exact direct gradient')
    watched['gradient'] = base.grad
    return v.snapshots(watched)


def f64_root_saved(session):
    base, views = derived_views(session, False)
    base.requires_grad_(True)
    base.grad = session.full(base.shape, 11., dtype=ht.float64)
    output = base * base
    seed = session.ones(base.shape, dtype=ht.float64)
    watched = {'base': base, 'view': views[0], 'gradient': base.grad,
               'output': output, 'seed': seed}
    v.fill(base, 8.)
    after = v.snapshots(watched)
    v.refuses(6, lambda: output.backward(seed))
    v.need(v.snapshots(watched) == after, 'root view-retain admission keeps stale Saved refusal transactional')
    return after


def cases():
    return [
        ('f32_rank5_bound_fill_guard', lambda s: rankn_bound_fill(s, 5)),
        ('f32_rank64_bound_fill_guard', lambda s: rankn_bound_fill(s, 64)),
        ('f32_rank5_saved_compound_frame_rollback', rankn_frame_rollback),
        ('f64_offset_leaf_source_release', lambda s: f64_leaf_view(s, False)),
        ('f64_transposed_leaf_saved_version', lambda s: f64_leaf_view(s, True)),
        ('f64_one_view_root_toggle', lambda s: f64_root_toggle(s, False)),
        ('f64_three_view_root_toggle_release', lambda s: f64_root_toggle(s, True)),
        ('f64_root_saved_after_native_fill', f64_root_saved),
    ]


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--binary', type=Path, required=True)
    parser.add_argument('--sha256', required=True)
    parser.add_argument('--runtime-source', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    native = v.pin(args.binary.read_bytes())
    v.need(native['sha256'] == args.sha256, 'pinned native image')
    args.output.mkdir(parents=True, exist_ok=False)
    source_paths = [Path(__file__), VERSION_CHECKS, Path(ht.__file__),
                    Path(ht._tensor.__file__), Path(ht._native.__file__),
                    Path(_rankn.__file__), args.runtime_source]
    sources = {str(path): v.pin(path.read_bytes()) for path in source_paths}
    rows = []
    for name, operation in cases():
        row = {'case': name, 'status': 'FAIL'}
        try:
            with ht.TensorSession(args.binary, expected_sha256=args.sha256,
                                  trace_directory=args.output / name, timeout=120) as session:
                try:
                    row['observed'] = operation(session)
                    v.need(session.audit(), 'complete native object obligations')
                    row['status'] = 'PASS'
                except BaseException:
                    row['error'] = traceback.format_exc()
            row['frames'] = v.check_trace(args.output / name, native)
        except BaseException:
            row['status'] = 'FAIL'
            row['transport_error'] = traceback.format_exc()
        v.save(args.output / (name + '.json'), row)
        rows.append(row)
        print(json.dumps({k: val for k, val in row.items() if k != 'observed'}, sort_keys=True), flush=True)
    unchanged = (v.pin(args.binary.read_bytes()) == native and
                 all(v.pin(path.read_bytes()) == sources[str(path)] for path in source_paths))
    report = {
        'schema': 'heptatorch.alias-mutation-regression.v1', 'native': native,
        'status': 'PASS' if unchanged and all(row['status'] == 'PASS' for row in rows) else 'FAIL',
        'total': len(rows), 'passed': sum(row['status'] == 'PASS' for row in rows),
        'frames': sum(row.get('frames', 0) for row in rows),
        'frames_scope': 'all completed cases including semantic refusals',
        'source_identity': sources, 'all_inputs_unchanged': unchanged,
        'cases': [{k: val for k, val in row.items() if k != 'observed'} for row in rows],
        'all_tensor_operations_native': True, 'torch_or_numpy_executed': False,
        'full_pytorch_qualification': False,
    }
    v.save(args.output / 'report.json', report)
    print(json.dumps({k: report[k] for k in ('status', 'total', 'passed', 'frames')}), flush=True)
    return 0 if report['status'] == 'PASS' else 1


if __name__ == '__main__':
    raise SystemExit(main())
