"""Derive a fresh SOURCE stage by adding one exact pre-existing Query packet row."""
import ast
import copy
import hashlib
import json
from pathlib import Path

H='/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1'
SPEC_PIN={'bytes':840729,'sha256':'af317623b2911cf908fc889a89061d8148fe63310d8e5ca39462d13a30e69da8'}
FAILURE_PIN={'bytes':3745,'sha256':'2a3c2730b9b90c8cf04e4432a456d733177ad46be13098895d8e08284d3af35b'}
ROOT=Path('/dev/shm/heptatorch-unified-source-retry-v2')
ORIGINAL=Path('/tmp/heptatorch-unified-source-retry-v2')

def need(v,m):
 if not v:raise ValueError(m)
def pin(b):
 need(type(b)is bytes,'whole bytes')
 return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def pairs(xs):
 d={}
 for k,v in xs:
  need(k not in d,'unique JSON key');d[k]=v
 return d
def parse(b):return json.loads(b,object_pairs_hook=pairs)
def encoded(v):return(json.dumps(v,sort_keys=True,indent=2,ensure_ascii=False)+'\n').encode()
def identity(r):return{k:r[k]for k in('bytes','sha256')}
def at(v,path):
 for k in path:v=v[k]
 return v
def parent(v,path):return at(v,path[:-1]),path[-1]

