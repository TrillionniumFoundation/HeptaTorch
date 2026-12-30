#!/usr/bin/env python3
"""Prepare original65 on the actual logical_not110; no H execution."""
import ast,copy,hashlib,json,runpy
from pathlib import Path
W=Path(__file__).resolve().parent;O=W/'original';P=W/'prepared';P.mkdir(exist_ok=True)
U=W.parent/'unified-acceptance-next-v1';S=W.parent/'logical-not-source110-v1'
H='/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1'
C=H+'/r54-logical-not-supervised65-controls-v1';A=H+'/r54-logical-not-supervised65-actual-v1'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def row(n,b):return dict(path=C+'/'+n,**pin(b))
def write(n,b):
 p=P/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b);return row(n,b)
def save_original(n,b):
 p=O/n;p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():assert p.read_bytes()==b
 else:p.write_bytes(b)
 return b
def edits_inverse(before,changes):
 value=before;steps=[]
 for label,old,new in changes:
  old=old.encode()if isinstance(old,str)else old;new=new.encode()if isinstance(new,str)else new
  assert value.count(old)==1 and old!=new,(label,value.count(old));at=value.index(old);after=value[:at]+new+value[at+len(old):]
  steps.append(dict(label=label,offset=at,removed=old.decode(),inserted=new.decode(),before=pin(value),after=pin(after)));value=after
 back=value
 for s in reversed(steps):
  at,a,b=s['offset'],s['removed'].encode(),s['inserted'].encode();assert pin(back)==s['after']and back[at:at+len(b)]==b
  back=back[:at]+a+back[at+len(b):];assert pin(back)==s['before']
 assert back==before
 return value,dict(schema='r54.logical-not.complete-source-inverse.v1',before=dict(**pin(before),whole_utf8=before.decode()),after=dict(**pin(value),whole_utf8=value.decode()),steps=steps,whole_forward_equal=True,whole_inverse_equal=True)
def append_inverse(before,tail,label):
 after=before+tail
 return after,dict(schema='r54.logical-not.complete-source-inverse.v1',before=dict(**pin(before),whole_utf8=before.decode()),after=dict(**pin(after),whole_utf8=after.decode()),steps=[dict(label=label,offset=len(before),removed='',inserted=tail.decode(),before=pin(before),after=pin(after))],original_prefix_byte_equal=True,whole_forward_equal=True,whole_inverse_equal=True)
def object_inverse(before,after):
 a=json.loads(before);b=json.loads(after);changes=[]
 def walk(x,y,p):
  if type(x)is dict and type(y)is dict and set(x)==set(y):
   for k in sorted(x):walk(x[k],y[k],p+[k])
  elif x!=y or type(x)!=type(y):changes.append(dict(path=p,before=x,after=y))
 walk(a,b,[])
 def apply(v,reverse):
  v=copy.deepcopy(v)
  for e in reversed(changes)if reverse else changes:
   old,new=(e['after'],e['before'])if reverse else(e['before'],e['after'])
   if not e['path']:assert v==old;v=copy.deepcopy(new);continue
   x=v
   for k in e['path'][:-1]:x=x[k]
   assert x[e['path'][-1]]==old;x[e['path'][-1]]=copy.deepcopy(new)
  return v
 assert enc(a)==before and enc(b)==after and enc(apply(a,False))==after and enc(apply(b,True))==before
 return dict(schema='r54.logical-not.complete-metadata-inverse.v1',before=dict(**pin(before),whole_utf8=before.decode()),after=dict(**pin(after),whole_utf8=after.decode()),edits=changes,whole_forward_equal=True,whole_reverse_equal=True)
def functions(b):
 lines=b.splitlines(keepends=True)
 return{n.name:b''.join(lines[n.lineno-1:n.end_lineno])for n in ast.parse(b).body if isinstance(n,ast.FunctionDef)}
