#!/usr/bin/env python3
"""Finite source interpretation of exact1542 + unchanged real Owner transaction.

All HIA helper instructions execute. The three named faults are explicitly
model-only after-call failures; they are not claimed as natural allocator faults.
The separate late bad-action frame requires no injected helper failure.
"""
from pathlib import Path
import base64,hashlib,json,struct,sys,traceback,zlib
from adview_model_harness import *

def whole_bytes(raw):
 compressed=zlib.compress(bytes(raw),9)
 return dict(pin(raw),codec='zlib-base64',compressed_bytes=len(compressed),compressed_sha256=hashlib.sha256(compressed).hexdigest(),base64=base64.b64encode(compressed).decode())

def two_release_orders(out):
 p=current_program();reports=[]
 for first in ['base','view']:
  start=p.steps;owner,b,bh,g=base(p,5);owner,v,vh,created=create_view(p,owner,b,bh,g)
  with mutable(p,owner)as s:ids=identities(p,s,[b,v]);initial=audit(p,s,'both live')
  history=[]
  order=[('base',b,bh),('view',v,vh)]if first=='base'else[('view',v,vh),('base',b,bh)]
  for at,(name,node,handle)in enumerate(order):
   owner,row=call_step(p,owner,[[165,1,4,handle,0,0,0,0]])
   need(row['status']==0,'actual transaction drop')
   with mutable(p,owner)as s:
    row['base_fields']=node_fields(p,s,b);row['view_fields']=node_fields(p,s,v)
    row['audit']=audit(p,s,name+' dropped')
    if at==0 and name=='base':
     need(row['base_fields']['304']==1 and row['base_fields']['200']==0,'base private lifetime')
     need(row['base_fields']['208']==2 and row['base_fields']['88']==row['base_fields']['600']==1,'both retains remain after base public drop')
    if at==0 and name=='view':
     need(row['base_fields']['304']==1 and row['base_fields']['200']==1,'base public lifetime')
     need(row['base_fields']['208']==row['base_fields']['88']==row['base_fields']['600']==0,'both retains released after view drop')
     need(row['view_fields']['304']==0,'view retired first')
    if at==1:row['retired']=retired(p,s,ids)
   history.append(dict(released=name,**row))
  p.call('close',owner);p.audit_model_ownership([])
  reports.append(dict(order=[x[0]for x in order],create=created,initial_audit=initial,release=history,instructions=p.steps-start))
 result=dict(status='PASS_LOCAL_REAL_OWNER_TWO_RELEASE_ORDERS_ONLY',cases=reports,model=p.summary(),native_or_Torch_executed=False)
 return save(out/'two-release-orders.json',result)