def derive_files(before,q,failure_raw):
 need(pin(encoded(q))==SPEC_PIN,'entire unchanged original installer request')
 need(set(before)==set(q['output_pins'])and len(before)==27 and all(pin(b)==q['output_pins'][n]for n,b in before.items()),'all27 original installed whole sources')
 need(pin(failure_raw)==FAILURE_PIN,'complete real original SOURCE preflight failure')
 failure=parse(failure_raw)
 missing=parse(before['CURRENT_INPUTS.json'])['query_inputs']
 need(failure['status']=='FAIL_ACTUAL_CURRENT_C8FD_COMPLETE_SOURCE_AND_ORIGINAL_POPULATIONS'
  and failure['error']['type']=='AssertionError'
  and failure['error']['message']=='unknown input path is not an owned output '+missing['path']
  and failure.get('actual_receipt')is None,'exact reader-closure failure before the bounded inner call')
 for k in('HIA_interpreter_executed','model_replayed','native_executed','compiler_executed','Torch_executed','full_original_semantic_core_reexecuted'):need(failure[k]is False,'no later old execution '+k)
 need(failure['full_SOURCE_admission']is None,'failed original SOURCE is not qualified')
 fixed={r['path']:r for r in q['fixed_inputs']}
 need(len(fixed)==1833 and sum(r['bytes']for r in fixed.values())==503882159 and fixed.get(missing['path'])==missing,'new declaration is already an original1833 input')
 need(missing['bytes']==7565 and missing['sha256']=='79be3b87f04fed5882c96080e2c59845c2e136989d920590f115cf73547c8c30'
  and pin(before['PAGE_CURSOR_QUERY_INPUTS.json'])==identity(missing),'exact existing7565 packet and byte-equal stage copy')
 old_io=parse(before['IO_BINDINGS.json'])
 need(len(old_io['current_inputs'])==old_io['current_input_count']==1191 and old_io['current_input_bytes']==sum(r['bytes']for r in old_io['current_inputs'])==365517152,'entire original1191 declared population')
 need(missing['path']not in{r['path']for r in old_io['current_inputs']},'exact omitted row')
 stage=H+'/r54-unified-matching-copy-phase64-source-controls-v2'
 actual=H+'/r54-unified-matching-copy-phase64-source-actual-v2'
 proposal=H+'/r54-unified-matching-copy-phase64-source-proposal-v2'
 audit=H+'/r54-unified-matching-copy-phase64-source-materialization-v2'
 replacement={q['stage']:stage,q['actual_output']:actual,q['proposal_output']:proposal}
 files=dict(before);steps={n:[]for n in before}
 def literal(n,a,b):
  old=files[n];aa=a.encode();bb=b.encode();count=old.count(aa)
  need(count>0 and aa!=bb,'nonempty exact literal edit')
  new=old.replace(aa,bb)
  steps[n].append(dict(kind='literal',before=a,after=b,occurrences=count,whole_before=pin(old),whole_after=pin(new)));files[n]=new
 def change(n,path,value,operation='set'):
  old=files[n];v=parse(old);need(encoded(v)==old,'original canonical JSON formatting')
  p,k=parent(v,path)
  if operation=='set':
   previous=copy.deepcopy(p[k])
   if previous==value:return
   p[k]=copy.deepcopy(value);e=dict(kind='json_set',path=path,before=previous,after=value)
  elif operation=='insert':
   need(type(p)is list and type(k)is int,'exact list insertion')
   p.insert(k,copy.deepcopy(value));e=dict(kind='json_insert',path=path,after=value)
  else:raise ValueError('unknown exact edit')
  new=encoded(v);e.update(whole_before=pin(old),whole_after=pin(new));steps[n].append(e);files[n]=new
 for n in sorted(files):
  for a,b in replacement.items():
   if a.encode()in files[n]:literal(n,a,b)
 io=parse(files['IO_BINDINGS.json'])
 index=next((i for i,r in enumerate(io['current_inputs'])if r['path']>missing['path']),len(io['current_inputs']))
 change('IO_BINDINGS.json',['current_inputs',index],missing,'insert')
 change('IO_BINDINGS.json',['current_input_count'],1192)
 change('IO_BINDINGS.json',['current_input_bytes'],365524717)
 for key,n in [('relation','MODEL_ENTITY_RELOCATION.py'),('binding','MODEL_BINDING_CHECK_RELOCATED.py'),('postcheck','CHECK_MODELS_RELOCATED.py'),('configuration','MODEL_ENTITY_BINDING.json'),('binding_inverse','ORIGINAL_BINDING_WHOLE_INVERSE.json'),('postcheck_inverse','ORIGINAL_POSTCHECK_WHOLE_INVERSE.json')]:
  change('IO_BINDINGS.json',['model_relocation',key],dict(path=stage+'/'+n,**pin(files[n])))
 for key,n in [('helper','CURRENT_TARGET_INTEGRATION.py'),('physical_gate','CURRENT_PHYSICAL_GATE.py')]:
  change('CURRENT_STATIC_REQUEST.json',[key],dict(path=stage+'/'+n,**pin(files[n])))
 def bind_io(n):
  s=files[n].decode();tree=ast.parse(s)
  fn=next(x for x in tree.body if isinstance(x,ast.FunctionDef)and x.name=='bind_ai_io')
  assignment=next(x for x in fn.body if isinstance(x,ast.Assign)and len(x.targets)==1 and isinstance(x.targets[0],ast.Name)and x.targets[0].id=='settings_row')
  old=ast.get_source_segment(s,assignment.value)
  need(ast.literal_eval(assignment.value)==dict(path=stage+'/IO_BINDINGS.json',**pin(before['IO_BINDINGS.json'])),'whole original mapped settings pin')
  new=json.dumps(dict(path=stage+'/IO_BINDINGS.json',**pin(files['IO_BINDINGS.json'])),sort_keys=True,separators=(',',':'))
  literal(n,old,new)
 bind_io('SOURCE_CURRENT.py');bind_io('RUN_SOURCE_CURRENT.py')
 for key,n in [('source','SOURCE_CURRENT.py'),('support','CURRENT_SOURCE_SUPPORT.py'),('static_request','CURRENT_STATIC_REQUEST.json'),('core_assets','CURRENT_ASSETS.json')]:
  change('CURRENT_INPUTS.json',[key],dict(path=stage+'/'+n,**pin(files[n])))
 for key,n in [('helper','CURRENT_TARGET_INTEGRATION.py'),('core','FULL_SEMANTIC_CORE_CURRENT.py'),('core_task','CORE_GROUP_TASK_CURRENT.py')]:
  change('CURRENT_INPUTS.json',['modules',key],dict(path=stage+'/'+n,**pin(files[n])))
 s=files['RUN_SOURCE_CURRENT.py'].decode();tree=ast.parse(s)
 target=next(x for x in tree.body if isinstance(x,ast.Assign)and len(x.targets)==1 and isinstance(x.targets[0],ast.Name)and x.targets[0].id=='SOURCE_CURRENT')
 old=ast.get_source_segment(s,target.value);need(ast.literal_eval(target.value)==pin(before['SOURCE_CURRENT.py']),'whole old SOURCE constant')
 literal('RUN_SOURCE_CURRENT.py',old,json.dumps(pin(files['SOURCE_CURRENT.py']),sort_keys=True,separators=(',',':')))
 change('RUN_SOURCE_INPUTS.json',['io_bindings'],dict(path=stage+'/IO_BINDINGS.json',**pin(files['IO_BINDINGS.json'])))
 manifest=parse(files['CONTROL_MANIFEST.json'])
 for n in sorted(manifest['files']):change('CONTROL_MANIFEST.json',['files',n],pin(files[n]))
 change('CONTROL_MANIFEST.json',['explicit_io_settings'],dict(path=stage+'/IO_BINDINGS.json',**pin(files['IO_BINDINGS.json'])))
 inverses={}
 for n,after in files.items():
  value=after
  for e in reversed(steps[n]):
   need(pin(value)==e['whole_after'],'complete reverse step after')
   if e['kind']=='literal':
    need(value.count(e['after'].encode())==e['occurrences'],'all exact reversed literal occurrences')
    value=value.replace(e['after'].encode(),e['before'].encode())
   else:
    data=parse(value);p,k=parent(data,e['path'])
    need(p[k]==e['after'],'exact reverse metadata value')
    if e['kind']=='json_insert':p.pop(k)
    else:p[k]=e['before']
    value=encoded(data)
   need(pin(value)==e['whole_before'],'complete reverse step before')
  need(value==before[n],'whole inverse restores the entire original file')
  if steps[n]:
   inverses[n]=encoded(dict(schema='r54.unified.source-retry-v2.whole-file-inverse.v1',before=dict(**pin(before[n]),utf8=before[n].decode()),after=dict(**pin(after),utf8=after.decode()),edits=steps[n],whole_reverse_replayed=True))
 need(files['AI_SOURCE_IO.py']==before['AI_SOURCE_IO.py'],'entire original IO implementation remains unchanged')
 new_io=parse(files['IO_BINDINGS.json'])
 need(new_io['current_inputs']==sorted(old_io['current_inputs']+[missing],key=lambda r:r['path'])
  and[new for new in new_io['current_inputs']if new['path']!=missing['path']]==old_io['current_inputs'],'all1191 original rows remain byte-equivalent and in original order')
 need(len(new_io['current_inputs'])==new_io['current_input_count']==1192
  and sum(r['bytes']for r in new_io['current_inputs'])==new_io['current_input_bytes']==365524717,'complete1192 exact current declaration')
 for key in('resource','input_root','input_count','input_bytes','read_aliases','directory_aliases','directory_count','closed_scope_counts','current_endpoint'):
  need(new_io[key]==old_io[key],'all original non-output IO authority '+key)
 need(new_io['source_output']==proposal and new_io['actual_output']==actual and new_io['stage_root']==stage,'three fresh exact roots')
 ci=parse(files['CURRENT_INPUTS.json']);run=parse(files['RUN_SOURCE_INPUTS.json']);cm=parse(files['CONTROL_MANIFEST.json'])
 need(ci['query_inputs']==missing and ci['query_asset_manifest']==parse(before['CURRENT_INPUTS.json'])['query_asset_manifest']
  and files['PAGE_CURSOR_QUERY_INPUTS.json']==before['PAGE_CURSOR_QUERY_INPUTS.json']
  and files['QUERY_ASSET_UNIT_BINDING.json']==before['QUERY_ASSET_UNIT_BINDING.json'],'complete original actual Query authority and copies unchanged')
 need(all(cm['files'][n]==pin(files[n])for n in cm['files'])and set(cm['files'])==set(files)-{'CONTROL_MANIFEST.json'},'all26 full manifest payload identities')
 need(run['stage']['name']==q['stage_name']and run['stage']['unit']==q['unit']
  and run['stage']['timeout_seconds']==180 and run['stage']['memory_max_bytes']==2147483648,'unchanged not-yet-called original inner unit and complete budget')
 need(run['actual_output']==actual and run['proposal_output']==proposal
  and run['io_bindings']==cm['explicit_io_settings'],'all fresh output and IO identities close')
 need(ci['source']==dict(path=stage+'/SOURCE_CURRENT.py',**pin(files['SOURCE_CURRENT.py']))
  and ci['static_request']==dict(path=stage+'/CURRENT_STATIC_REQUEST.json',**pin(files['CURRENT_STATIC_REQUEST.json'])),'full updated current consumer identities')
 function_rows=[];changed_functions={}
 for n,b in files.items():
  if n.endswith('.py'):
   old_tree,new_tree=ast.parse(before[n]),ast.parse(b)
   old_defs={x.name:ast.get_source_segment(before[n].decode(),x).encode()for x in old_tree.body if isinstance(x,(ast.FunctionDef,ast.ClassDef))}
   new_defs={x.name:ast.get_source_segment(b.decode(),x).encode()for x in new_tree.body if isinstance(x,(ast.FunctionDef,ast.ClassDef))}
   need(set(old_defs)==set(new_defs),'all original complete function/class names')
   names=[]
   for name,body in old_defs.items():
    same=body==new_defs[name]
    if not same:names.append(name)
    function_rows.append(dict(file=n,name=name,before=pin(body),after=pin(new_defs[name]),whole_bytes_unchanged=same))
   if names:changed_functions[n]=names
 need(changed_functions=={'RUN_SOURCE_CURRENT.py':['bind_ai_io'],'SOURCE_CURRENT.py':['bind_ai_io']},'only the two exact path/hash input binders change; every computational function stays byte-identical')
 outer=copy.deepcopy(q['outer_args']);outer['args'][-1]=stage+'/RUN_SOURCE_CURRENT.py';outer['cwd']=stage
 outer['idempotency_key']='r54-unified-matching-copy-phase64-source-v2-complete-original-populations-owner134-CPUWeight100'
 need({k:v for k,v in outer.items()if k not in('args','cwd','idempotency_key')}=={k:v for k,v in q['outer_args'].items()if k not in('args','cwd','idempotency_key')},'only exact outer path/id metadata changes')
 proof=dict(schema='r54.unified.source-retry-v2.complete-reader-closure-derivation.v1',status='PASS_PREPARED_EXACT_ONE_ROW_READER_CLOSURE_ONLY',
  prior_actual_failure=FAILURE_PIN,original_stage=q['stage'],stage=stage,actual_output=actual,proposal_output=proposal,audit=audit,
  original_inner_stage_name=q['stage_name'],original_inner_unit=q['unit'],inner_was_not_called_in_prior_actual=True,
  original_complete_installer_inputs=1833,original_complete_installer_bytes=503882159,
  original_current_inputs=1191,original_current_input_bytes=365517152,current_inputs=1192,current_input_bytes=365524717,
  exactly_one_added_row=missing,added_row_already_in_original1833=True,stage_copy_byte_equal=True,all1191_original_rows_unchanged=True,
  original_AliasIO_whole_bytes=pin(files['AI_SOURCE_IO.py']),unknown_input_refusal_unchanged=True,
  output_pins={n:pin(b)for n,b in sorted(files.items())},whole_inverses={n:pin(b)for n,b in sorted(inverses.items())},
  complete_function_rows=function_rows,changed_functions=changed_functions,original_SOURCE_resource=q['SOURCE_resource'],original_outer_resource=q['outer_resource'],
  current_endpoint=q['current_endpoint'],physical_runtime={'bytes':15711275,'sha256':'1cf8f396d9e480e1ff2436d54e042daa4ed3f01b18b06ea3abc283431c50a755'},
  matching_client={'bytes':199374,'sha256':'05a542ec221c8219c9419a61d054b95a9330f9b50aeb481d221cf88445f43cfd'},
  SOURCE_executed=False,full_SOURCE_admission=None,actual_cold=None,actual_native=None)
 return files,inverses,encoded(proof),encoded(outer)