def main():
 actual_raw=(O/'SOURCE_REPORT.actual.json').read_bytes();actual=json.loads(actual_raw);hand_raw=(O/'SOURCE_HANDOFF.actual.json').read_bytes();handoff=json.loads(hand_raw)
 assert pin(actual_raw)==dict(bytes=452678,sha256='473f087203b867da2227223e559cabf98de6ec1b323331546c16a91691872425')
 assert pin(hand_raw)==dict(bytes=1028,sha256='b8d4a7e7d504626a233de1770c2c0b33cc9b8ce9e51e5767c459ddb478201884')
 assert actual['schema']=='r54.logical-not.complete110-materialization-proof.v1'and actual['status']=='PASS_COMPLETE110_SOURCE_PREPARATION_ONLY'
 assert actual['source_members']==110 and actual['changed_members']==3 and actual['unchanged_members']==107 and len(actual['output_rows'])==121 and len(actual['runtime_input_readback'])==345
 assert actual['complete64_external_calls']==dict(before=26477,after=26479)
 oldq_raw=save_original('PARENT_REQUEST.ready.json',(U/'prepared/REQUEST.ready.json').read_bytes());oldq=json.loads(oldq_raw)
 oldSB=save_original('PARENT_SOURCE_BINDING.py',(U/'prepared/UNIFIED_SOURCE_BINDING.py').read_bytes())
 oldTB=save_original('PARENT_TOOL_AUTHORITY.py',(U/'prepared/TOOL_AUTHORITY.py').read_bytes())
 before=save_original('PARENT_SUPERVISED_ORIGINAL65.py',(U/'prepared/SUPERVISED_ORIGINAL65.py').read_bytes())
 oldinv_raw=save_original('PARENT_COMPLETE_CONTROLLER_INVERSE.json',(U/'prepared/COMPLETE_CONTROLLER_INVERSE.json').read_bytes())
 write('PARENT_COMPLETE_CONTROLLER_INVERSE.json',oldinv_raw)
 assert pin(oldSB)==dict(bytes=22110,sha256='d568377db8819a2225306d528ffcf8e9d6bffbf7d3c1d80a21f88069ac12877f')
 q=copy.deepcopy(oldq)
 q.update(schema='r54.logical-not.complete110.supervised-original65-request.v1',output=A,candidate=H+'/r54-logical-not-source110-v1/candidate',expected_source_counts=dict(functions=4470,blocks=44363,instructions=211338,external_calls=26479,unit_count=64))
 for k in('prior_build','prior_native','previous_page_stack'):del q[k]
 for k in('source_index','origin_index','member_path_map','composition_index'):q[k]=actual[k]
 q['complete_source_custody']=actual['derivation'];q['source_preparation_report']=handoff['report'];q['source_preparation_handoff']=dict(path=H+'/r54-logical-not-source110-v1/HANDOFF.json',**pin(hand_raw))
 assert q['source_preparation_report']==dict(path=H+'/r54-logical-not-source110-v1/REPORT.json',**pin(actual_raw))
 q['materializer']=write('MATERIALIZE_LOGICAL_NOT_SOURCE110.py',(S/'prepared/MATERIALIZE_LOGICAL_NOT_SOURCE110.py').read_bytes())
 q['materializer_packet']=write('LOGICAL_NOT_MATERIALIZER_PACKET.json',(S/'prepared/PACKET.json').read_bytes())
 D=runpy.run_path(str(S/'prepared/MATERIALIZE_LOGICAL_NOT_SOURCE110.py'))
 assert set(actual['output_rows'])==set(D['EXPECTED_OUTPUTS'])and all({k:r[k]for k in('bytes','sha256')}==D['EXPECTED_OUTPUTS'][n]for n,r in actual['output_rows'].items())
 prior_flat=(U/'prepared/COMPOSITION_INDEX.json').read_bytes();flat=(S/'prepared/expected/COMPOSITION_INDEX.json').read_bytes()
 assert pin(prior_flat)=={k:oldq['composition_index'][k]for k in('bytes','sha256')}and pin(flat)=={k:q['composition_index'][k]for k in('bytes','sha256')}
 write('COMPOSITION_INDEX.json',flat);q['composition_inverse']=write('COMPOSITION_WHOLE_INVERSE.json',enc(D['metadata_inverse'](prior_flat,flat)))
 prior_scope=runpy.run_path(str(U/'prepared/UNIFIED_SOURCE_BINDING.py'))
 frozen={k:q[k]for k in prior_scope['UNIFIED_FROZEN']}
 tail=(W/'LOGICAL_NOT_SOURCE_BINDING.append.py').read_bytes()+b'\nLOGICAL_NOT_FROZEN=parse('+repr(json.dumps(frozen,sort_keys=True,separators=(',',':'))).encode()+b')\n'
 sb,sb_inv=append_inverse(oldSB,tail,'retain entire22110 two-parent verifier; independently recompute all current logical_not110')
 q['source_binding']=write('LOGICAL_NOT_SOURCE_BINDING.py',sb);write('SOURCE_BINDING_WHOLE_INVERSE.json',enc(sb_inv));write('PARENT_SOURCE_BINDING.py',oldSB)
 tb,tb_inv=edits_inverse(oldTB,[('only physical copied builder ROOT',"root=H+'/r54-unified-page-stack-supervised65-controls-v1'","root=H+'/r54-logical-not-supervised65-controls-v1'")])
 tool_scope=runpy.run_path(str(U/'prepared/TOOL_AUTHORITY.py'))
 q['header_model']=write('CHECK_COMPLETE_ORIGINAL_HEADER.py',(W.parent/'CHECK_PAGE_STACK_LINKER.py').read_bytes())
 for key,name in [('header_source_derivation','page_stack_source.py'),('header_parent_source','PARENT_SOURCE.hepta'),('header_candidate_source','CANDIDATE_SOURCE.hepta')]:
  q[key]=dict(path=tool_scope['CONTROL']+'/'+name,**{k:tool_scope['EXPECTED_FILES'][name][k]for k in('bytes','sha256')})
 header_frozen={k:q[k]for k in('header_model','header_source_derivation','header_parent_source','header_candidate_source')}
 middle=tb;tail=(W/'FRESH_IMAGE_STACK.append.py').read_bytes()+b'\nFRESH_STARTUP_FROZEN=parse('+repr(json.dumps(header_frozen,sort_keys=True,separators=(',',':'))).encode()+b')\n';tb+=tail
 tb_inv['steps'].append(dict(label='independent full original startup byte check for a genuinely new image',offset=len(middle),removed='',inserted=tail.decode(),before=pin(middle),after=pin(tb)));tb_inv['after']=dict(**pin(tb),whole_utf8=tb.decode())
 oldf,newf=functions(oldTB),functions(tb)
 assert all(oldf[n]==newf[n]for n in oldf if n!='builder_relation')
 tb_inv['unchanged_original_functions']={n:pin(oldf[n])for n in oldf if n!='builder_relation'}
 q['tool_authority_module']=write('TOOL_AUTHORITY.py',tb);write('TOOL_AUTHORITY_WHOLE_INVERSE.json',enc(tb_inv));write('PARENT_TOOL_AUTHORITY.py',oldTB)
 for n,key in [('tools/current_runtime/build.py','derived_builder'),('tools/stack_budget/inspect_stack.py','derived_inspector'),('BUILDER_WHOLE_INVERSE.json','builder_inverse')]:q[key]=write(n,(U/'prepared'/n).read_bytes())
 for n,key in [('H_LINKER_START.raw.json','h_start'),('H_LINKER_STATUS.raw.json','h_status'),('H_LINKER_STREAMS.raw.json','h_streams')]:q['tool_authority'][key]=write(n,(U/'prepared'/n).read_bytes())
 original=save_original('ORIGINAL_PAGE_CURSOR_SUPERVISED65.py',(U/'prepared/ORIGINAL_PAGE_CURSOR_SUPERVISED65.py').read_bytes());q['original_controller']=write('ORIGINAL_PAGE_CURSOR_SUPERVISED65.py',original)
 image_start=before.index(b' prior_build=parse(read(q["prior_build"]));prior_image=read(q["prior_native"])')
 image_end=before.index(b' product=put(O/"ORIGINAL65_PRODUCT_READBACK.json"',image_start)
 image_before=before[image_start:image_end]
 image_after=b''' image_relation=TB.fresh_image_stack(read,q,nb,J["stack"]["maximum_path_bytes"],J["stack"]["required_stack_bytes"])
 image_relation_entry=put(O/"COMPLETE_CURRENT_IMAGE_STARTUP_STACK.json",image_relation)
 assert J["inputs"][q["derived_builder"]["path"]]==pin(builder_raw) and J["inputs"][q["derived_inspector"]["path"]]==pin(source["tools/stack_budget/inspect_stack.py"])
 result.update(complete_current_image_startup_stack=image_relation_entry,actual_reserved_usable_stack_bytes=image_relation["reserved_usable_bytes"],original_24MiB_test_unchanged=True,old_object_equality_required=False,old_native_equality_required=False,prior_native_execution_qualification_inherited=False,complete64_machine_replay_required=True)
'''
 changes=[
 ('explicit new HIA scope','"""Fresh original65 on genuine unified110; full original gates and whole prior-native comparison."""','"""Fresh original65 on genuine logical_not110; original gates and complete current startup/stack checks."""'),
 ('exact new request schema','r54.unified-page-stack.complete110.supervised-original65-request.v1','r54.logical-not.complete110.supervised-original65-request.v1'),
 ('current complete source verifier pin',repr(pin(oldSB)),repr(pin(sb))),
 ('current source verifier module identity','unified_complete_source_binding','logical_not_complete_source_binding'),
 ('retain both actual parent preparation records',' numeric_preparation_entry=put(O/"COMPLETE_NUMERIC_PARENT_PREPARATION.json",P["numeric_parent_actual_preparation"])',' numeric_preparation_entry=put(O/"COMPLETE_NUMERIC_PARENT_PREPARATION.json",P["numeric_parent_actual_preparation"])\n unified_preparation_entry=put(O/"COMPLETE_UNIFIED_PARENT_PREPARATION.json",P["unified_parent_actual_preparation"])'),
 ('current whole input proof schema','r54.unified-page-stack.supervised65.complete-input-binding.v1','r54.logical-not.supervised65.complete-input-binding.v1'),
 ('exact new three source files and both whole parent records','all6_source_changes_and104_unchanged_checked=True,all2_function_changes_replayed=True,complete_numeric_parent_actual_preparation=numeric_preparation_entry,all82_physical_members_byte_identical=True,unified_matching_client_changed_and109_unchanged=True','all3_source_changes_and107_unchanged_checked=True,all2_logical_not_function_changes_replayed=True,complete_numeric_parent_actual_preparation=numeric_preparation_entry,complete_unified_parent_actual_preparation=unified_preparation_entry,all28_client_members_byte_identical=True'),
 ('complete current tool authority module pin',repr(pin(oldTB)),repr(pin(tb))),
 ('actual new64 static source counts','dict(functions=4470,blocks=44359,instructions=211317)','dict(functions=4470,blocks=44363,instructions=211338)'),
 ('all imported-call occurrences from new source','==q["expected_source_counts"]["external_calls"]==26477','==q["expected_source_counts"]["external_calls"]==26479'),
 ('actual cold build full new source counts','J["instructions"]==211317 and J["blocks"]==44359','J["instructions"]==211338 and J["blocks"]==44363'),
 ('new HIA requires fresh objects; validate full original guarded startup instead of old image equality',image_before,image_after),
 ('all current28 clients unchanged relative to unified source','changed_client_files=2,unchanged_client_files=26','changed_client_files=0,unchanged_client_files=28'),
 ('current complete actual build report schema','r54.unified-page-stack.supervised-original65-build.v1','r54.logical-not.supervised-original65-build.v1')]
 current,step_inv=edits_inverse(before,changes);q['controller']=write('SUPERVISED_ORIGINAL65.py',current)
 write('PARENT_SUPERVISED_ORIGINAL65.py',before);write('SUPERVISED65_LOGICAL_NOT_WHOLE_INVERSE.json',enc(step_inv))
 inv=json.loads(oldinv_raw)
 for s in step_inv['steps']:inv['edits'].append(dict(label=s['label'],offset=s['offset'],before_utf8=s['removed'],after_utf8=s['inserted'],input=s['before'],output=s['after']))
 inv['after']=pin(current);inv['source_binding_scope']='Recompute numeric110, unified110 and actual logical_not110; complete actual four-tool authority; fresh64+1 under original14 limits; full current guarded startup with proved stack; no old object/native equality qualification.'
 for block in inv['preserved_blocks']:
  raw=block['whole_utf8'].encode();assert original.count(raw)==current.count(raw)==1 and pin(raw)==block['identity'];block['current_offset']=current.index(raw)
 value=original
 for e in inv['edits']:
  a,b=e['before_utf8'].encode(),e['after_utf8'].encode();at=e['offset'];assert pin(value)==e['input']and value.count(a)==1 and value[at:at+len(a)]==a;value=value[:at]+b+value[at+len(a):];assert pin(value)==e['output']
 assert value==current
 for e in reversed(inv['edits']):
  a,b=e['before_utf8'].encode(),e['after_utf8'].encode();at=e['offset'];assert value[at:at+len(b)]==b;value=value[:at]+a+value[at+len(b):]
 assert value==original
 q['controller_adaptation']=write('COMPLETE_CONTROLLER_INVERSE.json',enc(inv))
 qr=enc(q);write('REQUEST.ready.json',qr);write('REQUEST_WHOLE_INVERSE.json',enc(object_inverse(oldq_raw,qr)))
 old_launch=save_original('PARENT_LAUNCH.ready.json',(U/'prepared/LAUNCH.ready.json').read_bytes());launch=json.loads(old_launch)
 launch.update(args=['-I','-S','-B',C+'/SUPERVISED_ORIGINAL65.py'],stdin=qr.decode(),idempotency_key='r54-logical-not-supervised-original65-v1')
 lr=enc(launch);write('LAUNCH.ready.json',lr);write('LAUNCH_WHOLE_INVERSE.json',enc(object_inverse(old_launch,lr)))
 for n in ('LOGICAL_NOT_SOURCE_BINDING.py','TOOL_AUTHORITY.py','SUPERVISED_ORIGINAL65.py','MATERIALIZE_LOGICAL_NOT_SOURCE110.py','CHECK_COMPLETE_ORIGINAL_HEADER.py'):
  b=(P/n).read_bytes();ast.parse(b,filename=n);compile(b,n,'exec',dont_inherit=True,optimize=0)
 output=dict(schema='r54.logical-not.original65-prepared-contract.v1',status='PREPARED_ONLY_UNEXECUTED',controls=C,output=A,source_index=q['source_index'],origin_index=q['origin_index'],member_path_map=q['member_path_map'],composition=q['composition_index'],actual_source_preparation=q['source_preparation_report'],unified_parent_source_index=oldq['source_index'],expected_source_counts=q['expected_source_counts'],next_native=None,whole110_sources=110,changed_source_files=3,unchanged_source_and_client_files=107,all28_clients_unchanged=True,original65_resources=q['resource'],original14_limits=q['limits'],original64_compilers_and1_linker=True,original3_compute_blocks=inv['preserved_blocks'],cumulative_controller_edits=len(inv['edits']),incremental_controller_edits=len(step_inv['steps']),source_binding_append_edits=1,tool_authority_edits=2,old_object_equality_required=False,old_native_equality_required=False,complete_current_startup_required=True,complete_new64_machine_replay_required=True,qualification=None,full_SOURCE_admission=None,original32_qualification=None,full3043_qualification=None,H_processes_started_by_agent=0)
 write('PREPARED_CONTRACT.json',enc(output))
 print(json.dumps(dict(status=output['status'],controller=pin(current),source_binding=pin(sb),tool_authority=pin(tb),request=pin(qr),launch=pin(lr),controller_edits=len(inv['edits']),incremental=len(step_inv['steps'])),sort_keys=True))
if __name__=='__main__':main()
