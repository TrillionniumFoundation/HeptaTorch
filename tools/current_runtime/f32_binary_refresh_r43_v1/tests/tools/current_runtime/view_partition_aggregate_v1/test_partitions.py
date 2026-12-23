#!/usr/bin/env python3
"""Compare native partition graphs, exact gradients and metadata with pinned Torch."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import struct
import sys


def sha(path):
    value=hashlib.sha256()
    with Path(path).open('rb') as stream:
        for raw in iter(lambda:stream.read(1048576),b''):value.update(raw)
    return value.hexdigest()


def cases():
    rows=[]
    profiles=[((6,),0,'plain'),((2,6),1,'plain'),((2,6,3),1,'plain'),
              ((2,3,6,2),2,'plain'),((6,2),1,'transpose'),((2,8),1,'offset'),
              ((5,),1,'overlap')]
    for shape,axis,layout in profiles:
        for method in ('split','chunk','tensor_split'):
            for parent in ('leaf','add','mul'):
                for flow in ('sum','pair'):
                    rows.append(dict(shape=shape,axis=axis,layout=layout,method=method,parent=parent,flow=flow))
    for method in ('split','chunk','tensor_split'):
        for parent in ('leaf','add'):
            for words in ([0x80000000],[0x7fc12345,0xffc54321],[0x7f812345,0xff812346]):
                rows.append(dict(shape=(6,),axis=0,layout='plain',method=method,parent=parent,
                                 flow='pair',words=words))
    for method in ('split','chunk'):
        for parent in ('leaf','add','mul'):
            rows.append(dict(shape=(6,),axis=0,layout='plain',method=method,parent=parent,flow='two_groups'))
            rows.append(dict(shape=(6,),axis=0,layout='plain',method=method,parent=parent,flow='single'))
    for shape,axis in (((0,),0),((2,0),1)):
        for method in ('split','chunk','tensor_split'):
            for parent in ('leaf','add','mul'):
                rows.append(dict(shape=shape,axis=axis,layout='plain',method=method,parent=parent,flow='sum'))
    for parent in ('leaf','add','mul'):
        rows.append(dict(shape=(6,),axis=0,layout='plain',method='split',parent=parent,flow='sizes'))
    return rows


def main():
    parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    parser.add_argument('--binary',type=Path,required=True)
    parser.add_argument('--bindings',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args();args.output.mkdir(parents=True,exist_ok=False)
    sys.path.insert(0,str(args.bindings.resolve()))
    import heptatorch as h
    import torch
    torch.set_num_threads(1);torch.set_num_interop_threads(1)
    lock=json.loads((Path(__file__).resolve().parents[3]/'compatibility/pytorch-oracle-lock.json').read_text())['oracle']
    assert torch.__version__==lock['version'] and torch.version.git_version==lock['git_commit']
    assert torch.backends.cpu.get_cpu_capability()=='AVX2'
    pins={str(p.resolve()):sha(p) for p in args.bindings.rglob('*.py')}
    pins[str(args.binary.resolve())]=sha(args.binary)
    pins[str(Path(__file__).resolve())]=sha(__file__)
    torch_home=Path(torch.__file__).resolve().parent
    for p in (torch_home/'__init__.py',torch_home/'version.py',torch_home/'lib/libtorch_cpu.so'):
        pins[str(p)]=sha(p)
    rows=[]
    report={'schema':'heptatorch.partition-aggregate-differential.v1','status':'RUNNING','cases':rows,
            'pins':pins,'binary_sha256':sha(args.binary),'torch_version':torch.__version__,
            'torch_commit':torch.version.git_version,'cpu_capability':torch.backends.cpu.get_cpu_capability(),
            'exact_bytes_required':True,'exact_metadata_required':True}

    def tensor(session,reference,tracked=False):
        return session.from_bytes(reference.detach().contiguous().numpy().tobytes(),tuple(reference.shape),requires_grad=tracked)

    def observe(actual,expected,label,observations):
        if actual is None or expected is None:
            assert actual is None and expected is None,(label,'gradient presence')
            observations.append({'label':label,'native':None,'reference':None});return
        meta=actual.metadata()
        a={'bytes':actual.to_bytes().hex(),'shape':list(meta.shape),'strides':list(meta.strides),
           'offset':actual.storage_offset(),'requires_grad':meta.requires_grad,'is_leaf':meta.is_leaf,
           'version':meta.version,'dtype':str(meta.dtype)}
        b={'bytes':expected.detach().contiguous().numpy().tobytes().hex(),'shape':list(expected.shape),
           'strides':list(expected.stride()),'offset':expected.storage_offset(),'requires_grad':expected.requires_grad,
           'is_leaf':expected.is_leaf,'version':expected._version,'dtype':str(h.float32)}
        observations.append({'label':label,'native':a,'reference':b})
        assert a==b,(label,{key:(a[key],b[key]) for key in a if a[key]!=b[key]})

    for number,case in enumerate(cases()):
        row={'case':case,'number':number,'status':'RUNNING','observations':[]}
        trace=args.output/('case-%03d'%number)
        try:
            with h.TensorSession(args.binary,trace_directory=trace) as session:
                shape=case['shape'];count=math.prod(shape)
                rx=torch.tensor([((i*7)%23-11)/4 for i in range(count)],dtype=torch.float32).reshape(shape).requires_grad_()
                ry=torch.tensor([((i*11)%29+1)/8 for i in range(count)],dtype=torch.float32).reshape(shape).requires_grad_()
                x,y=tensor(session,rx,True),tensor(session,ry,True)
                if case['parent']=='leaf':a,b=x,rx
                elif case['parent']=='add':a,b=x+y,rx+ry
                else:a,b=x*y,rx*ry
                if case['layout']=='transpose':a,b=a.transpose(0,1),b.transpose(0,1)
                elif case['layout']=='offset':a,b=a.narrow(1,1,6),b.narrow(1,1,6)
                elif case['layout']=='overlap':a,b=a.as_strided((3,3),(1,1)),b.as_strided((3,3),(1,1))
                watched=[('x',x,rx)]
                if case['parent']!='leaf':watched.append(('y',y,ry))
                if a is not x:
                    a.retain_grad();b.retain_grad();watched.append(('parent',a,b))
                method,axis,flow=case['method'],case['axis'],case['flow']
                extent=b.shape[axis]
                argument=max(1,extent//3) if method=='split' else 3
                if flow=='sizes':argument=(0,2,0,4,0)
                elif flow=='single':argument=99 if method=='split' else 1
                parts=getattr(a,method)(argument,axis);refs=getattr(b,method)(argument,axis)
                assert len(parts)==len(refs)
                parent_meta=a.metadata()
                for index,(part,ref) in enumerate(zip(parts,refs)):
                    observe(part,ref,'view-%d'%index,row['observations'])
                    meta=part.metadata()
                    assert (meta.storage_id,meta.version_id)==(parent_meta.storage_id,parent_meta.version_id)
                selected=sorted(set((0,len(parts)-1)))
                for index in selected:
                    parts[index].retain_grad();refs[index].retain_grad()
                    watched.append(('piece-%d'%index,parts[index],refs[index]))
                if flow in ('sum','sizes'):
                    loss,reference=parts[0].sum(),refs[0].sum()
                    for part,ref in zip(parts[1:],refs[1:]):loss,reference=loss+part.sum(),reference+ref.sum()
                elif flow=='single':loss,reference=parts[0],refs[0]
                elif flow=='two_groups':
                    second=getattr(a,method)(argument,axis);other=getattr(b,method)(argument,axis)
                    loss,reference=parts[0]+second[-1],refs[0]+other[-1]
                else:loss,reference=parts[0]+parts[-1],refs[0]+refs[-1]
                count=reference.numel();seed_shape=tuple(reference.shape)
                words=case.get('words')
                if words and count:
                    raw=b''.join(struct.pack('<I',words[i%len(words)]) for i in range(count))
                    seed=torch.frombuffer(bytearray(raw),dtype=torch.float32).reshape(seed_shape)
                else:seed=torch.tensor([((i*13)%31-15)/8 for i in range(count)],dtype=torch.float32).reshape(seed_shape)
                native_seed=tensor(session,seed)
                row['seed_bytes']=native_seed.to_bytes().hex()
                for step in range(3):
                    if step==2:
                        for label,actual,expected in watched:actual.grad=None;expected.grad=None
                    loss.backward(native_seed,retain_graph=True);reference.backward(seed,retain_graph=True)
                    for label,actual,expected in watched:
                        observe(actual.grad,expected.grad,label+'-gradient-'+str(step),row['observations'])
                assert session.audit()
            terminal=json.loads((trace/'transport.json').read_text())
            assert terminal['exit_code']==0 and terminal['clean_eof']
            row.update(status='PASS',frames=terminal['completed_frames'],clean_eof=True)
        except Exception as error:
            row.update(status='FAIL',error=repr(error))
        rows.append(row)
        with (args.output/'cases.jsonl').open('a') as stream:stream.write(json.dumps(row,sort_keys=True)+'\n')
        print(json.dumps({'case':number,'status':row['status'],'error':row.get('error')}),flush=True)
    assert all(sha(path)==digest for path,digest in pins.items()),'bound input changed'
    passed=sum(row['status']=='PASS' for row in rows)
    report.update(status='PASS' if passed==len(rows) else 'FAIL',passed=passed,failed=len(rows)-passed,
                  input_bindings_unchanged=True,frames=sum(row.get('frames',0) for row in rows))
    (args.output/'report.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
    print(json.dumps({key:report[key] for key in ('status','passed','failed','frames','binary_sha256')}))
    return 0 if report['status']=='PASS' else 1


if __name__=='__main__':
    raise SystemExit(main())