def local_main():
 bundle_raw=(ORIGINAL/'ORIGINAL_COMPLETE_BUNDLE.json').read_bytes()
 need(pin(bundle_raw)=={'bytes':10613024,'sha256':'aed87faed144fc68e07c4817204a7985a8cdf66f1fd7665245b6db5040eb5eae'},'whole actual original installation bundle')
 packet_raw=Path('/tmp/heptatorch-unified-alias-recovery-actual-v1/inputs/original_request.json').read_bytes()
 need(pin(packet_raw)=={'bytes':864916,'sha256':'4b69618c14b1109eeda63e9e012d8f7b01916f53662c1af4d8454cf92f317425'},'whole original actual packet')
 bundle=parse(bundle_raw);before={n:s.encode()for n,s in bundle['stage'].items()}
 failure_raw=(ORIGINAL/'SOURCE_FAILURE_FINAL_REPORT.json').read_bytes()
 files,inverses,proof,outer=derive_files(before,parse(packet_raw)['request'],failure_raw)
 def put(p,b):
  p.parent.mkdir(parents=True,exist_ok=True)
  if p.exists():need(p.read_bytes()==b,'existing local derived bytes equal')
  else:
   with p.open('xb')as f:f.write(b)
 for n,b in files.items():put(ROOT/'stage'/n,b)
 for n,b in inverses.items():put(ROOT/'whole-inverses'/(n+'.json'),b)
 put(ROOT/'STAGE_DERIVATION.json',proof);put(ROOT/'SOURCE_EXECUTION_ARGS.json',outer)
 print(json.dumps(dict(status='PASS_EXACT_READER_CLOSURE_DERIVATION_LOCAL_ONLY',outputs=len(files),changed_files=len(inverses),derivation=pin(proof),outer=pin(outer),H_executed=False)))

if __name__=='__main__':local_main()
