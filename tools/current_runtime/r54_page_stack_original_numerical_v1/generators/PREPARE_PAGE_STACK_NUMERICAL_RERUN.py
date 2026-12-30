"""Prepare full731/full1068 for the genuine new-stack image, without H execution."""
import argparse,ast,copy,hashlib,json
from pathlib import Path
W=Path('/workspace/scratch/d5c0a953b5f8/numeric-recovery-v2')
B=Path('/tmp/heptatorch-copy-phase64-original-numerical-prepared-v2')
T=Path('/tmp/heptatorch-page-stack-numerical-binding-template-v2')
C=Path('/tmp/heptatorch-page-stack-supervised65-prepared-v1')
A=W/'page-stack-supervised65-actual-v1'
D=W/'native-original'
H='/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1'
N=H+'/r54-page-stack-comparison-controls-v1'
O=H+'/r54-page-stack-comparison-actual-v1'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def need(v,m):
 if not v:raise AssertionError(m)
def edit(raw,before,after,label,steps):
 if isinstance(before,str):before=before.encode()
 if isinstance(after,str):after=after.encode()
 need(raw.count(before)==1,'one whole source edit: '+label);at=raw.index(before);out=raw[:at]+after+raw[at+len(before):]
 steps.append(dict(label=label,offset=at,before=pin(raw),after=pin(out),removed=before.decode(),inserted=after.decode()));return out
def inverse(before,after,label,steps=None):
 if steps is None:steps=[dict(label=label,offset=0,before=pin(before),after=pin(after),removed=before.decode(),inserted=after.decode())]
 value=before
 for e in steps:
  a,b=e['removed'].encode(),e['inserted'].encode();i=e['offset'];need(pin(value)==e['before']and value[i:i+len(a)]==a,'full forward input');value=value[:i]+b+value[i+len(a):];need(pin(value)==e['after'],'full forward output')
 need(value==after,'complete forward result')
 for e in reversed(steps):
  a,b=e['removed'].encode(),e['inserted'].encode();i=e['offset'];need(pin(value)==e['after']and value[i:i+len(b)]==b,'full reverse input');value=value[:i]+a+value[i+len(b):];need(pin(value)==e['before'],'full reverse output')
 need(value==before,'complete original result')
 return dict(schema='r54.page-stack.numerical-whole-inverse.v1',label=label,before=dict(**pin(before),whole_utf8=before.decode()),after=dict(**pin(after),whole_utf8=after.decode()),steps=steps)
def functions(raw):
 text=raw.decode();return{x.name:ast.get_source_segment(text,x).encode()for x in ast.parse(text).body if isinstance(x,ast.FunctionDef)}
