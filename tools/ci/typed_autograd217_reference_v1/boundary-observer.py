#!/usr/bin/env python3
"""Additional fixed12 Torch layout observations; no model values or candidate."""
import gc
import hashlib
import json
from pathlib import Path
import traceback
import weakref

PLAN_SHA = 'c2eadb3c079d77a37f6d4e4688349836daf9820d2eccd366c0eab15706619584'
PLAN_BYTES = 12697
FIELDS = ["shape","strides","numel","storage_offset","storage_bytes","version","requires_grad","is_leaf","grad_fn","physical_hex","logical_hex","contiguous","channels_last","dtype","element_width","is_view","base_is_none"]

def need(ok, message):
    if not ok:
        raise AssertionError(message)

def recipes(path):
    raw = Path(path).read_bytes()
    need(len(raw) == PLAN_BYTES and hashlib.sha256(raw).hexdigest() == PLAN_SHA,
         'entire independent fixed12 boundary plan')
    plan = json.loads(raw)
    rows = plan['cases']
    need(plan['declared_cases'] == len(rows) == 12 and plan['snapshot_fields'] == FIELDS,
         'unchanged fixed denominator and all original17 fields')
    expected = [(dtype, layout, view) for dtype in (5, 6)
                for layout in ('canonical', 'zero-singleton', 'positive-singleton')
                for view in ('nonempty', 'empty')]
    need([(r['dtype'], r['layout'], r['view_kind']) for r in rows] == expected
         and [r['case_id'] for r in rows] == list(range(12)), 'entire ordered fixed12 set')
    return rows

def exception_record(error):
    return dict(type=type(error).__name__, module=type(error).__module__,
                message=str(error), representation=repr(error), traceback=traceback.format_exc())

def group(original, values, refs, label):
    live = dict(values)
    base = values.get('base')
    gradient = None if base is None else base.grad
    if gradient is not None:
        live['bound_grad'] = gradient
    snapshots = original.images(live)
    need(all(set(row) == set(FIELDS) and len(row) == 17 for row in snapshots.values()),
         'each captured Tensor has all unmodified original17 fields')
    identities = {name: dict(python_id=id(value), tensor_impl=int(value._cdata),
                             storage_impl=int(value.untyped_storage()._cdata))
                  for name, value in live.items()}
    view = values.get('view')
    view_base = None if view is None else view._base
    return dict(label=label, snapshots=snapshots, relations=original.relations(live),
        tensor_identities=identities,
        leaf_binding=dict(leaf_present=base is not None,
            gradient_is_none=gradient is None,
            same_python_roles=[] if gradient is None else
                sorted(name for name, value in live.items() if value is gradient),
            same_tensor_impl_roles=[] if gradient is None else
                sorted(name for name, value in live.items()
                       if int(value._cdata) == int(gradient._cdata))),
        view_edge=dict(view_present=view is not None, has_base=view_base is not None,
            base_is_leaf=base is not None and view_base is base,
            base_impl_is_leaf=base is not None and view_base is not None
                and int(view_base._cdata) == int(base._cdata)),
        weak_liveness={name: ref() is not None for name, ref in refs.items()})

