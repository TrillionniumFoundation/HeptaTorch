"""F64 clone-parent views checked against a frozen coordinate Jacobian."""
from pathlib import Path
import argparse,hashlib,importlib.util,itertools,json,struct,sys,traceback

def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def need(ok,message):
    if not ok:raise AssertionError(message)
def save(path,data):path.write_text(json.dumps(data,indent=2,sort_keys=True,allow_nan=False)+'\n')
def packed(values):return struct.pack('<'+str(len(values))+'d',*values)

def cases():
    subset=((2,),(2,),1);overlap=((2,3),(1,1),1)
    specs=[('subset',subset,'plain'),('transpose',((3,2),(1,3),0),'plain'),
           ('overlap',overlap,'plain'),('zero_stride',((4,),(0,),2),'plain'),
           ('rank4',((1,2,1,2),(6,3,0,1),0),'plain'),
           ('empty',((0,3),(3,1),0),'plain'),('scalar',((),(),4),'plain'),
           ('square_overlap',overlap,'square'),('retained_overlap',overlap,'retained'),
           ('stale_overlap',overlap,'stale'),('rollback_overlap',overlap,'rollback'),
           ('freed_overlap',overlap,'freed'),('signed_zero_subset',subset,'signed_zero'),
           ('capacity256',((256,),(0,),2),'plain'),
           ('capacity257',((257,),(0,),2),'capacity'),
           ('out_of_bounds',((2,),(1,),5),'bounds'),
           ('sum_transpose',((3,2),(1,3),0),'sum'),('sum_overlap',overlap,'sum')]
    return [('clone%d_%s'%(depth,name),spec,mode,depth)
            for depth in (1,2) for name,spec,mode in specs]

def actual_case(session,spec,mode,depth):
    shape,strides,offset=spec;values=[2.,3.,4.,5.,6.,7.]
    root=session.from_bytes(packed(values),(2,3),dtype=ht.float64,requires_grad=True)
    chain=[];base=root
    for _ in range(depth):
        previous=base;base=base.clone();chain.append(base)
        need(base.requires_grad and not base.is_leaf,'clone preserves an actual nonleaf AD edge')
        need(base.to_bytes()==packed(values),'clone preserves all numerical values')
        need(base.metadata().storage_id!=previous.metadata().storage_id
             and base.metadata().version_id!=previous.metadata().version_id,
             'clone owns independent native Storage and Version')
    watch={'root':root,**{'clone%d'%i:t for i,t in enumerate(chain)}}
    before=C.snapshots(watch)
    if mode in ('capacity','bounds'):
        status=5 if mode=='capacity'else 2
        C.refuses(status,lambda:base.as_strided(shape,strides,offset))
        need(C.snapshots(watch)==before,'rejected view geometry preserves every ancestor')
        return dict(mode=mode,depth=depth,status=status)
    order=[offset+sum(i*s for i,s in zip(coord,strides))
           for coord in itertools.product(*(range(d)for d in shape))]
    view=base.as_strided(shape,strides,offset)
    need(view.requires_grad and not view.is_leaf,'view records a genuine reverse edge to its clone parent')
    need(view.metadata().storage_id==base.metadata().storage_id
         and view.metadata().version_id==base.metadata().version_id,'view aliases the clone owner')
    need(view.to_bytes()==packed([values[i]for i in order]),'view forward equals independent address map')
    weights=[float(i+1)for i in range(len(order))]
    if mode=='signed_zero':weights[0]=-0.
    else:root.grad=session.full((2,3),7.,dtype=ht.float64)
    binary=mode in ('square','retained','stale','rollback','freed')
    if mode=='retained':
        view.retain_grad()
        for tensor in chain:tensor.retain_grad()
    result=view*view if binary else view.sum()if mode=='sum'else view
    if mode=='retained':result.retain_grad()
    expected_values=[sum(values[i]for i in order)]if mode=='sum'else[
        values[i]*values[i]if binary else values[i]for i in order]
    need(result.to_bytes()==packed(expected_values),'native output equals the independent scalar expression')
    seed=session.from_bytes(packed([1.]if mode=='sum'else weights),
                            ()if mode=='sum'else shape,dtype=ht.float64)
    watch.update(view=view,result=result,seed=seed)
    if root.grad is not None:watch['gradient']=root.grad
    if mode=='stale':
        C.fill(base,8.);before=C.snapshots(watch)
        C.refuses(6,lambda:result.backward(seed))
        need(C.snapshots(watch)==before,'Saved-version refusal preserves root, clones, view and result')
        return dict(mode=mode,depth=depth,status=6,addresses=order)
    if mode=='rollback':
        before=C.snapshots(watch)
        C.refuses(6,lambda:session.native.request([
            C.fill_command(base,8.),(57,result._handle,seed._handle,0)]))
        need(C.snapshots(watch)==before,'same-frame clone mutation and Saved refusal roll back all ancestors')
    dview=[1.]*len(order)if mode=='sum'else[
        w*2.*values[i]if binary else w for w,i in zip(weights,order)]
    droot=[0.]*6;distinct=len(set(order))==len(order)
    for index,value in zip(order,dview):
        if distinct:droot[index]=value
        else:droot[index]+=value
    result.backward(seed,retain_graph=mode=='retained')
    expected=droot if mode=='signed_zero'else[7.+v for v in droot]
    need(root.grad is not None and root.grad.to_bytes()==packed(expected),
         'leaf VJP passes through all clone parents exactly once per incoming edge')
    if mode=='retained':
        need(view.grad.to_bytes()==packed(dview)and result.grad.to_bytes()==packed(weights),
             'retained view and result keep their own gradient coordinates')
        for tensor in chain:
            need(tensor.grad is not None and tensor.grad.to_bytes()==packed(droot),
                 'each retained clone gets the full scattered gradient')
        result.backward(seed,retain_graph=True)
        need(root.grad.to_bytes()==packed([7.+2.*v for v in droot]),'second backward accumulates the leaf')
        need(view.grad.to_bytes()==packed([2.*v for v in dview])
             and result.grad.to_bytes()==packed([2.*v for v in weights]),
             'second backward accumulates retained view and output')
        for tensor in chain:
            need(tensor.grad.to_bytes()==packed([2.*v for v in droot]),
                 'second backward accumulates each retained clone')
    else:
        need(all(t.grad is None for t in chain),'ordinary nonleaf clone gradients remain unretained')
    if mode=='freed':
        after=C.snapshots(watch);C.refuses(5,lambda:result.backward(seed))
        need(C.snapshots(watch)==after,'freed Saved retry is atomic for the whole clone-view graph')
    return dict(mode=mode,depth=depth,addresses=order,view_vjp=dview,root_vjp=droot,expected=expected)

