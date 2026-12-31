"""Pure whole-byte derivation of SOURCE147/original32 and CI machine adapters."""
import ast,hashlib,json
from pathlib import Path

ROOT=Path(__file__).resolve().parent
ORIGINAL=ROOT/'original'
CURRENT=ROOT/'current-controls'
OUT=ROOT/'prepared-v2'
H='/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1'
STAGE=H+'/r56-current110-source147-controls-v1'
CONTROLS=H+'/r56-current110-source147-original32-controls-v1'
READY=H+'/r56-current110-source147-original32-ready-v1'
NATIVE={'bytes':16756736,'sha256':'8f898d43946becbf2f8b0627621cc6d36c3e29645ff16cca84411cf52e0f263d'}

def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def publish(name,b):
 p=OUT/name;p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():need(p.read_bytes()==b,'create-only identical derived output '+name)
 else:p.write_bytes(b)
 need(p.read_bytes()==b,'whole derived output readback');return dict(path=str(p),**pin(b))
class Edits:
 def __init__(self,b):self.before=b;self.raw=b;self.edits=[]
 def change(self,before,after,label):
  if type(before)is str:before=before.encode()
  if type(after)is str:after=after.encode()
  need(before and before!=after and self.raw.count(before)==1,'unique source edit '+label)
  offset=self.raw.index(before);old=pin(self.raw)
  self.raw=self.raw[:offset]+after+self.raw[offset+len(before):]
  self.edits.append(dict(label=label,offset=offset,before=before.decode(),after=after.decode(),whole_before=old,whole_after=pin(self.raw)))
 def assignment(self,name,value):
  text=self.raw.decode();lines=text.splitlines(keepends=True)
  nodes=[n for n in ast.parse(text).body if isinstance(n,ast.Assign) and len(n.targets)==1 and isinstance(n.targets[0],ast.Name) and n.targets[0].id==name]
  need(len(nodes)==1,'one original assignment '+name);node=nodes[0]
  before=''.join(lines[node.lineno-1:node.end_lineno])
  self.change(before,name+'='+repr(value)+'\n','exact current declaration '+name)
 def finish(self,name):
  ast.parse(self.raw);reverse=self.raw
  for e in reversed(self.edits):
   a,b=e['before'].encode(),e['after'].encode();at=e['offset']
   need(pin(reverse)==e['whole_after'] and reverse[at:at+len(b)]==b,'whole inverse span')
   reverse=reverse[:at]+a+reverse[at+len(b):];need(pin(reverse)==e['whole_before'],'whole inverse predecessor')
  need(reverse==self.before,'entire inverse')
  relation=dict(schema='heptatorch.current110.original32.complete-source-inverse.v1',
   before=dict(**pin(self.before),whole_utf8=self.before.decode()),after=dict(**pin(self.raw),whole_utf8=self.raw.decode()),
   edits=self.edits,whole_forward_and_reverse_checked=True)
  publish(name,self.raw);publish(name+'.WHOLE_INVERSE.json',enc(relation));return self.raw,relation

