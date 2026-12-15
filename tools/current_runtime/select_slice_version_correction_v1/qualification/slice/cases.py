"""Fixed public slice_backward recipes and independent coordinate enumeration."""
import hashlib,itertools,json,math,struct
WIRE=60004
MAX=(1<<63)-1
MIN=-(1<<63)
DTYPES={0:(4,'torch.float32'),1:(1,'torch.bool'),2:(8,'torch.int64'),4:(8,'torch.float64'),5:(2,'torch.float16'),6:(2,'torch.bfloat16')}
FIELDS=('dtype','shape','strides','offset','numel','width','storage_bytes','physical_hex','logical_hex','version','is_view','requires_grad','is_leaf','grad_fn','has_grad','device','layout')
RELEASE_ORDERS=('source_then_output','output_then_source')
def digest(v):return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()
def canonical(shape):
    result=[0]*len(shape);stride=1
    for i in range(len(shape)-1,-1,-1):result[i]=stride;stride*=max(shape[i],1)
    return result
def logical(row):
    raw=bytes.fromhex(row['physical_hex']);width=DTYPES[row['dtype']][0];out=bytearray()
    if math.prod(row['shape']):
        for coords in itertools.product(*(range(n) for n in row['shape'])):
            at=(row['offset']+sum(a*b for a,b in zip(coords,row['strides'])))*width
            assert 0<=at<=len(raw)-width
            out+=raw[at:at+width]
    return out.hex()
def snapshot(row,version):
    width,name=DTYPES[row['dtype']]
    return dict(dtype=name,shape=row['shape'],strides=row['strides'],offset=row['offset'],numel=math.prod(row['shape']),width=width,
        storage_bytes=len(bytes.fromhex(row['physical_hex'])),physical_hex=row['physical_hex'],logical_hex=logical(row),version=version,
        is_view=False,requires_grad=False,is_leaf=True,grad_fn=None,has_grad=False,device='cpu',layout='torch.strided')
def zeroed(row):
    out=dict(row);raw=bytearray.fromhex(row['physical_hex']);width=DTYPES[row['dtype']][0]
    if math.prod(row['shape']):
        for coords in itertools.product(*(range(n) for n in row['shape'])):
            at=(row['offset']+sum(a*b for a,b in zip(coords,row['strides'])))*width
            raw[at:at+width]=bytes(width)
    out['physical_hex']=raw.hex();return out
def target(sample):
    shape=list(sample['input_sizes']);axis=sample['dim']%len(shape)
    # Python's positive-step slice indices use the same signed clamp geometry.
    start,end,step=slice(sample['start'],sample['end'],sample['step']).indices(shape[axis])
    selected=list(range(start,end,step));shape[axis]=len(selected)
    return axis,shape,selected
def expected_output(sample):
    row=sample['input'];shape=sample['input_sizes'];axis,view,selected=target(sample)
    width=DTYPES[row['dtype']][0];raw=bytes.fromhex(row['physical_hex']);strides=canonical(shape)
    out=bytearray(math.prod(shape)*width)
    if math.prod(view):
        for coords in itertools.product(*(range(n) for n in view)):
            aligned=coords[len(view)-len(row['shape']):]
            source=[0 if n==1 else c for n,c in zip(row['shape'],aligned)]
            src=(row['offset']+sum(c*s for c,s in zip(source,row['strides'])))*width
            assert 0<=src<=len(raw)-width
            dest=list(coords);dest[axis]=selected[coords[axis]]
            dst=sum(c*s for c,s in zip(dest,strides))*width
            out[dst:dst+width]=raw[src:src+width]
    return dict(dtype=row['dtype'],shape=shape,strides=strides,offset=0,storage_elements=math.prod(shape),physical_hex=out.hex())
def data(dtype,count):
    numbers=(-3.5,-0.0,0.0,1.25,2.0,-7.0,0.5,16.0)
    if dtype==1:return bytes((0,1,1,0,1,0,1,1)[i%8] for i in range(count))
    if dtype==2:return b''.join(struct.pack('<q',(-7,0,1,1099511627776,-1099511627776,23,2,-1)[i%8]) for i in range(count))
    if dtype==6:return b''.join(struct.pack('<H',(0xc060,0x8000,0x0000,0x3fa0,0x4000,0xc0e0,0x3f00,0x4180)[i%8]) for i in range(count))
    code={0:'f',4:'d',5:'e'}[dtype]
    return b''.join(struct.pack('<'+code,numbers[i%8]) for i in range(count))
