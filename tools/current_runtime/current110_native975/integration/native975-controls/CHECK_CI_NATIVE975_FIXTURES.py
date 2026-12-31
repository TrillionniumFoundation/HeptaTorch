"""Explicit non-evidence fixtures for preserving fail-closed acceptance boundaries."""
import copy,hashlib,json,sys,types
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def run(B,C,P,O,D,root,inputs,check,reject,equal,replay):
 def load(name,file):
  raw=(inputs/file).read_bytes();m=types.ModuleType(name);m.__file__=str(inputs/file);exec(compile(raw,m.__file__,'exec'),m.__dict__);return m
 common=load('_fixture_generic_common','generic_common.py');prior=sys.modules.get('common');sys.modules['common']=common
 try:verify=load('_fixture_generic','generic_verify.py')
 finally:
  if prior is None:sys.modules.pop('common',None)
  else:sys.modules['common']=prior
 old=load('_fixture_old_authority','native_authority.py');frozen_raw=(inputs/'generic_frozen.json').read_bytes();frozen=json.loads(frozen_raw)
 sources={str(root/'builder.py'):dict(logical_source='source82/tools/current_runtime/build.py',original_identity=pin(b'old'),executed_identity=pin(b'new')),str(root/'inspector.py'):dict(logical_source='source82/tools/stack_budget/inspect_stack.py',original_identity=pin(b'same'),executed_identity=pin(b'same'))}
 tools={str(root/'compiler'):dict(logical_tool='stack-module-compiler',identity=frozen['toolchain']['stack-module-compiler']),str(root/'linker'):dict(logical_tool='stack-linker-session',identity=old.NEW_LINKER)}
 derived,current,relation=B.derive_ci_build(C,old,verify,(inputs/'generic_verify.py').read_bytes(),frozen,frozen_raw,sources,tools)
 check('original7273 two physical edits plus named CI schema edit','whole-inverse',lambda:(replay(enc(relation['complete_original_two_physical_mapping_derivation'])),replay(enc(relation))))
 check('all original build globals retained','whole-source',lambda:equal([k for k,v in verify.build.__globals__.items() if k!='build' and derived.__globals__[k] is not v],[]))
 for name,s,t in [('missing execution source',{},tools),('missing actual tool',sources,{}),('changed tool pin',sources,{**tools,str(root/'linker'):dict(logical_tool='stack-linker-session',identity={'bytes':450560,'sha256':'0'*64})})]:
  check(name,'negative',lambda s=s,t=t:reject(lambda:B.derive_ci_build(C,old,verify,(inputs/'generic_verify.py').read_bytes(),frozen,frozen_raw,s,t)))
 index=root/'old-index.json';index.write_bytes(enc(dict(schema='heptatorch.integrated-compat.source110.r53.v1',status='PASS_INTEGRATED_SOURCE_ONLY')))
 check('old source schema cannot impersonate current CI','negative',lambda:reject(lambda:derived(root,index,pin(index.read_bytes())['sha256'],root/'native','0'*64,root/'build',current),'complete integrated'))
 stage(P,O,root,check,reject)
 numerical(D,root,check,reject)

