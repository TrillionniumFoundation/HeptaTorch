"""Pure preparation of a fresh complete65 on the seven-function copy112 source.

The default output is deliberately unbound. Actual source records are accepted
only as complete original bytes, including the source preparation job receipts.
This module never launches a compiler, linker, native application, or H process.
"""
import ast,copy,hashlib,json,types
from pathlib import Path
H='/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1'
C=H+'/r54-copy112-autograd-supervised65-controls-v1'
A=H+'/r54-copy112-autograd-supervised65-actual-v1'
SOURCE=H+'/r54-copy112-autograd-source110-v1'
COUNTS=dict(functions=4470,blocks=44423,instructions=211711,external_calls=26562,unit_count=64)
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
 parent=module(assets['PARENT_SOURCE_BINDING.py'],'parent_three_endpoint_source_binding')
 materializer=module(assets['CURRENT_MATERIALIZER.py'],'current_copy112_materializer')
 need(materializer.PACKET_PIN==pin(assets['CURRENT_MATERIALIZER_PACKET.json']),'full fixed current packet')
 proof=parse(assets['PREPARED_SOURCE_DERIVATION.json'])
 need(proof['schema']=='r54.copy112-autograd.complete110-materialization-proof.v1'and proof['status']=='PASS_COMPLETE110_SOURCE_PREPARATION_ONLY','entire prepared source proof schema')
 need(proof['source_members']==110 and proof['changed_members']==6 and proof['unchanged_members']==104 and proof['whole_reads']==230 and len(proof['whole_input_rows'])==115,'all original current source populations')
 need(proof['after_counts']=={k:COUNTS[k]for k in('functions','blocks','instructions')}and proof['original_limits']==parent.LOGICAL_NOT_FROZEN['limits'],'entire new source counts and original14 limits')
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
 q.update(schema='r54.copy112-autograd.complete110.supervised-original65-request.v1',ready=actual is not None,output=A,candidate=SOURCE+'/candidate',expected_source_counts=copy.deepcopy(COUNTS),actual_source_job=None,source_preparation_execution=None)
 for key in('source_index','origin_index','member_path_map','complete_source_custody','composition_index','source_preparation_report','source_preparation_handoff'):q[key]=None
 q['materializer']=add('MATERIALIZE_COPY112_SOURCE110.py',assets['CURRENT_MATERIALIZER.py'])
 q['materializer_packet']=add('COPY112_MATERIALIZER_PACKET.json',assets['CURRENT_MATERIALIZER_PACKET.json'])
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
  scope=module(assets['PARENT_SOURCE_BINDING.py']+assets['APPEND.py']+b'\nCOPY112_FROZEN=None\n','source_execution_and_whole_report_validator')
  scope.verify_actual_copy112_preparation(report,proof,actual_rows)
  for key in('source_index','origin_index','member_path_map','composition_index'):q[key]=proof[key]
  q['complete_source_custody']=proof['derivation']
  q['source_preparation_report']=dict(path=SOURCE+'/REPORT.json',**pin(actual['report']))
  q['source_preparation_handoff']=dict(path=SOURCE+'/HANDOFF.json',**pin(actual['handoff']))
  expected_handoff=dict(schema='r54.copy112-autograd.complete110-materialization-handoff.v1',status=proof['status'],report=q['source_preparation_report'],source_index=proof['source_index'],continuation=proof['unbound_continuation'],ready_for_SOURCE_execution=False,full_SOURCE_admission=None,full3043_qualification=None)
  need(handoff==expected_handoff,'whole genuine current source-only handoff')
  for name,key in [('SOURCE_REPORT.actual.json','report'),('SOURCE_HANDOFF.actual.json','handoff'),('SOURCE_INDEX.actual.json','source_index')]:add(name,actual[key])
  execution=dict(job_id=scope.copy112_tool_json(actual['start'])['job']['id'],launch=add('SOURCE_MATERIALIZATION_LAUNCH.json',assets['SOURCE_MATERIALIZATION_LAUNCH.json']))
  for key in('start','status','streams'):execution[key]=add('H_SOURCE_'+key.upper()+'.raw.json',actual[key])
  q['source_preparation_execution']=execution;q['actual_source_job']=execution['job_id']
  def execution_read(e):
   name=e['path'].removeprefix(C+'/');need(e['path']==C+'/'+name and name in files and pin(files[name])==ident(e),'whole original actual execution record');return files[name]
  actual_fact=scope.verify_copy112_execution(execution_read,q,report,assets['CURRENT_MATERIALIZER.py'],assets['CURRENT_MATERIALIZER_PACKET.json'])
  keys=set(parent.LOGICAL_NOT_FROZEN)|{'source_preparation_execution','actual_source_job'}
  frozen={k:q[k]for k in sorted(keys)}
 tail=assets['APPEND.py']+b'\nCOPY112_FROZEN='+ (b'None'if frozen is None else b'parse('+repr(json.dumps(frozen,sort_keys=True,separators=(',',':'))).encode()+b')')+b'\n'
 source_binding,source_inverse=whole_append(assets['PARENT_SOURCE_BINDING.py'],tail)
 q['source_binding']=add('COPY112_SOURCE_BINDING.py',source_binding);add('SOURCE_BINDING_WHOLE_INVERSE.json',enc(source_inverse))
 before=assets['PARENT_SUPERVISED_ORIGINAL65.py']
 changes=[
  ('explicit seven-function source scope','"""Fresh original65 on genuine logical_not110; original gates and complete current startup/stack checks."""','"""Fresh original65 on genuine copy112/logical_not110; complete original gates and startup/stack checks."""'),
  ('exact new request schema','r54.logical-not.complete110.supervised-original65-request.v1','r54.copy112-autograd.complete110.supervised-original65-request.v1'),
  ('whole new source verifier pin',repr(pin(assets['PARENT_SOURCE_BINDING.py'])),repr(pin(source_binding))),
  ('source verifier module identity','logical_not_complete_source_binding','copy112_complete_source_binding'),
  ('retain complete actual logical_not parent preparation',' unified_preparation_entry=put(O/"COMPLETE_UNIFIED_PARENT_PREPARATION.json",P["unified_parent_actual_preparation"])',' unified_preparation_entry=put(O/"COMPLETE_UNIFIED_PARENT_PREPARATION.json",P["unified_parent_actual_preparation"])\n logical_not_preparation_entry=put(O/"COMPLETE_LOGICAL_NOT_PARENT_PREPARATION.json",P["logical_not_parent_actual_preparation"])'),
  ('whole current input record schema','r54.logical-not.supervised65.complete-input-binding.v1','r54.copy112-autograd.supervised65.complete-input-binding.v1'),
  ('all current changes and complete parent custody','all3_source_changes_and107_unchanged_checked=True,all2_logical_not_function_changes_replayed=True,complete_numeric_parent_actual_preparation=numeric_preparation_entry,complete_unified_parent_actual_preparation=unified_preparation_entry,all28_client_members_byte_identical=True','all6_source_changes_and104_unchanged_checked=True,all7_copy112_function_changes_replayed=True,both_logical_not_function_bodies_unchanged=True,complete_numeric_parent_actual_preparation=numeric_preparation_entry,complete_unified_parent_actual_preparation=unified_preparation_entry,complete_logical_not_parent_actual_preparation=logical_not_preparation_entry,all28_client_members_byte_identical=True'),
  ('complete current source counts','dict(functions=4470,blocks=44363,instructions=211338)','dict(functions=4470,blocks=44423,instructions=211711)'),
  ('all current imported call occurrences','==q["expected_source_counts"]["external_calls"]==26479','==q["expected_source_counts"]["external_calls"]==26562'),
  ('new full actual build source counts','J["instructions"]==211338 and J["blocks"]==44363','J["instructions"]==211711 and J["blocks"]==44423'),
  ('current entire actual build report schema','r54.logical-not.supervised-original65-build.v1','r54.copy112-autograd.supervised-original65-build.v1')]
 controller,direct=whole_edits(before,changes)
 q['controller']=add('SUPERVISED_ORIGINAL65.py',controller);add('SUPERVISED65_COPY112_WHOLE_INVERSE.json',enc(direct))
 cumulative=parse(assets['PARENT_COMPLETE_CONTROLLER_INVERSE.json'])
 need(len(cumulative['edits'])==50 and cumulative['after']==pin(before),'all50 original controller edits retained')
 original=assets['ORIGINAL_PAGE_CURSOR_SUPERVISED65.py'];verify_cumulative(original,before,cumulative)
 for s in direct['steps']:cumulative['edits'].append(dict(label=s['label'],offset=s['offset'],before_utf8=s['removed'],after_utf8=s['inserted'],input=s['before'],output=s['after']))
 cumulative['after']=pin(controller);cumulative['source_binding_scope']='Recompute numeric110, unified110, logical_not110 and current seven-function copy112110. Bind actual materialization records; preserve complete original65 compiler/linker observation and14limits, full startup/stack checks, no native qualification transfer.'
 verify_cumulative(original,controller,cumulative)
 q['controller_adaptation']=add('COMPLETE_CONTROLLER_INVERSE.json',enc(cumulative))
 phase='ready'if actual is not None else'unbound'
 qr=enc(q);add('REQUEST.'+phase+'.json',qr);add('REQUEST_WHOLE_INVERSE.json',enc(object_inverse(oldqraw,qr)))
 oldlaunchraw=assets['PARENT_LAUNCH.ready.json'];launch=parse(oldlaunchraw)
 launch.update(args=['-I','-S','-B',C+'/SUPERVISED_ORIGINAL65.py'],stdin=qr.decode(),idempotency_key='r54-copy112-autograd-supervised-original65-v1')
 lr=enc(launch);add('LAUNCH.'+phase+'.json',lr);add('LAUNCH_WHOLE_INVERSE.json',enc(object_inverse(oldlaunchraw,lr)))
 need(launch['timeout_seconds']==600 and launch['memory_max_bytes']==4294967296 and launch['nice']==0 and launch['env']=={}and 'cpu_quota'not in launch and 'cpu_quota_percent'not in launch,'whole original cold resource envelope')
 syntax={}
 for name,b in files.items():
  if name.endswith('.py'):ast.parse(b,filename=name);compile(b,name,'exec',dont_inherit=True,optimize=0);syntax[name]=pin(b)
 contract=dict(schema='r54.copy112-autograd.original65-prepared-contract.v1',status='READY_BOUND_TO_GENUINE_SOURCE_NOT_EXECUTED'if actual is not None else'UNBOUND_PENDING_GENUINE_SOURCE_PREPARATION',controls=C,output=A,ready=q['ready'],actual_source_index=q['source_index'],actual_source_report=q['source_preparation_report'],actual_source_handoff=q['source_preparation_handoff'],actual_source_job=q['actual_source_job'],actual_source_execution=actual_fact,expected_source_index=proof['source_index'],expected_origin_index=proof['origin_index'],expected_member_path_map=proof['member_path_map'],expected_source_relation=proof['derivation'],expected_composition=proof['composition_index'],expected_source_counts=COUNTS,original14_limits=q['limits'],original65_resources=q['resource'],original65_launch_nice=0,original65_launch_env={},whole110_members=110,changed_source_members=6,unchanged_source_members=104,changed_whole_functions=7,unchanged_whole_functions=4463,all28_clients_unchanged=True,both_logical_not_bodies_unchanged=True,instruction_delta_from_logical_not=373,block_delta_from_logical_not=60,cross_unit_call_delta=83,code_size_estimate=None,prior_native_headroom_bytes=4096,capacity_requires_actual_new65=True,original64_compilers_and1_linker=True,original_child_argv_cwd_env_preserved=True,original_compute_blocks=cumulative['preserved_blocks'],parent_controller_edits=50,direct_controller_edits=len(direct['steps']),cumulative_controller_edits=len(cumulative['edits']),source_binding_append_steps=1,tool_authority_byte_equal=True,tool_authority=row('TOOL_AUTHORITY.py',assets['TOOL_AUTHORITY.py']),original_linker=q['linker'],original_compiler=q['compiler'],existing_exact_builder=q['derived_builder'],existing_exact_inspector=q['derived_inspector'],fresh_image_stack_required=True,original_24MiB_test_unchanged=True,old_native_equality_required=False,old_object_equality_required=False,whole64_machine_readback_required=True,python_AST_and_compile=syntax,actual_cold=None,actual_native=None,full_SOURCE_admission=None,qualification=None,original112_native_qualification=None,H_processes_started_by_agent=0)
 add('PREPARED_CONTRACT.json',enc(contract))
 return files,contract

