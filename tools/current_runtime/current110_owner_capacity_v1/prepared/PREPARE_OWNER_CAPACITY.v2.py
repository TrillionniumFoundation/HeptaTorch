#!/usr/bin/env python3
"""Create one private source110 composition; never changes a canonical package."""
import argparse, ast, copy, hashlib, json, os, re, stat, time, types, zipfile
from pathlib import Path, PurePosixPath

FIXED_PIN = dict(bytes=2190,sha256='85c902b8b22e464b2af17c4467c1df40ed4b8ec3d1cfa6020037bea9c2971877')
ARTIFACT = dict(bytes=73749709,sha256='aa983c58398ea032710c6a401c5f42209aa1ff1ee4ff4644e41dd6b3d67725cd')
RUNTIME='source82/tools/current_runtime/source/runtime.hepta'
UNIT00='source82/tools/current_runtime/source/units/scan3920v1_00.hepta'
OWNERS='source82/tools/current_runtime/source/units/owners.hepta'
MANIFEST='source82/tools/current_runtime/source/manifest.json'
SOURCE_BUILDER='source82/tools/current_runtime/build.py'
EXEC_BUILDER='tools/current_runtime/build.py'
INSPECTOR='tools/stack_budget/inspect_stack.py'
FUNCTION='u1524_rankn_leaf_state_valid'
CHANGED=sorted([RUNTIME,UNIT00,OWNERS,MANIFEST,SOURCE_BUILDER])

def need(ok,message):
    if not ok:raise ValueError(message)

def pin(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())

def enc(value):
    return (json.dumps(value,sort_keys=True,indent=2)+'\n').encode()

def parse(raw):
    def pairs(items):
        result={}
        for k,v in items:
            need(k not in result,'duplicate JSON key');result[k]=v
        return result
    return json.loads(raw,object_pairs_hook=pairs,parse_constant=lambda x:(_ for _ in ()).throw(ValueError('nonfinite JSON')))

def clean(path):
    path=Path(os.path.abspath(path))
    need(all(not p.is_symlink() for p in (path,*path.parents)),'symlink path refused')
    return path

def relative(root,name):
    p=PurePosixPath(name)
    need(isinstance(name,str) and str(p)==name and not p.is_absolute() and '..' not in p.parts and '\\' not in name,'canonical relative name')
    return root.joinpath(*p.parts)

def version(s):
    return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]

def read_file(path,expected,records):
    path=clean(path);fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK|os.O_CLOEXEC)
    try:
        before=os.fstat(fd);need(stat.S_ISREG(before.st_mode) and before.st_size==expected['bytes'],'fixed regular input extent')
        chunks=[];n=0
        while n<=expected['bytes']:
            b=os.read(fd,min(65536,expected['bytes']-n+1))
            if not b:break
            chunks.append(b);n+=len(b)
        raw=b''.join(chunks);after=os.fstat(fd)
        need(version(before)==version(after)==version(path.lstat()),'whole input version stable')
        need(pin(raw)==expected,'fixed whole input bytes')
        records.append(dict(path=str(path),**pin(raw),before=version(before),after=version(after)))
        return raw
    finally:os.close(fd)

def put(path,raw):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb') as f:f.write(raw)
    need(path.read_bytes()==raw,'create-only full output readback')

def module(raw,name):
    m=types.ModuleType(name);m.__file__='/fixed/'+name+'/tools/current_runtime/build.py'
    exec(compile(raw,m.__file__,'exec'),m.__dict__);return m

def checked_manifest(raw):
    m=parse(raw);need(m['schema']=='heptatorch.complete-runtime-source.v1' and len(m['units'])==64,'original complete manifest')
    return m

def replace_one(raw,before,after,label):
    need(raw.count(before)==1,label+' unique whole preimage')
    at=raw.index(before);result=raw[:at]+after+raw[at+len(before):]
    need(result[at:at+len(after)]==after and result[:at]+before+result[at+len(after):]==raw,label+' whole reverse')
    return result,dict(offset=at,before=before.decode(),after=after.decode(),input=pin(raw),output=pin(result))

def unit_row(m,name):
    rows=[x for x in m['units'] if x['name']==name]
    need(len(rows)==1,'one exact unit row '+name);return rows[0]

