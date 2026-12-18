"""Derive a separate entry-parameter cold consumer from all complete ordered inputs."""
from pathlib import Path
import ast,hashlib,importlib.util,json,sys
ROOT=Path('/tmp/heptatorch-final3485-entry-cold-c10d-v1')
OLD=ROOT/'old-cold'
OUT=ROOT/'repository/tools/current_runtime/portable_f64_factory3485_entry_cold_v1'
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def enc(value):return (json.dumps(value,sort_keys=True,indent=2)+'\n').encode()
def module(path,name):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec)
    exec(compile(path.read_bytes(),str(path),'exec',dont_inherit=True,optimize=0),m.__dict__);return m
old_lock_raw=(OLD/'inputs.json').read_bytes()
assert pin(old_lock_raw)==dict(bytes=2500,sha256='89f7ce834da659844c4ea4998d39c5d4a0745a205394bac4cedc75d87cd624dd')
old_lock=json.loads(old_lock_raw)
before={n:(OLD/n).read_bytes() for n in old_lock['files']}
assert all(pin(before[n])==p for n,p in old_lock['files'].items())
before['inputs.json']=old_lock_raw
D0=module(OLD/'derivation.py','entry3485_fixed_ordered_derivation')
T=D0.basis().basis()
files={n:b for n,b in before.items() if n!='inputs.json'}
changes={}
def replace(name,left,right,count=None):
    assert isinstance(left,str) and isinstance(right,str) and left!=right
    if count is None:count=files[name].count(left.encode())
    assert count>0 and files[name].count(left.encode())==count,(name,left,count)
    files[name],proof=T.transform(files[name],[(left,right,count)])
    changes.setdefault(name,[]).extend(proof['stages'])
def assign(name,label,value):
    raw=files[name];lines=raw.splitlines(keepends=True)
    nodes=[n for n in ast.parse(raw).body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id==label for t in n.targets)]
    assert len(nodes)==1
    n=nodes[0];old=b''.join(lines[n.lineno-1:n.end_lineno]).decode()
    replace(name,old,label+' = '+value+'\n',1)
SOURCE={'bytes':11582524,'sha256':'bf03720529a4afca0dc18f7294f4b60e8335ec8c4c4ba3c87697a0dab3f262e8'}
ARGUMENT={'bytes':11582508,'sha256':'8c029f6c60b42868399a68e35f25742d3d593ad6635427e83d4c4cb6b65bb84f'}
SOURCE_LOCK='2c8eec9a4528dc5d05fa27eb1f1790497994a7544ba2b26e6b0e43985ddcf8f1'
PROFILE='SOURCE_DERIVED_FRESH_COLD_3485_ENTRY_PARAMETERS'
names=sorted(set(files)|{'basis-ordered-cold/'+n for n in before}|{'entry_inverse.py','entry-consumer-inverse.json'})
assert len(names)==31
mapping=[
('8c029f6c60b42868399a68e35f25742d3d593ad6635427e83d4c4cb6b65bb84f',SOURCE['sha256']),
('11582508','11582524'),
('SOURCE_DERIVED_FRESH_COLD_3485_FINAL_FE_AND_ARGUMENT',PROFILE),
('be8e84b8f751c0b5cd89f71a2404c122fd939b345c264987bd98c9246b014c31',SOURCE_LOCK),
('factory3485_final_source_derived_cold','factory3485_entry_source_derived_cold'),
('hiafactory3485final','hiafactory3485entry'),
('f64-autograd-factory3485-final-v1','f64-autograd-factory3485-entry-v1'),
('heptatorch.final3485','heptatorch.entry3485'),
('PASS_COMPLETE_FRESH3485_FINAL_NATIVE_ARTIFACTS_ONLY','PASS_COMPLETE_FRESH3485_ENTRY_NATIVE_ARTIFACTS_ONLY'),
('FINAL3485','ENTRY3485'),
('SOURCE_DERIVED3485_FINAL_FE_AND_ARGUMENT_ORDERED_CONTROLS_SOURCE_ONLY','SOURCE_DERIVED3485_ENTRY_PARAMETERS_AND_ORDERED_CONTROLS_SOURCE_ONLY')
]
for name in ('custody.py','derivation.py','build.py','binding.py'):
    for a,b in mapping:
        if a.encode() in files[name]:replace(name,a,b)
replace('custody.py','SOURCE = '+repr(SOURCE),'ARGUMENT_SOURCE = '+repr(ARGUMENT)+'\nSOURCE = '+repr(SOURCE),1)
replace('derivation.py','SOURCE='+repr(SOURCE),'ARGUMENT='+repr(ARGUMENT)+'\nSOURCE='+repr(SOURCE),1)
assign('custody.py','CODE_FILES','set('+repr(names)+')')
assign('derivation.py','CODE_FILES',repr(names))
replace('derivation.py',"'\\nFE_SOURCE = '+repr(FE)+'\\nSOURCE = '+repr(SOURCE)",
        "'\\nFE_SOURCE = '+repr(FE)+'\\nARGUMENT_SOURCE = '+repr(ARGUMENT)+'\\nSOURCE = '+repr(SOURCE)",1)
