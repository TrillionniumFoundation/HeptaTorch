"""Frozen public select_scatter60006 F32 recipes; independent byte-coordinate model.
Output Version0/non-view is a candidate expectation pending the locked Torch run.
Valid unsupported inputs are marked coverage refusals, never official errors.
"""
import hashlib,itertools,json,math,struct
WIRE=60006
MAX=(1<<63)-1
MIN=-(1<<63)
DTYPES={0:(4,'torch.float32'),1:(1,'torch.bool'),2:(8,'torch.int64'),4:(8,'torch.float64'),5:(2,'torch.float16'),6:(2,'torch.bfloat16')}
FIELDS=('dtype','shape','strides','offset','numel','width','storage_bytes','physical_hex','logical_hex','version','is_view','requires_grad','is_leaf','grad_fn','has_grad','device','layout')
RELEASE_ORDERS=('base_src_output','output_base_src')
CONTROL_RELEASE_ORDERS=('base_src','src_base')
def digest(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()
def canonical(shape):
    result=[0]*len(shape);stride=1
    for i in range(len(shape)-1,-1,-1):
        result[i]=stride;stride*=max(shape[i],1)
    return result
def coordinates(shape):
    return itertools.product(*(range(n) for n in shape)) if math.prod(shape) else iter(())
def data(dtype,count,seed=0):
    if dtype==0:
        bits=(0x80000000,0x00000000,0x00000001,0x80000001,0x3f800000,0xbf800000,0x3fa00000,0xc0600000,0x00800000,0x7f7fffff,0x40800000)
        return b''.join(struct.pack('<I',bits[(i+seed)%len(bits)]) for i in range(count))
    if dtype==1:return bytes((i+seed)%2 for i in range(count))
    if dtype==4:return b''.join(struct.pack('<d',(-3.5,0.,1.25,2.)[(i+seed)%4]) for i in range(count))
    raise AssertionError('only explicit finite input dtypes')
def tensor(shape,strides=None,offset=0,*,dtype=0,storage=None,seed=0):
    shape=list(shape);strides=canonical(shape) if strides is None else list(strides)
    extent=offset+1+sum((n-1)*s for n,s in zip(shape,strides)) if math.prod(shape) else 0
    storage=extent if storage is None else storage
    assert len(shape)==len(strides) and all(n>=0 for n in shape) and all(s>=0 for s in strides)
    assert not math.prod(shape) or storage>=extent
    return dict(dtype=dtype,shape=shape,strides=strides,offset=offset,storage_elements=storage,physical_hex=data(dtype,storage,seed).hex(),is_view=False)
def logical(row):
    width=DTYPES[row['dtype']][0];raw=bytes.fromhex(row['physical_hex']);result=bytearray()
    for coords in coordinates(row['shape']):
        start=(row['offset']+sum(a*b for a,b in zip(coords,row['strides'])))*width
        assert 0<=start<=len(raw)-width
        result+=raw[start:start+width]
    return result.hex()
def snapshot(row,version):
    width,name=DTYPES[row['dtype']]
    return dict(dtype=name,shape=list(row['shape']),strides=list(row['strides']),offset=row['offset'],
        numel=math.prod(row['shape']),width=width,storage_bytes=len(bytes.fromhex(row['physical_hex'])),
        physical_hex=row['physical_hex'],logical_hex=logical(row),version=version,is_view=row.get('is_view',False),
        requires_grad=False,is_leaf=True,grad_fn=None,has_grad=False,device='cpu',layout='torch.strided')
def zeroed(row):
    result=dict(row);raw=bytearray.fromhex(row['physical_hex']);width=DTYPES[row['dtype']][0]
    for coords in coordinates(row['shape']):
        start=(row['offset']+sum(a*b for a,b in zip(coords,row['strides'])))*width
        raw[start:start+width]=bytes(width)
    result['physical_hex']=raw.hex()
    return result
def source_row(sample):
    if sample['src_kind']=='independent':return dict(sample['src'])
    base=sample['base'];axis=sample['dim']%len(base['shape']);index=sample['source_index']%base['shape'][axis]
    return dict(dtype=base['dtype'],shape=base['shape'][:axis]+base['shape'][axis+1:],
        strides=base['strides'][:axis]+base['strides'][axis+1:],offset=base['offset']+index*base['strides'][axis],
        storage_elements=base['storage_elements'],physical_hex=base['physical_hex'],is_view=True)
def expected_output(sample):
    base=sample['base'];src=source_row(sample);rank=len(base['shape']);axis=sample['dim']%rank;index=sample['index']%base['shape'][axis]
    assert base['dtype']==src['dtype']==0 and base['strides']==canonical(base['shape'])
    assert src['shape']==base['shape'][:axis]+base['shape'][axis+1:]
    assert base['offset']==0 and base['storage_elements']==math.prod(base['shape'])
    width=4;raw=bytes.fromhex(src['physical_hex']);result=bytearray.fromhex(base['physical_hex'])
    for coords in coordinates(src['shape']):
        source=(src['offset']+sum(a*b for a,b in zip(coords,src['strides'])))*width
        dest=list(coords);dest.insert(axis,index)
        at=sum(a*b for a,b in zip(dest,base['strides']))*width
        assert 0<=source<=len(raw)-width and 0<=at<=len(result)-width
        result[at:at+width]=raw[source:source+width]
    return dict(dtype=0,shape=list(base['shape']),strides=canonical(base['shape']),offset=0,
        storage_elements=math.prod(base['shape']),physical_hex=result.hex(),is_view=False)
def after_source_zero(sample):
    base=dict(sample['base']);src=zeroed(source_row(sample))
    if sample['src_kind']=='shared_select':
        base['physical_hex']=src['physical_hex']
        return {'base':snapshot(base,1),'src':snapshot(src,1)}
    return {'base':snapshot(base,0),'src':snapshot(src,1)}
def cases():
    rows=[]
    def independent(name,shape,dim,index,srcshape,strides=None,offset=0):
        rows.append(dict(id=name,base=tensor(shape,seed=0),src_kind='independent',
            src=tensor(srcshape,strides,offset,seed=5),dim=dim,index=index))
    def shared(name,shape,dim,index,source_index):
        rows.append(dict(id=name,base=tensor(shape,seed=2),src_kind='shared_select',
            source_index=source_index,dim=dim,index=index))
    independent('rank1-scalar-positive',[4],0,2,[],[],1)
    independent('rank1-scalar-negative',[4],-1,-4,[],[],2)
    independent('rank2-row-contiguous',[3,4],0,1,[4])
    independent('rank2-column-gapped',[3,4],1,-1,[3],[2],1)
    independent('rank3-transposed-source',[2,3,4],1,1,[2,4],[1,2],2)
    independent('rank3-zero-source',[2,3,4],-2,-2,[2,4],[0,0],3)
    independent('rank3-partial-zero-source',[2,3,4],0,1,[3,4],[0,1],1)
    independent('rank5-gapped-singletons',[2,1,3,1,2],2,-1,[2,1,1,2],[6,0,0,2],1)
    shared('shared-row-different-index',[3,4],0,2,0)
    shared('shared-row-same-index',[3,4],0,1,1)
    shared('shared-middle-plane',[2,3,2],1,2,0)
    shared('shared-scalar',[4],0,0,3)
    independent('nonselected-middle-empty',[2,0,3],0,1,[0,3],offset=19)
    independent('nonselected-leading-empty',[0,3],1,2,[0],offset=19)
    shared('shared-empty',[2,0,3],0,1,0)
    independent('rank64-unit-extent',[1]*64,63,0,[1]*63,offset=2)
    independent('rank8-last-axis',[2,1,2,1,1,1,1,3],7,-1,[2,1,2,1,1,1,1],[1,0,2,0,0,0,0],1)
    independent('negative-first-axis',[4,3],-2,-1,[3],[1],1)
    independent('larger-gapped-source',[17,19],1,0,[17],[3],2)
    independent('rank3-hole-source',[2,3,4],0,0,[3,4],[9,2],5)
    assert len(rows)==20 and len({r['id'] for r in rows})==20
    for sample in rows:expected_output(sample)
    return rows
def refusals(sample):
    rank=len(sample['base']['shape']);size=sample['base']['shape'][sample['dim']%rank]
    return [dict(name='dim-positive-bound',dim=rank,index=sample['index'],src_role='src',status=2),
        dict(name='dim-negative-bound',dim=-rank-1,index=sample['index'],src_role='src',status=2),
        dict(name='dim-signed-min',dim=MIN,index=sample['index'],src_role='src',status=2),
        dict(name='dim-signed-max',dim=MAX,index=sample['index'],src_role='src',status=2),
        dict(name='index-positive-bound',dim=sample['dim'],index=size,src_role='src',status=2),
        dict(name='index-negative-bound',dim=sample['dim'],index=-size-1,src_role='src',status=2),
        dict(name='index-signed-min',dim=sample['dim'],index=MIN,src_role='src',status=2),
        dict(name='index-signed-max',dim=sample['dim'],index=MAX,src_role='src',status=2),
        dict(name='source-rank-mismatch',dim=sample['dim'],index=sample['index'],src_role='base',status=2)]
def controls():
    rows=[]
    def add(name,base,src,dim,index,status,kind):
        rows.append(dict(id=name,base=base,src=src,src_kind='independent',dim=dim,index=index,status=status,category=kind))
    add('selected-axis-empty',tensor([0,3]),tensor([3],seed=3),0,0,2,'public-argument-error')
    add('base-noncanonical',tensor([2,3],[1,2]),tensor([3],seed=3),0,0,7,'valid-input-outside-candidate-domain')
    add('base-offset',tensor([2,3],offset=1),tensor([3],seed=3),0,0,7,'valid-input-outside-candidate-domain')
    add('base-surplus-storage',tensor([2,3],storage=8),tensor([3],seed=3),0,0,7,'valid-input-outside-candidate-domain')
    add('bool-current-domain',tensor([2,3],dtype=1),tensor([3],dtype=1),0,0,7,'valid-input-outside-candidate-domain')
    add('mixed-dtype-current-domain',tensor([2,3]),tensor([3],dtype=4),0,0,7,'outside-candidate-dtype-domain')
    add('rank0-base',tensor([]),tensor([]),0,0,2,'public-argument-error')
    add('no-singleton-broadcast',tensor([2,3]),tensor([1]),0,0,2,'public-argument-error')
    add('no-scalar-broadcast',tensor([2,3]),tensor([]),0,0,2,'public-argument-error')
    assert len(rows)==9 and len({r['id'] for r in rows})==9
    return rows
def counts(sample,control=False):
    if control:return dict(frames=10,owners=14,snapshots=4,fields=68,relations=2,relation_values=8,refusals=1,late_rollback=1,stale_refusals=2)
    n=len(refusals(sample))
    return dict(frames=15+n,owners=19+2*n,snapshots=15,fields=255,relations=22,relation_values=88,refusals=n,late_rollback=1,stale_refusals=3)
def plan():
    return dict(schema='heptatorch.select-scatter60006.f32-public-plan.v1',cases=cases(),controls=controls(),
        release_orders=list(RELEASE_ORDERS),control_release_orders=list(CONTROL_RELEASE_ORDERS),
        native_success_recipes=20,native_success_lifecycles=40,separate_control_recipes=9,separate_control_lifecycles=18,
        official_reference=None,output_version_and_is_view_expectations='candidate-until-locked-official-observation',
        private_descriptor_or_fault_injection=False)
