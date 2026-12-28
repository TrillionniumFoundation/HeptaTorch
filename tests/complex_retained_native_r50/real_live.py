#!/usr/bin/env python3
"""Twenty-four real cross-dtype regressions preserve public temporary retirement."""
import importlib.util
from pathlib import Path
RUNNER = Path(__file__).with_name('run_live.py')
spec = importlib.util.spec_from_file_location('_retained_real_runner', RUNNER)
suite = importlib.util.module_from_spec(spec); spec.loader.exec_module(suite)
base_identity = suite.identity

def identity(path):
    result = base_identity(path)
    if Path(path).resolve() == Path(__file__).resolve(): result['shared_runner'] = base_identity(RUNNER)
    return result

def cases():
    rows = []
    for source in ('float32', 'float64'):
        target = 'float64' if source == 'float32' else 'float32'
        for shape in suite.SHAPES:
            for clear in (False, True):
                for implicit in ((False, True) if not shape else (False,)):
                    name = f"{source}-{target}-rank{len(shape)}-{'clear' if clear else 'add'}-{'implicit' if implicit else 'explicit'}"
                    rows.append({'name': name, 'source': source, 'target': target, 'shape': shape, 'clear': clear, 'implicit': implicit})
    return rows

def exercise(case, module, make_tensor):
    shape, source, target = case['shape'], case['source'], case['target']
    count = suite.math.prod(shape); values = [i + 1.25 for i in range(count)]
    x = make_tensor(suite.nested(values, shape), dtype=getattr(module, source), requires_grad=True)
    y = x.to(dtype=getattr(module, target), copy=True); y.retain_grad()
    suite.checkpoint('real_cast_live')
    gradients = [1.] if case['implicit'] else [(-1.) ** i * (i + 1) for i in range(count)]
    seed = None if case['implicit'] else make_tensor(suite.nested(gradients, shape), dtype=getattr(module, target))
    y.backward(seed, retain_graph=True); suite.checkpoint('real_first_backward_live')
    leaf, retained = x.grad, y.grad
    first_leaf, first_retained = suite.snapshot(leaf, module), suite.snapshot(retained, module)
    suite.require(first_leaf['values'] == first_retained['values'] == suite.pairs(gradients), 'first cross-dtype real adjoints')
    if case['clear']:
        y.grad = None; suite.require(y.grad is None, 'clear real retained gradient')
        suite.checkpoint('real_cleared_live')
    y.backward(seed); suite.checkpoint('real_second_backward_live')
    second_leaf, second_retained = suite.snapshot(x.grad, module), suite.snapshot(y.grad, module)
    suite.require(x.grad is leaf, 'real leaf identity survives accumulation')
    suite.require(y.grad is not retained, 'real retained accumulation replaces binding')
    suite.require(second_leaf['values'] == suite.pairs([2 * v for v in gradients]), 'second real leaf adjoints')
    factor = 1 if case['clear'] else 2
    suite.require(second_retained['values'] == suite.pairs([factor * v for v in gradients]), 'second real retained adjoints')
    suite.require(suite.snapshot(retained, module) == first_retained, 'held real retained gradient remains unchanged')
    suite.checkpoint('real_all_objects_live')
    return {'first_leaf': first_leaf, 'first_retained': first_retained, 'second_leaf': second_leaf,
            'second_retained': second_retained, 'held_retained': suite.snapshot(retained, module),
            'seed': None if seed is None else suite.snapshot(seed, module),
            'source': suite.snapshot(x, module), 'cast': suite.snapshot(y, module)}

suite.__file__ = __file__
suite.identity, suite.cases, suite.exercise = identity, cases, exercise
if __name__ == '__main__': raise SystemExit(suite.main())
