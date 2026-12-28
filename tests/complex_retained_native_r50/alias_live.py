#!/usr/bin/env python3
"""Forty single-element cases test storage/version sharing and seed release."""
import importlib.util
from pathlib import Path
RUNNER = Path(__file__).with_name('run_live.py')
spec = importlib.util.spec_from_file_location('_retained_alias_runner', RUNNER)
suite = importlib.util.module_from_spec(spec); spec.loader.exec_module(suite)
base_identity = suite.identity

def identity(path):
    result = base_identity(path)
    if Path(path).resolve() == Path(__file__).resolve(): result['shared_runner'] = base_identity(RUNNER)
    return result

def cases():
    result = []
    for source in ('float32', 'float64'):
        for target in ('complex64', 'complex128'):
            for rank in range(5):
                for chain in (False, True):
                    name = f"{source}-{target}-singleton-rank{rank}-{'chain' if chain else 'direct'}"
                    result.append({'name': name, 'source': source, 'target': target, 'shape': (1,) * rank, 'chain': chain})
    return result

def exercise(case, module, make_tensor):
    shape, source, target = case['shape'], case['source'], case['target']
    x = make_tensor(suite.nested([1.25], shape), dtype=getattr(module, source), requires_grad=True)
    y = x.to(dtype=getattr(module, target), copy=True); y.retain_grad()
    suite.checkpoint('retained_cast_live')
    endpoint, seed_dtype = y, target
    if case['chain']:
        seed_dtype = 'complex128' if target == 'complex64' else 'complex64'
        endpoint = y.to(dtype=getattr(module, seed_dtype), copy=True)
    seed = make_tensor(suite.nested([1 + 0.5j], shape), dtype=getattr(module, seed_dtype))
    endpoint.backward(seed, retain_graph=True)
    suite.checkpoint('first_backward_live')
    leaf, retained = x.grad, y.grad
    suite.require(leaf is not None and retained is not None, 'gradients materialized')
    result = {'first_leaf': suite.snapshot(leaf, module), 'first_seed': suite.snapshot(seed, module), 'first_retained': suite.snapshot(retained, module)}
    leaf.add_(3)
    suite.checkpoint('leaf_mutation_live')
    result['mutated_leaf'] = suite.snapshot(leaf, module)
    result['seed_after_leaf_mutation'] = suite.snapshot(seed, module)
    endpoint.backward(seed, retain_graph=True)
    suite.checkpoint('second_backward_live')
    result['second_leaf'] = suite.snapshot(x.grad, module)
    result['second_seed'] = suite.snapshot(seed, module)
    result['second_retained'] = suite.snapshot(y.grad, module)
    suite.require(x.grad is leaf, 'accumulation preserves the leaf gradient object')
    del seed
    leaf.add_(2)
    suite.checkpoint('seed_released_live')
    result['after_seed_release'] = suite.snapshot(leaf, module)
    result['held_retained'] = suite.snapshot(retained, module)
    result['source'] = suite.snapshot(x, module)
    result['cast'] = suite.snapshot(y, module)
    suite.require(result['held_retained'] == result['first_retained'], 'retained gradient owns independent storage')
    return result
suite.__file__ = __file__
suite.identity, suite.cases, suite.exercise = identity, cases, exercise
if __name__ == '__main__': raise SystemExit(suite.main())
