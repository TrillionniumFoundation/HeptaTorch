#!/usr/bin/env python3
"""Four actual Torch automatic-backward observations; no candidate execution.

The complete17 snapshot, construction, image and pairwise relationship readers
are byte-identical to the frozen transpose observer. No intended gradient or
native integer model produces a reference value. Torch errors remain outcomes.
"""
import gc
import hashlib
import itertools
import json
import traceback
import weakref
from pathlib import Path

HERE = Path(__file__).resolve().parent
PLAN_SHA = '3a6744e20407b6e9b3fd05d073a9a06e7bb5929b15216412b581d87182bc6173'
PLAN_BYTES = 24470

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

def images(values):
    return {name: snapshot(value) for name, value in values.items()}

def relations(values):
    return {a + '--' + b: dict(same_tensor=values[a] is values[b],
        same_storage=values[a].untyped_storage()._cdata == values[b].untyped_storage()._cdata,
        left_version=values[a]._version, right_version=values[b]._version)
        for a, b in itertools.combinations(values, 2)}

def recipes():
    raw = (HERE / 'fixed-four-plan.json').read_bytes()
    need(len(raw) == PLAN_BYTES and hashlib.sha256(raw).hexdigest() == PLAN_SHA,
         'entire frozen automatic-backward four-case plan')
    rows = json.loads(raw)['cases']
    need(len(rows) == 4 and [(r['dtype'], r['order']) for r in rows] ==
         [(5, 'base-first'), (5, 'view-first'), (6, 'base-first'), (6, 'view-first')],
         'all original four dtype and release-order cases')
    return rows


def leaf_from(values):
    if 'base' in values:
        return values['base']
    for name in ('view1', 'view2'):
        if name in values:
            return values[name]._base
    return None


def live_roles(values, binding_name):
    result = {name: value for name, value in values.items() if name != 'newgrad_second'}
    base = leaf_from(values)
    if base is not None:
        result['base'] = base
        if base.grad is not None:
            # The label names the declared API role. Identity and bytes below
            # are read from actual .grad, never synthesized from that label.
            name = binding_name if binding_name is not None else 'unexpected_bound_gradient'
            result[name] = base.grad
    return result


def group(values, refs, binding_name, label):
    live = live_roles(values, binding_name)
    base = leaf_from(values)
    grad = None if base is None else base.grad
    impls = {name: int(value._cdata) for name, value in live.items()}
    public_counts = {name: sum(int(value._cdata) == impls[name] for value in values.values())
                     for name in live}
    bound_roles = [] if grad is None else [name for name, value in live.items()
                                         if int(value._cdata) == int(grad._cdata)]
    return dict(label=label, snapshots=images(live), relations=relations(live),
        tensor_identities={name: dict(python_id=id(value), tensor_impl=int(value._cdata),
            storage_impl=int(value.untyped_storage()._cdata)) for name, value in live.items()},
        public_counts=public_counts,
        weak_liveness={name: ref() is not None for name, ref in refs.items()},
        leaf_binding=dict(leaf_present=base is not None, leaf_public='base' in values,
            gradient_is_none=grad is None, gradient_roles=sorted(bound_roles)),
        view_edges={name: dict(has_base=value._base is not None,
            base_is_leaf=base is not None and value._base is base,
            base_impl_is_leaf=base is not None and value._base is not None
                and int(value._base._cdata) == int(base._cdata))
            for name, value in live.items() if name in ('view1', 'view2')})


