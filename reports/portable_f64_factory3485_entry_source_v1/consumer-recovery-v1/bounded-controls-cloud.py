"""Bounded source-consumer interface controls with explicitly synthetic output bytes."""
from pathlib import Path
import hashlib,json,sys,types,traceback
ROOT=Path('/dev/shm/heptatorch-final3485-entry-source-c10d-v1')
PACKAGE=ROOT/'repository/tools/current_runtime/portable_f64_factory3485_entry_source_v1'
OUT=ROOT/'controls-light-v2'
PARENT=Path('/workspace/scratch/c10d27f434b9/portable3478-cold-c10d-v2/repository/tools/current_runtime/portable_training3478_cold_v1')
FACTORY=Path('/workspace/scratch/c10d27f434b9/heptatorch-factory3485-source-c10d-v2/repository/tools/current_runtime/portable_f64_factory3485_source_v1')
def module(path,name):
 m=types.ModuleType(name);m.__file__=str(path);exec(compile(path.read_bytes(),str(path),'exec',dont_inherit=True,optimize=0),m.__dict__);return m
C=module(PACKAGE/'common.py','entry_small_control_common')
K,F,S,inputs=C.bootstrap(PARENT,FACTORY,hashlib.sha256((PACKAGE/'inputs.json').read_bytes()).hexdigest())
OUT.mkdir();positive=[];negative=[]
def good(name,details=True):positive.append(dict(name=name,status='PASS',details=details))
def reject(name,call):
 try:call()
 except (AssertionError,ValueError,RuntimeError,TypeError,KeyError):
  negative.append(dict(name=name,status='REJECTED_AS_REQUIRED',traceback=traceback.format_exc()))
 else:raise AssertionError('control accepted: '+name)
good('complete37_actual_consumers_and_original_ordered_ancestry',len(inputs['current']))
E=K.load(PACKAGE/'entry_layer.py','entry_small_consumer_inverse')
good('full_six_file_inverse_and_all_old17',E.consumer_inverse(K,PACKAGE))
R=K.load(PACKAGE/'entry_replay.py','entry_small_replay_interface')
reader,proof=R.reader(K);good('whole_original_output_reader_three_edit_inverse',proof)
source=b'''import argparse
from pathlib import Path
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--output',type=Path,required=True)
    args = parser.parse_args()
    output=args.output.absolute()
    assert output.parent.resolve(strict=True)==output.parent
    assert not output.exists() and not output.is_symlink()
    output.mkdir()
    for i in range(7):
        path=output/('piece-%d.txt'%i)
        assert not path.exists() and not path.is_symlink()
        raw=('synthetic complete output %d\\n'%i).encode()
        with path.open('xb') as stream:stream.write(raw)
        path.chmod(0o644)
        assert path.read_bytes()==raw
    print('SYNTHETIC_SEVEN_OUTPUT_REPLAY_ONLY',flush=True)
    return 0
'''
script=OUT/'synthetic-source.py';K.save(script,source)
target=OUT/'synthetic-output';target.mkdir()
expected={'piece-%d.txt'%i for i in range(7)}
for i in range(7):K.save(target/('piece-%d.txt'%i),('synthetic complete output %d\n'%i).encode())
argv=[sys.executable,'-I','-S','-B',str(script),'--output',str(target)]
want=K.pin(source)
result=R.execute(K,script,want,argv,target,expected,b'SYNTHETIC_SEVEN_OUTPUT_REPLAY_ONLY\n')
good('all_seven_exclusive_writes_modes_and_whole_stdout',result)
view=reader._ENTRY_OUTPUTS(K,target,expected)
reject('output_population_omission',lambda:reader._ENTRY_OUTPUTS(K,target,expected-{'piece-0.txt'}))
reject('output_population_injection',lambda:reader._ENTRY_OUTPUTS(K,target,expected|{'fabricated.json'}))
reject('entry_relative_path_escape',lambda:view.output/'../escaped')
reject('entry_absolute_path_escape',lambda:view.output/'/tmp/escaped')
reject('entry_wrong_chmod',lambda:(view.output/'piece-0.txt').chmod(0o600))
reject('entry_bool_chmod',lambda:(view.output/'piece-0.txt').chmod(True))
reject('entry_truncating_writer',lambda:(view.output/'piece-0.txt').open('wb'))
reject('entry_writer_extra_arguments',lambda:(view.output/'piece-0.txt').open('xb',1))
reject('entry_truncated_whole_output',lambda:view.accept(target/'piece-0.txt',b'synthetic'))
reject('entry_nonbytes_output',lambda:view.accept(target/'piece-0.txt',bytearray(b'synthetic')))
view.accept(target/'piece-0.txt',K.read(target/'piece-0.txt')[0])
reject('entry_duplicate_complete_write',lambda:view.accept(target/'piece-0.txt',K.read(target/'piece-0.txt')[0]))
reject('entry_duplicate_exclusive_creation',lambda:(view.output/'piece-0.txt').exists())
reject('entry_incomplete_all_outputs',view.finish)
reject('unrecognized_original_cli_kind',lambda:reader.adapt(K,source,'unrecognized'))
reject('missing_exact_cli_assignment',lambda:reader.adapt(K,source.replace(b'args = parser.parse_args()',b'args=parser.parse_args()'),'entry-source'))
reject('repeated_cli_assignment',lambda:reader.adapt(K,source+b'    args = parser.parse_args()\n','entry-source'))
bad=list(argv);bad[0]='/unrelated/python'
reject('different_original_interpreter',lambda:R.execute(K,script,want,bad,target,expected,b''))
bad=list(argv);bad[-1]=str(OUT/'other')
reject('different_original_output_path',lambda:R.execute(K,script,want,bad,target,expected,b''))
reject('producer_hash_substitution',lambda:R.execute(K,script,dict(want,sha256='0'*64),argv,target,expected,b''))
reject('old_ordered_lock_not_promoted',lambda:C.bootstrap(PARENT,FACTORY,'be8e84b8f751c0b5cd89f71a2404c122fd939b345c264987bd98c9246b014c31'))
_,_,_,after=C.bootstrap(PARENT,FACTORY,hashlib.sha256((PACKAGE/'inputs.json').read_bytes()).hexdigest())
K.need(K.same(inputs,after),'all complete original source inputs remain unchanged')
good('all_real_consumer_physical_inputs_unchanged',True)
result=dict(schema='heptatorch.entry3485.bounded-output-interface-controls.v2',status='PASS_ENTRY_CONSUMER_SOURCE_AND_SYNTHETIC_OUTPUT_CONTROLS_ONLY',positive_count=len(positive),negative_count=len(negative),positive=positive,negative=negative,complete_consumer_inputs=inputs,synthetic_output_bytes=True,complete_actual_header_CLI_separate_parent137_history_retained=True,complete_final_ancestry_run=False,compiler_executed=False,native_executed=False,Torch_executed=False)
K.save(OUT/'report.json',result)
print(json.dumps(dict(status=result['status'],positive=len(positive),negative=len(negative)),sort_keys=True))
