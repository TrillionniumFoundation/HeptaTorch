"""Execute one original public HIA entry at a preserved successful boundary.

The predecessor is a complete source-VM result, not a new native capture.
Every original callee remains available and no external result is substituted.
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

OUTROOT = Path('/dev/shm/heptatorch-precision-copy112-resume-v1')


def candidate_functions():
    raw, fs = functions()
    for name in ('rankn_cast_ad_view_backward_r46_v1', 'normalization_cast_capture_r46_v1'):
        fs[name] = (HERE / 'high-view-capture-candidate-v1' / (name + '.hepta')).read_text()
    fs['retainedlayout_leaf_valid'] = (HERE / 'low-bound-leaf-candidate-v1/retainedlayout_leaf_valid.hepta').read_text()
    fs['gradient_get_public'] = (HERE / 'copy-gradient-query-candidate-v1/gradient_get_public.hepta').read_text()
    return raw, fs


def main(label, predecessor, operation, node_name):
    resource.setrlimit(resource.RLIMIT_CPU, (115, 115))
    resource.setrlimit(resource.RLIMIT_AS, (2048 << 20, 2048 << 20))
    signal.alarm(120)
    raw, fs = candidate_functions()
    sys.dont_write_bytecode = True
    codec_path = HERE.parent / 'precision-logical-not-v1/inputs/current110/client14/heptatorch/_native.py'
    spec = importlib.util.spec_from_file_location('copy112_original_native_codec_boundary', codec_path)
    codec = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = codec
    spec.loader.exec_module(codec)
    base = Path(predecessor)
    before = base.with_suffix('.owner.raw').read_bytes()
    oldmeta = json.loads(base.with_suffix('.meta.json').read_bytes())
    assert oldmeta['exception'] is None and oldmeta['response_status'] == 0
    assert oldmeta['owner_after'] == pin(before)
    packed = base.with_suffix('.json.zlib').read_bytes()
    whole = zlib.decompress(packed)
    assert pin(whole) == oldmeta['complete_record']
    old = json.loads(whole)
    assert old['exception'] is None and old['response_status'] == 0
    bindings = dict(oldmeta['bindings'])
    if operation == 'gradient':
        command = (91, bindings[node_name])
    elif operation == 'values':
        rank = 1 if node_name.startswith('root') else 5
        command = (98, bindings[node_name], 0, 4) if rank <= 4 else (147, 1, 3, bindings[node_name])
    elif operation == 'backward_retain':
        command = (58, bindings['output'], bindings['seed'], 1)
    elif operation == 'backward_release':
        command = (58, bindings['output'], bindings['seed'], 0)
    elif operation == 'release':
        command = (2, bindings[node_name])
    elif operation == 'audit':
        command = (53,)
    else:
        raise AssertionError(operation)
    request = codec.encode_packet([command])
    response = bytearray(codec.MAX_BODY_BYTES)
    scratch = bytearray(codec.MAX_BODY_BYTES)
    state = bytearray(before)
    vm = VM(fs)
    started = time.monotonic()
    exception = None
    try:
        extent = vm.run('entry', [request, response, state, scratch])
    except Exception as error:
        exception = {'type': type(error).__name__, 'message': str(error),
                     'hia_stack': getattr(error, 'hia_stack', [])}
        extent = None
    response_raw = bytes(response[:extent]) if extent is not None else b''
    parsed = None
    parse_error = None
    if extent is not None:
        try:
            parsed = [{'opcode': r.opcode, 'value': r.value, 'payload_hex': r.payload.hex()}
                      for r in codec._parse_response(response_raw)]
        except Exception as error:
            parse_error = {'type': type(error).__name__, 'message': str(error)}
    if operation == 'gradient' and parsed and parsed[0]['value']:
        key = node_name + '_gradient'
        suffix = 1
        while key in bindings:
            suffix += 1
            key = node_name + '_gradient_' + str(suffix)
        bindings[key] = parsed[0]['value']
    row = {'schema': 'r54.copy112.whole-public-source-boundary.v1',
           'label': label, 'operation': operation, 'node_name': node_name,
           'runtime': pin(raw), 'codec': pin(codec_path.read_bytes()),
           'overrides': {n: pin(fs[n].encode()) for n in (
               'retained_enable', 'r45_leaf_view_route', 'scanad3845_basic',
               'retainedlayout_leaf_valid', 'rankn_cast_ad_view_backward_r46_v1',
               'normalization_cast_capture_r46_v1', 'gradient_get_public')},
           'predecessor_metadata': pin(base.with_suffix('.meta.json').read_bytes()),
           'predecessor_complete_record': pin(whole),
           'predecessor_candidate_functions': oldmeta['overrides'],
           'predecessor_kind': 'complete_source_derived_successful_command_boundary',
           'external_cuts': [], 'native_executed': False,
           'request_hex': request.hex(), 'response_hex': response_raw.hex(),
           'response_extent': extent, 'parsed': parsed, 'parse_error': parse_error,
           'exception': exception,
           'response_status': None if len(response_raw) < 32 else struct.unpack_from('<Q', response_raw, 24)[0],
           'owner_before': pin(before), 'owner_after': pin(state), 'bindings': bindings,
           'error_word': struct.unpack_from('<Q', state)[0], 'steps': vm.steps,
           'calls': dict(vm.calls), 'blocks': [[f, b, count] for (f, b), count in vm.blocks.items()],
           'returns': vm.returns, 'stores': vm.stores,
           'changed_owner_bytes': [[i, a, b] for i, (a, b) in enumerate(zip(before, state)) if a != b],
           'elapsed': time.monotonic() - started}
    directory = OUTROOT / label
    directory.mkdir(exist_ok=False)
    decoded = enc(row)
    (directory / 'COMPLETE.json.zlib').write_bytes(zlib.compress(decoded, 9))
    small = {k: v for k, v in row.items() if k not in ('calls', 'blocks', 'returns', 'stores', 'changed_owner_bytes')}
    small['complete_record'] = pin(decoded)
    (directory / 'COMPLETE.meta.json').write_bytes(enc(small))
    (directory / 'COMPLETE.owner.raw').write_bytes(state)
    print(json.dumps({k: row[k] for k in ('label', 'operation', 'exception', 'parse_error', 'parsed', 'response_status', 'steps', 'elapsed')}), flush=True)


if __name__ == '__main__':
    main(*sys.argv[1:])
