#!/usr/bin/env python3
"""Observe fixed PyTorch scheduler API behavior under the original reference bound."""
import argparse,copy,hashlib,json,os,resource,signal,struct,sys,time,traceback,warnings
from pathlib import Path
from collections import Counter
MANIFEST_SHA='d420dc19cb825ec7ee674bdfa4a3968e68ff968bfcef21776675b1a0a0d632f8'
SOURCES=('torch/optim/lr_scheduler.py','torch/optim/sgd.py','torch/optim/adam.py','torch/optim/adamw.py','torch/optim/rmsprop.py','torch/optim/adagrad.py','torch/optim/optimizer.py','torch/optim/__init__.py','torch-2.15.0+cpu.dist-info/licenses/LICENSE')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(v):return(json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
def need(v,m):
    if not v:raise AssertionError(m)
def physical(p):
    s=p.lstat();return{k:getattr(s,k)for k in('st_dev','st_ino','st_mode','st_nlink','st_uid','st_gid','st_size','st_mtime_ns','st_ctime_ns')}
def write(p,b):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb')as f:f.write(b)
    need(p.read_bytes()==b,'complete output readback')
def scalar(v):
    if v['type']=='bool':return v['value']
    if v['type']=='int':return int(v['value'])
    need(v['type']=='float','typed scalar tag');return struct.unpack('<d',bytes.fromhex(v['bits']))[0]
def make_milestones(spec):
    if spec['kind']=='mapping':
        return {scalar(k):scalar(v)for k,v in spec['items']}
    values=[scalar(v)for v in spec['items']]
    if spec['kind']=='list':return values
    if spec['kind']=='tuple':return tuple(values)
    if spec['kind']=='generator':return (v for v in values)
    raise ValueError('unrecognized fixed milestone container')

def main():
    ap=argparse.ArgumentParser(allow_abbrev=False)
    for k in ('site','manifest','plan','output'):ap.add_argument('--'+k,type=Path,required=True)
    ap.add_argument('--plan-sha256',required=True);a=ap.parse_args();a.output.mkdir(parents=True,exist_ok=False)
    resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(120);os.nice(max(0,19-os.nice(0)))
    start,cpu=time.monotonic(),time.process_time();report=dict(schema='heptatorch.native-multistep-lr.twenty-four.actual-fixed-torch.v1',status='FAIL',Torch_executed=False,HIA_executed=False,ordinary_public_API_only=True,cases=[],power_cases=[],source_files=[],aggregate_cgroup_qualification=False);bound=[]
    def read(p,sha):
        need(p.is_absolute()and p.is_file()and not p.is_symlink(),'absolute regular input');st=physical(p);b=p.read_bytes();need(physical(p)==st and pin(b)['sha256']==sha,'whole fixed input '+str(p));bound.append(dict(path=str(p),physical=st,content=pin(b)));return b
    try:
        mr=read(a.manifest,MANIFEST_SHA);manifest=json.loads(mr);pr=read(a.plan,a.plan_sha256);plan=json.loads(pr);need(len(plan['cases'])==24 and len(plan['power_cases'])==0,'complete predeclared populations')
        def site():
            need({str(p.relative_to(a.site))for p in a.site.rglob('*')if p.is_file()}==set(manifest),'complete site population')
            for name,want in manifest.items():
                p=a.site/name;st=p.stat();need(not p.is_symlink()and st.st_size==want['bytes'],'regular installed role');need([str(st.st_dev),str(st.st_ino),str(st.st_mode),str(st.st_size),str(st.st_mtime_ns),str(st.st_ctime_ns)]==want['physical_decimal_strings'],'this new localized site physical identity')
                with p.open('rb')as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
                need(sha==want['sha256']and p.stat()==st,'whole stable installed bytes')
            return dict(files=len(manifest),bytes=sum(x['bytes']for x in manifest.values()),manifest=pin(mr))
        report['site_before']=site()
        for name in SOURCES:
            b=read(a.site/name,manifest[name]['sha256']);write(a.output/'fixed-source'/name,b);report['source_files'].append(dict(path=name,content=pin(b)))
        for name in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS','NUMEXPR_NUM_THREADS','VECLIB_MAXIMUM_THREADS'):os.environ[name]='1'
        os.environ['ATEN_CPU_CAPABILITY']='avx2';sys.path.insert(0,str(a.site))
        import torch
        need(torch.__version__=='2.15.0+cpu'and torch.version.git_version=='d0f2af8b66b20da4baa50644c0cd3f887a2eae2e','fixed Torch actual version')
        torch.set_num_threads(1);torch.set_num_interop_threads(1);need(torch._C._get_cpu_capability()=='AVX2','actual AVX2')
        report.update(Torch_executed=True,reference=dict(torch=torch.__version__,git=torch.version.git_version,capability=torch._C._get_cpu_capability(),threads=torch.get_num_threads(),interop_threads=torch.get_num_interop_threads(),python=sys.version,executable=sys.executable,plan=pin(pr)))
        def encode(x):
            if isinstance(x,torch.Tensor):
                need(x.dtype in(torch.float64,torch.float32)and x.device.type=='cpu','F64 parameters/moments and F32 Adam step')
                fmt,name=('<d','float64')if x.dtype is torch.float64 else('<f','float32')
                return dict(type='Tensor',dtype=name,shape=list(x.shape),stride=list(x.stride()),version=x._version,requires_grad=x.requires_grad,is_leaf=x.is_leaf,storage_offset=x.storage_offset(),storage_hex=bytes(x.untyped_storage()).hex(),logical_hex=b''.join(struct.pack(fmt,v)for v in x.detach().reshape(-1).tolist()).hex())
            if type(x)is float:return dict(type='float',bits=struct.pack('<d',x).hex())
            if type(x)is int:return dict(type='int',value=str(x))
            if type(x)is bool:return dict(type='bool',value=x)
            if x is None:return dict(type='None')
            if isinstance(x,str):return dict(type='str',value=x)
            if isinstance(x,(list,tuple)):return dict(type=type(x).__name__,items=[encode(v)for v in x])
            if isinstance(x,Counter):return dict(type='Counter',items=[[encode(k),encode(v)]for k,v in x.items()])
            if isinstance(x,dict):return dict(type='dict',items=[[encode(k),encode(v)]for k,v in x.items()])
            raise TypeError('unrecorded value '+type(x).__name__)
        def error(e):return dict(type=type(e).__name__,message=str(e),args=encode(e.args))
        for case in plan['cases']:
            item=dict(case=case['case'],label=case['label'],spec=case,status='FAIL_RECORDING',stages=[]);report['cases'].append(item)
            params=[];groups=[];opt=None;scheduler=None;second=None;saved=None
            try:
                for index,lr in enumerate(case['lrs']):
                    p=torch.tensor(plan['initial_parameter'],dtype=torch.float64,requires_grad=True);p.grad=torch.tensor(plan['gradient'],dtype=torch.float64);params.append(p);g=dict(params=[p],lr=scalar(lr))
                    if case['initial_lrs'] is not None:g['initial_lr']=scalar(case['initial_lrs'][index])
                    groups.append(g)
                cls=getattr(torch.optim,case['optimizer']);opt=cls(groups,foreach=False)
                def snapshot(label,exc=None,warns=(),result=None):
                    row=dict(label=label,parameters=[encode(p)for p in params],gradients=[encode(p.grad)for p in params],group_options=[encode({k:v for k,v in g.items()if k!='params'})for g in opt.param_groups],optimizer_state_dict=encode(opt.state_dict()),scheduler_state=None if scheduler is None else encode(scheduler.state_dict()),second_scheduler_state=None if second is None else encode(second.state_dict()),last_lr=None if scheduler is None else encode(scheduler.get_last_lr()),warnings=[dict(category=w.category.__name__,message=str(w.message))for w in warns],exception=exc,result=encode(result),step_wrapped=hasattr(opt.step,'_wrapped_by_lr_sched'),optimizer_called=getattr(opt,'_opt_called',False));item['stages'].append(row)
                with warnings.catch_warnings(record=True)as ws:
                    warnings.simplefilter('always')
                    try:scheduler=torch.optim.lr_scheduler.MultiStepLR(opt,milestones=make_milestones(case['milestones']),gamma=scalar(case['gamma']),last_epoch=case['last_epoch']);ex=None
                    except BaseException as e:ex=error(e)
                snapshot('initial',ex,ws)
                if scheduler is not None:
                    for index,op in enumerate(case['actions']):
                        result=None;exc=None
                        with warnings.catch_warnings(record=True)as ws:
                            warnings.simplefilter('error'if op.get('warnings_error')else'always')
                            try:
                                name=op['action']
                                if name=='negative_default_constructor':result=torch.optim.SGD([params[0]],lr=-0.125,foreach=False)
                                elif name=='clear_groups':opt.param_groups.clear()
                                elif name=='optimizer_then_scheduler':opt.step();result=scheduler.step()
                                elif name=='optimizer':result=opt.step()
                                elif name=='scheduler':result=scheduler.step(op['epoch'])if'epoch'in op else scheduler.step()
                                elif name=='set_lr':opt.param_groups[op['group']]['lr']=scalar(op['value'])
                                elif name=='get_lr':result=scheduler.get_lr()
                                elif name=='save':saved=copy.deepcopy(dict(optimizer=opt.state_dict(),scheduler=scheduler.state_dict()))
                                elif name=='load':opt.load_state_dict(saved['optimizer']);scheduler.load_state_dict(saved['scheduler'])
                                elif name=='update_milestones':scheduler.milestones.update(make_milestones(op['milestones']))
                                elif name=='set_count':scheduler.milestones[scalar(op['key'])]=scalar(op['value'])
                                elif name=='milestones_alias':result=dict(type=type(scheduler.milestones).__name__,state_counter_alias=scheduler.state_dict()['milestones']is scheduler.milestones,has_step_size='step_size'in scheduler.state_dict())
                                elif name=='replace_step':
                                    previous=opt.step
                                    def replacement(*args,**kwargs):return previous(*args,**kwargs)
                                    opt.step=replacement
                                elif name=='second_scheduler':second=torch.optim.lr_scheduler.MultiStepLR(opt,milestones=make_milestones(op['milestones']),gamma=scalar(op['gamma']))
                                elif name=='optimizer_then_both':opt.step();scheduler.step();result=second.step()
                                elif name=='add_group':
                                    p=torch.tensor(plan['initial_parameter'],dtype=torch.float64,requires_grad=True);p.grad=torch.tensor(plan['gradient'],dtype=torch.float64);params.append(p);opt.add_param_group(dict(params=[p],lr=scalar(op['lr'])))
                                else:raise AssertionError('unrecognized action')
                            except BaseException as e:exc=error(e)
                        snapshot('%02d:%s'%(index,op['action']),exc,ws,result)
                item['status']='PASS_COMPLETE_REFERENCE_OBSERVATION'
            except BaseException as e:item['failure']=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
            raw=enc(item);write(a.output/('case-%02d.json'%case['case']),raw);print(json.dumps(dict(case=case['case'],status=item['status'],stages=len(item['stages']),content=pin(raw))),flush=True)
        p=torch.tensor([2.0],dtype=torch.float64,requires_grad=True);opt=torch.optim.SGD([p],lr=0.37,foreach=False);sch=torch.optim.lr_scheduler.MultiStepLR(opt,milestones=[])
        for spec in plan['power_cases']:
            sch.gamma=scalar(spec['gamma']);sch.step_size=spec['step_size'];sch.last_epoch=spec['epoch'];sch.base_lrs=[scalar(spec['base_lr'])]
            row=dict(spec=spec)
            try:row['value']=encode(sch._get_closed_form_lr());row['exception']=None
            except BaseException as e:row['value']=None;row['exception']=error(e)
            report['power_cases'].append(row)
        write(a.output/'POWER_REFERENCE.json',enc(report['power_cases']))
        report['site_after']=site();need(report['site_before']==report['site_after'],'complete installed site unchanged')
        for row in bound:
            p=Path(row['path']);need(physical(p)==row['physical']and pin(p.read_bytes())==row['content'],'whole original input after')
        report['input_bindings_before_after_equal']=bound
        need(len(report['cases'])==24 and all(r['status']=='PASS_COMPLETE_REFERENCE_OBSERVATION'for r in report['cases'])and len(report['power_cases'])==0,'all predeclared observations complete')
        report['status']='PASS_ACTUAL_FIXED_TORCH_MULTISTEP_REFERENCE'
    except BaseException as e:report['failure']=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
    report.update(completed_cases=len(report['cases']),passed_cases=sum(x['status']=='PASS_COMPLETE_REFERENCE_OBSERVATION'for x in report['cases']),completed_stages=sum(len(x['stages'])for x in report['cases']),completed_power_cases=len(report['power_cases']),CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,limits=dict(CPU=90,wall=120,outer=150,AS=2147483648,nice=19))
    if report['status'].startswith('PASS_')and(report['CPU_seconds']>90 or report['wall_seconds']>120):report['semantic_status']=report['status'];report['status']='FAIL_OBSERVED_RESOURCE_BOUND'
    raw=enc(report);write(a.output/'REPORT.json',raw);print(json.dumps(dict(status=report['status'],cases=report['completed_cases'],stages=report['completed_stages'],power_cases=report['completed_power_cases'],report=pin(raw),failure=report.get('failure'),CPU_seconds=report['CPU_seconds'],wall_seconds=report['wall_seconds'])),flush=True)
    return 0 if report['status'].startswith('PASS_')else 1
if __name__=='__main__':raise SystemExit(main())
