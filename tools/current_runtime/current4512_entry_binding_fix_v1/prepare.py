#!/usr/bin/env python3
"""Align the complete SGD command formal identifiers with its existing entry."""
import argparse, hashlib, json, re
from pathlib import Path

SOURCE_SHA = '5e3a086bb7400196868665e4fe474cd5ea6d9479718c8465cb8d7a7e3006f88d'
NAME = 'sgd_scalar64_command_v1'
BEFORE = ('fn sgd_scalar64_command_v1(sv3_r:readbuf,sv3_o:mutbuf,sv3_s:mutbuf,'
          'sv3_rec:u64,sv3_at:u64) -> (u64) effects(read,write,trap) entry(rankn_dispatch)\n')
AFTER = ('fn sgd_scalar64_command_v1(v4r:readbuf,v4o:mutbuf,v4s:mutbuf,'
         'v4rec:u64,v4at:u64) -> (u64) effects(read,write,trap) entry(rankn_dispatch)\n')


def need(value, message):
    if not value: raise AssertionError(message)


def pin(raw): return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}
def record(raw): return {**pin(raw), 'text': raw.decode()}
def encoded(value): return (json.dumps(value, sort_keys=True, indent=2)+'\n').encode()


def transform(raw):
    need(pin(raw) == {'bytes': 239787, 'sha256': SOURCE_SHA}, 'complete original failing unit')
    before_header, after_header = BEFORE.encode(), AFTER.encode()
    need(raw.count(before_header) == 1 and raw.count(after_header) == 0, 'exact one original formal declaration')
    before = re.search(rb'^fn sgd_scalar64_command_v1\([^\n]*\).*?^end\n', raw, re.M | re.S)[0]
    need(before.startswith(before_header), 'entire original SGD command')
    entry = re.search(rb'^block rankn_dispatch\(([^\n]*)\)', before, re.M)[1]
    formals = after_header.split(b'(', 1)[1].split(b')', 1)[0]
    need(formals == entry, 'exact new formal and entry names, types and order')
    old_types = [part.split(b':')[1] for part in before_header.split(b'(', 1)[1].split(b')', 1)[0].split(b',')]
    new_types = [part.split(b':')[1] for part in formals.split(b',')]
    need(old_types == new_types and before_header.split(b') -> ', 1)[1] == after_header.split(b') -> ', 1)[1],
         'all public parameter types/order, results, effects and entry label unchanged')
    after = after_header+before[len(before_header):]
    result = raw.replace(before, after, 1)
    need(result.replace(after, before, 1) == raw and after[len(after_header):] == before[len(before_header):],
         'complete inverse and every original body byte unchanged')
    return result, {'schema': 'heptatorch.current4512.entry-binding.patch.v1',
        'base_commit': '5c7f0b0c8f2d0b91200648df2154cec27787a254',
        'unit_before': pin(raw), 'unit_after': pin(result),
        'native_functions': {NAME: {'before': record(before), 'after': record(after)}},
        'owner_moves': {}, 'client_files': {}, 'formal_renamings':
        dict(zip(('sv3_r', 'sv3_o', 'sv3_s', 'sv3_rec', 'sv3_at'), ('v4r', 'v4o', 'v4s', 'v4rec', 'v4at'))),
        'body_bytes_unchanged': True, 'public_abi_types_unchanged': True,
        'instructions_delta': 0, 'blocks_delta': 0, 'functions_delta': 0,
        'resource_limits_changed': False, 'compiler_changed': False,
        'full_unit_inverse_exact': True, 'native_execution_performed': False,
        'full_pytorch_rewrite_complete': False}


def main():
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    p.add_argument('--unit', type=Path, required=True); p.add_argument('--output', type=Path, required=True)
    a = p.parse_args(); need(not a.output.exists(), 'fresh output')
    raw = a.unit.read_bytes(); changed, patch = transform(raw)
    a.output.mkdir(parents=True)
    (a.output/'unit24.before.hepta').write_bytes(raw)
    (a.output/'unit24.after.hepta').write_bytes(changed)
    for phase in ('before', 'after'):
        (a.output/(NAME+'.'+phase+'.hepta')).write_text(patch['native_functions'][NAME][phase]['text'])
    (a.output/'PATCH.json').write_bytes(encoded(patch))
    need(a.unit.read_bytes() == raw, 'original unchanged')
    print(json.dumps({'status': 'PASS_EXACT_SOURCE_TRANSFORM_ONLY', 'patch': pin((a.output/'PATCH.json').read_bytes()),
                      'unit_before': pin(raw), 'unit_after': pin(changed), 'native_execution_performed': False}, sort_keys=True))


if __name__ == '__main__': main()
