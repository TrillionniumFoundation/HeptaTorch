"""Check retained public gradient leases at a full source-derived boundary.

The original root gradient accumulates in place. The view and copy bindings
replace their gradients, while previously acquired public handles stay alive.
Every address and handle is resolved by the original complete HIA functions.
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

TEMP = Path('/dev/shm/heptatorch-precision-copy112-resume-v1')


def main():
    resource.setrlimit(resource.RLIMIT_CPU, (15, 15))
    resource.setrlimit(resource.RLIMIT_AS, (512 << 20, 512 << 20))
    signal.alarm(20)
    sys.dont_write_bytecode = True
    spec = importlib.util.spec_from_file_location('lease_boundary_candidate', HERE / 'CHECK_CAPTURED_ENTRY_BOUNDARY.v4.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    raw, fs = module.candidate_functions()
    base = TEMP / 'third-backward-v4/COMPLETE'
    state = bytearray(base.with_suffix('.owner.raw').read_bytes())
    meta = json.loads(base.with_suffix('.meta.json').read_bytes())
    assert pin(state) == meta['owner_after'] and meta['response_status'] == 0 and meta['exception'] is None
    before = bytes(state)
    vm = VM(fs)
    cases = [
        ('root_first_lease', HERE / 'public-frame-v2-050-r5-d0/06.meta.json', [6.0, 0.0, 6.0, 0.0], 1),
        ('view_first_lease', TEMP / 'view-get-v3/COMPLETE.meta.json', [2.0, 2.0], 0),
        ('copy_first_lease', TEMP / 'output-get-v4/COMPLETE.meta.json', [2.0, 2.0], 0),
        ('copy_second_lease', TEMP / 'output-get-after-second-v4/COMPLETE.meta.json', [4.0, 4.0], 0),
    ]
    rows = []
    for name, path, expected, binding_count in cases:
        original_raw = path.read_bytes()
        prior = json.loads(original_raw)
        assert prior['response_status'] == 0 and prior['exception'] is None
        handle = prior['parsed'][0]['value']
        node = vm.run('rankn_previous_public_node', [state, handle])
        assert node > 0, name
        pointer = vm.run('dptr', [state, node])
        dtype = vm.run('getw', [state, pointer + 576])
        count = vm.run('getw', [state, pointer + 8])
        assert dtype == 0 and count == len(expected)
        addresses = [vm.run('u1524_rankn_fill_address', [state, node, i]) for i in range(count)]
        values = [vm.run('typed_load', [state, address, 4]) for address in addresses]
        expected_raw = [int.from_bytes(struct.pack('<f', x), 'little') for x in expected]
        actual_binding_count = vm.run('getw', [state, pointer + 400])
        public_count = vm.run('getw', [state, pointer + 200])
        row = {'name': name, 'original_acquisition': pin(original_raw), 'handle': handle,
               'node': node, 'addresses': addresses, 'values': values,
               'expected_values': expected, 'expected_raw': expected_raw,
               'binding_count': actual_binding_count, 'expected_binding_count': binding_count,
               'public_count': public_count,
               'requires_grad': vm.run('getw', [state, pointer + 32]),
               'uid': vm.run('getw', [state, pointer + 320])}
        rows.append(row)
    checks = [r['values'] == r['expected_raw'] and r['binding_count'] == r['expected_binding_count']
              and r['public_count'] == 1 and r['requires_grad'] == 0 for r in rows]
    unchanged = bytes(state) == before
    result = {'schema': 'r54.copy112.original-public-gradient-lease-check.v1',
              'status': 'PASS' if all(checks) and unchanged else 'FAIL',
              'boundary': pin(before), 'predecessor_metadata': pin(base.with_suffix('.meta.json').read_bytes()),
              'runtime': pin(raw), 'overrides': meta['overrides'], 'leases': rows,
              'whole_owner_unchanged': unchanged, 'steps': vm.steps, 'calls': dict(vm.calls),
              'returns': vm.returns, 'stores': vm.stores,
              'external_cuts': [], 'native_executed': False}
    path = TEMP / 'OLD_PUBLIC_GRADIENT_LEASES.json'
    with path.open('xb') as f:
        f.write(enc(result))
    print(json.dumps({'status': result['status'], 'leases': len(rows), 'steps': vm.steps, 'output': str(path)}), flush=True)
    assert all(checks) and unchanged, 'old public gradient leases and immutable original bytes'


if __name__ == '__main__':
    main()
