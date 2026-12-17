"""Literal two-terminal normal clone/view populations and exact finite index sums."""
import itertools
import math

def need(value, message):
    if not value:
        raise AssertionError(message)

def dense(shape):
    out=[];stride=1
    for extent in reversed(shape):
        out.append(stride);stride*=max(extent,1)
    return list(reversed(out))

def addresses(shape,strides,offset):
    return [offset+sum(i*s for i,s in zip(index,strides))
            for index in itertools.product(*(range(extent) for extent in shape))]

def clone_strides(shape,strides):
    count=math.prod(shape)
    need(sorted(addresses(shape,strides,0))==list(range(count)) or
         strides[-2:]==[0,1] or strides[-2:]==[1,0] or strides[-2:]==[3,1],
         'literal finite matrix limits clone layouts to declared dense, slice or repeated rows')
    if sorted(addresses(shape,strides,0))==list(range(count)):
        return list(strides)
    # All non-NOD parents in this matrix are the fixed slice or [1,0]
    # overlap. Their real fixed-Torch defaults remain an independent later gate.
    return dense(shape)

def one(dtype,rank,topology,release):
    shape=[1]*(rank-2)+[2,3]
    nodes=[dict(index=0,kind='leaf',parent=None,shape=shape,strides=dense(shape),
                offset=0,storage_elements=6,root=0,values=[0,1,-1,2,-2,3],map=None)]
    def clone(parent):
        p=nodes[parent];index=len(nodes)
        node=dict(index=index,kind='clone',parent=parent,shape=list(p['shape']),
                  strides=clone_strides(p['shape'],p['strides']),offset=0,
                  storage_elements=math.prod(p['shape']),root=index,
                  values=list(p['values']),map=list(range(math.prod(p['shape']))))
        nodes.append(node);return index
    def view(parent,rows,cols,steps,offset=0):
        p=nodes[parent];index=len(nodes);shape=[1]*(rank-2)+[rows,cols]
        strides=[p['storage_elements']]*(rank-2)+list(steps)
        old=addresses(p['shape'],p['strides'],p['offset'])
        need(len(set(old))==len(old),'view parent is a leaf or nonoverlapping clone')
        inverse={at:i for i,at in enumerate(old)}
        current=addresses(shape,strides,offset)
        need(all(0<=at<p['storage_elements'] and at in inverse for at in current),
             'all original normal as_strided requests are in complete parent Storage')
        mapping=[inverse[at] for at in current]
        nodes.append(dict(index=index,kind='view',parent=parent,shape=shape,
            strides=strides,offset=offset,storage_elements=p['storage_elements'],root=parent,
            values=[p['values'][i] for i in mapping],map=mapping))
        return index
    if topology=='shared-clone':
        c=clone(0);a=view(c,3,2,[1,3]);b=view(c,3,2,[1,0])
        terminals=[clone(a),clone(b)]
    elif topology=='view-then-shared-clone':
        a=view(0,2,2,[3,1],1);c=clone(a);b=view(c,2,2,[1,2])
        terminals=[clone(b),clone(c)]
    elif topology=='shared-view-and-clone-base':
        a=view(0,3,2,[1,3]);c=clone(a);direct=clone(a)
        b=view(c,3,2,[1,3]);terminals=[direct,clone(b)]
    else:
        raise AssertionError('undeclared normal topology')
    seeds=[]
    for branch,terminal in enumerate(terminals):
        count=math.prod(nodes[terminal]['shape'])
        seeds.append([((1,-2,3,-1) if branch==0 else (-1,2,1,-3))[i%4] for i in range(count)])
    contributions=[]
    for terminal,seed in zip(terminals,seeds):
        values={terminal:list(seed)};at=terminal
        while nodes[at]['parent'] is not None:
            parent=nodes[at]['parent'];target=[0]*math.prod(nodes[parent]['shape'])
            for value,where in zip(values[at],nodes[at]['map']):
                target[where]+=value
            values[parent]=target;at=parent
        contributions.append(values)
    order=list(range(len(nodes))) if release=='root-first' else list(reversed(range(len(nodes))))
    need(release in ('root-first','terminal-first') and len(set(terminals))==2,
         'two terminals and exactly declared normal release order')
    need(all(node['parent'] is None or 0<=node['parent']<node['index'] for node in nodes),
         'every declared graph edge points to an older source node')
    return dict(id='branch24-d%d-r%d-%s-%s'%(dtype,rank,topology,release),
        dtype=dtype,rank=rank,topology=topology,release=release,nodes=nodes,
        terminals=terminals,seeds=seeds,contributions=contributions,release_order=order,
        backward_terminal_order=[0,1,0,1],clear_after_backward=1,
        keep_old_gradient_handles_through_all_graph_releases=True,
        independent_exact_integer_model=True,actual_PyTorch_reference_executed=False)

def matrix():
    rows=[one(dtype,rank,topology,release) for dtype in (5,6) for rank in (5,64)
          for topology in ('shared-clone','view-then-shared-clone','shared-view-and-clone-base')
          for release in ('root-first','terminal-first')]
    need(len(rows)==len({row['id'] for row in rows})==24,'exact original branch24 matrix')
    return rows
