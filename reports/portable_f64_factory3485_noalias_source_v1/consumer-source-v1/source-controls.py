"""Whole source inverses, two actual immutable CLI replays and refusal controls."""
import ast
import json
import os
from pathlib import Path
import shutil
import sys
import types

ROOT=Path(__file__).resolve().parent
PACKAGE=ROOT/'repository/tools/current_runtime/portable_f64_factory3485_noalias_source_v1'
FIXED=Path('/tmp/heptatorch-factory3485-noalias-c10d-v1/actual-source-controls-v1')
OUTPUT=ROOT/'source-controls-v1'

def load(path,name):
    m=types.ModuleType(name);m.__file__=str(path)
    exec(compile(path.read_bytes(),str(path),'exec',dont_inherit=True,optimize=0),m.__dict__)
    return m

K=load(ROOT/'basis-custody.py','_noalias_original_custody')
K.need(K.pin((ROOT/'basis-custody.py').read_bytes())==dict(bytes=8135,sha256='e2caabac34c83027072e088b452d7f691194a90a14c153d7c90a247a9f0dc267'),'complete actual original custody reader')
K.need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and __debug__,'isolated actual source controls')
K.need(not OUTPUT.exists(),'new complete control root');OUTPUT.mkdir()
positive=[];negative=[]
before=K.census(PACKAGE)
C=K.load(PACKAGE/'common.py','_noalias_controls_common')
N=K.load(PACKAGE/'noalias_layer.py','_noalias_controls_layer')
R=K.load(PACKAGE/'noalias_replay.py','_noalias_controls_replay')
lock=K.parse_json(K.read(PACKAGE/'inputs.json',mode=0o644)[0])
K.need(set(lock['files'])==C.CODE_FILES and set(before)==C.CODE_FILES|{'inputs.json'},'all complete consumer files')
for n,p in lock['files'].items():K.read(PACKAGE/n,p,0o644)
inverse=N.consumer_inverse(K,PACKAGE);positive.append('all seven whole-file inverses and complete BF/ordered/factory ancestry')
K.save(OUTPUT/'whole-consumer-inverse.json',inverse)
for name in ('source_stage.py','final_replay.py','entry_replay.py','control_order.py'):
    K.need(K.read(PACKAGE/name)[0]==K.read(PACKAGE/'basis-entry'/name)[0],'entire original process/replay/order helper unchanged')
positive.append('complete original supervisor, output comparator, entry replay and deterministic control layer unchanged')
actual=K.parse_json(K.read(FIXED/'report.json')[0]);actual_census=K.census(FIXED)
for name,key,files in [('noalias-source','source_process',N.SOURCE_FILES),('noalias-controls','controls_process',N.CONTROL_FILES)]:
    row=actual[key];argv=row['request']['argv'];target=Path(argv[argv.index('--output')+1])
    K.need(row['exit_code']==0 and row['stdout_EOF'] is True and row['stderr_EOF'] is True and argv[0]==sys.executable,'actual complete original process and exact local source interpreter')
    result=R.execute(K,Path(argv[4]),K.pin(K.read(Path(argv[4]))[0]),argv,target,files,
                     K.read(Path(row['stdout']['path']))[0],name)
    K.save(OUTPUT/(name+'-full-replay.json'),result)
    positive.append('actual original '+name+' full outputs, stdout, input identities and control mutations replayed')
K.need(K.same(actual_census,K.census(FIXED)),'entire actual root source/control outputs preserved')

def refusal(name,callback):
    try:callback()
    except (AssertionError,ValueError,FileNotFoundError,KeyError) as e:
        negative.append(dict(name=name,exception=type(e).__name__,message=str(e)))
    else:raise AssertionError('required refusal did not occur: '+name)

work=OUTPUT/'mutated-consumer';shutil.copytree(PACKAGE,work)
def mutate(name,path,raw,call):
    original=path.read_bytes();path.write_bytes(raw)
    try:refusal(name,call)
    finally:path.write_bytes(original);path.chmod(0o644)
