"""One exact original F64 AD factory slot, checked only as native structure."""
import struct
def f64_factory_leaf(n,row,source,result,generator,factory_packet):
    from half_logical.native import Memory,BASE,MASK
    from typed_relu.cases import raw_input
    spec=row['spec']['input']
    n.check('only original F64 control recipe',[row['index'],spec['dtype'],spec['shape'],spec['strides']],[404,4,[2],None])
    original,source_node=n.tensor(source);rectified,result_node=n.tensor(result)
    rng=n.one(63,generator)['payload'];n.check('complete original RNG extent',len(rng),5056)
    def tables(memory):
        result=[]
        for kind in range(1,9):
            table={}
            for slot in range(memory.slots):
                at=BASE+128+((kind-1)*memory.slots+slot)*64
                row=struct.unpack_from('<8Q',memory.raw,at)
                if row[1]:table[(row[0]<<32)|(kind<<24)|(slot+1)]=row
            result.append(table)
        return result
    request=factory_packet(n,spec,requires=True)
    status,records,before,after=n.issue(request)
    n.check('F64 native leaf acceptance status',status,0)
    n.check('F64 native leaf exact response',[r['opcode'] for r in records],[97])
    leaf=records[0]['value'];actual,node=n.tensor(leaf)
    n.check('literal native F64 factory bits',actual['logical'],raw_input(spec))
    n.check('literal native F64 leaf metadata',actual,dict(original,requires_grad=True))
    n.check('independent leaf Tensor Storage Version',
        [leaf not in (source,result),node[27] not in (source_node[27],result_node[27]),node[28] not in (source_node[28],result_node[28])],[True]*3)
    n.check('leaf has no history gradient or view edges',[node[i] for i in (5,6,7,26,45,48,49,51,75,80,81,82,83)],[0]*13)
    pre,post=Memory(before['bytes']),Memory(after['bytes']);old_tables,new_tables=tables(pre),tables(post)
    n.check('only fresh Tensor Storage Version objects',[b-a for a,b in zip(pre.live_counts(),post.live_counts())],[1,1,1,0,0,0,0,0])
    added=(leaf,node[27],node[28])
    for kind in range(8):
        wanted=set(old_tables[kind])|({added[kind]} if kind<3 else set())
        n.check('complete live table membership '+str(kind+1),set(new_tables[kind]),wanted)
        n.check('all preexisting live object words '+str(kind+1),{k:new_tables[kind][k] for k in old_tables[kind]},old_tables[kind])
    n.check('factory preserves all84 source and result words',[post.node(source),post.node(result)],[source_node,result_node])
    index=post.row(1,leaf)[6];n.one(41,leaf);released=Memory(n.s.owner()['bytes'])
    n.check('released leaf restores all eight live tables',tables(released),old_tables)
    n.check('released leaf preserves all84 original source and result words',[released.node(source),released.node(result)],[source_node,result_node])
    address=released.q(4096+(index>>8)*8);n.check('retained relative descriptor page',address>>63,1)
    at=released.start+(address&(MASK>>1))+(index&255)*672
    n.check('released leaf descriptor is not live',struct.unpack_from('<84Q',released.raw,at)[38],0)
    n.check('exactly one constructor incarnation',released.q(120),pre.q(120)+1)
    n.check('original tensors survive leaf release',[n.tensor(source)[0],n.tensor(result)[0]],[original,rectified])
    n.check('complete RNG unchanged',n.one(63,generator)['payload'],rng)
    n.check('full native owner audit after leaf release',n.one(53)['value'],1)
