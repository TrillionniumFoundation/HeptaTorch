#!/usr/bin/env python3
"""Exercise current HIA SGD through the real Python client and owned process."""
import argparse,hashlib,json,math,os,resource,signal,struct,sys,time,traceback
from fractions import Fraction
from pathlib import Path

IMAGE_SHA='0193559b3183d252b90ccfd4dfa93fa7b52c6e612836fb5528de061833001d8d'
OPTIM_SHA='c0a8abb602d48b5a9da942a03470376df9f141f2d5022018e8311fc6b9f2fc1d'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def need(x,m):
    if not x:raise AssertionError(m)
def put(p,j):
    raw=(json.dumps(j,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
    with p.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
    need(p.read_bytes()==raw,'complete result readback')
def physical(p):
    s=p.stat();return {k:getattr(s,'st_'+k) for k in ('dev','ino','mode','size','mtime_ns','ctime_ns')}
def binding(p):
    a=physical(p);b=p.read_bytes();need(a==physical(p),'stable whole input');return dict(path=str(p),physical=a,content=pin(b))
def packed(values,code):return struct.pack('<'+('f' if code==0 else 'd')*len(values),*map(float,values))
def expected(p,g,config,buffer):
    lr,mom,damp,decay=map(Fraction,(config['lr'],config['momentum'],config['dampening'],config['weight_decay']))
    e=[(-Fraction(y) if config['maximize'] else Fraction(y))+decay*Fraction(x) for x,y in zip(p,g)]
    if mom:
        b=list(e) if buffer is None else [mom*x+(1-damp)*y for x,y in zip(buffer,e)]
        d=[x+mom*y for x,y in zip(e,b)] if config['nesterov'] else b
    else:b=buffer;d=e
    return [Fraction(x)-lr*y for x,y in zip(p,d)],b
def frames(raw,magic):
    rows=[];at=0
    while at<len(raw):
        need(at+16<=len(raw),'whole outer header');m,n=struct.unpack_from('<8sQ',raw,at);need(m==magic and at+16+n<=len(raw),'whole outer frame');rows.append(raw[at+16:at+16+n]);at+=16+n
    need(at==len(raw),'outer EOF');return rows
def audit_trace(path):
    requests=frames((path/'requests.frames.bin').read_bytes(),b'HTOWNR01')
    responses=frames((path/'responses.frames.bin').read_bytes(),b'HTOWNS01')
    events=[json.loads(s) for s in (path/'frames.jsonl').read_text().splitlines()]
    need(len(requests)==len(responses)==len(events),'complete request/reply/event association')
    v4=0
    for index,(q,r,event) in enumerate(zip(requests,responses,events)):
        need(event['frame']==index+1,'monotone native frame identity')
        count=struct.unpack_from('<Q',q,8)[0]
        for i in range(count):
            op,version=struct.unpack_from('<2Q',q,32+64*i)
            if op==61130 and version==4:
                need(count==1 and len(q)==144,'version4 one complete parameter frame')
                need(struct.unpack_from('<4Q',q,32)[3]>=0,'complete momentum handle field')
                need(struct.unpack_from('<3Q',r,8)==(3,1,0),'successful complete application response')
                need(struct.unpack_from('<4Q',r,32)[0:2]==(61130,0),'exact SGD response opcode')
                need(struct.unpack_from('<4Q',r,32)[3]==16 and len(r)==80,'exact complete SGD response extent')
                need(struct.unpack_from('<2Q',r,64)==(4,0),'exact SGD version4 semantic success')
                v4+=1
    t=json.loads((path/'transport.json').read_bytes())
    need(t['process_stopped'] and t['clean_eof'] and t['exit_code']==0 and not t['cleanup_errors'],'actual native reaped with complete EOF')
    need(t['attempted_frames']==t['completed_frames']==len(requests),'no incomplete request or retry')
    need(t['stderr']['bytes']==0 and t['stdout_after_responses']['bytes']==0,'empty extra native streams')
    return dict(frames=len(requests),version4_frames=v4,transport=pin((path/'transport.json').read_bytes()),complete_streams={p.name:pin(p.read_bytes()) for p in path.iterdir() if p.is_file()})
def main():
    ap=argparse.ArgumentParser(allow_abbrev=False)
    for n in ('client','image','cases','output'):ap.add_argument('--'+n,type=Path,required=True)
    a=ap.parse_args();a.output.mkdir(parents=True,exist_ok=False)
    resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));os.nice(max(0,19-os.nice(0)))
    def expired(*unused):raise TimeoutError('original 120-second API cohort wall limit')
    signal.signal(signal.SIGALRM,expired);signal.alarm(120)
    start=time.monotonic();cpu=time.process_time();report=dict(schema='heptatorch.current-client14.rankn-SGD.actual-native-api.v1',status='FAIL',native_executed=False,Torch_executed=False,source_VM_executed=False,full_PyTorch=False,aggregate_cgroup_qualification=False,original_source_session11116='UNKNOWN',cases=[],limits=dict(CPU_seconds=90,wall_seconds=120,outer_seconds=150,AS_bytes=2147483648,nice=19))
    paths=sorted((a.client/'heptatorch').glob('*.py'))+[a.image,a.cases,Path(__file__).resolve()]
    initial=[binding(p) for p in paths];report['whole_inputs_before']=initial
    try:
        need(len(paths)==17,'whole14 client sources and three fixed inputs')
        need(pin(a.image.read_bytes())['sha256']==IMAGE_SHA and a.image.stat().st_size==16441344,'whole actual38b5 compact native image')
        need(pin((a.client/'heptatorch/optim.py').read_bytes())['sha256']==OPTIM_SHA,'whole reviewed new frontend')
        cases=json.loads(a.cases.read_bytes())['cases'];need(len(cases)==48,'fixed finite48 API cohort')
        sys.path.insert(0,str(a.client));import heptatorch as h
        for case in cases:
            code=case['dtype'];dtype=h.float32 if code==0 else h.float64;shape=tuple(case['shape']);n=math.prod(shape)
            pv=[Fraction(2 if i%2==0 else -4) for i in range(n)];gv=[Fraction(1,2) if i%2==0 else Fraction(-1,4) for i in range(n)];bp=None
            trace=a.output/f"case-{case['case']:02d}";row=dict(case=case['case'],input=case,status='FAIL',snapshots=[]);report['cases'].append(row)
            with h.TensorSession(a.image,expected_sha256=IMAGE_SHA,trace_directory=trace,timeout=15) as s:
                report['native_executed']=True;row['native_pid']=s.native.pid
                with (a.output/'NATIVE_CHILDREN.jsonl').open('a') as childlog:childlog.write(json.dumps(dict(pid=s.native.pid,proc_start=Path('/proc',str(s.native.pid),'stat').read_text()))+'\n');childlog.flush()
                p=s.from_bytes(packed(pv,code),shape,dtype=dtype,requires_grad=True)
                g=s.from_bytes(packed(gv,code),shape,dtype=dtype)
                opt=h.optim.SGD([p],**case['config'])
                opt.step();need(p.to_bytes()==packed(pv,code) and not opt.state,'undefined gradient no-op and no lazy buffer')
                p.grad=g
                for step in range(2):
                    calls=[]
                    def closure():calls.append(h.is_grad_enabled());return ('closure',case['case'],step)
                    result=opt.step(closure if step==1 else None)
                    if step==1:need(calls==[True] and result==('closure',case['case'],step),'one enabled-gradient closure and exact returned loss')
                    pv,bp=expected(pv,gv,case['config'],bp)
                    actual=p.to_bytes();need(actual==packed(pv,code),'independent exact dyadic parameter values')
                    need(g.to_bytes()==packed(gv,code),'input gradient values preserved')
                    buffer=opt.state.get(p,{}).get('momentum_buffer')
                    if bp is None:need(buffer is None,'plain SGD has no momentum state')
                    else:
                        need(buffer is not None and buffer.shape==shape and buffer.dtype is dtype,'complete momentum metadata and rank')
                        need(buffer.to_bytes()==packed(bp,code),'independent exact dyadic momentum values')
                    row['snapshots'].append(dict(step=step,parameter_bytes_hex=actual.hex(),gradient_bytes_hex=g.to_bytes().hex(),momentum_bytes_hex=None if buffer is None else buffer.to_bytes().hex(),momentum_handle=None if buffer is None else buffer._handle))
                saved=opt.state_dict();restored=h.optim.SGD([p],lr=.5);restored.load_state_dict(saved)
                need(restored.param_groups[0]['lr']==case['config']['lr'],'state checkpoint scalar restoration')
                if bp is not None:need(restored.state[p]['momentum_buffer'] is opt.state[p]['momentum_buffer'],'live momentum checkpoint identity preserved')
                restored.zero_grad(set_to_none=False);zero=p.grad;need(zero is not None and zero.to_bytes()==packed([0]*n,code),'rank-N zero_grad preserves zero tensor binding')
                restored.zero_grad();need(p.grad is None,'rank-N zero_grad drops gradient binding')
                before=p.to_bytes();restored.step();need(p.to_bytes()==before,'undefined gradient step after zeroing remains no-op')
            row['wire']=audit_trace(trace);row['status']='PASS'
        final=[binding(p) for p in paths];need(final==initial,'whole lifecycle input identities unchanged');report['whole_inputs_after']=final
        report.update(status='PASS_ALL48_REAL_NATIVE_RANKN_SGD_API_CASES',completed_cases=len(cases),frames=sum(x['wire']['frames'] for x in report['cases']),version4_frames=sum(x['wire']['version4_frames'] for x in report['cases']))
    except BaseException as e:report['failure']=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
    finally:
        signal.alarm(0);report['wall_seconds']=time.monotonic()-start;report['CPU_seconds']=time.process_time()-cpu
        put(a.output/'REPORT.json',report);print(json.dumps({k:report[k] for k in ('status','native_executed','wall_seconds','CPU_seconds')},sort_keys=True),flush=True)
    return 0 if report['status']=='PASS_ALL48_REAL_NATIVE_RANKN_SGD_API_CASES' else 1
if __name__=='__main__':raise SystemExit(main())
