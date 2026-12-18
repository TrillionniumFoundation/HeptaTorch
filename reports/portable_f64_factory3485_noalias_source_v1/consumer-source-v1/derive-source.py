"""Create an explicit whole-inverse E48 consumer; no source or native execution."""
import ast
import hashlib
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parent
BASIS=ROOT/'basis-entry-source'
PRODUCER=Path('/tmp/heptatorch-factory3485-noalias-c10d-v1/repository/tools/current_runtime/f64_factory3485_noalias_v1')
OUT=ROOT/'repository/tools/current_runtime/portable_f64_factory3485_noalias_source_v1'
ENTRY=dict(bytes=11582524,sha256='bf03720529a4afca0dc18f7294f4b60e8335ec8c4c4ba3c87697a0dab3f262e8')
SOURCE=dict(bytes=11598882,sha256='e48c4e1a0b19e42a98ac541ee863c3770221a0101f3f802d7306eddc5113a24d')

def need(x,m):
    if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def encoded(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def git(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def write(p,b):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb') as f:f.write(b)
    p.chmod(0o644);need(p.read_bytes()==b,'whole written source')

old={str(p.relative_to(BASIS)):p.read_bytes() for p in BASIS.rglob('*') if p.is_file()}
need(len(old)==37 and pin(old['inputs.json'])==dict(bytes=6186,sha256='2c8eec9a4528dc5d05fa27eb1f1790497994a7544ba2b26e6b0e43985ddcf8f1'),'whole fixed BF consumer')
oldlock=json.loads(old['inputs.json'])
need(set(old)==set(oldlock['files'])|{'inputs.json'},'all original complete files')
for n,p in oldlock['files'].items():need(pin(old[n])==p,'original consumer '+n)
data={n:b for n,b in old.items() if n!='inputs.json'}
data.update({'basis-entry/'+n:b for n,b in old.items()})
proofs={}

def change(name,before,after,count=1):
    before=before.encode() if isinstance(before,str) else before
    after=after.encode() if isinstance(after,str) else after
    raw=data[name];need(raw.count(before)==count,'specific complete source edit '+name+': '+repr(before[:100]))
    proof=proofs.setdefault(name,dict(original=pin(old[name]),edits=[]))
    start=0
    for _ in range(count):
        at=raw.index(before,start);proof['edits'].append(dict(offset=at,before=before.decode(),after=after.decode()))
        raw=raw[:at]+after+raw[at+len(before):];start=at+len(after)
    data[name]=raw

for n in ('noalias_layer.py','noalias_replay.py'):data[n]=(ROOT/n).read_bytes()
code_names=sorted(set(data)|{'noalias-consumer-inverse.json'})
name='common.py'
for a,b in [
 ('SOURCE_DERIVED3485_ENTRY_PARAMETERS_AND_ORDERED_CONTROLS_SOURCE_ONLY','SOURCE_DERIVED3485_NOALIAS_AND_COMPLETE_ANCESTRY_SOURCE_ONLY'),
 ('SOURCE_DERIVED_FRESH_COLD_3485_ENTRY_PARAMETERS','SOURCE_DERIVED_FRESH_COLD_3485_NOALIAS'),
 ('PASS_COMPLETE_PORTABLE3485_ENTRY_PARAMETERS_SOURCE_ONLY','PASS_COMPLETE_PORTABLE3485_NOALIAS_SOURCE_ONLY'),
 ('PASS_COMPLETE_ENTRY3485_SOURCE_REPLAY_ONLY','PASS_COMPLETE_NOALIAS3485_SOURCE_REPLAY_ONLY'),
 ('heptatorch.portable3485-entry.complete-source-admission.v1','heptatorch.portable3485-noalias.complete-source-admission.v1'),
 ('SOURCE='+json.dumps(ENTRY,separators=(',',':')), 'ENTRY='+json.dumps(ENTRY,separators=(',',':'))+'\nSOURCE='+json.dumps(SOURCE,separators=(',',':'))),
 ("'entry': 11}","'entry': 11, 'noalias': 23}"),
 ("'entry': 'entry-producer'}","'entry': 'entry-producer', 'noalias': 'noalias-producer'}"),
 ('need(Path(name).name==name and name not in (".",".."),"flat fixed source input")',
  'need((name and not Path(name).is_absolute() and ".." not in Path(name).parts and "." not in Path(name).parts) if group=="noalias" else (Path(name).name==name and name not in (".","..")),"explicit fixed source input spelling")'),
 ('argument=ARGUMENT,final=SOURCE','argument=ARGUMENT,entry=ENTRY,final=SOURCE'),
 ('six complete source identities','seven complete source identities'),
 ('entry=K.load(HERE/"entry_layer.py","_entry3485_complete_consumer_inverse")\n    entry.consumer_inverse(K,HERE)',
  'entry=K.load(HERE/"noalias_layer.py","_noalias3485_complete_consumer_inverse")\n    entry.consumer_inverse(K,HERE)'),
 ('("entry","entry_module"))','("entry","entry_module"),("noalias","noalias_module"))'),
 ('for name,row in before[group].items():K.save(folder/name,K.read(Path(row["path"]),row,0o644)[0])',
  'for name,row in before[group].items():\n            target=folder/name;target.parent.mkdir(parents=True,exist_ok=True)\n            K.save(target,K.read(Path(row["path"]),row,0o644)[0])')]:change(name,a,b)
oldline=next(s for s in data[name].decode().splitlines() if s.startswith('CODE_FILES='))
change(name,oldline,'CODE_FILES={'+','.join(repr(n) for n in code_names)+'}')

fixed=json.loads(old['fixed-inputs.json']);fixed['source']=SOURCE
rows={}
for p in sorted(PRODUCER.rglob('*')):
    if p.is_file() and p.name!='README.md':
        b=p.read_bytes();rows[str(p.relative_to(PRODUCER))]=dict(pin(b),git_blob=git(b))
need(len(rows)==23,'all complete new source and original outer files')
fixed['groups']['noalias']=rows
change('fixed-inputs.json',old['fixed-inputs.json'],encoded(fixed))

name='source.py'
for a,b,n in [
 ("'compatibility_module','entry_module')","'compatibility_module','entry_module','noalias_module')",1),
 ('f64-autograd-factory3485-entry-v1','f64-autograd-factory3485-noalias-v1',1),
 ('hiafactory3485entry','hiafactory3485noalias',1),
 ('heptatorch.entry3485.','heptatorch.noalias3485.',3),
 ('PENDING_INDEPENDENT_ENTRY3485_COLD_CONSUMER_AND_TWO_ACTUAL_BUILDS','PENDING_INDEPENDENT_NOALIAS3485_COLD_CONSUMER_AND_TWO_ACTUAL_BUILDS',1),
 ('argument_source=C.ARGUMENT,parent_source=C.PARENT','argument_source=C.ARGUMENT,entry_source=C.ENTRY,parent_source=C.PARENT',1),
 ('complete_final_source_stages=9,complete_final_cli_readbacks_required=8','complete_final_source_stages=11,complete_final_cli_readbacks_required=10',1),
 ('fixed_added_source_files=65','fixed_added_source_files=88',1),
 ("('argument_source',C.ARGUMENT),('fe_source',C.FE)","('argument_source',C.ARGUMENT),('entry_source',C.ENTRY),('fe_source',C.FE)",1),
 ("('complete_final_source_stages',9)","('complete_final_source_stages',11)",1),
 ("('complete_final_cli_readbacks_required',8),('fixed_added_source_files',65)","('complete_final_cli_readbacks_required',10),('fixed_added_source_files',88)",1),
 ('all ten final source processes','all twelve final source processes',1),
 ('all eight final original reports reproduced in full','all ten final original reports reproduced in full',1),
 ('fe_source=C.FE,argument_source=C.ARGUMENT,','fe_source=C.FE,argument_source=C.ARGUMENT,entry_source=C.ENTRY,',1),
 ('FAIL_COMPLETE_ENTRY3485_SOURCE_PREPARATION','FAIL_COMPLETE_NOALIAS3485_SOURCE_PREPARATION',1)]:change(name,a,b,n)

name='entry_layer.py'
change(name,"directory=out/'source-output';producer=out/'entry-producer'","directory=out/'entry-output';producer=out/'entry-producer'")
change(name,'C.SOURCE','C.ENTRY',2)

name='layers.py'
change(name,"fe=out/'fe-output/source.hepta';argument_result=out/'argument-output/aggregate.hepta';final=out/'source-output/aggregate.hepta'",
 "fe=out/'fe-output/source.hepta';argument_result=out/'argument-output/aggregate.hepta';entry_result=out/'entry-output/aggregate.hepta';final=out/'source-output/aggregate.hepta'\n    noalias=K.load(Path(__file__).resolve().parent/'noalias_layer.py','_noalias3485_declared_outputs')")
change(name,"out/'entry-producer/source.py',['--parent',str(argument_result)],out/'source-output'","out/'entry-producer/source.py',['--parent',str(argument_result)],out/'entry-output'")
change(name,"      'final-fe-domain':row(",
 "      'noalias-source':row(out/'noalias-producer/source.py',['--parent',str(entry_result)],out/'source-output',noalias.SOURCE_FILES,'noalias-source'),\n      'noalias-controls':row(out/'noalias-producer/controls.py',['--producer',str(out/'noalias-producer/source.py'),'--parent',str(entry_result),'--candidate',str(final)],out/'noalias-controls-output',noalias.CONTROL_FILES,'noalias-controls'),\n      'final-fe-domain':row(")
change(name,"    if name=='entry-source':return C.fixed(K)['groups']['entry'][path.name]",
 "    if name.startswith('noalias-'):return C.fixed(K)['groups']['noalias'][path.name]\n    if name=='entry-source':return C.fixed(K)['groups']['entry'][path.name]")
change(name,"        if name=='entry-source':\n            entry_reader=", "        if name.startswith('noalias-'):\n            noalias_reader=K.load(Path(__file__).resolve().parent/'noalias_replay.py','_noalias3485_original_output_reader')\n            values[name]=noalias_reader.execute(K,Path(argv[4]),script_pin(C,K,out,name,spec,version),argv,target,\n                set(spec['files']),K.read(out/'processes'/name/'stdout',mode=0o644)[0],spec['kind'])\n        elif name=='entry-source':\n            entry_reader=")
change(name,"len(values)==8,'all eight complete original final CLI readbacks'","len(values)==10,'all ten complete original final CLI readbacks'")
change(name,"('argument-output/aggregate.hepta',C.ARGUMENT),('source-output/aggregate.hepta',C.SOURCE)",
 "('argument-output/aggregate.hepta',C.ARGUMENT),('entry-output/aggregate.hepta',C.ENTRY),('source-output/aggregate.hepta',C.SOURCE)")
change(name,"list(bodies[0])==list(bodies[1])==list(bodies[2])==list(bodies[3]) and len(bodies[0])==3485",
 "list(bodies[0])==list(bodies[1])==list(bodies[2])==list(bodies[3])==list(bodies[4]) and len(bodies[0])==3485")
change(name,'all four complete ordered function inventories','all five complete ordered function inventories')
change(name,"    recovered,entry_inverse=M.inverse(raw[3])", "    N=K.load(out/'noalias-producer/source.py','_noalias3485_complete_command_inverse')\n    noalias_parent,noalias_inverse=N.inverse(raw[4]);noalias_candidate,noalias_forward=N.transform(raw[3])\n    K.need(noalias_parent==raw[3] and noalias_candidate==raw[4]\n        and [n for n in bodies[3] if bodies[3][n]!=bodies[4][n]]==['command'],\n        'entire one-command noalias forward and inverse and all other 3484 functions')\n    recovered,entry_inverse=M.inverse(noalias_parent)")
change(name,"K.same(parser.pin(bodies[3][n]),row['pin'])","K.same(parser.pin(bodies[4][n]),row['pin'])")
change(name,'for n,b in bodies[3].items()','for n,b in bodies[4].items()')
change(name,"complete_entry_forward=entry_forward,complete_entry_inverse=entry_inverse,",
 "complete_entry_forward=entry_forward,complete_entry_inverse=entry_inverse,\n        complete_noalias_forward=noalias_forward,complete_noalias_inverse=noalias_inverse,exact_noalias_changed_functions=['command'],")
change(name,"('fe-producer','argument-source','argument-controls','entry-source')", "('fe-producer','argument-source','argument-controls','entry-source','noalias-source','noalias-controls')")
change(name,"    entry=E.complete(C,K,out,reports['entry-source'])", "    entry=E.complete(C,K,out,reports['entry-source'])\n    N=K.load(Path(__file__).resolve().parent/'noalias_layer.py','_noalias3485_complete_original_source_relation')\n    noalias=N.complete(C,K,out,reports['noalias-source'],reports['noalias-controls'])")
change(name,'complete_original_entry_source=entry,','complete_original_entry_source=entry,complete_original_noalias_source=noalias,')

name='support.py'
for a,b,n in [
 (str(ENTRY['bytes']),str(SOURCE['bytes']),1),(ENTRY['sha256'],SOURCE['sha256'],1),
 ('hiafactory3485entry','hiafactory3485noalias',1),
 ('f64-autograd-factory3485-entry-v1','f64-autograd-factory3485-noalias-v1',2),
 ('heptatorch.entry3485.','heptatorch.noalias3485.',3),
 ('PASS_COMPLETE_ENTRY3485_THIRTY_UNITS_SOURCE_ONLY','PASS_COMPLETE_NOALIAS3485_THIRTY_UNITS_SOURCE_ONLY',1)]:change(name,a,b,n)

def fullproof(before,after,label):
    return dict(original=pin(before),derived=pin(after),edits=[dict(offset=0,before=before.decode(),after=after.decode())],
                whole_inverse=True,scope=label)
change('support-inverse.json',old['support-inverse.json'],encoded(fullproof(data['basis-factory-support.py'],data['support.py'],'complete support consumer with unchanged original helper predicates')))
change('source.py',"COMMON_SHA='"+pin(old['common.py'])['sha256']+"'","COMMON_SHA='"+pin(data['common.py'])['sha256']+"'")

for name,proof in proofs.items():
    derived=data[name];restored=derived
    for row in reversed(proof['edits']):
        i=row['offset'];before=row['before'].encode();after=row['after'].encode()
        need(restored[i:i+len(after)]==after,'whole inverse position')
        restored=restored[:i]+before+restored[i+len(after):]
    need(restored==old[name],'whole BF inverse '+name)
    proof.update(derived=pin(derived),whole_inverse=True)
    if name.endswith('.py'):
        def functions(raw):return {n.name:ast.dump(n,include_attributes=False) for n in ast.parse(raw).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
        left,right=functions(old[name]),functions(derived)
        need(set(left)==set(right),'no original helper omitted '+name)
        proof['changed_definitions']=[n for n in left if left[n]!=right[n]]
        proof['unchanged_complete_definitions']=[n for n in left if left[n]==right[n]]
data['noalias-consumer-inverse.json']=encoded(dict(schema='heptatorch.noalias3485.complete-BF-consumer-inverse.v1',files=proofs,
    all_original_output_comparisons_retained=True,all_original_source_layers_retained=True,
    historical_or_numerical_qualification_transferred=False))
need(set(proofs)=={'common.py','source.py','layers.py','entry_layer.py','fixed-inputs.json','support.py','support-inverse.json'},'seven explicit complete changes')
need(set(data)==set(code_names),'complete source consumer closure')
for name,raw in data.items():
    if name.endswith('.py'):ast.parse(raw,filename=name)
lock=dict(oldlock);lock['profile']='SOURCE_DERIVED3485_NOALIAS_AND_COMPLETE_ANCESTRY_SOURCE_ONLY'
lock['files']={n:pin(data[n]) for n in sorted(data)}
lock['source_chain']=dict(oldlock['source_chain'],entry=ENTRY,final=SOURCE)
data['inputs.json']=encoded(lock)
need(not OUT.exists(),'fresh noalias consumer directory')
for name,raw in data.items():write(OUT/name,raw)
report=dict(status='PASS_COMPLETE_NOALIAS_CONSUMER_DERIVATION_ONLY',files=len(data),source=SOURCE,entry_parent=ENTRY,
            source_lock=pin(data['inputs.json']),production={n:dict(pin(b),git_blob=git(b)) for n,b in sorted(data.items())},
            whole_BF_consumer_inverse=proofs,source_gate_executed=False,compiler_executed=False,native_executed=False)
write(ROOT/'source-derivation.json',encoded(report))
print(json.dumps({k:report[k] for k in ('status','files','source','source_lock')},sort_keys=True))
