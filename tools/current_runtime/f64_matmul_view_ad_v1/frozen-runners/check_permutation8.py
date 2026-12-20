"""Native permutation VJPs with independent coordinate expectations."""
from pathlib import Path
import argparse,hashlib,importlib.util,itertools,json,math,struct,sys,traceback

def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def need(ok,message):
    if not ok:raise AssertionError(message)
def save(path,data):path.write_text(json.dumps(data,indent=2,sort_keys=True,allow_nan=False)+'\n')
def packed(values):return struct.pack('<'+str(len(values))+'d',*values)

def permutation_case(session,shape,axes,mode):
    count=math.prod(shape);values=[float(i+2)for i in range(count)]
    base=session.from_bytes(packed(values),shape,dtype=ht.float64,requires_grad=True)
    view=base.transpose(0,1)if mode=='transpose' else base.permute(axes)
    bm=base.metadata();vm=view.metadata();outshape=tuple(shape[i]for i in axes)
    need(vm.shape==outshape and vm.requires_grad and not vm.is_leaf,'tracked nonleaf permutation metadata')
    need(bm.storage_id==vm.storage_id and bm.version_id==vm.version_id,'permutation aliases both Storage and Version')
    coordinates=list(itertools.product(*(range(d)for d in shape))) if shape else [()]
    outcoordinates=list(itertools.product(*(range(d)for d in outshape))) if outshape else [()]
    lookup={tuple(c[i]for i in axes):j for j,c in enumerate(coordinates)}
    order=[lookup[c]for c in outcoordinates]
    need(view.to_bytes()==packed([values[j]for j in order]),'native forward permutation values')
    weights=[float(i+1)for i in range(count)];expected=[0.]*count
    for i,j in enumerate(order):expected[j]=weights[i]
    seed=session.from_bytes(packed(weights),outshape,dtype=ht.float64)
    before=base.to_bytes();meta_before=base.metadata()
    if mode=='prebound':base.grad=session.full(shape,7.,dtype=ht.float64)
    if mode=='retained':view.retain_grad()
    if mode=='sum':view.sum().backward();expected=[1.]*count
    elif mode=='scalar':view.backward();expected=[1.]
    else:view.backward(seed,retain_graph=mode in ('prebound','retained'))
    prior=7. if mode=='prebound' else 0.
    need(base.grad is not None and base.grad.to_bytes()==packed([prior+x for x in expected]),'native VJP matches independent inverse permutation')
    if mode=='retained':need(view.grad.to_bytes()==packed(weights),'retained view gradient has output coordinates')
    if mode in ('prebound','retained'):
        view.backward(seed,retain_graph=True)
        need(base.grad.to_bytes()==packed([prior+2*x for x in expected]),'repeated native VJP accumulates at the base')
        if mode=='retained':need(view.grad.to_bytes()==packed([2*x for x in weights]),'retained nonleaf gradient accumulates independently')
    need(base.to_bytes()==before and base.metadata()==meta_before,'backward preserves input values and version identity')
    return dict(shape=shape,axes=axes,mode=mode,expected=expected,base_gradient_hex=base.grad.to_bytes().hex(),source_is_leaf=vm.is_leaf,source_requires_grad=vm.requires_grad)

def cases():
    return [('transpose_weighted',(2,3),(1,0),'transpose'),('permute_rank3',(2,3,2),(2,0,1),'permute'),('permute_rank4',(2,1,2,3),(3,1,0,2),'permute'),('permutation_prebound',(2,3),(1,0),'prebound'),('permutation_retained',(2,3),(1,0),'retained'),('permutation_sum',(2,3),(1,0),'sum'),('permutation_empty',(0,3),(1,0),'permute'),('permutation_scalar',(),(),'scalar')]

def main():
    global ht
    p=argparse.ArgumentParser(allow_abbrev=False)
    for name in ('repository','binary','runtime-source','output'):p.add_argument('--'+name,type=Path,required=True)
    p.add_argument('--sha256',required=True);a=p.parse_args()
    native=pin(a.binary.read_bytes());need(native['sha256']==a.sha256,'complete native identity')
    sys.path.insert(0,str(a.repository/'bindings/python'))
    import heptatorch as ht
    helper_path=a.repository/'tests/f64_detach_leaf_v1/check_versions.py'
    helper=importlib.util.module_from_spec(importlib.util.spec_from_file_location('frozen_version_helpers',helper_path))
    exec(compile(helper_path.read_bytes(),str(helper_path),'exec'),helper.__dict__)
    paths=[Path(__file__).resolve(),helper_path,a.runtime_source]
    paths.extend(Path(m.__file__).resolve()for m in (ht,ht.optim,ht.nn,ht._tensor,ht._native,ht._tensor._rankn))
    sources={str(path):pin(path.read_bytes())for path in paths}
    a.output.mkdir(parents=True,exist_ok=False);(a.output/'executed-sources').mkdir()
    for i,path in enumerate(paths):
        if path!=a.runtime_source:(a.output/'executed-sources'/(str(i)+'-'+path.name)).write_bytes(path.read_bytes())
    rows=[]
    for name,shape,axes,mode in cases():
        row=dict(case=name,status='FAIL')
        try:
            with ht.TensorSession(a.binary,expected_sha256=a.sha256,trace_directory=a.output/name,timeout=120)as session:
                row['observed']=permutation_case(session,shape,axes,mode)
                need(session.audit(),'complete native object audit after permutation VJP')
            row['frames']=helper.check_trace(a.output/name,native);row['status']='PASS'
        except BaseException:row['error']=traceback.format_exc()
        save(a.output/(name+'.json'),row);rows.append(row)
        print(json.dumps({k:v for k,v in row.items()if k!='observed'},sort_keys=True),flush=True)
    unchanged=pin(a.binary.read_bytes())==native and all(pin(Path(path).read_bytes())==wanted for path,wanted in sources.items())
    report=dict(schema='heptatorch.f64-permutation.native-checks.v1',status='PASS'if unchanged and all(r['status']=='PASS'for r in rows)else'FAIL',total=len(rows),passed=sum(r['status']=='PASS'for r in rows),cases=[{k:v for k,v in r.items()if k!='observed'}for r in rows],sources=sources,native=native,all_inputs_unchanged=unchanged,host_tensor_arithmetic_fallback=False,torch_or_numpy_executed=False,full_pytorch_rewrite_complete=False)
    save(a.output/'report.json',report);print(json.dumps({k:report[k]for k in('status','total','passed')},sort_keys=True),flush=True)
    return 0 if report['status']=='PASS'else 1

if __name__=='__main__':raise SystemExit(main())
