"""New finite public diagonal_backward recipes; independent coordinate enumeration."""
import hashlib,itertools,json,math,struct
WIRE=60005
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
    shape=list(sample['input_sizes']);rank=len(shape)
    assert 2<=rank<=64 and all(type(n) is int and n>=0 for n in shape)
    a=sample['dim1']%rank;b=sample['dim2']%rank
    assert a!=b
    offset=sample['offset'];sa=shape[a];sb=shape[b]
    length=max(0,min(sa,sb-offset)) if offset>=0 else max(0,min(sa+offset,sb))
    other=[i for i in range(rank) if i not in (a,b)]
    return a,b,other,[shape[i] for i in other]+[length]
def expected_output(sample):
    row=sample['input'];shape=list(sample['input_sizes']);a,b,other,view=target(sample)
    width=DTYPES[row['dtype']][0];raw=bytes.fromhex(row['physical_hex']);strides=canonical(shape)
    out=bytearray(math.prod(shape)*width);offset=sample['offset']
    if math.prod(view):
        for coords in itertools.product(*(range(n) for n in view)):
            aligned=coords[len(view)-len(row['shape']):]
            source=[0 if n==1 else c for n,c in zip(row['shape'],aligned)]
            src=(row['offset']+sum(c*s for c,s in zip(source,row['strides'])))*width
            assert 0<=src<=len(raw)-width
            destination=[0]*len(shape)
            for axis,coordinate in zip(other,coords[:-1]):destination[axis]=coordinate
            destination[a]=coords[-1]+max(-offset,0)
            destination[b]=coords[-1]+max(offset,0)
            assert all(0<=c<n for c,n in zip(destination,shape))
            dst=sum(c*s for c,s in zip(destination,strides))*width
            value=raw[src:src+width]
            out[dst:dst+width]=bytes([int(value[0]!=0)]) if row['dtype']==1 else value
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
      ('rank2-square',[3,3],[3],[1],1,0,0,1),
      ('rank2-positive-offset',[3,5],[3],[1],1,1,0,1),
      ('rank2-swapped-axes',[3,5],[2],[1],1,1,1,0),
      ('rank2-negative-offset-gap',[5,3],[3],[2],1,-2,0,1),
      ('rank2-negative-axes',[3,5],[3],[1],1,-1,-1,-2),
      ('rank2-scalar-broadcast',[3,4],[],[],2,0,0,1),
      ('rank3-leading-broadcast',[2,3,4],[3],[1],1,0,1,2),
      ('rank3-singleton-broadcast',[2,3,4],[1,2],[5,1],1,0,0,2),
      ('rank5-permuted-gradient',[2,3,2,4,2],[2,2,2,2],[1,8,2,4],1,2,1,3),
      ('rank4-gapped-offset-gradient',[2,3,2,4],[2,2,3],[12,6,2],3,1,1,3),
      ('rank3-zero-stride-gradient',[2,3,4],[3,2],[0,0],1,0,0,2),
      ('rank2-empty-positive',[3,4],[0],[1],19,4,0,1),
      ('rank2-empty-negative',[3,4],[0],[1],19,-3,0,1),
      ('rank3-empty-other-axis',[2,0,3],[0,2],canonical([0,2]),19,0,0,2),
      ('rank64-unit-extent',[1]*64,[1]*63,canonical([1]*63),2,0,0,63),
      ('rank2-offset-signed-max',[2,3],[0],[1],19,MAX,0,1),
      ('rank2-offset-signed-min',[2,3],[0],[1],19,MIN,0,1),
      ('rank8-last-axis',[2,1,3,1,1,1,1,4],[1,2],[0,1],1,1,0,7),
      ('rank16-negative-offset-scalar',[2]+[1]*14+[3],[],[],1,-1,0,-1),
      ('rank32-swapped-negative-axes',[3]+[1]*30+[4],[1]*31,[0]*31,1,2,-1,-32),
      ('rank2-empty-diagonal-scalar',[2,5],[],[],2,9,1,0),
      ('rank2-empty-axis',[0,3],[0],[1],19,0,0,1)]
    rows=[]
    for name,shape,grad,strides,storage_offset,offset,dim1,dim2 in g:
        for dtype,(width,_) in DTYPES.items():
            extent=storage_offset+1+sum((n-1)*s for n,s in zip(grad,strides)) if math.prod(grad) else 0
            row=dict(dtype=dtype,shape=grad,strides=strides,offset=storage_offset,storage_elements=extent,physical_hex=data(dtype,extent).hex())
            sample=dict(id=f'{name}-dtype{dtype}',input=row,input_sizes=shape,offset=offset,dim1=dim1,dim2=dim2)
            _,_,_,view=target(sample)
            assert len(grad)<=len(view) and all(n==1 or n==v for n,v in zip(grad,view[len(view)-len(grad):]))
            rows.append(sample)
    assert len(rows)==132 and len({x['id'] for x in rows})==132
    return rows
def refusals(sample):
    shape=sample['input_sizes'];rank=len(shape)
    def r(name,status,**changes):return dict(sample,**{'name':name,'status':status,**changes})
    negative=shape[:];negative[0]=-1
    rows=[r('positive-axis',2,dim1=rank),r('negative-axis',2,dim1=-rank-1),
        r('identical-axes',7,dim2=sample['dim1']),
        r('normalized-identical-axes',7,dim2=sample['dim1']%rank-rank),
        r('negative-size',7,input_sizes=negative),
        r('rank1-diagonal',2,input_sizes=[1],dim1=0,dim2=0),
        r('rank65-finite-domain',7,input_sizes=[1]*65,dim1=0,dim2=1)]
    grad=sample['input']['shape']
    if len(grad)>1:rows.append(r('gradient-rank-exceeds-target',7,input_sizes=[1,1],offset=0,dim1=0,dim2=1))
    if any(n!=1 for n in grad):
        n=max(2,len(grad)+1)
        rows.append(r('broadcast-mismatch',7,input_sizes=[1]*n,offset=0,dim1=n-2,dim2=n-1))
    return rows
def counts(sample):
    n=len(refusals(sample))
    return dict(frames=10+n,owners=12+2*n,snapshots=8,fields=136,refusals=n,late_rollback=1,stale_refusal=1)