def main():
 OUT.mkdir(parents=True,exist_ok=True)
 manifest=json.loads((CURRENT/'CONTROL_MANIFEST.json').read_bytes())
 need(len(manifest['files'])==26,'complete current26 plus manifest')
 pins={}
 for name,p in manifest['files'].items():
  b=(CURRENT/name).read_bytes();need(pin(b)==p,'whole frozen current stage '+name);pins[name]=pin(b)
 outer=json.loads((CURRENT/'RUN_SOURCE_INPUTS.json').read_bytes())
 current=json.loads((CURRENT/'CURRENT_INPUTS.json').read_bytes())
 settings=json.loads((CURRENT/'IO_BINDINGS.json').read_bytes())
 aliases=(ORIGINAL/'CURRENT_LOCATION_ALIASES.json').read_bytes()
 need(pin(aliases)=={k:settings['current_location_aliases'][k]for k in('bytes','sha256')},'whole actual declared44 alias table')
 aliasdoc=json.loads(aliases);need(len(aliasdoc['aliases'])==44,'all44 current file aliases')
 machine_original=(ORIGINAL/'CI_MACHINE64.py').read_bytes()
 need(pin(machine_original)==dict(bytes=42267,sha256='0301168f3872e660b241867c6f79d4e309f122bd44947ebe9a696e10d61bdb97'),'whole current CI machine controller')
 prefix_end=machine_original.index(b'need(sys.flags.isolated and sys.flags.no_site')
 start_token=b'    source_root = Path(I["source82"]["tools/current_runtime/source/manifest.json"]["path"]).parent\n'
 end_token=b'    raw = encode(proof)\n'
 need(machine_original.count(start_token)==machine_original.count(end_token)==1,'one complete original machine computation range')
 start=machine_original.index(start_token);end=machine_original.index(end_token,start)+len(end_token)
 computation=dict(prefix=pin(machine_original[:prefix_end]),complete_body=dict(start=start,end=end,**pin(machine_original[start:end])))
 body=(ROOT/'CI_MACHINE_BINDING.body.py').read_bytes()
 machine=body+b'\nCOMPLETE_COMPUTATION_PINS='+repr(computation).encode()+b'\n'
 ast.parse(machine);publish('CI_MACHINE_BINDING.py',machine)
 publish('CI_MACHINE_COMPUTATION_RELATION.json',enc(dict(original=pin(machine_original),derived=pin(machine),
  complete_original_prefix=dict(**pin(machine_original[:prefix_end]),whole_utf8=machine_original[:prefix_end].decode()),
  complete_original_body=dict(**computation['complete_body'],whole_utf8=machine_original[start:end].decode()),
  original65_and_current_source_population_unchanged=True,archived_proof_read_after_all64_recompute=True,
  unchanged_common_admission=pin((ORIGINAL/'CI_ADMISSION.py').read_bytes()),actual_execution=False)))
 publish('CI_ADMISSION.py',(ORIGINAL/'CI_ADMISSION.py').read_bytes())
 b=Edits((ORIGINAL/'SOURCE_COLD_BINDING.original.py').read_bytes())
 need(pin(b.before)==dict(bytes=56755,sha256='b588e2df42dd459f341db1c6f9a1c357967354c76408401011bcede85d8b84c5'),'whole original executed binder')
 for name,value in [('RUNNER',pins['RUN_SOURCE_CURRENT.py']),('SOURCE',pins['SOURCE_CURRENT.py']),
  ('SUPPORT',pins['CURRENT_SOURCE_SUPPORT.py']),('SHARED',pins['CURRENT_TARGET_INTEGRATION.py']),
  ('UNIT',outer['stage']['unit']),('COUNTS',dict(blocks=44441,external_calls=26562,functions=4470,instructions=210404,unit_count=64)),
  ('AI_STAGE',STAGE),('AI_IO',pins['AI_SOURCE_IO.py']),('AI_SETTINGS',pins['IO_BINDINGS.json']),
  ('MACHINE',pin(machine)),('MACHINE_ROW',dict(path=CONTROLS+'/CI_MACHINE_BINDING.py',**pin(machine))),('NATIVE',NATIVE)]:b.assignment(name,value)
 old=ast.parse(b.raw)
 modelnames=['MODEL_ENTITY_RELOCATION.py','CHECK_MODELS_RELOCATED.py','MODEL_BINDING_CHECK_RELOCATED.py',
             'MODEL_ENTITY_BINDING.json','ORIGINAL_POSTCHECK_WHOLE_INVERSE.json','ORIGINAL_BINDING_WHOLE_INVERSE.json']
 b.assignment('AI_MODEL_CONTROLS',{n:pins[n]for n in modelnames})
 core=set(pins)-set(modelnames)-{'SOURCE_CURRENT.py','RUN_SOURCE_CURRENT.py','ORIGINAL_SOURCE_SUPERVISOR.py',
  'LOCAL_STAGE_ENTRY.py','CURRENT_INPUTS.json','RUN_SOURCE_INPUTS.json','AI_SOURCE_IO.py','IO_BINDINGS.json'}
 need(len(core)==12,'all12 extra complete current control roles')
 b.assignment('AI_UNIT_CONTROLS',{n:pins[n]for n in sorted(core)})
 b.change('self.json_seen=set();self.ai_aliases=None','self.json_seen=set();self.ai_aliases=None;self.current_aliases=None','separate current44 alias map')
 b.change('output==Path(AI_STAGE).parent/"r54-c8fd-source-proposal-v5"',
          'output==Path('+repr(outer['proposal_output'])+')','exact actually executed SOURCE147 proposal root')
 before='''  declared=dict(path=str(root/"SEVEN_MODEL_INPUTS.json"),bytes=18877,
   sha256="c1e764d652899ffac1a27f35c526b78322f2f86ae798bb4f999bc93c1c2c4d5b")'''
 after='''  need(type(seven)is dict and type(seven.get("actual_request"))is dict,
       "entire actual seven input declaration")
  declared=full(seven["actual_request"])
  need(declared["path"]==str(root/"SEVEN_MODEL_INPUTS.json"),
       "one exact current SOURCE147 seven declaration location")'''
 b.change(before,after,'derive current seven request from real full declaration and full original inverse')
 before='''  need(actual==raw,"whole actual derived seven input copy equals declared request")
  return dict(schema="r47.original32.exact-seven-input-copy-registration.v1",'''
 after='''  need(actual==raw,"whole actual derived seven input copy equals declared request")
  verified=io.seven_directory_binding(seven["invocation"])
  need(verified==seven,"all original seven semantic fields and complete five-locator inverse")
  return dict(schema="r47.original32.exact-seven-input-copy-registration.v1",'''
 b.change(before,after,'run full original five-locator seven proof before copy registration returns')
 before='''  self.ai_aliases=aliases
 def complete(self,row):'''
 after='''  self.ai_aliases=aliases
  declared=io.settings["current_location_aliases"]
  need(declared==CURRENT_LOCATION_ALIASES_ROW and io.ci147_location_row==declared,
       "one complete current44 alias authority")
  raw=self.complete(declared)
  need(raw==io.ci147_location_raw,"entire executed current44 alias bytes")
  document=parse(raw)
  need(document["aliases"]==io.ci147_location_records and len(document["aliases"])==44,
       "all44 exact current file aliases")
  current_aliases={}
  for item in document["aliases"]:
   logical=self.note(item["logical"]);actual=self.note(item["actual"])
   need(logical["path"]not in aliases and logical["path"]not in current_aliases
        and ident(logical)==ident(actual) and io.current_files[logical["path"]]==actual,
        "separate complete current logical-to-actual identity")
   current_aliases[logical["path"]]=dict(logical=logical,actual=actual)
  self.current_aliases=current_aliases
 def complete(self,row):'''
 b.change(before,after,'bind every exact current44 alias separately from original1046')
 before='''   delegated=selected["actual"]
  raw=self.read(delegated)'''
 after='''   delegated=selected["actual"]
  if self.current_aliases is not None and row["path"]in self.current_aliases:
   selected=self.current_aliases[row["path"]]
   need(row==selected["logical"],"whole current logical identity before exact44 file selection")
   delegated=selected["actual"]
  raw=self.read(delegated)'''
 b.change(before,after,'route only fixed current44 aliases through unchanged complete byte reader')
 b.change('SC["limits"]==runner.LIMITS and SC["native"]==NATIVE',
          'SC["limits"]==runner.LIMITS and ident(SC["native"])==NATIVE','current CI image full identity while explicit locator remains actual')
 b.change('all twenty-three current execution controls and whole manifest','all twenty-six current execution controls and whole manifest','exact current stage closure label')
 b.change('stage["name"]=="r54-c8fd-source-v5"','stage["name"]=='+repr(outer['stage']['name']),'current actual stage name')
 b.change('==111614472,"all original587 complete final roles and current byte sum"',
          '==111588297,"all original587 complete final roles and current byte sum"','unchanged477 plus complete current110 bytes')
 b.change('runner.verify_ai_io(S,R,I,current,AIIO)','runner.verify_ai_io(S,R,I,current,AIIO,endpoint)','pass independently reconstructed current147 context to exact IO verifier')
 b.change('whole_current33_projection_and130_plus14_inverse_recomputed=True','whole_current33_projection_and147_plus14_inverse_recomputed=True','current complete Owner relation label')
 b.change('current_function_count=4470,owner_function_rows=130,owner_helper_rows=14','current_function_count=4470,owner_function_rows=147,owner_helper_rows=14','current Owner population output')
 b.change('original77_Core_roles_preserved_in123=True','original77_Core_roles_preserved_in138=True','original77 in actual current138 collection label')
 before=''' need(SC["machine_request"]==MB.FROZEN and MB.FROZEN["source_index"]==v["fact"]["source_index"]
      and MB.FROZEN["native"]==SC["native"]==NATIVE,"whole fixed original65 machine domain")'''
 after=''' need(SC["machine_request"]["source_index"]==v["fact"]["source_index"]
      and SC["machine_request"]["native"]==SC["native"] and ident(SC["native"])==NATIVE,
      "whole fixed original65 machine domain")
 MB.validate_request(SC["machine_request"])'''
 b.change(before,after,'explicit fixed current CI actual-lock domain without old H machine authority')
 b.change('machine_fact["native"]==NATIVE,"entire canonical SOURCE and original65 index identity"',
          'machine_fact["native"]==SC["native"],"entire canonical SOURCE and original65 index identity"','same actual CI native locator after full machine replay')
 b.change('actual_local_source_index=v["fact"]["actual_local_source_index"],native=NATIVE,',
          'actual_local_source_index=v["fact"]["actual_local_source_index"],native=SC["native"],','report actual native complete row')
 b.change('actual_operator_cold=machine_fact["complete_original_cold_authority"],',
          'actual_operator_cold=None,actual_CI_cold=machine_fact["complete_original_cold_authority"],\n  historical_H_cold_qualification_transferred=False,','separate original SOURCE H authority from genuine CI cold authority')
 insertion='CURRENT_LOCATION_ALIASES_ROW='+repr(settings['current_location_aliases'])+'\n'
 b.change('LEGACY_REFERENCE_ROOT=',insertion+'LEGACY_REFERENCE_ROOT=','fixed complete44 declaration authority')
 binder,binv=b.finish('SOURCE_COLD_BINDING.py')
 x=Edits((ORIGINAL/'EXECUTOR.original.py').read_bytes())
 x.assignment('BINDING',pin(binder));x.assignment('CURRENT_RUNNER',pins['RUN_SOURCE_CURRENT.py'])
 x.change('complete actual current4470 construction and130plus14 original-baseline relation',
          'complete actual current4470 construction and147plus14 original-baseline relation','exact current rejection message for original27')
 mapdoc=json.loads((ROOT.parent/'heptatorch-source32-current147-integration-v1/query147/metadata/MEMBER_PATH_MAP.json').read_bytes())
 need(pin((ROOT.parent/'heptatorch-source32-current147-integration-v1/query147/metadata/MEMBER_PATH_MAP.json').read_bytes())=={k:current['current_endpoint']['member_path_map'][k]for k in('bytes','sha256')},'whole current endpoint map')
 canonical_alias=[a for a in aliasdoc['aliases']if a['logical']==current['current_endpoint']['source_index']]
 need(len(canonical_alias)==1,'one exact current canonical alias')
 before='''  need(mapping["original_index_bytes"]==canonical,"exact current same-host canonical identity")'''
 after='''  need(canonical==CURRENT_CANONICAL_ROW
       and ident(S["current_endpoint"]["member_path_map"])==CURRENT_MEMBER_MAP_PIN
       and mapping["schema"]=="heptatorch.current110.ci-source110-logical-path-map.v1"
       and mapping["original_source_index"]==CURRENT_ORIGIN_INDEX_PIN==ident(canonical)
       and mapping["canonical_profile"]==CURRENT_PROFILE_PIN
       and mapping["full_SOURCE_admission"]is None
       and g.aliases[canonical["path"]]==CURRENT_CANONICAL_ALIAS,
       "exact current same-host canonical identity through full fixed alias")'''
 x.change(before,after,'preserve same-byte wrong-locator refusal across exact SOURCE147 alias')
 before=''' need(len(aliases)==1046,"actual whole1046 read aliases")
 historical=parse(O(q["historical_source_receipt"]))'''
 after=''' need(len(aliases)==1046,"actual whole1046 read aliases")
 current_row=settings["current_location_aliases"]
 need(current_row==CURRENT_LOCATION_ALIASES_ROW,"fixed complete current44 alias declaration")
 current_raw=O(current_row);current_doc=parse(current_raw)
 need(pin(current_raw)==ident(CURRENT_LOCATION_ALIASES_ROW) and len(current_doc["aliases"])==44,
      "entire actual current44 alias population")
 for item in current_doc["aliases"]:
  logical,actual=item["logical"],item["actual"]
  need(logical["path"]not in aliases and ident(logical)==ident(actual),"distinct same-byte current alias")
  aliases[logical["path"]]=actual
 need(len(aliases)==1090,"all original1046 plus current44 exact aliases")
 historical=parse(O(q["historical_source_receipt"]))'''
 x.change(before,after,'extend planning only with fixed current44 aliases and retain original1046')
 x.change('MAX_DECODED=134217728\n',
  'CURRENT_LOCATION_ALIASES_ROW='+repr(settings['current_location_aliases'])+'\n'+
  'CURRENT_CANONICAL_ROW='+repr(current['current_endpoint']['source_index'])+'\n'+
  'CURRENT_MEMBER_MAP_PIN='+repr({k:current['current_endpoint']['member_path_map'][k]for k in('bytes','sha256')})+'\n'+
  'CURRENT_ORIGIN_INDEX_PIN='+repr(mapdoc['original_source_index'])+'\n'+
  'CURRENT_PROFILE_PIN='+repr(mapdoc['canonical_profile'])+'\n'+
  'CURRENT_CANONICAL_ALIAS='+repr(canonical_alias[0]['actual'])+'\nMAX_DECODED=134217728\n',
  'entire fixed alias/map authorities without changing decoder budget')
 executor,xinv=x.finish('EXECUTOR.source147.py')
 d=Edits((ORIGINAL/'RUN_ORIGINAL32.original.py').read_bytes())
 d.change('CONTROLS=ROOT/"original32-r54-c8fd-source-v5-controls-v2"',
          'CONTROLS=ROOT/"r56-current110-source147-original32-controls-v1"','fresh original32 current147 control root')
 d.assignment('EXECUTOR',dict(path=CONTROLS+'/EXECUTOR.source147.py',**pin(executor)))
 d.change('original32-r54-c8fd-source-v5-actual-v[1-9][0-9]*','r56-current110-source147-original32-actual-v[1-9][0-9]*','fresh actual32 output root')
 d.change('dict(bytes=56755,sha256="b588e2df42dd459f341db1c6f9a1c357967354c76408401011bcede85d8b84c5")',repr(pin(binder)),'whole current147 binder authority')
 d.change('exact current c8fd binder authority','exact current SOURCE147 binder authority','accurate whole binder scope label')
 caller,dinv=d.finish('RUN_ORIGINAL32.py')
 publish('ORIGINAL_PLAN.json',(ORIGINAL/'ORIGINAL_PLAN.json').read_bytes())
 request=dict(schema='r47.source-original65.original32-executor.v1',ready=False,
  binding=dict(path=CONTROLS+'/SOURCE_COLD_BINDING.py',**pin(binder)),
  plan=dict(path=CONTROLS+'/ORIGINAL_PLAN.json',**pin((ORIGINAL/'ORIGINAL_PLAN.json').read_bytes())),
  actual_request=None,historical_source_receipt=None)
 eraw=enc(request);publish('EXECUTOR_REQUEST.unbound.json',eraw)
 cq=dict(schema='r47.source-original65.original32-caller.v1',ready=False,
  driver=dict(path=CONTROLS+'/RUN_ORIGINAL32.py',**pin(caller)),
  executor_request=dict(path=READY+'/EXECUTOR_REQUEST.json',**pin(eraw)),
  output=H+'/r56-current110-source147-original32-actual-v1',
  resource=dict(cpu_seconds=900,alarm_seconds=1200,timeout_seconds=1210,memory_max_bytes=2147483648))
 publish('CALLER_REQUEST.unbound.json',enc(cq))
 sourceq=dict(schema='r47.page-cursor.complete-source-original65-binding.v1',ready=False,source_contract=None)
 publish('BINDING_REQUEST.unbound.json',enc(sourceq))
 report=dict(schema='heptatorch.current110.original32-source147-preparation.v1',
  status='PREPARED_ONLY_REQUIRES_GENUINE_COMPLETE_SOURCE',source_controls=STAGE,
  source_endpoint=current['current_endpoint'],current_native_identity=NATIVE,
  whole_original_plan=pin((ORIGINAL/'ORIGINAL_PLAN.json').read_bytes()),original_controls=32,
  original_budgets=cq['resource'],source_budget=dict(cpu_seconds=180,outer_timeout_seconds=420,memory_max_bytes=2147483648),
  source_inverse_edits=len(binv['edits']),executor_inverse_edits=len(xinv['edits']),caller_inverse_edits=len(dinv['edits']),
  source_stage_files=26,source_manifest=pin((CURRENT/'CONTROL_MANIFEST.json').read_bytes()),
  original1046_input_aliases_preserved=True,current44_aliases_added_explicitly=True,
  original29_object_fault_and_original30_late_stack_fault_phases_preserved=True,
  actual_SOURCE_execution='unknown_unfenced',actual_SOURCE_admission=None,actual_original32_admission=None,
  original_launch_replayed=False,actual_full_positive_or_controls_executed=False)
 publish('PREPARATION.json',enc(report));print(json.dumps(report,sort_keys=True))

if __name__=='__main__':main()
