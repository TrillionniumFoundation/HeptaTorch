#!/usr/bin/env python3
"""Execute the unchanged constructor inverse predicates on complete canonical HIA."""
import ast, hashlib, importlib.util, json, os, re, shutil, stat, sys, traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
CANONICAL=Path('/workspace/scratch/c10d27f434b9/image16-successor2831-v1/repo/tools/current_runtime/source/runtime.hepta')
PIN_SOURCE=(2664217,'aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c')
PINS={
 'source-contract.json':(7800,'0a2f4d699a7c4269b15edfc17f4e798d84357aeb281516861d93feaed8402840'),
 'profile.json':(61097,'1e5e8db18a2e9a7bc4b98ac1063a427eb0e60613781962371dacafc76414529f'),
 'constructor_transition.py':(4656,'08ce9c057886ff43329e227a08c948d202661f38379ead700713c0e86e7733e3'),
 'binding.py':(2773,'29d25567c08e309c25d96d56f4476e3842ceda164c9647eb5c9397a04fad181a')}
REPLACEMENTS=(
 ("def checked_transition(build, bodies, published_pins, constructor_names):",
  "def checked_transition(canonical_source, bodies, published_pins, constructor_names):"),
 ('    reviewed_image = (build["source_sha256"], build["native_sha256"]) == OWNER800\n',
  '    require(sha(canonical_source) == OWNER800[0], "complete recovered canonical800 source")\n'
  '    reviewed_image = sha(canonical_source) == OWNER800[0]\n'))
FIELDS=('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')
def need(ok, why):
    if not ok:raise AssertionError(why)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def identity(raw):return dict(bytes=len(raw),sha256=sha(raw))
def read(path, pin=None):
    a=path.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not path.is_symlink(),'single regular input')
    raw=path.read_bytes();z=path.lstat()
    need(all(getattr(a,k)==getattr(z,k) for k in FIELDS),'physical input stable during full read')
    if pin is not None:need((len(raw),sha(raw))==pin,'complete fixed input: '+str(path))
    return raw,dict(**identity(raw),mode=stat.S_IMODE(a.st_mode),physical={k:getattr(a,k) for k in FIELDS})
def load(path,raw,name):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec)
    sys.modules[name]=m;exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),m.__dict__);return m
