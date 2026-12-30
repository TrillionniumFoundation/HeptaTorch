#!/usr/bin/env python3
"""Derive an explicit versioned copy entry from the complete actual smallint source.

Source checks and byte relations only; this program never compiles or runs native.
The full source archive and the existing classifier patch reconstruct the baseline.
The actual H SOURCE_INDEX and COMPOSITION_INDEX bind all 110 reconstructed files.
"""
from pathlib import Path
import ast
import hashlib
import importlib.util
import io
import json
import re
import tarfile
import types

HERE=Path(__file__).resolve().parent
WORK=Path('/workspace/scratch/d5c0a953b5f8')
TEMP=Path('/tmp/heptatorch-numeric-copy-entry-v1')
PREFIX='source82/tools/current_runtime/source/'
RUNTIME=PREFIX+'runtime.hepta'
MANIFEST=PREFIX+'manifest.json'
UNIT=PREFIX+'units/scan3920v1_23.hepta'
CLIENTS=('client14/heptatorch/_tensor.py','canonical-client14/heptatorch/_tensor.py')
ARCHIVE=WORK/'type54-static/SOURCE.tar.xz'
PATCH=WORK/'r54-smallint-classify-v1/prepared-v2/PATCH_WITH_WHOLE_INVERSES.json'
ARCHIVE_PIN={'bytes':2585348,'sha256':'4017b0ce64d6187a5ff9fc9dba042a908d838475c43d044232e66c63083fa8c9'}
CURRENT_RUNTIME={'bytes':15713879,'sha256':'ecd27caeb78ff2d87198bbc2a28cb4e9c0cb7e0a2e8953ca56624b4b7d3cebb3'}
CURRENT_INDEX={'bytes':41581,'sha256':'31e41f6403b4076b6e5e92e569491c752b775bbc956811169fcd3ccf9cd98313'}
CURRENT_COMPOSITION={'bytes':20715,'sha256':'babe9c813d71a1b881139d21f35cef39872f447ce6cf5574a320fbc1b318f849'}
COMMAND_PIN={'bytes':6941,'sha256':'8d7a34c4ee55630b632db58555544e7b7f287a43a330428506a093e522042ef0'}
OLD_CLIENT='60018, 1, 1, handle, target.value, native_format)'
NEW_CLIENT='60018, 2 if metadata.requires_grad else 1, 1, handle, target.value, native_format)'
EDIT1_BEFORE='  known:bool = compare.eq(version,one)\n'
EDIT1_AFTER=('  copy_v2:u64 = const() {"value":2}\n'
 '  copy_v1_known:bool = compare.eq(version,one)\n'
 '  copy_v2_known:bool = compare.eq(version,copy_v2)\n'
 '  known:bool = bool.or(copy_v1_known,copy_v2_known)\n')
EDIT2_BEFORE=('  branch live execute(lu_o,lu_s,lu_at,lu_dtype,lu_mode,startnode,source) failed(lu_s,lu_o,lu_at)\n'
 'block execute(ex_o:mutbuf,ex_s:mutbuf,ex_at:u64,ex_dtype:u64,ex_mode:u64,ex_startnode:u64,ex_source:u64)\n')
EDIT2_AFTER=('  branch live copy_version_gate(lu_r,lu_o,lu_s,lu_rec,lu_at,lu_dtype,lu_mode,startnode,source) failed(lu_s,lu_o,lu_at)\n'
 'block copy_version_gate(cv_r:readbuf,cv_o:mutbuf,cv_s:mutbuf,cv_rec:u64,cv_at:u64,cv_dtype:u64,cv_mode:u64,cv_startnode:u64,cv_source:u64)\n'
 '  cv_eight:u64 = const() {"value":8}\n'
 '  cv_version_at:u64 = int.add.wrap(cv_rec,cv_eight)\n'
 '  cv_version:u64 = call(cv_r,cv_version_at) {"function":"getr"}\n'
 '  cv_ptr:u64 = call(cv_s,cv_source) {"function":"dptr"}\n'
 '  cv_requires_offset:u64 = const() {"value":32}\n'
 '  cv_requires_at:u64 = int.add.wrap(cv_ptr,cv_requires_offset)\n'
 '  cv_requires:u64 = call(cv_s,cv_requires_at) {"function":"r43_local_getw_scan3920v1_23"}\n'
 '  cv_one:u64 = const() {"value":1}\n'
 '  cv_required_version:u64 = int.add.wrap(cv_requires,cv_one)\n'
 '  cv_selected:bool = compare.eq(cv_version,cv_required_version)\n'
 '  branch cv_selected execute(cv_o,cv_s,cv_at,cv_dtype,cv_mode,cv_startnode,cv_source) format(cv_s,cv_o,cv_at)\n'
 'block execute(ex_o:mutbuf,ex_s:mutbuf,ex_at:u64,ex_dtype:u64,ex_mode:u64,ex_startnode:u64,ex_source:u64)\n')

