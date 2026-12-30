"""Derive a pure fifth-source original65 factory from the reviewed four-source one."""
from pathlib import Path
import ast,hashlib,json,runpy

HERE=Path(__file__).resolve().parent
PARENT=HERE.parent.parent/'precision-copy112-supervised65-v1'
SOURCE=HERE.parent/'logical-not-complex-copy-source110-v1'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():assert p.read_bytes()==b,str(p)
 else:
  with p.open('xb')as f:f.write(b)

def main():
 original=(PARENT/'PREPARE_COPY112_ORIGINAL65.py').read_bytes()
 assert pin(original)==dict(bytes=21720,sha256='acff62a3efb1b30d1d101da4397b81737a306e1b63136cb8456d276df773f48f')
 assets={}
 for name,src in {
   'PARENT_SOURCE_BINDING.py':'COPY112_SOURCE_BINDING.py','PARENT_SUPERVISED_ORIGINAL65.py':'SUPERVISED_ORIGINAL65.py',
   'PARENT_COMPLETE_CONTROLLER_INVERSE.json':'COMPLETE_CONTROLLER_INVERSE.json',
   'ORIGINAL_PAGE_CURSOR_SUPERVISED65.py':'ORIGINAL_PAGE_CURSOR_SUPERVISED65.py',
   'TOOL_AUTHORITY.py':'TOOL_AUTHORITY.py','PARENT_REQUEST.ready.json':'REQUEST.ready.json',
   'PARENT_LAUNCH.ready.json':'LAUNCH.ready.json','PARENT_COMPOSITION_INDEX.json':'COMPOSITION_INDEX.json'}.items():
  assets[name]=(PARENT/'ready'/src).read_bytes()
 for name,src in {
   'CURRENT_MATERIALIZER.py':'MATERIALIZE_COMPLEX_COPY_SOURCE110.py',
   'CURRENT_MATERIALIZER_PACKET.json':'PACKET.json',
   'SOURCE_MATERIALIZATION_LAUNCH.json':'MATERIALIZATION_LAUNCH.json',
   'CURRENT_SOURCE_INDEX.json':'expected/SOURCE_INDEX.json',
   'CURRENT_ORIGIN_INDEX.json':'expected/ORIGIN_SOURCE_INDEX.json',
   'CURRENT_MEMBER_MAP.json':'expected/MEMBER_PATH_MAP.json',
   'CURRENT_SOURCE_RELATION.json':'expected/COMPLETE110_SOURCE_RELATION.json',
   'CURRENT_COMPOSITION_INDEX.json':'expected/COMPOSITION_INDEX.json',
   'CURRENT_CONTINUATION.json':'expected/COLD_CONTINUATION.unbound.json'}.items():
  assets[name]=(SOURCE/'prepared'/src).read_bytes()
 assets['APPEND.py']=(HERE/'COMPLEX_COPY_SOURCE_BINDING.append.py').read_bytes()
 assets['PREPARED_SOURCE_DERIVATION.json']=enc(json.loads((SOURCE/'prepared/LOCAL_DERIVATION.json').read_bytes())['proof'])
 assert len(assets)==19
 for name,raw in assets.items():put(HERE/'factory-inputs'/name,raw)
 current=original;steps=[]
 def edit(label,a,b,count=1,derive_only=False):
  nonlocal current
  a,b=a.encode(),b.encode();assert a!=b
  for i in range(count):
   start=current.index(b'def derive(')if derive_only else 0
   stop=current.index(b'\nINPUT_PINS=')if derive_only else len(current)
   scope=current[start:stop];assert scope.count(a)==count-i,(label,scope.count(a),count-i)
   at=start+scope.index(a);new=current[:at]+b+current[at+len(a):]
   steps.append(dict(label=label,offset=at,removed=a.decode(),inserted=b.decode(),before=pin(current),after=pin(new)));current=new
 def d(label,a,b,count=1):edit(label,a,b,count,True)
 edit('current candidate explanation','Pure preparation of a fresh complete65 on the seven-function copy112 source.','Pure preparation of a fresh complete65 on the complex-plus-copy source.')
 edit('fresh control root',"C=H+'/r54-copy112-autograd-supervised65-controls-v1'","C=H+'/r54-copy112-complex-logical-not-supervised65-controls-v1'")
 edit('fresh actual root',"A=H+'/r54-copy112-autograd-supervised65-actual-v1'","A=H+'/r54-copy112-complex-logical-not-supervised65-actual-v1'")
 edit('actual new source root',"SOURCE=H+'/r54-copy112-autograd-source110-v1'","SOURCE=H+'/r54-copy112-complex-logical-not-source110-v1'")
 edit('current complete tuple','COUNTS=dict(functions=4470,blocks=44423,instructions=211711,external_calls=26562,unit_count=64)','COUNTS=dict(functions=4470,blocks=44425,instructions=211740,external_calls=26562,unit_count=64)')
 d('parent gate scope','parent_three_endpoint_source_binding','parent_four_endpoint_source_binding')
 d('current materializer namespace','current_copy112_materializer','current_complex_copy_materializer')
 d('current prepared source schema',"proof['schema']=='r54.copy112-autograd.complete110-materialization-proof.v1'","proof['schema']=='r54.copy112-complex-logical-not.complete110-materialization-proof.v1'")
 d('three current file changes',"proof['changed_members']==6 and proof['unchanged_members']==104","proof['changed_members']==3 and proof['unchanged_members']==107")
 d('complete four-source parent constant','parent.LOGICAL_NOT_FROZEN','parent.COPY112_FROZEN',2)
 d('new request schema',"schema='r54.copy112-autograd.complete110.supervised-original65-request.v1'","schema='r54.copy112-complex-logical-not.complete110.supervised-original65-request.v1'")
 d('exact current materializer filename',"add('MATERIALIZE_COPY112_SOURCE110.py'","add('MATERIALIZE_COMPLEX_COPY_SOURCE110.py'")
 d('exact current packet filename',"add('COPY112_MATERIALIZER_PACKET.json'","add('COMPLEX_COPY_MATERIALIZER_PACKET.json'")
 d('unbound current constant in validation module',"b'\\nCOPY112_FROZEN=None\\n'","b'\\nCOMPLEX_COPY_FROZEN=None\\n'")
 d('full current source record verification','scope.verify_actual_copy112_preparation','scope.verify_actual_complex_copy_preparation')
 d('current source handoff schema',"schema='r54.copy112-autograd.complete110-materialization-handoff.v1'","schema='r54.copy112-complex-logical-not.complete110-materialization-handoff.v1'")
 d('exact raw source MCP parser','scope.copy112_tool_json','scope.complex_copy_tool_json')
 d('exact current original source invocation','scope.verify_copy112_execution','scope.verify_complex_copy_execution')
 d('separate new endpoint constant',"b'\\nCOPY112_FROZEN='","b'\\nCOMPLEX_COPY_FROZEN='")
 d('accurate whole retained prefix explanation',
   "source_binding,source_inverse=whole_append(assets['PARENT_SOURCE_BINDING.py'],tail)",
   "source_binding,source_inverse=whole_append(assets['PARENT_SOURCE_BINDING.py'],tail)\n source_inverse['steps'][0]['label']='retain complete51618 four-parent source verifier and append exact fifth endpoint'\n verify_whole(source_inverse)")
 d('new source verifier filename',"add('COPY112_SOURCE_BINDING.py'","add('COMPLEX_COPY_SOURCE_BINDING.py'")
 body=current.decode();a=body.index(' changes=[',body.index('def derive('));z=body.index('\n controller,direct=whole_edits(before,changes)',a)
 replacement=''' changes=[
  ('explicit complex plus copy source scope','"""Fresh original65 on genuine copy112/logical_not110; complete original gates and startup/stack checks."""','"""Fresh original65 on genuine complex/copy110; complete original gates and startup/stack checks."""'),
  ('exact new request schema','r54.copy112-autograd.complete110.supervised-original65-request.v1','r54.copy112-complex-logical-not.complete110.supervised-original65-request.v1'),
  ('whole new source verifier pin',repr(pin(assets['PARENT_SOURCE_BINDING.py'])),repr(pin(source_binding))),
  ('source verifier module identity','copy112_complete_source_binding','complex_copy_complete_source_binding'),
  ('retain complete actual copy112 parent preparation',' logical_not_preparation_entry=put(O/"COMPLETE_LOGICAL_NOT_PARENT_PREPARATION.json",P["logical_not_parent_actual_preparation"])',' logical_not_preparation_entry=put(O/"COMPLETE_LOGICAL_NOT_PARENT_PREPARATION.json",P["logical_not_parent_actual_preparation"])\\n copy112_preparation_entry=put(O/"COMPLETE_COPY112_PARENT_PREPARATION.json",P["copy112_parent_actual_preparation"])'),
  ('whole current input record schema','r54.copy112-autograd.supervised65.complete-input-binding.v1','r54.copy112-complex-logical-not.supervised65.complete-input-binding.v1'),
  ('all current changes and complete parent custody','all6_source_changes_and104_unchanged_checked=True,all7_copy112_function_changes_replayed=True,both_logical_not_function_bodies_unchanged=True,complete_numeric_parent_actual_preparation=numeric_preparation_entry,complete_unified_parent_actual_preparation=unified_preparation_entry,complete_logical_not_parent_actual_preparation=logical_not_preparation_entry,all28_client_members_byte_identical=True','all3_source_changes_and107_unchanged_checked=True,all3_complex_logical_not_function_changes_replayed=True,all7_copy112_after_bodies_unchanged=True,complete_numeric_parent_actual_preparation=numeric_preparation_entry,complete_unified_parent_actual_preparation=unified_preparation_entry,complete_logical_not_parent_actual_preparation=logical_not_preparation_entry,complete_copy112_parent_actual_preparation=copy112_preparation_entry,all28_client_members_byte_identical=True'),
  ('complete current source counts','dict(functions=4470,blocks=44423,instructions=211711)','dict(functions=4470,blocks=44425,instructions=211740)'),
  ('new full actual build source counts','J["instructions"]==211711 and J["blocks"]==44423','J["instructions"]==211740 and J["blocks"]==44425'),
  ('current entire actual build report schema','r54.copy112-autograd.supervised-original65-build.v1','r54.copy112-complex-logical-not.supervised-original65-build.v1')]'''
 d('complete explicit ten controller edits',body[a:z],replacement)
 d('current direct inverse filename',"add('SUPERVISED65_COPY112_WHOLE_INVERSE.json'","add('SUPERVISED65_COMPLEX_COPY_WHOLE_INVERSE.json'")
 d('retain61 original steps',"len(cumulative['edits'])==50","len(cumulative['edits'])==61")
 d('retain61 original steps label','all50 original controller edits retained','all61 original controller edits retained')
 d('scope includes all five complete sources',
   'Recompute numeric110, unified110, logical_not110 and current seven-function copy112110. Bind actual materialization records; preserve complete original65 compiler/linker observation and14limits, full startup/stack checks, no native qualification transfer.',
   'Recompute numeric110, unified110, logical_not110, copy112110 and the current three-function complex110. Bind genuine source execution; preserve all seven copy bodies, the complete original65 runtime observation, all14 limits and full startup/stack checks. No qualification transfer.')
 d('fresh original65 idempotency',"idempotency_key='r54-copy112-autograd-supervised-original65-v1'","idempotency_key='r54-copy112-complex-logical-not-supervised-original65-v1'")
 d('current contract schema',"schema='r54.copy112-autograd.original65-prepared-contract.v1'","schema='r54.copy112-complex-logical-not.original65-prepared-contract.v1'")
 d('exact current source and numerical scope',
   'changed_source_members=6,unchanged_source_members=104,changed_whole_functions=7,unchanged_whole_functions=4463,all28_clients_unchanged=True,both_logical_not_bodies_unchanged=True,instruction_delta_from_logical_not=373,block_delta_from_logical_not=60,cross_unit_call_delta=83,code_size_estimate=None,prior_native_headroom_bytes=4096,',
   'changed_source_members=3,unchanged_source_members=107,changed_whole_functions=3,unchanged_whole_functions=4467,all28_clients_unchanged=True,all_seven_copy_bodies_unchanged=True,instruction_delta_from_copy112=29,block_delta_from_copy112=2,cross_unit_call_delta=0,code_size_estimate=None,prior_native_headroom_bytes=None,last_f7ec_native_headroom_bytes=4096,')
 d('actual cumulative prefix length','parent_controller_edits=50,','parent_controller_edits=61,')
 d('both independent pending native populations','original112_native_qualification=None,H_processes_started_by_agent=0','original112_native_qualification=None,public_api112_native_qualification=None,H_processes_started_by_agent=0')
 old_line=next(x for x in current.decode().splitlines(keepends=True)if x.startswith('INPUT_PINS='))
 edit('all19 exact complete factory assets',old_line,'INPUT_PINS=parse('+repr(json.dumps({n:pin(b)for n,b in sorted(assets.items())},sort_keys=True,separators=(',',':')))+')\n')
 ast.parse(current);r=current
 for e in reversed(steps):
  assert pin(r)==e['after'];a=e['removed'].encode();b=e['inserted'].encode();o=e['offset'];assert r[o:o+len(b)]==b;r=r[:o]+a+r[o+len(b):];assert pin(r)==e['before']
 assert r==original
 def functions(raw):
  s=raw.decode();return{n.name:ast.get_source_segment(s,n)for n in ast.parse(s).body if isinstance(n,ast.FunctionDef)}
 aa,bb=functions(original),functions(current);helpers=sorted(set(aa)-{'derive'});assert len(helpers)==13 and all(aa[n]==bb[n]for n in helpers)
 put(HERE/'PREPARE_COMPLEX_COPY_ORIGINAL65.py',current)
 put(HERE/'FACTORY_WHOLE_INVERSE.json',enc(dict(schema='r54.complex-copy.original65-factory-whole-inverse.v1',before=dict(**pin(original),whole_utf8=original.decode()),after=dict(**pin(current),whole_utf8=current.decode()),steps=steps,preserved_helpers=helpers)))
 F=runpy.run_path(str(HERE/'PREPARE_COMPLEX_COPY_ORIGINAL65.py'));files,contract=F['derive'](assets)
 for name,b in files.items():put(HERE/'unbound'/name,b)
 put(HERE/'UNBOUND_PREPARATION.json',enc(dict(status='PASS_PURE_UNBOUND_FACTORY_ONLY',factory=pin(current),files={n:pin(b)for n,b in sorted(files.items())},contract=contract,whole_factory_inverse_steps=len(steps),original_helpers_preserved=helpers,H_processes=0)))
 print(json.dumps(dict(status='PASS_PURE_UNBOUND_FIFTH_SOURCE_FACTORY',factory=pin(current),steps=len(steps),outputs=len(files),cumulative=contract['cumulative_controller_edits'],actual_native=contract['actual_native']),sort_keys=True))

if __name__=='__main__':main()
