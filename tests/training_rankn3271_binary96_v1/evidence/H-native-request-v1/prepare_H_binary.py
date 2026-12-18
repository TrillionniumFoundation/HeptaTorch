#!/usr/bin/env python3
import hashlib,json,pathlib
W=pathlib.Path(__file__).resolve().parent;R=W/'repository'
P=R/'tests/training_rankn3271_binary96_v1'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def dump(v):return json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n'
def put(p,b):
 if isinstance(b,str):b=b.encode()
 p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():assert p.read_bytes()==b,str(p)
 else:
  with p.open('xb') as f:f.write(b)
 return pin(b)
old=pathlib.Path('/tmp/HeptaTorch-union3168-shared-binding-v1/binary-native-controller.py').read_bytes()
assert pin(old)==dict(bytes=10641,sha256='59a2121b1a10ad9064658039c01e51e3a5e9965cf06159c5551a4da529fba93f')
s=old.decode();edits=[]
def change(a,b,n=1):
 global s
 assert s.count(a)==n and b not in s,(a[:80],s.count(a));s=s.replace(a,b);edits.append(dict(before=a,after=b,count=n))
change("P=D/'tests/current_training_union_binary_v1';C=BR/'paired-cold/build'","P=D/'tests/training_rankn3271_binary96_v1';C=BR/'build'")
change("heptatorch.current3168.binary96.complete-controller-resource.v1","heptatorch.training-rankn3271.binary96.complete-controller-resource.v1")
change("heptatorch.current3168.binary96.complete-H-gate-attempt.v1","heptatorch.training-rankn3271.binary96.complete-H-gate-attempt.v1")
change("build_restore=restore(R,SPEC['reader_build_inputs']);","build_restore=restore(R,SPEC['reader_build_inputs'],SPEC['build_source_ref'],'');")
change("len(gate_restore)==231 and len(build_restore)==324","len(gate_restore)==253 and len(build_restore)==309")
before=""" outer=json.loads(fixed(BR/'report.json',SPEC['whole_cold_outer']))
 pair=json.loads(fixed(C/'report.json',SPEC['paired_report']))
 need(outer['status']=='PASS_COMPLETE_F64_TRAINING_UNION3168_PAIRED_COLD' and outer['paired_report']==SPEC['paired_report'],'complete actual original paired execution')
 actual_argv=outer['process']['argv'];composed=[r for r in pair['processes'] if r['stage']=='compose']
 need(len(composed)==1,'one actual original composition stage')
 fields={'binary':C/'native-first/heptatorch','build-report':C/'native-first/build.json'}
 for name in ('parent','parameter-nan-source','parent3152','strided-source','binary-source','parent3150','parent3147','parent3146','parent3143','parent3131','parent3125','chain-parent','saved-donor','seed-parent','base3112'):
  value=only_arg(actual_argv,'--'+name)
  need(value==only_arg(composed[0]['argv'],'--'+name),'identical recorded original absolute composition path: '+name)
  fields['parent-source' if name=='parent' else name]=Path(value)
 fields.update({'aggregate':C/'composed/aggregate.hepta','paired-report':C/'report.json','build-repository':R})"""
after=""" pair=json.loads(fixed(C/'report.json',SPEC['paired_report']))
 need(pair['status']=='PASS_COMPLETE_PAIRED_COLD_BUILD' and pair['functions']==3271 and pair['math_profile']=='avx2_ha'
  and pair['source']==SPEC['source'] and pair['native']==SPEC['native'] and pair['complete_products_identical'] is True
  and pair['all_inputs_unchanged'] is True and pair['native_application_executed'] is False and pair['numerical_qualification_transferred'] is False,
  'complete original actual3271 paired execution; the shared root reader independently rereads all original parents and every process')
 fields={'binary':C/'native-first/heptatorch','build-report':C/'native-first/build.json',
  'aggregate':C/'composed/aggregate.hepta','paired-report':C/'report.json','build-repository':R}"""
change(before,after)
change("need(observed['schema']=='heptatorch.current3168.complete-native.observed-paired-cold.v1','original shared3168 complete admission schema')","need(observed['schema']=='heptatorch.training-rankn3271.observed-pair.v1','original complete3271 root admission schema')")
before=""" need(observed['status']=='FROZEN_ACTUAL_COMPLETE_PAIRED_COLD_PROFILE' and observed['observed_by_complete_reader'] is True
  and observed['source']==SPEC['source'] and observed['native_first']['ELF']==SPEC['native']
  and observed['paired_report']==SPEC['paired_report'] and observed['inputs_unchanged'] is True
  and observed['all_original_paired_products_read'] is True,'actual full reader admission, no guessed profile')"""
