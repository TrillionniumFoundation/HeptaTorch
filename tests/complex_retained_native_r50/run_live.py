#!/usr/bin/env python3
"""Compare 160 retained-cast cases through HIA and an installed real PyTorch."""
import argparse, hashlib, json, math, sys, traceback, warnings
from pathlib import Path
DTYPES = ('float32', 'float64', 'complex64', 'complex128')
SHAPES = ((), (2,), (2, 2), (1, 2, 2), (1, 2, 1, 2))
def checkpoint(phase):
    """The native driver installs a live owner audit for each case."""
    return None
NO_CHECKPOINT = checkpoint
def require(condition, message):
    if not condition: raise AssertionError(message)
def identity(path):
    raw = Path(path).read_bytes()
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}
def nested(values, shape):
    values = iter(values)
    def build(dimensions):
        return [build(dimensions[1:]) for _ in range(dimensions[0])] if dimensions else next(values)
    return build(shape)
def flat(values):
    return [item for group in values for item in flat(group)] if isinstance(values, list) else [values]
def pairs(values):
    return [[complex(value).real, complex(value).imag] for value in values]
def differences(actual, expected, path='observed'):
    if isinstance(actual, dict) and isinstance(expected, dict) and actual.keys() == expected.keys():
        return [row for key in actual for row in differences(actual[key], expected[key], path + '.' + key)]
    if isinstance(actual, list) and isinstance(expected, list) and len(actual) == len(expected):
        return [row for i, (left, right) in enumerate(zip(actual, expected)) for row in differences(left, right, f'{path}[{i}]')]
    return [] if actual == expected else [{'field': path, 'actual': actual, 'expected': expected}]
def snapshot(tensor, module):
    dtype = next(name for name in DTYPES if tensor.dtype == getattr(module, name))
    return {'values': pairs(flat(tensor.tolist())), 'shape': list(tensor.shape), 'dtype': dtype,
            'version': tensor._version, 'requires_grad': tensor.requires_grad, 'is_leaf': tensor.is_leaf}
def cases():
    result = []
    for source in DTYPES:
        for target in ('complex64', 'complex128'):
            for shape in SHAPES:
                for clear in (False, True):
                    for chain in (False, True):
                        name = f"{source}-{target}-rank{len(shape)}-{'clear' if clear else 'add'}-{'chain' if chain else 'direct'}"
                        result.append({'name': name, 'source': source, 'target': target, 'shape': shape, 'clear': clear, 'chain': chain})
    return result

def exercise(case, module, make_tensor):
    shape = case['shape']; count = math.prod(shape); source, target = case['source'], case['target']
    values = [complex(i + 1, (-1) ** i * (i + 0.5)) for i in range(count)]
    if not source.startswith('complex'): values = [value.real for value in values]
    seed_values = [complex((-1) ** i * (i + 1), 0.5 * (i + 1)) for i in range(count)]
    x = make_tensor(nested(values, shape), dtype=getattr(module, source), requires_grad=True)
    y = x.to(dtype=getattr(module, target), copy=True)
    checkpoint('cast_live')
    require(y is not x, 'copy=True must create a nonleaf')
    require(x.is_leaf and not y.is_leaf, 'leaf and ToCopy graph identity')
    require(x._version == y._version == 0, 'initial data versions')
    y.retain_grad(); y.retain_grad()
    require(y.retains_grad, 'retain_grad flag')
    require(y.grad is None and x.grad is None, 'retention does not allocate a gradient')
    require(y._version == 0, 'retention does not mutate tensor data')
    checkpoint('retained_live')
    endpoint, seed_dtype = y, target
    if case['chain']:
        seed_dtype = 'complex128' if target == 'complex64' else 'complex64'
        endpoint = y.to(dtype=getattr(module, seed_dtype), copy=True)
        checkpoint('cast_chain_live')
    seed = make_tensor(nested(seed_values, shape), dtype=getattr(module, seed_dtype))
    endpoint.backward(seed, retain_graph=True)
    checkpoint('first_backward_live')
    leaf_first, retained_first = x.grad, y.grad
    require(leaf_first is not None and retained_first is not None, 'both gradients materialized')
    first_leaf, first_retained = snapshot(leaf_first, module), snapshot(retained_first, module)
    expected_leaf = [value if source.startswith('complex') else value.real for value in seed_values]
    require(first_leaf['values'] == pairs(expected_leaf), 'first leaf adjoint values')
    require(first_retained['values'] == pairs(seed_values), 'first retained adjoint values')
    require(first_leaf['dtype'] == source and first_retained['dtype'] == target, 'gradient dtypes follow tensors')
    require(first_leaf['shape'] == first_retained['shape'] == list(shape), 'gradient shapes')
    require(not first_leaf['requires_grad'] and not first_retained['requires_grad'], 'first-order gradients do not require grad')
    checkpoint('first_gradients_live')
    if case['clear']:
        y.grad = None
        require(y.grad is None, 'clear retained gradient')
        require(snapshot(retained_first, module) == first_retained, 'held gradient survives unbinding')
        checkpoint('cleared_retained_live')
    endpoint.backward(seed)
    checkpoint('second_backward_live')
    leaf_second, retained_second = x.grad, y.grad
    require(leaf_second is leaf_first, 'leaf accumulation preserves the held gradient object')
    require(retained_second is not retained_first, 'retained accumulation publishes a fresh gradient')
    second_leaf, second_retained = snapshot(leaf_second, module), snapshot(retained_second, module)
    require(second_leaf['values'] == pairs([2 * value for value in expected_leaf]), 'second leaf adjoint accumulates')
    factor = 1 if case['clear'] else 2
    require(second_retained['values'] == pairs([factor * value for value in seed_values]), 'second retained adjoint uses the current binding')
    require(snapshot(retained_first, module) == first_retained, 'previously held nonleaf gradient remains unchanged')
    require(x._version == y._version == 0, 'backward preserves source data versions')
    require(snapshot(x, module)['values'] == pairs(values), 'source data unchanged')
    checkpoint('all_objects_live')
    return {'first_leaf': first_leaf, 'first_retained': first_retained, 'second_leaf': second_leaf,
            'second_retained': second_retained, 'held_retained': snapshot(retained_first, module),
            'leaf_identity_preserved': leaf_second is leaf_first, 'retained_identity_replaced': retained_second is not retained_first,
            'source_version': x._version, 'cast_version': y._version, 'retains_grad': y.retains_grad,
            'seed_after_backward': snapshot(seed, module)}

