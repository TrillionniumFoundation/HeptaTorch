"""Weighted native binary VJPs through genuine nonleaf F64 permutations."""
from pathlib import Path
import argparse,hashlib,importlib.util,json,struct,sys,traceback
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def need(ok,message):
    if not ok:raise AssertionError(message)
def save(path,data):path.write_text(json.dumps(data,indent=2,sort_keys=True,allow_nan=False)+'\n')
def packed(values):return struct.pack('<'+str(len(values))+'d',*values)

def binary_case(session,operation,mode):
    values=[2.,3.,4.,5.,6.,7.];order=[0,3,1,4,2,5];weights=[1.,2.,3.,4.,5.,6.]
    base=session.from_bytes(packed(values),(2,3),dtype=ht.float64,requires_grad=True)
    left=base.transpose(0,1);right=left;other=None;right_order=order
    if mode=='dual':right=base.permute((1,0))
    if mode in ('independent','leaf'):
        other_values=[11.,12.,13.,14.,15.,16.];other_shape=(3,2)if mode=='leaf'else(2,3)
        other=session.from_bytes(packed(other_values),other_shape,dtype=ht.float64,requires_grad=True)
        right=other if mode=='leaf'else other.transpose(0,1)
        right_order=list(range(6))if mode=='leaf'else order
        other.grad=session.full(other_shape,13.,dtype=ht.float64)
    else:other_values=values
    need(left.requires_grad and not left.is_leaf,'left is a tracked permutation nonleaf')
    base.grad=session.full((2,3),7.,dtype=ht.float64)
    if mode=='retained':left.retain_grad()
    result=left+right if operation=='add' else left*right
    if mode=='retained':result.retain_grad()
    lv=[values[i]for i in order];rv=[other_values[i]for i in right_order]
    expected_values=[a+b if operation=='add'else a*b for a,b in zip(lv,rv)]
    need(result.to_bytes()==packed(expected_values),'native forward binary values')
    seed=session.from_bytes(packed(weights),(3,2),dtype=ht.float64)
    watch={'base':base,'left':left,'right':right,'result':result,'seed':seed,'base_gradient':base.grad}
    if other is not None:watch.update(other=other,other_gradient=other.grad)
    if mode=='stale':
        C.fill(base,8.);after=C.snapshots(watch)
        C.refuses(6,lambda:result.backward(seed));need(C.snapshots(watch)==after,'Saved refusal preserves complete state')
        return dict(mode=mode,status=6,forward=expected_values)
    if mode=='rollback':
        before=C.snapshots(watch);command=C.fill_command(base,8.)
        C.refuses(6,lambda:session.native.request([command,(57,result._handle,seed._handle,0)]))
        need(C.snapshots(watch)==before,'same-frame Saved rejection restores all storage and gradient state')
    first=[0.]*6;second=[0.]*6
    for i in range(6):
        first[order[i]]+=weights[i]*(1. if operation=='add'else rv[i])
        second[right_order[i]]+=weights[i]*(1. if operation=='add'else lv[i])
    if other is None:first=[a+b for a,b in zip(first,second)]
    result.backward(seed,retain_graph=mode=='retained')
    need(base.grad.to_bytes()==packed([7.+v for v in first]),'base weighted VJP matches the independently composed Jacobian')
    if other is not None:need(other.grad.to_bytes()==packed([13.+v for v in second]),'independent right parent VJP')
    if mode=='freed':
        after=C.snapshots(watch);C.refuses(5,lambda:result.backward(seed));need(C.snapshots(watch)==after,'freed Saved retry leaves every watched tensor unchanged')
    if mode=='retained':
        view_gradient=[2.*v*w for v,w in zip(lv,weights)]
        need(left.grad.to_bytes()==packed(view_gradient)and result.grad.to_bytes()==packed(weights),'retained output and view gradients')
        result.backward(seed,retain_graph=True)
        need(base.grad.to_bytes()==packed([7.+2.*v for v in first]),'repeated binary-view VJP accumulates at the base')
        need(left.grad.to_bytes()==packed([2.*v for v in view_gradient])and result.grad.to_bytes()==packed([2.*w for w in weights]),'both retained gradients accumulate')
    return dict(mode=mode,operation=operation,expected_base_vjp=first,expected_right_vjp=second if other is not None else None,forward=expected_values)

def cases():
    return [('mul_shared','mul','shared'),('add_shared','add','shared'),('mul_dual','mul','dual'),('mul_independent','mul','independent'),('add_leaf','add','leaf'),('mul_retained','mul','retained'),('mul_stale','mul','stale'),('mul_rollback','mul','rollback'),('mul_freed','mul','freed')]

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
    for name,operation,mode in cases():
        row=dict(case=name,status='FAIL')
        try:
            with ht.TensorSession(a.binary,expected_sha256=a.sha256,trace_directory=a.output/name,timeout=120)as session:
                row['observed']=binary_case(session,operation,mode)
                need(session.audit(),'complete native object audit after permutation VJP')
            row['frames']=helper.check_trace(a.output/name,native);row['status']='PASS'
        except BaseException:row['error']=traceback.format_exc()
        save(a.output/(name+'.json'),row);rows.append(row)
        print(json.dumps({k:v for k,v in row.items()if k!='observed'},sort_keys=True),flush=True)
    unchanged=pin(a.binary.read_bytes())==native and all(pin(Path(path).read_bytes())==wanted for path,wanted in sources.items())
    report=dict(schema='heptatorch.f64-binary-permutation.native-checks.v1',status='PASS'if unchanged and all(r['status']=='PASS'for r in rows)else'FAIL',total=len(rows),passed=sum(r['status']=='PASS'for r in rows),cases=[{k:v for k,v in r.items()if k!='observed'}for r in rows],sources=sources,native=native,all_inputs_unchanged=unchanged,host_tensor_arithmetic_fallback=False,torch_or_numpy_executed=False,full_pytorch_rewrite_complete=False)
    save(a.output/'report.json',report);print(json.dumps({k:report[k]for k in('status','total','passed')},sort_keys=True),flush=True)
    return 0 if report['status']=='PASS'else 1

if __name__=='__main__':raise SystemExit(main())
