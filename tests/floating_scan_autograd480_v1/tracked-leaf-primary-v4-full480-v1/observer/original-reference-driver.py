#!/usr/bin/env python3
"""Observe fixed Torch cumprod and cumsum AD directly: full14 fields, arbitrary geometry, two backward calls and actual Saved refusals."""
import hashlib,json,math,struct,traceback,warnings
FIELDS=['dtype','element_size','shape','strides','numel','storage_bytes','storage_offset','version','requires_grad','is_leaf','is_view','retains_grad','logical_hex','storage_hex']
def need(value,message):
    if not value:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def expected_snapshots(case):
    return (11+3*int(case['input']['is_view'])) if case['kind']=='normal' else ((8+2*int(case['input']['is_view'])) if case['operation']=='cumprod' else (13+3*int(case['input']['is_view'])))
def execute(torch,spec):
    snapshots=0
    def snapshot(t):
        nonlocal snapshots
        if t is None:return None
        need(t.dtype in (torch.float32,torch.float64) and t.device.type=='cpu' ,'actual CPU F32/F64 tensor, including explicitly declared nonfinite values')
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
            def make(g,tracked=False):
                rawbytes=bytes.fromhex(g['storage_hex'])
                raw=torch.frombuffer(bytearray(rawbytes),dtype=dtype).clone() if rawbytes else torch.empty((0,),dtype=dtype)
                if g['is_view']:
                    tensor=raw.as_strided(g['shape'],g['strides'],g['offset'])
                    ancestors=[raw]
                else:
                    need(g['offset']==0 and g['shape']==[raw.numel()] and g['strides']==[1],'declared ordinary dense leaf')
                    tensor=raw.clone();ancestors=[]
                tensor.requires_grad_(tracked)
                need(tensor.is_leaf and tensor._is_view()==g['is_view'] and tensor.requires_grad==tracked,'actual intended leaf geometry')
                need(list(tensor.shape)==g['shape'] and list(tensor.stride())==g['strides'] and tensor.storage_offset()==g['offset'],'actual exact shape stride offset')
                need(bytes(tensor.untyped_storage())==rawbytes,'all initialized storage bytes')
                need(all(not t.requires_grad and t.grad is None for t in ancestors),'real untracked ancestors')
                return tensor,ancestors
            x,ancestors=make(spec['input'],True);seed,seed_ancestors=make(spec['seed'],False)
            def ancestor_observations():
                result=[]
                for t in ancestors:
                    need(not t.requires_grad and t.grad is None,'actual untracked ancestor remains without gradient')
                    result.append(dict(tensor=snapshot(t),gradient_handle=0))
                return result
            stage='initial_metadata'
            initial=snapshot(x);initial_seed=snapshot(seed)
            row['observations'].append(dict(stage='initial_metadata',tensor=initial))
            row['observations'].append(dict(stage='seed_metadata',tensor=initial_seed))
            row['initial_ancestors']=ancestor_observations()
            stage=spec['operation']+'_forward'
            if spec['operation']=='cumprod':y=torch.cumprod(x,dim=spec['dim'])
            elif spec['operation']=='cumsum':y=torch.cumsum(x,dim=spec['dim'])
            else:raise ValueError('undeclared scan operation')
            need(y.dtype==dtype and tuple(y.shape)==tuple(x.shape),'ordinary same dtype inclusive public scan')
            initial_output=snapshot(y)
            row['observations'].append(dict(stage='forward_metadata',tensor=initial_output))
            if spec['kind']!='normal':
                target=x if spec['kind']=='saved_input' else y
                stage='mutate_'+spec['kind'];before=snapshot(target)
                with torch.no_grad():changed=target.fill_(1.25)
                after=snapshot(target)
                need(changed is target and after['version']==before['version']+1,'actual inplace target and one shared Version increment')
                row['saved_mutation']=dict(target=spec['kind'],before=before,after=after)
                if spec['operation']=='cumsum':
                    if spec['kind']=='saved_input':initial=after
                    else:initial_output=after
                else:
                    stage='backward_after_saved_mutation'
                    try:y.backward(seed,retain_graph=False)
                    except RuntimeError as exc:
                        message=str(exc)
                        need('modified by an inplace operation' in message and 'version' in message,'actual Saved version RuntimeError')
                        row['saved_refusal']=dict(type=type(exc).__name__,message=message)
                    else:raise ValueError('backward accepted an actually changed Saved input or output')
                    need(x.grad is None,'failed Saved backward produced no leaf gradient')
                    row['observations'].append(dict(stage='leaf_after_saved_refusal',tensor=snapshot(x)))
                    row['observations'].append(dict(stage='output_after_saved_refusal',tensor=snapshot(y)))
                    row['observations'].append(dict(stage='seed_after_saved_refusal',tensor=snapshot(seed)))
                    need(row['observations'][-1]['tensor']==initial_seed,'Saved refusal preserved complete seed')
                    row['ancestors_after_mutation_refusal']=ancestor_observations()
            if spec['kind']=='normal' or spec['operation']=='cumsum':
                for cycle,retain in ((1,True),(2,False)):
                    stage='backward_'+str(cycle);y.backward(seed,retain_graph=retain)
                    row['backward'].append(dict(cycle=cycle,retain_graph=retain))
                    need(x.grad is not None,'actual leaf receives its own gradient')
                    row['observations'].append(dict(stage='gradient_metadata_'+str(cycle),tensor=snapshot(x.grad)))
                    after_input=snapshot(x);after_output=snapshot(y);after_seed=snapshot(seed)
                    need(after_input==initial and after_output==initial_output and after_seed==initial_seed,'actual backward preserves all input/output/seed fields and complete storage')
                    row['observations'].append(dict(stage='leaf_after_backward_'+str(cycle),tensor=after_input))
                    row['observations'].append(dict(stage='output_after_backward_'+str(cycle),tensor=after_output))
                    row['observations'].append(dict(stage='seed_after_backward_'+str(cycle),tensor=after_seed))
                    row['observations'].append(dict(stage='ancestors_after_backward_'+str(cycle),ancestors=ancestor_observations()))
            need(all(not t.requires_grad and t.grad is None for t in seed_ancestors),'seed ancestors remain untracked')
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
