"""Native tracked F64 strided views checked against an independent coordinate Jacobian."""
from pathlib import Path
import argparse,hashlib,importlib.util,itertools,json,struct,sys,traceback

def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def need(ok,message):
    if not ok:raise AssertionError(message)
def save(path,data):path.write_text(json.dumps(data,indent=2,sort_keys=True,allow_nan=False)+'\n')
def packed(values):return struct.pack('<'+str(len(values))+'d',*values)

def strided_case(session,spec,mode):
    shape,strides,offset=spec;values=[2.,3.,4.,5.,6.,7.]
    base=session.from_bytes(packed(values),(2,3),dtype=ht.float64,requires_grad=True)
    before=C.snapshots({'base':base})
    if mode in ('capacity','bounds'):
        status=5 if mode=='capacity'else 2
        C.refuses(status,lambda:base.as_strided(shape,strides,offset))
        need(C.snapshots({'base':base})==before,'rejected geometry preserves the complete base')
        return dict(mode=mode,status=status)
    order=[offset+sum(i*s for i,s in zip(coord,strides))for coord in itertools.product(*(range(d)for d in shape))]
    view=base.as_strided(shape,strides,offset)
    need(view.requires_grad and not view.is_leaf,'native view records a genuine reverse edge')
    need(view.metadata().storage_id==base.metadata().storage_id and view.metadata().version_id==base.metadata().version_id,'native Storage and Version aliases')
    need(view.to_bytes()==packed([values[i]for i in order]),'native strided forward values')
    weights=[float(i+1)for i in range(len(order))]
    if mode=='signed_zero':weights[0]=-0.
    else:base.grad=session.full((2,3),7.,dtype=ht.float64)
    binary=mode in ('square','retained','stale','rollback','freed')
    if mode=='retained':view.retain_grad()
    result=view*view if binary else view
    if mode=='retained':result.retain_grad()
    need(result.to_bytes()==packed([values[i]*values[i]if binary else values[i]for i in order]),'native output values')
    seed=session.from_bytes(packed(weights),shape,dtype=ht.float64)
    watch={'base':base,'view':view,'result':result,'seed':seed}
    if base.grad is not None:watch['gradient']=base.grad
    if mode=='stale':
        C.fill(base,8.);after=C.snapshots(watch);C.refuses(6,lambda:result.backward(seed))
        need(C.snapshots(watch)==after,'Saved-version refusal is atomic')
        return dict(mode=mode,status=6,addresses=order)
    if mode=='rollback':
        before=C.snapshots(watch);C.refuses(6,lambda:session.native.request([C.fill_command(base,8.),(57,result._handle,seed._handle,0)]))
        need(C.snapshots(watch)==before,'compound mutation and Saved failure restores every watched tensor')
    dview=[w*2.*values[i]if binary else w for w,i in zip(weights,order)];dparent=[0.]*6
    distinct=len(set(order))==len(order)
    for index,value in zip(order,dview):
        if distinct:dparent[index]=value
        else:dparent[index]+=value
    result.backward(seed,retain_graph=mode=='retained')
    expected=dparent if mode=='signed_zero'else[7.+v for v in dparent]
    need(base.grad.to_bytes()==packed(expected),'native scatter VJP equals the independent coordinate Jacobian')
    if mode=='retained':
        need(view.grad.to_bytes()==packed(dview)and result.grad.to_bytes()==packed(weights),'retained native view and output gradients')
        result.backward(seed,retain_graph=True)
        need(base.grad.to_bytes()==packed([7.+2.*v for v in dparent]),'repeated scatter accumulates once per incoming edge')
        need(view.grad.to_bytes()==packed([2.*v for v in dview])and result.grad.to_bytes()==packed([2.*v for v in weights]),'retained gradients accumulate in view coordinates')
    if mode=='freed':
        after=C.snapshots(watch);C.refuses(5,lambda:result.backward(seed));need(C.snapshots(watch)==after,'freed Saved retry is atomic')
    return dict(mode=mode,addresses=order,view_vjp=dview,parent_vjp=dparent,expected=expected)
