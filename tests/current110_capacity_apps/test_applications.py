#!/usr/bin/env python3
"""Boundary regressions for original application groups; no native or systemd launch."""
import argparse,ast,copy,hashlib,importlib.util,json,os,subprocess,sys,tempfile,time,types,unittest
from pathlib import Path

REPO=None
META=None
MODULES={}
CHECKS=[]
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def defs(raw):
 lines=raw.splitlines(keepends=True)
 return{n.name:b''.join(lines[n.lineno-1:n.end_lineno])for n in ast.parse(raw).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
def load(name,path):
 raw=path.read_bytes();m=types.ModuleType(name);m.__file__=str(path)
 m.__dict__.update(need=lambda v,t:None if v else (_ for _ in ()).throw(ValueError(t)),pin=pin,enc=enc,parse=json.loads,Path=Path)
 exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),m.__dict__);return m
def record(name,kind='positive'):CHECKS.append(dict(name=name,kind=kind,passed=True))
def refuse(test,name,call,text):
 try:call()
 except (ValueError,AssertionError)as e:test.assertIn(text,str(e));record(name,'refusal');return
 test.fail('expected refusal: '+name)
def source_reverse(test,r):
 before=r['before']['whole_utf8'].encode();after=r['after']['whole_utf8'].encode()
 test.assertEqual(pin(before),{k:r['before'][k]for k in('bytes','sha256')});test.assertEqual(pin(after),{k:r['after'][k]for k in('bytes','sha256')})
 v=before
 for s in r['steps']:
  a,b=s['removed'].encode(),s['inserted'].encode();at=s['offset'];test.assertEqual(pin(v),s['before']);test.assertEqual(v[at:at+len(a)],a);v=v[:at]+b+v[at+len(a):];test.assertEqual(pin(v),s['after'])
 test.assertEqual(v,after)
 for s in reversed(r['steps']):
  a,b=s['removed'].encode(),s['inserted'].encode();at=s['offset'];test.assertEqual(v[at:at+len(b)],b);v=v[:at]+a+v[at+len(b):]
 test.assertEqual(v,before);return before,after
def metadata_reverse(test,r):
 before=r['before']['whole_utf8'].encode();after=r['after']['whole_utf8'].encode();test.assertEqual(pin(before),{k:r['before'][k]for k in('bytes','sha256')});test.assertEqual(pin(after),{k:r['after'][k]for k in('bytes','sha256')})
 a,b=json.loads(before),json.loads(after)
 for rev in(False,True):
  v=copy.deepcopy(b if rev else a)
  for e in reversed(r['edits'])if rev else r['edits']:
   old,new=(e['after'],e['before'])if rev else(e['before'],e['after'])
   if not e['path']:test.assertEqual(v,old);v=copy.deepcopy(new);continue
   d=v
   for k in e['path'][:-1]:d=d[k]
   test.assertEqual(d[e['path'][-1]],old);d[e['path'][-1]]=copy.deepcopy(new)
  test.assertEqual(v,a if rev else b)
 return a,b
def fixture():
 raw=(META/'DECLARATION_FIXTURE.json').read_bytes();decl=json.loads((META/'FIXTURE_IDENTITY.json').read_bytes())
 assert pin(raw)==decl['declaration_fixture']
 f=json.loads(raw);assert f['scope']=='local pure declaration checks; no application execution'
 return f