def definitions(raw):
    text=raw.decode();return {n.name:ast.get_source_segment(text,n) for n in ast.parse(text).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated full assertions')
    out=HERE/'actual';out.mkdir(exist_ok=False);ledger={};raws={}
    for name,pin in PINS.items():raws[name],ledger[str(HERE/'inputs'/name)]=read(HERE/'inputs'/name,pin)
    source,ledger[str(CANONICAL)]=read(CANONICAL,PIN_SOURCE)
    own,ledger[str(Path(__file__).resolve())]=read(Path(__file__).resolve())
    preserved=HERE/'inputs/canonical800.hepta';preserved.write_bytes(source)
    need(read(preserved,PIN_SOURCE)[0]==source,'entire preserved canonical source')
    data=json.loads(raws['source-contract.json']);published=json.loads(raws['profile.json'])['function_pins']
    original=raws['constructor_transition.py'];derived=original
    for before,after in REPLACEMENTS:
        old,new=before.encode(),after.encode();need(derived.count(old)==1 and new not in derived,'one declared source-only anchor')
        derived=derived.replace(old,new,1)
    restored=derived
    for before,after in reversed(REPLACEMENTS):
        old,new=before.encode(),after.encode();need(restored.count(new)==1,'one inverse source-only anchor')
        restored=restored.replace(new,old,1)
    need(restored==original,'entire original helper byte inverse')
    olddefs,newdefs=definitions(original),definitions(derived)
    need(olddefs.keys()==newdefs.keys() and [n for n in olddefs if olddefs[n]!=newdefs[n]]==['checked_transition'],
         'all original journal predicates and remaining definitions unchanged')
    path=out/'constructor_source_reader.py';path.write_bytes(derived)
    prior=sys.modules.get('binding');had='binding' in sys.modules
    try:
        binding=load(HERE/'inputs/binding.py',raws['binding.py'],'binding')
        module=load(path,derived,'root_complete_original_constructor_source_reader')
        rows=[(name.decode(),body) for body,name in binding.FUNCTION.findall(source)]
        bodies=dict(rows);need(len(rows)==len(bodies)==800,'all800 unique canonical functions')
        names=sorted(set(data['constructor_names'])|set(data['viewinfo_root_names'])|set(data['expected_helpers']))
        need(len(names)==27 and set(names)==set(data['body_pins']),'complete27 selection')
        need({n:sha(bodies[n]) for n in names}==data['body_pins'],'all27 whole canonical body bytes')
        pins,proof=module.checked_transition(source,bodies,published,tuple(data['constructor_names']))
        need(pins=={n:data['body_pins'][n] for n in data['constructor_names']} and len(pins)==20,'all20 returned constructor bodies')
        need(proof['constructor_reverse_edits']==data['required_reverse_edits']
             and proof['observed_helper_pins']==data['expected_helpers']
             and proof['previously_qualified_runtime_result_transferred'] is False,'all original inverse and helper results')
        direct=[];reverses={};helpers=[]
        for n in names:
            body=bodies[n];(out/(n+'.hepta')).write_bytes(body)
            if n in data['expected_helpers']:
                need(n not in published and sha(body)==data['expected_helpers'][n],'actual new helper absent from old profile')
                helpers.append(n)
            elif n in module.EDITS:
                inverse=body
                for before,after in reversed(module.EDITS[n]):
                    need(inverse.count(after)==1,'exact complete inverse occurrence');inverse=inverse.replace(after,before,1)
                need(sha(inverse)==published[n],'actual whole inverse ends in published body')
                (out/(n+'.published.hepta')).write_bytes(inverse)
                reverses[n]=dict(canonical=identity(body),published=identity(inverse),edits=len(module.EDITS[n]))
            else:need(sha(body)==published[n],'entire unchanged published body');direct.append(n)
        need(len(direct)==22 and len(reverses)==3 and len(helpers)==2,'actual22+3+2 partition')
        rejected=[]
        def reject(label,raw,changed):
            try:module.checked_transition(raw,changed,published,tuple(data['constructor_names']))
            except AssertionError as e:rejected.append(dict(label=label,rejected=True,reason=str(e)))
            else:raise AssertionError('incorrectly admitted mutation: '+label)
        for n in data['constructor_names']:
            changed=dict(bodies);changed[n]=changed[n]+b'\n';reject('whole constructor body '+n,source,changed)
        for n in data['expected_helpers']:
            changed=dict(bodies);changed[n]=changed[n]+b'\n';reject('whole required helper '+n,source,changed)
        reject('complete canonical source changed',source+b'\n',bodies)
        need(len(rejected)==23,'every actual constructor/helper and whole source mutation rejected')
    finally:
        if had:sys.modules['binding']=prior
        else:sys.modules.pop('binding',None)
        sys.modules.pop('root_complete_original_constructor_source_reader',None)
    for name,old in ledger.items():need(read(Path(name))[1]==old,'all original complete input bytes/modes/physical facts unchanged')
    result=dict(schema='heptatorch.constructor-source-whole-inverse-controls.v1',
        status='PASS_COMPLETE_CANONICAL800_ORIGINAL20_THREE_INVERSES_AND_TWO_HELPERS',
        physical_inputs=ledger,canonical_source=identity(source),canonical_functions=800,selected_canonical_bodies=27,
        published_selected_bodies=25,unchanged_published_bodies=direct,actual_three_whole_inverses=reverses,new_helpers=helpers,
        original_transition=identity(original),source_reader=identity(derived),complete_original_source_restored=True,
        original_nontransition_definitions_unchanged=True,source_reader_only_replacements=[dict(before=a,after=b) for a,b in REPLACEMENTS],
        original_transition_result=proof,returned_original20_pins=pins,rejected_controls=rejected,rejected_controls_count=23,
        all_inputs_unchanged=True,historical_native_build_object_supplied=False,actual2831_domain_executed=False,
        original33_source_gate_executed=False,original35_journal_census_executed=False,
        native_executed=False,Torch_executed=False,numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
    raw=(json.dumps(result,sort_keys=True,indent=2)+'\n').encode();(out/'report.json').write_bytes(raw)
    need(read(out/'report.json')[0]==raw,'whole actual report readback')
    print(json.dumps(dict(status=result['status'],report=identity(raw),canonical_functions=800,
                         original_constructor_pins=20,whole_inverse_bodies=3,new_helpers=2,negative_controls=23,
                         native_executed=False,all_inputs_unchanged=True),sort_keys=True))
if __name__=='__main__':main()