def apply_capacity(files,I,base_manifest):
    result=dict(files);edits={}
    for name in (RUNTIME,UNIT00):
        result[name],edits[name]=replace_one(files[name],I['FUNCTION.before.hepta'],I['FUNCTION.after.hepta'],name)
    m=checked_manifest(files[MANIFEST]);c=checked_manifest(I['CAPACITY_MANIFEST.json'])
    need(m['runtime']==base_manifest['runtime'] and unit_row(m,'scan3920v1_00')==unit_row(base_manifest,'scan3920v1_00'),'capacity exact old manifest fields')
    m['runtime']=copy.deepcopy(c['runtime']);unit_row(m,'scan3920v1_00').update(unit_row(c,'scan3920v1_00'))
    result[MANIFEST]=enc(m);return result,edits

def apply_owner(files,I,base_manifest,base):
    result=dict(files)
    need(files[OWNERS]==base[OWNERS] and files[SOURCE_BUILDER]==base[SOURCE_BUILDER],'Owner exact original whole preimages')
    result[OWNERS]=I['owners.v9.hepta'];result[SOURCE_BUILDER]=I['OWNER9_SOURCE_BUILDER.py']
    m=checked_manifest(files[MANIFEST]);o=checked_manifest(I['OWNER9_MANIFEST.json'])
    need(unit_row(m,'owners')==unit_row(base_manifest,'owners'),'Owner exact old manifest row')
    unit_row(m,'owners').update(unit_row(o,'owners'));result[MANIFEST]=enc(m)
    return result

def check_full(M,files):
    root=Path('/verified-source82')
    def bind(path,sha):
        name='source82/tools/current_runtime/source/'+str(Path(path).relative_to(root))
        raw=files[name];need(pin(raw)['sha256']==sha,'full parser input identity');return raw
    runtime,units,summary=M.check_sources(parse(files[MANIFEST]),root,bind)
    imported=sum(sum(t.decode() in u['imports'] for t in M.CALL.findall(body))
                 for entry,raw,u in units for body in u['definitions'].values())
    exports={name:(entry['name'],u['signatures'][name]) for entry,raw,u in units for name in u['exports']}
    return runtime,units,summary,imported,exports

