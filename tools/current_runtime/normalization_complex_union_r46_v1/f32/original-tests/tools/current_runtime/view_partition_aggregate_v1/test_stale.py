#!/usr/bin/env python3
"""Compare stale partition refusal and unchanged ordinary refresh with pinned Torch."""
import argparse,json,sys
from pathlib import Path
from test_partitions import sha

def main():
    p=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    for name in ('binary','bindings','output'):p.add_argument('--'+name,type=Path,required=True)
    a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False);sys.path.insert(0,str(a.bindings.resolve()))
    import heptatorch as h
    import torch
    torch.set_num_threads(1);torch.set_num_interop_threads(1)
    lock=json.loads((Path(__file__).resolve().parents[3]/'compatibility/pytorch-oracle-lock.json').read_text())['oracle']
    assert torch.__version__==lock['version'] and torch.version.git_version==lock['git_commit']
    assert torch.backends.cpu.get_cpu_capability()=='AVX2'
    pins={str(f.resolve()):sha(f) for f in a.bindings.rglob('*.py')}
    for f in (a.binary,Path(__file__),Path(__file__).with_name('test_partitions.py'),Path(torch.__file__).parent/'lib/libtorch_cpu.so'):
        pins[str(f.resolve())]=sha(f)
    cases=[(m,k,q) for m in ('split','chunk') for k in ('leaf','mul') for q in ('sum','narrow','prebuilt')]
    cases += [('narrow','leaf','ordinary'),('as_strided','leaf','ordinary')];rows=[]
    for i,(method,kind,flow) in enumerate(cases):
        row={'case':[method,kind,flow],'status':'RUNNING'};trace=a.output/('case-%02d'%i)
        try:
            with h.TensorSession(a.binary,trace_directory=trace) as s:
                x=s.tensor([1.,2.,3.,4.],requires_grad=True);rx=torch.tensor([1.,2.,3.,4.],requires_grad=True)
                t,r=(x,rx) if kind=='leaf' else (x*2,rx*2)
                if method in ('split','chunk'):vs,rs=getattr(t,method)(2),getattr(r,method)(2);v,q=vs[0],rs[0]
                elif method=='narrow':v,q=t.narrow(0,1,2),r.narrow(0,1,2)
                else:v,q=t.as_strided((2,),(1,),1),r.as_strided((2,),(1,),1)
                if flow=='prebuilt':loss,reference=v.sum(),q.sum()
                alias=t.detach();alias.fill_(3.)
                with torch.no_grad():r.fill_(3.)
                before=(t.to_bytes(),t.metadata().version)
                if flow in ('sum','narrow'):
                    try:q.sum() if flow=='sum' else q.narrow(0,0,1)
                    except RuntimeError as error:row['reference_error']=str(error)
                    else:raise AssertionError('Torch stale multi-output view accepted')
                    try:v.sum() if flow=='sum' else v.narrow(0,0,1)
                    except h.NativeError as error:assert error.status==6;row['native_error']=error.status
                    else:raise AssertionError('native stale multi-output view accepted')
                    assert (t.to_bytes(),t.metadata().version)==before and x.grad is None and rx.grad is None
                else:
                    if flow=='ordinary':loss,reference=v.sum(),q.sum()
                    loss.backward();reference.backward();g=x.grad;m=g.metadata()
                    actual={'bytes':g.to_bytes().hex(),'shape':list(m.shape),'strides':list(m.strides),'offset':g.storage_offset(),
                            'version':m.version,'requires_grad':m.requires_grad,'is_leaf':m.is_leaf}
                    expected={'bytes':rx.grad.detach().contiguous().numpy().tobytes().hex(),'shape':list(rx.grad.shape),
                              'strides':list(rx.grad.stride()),'offset':rx.grad.storage_offset(),'version':rx.grad._version,
                              'requires_grad':rx.grad.requires_grad,'is_leaf':rx.grad.is_leaf}
                    row.update(native_gradient=actual,reference_gradient=expected);assert actual==expected
                assert t.to_bytes()==r.detach().contiguous().numpy().tobytes() and t.metadata().version==r._version
                assert s.audit()
            terminal=json.loads((trace/'transport.json').read_text());assert terminal['exit_code']==0 and terminal['clean_eof']
            row.update(status='PASS',frames=terminal['completed_frames'],clean_eof=True)
        except Exception as error:row.update(status='FAIL',error=repr(error))
        rows.append(row);print(json.dumps(row),flush=True)
    assert all(sha(f)==digest for f,digest in pins.items())
    passed=sum(row['status']=='PASS' for row in rows)
    report={'schema':'heptatorch.partition-stale-refresh.v1','status':'PASS' if passed==len(rows) else 'FAIL',
            'cases':rows,'passed':passed,'failed':len(rows)-passed,'frames':sum(row.get('frames',0) for row in rows),
            'pins':pins,'all_input_bindings_unchanged':True,'binary_sha256':sha(a.binary),
            'torch_version':torch.__version__,'torch_commit':torch.version.git_version}
    (a.output/'report.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n');return int(passed!=len(rows))

if __name__=='__main__':raise SystemExit(main())
