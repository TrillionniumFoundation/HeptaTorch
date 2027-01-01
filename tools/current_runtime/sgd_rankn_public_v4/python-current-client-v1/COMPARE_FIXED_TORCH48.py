#!/usr/bin/env python3
"""Run fixed Torch SGD and compare against the retained native48 observations."""
import argparse,hashlib,json,math,os,resource,signal,struct,sys,time,traceback
from pathlib import Path
MANIFEST_SHA='87275efa6cea977c08150b11fca0136cc0db08a96ab09c6f0aec365920496352'
NATIVE_SHA='5e8f2dc7e6bfd63d8bc6bd816975815d3052fae0f3685e37c99f0efc133cd8a9'
CASES_SHA='a143628f3aec2cee12f979dbe22ede574ecaacec2c4345aaf7097aa638fcc6e6'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def need(x,m):
    if not x:raise AssertionError(m)
def enc(j):return(json.dumps(j,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
def fixed(p,sha):
    raw=p.read_bytes();need(hashlib.sha256(raw).hexdigest()==sha,'complete fixed input '+str(p));return raw
def main():
    ap=argparse.ArgumentParser(allow_abbrev=False)
    for k in ('site','manifest','cases','native-report','output'):ap.add_argument('--'+k,type=Path,required=True)
    a=ap.parse_args();a.output.mkdir(parents=True,exist_ok=False)
    resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));os.nice(max(0,19-os.nice(0)))
    def expired(*unused):raise TimeoutError('fixed 120-second reference wall limit')
    signal.signal(signal.SIGALRM,expired);signal.alarm(120);start=time.monotonic();cpu=time.process_time()
    manifest_raw=fixed(a.manifest,MANIFEST_SHA);manifest=json.loads(manifest_raw)
    native_raw=fixed(a.native_report,NATIVE_SHA);native=json.loads(native_raw)
    cases_raw=fixed(a.cases,CASES_SHA);cases=json.loads(cases_raw)['cases']
    def check_site():
        total=0
        for rel,w in manifest.items():
            need(not Path(rel).is_absolute() and '..' not in Path(rel).parts,'safe fixed site member')
            p=a.site/rel;s=p.stat();need(p.is_file() and not p.is_symlink() and s.st_size==w['bytes'],'whole fixed site extent')
            with p.open('rb') as f:h=hashlib.file_digest(f,'sha256').hexdigest()
            need(h==w['sha256'],'complete fixed site content');total+=s.st_size
        need(len(manifest)==15400 and total==794430212,'complete installed reference population')
        return dict(files=len(manifest),bytes=total,manifest=pin(manifest_raw))
    report=dict(schema='heptatorch.current-client48.fresh-fixed-Torch-comparison.v1',status='FAIL',Torch_executed=False,native_HIA_executed=False,source_VM_executed=False,original_native_capture=pin(native_raw),original_cases=pin(cases_raw),rows=[],limits=dict(CPU=90,wall=120,AS=2147483648,nice=19),full_PyTorch=False)
    try:
        need(native['status']=='PASS_ALL48_REAL_NATIVE_RANKN_SGD_API_CASES' and len(cases)==len(native['cases'])==48,'fixed complete successful native cohort')
        report['site_before']=check_site()
        for name in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS','NUMEXPR_NUM_THREADS','VECLIB_MAXIMUM_THREADS'):os.environ[name]='1'
        os.environ['ATEN_CPU_CAPABILITY']='avx2';sys.path.insert(0,str(a.site))
        import torch
        report['Torch_executed']=True
        need(torch.__version__=='2.15.0+cpu' and torch.version.git_version=='d0f2af8b66b20da4baa50644c0cd3f887a2eae2e','exact fixed wheel version and source')
        torch.set_num_threads(1);torch.set_num_interop_threads(1)
        need(torch._C._get_cpu_capability()=='AVX2','fixed AVX2 execution')
        report['reference']=dict(torch=torch.__version__,git=torch.version.git_version,capability=torch._C._get_cpu_capability(),threads=torch.get_num_threads(),interop_threads=torch.get_num_interop_threads(),python=sys.version,source_target_commit='31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457',same_target_commit_claimed=False,system_dynamic_library_closure_qualified=False)
        def raw(t,code):
            words=t.detach().contiguous().reshape(-1).view(torch.int32 if code==0 else torch.int64).tolist()
            return struct.pack('<'+('i' if code==0 else 'q')*len(words),*words).hex()
        comparisons=0
        for case,observed in zip(cases,native['cases']):
            need(case==observed['input'] and case['case']==observed['case'],'complete native case binding')
            shape=tuple(case['shape']);n=math.prod(shape);code=case['dtype'];dtype=torch.float32 if code==0 else torch.float64
            p=torch.tensor([2. if i%2==0 else -4. for i in range(n)],dtype=dtype).reshape(shape).requires_grad_()
            g=torch.tensor([.5 if i%2==0 else -.25 for i in range(n)],dtype=dtype).reshape(shape)
            opt=torch.optim.SGD([p],**case['config'],foreach=False,fused=False)
            before=raw(p,code);opt.step();need(raw(p,code)==before and not opt.state,'Torch undefined-gradient no-op')
            p.grad=g;row=dict(case=case['case'],input=case,snapshots=[]);report['rows'].append(row)
            for step in range(2):
                calls=[]
                def closure():calls.append(torch.is_grad_enabled());return ('closure',case['case'],step)
                result=opt.step(closure if step==1 else None)
                if step==1:need(calls==[True] and result==('closure',case['case'],step),'Torch closure and return semantics')
                buffer=opt.state.get(p,{}).get('momentum_buffer')
                values=dict(step=step,parameter_bytes_hex=raw(p,code),gradient_bytes_hex=raw(g,code),momentum_bytes_hex=None if buffer is None else raw(buffer,code))
                row['snapshots'].append(values)
                for field in ('parameter_bytes_hex','gradient_bytes_hex','momentum_bytes_hex'):
                    need(values[field]==observed['snapshots'][step][field],f'exact native/Torch {field} case {case["case"]} step {step}')
                    comparisons+=1
            saved=opt.state_dict();restored=torch.optim.SGD([p],lr=.5,foreach=False,fused=False);restored.load_state_dict(saved)
            need(restored.param_groups[0]['lr']==case['config']['lr'],'Torch checkpoint scalar restoration')
            restored.zero_grad(set_to_none=False);need(p.grad is not None and raw(p.grad,code)=='00'*(n*(4 if code==0 else 8)),'Torch zero-gradient binding')
            restored.zero_grad();need(p.grad is None,'Torch unset-gradient binding')
            before=raw(p,code);restored.step();need(raw(p,code)==before,'Torch no-op after gradient unset')
            row['status']='PASS'
        need(fixed(a.native_report,NATIVE_SHA)==native_raw and fixed(a.cases,CASES_SHA)==cases_raw and fixed(a.manifest,MANIFEST_SHA)==manifest_raw,'all original captured inputs unchanged')
        report['site_after']=check_site();need(report['site_after']==report['site_before'],'complete fixed site unchanged')
        report.update(status='PASS_ALL48_FIXED_TORCH_AND_RETAINED_NATIVE_API_VALUES',completed_cases=len(cases),complete_snapshot_fields_compared=comparisons,original_native_rerun=False)
    except BaseException as e:report['failure']=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
    finally:
        signal.alarm(0);report.update(CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start)
        b=enc(report)
        with (a.output/'REPORT.json').open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())
        need((a.output/'REPORT.json').read_bytes()==b,'whole saved reference report')
        print(json.dumps(dict(status=report['status'],report=pin(b),rows=len(report['rows']),CPU_seconds=report['CPU_seconds'],wall_seconds=report['wall_seconds'],failure=report.get('failure')),sort_keys=True),flush=True)
    return 0 if report['status']=='PASS_ALL48_FIXED_TORCH_AND_RETAINED_NATIVE_API_VALUES' else 1
if __name__=='__main__':raise SystemExit(main())
