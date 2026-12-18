from pathlib import Path
import ast,hashlib,json
ROOT=Path('/dev/shm/heptatorch-final3485-entry-source-c10d-v1')
BASE=Path('/dev/shm/heptatorch-final3485-control-order-c10d-v1/repository/tools/current_runtime/portable_f64_factory3485_final_source_v2')
OUT=ROOT/'repository/tools/current_runtime/portable_f64_factory3485_entry_source_v1'
OLD_SHA='8c029f6c60b42868399a68e35f25742d3d593ad6635427e83d4c4cb6b65bb84f'
NEW_SHA='bf03720529a4afca0dc18f7294f4b60e8335ec8c4c4ba3c87697a0dab3f262e8'
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def enc(x):return (json.dumps(x,sort_keys=True,indent=2)+'\n').encode()
lock_raw=(BASE/'inputs.json').read_bytes()
assert pin(lock_raw)==dict(bytes=3145,sha256='be8e84b8f751c0b5cd89f71a2404c122fd939b345c264987bd98c9246b014c31')
lock=json.loads(lock_raw);before={n:(BASE/n).read_bytes() for n in lock['files']}
assert all(pin(before[n])==r for n,r in lock['files'].items())
before['inputs.json']=lock_raw
files={n:b for n,b in before.items() if n!='inputs.json'};edits={}
def replace(name,old,new,count=1):
    old=old.encode() if isinstance(old,str) else old
    new=new.encode() if isinstance(new,str) else new
    assert old!=new and files[name].count(old)==count,(name,old[:100],files[name].count(old),count)
    start=0
    for _ in range(count):
        at=files[name].index(old,start)
        edits.setdefault(name,[]).append(dict(offset=at,before=old.decode(),after=new.decode()))
        files[name]=files[name][:at]+new+files[name][at+len(old):];start=at+len(new)
def whole(name,new):replace(name,files[name],new)
def function(name,label,new):
    raw=files[name];lines=raw.splitlines(keepends=True)
    nodes=[n for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef) and n.name==label]
    assert len(nodes)==1
    node=nodes[0];old=b''.join(lines[node.lineno-1:node.end_lineno])
    replace(name,old,new)
def assignment(name,label,value):
    raw=files[name];lines=raw.splitlines(keepends=True)
    nodes=[n for n in ast.parse(raw).body if isinstance(n,ast.Assign) and len(n.targets)==1 and isinstance(n.targets[0],ast.Name) and n.targets[0].id==label]
    assert len(nodes)==1
    node=nodes[0];old=b''.join(lines[node.lineno-1:node.end_lineno])
    replace(name,old,(label+'='+('{' + ','.join(repr(x) for x in sorted(value)) + '}' if isinstance(value,set) else repr(value))+'\n').encode())
source_chain=dict(lock['source_chain'])
source_chain['argument']=source_chain['final']
source_chain['final']=dict(bytes=11582524,sha256=NEW_SHA)
new_names=set(files)|{'basis-v2/'+n for n in before}|{'entry_layer.py','entry_replay.py','entry-consumer-inverse.json'}
assignment('common.py','CODE_FILES',new_names)
assignment('common.py','PROFILE','SOURCE_DERIVED3485_ENTRY_PARAMETERS_AND_ORDERED_CONTROLS_SOURCE_ONLY')
assignment('common.py','COLD_PROFILE','SOURCE_DERIVED_FRESH_COLD_3485_ENTRY_PARAMETERS')
assignment('common.py','STATUS','PASS_COMPLETE_PORTABLE3485_ENTRY_PARAMETERS_SOURCE_ONLY')
assignment('common.py','VERIFY_STATUS','PASS_COMPLETE_ENTRY3485_SOURCE_REPLAY_ONLY')
assignment('common.py','SCHEMA','heptatorch.portable3485-entry.complete-source-admission.v1')
replace('common.py','SOURCE={"bytes":11582508,"sha256":"'+OLD_SHA+'"}',
        'ARGUMENT={"bytes":11582508,"sha256":"'+OLD_SHA+'"}\nSOURCE={"bytes":11582524,"sha256":"'+NEW_SHA+'"}')
