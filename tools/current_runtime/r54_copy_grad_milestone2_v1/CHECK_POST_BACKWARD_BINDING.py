"""Whole-source validation on an unchanged source-derived command boundary."""
import json
import resource
import signal
import struct
import sys
from pathlib import Path
from CHECK_LOW_F32_PATH import HERE, functions, pin, enc, run
from SOURCE_VM import VM


def main(mode, name, node):
    resource.setrlimit(resource.RLIMIT_CPU, (55, 55))
    resource.setrlimit(resource.RLIMIT_AS, (1536 << 20, 1536 << 20))
    signal.alarm(60)
    raw, fs = functions()
    for n in ('rankn_cast_ad_view_backward_r46_v1', 'normalization_cast_capture_r46_v1'):
        fs[n] = (HERE / 'high-view-capture-candidate-v1' / (n + '.hepta')).read_text()
    if mode == 'new':
        fs['retainedlayout_leaf_valid'] = (HERE / 'low-bound-leaf-candidate-v1/retainedlayout_leaf_valid.hepta').read_text()
    else:
        assert mode == 'old'
    p = HERE / 'public-frame-v2-050-r5-d0/06.owner.raw'
    meta = json.loads((p.with_suffix('').with_suffix('.meta.json')).read_bytes())
    state = bytearray(p.read_bytes())
    assert pin(state) == meta['owner_after'] and meta['response_status'] == 0
    out = Path('/dev/shm/heptatorch-precision-copy112-resume-v1') / ('binding-' + mode + '-' + name + '-' + str(node))
    out.mkdir(exist_ok=False)
    descriptor_vm = VM(fs)
    descriptors = {}
    for index in range(1, struct.unpack_from('<Q', state, 8)[0]):
        ptr = descriptor_vm.run('dptr', [state, index])
        descriptors[str(index)] = {str(off): descriptor_vm.run('getw', [state, ptr + off])
                                  for off in (0, 8, 32, 40, 64, 160, 168, 176, 200, 208, 256, 304, 320, 360, 384, 392, 400, 600)}
    (out / 'INPUT.json').write_bytes(enc({'runtime': pin(raw), 'boundary': pin(state),
        'boundary_metadata': pin((HERE / 'public-frame-v2-050-r5-d0/06.meta.json').read_bytes()),
        'mode': mode, 'function': name, 'node': node,
        'leaf_candidate': pin(fs['retainedlayout_leaf_valid'].encode()), 'descriptors': descriptors,
        'external_cuts': [], 'native_executed': False}))
    before = bytes(state)
    result = run(out, fs, state, 'COMPLETE', name, [state, node])
    assert state == before
    print(json.dumps({'result': result, 'unchanged_owner': True, 'directory': str(out)}))


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], int(sys.argv[3]))
