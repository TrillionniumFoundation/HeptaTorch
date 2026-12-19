#!/usr/bin/env python3
"""Check the complete ordinary inspection consumer before any runtime admission."""
import argparse,ast,copy,hashlib,json,pathlib,stat,subprocess,sys,types
HERE=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import common

def need(ok,message):
    if not ok:raise ValueError(message)
def functions(raw):
    tree=ast.parse(raw)
    return {n.name:ast.dump(n,include_attributes=False) for n in tree.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
def inverse(sources,record):
    before=sources[record['basis']];after=sources[record['target']]
    need(common.pin(before)==record['original'] and common.pin(after)==record['derived'],'entire inverse input identities')
    text=before.decode()
    for edit in record['changes']:
        need(text.count(edit['before'])==edit['count'],'exact whole forward occurrence')
        text=text.replace(edit['before'],edit['after'])
    need(text.encode()==after,'entire derived source reproduced')
    for edit in reversed(record['changes']):
        need(text.count(edit['after'])==edit['count'],'exact whole reverse occurrence')
        text=text.replace(edit['after'],edit['before'])
    need(text.encode()==before and record['complete_forward'] and record['complete_inverse'],'entire original source recovered')
    return dict(target=record['target'],original=record['original'],derived=record['derived'],edits=len(record['changes']),complete_inverse=True)
def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument('--source-lock-sha256',required=True);p.add_argument('--output',type=pathlib.Path,required=True)
    a=p.parse_args();need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'actual isolated source checker')
    need(not a.output.exists(),'new source-only result');a.output.mkdir(parents=True)
    inputs=common.Inputs();sources,lock=common.source_admission(inputs,a.source_lock_sha256)
    need(all(not q.is_symlink() for q in HERE.rglob('*')),'no symbolic links in complete source tree')
    d=json.loads(sources['derivations.json']);records=d['records']
    need({r['target'] for r in records}=={'common.py','cold_admission.py','reference_admission.py','run.py','wrapper.py'} and len(records)==5,
         'all five complete source derivations')
    proofs=[inverse(sources,r) for r in records]
    successor=json.loads(sources['successor-inverses.json'])
    need(len(successor['records'])==3 and {r['target'] for r in successor['records']}=={'engine.py','cold_admission.py','check_source.py'},
         'complete three-file consumer wiring successor')
    successor_proofs=[inverse(sources,r) for r in successor['records']]
    cold_tree=ast.parse(sources['cold_admission.py'])
    source_assignments=[n for n in ast.walk(cold_tree) if isinstance(n,ast.Assign) and
        any(isinstance(t,ast.Name) and t.id=='source_request' for t in n.targets)]
    need(len(source_assignments)==1 and isinstance(source_assignments[0].value,ast.Call) and
         isinstance(source_assignments[0].value.func,ast.Attribute) and source_assignments[0].value.func.attr=='loads',
         'source request is the one parsed whole JSON record, never a later linker byte buffer')
    exported=[k.value for n in ast.walk(cold_tree) if isinstance(n,ast.Call) for k in n.keywords
              if k.arg=='complete_source_phase_request']
    need(len(exported)==1 and isinstance(exported[0],ast.Name) and exported[0].id=='source_request',
         'complete actual source request exported with its original JSON type')
    engine_tree=ast.parse(sources['engine.py'])
    leaf=[n for n in ast.walk(engine_tree) if isinstance(n,ast.FunctionDef) and n.name=='leaf_case']
    clone_calls=[n for n in ast.walk(leaf[0]) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute)
                 and n.func.attr=='one' and len(n.args)==2]
    need(len(leaf)==1 and len(clone_calls)==1 and isinstance(clone_calls[0].args[0],ast.Constant)
         and clone_calls[0].args[0].value==18,'ordinary clone opcode18, graph record kind17 is not a request opcode')
    route=json.loads(sources['clone-route-bodies.json'])
    need(route['source']==dict(bytes=common.SOURCE_BYTES,sha256=common.SOURCE) and
         route['clone_request_opcode']==18 and route['view_request_opcode']==17,
         'fixed complete current source route identity')
    for n,b in route['bodies'].items():need(common.pin(b.encode())==route['pins'][n],'entire route body '+n)
    successor_rejected=[]
    for r in successor['records']:
        bad=copy.deepcopy(r);bad['changes'][0]['count']+=1
        try:inverse(sources,bad)
        except ValueError as e:successor_rejected.append(dict(name='changed_successor_'+r['target'],error=str(e)))
        else:raise ValueError('changed successor inverse admitted')
    for filename,names in {
        'common.py':('Inputs','module','load_wire','candidate_admission'),
        'run.py':('resources','execute_case'),
        'cold_admission.py':('clean','streams','inventory'),
    }.items():
        before=functions(sources['basis/'+filename]);after=functions(sources[filename])
        need(all(before[n]==after[n] for n in names),'unchanged original complete predicate bodies '+filename)
    before=ast.parse(sources['basis/wrapper.py']);after=ast.parse(sources['wrapper.py'])
    def nested_stage(tree):return [ast.dump(n,include_attributes=False) for n in ast.walk(tree) if isinstance(n,ast.FunctionDef) and n.name=='stage']
    need(len(nested_stage(before))==1 and nested_stage(before)==nested_stage(after),'whole original supervisor stage and timeouts')
    # Pins for all unchanged draft files come from the fixed full source contract, also independently locked here.
    unchanged=json.loads(sources['unchanged-source-pins.json'])
    need(set(unchanged)=={'cases.py','protocol.py','abi_engine.py','wire.py','transport.py','runtime_admission.py'},'complete unchanged ordinary source set')
    for name,want in unchanged.items():need(common.pin(sources[name])==want,'complete unchanged ordinary source '+name)
    wire,wire_proof=common.load_wire(sources)
    import cases,engine,protocol
    population=cases.population();need(len(population)==156,'complete ABI population')
    plan=json.loads(sources['basis/leaf-cases.json'])
    need(plan['expected_case_count']==16 and plan['expected_snapshot_count']==56 and len(plan['original_tensor_fields'])==14,
         'unchanged independently captured reference plan')
    for c in population:
        raw=cases.logical_bytes(c)
        need(len(raw)==c['width']*__import__('math').prod(c['shape']),'all original logical layouts bounded by supplied initialized Storage')
    frozen_reference=json.loads(sources['reference-leaf16-identity.json'])
    need(frozen_reference['data']=={'bytes':55986,'sha256':'e06dba0966958673a163285b3bdef1d7cbadc418c2cb201b1836609cc46f5292'} and
         frozen_reference['outer']=={'bytes':20022,'sha256':'cc20ea88f8dd9563e18209a57f1d605c7b614c69bb12872c69ed5b9ba09372b9'},
         'actual independent reference identities, no generated expectations')
    need(engine.SCOPE['cases']==172 and engine.SCOPE['abi_cases']==156 and engine.SCOPE['leaf_graphs']==16 and
         engine.SCOPE['independent_leaf_snapshots']==56 and engine.SCOPE['HIA_fields_used_to_generate_Torch_expectations'] is False and
         not any(engine.SCOPE[n] for n in ('raw_memory_access','original14_qualification','Owner_qualification','full35_qualification','Storage_serialization_qualification')),
         'exact ordinary public scope, old14 and Owner remain unqualified')
    reference_tree=ast.parse(sources['reference_admission.py'])
    calls=[n for n in ast.walk(reference_tree) if isinstance(n,ast.Call)]
    need(not any(isinstance(n.func,ast.Attribute) and n.func.attr in ('execute','flock','Popen','run') for n in calls),
         'archived reference reader cannot start a collector or acquire its lock')
    rejected=[]
    for i,record in enumerate(records):
        bad=copy.deepcopy(record);bad['changes'][0]['count']+=1
        try:inverse(sources,bad)
        except ValueError as e:rejected.append(dict(name='changed_inverse_'+record['target'],error=str(e)))
        else:raise ValueError('changed whole inverse admitted')
    for name in ('run.py','wrapper.py'):
        r=subprocess.run([sys.executable,'-I','-S','-B',str(HERE/name),'--help'],stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=30,check=False)
        need(r.returncode==0 and not r.stderr,'actual complete consumer CLI help')
        for flag in (b'--production-package',b'--cold-root',b'--native-sha256',b'--reference-root',b'--output'):
            need(flag in r.stdout,'actual consumer flag '+flag.decode())
    report=dict(schema='heptatorch.public-tensor-inspection.source-admission.v1',status='PASS_COMPLETE_PUBLIC_INSPECTION_SOURCE_ONLY',
        source_files=len(sources)+1,source_lock=common.pin(inputs.bind(HERE/'source-lock.json')),whole_inverses=proofs,successor_whole_inverses=successor_proofs,successor_corruption_controls=successor_rejected,
        abi_cases=156,independent_leaf_graphs=16,independent_leaf_snapshots=56,complete_original_wire=wire_proof,
        unchanged_sources=unchanged,corruption_controls=rejected,scope=engine.SCOPE,all_inputs_unchanged=bool(inputs.recheck()),
        native_executed=False,Torch_executed=False,Owner_capture_executed=False,inputs=inputs.records)
    common.save(a.output/'report.json',report);print(json.dumps({k:report[k] for k in ('status','source_files','abi_cases','independent_leaf_graphs')}));return 0
if __name__=='__main__':raise SystemExit(main())