groups=ast.literal_eval(next(n.value for n in ast.parse(files['common.py']).body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='GROUPS' for t in n.targets)))
groups['entry']=11;assignment('common.py','GROUPS',groups)
copy_groups=ast.literal_eval(next(n.value for n in ast.parse(files['common.py']).body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='COPY_GROUPS' for t in n.targets)))
copy_groups['entry']='entry-producer';assignment('common.py','COPY_GROUPS',copy_groups)
replace('common.py','dict(base=BASE,e891=PARENT,factory=FACTORY,fe=FE,final=SOURCE)',
        'dict(base=BASE,e891=PARENT,factory=FACTORY,fe=FE,argument=ARGUMENT,final=SOURCE)')
replace('common.py','"five complete source identities"','"six complete source identities"')
replace('common.py','    order=K.load(HERE/"control_order.py","_final3485_control_order_consumer_inverse")\n    order.consumer_inverse(K,HERE)\n',
        '    entry=K.load(HERE/"entry_layer.py","_entry3485_complete_consumer_inverse")\n    entry.consumer_inverse(K,HERE)\n')
replace('common.py','("compatibility","compatibility_module")):', '("compatibility","compatibility_module"),("entry","entry_module")):')
manifest=json.loads((ROOT/'entry-producer-manifest.json').read_bytes())
fixed=json.loads(files['fixed-inputs.json']);fixed['source']=source_chain['final']
fixed['groups']['entry']={n:r for n,r in manifest.items() if n!='controls.py'}
assert len(fixed['groups']['entry'])==11
whole('fixed-inputs.json',enc(fixed))


replace('source.py',"'argument_controls','compatibility_module')","'argument_controls','compatibility_module','entry_module')")
replace('source.py',"'f64-autograd-factory3485-final-v1'","'f64-autograd-factory3485-entry-v1'")
replace('source.py',"'hiafactory3485final'","'hiafactory3485entry'")
replace('source.py',"'heptatorch.final3485.complete-source-plan.v2'","'heptatorch.entry3485.complete-source-plan.v1'")
replace('source.py',"'heptatorch.final3485.fresh-cold-recipe-not-executed.v1'","'heptatorch.entry3485.fresh-cold-recipe-not-executed.v1'")
replace('source.py',"'PENDING_INDEPENDENT_FINAL3485_COLD_CONSUMER_AND_TWO_ACTUAL_BUILDS'","'PENDING_INDEPENDENT_ENTRY3485_COLD_CONSUMER_AND_TWO_ACTUAL_BUILDS'")
replace('source.py','factory_source=C.FACTORY,parent_source=C.PARENT','factory_source=C.FACTORY,argument_source=C.ARGUMENT,parent_source=C.PARENT')
replace('source.py',"('source',C.SOURCE),('fe_source',C.FE)","('source',C.SOURCE),('argument_source',C.ARGUMENT),('fe_source',C.FE)")
replace('source.py','complete_final_source_stages=8,complete_final_cli_readbacks_required=7','complete_final_source_stages=9,complete_final_cli_readbacks_required=8')
replace('source.py','fixed_added_source_files=54','fixed_added_source_files=65')
replace('source.py',"('complete_final_source_stages',8)","('complete_final_source_stages',9)")
replace('source.py',"('complete_final_cli_readbacks_required',7),('fixed_added_source_files',54)","('complete_final_cli_readbacks_required',8),('fixed_added_source_files',65)")
replace('source.py',"'all nine final source processes'","'all ten final source processes'")
replace('source.py',"'all seven final original reports reproduced in full'","'all eight final original reports reproduced in full'")
replace('source.py',"'heptatorch.final3485.complete-source-replay.v2'","'heptatorch.entry3485.complete-source-replay.v1'")
replace('source.py','base_source=C.BASE,factory_source=C.FACTORY,fe_source=C.FE,','base_source=C.BASE,factory_source=C.FACTORY,fe_source=C.FE,argument_source=C.ARGUMENT,')
replace('source.py',"'FAIL_COMPLETE_FINAL3485_SOURCE_PREPARATION'","'FAIL_COMPLETE_ENTRY3485_SOURCE_PREPARATION'")
function('layers.py','interpreter',b"""def interpreter(K):
    path=Path('/tmp/heptatorch-python31216-runtime-desktop-c10d-v1/runtime/bin/python3.12')
    K.need(sys.implementation.name=='cpython' and sys.version_info[:3]==(3,12,16)
        and sys.executable==str(path) and path.resolve(strict=True)==path,
        'the explicit actual CPython3.12.16 source executable and canonical alias')
    K.read(path,{'bytes':13363368,'sha256':'ffa91f4fb142089dcfe1b2b874ce8641ef1a6f55c2505b8a81ca687ed7b8e796'},0o755)
    return 'original312'
""")
replace('layers.py',"fe=out/'fe-output/source.hepta';final=out/'source-output/aggregate.hepta'",
        "fe=out/'fe-output/source.hepta';argument_result=out/'argument-output/aggregate.hepta';final=out/'source-output/aggregate.hepta'")