def derive_body():
 before=(B/'MATERIALIZE_NUMERICAL_RERUN_BODY.v2.py').read_bytes();body=before;steps=[]
 def change(a,b,label):
  nonlocal body
  body=edit(body,a,b,label,steps)
 change("'new_launch','whole_inverses'}","'new_launch','whole_inverses','page_stack_binding'}",'one closed complete new authority data field')
 change('r54.copy-phase64.original-numerical-rerun.preparation.v2','r54.page-stack.original-numerical-rerun.preparation.v1','fresh explicit whole new-tool binding scope')
 change('r54.copy-entry-phase64.supervised-original65-build.v1','r54.page-stack.supervised-original65-build.v1','genuine newly executed original65 schema')
 change("assert M['status']=='PASS_ALL64_DIAGNOSTIC_MACHINE_READBACK_ONLY'and M['units_decoded']==64", "assert M['schema']=='r54.page-stack.h-original65-all64-diagnostic-machine-readback.v1'and M['status']=='PASS_ALL64_DIAGNOSTIC_MACHINE_READBACK_ONLY'and M['units_decoded']==64",'exact actual new machine evidence scope')
 change("'repository/tests/r54_smallint_classify_v1/native_compare.py'}", "'repository/tests/r54_smallint_classify_v1/native_compare.py','repository/tests/r54_smallint_classify_v1/current_build.py'}",'one additionally derived complete cold verifier binding')
 change("assert set(q['extra_files'])=={'repository/tests/r54_smallint_classify_v1/REFERENCE_PROVENANCE.py'}", "assert set(q['extra_files'])=={'repository/tests/r54_smallint_classify_v1/REFERENCE_PROVENANCE.py','repository/tests/r54_smallint_classify_v1/PAGE_STACK_BUILD_BINDING.py'}",'one complete new explicit physical toolchain helper')
 change("assert expected['actual_supervised_report']==q['cold']['supervised_report']and expected['native_qualification']is None and expected['source_qualification']is None", "assert expected['actual_supervised_report']==q['cold']['supervised_report']and expected['native_qualification']is None and expected['source_qualification']is None\nassert expected['page_stack_binding']==q['page_stack_binding']and expected['page_stack_binding']['canonical_source_index']==q['source_index']and expected['page_stack_binding']['machine_report']==q['machine']['report']and expected['page_stack_binding']['machine_proof']==q['machine']['proof']",'full explicit current authority row relationship')
 change("len(manifest['files'])==89","len(manifest['files'])==90",'exact one new manifest source member')
 change('assert len(syntax)==74','assert len(syntax)==75','one new full Python AST and compile check')
 anchor='repository,strict,cases,scopes,original_manifest=runtime.load()\n'
 extra='''cold_module=aggregate.module(aggregate.HERE/'current_build.py','current_actual_page_stack_cold_preflight')
cold_binder=cold_module.prepare(repository,aggregate.HERE,new_request['cold'],strict)
cold_arguments=(Path(new_request['cold']['build_report']['path']),Path(new_request['cold']['native']['path']),cold_binder.SOURCE_SHA256,Path(new_request['cold']['candidate'])/'source82/tools/current_runtime/source/runtime.hepta')
actual_cold_readback=cold_binder.bind(*cold_arguments)
assert actual_cold_readback['complete_cold_build_bound']is True and actual_cold_readback['machine_graph_reaudit_performed']is False
assert actual_cold_readback['complete_executed_toolchain_relation']['original24MiB_resource_test_preserved']is True
'''
 change(anchor,anchor+extra,'full original cold verifier plus full new authority before native execution')
 change('provenance_module.final_read(strict,reference_binding)\nfinish_watch()',"provenance_module.final_read(strict,reference_binding)\nassert cold_binder.bind(*cold_arguments)==actual_cold_readback\nfinish_watch()",'complete repeated cold/source/tool/image readback')
 change("schema='r54.copy-phase64.original-numerical-rerun.preparation.actual.v1'", "schema='r54.page-stack.original-numerical-rerun.preparation.actual.v1'",'new actual preparation report identity')
 change('original_input_files=92,current_input_files=93,original_repository_files=89,current_repository_files=90,unchanged_original_files=89,changed_original_files=3,added_files=1,', 'original_input_files=92,current_input_files=94,original_repository_files=89,current_repository_files=91,unchanged_original_files=88,changed_original_files=4,added_files=2,','complete current and original input populations')
 change('complete_reference_binding=reference_binding,','complete_reference_binding=reference_binding,actual_cold_readback=actual_cold_readback,','complete actually executed cold binding proof')
 change('source_members=110,whole_inverses=6,','source_members=110,whole_inverses=8,','all eight whole output relationships')
 ast.parse(body);return body,inverse(before,body,'all original preparation resources and numerical predicates preserved',steps)