replace('derivation.py','"""Final8c cold provenance layered over the unchanged complete factory reader."""',
        '"""Entry-parameter cold provenance retaining every complete ordered predecessor."""',1)
replace('derivation.py','    return {"schema":"heptatorch.entry3485.complete-outer-producer-chain.v1",',
        '    E=K.load(directory/"entry_inverse.py","entry3485_exact_ordered_cold_predecessor")\n    ordered=E.verify(K,directory)\n    return {"complete_ordered_predecessor_inverse":ordered,"schema":"heptatorch.entry3485.complete-outer-producer-chain.v1",',1)
common=(ROOT/'source-consumer/common.py').read_bytes()
assert pin(common)==dict(bytes=8258,sha256='0cf99ebec3cd7f6f382f20f2a849941436e4df0a760c1807fe4d0535589eb116')
assign('build.py','SUCCESSOR_COMMON',repr(pin(common)))
for name in ('build.py','binding.py'):
    for a,b in [
      ('("complete_final_source_stages",8)','("complete_final_source_stages",9)'),
      ('("complete_final_source_stages", 8)','("complete_final_source_stages", 9)'),
      ('"complete_final_source_stages": 8','"complete_final_source_stages": 9'),
      ('("complete_final_cli_readbacks_required",7)','("complete_final_cli_readbacks_required",8)'),
      ('("complete_final_cli_readbacks", 7)','("complete_final_cli_readbacks", 8)'),
      ('"complete_final_cli_readbacks": 7','"complete_final_cli_readbacks": 8'),
      ('("fixed_added_source_files",54)','("fixed_added_source_files",65)'),
      ('("additional_final_source_files", 54)','("additional_final_source_files", 65)'),
      ('"additional_final_source_files": 54','"additional_final_source_files": 65'),
      ('all54 final source inputs','all65 final source inputs'),
      ('additional54 complete source results','additional65 complete source results'),
      ('heptatorch.entry3485.complete-source-replay.v2','heptatorch.entry3485.complete-source-replay.v1'),
      ('all five independent whole-source roles','all six independent whole-source roles'),
      ('all complete five-source boundaries','all complete six-source boundaries'),
    ]:
        if a.encode() in files[name]:replace(name,a,b)
replace('build.py','("source",K.SOURCE),("fe_source",K.FE_SOURCE)',
        '("source",K.SOURCE),("argument_source",K.ARGUMENT_SOURCE),("fe_source",K.FE_SOURCE)',2)
replace('build.py','"argument_module","compatibility_module"):',
        '"argument_module","compatibility_module","entry_module"):',1)
replace('build.py','"argument_controls","compatibility_module")',
        '"argument_controls","compatibility_module","entry_module")',2)
replace('build.py','"argument_controls","compatibility_module","expected_parent_report_sha256"',
        '"argument_controls","compatibility_module","entry_module","expected_parent_report_sha256"',1)
replace('build.py','"argument-controls","final-fe-domain"}',
        '"argument-controls","entry-source","final-fe-domain"}',1)
replace('build.py','all seven complete final original CLI readbacks','all eight complete final original CLI readbacks',1)
replace('build.py',"'compatibility_module_root': p['compatibility_module']",
        "'compatibility_module_root': p['compatibility_module'], 'entry_module_root': p['entry_module']",1)
replace('build.py','"factory_source": K.FACTORY_SOURCE, "fe_source": K.FE_SOURCE',
        '"factory_source": K.FACTORY_SOURCE, "fe_source": K.FE_SOURCE, "argument_source": K.ARGUMENT_SOURCE',1)
replace('binding.py',"('compatibility_module_root', 'compatibility_module')):",
        "('compatibility_module_root', 'compatibility_module'),('entry_module_root','entry_module')):",1)
replace('binding.py','K.same(top["fe_source"], K.FE_SOURCE),',
        'K.same(top["fe_source"], K.FE_SOURCE) and K.same(top["argument_source"], K.ARGUMENT_SOURCE),',1)
replace('binding.py','entire original factory and FE source identities','entire original factory, FE, and argument source identities',1)
replace('binding.py','"factory_source": K.FACTORY_SOURCE, "fe_source": K.FE_SOURCE',
        '"factory_source": K.FACTORY_SOURCE, "fe_source": K.FE_SOURCE, "argument_source": K.ARGUMENT_SOURCE',1)

import types
D=types.ModuleType('entry3485_generation_context')
D.__file__=str(OLD/'derivation.py')
exec(compile(files['derivation.py'],str(OLD/'derivation.py')+':explicit-entry-source-derivation','exec',dont_inherit=True,optimize=0),D.__dict__)
parent_custody=(ROOT/'basis/parent-consumer/custody.py').read_bytes()
assert pin(parent_custody)==D.PREVIOUS_CUSTODY
custody,custody_inverse=D.derive_custody(parent_custody)
assert custody==files['custody.py'],'complete custody derivation differs'
replace('custody-inverse.json',files['custody-inverse.json'].decode(),enc(custody_inverse).decode(),1)
for name in ('build.py','binding.py'):
    assign(name,'CUSTODY_SHA256',repr(pin(custody)['sha256']))
