"""Fixed public slice_scatter60007 F32 recipes and independent byte model.
Version0/non-view are candidate expectations, not official observations.
Arithmetic/domain refusals remain separate from public argument errors.
"""
import hashlib,itertools,json,math,struct
WIRE=60007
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

def slice_parameters(size,start,end,step):
    assert 0<=size<=MAX and 0<step<=MAX
    assert start is None or MIN<=start<=MAX
    assert end is None or MIN<=end<=MAX
    a=0 if start is None else start
    b=MAX if end is None else end
    if a<0:a+=size
    if b<0:b+=size
    a=max(0,min(a,size));b=max(a,min(b,size))
    n=(b-a+step-1)//step
    return a,b,step,n

def selected_shape(base,dim,start,end,step):
    shape=list(base['shape']);rank=len(shape)
    assert rank and -rank<=dim<rank
    axis=dim%rank;begin,stop,stride,length=slice_parameters(shape[axis],start,end,step)
    shape[axis]=length
    return shape

def source_row(sample):
    if sample['src_kind']=='independent':return dict(sample['src'])
    base=sample['base']
    if sample['src_kind']=='same_tensor':return dict(base)
    assert sample['src_kind']=='shared_slice'
    view=sample['source_slice'];axis=view['dim']%len(base['shape'])
    begin,stop,step,length=slice_parameters(base['shape'][axis],view['start'],view['end'],view['step'])
    shape=list(base['shape']);strides=list(base['strides'])
    shape[axis]=length;strides[axis]*=step
    return dict(dtype=base['dtype'],shape=shape,strides=strides,
        offset=base['offset']+begin*base['strides'][axis],
        storage_elements=base['storage_elements'],physical_hex=base['physical_hex'],is_view=True)

def expected_output(sample):
    base=sample['base'];src=source_row(sample)
    rank=len(base['shape']);axis=sample['dim']%rank
    begin,stop,step,length=slice_parameters(base['shape'][axis],sample['start'],sample['end'],sample['step'])
    assert base['dtype']==src['dtype']==0 and base['strides']==canonical(base['shape'])
    assert src['shape']==selected_shape(base,sample['dim'],sample['start'],sample['end'],sample['step'])
    assert base['offset']==0 and base['storage_elements']==math.prod(base['shape'])
    assert step*base['strides'][axis]<=MAX and begin*base['strides'][axis]<=MAX and stop-begin+step-1<=MAX
    raw=bytes.fromhex(src['physical_hex']);result=bytearray.fromhex(base['physical_hex'])
    for coords in coordinates(src['shape']):
        source=(src['offset']+sum(a*b for a,b in zip(coords,src['strides'])))*4
        dest=list(coords);dest[axis]=begin+coords[axis]*step
        at=sum(a*b for a,b in zip(dest,base['strides']))*4
        assert 0<=source<=len(raw)-4 and 0<=at<=len(result)-4
        result[at:at+4]=raw[source:source+4]
    return dict(dtype=0,shape=list(base['shape']),strides=canonical(base['shape']),offset=0,
        storage_elements=math.prod(base['shape']),physical_hex=result.hex(),is_view=False)

def after_source_zero(sample):
    base=dict(sample['base']);src=zeroed(source_row(sample))
    if sample['src_kind']=='shared_slice':
        base['physical_hex']=src['physical_hex']
        return {'base':snapshot(base,1),'src':snapshot(src,1)}
    assert sample['src_kind']=='independent'
    return {'base':snapshot(base,0),'src':snapshot(src,1)}

RAW_F32_BITS=(0x80000000,0x00000000,0x7fc00001,0x7fc12345,0xffc54321,
              0x7f800001,0xff800123,0x7f800000,0xff800000,0x00000001,
              0x80000001,0x00800000,0x7f7fffff)
def with_bits(row,bits=RAW_F32_BITS,seed=0):
    assert row['dtype']==0 and bits and all(0<=x<(1<<32) for x in bits)
    result=dict(row)
    result['physical_hex']=b''.join(struct.pack('<I',bits[(i+seed)%len(bits)]) for i in range(row['storage_elements'])).hex()
    return result