def cases():
    subset=((2,),(2,),1);overlap=((2,3),(1,1),1)
    return [('subset',subset,'plain'),('transpose',((3,2),(1,3),0),'plain'),('overlap',overlap,'plain'),('zero_stride',((4,),(0,),2),'plain'),('rank4',((1,2,1,2),(6,3,0,1),0),'plain'),('empty',((0,3),(3,1),0),'plain'),('scalar',((),(),4),'plain'),('square_overlap',overlap,'square'),('retained_overlap',overlap,'retained'),('stale_overlap',overlap,'stale'),('rollback_overlap',overlap,'rollback'),('freed_overlap',overlap,'freed'),('signed_zero_subset',subset,'signed_zero'),('capacity256',((256,),(0,),2),'plain'),('capacity257',((257,),(0,),2),'capacity'),('out_of_bounds',((2,),(1,),5),'bounds')]

def main():
    global ht,C
    p=argparse.ArgumentParser(allow_abbrev=False)
    for name in ('repository','binary','runtime-source','output'):p.add_argument('--'+name,type=Path,required=True)
    p.add_argument('--sha256',required=True);a=p.parse_args()
    native=pin(a.binary.read_bytes());need(native['sha256']==a.sha256,'complete native identity')
    sys.path.insert(0,str(a.repository/'bindings/python'))
    import heptatorch as ht
    helper_path=a.repository/'tests/f64_detach_leaf_v1/check_versions.py'
    helper=importlib.util.module_from_spec(importlib.util.spec_from_file_location('frozen_version_helpers',helper_path))
    exec(compile(helper_path.read_bytes(),str(helper_path),'exec'),helper.__dict__)
    C=helper
    paths=[Path(__file__).resolve(),helper_path,a.runtime_source]
    paths.extend(Path(m.__file__).resolve()for m in (ht,ht.optim,ht.nn,ht._tensor,ht._native,ht._tensor._rankn))
    sources={str(path):pin(path.read_bytes())for path in paths}
    a.output.mkdir(parents=True,exist_ok=False);(a.output/'executed-sources').mkdir()
    for i,path in enumerate(paths):
        if path!=a.runtime_source:(a.output/'executed-sources'/(str(i)+'-'+path.name)).write_bytes(path.read_bytes())
    rows=[]
    for name,spec,mode in cases():
        row=dict(case=name,status='FAIL')
        try:
            with ht.TensorSession(a.binary,expected_sha256=a.sha256,trace_directory=a.output/name,timeout=120)as session:
                row['observed']=strided_case(session,spec,mode)
                need(session.audit(),'complete native object audit after permutation VJP')
            row['frames']=helper.check_trace(a.output/name,native);row['status']='PASS'
        except BaseException:row['error']=traceback.format_exc()
        save(a.output/(name+'.json'),row);rows.append(row)
        print(json.dumps({k:v for k,v in row.items()if k!='observed'},sort_keys=True),flush=True)
    unchanged=pin(a.binary.read_bytes())==native and all(pin(Path(path).read_bytes())==wanted for path,wanted in sources.items())
    report=dict(schema='heptatorch.f64-strided-view.native-checks.v1',status='PASS'if unchanged and all(r['status']=='PASS'for r in rows)else'FAIL',total=len(rows),passed=sum(r['status']=='PASS'for r in rows),cases=[{k:v for k,v in r.items()if k!='observed'}for r in rows],sources=sources,native=native,all_inputs_unchanged=unchanged,host_tensor_arithmetic_fallback=False,torch_or_numpy_executed=False,full_pytorch_rewrite_complete=False)
    save(a.output/'report.json',report);print(json.dumps({k:report[k]for k in('status','total','passed')},sort_keys=True),flush=True)
    return 0 if report['status']=='PASS'else 1

if __name__=='__main__':raise SystemExit(main())
