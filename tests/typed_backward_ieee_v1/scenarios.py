"""Independent raw16 inputs and IEEE model; no runtime or Torch imports."""
import itertools, math, struct

def packed(words):return struct.pack('<'+'H'*len(words),*words)

def geometry(dtype,n,rank=5,offset=0,stride=1,storage=None):
    shape=[1]*(rank-1)+[n];steps=[n*stride]*(rank-1)+[stride]
    if rank==64:steps[0]=(1<<63)-1
    words=[dtype,rank,offset,n if storage is None else storage,*shape,*steps]
    return struct.pack('<'+'Q'*len(words),*words)

def is_nan(word,dtype):
    frac=0x3ff if dtype==5 else 0x7f;exp=0x7c00 if dtype==5 else 0x7f80
    return word&exp==exp and word&frac!=0

def add(a,b,dtype,index,count):
    vector=index<count//32*32
    if is_nan(a,dtype) or is_nan(b,dtype):
        if dtype==6:return 0xffff if vector else 0x7fc0
        return next(w for w in ((b,a)if vector else(a,b))if is_nan(w,dtype))|0x200
    if dtype==5:
        left=struct.unpack('<e',struct.pack('<H',a))[0];right=struct.unpack('<e',struct.pack('<H',b))[0]
    else:
        left=struct.unpack('<f',struct.pack('<I',a<<16))[0];right=struct.unpack('<f',struct.pack('<I',b<<16))[0]
    total=left+right
    if math.isnan(total):return 0xfe00 if dtype==5 else 0xffff if vector else 0x7fc0
    try:single=struct.pack('<f',total)
    except OverflowError:single=struct.pack('<f',math.copysign(math.inf,total))
    if dtype==5:
        value=struct.unpack('<f',single)[0]
        try:result=struct.pack('<e',value)
        except OverflowError:result=struct.pack('<e',math.copysign(math.inf,value))
        return struct.unpack('<H',result)[0]
    word=struct.unpack('<I',single)[0]
    return((word+0x7fff+((word>>16)&1))>>16)&0xffff

COUNTS=(1,2,15,16,31,32,33,63,64,65)
MIGRATIONS={220:{5:(125,126),6:(133,134)},221:{5:(135,136),6:(143,144)}}
def rows():
    result=[]
    for op in (220,221):
        for dtype in (5,6):
            if dtype==5:
                a=[0x7c01,0xfe02,0x7e03,0xfc00,0x7c00,0,0x8000,0x7bff]
                b=[0xfe11,0x7c12,0x3c00,0x7c00,0xfc00,0x8000,0x8000,0x7bff]
            else:
                a=[0x7f81,0xffc2,0x7fc3,0xff80,0x7f80,0,0x8000,0x7f7f]
                b=[0xffd1,0x7f92,0x3f80,0x7f80,0xff80,0x8000,0x8000,0x7f7f]
            for n in (65536,*COUNTS):
                exhaustive=n==65536
                left=list(range(65536)) if exhaustive else [a[i%len(a)] for i in range(n)]
                right=left.copy() if exhaustive else [b[i%len(b)] for i in range(n)]
                result.append(dict(name=f'{op}-{dtype}-{n}',opcode=op,dtype=dtype,left=left,right=right,
                                   rank=5 if exhaustive or n%2==0 else 64,strided=not exhaustive))
            for nan,index in enumerate(MIGRATIONS[op][dtype]):
                inf=0x7c00 if dtype==5 else 0x7f80
                one=0x3c00 if dtype==5 else 0x3f80
                words=[inf+nan,one|0x8000]
                result.append(dict(name=f'{op}-{dtype}-legacy-{index}',opcode=op,dtype=dtype,
                                   left=words,right=words.copy(),rank=5,strided=False,legacy_index=index))
    assert len(result)==52
    return result

def contiguous(shape):
    step=[0]*len(shape);n=1
    for i in range(len(shape)-1,-1,-1):step[i]=n;n*=shape[i]
    return step

def desc(n,rank,words,offset=0,stride=1):
    shape=[1]*(rank-1)+[n];steps=[n*stride]*(rank-1)+[stride]
    if rank==64:steps[0]=(1<<63)-1
    return dict(shape=shape,strides=steps,offset=offset,words=list(words))

def fixture(case):
    dtype=case['dtype'];rank=case['rank'];left,right=case['left'],case['right']
    if case.get('legacy_index') is not None:
        one=0x3c00 if dtype==5 else 0x3f80
        if case['opcode']==220:
            base=desc(4,5,[0x1234]+[one]*4+[0x4321],1)
            view=desc(2,5,[],1);view['strides'][-1]=2;views=[view]
        else:
            base=desc(8,5,[one]*8);views=[]
            for j in range(3):
                g=desc(6-2*j,5+j,[],j+1)
                if j%2==0:
                    g['shape'][-2:]=[2,(6-2*j)//2];g['strides']=contiguous(g['shape'])
                views.append(g)
        seeds=[]
        for words in (left,right):
            seeds.append(dict(shape=views[-1]['shape'].copy(),strides=contiguous(views[-1]['shape']),
                              offset=1,words=[0x3210,*words,0x1111]))
    else:
        base=desc(len(left),rank,[0]*len(left));views=[desc(len(left),rank,[])]
        seeds=[]
        for words in (left,right):
            if case['strided']:
                physical=[0x1234]
                for word in words:physical.extend((word,0x4567))
                seeds.append(desc(len(words),rank,physical,1,2))
            else:seeds.append(desc(len(words),rank,words))
    return dict(base=base,views=views,seeds=seeds)

def wire_geometry(dtype,g,storage=None):
    words=[dtype,len(g['shape']),g['offset'],len(g['words']) if storage is None else storage,*g['shape'],*g['strides']]
    return struct.pack('<'+'Q'*len(words),*words)

def scatter(fixture,index):
    base,view,seed=fixture['base'],fixture['views'][-1],fixture['seeds'][index]
    result=[0]*math.prod(base['shape'])
    for ix in itertools.product(*(range(n)for n in view['shape'])):
        target=view['offset']-base['offset']+sum(i*s for i,s in zip(ix,view['strides']))
        source=seed['offset']+sum(i*s for i,s in zip(ix,seed['strides']))
        assert 0<=target<len(result) and 0<=source<len(seed['words'])
        result[target]=seed['words'][source]
    return result

def classification(words,dtype):
    result=dict.fromkeys(('finite','positive_zero','negative_zero','positive_inf','negative_inf','quiet_nan','signaling_nan'),0)
    exponent,quiet=(0x7c00,0x200) if dtype==5 else (0x7f80,0x40)
    for word in words:
        if is_nan(word,dtype):key='quiet_nan' if word&quiet else 'signaling_nan'
        elif word&0x7fff==exponent:key='negative_inf' if word&0x8000 else 'positive_inf'
        elif word&0x7fff==0:key='negative_zero' if word&0x8000 else 'positive_zero'
        else:key='finite'
        result[key]+=1
    return result
