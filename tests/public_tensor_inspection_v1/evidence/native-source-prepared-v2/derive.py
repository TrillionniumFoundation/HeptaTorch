#!/usr/bin/env python3
"""Preserve the first consumer and repair two independently observed wiring errors."""
import ast,copy,hashlib,json,pathlib,subprocess,sys
ROOT=pathlib.Path(__file__).resolve().parent
OLD=pathlib.Path('/run/heptatorch-inspection-public-native-v1/package')
NEW=ROOT/'package'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def rawjson(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def edit(before,changes):
    text=before.decode()
    for e in changes:
        assert text.count(e['before'])==e['count'],e
        text=text.replace(e['before'],e['after'])
    after=text.encode()
    for e in reversed(changes):
        assert text.count(e['after'])==e['count'],e
        text=text.replace(e['after'],e['before'])
    assert text.encode()==before
    return after
def record(name,before,after,changes):
    return dict(schema='heptatorch.complete-source-inverse.v1',basis='basis/v1-'+name,target=name,
        original=pin(before),derived=pin(after),changes=changes,complete_forward=True,complete_inverse=True)
def change(a,b):return dict(before=a,after=b,count=1)
def main():
    assert not NEW.exists();NEW.mkdir()
    files={p.relative_to(OLD).as_posix():p.read_bytes() for p in OLD.rglob('*') if p.is_file()}
    lock=json.loads(files.pop('source-lock.json'))
    assert len(files)==29 and set(files)==set(lock['files'])
    for n,b in files.items():assert dict(pin(b),mode=(OLD/n).stat().st_mode&0o777)==lock['files'][n]
    before=copy.deepcopy(files);records=[]
    replacements={
        'engine.py':[change('response=self.one(17,handles[parent]);handle=response["value"]','response=self.one(18,handles[parent]);handle=response["value"]')],
        'cold_admission.py':[
            change(' request=json.loads(inputs.bind(build/"processes/source/request.json"))\n argv=request["argv"]',
                   ' source_request=json.loads(inputs.bind(build/"processes/source/request.json"))\n argv=source_request["argv"]'),
            change('complete_source_phase_request=request,original17_whole_source_inverses=True',
                   'complete_source_phase_request=source_request,original17_whole_source_inverses=True')],
    }
    for n,changes in replacements.items():
        files[n]=edit(before[n],changes);files['basis/v1-'+n]=before[n]
        records.append(record(n,before[n],files[n],changes))
    # The five original derivations remain live. Extend only the cold reader's
    # exact forward/reverse record with the two explicit name-scope repairs.
    d=json.loads(files['derivations.json'])
    oldcold=next(r for r in d['records'] if r['target']=='cold_admission.py')
    oldcold['changes']+=replacements['cold_admission.py'];oldcold['derived']=pin(files['cold_admission.py'])
    assert edit(files[oldcold['basis']],oldcold['changes'])==files['cold_admission.py']
    files['derivations.json']=rawjson(d)
    files['inverses/cold_admission.py.json']=rawjson(oldcold)
    added='''    successor=json.loads(sources['successor-inverses.json'])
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
'''
    edits=[change('    proofs=[inverse(sources,r) for r in records]\n','    proofs=[inverse(sources,r) for r in records]\n'+added),
           change('whole_inverses=proofs,\n','whole_inverses=proofs,successor_whole_inverses=successor_proofs,successor_corruption_controls=successor_rejected,\n')]
    files['check_source.py']=edit(before['check_source.py'],edits);files['basis/v1-check_source.py']=before['check_source.py']
    records.append(record('check_source.py',before['check_source.py'],files['check_source.py'],edits))
    files['successor-inverses.json']=rawjson(dict(schema='heptatorch.inspection.consumer-wiring-successor.v2',records=records,
        old_H_source_job='1a28d27a5f2-774e-7ac6',old_actual_failure_preserved=True,
        actual_Torch_graphs_and_expectations_unchanged=True,all_original_limits_and_cold_predicates_unchanged=True))
    D=json.loads(pathlib.Path('/run/heptatorch-public-storage-v1/function-cache3710.json').read_bytes())
    names=['softmin_protocol_previous_command','f64zero3143_previous_argument','clone','f64clonejoin_previous_clone',
           'f64clonejoin_parent_valid','f64clonejoin_construct','f64mmad2806_previous_clone','dtype_original_clone']
    bodies={n:D[n] for n in names}
    files['clone-route-bodies.json']=rawjson(dict(source=dict(bytes=11958990,sha256='8176bb94e8549f69d37a7c8a82718ef63d834575f57d7c56c40f57899cd944f2'),
        clone_request_opcode=18,view_request_opcode=17,bodies=bodies,pins={n:pin(b.encode()) for n,b in bodies.items()}))
    files['README.md']+=b'\n## Consumer v2\n\nThe original v1 source failure and component failures remain preserved. This consumer sends the existing public clone opcode 18 for the unchanged Torch clone graph; opcode 17 is the existing view request. The cold reader now exports the parsed source-phase JSON request using a distinct variable, preserving its full contents and all original reader predicates. No runtime function, expected Tensor field, reference, budget, case population, or comparison policy changes. Original14, Owner and Storage serialization remain open.\n'
    for n,b in files.items():
        if n.endswith('.py'):compile(b,n,'exec',dont_inherit=True,optimize=0)
        p=NEW/n;p.parent.mkdir(exist_ok=True,parents=True);p.write_bytes(b);p.chmod(0o644)
    lock['files']={n:dict(pin(b),mode=0o644) for n,b in sorted(files.items())};lb=rawjson(lock);(NEW/'source-lock.json').write_bytes(lb);(NEW/'source-lock.json').chmod(0o644)
    report=dict(status='PASS_COMPLETE_DERIVATION_ONLY',source_files=len(files)+1,source_lock=pin(lb),successor_records=records,
        unchanged_files=[n for n,b in before.items() if files.get(n)==b],native_executed=False,Torch_executed=False)
    (ROOT/'derivation-report.json').write_bytes(rawjson(report));print(json.dumps({k:report[k] for k in ('status','source_files','source_lock')}))
if __name__=='__main__':main()
