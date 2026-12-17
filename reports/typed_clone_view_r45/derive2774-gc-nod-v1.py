#!/usr/bin/env python3
"""Merge the two independently reviewed native fixes into complete2773."""
import ast
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
old_path = HERE / 'compose-clone-view2773-v9.py'
old = old_path.read_bytes()
assert hashlib.sha256(old).hexdigest() == 'a9c1af71b1fd8fbe3cae17790622e5e21874919a95c9d4ec695d15ca4c7364ab'
text = old.decode()
edits = []

def replace(before, after, count=1):
    global text
    assert before != after and text.count(before) == count and after not in text, (before, text.count(before))
    text = text.replace(before, after)
    edits.append(dict(before=before, after=after, count=count))

replace("    'typedclone2696_retained_fill': 'retained_fill_empty',\n", "    'typedclone2696_retained_fill': 'retained_fill_empty',\n    'graph_collect_since': 'gc_collect_ascending',\n")

collector = '''    # Visit older ancestors before newly queued descendants in the initial
    # scan. The complete queue drain and every ownership validator remain.
    derive('graph_collect_since', 'gc_collect_ascending', [
        (b'  v5:u64 = int.sub.wrap(v3,v4)\\n  jump b1(v0,v1,v5)\\n',
         b'  gc_start_above_one:bool = compare.gt(v1,v4)\\n'
         b'  v5:u64 = select(gc_start_above_one,v1,v4)\\n'
         b'  jump b1(v0,v3,v5)\\n'),
        (b'  v9:bool = compare.ge(v8,v7)\\n', b'  v9:bool = compare.lt(v8,v7)\\n'),
        (b'  v119:u64 = int.sub.wrap(v116,v118)\\n', b'  v119:u64 = int.add.wrap(v116,v118)\\n'),
    ])
    drain_start = b'block b19(v121:mutbuf,v124:u64)\\n'
    need(before['graph_collect_since'].split(drain_start, 1)[1] ==
         emitted[PREFIX + 'gc_collect_ascending'].split(drain_start, 1)[1],
         'entire original collector queue drain unchanged')

'''
replace('    replacements, aliases = {}, {}\n', collector + '    replacements, aliases = {}, {}\n')

replace('    # Contiguous clone bases retain the existing exact same-shape clone object,\n',
        '    # Dense nonoverlapping clone bases retain the exact same-shape clone object,\n')
replace("    contiguous = f.call('strided60015_contiguous', s, node)\n    ok = f.op('bool.and', f.op('compare.le', count, f.const(256)),\n              f.op('compare.eq', contiguous, f.const(1)))\n",
        "    dense = f.call('rankn_i64_default_dense', s, node)\n    unique = f.call('rankn_as_strided_vjp_nonoverlap', s, node)\n    layout_ok = f.op('bool.and', f.op('compare.eq', dense, f.const(1)),\n                     f.op('compare.eq', unique, f.const(1)))\n    ok = f.op('bool.and', f.op('compare.le', count, f.const(256)), layout_ok)\n")
replace('    # backward. Scatter arithmetic, input layout restoration and Version bump\n    # remain byte-identical; only leaf accumulation/collection becomes a return.\n',
        '    # backward. Native VJP arithmetic and Version bump remain. A noncontiguous\n    # dense base keeps the contiguous logical output produced by tvjp213; only\n    # an actually contiguous base has its original strides copied to the result.\n')
replace("        (b'{\"function\":\"u1555_rankn_typed_view_vjp_base_contiguous\"}',\n         b'{\"function\":\"strided60015_contiguous\"}'),\n        (b'{\"function\":\"tvjp216_tensor\"}',",
        "        (b'{\"function\":\"u1555_rankn_typed_view_vjp_base_contiguous\"}',\n         b'{\"function\":\"rankn_i64_default_dense\"}'),\n        (b'{\"function\":\"tvjp216_tensor\"}',")

review_path = Path('/workspace/scratch/26f138161a0c/half47-independent2769-layout-review-v1/runtime-whole-inverse.json')
review_raw = review_path.read_bytes()
review = json.loads(review_raw)
assert review['whole_forward_inverse'] and review['changed_functions'] == 2
entry = next(x for x in review['edits'] if x['function'] == 'cloneview2748_view_contribution')
before_branch = next(x + '\n' for x in entry['old'].splitlines() if x.startswith('  branch nonempty_root '))
after_branch = next(x + '\n' for x in entry['new'].splitlines() if x.startswith('  branch nonempty_root '))
start = entry['new'].index('block inspect_base_layout(')
end = entry['new'].index('block relayout(', start)
layout_guard = entry['new'][start:end]
assert before_branch in entry['old'] and after_branch + layout_guard in entry['new']
before = "         b'{\"function\":\"cloneview2748_special_view_vjp\"}'),\n    ])\n"
after = "         b'{\"function\":\"cloneview2748_special_view_vjp\"}'),\n        (" + repr(before_branch.encode()) + ",\n         " + repr((after_branch + layout_guard).encode()) + "),\n    ])\n"
replace(before, after)

replace("need(len(replacements) == len(aliases) == 17 and len(helpers) == 8, 'exact seventeen replacements and eight helpers')", "need(len(replacements) == len(aliases) == 18 and len(helpers) == 8, 'exact eighteen replacements and eight helpers')")
replace("need(len(after) == 2773 and set(after)", "need(len(after) == 2774 and set(after)")
replace("== 2731, 'all2731 untouched whole parent functions identical'", "== 2730, 'all2730 untouched whole parent functions identical'")
replace("schema='heptatorch.typed-clone-view2773.source.v9'", "schema='heptatorch.typed-clone-view2774.source.v10'")
replace('parent_functions=2748,functions=2773,', 'parent_functions=2748,functions=2774,')
replace('unchanged_parent_functions=2731,', 'unchanged_parent_functions=2730,')
replace('contiguous_view_base_limit=256,', "dense_nonoverlapping_view_base_limit=256,initial_gc_scan_ascending=True,\n                  original_queue_drain_unchanged=True,")

inverse = text
for e in reversed(edits):
    assert inverse.count(e['after']) == e['count']
    inverse = inverse.replace(e['after'], e['before'])
assert inverse.encode() == old
ast.parse(text)
target = HERE / 'compose-clone-view2774-v10.py'
assert not target.exists()
target.write_text(text)
pin = lambda x: dict(bytes=len(x), sha256=hashlib.sha256(x).hexdigest())
report = dict(status='PASS_WHOLE2773_COMPOSER_INVERSE_ONLY', before=pin(old), after=pin(text.encode()),
              edits=edits, independent_layout_proposal=pin(review_raw), complete_inverse=True,
              native_executed=False, previous_qualification_transferred=False)
(HERE / 'compose2774-inverse.json').write_text(json.dumps(report, sort_keys=True, indent=2) + '\n')
assert old_path.read_bytes() == old and review_path.read_bytes() == review_raw
print(json.dumps({k: report[k] for k in ('status','before','after','complete_inverse')}, sort_keys=True))