def stage(P,O,root,check,reject):
 path=root/'stage-original731';path.mkdir();head='a'*40
 launch=dict(command='/fixture/python',args=['-I','-S','-B','/fixture/supervisor'],cwd='/fixture')
 props=dict(MemoryMax='4294967296',Nice='19',KillMode='control-group',CPUQuotaPerSecUSec='infinity',RuntimeMaxUSec='10min 10s',ControlGroup='/fixture.service',ExecMainPID='234',User='fixture')
 limits=dict(aggregate_memory_max_bytes=4294967296,runtime_max_seconds=610,nice=19,service_CPU_quota=None,properties=props,cgroup='/fixture.service',systemctl_stderr='',systemctl_stdout=''.join(k+'='+v+'\n' for k,v in props.items()),cgroup_membership='0::/fixture.service\n',ancestor_CPU_limits=[dict(quota='max')])
 empty=dict(path=str(path/'EMPTY_STDIN'),**pin(b''))
 child=dict(exit_code=0,child_reaped=True,stdout_EOF=True,stderr_EOF=True,all_child_processes_terminated=True,child_cgroups=[],cgroup_members_after_child_exit='234\n',argv=[launch['command'],*launch['args']],cwd=launch['cwd'],environment={'PATH':'/usr/bin:/bin','LC_ALL':'C','PYTHONDONTWRITEBYTECODE':'1'},stdin_consumed_complete=True,stdin_complete_bytes_unchanged=True,stdin=empty,stdin_after=empty,stdout=dict(path=str(path/'child.stdout'),**pin(b'{}\n')),stderr=dict(path=str(path/'child.stderr'),**pin(b'')))
 start=dict(schema='heptatorch.logical-not.independent-reference-stage.v1',status='FAIL',role='original731',head=head,input_files=[],H_original_job_completed=False,native_executed=False,native_qualification=None)
 actual=dict(reference_report=dict(path='/fixture/report.json',bytes=3,sha256='a'*64),complete_reference_readback=dict(path=str(path/'COMPLETE_REFERENCE_READBACK.json'),bytes=3,sha256='b'*64));prep={'fixture_only':True}
 record=dict(**start);record.update(status='PASS_COMPLETE_ORIGINAL731_INDEPENDENT_TORCH_REFERENCE',cases=731,calls=731,error_calls=0,preparation=prep,limits=limits,process=child,actual_execution_args=launch,complete_original_reader_replayed_twice=True,all_complete_input_bytes_and_versions_unchanged=True,original_inner_timeout_seconds=600,original_supervisor_timeout_seconds=610,original_output_cap_bytes=12582912,original_free_floor_bytes=402653184,original_MemAvailable_floor_bytes=2147483648,genuine_new_Torch_execution=True,historical_H_qualification_inherited=False,**actual)
 def execute(value):
  files={'REPORT.json':enc(value),'START.json':enc(start),'OBSERVED_LIMITS.json':enc(value['limits']),'CHILD.json':enc(value['process']),'COMPLETE_PREPARATION_REPLAY.json':enc(prep),'EXECUTION_ARGS.json':enc(launch),'EMPTY_STDIN':b'','child.stdout':b'{}\n','child.stderr':b''}
  def bind(p,expected=None):
   raw=files[Path(p).name]
   if expected is not None:assert (len(raw),pin(raw)['sha256'])==expected
   return raw
  def take(row):
   raw=bind(row['path']);assert pin(raw)=={k:row[k] for k in ('bytes','sha256')};return raw
  return P.stage_documents(None,O,dict(path=str(path/'REPORT.json'),**pin(files['REPORT.json'])),actual,'original731',731,head,launch,prep,take,bind)
 check('complete original reference stage shape only','explicit-fixture',lambda:execute(record))
 mutations=[('population',lambda x:x.update(cases=730)),('checkout',lambda x:x.update(head='b'*40)),('memory',lambda x:x['limits'].update(aggregate_memory_max_bytes=1)),('wall',lambda x:x['limits'].update(runtime_max_seconds=611)),('argv',lambda x:x['process'].update(argv=['/wrong'])),('EOF',lambda x:x['process'].update(stdout_EOF=False)),('cleanup',lambda x:x['process'].update(child_cgroups=['/extra'])),('stdin',lambda x:x['process'].update(stdin_consumed_complete=False)),('old qualification',lambda x:x.update(H_original_job_completed=True)),('12MiB cap',lambda x:x.update(original_output_cap_bytes=0))]
 for name,mutation in mutations:
  bad=copy.deepcopy(record);mutation(bad);check('reference '+name+' mutation','negative',lambda bad=bad:reject(lambda:execute(bad)))

