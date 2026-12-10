#!/usr/bin/env python3
"""Extend the exact native ELU math bodies to the positive CELU domain."""
from pathlib import Path
import hashlib
import json

HERE = Path(__file__).resolve().parent


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def derive(name, expected, changes):
    raw = (HERE / 'parent-bodies' / (name + '.hepta')).read_bytes()
    assert sha(raw) == expected
    original = raw
    for before, after in changes:
        assert before != after and raw.count(before) == 1
        raw = raw.replace(before, after, 1)
    inverse = raw
    for before, after in reversed(changes):
        assert inverse.count(after) == 1
        inverse = inverse.replace(after, before, 1)
    assert inverse == original
    return raw, {'parent_function': name, 'parent_sha256': expected,
                 'derived_sha256': sha(raw), 'full_inverse_verified': True,
                 'changes': [{'before': a.decode(), 'after': b.decode()} for a, b in changes]}


def main():
    scalar, scalar_proof = derive(
        'native_elu_scalar_expm1_negative',
        'd8e3b9f53f5d2075a54e251785edb51f288ab796ce834ced8af46aabb6e3d996',
        [(b'fn native_elu_scalar_expm1_negative(', b'fn native_celu_scalar_expm1_positive('),
         (b'  e54:u64 = const() {"value":3212836864}\n',
          b'  e54:u64 = const() {"value":2139095040}\n')])
    vector, vector_proof = derive(
        'native_elu_vector_expm1_negative',
        '2a0b32ac23d058e72f27174c9ddc515ab5a3883e75bfb666c9c656e54473f340',
        [(b'fn native_elu_vector_expm1_negative(', b'fn native_celu_vector_expm1_positive('),
         (b'  e1:u64 = const() {"value":3246724498}\n',
          b'  e1:u64 = const() {"value":1118925335}\n'),
         (b'  e2:u64 = call(x,e1) {"function":"ltf"}\n',
          b'  e2:u64 = call(e1,x) {"function":"ltf"}\n'),
         (b'  e5:u64 = const() {"value":3212836864}\n',
          b'  e5:u64 = const() {"value":2139095040}\n'),
         (b'  e13:u64 = const() {"value":2147483648}\n',
          b'  e13:u64 = const() {"value":0}\n'),
         (b'  e51:u64 = call(e50,e11) {"function":"native_elu_negative_scale"}\n',
          b'  e51:u64 = call(e50,e11) {"function":"native_celu_positive_scale"}\n'),
         (b'  e54:u64 = call(e53,e11) {"function":"native_elu_negative_scale"}\n',
          b'  e54:u64 = call(e53,e11) {"function":"native_celu_positive_scale"}\n')])
    upstream = []
    for p in sorted((HERE / 'upstream').iterdir()):
        raw = p.read_bytes()
        upstream.append({'path': p.name, 'bytes': len(raw), 'sha256': sha(raw)})
    # These complete files match the already pinned parent implementation inputs.
    observed = {x['path']: x['sha256'] for x in upstream}
    assert observed['glibc-2.41-s_expm1f.c'] == '6893ad907b37578817e40742665d7d18929aee8e6481df83d67abf39210c2074'
    assert observed['sleef-5a1d179-sleefsimdsp.c'] == '726d962aaa9cfb0b1696122f4d26765495491c0cbc26c084c899704de46b2f5c'
    output = scalar + vector
    target = HERE / 'positive_expm1.hepta'
    with target.open('xb') as f:
        f.write(output)
    proof = {'schema': 'heptatorch.celu.positive-expm1-derivation.v1',
             'status': 'SOURCE_DERIVED_MODELS_NOT_YET_EXECUTED',
             'parent_source_sha256': 'c17b578ffcb56e2895efc4e54c88226499d9a4ce3c2fdc5a525b8240696ff214',
             'native_executed': False, 'compiler_executed': False,
             'output_sha256': sha(output), 'upstream': upstream,
             'functions': [scalar_proof, vector_proof]}
    with (HERE / 'positive-expm1-derivation.json').open('x') as f:
        json.dump(proof, f, sort_keys=True, indent=2)
        f.write('\n')
    print(json.dumps({'status': proof['status'], 'bytes': len(output), 'sha256': sha(output),
                      'whole_body_inverses': 2, 'upstream': upstream}, sort_keys=True))


if __name__ == '__main__':
    main()