proof_path=work/'noalias-consumer-inverse.json'
original=K.parse_json(proof_path.read_bytes())
variants=[]
v=json.loads(json.dumps(original));v['files']['source.py']['derived']['sha256']='0'*64;variants.append(('derived endpoint hash',v))
v=json.loads(json.dumps(original));v['files']['common.py']['edits'][0]['offset']+=1;variants.append(('whole inverse offset',v))
v=json.loads(json.dumps(original));del v['files']['entry_layer.py'];variants.append(('missing entry layer inverse',v))
v=json.loads(json.dumps(original));v['all_original_output_comparisons_retained']=False;variants.append(('original output comparison scope',v))
v=json.loads(json.dumps(original));v['historical_or_numerical_qualification_transferred']=True;variants.append(('qualification transfer forbidden',v))
for name,v in variants:mutate(name,proof_path,K.json_bytes(v),lambda:N.consumer_inverse(K,work))
mutate('modified original supervisor',work/'source_stage.py',(work/'source_stage.py').read_bytes()+b'\n',lambda:N.consumer_inverse(K,work))
mutate('missing original BF fixed bytes',work/'basis-entry/common.py',b'',lambda:N.consumer_inverse(K,work))
p=work/'basis-entry/extra.bin';p.write_bytes(b'')
try:refusal('extra BF predecessor input',lambda:N.consumer_inverse(K,work))
finally:p.unlink()
p=work/'basis-entry/source.py';p.chmod(0o600)
try:refusal('wrong original mode',lambda:N.consumer_inverse(K,work))
finally:p.chmod(0o644)
proto,reader_inverse=R.reader(K);K.save(OUTPUT/'output-reader-inverse.json',reader_inverse)
small=OUTPUT/'synthetic-output';small.mkdir();K.save(small/'report.json',b'{}\n')
def view():return proto._NOALIAS_OUTPUTS(K,small,{'report.json'})
v=view();v.output.mkdir();p=v.output/'report.json';K.need(p.exists() is False,'original exclusive state');p.write_bytes(b'{}\n');p.chmod(0o644);v.finish()
positive.append('strict synthetic exclusive output API and unchanged complete comparator')
refusal('missing output member',lambda:proto._NOALIAS_OUTPUTS(K,small,set()))
refusal('extra expected output member',lambda:proto._NOALIAS_OUTPUTS(K,small,{'report.json','extra'}))
refusal('wrong complete output bytes',lambda:(view().output/'report.json').write_bytes(b'{"different":true}\n'))
def duplicate():
    v=view();p=v.output/'report.json';p.write_bytes(b'{}\n');p.write_bytes(b'{}\n')
refusal('duplicate full output',duplicate)
refusal('unconsumed complete output',lambda:view().finish())
refusal('undeclared output name',lambda:view().output/'extra')
refusal('path traversal',lambda:view().output/'../escape')
refusal('invalid output mode',lambda:(view().output/'report.json').chmod(0o600))
refusal('unsupported writer overwrite',lambda:(view().output/'report.json').open('wb'))
refusal('wrong noalias CLI kind',lambda:R.execute(K,Path('/invalid'),{},[],small,set(),b'','entry-source'))
K.need(K.same(before,K.census(PACKAGE)),'all complete production sources unchanged')
report=dict(status='PASS_NOALIAS_CONSUMER_WHOLE_INVERSE_AND_TWO_ACTUAL_CLI_REPLAYS_ONLY',positive=positive,negative=negative,
 positive_cases=len(positive),required_refusals=len(negative),production=before,actual_reference_census=actual_census,
 compiler_executed=False,native_executed=False,Torch_executed=False,complete_integrated_source_chain_executed=False,
 original_full_source_or_cold_qualification_transferred=False)
K.save(OUTPUT/'report.json',report)
print(json.dumps({k:report[k] for k in ('status','positive_cases','required_refusals')},sort_keys=True))