class Applications(unittest.TestCase):
 def test_01_complete_application_source_inverses(self):
  names=['CI_ADMISSION.py','FACTORY.py','CI_BRIDGE.py','current110_capacity_api112.py','current110_capacity_copy_fixed.py','current110_capacity_sgd_lifecycle.py']
  for n in names:
   r=json.loads((META/'inverses'/str(n+'.json')).read_bytes());before,after=source_reverse(self,r)
   path=REPO/('tools/current_runtime/current110_capacity_apps/'+n if n in names[:3]else'tools/current_runtime/'+n)
   self.assertEqual(after,path.read_bytes());old,new=defs(before),defs(after)
   for k,p in r['unchanged_original_definitions'].items():self.assertEqual(old[k],new[k]);self.assertEqual(pin(new[k]),p)
   self.assertEqual(sorted(k for k in old if new.get(k)!=old[k]),r['changed_original_definitions'])
  self.assertEqual(json.loads((META/'inverses/current110_capacity_api112.py.json').read_bytes())['changed_original_definitions'],['main'])
  self.assertEqual(json.loads((META/'inverses/current110_capacity_copy_fixed.py.json').read_bytes())['changed_original_definitions'],['main'])
  self.assertEqual(json.loads((META/'inverses/current110_capacity_sgd_lifecycle.py.json').read_bytes())['changed_original_definitions'],['main'])
  record('all6_full_source_forward_reverse_and_unchanged_original_helpers_workers_comparators')

 def test_02_original64_compute_and_complete_references(self):
  r=json.loads((META/'ORIGINAL_COMPUTATION_AND_POPULATIONS.json').read_bytes());b=r['original_machine_computation']['whole_utf8'].encode()
  self.assertEqual(pin(b),{k:r['original_machine_computation'][k]for k in('bytes','sha256')})
  inverse=json.loads((META/'inverses/CI_ADMISSION.py.json').read_bytes())
  self.assertEqual(inverse['before']['whole_utf8'].encode().count(b),1)
  self.assertEqual((REPO/'tools/current_runtime/current110_capacity_apps/CI_ADMISSION.py').read_bytes().count(b),1)
  self.assertEqual(r['application_populations'],dict(API112=112,complex18=18,copy112=112,copy_raw_refusals=448,fixed208=208,SGD_named=112,lifecycle=52,SGD_groups=4))
  relation=json.loads((META/'inverses/COPY_FIXED_FROZEN_INPUTS.json.json').read_bytes());a,c=metadata_reverse(self,relation)
  self.assertEqual(set(e['path'][0]for e in relation['edits']),{'common_admission','canonical_entry','canonical_profile'})
  for k in relation['unchanged_original_subtrees']:self.assertEqual(a[k],c[k])
  self.assertEqual(len(c['original']),11);self.assertEqual({k:len(v['files'])for k,v in c['historical'].items()},{'copy112':10,'fixed208':10})
  record('original_all64_ELF_stack_link_body_and_all20_reference_records_unchanged')

 def test_03_fixed_runtime_and_original_input_pins(self):
  m=json.loads((META/'APPLICATION_ASSETS.json').read_bytes())
  self.assertEqual(pin((META/'APPLICATION_ASSETS.json').read_bytes()),MODULES['outer'].ASSETS_PIN)
  self.assertEqual(len(m['runtime']),10)
  for n,r in m['runtime'].items():
   raw=(REPO/n).read_bytes();self.assertEqual(pin(raw),{k:r[k]for k in('bytes','sha256')})
   self.assertEqual(hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest(),r['git_blob'])
  for family in('api112','sgd-lifecycle'):
   for n,r in m['original'][family].items():self.assertEqual(pin((REPO/n).read_bytes()),r)
  original=json.loads((META/'COPY_FIXED_FROZEN_INPUTS.json').read_bytes())['original']
  for r in original.values():self.assertEqual(pin((REPO/r['path']).read_bytes()),{k:r[k]for k in('bytes','sha256')})
  record('all10_new_and_all41_original_source_assets_full_bytes')

 def test_04_same_run_transition_and_refusals(self):
  f=fixture();T=MODULES['transition'];lock=f['source_lock'];actual=f['actual_lock']
  t,repo,run,package,ids=T.layout(lock,actual)
  self.assertEqual(str(package),lock['package']);self.assertEqual(t['head'],actual['cold']['head'])
  record('genuine_capacity_declaration_layout_positive')
  changes=[('missing_relation',lambda q:q.pop('capacity_transition'),'closed explicit'),
   ('extra_relation_key',lambda q:q['capacity_transition'].update(extra=True),'closed explicit'),
   ('old_canonical_package',lambda q:q.update(package=str(repo/'runtime/current110')),'private candidate package'),
   ('cross_run_root',lambda q:q['capacity_transition'].update(ci_root=str(run.parent/'heptatorch-current110-capacity-1-1')),'private candidate package'),
   ('cross_head',lambda q:q['capacity_transition'].update(head='0'*40),'both actual candidate'),
   ('wrong_driver',lambda q:q['capacity_transition']['driver'].update(sha256='0'*64),'fixed source proof'),
   ('wrong_asset_manifest',lambda q:q['capacity_transition']['asset_manifest'].update(bytes=0),'fixed source proof'),
   ('wrong_helper_path',lambda q:q['capacity_transition']['helper'].update(path=str(repo/'other.py')),'fixed source proof')]
  for name,change,text in changes:
   bad=copy.deepcopy(lock);change(bad);refuse(self,name,lambda bad=bad:T.layout(bad,actual),text)
  for role in('cold','machine'):
   bad=copy.deepcopy(actual);bad[role]['outer_report']['path']=str(run/'REPORT.json')
   refuse(self,'wrong_'+role+'_outer',lambda bad=bad:T.layout(lock,bad),'both actual candidate')

 def test_05_all_original14_API_refusals_before_IO(self):
  f=fixture();E=MODULES['api'];A=MODULES['admission']
  rows=E.refusal_checks(A,f['request'],f['source_lock'],f['actual_lock'])
  self.assertEqual(len(rows),14);self.assertTrue(all(r['status']=='PASS_EXPECTED_REFUSAL'for r in rows))
  for r in rows:record('original_API_'+r['name'],'refusal')
  self.assertEqual(len(f['request']['cases']),112);self.assertEqual(sum(c['dtype']in('complex64','complex128')for c in f['request']['cases']),18)
  self.assertEqual(f['request']['cases'],json.loads((REPO/'tools/current_runtime/current110_api112/ORIGINAL_PLAN.json').read_bytes()))
  record('all112_ordered_API_cases_and18_complex_cases_complete')

 def test_06_original112_208_plan_bindings_and_refusals(self):
  C=MODULES['copy'];frozen=json.loads((META/'COPY_FIXED_FROZEN_INPUTS.json').read_bytes())
  for family,count in(('copy112',112),('fixed208',208)):
   row=frozen['original'][family.upper()+'_PLAN.json'];raw=(REPO/row['path']).read_bytes()
   current_object,current,relation=C.bind_plan(raw,Path('/fresh-capacity-original-'+family+'/owner'),family)
   self.assertEqual(json.loads(current)['cases'],json.loads(raw)['cases']);self.assertEqual(relation['population'],count)
   edit=relation['edits'][0];self.assertEqual(current.replace(edit['after_utf8'].encode(),edit['before_utf8'].encode(),1),raw)
   record('full_'+family+'_plan_forward_reverse_original_integers')
   for kind in('drop','duplicate'):
    bad=json.loads(raw)
    if kind=='drop':bad['cases'].pop()
    else:bad['cases'][1]['id']=bad['cases'][0]['id']
    refuse(self,family+'_'+kind,lambda bad=bad:C.bind_plan(enc(bad),Path('/fresh-elsewhere/owner'),family),'fixed ordered case')
  raw=(REPO/frozen['original']['COPY112_PLAN.json']['path']).read_bytes();bad=json.loads(raw);bad['raw_refusals_per_current_endpoint']=447
  refuse(self,'raw_refusal448_cannot_shrink',lambda:C.bind_plan(enc(bad),Path('/fresh-capacity/owner'),'copy112'),'448 exact raw refusals')

 def test_07_SGD_both_roles_and_independent_group_failures(self):
  S=MODULES['sgd'];expected=[('named','client14',56),('named','canonical-client14',56),('lifecycle','client14',26),('lifecycle','canonical-client14',26)]
  self.assertEqual(S.group_order(),expected);seen=[]
  def invoke(kind,role,count):
   seen.append((kind,role,count))
   if role=='client14':raise ValueError('explicit first-role test failure')
   return dict(kind=kind,role=role,total=count,status='PASS',native_processes=count)
  outcomes=list(S.all_groups(invoke));self.assertEqual(seen,expected)
  self.assertEqual([r['status']for r in outcomes],['FAIL','PASS','FAIL','PASS'])
  self.assertEqual(S.POLICY,dict(timeout_seconds=900,memory_max_bytes=4294967296,nice=19,cpu_quota=None))
  self.assertEqual(S.ORIGINAL,dict(qualifier_seconds=900,group_seconds=600,native_session_seconds=120,child_cleanup_seconds=10,new_cpu_limit=None,new_memory_limit=None,new_outer_timeout=None))
  case=dict(name='boundary-case');expected_value=dict(value=[1,2],metadata=dict(released=True))
  good=dict(case=case,status='PASS',matches_reference=True,native_obligations_valid=True,observation=expected_value)
  self.assertTrue(S.validate_named_case(case,good,expected_value))
  for key in('matches_reference','native_obligations_valid'):
   bad=copy.deepcopy(good);bad[key]=False
   refuse(self,'SGD_'+key,lambda bad=bad:S.validate_named_case(case,bad,expected_value),'success and object obligations')
  bad=copy.deepcopy(good);bad['observation']['value'][1]=3
  refuse(self,'SGD_full_observation',lambda:S.validate_named_case(case,bad,expected_value),'complete original')
  record('all4_original_SGD_groups_continue_after_first_role_failure')

 def test_08_SGD_private_source_request_boundary(self):
  B=MODULES['bridge'];f=fixture();run=Path(f['source_lock']['capacity_transition']['ci_root']);repo=Path(f['source_lock']['capacity_transition']['repository'])
  q=dict(schema=B.REQUEST_SCHEMA,source_lock=f['source_lock'],actual_lock=f['actual_lock'],candidate=str(run/'capacity-sgd-lifecycle/result/candidate110'),bridge=dict(path='/declared/bridge',bytes=0,sha256='0'*64),admission=dict(path=str(repo/'tools/current_runtime/current110_capacity_apps/CI_ADMISSION.py'),**B.ADMISSION_PIN))
  self.assertEqual(B.request(q),(Path(q['source_lock']['package']),Path(q['candidate'])))
  for name,change,text in[
   ('old_canonical_package',lambda x:x['source_lock'].update(package=str(repo/'runtime/current110')),'distinct complete'),
   ('overlap_source',lambda x:x.update(candidate=x['source_lock']['package']),'distinct complete'),
   ('old_admission_path',lambda x:x['admission'].update(path=str(repo/'tools/current_runtime/current110_api112/CI_ADMISSION.py')),'fixed current'),
   ('admission_digest',lambda x:x['admission'].update(sha256='0'*64),'fixed current'),
   ('different_source_index',lambda x:x['actual_lock']['source_index'].update(sha256='0'*64),'same actual source')]:
   bad=copy.deepcopy(q);change(bad);refuse(self,'SGD_request_'+name,lambda bad=bad:B.request(bad),text)
  record('explicit_SGD_private110_and_shared_current_endpoint_request')

 def test_09_outer_layout_and_all_original_budgets(self):
  D=MODULES['outer'];m=json.loads((META/'APPLICATION_ASSETS.json').read_bytes())
  with tempfile.TemporaryDirectory(prefix='capacity-app-boundary-')as td:
   root=Path(td)/'repo';root.mkdir();run=Path(td)/'heptatorch-current110-capacity-123-1';run.mkdir()
   for family in D.POLICIES:
    args=types.SimpleNamespace(stage='capacity-'+family,head='a'*40,run_id='123',run_attempt='1',job='capacity',repo=root,output=run/('capacity-'+family),unit='heptatorch-current110-capacity-'+family+'-123-1')
    actual=D.application_layout(args);self.assertEqual(actual,(family,root,run,args.output))
    argv,spec=D.application_command(family,m,root,run,args.output,args.head)
    self.assertEqual(argv[:4],[sys.executable,'-I','-S','-B']);self.assertEqual(argv[-2:],['--output',str(args.output/'result')])
    self.assertEqual(argv[argv.index('--package')+1],str(run/'capacity-prepare/result/package'))
    self.assertEqual(argv[argv.index('--native-report')+1],str(run/'capacity-native/result/REPORT.json'))
    self.assertEqual(argv[argv.index('--machine-report')+1],str(run/'capacity-machine/result/REPORT.json'))
    for key in D.POLICIES[family]:
     bad=copy.deepcopy(m);bad['families'][family][key]+=1
     refuse(self,family+'_policy_'+key,lambda bad=bad:D.application_command(family,bad,root,run,args.output,args.head),'exact original')
    for key,value in [('unit',args.unit+'-wrong'),('job','native'),('head','x'*40),('output',root/'capacity-api112')]:
     bad=copy.copy(args);setattr(bad,key,value)
     refuse(self,family+'_layout_'+key,lambda bad=bad:D.application_layout(bad),'workflow'if key in('job','head')else'same-run')
    args.output.mkdir()
    refuse(self,family+'_existing_output',lambda:D.application_layout(args),'fresh application output')
  record('exact_four_actual_service_layouts_commands_and_all_resource_rejections')

 def test_10_original_outer_process_and_result_bodies(self):
  D=MODULES['outer'];raw=(REPO/'tools/current_runtime/current110_capacity_apps_ci.py').read_bytes();r=json.loads((META/'ORIGINAL_OUTER_BLOCK_RELATION.json').read_bytes())
  self.assertEqual(pin(raw),{k:r['derived'][k]for k in('bytes','sha256')})
  source=(REPO/'tools/current_runtime/current110_capacity_ci.py').read_bytes()
  for name,value in r['original_functions'].items():
   b=value['whole_utf8'].encode();self.assertEqual(raw.count(b),1);self.assertEqual(source.count(b),1);self.assertEqual(pin(b),{k:value[k]for k in('bytes','sha256')})
  full=r['whole_original_application_validation']['whole_utf8'].encode();self.assertEqual(raw.count(full),1);self.assertEqual(source.count(full),1)
  old=r['original_resource_observer']['whole_utf8'];new=r['derived_resource_observer']['whole_utf8']
  new=new.replace('def observe_application_limits(','def observe_limits(',1).replace('capacity-(?:api112|copy112|fixed208|sgd-lifecycle)','(?:toolchain|native|source|machine|api112|copy112|fixed208|sgd-lifecycle|original3043-matching|original3043-canonical)',1)
  self.assertEqual(old,new)
  self.assertIn(b'pids == {os.getpid()} and not child_cgroups',raw)
  self.assertIn(b'complete stream EOF unavailable: cgroup descendants remain',raw)
  record('all_original_supervision_resource_and_complete_result_validation_blocks_byte_equal')

 def test_11_whole_workflow_inverse_independence_and_failure_artifact(self):
  relation=json.loads((META/'WORKFLOW_WHOLE_INVERSE.json').read_bytes());before,after=metadata_reverse(self,relation)
  self.assertEqual((REPO/'.github/workflows/current110-capacity.yml').read_bytes(),relation['before']['whole_utf8'].encode())
  self.assertEqual((REPO/'.github/workflows/current110-capacity-applications.yml').read_bytes(),relation['after']['whole_utf8'].encode())
  old=before['jobs']['capacity']['steps'];steps=after['jobs']['capacity']['steps'];self.assertEqual(len(old),20);self.assertEqual(len(steps),25)
  for stage in('source','toolchain','native','machine','capacity-semantics','capacity-prepare','capacity-native','capacity-machine','capacity-readback','capacity-controls'):
   self.assertEqual(next(s for s in old if s.get('id')==stage),next(s for s in steps if s.get('id')==stage))
  self.assertEqual(after['permissions'],{'contents':'read'});self.assertFalse(after['concurrency']['cancel-in-progress'])
  expected_if="${{ !cancelled() && steps.capacity-readback.outcome == 'success' && steps.capacity-application-controls.outcome == 'success' }}"
  for family,policy in MODULES['outer'].POLICIES.items():
   row=next(s for s in steps if s.get('id')=='capacity-'+family);self.assertEqual(row['if'],expected_if)
   self.assertIn('--property=MemoryMax='+str(policy['memory_max_bytes']),row['run'])
   self.assertIn('--property=RuntimeMaxSec='+str(policy['timeout_seconds'])+'s',row['run'])
   for text in('--property=Nice=19','--property=LimitCPU=infinity','--property=KillMode=control-group','--property=TimeoutStopSec=5s','--wait --pipe --collect','exit "$code"','--run-id "$GITHUB_RUN_ID"','--head "$GITHUB_SHA"'):self.assertIn(text,row['run'])
  self.assertEqual(next(s for s in steps if s.get('id')=='capacity-collection')['if'],'${{ always() }}')
  upload=next(s for s in steps if s.get('uses','').startswith('actions/upload-artifact@'))
  self.assertEqual(upload['if'],'${{ always() }}');self.assertEqual(upload['with']['path'],'${{ env.CURRENT110_CI_ROOT }}');self.assertTrue(upload['with']['include-hidden-files'])
  for s in steps:
   if 'run'in s:subprocess.run(['/usr/bin/bash','-n'],input=s['run'].encode(),check=True)
  record('old20_step_workflow_kept_and_all4_application_stages_independent_with_always_complete_artifact')

 def test_12_collector_all13_services_and_partial_failure_custody(self):
  C=MODULES['collector'];r=json.loads((META/'COLLECTOR_WHOLE_RELATION.json').read_bytes());old=r['before']['whole_utf8'].encode();new=r['after']['whole_utf8'].encode()
  self.assertEqual((REPO/'tools/current_runtime/current110_capacity_apps_collect.py').read_bytes(),new);self.assertEqual(defs(old),defs(new))
  e=r['edits'][0];a=e['removed'].encode();b=e['inserted'].encode();at=e['offset'];self.assertEqual(old[at:at+len(a)],a);self.assertEqual(old[:at]+b+old[at+len(a):],new);self.assertEqual(new[:at]+a+new[at+len(b):],old)
  self.assertEqual(C.STAGES,('source','toolchain','native','machine','capacity-semantics','capacity-prepare','capacity-native','capacity-machine','capacity-readback','capacity-api112','capacity-copy112','capacity-fixed208','capacity-sgd-lifecycle'))
  with tempfile.TemporaryDirectory(prefix='capacity-artifact-failure-')as td:
   root=Path(td);p=root/'capacity-api112';p.mkdir();(p/'child.stdout').write_bytes(b'partial output\n');(p/'child.stderr').write_bytes(b'actual failure\n')
   (p/'REPORT.json').write_bytes(enc(dict(status='FAIL',error='retained test failure',head='f'*40,unsafe_ns=9007199254740993)))
   data=C.inventory(root);self.assertEqual(data['file_count'],3);self.assertTrue(data['all_files_complete_EOF'])
   stages=C.stage_records(root,data);self.assertEqual(len(stages),13)
   self.assertEqual(next(r for r in stages if r['stage']=='capacity-api112')['recorded_status'],'FAIL')
   self.assertEqual(next(r for r in stages if r['stage']=='capacity-fixed208')['recorded_status'],'NO_FINAL_REPORT_PARTIAL_OR_NOT_STARTED')
   (p/'alias').symlink_to(p/'child.stdout')
   refuse(self,'collector_symlink_refusal',lambda:C.inventory(root),'symlink')
  record('all13_services_partial_failure_missing_final_and_original_bytes_retained')

 def test_13_exact_generated_named_worker_capacity_bridge(self):
  import builtins
  S=MODULES['sgd'];B=MODULES['bridge'];f=fixture()
  direct=json.loads((META/'SGD_WORKER_BRIDGE_REPAIR.json').read_bytes())
  old_worker,new_worker=source_reverse(self,direct)
  worker_path=REPO/'tools/current_runtime/current110_capacity_apps/SGD_RUN.py'
  bridge_path=REPO/'tools/current_runtime/current110_capacity_apps/CI_BRIDGE.py'
  self.assertEqual(worker_path.read_bytes(),new_worker)
  invraw=(worker_path.parent/'SGD_RUN_WHOLE_INVERSE.json').read_bytes()
  inverse=json.loads(invraw);original=inverse['before']['whole_utf8'].encode()
  self.assertEqual(S.whole_inverse(inverse,original,new_worker)['edits'],4)
  self.assertEqual(S.FIXED['worker'],pin(new_worker));self.assertEqual(S.FIXED['inverse'],pin(invraw))
  self.assertEqual(defs(old_worker).keys(),defs(new_worker).keys())
  self.assertEqual([n for n in defs(old_worker)if defs(old_worker)[n]!=defs(new_worker)[n]],['ci_build'])
  for i in range(4):
   bad=copy.deepcopy(inverse);bad['steps'][i]['inserted']+='\n'
   refuse(self,'named_worker_inverse_mutation_'+str(i),lambda bad=bad:S.whole_inverse(bad,original,new_worker),'whole forward source identity')
  record('actual_named_worker_four_complete_inverse_steps_and_unchanged_case_bodies')
  root=Path(f['source_lock']['capacity_transition']['ci_root'])
  repo=Path(f['source_lock']['capacity_transition']['repository'])
  q=dict(schema=B.REQUEST_SCHEMA,source_lock=f['source_lock'],actual_lock=f['actual_lock'],candidate=str(root/'capacity-sgd-lifecycle/result/candidate110'),bridge=dict(path=str(bridge_path),**pin(bridge_path.read_bytes())),admission=dict(path=str(repo/'tools/current_runtime/current110_capacity_apps/CI_ADMISSION.py'),**B.ADMISSION_PIN))
  marker=object();arrivals=[];compiled=[]
  with tempfile.TemporaryDirectory(prefix='capacity-named-worker-regression-')as td:
   temporary=Path(td);sequence=[0]
   badbridge=temporary/'changed-bridge.py';badbridge.write_bytes(bridge_path.read_bytes()+b'\n')
   def invoke(raw,request_value=None,args_change=None,frozen_change=None,call_change=None):
    sequence[0]+=1;request_value=copy.deepcopy(q if request_value is None else request_value)
    request_path=temporary/('request-'+str(sequence[0])+'.json');request_raw=enc(request_value);request_path.write_bytes(request_raw)
    actual=request_value['actual_lock']
    args=types.SimpleNamespace(ci_bridge=bridge_path,ci_request=request_path,ci_request_sha256=pin(request_raw)['sha256'],source_index_sha256=actual['source_index']['sha256'],expected_sha256=actual['native']['sha256'],role='client14')
    frozen=dict(limits=copy.deepcopy(request_value['source_lock']['limits']),roles=['client14','canonical-client14'])
    call=dict(candidate=Path(request_value['candidate']),index=Path(actual['source_index']['path']),binary=Path(actual['native']['path']),build=Path(actual['build']['path']))
    if args_change:args_change(args)
    if frozen_change:frozen_change(frozen)
    if call_change:call_change(call)
    m=types.ModuleType('exact_named_worker_regression');m.__file__=str(worker_path)
    builtins.exec(compile(raw,str(worker_path),'exec',dont_inherit=True,optimize=0),m.__dict__)
    def execute_exact_bridge(code,scope):
     self.assertEqual(code.co_filename,str(bridge_path.resolve()))
     builtins.exec(code,scope);compiled.append(code.co_filename)
     # This explicit local seam starts after all original bind_native argument
     # guards. It does not execute or claim endpoint/native/model qualification.
     def terminal_custody_seam(value):
      self.assertEqual(value,request_value);arrivals.append(copy.deepcopy(value));return marker
     scope['custody']=terminal_custody_seam
    m.exec=execute_exact_bridge
    return m.ci_build(args,call['candidate'],call['index'],call['binary'],call['build'],frozen)
   refuse(self,'actual_old_worker_reproduces_exact_capacity_bridge_failure',lambda:invoke(old_worker),'whole fixed current CI custody bridge')
   self.assertEqual(arrivals,[]);self.assertEqual(compiled,[])
   for role in('client14','canonical-client14'):
    self.assertIs(invoke(new_worker,args_change=lambda a,role=role:setattr(a,'role',role)),marker)
    record('exact_repaired_worker_'+role+'_reaches_explicit_terminal_custody_seam')
   self.assertEqual(len(arrivals),2)
   for field in('ci_bridge','ci_request','ci_request_sha256'):
    refuse(self,'named_worker_missing_'+field,lambda field=field:invoke(new_worker,args_change=lambda a:setattr(a,field,None)),'complete current CI custody declaration')
   refuse(self,'named_worker_bridge_one_byte_changed',lambda:invoke(new_worker,args_change=lambda a:setattr(a,'ci_bridge',badbridge)),'whole fixed current CI custody bridge')
   refuse(self,'named_worker_request_digest_changed',lambda:invoke(new_worker,args_change=lambda a:setattr(a,'ci_request_sha256','0'*64)),'exact complete current CI worker request')
   changes=[('schema',lambda x:x.update(schema='unbound'),'actual CI SGD/lifecycle request schema'),
    ('extra_request_key',lambda x:x.update(extra=True),'closed actual SGD/lifecycle endpoint'),
    ('overlapping_candidate',lambda x:x.update(candidate=x['source_lock']['package']),'distinct complete current source copy'),
    ('admission_digest',lambda x:x['admission'].update(sha256='0'*64),'fixed current complete65/machine64 admission'),
    ('source_identity',lambda x:x['actual_lock']['source_index'].update(sha256='0'*64),'same actual source authority')]
   for name,change,message in changes:
    bad=copy.deepcopy(q);change(bad)
    refuse(self,'named_worker_'+name,lambda bad=bad:invoke(new_worker,request_value=bad),message)
   for field in('candidate','index','binary','build'):
    refuse(self,'named_worker_wrong_'+field,lambda field=field:invoke(new_worker,call_change=lambda x:x.update({field:Path('/wrong/'+field)})),'actual whole CI image and source arguments')
   for field in('source_index_sha256','expected_sha256'):
    refuse(self,'named_worker_wrong_'+field,lambda field=field:invoke(new_worker,args_change=lambda a:setattr(a,field,'0'*64)),'actual whole CI image and source arguments')
   refuse(self,'named_worker_one_role_omitted',lambda:invoke(new_worker,frozen_change=lambda x:x.update(roles=['client14'])),'unchanged original14 and both client roles')
   refuse(self,'named_worker_limit_omitted',lambda:invoke(new_worker,frozen_change=lambda x:x['limits'].pop(next(iter(x['limits'])))),'unchanged original14 and both client roles')
   self.assertEqual(len(arrivals),2)
  record('exact_original_bind_native_guards_run_without_native_or_endpoint_qualification')