def main():
    global ht,C
    p=argparse.ArgumentParser(allow_abbrev=False)
    for name in ('repository','binary','runtime-source','output'):
        p.add_argument('--'+name,type=Path,required=True)
    p.add_argument('--sha256',required=True);a=p.parse_args()
    native=pin(a.binary.read_bytes());need(native['sha256']==a.sha256,'complete native identity')
    sys.path.insert(0,str(a.repository/'bindings/python'))
    import heptatorch as ht
    helper_path=a.repository/'tests/f64_detach_leaf_v1/check_versions.py'
    C=importlib.util.module_from_spec(importlib.util.spec_from_file_location('frozen_version_helpers',helper_path))
    exec(compile(helper_path.read_bytes(),str(helper_path),'exec'),C.__dict__)
    paths=[Path(__file__).resolve(),helper_path,a.runtime_source]
    paths.extend(Path(m.__file__).resolve()for m in(ht,ht.optim,ht.nn,ht._tensor,ht._native,ht._tensor._rankn))
    sources={str(path):pin(path.read_bytes())for path in paths}
    a.output.mkdir(parents=True,exist_ok=False);(a.output/'executed-sources').mkdir()
    for i,path in enumerate(paths):
        if path!=a.runtime_source:(a.output/'executed-sources'/(str(i)+'-'+path.name)).write_bytes(path.read_bytes())
    rows=[];frozen=cases();need(len(frozen)==36,'fixed two-depth, eighteen-case population')
    for name,spec,mode,depth in frozen:
        row=dict(case=name,status='FAIL')
        try:
            with ht.TensorSession(a.binary,expected_sha256=a.sha256,trace_directory=a.output/name,timeout=120)as session:
                row['observed']=actual_case(session,spec,mode,depth)
                need(session.audit(),'complete native object audit after clone-parent VJP')
            row['frames']=C.check_trace(a.output/name,native);row['status']='PASS'
        except BaseException:row['error']=traceback.format_exc()
        save(a.output/(name+'.json'),row);rows.append(row)
        print(json.dumps({k:v for k,v in row.items()if k!='observed'},sort_keys=True),flush=True)
    unchanged=pin(a.binary.read_bytes())==native and all(
        pin(Path(path).read_bytes())==want for path,want in sources.items())
    report=dict(schema='heptatorch.f64-clone-parent-view.native-checks.v1',
        status='PASS'if unchanged and all(r['status']=='PASS'for r in rows)else'FAIL',
        total=len(rows),passed=sum(r['status']=='PASS'for r in rows),
        cases=[{k:v for k,v in r.items()if k!='observed'}for r in rows],
        sources=sources,native=native,all_inputs_unchanged=unchanged,
        host_tensor_arithmetic_fallback=False,torch_or_numpy_executed=False,
        full_pytorch_rewrite_complete=False)
    save(a.output/'report.json',report)
    print(json.dumps({k:report[k]for k in('status','total','passed')},sort_keys=True),flush=True)
    return 0 if report['status']=='PASS'else 1

if __name__=='__main__':raise SystemExit(main())

