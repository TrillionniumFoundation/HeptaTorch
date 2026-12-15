"""Six-dtype public select_scatter recipes with an independent byte-coordinate model.
The original20 F32 recipes and eight still-relevant controls remain exact.
Version/non-view and raw Bool/NaN equivalence remain pending locked Torch observation.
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
    if dtype==2:
        values=(-(1<<63),(1<<63)-1,-1,0,1,-9,1234567890123456)
        return b''.join(struct.pack('<q',values[(i+seed)%len(values)]) for i in range(count))
    if dtype in (5,6):
        values=(0x8000,0,1,0x8001,0x3c00,0xbc00,0x0400,0x7bff) if dtype==5 else (0x8000,0,1,0x8001,0x3f80,0xbf80,0x0080,0x7f7f)
        return b''.join(struct.pack('<H',values[(i+seed)%len(values)]) for i in range(count))
    raise AssertionError('only exact six public dtype codes')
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
    assert base['dtype']==src['dtype'] and base['dtype'] in DTYPES and base['strides']==canonical(base['shape'])
    assert src['shape']==base['shape'][:axis]+base['shape'][axis+1:]
    assert base['offset']==0 and base['storage_elements']==math.prod(base['shape'])
    width=DTYPES[base['dtype']][0];raw=bytes.fromhex(src['physical_hex']);result=bytearray.fromhex(base['physical_hex'])
    for coords in coordinates(src['shape']):
        source=(src['offset']+sum(a*b for a,b in zip(coords,src['strides'])))*width
        dest=list(coords);dest.insert(axis,index)
        at=sum(a*b for a,b in zip(dest,base['strides']))*width
        assert 0<=source<=len(raw)-width and 0<=at<=len(result)-width
        value=raw[source:source+width]
        result[at:at+width]=bytes([int(value[0]!=0)]) if base['dtype']==1 else value
    return dict(dtype=base['dtype'],shape=list(base['shape']),strides=canonical(base['shape']),offset=0,
        storage_elements=math.prod(base['shape']),physical_hex=result.hex(),is_view=False)
def after_source_zero(sample):
    base=dict(sample['base']);src=zeroed(source_row(sample))
    if sample['src_kind']=='shared_select':
        base['physical_hex']=src['physical_hex']
        return {'base':snapshot(base,1),'src':snapshot(src,1)}
    return {'base':snapshot(base,0),'src':snapshot(src,1)}
def f32_cases():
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

def converted_tensor(row,dtype,seed):
    return tensor(row['shape'],row['strides'],row['offset'],dtype=dtype,storage=row['storage_elements'],seed=seed)
def raw_boundary_data(dtype,count,seed=0):
    patterns={
        0:(0x80000000,0,0x7fc00042,0xffc01234,0x7f800001,1,0x80000001,0x3f800000),
        1:(0,2,255,1,128,0,3,1),
        4:(0x8000000000000000,0,0x7ff8000000000042,0xfff8000000001234,0x7ff0000000000001,1,0x8000000000000001,0x3ff0000000000000),
        5:(0x8000,0,0x7e55,0xfe21,0x7c01,1,0x8001,0x3c00),
        6:(0x8000,0,0x7fc1,0xffd5,0x7f81,1,0x8001,0x3f80)}
    values=patterns[dtype];width=DTYPES[dtype][0]
    return b''.join(values[(i+seed)%len(values)].to_bytes(width,'little') for i in range(count))
def cases():
    frozen=f32_cases();rows=json.loads(json.dumps(frozen))
    for dtype in (1,2,4,5,6):
        for original in frozen:
            sample=json.loads(json.dumps(original));sample['id']=f'dtype{dtype}-'+sample['id']
            sample['base']=converted_tensor(sample['base'],dtype,2 if sample['src_kind']=='shared_select' else 0)
            if sample['src_kind']=='independent':sample['src']=converted_tensor(sample['src'],dtype,5)
            rows.append(sample)
    for dtype in (0,4,5,6):
        for geometry in ('row','strided'):
            base=tensor([3,4] if geometry=='row' else [2,3,4],dtype=dtype)
            src=tensor([4] if geometry=='row' else [2,4],None if geometry=='row' else [1,2],0 if geometry=='row' else 2,dtype=dtype)
            base['physical_hex']=raw_boundary_data(dtype,base['storage_elements']).hex()
            src['physical_hex']=raw_boundary_data(dtype,src['storage_elements'],2).hex()
            rows.append(dict(id=f'dtype{dtype}-raw-nan-signedzero-'+geometry,base=base,src=src,src_kind='independent',
                dim=0 if geometry=='row' else 1,index=1,raw_byte_probe=True,official_equivalence=None))
    base=tensor([3,4],dtype=1);base['physical_hex']=raw_boundary_data(1,12).hex()
    src=tensor([4],dtype=1);src['physical_hex']=bytes([255,0,2,1]).hex()
    rows.append(dict(id='dtype1-raw02ff-independent',base=base,src=src,src_kind='independent',dim=0,index=2,
        raw_byte_probe=True,official_equivalence=None))
    rows.append(dict(id='dtype1-raw02ff-shared',base=json.loads(json.dumps(base)),src_kind='shared_select',
        source_index=0,dim=0,index=2,raw_byte_probe=True,official_equivalence=None))
    assert rows[:20]==frozen and len(rows)==130 and len({r['id'] for r in rows})==130
    for row in rows:expected_output(row)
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
def f32_controls():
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

def controls():
    frozen=[r for r in f32_controls() if r['id']!='bool-current-domain']
    assert len(frozen)==8
    rows=json.loads(json.dumps(frozen))
    for dtype in (1,2,4,5,6):
        for original in frozen:
            sample=json.loads(json.dumps(original));sample['id']=f'dtype{dtype}-'+sample['id']
            sample['base']=converted_tensor(sample['base'],dtype,0)
            target=0 if original['id']=='mixed-dtype-current-domain' else dtype
            sample['src']=converted_tensor(sample['src'],target,3)
            rows.append(sample)
    assert rows[:8]==frozen and len(rows)==48 and len({r['id'] for r in rows})==48
    return rows

def counts(sample,control=False):
    if control:return dict(frames=10,owners=14,snapshots=4,fields=68,relations=2,relation_values=8,refusals=1,late_rollback=1,stale_refusals=2)
    n=len(refusals(sample))
    return dict(frames=15+n,owners=19+2*n,snapshots=15,fields=255,relations=22,relation_values=88,refusals=n,late_rollback=1,stale_refusals=3)
def plan():
    return dict(schema='heptatorch.select-scatter60006.sixdtype-public-plan.v2',cases=cases(),controls=controls(),
        release_orders=list(RELEASE_ORDERS),control_release_orders=list(CONTROL_RELEASE_ORDERS),
        native_success_recipes=130,native_success_lifecycles=260,separate_control_recipes=48,separate_control_lifecycles=96,
        preserved_original_f32_success_recipes=20,preserved_original_f32_control_recipes=8,
        removed_old_bool_domain_refusal='Bool is now in the declared implementation domain',
        raw_byte_probe_recipes=10,raw_byte_official_equivalence=None,
        official_reference=None,output_version_and_is_view_expectations='candidate-until-locked-official-observation',
        private_descriptor_or_fault_injection=False)
