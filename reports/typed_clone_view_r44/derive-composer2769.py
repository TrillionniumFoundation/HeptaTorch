from pathlib import Path
import json,hashlib,ast
old=Path('compose-clone-view2768-v5.py').read_bytes();assert hashlib.sha256(old).hexdigest()=='4ca19d7ca21b6748d5d3a4a9f118954b0ed0d956181a034f7f92142bd86a1f63'
s=old.decode();edits=[]
def edit(a,b):
 global s
 assert s.count(a)==1 and b not in s,(a,s.count(a));s=s.replace(a,b);edits.append(dict(before=a,after=b,count=1))
anchor="    f = dsl.Function('chain_backward', dsl.args('s', 'node', 'seed'))\n"
helper="""    # Only an intermediate allocated within this exact command may lose its
    # temporary public reference. The caller has already copied all its values;
    # external seeds and bound retained gradients are never consumed.
    f = dsl.Function('consume_seed', dsl.args('s', 'seed', 'floor'))
    s, seed, floor = f.start
    f.branch(f.op('compare.lt', seed, floor), 'one', [], 'owned', [s, seed, floor])
    s, seed, floor = f.block('owned', dsl.args('s', 'seed', 'floor'))
    valid = f.call('typed_autograd217_gradient_valid', s, seed, f.const(0))
    f.branch(f.op('compare.eq', valid, f.const(1)), 'unbound', [s, seed], 'corrupt', [s])
    s, seed = f.block('unbound', dsl.args('s', 'seed'))
    p = f.call('dptr', s, seed)
    public, saved, held = f.load(s, p, 200), f.load(s, p, 400), f.load(s, p, 208)
    ok = f.op('bool.and', f.op('compare.eq', public, f.const(1)),
              f.op('bool.and', f.op('compare.eq', saved, f.const(0)),
                   f.op('compare.eq', held, f.const(0))))
    f.branch(ok, 'release', [s, p], 'corrupt', [s])
    s, p = f.block('release', dsl.args('s', 'p'))
    f.store(s, p, 200, f.const(0))
    f.ret(f.const(1))
    dsl.result(f, 'one', 1)
    dsl.error(f, 'corrupt', 9)
    add(f)

"""
edit(anchor,helper+anchor)
a="    f.branch(f.op('compare.ne', contribution, f.const(0)), 'parent', [s, node, contribution, floor], 'zero', [])\n"
b="""    f.branch(f.op('compare.ne', contribution, f.const(0)), 'consume_view_seed',
             [s, node, seed, contribution, floor], 'zero', [])
    s, node, seed, contribution, floor = f.block('consume_view_seed', dsl.args('s', 'node', 'seed', 'contribution', 'floor'))
    consumed = f.own('consume_seed', s, seed, floor)
    f.branch(f.op('compare.eq', consumed, f.const(1)), 'parent', [s, node, contribution, floor], 'zero', [])
"""
edit(a,b)
a="    f.branch(f.op('compare.ne', contribution, f.const(0)), 'accumulate', [s, node, contribution, floor], 'zero', [])\n"
b="""    f.branch(f.op('compare.ne', contribution, f.const(0)), 'consume_leaf_seed',
             [s, node, seed, contribution, floor], 'zero', [])
    s, node, seed, contribution, floor = f.block('consume_leaf_seed', dsl.args('s', 'node', 'seed', 'contribution', 'floor'))
    consumed = f.own('consume_seed', s, seed, floor)
    f.branch(f.op('compare.eq', consumed, f.const(1)), 'accumulate', [s, node, contribution, floor], 'zero', [])
"""
edit(a,b)
edit("len(aliases) == 15 and len(helpers) == 5, 'exact fifteen replacements and five helpers'","len(aliases) == 15 and len(helpers) == 6, 'exact fifteen replacements and six helpers'")
edit("len(after) == 2768","len(after) == 2769")
edit("heptatorch.typed-clone-view2768.source.v5","heptatorch.typed-clone-view2769.source.v6")
edit("parent_functions=2748,functions=2768","parent_functions=2748,functions=2769")
inverse=s
for e in reversed(edits):assert inverse.count(e['after'])==1;inverse=inverse.replace(e['after'],e['before'])
assert inverse.encode()==old;ast.parse(s);compile(s,'compose-clone-view2769-v6.py','exec')
Path('compose-clone-view2769-v6.py').write_text(s)
pin=lambda b:dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
proof=dict(status='PASS_COMPLETE_COMPOSER_INVERSE_SOURCE_ONLY',before=pin(old),after=pin(s.encode()),edits=edits,complete_original_inverse=True,prior_numeric_2768_leaked_scratch_record_preserved=True)
Path('compose2769-inverse.json').write_text(json.dumps(proof,sort_keys=True,indent=2)+'\n');print(json.dumps({k:v for k,v in proof.items() if k!='edits'}))

