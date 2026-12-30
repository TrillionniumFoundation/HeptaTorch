"""Keep the high-rank binding protocol; reuse the original low-rank protocol.

The old validator runs first. Only an owner with rank <= 4 and dtype F32/F64
can fall back to the whole original strided60015_binding_valid implementation.
Its flag, UID, self, gradient reference counts, shape, layout and metadata
checks remain in the original function body.
"""
import hashlib
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / 'low-bound-leaf-candidate-v1'


def pin(b):
    return {'bytes': len(b), 'sha256': hashlib.sha256(b).hexdigest()}


def enc(x):
    return (json.dumps(x, sort_keys=True, indent=2) + '\n').encode()


def main():
    name = 'retainedlayout_leaf_valid'
    before = (HERE / 'low-f32-workspace-candidate-v1' / (name + '.hepta')).read_text()
    old = '  branch v6 layout(binding_s,binding_node) no()\n'
    new = '  branch v6 layout(binding_s,binding_node) copy54_low_binding(binding_s,binding_node)\n'
    addition = '''block copy54_low_binding(c54bs:mutbuf,c54bn:u64)
  c54bp:u64 = call(c54bs,c54bn) {"function":"dptr"}
  c54brank:u64 = call(c54bs,c54bp) {"function":"r43_local_getw_alpha_f64_partition_r39_v1"}
  c54bfour:u64 = const() {"value":4}
  c54blow:bool = compare.le(c54brank,c54bfour)
  c54btypeoff:u64 = const() {"value":576}
  c54btypeat:u64 = int.add.wrap(c54bp,c54btypeoff)
  c54btype:u64 = call(c54bs,c54btypeat) {"function":"r43_local_getw_alpha_f64_partition_r39_v1"}
  c54bzero:u64 = const() {"value":0}
  c54bsingle:bool = compare.eq(c54btype,c54bzero)
  c54bdouble:bool = compare.eq(c54btype,c54bfour)
  c54breal:bool = bool.or(c54bsingle,c54bdouble)
  c54bscope:bool = bool.and(c54blow,c54breal)
  branch c54bscope copy54_complete_low_binding(c54bs,c54bn) no()
block copy54_complete_low_binding(c54cs:mutbuf,c54cn:u64)
  c54cbound:u64 = call(c54cs,c54cn) {"function":"strided60015_binding_valid"}
  c54cone:u64 = const() {"value":1}
  c54cvalid:bool = compare.eq(c54cbound,c54cone)
  branch c54cvalid layout(c54cs,c54cn) no()
'''
    current = before
    steps = []
    for a, b in [(old, new), ('end\n', addition + 'end\n')]:
        assert current.count(a) == 1
        at = current.index(a)
        after = current[:at] + b + current[at + len(a):]
        assert after[:at] + a + after[at + len(b):] == current
        steps.append({'input': pin(current.encode()), 'offset': at, 'before': a,
                      'after': b, 'output': pin(after.encode())})
        current = after
    reverse = current
    for step in reversed(steps):
        at = step['offset']
        assert reverse[at:at + len(step['after'])] == step['after']
        reverse = reverse[:at] + step['before'] + reverse[at + len(step['after']):]
        assert pin(reverse.encode()) == step['input']
    assert reverse == before
    record = {'schema': 'r54.copy112.complete-function-candidate.v1', 'function': name,
              'before': {**pin(before.encode()), 'whole_utf8': before},
              'after': {**pin(current.encode()), 'whole_utf8': current}, 'steps': steps,
              'scope': {'original_binding_first': True, 'fallback_owner_rank': [0, 4],
                        'fallback_owner_dtype': [0, 4],
                        'original_full_binding_body': pin((HERE / 'source/strided60015_binding_valid.hepta').read_bytes()),
                        'original_high_rank_binding_unchanged': True,
                        'old_success_trace_unchanged': True,
                        'native_executed': False},
              'delta_from_workspace_candidate': {
                  'assignments': len(re.findall(r'^  .* = ', current, re.M)) - len(re.findall(r'^  .* = ', before, re.M)),
                  'blocks': len(re.findall(r'^block ', current, re.M)) - len(re.findall(r'^block ', before, re.M))}}
    OUT.mkdir(exist_ok=False)
    (OUT / (name + '.hepta')).write_text(current)
    (OUT / 'COMPLETE_FUNCTION_INVERSE.json').write_bytes(enc(record))
    print(json.dumps({'after': pin(current.encode()), 'delta': record['delta_from_workspace_candidate']}))


if __name__ == '__main__':
    main()
