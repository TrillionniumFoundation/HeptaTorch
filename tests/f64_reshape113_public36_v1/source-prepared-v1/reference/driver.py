#!/usr/bin/env python3
"""Observe new F64 reshape layouts in fixed Torch; all storage is initialized."""
import hashlib,json,math,struct,traceback,warnings
FIELDS=['dtype','element_size','shape','strides','numel','storage_bytes','storage_offset','version','requires_grad','is_leaf','is_view','retains_grad','logical_hex','storage_hex']
def need(value,message):
    if not value:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def execute(torch,spec):
    snapshots=0
    def snapshot(t):
        nonlocal snapshots
        if t is None:return None
        need(t.dtype==torch.float64 and t.device.type=='cpu','actual CPU F64 tensor with completely initialized storage; nonfinite values are observed by byte copy only')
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
        with warnings.catch_warnings(record=True)as captured:
            warnings.simplefilter('always')
            signed=[x if x<(1<<63)else x-(1<<64)for x in map(lambda h:int(h,16),spec['storage_words'])]
            base=torch.tensor(signed,dtype=torch.int64).view(torch.float64).reshape(spec['base_shape']).clone()
            state=dict(base=base,input=base);del base
            need(state['base'].is_leaf and not state['base']._is_view()and not state['base'].requires_grad and state['base']._version==0,'real plain untracked initialized base')
            for i,op in enumerate(spec['operations']):
                source=state['input']
                if op['kind']=='transpose':value=source.transpose(*op['axes'])
                elif op['kind']=='as_strided':value=source.as_strided(op['shape'],op['strides'],op['offset'])
                else:raise ValueError('undeclared source layout operation')
                if i:state['ancestor']=source
                state['input']=value;del source,value
            def capture(label,names):
                for name in names:row['observations'].append(dict(stage=label,role=name,tensor=snapshot(state[name])))
            names=['base','input']+(['ancestor']if'ancestor'in state else[])
            stage='before_reshape';capture(stage,names)
            state['result']=state['input'].reshape(spec['target']);stage='after_reshape';capture(stage,names+['result'])
            if spec['release_base_before_observation']:
                del state['base'];stage='after_base_release';capture(stage,['input','result'])
            if spec['mutate']:
                for name,value in [('input',1.25),('result',-2.0)]:
                    stage='fill_'+name;before=state[name]._version
                    with torch.no_grad():changed=state[name].fill_(value)
                    need(changed is state[name]and state[name]._version==before+1,'actual public corresponding mutation increments Version once');del changed
                    capture(stage,['base','input','result'])
            for name in list(state):
                if name!='result':del state[name]
            stage='after_all_source_release';capture(stage,['result'])
            need(snapshots==spec['expected_snapshot_count'],'all planned complete14 snapshots')
            del state
        need(not captured,'zero unexpected reference warnings');row['status']='PASS_COMPLETE_REFERENCE_OBSERVATION'
    except BaseException as exc:row['error']=dict(stage=stage,type=type(exc).__name__,message=str(exc),traceback=traceback.format_exc())
    row['warnings']=[dict(category=w.category.__name__,message=str(w.message))for w in captured]
    row['snapshots']=row['snapshot_count']=snapshots;row['successful_backward']=0;row['saved_error_count']=0
    return row
