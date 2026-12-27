#!/usr/bin/env python3
"""Independent native cast review: grad mode, versions, and branch release."""
import argparse, hashlib, json, struct, sys, traceback
from pathlib import Path
sys.dont_write_bytecode = True

def check(ok, text):
    if not ok: raise AssertionError(text)
def flat(xs):
    return [v for x in xs for v in flat(x)] if isinstance(xs,list) else [xs]
def create(s,h,d,values,shape,req=False):
    return s.from_bytes(struct.pack('<'+('f' if d=='float32' else 'd')*len(values),*values),shape,dtype=getattr(h,d),requires_grad=req)

def case(s,h,a,b,layout,mode):
    owned=[];dead=set()
    def own(t): owned.append(t);return t
    def drop(t):
        if id(t) not in dead: t.release();dead.add(id(t))
    values=[-2.,-1.,0.,1.,2.,3.]
    root=own(create(s,h,a,values,(2,3),mode!='untracked'))
    x=root if layout=='contiguous' else own(root.transpose(0,1))
    xm=x.metadata(); expected=values if layout=='contiguous' else [-2.,1.,-1.,2.,0.,3.]
    if mode=='identity':
        with h.no_grad(): y=x.to(getattr(h,a),copy=False)
        check(y is x and y.metadata()==xm,'copy=False same dtype preserves identity and metadata')
    else:
        with h.set_grad_enabled(mode!='no_grad'): y=own(x.to(getattr(h,b),copy=True))
        ym=y.metadata()
        check(ym.storage_id!=xm.storage_id and ym.version_id!=xm.version_id,'cast owns separate storage and version')
        if mode in ('no_grad','untracked'):
            check(not y.requires_grad and y.grad_fn is None and y.is_leaf,'untracked cast must remain a leaf')
            check(root.requires_grad==(mode=='no_grad'),'cast preserves input tracking flag')
        else: check(type(y.grad_fn).__name__=='ToCopyBackward0','native cast graph tag')
        if mode=='no_grad':
            drop(x)
            if x is not root: drop(root)
            check(flat(y.tolist())==expected,'untracked cast survives source release')
        elif mode in ('source_version','output_version','untracked'):
            target=root if mode!='output_version' else y
            before=target.metadata().version
            with h.no_grad(): target.fill_(7.)
            check(target.metadata().version==before+1,'mutation increments its own version')
            if mode=='output_version':
                check(root.metadata().version==xm.version and flat(root.tolist())==values,'output mutation does not affect input')
            else:
                check(y.metadata().version==ym.version and flat(y.tolist())==expected,'input mutation does not affect output')
            if mode!='untracked':
                seed=own(create(s,h,b,[1.]*6,y.shape));y.backward(seed)
                grad=own(root.grad)
                check(grad.dtype is getattr(h,a) and flat(grad.tolist())==[1.]*6,'cast adjoint needs no saved data values')
        else:
            second=own(x.to(getattr(h,b),copy=True));y.retain_grad();second.retain_grad()
            seed=own(create(s,h,b,[1.]*6,y.shape))
            if mode=='source': drop(x)
            elif mode=='root_first':
                drop(root)
                if x is not root: drop(x)
            elif mode=='source_first':
                drop(x)
                if x is not root: drop(root)
            else: raise AssertionError('unknown review case')
            check(s.audit(),'audit after releasing input graph handles')
            y.backward(seed);yg=own(y.grad)
            check(flat(yg.tolist())==[1.]*6,'first cast branch derivative')
            drop(yg);drop(y);check(s.audit(),'audit after disposing first branch')
            second.backward(seed);zg=own(second.grad)
            check(flat(zg.tolist())==[1.]*6,'second branch survives first release')
            if id(root) not in dead:
                grad=own(root.grad);check(flat(grad.tolist())==[2.]*6,'both branches accumulate into root')
    for t in reversed(owned):drop(t)
    check(s.audit(),'audit after all public handles released')
    return {'audit':True}

def main():
    p=argparse.ArgumentParser();p.add_argument('--native',type=Path,required=True);p.add_argument('--client',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--lifetime-only',action='store_true');args=p.parse_args()
    native=args.native.resolve(strict=True);client=args.client.resolve(strict=True);sha=hashlib.sha256(native.read_bytes()).hexdigest()
    sys.path.insert(0,str(client));import heptatorch as ht
    check(Path(ht.__file__).resolve().is_relative_to(client),'explicit selected client')
    args.output.mkdir(parents=True,exist_ok=False)
    pairs=[('float32','float64'),('float64','float32'),('float32','float32'),('float64','float64')]
    configs=[(a,b,layout,mode) for a,b in pairs for layout in ('contiguous','transpose') for mode in ('no_grad','untracked','source_version','output_version')]
    configs += [(a,a,l,'identity') for a in ('float32','float64') for l in ('contiguous','transpose')]
    lifetime=[(a,b,'transpose',mode) for a,b in pairs for mode in ('source','root_first','source_first')]
    configs=lifetime if args.lifetime_only else configs+lifetime
    rows=[]
    for i,config in enumerate(configs):
        row=dict(zip(('source_dtype','target_dtype','layout','mode'),config))
        try:
            with ht.TensorSession(native,expected_sha256=sha,trace_directory=args.output/'traces'/str(i).zfill(4)) as s:row['observations']=case(s,ht,*config)
            row['passed']=True
        except Exception as error:
            row.update(passed=False,error_type=type(error).__name__,error=str(error),traceback=traceback.format_exc());print(i,config,str(error),flush=True)
        rows.append(row)
    report={'schema':'heptatorch.independent-cast-review.r48.v1','native':str(native),'native_sha256':sha,'client':str(client),'cases':len(rows),'passed':sum(r['passed'] for r in rows),'failed':sum(not r['passed'] for r in rows),'observations':rows,'native_executed':True,'torch_executed':False,'full_pytorch_qualification':False}
    (args.output/'RESULT.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n');print(json.dumps({k:report[k] for k in ('cases','passed','failed')}));return bool(report['failed'])
if __name__=='__main__':raise SystemExit(main())