def numerical(D,root,check,reject):
 directory=root/'fixture-numerical';directory.mkdir();(directory/'original731').mkdir();(directory/'additional244').mkdir()
 request={'legacy_reference':{'directory':'/fixture/ref731','report':{}},'added_reference':{'directory':'/fixture/ref244','report':{}},'cold':{'native':{'path':'/fixture/native','bytes':1,'sha256':'a'*64},'supervised_report':{'path':'/fixture/coldreport','bytes':1,'sha256':'b'*64}}}
 legacy=dict(status='PASS_NATIVE_ACTUAL_TORCH_LOGICAL_NOT',cases=731,calls=731,success_calls=731,error_calls=0,gradient_input_cases=93,inline_gradient_leaves=36,output_first_unary_calls=3,protocol_refusals=30,inherited_gradient_domain_refusals=30,allocation_refusals=7)
 added=dict(status='PASS_COMPLETE_ADDITIVE_NATIVE_ACTUAL_TORCH_COMPARISON',cases=244,calls=244,success_calls=244,error_calls=0,protocol_refusals=120,protocol=[dict(dtype=d,protocol_refusals=30,request_local_successes=1,inherited_gradient_domain_refusals=0,inherited_60018_and_60022_executed=False) for d in (9,10,11,12)],allocation=dict(failures=[1,2,3,4],recoveries=[1,2,3,4],smaller_recovery_calls=4),native_executed=True,actual_torch_comparison=True)
 full=dict(schema='heptatorch.r54.logical-not.complete-native.v1',status='PASS_ORIGINAL731_AND_ADDITIONAL244_LOGICAL_NOT_NATIVE_ACTUAL_TORCH',cases=975,calls=975,actual_torch_comparison=True,native_executed=True,source_changed_during_run=False,full_pytorch_rewrite_complete=False,reference_endpoints={k:request[k] for k in ('legacy_reference','added_reference')},cold=dict(native={k:request['cold']['native'][k] for k in ('bytes','sha256')},actual_supervised_original65=request['cold']['supervised_report'],complete_cold_build_bound=True),original_invocation=dict(main_code_object_identical=True,all_other_globals_identical=True),complete_additive_control_relations={k:{'complete_inverse':True} for k in ('additive_integer_protocol','additive_allocation_failures')})
 def execute(a,b,c):
  raw=enc(a);(directory/'original731/report.json').write_bytes(raw);c['legacy']=dict(path=str(directory/'original731/report.json'),**pin(raw))
  raw=enc(b);(directory/'additional244/report.json').write_bytes(raw);c['additional']=dict(path=str(directory/'additional244/report.json'),**pin(raw));(directory/'REPORT.json').write_bytes(enc(c))
  def bind(path,expected=None):
   raw=Path(path).read_bytes()
   if expected is not None:assert (len(raw),pin(raw)['sha256'])==expected
   return raw
  return D.complete_numerical_outputs(directory,request,bind)
 check('complete975 numerical report shape only','explicit-fixture',lambda:execute(copy.deepcopy(legacy),copy.deepcopy(added),copy.deepcopy(full)))
 mutations=[('975',2,lambda x:x.update(cases=974)),('731',0,lambda x:x.update(cases=730)),('93 gradients',0,lambda x:x.update(gradient_input_cases=92)),('36 leaves',0,lambda x:x.update(inline_gradient_leaves=35)),('30 inherited refusals',0,lambda x:x.update(inherited_gradient_domain_refusals=29)),('7 allocation refusals',0,lambda x:x.update(allocation_refusals=6)),('244',1,lambda x:x.update(cases=243)),('120 protocol refusals',1,lambda x:x.update(protocol_refusals=119)),('four dtype order',1,lambda x:x['protocol'].__setitem__(0,{**x['protocol'][0],'dtype':10})),('requestlocal success',1,lambda x:x['protocol'][0].update(request_local_successes=0)),('four allocation refusals',1,lambda x:x['allocation'].update(failures=[1,2,3])),('four recoveries',1,lambda x:x['allocation'].update(smaller_recovery_calls=3)),('native identity',2,lambda x:x['cold']['native'].update(sha256='b'*64)),('original main',2,lambda x:x['original_invocation'].update(main_code_object_identical=False)),('unchanged sources',2,lambda x:x.update(source_changed_during_run=True))]
 for name,i,mutation in mutations:
  values=[copy.deepcopy(legacy),copy.deepcopy(added),copy.deepcopy(full)];mutation(values[i]);check('numerical '+name+' mutation','negative',lambda values=values:reject(lambda:execute(*values)))
