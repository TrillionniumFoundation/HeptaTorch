"""Pure verification of the genuine construction binding and original Owner interface."""
import ast,copy,hashlib,json,resource,signal,types
from pathlib import Path
D=Path(__file__).resolve().parent
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def load(path,name):
 m=types.ModuleType(name);m.__file__=str(path);exec(compile(path.read_bytes(),str(path),'exec'),m.__dict__);return m
def replay(inverse):
 a=inverse['before']['whole_utf8'].encode();final=inverse['after']['whole_utf8'].encode();b=a
 need(pin(a)=={k:inverse['before'][k]for k in('bytes','sha256')}and pin(final)=={k:inverse['after'][k]for k in('bytes','sha256')},'complete inverse endpoint pins')
 for s in inverse['steps']:
  old=s['before_utf8'].encode();new=s['after_utf8'].encode();i=s['offset'];need(pin(b)==s['input']and b[i:i+len(old)]==old,'whole forward span');b=b[:i]+new+b[i+len(old):];need(pin(b)==s['output'],'whole forward pin')
 need(b==final,'whole forward endpoint')
 for s in reversed(inverse['steps']):
  old=s['before_utf8'].encode();new=s['after_utf8'].encode();i=s['offset'];need(pin(b)==s['output']and b[i:i+len(new)]==new,'whole inverse span');b=b[:i]+old+b[i+len(new):];need(pin(b)==s['input'],'whole inverse pin')
 need(b==a,'whole inverse endpoint');return len(inverse['steps'])
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(15,15));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));signal.alarm(30)
 P=load(D/'PREPARE_COPY_PHASE64_OWNER.py','_prepared_factory')
 original=(P.PREVIOUS/'RUN_SMALLINT_OWNER_DIAGNOSTIC.py').read_bytes();actual=(P.CONSTRUCTION/'actual-construction-v1'/'REPORT.json').read_bytes();previous=(P.PREVIOUS_ACTUAL/'REPORT.json').read_bytes()
 binding=P.parse((D/'ACTUAL_CONSTRUCTION_BINDING.json').read_bytes());addition=(D/'COPY_PHASE64_OWNER_BINDING_ADDITION.py.txt').read_text();relation=(D/'RESULT_RELATION_ADDITION.py.txt').read_text()
 final,q,inverse,check=P.derive(original,actual,binding['report'],previous,addition,relation)
 need(final==(D/'RUN_COPY_PHASE64_OWNER_DIAGNOSTIC.py').read_bytes()and P.enc(q)==(D/'REQUEST.json').read_bytes()and P.enc(inverse)==(D/'COMPLETE_CONTROLLER_INVERSE.json').read_bytes()and P.enc(check)==(D/'PREPARED_CHECK.json').read_bytes(),'all four complete factory outputs rederived from genuine actual report')
 direct_count=replay(inverse);prior=P.parse((P.PREVIOUS/'COMPLETE_CONTROLLER_INVERSE.json').read_bytes());need(prior['after']==inverse['before'],'entire original11 to current14 inverse junction')
 cumulative=dict(schema='r54.copy-phase64.original-owner-controller-cumulative-whole-inverse.v1',before=prior['before'],after=inverse['after'],steps=prior['steps']+inverse['steps'],original_owner130_to132_edits=len(prior['steps']),current_owner132_to134_edits=len(inverse['steps']),all_complete_forward_inverse=True)
 cumulative_count=replay(cumulative);need((direct_count,cumulative_count)==(14,25),'all original11 and current14 whole source edits')
 cpath=D/'COMPLETE_CUMULATIVE_CONTROLLER_INVERSE.json';craw=enc(cumulative);need(not cpath.exists()or cpath.read_bytes()==craw,'immutable cumulative inverse');cpath.write_bytes(craw)
 C=load(D/'RUN_COPY_PHASE64_OWNER_DIAGNOSTIC.py','_actual_interface_only')
 need(C.Q==q and len(q['files'])==27,'exact imported request and27 complete direct inputs')
 for name,row in q['files'].items():
  projected={k:row[k]for k in('path','bytes','sha256')};need(set(projected)=={'path','bytes','sha256'}and type(projected['bytes'])is int and projected['bytes']>0 and len(projected['sha256'])==64,'complete original nine-field Reader row projection '+name)
 need(q['files']['old_owner']['decoded']==dict(bytes=3032945,sha256='88fc0d30cf4f8139a9b7534c7e5f39d9485000445fd64bed7a4d0df25df1ef32'),'whole actual prior132 result decoder identity')
 need(q['current_union_counts']==dict(functions=134,helpers=14)and q['construction_counts']==P.parse(actual)['counts'],'all counts bound to actual complete construction')
 for n,row in q['owner_logical_rows'].items():need(pin((P.PREVIOUS/n).read_bytes())=={k:row[k]for k in('bytes','sha256')},'whole original model or991 fixture '+n)
 before_tree=ast.parse(original);after_tree=ast.parse(final)
 def funcs(raw,tree):return {n.name:ast.get_source_segment(raw.decode(),n)for n in ast.walk(tree)if isinstance(n,ast.FunctionDef)}
 bf=funcs(original,before_tree);af=funcs(final,after_tree);keep={}
 for name in('need','pin','ident','enc','module','bounded','compare'):
  need(bf[name]==af[name],'whole original helper preserved '+name);keep[name]=pin(bf[name].encode())
 oldrelation=bf['complete_source_metadata_relation'];newrelation=af['complete_source_metadata_relation']
 substitutions=[("len(old_spec['functions'])==130 and len(new_spec['functions'])==132","len(old_spec['functions'])==132 and len(new_spec['functions'])==134"),("'only the two complete classifier source rows are newly included'","'only the two complete copy-phase64 source rows are newly included'"),("'all original130 function rows exactly preserved'","'all original132 function rows exactly preserved'"),("'entire current Owner result inverse to prior130 original observation'","'entire current Owner result inverse to prior132 original observation'"),('r54.smallint.complete-original-owner132-to130-source-metadata-relation.v1','r54.copy-phase64.complete-original-owner134-to132-source-metadata-relation.v1'),('original130_inverse_rows=old_inverse,current132_inverse_rows=new_inverse','original132_inverse_rows=old_inverse,current134_inverse_rows=new_inverse')]
 for old,new in substitutions:need(oldrelation.count(old)==1,'unique original metadata relation substitution');oldrelation=oldrelation.replace(old,new)
 need(oldrelation==newrelation,'metadata relation has exactly six explicit population and naming substitutions')
 plan=[]
 def rejected(label,mutate,expected):
  r=P.parse(actual);mutate(r);raw=P.enc(r);row=dict(binding['report'],**pin(raw))
  try:P.derive(original,raw,row,previous,addition,relation)
  except AssertionError as e:need(str(e)==expected,'exact prepared refusal '+label);plan.append(dict(id=label,rejected=True,expected_message=expected,actual_message=str(e),mutated_report=pin(raw)))
  else:raise AssertionError('accepted invalid preparation '+label)
 status='genuine completed copy-phase64 semantic construction';counts='complete actual new source and Owner population';limits='entire original construction limits and all24 controls';scope='no construction-to-Owner qualification transfer'
 rejected('schema',lambda r:r.__setitem__('schema','old'),status)
 rejected('terminal-status',lambda r:r.__setitem__('status','FAIL'),status)
 rejected('old132-union',lambda r:r['counts'].__setitem__('owner_functions',132),counts)
 rejected('helper-population',lambda r:r['counts'].__setitem__('owner_helpers',13),counts)
 rejected('physical-instructions',lambda r:r['counts']['physical'].__setitem__('instructions',211318),counts)
 rejected('semantic-population',lambda r:r['counts']['semantic'].__setitem__('functions',4461),counts)
 rejected('baseline-population',lambda r:r['counts'].__setitem__('original_baseline_functions',4455),counts)
 rejected('cpu-budget',lambda r:r['resource'].__setitem__('cpu_seconds',61),limits)
 rejected('wall-budget',lambda r:r['resource'].__setitem__('wall_seconds',91),limits)
 rejected('memory-budget',lambda r:r['resource'].__setitem__('memory_bytes',2147483649),limits)
 rejected('missing-negative',lambda r:r['negative_controls'].__setitem__('current',7),limits)
 rejected('false-model-admission',lambda r:r.__setitem__('semantic_models_executed',True),scope)
 rejected('false-native-admission',lambda r:r.__setitem__('compiler_linker_native_executed',True),scope)
 rejected('false-source-execution',lambda r:r.__setitem__('full_SOURCE_execution',True),scope)
 rejected('false-source-admission',lambda r:r.__setitem__('full_SOURCE_admission',True),scope)
 rejected('different-functions',lambda r:r.__setitem__('changed_functions',['rankn_typed_classify_common_tensor','rankn_typed_classify_layout']),'only the actual two copy-phase64 whole functions')
 rejected('current-endpoint',lambda r:r['current_endpoint']['source_index'].__setitem__('sha256','0'*64),'every exact previous and current endpoint row')
 rejected('metadata-report',lambda r:r['complete_source_metadata']['REPORT.json'].__setitem__('sha256','0'*64),'all fourteen exact endpoint metadata inputs')
 rejected('factory-bytes',lambda r:r['factory'].__setitem__('bytes',r['factory']['bytes']+1),'whole frozen current construction executable factory')
 rejected('request-sha',lambda r:r['request'].__setitem__('sha256','0'*64),'entire actual construction request equals frozen executable request')
 launch=P.parse((D/'EXECUTION_ARGS.json').read_bytes());delivery=P.parse((D/'EXACT_CREATE_ONLY_DELIVERY.json').read_bytes())
 need(launch==delivery['execution']and launch['timeout_seconds']==125 and launch['memory_max_bytes']==2147483648 and launch['nice']==19 and q['resources']==P.RESOURCE,'unchanged complete resource execution chain')
 need(launch['args']==['-I','-S','-B',P.CONTROL+'/RUN_COPY_PHASE64_OWNER_DIAGNOSTIC.py']and launch['cwd']==P.H and launch['stdin']=='','exact isolated direct original model launch')
 for name,item in delivery['complete_files'].items():need(item['whole_utf8'].encode()==(D/name).read_bytes()and {k:item[k]for k in('bytes','sha256')}==pin((D/name).read_bytes())and item['target']==P.CONTROL+'/'+name,'all create-only complete file bytes')
 out=dict(schema='r54.copy-phase64.owner134-complete-prepared-interface-check.v1',status='PASS_GENUINE_BINDING_FULL_INVERSES_ORIGINAL_MODEL_INTERFACE_AND20_REFUSALS',controller=pin(final),direct_edit_count=direct_count,cumulative_edit_count=cumulative_count,unchanged_original_helpers=keep,complete_metadata_relation_substitutions=6,source_input_rows=27,all_complete_factory_outputs_equal=True,genuine_construction_report=binding['report'],previous_complete_result=q['files']['old_owner'],original_internal_resource=q['resources'],explicit_outer_limit_seconds=125,negative_control_count=len(plan),negative_controls=plan,original_model_executed=False,H_process_started=False,full_SOURCE_admission=None)
 need(len(plan)==20,'complete intended preparation negative population');raw=enc(out);path=D/'COMPLETE_PREPARED_INTERFACE_CHECK.json';need(not path.exists()or path.read_bytes()==raw,'immutable complete local prepared result');path.write_bytes(raw);signal.alarm(0)
 print(json.dumps(dict(status=out['status'],report=pin(raw),negative_controls=len(plan),edits=[direct_count,cumulative_count]),sort_keys=True))
if __name__=='__main__':main()