old_outer=json.loads(before['producer-inverses.json'])
new_outer=dict(schema='heptatorch.entry3485.outer-producer-inverses.v1',files={},scope='COMPLETE_SOURCE_BYTES_ONLY_NO_EXECUTION_TRANSFER')
for name in ('build.py','binding.py'):
    prior=old_outer['files'][name]['inverse']
    specs=[(x['before'],x['after'],x['count']) for x in prior['stages']+changes[name]]
    base=before['basis-factory-cold/'+name]
    derived,proof=T.transform(base,specs)
    assert derived==files[name]
    a,b=T.definitions(base),T.definitions(derived)
    assert set(a)==set(b)
    changed={n for n in a if a[n]!=b[n]}
    assert changed==D.OUTER_CHANGED[name],(name,changed,D.OUTER_CHANGED[name])
    new_outer['files'][name]=dict(inverse=proof,changed_complete_functions=sorted(changed),unchanged_complete_functions=sorted(set(a)-changed))
replace('producer-inverses.json',files['producer-inverses.json'].decode(),enc(new_outer).decode(),1)
proof=dict(schema='heptatorch.entry3485.complete-ordered-cold-source-inverse.v1',files={},historical_execution_transferred=False)
assert set(changes)=={'custody.py','derivation.py','build.py','binding.py','custody-inverse.json','producer-inverses.json'}
for name,stages in changes.items():
    current,whole=T.transform(before[name],[(s['before'],s['after'],s['count']) for s in stages])
    assert current==files[name]
    recovered=current
    for stage in reversed(whole['stages']):
        old,new=stage['before'].encode(),stage['after'].encode()
        for at in reversed(stage['output_positions']):
            assert recovered[at:at+len(new)]==new
            recovered=recovered[:at]+old+recovered[at+len(new):]
    assert recovered==before[name]
    changed=[];unchanged=[]
    if name.endswith('.py'):
        a,b=T.definitions(before[name]),T.definitions(current);assert set(a)==set(b)
        changed=sorted(n for n in a if a[n]!=b[n]);unchanged=sorted(set(a)-set(changed))
    proof['files'][name]=dict(inverse=whole,changed_functions=changed,unchanged_functions=unchanged)
for name,raw in before.items():files['basis-ordered-cold/'+name]=raw
files['entry_inverse.py']=(ROOT/'entry_inverse.py').read_bytes()
files['entry-consumer-inverse.json']=enc(proof)
assert set(files)==set(names)
lock=dict(old_lock,schema='heptatorch.entry3485.cold-consumer-inputs.v1',profile=PROFILE,successor_source_lock_sha256=SOURCE_LOCK,files={n:pin(b) for n,b in sorted(files.items())})
files['inputs.json']=enc(lock)
for name,raw in files.items():
    if name.endswith('.py'):ast.parse(raw)
assert not OUT.exists();OUT.mkdir(parents=True)
for name,raw in files.items():
    path=OUT/name;path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb') as stream:stream.write(raw)
    path.chmod(0o644);assert path.read_bytes()==raw
K=module(OUT/'custody.py','entry3485_actual_frozen_custody')
D=module(OUT/'derivation.py','entry3485_actual_frozen_derivation')
_,consumer=K.bootstrap(OUT,pin(files['inputs.json'])['sha256'])
outer=D.verify_outer(K,OUT)
K.need(K.same(D.derive_custody(parent_custody)[1],custody_inverse),'actual physical new-module custody proof')
old_builder=(ROOT/'basis/original-builder.py').read_bytes()
adapter=(ROOT/'basis/parent-consumer/builder_adapter.py').read_bytes()
K.need(pin(old_builder)==D.ORIGINAL_BUILDER and pin(adapter)==D.PREVIOUS_ADAPTER,'whole fixed original build and adapter')
backend,backend_proof=D.derive_backend(old_builder,adapter)
artifact,artifact_proof=D.derive_artifact_reader((ROOT/'basis/parent-consumer/binding.py').read_bytes())
for name,raw in [('derived-backend.py',backend),('derived-artifact-reader.py',artifact)]:
    ast.parse(raw);(ROOT/name).write_bytes(raw);(ROOT/name).chmod(0o644)
report=dict(schema='heptatorch.entry3485.cold-source-derivation.v1',status='PASS_COMPLETE_ENTRY_COLD_CONSUMER_SOURCE_INVERSES_ONLY',files=len(files),source=SOURCE,profile=PROFILE,lock=pin(files['inputs.json']),previous_lock=pin(old_lock_raw),successor_source_lock=SOURCE_LOCK,changed_complete_functions={n:r['changed_functions'] for n,r in proof['files'].items()},whole_original_ordered_inverse=outer,complete_derived_backend=backend_proof,complete_derived_artifact_reader=artifact_proof,actual_frozen_consumer_inputs=consumer,full_source_replay_executed=False,compiler_executed=False,native_executed=False,Torch_executed=False)
(ROOT/'derivation-report.json').write_bytes(enc(report))
print(json.dumps({k:report[k] for k in ('status','files','source','profile','lock','changed_complete_functions')},sort_keys=True),flush=True)

