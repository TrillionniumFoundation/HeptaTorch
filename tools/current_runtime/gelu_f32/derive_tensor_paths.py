#!/usr/bin/env python3
"""Derive GELU tensor paths from complete frozen ELU layout/lifetime bodies.

The only parameter is an exact integer approximation enum: 0=none, 1=tanh.
Invalid modes are rejected before view refresh or allocation, including empties.
"""
from pathlib import Path
import hashlib
import json

HERE = Path(__file__).resolve().parent


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def derive(name, digest, operations, destination):
    original = (HERE / 'parent-bodies' / (name + '.hepta')).read_bytes()
    assert sha(original) == digest
    raw = original
    for before, after in operations:
        before, after = before.encode(), after.encode()
        assert before != after and raw.count(before) == 1, before
        raw = raw.replace(before, after, 1)
    inverse = raw
    for before, after in reversed(operations):
        before, after = before.encode(), after.encode()
        assert inverse.count(after) == 1, after
        inverse = inverse.replace(after, before, 1)
    assert inverse == original
    with (HERE / destination).open('xb') as stream:
        stream.write(raw)
    return dict(parent_function=name, parent_sha256=digest, path=destination,
                sha256=sha(raw), bytes=len(raw), complete_parent_inverse=True,
                changes=[{'before': before, 'after': after} for before, after in operations])


def main():
    parent = (HERE / 'parent-bodies/native_parameterized_elu.hepta').read_text()
    early = parent.split('block early_parameter_check(', 1)[1].split('block early_refresh(', 1)[0]
    old_entry = 'block early_parameter_check(' + early
    new_entry = (
        'block gelu_parameter_entry(early_s:mutbuf,early_x:u64,early_mode:u64)\n'
        '  gelu_last_mode:u64 = const() {"value":1}\n'
        '  gelu_invalid_mode:bool = compare.gt(early_mode,gelu_last_mode)\n'
        '  branch gelu_invalid_mode reject_mode(early_s) early_refresh(early_s,early_x,early_mode)\n'
        'block reject_mode(reject_s:mutbuf)\n'
        '  invalid_parameter:u64 = const() {"value":1}\n'
        '  rejected:u64 = call(reject_s,invalid_parameter) {"function":"terror"}\n'
        '  ret(rejected)\n')
    forward = [
        ('fn native_parameterized_elu(early_s:mutbuf,early_x:u64,early_slope_raw:u64)',
         'fn native_f32_gelu(early_s:mutbuf,early_x:u64,early_mode:u64)'),
        ('entry(early_parameter_check)\n', 'entry(gelu_parameter_entry)\n'),
        (old_entry, new_entry),
        ('  converted:u64 = call(sc,ac) {"function":"native_hardtanh_bound_convert"}\n',
         '  gelu_mode_zero:u64 = const() {"value":0}\n'
         '  converted:u64 = bit.or(ac,gelu_mode_zero)\n'),
        ('call(word,word,ae,phase) {"function":"native_parameterized_elu_forward_word"}',
         'call(word,ae,phase) {"function":"native_gelu_forward_word"}'),
        ('  graph_operation:u64 = const() {"value":66}\n',
         '  graph_operation:u64 = const() {"value":80}\n'),
    ]
    backward = [
        ('fn native_parameterized_elu_backward(', 'fn native_f32_gelu_backward('),
        ('  slope:u64 = call(s,slope_raw) {"function":"native_hardtanh_bound_convert"}\n',
         '  gelu_mode_zero:u64 = const() {"value":0}\n'
         '  slope:u64 = bit.or(slope_raw,gelu_mode_zero)\n'),
        ('call(input_word,incoming,ae,phase) {"function":"native_parameterized_elu_backward_word"}',
         'call(input_word,incoming,ae,phase) {"function":"native_gelu_backward_word"}'),
    ]
    rows = [derive('native_parameterized_elu',
                   'b085d3fd34b30d943ed8cfd555d7bcb02178797544506884afbbb9e7f90b5dfd',
                   forward, 'forward.hepta'),
            derive('native_parameterized_elu_backward',
                   '9cfac4e1c95d0dcaf28a2cd481b2c2272bc54d74c7b2e57ece973b7188a17b6a',
                   backward, 'backward.hepta')]
    result = dict(schema='heptatorch.gelu.tensor-path-derivation.v1',
                  parent_source_sha256='c17b578ffcb56e2895efc4e54c88226499d9a4ce3c2fdc5a525b8240696ff214',
                  native_executed=False, parameter_enum={'none': 0, 'tanh': 1},
                  invalid_mode_rejected_before_refresh_and_allocation=True,
                  empty_tensor_parameter_validation=True,
                  original_input_layout_and_history_refresh_retained=True,
                  original_incoming_gradient_layout_and_gadd_retained=True,
                  graph=80, parameter_slot=176, derivations=rows)
    with (HERE / 'tensor-path-derivation.json').open('x') as stream:
        json.dump(result, stream, sort_keys=True, indent=2)
        stream.write('\n')
    print(json.dumps(dict(status='SOURCE_DERIVED_NOT_NATIVE_QUALIFIED',
                         functions=[{k: v for k, v in r.items() if k != 'changes'} for r in rows]), sort_keys=True))


if __name__ == '__main__':
    main()