def observe_one(torch, row):
    values, refs, timeline, controls = {}, {}, [], []
    binding_name = None
    result = dict(case_id=row['case_id'], dtype=row['dtype'], order=row['order'], recipe=row,
                  status=None, stage='construction', snapshots=None,
                  no_candidate_executed=True, no_model_expectation_used=True,
                  automatic_backward=True, retain_graph_argument_not_supplied=True,
                  create_graph_argument_not_supplied=True)

    def add(name, value):
        values[name] = value
        refs[name] = weakref.ref(value)

    def record(label):
        gc.collect()
        timeline.append(group(values, refs, binding_name, label))

    def backward(label, view):
        result['stage'] = label
        # This is the actual automatic autograd entry. No explicit VJP,
        # scatter, native formula, or replacement gradient is used here.
        returned = values[view].backward(values['seed'])
        need(returned is None, 'actual Tensor.backward returns None')

    try:
        add('base', make_tensor(torch, dict(dtype=row['dtype'], input=row['base'])))
        add('seed', make_tensor(torch, dict(dtype=row['dtype'], input=row['seed'])))
        record('created')
        returned = values['base'].requires_grad_(True)
        need(returned is values['base'], 'same real leaf requires_grad_ result')
        del returned
        record('leaf')
        for name in ('view1', 'view2'):
            geometry = row[name]
            add(name, torch.as_strided(values['base'], geometry['shape'], geometry['strides'],
                                      geometry['storage_offset']))
            record('after-' + name)
        need(values['base'].grad is None, 'actual fresh leaf has no gradient')

        backward('first-backward', 'view1')
        binding_name = 'oldgrad'
        record('first-backward')
        add('oldgrad', values['base'].grad)
        record('get-first-gradient')
        backward('second-backward', 'view1')
        record('second-backward')
        backward('second-path-shared-leaf', 'view2')
        record('second-path-shared-leaf')

        # The wire transaction rollback and stale-handle control have no
        # Tensor API equivalent. They remain native-only checks in the plan.
        add('badseed', make_tensor(torch, dict(dtype=row['dtype'], input=row['badseed'])))
        record('badseed-created')
        result['stage'] = 'seed-shape-original-refusal'
        before = group(values, refs, binding_name, 'shape-before')
        failure = None
        try:
            values['view1'].backward(values['badseed'])
        except BaseException as error:
            failure = dict(type=type(error).__name__, message=str(error),
                           traceback=traceback.format_exc())
        after = group(values, refs, binding_name, 'shape-after')
        controls.append(dict(label='seed-shape-original-refusal', exception=failure,
            snapshots_before=before['snapshots'], snapshots_after=after['snapshots'],
            identities_before=before['tensor_identities'], identities_after=after['tensor_identities'],
            actual_snapshots_unchanged=before['snapshots'] == after['snapshots'],
            actual_identities_unchanged=before['tensor_identities'] == after['tensor_identities']))
        record('shape-rollback')

        result['stage'] = 'clear-first-gradient'
        values['base'].grad = None
        binding_name = None
        record('cleared-public-gradient-survives')
        need(values['base'].grad is None, 'actual None after clearing .grad')
        backward('recreate-new-gradient', 'view2')
        binding_name = 'newgrad'
        record('recreate-new-gradient')
        add('newgrad', values['base'].grad)
        record('get-new-gradient')
        add('newgrad_second', values['base'].grad)
        record('second-public-acquire')
        del values['newgrad_second']
        record('one-public-gradient-left')
        del values['newgrad']
        record('private-gradient-retained')
        values['newgrad'] = values['base'].grad
        refs['newgrad_republished'] = weakref.ref(values['newgrad'])
        record('republish-private-gradient')

        result['stage'] = 'interleaved-release'
        if row['order'] == 'base-first':
            del values['base']
            record('private-base-two-views')
            backward('private-base-backward', 'view2')
            record('private-base-backward')
            del values['view1']
            record('one-view-retains-base')
            del values['view2']
            binding_name = None
            record('views-gone-gradients-public')
        else:
            del values['view1']
            record('one-view-left')
            del values['view2']
            record('base-owns-gradient-after-views')
            del values['base']
            binding_name = None
            record('base-gone-gradients-public')
        for name in ('oldgrad', 'newgrad', 'seed', 'badseed'):
            del values[name]
            record('released-' + name)
        need(not values, 'all declared strong public roles released')
        need(all(ref() is None for ref in refs.values()), 'all observed Python wrappers released')
        result.update(status='ok', stage='complete')
    except BaseException as error:
        result.update(status='error', error=dict(type=type(error).__name__, message=str(error),
                      traceback=traceback.format_exc()))
        result['error_snapshots'] = images(live_roles(values, binding_name))
    finally:
        values.clear()
        gc.collect()
        result['final_weak_liveness'] = {name: ref() is not None for name, ref in refs.items()}
        result['timeline'] = timeline
        result['controls'] = controls
        result['snapshots'] = sum(len(item['snapshots']) for item in timeline)
    return result


def observe_all(torch, output):
    output = Path(output)
    need(not output.exists(), 'new independent four-case reference output')
    output.mkdir(parents=True, exist_ok=False)
    actual = []
    with (output / 'observations.jsonl').open('xb') as stream:
        for row in recipes():
            result = observe_one(torch, row)
            raw = (json.dumps(result, sort_keys=True, separators=(',', ':'), allow_nan=False) + '\n').encode()
            stream.write(raw)
            stream.flush()
            actual.append(dict(case_id=row['case_id'], dtype=row['dtype'], order=row['order'], bytes=len(raw),
                sha256=hashlib.sha256(raw).hexdigest(), status=result['status'],
                checkpoints=len(result['timeline']), snapshots=result['snapshots']))
    report = dict(schema='heptatorch.typed-autograd217.reference4-observer.v1',
        fixed_recipe_sha256=PLAN_SHA, original_recipes=4, lifetime_instances=len(actual), rows=actual,
        torch_runtime_custody='EXTERNAL_SUPERVISOR_REQUIRED', candidate_executed=False,
        automatic_backward_observed=True, general_DAG_qualified=False,
        native_wire_controls_not_emulated=['native-late-multi-command-rollback', 'old-public-handle-refused'])
    with (output / 'observer-report.json').open('xb') as stream:
        stream.write((json.dumps(report, sort_keys=True, indent=2) + '\n').encode())
    return report


if __name__ == '__main__':
    raise SystemExit('Reference execution requires the exact admitted private runtime and custody collector.')
