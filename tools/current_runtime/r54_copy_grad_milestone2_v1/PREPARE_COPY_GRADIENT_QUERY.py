"""Expose a retained Rank-N copy gradient through existing public ownership.

All original query branches run first. The added branch is confined to
F32/F64 rank 5..64 kind 43. It validates the whole original cast graph,
the complete existing gradient validator, and the single plain-gradient
binding before using the original public publish/acquire tail.
"""
import hashlib
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / 'copy-gradient-query-candidate-v1'


def pin(b):
    return {'bytes': len(b), 'sha256': hashlib.sha256(b).hexdigest()}


def enc(x):
    return (json.dumps(x, sort_keys=True, indent=2) + '\n').encode()


def main():
    name = 'gradient_get_public'
    before = (HERE / 'source' / (name + '.hepta')).read_text()
    donor = (HERE / 'source/ranknmmad3128_grad_get.hepta').read_text()
    tail = donor[donor.index('block bound('):donor.index('block bad(')]
    variables = set(x[0] for x in re.findall(r'\b([A-Za-z_][A-Za-z0-9_]*):(mutbuf|u64|usize|bool|u8)\b', tail))
    blocks = set(re.findall(r'^block ([A-Za-z0-9_]+)\(', tail, re.M))
    mapping = {word: 'c54q_' + word for word in variables | blocks}
    derived = re.sub(r'\b[A-Za-z_][A-Za-z0-9_]*\b', lambda m: mapping.get(m[0], m[0]), tail)
    selector = (HERE / 'retain-candidate-v1/retained_enable.hepta').read_text()
    selector = selector[selector.index('block copy54_select('):selector.index('block copy54_b2(')]
    # The scoped graph-validation code is reused verbatim except for two
    # explicit continuation destinations. Existing failure semantics remain.
    selector = selector.replace('ordinary(', 'previous(').replace('copy54_b2(c54gs,c54gn)', 'copy54_query_binding(c54gs,c54gh,c54gn)')
    addition = '''block copy54_query_binding(c54qs:mutbuf,c54qh:u64,c54qn:u64)
  c54qp:u64 = call(c54qs,c54qn) {"function":"dptr"}
  c54qo384:u64 = const() {"value":384}
  c54qa384:u64 = int.add.wrap(c54qp,c54qo384)
  c54qg:u64 = call(c54qs,c54qa384) {"function":"getw"}
  c54qzero:u64 = const() {"value":0}
  c54qempty:bool = compare.eq(c54qg,c54qzero)
  branch c54qempty zero() copy54_query_gradient(c54qs,c54qh,c54qg)
block copy54_query_gradient(c54vs:mutbuf,c54vh:u64,c54vg:u64)
  c54vzero:u64 = const() {"value":0}
  c54vwhole:u64 = call(c54vs,c54vg,c54vzero) {"function":"ranknmmad3128_gradient"}
  c54vone:u64 = const() {"value":1}
  c54vvalid:bool = compare.eq(c54vwhole,c54vone)
  branch c54vvalid copy54_query_plain(c54vs,c54vh,c54vg) copy54_restore(c54vs,c54vh,c54vzero)
block copy54_query_plain(c54ps:mutbuf,c54ph:u64,c54pg:u64)
  c54pp:u64 = call(c54ps,c54pg) {"function":"dptr"}
  c54po32:u64 = const() {"value":32}
  c54pa32:u64 = int.add.wrap(c54pp,c54po32)
  c54preq:u64 = call(c54ps,c54pa32) {"function":"getw"}
  c54po400:u64 = const() {"value":400}
  c54pa400:u64 = int.add.wrap(c54pp,c54po400)
  c54prefs:u64 = call(c54ps,c54pa400) {"function":"getw"}
  c54pzero:u64 = const() {"value":0}
  c54pone:u64 = const() {"value":1}
  c54pplain:bool = compare.eq(c54preq,c54pzero)
  c54psingle:bool = compare.eq(c54prefs,c54pone)
  c54pvalid:bool = bool.and(c54pplain,c54psingle)
  branch c54pvalid c54q_bound(c54ps,c54pg) copy54_restore(c54ps,c54ph,c54pzero)
'''
    a = '  branch strided_ok strided_get(ss,sn) previous(ss,sh)\n'
    b = '  branch strided_ok strided_get(ss,sn) copy54_select(ss,sh,sn)\n'
    edits = [(a, b), ('end\n', selector + addition + derived + 'end\n')]
    current = before
    steps = []
    for a, b in edits:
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
    OUT.mkdir(exist_ok=False)
    record = {'schema': 'r54.copy112.complete-function-candidate.v1', 'function': name,
              'before': {**pin(before.encode()), 'whole_utf8': before},
              'after': {**pin(current.encode()), 'whole_utf8': current}, 'steps': steps,
              'complete_original_publisher': {'whole_utf8': donor, **pin(donor.encode()),
                  'tail': tail, 'alpha_mapping': mapping, 'derived_tail': derived},
              'scope': {'copy_kind': 43, 'rank': [5, 64], 'dtype': [0, 4],
                  'whole_cast_graph_result': 2, 'sticky_error_before_after': 0,
                  'whole_ranknmmad_gradient': True, 'gradient_requires_grad': 0,
                  'gradient_binding_count': 1, 'all_prior_query_paths_first': True,
                  'native_executed': False},
              'delta': {'assignments': len(re.findall(r'^  .* = ', current, re.M)) - len(re.findall(r'^  .* = ', before, re.M)),
                        'blocks': len(re.findall(r'^block ', current, re.M)) - len(re.findall(r'^block ', before, re.M))}}
    (OUT / (name + '.hepta')).write_text(current)
    (OUT / 'COMPLETE_FUNCTION_INVERSE.json').write_bytes(enc(record))
    print(json.dumps({'after': pin(current.encode()), 'delta': record['delta']}))


if __name__ == '__main__':
    main()