def main():
    global checkpoint
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--engine', choices=('native', 'torch'), required=True)
    parser.add_argument('--client', type=Path); parser.add_argument('--binary', type=Path)
    parser.add_argument('--output', type=Path, required=True); parser.add_argument('--case')
    parser.add_argument('--compare', type=Path)
    args = parser.parse_args(); require(not args.output.exists(), 'fresh output required'); args.output.mkdir(parents=True)
    selected = [case for case in cases() if args.case is None or case['name'] == args.case]
    require(selected, 'unknown case selector')
    report = {'schema': 'heptatorch.complex-retained-native-r50.tests.v1', 'engine': args.engine, 'cases': [],
              'passed': 0, 'failed': 0, 'population': [case['name'] for case in selected], 'controller': identity(__file__)}
    if args.engine == 'native':
        require(args.client is not None and args.binary is not None, 'native client and binary required')
        client, binary = args.client.resolve(strict=True), args.binary.resolve(strict=True)
        report['binary'] = identity(binary)
        report['client'] = {path.relative_to(client).as_posix(): identity(path) for path in sorted(client.rglob('*.py'))}
        sys.path.insert(0, str(client)); import heptatorch as module
        require(Path(module.__file__).resolve().is_relative_to(client), 'selected client import')
    else:
        import torch as module
        report['torch_version'] = module.__version__; report['torch_git_version'] = getattr(module.version, 'git_version', None)
    references = None
    if args.compare:
        reference = json.loads(args.compare.read_text())
        require(reference['failed'] == 0 and reference['population'] == report['population'], 'complete passing reference for same population')
        require(reference['controller'] == report['controller'], 'same reference controller required')
        report['reference'] = identity(args.compare)
        references = {row['name']: row['observed'] for row in reference['cases']}
    for ordinal, case in enumerate(selected):
        row = {'name': case['name'], 'status': 'FAIL'}
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter('always')
            try:
                if args.engine == 'native':
                    with module.TensorSession(binary, expected_sha256=report['binary']['sha256'], trace_directory=args.output / f'trace-{ordinal:03}') as session:
                        def audit_live(phase):
                            audit = {'phase': phase, 'passed': False}
                            row.setdefault('native_live_audits', []).append(audit)
                            audit['passed'] = session.audit()
                            require(audit['passed'], 'live native owner audit: ' + phase)
                        checkpoint = audit_live
                        try: row['observed'] = exercise(case, module, session.tensor)
                        finally:
                            checkpoint = NO_CHECKPOINT
                            row['native_owner_audit'] = session.audit()
                            require(row['native_owner_audit'], 'native owner audit')
                    require(not session.native.cleanup_errors, 'native process close')
                else: row['observed'] = exercise(case, module, module.tensor)
                if references is not None:
                    row['differences'] = differences(row['observed'], references[case['name']])
                    require(not row['differences'], 'exact reference observation')
                row['status'] = 'PASS'; report['passed'] += 1
            except Exception as error:
                row['error'] = {'type': type(error).__name__, 'message': str(error), 'traceback': traceback.format_exc()}
                report['failed'] += 1
            row['warnings'] = [{'type': type(item.message).__name__, 'message': str(item.message)} for item in caught]
        report['cases'].append(row)
        print(f"{ordinal + 1}/{len(selected)} {row['status']} {case['name']}", flush=True)
    report['status'] = 'PASS' if report['failed'] == 0 else 'FAIL'
    (args.output / 'RESULT.json').write_text(json.dumps(report, indent=2, sort_keys=True, allow_nan=False) + '\n')
    print(json.dumps({key: report[key] for key in ('status', 'engine', 'passed', 'failed')}, sort_keys=True))
    return int(report['failed'] != 0)
if __name__ == '__main__': raise SystemExit(main())