def cases():
    rows=[]
    def independent(name,shape,dim,start,end,step=1,strides=None,offset=0):
        base=tensor(shape,seed=0)
        srcshape=selected_shape(base,dim,start,end,step)
        row=dict(id=name,base=base,src_kind='independent',
            src=tensor(srcshape,strides,offset,seed=5),dim=dim,start=start,end=end,step=step)
        rows.append(row);return row
    def shared(name,shape,dim,start,end,step,source_start,source_end,source_step=1):
        row=dict(id=name,base=tensor(shape,seed=2),src_kind='shared_slice',
            source_slice=dict(dim=dim,start=source_start,end=source_end,step=source_step),
            dim=dim,start=start,end=end,step=step)
        rows.append(row);return row
    independent('rank1-none-bounds',[6],0,None,None)
    independent('rank1-none-start',[6],0,None,3)
    independent('rank1-none-end',[6],0,2,None)
    independent('rank1-negative-bounds',[6],-1,-4,-1)
    independent('rank1-signed-bound-clamp',[6],0,MIN,MAX)
    independent('rank1-start-past-end',[6],0,20,MAX)
    independent('rank1-end-before-start',[6],0,4,1)
    independent('rank1-negative-end-empty',[6],0,1,-20)
    independent('rank1-step-two',[6],0,None,None,2)
    independent('rank1-step-larger-than-axis',[6],-1,None,None,9)
    independent('rank1-maximum-positive-step',[1],0,None,None,MAX)
    independent('rank2-row-step',[4,3],0,1,4,2)
    independent('rank2-column-transposed-source',[3,7],1,-6,-1,2,[1,3],2)
    independent('rank3-zero-stride-source',[2,5,4],1,0,5,2,[0,0,0],3)
    independent('rank3-partial-zero-source',[2,5,4],-2,0,5,2,[0,4,1],2)
    independent('rank3-hole-source',[2,5,4],1,0,5,2,[35,10,2],5)
    independent('rank3-last-axis-offset-source',[2,3,4],-1,1,4,2,[10,3,1],1)
    independent('rank5-gapped-singletons',[2,1,5,1,2],2,-4,None,2,[7,0,3,0,1],1)
    independent('rank64-unit-extent',[1]*64,-64,None,None,1,[0]*64,2)
    independent('rank8-last-axis',[2,1,2,1,1,1,1,7],-1,1,6,2,[14,0,7,0,0,0,0,2],1)
    independent('nonselected-middle-empty',[2,0,5],2,1,4,2,offset=19)
    independent('nonselected-leading-empty',[0,5],1,None,None,2,offset=19)
    independent('selected-axis-empty',[0,3],0,None,None)
    independent('empty-slice-keeps-base',[3,4],0,2,2)
    shared('shared-whole-view',[4,3],0,None,None,1,None,None)
    shared('shared-row-different-selection',[5,4],0,1,5,2,0,2)
    shared('shared-same-stepped-selection',[3,7],1,1,6,2,1,6,2)
    shared('shared-column-different-selection',[2,7],1,0,6,2,2,5)
    shared('shared-empty-view',[2,4],1,4,9,1,4,4)
    shared('shared-nonselected-empty',[2,0,4],0,None,None,1,None,None)
    row=independent('raw-nan-payload-strided-copy',[2,9],1,1,9,2,[9,2],1)
    row['base']=with_bits(row['base']);row['src']=with_bits(row['src'],seed=3);row['raw_bit_observation']=True
    row=independent('raw-signed-zero-unselected-base',[8],0,2,5)
    row['base']=with_bits(row['base'],(0x80000000,0));row['src']=with_bits(row['src'],(0,0x80000000,0));row['raw_bit_observation']=True
    row=shared('raw-nan-payload-shared-slice',[3,8],1,0,6,2,1,4)
    row['base']=with_bits(row['base']);row['raw_bit_observation']=True
    row=independent('raw-nan-empty-slice-keeps-base',[5],0,3,1,MAX)
    row['base']=with_bits(row['base']);row['raw_bit_observation']=True
    assert len(rows)==34
    def identical(name,shape,dim,start,end,step=1,raw=False):
        base=tensor(shape,seed=2)
        if raw:base=with_bits(base)
        row=dict(id=name,base=base,src_kind='same_tensor',dim=dim,start=start,end=end,step=step)
        if raw:row['raw_bit_observation']=True
        rows.append(row)
    identical('same-tensor-full-slice',[3,4],0,None,None)
    identical('same-tensor-large-step-singleton',[1,3],0,None,None,9,True)
    identical('same-tensor-empty-base',[0,3],0,None,None)
    assert len(rows)==37 and len({r['id']for r in rows})==37
    assert sum(r['src_kind']=='same_tensor'for r in rows)==3
    assert sum(bool(r.get('raw_bit_observation'))for r in rows)==5
    for sample in rows:expected_output(sample)
    return rows

