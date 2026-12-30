"""Bind the complete original Owner diagnostic only to a genuine current construction."""
import ast,copy,hashlib,json
from pathlib import Path
D=Path(__file__).resolve().parent
ROOT=D.parents[1]
PREVIOUS=ROOT/'precision-semantic-recovery-v1'/'owner-validation-v1'
PREVIOUS_ACTUAL=ROOT/'precision-semantic-recovery-v1'/'owner-actual-v1'
CONSTRUCTION=D.parent
H='/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1'
CONTROL=H+'/r54-smallint-copy-phase64-owner-validation-controls-v1'
OUTPUT=H+'/r54-smallint-copy-phase64-original-owner-complete-v1'
EXPECTED_CONSTRUCTION_REPORT=H+'/r54-smallint-copy-phase64-semantic-construction-v1/REPORT.json'
ORIGINAL={'bytes':29204,'sha256':'d1550203759b13087cb2b274ab3ee4de79aac2774a83fedf197254a884e3bf66'}
PREVIOUS_REPORT={'bytes':19427,'sha256':'3c97fe4056830d35937701b9cb27d07d20aa5d17d0596cfdd0e9807758abc81a'}
RESOURCE={'cpu_seconds':115,'wall_alarm_seconds':120,'memory_max_bytes':2147483648}
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def body(b):return dict(**pin(b),whole_utf8=b.decode())
def unique(items):
 d={}
 for k,v in items:
  need(k not in d,'duplicate preparation JSON key');d[k]=v
 return d