def observe_one(torch, original, row):
    values, refs, timeline = {}, {}, []
    result = dict(case_id=row['case_id'], dtype=row['dtype'], layout=row['layout'],
        view_kind=row['view_kind'], recipe=row, status=None, stage='construction',
        call_returns=[], detach_clone_branch='NOT_INSTRUMENTED',
        expected_values_used=False, candidate_executed=False,
        backward_retain_graph_argument_not_supplied=True,
        backward_create_graph_argument_not_supplied=True)

    def add(name, value):
        values[name] = value
        refs[name] = weakref.ref(value)

    def record(label):
        gc.collect()
        timeline.append(group(original, values, refs, label))

    def backward(label):
        result['stage'] = label
        returned = values['view'].backward(values['seed'])
        result['call_returns'].append(dict(operation=label, returned_is_none=returned is None,
                                           type=type(returned).__name__))
        del returned
        record(label)

    try:
        add('base', original.make_tensor(torch, dict(dtype=row['dtype'], input=row['base'])))
        add('seed', original.make_tensor(torch, dict(dtype=row['dtype'], input=row['seed'])))
        record('created')
        result['stage'] = 'requires-grad'
        returned = values['base'].requires_grad_(True)
        result['call_returns'].append(dict(operation='requires-grad',
            returned_is_base=returned is values['base'], type=type(returned).__name__))
        del returned
        record('leaf')
        result['stage'] = 'as-strided-view'
        geometry = row['view']
        add('view', torch.as_strided(values['base'], geometry['shape'], geometry['strides'],
                                    geometry['storage_offset']))
        record('view-created')
        backward('first-backward')
        result['stage'] = 'hold-first-gradient'
        if values['base'].grad is not None:
            add('oldgrad', values['base'].grad)
        record('first-gradient-held')
        backward('repeat-backward')
        result['stage'] = 'clear-gradient'
        values['base'].grad = None
        record('cleared-old-gradient-held')
        backward('recreate-gradient')
        result['stage'] = 'hold-recreated-gradient'
        if values['base'].grad is not None:
            add('newgrad', values['base'].grad)
        record('recreated-gradient-held')
        for name in ('view', 'base', 'oldgrad', 'newgrad', 'seed'):
            result['stage'] = 'release-' + name
            if name in values:
                del values[name]
            record('released-' + name)
        result.update(status='captured', stage='complete')
    except BaseException as error:
        result.update(status='error', error=exception_record(error))
        try:
            record('after-error')
        except BaseException as capture_error:
            result['error_snapshot_capture_error'] = exception_record(capture_error)
    finally:
        try:
            values.clear()
            gc.collect()
            result['final_weak_liveness'] = {name: ref() is not None for name, ref in refs.items()}
        except BaseException as cleanup_error:
            result['cleanup_error'] = exception_record(cleanup_error)
            result['status'] = 'error'
        result['timeline'] = timeline
        result['checkpoints'] = len(timeline)
        result['snapshots'] = sum(len(item['snapshots']) for item in timeline)
        result['fields'] = 17 * result['snapshots']
    return result

def observe_all(torch, original, plan_path, output):
    specs = recipes(plan_path)
    output = Path(output)
    need(not output.exists(), 'new independent boundary observation directory')
    output.mkdir(parents=True, exist_ok=False)
    rows = []
    with (output / 'observations.jsonl').open('xb') as stream:
        for recipe in specs:
            result = observe_one(torch, original, recipe)
            raw = (json.dumps(result, sort_keys=True, separators=(',', ':'), allow_nan=False) + '\n').encode()
            stream.write(raw)
            stream.flush()
            rows.append(dict(case_id=result['case_id'], dtype=result['dtype'],
                layout=result['layout'], view_kind=result['view_kind'], status=result['status'],
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                checkpoints=result['checkpoints'], snapshots=result['snapshots'], fields=result['fields']))
    report = dict(schema='heptatorch.typed-autograd217.layout-boundary-observer.v1',
        fixed_plan_sha256=PLAN_SHA, declared_cases=12, rows=rows,
        custody='EXTERNAL_ORIGINAL_SUPERVISOR_REQUIRED', no_candidate_executed=True,
        expected_values_used=False, detach_clone_branch_instrumented=False,
        native_or_official_equality_qualified=False,
        public_roles_are_python_references_not_native_owner_or_cpp_use_counts=True)
    with (output / 'observer-report.json').open('xb') as stream:
        stream.write((json.dumps(report, sort_keys=True, indent=2, allow_nan=False) + '\n').encode())
    return report

if __name__ == '__main__':
    raise SystemExit('Use the pinned private-runtime boundary worker with original custody.')
