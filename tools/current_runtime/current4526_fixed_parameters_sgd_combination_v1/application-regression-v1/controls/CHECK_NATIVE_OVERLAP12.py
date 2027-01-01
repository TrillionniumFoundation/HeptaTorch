#!/usr/bin/env python3
"""Compare independent real HIA and fixed Torch optimizer group lifecycles."""
import argparse,hashlib,json,math,os,resource,signal,struct,sys,time,traceback
from pathlib import Path
IMAGE='7db415a81adcaf5d820bbfefc98a762eedddd3983ac80194672cbfad9c6b364a'
OPTIM='0dca595e1fb925080ebbb40b4fb1bc2b97ec8def4c24bcc5a09f9fbd55138812'
MANIFEST='87275efa6cea977c08150b11fca0136cc0db08a96ab09c6f0aec365920496352'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(j):return(json.dumps(j,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
def need(x,m):
    if not x:raise AssertionError(m)
def main():
    ap=argparse.ArgumentParser(allow_abbrev=False)
    for n in ('client','image','site','manifest','cases','output'):ap.add_argument('--'+n,type=Path,required=True)
    a=ap.parse_args();a.output.mkdir(parents=True,exist_ok=False)
    resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));os.nice(max(0,19-os.nice(0)))
    def expired(*unused):raise TimeoutError('fixed 120-second mixed-group cohort limit')
    signal.signal(signal.SIGALRM,expired);signal.alarm(120);start=time.monotonic();cpu=time.process_time()
    raw=a.cases.read_bytes();cases=json.loads(raw)['cases'];manifest_raw=a.manifest.read_bytes();need(pin(manifest_raw)['sha256']==MANIFEST,'fixed installed reference manifest');manifest=json.loads(manifest_raw)
    report=dict(schema='heptatorch.real-native-and-fixed-Torch.repaired-overlap-write-order.v1',status='FAIL',native_HIA_executed=False,Torch_executed=False,source_VM_executed=False,full_PyTorch=False,aggregate_cgroup_qualification=False,case_input=pin(raw),cases=[],mismatches=[])
    def site():
        for rel,w in manifest.items():
            p=a.site/rel;need(p.is_file() and not p.is_symlink() and p.stat().st_size==w['bytes'],'complete reference site extent')
            with p.open('rb') as f:need(hashlib.file_digest(f,'sha256').hexdigest()==w['sha256'],'complete reference site body')
        return dict(files=len(manifest),bytes=sum(x['bytes'] for x in manifest.values()),manifest=pin(manifest_raw))
    try:
        need(len(cases)==12,'twelve exact mixed-group and internal-overlap scenarios')
        report['site_before']=site();client_before={p.name:pin(p.read_bytes()) for p in (a.client/'heptatorch').glob('*.py')}
        need(len(client_before)==14 and client_before['optim.py']['sha256']==OPTIM,'complete fixed current client')
        need(pin(a.image.read_bytes())['sha256']==IMAGE,'complete fixed actual3d4d6ce9 image')
        for k in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS','NUMEXPR_NUM_THREADS','VECLIB_MAXIMUM_THREADS'):os.environ[k]='1'
        os.environ['ATEN_CPU_CAPABILITY']='avx2';sys.path.insert(0,str(a.site));import torch
        need(torch.__version__=='2.15.0+cpu' and torch.version.git_version=='d0f2af8b66b20da4baa50644c0cd3f887a2eae2e','exact fixed Torch reference')
        torch.set_num_threads(1);torch.set_num_interop_threads(1);need(torch._C._get_cpu_capability()=='AVX2','fixed AVX2 reference');report['Torch_executed']=True
        sys.path.insert(0,str(a.client));import heptatorch as h
        def tensor(spec,which,session,gradient=False):
            code=spec['dtype'];values=spec['gradient'] if gradient else spec['values'];shape=tuple(spec['shape']);overlap=spec['overlap'] and not gradient
            if values is None:return None
            dtype=(h.float32 if code==0 else h.float64) if which=='native' else (torch.float32 if code==0 else torch.float64)
            if which=='native':
                payload=struct.pack('<'+('f' if code==0 else 'd')*len(values),*values)
                t=session.from_bytes(payload,(len(values),) if overlap else shape,dtype=dtype,requires_grad=False)
            else:t=torch.tensor(values,dtype=dtype).reshape((len(values),) if overlap else shape)
            if overlap:t=t.as_strided(shape,(0,)*len(shape)).detach()
            if not gradient:t.requires_grad_(True)
            return t
        def data(t,which,code):
            if t is None:return None
            if which=='native':return t.to_bytes().hex()
            values=t.detach().contiguous().reshape(-1).view(torch.int32 if code==0 else torch.int64).tolist()
            return struct.pack('<'+('i' if code==0 else 'q')*len(values),*values).hex()
        def snap(params,opt,specs,which):
            rows=[]
            for i,(p,spec) in enumerate(zip(params,specs)):
                state=opt.state.get(p,{});b=state.get('momentum_buffer')
                rows.append(dict(parameter=i,parameter_hex=data(p,which,spec['dtype']),parameter_version=p._version,gradient_hex=data(p.grad,which,spec['dtype']),state_present=p in opt.state,state_keys=sorted(state),momentum_hex=data(b,which,spec['dtype']),momentum_version=None if b is None else b._version,momentum_shape=None if b is None else list(b.shape)))
            return rows
        def exercise(case,which,session):
            params=[tensor(s,which,session) for s in case['parameters']]
            grads=[tensor(s,which,session,True) for s in case['parameters']]
            for p,g in zip(params,grads):p.grad=g
            groups=[dict(params=[params[i] for i in g['indices']],**g['options']) for g in case['groups']]
            opt=h.optim.SGD(groups) if which=='native' else torch.optim.SGD(groups,foreach=False,fused=False)
            for p,spec in zip(params,case['parameters']):
                if 'initial_momentum' in spec:
                    if spec.get('initial_momentum_overlap',False):
                        buffer_spec=dict(spec,values=spec['initial_momentum'],overlap=True)
                        buf=tensor(buffer_spec,which,session,False)
                        buf.requires_grad_(False)
                    else:
                        buffer_spec=dict(spec,gradient=spec['initial_momentum'],overlap=False)
                        buf=tensor(buffer_spec,which,session,True)
                    opt.state[p]={'momentum_buffer':buf}
            rows=[dict(action='initial',state=snap(params,opt,case['parameters'],which))]
            for number,action in enumerate(case['actions']):
                error=None;calls=[];returned=None
                try:
                    if action['kind']=='step':
                        def closure():calls.append(h.is_grad_enabled() if which=='native' else torch.is_grad_enabled());return ('closure',case['name'],number)
                        returned=opt.step(closure)
                    elif action['kind']=='unset_gradient':params[action['parameter']].grad=None
                    elif action['kind']=='set_lr':opt.param_groups[action['group']]['lr']=action['value']
                    else:raise AssertionError('unknown fixed action')
                except Exception as e:error=dict(type=type(e).__name__,message=str(e))
                rows.append(dict(action=action,error=error,closure_calls=calls,returned=returned,state=snap(params,opt,case['parameters'],which)))
            return rows
        for index,case in enumerate(cases):
            row=dict(case=index,name=case['name'],plan=case);report['cases'].append(row)
            row['torch']=exercise(case,'torch',None)
            with h.TensorSession(a.image,expected_sha256=IMAGE,trace_directory=a.output/f'case-{index:02d}',timeout=15) as session:
                report['native_HIA_executed']=True;row['native']=exercise(case,'native',session)
            need(len(row['torch'])==len(row['native']),'complete action populations')
            for number,(expected,actual) in enumerate(zip(row['torch'],row['native'])):
                for key in expected:
                    if expected[key]!=actual[key]:report['mismatches'].append(dict(case=index,action=number,field=key,torch=expected[key],native=actual[key]))
            row['status']='PASS' if not any(x['case']==index for x in report['mismatches']) else 'FAIL'
        report['site_after']=site();need(report['site_before']==report['site_after'],'complete reference site unchanged')
        need(client_before=={p.name:pin(p.read_bytes()) for p in (a.client/'heptatorch').glob('*.py')} and a.cases.read_bytes()==raw and pin(a.image.read_bytes())['sha256']==IMAGE,'all current client, plan and native image unchanged')
        report.update(status='PASS_ALL12_REAL_NATIVE_AND_TORCH_OVERLAP_WRITE_ORDER' if not report['mismatches'] else 'FAIL_ACTUAL_NATIVE_TORCH_OVERLAP_WRITE_ORDER',completed_cases=len(cases),reference=dict(torch=torch.__version__,git=torch.version.git_version,capability='AVX2',threads=1),client_inputs=client_before)
    except BaseException as e:report['failure']=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
    finally:
        signal.alarm(0);report.update(CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,limits=dict(CPU=90,wall=120,outer=150,AS=2147483648,nice=19))
        body=enc(report)
        with (a.output/'REPORT.json').open('xb') as f:f.write(body);f.flush();os.fsync(f.fileno())
        print(json.dumps(dict(status=report['status'],cases=len(report['cases']),mismatches=len(report['mismatches']),report=pin(body),CPU_seconds=report['CPU_seconds'],wall_seconds=report['wall_seconds'],failure=report.get('failure')),sort_keys=True),flush=True)
    return 0 if report['status']=='PASS_ALL12_REAL_NATIVE_AND_TORCH_OVERLAP_WRITE_ORDER' else 1
if __name__=='__main__':raise SystemExit(main())
