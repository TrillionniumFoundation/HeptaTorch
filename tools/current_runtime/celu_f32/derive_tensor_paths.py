#!/usr/bin/env python3
"""Derive CELU tensor paths from the exact qualified ELU layout/lifetime body."""
from pathlib import Path
import hashlib
import json

HERE = Path(__file__).resolve().parent


def sha(x):
    return hashlib.sha256(x).hexdigest()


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
    with (HERE / destination).open('xb') as f:
        f.write(raw)
    return {'parent_function': name, 'parent_sha256': digest,
            'path': destination, 'sha256': sha(raw), 'bytes': len(raw),
            'complete_parent_inverse': True,
            'changes': [{'before': a, 'after': b} for a, b in operations]}


def main():
    forward = [
        ('fn native_parameterized_elu(early_s:mutbuf,early_x:u64,early_slope_raw:u64)',
         'fn native_f32_celu(entry_s:mutbuf,entry_x:u64,entry_alpha_raw:u64)'),
        ('entry(early_parameter_check)\n', 'entry(celu_parameter_entry)\n'),
        ('block early_parameter_check(early_s:mutbuf,early_x:u64,early_slope_raw:u64)\n',
         'block celu_parameter_entry(entry_s:mutbuf,entry_x:u64,entry_alpha_raw:u64)\n'
         '  celu_magnitude_mask:u64 = const() {"value":9223372036854775807}\n'
         '  celu_magnitude:u64 = bit.and(entry_alpha_raw,celu_magnitude_mask)\n'
         '  celu_zero:u64 = const() {"value":0}\n'
         '  celu_zero_alpha:bool = compare.eq(celu_magnitude,celu_zero)\n'
         '  branch celu_zero_alpha reject_zero(entry_s) early_parameter_check(entry_s,entry_x,entry_alpha_raw)\n'
         'block reject_zero(zero_s:mutbuf)\n'
         '  invalid_parameter:u64 = const() {"value":1}\n'
         '  rejected:u64 = call(zero_s,invalid_parameter) {"function":"terror"}\n'
         '  ret(rejected)\n'
         'block early_parameter_check(early_s:mutbuf,early_x:u64,early_slope_raw:u64)\n'),
        ('  branch early_slope_raw_overflow start(early_s,early_x,early_slope_raw) early_refresh(early_s,early_x,early_slope_raw)\n',
         '  early_one:u64 = const() {"value":4607182418800017408}\n'
         '  early_inverse_raw:u64 = call(early_one,early_slope_raw) {"function":"div64"}\n'
         '  early_inverse_magnitude:u64 = bit.and(early_inverse_raw,early_magnitude_mask)\n'
         '  early_inverse_too_large:bool = compare.gt(early_inverse_magnitude,early_f32_max_f64)\n'
         '  early_inverse_finite:bool = compare.lt(early_inverse_magnitude,early_f64_infinity)\n'
         '  early_inverse_overflow:bool = bool.and(early_inverse_too_large,early_inverse_finite)\n'
         '  early_parameter_overflow:bool = bool.or(early_slope_raw_overflow,early_inverse_overflow)\n'
         '  branch early_parameter_overflow start(early_s,early_x,early_slope_raw) early_refresh(early_s,early_x,early_slope_raw)\n'),
        ('  converted:u64 = call(sc,ac) {"function":"native_hardtanh_bound_convert"}\n',
         '  converted:u64 = call(sc,ac) {"function":"native_hardtanh_bound_convert"}\n'
         '  inverse_c:u64 = call(sc,ac) {"function":"native_celu_forward_inverse"}\n'),
        ('loop(sc,xc,ac,yc,gc,nc,pc,strides,converted,zero_c)',
         'loop(sc,xc,ac,yc,gc,nc,pc,strides,converted,inverse_c,zero_c)'),
        ('block loop(si:mutbuf,xi:u64,ari:u64,yi:u64,gi:u64,ni:u64,pi:u64,sti:u64,ai:u64,ii:u64)',
         'block loop(si:mutbuf,xi:u64,ari:u64,yi:u64,gi:u64,ni:u64,pi:u64,sti:u64,ai:u64,ri:u64,ii:u64)'),
        ('element(si,xi,ari,yi,gi,ni,pi,sti,ai,ii)',
         'element(si,xi,ari,yi,gi,ni,pi,sti,ai,ri,ii)'),
        ('block element(se:mutbuf,xe:u64,are:u64,ye:u64,ge:u64,ne:u64,pe:u64,ste:u64,ae:u64,ie:u64)',
         'block element(se:mutbuf,xe:u64,are:u64,ye:u64,ge:u64,ne:u64,pe:u64,ste:u64,ae:u64,re:u64,ie:u64)'),
        ('call(word,word,ae,phase) {"function":"native_parameterized_elu_forward_word"}',
         'call(word,ae,re,phase) {"function":"native_celu_forward_word"}'),
        ('jump loop(se,xe,are,ye,ge,ne,pe,ste,ae,next)',
         'jump loop(se,xe,are,ye,ge,ne,pe,ste,ae,re,next)'),
        ('  graph_operation:u64 = const() {"value":66}\n',
         '  graph_operation:u64 = const() {"value":79}\n'),
    ]
    backward = [
        ('fn native_parameterized_elu_backward(', 'fn native_f32_celu_backward('),
        ('  slope:u64 = call(s,slope_raw) {"function":"native_hardtanh_bound_convert"}\n',
         '  slope:u64 = call(s,slope_raw) {"function":"native_hardtanh_bound_convert"}\n'
         '  inverse:u64 = call(s,slope) {"function":"native_celu_backward_inverse"}\n'),
        ('loop(s,p,input,gradient,count,input_strides,incoming_strides,slope,zero)',
         'loop(s,p,input,gradient,count,input_strides,incoming_strides,slope,inverse,zero)'),
        ('block loop(sl:mutbuf,pl:u64,xl:u64,gl:u64,nl:u64,ilstr:u64,glstr:u64,al:u64,il:u64)',
         'block loop(sl:mutbuf,pl:u64,xl:u64,gl:u64,nl:u64,ilstr:u64,glstr:u64,al:u64,rl:u64,il:u64)'),
        ('element(sl,pl,xl,gl,nl,ilstr,glstr,al,il)',
         'element(sl,pl,xl,gl,nl,ilstr,glstr,al,rl,il)'),
        ('block element(se:mutbuf,pe:u64,xe:u64,ge:u64,ne:u64,istr:u64,gstr:u64,ae:u64,ie:u64)',
         'block element(se:mutbuf,pe:u64,xe:u64,ge:u64,ne:u64,istr:u64,gstr:u64,ae:u64,re:u64,ie:u64)'),
        ('call(input_word,incoming,ae,phase) {"function":"native_parameterized_elu_backward_word"}',
         'call(input_word,incoming,ae,re,phase) {"function":"native_celu_backward_word"}'),
        ('jump loop(se,pe,xe,ge,ne,istr,gstr,ae,next)',
         'jump loop(se,pe,xe,ge,ne,istr,gstr,ae,re,next)'),
    ]
    rows = [derive('native_parameterized_elu',
                   'b085d3fd34b30d943ed8cfd555d7bcb02178797544506884afbbb9e7f90b5dfd',
                   forward, 'forward.hepta'),
            derive('native_parameterized_elu_backward',
                   '9cfac4e1c95d0dcaf28a2cd481b2c2272bc54d74c7b2e57ece973b7188a17b6a',
                   backward, 'backward.hepta')]
    report = {'schema': 'heptatorch.celu.tensor-path-derivation.v1',
              'native_executed': False, 'parent_source_sha256':
              'c17b578ffcb56e2895efc4e54c88226499d9a4ce3c2fdc5a525b8240696ff214',
              'zero_alpha_rejected': True, 'checked_conversion_outside_element_loops': True,
              'backward_conversion_remains_after_existing_saved_version_checks': True,
              'derivations': rows}
    with (HERE / 'tensor-path-derivation.json').open('x') as f:
        json.dump(report, f, indent=2, sort_keys=True)
        f.write('\n')
    print(json.dumps({'status': 'SOURCE_DERIVED_NOT_YET_QUALIFIED',
                      'functions': [{k: v for k, v in x.items() if k != 'changes'} for x in rows]}, sort_keys=True))


if __name__ == '__main__':
    main()
