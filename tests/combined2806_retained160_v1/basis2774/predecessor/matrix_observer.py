"""Whole typed direct-view/clone Owner decoder with exact public and private edge census."""
import collections
import typed_observer as original
Memory,VALUES,FLAGS=original.Memory,original.VALUES,original.FLAGS

def population(raw,owned,public):
    memory=Memory(raw)
    tensors=memory.population(owned,list(public),include_gradients=True)
    for token,value in tensors.items():
        if value['public_count']!=public.get(token,0):
            raise ValueError('every actual public gradient reference count exactly matches acquired API handles')
    views=[value for value in tensors.values() if value['is_view']]
    if len(views)>1 or any(value['graph_parent_node']!=value['base_node']
            or (value['bound_gradient_node'] and not value['retains_grad']) for value in views):
        raise ValueError('one normal direct leaf view with coherent optional retained-gradient binding')
    # Memory.population above still validates every original descriptor word,
    # pointer, generation, strong edge, bound gradient and complete Owner row.
    return memory,tensors

def state(raw,leaf,view,clones,seeds,held,owned,public):
    memory,_=population(raw,owned,public)
    def snapshot(token):
        return memory.snapshot(token,leaf,require_public=token in public)
    def gradient(token):
        node=memory.node(memory.row(1,token)[6])
        return None if not node[48] else memory.snapshot(memory.node(node[48])[24],leaf,require_public=False)
    return dict(leaf=snapshot(leaf),view=None if view is None else snapshot(view),
        clones=[snapshot(x) for x in clones],seeds=[snapshot(x) for x in seeds],
        leaf_gradient=gradient(leaf),view_gradient=None if view is None else gradient(view),
        clone_gradients=[gradient(x) for x in clones],
        held_gradients=[snapshot(x) for x in held])

def compare(actual,expected,label):
    differences=[];pairs=[]
    def check(name,left,right):
        if left!=right:differences.append(dict(path=label+'.'+name,native=left,torch=right))
    def pair(name,left,right):
        check(name+'.present',left is not None,right is not None)
        if left is None or right is None:return
        pairs.append((name,left,right))
        for key in (*VALUES,'torch_dtype','shares_storage'):
            check(name+'.'+key,left[key],right[key])
        for key in FLAGS:
            check(name+'.identity.'+key,left['identity'][key],right['identity'][key])
    for name in ('leaf','view','leaf_gradient','view_gradient'):pair(name,actual[name],expected[name])
    for name in ('clones','seeds','clone_gradients','held_gradients'):
        check(name+'.count',len(actual[name]),len(expected[name]))
        for index,(left,right) in enumerate(zip(actual[name],expected[name])):pair(name+'.'+str(index),left,right)
    for index,(lname,left,lexpected) in enumerate(pairs):
        for rname,right,rexpected in pairs[index+1:]:
            for key in ('tensor_impl','storage_impl'):
                check(lname+':'+rname+'.same_'+key,left['identity'][key]==right['identity'][key],
                    lexpected['identity'][key]==rexpected['identity'][key])
    check('entire_external_leaf',actual['leaf']['physical_hex'],expected['external_leaf_hex'])
    check('entire_external_seeds',[s['physical_hex'] for s in actual['seeds']],expected['external_seed_hex'])
    return differences