def parse(b):return json.loads(b,object_pairs_hook=unique)
def derive(original,actual_raw,actual_row,previous_report_raw,addition,relation):
 need(pin(original)==ORIGINAL,'entire previously executed Owner132 diagnostic')
 need(type(actual_row)is dict and set(actual_row)=={'path','bytes','sha256'}and actual_row['path']==EXPECTED_CONSTRUCTION_REPORT and {k:actual_row[k]for k in('bytes','sha256')}==pin(actual_raw),'whole genuine current construction report identity')
 r=parse(actual_raw)
 need(r['schema']=='r54.copy-phase64.complete-semantic-owner-union-inputs-report.v1'and r['status']=='PASS_COMPLETE_COPY_PHASE64_SEMANTIC_OWNER_INPUT_CONSTRUCTION_ONLY','genuine completed copy-phase64 semantic construction')
 need(r['counts']['physical']==dict(functions=4470,blocks=44359,instructions=211317)and r['counts']['semantic']['functions']==4470 and r['counts']['owner_functions']==134 and r['counts']['owner_helpers']==14 and r['counts']['original_baseline_functions']==4456,'complete actual new source and Owner population')
 need(r['resource']==dict(cpu_seconds=60,wall_seconds=90,memory_bytes=2147483648)and r['negative_controls']==dict(original_c8fd=8,previous_smallint=8,current=8,total=24),'entire original construction limits and all24 controls')
 need(r['semantic_models_executed']is False and r['compiler_linker_native_executed']is False and r['full_SOURCE_execution']is False and r['full_SOURCE_admission']is None,'no construction-to-Owner qualification transfer')
 need(pin(previous_report_raw)==PREVIOUS_REPORT,'whole previous actual Owner report')
 p=parse(previous_report_raw)
 need(p['status']=='PASS_ORIGINAL_COMPLETE_OWNER_SMALLINT_UNION_DIAGNOSTIC_ONLY'and p['complete_original_model_reexecuted']is True and p['original_owner_callable_unmodified']is True and p['original_model_population_unmodified']is True and p['original_resource']==RESOURCE,'whole actual previous original Owner model binding')
 source=original.decode();tree=ast.parse(source)
 qnode=next(x for x in tree.body if isinstance(x,ast.Assign)and any(isinstance(t,ast.Name)and t.id=='Q'for t in x.targets))
 q=parse(ast.literal_eval(qnode.value.args[0]));oldq=copy.deepcopy(q)
 need(q['resources']==RESOURCE,'unchanged original Owner resources')
 q['schema']='r54.copy-phase64.original-owner-current134-diagnostic-input.v1';q['output']=OUTPUT
 for key in('semantic','union'):q['files'][key]=r['outputs'][key]
 for key,name,decoded in(('source_relation','delta','delta_decoded'),('negative_controls','negative_controls','negative_decoded'),('previous16_negative_controls','previous16_negative_controls','previous16_negative_decoded'),('physical_binding','physical_binding_proof','physical_binding_decoded')):
  q['files'][name]=r['outputs'][key]['compressed'];q[decoded]=r['outputs'][key]['decoded']
 q['files']['baseline']=r['historical_inputs']['baseline']['actual'];q['files']['projection']=r['historical_inputs']['projection']['actual']
 q['files']['report']=actual_row
 for source_key,target_key in(('factory','factory'),('controller','construction_controller'),('physical_binder','physical_binder'),('original_reader','original_reader'),('genuine_recovery_report','recovery_report'),('prior_reference_index','prior_index')):q['files'][target_key]=r[source_key]
 q['files']['factory_request']=r['outputs']['request']
 q['files']['previous_union']=r['outputs']['previous_smallint_union'];q['files']['previous_semantic']=r['outputs']['previous_smallint_semantic']
 q['files']['old_owner']=dict(**p['current_owner']['compressed'],decoded=p['current_owner']['decoded'])
 q['files']['previous_owner_report']=dict(path=H+'/r54-smallint-original-owner-complete-v1/REPORT.json',**PREVIOUS_REPORT)
 q['current_endpoint']=r['current_endpoint'];q['previous_smallint_endpoint']=r['previous_smallint_endpoint'];q['construction_counts']=r['counts']
 q['current_union_counts']=dict(functions=r['counts']['owner_functions'],helpers=r['counts']['owner_helpers']);q['changed_functions']=r['changed_functions']
 need(q['changed_functions']==['hardswish_inplace_phase64_r46_v1','rankn_to_copy_command'],'only the actual two copy-phase64 whole functions')
 need(p['current_source_binding']['semantic']=={k:q['files']['previous_semantic'][k]for k in('bytes','sha256')}and p['current_source_binding']['union']=={k:q['files']['previous_union'][k]for k in('bytes','sha256')}and p['current_source_binding']['current_endpoint']==q['previous_smallint_endpoint'],'whole previous actual132 endpoint matches construction inverse')
 for n in oldq['owner_logical_rows']:
  need(q['files'][n]==oldq['files'][n]==p['inputs'][n],'all five entire original model inputs unchanged')
 expected_files={'factory':'COPY_PHASE64_COMPLETE_SEMANTIC_UNION_FACTORY.py','physical_binder':'COPY_PHASE64_PHYSICAL_SOURCE_BINDING.py','construction_controller':'RUN_COPY_PHASE64_SEMANTIC_CONSTRUCTION.py'}
 for name,filename in expected_files.items():
  b=(CONSTRUCTION/filename).read_bytes();need({k:q['files'][name][k]for k in('bytes','sha256')}==pin(b),'whole frozen current construction executable '+name)
 bn={'__name__':'_prepared_binding_module','__file__':q['files']['physical_binder']['path']};exec(compile((CONSTRUCTION/expected_files['physical_binder']).read_bytes(),bn['__file__'],'exec'),bn)
 need(r['current_endpoint']=={key:bn['copy_row'](name)for key,name in(('source_index','SOURCE_INDEX.json'),('original_index','ORIGIN_SOURCE_INDEX.json'),('member_path_map','MEMBER_PATH_MAP.json'))}and r['previous_smallint_endpoint']=={key:bn['row'](name)for key,name in(('source_index','SOURCE_INDEX.json'),('original_index','ORIGIN_SOURCE_INDEX.json'),('member_path_map','MEMBER_PATH_MAP.json'))},'every exact previous and current endpoint row')
 need(r['complete_source_metadata']=={name:bn['copy_row'](name)for name in bn['COPY_METADATA']}and r['previous_smallint_source_metadata']=={name:bn['row'](name)for name in bn['METADATA']},'all fourteen exact endpoint metadata inputs')
 cn={'__name__':'_prepared_construction_module','__file__':q['files']['construction_controller']['path']};exec(compile((CONSTRUCTION/expected_files['construction_controller']).read_bytes(),cn['__file__'],'exec'),cn)
 need(r['factory']==cn['FACTORY']and r['physical_binder']==cn['BINDER']and r['original_reader']==cn['READER']and r['genuine_recovery_report']==cn['RECOVERY']and r['prior_reference_index']==cn['PRIOR'],'all fixed actual construction executable and recovery references')
 request_raw=(CONSTRUCTION/'REQUEST.json').read_bytes();need(r['request']==pin(request_raw)and {k:r['outputs']['request'][k]for k in('bytes','sha256')}==pin(request_raw),'entire actual construction request equals frozen executable request')
 need(q['files']['original_reader']==oldq['files']['original_reader']and q['files']['prior_index']==oldq['files']['prior_index']and q['files']['recovery_report']==oldq['files']['recovery_report'],'all original recovery and reader identities unchanged')
 steps=[]
 def edit(label,before,after):
  nonlocal source
  need(source.count(before)==1,'unique complete controller edit '+label);i=source.index(before);a=source.encode();offset=len(source[:i].encode());source=source[:i]+after+source[i+len(before):];b=source.encode()
  steps.append(dict(label=label,offset=offset,before_utf8=before,after_utf8=after,input=pin(a),output=pin(b)))
 edit('new source-bound complete Owner diagnostic','"""Original complete Owner verifier on exact smallint132+14 union; diagnostic only."""','"""Original complete Owner verifier on exact copy-phase64134+14 union; diagnostic only."""')
 edit('all genuine observed construction and original model inputs',ast.get_source_segment(original.decode(),qnode),'Q=json.loads('+json.dumps(json.dumps(q,separators=(',',':')))+')')
 old_prepare=next(ast.get_source_segment(original.decode(),n)for n in tree.body if isinstance(n,ast.FunctionDef)and n.name=='prepare_smallint_owner')
 new_prepare=addition.rstrip('\n');ast.parse(new_prepare)
 edit('all330 members and whole24 controls before original model',old_prepare,new_prepare)
 old_relation=next(ast.get_source_segment(original.decode(),n)for n in tree.body if isinstance(n,ast.FunctionDef)and n.name=='complete_source_metadata_relation')
 new_relation=relation.rstrip('\n');ast.parse(new_relation)
 edit('entire prior132 and current134 metadata relation',old_relation,new_relation)
 edit('new factory module identity','F=module("_actual_smallint132_factory"','F=module("_actual_copy_phase64_134_factory"')
 edit('full current preparation call','prepare_smallint_owner(Q,inputs,F,R,current_reader)','prepare_copy_phase64_owner(Q,inputs,F,R,current_reader)')
 edit('current134 source transport schema','schema="r54.smallint.complete-current132-union-utf8-transport.v1"','schema="r54.copy-phase64.complete-current134-union-utf8-transport.v1"')
 edit('actual134 inverse identity declaration','"all132 complete inverse and14 helper identities"','"all134 complete inverse and14 helper identities"')
 edit('complete134-to132 inverse declaration','"whole strict current132-to130 result relation inverse"','"whole strict current134-to132 result relation inverse"')
 edit('complete134-to132 relation output','result["current132_to_prior130_relation"]=dict(compressed=put(out/"COMPLETE_CURRENT132_TO_PRIOR130_OWNER_RELATION.json.zlib",relation_compressed),decoded=pin(relation_raw))','result["current134_to_prior132_relation"]=dict(compressed=put(out/"COMPLETE_CURRENT134_TO_PRIOR132_OWNER_RELATION.json.zlib",relation_compressed),decoded=pin(relation_raw))')
 edit('new actual report schema','schema="r54.smallint.exact-original-owner-current132-diagnostic.v1"','schema="r54.copy-phase64.exact-original-owner-current134-diagnostic.v1"')
 edit('new explicit failure status','status="FAIL_SMALLINT_CURRENT_OWNER_DIAGNOSTIC"','status="FAIL_COPY_PHASE64_CURRENT_OWNER_DIAGNOSTIC"')
 edit('new actual model success status','result["status"]="PASS_ORIGINAL_COMPLETE_OWNER_SMALLINT_UNION_DIAGNOSTIC_ONLY"','result["status"]="PASS_ORIGINAL_COMPLETE_OWNER_COPY_PHASE64_UNION_DIAGNOSTIC_ONLY"')
 edit('exact successful exit status','return 0 if result["status"]=="PASS_ORIGINAL_COMPLETE_OWNER_SMALLINT_UNION_DIAGNOSTIC_ONLY"else 1','return 0 if result["status"]=="PASS_ORIGINAL_COMPLETE_OWNER_COPY_PHASE64_UNION_DIAGNOSTIC_ONLY"else 1')
 final=source.encode();ast.parse(final)
 namespace={'__name__':'_prepared_copy_phase64_owner','__file__':CONTROL+'/RUN_COPY_PHASE64_OWNER_DIAGNOSTIC.py'};exec(compile(final,namespace['__file__'],'exec'),namespace)
 need(namespace['Q']==q,'entire prepared controller imports with exact request')
 rebuilt=original
 for s in steps:
  a=s['before_utf8'].encode();b=s['after_utf8'].encode();i=s['offset'];need(pin(rebuilt)==s['input']and rebuilt[i:i+len(a)]==a,'whole forward controller preimage');rebuilt=rebuilt[:i]+b+rebuilt[i+len(a):];need(pin(rebuilt)==s['output'],'whole forward controller image')
 need(rebuilt==final,'whole current controller exactly reconstructed')
 for s in reversed(steps):
  a=s['before_utf8'].encode();b=s['after_utf8'].encode();i=s['offset'];need(pin(rebuilt)==s['output']and rebuilt[i:i+len(b)]==b,'whole inverse controller preimage');rebuilt=rebuilt[:i]+a+rebuilt[i+len(b):];need(pin(rebuilt)==s['input'],'whole inverse controller image')
 need(rebuilt==original,'entire actually executed Owner132 controller restored')
 def functions(s):return {n.name:ast.get_source_segment(s,n)for n in ast.walk(ast.parse(s))if isinstance(n,ast.FunctionDef)}
 before_functions=functions(original.decode());after_functions=functions(source);unchanged={}
 for name,value in before_functions.items():
  if name not in('main','prepare_smallint_owner','complete_source_metadata_relation'):
   need(after_functions[name]==value,'whole original helper '+name);unchanged[name]=pin(value.encode())
 call='  current=owner.verify(inputs["baseline"],inputs["union"],inputs["SOURCE_MODEL.original.py"],inputs["ACTUAL_CASE991_SNAPSHOT.json"],inputs["ACTUAL_CASE991_WIRE.json"],inputs["ACTUAL_NAMED_CASES.json"])\n'
 need(original.decode().count(call)==source.count(call)==1,'unchanged complete original Owner invocation')
 for line in('resource.setrlimit(resource.RLIMIT_CPU,(115,115))','resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648))','signal.alarm(120)'):
  need(original.decode().count(line)==source.count(line)==1,'original exact internal resource statement')
 inverse=dict(schema='r54.copy-phase64.original-owner-controller-whole-inverse.v1',before=body(original),after=body(final),steps=steps,all_complete_forward_inverse=True)
 check=dict(schema='r54.copy-phase64.owner134-prepared-check.v1',status='PASS_GENUINE_CONSTRUCTION_BINDING_AND_WHOLE_CONTROLLER_INVERSES_ONLY',original_controller=ORIGINAL,controller=pin(final),whole_edit_count=len(steps),unchanged_complete_helpers=unchanged,construction_report=actual_row,previous_actual_owner_report=q['files']['previous_owner_report'],original_model=q['files']['OWNER_MODEL.py'],all_five_original_inputs={n:q['files'][n]for n in q['owner_logical_rows']},actual_construction_counts=q['construction_counts'],original_internal_limits=RESOURCE,explicit_outer_seconds=125,original_outer_reconstruction_claimed=False,model_executed_by_preparation=False,H_process_executed=False,full_SOURCE_admission=None)
 return final,q,inverse,check
