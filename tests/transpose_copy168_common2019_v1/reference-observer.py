#!/usr/bin/env python3
"""Independent Torch observation library for the original72 transpose recipes.

Importing this file does not import Torch or execute any candidate. A separate
admitted supervisor must supply the actual Torch module and its complete runtime
custody. The snapshot function below is the original complete17-field function.
No HIA coordinate model or intended_result is used to produce observations.
"""
import gc
import hashlib
import itertools
import json
import traceback
import weakref
from pathlib import Path

HERE = Path(__file__).resolve().parent
PLAN_SHA = 'bb511358c915f4d1ffbb162ee0bb904414eb649a8e3c65da96e3e55da5073b72'
ORDERS = ('source_then_output', 'output_then_source')

def need(ok, message):
    if not ok:
        raise AssertionError(message)

def snapshot(x):
 raw=bytes(x.untyped_storage());w=x.element_size();shape=list(x.shape);strides=list(x.stride());offset=x.storage_offset()
 logical=b"".join(raw[(offset+sum(i*s for i,s in zip(ix,strides)))*w:(offset+sum(i*s for i,s in zip(ix,strides)))*w+w] for ix in itertools.product(*(range(n) for n in shape)))
 return dict(shape=shape,strides=strides,numel=x.numel(),storage_offset=offset*w,storage_bytes=len(raw),version=x._version,
  requires_grad=int(x.requires_grad),is_leaf=x.is_leaf,grad_fn=None if x.grad_fn is None else type(x.grad_fn).__name__,
  physical_hex=raw.hex(),logical_hex=logical.hex(),contiguous=x.is_contiguous(),channels_last=x.is_contiguous(memory_format=__import__("torch").channels_last),
  dtype=str(x.dtype),element_width=w,is_view=x._is_view(),base_is_none=x._base is None)

def recipes():
    raw = (HERE / 'original-validation-plan.json').read_bytes()
    need(len(raw) == 129508 and hashlib.sha256(raw).hexdigest() == PLAN_SHA,
         'entire original72 recipe document')
    rows = json.loads(raw)['finite_cases']
    need(len(rows) == 72 and [row['case_id'] for row in rows] == list(range(72)),
         'complete original recipe order')
    return rows

def make_tensor(torch, row):
    geometry = row['input']
    raw = bytearray.fromhex(geometry['storage_hex'])
    dtype = {0: torch.float32, 1: torch.bool, 2: torch.int64, 4: torch.float64,
             5: torch.float16, 6: torch.bfloat16}[row['dtype']]
    root = torch.frombuffer(raw, dtype=dtype) if raw else torch.empty((0,), dtype=dtype)
    value = torch.as_strided(root, geometry['shape'], geometry['strides'],
                             geometry['storage_offset']).detach()
    need(bytes(value.untyped_storage()) == bytes(raw), 'actual source construction preserves all raw words')
    return value

def alias(torch, value):
    return torch.as_strided(value, list(value.shape), list(value.stride()), value.storage_offset()).detach()

def storage_proxy(torch, value):
    count = value.untyped_storage().nbytes() // value.element_size()
    return torch.as_strided(value, [count, 1, 1, 1, 1], [1, 1, 1, 1, 1], 0).detach()

def images(values):
    return {name: snapshot(value) for name, value in values.items()}

def relations(values):
    return {a + '--' + b: dict(same_tensor=values[a] is values[b],
        same_storage=values[a].untyped_storage()._cdata == values[b].untyped_storage()._cdata,
        left_version=values[a]._version, right_version=values[b]._version)
        for a, b in itertools.combinations(values, 2)}

def group(values, refs, label):
    return dict(label=label, snapshots=images(values), relations=relations(values),
                weak_liveness={name: ref() is not None for name, ref in refs.items()})

def release(values, refs, role, timeline):
    timeline.append(group(values, refs, 'release-' + role + '-before'))
    del values[role]
    gc.collect()
    timeline.append(group(values, refs, 'release-' + role + '-survivors'))