def cases():
    g=[
      ('rank1-full',[6],[6],[1],1,0,0,6,1),
      ('rank1-negative-bounds-gap',[7],[3],[2],1,0,-6,-1,2),
      ('rank1-clipped-scalar',[5],[],[],2,0,-999,999,2),
      ('rank1-reversed-empty',[5],[0],[1],19,0,4,1,1),
      ('rank2-transposed-gradient',[5,4],[3,4],[1,3],2,0,0,5,2),
      ('rank2-negative-axis',[3,7],[3,3],[9,2],1,-1,-6,-1,2),
      ('rank3-zero-stride-broadcast',[2,5,4],[4],[0],2,1,1,5,2),
      ('rank3-singleton-broadcast',[2,6,4],[1,3,1],[37,2,17],1,1,0,6,2),
      ('rank3-nonunit-step',[2,3,7],[2,3,3],[23,7,2],2,2,0,7,3),
      ('rank4-empty-selected-axis',[2,0,3,4],[],[],2,1,-5,100,3),
      ('rank4-empty-other-axis',[2,5,0,4],[1,3,0,4],canonical([1,3,0,4]),19,1,0,5,2),
      ('rank5-singleton-layout',[2,1,7,1,4],[2,1,3,1,4],[23,0,7,0,1],1,2,1,7,2),
      ('rank8-empty-slice-scalar',[2,1,3,1,1,1,1,4],[],[],2,2,99,MAX,2),
      ('rank16-negative-axis',[3]+[1]*14+[4],[1]*15+[4],[0]*15+[1],1,-16,-3,-1,2),
      ('rank32-scalar-broadcast',[3]+[1]*30+[5],[],[],1,-1,-4,6,2),
      ('rank64-negative-axis',[3]+[1]*62+[5],[3]+[1]*62+[2],[5]+[0]*62+[2],2,-1,1,MAX,2),
      ('rank64-empty',[3]+[1]*62+[0],[1]*63+[0],canonical([1]*63+[0]),19,-1,0,MAX,1),
      ('signed-bound-extremes',[6],[2],[2],2,0,MIN,MAX,4),
      ('negative-end-clipped-empty',[5],[0],[1],19,0,MIN,MIN,1),
      ('positive-start-clipped-empty',[5],[],[],1,0,MAX,MAX,1),
      ('step-exceeds-extent',[4,5],[4,1],[3,0],1,1,0,5,17),
      ('empty-slice-singleton-broadcast',[2,5],[2,1],[2,0],1,1,3,3,2)]
    rows=[]
    for name,shape,grad,strides,offset,dim,start,end,step in g:
        for dtype,(width,_) in DTYPES.items():
            extent=offset+1+sum((n-1)*s for n,s in zip(grad,strides)) if math.prod(grad) else 0
            row=dict(dtype=dtype,shape=grad,strides=strides,offset=offset,storage_elements=extent,physical_hex=data(dtype,extent).hex())
            sample=dict(id=f'{name}-dtype{dtype}',input=row,input_sizes=shape,dim=dim,start=start,end=end,step=step)
            axis,view,_=target(sample)
            assert len(grad)<=len(view) and all(n==1 or n==v for n,v in zip(grad,view[len(view)-len(grad):]))
            rows.append(sample)
    assert len(rows)==132 and len({x['id'] for x in rows})==132
    return rows
def refusals(sample):
    shape=sample['input_sizes'];rank=len(shape)
    def r(name,status,**changes):return dict(sample,**{'name':name,'status':status,**changes})
    negative=shape[:];negative[0]=-1
    rows=[r('positive-axis',2,dim=rank),r('negative-axis',2,dim=-rank-1),
        r('zero-step',7,step=0),r('negative-step',7,step=-1),r('negative-size',7,input_sizes=negative),
        r('scalar-output-slice',2,input_sizes=[],dim=0),r('rank65-finite-domain',7,input_sizes=[1]*65,dim=0)]
    grad=sample['input']['shape']
    if len(grad)>1:rows.append(r('gradient-rank-exceeds-output',7,input_sizes=[1],dim=0,start=0,end=1,step=1))
    if any(n!=1 for n in grad):rows.append(r('broadcast-mismatch',7,input_sizes=[1]*max(1,len(grad)),dim=0,start=0,end=1,step=1))
    return rows
def counts(sample):
    n=len(refusals(sample))
    return dict(frames=10+n,owners=12+2*n,snapshots=8,fields=136,refusals=n,late_rollback=1,stale_refusal=1)
