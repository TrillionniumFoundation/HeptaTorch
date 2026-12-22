#!/usr/bin/env python3
"""Run native logical views against the pinned CPU Torch, retaining full frames."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import struct
import sys


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def cases():
    rows = []
    profiles = [((1,3),(4,3)),((3,),(4,3)),((),(4,3)),((1,3),(0,3)),
                ((1,1),(4,3)),((1,3),(2,4,3)),((2,1,3),(2,4,3)),((0,1),(0,3)),
                ((1,3),(1,3)),((3,),(1,3)),((),()),((),(1,)),((1,),(1,1)),
                ((1,3),(1,1,3)),((1,33),(32,33)),((33,1),(33,32)),
                ((1,1),(33,33)),((1,1,1),(3,5,9)),((1,2,1,3),(5,2,7,3))]
    for shape, target in profiles:
        for how in ('direct', 'mul', 'sum'):
            rows.append(dict(shape=shape, arguments=target, how=how, layout='plain', kind='expand'))
    for layout, shape, target in [('transpose',(3,1),(4,3)),('computed',(1,3),(4,3)),
                                  ('overlap',(3,),(4,2,3)),('offset',(5,),(4,3))]:
        for how in ('direct','mul','sum'):
            rows.append(dict(shape=shape,arguments=target,how=how,layout=layout,kind='expand'))
    for shape,layout,kind,args in [((2,4),'plain','narrow',(1,1,3)),((2,4),'plain','select',(1,2)),
        ((2,4),'computed','narrow',(1,1,3)),((2,4),'transpose','narrow',(0,1,3)),
        ((3,),'overlap','narrow',(0,1,1)),((3,),'overlap','select',(0,1)),
        ((2,4),'plain','narrow',(0,2,0))]:
        for how in ('direct','mul','sum'):
            rows.append(dict(shape=shape,arguments=args,how=how,layout=layout,kind=kind))
    for shape,target in [((1,1),(4,3)),((1,1),(4,33)),((1,3),(4,3)),
                         ((1,2,1,3),(5,2,7,3)),((1,1,1),(3,5,9)),((1,1),(33,33))]:
        for seed_layout in ('permute', 'zero_first', 'zero_last', 'offset'):
            rows.append(dict(shape=shape,arguments=target,how='direct',layout='plain',
                             kind='expand',seed_layout=seed_layout))
    for shape,target in [((1,4),(1,4)),((1,),(33,)),((1,1),(33,33)),((),())]:
        for words in ([0x80000000], [0x7fc12345,0xffc54321,0x3f800000],
                      [0x7f812345,0xff812346,0x80000000], [0x7f800000,0xff800000,0x3f800000]):
            rows.append(dict(shape=shape,arguments=target,how='direct',layout='plain',
                             kind='expand',seed_words=words))
    for kind,args in [('narrow',(1,1,2)),('select',(1,2))]:
        for words in ([0x80000000],[0x7f812345,0xffc54321,0x3f800000]):
            rows.append(dict(shape=(2,4),arguments=args,how='direct',layout='plain',kind=kind,seed_words=words))
    for kind,args in [('as_strided',((2,3),(4,1),1)),('narrow',(1,1,3)),('select',(1,1))]:
        for tracked in (False,True):
            rows.append(dict(shape=(2,4),arguments=args,how='direct',layout='plain',kind=kind,tracked=tracked))
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--binary',type=Path,required=True)
    parser.add_argument('--bindings',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True,exist_ok=False)
    sys.path.insert(0,str(args.bindings.resolve()))
    import heptatorch as h
    import torch
    torch.set_num_threads(1); torch.set_num_interop_threads(1)
    root=Path(__file__).resolve().parents[3]
    lock=json.loads((root/'compatibility/pytorch-oracle-lock.json').read_text())['oracle']
    assert torch.__version__==lock['version'] and torch.version.git_version==lock['git_commit']
    assert torch.backends.cpu.get_cpu_capability()=='AVX2'
    pins={str(p):digest(p) for p in sorted(args.bindings.rglob('*.py'))}
    pins[str(args.binary.resolve())]=digest(args.binary)
    torch_root=Path(torch.__file__).resolve().parent
    for p in (torch_root/'__init__.py',torch_root/'version.py',torch_root/'lib/libtorch_cpu.so'):
        pins[str(p)]=digest(p)
    pins[str(Path(__file__).resolve())]=digest(__file__)
    rows=[]
    report={'schema':'heptatorch.view-family-differential.v1','status':'RUNNING',
            'binary_sha256':digest(args.binary),'pins':pins,'torch_version':torch.__version__,
            'torch_commit':torch.version.git_version,'cpu_capability':torch.backends.cpu.get_cpu_capability(),
            'cases':rows,'exact_bytes_required':True,'exact_metadata_required':True}

    def observe(actual,expected,label,observations):
        meta=actual.metadata()
        a={'shape':list(meta.shape),'strides':list(meta.strides),'offset':actual.storage_offset(),
           'requires_grad':meta.requires_grad,'is_leaf':meta.is_leaf,'version':meta.version,
           'bytes':actual.to_bytes().hex(),'dtype':str(meta.dtype)}
        b={'shape':list(expected.shape),'strides':list(expected.stride()),'offset':expected.storage_offset(),
           'requires_grad':expected.requires_grad,'is_leaf':expected.is_leaf,'version':expected._version,
           'bytes':expected.detach().contiguous().numpy().tobytes().hex(),'dtype':str(h.float32)}
        observations.append({'label':label,'native':a,'reference':b})
        assert a==b,(label,{k:(a[k],b[k]) for k in a if a[k]!=b[k]})

    def tensor(session, reference, tracked=False):
        return session.from_bytes(reference.detach().contiguous().numpy().tobytes(),tuple(reference.shape),requires_grad=tracked)

    for number,case in enumerate(cases()):
        row={'case':case,'number':number,'observations':[],'status':'RUNNING'}
        trace=args.output/('case-%03d'%number)
        try:
            with h.TensorSession(args.binary,trace_directory=trace) as session:
                shape=case['shape'];tracked=case.get('tracked',True)
                reference=torch.tensor([((i*7)%19-9)/4 for i in range(math.prod(shape))],dtype=torch.float32).reshape(shape).requires_grad_(tracked)
                native=tensor(session,reference,tracked)
                a,b=native,reference
                layout=case['layout']
                if layout=='transpose':a,b=a.transpose(0,1),b.transpose(0,1)
                elif layout=='computed':a,b=a*0.5,b*0.5
                elif layout=='overlap':a,b=a.as_strided((2,3),(0,1)),b.as_strided((2,3),(0,1))
                elif layout=='offset':a,b=a.as_strided((1,3),(3,1),1),b.as_strided((1,3),(3,1),1)
                parent=a.metadata()
                operation=case['kind'];arguments=case['arguments']
                if operation=='expand':a,b=a.expand(arguments),b.expand(arguments)
                else:a,b=getattr(a,operation)(*arguments),getattr(b,operation)(*arguments)
                observe(a,b,'view',row['observations'])
                alias=a.metadata()
                assert (alias.storage_id,alias.version_id)==(parent.storage_id,parent.version_id)
                row['native_storage_and_version_alias']=True
                if case['how']=='mul':a,b=a*2,b*2
                elif case['how']=='sum':a,b=a.sum(),b.sum()
                if tracked:
                    shape=tuple(b.shape);n=b.numel();seed_layout=case.get('seed_layout','plain')
                    base_shape=shape
                    if seed_layout=='permute':base_shape=tuple(reversed(shape))
                    elif seed_layout=='zero_first':base_shape=shape[1:]
                    elif seed_layout=='zero_last':base_shape=shape[:-1]
                    elif seed_layout=='offset':base_shape=(n+1,)
                    count=math.prod(base_shape)
                    words=case.get('seed_words')
                    if words:
                        raw=b''.join(struct.pack('<I',words[i%len(words)]) for i in range(count))
                        seed=torch.frombuffer(bytearray(raw),dtype=torch.float32).reshape(base_shape) if count else torch.empty(base_shape)
                    else:seed=torch.tensor([((i*11)%23-11)/7 for i in range(count)],dtype=torch.float32).reshape(base_shape)
                    hs=tensor(session,seed)
                    if seed_layout=='permute':
                        axes=tuple(reversed(range(len(shape))))
                        seed,hs=seed.permute(axes),hs.permute(axes)
                    elif seed_layout in ('zero_first','zero_last'):
                        strides=((0,)+seed.stride()) if seed_layout=='zero_first' else seed.stride()+(0,)
                        seed,hs=seed.as_strided(shape,strides),hs.as_strided(shape,strides)
                    elif seed_layout=='offset':
                        strides=[];extent=1
                        for size in reversed(shape):strides.insert(0,extent);extent*=size
                        seed,hs=seed.as_strided(shape,strides,1),hs.as_strided(shape,strides,1)
                    row['seed']={'bytes':hs.to_bytes().hex(),'shape':list(seed.shape),'strides':list(seed.stride()),'offset':seed.storage_offset()}
                    for step in range(2):
                        a.backward(hs,retain_graph=True);b.backward(seed,retain_graph=True)
                        observe(native.grad,reference.grad,'gradient-%d'%step,row['observations'])
                    native.grad=None;reference.grad=None
                    a.backward(hs,retain_graph=True);b.backward(seed,retain_graph=True)
                    observe(native.grad,reference.grad,'gradient-after-clear',row['observations'])
                assert session.audit()
            terminal=json.loads((trace/'transport.json').read_text())
            assert terminal['exit_code']==0 and terminal['clean_eof']
            row.update(status='PASS',frames=terminal['completed_frames'],clean_eof=True)
        except Exception as error:
            row.update(status='FAIL',error=repr(error))
        rows.append(row)
        with (args.output/'cases.jsonl').open('a') as stream:stream.write(json.dumps(row,sort_keys=True)+'\n')
        print(json.dumps({'case':number,'status':row['status'],'error':row.get('error')}),flush=True)
    assert all(digest(path)==value for path,value in pins.items()),'bound input changed'
    passed=sum(row['status']=='PASS' for row in rows)
    report.update(status='PASS' if passed==len(rows) else 'FAIL',passed=passed,failed=len(rows)-passed,
                  input_bindings_unchanged=True,frames=sum(row.get('frames',0) for row in rows))
    (args.output/'report.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
    print(json.dumps({key:report[key] for key in ('status','passed','failed','frames','binary_sha256')}))
    return 0 if report['status']=='PASS' else 1


if __name__=='__main__':
    raise SystemExit(main())