def observe_one(torch, row, order):
    need(order in ORDERS, 'original two lifetime orders')
    values, refs, timeline = {}, {}, []
    result = dict(case_id=row['case_id'], order=order, recipe=row,
                  status=None, stage='construction', snapshots=None,
                  no_candidate_executed=True, no_model_expectation_used=True)
    try:
        values['source'] = make_tensor(torch, row)
        values['source_alias'] = alias(torch, values['source'])
        refs.update({name: weakref.ref(value) for name, value in values.items()})
        timeline.append(group(values, refs, 'before-copy'))
        result['stage'] = 'torch.ops.aten.transpose_copy.int'
        values['output'] = torch.ops.aten.transpose_copy.int(values['source_alias'],
            int(row['arguments']['dim0']), int(row['arguments']['dim1']))
        refs['output'] = weakref.ref(values['output'])
        timeline.append(group(values, refs, 'after-copy'))
        values['output_alias'] = alias(torch, values['output'])
        refs['output_alias'] = weakref.ref(values['output_alias'])
        timeline.append(group(values, refs, 'four-independent-wrapper-roles'))
        result['initial_snapshots'] = timeline[-1]['snapshots']
        result['initial_relations'] = timeline[-1]['relations']
        for family in ('source', 'output'):
            role = family + '_proxy'
            values[role] = storage_proxy(torch, values[family])
            refs[role] = weakref.ref(values[role])
        result['stage'] = 'mutation-independence'
        for family, scalar in (('source', 0 if row['dtype'] == 1 else 2),
                                ('output', 1 if row['dtype'] == 1 else 3)):
            label = 'mutate-' + family + '-only'
            timeline.append(group(values, refs, label + '-before'))
            with torch.no_grad():
                returned = values[family + '_proxy'].fill_(scalar)
            need(returned is values[family + '_proxy'], 'actual fill_ returns the same proxy wrapper')
            del returned
            timeline.append(group(values, refs, label + '-after'))
        result['stage'] = 'interleaved-release'
        for role in ('source_proxy', 'output_proxy'):
            release(values, refs, role, timeline)
        order_roles = (('source', 'source_alias', 'output', 'output_alias') if order == ORDERS[0]
                       else ('output', 'output_alias', 'source', 'source_alias'))
        for role in order_roles:
            release(values, refs, role, timeline)
        need(not values and all(ref() is None for ref in refs.values()),
             'all six actual public wrappers have expired after their recorded releases')
        result.update(status='ok', stage='complete')
    except BaseException as error:
        result.update(status='error', error=dict(type=type(error).__name__, message=str(error),
                      traceback=traceback.format_exc()))
        result['error_snapshots'] = images(values)
        result['error_relations'] = relations(values)
    finally:
        for role in list(values):
            del values[role]
        gc.collect()
        result['final_weak_liveness'] = {name: ref() is not None for name, ref in refs.items()}
        result['timeline'] = timeline
        result['snapshots'] = sum(len(item['snapshots']) for item in timeline)
    return result

def observe_all(torch, output):
    """Called by a supervisor after it verifies and preserves runtime custody."""
    output = Path(output)
    need(not output.exists(), 'new independent reference output directory')
    output.mkdir(parents=True, exist_ok=False)
    rows = recipes(); actual = []
    with (output / 'observations.jsonl').open('xb') as stream:
        for row in rows:
            for order in ORDERS:
                result = observe_one(torch, row, order)
                raw = (json.dumps(result, sort_keys=True, separators=(',', ':'), allow_nan=False) + '\n').encode()
                stream.write(raw); stream.flush()
                actual.append(dict(case_id=row['case_id'], order=order, bytes=len(raw),
                    sha256=hashlib.sha256(raw).hexdigest(), status=result['status'],
                    snapshots=result['snapshots']))
    report = dict(schema='heptatorch.transpose2026.reference72-observer.v1',
        original_recipe_sha256=PLAN_SHA, original_recipes=72, lifetime_instances=len(actual),
        rows=actual, torch_runtime_custody='EXTERNAL_SUPERVISOR_REQUIRED', candidate_executed=False,
        original_frames_or_native_Owner_not_created=True)
    with (output / 'observer-report.json').open('xb') as stream:
        stream.write((json.dumps(report, sort_keys=True, indent=2) + '\n').encode())
    return report

if __name__ == '__main__':
    raise SystemExit('Reference execution requires an independently admitted supervisor and exact runtime custody.')
