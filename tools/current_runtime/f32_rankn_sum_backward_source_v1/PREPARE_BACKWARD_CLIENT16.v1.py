#!/usr/bin/env python3
"""Add one tracked default-sum route; keep the complete a79 inference branch."""
import argparse,ast,hashlib,json,os,resource,signal,time
from pathlib import Path
MANIFEST={'bytes':3088,'sha256':'bac099883298bffd3d3f06aabe549f4d06ce88fa2f2a7dbeb65232f8204e0870'}
OLD='''            if (operation == 7 and dim is None and not keep
                    and meta.dtype is float32 and 5 <= rank <= 64
                    and not meta.requires_grad):
                return wrap_result(native_command(63328, 1, handle, 0, 0, 0, 0, 0))
'''
INSERT='''            if (operation == 7 and dim_omitted and not keep
                    and meta.dtype is float32 and 5 <= rank <= 64
                    and meta.requires_grad):
                return wrap_result(native_command(63328, 2, handle, 0, 0, 0, 0, 0))
'''
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'git_blob_sha':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()}
def need(v,m):
    if not v:raise AssertionError(m)
def enc(j):return(json.dumps(j,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb')as f:need(f.write(b)==len(b),'whole exclusive write');f.flush();os.fsync(f.fileno())
    need(p.read_bytes()==b,'whole readback');return pin(b)
def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    for n in ('client','manifest','output'):p.add_argument('--'+n,type=Path,required=True)
    a=p.parse_args();need(not a.output.exists(),'new identity');a.output.mkdir(parents=True);t=time.monotonic();c=time.process_time()
    report={'schema':'heptatorch.f32-rankn-sum-backward.client16.v1','status':'FAIL','native_executed':False,'Torch_executed':False,'source_VM_executed':False,'backward_qualification':False}
    try:
        resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.signal(signal.SIGALRM,lambda *_:(_ for _ in()).throw(TimeoutError('original15wall')));signal.alarm(15);need(os.nice(0)==19,'nice19')
        mb=a.manifest.read_bytes();need({k:pin(mb)[k]for k in MANIFEST}==MANIFEST,'complete a79 client manifest');m=json.loads(mb);need(len(m)==16,'sixteen original files')
        need(sorted(m)==sorted(p.relative_to(a.client).as_posix()for p in a.client.rglob('*.py')),'whole Python population')
        before={n:(a.client/n).read_bytes()for n in m};need(all(pin(b)==m[n]for n,b in before.items()),'all16 complete parent bytes')
        old=before['_tensor.py'].decode();start=old.index('    def _reduce(');end=old.index('\n    def sum(',start);body=old[start:end]
        need(body.count(OLD)==1,'complete original inference branch');bodynew=body.replace(OLD,OLD+INSERT);new=old[:start]+bodynew+old[end:]
        need(new.count(INSERT)==1 and new.replace(INSERT,'')==old,'whole file inverse')
        need(ast.dump(ast.parse(new.replace(INSERT,'')),include_attributes=False)==ast.dump(ast.parse(old),include_attributes=False),'all original AST retained')
        branch=ast.parse('def f():\n'+INSERT.replace('            ','    ')).body[0].body[0]
        need(isinstance(branch,ast.If)and len(branch.body)==1 and isinstance(branch.body[0],ast.Return),'single native dispatch addition')
        need(not any(isinstance(x,ast.BinOp)for x in ast.walk(branch)),'no Python numeric implementation')
        after=dict(before);after['_tensor.py']=new.encode();manifest={n:pin(b)for n,b in after.items()}
        for n,b in after.items():compile(b,n,'exec');put(a.output/'client'/'heptatorch'/n,b)
        mp=put(a.output/'CLIENT16_MANIFEST.json',enc(manifest))
        rp=put(a.output/'COMPLETE_CLIENT_RELATION.json',enc({'schema':'heptatorch.f32-rankn-sum-backward.client16-full-inverse.v1','manifest_before':m,'manifest_after':manifest,'tensor_before':old,'tensor_after':new,'complete_reduce_before':body,'complete_reduce_after':bodynew,'only_added_block':INSERT,'original_inference_block':OLD,'all_other15_files_identical':True,'all_original_AST_after_removing_added_block_identical':True,'native_protocol':[63328,2,'public_tensor_handle',0,0,0,0,0],'scope':'F32 rank5..64 requires_grad=True; omitted dim default whole sum only; native full parent predicates retained','Python_performs_no_reduction_or_gradient_arithmetic':True,'native_qualification_inherited':False}))
        need(a.manifest.read_bytes()==mb and all((a.client/n).read_bytes()==b for n,b in before.items()),'final full parent read')
        used=time.process_time()-c;wall=time.monotonic()-t;need(used<=10 and wall<=15,'original resources');signal.alarm(0)
        report.update(status='PASS_CLIENT16_COMPLETE_BYTES_AST_AND_INVERSE_ONLY',manifest=mp,relation=rp,tensor=pin(new.encode()),unchanged_files=15,CPU_seconds=used,wall_seconds=wall)
    except BaseException as e:report.update(error_type=type(e).__name__,error=str(e),CPU_seconds=time.process_time()-c,wall_seconds=time.monotonic()-t);raise
    finally:put(a.output/'REPORT.json',enc(report));print(json.dumps({'status':report['status'],'report':pin(enc(report))}),flush=True)
if __name__=='__main__':main()
