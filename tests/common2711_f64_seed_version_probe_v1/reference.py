#!/usr/bin/env python3
"""Complete original oracle custody plus actual F64 seed-copy branch observations."""
import hashlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORIGINAL = ROOT / 'tests/rankn_minmax_v1/reference.py'
ORIGINAL_SHA = '39c9c306ed9ff2261e51bd9083599bfba9f33ff41bde9d58f69164ed44f65439'


def collect(torch, pin, helper, cases, sample):
    import gc
    recipe = sample['recipe']
    backing = bytearray.fromhex(recipe['physical_hex'])
    base = torch.frombuffer(backing, dtype=torch.float64)
    leaf = torch.as_strided(base, recipe['shape'], recipe['strides'], recipe['offset']).detach().requires_grad_()
    target = leaf if sample['target'] == 'direct' else (-leaf if sample['target'] == 'neg' else leaf.clone())
    if target is not leaf:
        target.retain_grad()
    def value(tensor):
        if tensor is None:
            return None
        before = int(tensor._version)
        snapshot = helper.snapshot(tensor, pin)
        identity = helper.identity(tensor)
        after = int(tensor._version)
        pin.need(before == after == snapshot['version'] == identity['version'],
                 'actual raw version is unchanged by every observation helper')
        return dict(snapshot=snapshot, identity=identity,
                    raw_version_before_snapshot=before, raw_version_after_snapshot=after)
    initial = dict(leaf=value(leaf), target=value(target))
    held_seeds = []
    if sample['seed'] == 'held-explicit':
        held_seeds = [torch.full_like(target, scalar) for scalar in (1., -2., 3.)]
    seeds_before = [value(seed) for seed in held_seeds]
    temporary_observations = []
    def temporary_seed(index):
        seed = torch.full_like(target, (1., -2., 3.)[index])
        temporary_observations.append(value(seed))
        return seed
    def state():
        return dict(leaf=value(leaf), target=value(target),
                    leaf_gradient=value(leaf.grad), target_gradient=value(target.grad))
    results = []; held_gradients = []
    for index in range(3):
        if index == 2:
            before = state()
            leaf.grad = None
            if target is not leaf:
                target.grad = None
            results.append(dict(action='clear', status='success', before=before, after=state()))
        before = state()
        if sample['seed'] == 'implicit':
            returned = target.backward(retain_graph=True)
        elif sample['seed'] == 'held-explicit':
            returned = target.backward(held_seeds[index], retain_graph=True)
        else:
            returned = target.backward(temporary_seed(index), retain_graph=True)
        pin.need(returned is None and leaf.grad is not None and target.grad is not None,
                 'actual complete F64 backward returns and both observed gradients')
        after = state()
        held_gradients.extend((leaf.grad, target.grad))
        pin.need(after['leaf'] == initial['leaf'] and after['target'] == initial['target'],
                 'complete original leaf and target source bytes/metadata unchanged')
        results.append(dict(action='backward'+str(index), status='success', before=before, after=after))
    pin.need([row['action'] for row in results] == sample['actions'], 'all fixed branch observations in order')
    pin.need([value(seed) for seed in held_seeds] == seeds_before, 'every externally held seed remains unchanged')
    observation = dict(id=sample['id'], input_sha256=cases.digest(sample), initial=initial,
                       held_seeds_before=seeds_before, held_seeds_after=[value(seed) for seed in held_seeds],
                       temporary_seeds=temporary_observations, results=results, calls=len(results),
                       actual_Torch_executed=True, native_executed=False,
                       expected_gradient_values_or_versions_calculated_by_host=False,
                       native_support_or_new_numerical_qualification_claimed=False)
    held_gradients.clear(); held_seeds.clear(); target = None; leaf = None; base = None; backing = None
    gc.collect()
    return observation


raw = ORIGINAL.read_bytes()
if hashlib.sha256(raw).hexdigest() != ORIGINAL_SHA:
    raise ValueError('complete fixed original oracle lifecycle')
source = raw.decode()
edits = [
    ('def collect(torch, pin, helper, cases, sample):', 'def historical_unused_collect(torch, pin, helper, cases, sample):', 1),
    ('heptatorch.rankn-minmax.', 'heptatorch.f64-seed-version-boundary.', 2),
    ('and len(rows) == fixed["cases"] == 1029', 'and len(rows) == fixed["cases"] == 24', 1),
    ('and sum(len(row["actions"]) for row in rows) == fixed["calls"] == 2058,',
     'and sum(len(row["actions"]) for row in rows) == fixed["calls"] == 96,', 1),
]
for before, after, count in edits:
    if source.count(before) != count or after in source:
        raise ValueError('one complete actual diagnostic population substitution')
    source = source.replace(before, after)
inverse = source
for before, after, count in reversed(edits):
    if inverse.count(after) != count:
        raise ValueError('full diagnostic collector inverse cardinality')
    inverse = inverse.replace(after, before)
if inverse.encode() != raw:
    raise ValueError('entire original oracle source must restore')
DERIVATION = dict(original_sha256=ORIGINAL_SHA, effective_sha256=hashlib.sha256(source.encode()).hexdigest(),
                  entire_original_source_inverse=True, original_oracle_process_library_and_EOF_predicates_unchanged=True,
                  cases=24, events=96, backward_calls=72, numerical_qualification_granted=False,
                  edits=[dict(before=a, after=b, occurrences=n) for a,b,n in edits])
scope = dict(__name__='f64_seed_version_complete_actual_reference', __file__=str(Path(__file__).resolve()), collect=collect)
exec(compile(source, str(HERE / 'derived-reference.py'), 'exec'), scope)
main = scope['main']
if __name__ == '__main__':
    main()
