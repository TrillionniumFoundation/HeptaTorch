#!/usr/bin/env python3
"""Observe the complete frozen480 scan AD plan using only ordinary public frames."""
import json,struct,traceback
from pathlib import Path
import wire as N
from expand import expand
W=N.W
FIELDS=['dtype','element_size','shape','strides','numel','storage_bytes','storage_offset','version','requires_grad','is_leaf','is_view','retains_grad','logical_hex','storage_hex']
def expected_snapshots(case):
 return (11+3*int(case['input']['is_view'])) if case['kind']=='normal' else ((8+2*int(case['input']['is_view'])) if case['operation']=='cumprod' else (13+3*int(case['input']['is_view'])))
def execute(binary,folder,spec):
 s=N.Session(binary,folder);handles=[];stage='factory'
 row=dict(index=spec['index'],name=spec['name'],case=spec,observations=[],backward=[],cleanup=[],error=None,status='FAIL_COMPLETE_NATIVE_OBSERVATION')
 def keep(handle):
  W.need(handle>0,'real public Tensor handle')
  if handle not in handles:handles.append(handle)
  return handle
 def drop(handle):
  released=s.one((147,1,5,handle));W.need(not released['payload'],'ordinary public release')
  handles.remove(handle);row['cleanup'].append(dict(handle=handle,value=released['value'],status='RELEASED'))
 def snapshot(handle):
  value=s.tensor(handle);W.need(set(value)==set(FIELDS),'all fourteen actual fields');return value
 try:
  x,ancestors=N.make(s,spec['input'],spec['dtype'],True,keep,drop)
  seed,seed_ancestors=N.make(s,spec['seed'],spec['dtype'],False,keep,drop)
  stage='initial_metadata';initial=snapshot(x);initial_seed=snapshot(seed)
  W.need(initial['is_leaf'] and initial['requires_grad'] and initial['is_view']==spec['input']['is_view'],'real tracked intended leaf and view')
  for actual,g in ((initial,spec['input']),(initial_seed,spec['seed'])):
   W.need(actual['shape']==g['shape'] and actual['strides']==g['strides'] and actual['storage_offset']==g['offset'] and actual['storage_hex']==g['storage_hex'],'exact frozen factory geometry and all initialized bytes')
  row['observations'].append(dict(stage='initial_metadata',tensor=initial))
  row['observations'].append(dict(stage='seed_metadata',tensor=initial_seed))
  row['initial_ancestors']=N.ancestor_observations(s,ancestors)
  stage=spec['operation']+'_forward';opcode={'cumprod':194,'cumsum':193}[spec['operation']]
  made=s.one((opcode,1,1,x,spec['dim']));W.need(not made['payload'],'ordinary public scan result');y=keep(made['value'])
  initial_output=snapshot(y);W.need(initial_output['dtype']==spec['dtype'] and initial_output['shape']==initial['shape'],'same dtype inclusive scan shape')
  row['observations'].append(dict(stage='forward_metadata',tensor=initial_output))
  if spec['kind']!='normal':
   target=x if spec['kind']=='saved_input' else y
   stage='mutate_'+spec['kind'];before=snapshot(target)
   changed=s.one((204,1,2,target,4,struct.unpack('<Q',struct.pack('<d',1.25))[0],1,0));after=snapshot(target)
   W.need(changed['value']==target and not changed['payload'] and after['version']==before['version']+1,'actual inplace target and exactly one shared Version increment')
   row['saved_mutation']=dict(target=spec['kind'],before=before,after=after)
   if spec['operation']=='cumsum':
    if spec['kind']=='saved_input':initial=after
    else:initial_output=after
   else:
    stage='backward_after_saved_mutation'
    try:
     accepted=s.one((57,y,seed,0));row['unexpected_backward_after_mutation']=dict(value=accepted['value'],payload_hex=accepted['payload'].hex())
    except N.Refusal as exc:
     W.need(exc.record['decoded_refusal']['status']==6,'original graph_saved_check Version mismatch must be terror6, not freed5/unsupported7/structure9')
     row['saved_refusal']=exc.record
    else:raise ValueError('backward accepted a changed Saved input or output')
    grad=s.one((91,x));W.need(grad['value']==0 and not grad['payload'],'failed Saved backward produced no leaf gradient')
    row['observations'].append(dict(stage='leaf_after_saved_refusal',tensor=snapshot(x)))
    row['observations'].append(dict(stage='output_after_saved_refusal',tensor=snapshot(y)))
    row['observations'].append(dict(stage='seed_after_saved_refusal',tensor=snapshot(seed)))
    W.need(row['observations'][-1]['tensor']==initial_seed,'Saved refusal preserved complete seed')
    row['ancestors_after_mutation_refusal']=N.ancestor_observations(s,ancestors)
  if spec['kind']=='normal' or spec['operation']=='cumsum':
   for cycle,retain in ((1,True),(2,False)):
    stage='backward_'+str(cycle);result=s.one((57,y,seed,int(retain)))
    W.need(not result['payload'],'ordinary successful backward response')
    row['backward'].append(dict(cycle=cycle,retain_graph=retain))
    grad=s.one((91,x));W.need(grad['value']>0 and not grad['payload'],'real leaf gradient public handle');g=keep(grad['value'])
    row['observations'].append(dict(stage='gradient_metadata_'+str(cycle),tensor=snapshot(g)))
    after_input=snapshot(x);after_output=snapshot(y);after_seed=snapshot(seed)
    W.need(after_input==initial and after_output==initial_output and after_seed==initial_seed,'backward preserves full input/output/seed metadata and Storage')
    row['observations'].append(dict(stage='leaf_after_backward_'+str(cycle),tensor=after_input))
    row['observations'].append(dict(stage='output_after_backward_'+str(cycle),tensor=after_output))
    row['observations'].append(dict(stage='seed_after_backward_'+str(cycle),tensor=after_seed))
    row['observations'].append(dict(stage='ancestors_after_backward_'+str(cycle),ancestors=N.ancestor_observations(s,ancestors)))
  for ancestor in seed_ancestors:
   q=s.one((147,1,2,ancestor));words=struct.unpack('<'+'Q'*(len(q['payload'])//8),q['payload']);g=s.one((91,ancestor))
   W.need(words[9]==0 and g['value']==0 and not g['payload'],'seed ancestors remain untracked and without gradients')
  W.need(s.snapshots==expected_snapshots(spec),'all declared frozen snapshots')
  audit=s.one((53,));row['public_audit_before_release']=dict(value=audit['value'],payload_hex=audit['payload'].hex())
  row['status']='PASS_COMPLETE_NATIVE_OBSERVATION'
 except N.Refusal as exc:row['error']=dict(stage=stage,type='Refusal',record=exc.record)
 except BaseException as exc:row['error']=dict(stage=stage,type=type(exc).__name__,message=str(exc),traceback=traceback.format_exc())
 finally:
  for handle in list(reversed(handles)):
   try:drop(handle)
   except BaseException as exc:
    row['cleanup'].append(dict(handle=handle,status='FAIL',type=type(exc).__name__,message=str(exc)));row['status']='FAIL_COMPLETE_NATIVE_OBSERVATION'
  try:
   audit=s.one((53,));row['public_audit_after_release']=dict(value=audit['value'],payload_hex=audit['payload'].hex())
  except BaseException as exc:
   row['cleanup_audit_error']=dict(type=type(exc).__name__,message=str(exc));row['status']='FAIL_COMPLETE_NATIVE_OBSERVATION'
  try:row['transport']=s.finish()
  except BaseException as exc:
   row['terminal_error']=dict(type=type(exc).__name__,message=str(exc));row['status']='FAIL_COMPLETE_NATIVE_OBSERVATION'
 row['snapshots']=row['snapshot_count']=s.snapshots
 row['successful_backward']=len(row['backward']);row['saved_error_count']=int('saved_refusal'in row);row['frames']=len(s.rows);row['warnings']=[]
 W.save(Path(folder)/'result.json',row);return row
def observe_all(binary,output,matrix):
 cases=expand(matrix);W.need(len(cases)==480 and all(c['index']==i for i,c in enumerate(cases)),'all 240 cases for each operation')
 output=Path(output);output.mkdir(parents=True,exist_ok=False);rows=[]
 for case in cases:
  row=execute(binary,output/('case-%03d'%case['index']),case);rows.append(row)
  print(json.dumps(dict(index=case['index'],status=row['status'],snapshots=row['snapshots'],frames=row['frames']),sort_keys=True),flush=True)
 report=dict(schema='heptatorch.floating-scan480.public-native.v1',status='PASS'if all(r['status']=='PASS_COMPLETE_NATIVE_OBSERVATION'for r in rows)else'FAIL',cases=480,observations=rows,snapshots=sum(r['snapshots']for r in rows),successful_backward=sum(r['successful_backward']for r in rows),Saved_errors=sum(r['saved_error_count']for r in rows),frames=sum(r['frames']for r in rows),native=W.pin(Path(binary).read_bytes()),only_public_protocol=True,process_memory_accessed=False,Torch_executed=False,numerical_comparison_performed=False,original35_qualified=False)
 W.save(output/'report.json',report);return report