after=""" need(observed['status']=='PASS_OBSERVED_COMPLETE_PAIR' and observed['functions']==3271 and observed['math_profile']=='avx2_ha'
  and observed['source']==SPEC['source'] and observed['native']==SPEC['native'] and observed['paired_report']==SPEC['paired_report']
  and observed['native_application_executed'] is False and observed['Torch_executed'] is False and observed['numerical_qualification_transferred'] is False,
  'actual complete original root reader admission, no guessed image or parent numerical qualification')"""
change(before,after)
change('PASS_COMPLETE_CURRENT3168_BINARY96_NATIVE_AND_FULL_RAW_REPLAY','PASS_COMPLETE_TRAINING_RANKN3271_BINARY96_NATIVE_AND_FULL_RAW_REPLAY')
change('FAIL_COMPLETE_CURRENT3168_BINARY96_ATTEMPT_RETAINED','FAIL_COMPLETE_TRAINING_RANKN3271_BINARY96_ATTEMPT_RETAINED')
back=s
for e in reversed(edits):
 assert back.count(e['after'])==e['count'];back=back.replace(e['after'],e['before'])
assert back.encode()==old
compile(s,str(W/'H3271-controller.py'),'exec',dont_inherit=True,optimize=0)
profile=json.loads((R/'tests/training_rankn3271_shared_v1/execution-lock.json').read_bytes())
lock=json.loads((P/'source-lock.json').read_bytes());gate_inputs=lock['frozen_sources'];binding_inputs={'tests/training_rankn3271_binary96_v1/'+p:w for p,w in lock['own_pins'].items()};binding_inputs['tests/training_rankn3271_binary96_v1/source-lock.json']=pin((P/'source-lock.json').read_bytes())
build_lock=json.loads((W/'build-inputs-lock-original.json').read_bytes())
assert len(gate_inputs)==253 and len(binding_inputs)==8 and len(build_lock['files'])==309
spec=dict(schema='heptatorch.training-rankn3271.binary96.full-H-attempt-inputs.v1',group='/tmp/HeptaTorch-training-rankn3271-binary96-native-and-replay-v1',gate_root='/tmp/HeptaTorch-common2764-root-20261216/HeptaTorch',build_root='/tmp/HeptaTorch-training-rankn3271-paired-H-v1',source_ref='41018cd406b1bd8dbfea87cd38131aa2f8660ac3',source_prefix='',binding_source_ref='41018cd406b1bd8dbfea87cd38131aa2f8660ac3',build_source_ref='70b85ad93f9c5e6941e10aa9d140ea71c96d7fff',gate_inputs=gate_inputs,binding_inputs=binding_inputs,reader_build_inputs=build_lock['files'],source=profile['source'],native=profile['native'],paired_report=profile['paired_report'],execution_lock=pin((R/'tests/training_rankn3271_shared_v1/execution-lock.json').read_bytes()),execution_lock_path='/tmp/HeptaTorch-training-rankn3271-observed-pair-v1/readback/execution-lock.json',reference='/tmp/HeptaTorch-f64-binary-ad-reference-v1/reference',new_cold_or_Torch_executed=False)
out=W/'H-binary-request-v1'
put(out/'H-union-binary-controller-v1.py',s);put(out/'H-union-binary-spec-v1.json',dump(spec));put(out/'basis-controller3168.py',old)
proof=dict(schema='heptatorch.training-rankn3271.binary96.whole-controller-inverse.v1',original=pin(old),effective=pin(s.encode()),edits=edits,whole_original_controller_inverse=True,all_original_numerical_Owner_reference_process_resource_and_replay_predicates_unchanged=True,candidate_admission_only_delegated_to_root_complete_reader=True)
put(out/'controller-inverse.json',dump(proof))
print(dump(dict(status='PREPARED_NOT_EXECUTED',controller=pin(s.encode()),changes=len(edits),gate_files=len(gate_inputs),own_files=len(binding_inputs),builder_files=len(build_lock['files']),group=spec['group'],Torch_executed=False,native_executed=False)))
