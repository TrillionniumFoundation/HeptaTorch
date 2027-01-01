#!/usr/bin/env python3
"""Derive fixed42 native controls only; never executes HIA, Torch, VM, compiler or linker."""
import ast,hashlib,json,os,resource,signal,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parent
FAILED502='b9842e903c33b11ee2b4fc15c51e087de2d17a0bd9727449939083d383ff27e1'
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):
 return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def block(source,name):
 node=next(n for n in ast.parse(source).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))and n.name==name)
 return ''.join(source.splitlines(keepends=True)[node.lineno-1:node.end_lineno])
def deny(event,args):
 if event in('subprocess.Popen','os.fork','os.forkpty','os.posix_spawn','os.exec','os.system','socket.connect','socket.__new__'):raise RuntimeError('source-only construction forbids execution/network '+event)
REFERENCE_FUNCTIONS="def normalize_materialized_spec(index, row):\n    source = row['case']\n    return dict(case=index, name=row['name'], original_case=row['original_case'],\n                dtype=source['dtype'], rank=len(source['shape']), shape=source['shape'],\n                parameter=source['parameter'], gradient=source['gradient'])\n\ndef expected_from_materialized(spec, row):\n    # These are recorded Torch outputs, copied without numerical recomputation.\n    stages = row['stages']\n    parameter = dict(stages['parameter_before'])\n    need(parameter['requires_grad'] is False and parameter['is_leaf'] is True,\n         'fixed source snapshot precedes actual Parameter construction')\n    parameter['requires_grad'] = True\n    gradient = dict(stages['gradient_before'])\n    initial = dict(parameter=parameter, gradient=gradient)\n    observation = dict(label='decay-maximize-first',\n        before=dict(parameter=parameter, gradient=gradient, momentum=None),\n        parameter=stages['optimizer_parameter'], gradient=stages['gradient_after'],\n        momentum=stages['optimizer_momentum'], exception=None,\n        grad_object_preserved=True, same_buffer_object=None,\n        optimizer_state_keys=['momentum_buffer'])\n    return dict(case=spec['case'], spec=spec, initial=initial,\n                assignment=dict(parameter=parameter, gradient=gradient, same_grad_object=True),\n                observations=[observation])\n\ndef check_reference(plan, reference):\n    need(reference.get('status') == 'PASS_ACTUAL_FIXED_TORCH_ALL42_ORDINARY_MATERIALIZED_INTERMEDIATES_ONLY',\n         'complete actual fixed42 materialized reference')\n    need(reference.get('Torch_executed') is True and reference.get('HIA_VM_executed') is False\n         and reference.get('native_HIA_executed') is False, 'original actual42 provenance')\n    provenance = reference['reference']\n    need(provenance['torch'] == '2.15.0+cpu'\n         and provenance['git'] == 'd0f2af8b66b20da4baa50644c0cd3f887a2eae2e'\n         and provenance['capability'] == 'AVX2' and provenance['threads'] == 1\n         and provenance['interop_threads'] == 1, 'whole fixed42 actual runtime')\n    need(plan['schema'] == 'heptatorch.native-lowprecision-materialized42.predeclared.v1'\n         and plan['source_reference'] == dict(bytes=1216630,\n         sha256='d5af9007359051d855e4299020e1d14bb36820387bde1e395c13097ce8f03503',\n         git_blob_sha='1b3261ecdabd960fcd0c66e92b995a57d27f026e'),\n         'complete original42 source authority')\n    need(len(plan['cases']) == len(reference['cases']) == 42\n         and len({row['name'] for row in reference['cases']}) == 42, 'all42 unique ordered cases')\n    need(set(plan['configs']) == {'decay-maximize-first'} and LABELS == ('decay-maximize-first',)\n         and GROUPS == (('decay-maximize-first',),), 'one fixed first-step state per42 case')\n    config = options(plan['configs'], 'decay-maximize-first')\n    need(config['maximize'] is True and config['nesterov'] is False\n         and config['weight_decay'] != 0 and config['momentum'] != 0 and config['dampening'] == 0,\n         'same ordinary first-step decay/maximize configuration')\n    all_fields = set(FIELDS) | {'storage_words'}\n    labels = {'parameter_before','gradient_before','negative','decay','cloned',\n              'optimizer_parameter','optimizer_momentum','gradient_after'}\n    for index, (spec, row) in enumerate(zip(plan['cases'], reference['cases'])):\n        need(type(spec['case']) is int and spec['case'] == index\n             and strict_equal(spec, normalize_materialized_spec(index, row)),\n             'full typed original42 case correspondence')\n        need(row['status'] == 'PASS_ACTUAL_FIXED_TORCH_MATERIALIZED_INTERMEDIATES_ONLY',\n             'every fixed42 actual case complete')\n        need(set(row['stages']) == labels, 'all eight original reference snapshots retained')\n        need(spec['dtype'] in (5,6) and type(spec['dtype']) is int and spec['rank'] == 2\n             and len(spec['shape']) == 2 and spec['shape'][0] == 2\n             and all(type(n) is int and n > 0 for n in spec['shape']),\n             'fixed ordinary two-row lowp shape')\n        count = spec['shape'][0] * spec['shape'][1]\n        for role in ('parameter','gradient'):\n            body = spec[role]\n            need(len(body['strides']) == 2 and all(type(s) is int and 0 <= s < (1<<63)\n                 for s in body['strides']) and type(body['storage_bits']) is list\n                 and all(type(x) is int and 0 <= x < 65536 for x in body['storage_bits']),\n                 'whole exact positive-or-zero signed-stride valid fixture')\n            actual_logical = [body['storage_bits'][i*body['strides'][0]+j*body['strides'][1]]\n                              for i in range(2) for j in range(spec['shape'][1])]\n            need(strict_equal(actual_logical,body['logical_bits']),\n                 'all declared physical-to-logical input words')\n        for label, value in row['stages'].items():\n            need(set(value) == all_fields, 'complete twelve original tensor fields')\n            need(type(value['dtype']) is int and value['dtype'] == spec['dtype']\n                 and type(value['rank']) is int and value['rank'] == 2\n                 and strict_equal(value['shape'], spec['shape'])\n                 and type(value['count']) is int and value['count'] == count,\n                 'full original stage dtype and shape')\n            need(type(value['strides']) is list and len(value['strides']) == 2\n                 and all(type(x) is int and 0 <= x < (1<<63) for x in value['strides'])\n                 and type(value['version']) is int and value['version'] >= 0\n                 and type(value['storage_offset']) is int and value['storage_offset'] == 0\n                 and type(value['storage_nbytes']) is int and value['storage_nbytes'] >= 0\n                 and value['storage_nbytes'] % 2 == 0\n                 and type(value['is_leaf']) is bool and type(value['requires_grad']) is bool,\n                 'original metadata scalar types')\n            need(type(value['logical_bits']) is list and len(value['logical_bits']) == count\n                 and type(value['storage_words']) is list\n                 and len(value['storage_words']) * 2 == value['storage_nbytes']\n                 and all(type(x) is int and 0 <= x < 65536 for x in value['logical_bits']+value['storage_words']),\n                 'all original word fields and exact physical extent')\n        stages = row['stages']\n        for role in ('parameter','gradient'):\n            before = stages[role+'_before']\n            need(strict_equal(before['strides'], spec[role]['strides'])\n                 and strict_equal(before['logical_bits'], spec[role]['logical_bits'])\n                 and strict_equal(before['storage_words'], spec[role]['storage_bits']),\n                 'all original raw input fields')\n        need(strict_equal(stages['gradient_before'], stages['gradient_after'])\n             and strict_equal(stages['cloned'], stages['optimizer_momentum']),\n             'actual original gradient preservation and clone/momentum relation')\n        expected = expected_from_materialized(spec, row)\n        need(expected['observations'][0]['parameter']['requires_grad'] is True\n             and expected['initial']['parameter']['requires_grad'] is True\n             and expected['initial']['gradient']['requires_grad'] is False\n             and expected['observations'][0]['momentum']['requires_grad'] is False,\n             'explicit Parameter wrapper requires-grad field only')\n        if index < 2:\n            need(row['original_case'] == (9,19)[index]\n                 and row['all_original_reference_fields_equal'] is True,\n                 'two original overlap-tail cases are first and exact')\n        else:\n            need(row['original_case'] is None, 'forty new fixed layout boundary cases')\n    return True\n\n"
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(30,30));resource.setrlimit(resource.RLIMIT_AS,(1073741824,1073741824));signal.alarm(60);sys.addaudithook(deny)
 start,cpu=time.monotonic(),time.process_time();out=ROOT/'prepared-v1';out.mkdir(exist_ok=False)
 pins=json.loads((ROOT/'INPUT_RESTORATION.json').read_bytes());raws={}
 for row in pins:
  p=ROOT/'inputs'/row['name'];b=p.read_bytes();need(pin(b)=={k:row[k]for k in('bytes','sha256','git_blob_sha')},'full fixed input');raws[row['name']]=b
 parent=raws['ORIGINAL_WORKER20.v4.py'].decode();outer0=raws['ORIGINAL_OUTER20.v3.py'].decode();maker0=raws['ORIGINAL_PREPARE20.v4.py'].decode()
 ref=json.loads(raws['MATERIALIZED42_REPORT.json']);plan0=json.loads(raws['ORIGINAL_CASES20.json']);materialized_plan=json.loads(raws['MATERIALIZED42_PLAN.json'])
 need(materialized_plan['config_label']=='decay-maximize-first'and len(ref['cases'])==42,'fixed42 first-step population')
 normal=[]
 for i,row in enumerate(ref['cases']):
  s=row['case'];normal.append(dict(case=i,name=row['name'],original_case=row['original_case'],dtype=s['dtype'],rank=len(s['shape']),shape=s['shape'],parameter=s['parameter'],gradient=s['gradient']))
 words=plan0['configs']['decay-maximize-first']
 plan=dict(schema='heptatorch.native-lowprecision-materialized42.predeclared.v1',source_reference=pin(raws['MATERIALIZED42_REPORT.json']),source_materialized_plan=pin(raws['MATERIALIZED42_PLAN.json']),source_original20_cases=pin(raws['ORIGINAL_CASES20.json']),cases=normal,configs={'decay-maximize-first':words},scope='Forty-two first-step outputs only; all recorded intermediate stages stay fixed reference evidence, without a new intermediate native observation.')
 planraw=enc(plan);(out/'PREDECLARED42.json').write_bytes(planraw)
 files=[];relations=[]
 def derive(name,before,edits):
  after=before;steps=[]
  for old,new,label in edits:
   need(old!=new and after.count(old)==1,'unique exact source edit '+label)
   after=after.replace(old,new);steps.append(dict(label=label,before=old,after=new))
  restored=after
  for row in reversed(steps):
   need(restored.count(row['after'])==1,'unique inverse '+row['label']);restored=restored.replace(row['after'],row['before'])
  need(restored==before,'whole source reverse '+name);ast.parse(after)
  b=after.encode();(out/name).write_bytes(b);need((out/name).read_bytes()==b,'full source result readback')
  relations.append(dict(name=name,before=pin(before.encode()),after=pin(b),complete_before_source=before,complete_after_source=after,edits=steps,whole_forward_and_reverse=True))
  files.append(dict(name=name,content=pin(b)));return after
 forbidden="'7db415a81adcaf5d820bbfefc98a762eedddd3983ac80194672cbfad9c6b364a')"
 stronger="'7db415a81adcaf5d820bbfefc98a762eedddd3983ac80194672cbfad9c6b364a',\n    '"+FAILED502+"')"
 worker20=derive('CHECK_NATIVE_SGD20.v5.py',parent,[(forbidden,stronger,'explicitly reject known-failed source502 image')])
 maker20=derive('PREPARE_NATIVE_SGD20_REQUEST.v5.py',maker0,[("WORKER=(43414,'525684b77398155608d1d9789e6c0ad686efb02f7cc638f84266c717d4326ed4')","WORKER=("+str(len(worker20.encode()))+","+repr(pin(worker20.encode())['sha256'])+")",'propagate strengthened20 worker pin')])
 ref_functions=REFERENCE_FUNCTIONS
 ref_functions=ref_functions.replace("    config = options(plan['configs'], 'decay-maximize-first')","    need(strict_equal(plan['configs']['decay-maximize-first'], list(EXPECTED_CONFIG_WORDS)), 'all six exact original u64 config words')\n    config = options(plan['configs'], 'decay-maximize-first')")
 label_old=worker20[worker20.index('LABELS = ('):worker20.index('ORIGINAL14 = ')]
 label_new="LABELS = ('decay-maximize-first',)\nGROUPS = (('decay-maximize-first',),)\nEXPECTED_CONFIG_WORDS = "+repr(tuple(words))+"\n"
 def mutate_function(source,name,replacements):
  value=block(source,name)
  for old,new,count in replacements:
   need(value.count(old)==count,'exact function subedit '+name+' '+old[:60]);value=value.replace(old,new)
  return value
 audit=mutate_function(worker20,'audit_sgd_trace',[
  ("len(sgd_rows) == len(expected) == 6, 'six actual numerical version5 commands per case'","len(sgd_rows) == len(expected) == 1, 'one actual numerical version5 command per fixed42 case'",1),
  ("    undefined = observation_rows[0]\n    need(undefined['label'] == 'undefined-gradient' and\n         not any(undefined['frame_before_step'] < x['frame'] <= undefined['frame_after_step']\n                 for x in sgd_rows), 'undefined gradient does not execute a numerical SGD command')","    need(len(observation_rows) == 1 and observation_rows[0]['label'] == 'decay-maximize-first',\n         'fixed42 observes only the actual first decay/maximize step')",1),
  ("len(audits) == 15, 'four initial, four assigned and seven post-step public Owner audits'","len(audits) == 3, 'one initial, one assigned and one post-step public Owner audit'",1)])
 run=mutate_function(worker20,'run_case',[
  ("'four disjoint live tensor pairs'","'fresh distinct live parameter and gradient pair'",1),
  ("len(row['groups']) == 4,\n             'complete seven states in four fresh groups'","len(row['groups']) == 1,\n             'complete one fixed first-step state in one fresh group'",1),
  ("PASS_NATIVE_LOWP_ALL_SEVEN_FIXED_TORCH_STATES","PASS_NATIVE_LOWP_MATERIALIZED_FIRST_STEP",1)])
 main42=mutate_function(worker20,'main',[
  ("'original complete20 120-second native cohort bound'","'original120-second bound for the complete new42 native cohort'",1),
  ("heptatorch.lowprecision-client.native-SGD20x7.v1","heptatorch.lowprecision-client.native-materialized42.v1",1),
  ("coverage=dict(cases=20,\n                              states_per_case=7, total_states=140, fresh_groups_per_case=4)","coverage=dict(cases=42,\n                              states_per_case=1, total_states=42, fresh_groups_per_case=1)",1),
  ("for spec, expected in zip(plan['cases'], reference['cases']):\n            guard(deadline)","for spec, materialized in zip(plan['cases'], reference['cases']):\n            guard(deadline)\n            expected = expected_from_materialized(spec, materialized)",1),
  ("PASS_NATIVE_LOWP_ALL_SEVEN_FIXED_TORCH_STATES","PASS_NATIVE_LOWP_MATERIALIZED_FIRST_STEP",1),
  ("report['completed_cases'] == report['passed_cases'] == 20 and\n             report['completed_states'] == 140 and report['actual_version5_commands'] == 120\n             and report['public53_successes'] == 300, 'all original20 and140 states with full native wire joins'","report['completed_cases'] == report['passed_cases'] == 42 and\n             report['completed_states'] == 42 and report['actual_version5_commands'] == 42\n             and report['public53_successes'] == 126, 'all fixed42 first steps and complete native wire joins'",1),
  ("PASS_ACTUAL_NATIVE_LOWP_SGD20_ALL140_FIXED_TORCH_STATES","PASS_ACTUAL_NATIVE_LOWP_MATERIALIZED42_FIRST_STEP_FIXED_TORCH",2)])
 edits=[
  ('"""Actual native low-precision SGD: fixed 20 cases, all seven Torch states each."""','"""Actual native lowp SGD: fixed42 first steps, retaining all original process and wire gates."""','exact independent42 scope'),
  ("CASES = (60041, '6df8c0547cedd5eaa084c1fc18fc61c8a8d2fe7ddbc4d107a43c6b811230707d')","CASES = "+repr((len(planraw),pin(planraw)['sha256'])),'exact prepared42 case bytes'),
  ("REFERENCE = (1396372, '7aa3c2caf8d010e6d2a8288f8f7811cd330cf2c2e78c187d793fd8af7f1b296a')","REFERENCE = "+repr((len(raws['MATERIALIZED42_REPORT.json']),pin(raws['MATERIALIZED42_REPORT.json'])['sha256'])),'actual original42 reference bytes'),
  (label_old,label_new,'one first-step label and exact six original config words'),
  (block(worker20,'check_reference'),ref_functions.rstrip(),'full fixed42 reference and structural-only expected snapshot mapping'),
  (block(worker20,'audit_sgd_trace'),audit,'one command and three Owner audits with full original wire predicates'),
  (block(worker20,'run_case'),run,'one fresh group with same actual input construction and step'),
  ("heptatorch.native-lowprecision-public20.image-binding.v1","heptatorch.native-lowprecision-materialized42.image-binding.v1",'new42 explicit image binding schema'),
  (block(worker20,'main'),main42,'new42 complete population under unchanged original90/120/2GiB')]
 worker42=derive('CHECK_NATIVE_MATERIALIZED42.v1.py',worker20,edits)
 omain=mutate_function(outer0,'main',[
  ('heptatorch.native-lowprecision-public20.request.v1','heptatorch.native-lowprecision-materialized42.request.v1',1),
  ("dict(cases=20, states_per_case=7, states=140,\n                                   fresh_groups_per_case=4), 'single complete original cohort'","dict(cases=42, states_per_case=1, states=42,\n                                   fresh_groups_per_case=1), 'single complete fixed42 cohort'",1),
  ('complete140_worker_pass','complete42_worker_pass',3),
  ('PASS_ACTUAL_NATIVE_LOWP_SGD20_ALL140_FIXED_TORCH_STATES','PASS_ACTUAL_NATIVE_LOWP_MATERIALIZED42_FIRST_STEP_FIXED_TORCH',1),
  ("worker_report.get('completed_cases') == worker_report.get('passed_cases') == 20","worker_report.get('completed_cases') == worker_report.get('passed_cases') == 42",1),
  ("worker_report.get('completed_states') == 140","worker_report.get('completed_states') == 42",1),
  ("worker_report.get('actual_version5_commands') == 120","worker_report.get('actual_version5_commands') == 42",1),
  ("worker_report.get('public53_successes') == 300","worker_report.get('public53_successes') == 126",1),
  ('PASS_NATIVE_LOWP_SGD20_COMPLETE140_AND_TERMINAL','PASS_NATIVE_LOWP_MATERIALIZED42_AND_TERMINAL',2)])
 outer42=derive('RUN_NATIVE_MATERIALIZED42_ONCE.v1.py',outer0,[
  ('"""One bounded native SGD20 cohort; true pipe EOF and all owned descendants, no retry."""','"""One bounded native42 cohort; unchanged actual EOF, all-owned-descendant and no-retry gates."""','new42 scope'),
  (block(outer0,'main'),omain,'new42 complete report population under original90CPU/150outer')])
 m42=maker0
 medits=[
  ('"""Prepare one native lowp20 request only after exact new64+link readback; never executes it."""','"""Prepare fixed42 first steps after exact new64+link readback; never executes them."""','fixed42 preparation only'),
  ("WORKER=(43414,'525684b77398155608d1d9789e6c0ad686efb02f7cc638f84266c717d4326ed4')","WORKER=("+str(len(worker42.encode()))+","+repr(pin(worker42.encode())['sha256'])+")",'exact42 worker pin'),
  ("OUTER=(15380,'e04731824c994568dd31ed43c391416d5411ad07bd2f7e0ac19c5c005a5f12c4')","OUTER=("+str(len(outer42.encode()))+","+repr(pin(outer42.encode())['sha256'])+")",'exact42 outer pin'),
  ('heptatorch.native-lowprecision-public20.image-binding.v1','heptatorch.native-lowprecision-materialized42.image-binding.v1','exact42 image binding schema'),
  ('heptatorch.native-lowprecision-public20.request.v1','heptatorch.native-lowprecision-materialized42.request.v1','exact42 request schema'),
  ('cohort=dict(cases=20,states_per_case=7,states=140,fresh_groups_per_case=4)','cohort=dict(cases=42,states_per_case=1,states=42,fresh_groups_per_case=1)','complete42 first-step population'),
  ("report.update(status='PASS_PREPARED_NEW_NATIVE20_REQUEST_ONLY'","report.update(status='PASS_PREPARED_NEW_NATIVE42_REQUEST_ONLY'",'new42 preparation report'),
  ("return int(report['status']!='PASS_PREPARED_NEW_NATIVE20_REQUEST_ONLY')","return int(report['status']!='PASS_PREPARED_NEW_NATIVE42_REQUEST_ONLY')",'new42 preparation exit predicate')]
 maker42=derive('PREPARE_NATIVE_MATERIALIZED42_REQUEST.v1.py',maker0,medits)
 (out/'RUN_NATIVE_SGD20_ONCE.v3.py').write_bytes(raws['ORIGINAL_OUTER20.v3.py'])
 files.append(dict(name='RUN_NATIVE_SGD20_ONCE.v3.py',content=pin(raws['ORIGINAL_OUTER20.v3.py']),unchanged_original=True))
 import importlib.util
 def module(path,name):
  s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
 W=module(out/'CHECK_NATIVE_MATERIALIZED42.v1.py','readonly_fixed42_control')
 need(W.check_reference(plan,ref) is True,'actual complete fixed42 source-only reference gate')
 W0=module(ROOT/'inputs/ORIGINAL_WORKER20.v4.py','readonly_original20_control')
 need(W.strict_equal(W.ORIGINAL14,W0.ORIGINAL14),'all original14 exact typed values')
 names=lambda s:{n.name for n in ast.parse(s).body if isinstance(n,ast.FunctionDef)}
 changed={'check_reference','audit_sgd_trace','run_case','validate_image_binding','main'}
 unchanged=sorted(names(worker20)-changed)
 for name in unchanged:need(block(worker20,name)==block(worker42,name),'whole unchanged original worker function '+name)
 need(names(worker42)==names(worker20)|{'normalize_materialized_spec','expected_from_materialized'},'only two reference structural helpers added')
 for name in names(outer0)-{'main'}:need(block(outer0,name)==block(outer42,name),'whole original outer protocol function '+name)
 for name in names(maker0)-{'verify_native','main'}:need(block(maker0,name)==block(maker42,name),'whole original preparation helper '+name)
 for name,raw in raws.items():need((ROOT/'inputs'/name).read_bytes()==raw,'whole fixed input after')
 proof=dict(schema='heptatorch.native-materialized42.complete-controls-inverse.v1',status='PASS_SOURCE_ONLY',input_bindings=pins,derived_plan=pin(planraw),complete_forward_and_reverse=relations,original_worker_functions_unchanged=unchanged,original_outer_protocol_unchanged=True,original14_limits=W.ORIGINAL14,known_failed502_image_explicitly_rejected=True,all42_reference_gate_executed=True,case_ids=list(range(42)),snapshot_roles_per_case=['parameter_before','gradient_before','optimizer_parameter','optimizer_momentum','gradient_after'],only_reference_wrapper_flag_change='parameter_before.requires_grad false -> true because native run constructs its actual Parameter before snapshot; all other recorded words and metadata remain exact.',new_native_executed=False,Torch_executed=False,VM_executed=False,request_generated=False,image_unbound=True,limits=dict(CPU_seconds=30,wall_seconds=60,AS_bytes=1073741824))
 pr=enc(proof);(out/'COMPLETE_CONTROL_SOURCE_RELATION.json').write_bytes(pr)
 report=dict(status='PASS_PREPARED42_CONTROLS_WITH_FULL_INVERSES_ONLY',source=pin(Path(__file__).read_bytes()),files=files,plan=pin(planraw),complete_relation=pin(pr),reference=pin(raws['MATERIALIZED42_REPORT.json']),native_executed=False,Torch_executed=False,VM_executed=False,request_generated=False,whole_input_after_equal=True,CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,limits=proof['limits'])
 need(report['CPU_seconds']<=30 and report['wall_seconds']<=60,'original construction-only bound')
 (out/'REPORT.json').write_bytes(enc(report));print(json.dumps(report,sort_keys=True));return 0
if __name__=='__main__':raise SystemExit(main())
