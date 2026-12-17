#!/usr/bin/env python3
"""Preserve typed special-view reductions while mapping NOD bases logically."""
import ast
import hashlib
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parent
old=(ROOT/'compose-clone-view2774-v11.py').read_bytes()
assert hashlib.sha256(old).hexdigest()=='ffec998474f6eb06138d610cbe5ffd42b6bc1464750c26bdb05058e09d93c1b5'
source=old.decode()
start=source.index("    f = dsl.Function('special_view_vjp',")
end=source.index('\n    add(f)',start)+len('\n    add(f)')
original=source[start:end]
new=original
edits=[]

def change(before,after):
    global new
    assert new.count(before)==1 and after not in new
    new=new.replace(before,after,1)
    edits.append(dict(before=before,after=after,count=1))

change("        f.call('strided60015_contiguous', s, base),\n",
       "        f.call('rankn_i64_default_dense', s, base),\n        f.call('rankn_as_strided_vjp_nonoverlap', s, base),\n")
old_branch="    f.branch(f.op('bool.and', fits, aligned), 'sum', [s, seed, result, relative], 'bad', [s])\n"
new_branch="""    # The result is a fresh contiguous logical gradient. The base may be a
    # preserved transposed clone, so its selected physical address must first
    # be inverted through the complete validated, bounded NOD layout.
    f.branch(f.op('bool.and', fits, aligned), 'map',
             [s, base, seed, result, view_data, base_count, f.const(0)], 'bad', [s])
    s, base, seed, result, target, count, index = f.block('map',
        dsl.args('s', 'base', 'seed', 'result', 'target', 'count', 'index'))
    f.branch(f.op('compare.lt', index, count), 'address',
             [s, base, seed, result, target, count, index], 'bad', [s])
    s, base, seed, result, target, count, index = f.block('address',
        dsl.args('s', 'base', 'seed', 'result', 'target', 'count', 'index'))
    address = f.call('u1524_rankn_fill_address', s, base, index)
    error = f.call('getw', s, f.const(0))
    f.branch(f.op('compare.eq', error, f.const(0)), 'match',
             [s, base, seed, result, target, count, index, address], 'zero', [])
    s, base, seed, result, target, count, index, address = f.block('match',
        dsl.args('s', 'base', 'seed', 'result', 'target', 'count', 'index', 'address'))
    f.branch(f.op('compare.eq', address, target), 'sum',
             [s, seed, result, f.op('int.mul.wrap', index, f.const(2))], 'map',
             [s, base, seed, result, target, count, f.op('int.add.wrap', index, f.const(1))])
"""
change(old_branch,new_branch)
inverse=new
for edit in reversed(edits):
    assert inverse.count(edit['after'])==edit['count']
    inverse=inverse.replace(edit['after'],edit['before'])
assert inverse==original
assert original[original.index("    s, seed, result, relative = f.block('sum',"):]==new[new.index("    s, seed, result, relative = f.block('sum',"):]
assert original.count("f.call('typed_vjp215_sum_pair'")==new.count("f.call('typed_vjp215_sum_pair'")==3
source=source.replace(original,new,1)
meta_before="schema='heptatorch.typed-clone-view2774.source.v11'"
meta_after="schema='heptatorch.typed-clone-view2774.source.v12'"
assert source.count(meta_before)==1 and meta_after not in source
source=source.replace(meta_before,meta_after,1)
flag_before='original_queue_drain_unchanged=True,typed_leaf_view_ordered_release=True,'
flag_after=flag_before+'special_vjp_dense_base_logical_index=True,'
assert source.count(flag_before)==1
source=source.replace(flag_before,flag_after,1)
recovered=source.replace(flag_after,flag_before,1).replace(meta_after,meta_before,1).replace(new,original,1)
assert recovered.encode()==old
ast.parse(source)
output=ROOT/'compose-clone-view2774-v12.py'
assert not output.exists()
output.write_text(source)
pin=lambda raw:dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
report=dict(status='PASS_COMPLETE_V11_COMPOSER_INVERSE_ONLY',before=pin(old),after=pin(source.encode()),
    scoped_function='special_view_vjp',edits=edits,complete_inverse=True,
    original_sum_and_store_blocks_byte_identical=True,reverse_axis_typed_pair_reductions_unchanged=True,
    physical_address_inverted_by_existing_checked_rankn_address_helper=True,
    base_validation_requires_dense_nonoverlapping_layout=True,native_executed=False)
(ROOT/'compose2774-v12-inverse.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
print(json.dumps({k:report[k] for k in ('status','before','after','complete_inverse')},sort_keys=True))
