#!/usr/bin/env python3
"""Development-only native view lifetime checks with explicit literal recipes.

This gate does not execute Torch and does not qualify the frozen Torch matrix.
"""
import argparse
import importlib.util
import itertools
import json
import math
from pathlib import Path
import traceback

HERE = Path(__file__).resolve().parent
def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result
s = load(HERE.parent / 'rankn_views/support.py', 'index_smoke_support')

def expected(row, shape=None, strides=None, offset=None):
    shape = row['shape'][:] if shape is None else shape
    strides = row['strides'][:] if strides is None else strides
    offset = row['offset'] if offset is None else offset
    physical = bytes.fromhex(row['physical_hex'])
    width = row['width']
    raw = bytearray()
    for coordinates in itertools.product(*(range(n) for n in shape)):
        address = width * (offset + sum(i * stride for i, stride in zip(coordinates, strides)))
        raw.extend(physical[address:address + width])
    return dict(shape=shape, strides=strides, offset=offset, numel=math.prod(shape),
                width=width, dtype='torch.' + row['dtype_name'], storage_bytes=len(physical),
                physical_hex=physical.hex(), logical_hex=raw.hex())

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('binary', 'build-report', 'output'):
        parser.add_argument('--' + name, required=True, type=Path)
    args = parser.parse_args()
    binding = load(HERE / 'build_binding.py', 'index_smoke_binding')
    bound = binding.bind_build(args.build_report, args.binary)
    inputs = s.load('tests/rankn_tensor/cases.py', 'index_smoke_inputs')
    wire = s.load('tests/differentiable_view_native_review/protocol.py', 'index_smoke_wire')
    observer = s.load('tests/rankn_views/observer.py', 'index_smoke_physical')
    cas_module = s.load('tests/rankn_views/owner_cas.py', 'index_smoke_cas')
    args.output.mkdir(parents=True, exist_ok=False)
    cas = cas_module.Writer(args.output / 'owner-cas')
    run = s.Run(args.binary, args.output / 'native', cas, wire, observer)
    results = []
    try:
        run.call([], label='initialize')
        for rank in (1, 2, 4, 5, 63, 64):
            for dtype in inputs.DTYPES:
                row = inputs.recipe(dtype, rank, 'gapped_offset')
                label = row['id']
                out = run.call([s.create(wire, row), (147, 1, 2, wire.reference(1)),
                                (147, 1, 3, wire.reference(1))], label=label + '-create')
                source = out[0]['value']
                created = observer.Memory(run.owner(label + '-created')['bytes'])
                s.observed_tensor(created, source, expected(row), out[1], out[2], is_view=False, base_handle=0)
                created.population([source], [source])
                run.call([(160, 1, 1, source, -1, 3, 0, 0)], label=label + '-index-error', error=2)
                shape, strides, offset = row['shape'], row['strides'], row['offset']
                shapes = [shape[:-1], shape[:-1] + [2], shape[:-1] + [2]]
                steps = [strides[:-1], strides[:], strides[:-1] + [strides[-1] * 2]]
                offsets = [offset + 2 * strides[-1], offset + strides[-1], offset]
                expectations = [expected(row, a, b, c) for a, b, c in zip(shapes, steps, offsets)]
                commands = []
                operations = [(160, 1, 1, source, -1, -1, 0, 0),
                              (160, 1, 2, source, -1, 1, 2, 0),
                              (160, 1, 3, source, -1, 0, (1 << 63) - 1, 2)]
                for operation in operations:
                    index = len(commands) + 1
                    commands += [operation, (147, 1, 2, wire.reference(index)), (147, 1, 3, wire.reference(index))]
                commands += [(159, 1, 1, wire.reference(1), 0, 0, 0, 0),
                             (147, 1, 2, wire.reference(10)), (147, 1, 3, wire.reference(10))]
                expectations.append(expectations[0])
                replies = run.call(commands, label=label + '-four-views')
                memory = observer.Memory(run.owner(label + '-all-live')['bytes'])
                handles = []
                for i, wanted in enumerate(expectations):
                    handle = replies[3 * i]['value']; handles.append(handle)
                    s.observed_tensor(memory, handle, wanted, replies[3 * i + 1], replies[3 * i + 2],
                                      is_view=True, base_handle=source)
                memory.population([source] + handles, [source] + handles)
                release = [(147, 1, 5, source)]
                for handle in handles:
                    release += [(147, 1, 2, handle), (147, 1, 3, handle)]
                replies = run.call(release, label=label + '-released-source')
                retained = observer.Memory(run.owner(label + '-root-retained')['bytes'])
                retained.population([source] + handles, handles)
                for i, (handle, wanted) in enumerate(zip(handles, expectations)):
                    s.observed_tensor(retained, handle, wanted, replies[2 * i + 1], replies[2 * i + 2],
                                      is_view=True, base_handle=source)
                run.call([(160, 1, 1, source, 0, 0, 0, 0)], label=label + '-stale-source', error=1)
                run.call([(147, 1, 5, handle) for handle in handles], label=label + '-release-views')
                observer.Memory(run.owner(label + '-reclaimed')['bytes']).population([], [])
                results.append(dict(id=label, handles=handles, source=source, status='PASS'))
        terminal = run.finish()
        s.need(binding.bind_build(args.build_report, args.binary) == bound, 'unchanged exact cold build')
        report = dict(status='PASS_NATIVE_LITERAL_DEVELOPMENT_SMOKE', cases=len(results),
                      operations=3 * len(results), chained_159_views=len(results),
                      literal_expectations=True, actual_torch_reference_used=False,
                      complete_torch_matrix_qualified=False, build=bound, session=terminal,
                      results=results, owner_cas=cas.report(), full_pytorch_rewrite_complete=False)
        s.save(args.output / 'report.json', report)
        print(json.dumps(report, sort_keys=True))
    except BaseException:
        run.failure()
        s.save(args.output / 'failure.json', dict(completed=len(results), traceback=traceback.format_exc()))
        raise

if __name__ == '__main__':
    main()
