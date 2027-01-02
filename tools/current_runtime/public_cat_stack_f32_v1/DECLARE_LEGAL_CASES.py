#!/usr/bin/env python3
"""Fixed ordinary F32 join inputs; no model/reference execution."""
import math, struct

def contiguous(shape):
    stride, out = 1, []
    for n in reversed(shape):
        out.append(stride)
        stride *= max(n, 1)
    return list(reversed(out))

def leaf(shape, strides=None, offset=0, grad=True, salt=0, views=None, words=None):
    strides = contiguous(shape) if strides is None else list(strides)
    count = math.prod(shape)
    elements = offset + 1 + sum((n-1)*s for n, s in zip(shape, strides)) if count else offset
    if words is None:
        words = [struct.unpack('<I', struct.pack('<f', ((i+salt)%17-8)*0.125))[0]
                 for i in range(elements)]
    assert len(words) == elements, 'literal physical extent'
    return dict(shape=list(shape), strides=strides, storage_offset=offset,
                storage_bits=words, requires_grad=grad, views=views or [])

def cases():
    rows = []
    def add(name, op, dim, leaves, operands=None, backward=True, no_grad=False):
        rows.append(dict(case=len(rows), name=name, operation=op, dim=dim,
                         leaves=leaves, operands=operands if operands is not None else list(range(len(leaves))),
                         backward=backward, no_grad=no_grad,
                         seed_rule='dyadic (flat index modulo 7 minus 3) divided by 4'))
    add('cat-rank1', 'cat', 0, [leaf([2]), leaf([3], salt=3)])
    add('cat-rank2-outer', 'cat', 0, [leaf([2,3]), leaf([1,3], salt=2)])
    add('cat-rank2-inner-negative', 'cat', -1, [leaf([2,2]), leaf([2,3], salt=1)])
    add('cat-rank3-middle', 'cat', 1, [leaf([2,1,2]), leaf([2,2,2], salt=3)])
    add('cat-rank4-negative', 'cat', -2, [leaf([1,2,1,2]), leaf([1,2,2,2], salt=4)])
    add('cat-gapped', 'cat', 1, [leaf([2,2],[7,2],1), leaf([2,3],[10,3],2,salt=2)])
    add('cat-transposed-leaves', 'cat', 0, [leaf([2,3],[1,2]), leaf([1,3],[1,1],salt=4)])
    add('cat-broadcast-leaf', 'cat', 0, [leaf([2,2,2],[0,2,1]), leaf([1,2,2],salt=3)])
    add('cat-repeat-input', 'cat', 1, [leaf([2,2])], [0,0,0])
    add('cat-empty1d-first', 'cat', 1, [leaf([0]), leaf([2,2])])
    add('cat-empty1d-middle', 'concat', -1, [leaf([2,1]), leaf([0]), leaf([2,2],salt=3)])
    add('cat-all-empty1d', 'concatenate', -1, [leaf([0]), leaf([0])])
    add('cat-empty-outer', 'cat', 0, [leaf([0,3]), leaf([2,3])])
    add('cat-zero-result', 'cat', 1, [leaf([2,0]), leaf([2,0])])
    add('cat-channels-last', 'cat', 1, [leaf([1,2,2,3],[12,1,6,2]), leaf([1,1,2,3],[6,1,3,1],salt=3)])
    add('cat-mixed-layout', 'cat', 1, [leaf([1,2,2,3],[12,1,6,2]), leaf([1,1,2,3],salt=3)])
    add('cat-single-copy', 'cat', 0, [leaf([2,3])])
    add('cat-no-grad', 'cat', 0, [leaf([2]),leaf([2],salt=2)], backward=False,no_grad=True)
    add('stack-scalars-zero', 'stack', 0, [leaf([]),leaf([],salt=3)])
    add('stack-scalars-negative', 'stack', -1, [leaf([]),leaf([],salt=4)])
    add('stack-rank1-leading', 'stack', 0, [leaf([3]),leaf([3],salt=3)])
    add('stack-rank1-trailing', 'stack', -1, [leaf([3]),leaf([3],salt=3)])
    add('stack-rank2-middle', 'stack', 1, [leaf([2,3]),leaf([2,3],salt=3)])
    add('stack-rank3-last', 'stack', -1, [leaf([2,2,3]),leaf([2,2,3],salt=3)])
    add('stack-gapped', 'stack', -3, [leaf([2,3],[9,2],1),leaf([2,3],[10,3],2,salt=3)])
    add('stack-repeat-input', 'stack', 1, [leaf([2,2])], [0,0,0])
    add('stack-empty', 'stack', 1, [leaf([0,2]),leaf([0,2])])
    add('stack-rank3-channels-layout', 'stack', 3, [leaf([2,2,3],[1,6,2]),leaf([2,2,3],[1,6,2],salt=3)])
    add('cat-view-gradient', 'cat', 1, [leaf([3,2],views=[['transpose',0,1]]),leaf([2,3],salt=3)])
    add('stack-view-gradient', 'stack', 0, [leaf([2,4],views=[['narrow',1,1,2]]),leaf([2,2],salt=3)])
    add('cat-copy-special-bits', 'cat', 0, [leaf([4],grad=False,words=[0,2147483648,2139095040,2143289345]),leaf([4],grad=False,words=[4286578688,4290847555,1,8388607])],backward=False)
    add('stack-one', 'stack', -1, [leaf([2,2])])
    assert len(rows)==32, 'fixed complete legal cases'
    return rows