def derive(base,I,fixed):
    need(set(I)==set(fixed) and len(I)==16,'complete fixed16 constructor inputs')
    need(all(pin(I[n])==fixed[n] for n in fixed),'all fixed constructor identities')
    B=parse(I['BASELINE_PROFILE.json']);C=parse(I['CAPACITY_PROFILE.json']);O=parse(I['OWNER9_PROFILE.json'])
    need(len(base)==len(B['files'])==110 and {n:pin(b) for n,b in base.items()}==B['files'],'complete110 fixed canonical bytes')
    need(C['files'].keys()==O['files'].keys()==B['files'].keys(),'same110 names')
    for key in ('original14_limits','original_supervised_gate','original_tool_calls','toolchain','source_roots','stack_inspector'):
        need(B[key]==C[key]==O[key],'unmodified original resource and tool contract '+key)
    need(len(B['original14_limits'])==14 and B['original14_limits']['image_bytes']==16777216,'original14 image cap')
    for P in (B,C,O):
        need(P['expected_native_sha256'] is None and P['runtime_qualified'] is False and P['full_pytorch_rewrite_complete'] is False,'no inherited qualification')
    bm=checked_manifest(base[MANIFEST]);cm=checked_manifest(I['CAPACITY_MANIFEST.json']);om=checked_manifest(I['OWNER9_MANIFEST.json'])
    need(pin(I['CAPACITY_MANIFEST.json'])==C['files'][MANIFEST] and pin(I['OWNER9_MANIFEST.json'])==O['files'][MANIFEST],'both complete branch manifests')
    before_owner=pin(base[OWNERS]);after_owner=pin(I['owners.v9.hepta'])
    rel=parse(I['OWNERS_V9_COMPLETE_RELATION.json'])
    need(before_owner==dict(bytes=20509,sha256='7270186475f7cabcf7ebd35d70b7a17f47e1d7335cc50fb9e5d72da04ece3806') and rel['original_entry']==dict(bytes=881,sha256='eeb62052a2c9ad1045dac3361ca4e7563ac9d358472614b3ac8295a76b1d97dd') and pin(rel['before']['whole_utf8'].encode())=={k:rel['before'][k] for k in ('bytes','sha256')},'whole canonical Owner unit, independent recorded entry pin and intermediate before')
    owner_mid=rel['before']['whole_utf8'].encode()
    for e in rel['whole_edits']:
        owner_mid,_=replace_one(owner_mid,e['before'].encode(),e['after'].encode(),'Owner v9 recorded intermediate edit')
    need(owner_mid==I['owners.v9.hepta']==rel['after']['whole_utf8'].encode(),'whole recorded Owner v9 endpoint')
    old_hash=before_owner['sha256'].encode();new_hash=after_owner['sha256'].encode()
    for key,old in [('OWNER9_SOURCE_BUILDER.py',base[SOURCE_BUILDER]),('OWNER9_EXECUTED_BUILDER.py',I['BASELINE_EXECUTED_BUILDER.py'])]:
        after,edit=replace_one(old,old_hash,new_hash,'exact Owner support binding')
        need(after==I[key],'only complete support pin edit in original builder')
    cap,cap_edits=apply_capacity(base,I,bm);owner=apply_owner(base,I,bm,base)
    need({n:pin(b) for n,b in cap.items()}==C['files'],'exact actual capacity110 endpoint')
    need({n:pin(b) for n,b in owner.items()}==O['files'],'exact published Owner v9 endpoint')
    cap_owner=apply_owner(cap,I,bm,base);owner_cap,owner_cap_edits=apply_capacity(owner,I,bm)
    need(cap_owner==owner_cap,'complete110 two transformation orders equal')
    combined=cap_owner
    changed=sorted(n for n in base if base[n]!=combined[n])
    need(changed==CHANGED and len(base)-len(changed)==105,'exact five changed105 unchanged')
    manifest=checked_manifest(combined[MANIFEST])
    need(manifest['runtime']==cm['runtime'] and unit_row(manifest,'scan3920v1_00')==unit_row(cm,'scan3920v1_00') and
         unit_row(manifest,'owners')==unit_row(om,'owners'),'merged three manifest bindings')
    M0=module(I['BASELINE_EXECUTED_BUILDER.py'],'original');M=module(I['OWNER9_EXECUTED_BUILDER.py'],'combined')
    need(M.LIMITS==M0.LIMITS==B['original14_limits'],'all fourteen original limits unchanged')
    old_runtime,old_units,old_summary,old_calls,old_exports=check_full(M0,base)
    new_runtime,new_units,new_summary,new_calls,new_exports=check_full(M,combined)
    old=M0.parse_source(old_runtime);new=M.parse_source(new_runtime)
    need(old['signatures']==new['signatures'] and old['definitions'].keys()==new['definitions'].keys(),'all4470 original aggregate names and ABI')
    need([n for n in old['definitions'] if old['definitions'][n]!=new['definitions'][n]]==[FUNCTION],'one exact aggregate function change')
    need(old['definitions'][FUNCTION]==I['FUNCTION.before.hepta'] and new['definitions'][FUNCTION]==I['FUNCTION.after.hepta'],'full before/after function')
    need(old_exports==new_exports,'complete64 public exports and signatures unchanged')
    need(len(old_units)==len(new_units)==64 and old_calls==26562 and new_calls==26594,'all64 recomputed call populations')
    protected=parse(I['CAPACITY_SOURCE_PATCH.json'])['protected10']
    need(len(protected)==10 and all(pin(old['definitions'][n])==pin(new['definitions'][n])==v for n,v in protected.items()),'all protected10 entire bodies unchanged')
    source_counts={k:new_summary[k] for k in ('functions','blocks','instructions','units_planned')}
    need(source_counts==C['source_counts'],'exact recomputed aggregate counts')
    physical=dict(before_functions=sum(u['functions'] for _,_,u in old_units),after_functions=sum(u['functions'] for _,_,u in new_units),
                  before_blocks=sum(u['blocks'] for _,_,u in old_units),after_blocks=sum(u['blocks'] for _,_,u in new_units),
                  before_instructions=sum(u['instructions'] for _,_,u in old_units),after_instructions=sum(u['instructions'] for _,_,u in new_units))
    need(physical['after_functions']==physical['before_functions']+2,'actual two Owner private helpers')
    asts=[]
    for name,raw in sorted(combined.items()):
        if name.endswith('.py'):
            ast.parse(raw,filename=name);asts.append(dict(name=name,**pin(raw)))
    proofs=dict(original_summary=old_summary,combined_summary=new_summary,original_external_calls=old_calls,
                combined_external_calls=new_calls,physical_counts=physical,all64_exports_and_ABI_equal=True,
                only_aggregate_function_changed=FUNCTION,protected10=protected,whole110_orders_equal=True,
                changed5=changed,unchanged105=sorted(n for n in base if n not in changed),python_AST=asts,
                parser_scope='Original whole source envelope, counts, limits, all core bodies, ABI and DAG. Native compiler typed semantics and object/image limits remain unexecuted.',
                original14_limits=B['original14_limits'],native_build=None,machine_readback=None,numerical_qualification=None,
                full_SOURCE_admission=None,active_canonical_PROFILE_modified=False)
    return combined,proofs,cap_edits,owner_cap_edits

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--inputs',required=True,type=Path)
    p.add_argument('--fixed',required=True,type=Path)
    group=p.add_mutually_exclusive_group(required=True)
    group.add_argument('--baseline',type=Path)
    group.add_argument('--artifact',type=Path)
    p.add_argument('--output',required=True,type=Path)
    a=p.parse_args();start=time.monotonic();records=[]
    output=clean(a.output)
    need(not output.exists(),'fresh private output')
    fixed=parse(read_file(a.fixed,FIXED_PIN,records));inputs=clean(a.inputs)
    need(inputs.is_dir() and {x.name for x in inputs.iterdir()}==set(fixed) and all(x.is_file() and not x.is_symlink() for x in inputs.iterdir()),'closed exact16 input directory')
    I={n:read_file(inputs/n,row,records) for n,row in sorted(fixed.items())}
    B=parse(I['BASELINE_PROFILE.json']);base={};baseline_extra={}
    if a.artifact is not None:
        artifact=clean(a.artifact)
        artifact_raw=read_file(artifact,ARTIFACT,records)
        del artifact_raw
        with zipfile.ZipFile(artifact) as z:
            need(z.read('restored/PROFILE.json')==I['BASELINE_PROFILE.json'],'actual artifact whole baseline PROFILE')
            for n,row in sorted(B['files'].items()):
                raw=z.read('restored/'+n);need(pin(raw)==row,'actual ZIP canonical member')
                base[n]=raw;records.append(dict(archive=str(artifact),member='restored/'+n,**pin(raw)))
            for key in ('builder','stack_inspector'):
                row=B[key];raw=z.read('restored/'+row['path']);need(pin(raw)=={k:row[k] for k in ('bytes','sha256')},'actual ZIP original helper');baseline_extra[row['path']]=raw
    else:
        baseline=clean(a.baseline)
        need(output!=baseline and baseline not in output.parents and output not in baseline.parents,'independent private output')
        need(read_file(baseline/'PROFILE.json',pin(I['BASELINE_PROFILE.json']),records)==I['BASELINE_PROFILE.json'],'complete fixed baseline profile')
        for folder in B['source_roots'].values():
            observed=set()
            for directory,dirs,files in os.walk(relative(baseline,folder),followlinks=False):
                need(all(not (Path(directory)/d).is_symlink() for d in dirs),'source directory symlink')
                for filename in files:
                    path=Path(directory)/filename;name=path.relative_to(baseline).as_posix();parts=PurePosixPath(name)
                    cache=re.fullmatch(r'([A-Za-z_][A-Za-z_0-9]*)\.cpython-[0-9]+(?:\.opt-[012])?\.pyc',parts.name)
                    if len(parts.parts)>=3 and parts.parts[-2]=='__pycache__' and cache and str(parts.parent.parent/(cache[1]+'.py')) in B['files']:
                        need(stat.S_ISREG(path.lstat().st_mode),'regular generated cache');continue
                    observed.add(name)
            need(observed=={n for n in B['files'] if n.startswith(folder+'/')},'complete original source membership')
        for n,row in sorted(B['files'].items()):base[n]=read_file(relative(baseline,n),row,records)
        for key in ('builder','stack_inspector'):
            row=B[key];baseline_extra[row['path']]=read_file(relative(baseline,row['path']),{k:row[k] for k in ('bytes','sha256')},records)
    need(baseline_extra[EXEC_BUILDER]==I['BASELINE_EXECUTED_BUILDER.py'] and baseline_extra[INSPECTOR]==I['INSPECT_STACK.py'],'both full original helpers')
    combined,proofs,cap_edits,owner_cap_edits=derive(base,I,fixed)
    changes=[]
    for name in CHANGED:
        if name in cap_edits:
            edit=cap_edits[name]
            need(edit==owner_cap_edits[name],'same exact function delta in both orders')
            changes.append(dict(name=name,kind='one exact whole function replacement',**edit))
        else:
            changes.append(dict(name=name,kind='whole file replacement',before=base[name].decode(),after=combined[name].decode(),input=pin(base[name]),output=pin(combined[name])))
    source_relation=dict(schema='heptatorch.owner-v9.capacity-v2.complete-source-relation.v1',
                         base_profile=pin(I['BASELINE_PROFILE.json']),owner_profile=pin(I['OWNER9_PROFILE.json']),capacity_profile=pin(I['CAPACITY_PROFILE.json']),
                         before_files={n:pin(b) for n,b in sorted(base.items())},after_files={n:pin(b) for n,b in sorted(combined.items())},
                         changes=changes,all110_transformation_orders_equal=True,proofs=proofs,
                         owner_v9_recorded_intermediate_relation=pin(I['OWNERS_V9_COMPLETE_RELATION.json']),
                         owner_relation_note='The recorded three edits start at its explicit 33,665-byte intermediate; original_entry is an unchanged independent881-byte entry pin, not that whole unit. The exact canonical20,509-to-v9 whole file is separately retained above.',
                         native_build=None,machine_readback=None,full_SOURCE_admission=None,numerical_qualification=None)
    relation_raw=enc(source_relation)
    index=dict(schema='heptatorch.current110.owner-v9.capacity-v2.prepared-source.v1',status='PREPARED_PRIVATE_COMPOSED_SOURCE_ONLY',
               parent_profiles={k:pin(I[n]) for k,n in [('canonical','BASELINE_PROFILE.json'),('owner_v9','OWNER9_PROFILE.json'),('capacity_v2','CAPACITY_PROFILE.json')]},
               files={n:pin(b) for n,b in sorted(combined.items())},source_counts={k:proofs['combined_summary'][k] for k in ('functions','blocks','instructions','units_planned')},
               external_call_occurrences=proofs['combined_external_calls'],physical_counts=proofs['physical_counts'],
               protected10=proofs['protected10'],source_relation=pin(relation_raw),original14_limits=B['original14_limits'],
               changed_members=CHANGED,unchanged_member_count=105,native_build=None,machine_readback=None,numerical_regression=None,
               full_SOURCE_admission=None,qualification=None,active_canonical_PROFILE_modified=False)
    index_raw=enc(index);profile=copy.deepcopy(parse(I['OWNER9_PROFILE.json']))
    profile['name']='isolated-owner-v9-capacity-v2-source110'
    profile['files']=index['files'];profile['source_counts']=index['source_counts'];profile['source_origin_index']=pin(index_raw)
    profile['source_derivation']=dict(schema='heptatorch.owner-v9.capacity-v2.isolated-composition.v1',
                                      parents=index['parent_profiles'],complete_source_relation=pin(relation_raw),
                                      transformations_commute_all110=True,changed_files=CHANGED,unchanged_files=105,
                                      original_runtime=pin(base[RUNTIME]),current_runtime=pin(combined[RUNTIME]),
                                      original_external_calls=proofs['original_external_calls'],current_external_calls=proofs['combined_external_calls'],
                                      owner_private_helpers=2,canonical_profile_modified=False,native_qualification=None)
    profile_raw=enc(profile)
    profile_relation=enc(dict(schema='heptatorch.owner-v9.capacity-v2.whole-profile-relation.v1',
                              before=dict(**pin(I['OWNER9_PROFILE.json']),whole_utf8=I['OWNER9_PROFILE.json'].decode()),
                              after=dict(**pin(profile_raw),whole_utf8=profile_raw.decode()),native_qualification=None))
    # Repeat descriptor reads before publishing; source snapshots must still equal the fixed originals.
    rechecks=[]
    for row in records:
        if 'path' in row:
            raw=read_file(Path(row['path']),{k:row[k] for k in ('bytes','sha256')},rechecks)
            need(rechecks[-1]['before']==row['before'],'all original versions unchanged at publication')
    output.mkdir();package=output/'package';package.mkdir()
    for n,raw in sorted(combined.items()):put(relative(package,n),raw)
    put(package/'PROFILE.json',profile_raw);put(package/EXEC_BUILDER,I['OWNER9_EXECUTED_BUILDER.py']);put(package/INSPECTOR,I['INSPECT_STACK.py'])
    put(output/'SOURCE_RELATION.json',relation_raw);put(output/'SOURCE_INDEX.json',index_raw);put(output/'PROFILE_WHOLE_RELATION.json',profile_relation)
    put(output/'COMPLETE_INPUT_READBACK.json',enc(dict(before=records,after=rechecks)))
    report=dict(schema='heptatorch.owner-v9.capacity-v2.private-materialization.v1',status='PASS_COMPLETE110_COMPOSITION_SOURCE_ONLY',
                package=str(package),profile=pin(profile_raw),source_index=pin(index_raw),source_relation=pin(relation_raw),
                profile_relation=pin(profile_relation),input_files=len(records),terminal_reads=len(rechecks),
                files=110,changed_files=5,unchanged_files=105,proofs=proofs,elapsed_seconds=time.monotonic()-start,
                native_build=None,machine_readback=None,numerical_qualification=None,full_SOURCE_admission=None)
    put(output/'REPORT.json',enc(report));print(json.dumps(dict(status=report['status'],profile=report['profile'],counts=index['source_counts'],physical=proofs['physical_counts']),sort_keys=True))

if __name__=='__main__':main()
