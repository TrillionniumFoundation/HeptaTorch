#!/usr/bin/env python3
"""Observe the original84 ordinary leaf/view AD cases in actual fixed Torch."""
import hashlib,json,math,struct,traceback,warnings
FIELDS=['dtype','element_size','shape','strides','numel','storage_bytes','storage_offset','version','requires_grad','is_leaf','is_view','retains_grad','logical_hex','storage_hex']
def need(value,message):
    if not value:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def expected_snapshots(case):
    return 2+(2 if case['is_view'] else 0)+(2+(2 if case['is_view'] else 0) if case.get('saved_mutation') else 4+(4 if case['is_view'] else 0) if case['requires_grad'] else 0)
def execute(torch,spec):
    snapshots=0
    def snapshot(t):
        nonlocal snapshots
        if t is None:return None
        need(t.dtype in (torch.float32,torch.float64) and t.device.type=='cpu' and bool(torch.isfinite(t).all()),'finite actual CPU F32/F64 parameter, gradient, or optimizer state')
        snapshots+=1
        raw=bytes(t.detach().reshape(-1).view(torch.uint8).tolist())
        value=dict(dtype={torch.float32:0,torch.float64:4}[t.dtype],element_size=t.element_size(),shape=list(t.shape),strides=list(t.stride()),numel=t.numel(),
            storage_bytes=t.untyped_storage().nbytes(),storage_offset=t.storage_offset(),version=t._version,
            requires_grad=t.requires_grad,is_leaf=t.is_leaf,is_view=t._is_view(),retains_grad=t.retains_grad,logical_hex=raw.hex(),
            storage_hex=bytes(t.untyped_storage()).hex())
        need(set(value)==set(FIELDS),'all declared reference snapshot fields')
        return value
    row=dict(index=spec['index'],name=spec['name'],case=spec,observations=[],backward=[],error=None,status='FAIL_COMPLETE_REFERENCE_OBSERVATION')
    stage='factory';captured=[]
    try:
        with warnings.catch_warnings(record=True) as captured:
            warnings.simplefilter('always')
            dtype={0:torch.float32,4:torch.float64}[spec['dtype']]
            raw=torch.tensor(spec['values'],dtype=dtype)
            if spec['is_view']:
                base=raw
                reshaped=base.reshape(spec['shape'])
                x=reshaped.transpose(0,0)
                ancestors=[base,reshaped]
            else:
                x=raw.reshape(spec['shape']).clone()
                ancestors=[]
            x.requires_grad_(spec['requires_grad'])
            need(x.is_leaf and x._is_view()==spec['is_view'] and x.requires_grad==spec['requires_grad'],'actual intended leaf/view factory')
            need(all(not t.requires_grad and t.grad is None for t in ancestors),'real untracked ancestors')
            def ancestor_observations():
                result=[]
                for t in ancestors:
                    need(not t.requires_grad and t.grad is None,'actual untracked ancestor remains without gradient')
                    result.append(dict(tensor=snapshot(t),gradient_handle=0))
                return result
            stage='initial_metadata'
            row['observations'].append(dict(stage=stage,tensor=snapshot(x)))
            row['initial_ancestors']=ancestor_observations()
            stage='forward_'+spec['operation']
            if spec['operation']=='clone':y=x.clone()
            elif spec['operation']=='add_self':y=x+x
            elif spec['operation']=='mul_self':y=x*x
            else:raise ValueError('undeclared ordinary operation')
            row['observations'].append(dict(stage='forward_metadata',tensor=snapshot(y)))
            if spec['requires_grad']:
                seed=torch.tensor([1.]*len(spec['values']),dtype=dtype).reshape(spec['shape']).clone()
                if spec.get('saved_mutation'):
                    stage='mutate_saved_input';before=snapshot(x)
                    with torch.no_grad():changed=x.fill_(1.25)
                    after=snapshot(x)
                    need(changed is x and after['version']==before['version']+1,'actual inplace input and shared Version increment')
                    row['saved_mutation']=dict(before=before,after=after)
                    stage='backward_after_saved_mutation'
                    try:y.backward(seed,retain_graph=False)
                    except RuntimeError as exc:
                        message=str(exc)
                        need('modified by an inplace operation' in message and 'version' in message,'actual Saved version RuntimeError')
                        row['saved_refusal']=dict(type=type(exc).__name__,message=message)
                    else:raise ValueError('backward accepted an actually changed Saved input')
                    need(x.grad is None,'failed Saved backward produced no leaf gradient')
                    row['ancestors_after_mutation_refusal']=ancestor_observations()
                else:
                    for cycle,retain in ((1,True),(2,False)):
                        stage='backward_'+str(cycle);y.backward(seed,retain_graph=retain)
                        row['backward'].append(dict(cycle=cycle,retain_graph=retain))
                        need(x.grad is not None,'actual leaf receives its own gradient')
                        row['observations'].append(dict(stage='gradient_metadata_'+str(cycle),tensor=snapshot(x.grad)))
                        row['observations'].append(dict(stage='leaf_after_backward_'+str(cycle),tensor=snapshot(x)))
                        row['observations'].append(dict(stage='ancestors_after_backward_'+str(cycle),ancestors=ancestor_observations()))
            need(snapshots==expected_snapshots(spec),'complete declared actual snapshots')
        need(not captured,'zero unexpected reference warnings')
        row['status']='PASS_COMPLETE_REFERENCE_OBSERVATION'
    except BaseException as exc:
        row['error']=dict(stage=stage,type=type(exc).__name__,message=str(exc),traceback=traceback.format_exc())
    row['warnings']=[dict(category=w.category.__name__,message=str(w.message)) for w in captured]
    row['snapshots']=row['snapshot_count']=snapshots
    row['successful_backward']=len(row['backward'])
    row['saved_error_count']=int('saved_refusal' in row)
    return row
