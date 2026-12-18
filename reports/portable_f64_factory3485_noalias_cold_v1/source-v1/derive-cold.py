"""Derive a separate noalias cold consumer with the complete BF predecessor."""
from pathlib import Path
import ast,hashlib,importlib.util,json,types
ROOT=Path(__file__).resolve().parent
OLD=ROOT/'basis-entry-cold'
OUT=ROOT/'cold-derived-v2/repository/tools/current_runtime/portable_f64_factory3485_noalias_cold_v1'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def module(path,name):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec)
    exec(compile(path.read_bytes(),str(path),'exec',dont_inherit=True,optimize=0),m.__dict__);return m
old_lock_raw=(OLD/'inputs.json').read_bytes()
assert pin(old_lock_raw)==dict(bytes=5256,sha256='6e02ac9c4717415e9cdf4afceb44f5c36616af7609b13d9b9ec7679afffb1b62')
old_lock=json.loads(old_lock_raw);before={n:(OLD/n).read_bytes() for n in old_lock['files']}
assert all(pin(before[n])==p for n,p in old_lock['files'].items())
before['inputs.json']=old_lock_raw
D0=module(OLD/'derivation.py','noalias3485_fixed_BF_cold_derivation');T=D0.basis().basis()
files={n:b for n,b in before.items() if n!='inputs.json'};changes={}
def replace(name,left,right,count=None):
    assert isinstance(left,str) and isinstance(right,str) and left!=right
    if count is None:count=files[name].count(left.encode())
    assert count>0 and files[name].count(left.encode())==count,(name,left,count)
    files[name],proof=T.transform(files[name],[(left,right,count)])
    changes.setdefault(name,[]).extend(proof['stages'])
def assign(name,label,value):
    raw=files[name];lines=raw.splitlines(keepends=True)
    found=[n for n in ast.parse(raw).body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id==label for t in n.targets)]
    assert len(found)==1;n=found[0]
    replace(name,b''.join(lines[n.lineno-1:n.end_lineno]).decode(),label+' = '+value+'\n',1)
ENTRY=dict(bytes=11582524,sha256='bf03720529a4afca0dc18f7294f4b60e8335ec8c4c4ba3c87697a0dab3f262e8')
SOURCE=dict(bytes=11598882,sha256='e48c4e1a0b19e42a98ac541ee863c3770221a0101f3f802d7306eddc5113a24d')
SOURCE_LOCK='94c0fbec0348bc0b62af12ba026b379af3cc6b12828fecddbec8213686f36ab5'
PROFILE='SOURCE_DERIVED_FRESH_COLD_3485_NOALIAS'
names=sorted(set(files)|{'basis-entry-cold/'+n for n in before}|{'noalias_inverse.py','noalias-consumer-inverse.json'})
assert len(names)==65
mapping=[(ENTRY['sha256'],SOURCE['sha256']),(str(ENTRY['bytes']),str(SOURCE['bytes'])),
 ('SOURCE_DERIVED_FRESH_COLD_3485_ENTRY_PARAMETERS',PROFILE),
 ('2c8eec9a4528dc5d05fa27eb1f1790497994a7544ba2b26e6b0e43985ddcf8f1',SOURCE_LOCK),
 ('factory3485_entry_source_derived_cold','factory3485_noalias_source_derived_cold'),
 ('hiafactory3485entry','hiafactory3485noalias'),
 ('f64-autograd-factory3485-entry-v1','f64-autograd-factory3485-noalias-v1'),
 ('heptatorch.entry3485','heptatorch.noalias3485'),
 ('PASS_COMPLETE_FRESH3485_ENTRY_NATIVE_ARTIFACTS_ONLY','PASS_COMPLETE_FRESH3485_NOALIAS_NATIVE_ARTIFACTS_ONLY'),
 ('ENTRY3485','NOALIAS3485'),
 ('SOURCE_DERIVED3485_ENTRY_PARAMETERS_AND_ORDERED_CONTROLS_SOURCE_ONLY','SOURCE_DERIVED3485_NOALIAS_AND_COMPLETE_ANCESTRY_SOURCE_ONLY')]
for name in ('custody.py','derivation.py','build.py','binding.py'):
    for a,b in mapping:
        if a.encode() in files[name]:replace(name,a,b)
replace('custody.py','SOURCE = '+repr(SOURCE),'ENTRY_SOURCE = '+repr(ENTRY)+'\nSOURCE = '+repr(SOURCE),1)
replace('derivation.py','SOURCE='+repr(SOURCE),'ENTRY='+repr(ENTRY)+'\nSOURCE='+repr(SOURCE),1)
assign('custody.py','CODE_FILES','set('+repr(names)+')');assign('derivation.py','CODE_FILES',repr(names))
replace('derivation.py',"'\\nARGUMENT_SOURCE = '+repr(ARGUMENT)+'\\nSOURCE = '+repr(SOURCE)",
        "'\\nARGUMENT_SOURCE = '+repr(ARGUMENT)+'\\nENTRY_SOURCE = '+repr(ENTRY)+'\\nSOURCE = '+repr(SOURCE)",1)
