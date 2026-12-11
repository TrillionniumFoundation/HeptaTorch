"""Compare actual read-only HIA phase bodies; this is not native execution."""
from pathlib import Path
import hashlib,itertools,json,math,re,time

HERE=Path(__file__).resolve().parent
PARENT=Path('/dev/shm/heptatorch-96be4b2d/next-native-glu-audit-v1/native1063/bodies')
NAMES=('native_parameterized_leaky_phase','native_gradient_mul_axis_order',
       'native_gradient_mul_compare_axes','native_gradient_axis_coordinate')
sources={n:(PARENT/(n+'.hepta')).read_text() for n in NAMES}
text=(HERE/'phase.hepta').read_text()
for m in re.finditer(r'^fn (\w+)\(.*?^end\n',text,re.M|re.S):sources[m[1]]=m[0]
FUNCTIONS={}
for name,body in sources.items():
    entry=re.search(r'entry\((\w+)\)',body)[1]
    blocks={}
    for m in re.finditer(r'^block (\w+)\(([^)]*)\)\n(.*?)(?=^block |^end$)',body,re.M|re.S):
        blocks[m[1]]=([v.split(':')[0] for v in m[2].split(',')] if m[2] else [],
                      [line.strip() for line in m[3].splitlines() if line.strip()])
    FUNCTIONS[name]=(entry,blocks)
MASK=(1<<64)-1
def run(name,args,memory):
    if name=='getw':return memory[args[1]]
    entry,blocks=FUNCTIONS[name];block=entry;env={};values=args
    for _ in range(10000):
        params,lines=blocks[block];assert len(params)==len(values),(name,block)
        env.update(zip(params,values))
        def get(s):return [env[x] for x in s.split(',')] if s else []
        for line in lines:
            if line.startswith('ret('):return get(line[4:-1])[0]
            if line.startswith('jump '):
                m=re.fullmatch(r'jump (\w+)\(([^)]*)\)',line);block=m[1];values=get(m[2]);break
            if line.startswith('branch '):
                m=re.fullmatch(r'branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)',line)
                selected=2 if env[m[1]] else 4;block=m[selected];values=get(m[selected+1]);break
            m=re.fullmatch(r'(\w+):\w+ = ([\w.]+)\(([^)]*)\)(?: (\{.*\}))?',line)
            assert m,(name,line)
            out,op=m[1],m[2];a=get(m[3]);attr=json.loads(m[4]) if m[4] else {}
            if op=='const':v=attr['value']
            elif op=='call':v=run(attr['function'],a,memory)
            elif op=='select':v=a[1] if a[0] else a[2]
            elif op.startswith('compare.'):
                kind=op.split('.')[1];v={'eq':a[0]==a[1],'ne':a[0]!=a[1],'lt':a[0]<a[1],
                    'gt':a[0]>a[1],'le':a[0]<=a[1],'ge':a[0]>=a[1]}[kind]
            elif op in ('bool.and','bool.or'):v=all(a) if op=='bool.and' else any(a)
            elif op=='bit.and':v=a[0]&a[1]
            elif op=='bit.or':v=a[0]|a[1]
            elif op=='bit.xor':v=a[0]^a[1]
            elif op=='int.add.wrap':v=(a[0]+a[1])&MASK
            elif op=='int.sub.wrap':v=(a[0]-a[1])&MASK
            elif op=='int.mul.wrap':v=(a[0]*a[1])&MASK
            elif op=='int.shl.checked':assert a[1]<64;v=(a[0]<<a[1])&MASK
            elif op=='int.shr.checked':assert a[1]<64;v=a[0]>>a[1]
            elif op=='int.div.checked':assert a[1];v=a[0]//a[1]
            elif op=='int.rem.checked':assert a[1];v=a[0]%a[1]
            else:raise ValueError((name,op))
            env[out]=v
        else:raise ValueError(('no terminal',name,block))
    raise ValueError(('unbounded model',name))

def cstrides(shape):
    out=[0]*len(shape);n=1
    for axis in reversed(range(len(shape))):out[axis]=n;n*=max(shape[axis],1)
    return tuple(out)

def main():
    shapes={shape for rank in range(1,5) for shape in itertools.product((1,2,3),repeat=rank)}
    shapes.update(((32,),(34,),(66,),(2,32),(32,2),(3,34),(4,3,34),(2,1,6),
                   (2,3,4,16),(1,2,34,3),(4,1,16,2),(2,2,3,34)))
    rows=0;geometries=0;started=time.monotonic();transcript=hashlib.sha256()
    phases={0:0,1:0,2:0}
    for shape in sorted(shapes,key=lambda x:(len(x),x)):
        rank=len(shape);cs=cstrides(shape)
        fs=tuple(math.prod(shape[:i]) for i in range(rank))
        layouts={cs,fs,tuple(x*2 for x in cs),tuple(1 if i==rank-1 else x*2 for i,x in enumerate(cs)),
                 (0,)*rank,(1,)*rank,tuple(x if i%2 else 0 for i,x in enumerate(cs)),
                 tuple(100 if shape[i]==1 else x for i,x in enumerate(fs))}
        for axis,size in enumerate(shape):
            if size%2:continue
            half=tuple(size//2 if i==axis else n for i,n in enumerate(shape));count=math.prod(half)
            for strides in sorted(layouts):
                geometries+=1;p=4096;q=8192;lp=12288;rp=16384
                memory={p:rank,p+8:count,q:rank,q+8:math.prod(shape)}
                for i in range(rank):
                    memory[p+96+i*8]=half[i];memory[q+96+i*8]=shape[i]
                    memory[q+128+i*8]=strides[i];memory[lp+i*8]=cs[i];memory[rp+i*8]=strides[i]
                for index in sorted({x for x in (0,1,7,8,15,16,31,32,count-1) if 0<=x<count}):
                    expected=run('native_parameterized_leaky_phase',(0,p,index,lp,rp),memory)
                    actual=run('native_f32_glu_backward_phase',(0,p,q,index),memory)
                    assert actual==expected,(shape,strides,axis,index,expected,actual)
                    phases[actual]+=1;rows+=1
                    transcript.update(json.dumps([shape,strides,axis,index,actual],separators=(',',':')).encode()+b'\n')
    report=dict(status='PASS_READONLY_HIA_PHASE_MODEL_ONLY',geometries=geometries,phase_comparisons=rows,
        phase_counts=phases,seconds=time.monotonic()-started,transcript_sha256=transcript.hexdigest(),
        complete_source_body_sha256={n:hashlib.sha256(b.encode()).hexdigest() for n,b in sorted(sources.items())},
        native_execution_performed=False,Torch_executed=False,numerical_qualification_transferred=False,
        scope='Nonempty rank1-4 full-C output phase equivalence against the unchanged generic HIA phase body')
    (HERE/'phase-model-report.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
    print(json.dumps(report,sort_keys=True),flush=True)

if __name__=='__main__':main()
