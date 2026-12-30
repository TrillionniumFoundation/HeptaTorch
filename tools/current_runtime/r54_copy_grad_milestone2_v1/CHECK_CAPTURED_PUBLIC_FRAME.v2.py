"""One full production entry call per bounded local process.

Begins at a genuine recorded root; later Owners are explicitly source-derived.
Uses the unchanged client packet codec and all production HIA callees.
"""
import importlib.util
import json
import resource
import signal
import struct
import sys
import time
import zlib
from pathlib import Path
from CHECK_LOW_F32_PATH import HERE, functions, pin, enc
from SOURCE_VM import VM


def main(case, rank, target_dtype, step):
    resource.setrlimit(resource.RLIMIT_CPU, (55, 55))
    resource.setrlimit(resource.RLIMIT_AS, (1536 << 20, 1536 << 20))
    signal.alarm(60)
    raw, fs = functions()
    extra_names = ('rankn_cast_ad_view_backward_r46_v1', 'normalization_cast_capture_r46_v1')
    for n in extra_names:
        fs[n] = (HERE / 'high-view-capture-candidate-v1' / (n + '.hepta')).read_text()
    sys.dont_write_bytecode = True
    codec_path = HERE.parent / 'precision-logical-not-v1/inputs/current110/client14/heptatorch/_native.py'
    spec = importlib.util.spec_from_file_location('copy112_original_native_codec', codec_path)
    codec = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = codec
    spec.loader.exec_module(codec)
    directory = HERE / ('public-frame-v2-' + case + '-r' + str(rank) + '-d' + str(target_dtype))
    predecessor_directory = directory
    if step == 5:
        directory.mkdir(exist_ok=False)
        predecessor_directory = HERE / ('public-frame-v1-' + case + '-r' + str(rank) + '-d' + str(target_dtype))
        assert case == '050' and rank == 5 and target_dtype == 0
        prefix = []
        for i in range(5):
            m = json.loads((predecessor_directory / (str(i).zfill(2) + '.meta.json')).read_bytes())
            packed = (predecessor_directory / (str(i).zfill(2) + '.json.zlib')).read_bytes()
            decoded = zlib.decompress(packed)
            assert pin(decoded) == m['complete_record']
            r = json.loads(decoded)
            assert r['exception'] is None and r['response_status'] == 0
            assert not set(extra_names).intersection(r['calls'])
            prefix.append({'step': i, 'complete_record': pin(decoded), 'packed': pin(packed), 'no_new_function_called': True, 'owner_after': m['owner_after']})
        with (directory / 'PREFIX_LINEAGE.json').open('xb') as f:
            f.write(enc({'source_derived_prefix': prefix, 'native_executed': False, 'new_functions_not_called_in_preserved_prefix': list(extra_names)}))
    if step == 0:
        directory.mkdir(exist_ok=False)
        state = bytearray((HERE / 'actual-snapshots' / case / 'owner.raw').read_bytes())
        bindings = {'root': 4311744513}
    else:
        prior = json.loads((predecessor_directory / (str(step - 1).zfill(2) + '.meta.json')).read_text())
        assert prior['exception'] is None and prior['response_status'] == 0
        state = bytearray((predecessor_directory / (str(step - 1).zfill(2) + '.owner.raw')).read_bytes())
        assert pin(state) == prior['owner_after']
        bindings = prior['bindings']
    dtype = {'050': 0, '058': 4}[case]
    shape = [1] * (rank - 1) + [2]
    strides = [4] * (rank - 1) + [2]
    geometry_words = [dtype, rank, 0, 4] + shape + strides
    geometry = struct.pack('<' + str(len(geometry_words)) + 'Q', *geometry_words)
    name = ['as_strided', 'retain_view', 'copy', 'retain_output', 'seed',
            'backward_retain', 'root_gradient', 'input_gradient', 'output_gradient',
            'backward_release', 'root_gradient_again', 'audit'][step]
    if step == 0:
        command = (60025, 1, 1, bindings['root'], codec.Payload(geometry), len(geometry), 0)
    elif step == 1:
        command = (93, bindings['view'])
    elif step == 2:
        command = (60018, 2, 1, bindings['view'], target_dtype, 0)
    elif step == 3:
        command = (93, bindings['output'])
    elif step == 4:
        seed_words = [target_dtype, rank, 0, 2] + shape + [2] * (rank - 1) + [1]
        config = struct.pack('<' + str(len(seed_words)) + 'Q', *seed_words)
        values = struct.pack('<2' + ('f' if target_dtype == 0 else 'd'), 2.0, 2.0)
        command = (147, 1, 1, codec.Payload(config), len(config), codec.Payload(values), len(values), 0)
    elif step in (5, 9):
        command = (58, bindings['output'], bindings['seed'], int(step == 5))
    elif step in (6, 10):
        command = (91, bindings['root'])
    elif step == 7:
        command = (91, bindings['view'])
    elif step == 8:
        command = (91, bindings['output'])
    else:
        command = (53,)
    request = codec.encode_packet([command])
    response = bytearray(codec.MAX_BODY_BYTES)
    scratch = bytearray(codec.MAX_BODY_BYTES)
    before = bytes(state)
    vm = VM(fs)
    started = time.monotonic()
    error = None
    try:
        extent = vm.run('entry', [request, response, state, scratch])
    except Exception as e:
        error = {'type': type(e).__name__, 'message': str(e), 'hia_stack': getattr(e, 'hia_stack', [])}
        extent = None
    response_raw = bytes(response[:extent]) if extent is not None else b''
    parsed = None
    parse_error = None
    if extent is not None:
        try:
            parsed = [{'opcode': r.opcode, 'value': r.value, 'payload_hex': r.payload.hex()}
                      for r in codec._parse_response(response_raw)]
        except Exception as e:
            parse_error = {'type': type(e).__name__, 'message': str(e)}
    if parsed and step in (0, 2, 4):
        bindings[{0: 'view', 2: 'output', 4: 'seed'}[step]] = parsed[0]['value']
    row = {'name': name, 'step': step, 'case': case, 'rank': rank, 'target_dtype': target_dtype,
        'runtime': pin(raw), 'codec': pin(codec_path.read_bytes()),
        'overrides': {n: pin(fs[n].encode()) for n in ('retained_enable', 'r45_leaf_view_route', 'scanad3845_basic', 'retainedlayout_leaf_valid') + extra_names},
        'external_cuts': [], 'native_executed': False, 'captured_input': step == 0,
        'source_derived_predecessor': None if step == 0 else prior['owner_after'],
        'request_hex': request.hex(), 'response_hex': response_raw.hex(),
        'response_extent': extent, 'parsed': parsed, 'parse_error': parse_error, 'exception': error,
        'response_status': None if len(response_raw) < 32 else struct.unpack_from('<Q', response_raw, 24)[0],
        'owner_before': pin(before), 'owner_after': pin(state), 'bindings': bindings,
        'error_word': struct.unpack_from('<Q', state)[0], 'steps': vm.steps,
        'calls': dict(vm.calls), 'blocks': [[f,b,n] for (f,b),n in vm.blocks.items()],
        'returns': vm.returns, 'stores': vm.stores,
        'changed_owner_bytes': [[i,a,b] for i,(a,b) in enumerate(zip(before,state)) if a != b],
        'elapsed': time.monotonic() - started,
        'buffer_sizes': {'reply': len(response), 'scratch': len(scratch), 'owner': len(state)}}
    label = str(step).zfill(2)
    decoded = enc(row)
    with (directory / (label + '.json.zlib')).open('xb') as f:
        f.write(zlib.compress(decoded, 9))
    small = {k:v for k,v in row.items() if k not in ('calls','blocks','returns','stores','changed_owner_bytes')}
    small['complete_record'] = pin(decoded)
    with (directory / (label + '.meta.json')).open('xb') as f:
        f.write(enc(small))
    with (directory / (label + '.owner.raw')).open('xb') as f:
        f.write(state)
    print(json.dumps({k:row[k] for k in ('name','step','exception','parse_error','parsed','response_status','steps','elapsed')}), flush=True)


if __name__ == '__main__':
    main(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]))
