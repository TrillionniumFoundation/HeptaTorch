"""Read whole-source gradient addresses and compare an independent scatter sum.

The original captured root has four elements and the original request selects
indices 0 and 2. Each supplied seed is [2, 2]. This arithmetic expectation is
independent of the production scatter and accumulation implementations.
"""
import importlib.util
import json
import resource
import signal
import struct
import sys
from pathlib import Path
from CHECK_LOW_F32_PATH import HERE, pin, enc
from SOURCE_VM import VM


def main(base_name, repetitions, label):
    resource.setrlimit(resource.RLIMIT_CPU, (15, 15))
    resource.setrlimit(resource.RLIMIT_AS, (512 << 20, 512 << 20))
    signal.alarm(20)
    spec = importlib.util.spec_from_file_location('copy112_boundary_candidate', HERE / 'CHECK_CAPTURED_ENTRY_BOUNDARY.v2.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    raw, fs = module.candidate_functions()
    base = Path(base_name)
    state = bytearray(base.with_suffix('.owner.raw').read_bytes())
    metadata = json.loads(base.with_suffix('.meta.json').read_bytes())
    assert pin(state) == metadata['owner_after']
    assert metadata['exception'] is None and metadata['response_status'] == 0
    before = bytes(state)
    vm = VM(fs)
    expected_root = [0.0] * 4
    for _ in range(repetitions):
        for index, value in zip((0, 2), (2.0, 2.0)):
            expected_root[index] += value
    expected = {'root': expected_root, 'view': [2.0 * repetitions] * 2,
                'output': [2.0 * repetitions] * 2}
    values = {}
    for name in ('root', 'view', 'output'):
        node = vm.run('rankn_previous_public_node', [state, metadata['bindings'][name]])
        assert node > 0
        pointer = vm.run('dptr', [state, node])
        gradient = vm.run('getw', [state, pointer + 384])
        assert gradient > 0
        gp = vm.run('dptr', [state, gradient])
        dtype = vm.run('getw', [state, gp + 576])
        count = vm.run('getw', [state, gp + 8])
        assert dtype in (0, 4) and count == len(expected[name])
        width = 4 if dtype == 0 else 8
        raw_values = []
        addresses = []
        for index in range(count):
            address = vm.run('u1524_rankn_fill_address', [state, gradient, index])
            value = vm.run('typed_load', [state, address, width])
            addresses.append(address)
            raw_values.append(value)
        expected_raw = [int.from_bytes(struct.pack('<f' if width == 4 else '<d', value), 'little')
                        for value in expected[name]]
        assert raw_values == expected_raw, (name, raw_values, expected_raw)
        values[name] = {'owner_node': node, 'gradient_node': gradient, 'dtype': dtype,
                        'addresses': addresses, 'raw_values': raw_values,
                        'expected_values': expected[name], 'expected_raw': expected_raw,
                        'rank': vm.run('getw', [state, gp]),
                        'binding_uid': vm.run('getw', [state, pointer + 392]),
                        'gradient_uid': vm.run('getw', [state, gp + 320]),
                        'binding_count': vm.run('getw', [state, gp + 400]),
                        'total_references': vm.run('getw', [state, gp + 208])}
    assert state == before
    row = {'status': 'PASS_COMPLETE_SOURCE_READS_AND_INDEPENDENT_SCATTER_VALUES',
           'boundary': pin(before), 'predecessor_metadata': pin(base.with_suffix('.meta.json').read_bytes()),
           'runtime': pin(raw), 'repetitions': repetitions,
           'shape': [1, 1, 1, 1, 2], 'root_shape': [4], 'root_indices': [0, 2],
           'seed_values': [2.0, 2.0], 'gradients': values,
           'whole_owner_unchanged': True, 'external_cuts': [], 'native_executed': False,
           'steps': vm.steps, 'calls': dict(vm.calls),
           'blocks': [[f, b, count] for (f, b), count in vm.blocks.items()],
           'returns': vm.returns, 'stores': vm.stores}
    out = Path('/dev/shm/heptatorch-precision-copy112-resume-v1') / (label + '.json')
    with out.open('xb') as f:
        f.write(enc(row))
    print(json.dumps({'status': row['status'], 'repetitions': repetitions,
                      'actual': {name: value['expected_values'] for name, value in values.items()},
                      'steps': vm.steps, 'output': str(out)}))


if __name__ == '__main__':
    main(sys.argv[1], int(sys.argv[2]), sys.argv[3])