def fault_cases(out):
 p=current_program();results=[]
 for point in ['rankn_adview_alias_from_wire','to_view_root_retain','record']:
  owner,b,bh,g=base(p,5);original=bytes(owner.data);hit=[]
  def hook(vm,parent,callee,args,value):
   if parent!='rankn_adview_create'or callee!=point or hit:return value
   need(value>0,'only inject after real successful callee')
   s=args[1]if callee=='rankn_adview_alias_from_wire'else args[0]
   node=value if callee=='rankn_adview_alias_from_wire'else args[1]
   bf=node_fields(vm,s,b);vf=node_fields(vm,s,node)
   expected={'rankn_adview_alias_from_wire':(0,0,0),'to_view_root_retain':(1,0,1),'record':(2,1,1)}[point]
   need((bf['208'],bf['88'],bf['600'])==expected,'exact partial phase')
   trial=bytes(vm.memory(s));need(trial!=original,'real partial trial mutation')
   hit.append(dict(parent=parent,callee=callee,original_return=value,base_fields=bf,view_fields=vf,trial_before_injected_error=whole_bytes(trial)))
   vm.call('terror',s,9)
   return 0
  p.after_call=hook
  returned,row=call_step(p,owner,[[165,1,1,bh,96,len(g),0,0]],g)
  p.after_call=None
  need(len(hit)==1 and row['status']==9,'one exact explicit fault refusal')
  need(returned is owner and bytes(owner.data)==original,'complete original Owner identity/byte rollback')
  with mutable(p,owner)as s:postaudit=audit(p,s,'original after rollback')
  results.append(dict(point=point,mode='model-only post-call error; original callee ran completely',actual_owner_step=row,partial_trial=hit[0],before=whole_bytes(original),after=whole_bytes(owner.data),same_owner_object=True,whole_original_bytes_equal=True,original_audit=postaudit))
  p.call('close',owner);p.audit_model_ownership([])
 # Genuine two-command transaction: create succeeds, a later action is invalid.
 owner,b,bh,g=base(p,5);original=bytes(owner.data);seen=[]
 def witness(vm,parent,callee,args,value):
  if parent=='rankn_adview_create'and callee=='record':
   seen.append(dict(result=value,base=node_fields(vm,args[0],b),view=node_fields(vm,args[0],args[1])))
  return value
 p.after_call=witness
 commands=[[165,1,1,bh,160,len(g),0,0],[165,1,99,bh,0,0,0,0]]
 returned,row=call_step(p,owner,commands,g);p.after_call=None
 need(len(seen)==1 and seen[0]['result']>0 and seen[0]['base']['208']==2,'first complete create actually ran')
 need(row['status']==7 and returned is owner and bytes(owner.data)==original,'late frame refusal rolls back all bytes')
 with mutable(p,owner)as s:post=audit(p,s,'late failure original')
 results.append(dict(point='second-command-invalid-action',mode='unaltered actual HIA, no fault substitution',record_observation=seen,actual_owner_step=row,before=whole_bytes(original),after=whole_bytes(owner.data),same_owner_object=True,whole_original_bytes_equal=True,original_audit=post))
 p.call('close',owner);p.audit_model_ownership([])
 result=dict(status='PASS_LOCAL_REAL_OWNER_THREE_EXPLICIT_FAULTS_AND_ONE_LATE_REFUSAL_ONLY',cases=results,model=p.summary(),native_or_Torch_executed=False)
 return save(out/'owner-failure-rollback.json',result)