INPUT_PINS=parse('{"APPEND.py":{"bytes":12231,"sha256":"c5948a6359204037d4ca934a44d0007f16c9fc1838d676fe5424e26a2afa7074"},"CURRENT_COMPOSITION_INDEX.json":{"bytes":20717,"sha256":"5810fb0569099a1f4c6aa9c0445ded306243ef478048d3ea98661ad27adda534"},"CURRENT_CONTINUATION.json":{"bytes":2555,"sha256":"89bf2e2adeefc8d27fe7b06eb2aefc2771e3908d82affd8779000834ac7bc67a"},"CURRENT_MATERIALIZER.py":{"bytes":50089,"sha256":"6f31ca230945ec2ed093f60d6a8be6b474ed2fdab47e3fa355f0a49794e04730"},"CURRENT_MATERIALIZER_PACKET.json":{"bytes":667603,"sha256":"5d66aee985bdb93474214c3100ab57b010bc240c3a626490852cbdbaa46a84b8"},"CURRENT_MEMBER_MAP.json":{"bytes":89535,"sha256":"75e9d3738aaaf04973b4565328fe79bcca84140e7c82b5a2653d9cf9c93ad058"},"CURRENT_ORIGIN_INDEX.json":{"bytes":41781,"sha256":"d74f968ab8f60503c0fe1713af059233684bf610e9c899f0f142d954ca548be1"},"CURRENT_SOURCE_INDEX.json":{"bytes":41792,"sha256":"6bac3c1eaab911c690550805a45702822568c954795c2b73c5764d978505c3ad"},"CURRENT_SOURCE_RELATION.json":{"bytes":169443,"sha256":"db2cc7fa1db372491b7b79ada733851823ee063d4a9c132066a5fcb277fbfeda"},"ORIGINAL_PAGE_CURSOR_SUPERVISED65.py":{"bytes":19396,"sha256":"fc4bedc5644a18fab5feedf04312a7b95394a1cac380302c832db7c2a6da610b"},"PARENT_COMPLETE_CONTROLLER_INVERSE.json":{"bytes":55368,"sha256":"a0acd34f97416d9f2e02ed9b56ae20315ace669c21a4de74ba820c0883c0d288"},"PARENT_COMPOSITION_INDEX.json":{"bytes":20712,"sha256":"24a361eacadd00926c83c66427aed82b36230912d184d9f573ca34e662f409fa"},"PARENT_LAUNCH.ready.json":{"bytes":10800,"sha256":"5051af9cfca250496f7cf8df76405e15ca596d186a45138e73686a834c38109f"},"PARENT_REQUEST.ready.json":{"bytes":9663,"sha256":"1880a5e289a622ac6f4d7c1a4801e9c756842a98c2c23ff083b75b3f8f559a9b"},"PARENT_SOURCE_BINDING.py":{"bytes":35063,"sha256":"ee2892a425d33cfb103c41863b760c895d7157d74b0fd5c6b5a48ae9cba12fee"},"PARENT_SUPERVISED_ORIGINAL65.py":{"bytes":13037,"sha256":"972214f4b83fc386016fdab20e07cc3b3c58fcbcd28ea6c79ae963f22ac32571"},"PREPARED_SOURCE_DERIVATION.json":{"bytes":165215,"sha256":"58ed379e4720c8935c98d70ed877c3a0d5298ef9a7ace01cbc2eee4e9c49b239"},"SOURCE_MATERIALIZATION_LAUNCH.json":{"bytes":799627,"sha256":"804b7ffcdf231988f1de903a0c2e73edd6370968738cc330f6fe3ab28d958517"},"TOOL_AUTHORITY.py":{"bytes":33024,"sha256":"fe06c0b93d09dfd86ab08488c76f57f7961efc5fb92964b71fe10f48fc494422"}}')