def main():
 binding=parse((D/'ACTUAL_CONSTRUCTION_BINDING.json').read_bytes())
 need(set(binding)=={'schema','ready','actual_job_id','report'}and binding['schema']=='r54.copy-phase64.owner-genuine-construction-binding.v1'and binding['ready']is True and isinstance(binding['actual_job_id'],str)and binding['actual_job_id'],'genuine actual construction binding required')
 original=(PREVIOUS/'RUN_SMALLINT_OWNER_DIAGNOSTIC.py').read_bytes()
 final,q,inverse,check=derive(original,(CONSTRUCTION/'actual-construction-v1'/'REPORT.json').read_bytes(),binding['report'],(PREVIOUS_ACTUAL/'REPORT.json').read_bytes(),(D/'COPY_PHASE64_OWNER_BINDING_ADDITION.py.txt').read_text(),(D/'RESULT_RELATION_ADDITION.py.txt').read_text())
 def write(name,b):
  p=D/name
  if p.exists():need(p.read_bytes()==b,'existing exact prepared artifact '+name)
  else:p.write_bytes(b)
  return dict(path=str(p),**pin(b),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
 rows=[]
 for name,b in [('RUN_COPY_PHASE64_OWNER_DIAGNOSTIC.py',final),('REQUEST.json',enc(q)),('COMPLETE_CONTROLLER_INVERSE.json',enc(inverse)),('PREPARED_CHECK.json',enc(check))]:rows.append(write(name,b))
 launch=dict(host='ai395',executable='/usr/bin/python3',args=['-I','-S','-B',CONTROL+'/RUN_COPY_PHASE64_OWNER_DIAGNOSTIC.py'],cwd=H,stdin='',idempotency_key='r54-smallint-copy-phase64-original-owner134-diagnostic-v1',timeout_seconds=125,memory_max_bytes=2147483648,nice=19)
 rows.append(write('EXECUTION_ARGS.json',enc(launch)))
 complete={name:dict(target=CONTROL+'/'+name,whole_utf8=(D/name).read_text(),**pin((D/name).read_bytes()))for name in('RUN_COPY_PHASE64_OWNER_DIAGNOSTIC.py','REQUEST.json','COMPLETE_CONTROLLER_INVERSE.json')}
 delivery=dict(schema='r54.copy-phase64.owner134-create-only-delivery.v1',directory=CONTROL,create_only=True,complete_files=complete,execution=launch,genuine_construction=binding,execution_is_original_complete_Owner_model=True,all_original_populations_and_internal_limits_retained=True,explicit_outer_bound_seconds=125,original_outer_reconstruction_claimed=False,ready_for_root_scheduled_actual_execution=True,actual_Owner_execution=None,full_SOURCE_admission=None)
 rows.append(write('EXACT_CREATE_ONLY_DELIVERY.json',enc(delivery)))
 print(json.dumps(dict(status=check['status'],whole_edit_count=check['whole_edit_count'],files=rows),sort_keys=True))
if __name__=='__main__':main()
