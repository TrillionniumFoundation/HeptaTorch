#!/usr/bin/env python3
"""Independent whole-source review only; no application or Torch execution."""
import ast
import hashlib
import json
from pathlib import Path

ROOT=Path('/dev/shm/heptatorch-public2939-inherited-c10d-v1')
REPO=ROOT/'repository'
OUT=Path(__file__).resolve().parent
OLD='tests/typed_view_countdiv2937_v1/inherited/'
NEW='tests/typed_view_public_state2939_v1/inherited/'

def need(v,m):
    if not v:raise RuntimeError(m)

def pin(b):
    return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())

def physical(p):
    s=p.stat()
    return [s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink]

def read(p):
    a=physical(p);b=p.read_bytes();need(physical(p)==a,'stable full source read');return b,a

def main():
    oldlock=ROOT/'original2937-source-lock.json';oldraw,_=read(oldlock)
    need(pin(oldraw)==dict(bytes=31678,sha256='27fe9016a85d82db6b3c7f576e20508a10d84982dd7f8fd93f363eecc98d35af'),'fixed original170 source lock')
    newraw,newphysical=read(ROOT/'source-lock.json')
    need(pin(newraw)==dict(bytes=38275,sha256='ffcf7082bd887a180c21f4e9e070eb4e09e48ec20ec9e5c2df0d3f68f8b7aae8'),'fixed actual204 source lock')
    old=json.loads(oldraw)['files'];new=json.loads(newraw)['files']
    need(len(old)==170 and len(new)==204 and all(new.get(n)==p for n,p in old.items()),'all original170 unchanged, exact34 additions')
    before={};bodies={};locations={}
    local_names=[n for n in new if (REPO/n).is_file()]
    need(set(local_names)==set(new)-set(old),'this local projection has exactly the34 added files')
    for n in local_names:
        raw,identity=read(REPO/n);need(pin(raw)==new[n],'every whole34 added source')
        before[n]=identity;bodies[n]=raw;locations[n]=REPO/n
        if n.endswith('.py'):ast.parse(raw,filename=n)
    gate=json.loads((OUT/'parent-git-inputs.json').read_bytes())
    need(gate['source_commit']=='525022dc8b4bf5696068cd388a877a07c3e80b80' and len(gate['files'])==7,'exact prior published seven')
    for item in gate['files']:
        location=ROOT/'basis-inherited2937'/item['name']
        raw,identity=read(location);bodies[item['path']]=raw;locations[item['path']]=location;before[item['path']]=identity
        need(pin(raw)=={k:item[k] for k in ('bytes','sha256')},'whole actual parent equals independently fetched Git parent')
        need(hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==item['git_sha'],'entire published parent GitSHA')
    proof=json.loads(bodies[NEW+'complete-source-derivation.json'])
    need(len(proof['wrappers'])==7,'exact seven whole wrapper proofs')
    reviewed=[]
    for item in proof['wrappers']:
        parent=bodies[item['basis_path']];name=item['basis_path'][len(OLD):]
        current=bodies[NEW+name]
        need(pin(parent)==item['basis'] and pin(current)==item['source'],'entire candidate and parent pins')
        inverse=current
        for e in reversed(item['edits']):
            a=e['before'].encode();b=e['after'].encode()
            if 'after_offsets' in e:
                positions=e['after_offsets'];need(len(positions)==e['count'] and sorted(set(positions))==positions,'complete ordered unique edit positions')
                for at in reversed(positions):
                    need(inverse[at:at+len(b)]==b,'exact inverse byte span')
                    inverse=inverse[:at]+a+inverse[at+len(b):]
            else:
                need(inverse.count(b)==e['count'],'whole inverse multiplicity')
                inverse=inverse.replace(b,a)
        need(inverse==parent,'whole candidate inverse equals all published parent bytes')
        forward=parent
        for e in item['edits']:
            a=e['before'].encode();b=e['after'].encode()
            need(forward.count(a)==e['count'],'independent whole forward multiplicity')
            forward=forward.replace(a,b)
        need(forward==current,'independent forward reproduces all candidate bytes')
        reviewed.append(dict(path=NEW+name,parent_path=item['basis_path'],parent=pin(parent),actual=pin(current),edits=len(item['edits']),byte_position_edits=sum('after_offsets'in e for e in item['edits']),whole_inverse=True,whole_forward=True))
    def assignments(name):
        result={}
        for n in ast.parse(bodies[name]).body:
            if isinstance(n,ast.Assign) and len(n.targets)==1 and isinstance(n.targets[0],ast.Name):
                try:result[n.targets[0].id]=ast.literal_eval(n.value)
                except (ValueError,TypeError):pass
        return result
    actual56=assignments(NEW+'run-inherited56.py')['PINS'];parent56=assignments(OLD+'run-inherited56.py')['PINS']
    need(len(actual56)==len(parent56)==27,'complete27 input pin map')
    need(sum(actual56.get(n)==p for n,p in parent56.items())==21,'exact21 unchanged original56 inputs')
    rebound_names={n for n,p in actual56.items() if parent56.get(n)!=p}
    need(len(rebound_names)==6,'six complete rebound actual56 inputs')
    for n in rebound_names:need(pin(bodies[n])==actual56[n],'every rebound actual56 whole pinned input')
    binder='tests/typed_view_public_state2939_v1/binding.py';builder='tools/current_runtime/typed_view_public_state2937_v1/build.py'
    need(pin(bodies[binder])==dict(bytes=9886,sha256='5c6726acf0d4be472c86ac06f08357dad34b26dfd6a6984908cf4a9b0e688b90'),'whole actual21-input binder')
    need(pin(bodies[builder])==dict(bytes=9256,sha256='f2ca4dfdae58c87e384a79589c6cf888231915ed275687b965938fa90e670b65'),'whole actual21-input builder')
    setup=assignments(NEW+'original816/prepare-inputs.py');runner=assignments(NEW+'original816/run.py')
    need(setup['BINDING']==pin(bodies[binder]) and runner['BINDING_SHA']==pin(bodies[binder])['sha256'],'producer-consumer exact binder identity')
    need(runner['PREPARER_SHA']==pin(bodies[NEW+'original816/prepare-inputs.py'])['sha256'],'whole816 preparer-consumer equality')
    need(b"dict(inputs=21,processes=3,all_three_outer_processes_read_completely=True)" in bodies[NEW+'run-all.py'],'actual21 outer gate preserved')
    need(b"['complete_outer_build']['inputs']==21" in bodies[NEW+'run-inherited56.py'],'actual21 group56 gate')
    for n,b in bodies.items():
        raw,identity=read(locations[n]);need(raw==b and identity==before[n],'all41 selected source bytes and physical identities unchanged after review')
    need(read(ROOT/'source-lock.json')==(newraw,newphysical),'whole source lock unchanged')
    report=dict(schema='heptatorch.actual2939.inherited876.independent-source-review.v1',status='PASS_SEVEN_WHOLE_WRAPPER_INVERSES_AND_COMPLETE34_ADDED_SOURCE_CENSUS_ONLY',parent_commit=gate['source_commit'],sources=reviewed,
        original_lock_entries=170,added_sources_fully_read=34,actual_lock_entries=204,all170_original_lock_entries_unchanged=True,original170_full_file_census_executed_by_review=False,parent_wrappers_fully_read_from_fixed_Git=7,all41_selected_entire_bytes_and_physical_before_after_equal=True,initial_full204_attempt_failed_on_missing_projection_input=True,
        input27_map_unchanged=21,input27_map_rebound=6,binder=pin(bodies[binder]),builder=pin(bodies[builder]),
        producer_consumer_input_population=dict(objects=55,native_build_processes=56,outer_inputs=21,outer_processes=3),
        all_original_numeric_Owner_Version_storage_cleanup_predicates_preserved_by_whole_byte_inverse=True,
        original_inner900_and14400_unchanged=True,original_cases_planned=dict(original4=4,original32=32,original24=24,original816=816,total=876),
        actual_original158_materialization_executed_by_review=False,actual_cold_binder_executed_by_review=False,actual_native_executed=False,actual_Torch_executed=False,numerical_qualification_claimed=False)
    with (OUT/'report-v2.json').open('x') as f:json.dump(report,f,indent=2,sort_keys=True);f.write('\n')
    print(json.dumps(dict(status=report['status'],wrappers=len(reviewed),edits=sum(x['edits'] for x in reviewed),sources=len(bodies)),sort_keys=True))

if __name__=='__main__':main()