def refusals(sample):
    rank=len(sample['base']['shape'])
    values=[('dim-positive-bound',rank,sample['step']),('dim-negative-bound',-rank-1,sample['step']),
            ('dim-signed-min',MIN,sample['step']),('dim-signed-max',MAX,sample['step']),
            ('step-zero',sample['dim'],0),('step-negative',sample['dim'],-1),('step-signed-min',sample['dim'],MIN)]
    return [dict(name=name,dim=dim,start=sample['start'],end=sample['end'],step=step,status=2,
                 category='public-argument-error')for name,dim,step in values]

def controls():
    rows=[]
    def add(name,base,src,dim=0,start=None,end=None,step=1,status=7,category='valid-input-outside-candidate-domain'):
        rows.append(dict(id=name,base=base,src=src,src_kind='independent',
            dim=dim,start=start,end=end,step=step,status=status,category=category))
    add('rank0-base',tensor([]),tensor([]),status=2,category='public-argument-error')
    add('no-rank-broadcast',tensor([2,3]),tensor([3]),status=2,category='public-argument-error')
    add('no-singleton-broadcast',tensor([2,3]),tensor([1,3]),status=2,category='public-argument-error')
    add('no-other-axis-broadcast',tensor([2,3]),tensor([1,1]),start=0,end=1,status=2,category='public-argument-error')
    add('base-noncanonical',tensor([2,3],[1,2]),tensor([2,3]))
    add('base-offset',tensor([2,3],offset=1),tensor([2,3]))
    add('base-surplus-storage',tensor([2,3],storage=8),tensor([2,3]))
    add('bool-current-domain',tensor([2,3],dtype=1),tensor([2,3],dtype=1))
    add('f64-current-domain',tensor([2,3],dtype=4),tensor([2,3],dtype=4))
    add('mixed-dtype-current-domain',tensor([2,3]),tensor([2,3],dtype=4),category='outside-candidate-dtype-domain')
    add('step-times-canonical-stride-limit',tensor([2,2]),tensor([1,2]),step=1<<62,category='candidate-signed-arithmetic-boundary')
    add('roundup-signed-limit',tensor([2]),tensor([1]),step=MAX,category='candidate-signed-arithmetic-boundary')
    add('clamped-start-times-stride-limit',tensor([MAX,0,2]),tensor([0,0,2]),start=MAX,end=MAX,category='candidate-signed-arithmetic-boundary')
    add('rank64-step-stride-limit',tensor([1]*63+[2]),tensor([1]*63+[2]),dim=62,step=1<<62,category='candidate-signed-arithmetic-boundary')
    assert len(rows)==14 and len({r['id']for r in rows})==14
    return rows

def counts(sample,control=False):
    if control:return dict(frames=10,owners=14,snapshots=4,fields=68,relations=2,relation_values=8,refusals=1,late_rollback=1,stale_refusals=2)
    n=len(refusals(sample))
    if sample['src_kind']=='same_tensor':
        return dict(frames=12+n,owners=15+2*n,snapshots=9,fields=153,relations=6,relation_values=24,refusals=n,late_rollback=1,stale_refusals=2)
    return dict(frames=15+n,owners=19+2*n,snapshots=15,fields=255,relations=22,relation_values=88,refusals=n,late_rollback=1,stale_refusals=3)

def plan():
    return dict(schema='heptatorch.slice-scatter60007.f32-public-plan.v1',cases=cases(),controls=controls(),
        release_orders=list(RELEASE_ORDERS),control_release_orders=list(CONTROL_RELEASE_ORDERS),
        native_success_recipes=37,native_success_lifecycles=74,separate_control_recipes=14,separate_control_lifecycles=28,
        distinct_input_tensor_recipes=34,same_input_tensor_recipes=3,explicit_raw_bit_recipes=5,
        fixed_total_lifecycles=102,official_reference=None,
        output_version_and_is_view_expectations='candidate-until-locked-official-observation',
        argument_errors_and_candidate_domain_boundaries_separate=True,
        NaN_payload_and_signed_zero_representation='ordinary public Tensor data, exact physical_hex and logical_hex',
        private_descriptor_or_fault_injection=False)
