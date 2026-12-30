#!/usr/bin/env python3
"""Freeze fresh original65 for the actual unified110 endpoint; no H execution."""
import ast,copy,hashlib,json,runpy
from pathlib import Path
W=Path(__file__).resolve().parent;O=W/'original';P=W/'prepared';P.mkdir(exist_ok=True)
H='/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1'
C=H+'/r54-unified-page-stack-supervised65-controls-v1';A=H+'/r54-unified-page-stack-supervised65-actual-v1'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def row(n,b):return dict(path=C+'/'+n,**pin(b))
def write(n,b):
 p=P/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b);return row(n,b)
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
 return value,dict(schema='r54.unified-page-stack.complete-source-inverse.v1',before=dict(**pin(before),whole_utf8=before.decode()),after=dict(**pin(value),whole_utf8=value.decode()),steps=steps,whole_forward_equal=True,whole_inverse_equal=True)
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
 return dict(schema='r54.unified-page-stack.complete-metadata-inverse.v1',before=dict(**pin(before),whole_utf8=before.decode()),after=dict(**pin(after),whole_utf8=after.decode()),edits=changes,whole_forward_equal=True,whole_reverse_equal=True)
def main():
 contract=json.loads((W/'UNIFIED110_PRODUCER_CONTRACT.json').read_bytes());actual=json.loads((O/'UNIFIED_SOURCE_REPORT.actual.json').read_bytes())
 oldq=json.loads((O/'PAGE_STACK_SUPERVISED_REQUEST.json').read_bytes());oldSB=(O/'PAGE_STACK_SMALLINT_SOURCE_BINDING.py').read_bytes()
 assert pin(oldSB)==dict(bytes=10216,sha256='6eb55fa28e6784667bd40b35cf80b3c8a979a45829e1e23934a749d8a377fe2a')
 assert len(actual['output_rows'])==120 and actual['output_rows']==contract['complete_output_rows']
 q=copy.deepcopy(oldq);q.update(schema='r54.unified-page-stack.complete110.supervised-original65-request.v1',output=A,candidate=contract['source_candidate'],**contract['current_endpoint'])
 q['complete_source_custody']=actual['derivation'];q['source_preparation_report']=dict(path=contract['source_root']+'/REPORT.json',**pin((O/'UNIFIED_SOURCE_REPORT.actual.json').read_bytes()))
 q['source_preparation_handoff']=dict(path=contract['source_root']+'/HANDOFF.json',**pin((O/'UNIFIED_SOURCE_HANDOFF.actual.json').read_bytes()))
 q['materializer']=write('MATERIALIZE_UNIFIED_SOURCE110.py',(O/'UNIFIED_MATERIALIZE_SOURCE110.py').read_bytes())
 q['materializer_packet']=write('UNIFIED_MATERIALIZER_PACKET.json',(O/'UNIFIED_MATERIALIZER_PACKET.json').read_bytes())
 U=runpy.run_path(str(O/'UNIFIED_MATERIALIZE_SOURCE110.py'))
 parent_relation=json.loads((O/'NUMERIC_COMPLETE110_SOURCE_RELATION.json').read_bytes())
 old_flat=dict(schema='heptatorch.integrated-compat.source110.r53.v1',status='PASS_INTEGRATED_SOURCE_ONLY',actual_source=True,unit_count=64,limits=oldq['limits'],files={},source_relation=oldq['complete_source_custody'],actual_native=None,full_SOURCE_admission=None)
 for e in parent_relation['members']:
  d={'source82':'source82','client14':'client14','canonical_client14':'canonical-client14'}[e['group']];old_flat['files'][d+'/'+e['name']]={k:e['after'][k]for k in('bytes','sha256')}
 old_flat_raw=enc(old_flat);assert pin(old_flat_raw)=={k:oldq['composition_index'][k]for k in('bytes','sha256')}
 flat=copy.deepcopy(old_flat);flat['files']={n[len('candidate/'):]:{k:e[k]for k in('bytes','sha256')}for n,e in actual['output_rows'].items()if n.startswith('candidate/')};flat['source_relation']=q['complete_source_custody']
 flat_raw=enc(flat);q['composition_index']=write('COMPOSITION_INDEX.json',flat_raw)
 q['composition_inverse']=write('COMPOSITION_WHOLE_INVERSE.json',enc(U['metadata_inverse'](old_flat_raw,flat_raw)))
 frozen={k:q[k]for k in runpy.run_path(str(O/'PAGE_STACK_SMALLINT_SOURCE_BINDING.py'))['FROZEN']};frozen['composition_inverse']=q['composition_inverse']
 append=(W/'UNIFIED_SOURCE_BINDING.append.py').read_bytes()+b'\nUNIFIED_FROZEN=parse('+repr(json.dumps(frozen,sort_keys=True,separators=(',',':'))).encode()+b')\n'
 sb=oldSB+append;q['source_binding']=write('UNIFIED_SOURCE_BINDING.py',sb)
 sb_inv=dict(schema='r54.unified-page-stack.source-binding-one-append-inverse.v1',before=dict(**pin(oldSB),whole_utf8=oldSB.decode()),after=dict(**pin(sb),whole_utf8=sb.decode()),steps=[dict(label='retain complete original10216 verifier then independently verify genuine unified110',offset=len(oldSB),removed='',inserted=append.decode(),before=pin(oldSB),after=pin(sb))],original_prefix_byte_equal=True,whole_forward_equal=True,whole_inverse_equal=True)
 write('SOURCE_BINDING_WHOLE_INVERSE.json',enc(sb_inv));write('ORIGINAL_NUMERIC_SOURCE_BINDING.py',oldSB)
 prior_dir=W.parent/'page-stack-supervised65-actual-v1';pr=json.loads((prior_dir/'REPORT.json').read_bytes())
 previous=dict(report=dict(path=H+'/r54-page-stack-supervised65-actual-v1/REPORT.json',**pin((prior_dir/'REPORT.json').read_bytes())),build=pr['build'],products=pr['product_readback'],native=pr['native'],source_index=pr['source_index'])
 q['previous_page_stack']=previous
 oldTB=(O/'TOOL_AUTHORITY.py').read_bytes();tail=(W/'UNIFIED_IDENTICAL_PRODUCTS.append.py').read_bytes()+b'\nPREVIOUS_PAGE_STACK=parse('+repr(json.dumps(previous,sort_keys=True,separators=(',',':'))).encode()+b')\n'
 tb,tb_inv=edits_inverse(oldTB,[('only the physical copied builder ROOT location',"root=H+'/r54-page-stack-supervised65-controls-v1'","root=H+'/r54-unified-page-stack-supervised65-controls-v1'")])
 middle=tb;tb+=tail;tb_inv['steps'].append(dict(label='whole prior64 objects and da4398 byte relation without inherited qualification',offset=len(middle),removed='',inserted=tail.decode(),before=pin(middle),after=pin(tb)));tb_inv['after']=dict(**pin(tb),whole_utf8=tb.decode())
 q['tool_authority_module']=write('TOOL_AUTHORITY.py',tb);write('TOOL_AUTHORITY_WHOLE_INVERSE.json',enc(tb_inv));write('ORIGINAL_TOOL_AUTHORITY.py',oldTB)
 for n,key in [('tools/current_runtime/build.py','derived_builder'),('tools/stack_budget/inspect_stack.py','derived_inspector'),('BUILDER_WHOLE_INVERSE.json','builder_inverse')]:q[key]=write(n,(O/n).read_bytes())
 for n,key in [('H_LINKER_START.raw.json','h_start'),('H_LINKER_STATUS.raw.json','h_status'),('H_LINKER_STREAMS.raw.json','h_streams')]:q['tool_authority'][key]=write(n,(O/n).read_bytes())
 original=(O/'ORIGINAL_PAGE_CURSOR_SUPERVISED65.py').read_bytes();q['original_controller']=write('ORIGINAL_PAGE_CURSOR_SUPERVISED65.py',original)
 before=(O/'PAGE_STACK_SUPERVISED_ORIGINAL65.py').read_bytes()
 changes=[
 ('explicit fresh unified-source scope','"""Fresh original65 with the actual page-rounded-stack linker; unchanged110 application source."""','"""Fresh original65 on genuine unified110; full original gates and whole prior-native comparison."""'),
 ('new whole request identity','r54.page-stack.complete110.supervised-original65-request.v1','r54.unified-page-stack.complete110.supervised-original65-request.v1'),
 ('complete source verifier pin',repr(pin(oldSB)),repr(pin(sb))),
 ('source verifier identity','smallint_complete_source_binding','unified_complete_source_binding'),
 ('retain complete numeric-parent actual record',' preparation_entry=put(O/"COMPLETE_ACTUAL_SOURCE_PREPARATION.json",original_preparation)',' preparation_entry=put(O/"COMPLETE_ACTUAL_SOURCE_PREPARATION.json",original_preparation)\n numeric_preparation_entry=put(O/"COMPLETE_NUMERIC_PARENT_PREPARATION.json",P["numeric_parent_actual_preparation"])'),
 ('explicit current input proof schema','r54.copy-entry-phase64.supervised65.complete-input-binding.v1','r54.unified-page-stack.supervised65.complete-input-binding.v1'),
 ('both complete original and current source relation facts','all2_function_changes_replayed=True)','all2_function_changes_replayed=True,complete_numeric_parent_actual_preparation=numeric_preparation_entry,all82_physical_members_byte_identical=True,unified_matching_client_changed_and109_unchanged=True)'),
 ('whole derived authority pin',repr(pin(oldTB)),repr(pin(tb))),
 ('independent complete prior64 and whole native byte comparison',' image_relation_entry=put(O/"COMPLETE_IMAGE_FOUR_IMMEDIATE_RELATION.json",image_relation)',' image_relation_entry=put(O/"COMPLETE_IMAGE_FOUR_IMMEDIATE_RELATION.json",image_relation)\n unified_relation=TB.identical_page_stack_products(read,q["previous_page_stack"],J,objects,link,nb)\n unified_relation_entry=put(O/"COMPLETE_PRIOR_DA4398_BYTE_RELATION.json",unified_relation)\n result.update(whole_prior_da4398_byte_relation=unified_relation_entry,fresh64_objects_all_byte_equal=True,whole_prior_native_byte_equal=True,prior_native_execution_qualification_inherited=False)'),
 ('exact complete new execution report schema','r54.page-stack.supervised-original65-build.v1','r54.unified-page-stack.supervised-original65-build.v1')]
 current,step_inv=edits_inverse(before,changes);q['controller']=write('SUPERVISED_ORIGINAL65.py',current)
 write('PARENT_PAGE_STACK_SUPERVISED65.py',before);write('SUPERVISED65_UNIFIED_WHOLE_INVERSE.json',enc(step_inv))
 inv=json.loads((O/'COMPLETE_CONTROLLER_INVERSE.json').read_bytes())
 for s in step_inv['steps']:inv['edits'].append(dict(label=s['label'],offset=s['offset'],before_utf8=s['removed'],after_utf8=s['inserted'],input=s['before'],output=s['after']))
 inv['after']=pin(current);inv['source_binding_scope']='Recompute numeric110 plus actual unified110; actual four-tool authority and new64+1; full prior64 objects and da4398 native byte equality.'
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
 qr=enc(q);write('REQUEST.ready.json',qr);write('REQUEST_WHOLE_INVERSE.json',enc(object_inverse((O/'PAGE_STACK_SUPERVISED_REQUEST.json').read_bytes(),qr)))
 old_launch=(O/'LAUNCH.ready.json').read_bytes();launch=json.loads(old_launch);launch.update(args=['-I','-S','-B',C+'/SUPERVISED_ORIGINAL65.py'],stdin=qr.decode(),idempotency_key='r54-unified-page-stack-supervised-original65-v1')
 lr=enc(launch);write('LAUNCH.ready.json',lr);write('LAUNCH_WHOLE_INVERSE.json',enc(object_inverse(old_launch,lr)))
 for n in ('UNIFIED_SOURCE_BINDING.py','TOOL_AUTHORITY.py','SUPERVISED_ORIGINAL65.py','MATERIALIZE_UNIFIED_SOURCE110.py'):
  b=(P/n).read_bytes();ast.parse(b,filename=n);compile(b,n,'exec',dont_inherit=True,optimize=0)
 output=dict(schema='r54.unified-page-stack.original65-prepared-contract.v1',status='PREPARED_ONLY_UNEXECUTED',controls=C,output=A,source_index=q['source_index'],origin_index=q['origin_index'],member_path_map=q['member_path_map'],composition=q['composition_index'],actual_unified_preparation=q['source_preparation_report'],numeric_parent_source_index=oldq['source_index'],expected_previous_native=previous['native'],next_native=None,whole110_sources=110,unchanged82_physical_sources=True,changed_matching_clients=1,canonical14_unchanged=True,original65_resources=q['resource'],original14_limits=q['limits'],original64_compilers_and1_linker=True,original3_compute_blocks=inv['preserved_blocks'],cumulative_controller_edits=len(inv['edits']),incremental_controller_edits=len(step_inv['steps']),source_binding_append_edits=1,tool_authority_edits=2,qualification=None,full_SOURCE_admission=None,original32_qualification=None,full3043_qualification=None,H_processes_started_by_agent=0)
 write('PREPARED_CONTRACT.json',enc(output))
 print(json.dumps(dict(status=output['status'],controller=pin(current),source_binding=pin(sb),tool_authority=pin(tb),request=pin(qr),launch=pin(lr),controller_edits=len(inv['edits']),incremental=len(step_inv['steps'])),sort_keys=True))
if __name__=='__main__':main()