def four_frozen_cases(out):
 p=current_program(max_steps=400_000_000);reports=[]
 for expected,rawpin in original_cases():
  i=expected['spec']['index'];start=p.steps;dtype=expected['spec']['input']['dtype']
  owner,b,bh,g=base(p,dtype);owner,v,vh,creation=create_view(p,owner,b,bh,g)
  nodes={'input':v};handles={'input':vh};rows=[]
  for name in ['alias_a','alias_b']:
   owner,row=call_step(p,owner,[[165,1,5,vh,96,len(g),0,0]],g)
   need(row['status']==0,'explicit detached alias creation')
   handle=struct.unpack_from('<Q',bytes.fromhex(row['reply_hex']),48)[0]
   with mutable(p,owner)as s:node=p.call('rankn_lookup',s,handle);need(node>0,'detached alias live')
   nodes[name]=node;handles[name]=handle;rows.append(dict(name=name,**row))
  with mutable(p,owner)as s:
   gc=geometry(dtype,8);raw=bytes.fromhex(expected['before']['control']['physical_hex'])
   cn=p.call('rankn_create_from_wire',gc+raw,s,0,len(gc),len(gc),len(raw),0);need(cn>0,'independent noAD control')
   nodes['control']=cn;handles['control']=node_fields(p,s,cn)['192']
   ids=identities(p,s,[b,*nodes.values()])
   need(p.call('rankn_adview_drop_tensor',s,bh)!=0,'drop exact base public handle')
   bf=node_fields(p,s,b);need(bf['200']==0 and bf['208']==2 and bf['304']==1,'base alive only by original two holds')
   initial=snapshots(p,s,nodes);initial_relations=relations(p,s,nodes);audits=[audit(p,s,'initial')]
  need(initial==expected['before']and initial_relations==expected['initial_relations'],'all original initial17 fields and six relations')
  fills=[]
  for step in expected['fill_steps']:
   ng=int(step['spec']['no_grad']);before_bytes=bytes(owner.data)
   with mutable(p,owner)as s:before=snapshots(p,s,nodes);rb=relations(p,s,nodes)
   old=owner;owner,row=call_step(p,owner,[[163,1,1,vh,0x8000,ng,0,0]])
   want=0 if step['status']=='SUCCESS'else 5;need(row['status']==want,'unchanged frozen fill status')
   if want:need(owner is old and bytes(owner.data)==before_bytes,'actual grad refusal complete Owner rollback')
   else:need(owner is not old and not old.alive,'actual no_grad commit')
   with mutable(p,owner)as s:
    field=node_fields(p,s,v);version=p.call('tversion',s,v)
    need(p.call('rankn_adview_view_valid',s,v)==1,'stale attribute Version remains refreshable')
    if not want:need(field['656']<version,'actual shared bump leaves stale attr before refresh')
    need(p.call('rankn_adview_refresh',s,v)==1,'actual lazy refresh')
    refreshed=node_fields(p,s,v);need(refreshed['656']==version,'attr follows Version only after refresh')
    after=snapshots(p,s,nodes);ra=relations(p,s,nodes);audits.append(audit(p,s,'after fill'))
   need(before==step['before']and after==step['after']and rb==step['relations_before']and ra==step['relations_after'],'all original frozen fill snapshots and relations')
   delta={n:after[n]['version']-before[n]['version']for n in nodes}
   unchanged={n:after[n]['physical_hex']==before[n]['physical_hex']for n in nodes}
   need(delta==step['version_delta_by_name']and unchanged==step['physical_unchanged_by_name'],'frozen deltas/whole physical bytes')
   fills.append(dict(actual_owner_step=row,attr_before=field['656'],shared_version=version,attr_after=refreshed['656'],before=before,after=after,relations_before=rb,relations_after=ra,version_delta_by_name=delta,physical_unchanged_by_name=unchanged))
  with mutable(p,owner)as s:
   need(snapshots(p,s,nodes)==expected['after_all_fills']and relations(p,s,nodes)==expected['final_relations'],'original after all fills')
  live=dict(nodes);releases=[]
  for event in expected['release_events']:
   name=event['released'];n=live.pop(name)
   with mutable(p,owner)as s:
    fn='rankn_adview_drop_tensor'if name=='input'else'rankn_drop_tensor'
    need(p.call(fn,s,handles[name])!=0,'actual HIA public release')
    after=snapshots(p,s,live);rr=relations(p,s,live)
    alive={k:node_fields(p,s,node)['200']!=0 and node_fields(p,s,node)['304']!=0 for k,node in nodes.items()}
    need(after==event['survivors']and rr==event['survivor_relations']and alive==event['tensor_wrapper_alive'],'full original release survivors and lifetime')
    bf=node_fields(p,s,b);need((bf['304']!=0)==('input'in live),'base lifetime follows real view holds')
    audits.append(audit(p,s,'release '+name))
   releases.append(dict(released=name,survivors=after,survivor_relations=rr,public_wrapper_alive=alive,base_fields=bf))
  with mutable(p,owner)as s:final=retired(p,s,ids)
  p.call('close',owner);p.audit_model_ownership([])
  result=dict(status='PASS_LOCAL_RECONSTRUCTED_SOURCE_INTERPRETATION_ONLY',case=i,original_reference_line=rawpin,create=creation,aliases=rows,before=initial,initial_relations=initial_relations,fills=fills,releases=releases,final=final,audits=audits,instructions=p.steps-start,native_Torch_compiler_or_remote_SOURCE_executed=False)
  rowpin=save(out/f'case-{i}.json',result);reports.append(dict(case=i,**rowpin))
  print(json.dumps(dict(case=i,status=result['status'],instructions=p.steps-start,**rowpin)),flush=True)
 result=dict(status='PASS_LOCAL_RECONSTRUCTED_FOUR_ORIGINAL_VIEW_CASES_ONLY',cases=reports,model=p.summary(),prior_local_result_body_lost_after_transient_workspace_reset=True,prior_result_sha256='ce4d72c00a33feea5af9e4431b119b21dbe88ed7dc6bda7a1d935524973cd7af',no_prior_result_reconstructed_or_overwritten=True,native_Torch_compiler_or_remote_SOURCE_executed=False)
 return save(out/'four-cases.json',result)

def main():
 mode=sys.argv[1];out=ROOT/('local-'+mode+'-reconstructed-v1');out.mkdir(exist_ok=False)
 try:
  result={'orders':two_release_orders,'faults':fault_cases,'four':four_frozen_cases}[mode](out)
  print(json.dumps(dict(mode=mode,status='PASS_LOCAL_SOURCE_INTERPRETATION_ONLY',report=result)),flush=True)
 except BaseException as e:
  failure=dict(mode=mode,error=type(e).__name__,message=str(e),traceback=traceback.format_exc(),hia_stack=getattr(e,'hia_stack',None),native_executed=False)
  save(out/'failure.json',failure);print(json.dumps(failure),flush=True);raise
if __name__=='__main__':main()

