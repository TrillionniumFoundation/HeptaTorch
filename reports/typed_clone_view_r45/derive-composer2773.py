from pathlib import Path
import hashlib,json,ast
old=Path('compose-clone-view2772-v8.py').read_bytes();assert hashlib.sha256(old).hexdigest()=='ee781fa151bedd11cbef32ddb65da42cb17c7cc27641edd5d89f813849900871'
s=old.decode();edits=[]
def edit(a,b):
 global s
 assert s.count(a)==1 and b not in s,(a,s.count(a));s=s.replace(a,b);edits.append(dict(before=a,after=b,count=1))
edit("    'typed_autograd217_gradient_valid': 'gradient_valid_empty',\n","    'typed_autograd217_gradient_valid': 'gradient_valid_empty',\n    'typedclone2696_retained_fill': 'retained_fill_empty',\n")
anchor="    f = dsl.Function('consume_seed', dsl.args('s', 'seed', 'floor'))\n"
new="""    # A validated empty gradient has no values to copy/add. The old generic
    # copy routine rejects zero available storage before its empty loop.
    # Preserve that routine for every nonempty input and validate all empty
    # input/output/previous descriptors, dtypes and shapes before this no-op.
    f = dsl.Function('retained_fill_empty', dsl.args('s', 'incoming', 'previous', 'output'))
    s, incoming, previous, output = f.start
    p = f.call('dptr', s, incoming)
    count = f.load(s, p, 8)
    f.branch(f.op('compare.eq', count, f.const(0)), 'validate', [s, incoming, previous, output],
             'old', [s, incoming, previous, output])
    s, incoming, previous, output = f.block('old', dsl.args('s', 'incoming', 'previous', 'output'))
    f.ret(f.call(alias('typedclone2696_retained_fill'), s, incoming, previous, output))
    s, incoming, previous, output = f.block('validate', dsl.args('s', 'incoming', 'previous', 'output'))
    inputs = f.call('typed_autograd217_gradient_valid', s, incoming, f.const(0))
    outputs = f.call('typed_autograd217_gradient_valid', s, output, f.const(0))
    shape = f.call('typed_autograd217_shape_equal', s, incoming, output)
    ok = f.op('bool.and', f.op('compare.eq', inputs, f.const(1)),
              f.op('bool.and', f.op('compare.eq', outputs, f.const(1)), f.op('compare.eq', shape, f.const(1))))
    f.branch(ok, 'previous', [s, incoming, previous], 'bad', [s])
    s, incoming, previous = f.block('previous', dsl.args('s', 'incoming', 'previous'))
    f.branch(f.op('compare.eq', previous, f.const(0)), 'one', [], 'previous_valid', [s, incoming, previous])
    s, incoming, previous = f.block('previous_valid', dsl.args('s', 'incoming', 'previous'))
    valid = f.call('typed_autograd217_gradient_valid', s, previous, f.const(0))
    shape = f.call('typed_autograd217_shape_equal', s, incoming, previous)
    ok = f.op('bool.and', f.op('compare.eq', valid, f.const(1)), f.op('compare.eq', shape, f.const(1)))
    f.branch(ok, 'one', [], 'bad', [s])
    dsl.result(f, 'one', 1)
    dsl.error(f, 'bad', 9)
    add(f)

"""
edit(anchor,new+anchor)
edit("len(aliases) == 16 and len(helpers) == 8, 'exact sixteen replacements and eight helpers'","len(aliases) == 17 and len(helpers) == 8, 'exact seventeen replacements and eight helpers'")
edit("len(after) == 2772","len(after) == 2773")
edit("== 2732, 'all2732 untouched whole parent functions identical'","== 2731, 'all2731 untouched whole parent functions identical'")
edit("heptatorch.typed-clone-view2772.source.v8","heptatorch.typed-clone-view2773.source.v9")
edit("parent_functions=2748,functions=2772","parent_functions=2748,functions=2773")
edit("unchanged_parent_functions=2732","unchanged_parent_functions=2731")
inverse=s
for e in reversed(edits):assert inverse.count(e['after'])==1;inverse=inverse.replace(e['after'],e['before'])
assert inverse.encode()==old;ast.parse(s);compile(s,'compose-clone-view2773-v9.py','exec')
Path('compose-clone-view2773-v9.py').write_text(s)
pin=lambda b:dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
r=dict(status='PASS_COMPLETE_COMPOSER_INVERSE_SOURCE_ONLY',before=pin(old),after=pin(s.encode()),edits=edits,complete_original_inverse=True,actual_empty_no_retain_and_clone_retain_diagnostics_passed=True,actual_empty_view_retain_failed9_in_predecessor=True)
Path('compose2773-inverse.json').write_text(json.dumps(r,sort_keys=True,indent=2)+'\n');print(json.dumps({k:v for k,v in r.items() if k!='edits'}))