replace('derivation.py','Entry-parameter cold provenance retaining every complete ordered predecessor.','Noalias cold provenance retaining the complete rejected BF and all earlier predecessors.',1)
replace('derivation.py','E=K.load(directory/"entry_inverse.py","entry3485_exact_ordered_cold_predecessor")',
        'E=K.load(directory/"noalias_inverse.py","noalias3485_exact_BF_cold_predecessor")',1)
replace('derivation.py','"complete_ordered_predecessor_inverse":ordered','"complete_entry_predecessor_inverse":ordered',1)
common=(ROOT/'repository/tools/current_runtime/portable_f64_factory3485_noalias_source_v1/common.py').read_bytes()
assign('build.py','SUCCESSOR_COMMON',repr(pin(common)))
for name in ('build.py','binding.py'):
    for a,b in [
      ('("complete_final_source_stages",9)','("complete_final_source_stages",11)'),
      ('("complete_final_source_stages", 9)','("complete_final_source_stages", 11)'),
      ('"complete_final_source_stages": 9','"complete_final_source_stages": 11'),
      ('("complete_final_cli_readbacks_required",8)','("complete_final_cli_readbacks_required",10)'),
      ('("complete_final_cli_readbacks", 8)','("complete_final_cli_readbacks", 10)'),
      ('"complete_final_cli_readbacks": 8','"complete_final_cli_readbacks": 10'),
      ('("fixed_added_source_files",65)','("fixed_added_source_files",88)'),
      ('("additional_final_source_files", 65)','("additional_final_source_files", 88)'),
      ('"additional_final_source_files": 65','"additional_final_source_files": 88'),
      ('all65 final source inputs','all88 final source inputs'),
      ('additional65 complete source results','additional88 complete source results'),
      ('all six independent whole-source roles','all seven independent whole-source roles'),
      ('all complete six-source boundaries','all complete seven-source boundaries')]:
        if a.encode() in files[name]:replace(name,a,b)
replace('build.py','("source",K.SOURCE),("argument_source",K.ARGUMENT_SOURCE)',
        '("source",K.SOURCE),("entry_source",K.ENTRY_SOURCE),("argument_source",K.ARGUMENT_SOURCE)',2)
replace('build.py','"compatibility_module","entry_module"):','"compatibility_module","entry_module","noalias_module"):',1)
replace('build.py','"compatibility_module","entry_module")','"compatibility_module","entry_module","noalias_module")',2)
replace('build.py','"compatibility_module","entry_module","expected_parent_report_sha256"','"compatibility_module","entry_module","noalias_module","expected_parent_report_sha256"',1)
replace('build.py','"entry-source","final-fe-domain"}','"entry-source","noalias-source","noalias-controls","final-fe-domain"}',1)
replace('build.py','all eight complete final original CLI readbacks','all ten complete final original CLI readbacks',1)
replace('build.py',"'entry_module_root': p['entry_module']","'entry_module_root': p['entry_module'], 'noalias_module_root': p['noalias_module']",1)
replace('build.py','"argument_source": K.ARGUMENT_SOURCE','"argument_source": K.ARGUMENT_SOURCE, "entry_source": K.ENTRY_SOURCE',1)
replace('binding.py',"('entry_module_root','entry_module')):","('entry_module_root','entry_module'),('noalias_module_root','noalias_module')):",1)
replace('binding.py','K.same(top["argument_source"], K.ARGUMENT_SOURCE),','K.same(top["argument_source"], K.ARGUMENT_SOURCE) and K.same(top["entry_source"], K.ENTRY_SOURCE),',1)
replace('binding.py','entire original factory, FE, and argument source identities','entire original factory, FE, argument and BF entry source identities',1)
replace('binding.py','"argument_source": K.ARGUMENT_SOURCE','"argument_source": K.ARGUMENT_SOURCE, "entry_source": K.ENTRY_SOURCE',1)

D=types.ModuleType('noalias3485_generation_context');D.__file__=str(OLD/'derivation.py')
exec(compile(files['derivation.py'],str(OLD/'derivation.py')+':explicit-noalias-source-derivation','exec',dont_inherit=True,optimize=0),D.__dict__)
parent_custody=(ROOT/'basis/parent-consumer/custody.py').read_bytes();assert pin(parent_custody)==D.PREVIOUS_CUSTODY
custody,custody_inverse=D.derive_custody(parent_custody)
assert custody==files['custody.py'],'complete actual custody derivation differs'
replace('custody-inverse.json',files['custody-inverse.json'].decode(),enc(custody_inverse).decode(),1)
for name in ('build.py','binding.py'):assign(name,'CUSTODY_SHA256',repr(pin(custody)['sha256']))
old_outer=json.loads(before['producer-inverses.json'])
new_outer=dict(schema='heptatorch.noalias3485.outer-producer-inverses.v1',files={},scope='COMPLETE_SOURCE_BYTES_ONLY_NO_EXECUTION_TRANSFER')
for name in ('build.py','binding.py'):
    prior=old_outer['files'][name]['inverse']
    specs=[(x['before'],x['after'],x['count']) for x in prior['stages']+changes[name]]
    base=before['basis-factory-cold/'+name];derived,proof=T.transform(base,specs)
    assert derived==files[name]
    a,b=T.definitions(base),T.definitions(derived);assert set(a)==set(b)
    changed={n for n in a if a[n]!=b[n]};assert changed==D.OUTER_CHANGED[name],(name,changed,D.OUTER_CHANGED[name])
    new_outer['files'][name]=dict(inverse=proof,changed_complete_functions=sorted(changed),unchanged_complete_functions=sorted(set(a)-changed))