def main():
 global REPO,META,MODULES
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--repo',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 REPO=a.repo.resolve();META=REPO/'tests/current110_capacity_apps'
 paths={'outer':'tools/current_runtime/current110_capacity_apps_ci.py','collector':'tools/current_runtime/current110_capacity_apps_collect.py','api':'tools/current_runtime/current110_capacity_api112.py','copy':'tools/current_runtime/current110_capacity_copy_fixed.py','sgd':'tools/current_runtime/current110_capacity_sgd_lifecycle.py','admission':'tools/current_runtime/current110_capacity_apps/CI_ADMISSION.py','transition':'tools/current_runtime/current110_capacity_apps/TRANSITION.py','bridge':'tools/current_runtime/current110_capacity_apps/CI_BRIDGE.py'}
 MODULES={k:load('capacity_application_test_'+k,REPO/v)for k,v in paths.items()}
 start=time.monotonic();suite=unittest.defaultTestLoader.loadTestsFromTestCase(Applications)
 result=unittest.TextTestRunner(verbosity=2).run(suite)
 report=dict(schema='heptatorch.capacity-applications.local-boundaries.v2',status='PASS'if result.wasSuccessful()else'FAIL',groups=result.testsRun,failures=len(result.failures),errors=len(result.errors),checks=CHECKS,elapsed_seconds=time.monotonic()-start,native_executed=False,systemd_executed=False,CI_application_result=None,scope='pure declarations, exact original code relations, genuine prior-CI fixture, local FS custody')
 a.output.parent.mkdir(parents=True,exist_ok=True)
 with a.output.open('xb')as f:f.write(enc(report))
 print(json.dumps({k:report[k]for k in('status','groups','failures','errors','elapsed_seconds','native_executed','systemd_executed')},sort_keys=True))
 return 0 if result.wasSuccessful()else 1

if __name__=='__main__':raise SystemExit(main())

