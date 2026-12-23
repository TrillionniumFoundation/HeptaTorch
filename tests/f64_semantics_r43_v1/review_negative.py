"""Native no_grad refusals and atomic rollback against a clean control session.

Reconstructed after the prior temporary workspace was lost. Expected refusal
statuses are pinned to the observations recorded for both R42 and R43 before
restart. Every report and raw trace produced here is a fresh native execution.
"""
import argparse
from dataclasses import asdict
import hashlib
import importlib
import json
from pathlib import Path
import struct
import sys


def require(test, message):
    if not test:
        raise AssertionError(message)


def snap(tensor):
    meta = asdict(tensor.metadata())
    meta['dtype'] = str(meta['dtype'])
    return {'metadata': meta, 'bytes': tensor.to_bytes().hex()}


def setup(ht, binary, digest, path):
    session = ht.TensorSession(binary, expected_sha256=digest, trace_directory=path)
    x = session.tensor([1., 2.], dtype=ht.float64, requires_grad=True)
    y = session.tensor([3., 4.], dtype=ht.float64, requires_grad=True)
    z = session.tensor([5., 6., 7.], dtype=ht.float64, requires_grad=True)
    stale = session.tensor([0.], dtype=ht.float64)
    stale_handle = stale._handle
    stale.release()
    return session, (x, y, z), stale_handle


def run(ht, args):
    args.output.mkdir(parents=True, exist_ok=False)
    binary = Path(args.binary)
    digest = hashlib.sha256(binary.read_bytes()).hexdigest()
    require(digest == args.sha256, 'native image identity')
    trial, inputs, stale = setup(ht, args.binary, digest, args.output/'trial')
    control, control_inputs, control_stale = setup(ht, args.binary, digest, args.output/'control')
    require(stale == control_stale, 'identical initial handles')
    x, y, z = (tensor._handle for tensor in inputs)
    before = [snap(tensor) for tensor in inputs]
    require(before == [snap(tensor) for tensor in control_inputs], 'identical input states')
    cases = [
        ('shape_add', [(2, 1, x, z)], 5),
        ('shape_sub', [(2, 2, x, z)], 5),
        ('shape_mul', [(2, 3, x, z)], 5),
        ('shape_div', [(2, 4, x, z)], 5),
        ('stale_add', [(2, 1, x, stale)], 1),
        ('stale_neg', [(3, 6, stale)], 1),
        ('unsupported_binary', [(2, 65535, x, y)], 5),
        ('unsupported_unary', [(3, 65535, x)], 7),
        ('rollback_add_then_shape', [(2, 1, x, y), (2, 1, x, z)], 5),
        ('rollback_neg_then_stale', [(3, 6, x), (3, 6, stale)], 1),
        ('rollback_add_then_unsupported', [(2, 1, x, y), (3, 65535, x)], 7),
    ]
    rows = []
    probes = []
    control_probes = []
    try:
        for name, commands, expected_status in cases:
            with ht.no_grad():
                try:
                    trial.native.request(commands)
                except ht.NativeError as error:
                    status = error.status
                    require(status == expected_status, f'{name}: expected status {expected_status}, got {status}')
                else:
                    raise AssertionError(f'{name}: malformed or unsupported operation accepted')
            require(ht.is_grad_enabled(), name + ': Python mode restored')
            require([snap(tensor) for tensor in inputs] == before, name + ': inputs preserved')
            require(trial.audit() and control.audit(), name + ': native audits')
            probe = trial.tensor([8., 9.], dtype=ht.float64)
            control_probe = control.tensor([8., 9.], dtype=ht.float64)
            probes.append(probe)
            control_probes.append(control_probe)
            require(probe._handle == control_probe._handle and snap(probe) == snap(control_probe),
                    name + ': failed frame rolled back output ownership, storage and version allocation')
            rows.append({'case': name, 'status': 'PASS', 'native_refusal_status': status,
                         'next_allocation': snap(probe)})
        trial.native.command(60130, 0)
        from heptatorch._native import encode_packet
        malformed = bytearray(encode_packet([(2, 1, x, y)]))
        malformed[0] = ord('X')
        try:
            trial.native.exchange(malformed)
        except ht.NativeError as error:
            require(error.status == 100, 'malformed application refusal')
        else:
            raise AssertionError('malformed application accepted')
        finally:
            trial.native.command(60130, 1)
        require([snap(tensor) for tensor in inputs] == before, 'malformed application preserves inputs')
        require(trial.audit(), 'native audit after malformed application')
        rows.append({'case': 'malformed_application_disabled', 'status': 'PASS', 'native_refusal_status': 100})
        output = inputs[0]+inputs[1]
        seed = trial.ones((2,), dtype=ht.float64)
        require(output.requires_grad and not output.is_leaf, 'native mode restored after failures')
        output.backward(seed)
        gradients = [inputs[0].grad, inputs[1].grad]
        require(all(tensor is not None and tensor.to_bytes() == struct.pack('<2d', 1., 1.)
                    for tensor in gradients), 'backward after failed frames')
        for tensor in [*gradients, output, seed, *reversed(probes), *reversed(inputs)]:
            tensor.release()
        for tensor in [*reversed(control_probes), *reversed(control_inputs)]:
            tensor.release()
        require(trial.audit() and control.audit(), 'final native audits')
    finally:
        ht.set_grad_enabled(True)
        trial.close()
        control.close()
    transports = [json.loads((args.output/name/'transport.json').read_text()) for name in ('trial', 'control')]
    require(all(transport['clean_eof'] and transport['exit_code'] == 0 and not transport['cleanup_errors']
                and transport['completed_frames'] == transport['attempted_frames'] for transport in transports),
            'complete clean transport')
    require(hashlib.sha256(binary.read_bytes()).hexdigest() == digest, 'unchanged image')
    report = {'schema': 'heptatorch.r43-gradmode-negative-review.recovered.v1', 'status': 'PASS',
              'native_sha256': digest, 'cases': rows, 'passed': len(rows),
              'frames': sum(transport['completed_frames'] for transport in transports),
              'atomic_rollback_allocation_controls': True, 'restored_mode_backward': True,
              'fresh_execution_after_environment_restart': True}
    (args.output/'report.json').write_text(json.dumps(report, indent=2, sort_keys=True)+'\n')
    print(json.dumps({key: report[key] for key in ('status', 'passed', 'frames', 'native_sha256')}))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--client', type=Path, required=True)
    parser.add_argument('--binary', required=True)
    parser.add_argument('--sha256', required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    sys.path.insert(0, str(args.client))
    run(importlib.import_module('heptatorch'), args)


if __name__ == '__main__':
    main()