def prepare(output,machine_directory):
 P=Path(output);need(not P.exists(),'fresh local final numerical preparation')
 MD=Path(machine_directory);mr=json.loads((MD/'ACTUAL_BINDINGS.json').read_bytes())
 need(set(mr)=={'report'}and set(mr['report'])=={'path','bytes','sha256'},'one complete actual machine report row')
 machine_raw=(MD/'REPORT.json').read_bytes();need(pin(machine_raw)=={k:mr['report'][k]for k in('bytes','sha256')},'whole genuine machine report')
 machine=json.loads(machine_raw);need(machine['status']=='PASS_ALL64_DIAGNOSTIC_MACHINE_READBACK_ONLY'and machine['schema']=='r54.page-stack.h-original65-all64-diagnostic-machine-readback.v1'and machine['units_decoded']==64 and machine['all_inputs_unchanged']is True,'complete actual new64 machine success')
 current_cold=json.loads((C/'REQUEST.ready.json').read_bytes());actual=json.loads((A/'ACTUAL_BINDINGS.json').read_bytes());supervised=json.loads((A/'REPORT.json').read_bytes())
 need(machine['native']==supervised['native']and machine['source_index']==current_cold['source_index']and machine['original65']==actual['build'],'actual machine/source/newbuild/image endpoints')
 old_q_raw=(B/'REQUEST.json').read_bytes();old_q=json.loads(old_q_raw);q=copy.deepcopy(old_q)
 q['schema']='r54.page-stack.original-numerical-rerun.preparation.v1';q['output']=N
 q['cold']=dict(candidate=current_cold['candidate'],source_index=current_cold['composition_index'],build_report=actual['build'],native=supervised['native'],supervised_report=actual['report'])
 q['machine']=dict(report=mr['report'],proof=machine['complete_machine_proof'])
 spec=dict(schema='r54.page-stack.numerical-executed-toolchain-binding.v1',cold_request=dict(path=str(Path(current_cold['controller']['path']).parent/'REQUEST.ready.json'),**pin((C/'REQUEST.ready.json').read_bytes())),canonical_source_index=current_cold['source_index'],machine_report=mr['report'],machine_proof=machine['complete_machine_proof'])
 q['page_stack_binding']=spec
 expected_name='repository/tests/r54_smallint_classify_v1/EXPECTED_SOURCE.json'
 manifest_name='repository/tests/r54_smallint_classify_v1/COMPLETE_SOURCE_INPUTS.json'
 binding_name='repository/tests/r54_smallint_classify_v1/current_build.py'
 helper_name='repository/tests/r54_smallint_classify_v1/PAGE_STACK_BUILD_BINDING.py'
 expected=json.loads(q['metadata'][expected_name]['whole_utf8']);expected['actual_supervised_report']=actual['report'];expected['page_stack_binding']=spec
 expected_raw=enc(expected);binding_raw=(T/'current_build.py').read_bytes();helper_raw=(T/'PAGE_STACK_BUILD_BINDING.py').read_bytes()
 need(pin(binding_raw)==dict(bytes=5546,sha256='83916dd882031a2e6b9dd2a17ce33a31d1d073548ed38470b482588f43057c0c')and pin(helper_raw)==dict(bytes=16076,sha256='44dc6656026525605ca5d9a3a55a80df256481630315e25246dfe4d4e370e851'),'whole reviewed current binding and explicit authority helper')
 q['metadata'][expected_name]=dict(**pin(expected_raw),whole_utf8=expected_raw.decode())
 q['metadata'][binding_name]=dict(**pin(binding_raw),whole_utf8=binding_raw.decode())
 q['extra_files'][helper_name]=dict(**pin(helper_raw),whole_utf8=helper_raw.decode())
 manifest=json.loads(q['metadata'][manifest_name]['whole_utf8']);manifest['files'][expected_name.removeprefix('repository/')]=pin(expected_raw);manifest['files'][binding_name.removeprefix('repository/')]=pin(binding_raw);manifest['files'][helper_name.removeprefix('repository/')]=pin(helper_raw)
 manifest_raw=enc(manifest);q['metadata'][manifest_name]=dict(**pin(manifest_raw),whole_utf8=manifest_raw.decode())
 q['new_request']['cold']=copy.deepcopy(q['cold']);q['new_request']['output']=O;q['new_request']['source_manifest']=dict(path=N+'/'+manifest_name,**pin(manifest_raw))
 q['new_launch']['args']=['-I','-S','-B',N+'/repository/tests/r54_smallint_classify_v1/native_compare.py','--request',N+'/NATIVE_REQUEST.ready.json'];q['new_launch']['idempotency_key']='r54-page-stack-native-original731-additional1068-1'
 need({k:v for k,v in q['new_launch'].items()if k not in('args','idempotency_key')}=={k:v for k,v in old_q['new_launch'].items()if k not in('args','idempotency_key')},'all numerical launch budgets and interpreter unchanged')
 local_map=json.loads((D/'ORIGINAL_LOCAL_MAP.json').read_bytes());original_raw={name:Path(path).read_bytes()for name,path in local_map.items()}
 need(len(original_raw)==92,'complete original installed92 local input set')
 q['whole_inverses']={}
 for name,r in q['metadata'].items():q['whole_inverses'][name]=inverse(original_raw[name],r['whole_utf8'].encode(),'complete original installed input to explicitly derived current input')
 for name,r in q['extra_files'].items():q['whole_inverses'][name]=inverse(b'',r['whole_utf8'].encode(),'complete explicit new helper with no omitted original source')
 q['whole_inverses']['native_request']=inverse(old_q['whole_inverses']['native_request']['before']['whole_utf8'].encode(),enc(q['new_request']),'whole original actual references unchanged; fresh new native and output')
 q['whole_inverses']['native_launch']=inverse(old_q['whole_inverses']['native_launch']['before']['whole_utf8'].encode(),enc(q['new_launch']),'whole original numerical entry and resource profile retained')
 need(len(q['whole_inverses'])==8,'exact complete output relationships')
 body,body_inverse=derive_body();old_controller=(B/'MATERIALIZE_NUMERICAL_RERUN.py').read_bytes();old_body=(B/'MATERIALIZE_NUMERICAL_RERUN_BODY.v2.py').read_bytes();need(old_controller.endswith(old_body),'whole old control prefix and body')
 header=old_controller[:-len(old_body)];header_steps=[];qr=enc(q);need(len(qr)<=1048576,'original1MiB exact request bound')
 header=edit(header,repr(pin(old_q_raw)),repr(pin(qr)),'whole exact new request identity',header_steps)
 header=edit(header,old_q['output'],N,'fresh independent comparison controls directory',header_steps)
 header=edit(header,old_q['new_request']['output'],O,'fresh independent numerical output directory',header_steps)
 controller=header+body;ast.parse(controller);need(functions(controller)==functions(old_controller),'all original preparation helper functions unchanged')
 launch_before=(B/'INSTALL_LAUNCH.json').read_bytes();launch=json.loads(launch_before);launch['args']=['-I','-S','-B','-c',controller.decode()];launch['stdin']=qr.decode();launch['idempotency_key']='r54-page-stack-original731-additional1068-controls-v1'
 need({k:v for k,v in launch.items()if k not in('args','stdin','idempotency_key')}=={k:v for k,v in json.loads(launch_before).items()if k not in('args','stdin','idempotency_key')},'original15/30/35/256MiB preparation launch')
 files={'MATERIALIZE_NUMERICAL_RERUN.py':controller,'MATERIALIZE_NUMERICAL_RERUN_BODY.py':body,'REQUEST.json':qr,'INSTALL_LAUNCH.json':enc(launch),'NATIVE_REQUEST.ready.json':enc(q['new_request']),'NATIVE_LAUNCH.ready.json':enc(q['new_launch']),'MATERIALIZER_BODY_WHOLE_INVERSE.json':enc(body_inverse),'MATERIALIZER_WHOLE_INVERSE.json':enc(inverse(old_controller,controller,'all complete previous controller bytes recoverable')),'REQUEST_WHOLE_INVERSE.json':enc(inverse(old_q_raw,qr,'whole actual endpoint and explicit authority data')),'INSTALL_LAUNCH_WHOLE_INVERSE.json':enc(inverse(launch_before,enc(launch),'exact new code, stdin and key; all original resources unchanged')),'PREVIOUS_MATERIALIZER.py':old_controller,'PREVIOUS_REQUEST.json':old_q_raw,'PREVIOUS_INSTALL_LAUNCH.json':launch_before,'PREVIOUS_NATIVE_REQUEST.json':enc(old_q['new_request']),'PREVIOUS_NATIVE_LAUNCH.json':enc(old_q['new_launch']),'PREVIOUS_NATIVE_REQUEST_WHOLE_INVERSE.json':enc(inverse(enc(old_q['new_request']),enc(q['new_request']),'previous actualfailed route to fresh endpoint')),'PREVIOUS_NATIVE_LAUNCH_WHOLE_INVERSE.json':enc(inverse(enc(old_q['new_launch']),enc(q['new_launch']),'previous actualfailed route to fresh invocation')),'ACTUAL_MACHINE_REPORT.json':machine_raw,'ACTUAL_MACHINE_BINDINGS.json':enc(mr)}
 for name,r in {**q['metadata'],**q['extra_files']}.items():files[Path(name).name]=r['whole_utf8'].encode()
 for name,r in q['whole_inverses'].items():files['inverses/'+name.replace('/','__')+'.json']=enc(r)
 for name in('CURRENT_BUILD_WHOLE_INVERSE.json','COMPLETE_BUILD_DERIVATION.json','LOCAL_MAPPING_CHECKS.json','ORIGINAL_GENERIC_VERIFY.py','ORIGINAL_GENERIC_FROZEN.json','ORIGINAL_CURRENT_BUILD.py'):files[name]=(T/name).read_bytes()
 after=dict(original_raw)
 for name,r in {**q['metadata'],**q['extra_files']}.items():after[name]=r['whole_utf8'].encode()
 need(len(after)==94 and sorted(n for n in original_raw if original_raw[n]!=after[n])==sorted(q['metadata']),'exact original92/current94 census')
 need(manifest['files']=={n.removeprefix('repository/'):pin(b)for n,b in after.items()if n.startswith('repository/')and not n.endswith('/COMPLETE_SOURCE_INPUTS.json')}and len(manifest['files'])==90,'entire current source manifest')
 original66=json.loads(after['repository/tests/r54_smallint_classify_v1/ORIGINAL_INPUTS.json']);need(len(original66)==66,'whole original66 population')
 for name,wanted in original66.items():need(pin(after['repository/'+name])==wanted,'every original66 input unchanged')
 syntax=[]
 for name,raw in after.items():
  if name.endswith('.py'):ast.parse(raw,filename=name);compile(raw,name,'exec');syntax.append(name)
 need(len(syntax)==75,'complete75 Python syntax checks')
 report=dict(schema='r54.page-stack.numerical-preparation.local.v1',status='PREPARED_GENUINE_MACHINE_BOUND_NOT_EXECUTED',source_index=q['source_index'],cold=q['cold'],machine=q['machine'],original_inputs=92,current_inputs=94,unchanged_original_inputs=88,changed_original_inputs=4,added_inputs=2,all66_original_inputs_unchanged=True,full_AST_and_compile=syntax,all_numerical_functions_unchanged=True,original731=dict(cases=731,calls=2193),additional1068=dict(cases=1068,calls=3204),original24MiB_predicate_unchanged=True,original_per_frame_timeout=120,materialization=dict(cpu=15,alarm=30,outer=35,memory=256<<20),native=dict(outer=1200,memory=4<<30,nice=19),files={n:pin(b)for n,b in files.items()},H_execution=None,native_execution=None,qualification=None)
 files['PREPARATION.json']=enc(report);P.mkdir()
 for name,raw in files.items():
  target=P/name;target.parent.mkdir(parents=True,exist_ok=True)
  with target.open('xb')as f:f.write(raw)
  need(target.read_bytes()==raw,'complete local output readback')
 return dict(output=str(P),files=len(files),controller=pin(controller),request=pin(qr),install_launch=pin(enc(launch)),native_launch=pin(enc(q['new_launch'])),report=pin(enc(report)))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',required=True);p.add_argument('--machine',required=True);a=p.parse_args();print(json.dumps(prepare(a.output,a.machine),sort_keys=True))
