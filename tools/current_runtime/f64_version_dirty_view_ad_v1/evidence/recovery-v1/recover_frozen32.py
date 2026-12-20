"""Recover the frozen checker and require its previously recorded whole-file SHA."""
from pathlib import Path
import hashlib, json

R=Path(__file__).resolve().parent
old_path=R.parent/'HeptaTorch-root-recovery-v1/f64-derived-view-ad-v1/check_native.py'
old=old_path.read_text()
assert len(old.encode())==9174
def replace_section(text,name,next_name,new):
    start=text.index('def '+name+'(')
    end=text.index('def '+next_name+'(',start)
    return text[:start]+new+text[end:]

new=old.replace('"""Strict native late-enable AD with independent coordinate Jacobians."""','"""Native version-dirty F64 view rebasing with independent coordinate Jacobians."""',1)
new=replace_section(new,'cases','expected',r'''def cases():
 rows=[]
 routes=[('as_strided111',(2,),(2,),1),('transpose159',(3,2),(1,3),0),('strided60014',(3,2),(1,3),0)]
 for route,shape,strides,offset in routes:
  for mode in ('weighted_square','weighted_unobserved','retained','retained_before_forward','stale','rollback','freed','direct_unobserved','sum_unobserved'):
   rows.append(dict(name=route+'_'+mode,route=route,shape=shape,strides=strides,offset=offset,mode=mode))
 for name,shape,strides,offset in [('overlap',(2,3),(1,1),1),('empty',(0,3),(3,1),0),('scalar',(),(),4)]:
  rows.append(dict(name='direct_'+name,route='as_strided111',shape=shape,strides=strides,offset=offset,mode='direct_unobserved'))
 rows.append(dict(name='dirty_base_toggle_before_view_query',route='as_strided111',shape=(2,),strides=(2,),offset=1,mode='toggle_before_query'))
 rows.append(dict(name='dirty_precreated257_atomic_refusal',route='as_strided111',shape=(257,),strides=(0,),offset=2,mode='capacity'))
 return rows
''')
new=replace_section(new,'expected','make_view',r'''def expected(spec):
 values=[8.]*6
 order=[spec['offset']+sum(i*s for i,s in zip(coord,spec['strides']))for coord in itertools.product(*(range(d)for d in spec['shape']))]
 weights=[float(i+1)for i in range(len(order))]
 if spec['mode']=='capacity':return dict(addresses=order,allowed_refusal_statuses=[5,7])
 direct=spec['mode']=='direct_unobserved';summed=spec['mode']=='sum_unobserved'
 contribution=[1. if summed else w if direct else 2.*values[i]*w for i,w in zip(order,weights)]
 root=[0.]*6
 for i,g in zip(order,contribution):root[i]+=g
 output=[sum(values[i]for i in order)]if summed else[values[i]if direct else values[i]*values[i]for i in order]
 return dict(values=values,addresses=order,weights=weights,result_shape=()if summed else spec['shape'],result_seed=[1.]if summed else weights,view_gradient=contribution,parent_contribution=root,parent_gradient=[11.+x for x in root],output=output)
''')
new=replace_section(new,'execute','main',r'''def execute(session,spec,wanted,row):
 root=session.from_bytes(packed([2.,3.,4.,5.,6.,7.]),(2,3),dtype=ht.float64)
 view=make_view(session,root,spec)
 need(not root.requires_grad and not view.requires_grad,'view is created before enabling either gradient flag')
 original_version=root.metadata().version
 C.fill(root,8.)
 need(root.metadata().version==original_version+1,'the native shared Version changes before enabling AD')
 row['last_completed_stage']='untracked_view_created_and_real_version_changed'
 root.requires_grad_(True)
 if spec['mode']=='toggle_before_query':
  root.requires_grad_(False)
  need(not view.requires_grad and view.is_leaf,'disabled base before any enabled-view query keeps a leaf without an edge')
  root.requires_grad_(True)
 root.grad=session.full((2,3),11.,dtype=ht.float64);gradient=root.grad
 row['last_completed_stage']='base_enabled_and_gradient_bound'
 if spec['mode']=='capacity':
  watched={'base':root,'view':view,'gradient':gradient};before=C.snapshots(watched)
  try:view*view
  except ht.NativeError as error:
   need(error.status in wanted['allowed_refusal_statuses'],'the unchanged 256-element arithmetic bound rejects this view')
   need(C.snapshots(watched)==before and root.grad is gradient,'unsupported capacity preserves aliases and bound gradients')
   return dict(disposition='unsupported_capacity_preserved',status=error.status,observed=before)
  raise AssertionError('257-element view must remain outside the admitted finite reverse domain')
 retained=spec['mode']in('retained','retained_before_forward')
 unobserved=spec['mode']in('weighted_unobserved','retained_before_forward','direct_unobserved','sum_unobserved')
 if not unobserved:
  need(view.requires_grad and not view.is_leaf,'observing a version-dirty late view creates a real backward edge')
  need(view.to_bytes()==packed([wanted['values'][i]for i in wanted['addresses']]),'native values match independent logical-address enumeration')
 if spec['mode']=='retained_before_forward':view.retain_grad()
 result=view if spec['mode']=='direct_unobserved'else view.sum()if spec['mode']=='sum_unobserved'else view*view
 row['last_completed_stage']='native_consumer_completed'
 if retained:
  if spec['mode']=='retained':view.retain_grad()
  result.retain_grad();root.requires_grad_(True)
 seed=session.from_bytes(packed(wanted['result_seed']),wanted['result_shape'],dtype=ht.float64)
 if spec['mode']=='direct_unobserved':
  result.backward(seed)
  row['last_completed_stage']='direct_backward_without_explicit_view_metadata_query'
 need(view.requires_grad and not view.is_leaf,'a consumed version-dirty view has a real nonleaf edge')
 need(root.metadata().storage_id==view.metadata().storage_id and root.metadata().version_id==view.metadata().version_id,'native Storage and Version aliasing is preserved')
 need(result.to_bytes()==packed(wanted['output']),'native forward output matches independent expectation')
 watched={'base':root,'view':view,'gradient':gradient,'result':result,'seed':seed}
 if spec['mode']=='stale':
  C.fill(root,9.);before=C.snapshots(watched);C.refuses(6,lambda:result.backward(seed))
  need(C.snapshots(watched)==before and root.grad is gradient,'Saved-version refusal preserves all visible state and bound gradients')
  return dict(disposition='saved_refusal_preserved',status=6,observed=before)
 if spec['mode']=='rollback':
  before=C.snapshots(watched)
  C.refuses(6,lambda:session.native.request([C.fill_command(root,9.),(57,result._handle,seed._handle,0)]))
  need(C.snapshots(watched)==before and root.grad is gradient,'same-frame mutation plus Saved failure rolls back every observed object')
 if spec['mode']!='direct_unobserved':result.backward(seed,retain_graph=retained)
 need(root.grad is not None and root.grad.to_bytes()==packed(wanted['parent_gradient']),'native root VJP equals coordinate Jacobian plus pre-existing gradient')
 if retained:
  need(view.grad.to_bytes()==packed(wanted['view_gradient']),'retained view gradient uses view coordinates')
  need(result.grad.to_bytes()==packed(wanted['result_seed']),'retained result receives the original seed')
  result.backward(seed,retain_graph=True)
  need(root.grad.to_bytes()==packed([11.+2.*x for x in wanted['parent_contribution']]),'repeat accumulates each root contribution exactly once')
  need(view.grad.to_bytes()==packed([2.*x for x in wanted['view_gradient']]),'retained view gradient accumulates twice')
  need(result.grad.to_bytes()==packed([2.*x for x in wanted['result_seed']]),'retained result gradient accumulates twice')
 if spec['mode']=='freed':
  before=C.snapshots(watched);C.refuses(5,lambda:result.backward(seed))
  need(C.snapshots(watched)==before and root.grad is gradient,'a consumed real graph refuses reuse atomically')
 row['last_completed_stage']='independent_coordinate_vjp_and_lifecycle_checked'
 return dict(disposition='supported_exact',observed=C.snapshots(watched))
''')
new=new.replace("schema='heptatorch.f64-late-enable-derived-ad.strict-native-v1'","schema='heptatorch.f64-version-dirty-view-rebase.strict-native-v1'",1)
new=new.replace('torch_or_numpy_executed=False,full_pytorch_rewrite_complete=False','torch_or_numpy_executed=False,version_dirty_before_enable_scope=True,unmutated_zero_edge_arithmetic_qualified=False,full_pytorch_rewrite_complete=False',1)
raw=new.encode()
report=dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),recorded_expected_bytes=10667,recorded_expected_sha256='a4ee284a5b10a77ccd3f9fd33ebfc2877fa99413e47df35b3761e421713cbb33')
print(json.dumps(report,sort_keys=True))
assert report['bytes']==report['recorded_expected_bytes'] and report['sha256']==report['recorded_expected_sha256']
with (R/'check_native.py').open('xb')as f:f.write(raw)
with (R/'frozen32-source-recovery.json').open('x')as f:json.dump(dict(report,whole_original_source_exactly_recovered=True,old_primary_execution_not_replayed=True),f,sort_keys=True,indent=2);f.write('\n')