replace('layers.py',"'argument-source':row(argument,['--parent',str(fe)],out/'source-output'",
        "'argument-source':row(argument,['--parent',str(fe)],out/'argument-output'")
replace('layers.py',"['--producer',str(argument),'--parent',str(fe),'--candidate',str(final)]",
        "['--producer',str(argument),'--parent',str(fe),'--candidate',str(argument_result)]")
replace('layers.py',"      'final-fe-domain':row(",
        "      'entry-source':row(out/'entry-producer/source.py',['--parent',str(argument_result)],out/'source-output',{'parent8c029.hepta','aggregate.hepta','parent8c029.hepta.gz','aggregate.hepta.gz','entry-parameters.json','function-provenance.json','report.json'},'entry-source'),\n      'final-fe-domain':row(")
replace('layers.py',"    if name=='final-fe-domain':return",
        "    if name=='entry-source':return C.fixed(K)['groups']['entry'][path.name]\n    if name=='final-fe-domain':return")
replace('layers.py',"        values[name]=reader.execute(K,Path(argv[4]),script_pin(C,K,out,name,spec,version),argv,target,\n            set(spec['files']),K.read(out/'processes'/name/'stdout',mode=0o644)[0],spec['kind'])",
        "        if name=='entry-source':\n            entry_reader=K.load(Path(__file__).resolve().parent/'entry_replay.py','_entry3485_unchanged_CLI_output_reader')\n            values[name]=entry_reader.execute(K,Path(argv[4]),script_pin(C,K,out,name,spec,version),argv,target,\n                set(spec['files']),K.read(out/'processes'/name/'stdout',mode=0o644)[0])\n        else:\n            values[name]=reader.execute(K,Path(argv[4]),script_pin(C,K,out,name,spec,version),argv,target,\n                set(spec['files']),K.read(out/'processes'/name/'stdout',mode=0o644)[0],spec['kind'])")
replace('layers.py',"len(values)==7,'all seven complete original final CLI readbacks'","len(values)==8,'all eight complete original final CLI readbacks'")
replace('layers.py',"('fe-producer','argument-source','argument-controls')","('fe-producer','argument-source','argument-controls','entry-source')")
replace('layers.py',"static_gate(K,a['gates']['original_static_gates'],C.SOURCE)","static_gate(K,a['gates']['original_static_gates'],C.ARGUMENT)")
replace('layers.py',"    return dict(complete_original_reports=reports,whole_original_output_censuses=censuses,",
        "    E=K.load(Path(__file__).resolve().parent/'entry_layer.py','_entry3485_complete_original_entry_proof')\n    entry=E.complete(C,K,out,reports['entry-source'])\n    return dict(complete_original_reports=reports,whole_original_output_censuses=censuses,complete_original_entry_source=entry,")
