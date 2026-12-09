#!/usr/bin/env python3
"""Run791 initial native threshold witnesses against the completed Torch probe.

This is a native smoke matrix with immutable recorded Torch references. It does
not re-execute Torch and does not replace the later complete fresh-oracle gate.
"""
import argparse
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import struct
import sys
import traceback

REFERENCE_SHA = '47f4854441d0a45efafd925ebb286a6e1627426679ebb2e310eab2b350b70af8'
SOURCE = '57d17f8fdd266ebb7aaf3800a04b1387a9a6433b5d73b9d21dd9f8ff33a6a409'
NATIVE = 'bc97f4451b33b138d61349d9f5b28556e066ed19ef07d9941f0063ab3cf673e6'
HERE = Path(__file__).resolve().parent


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    exec(compile(path.read_bytes(), str(path), 'exec'), value.__dict__)
    return value


def save(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + '\n')


def run(args):
    args.output.mkdir(parents=True, exist_ok=False)
    project = load(HERE / 'project.py', 'threshold_initial_source')
    watched = project.verify_inputs(args.repository)
    for path in (HERE / 'smoke.py', HERE / 'source-contract.json', args.parent_source, args.reference):
        watched[path] = path.read_bytes()
    reference_raw = args.reference.read_bytes()
    assert sha(reference_raw) == REFERENCE_SHA
    reference = json.loads(reference_raw)
    assert reference['cases'] == 7776 and len(reference['oracle_checks']) == 11
    assert all(value is True for value in reference['oracle_checks'].values())
    assert reference['source_sha256'] == sha((HERE / 'probe_parameters.py').read_bytes())
    assert reference['torch'] == '2.15.0+cpu' and reference['torch_git'] == 'd0f2af8b66b20da4baa50644c0cd3f887a2eae2e'
    assert reference['torch_cpu'] == 'AVX2' and reference['torch_threads'] == 1
    runtime = args.repository / 'tools/current_runtime'
    layout = load(runtime / 'opt_in_round_strided/qualify.py', 'threshold_initial_layout')
    deps = layout.dependencies(args.repository)
    common, prod, count, life, old = (deps[k] for k in ('common', 'prod', 'count', 'life', 'round'))
    built, _ = common.admit_build(args.repository, args.build)
    assert built['source_sha256'] == SOURCE and built['native_sha256'] == NATIVE
    admission = project.verify(args.parent_source.read_bytes(), (args.build / 'runtime.hepta').read_bytes())
    wire = prod.load(args.repository / 'tests/integer_tensor_review/wire/protocol.py', 'threshold_initial_wire', prod.WIRE)
    prod.bind(args.repository / 'tests/half_logical/native.py', prod.OWNER)
    sys.path.insert(0, str(args.repository / 'tests'))
    from half_logical.native import Memory
    selected = [row for row in reference['rows'] if
                (row['family'] == 'parameter-grid' and
                 (row['threshold_name'] in ('positive-inf', 'positive-zero', 'positive-qnan-payload')
                  or row['value_name'] == 'positive-zero')) or
                (row['family'] == 'layout-and-special-values' and row['pattern'] == 'mixed') or
                row['family'] in ('empty-huge-value', 'empty-huge-threshold')]
    assert len(selected) == 791
    session = wire.Session(args.build / 'heptatorch', directory=args.output / 'native')
    count.initialize(prod, wire, session, Memory, life)
    completed = []
    try:
        for row in selected:
            save(args.output / 'current-case.json', dict(index=row['index'], family=row['family'],
                 layout=row['layout'], threshold=row['threshold_binary64'], value=row['value_binary64']))
            direct = row['family'] == 'parameter-grid'
            shape = tuple(row['layout']['shape'])
            raw = bytes.fromhex(row['input']['logical_hex'] if direct else row['input']['storage_hex'])
            root_shape = shape if direct else (len(raw) // 4,)
            x = prod.create(wire, session, 0, root_shape, raw, int(direct))
            v = x if direct else session.run([old.view_packet(wire, x, shape,
                tuple(row['layout']['strides']), row['layout']['offset'])])[0]['value']
            before = prod.meta(wire, session, x)
            owner_before = session.owner()
            command = (3, 65542, v, int(row['threshold_binary64'], 16), int(row['value_binary64'], 16))
            if row['forward']['status'] == 'ERROR':
                assert row['forward']['error_type'] == 'RuntimeError'
                assert row['forward']['message'] == 'value cannot be converted to type float without overflow'
                session.error([command], 1)
                assert session.owner() == owner_before
                backward = False
            else:
                y = session.run([command])[0]['value']
                meta = prod.meta(wire, session, y)
                physical, node = prod.physical(session, Memory, y, meta)
                expected = row['forward']['tensor']
                n = math.prod(shape)
                logical = session.run([(39, y, 0, n)])[0]
                assert meta['rank'] == len(shape) and tuple(meta['shape'][:len(shape)]) == shape
                assert meta['strides'][:len(shape)] == expected['strides']
                assert meta['version'] == expected['version'] == 0 and meta['storage_offset'] == 0
                assert meta['requires_grad'] == int(direct) and node[5] == (63 if direct else 0)
                assert meta['storage_id'] != before['storage_id'] and meta['version_id'] != before['version_id']
                assert physical == bytes.fromhex(expected['storage_hex'])
                assert logical['value'] == n and logical['payload'] == bytes.fromhex(expected['logical_hex'])
                if direct:
                    assert node[22:24] == (int(row['threshold_binary64'], 16), int(row['value_binary64'], 16))
                    seed = bytes.fromhex(row['seed']['logical_hex'])
                    g = prod.create(wire, session, 0, shape, seed)
                    assert session.run([(29, y, g)])[0]['value'] == 1
                    gradient = session.run([(11, x)])[0]
                    assert gradient['value'] == n and gradient['payload'] == bytes.fromhex(row['autograd']['gradient']['logical_hex'])
                    session.run([(41, g)])
                backward = direct
                session.run([(41, y)])
            assert prod.meta(wire, session, x) == before
            assert prod.physical(session, Memory, x, before)[0] == raw
            session.run([(41, h) for h in ((x,) if direct else (v, x))])
            terminal = life.counts(session.owner(), Memory)
            assert terminal['valid_descriptors'] == 0 and all(terminal['live_objects'][i] == 0 for i in (0, 2, 3, 6))
            completed.append(dict(reference_index=row['index'], forward=row['forward']['status'],
                                  backward=backward, terminal_counts=terminal))
        terminal = old.finish(session, life, Memory)
        assert all(path.read_bytes() == raw for path, raw in watched.items())
        assert common.admit_build(args.repository, args.build)[0] == built
    except BaseException:
        save(args.output / 'partial-cases.json', completed)
        save(args.output / 'failure.json', dict(status='FAIL', traceback=traceback.format_exc(),
                                              completed=len(completed), native_executed=True, Torch_executed=False))
        if session.poll() is None:
            session.finish()
        raise
    report = dict(schema='heptatorch.threshold-initial-native-witness.v1', status='PASS_INITIAL_NATIVE_WITNESS',
        cases=len(completed), backward_cases=sum(c['backward'] for c in completed),
        forward_refusals=sum(c['forward'] == 'ERROR' for c in completed), source=admission,
        source_sha256=SOURCE, native_sha256=NATIVE, reference_sha256=REFERENCE_SHA,
        reference_oracle_checks=reference['oracle_checks'], input_pins={str(p): sha(v) for p, v in watched.items()},
        terminal_counts=terminal, native_executed=True, Torch_executed=False,
        immutable_recorded_Torch_references_reused=True,
        complete_fresh_oracle_qualification_replaced=False, canonical_credit=False, full_pytorch_rewrite_complete=False)
    save(args.output / 'cases.json', completed)
    save(args.output / 'report.json', report)
    print(json.dumps({k: report[k] for k in ('status', 'cases', 'backward_cases', 'forward_refusals', 'source_sha256', 'native_sha256')}, sort_keys=True))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('repository', 'build', 'parent-source', 'reference', 'output'):
        parser.add_argument('--' + name, type=lambda s: Path(s).absolute(), required=True)
    args = parser.parse_args()
    assert not sys.flags.optimize
    run(args)
