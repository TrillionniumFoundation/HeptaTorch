"""Finite complete-source controls; no compiler, application or Torch execution."""
from pathlib import Path
import hashlib,json,sys,types,traceback
ROOT=Path('/dev/shm/heptatorch-final3485-entry-source-c10d-v1')
PACKAGE=ROOT/'repository/tools/current_runtime/portable_f64_factory3485_entry_source_v1'
OUT=ROOT/'controls-v1'
PARENT=Path('/workspace/scratch/c10d27f434b9/portable3478-cold-c10d-v2/repository/tools/current_runtime/portable_training3478_cold_v1')
FACTORY=Path('/workspace/scratch/c10d27f434b9/heptatorch-factory3485-source-c10d-v2/repository/tools/current_runtime/portable_f64_factory3485_source_v1')
def load(path,name):
 m=types.ModuleType(name);m.__file__=str(path);exec(compile(path.read_bytes(),str(path),'exec',dont_inherit=True,optimize=0),m.__dict__);return m
C=load(PACKAGE/'common.py','entry_control_common')
K,F,S,inputs=C.bootstrap(PARENT,FACTORY,hashlib.sha256((PACKAGE/'inputs.json').read_bytes()).hexdigest())
OUT.mkdir()
positives=[];negatives=[]
def positive(name,details=True):positives.append(dict(name=name,status='PASS',details=details))
def reject(name,call):
 try:call()
 except (AssertionError,ValueError,RuntimeError,TypeError,KeyError):
  negatives.append(dict(name=name,status='REJECTED_AS_REQUIRED',traceback=traceback.format_exc()))
 else:raise AssertionError('control accepted: '+name)
positive('complete37_consumer_and_all_old_inverses',len(inputs['current']))
entry=OUT/'entry-producer';entry.mkdir()
for name,row in C.fixed(K)['groups']['entry'].items():K.save(entry/name,K.read(ROOT/'entry-producer'/name,row,0o644)[0])
positive('complete_eleven_original_entry_source_inputs',C.files(K,entry,'entry',True))
(OUT/'argument-output').mkdir()
old=Path('/dev/shm/heptatorch-checkout-resource-audit-publication-v1/extracted/sources/final3485.hepta')
K.save(OUT/'argument-output/aggregate.hepta',K.read(old,C.ARGUMENT,0o644)[0])
argv=[sys.executable,'-I','-S','-B',str(entry/'source.py'),'--parent',str(OUT/'argument-output/aggregate.hepta'),'--output',str(OUT/'source-output')]
stage=K.load(PACKAGE/'source_stage.py','entry_original_bounded_stage')
receipt=stage.stage(K,argv,ROOT,OUT/'source-process')
positive('actual_original_entry_CLI_all3485_and_static_gates',receipt)
E=K.load(PACKAGE/'entry_layer.py','entry_complete_original_proof')
original=K.parse_json(K.read(OUT/'source-output/report.json',mode=0o644)[0])
proof=E.complete(C,K,OUT,original)
positive('entire_actual_original_entry_report_reproduced',proof)
R=K.load(PACKAGE/'entry_replay.py','entry_new_complete_replay')
expected={'parent8c029.hepta','aggregate.hepta','parent8c029.hepta.gz','aggregate.hepta.gz','entry-parameters.json','function-provenance.json','report.json'}
result=R.execute(K,entry/'source.py',C.fixed(K)['groups']['entry']['source.py'],argv,OUT/'source-output',expected,K.read(OUT/'source-process/stdout',mode=0o644)[0])
positive('all_seven_original_output_bytes_and_stdout_replayed',result)
view_module,reader_inverse=R.reader(K)
view=view_module._ENTRY_OUTPUTS(K,OUT/'source-output',expected)
reject('output_population_omission',lambda:view_module._ENTRY_OUTPUTS(K,OUT/'source-output',expected-{'report.json'}))
reject('output_population_injection',lambda:view_module._ENTRY_OUTPUTS(K,OUT/'source-output',expected|{'fabricated.json'}))
reject('entry_output_child_escape',lambda:view.output/'../escaped')
reject('entry_output_absolute_escape',lambda:view.output/'/tmp/escaped')
reject('entry_output_wrong_mode',lambda:(view.output/'report.json').chmod(0o600))
reject('entry_output_truncated_bytes',lambda:view.accept(OUT/'source-output/report.json',b'{}'))
raw=K.read(OUT/'source-output/report.json')[0]
view.accept(OUT/'source-output/report.json',raw)
reject('entry_output_written_twice',lambda:view.accept(OUT/'source-output/report.json',raw))
reject('entry_output_create_again_after_consumption',lambda:(view.output/'report.json').exists())
reject('entry_output_incomplete_finish',view.finish)
reject('entry_replay_unknown_kind',lambda:view_module.adapt(K,(entry/'source.py').read_bytes(),'unknown'))
bad_argv=list(argv);bad_argv[0]='/unrelated/python'
reject('entry_replay_interpreter_change',lambda:R.execute(K,entry/'source.py',C.fixed(K)['groups']['entry']['source.py'],bad_argv,OUT/'source-output',expected,b''))
bad_pin=dict(C.fixed(K)['groups']['entry']['source.py'],sha256='0'*64)
reject('entry_replay_producer_substitution',lambda:R.execute(K,entry/'source.py',bad_pin,argv,OUT/'source-output',expected,b''))
reject('consumer_old_lock_not_relabelled',lambda:C.bootstrap(PARENT,FACTORY,'be8e84b8f751c0b5cd89f71a2404c122fd939b345c264987bd98c9246b014c31'))
reject('consumer_missing_original_entry_member',lambda:C.files(K,OUT/'argument-output','entry',True))
reject('source_old8c_not_relabelled',lambda:K.read(OUT/'argument-output/aggregate.hepta',C.SOURCE,0o644))
reject('source_newbf_not_old8c',lambda:K.read(OUT/'source-output/aggregate.hepta',C.ARGUMENT,0o644))
damaged=dict(original,unchanged_complete_functions=3478)
reject('entry_original_report_population_tampering',lambda:E.complete(C,K,OUT,damaged))
_,_,_,ending=C.bootstrap(PARENT,FACTORY,hashlib.sha256((PACKAGE/'inputs.json').read_bytes()).hexdigest())
K.need(K.same(inputs,ending),'all complete original producer and consumer inputs unchanged')
K.save(OUT/'report.json',dict(schema='heptatorch.entry3485.complete-consumer-controls.v1',status='PASS_ENTRY_SOURCE_CONSUMER_CONTROLS_ONLY',positive_count=len(positives),negative_count=len(negatives),positive=positives,negative=negatives,consumer_inputs=inputs,original_child_receipt=receipt,all_complete_inputs_unchanged=True,complete_final_ancestry_run=False,compiler_executed=False,native_executed=False,Torch_executed=False))
print(json.dumps(dict(status='PASS_ENTRY_SOURCE_CONSUMER_CONTROLS_ONLY',positive=len(positives),negative=len(negatives)),sort_keys=True))