function('layers.py','body_chain',(ROOT/'new-body-chain.py').read_bytes())


replacements=[(OLD_SHA,NEW_SHA),('11582508','11582524'),('hiafactory3485final','hiafactory3485entry'),('f64-autograd-factory3485-final-v1','f64-autograd-factory3485-entry-v1'),('FINAL3485','ENTRY3485'),('heptatorch.final3485','heptatorch.entry3485')]
for a,b in replacements:replace('support.py',a,b,files['support.py'].count(a.encode()))
support=json.loads(before['support-inverse.json'])
for row in support['edits']:
    for a,b in replacements:row['after']=row['after'].replace(a,b)
current=files['basis-factory-support.py']
for row in support['edits']:
    at=row['offset'];a=row['before'].encode();b=row['after'].encode()
    assert current[at:at+len(a)]==a
    current=current[:at]+b+current[at+len(a):]
assert current==files['support.py']
support['derived']=pin(current)
whole('support-inverse.json',enc(support))
assignment('source.py','COMMON_SHA',pin(files['common.py'])['sha256'])
proof=dict(schema='heptatorch.entry3485.ordered-consumer-complete-inverse.v1',files={},
    all_original_predicate_functions_retained=True,original_output_comparison_unchanged=True,
    historical_source_or_cold_qualification_transferred=False)
assert set(edits)=={'common.py','source.py','layers.py','fixed-inputs.json','support.py','support-inverse.json'}
for name,changes in edits.items():
    current=files[name]
    for row in reversed(changes):
        at=row['offset'];a=row['before'].encode();b=row['after'].encode()
        assert current[at:at+len(b)]==b
        current=current[:at]+a+current[at+len(b):]
    assert current==before[name]
    proof['files'][name]=dict(original=pin(before[name]),derived=pin(files[name]),edits=changes,whole_inverse=True)
for name,raw in before.items():files['basis-v2/'+name]=raw
files['entry_layer.py']=(ROOT/'new-entry-layer.py').read_bytes()
files['entry_replay.py']=(ROOT/'new-entry-replay.py').read_bytes()
files['entry-consumer-inverse.json']=enc(proof)
assert set(files)==new_names
new_lock=dict(lock,profile='SOURCE_DERIVED3485_ENTRY_PARAMETERS_AND_ORDERED_CONTROLS_SOURCE_ONLY',
              source_chain=source_chain,files={n:pin(b) for n,b in sorted(files.items())})
files['inputs.json']=enc(new_lock)
for n,b in files.items():
    if n.endswith('.py'):ast.parse(b)
def bodies(raw):
    lines=raw.splitlines(keepends=True)
    return {n.name:b''.join(lines[n.lineno-1:n.end_lineno]) for n in ast.parse(raw).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
changed={}
for name in ('common.py','source.py','layers.py','support.py'):
    a,b=bodies(before[name]),bodies(files[name]);assert set(a)==set(b)
    changed[name]=[n for n in a if a[n]!=b[n]]
assert changed['common.py']==['fixed','bootstrap','extra_inputs'] or set(changed['common.py'])=={'bootstrap','extra_inputs'}
assert files['final_replay.py']==before['final_replay.py']
assert files['source_stage.py']==before['source_stage.py']
assert not OUT.exists();OUT.mkdir(parents=True)
for n,b in files.items():
    p=OUT/n;p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb') as stream:stream.write(b)
    p.chmod(0o644);assert p.read_bytes()==b
report=dict(status='PASS_COMPLETE_ENTRY_CONSUMER_SOURCE_INVERSES_ONLY',files=len(files),lock=pin(files['inputs.json']),
            original_ordered_lock=pin(lock_raw),new_source=source_chain['final'],exact_changed_functions=changed,
            all_original_predicates_retained=True,full_source_chain_executed=False,compiler_executed=False,native_executed=False,Torch_executed=False)
(ROOT/'derivation-source-check.json').write_bytes(enc(report))
print(json.dumps(report,sort_keys=True),flush=True)