def need(ok,message):
    if not ok:raise ValueError(message)

def pin(raw):
    return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}

def enc(obj):
    return (json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()

def put(name,raw):
    path=HERE/name
    if path.exists():need(path.read_bytes()==raw,'immutable different output '+name)
    else:
        with path.open('xb') as stream:stream.write(raw)
    need(path.read_bytes()==raw,'whole output readback '+name)

def function(raw,name):
    pattern=rb'^fn '+name.encode()+rb'\([^\n]*\n.*?^end\n'
    matches=list(re.finditer(pattern,raw,re.M|re.S))
    need(len(matches)==1,'one whole function '+name)
    return matches[0].start(),matches[0].group()

def edit(raw,before,after):
    if isinstance(before,str):before=before.encode()
    if isinstance(after,str):after=after.encode()
    need(raw.count(before)==1,'unique source edit')
    at=raw.index(before);new=raw[:at]+after+raw[at+len(before):]
    need(new[:at]+before+new[at+len(after):]==raw,'whole exact source inverse')
    return new,{'offset':at,'before_utf8':before.decode(),'after_utf8':after.decode(),
                'whole_before':pin(raw),'whole_after':pin(new)}

def replay(raw,steps,reverse=False):
    for row in reversed(steps) if reverse else steps:
        left,right=('after','before') if reverse else ('before','after')
        need(pin(raw)==row['whole_'+left],'inverse complete before pin')
        a=row[left+'_utf8'].encode();b=row[right+'_utf8'].encode();at=row['offset']
        need(raw[at:at+len(a)]==a,'inverse exact byte span')
        raw=raw[:at]+b+raw[at+len(a):]
        need(pin(raw)==row['whole_'+right],'inverse complete after pin')
    return raw

def load_baseline():
    archive=ARCHIVE.read_bytes();need(pin(archive)==ARCHIVE_PIN,'original complete archive')
    initial=json.loads((WORK/'type54-static/SOURCE_INDEX.json').read_bytes())
    patch_raw=PATCH.read_bytes();patch=json.loads(patch_raw)
    with tarfile.open(fileobj=io.BytesIO(archive),mode='r:xz') as tar:
        members=tar.getmembers()
        need(len(members)==110 and len({m.name for m in members})==110,'110 unique members')
        need(all(m.isfile() and not m.name.startswith('/') and '..' not in Path(m.name).parts for m in members),'regular contained members')
        files={m.name:tar.extractfile(m).read() for m in members}
    need({p:pin(b) for p,b in files.items()}==initial['files']==patch['all110_before'],'entire prior source archive')
    for row in patch['whole_file_edits']:
        files[row['path']]=replay(files[row['path']],[row])
    need(files[MANIFEST].decode()==patch['manifest_before_utf8'],'original classifier manifest before')
    files[MANIFEST]=patch['manifest_after_utf8'].encode()
    need({p:pin(b) for p,b in files.items()}==patch['all110_after'],'complete classifier whole inverse reconstruction')
    index_raw=(HERE/'SOURCE_INDEX.json').read_bytes();composition_raw=(HERE/'COMPOSITION_INDEX.json').read_bytes()
    need(pin(index_raw)==CURRENT_INDEX and pin(composition_raw)==CURRENT_COMPOSITION,'actual source endpoint pins')
    index=json.loads(index_raw);composition=json.loads(composition_raw)
    need(composition['files']=={p:pin(b) for p,b in files.items()},'actual complete110 composition')
    flat={}
    for key,directory,count in [('source82','source82',82),('client14','client14',14),('canonical_client14','canonical-client14',14)]:
        rows=index[key];need(len(rows)==count,'actual group size')
        for rel,row in rows.items():
            name=directory+'/'+rel;need(name not in flat,'unique actual index member')
            flat[name]={k:row[k] for k in ('bytes','sha256')}
    need(flat==composition['files'],'actual source index same complete110')
    need(pin(files[RUNTIME])==CURRENT_RUNTIME,'actual smallint aggregate')
    return files,{'archive':pin(archive),'classifier_patch':pin(patch_raw),
                  'actual_source_index':pin(index_raw),'actual_composition':pin(composition_raw)}

def main():
    before,origins=load_baseline();after=dict(before)
    builder=types.ModuleType('original_exact64_builder');builder.__file__=str(HERE/'ORIGINAL_BUILD.py')
    builder_raw=before['source82/tools/current_runtime/build.py'];exec(compile(builder_raw,builder.__file__,'exec'),builder.__dict__)
    need(len(builder.LIMITS)==14 and builder.LIMITS['image_bytes']==16777216,'unchanged original fourteen limits')
    root=Path('/virtual/exact-smallint-source')
    def check(files):
        manifest=json.loads(files[MANIFEST])
        def bound(path,expected):
            raw=files[PREFIX+str(path.relative_to(root))];need(pin(raw)['sha256']==expected,'manifest member SHA');return raw
        return builder.check_sources(manifest,root,bound)
    _,before_units,before_summary=check(before)
    _,old=function(before[RUNTIME],'rankn_to_copy_command');need(pin(old)==COMMAND_PIN,'entire original command')
    need(function(before[UNIT],'rankn_to_copy_command')[1]==old,'actual original owner body')
    new,s1=edit(old,EDIT1_BEFORE,EDIT1_AFTER);new,s2=edit(new,EDIT2_BEFORE,EDIT2_AFTER)
    steps=[s1,s2];need(replay(old,steps)==new and replay(new,steps,True)==old,'all command steps reversible')
    edits=[]
    for path in (RUNTIME,UNIT):
        after[path],row=edit(after[path],old,new);edits.append({'path':path,**row})
    clients=[]
    for path in CLIENTS:
        after[path],row=edit(after[path],OLD_CLIENT,NEW_CLIENT);ast.parse(after[path]);clients.append({'path':path,**row})
    manifest=json.loads(before[MANIFEST]);parsed=builder.parse_source(after[RUNTIME])
    manifest['name']='heptatorch-r54-smallint-copy-entry-candidate-v1'
    manifest['runtime'].update(sha256=pin(after[RUNTIME])['sha256'],**{k:parsed[k] for k in ('functions','blocks','instructions')})
    for row in manifest['units']:
        path=PREFIX+row['path']
        if before[path]!=after[path]:row['sha256']=pin(after[path])['sha256']
    after[MANIFEST]=enc(manifest)
    _,after_units,after_summary=check(after)
    prior=builder.parse_source(before[RUNTIME])
    changed=sorted(n for n in prior['definitions'] if prior['definitions'][n]!=parsed['definitions'][n])
    need(changed==['rankn_to_copy_command'],'only command changed')
    need(before_summary['module_dependencies']==after_summary['module_dependencies'],'complete original unit DAG')
    need(before_summary['functions']==after_summary['functions']==4470,'all4470 definitions')
    abi=[]
    for (bn,_,bp),(an,_,ap) in zip(before_units,after_units):
        need(bn['name']==an['name'] and bn['path']==an['path'] and bp['signatures']==ap['signatures'] and bp['exports']==ap['exports'],'every original ABI and ordered export')
        abi.append({'unit':bn['name'],'signatures':len(bp['signatures']),'exports':len(bp['exports']),'unchanged':True})
    model_path=WORK/'r54-smallint-classify-v1/hia_model.py';spec=importlib.util.spec_from_file_location('exact_copy_command_validator',model_path)
    model=importlib.util.module_from_spec(spec);spec.loader.exec_module(model)
    signatures={name:model.signature(body.decode()) for name,body in parsed['definitions'].items()}
    validations={label:model.validate(model.parse(raw.decode()),signatures) for label,raw in [('before',old),('after',new)]}
    changed_paths=sorted(p for p in before if before[p]!=after[p]);need(changed_paths==sorted([RUNTIME,UNIT,MANIFEST,*CLIENTS]),'exact five changed members')
    for n in ['rankn_to_copy_tensor','cast_public_to_copy_r48_v1','rankn_minmax_command','rankn_index_select_admit','rankn_to_copy_admit_r46_v1']:
        need(prior['definitions'][n]==parsed['definitions'][n],'preserved original callee '+n)
        put(n+'.before.hepta',prior['definitions'][n])
    put('rankn_to_copy_command.before.hepta',old);put('rankn_to_copy_command.after.hepta',new)
    put('_tensor.before.py',before[CLIENTS[0]]);put('_tensor.after.py',after[CLIENTS[0]])
    put('ORIGINAL_BUILD.py',builder_raw)
    put('COMMAND_WHOLE_INVERSE.json',enc({'schema':'heptatorch.copy-entry.command-whole-inverse.v1','before_utf8':old.decode(),'after_utf8':new.decode(),'steps':steps}))
    put('CLIENT_WHOLE_INVERSES.json',enc({'schema':'heptatorch.copy-entry.client-whole-inverses.v1','edits':clients}))
    put('MANIFEST_WHOLE_INVERSE.json',enc({'before':pin(before[MANIFEST]),'after':pin(after[MANIFEST]),'before_utf8':before[MANIFEST].decode(),'after_utf8':after[MANIFEST].decode()}))
    relation={'schema':'heptatorch.r54.smallint-copy-entry.complete110.v1','status':'PASS_SOURCE_RELATION_ONLY','origins':origins,
      'all110_before':{p:pin(b) for p,b in sorted(before.items())},'all110_after':{p:pin(b) for p,b in sorted(after.items())},
      'whole_file_edits':edits,'client_edits':clients,'function_edits':steps,'changed_files':changed_paths,
      'changed_functions':changed,'before_summary':before_summary,'after_summary':after_summary,'limits':builder.LIMITS,
      'whole64_abi':abi,'command_typed_cfg':validations,'retained_other_hia_functions':4469,'retained_client_members':26,
      'protocol':{'opcode':60018,'version_field_byte_offset':8,'v1_requires_grad':0,'v2_requires_grad':1,'other_versions':'original error7',
                  'shared_copy_algorithm':'whole-byte unchanged','original_compute_tail':'whole-byte unchanged'},
      'qualification':{'native':None,'machine_stack':None,'full_original731':None,'full_additional1068':None,'source':None},
      'original_image_limit_bytes':16777216,'actual_before_image_bytes':16777216,'candidate_machine_bytes':None}
    put('COMPLETE110_RELATION.json',enc(relation))
    TEMP.mkdir(exist_ok=True)
    for path,raw in after.items():
        destination=TEMP/'candidate'/path;destination.parent.mkdir(parents=True,exist_ok=True)
        if destination.exists():need(destination.read_bytes()==raw,'different candidate output')
        else:destination.write_bytes(raw)
        need(pin(destination.read_bytes())==pin(raw),'whole candidate readback')
    need({p:pin(b) for p,b in load_baseline()[0].items()}==relation['all110_before'],'complete final baseline reread')
    print(json.dumps({'status':relation['status'],'relation':pin(enc(relation)),'runtime':pin(after[RUNTIME]),
      'command':pin(new),'counts':{k:after_summary[k] for k in ('functions','blocks','instructions','global_exports')},
      'changed_files':changed_paths,'typed_cfg':validations,'candidate':str(TEMP/'candidate')},sort_keys=True))

if __name__=='__main__':main()
