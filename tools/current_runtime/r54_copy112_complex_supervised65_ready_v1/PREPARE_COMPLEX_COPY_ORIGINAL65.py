"""Pure preparation of a fresh complete65 on the complex-plus-copy source.

The default output is deliberately unbound. Actual source records are accepted
only as complete original bytes, including the source preparation job receipts.
This module never launches a compiler, linker, native application, or H process.
"""
import ast,copy,hashlib,json,types
from pathlib import Path
H='/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1'
C=H+'/r54-copy112-complex-logical-not-supervised65-controls-v1'
A=H+'/r54-copy112-complex-logical-not-supervised65-actual-v1'
SOURCE=H+'/r54-copy112-complex-logical-not-source110-v1'
COUNTS=dict(functions=4470,blocks=44425,instructions=211740,external_calls=26562,unit_count=64)
def need(ok,message):
 if not ok:raise ValueError(message)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def unique(pairs):
 out={}
 for k,v in pairs:
  need(k not in out,'no duplicate object field');out[k]=v
 return out
def parse(raw):return json.loads(raw,object_pairs_hook=unique)
def enc(value):return(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def ident(row):return{k:row[k]for k in('bytes','sha256')}
def row(name,b):return dict(path=C+'/'+name,**pin(b))
def module(raw,name):
 ast.parse(raw,filename=name);m=types.ModuleType(name);m.__file__=C+'/'+name
 exec(compile(raw,m.__file__,'exec',dont_inherit=True,optimize=0),m.__dict__);return m
def whole_edits(before,changes):
 value=before;steps=[]
 for label,a,b in changes:
  a=a.encode()if type(a)is str else a;b=b.encode()if type(b)is str else b
  need(a!=b and value.count(a)==1,'unique complete edit: '+label);at=value.index(a)
  after=value[:at]+b+value[at+len(a):]
  steps.append(dict(label=label,offset=at,removed=a.decode(),inserted=b.decode(),before=pin(value),after=pin(after)));value=after
 inv=dict(schema='r54.copy112-autograd.complete-source-inverse.v1',before=dict(**pin(before),whole_utf8=before.decode()),after=dict(**pin(value),whole_utf8=value.decode()),steps=steps,whole_forward_equal=True,whole_inverse_equal=True)
 verify_whole(inv);return value,inv
def whole_append(before,tail):
 after=before+tail
 inv=dict(schema='r54.copy112-autograd.complete-source-inverse.v1',before=dict(**pin(before),whole_utf8=before.decode()),after=dict(**pin(after),whole_utf8=after.decode()),steps=[dict(label='retain entire35063 three-parent source verifier and append independent current110 gate',offset=len(before),removed='',inserted=tail.decode(),before=pin(before),after=pin(after))],original_prefix_byte_equal=True,whole_forward_equal=True,whole_inverse_equal=True)
 verify_whole(inv);return after,inv
def verify_whole(inv):
 before=inv['before']['whole_utf8'].encode();after=inv['after']['whole_utf8'].encode()
 need(pin(before)==ident(inv['before'])and pin(after)==ident(inv['after']),'both whole source endpoints')
 v=before
 for s in inv['steps']:
  at,a,b=s['offset'],s['removed'].encode(),s['inserted'].encode()
  need(pin(v)==s['before']and v[at:at+len(a)]==a,'forward whole source range');v=v[:at]+b+v[at+len(a):];need(pin(v)==s['after'],'forward whole intermediate')
 need(v==after,'whole forward result')
 for s in reversed(inv['steps']):
  at,a,b=s['offset'],s['removed'].encode(),s['inserted'].encode()
  need(pin(v)==s['after']and v[at:at+len(b)]==b,'reverse whole source range');v=v[:at]+a+v[at+len(b):];need(pin(v)==s['before'],'reverse whole intermediate')
 need(v==before,'entire original restored');return before,after
def object_inverse(before,after):
 a=parse(before);b=parse(after);changes=[]
 def walk(x,y,path):
  if type(x)is dict and type(y)is dict and set(x)==set(y):
   for k in sorted(x):walk(x[k],y[k],path+[k])
  elif type(x)!=type(y)or x!=y:changes.append(dict(path=path,before=x,after=y))
 walk(a,b,[])
 def apply(start,reverse):
  value=copy.deepcopy(start)
  for e in reversed(changes)if reverse else changes:
   old,new=(e['after'],e['before'])if reverse else(e['before'],e['after'])
   if not e['path']:need(value==old,'whole metadata root');value=copy.deepcopy(new);continue
   v=value
   for k in e['path'][:-1]:v=v[k]
   need(v[e['path'][-1]]==old,'whole metadata leaf');v[e['path'][-1]]=copy.deepcopy(new)
  return value
 need(enc(a)==before and enc(b)==after and enc(apply(a,False))==after and enc(apply(b,True))==before,'complete metadata forward and reverse bytes')
 return dict(schema='r54.copy112-autograd.complete-metadata-inverse.v1',before=dict(**pin(before),whole_utf8=before.decode()),after=dict(**pin(after),whole_utf8=after.decode()),edits=changes,whole_forward_equal=True,whole_reverse_equal=True)
def verify_cumulative(original,current,inv):
 need(inv['before']==pin(original)and inv['after']==pin(current),'entire cumulative endpoints');v=original
 for e in inv['edits']:
  at,a,b=e['offset'],e['before_utf8'].encode(),e['after_utf8'].encode()
  need(pin(v)==e['input']and v.count(a)==1 and v[at:at+len(a)]==a,'original unique cumulative range');v=v[:at]+b+v[at+len(a):];need(pin(v)==e['output'],'whole cumulative intermediate')
 need(v==current,'complete original19396 forward')
 for e in reversed(inv['edits']):
  at,a,b=e['offset'],e['before_utf8'].encode(),e['after_utf8'].encode()
  need(pin(v)==e['output']and v[at:at+len(b)]==b,'complete cumulative reverse range');v=v[:at]+a+v[at+len(b):];need(pin(v)==e['input'],'complete reverse intermediate')
 need(v==original,'whole original19396 recovered')
 need(len(inv['preserved_blocks'])==3,'original three complete computational blocks')
 for block in inv['preserved_blocks']:
  raw=block['whole_utf8'].encode();need(original.count(raw)==current.count(raw)==1 and pin(raw)==block['identity'],'whole original computational block');block['current_offset']=current.index(raw)
 return inv
def derive(assets,actual=None):
 need(type(assets)is dict and set(assets)==set(INPUT_PINS),'all and only fixed complete factory inputs')
 for name,b in assets.items():need(type(b)is bytes and pin(b)==INPUT_PINS[name],'whole fixed factory input: '+name)
 parent=module(assets['PARENT_SOURCE_BINDING.py'],'parent_four_endpoint_source_binding')
 materializer=module(assets['CURRENT_MATERIALIZER.py'],'current_complex_copy_materializer')
 need(materializer.PACKET_PIN==pin(assets['CURRENT_MATERIALIZER_PACKET.json']),'full fixed current packet')
 proof=parse(assets['PREPARED_SOURCE_DERIVATION.json'])
 need(proof['schema']=='r54.copy112-complex-logical-not.complete110-materialization-proof.v1'and proof['status']=='PASS_COMPLETE110_SOURCE_PREPARATION_ONLY','entire prepared source proof schema')
 need(proof['source_members']==110 and proof['changed_members']==3 and proof['unchanged_members']==107 and proof['whole_reads']==230 and len(proof['whole_input_rows'])==115,'all original current source populations')
 need(proof['after_counts']=={k:COUNTS[k]for k in('functions','blocks','instructions')}and proof['original_limits']==parent.COPY112_FROZEN['limits'],'entire new source counts and original14 limits')
 expected=materializer.EXPECTED_OUTPUTS;need(len(expected)==121 and materializer.FROZEN['output']==SOURCE,'all121 current source outputs and fixed root')
 actual_rows={n:dict(path=SOURCE+'/'+n,**e)for n,e in sorted(expected.items())}
 for key,name,asset in [('source_index','SOURCE_INDEX.json','CURRENT_SOURCE_INDEX.json'),('origin_index','ORIGIN_SOURCE_INDEX.json','CURRENT_ORIGIN_INDEX.json'),('member_path_map','MEMBER_PATH_MAP.json','CURRENT_MEMBER_MAP.json'),('derivation','COMPLETE110_SOURCE_RELATION.json','CURRENT_SOURCE_RELATION.json'),('composition_index','COMPOSITION_INDEX.json','CURRENT_COMPOSITION_INDEX.json')]:
  need(proof[key]==actual_rows[name]and pin(assets[asset])==expected[name],'complete fixed prepared endpoint '+key)
 need(pin(assets['CURRENT_CONTINUATION.json'])==expected['COLD_CONTINUATION.unbound.json'],'whole unbound current source continuation')
 oldqraw=assets['PARENT_REQUEST.ready.json'];oldq=parse(oldqraw);q=copy.deepcopy(oldq)
 need(oldq['ready']is True and oldq['resource']==dict(timeout_seconds=600,memory_max_bytes=4294967296)and oldq['limits']==proof['original_limits'],'original65 request and all limits')
 files={}
 def add(name,b):
  need(name not in files,'one output identity');files[name]=b;return row(name,b)
 for name,src in [('PARENT_SOURCE_BINDING.py','PARENT_SOURCE_BINDING.py'),('PARENT_SUPERVISED_ORIGINAL65.py','PARENT_SUPERVISED_ORIGINAL65.py'),('PARENT_COMPLETE_CONTROLLER_INVERSE.json','PARENT_COMPLETE_CONTROLLER_INVERSE.json'),('ORIGINAL_PAGE_CURSOR_SUPERVISED65.py','ORIGINAL_PAGE_CURSOR_SUPERVISED65.py'),('TOOL_AUTHORITY.py','TOOL_AUTHORITY.py')]:add(name,assets[src])
 q.update(schema='r54.copy112-complex-logical-not.complete110.supervised-original65-request.v1',ready=actual is not None,output=A,candidate=SOURCE+'/candidate',expected_source_counts=copy.deepcopy(COUNTS),actual_source_job=None,source_preparation_execution=None)
 for key in('source_index','origin_index','member_path_map','complete_source_custody','composition_index','source_preparation_report','source_preparation_handoff'):q[key]=None
 q['materializer']=add('MATERIALIZE_COMPLEX_COPY_SOURCE110.py',assets['CURRENT_MATERIALIZER.py'])
 q['materializer_packet']=add('COMPLEX_COPY_MATERIALIZER_PACKET.json',assets['CURRENT_MATERIALIZER_PACKET.json'])
 add('COMPOSITION_INDEX.json',assets['CURRENT_COMPOSITION_INDEX.json'])
 composition_inverse=materializer.metadata_inverse(assets['PARENT_COMPOSITION_INDEX.json'],assets['CURRENT_COMPOSITION_INDEX.json'])
 q['composition_inverse']=add('COMPOSITION_WHOLE_INVERSE.json',enc(composition_inverse))
 q['original_controller']=row('ORIGINAL_PAGE_CURSOR_SUPERVISED65.py',assets['ORIGINAL_PAGE_CURSOR_SUPERVISED65.py'])
 q['tool_authority_module']=row('TOOL_AUTHORITY.py',assets['TOOL_AUTHORITY.py'])
 frozen=None;actual_fact=None
 if actual is not None:
  need(type(actual)is dict and set(actual)=={'report','handoff','source_index','start','status','streams'},'complete genuine source report/index/handoff and three original MCP records')
  need(all(type(b)is bytes for b in actual.values()),'original actual bytes, not reconstructed objects')
  need(actual['source_index']==assets['CURRENT_SOURCE_INDEX.json'],'whole genuine index equals frozen current index')
  report=parse(actual['report']);handoff=parse(actual['handoff'])
  scope=module(assets['PARENT_SOURCE_BINDING.py']+assets['APPEND.py']+b'\nCOMPLEX_COPY_FROZEN=None\n','source_execution_and_whole_report_validator')
  scope.verify_actual_complex_copy_preparation(report,proof,actual_rows)
  for key in('source_index','origin_index','member_path_map','composition_index'):q[key]=proof[key]
  q['complete_source_custody']=proof['derivation']
  q['source_preparation_report']=dict(path=SOURCE+'/REPORT.json',**pin(actual['report']))
  q['source_preparation_handoff']=dict(path=SOURCE+'/HANDOFF.json',**pin(actual['handoff']))
  expected_handoff=dict(schema='r54.copy112-complex-logical-not.complete110-materialization-handoff.v1',status=proof['status'],report=q['source_preparation_report'],source_index=proof['source_index'],continuation=proof['unbound_continuation'],ready_for_SOURCE_execution=False,full_SOURCE_admission=None,full3043_qualification=None)
  need(handoff==expected_handoff,'whole genuine current source-only handoff')
  for name,key in [('SOURCE_REPORT.actual.json','report'),('SOURCE_HANDOFF.actual.json','handoff'),('SOURCE_INDEX.actual.json','source_index')]:add(name,actual[key])
  execution=dict(job_id=scope.complex_copy_tool_json(actual['start'])['job']['id'],launch=add('SOURCE_MATERIALIZATION_LAUNCH.json',assets['SOURCE_MATERIALIZATION_LAUNCH.json']))
  for key in('start','status','streams'):execution[key]=add('H_SOURCE_'+key.upper()+'.raw.json',actual[key])
  q['source_preparation_execution']=execution;q['actual_source_job']=execution['job_id']
  def execution_read(e):
   name=e['path'].removeprefix(C+'/');need(e['path']==C+'/'+name and name in files and pin(files[name])==ident(e),'whole original actual execution record');return files[name]
  actual_fact=scope.verify_complex_copy_execution(execution_read,q,report,assets['CURRENT_MATERIALIZER.py'],assets['CURRENT_MATERIALIZER_PACKET.json'])
  keys=set(parent.COPY112_FROZEN)|{'source_preparation_execution','actual_source_job'}
  frozen={k:q[k]for k in sorted(keys)}
 tail=assets['APPEND.py']+b'\nCOMPLEX_COPY_FROZEN='+ (b'None'if frozen is None else b'parse('+repr(json.dumps(frozen,sort_keys=True,separators=(',',':'))).encode()+b')')+b'\n'
 source_binding,source_inverse=whole_append(assets['PARENT_SOURCE_BINDING.py'],tail)
 source_inverse['steps'][0]['label']='retain complete51618 four-parent source verifier and append exact fifth endpoint'
 verify_whole(source_inverse)
 q['source_binding']=add('COMPLEX_COPY_SOURCE_BINDING.py',source_binding);add('SOURCE_BINDING_WHOLE_INVERSE.json',enc(source_inverse))
 before=assets['PARENT_SUPERVISED_ORIGINAL65.py']
 changes=[
  ('explicit complex plus copy source scope','"""Fresh original65 on genuine copy112/logical_not110; complete original gates and startup/stack checks."""','"""Fresh original65 on genuine complex/copy110; complete original gates and startup/stack checks."""'),
  ('exact new request schema','r54.copy112-autograd.complete110.supervised-original65-request.v1','r54.copy112-complex-logical-not.complete110.supervised-original65-request.v1'),
  ('whole new source verifier pin',repr(pin(assets['PARENT_SOURCE_BINDING.py'])),repr(pin(source_binding))),
  ('source verifier module identity','copy112_complete_source_binding','complex_copy_complete_source_binding'),
  ('retain complete actual copy112 parent preparation',' logical_not_preparation_entry=put(O/"COMPLETE_LOGICAL_NOT_PARENT_PREPARATION.json",P["logical_not_parent_actual_preparation"])',' logical_not_preparation_entry=put(O/"COMPLETE_LOGICAL_NOT_PARENT_PREPARATION.json",P["logical_not_parent_actual_preparation"])\n copy112_preparation_entry=put(O/"COMPLETE_COPY112_PARENT_PREPARATION.json",P["copy112_parent_actual_preparation"])'),
  ('whole current input record schema','r54.copy112-autograd.supervised65.complete-input-binding.v1','r54.copy112-complex-logical-not.supervised65.complete-input-binding.v1'),
  ('all current changes and complete parent custody','all6_source_changes_and104_unchanged_checked=True,all7_copy112_function_changes_replayed=True,both_logical_not_function_bodies_unchanged=True,complete_numeric_parent_actual_preparation=numeric_preparation_entry,complete_unified_parent_actual_preparation=unified_preparation_entry,complete_logical_not_parent_actual_preparation=logical_not_preparation_entry,all28_client_members_byte_identical=True','all3_source_changes_and107_unchanged_checked=True,all3_complex_logical_not_function_changes_replayed=True,all7_copy112_after_bodies_unchanged=True,complete_numeric_parent_actual_preparation=numeric_preparation_entry,complete_unified_parent_actual_preparation=unified_preparation_entry,complete_logical_not_parent_actual_preparation=logical_not_preparation_entry,complete_copy112_parent_actual_preparation=copy112_preparation_entry,all28_client_members_byte_identical=True'),
  ('complete current source counts','dict(functions=4470,blocks=44423,instructions=211711)','dict(functions=4470,blocks=44425,instructions=211740)'),
  ('new full actual build source counts','J["instructions"]==211711 and J["blocks"]==44423','J["instructions"]==211740 and J["blocks"]==44425'),
  ('current entire actual build report schema','r54.copy112-autograd.supervised-original65-build.v1','r54.copy112-complex-logical-not.supervised-original65-build.v1')]
 controller,direct=whole_edits(before,changes)
 q['controller']=add('SUPERVISED_ORIGINAL65.py',controller);add('SUPERVISED65_COMPLEX_COPY_WHOLE_INVERSE.json',enc(direct))
 cumulative=parse(assets['PARENT_COMPLETE_CONTROLLER_INVERSE.json'])
 need(len(cumulative['edits'])==61 and cumulative['after']==pin(before),'all61 original controller edits retained')
 original=assets['ORIGINAL_PAGE_CURSOR_SUPERVISED65.py'];verify_cumulative(original,before,cumulative)
 for s in direct['steps']:cumulative['edits'].append(dict(label=s['label'],offset=s['offset'],before_utf8=s['removed'],after_utf8=s['inserted'],input=s['before'],output=s['after']))
 cumulative['after']=pin(controller);cumulative['source_binding_scope']='Recompute numeric110, unified110, logical_not110, copy112110 and the current three-function complex110. Bind genuine source execution; preserve all seven copy bodies, the complete original65 runtime observation, all14 limits and full startup/stack checks. No qualification transfer.'
 verify_cumulative(original,controller,cumulative)
 q['controller_adaptation']=add('COMPLETE_CONTROLLER_INVERSE.json',enc(cumulative))
 phase='ready'if actual is not None else'unbound'
 qr=enc(q);add('REQUEST.'+phase+'.json',qr);add('REQUEST_WHOLE_INVERSE.json',enc(object_inverse(oldqraw,qr)))
 oldlaunchraw=assets['PARENT_LAUNCH.ready.json'];launch=parse(oldlaunchraw)
 launch.update(args=['-I','-S','-B',C+'/SUPERVISED_ORIGINAL65.py'],stdin=qr.decode(),idempotency_key='r54-copy112-complex-logical-not-supervised-original65-v1')
 lr=enc(launch);add('LAUNCH.'+phase+'.json',lr);add('LAUNCH_WHOLE_INVERSE.json',enc(object_inverse(oldlaunchraw,lr)))
 need(launch['timeout_seconds']==600 and launch['memory_max_bytes']==4294967296 and launch['nice']==0 and launch['env']=={}and 'cpu_quota'not in launch and 'cpu_quota_percent'not in launch,'whole original cold resource envelope')
 syntax={}
 for name,b in files.items():
  if name.endswith('.py'):ast.parse(b,filename=name);compile(b,name,'exec',dont_inherit=True,optimize=0);syntax[name]=pin(b)
 contract=dict(schema='r54.copy112-complex-logical-not.original65-prepared-contract.v1',status='READY_BOUND_TO_GENUINE_SOURCE_NOT_EXECUTED'if actual is not None else'UNBOUND_PENDING_GENUINE_SOURCE_PREPARATION',controls=C,output=A,ready=q['ready'],actual_source_index=q['source_index'],actual_source_report=q['source_preparation_report'],actual_source_handoff=q['source_preparation_handoff'],actual_source_job=q['actual_source_job'],actual_source_execution=actual_fact,expected_source_index=proof['source_index'],expected_origin_index=proof['origin_index'],expected_member_path_map=proof['member_path_map'],expected_source_relation=proof['derivation'],expected_composition=proof['composition_index'],expected_source_counts=COUNTS,original14_limits=q['limits'],original65_resources=q['resource'],original65_launch_nice=0,original65_launch_env={},whole110_members=110,changed_source_members=3,unchanged_source_members=107,changed_whole_functions=3,unchanged_whole_functions=4467,all28_clients_unchanged=True,all_seven_copy_bodies_unchanged=True,instruction_delta_from_copy112=29,block_delta_from_copy112=2,cross_unit_call_delta=0,code_size_estimate=None,prior_native_headroom_bytes=None,last_f7ec_native_headroom_bytes=4096,capacity_requires_actual_new65=True,original64_compilers_and1_linker=True,original_child_argv_cwd_env_preserved=True,original_compute_blocks=cumulative['preserved_blocks'],parent_controller_edits=61,direct_controller_edits=len(direct['steps']),cumulative_controller_edits=len(cumulative['edits']),source_binding_append_steps=1,tool_authority_byte_equal=True,tool_authority=row('TOOL_AUTHORITY.py',assets['TOOL_AUTHORITY.py']),original_linker=q['linker'],original_compiler=q['compiler'],existing_exact_builder=q['derived_builder'],existing_exact_inspector=q['derived_inspector'],fresh_image_stack_required=True,original_24MiB_test_unchanged=True,old_native_equality_required=False,old_object_equality_required=False,whole64_machine_readback_required=True,python_AST_and_compile=syntax,actual_cold=None,actual_native=None,full_SOURCE_admission=None,qualification=None,original112_native_qualification=None,public_api112_native_qualification=None,H_processes_started_by_agent=0)
 add('PREPARED_CONTRACT.json',enc(contract))
 return files,contract

INPUT_PINS=parse('{"APPEND.py":{"bytes":12810,"sha256":"e80ce4f333a17482a013322144020b1e9f47e9ce94f8ed3fac931352958b1d9b"},"CURRENT_COMPOSITION_INDEX.json":{"bytes":20728,"sha256":"73463b7d65485e91e332535404117e6532e43f3e37bfd546512385a25615547a"},"CURRENT_CONTINUATION.json":{"bytes":2657,"sha256":"be2bd54d5c7789d6ae67645d64c7548f142d222e4130225ee32039b04ca39e10"},"CURRENT_MATERIALIZER.py":{"bytes":49882,"sha256":"0db80edf2557a7c3c45901948e970815293b824d1fa6d1eb58d5337af456f5b4"},"CURRENT_MATERIALIZER_PACKET.json":{"bytes":454824,"sha256":"b47aa82a3123cfa6fd8f6f6982865657328915112ecc3b222a85490bca342f54"},"CURRENT_MEMBER_MAP.json":{"bytes":91362,"sha256":"111e2df00894d4d52a074ef58afbb2df858f16313d9bc317b9535b8d19504a2a"},"CURRENT_ORIGIN_INDEX.json":{"bytes":43023,"sha256":"d76776843b173b0c2fd524a09edffee9a88d7e5a870ed4723ce8d2d4bcb8b018"},"CURRENT_SOURCE_INDEX.json":{"bytes":43040,"sha256":"e1bc1fa97cebdde604129cff5dbf4cade487412b3d4f1df23cb25ca8a391a050"},"CURRENT_SOURCE_RELATION.json":{"bytes":252949,"sha256":"21bb541a9c6af59349798baa10c13775db93847eebb33b4dbb3a687bd9288e94"},"ORIGINAL_PAGE_CURSOR_SUPERVISED65.py":{"bytes":19396,"sha256":"fc4bedc5644a18fab5feedf04312a7b95394a1cac380302c832db7c2a6da610b"},"PARENT_COMPLETE_CONTROLLER_INVERSE.json":{"bytes":62081,"sha256":"1d4dc4743366e9819f6f426d786e7c5279468da2a8b5b8d67bd4bdd901f3d866"},"PARENT_COMPOSITION_INDEX.json":{"bytes":20717,"sha256":"5810fb0569099a1f4c6aa9c0445ded306243ef478048d3ea98661ad27adda534"},"PARENT_LAUNCH.ready.json":{"bytes":12275,"sha256":"185d40dd52ea2ee900635c74903fca89b1231e45a92909b9a147cb0ff2c33545"},"PARENT_REQUEST.ready.json":{"bytes":11046,"sha256":"24f2eb9f499e984d1c02fdd0b28271eb0103e3830bc778344700663f3051dbc3"},"PARENT_SOURCE_BINDING.py":{"bytes":51618,"sha256":"f82aafc0abb95ac74bb38fb216d5cc9d573654650d8cd7e0c2d9818a79b165b1"},"PARENT_SUPERVISED_ORIGINAL65.py":{"bytes":13297,"sha256":"67acf6a7d231d88eb081d135a98278f8423cbaed27561f89b237ef69264507ba"},"PREPARED_SOURCE_DERIVATION.json":{"bytes":166641,"sha256":"36eec0f93a52aee74c1ad2d2e5ca4bf6ac3705e25de8c526fd2b4025c2b8b93b"},"SOURCE_MATERIALIZATION_LAUNCH.json":{"bytes":564657,"sha256":"f65e5ca9d499b74a59ea98d7c1bd40deda3f669ca23732bfc61082a66b5612cd"},"TOOL_AUTHORITY.py":{"bytes":33024,"sha256":"fe06c0b93d09dfd86ab08488c76f57f7961efc5fb92964b71fe10f48fc494422"}}')
