"""Exact two-prefix, two-helper complex fill source delta on the frozen 60f runtime."""
import argparse
import hashlib
import json
import re
from pathlib import Path

RUNTIME = '60f747ef99b4a689ec8cd7fc7ecb5a730e479a0979c3807d12758e312a605c60'
HELPERS = ('complex_fill_v1', 'complex_fill_command_v1')
OLD = {
    'command': '94d77f236018e9a1ea06b323c8cd12046b838e09c416cb6474fca3a448cefd5a',
    'complex_command_refusal_v1': 'b77d5c688d6e26aa89a1c4dafe6a4e32851119e7f4855b8a699003a2b89a07a2',
}


def pin(raw):
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}


def enc(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + '\n').encode()


def generate(runtime, helper_bodies):
    assert pin(runtime)['sha256'] == RUNTIME
    definitions = {m[1].decode(): m[0] for m in re.finditer(
        rb'^fn ([^(]+)\([^\n]* entry\([^\n]*\)\n.*?^end\n', runtime, re.M | re.S)}
    assert len(definitions) == 3786
    assert set(helper_bodies) == set(HELPERS)
    assert not set(helper_bodies) & set(definitions)
    assert b'60124' not in runtime
    for name, digest in OLD.items():
        assert pin(definitions[name])['sha256'] == digest
    for name, body in helper_bodies.items():
        assert body.startswith(('fn ' + name + '(').encode()) and body.endswith(b'end\n')
        assert body.count(b'\nend\n') == 1

    command_prefix = b'''fn command(fill_r:readbuf,fill_o:mutbuf,fill_s:mutbuf,fill_rec:u64,fill_at:u64,fill_floor:u64) -> (u64) effects(read,write,trap) entry(fill_guard)
block fill_guard(fill_r:readbuf,fill_o:mutbuf,fill_s:mutbuf,fill_rec:u64,fill_at:u64,fill_floor:u64)
  fill_response:u64 = call(fill_r,fill_o,fill_s,fill_rec,fill_at,fill_floor) {"function":"complex_fill_command_v1"}
  fill_zero:u64 = const() {"value":0}
  fill_selected:bool = compare.ne(fill_response,fill_zero)
  branch fill_selected fill_reply(fill_response) negative_guard(fill_r,fill_o,fill_s,fill_rec,fill_at,fill_floor)
block fill_reply(fr_response:u64)
  ret(fr_response)
'''
    refusal_prefix = b'''fn complex_command_refusal_v1(fill_r:readbuf,fill_o:mutbuf,fill_s:mutbuf,fill_rec:u64,fill_at:u64) -> (u64) effects(read,write,trap) entry(fill_candidate_opcode)
block fill_candidate_opcode(fill_r:readbuf,fill_o:mutbuf,fill_s:mutbuf,fill_rec:u64,fill_at:u64)
  fill_opcode:u64 = call(fill_r,fill_rec) {"function":"getr"}
  fill_three:u64 = const() {"value":3}
  fill_unary:bool = compare.eq(fill_opcode,fill_three)
  branch fill_unary fill_candidate_kind(fill_r,fill_o,fill_s,fill_rec,fill_at) neg_candidate_opcode(fill_r,fill_o,fill_s,fill_rec,fill_at)
block fill_candidate_kind(fk_r:readbuf,fk_o:mutbuf,fk_s:mutbuf,fk_rec:u64,fk_at:u64)
  fill_eight:u64 = const() {"value":8}
  fill_kind_at:u64 = int.add.wrap(fk_rec,fill_eight)
  fill_kind:u64 = call(fk_r,fill_kind_at) {"function":"getr"}
  fill_required:u64 = const() {"value":60124}
  fill_exact:bool = compare.eq(fill_kind,fill_required)
  branch fill_exact fill_candidate_allow() neg_candidate_opcode(fk_r,fk_o,fk_s,fk_rec,fk_at)
block fill_candidate_allow()
  fill_not_refused:u64 = const() {"value":0}
  ret(fill_not_refused)
'''
    prefixes = {'command': command_prefix, 'complex_command_refusal_v1': refusal_prefix}
    changes = {name: prefix + definitions[name].split(b'\n', 1)[1]
               for name, prefix in prefixes.items()}
    inverses = {}
    for name, after in changes.items():
        original = definitions[name]
        header, suffix = original.split(b'\n', 1)
        assert after[len(prefixes[name]):] == suffix
        assert header + b'\n' + after[len(prefixes[name]):] == original
        inverses[name] = {'before': pin(original), 'after': pin(after),
                         'original_suffix': pin(suffix), 'new_prefix': pin(prefixes[name]),
                         'whole_original_suffix_unchanged': True, 'whole_inverse': True}
    report = {
        'schema': 'heptatorch.complex-fill.delta.v1',
        'baseline_runtime': pin(runtime), 'operation': [3, 60124],
        'changed': inverses, 'added': {n: pin(helper_bodies[n]) for n in HELPERS},
        'domain': 'C64/C128 noAD rank0..4, logical count<=256, already admitted same-dtype storage views',
        'old_word_fill_and_width_guards_unchanged': True,
        'old_semantic_error_markers_unchanged': True,
        'cross_dtype_views_supported': False, 'complex_autograd_supported': False,
        'native_executed': False, 'source33_qualified': False, 'default_changed': False,
    }
    return definitions, {n: b.decode() for n, b in changes.items()}, \
        {n: helper_bodies[n].decode() for n in HELPERS}, report


def main():
    p = argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument('--runtime', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    a = p.parse_args()
    helper_bodies = {n: (Path(__file__).parent / 'source' / (n + '.hepta')).read_bytes() for n in HELPERS}
    originals, changes, added, report = generate(a.runtime.read_bytes(), helper_bodies)
    a.output.mkdir(parents=True, exist_ok=False)
    for kind, values in [('before', {n: originals[n] for n in changes}),
                         ('after', {n: b.encode() for n, b in changes.items()}),
                         ('added', {n: b.encode() for n, b in added.items()})]:
        d = a.output / kind
        d.mkdir()
        for n, b in values.items():
            with (d / (n + '.hepta')).open('xb') as f:
                assert f.write(b) == len(b)
    with (a.output / 'helper-derivation.json').open('xb') as f:
        raw = enc(report)
        assert f.write(raw) == len(raw)
    print(json.dumps(report, sort_keys=True))


if __name__ == '__main__':
    main()