replace('producer-inverses.json',files['producer-inverses.json'].decode(),enc(new_outer).decode(),1)
proof=dict(schema='heptatorch.noalias3485.complete-entry-cold-source-inverse.v1',files={},historical_execution_transferred=False)
assert set(changes)=={'custody.py','derivation.py','build.py','binding.py','custody-inverse.json','producer-inverses.json'}
for name,stages in changes.items():
    current,whole=T.transform(before[name],[(s['before'],s['after'],s['count']) for s in stages]);assert current==files[name]
    recovered=current
    for stage in reversed(whole['stages']):
        previous,new=stage['before'].encode(),stage['after'].encode()
        for at in reversed(stage['output_positions']):
            assert recovered[at:at+len(new)]==new;recovered=recovered[:at]+previous+recovered[at+len(new):]
    assert recovered==before[name]
    changed=[];unchanged=[]
    if name.endswith('.py'):
        a,b=T.definitions(before[name]),T.definitions(current);assert set(a)==set(b)
        changed=sorted(n for n in a if a[n]!=b[n]);unchanged=sorted(set(a)-set(changed))
    proof['files'][name]=dict(inverse=whole,changed_functions=changed,unchanged_functions=unchanged)
for name,raw in before.items():files['basis-entry-cold/'+name]=raw
files['noalias_inverse.py']=(ROOT/'noalias_inverse.py').read_bytes();files['noalias-consumer-inverse.json']=enc(proof)
assert set(files)==set(names)
lock=dict(old_lock,schema='heptatorch.noalias3485.cold-consumer-inputs.v1',profile=PROFILE,successor_source_lock_sha256=SOURCE_LOCK,files={n:pin(b) for n,b in sorted(files.items())})
files['inputs.json']=enc(lock)
for name,raw in files.items():
    if name.endswith('.py'):ast.parse(raw)
assert not OUT.exists();OUT.mkdir(parents=True)
for name,raw in files.items():
    path=OUT/name;path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb') as stream:stream.write(raw)
    path.chmod(0o644);assert path.read_bytes()==raw

K=module(OUT/'custody.py','noalias3485_actual_frozen_custody')
D=module(OUT/'derivation.py','noalias3485_actual_frozen_derivation')
_,consumer=K.bootstrap(OUT,pin(files['inputs.json'])['sha256']);outer=D.verify_outer(K,OUT)
K.need(K.same(D.derive_custody(parent_custody)[1],custody_inverse),'actual physical new-module custody proof')
old_builder=(ROOT/'basis/original-builder.py').read_bytes();adapter=(ROOT/'basis/parent-consumer/builder_adapter.py').read_bytes()
K.need(pin(old_builder)==D.ORIGINAL_BUILDER and pin(adapter)==D.PREVIOUS_ADAPTER,'whole fixed original build and adapter')
backend,backend_proof=D.derive_backend(old_builder,adapter)
artifact,artifact_proof=D.derive_artifact_reader((ROOT/'basis/parent-consumer/binding.py').read_bytes())
for name,raw in [('derived-backend.py',backend),('derived-artifact-reader.py',artifact)]:
    ast.parse(raw);path=ROOT/name
    with path.open('xb') as f:f.write(raw)
    path.chmod(0o644)
report=dict(schema='heptatorch.noalias3485.cold-source-derivation.v1',status='PASS_COMPLETE_NOALIAS_COLD_CONSUMER_SOURCE_INVERSES_ONLY',
 files=len(files),source=SOURCE,profile=PROFILE,lock=pin(files['inputs.json']),previous_lock=pin(old_lock_raw),successor_source_lock=SOURCE_LOCK,
 changed_complete_functions={n:r['changed_functions'] for n,r in proof['files'].items()},whole_original_BF_inverse=outer,
 complete_derived_backend=backend_proof,complete_derived_artifact_reader=artifact_proof,actual_frozen_consumer_inputs=consumer,
 full_source_replay_executed=False,compiler_executed=False,native_executed=False,Torch_executed=False)
with (ROOT/'cold-derivation-report.json').open('xb') as f:f.write(enc(report))
print(json.dumps({k:report[k] for k in ('status','files','source','profile','lock','changed_complete_functions')},sort_keys=True),flush=True)
