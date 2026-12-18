#!/usr/bin/env python3
"""Bind the existing F32 double graph delta to the complete portable FMA parent."""
import ast,hashlib,importlib.util,json,os,stat,sys,traceback
from pathlib import Path
os.umask(0o022)
R=Path('/tmp/HeptaTorch-f32-double3395-source-H-v1')
OUT=Path('/tmp/HeptaTorch-f32-double3395-source-completion-H-v1');OUT.mkdir(exist_ok=False)
S=R/'source'
data=json.loads(sys.stdin.read())
def need(value,message):
 if not value:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):
 p=Path(path);a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),'ordinary complete file '+str(p))
 raw=p.read_bytes();b=p.lstat();need(len(raw)==a.st_size and all(getattr(a,k)==getattr(b,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')),'stable complete file '+str(p));return raw
def save(path,value):
 with Path(path).open('x') as f:f.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n')
inputs={}
def capture(path):
 p=Path(path);raw=read(p);wanted=pin(raw)
 need(inputs.setdefault(str(p),wanted)==wanted,'unchanged complete input '+str(p));return raw
def module(name,path):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m;spec.loader.exec_module(m);return m
result=dict(schema='heptatorch.f32-double3395.completed-source-custody.v1',status='FAIL_COMPLETE_SOURCE_GATE',native_executed=False,Torch_executed=False,numerically_qualified=False,full_pytorch_rewrite_complete=False)
terminal=None
try:
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'original isolated checked process')
 need(len(data['files'])==20 and set(data)=={'files'},'complete frozen source request')
 for name,text in data['files'].items():
  need(Path(name).name==name and name not in ('','..','.'),'fixed flat source file')
  need(capture(S/name)==text.encode(),'every complete original source file retained')
 current_index_raw=capture(S/'source-index.json');current_index=json.loads(current_index_raw)
 need(set(current_index['files'])|{'source-index.json'}==set(data['files']),'entire20 source census')
 for name,wanted in current_index['files'].items():
  raw=capture(S/name);need(pin(raw)==wanted,'entire current source '+name)
  if name.endswith('.py'):ast.parse(raw)
 old_index_raw=capture(S/'basis3353-source-index.json')
 need(pin(old_index_raw)==dict(bytes=2193,sha256='846bb55547c12fbbe228b756246d5ade140be65864cfb21f508bd6495bb3df68'),'complete original3353 source index')
 original_names={'compose.py':'basis3353-compose.py','README.md':'basis3353-README.md'}
 for name,wanted in json.loads(old_index_raw)['files'].items():
  need(pin(capture(S/original_names.get(name,name)))==wanted,'entire original3353 source package '+name)
 inverse=json.loads(capture(S/'retarget3395-inverse.json'))
 composed=capture(S/'compose.py');recovered=composed.decode()
 need(pin(composed)==inverse['current'] and len(inverse['edits'])==3,'entire new producer identity')
 for edit in reversed(inverse['edits']):
  need(recovered.count(edit['after'])==edit['count'],'complete producer inverse count')
  recovered=recovered.replace(edit['after'],edit['before'])
 need(recovered.encode()==capture(S/'basis3353-compose.py') and pin(recovered.encode())==inverse['original'],'whole original3353 producer restored')
 repository=Path('/tmp/HeptaTorch-portable-joint3395-checkout-H-v1/repository')
 source_work=Path('/tmp/HeptaTorch-portable-f32-tanh-vjp-H-v1/source')
 parent_path=source_work/'aggregate.hepta';parent=capture(parent_path)
 need(pin(parent)==dict(bytes=11117679,sha256='b5a45c8d53ca2ea04921664b6dd9fc2b1338662ea25311f143753ee909f02dc9'),'exact complete FMA3395 parent')
 parent_proof_path=source_work/'source/source-admission.json';parent_proof_raw=capture(parent_proof_path);parent_proof=json.loads(parent_proof_raw)
 need(pin(parent_proof_raw)==dict(bytes=923443,sha256='d2e74930d8ad1b5ddea23c9b5f3bd0b969cd5885c0cd4331dc0a9e825decee34'),'entire actual portable FMA proof')
 need(parent_proof['status']=='PASS_COMPLETE_F32_TANH_VJP_FMA_SOURCE_ONLY' and parent_proof['functions']==3395 and parent_proof['source']==pin(parent) and parent_proof['all_complete_inputs_unchanged'],'whole FMA parent admission')
 need(parent_proof['graft']['whole_parent_inverse'] and parent_proof['graft']['all3394_other_functions_unchanged'] and parent_proof['graft']['whole_original_vjp_inverse'] and parent_proof['graft']['sigmoid_block_unchanged'] and parent_proof['graft']['outer_gradient_multiply_unchanged'] and parent_proof['complete_existing_fmaf_closure'] and len(parent_proof['corruption_controls'])==8 and all(x['status']=='PASS_EXPECTED_REJECTION' for x in parent_proof['corruption_controls']),'all original FMA semantic and corruption controls')
 for collection in ('inputs','parents'):
  for path,wanted in parent_proof[collection].items():need(pin(capture(path))==wanted,'whole parent input '+path)
 helper_path=repository/'tools/current_runtime/portable_training_f32_tanh_vjp_cold_v1/source_admission.py'
 need(pin(capture(helper_path))==dict(bytes=5814,sha256='09d3377467a9cb79e96fb872eee8a0044ad40e9707e8ac2b266f48a5960effa7'),'whole portable FMA admission reader')
 config=dict(source_repository=str(repository),portable_source_report=str(source_work/'source-admission.json'),portable_source_report_pin=dict(bytes=20326,sha256='820442f9bd678e3d119b883d2f95038d9ffef5d1285740b538aa6c4c2415acfd'),source_report_pin=pin(parent_proof_raw),portable_inputs_lock_pin=dict(bytes=157291,sha256='5a591e335ee0b8c330cf1891ef8ecaa621dc5d2702380e4ae9bab6442f38d756'))
 H=module('double3395_complete_portable_fma_source',helper_path)
 custody=H.admit(config,parent_proof,parent,inputs,read,pin,need)
 sup=repository/'tests/current_runtime_process.py'
 need(pin(capture(sup))==dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'),'whole original process supervisor')
 P=module('double3395_original_process',sup)
 D=R/'source-process'
 argv=[sys.executable,'-I','-S','-B',str(S/'compose.py'),'--parent',str(parent_path),'--output',str(R/'composed')]
 need(json.loads(capture(D/'request.json'))==dict(argv=argv,cwd=str(R),timeout_seconds=600),'entire already executed original source request')
 terminal=json.loads(capture(D/'terminal.json'))
 original_failure_raw=capture(R/'report.json');original_failure=json.loads(original_failure_raw)
 need(original_failure['status']=='FAIL_COMPLETE_SOURCE_GATE' and original_failure['actual_process']==terminal and original_failure['error'].endswith("KeyError: 'ranknf32nonleaf_vjp_word'\n"),'preserve the actual outer verifier name error after successful source execution')
 result.update(original_outer_failure=pin(original_failure_raw),original_outer_failure_preserved=True,source_producer_reexecuted=False)
 need(terminal['exit_code']==0 and terminal['stderr_bytes']==0 and terminal['stdout_EOF'] and terminal['stderr_EOF'] and not any(terminal.get(k) for k in ('timed_out','execution_error','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup')),'complete actual original supervised source process')
 for channel in ('stdout','stderr'):need(pin(capture(D/('runner.'+channel)))==dict(bytes=terminal[channel+'_bytes'],sha256=terminal[channel+'_sha256']),'complete actual source stream '+channel)
 admission_raw=capture(R/'composed/source-admission.json');admission=json.loads(admission_raw);source=capture(R/'composed/aggregate.hepta')
 need(admission['status']=='PASS_COMPLETE_SOURCE_INVERSE' and admission['functions']==3395 and admission['source']==pin(source) and admission['parent']==pin(parent),'whole exact3395 source admission')
 for name in ('complete_parent_inverse','all3395_function_SSA_checked','whole_call_arities_and_DAG_checked','original_dtype4_admission_preserved','dtype0_now_admitted','all_other_dtype_geometry_Saved_lifetime_incoming_census_conditions_preserved','all3393_other_function_bodies_unchanged','all_inputs_unchanged'):need(admission[name] is True,'complete source predicate '+name)
 need(admission['changed']==['ranknf64double_inner','ranknf64double_inner_node'] and admission['added']==[] and admission['untouched_functions']==3393 and admission['original_native_highest_SSA_slot_limit']==2047,'exact two admission replacements and unchanged original limits')
 C=module('double3395_complete_function_reader',S/'basis-call-checker.py')
 old=C.functions(parent.decode());new=C.functions(source.decode())
 need(old['ranknf32nonleafmath_vjp_word']==new['ranknf32nonleafmath_vjp_word'],'entire corrected fused tanh VJP retained')
 for path,wanted in inputs.items():need(pin(read(path))==wanted,'every complete source and custody input unchanged '+path)
 result.update(status='PASS_COMPLETE_SOURCE_GATE_ONLY',source=pin(source),functions=3395,source_admission=pin(admission_raw),whole_source_inverse=pin(capture(R/'composed/whole-parent-inverse.json')),complete_original3353_producer_inverse=True,complete_original3353_source_package=True,portable_fma_parent_custody=custody,original_fma_source_controls_preserved=True,entire_corrected_tanh_vjp_retained=True,all_inputs_unchanged=True,inputs=inputs)
except BaseException:result['error']=traceback.format_exc()
result['actual_process']=terminal
save(OUT/'report.json',result)
print(json.dumps({k:result.get(k) for k in ('status','source','functions','source_admission','error')},sort_keys=True),flush=True)
raise SystemExit(result['status']!='PASS_COMPLETE_SOURCE_GATE_ONLY')
