#!/usr/bin/env python3
"""Compose complete complex Owner/rank-N support onto the pinned typed R53 source."""
import argparse, ast, copy, gzip, hashlib, json, lzma, re, sys, traceback, types
from pathlib import Path

HERE=Path(__file__).resolve().parent
REPOSITORY=HERE.parents[2]
COMMON='tools/current_runtime/integrated_compat_r53_v1/apply.py'
COMMON_SHA='8644570d95314cf881216ae7bbb869330d1a50f0076be9a9b0d2910e1fb353db'
INPUTS_SHA='5aaf45e46ea30e9051ab9300077acaf7d586c40b5c328dadb5e51596623ff67e'
R50='tools/current_runtime/r50.py'
GUARDS='tools/current_runtime/alpha_block_capacity_source_r47_v1/original/'
USES='tools/current_runtime/integrated_highcomplex_r53_v1/ssa_uses.py'
CAPACITY='tools/current_runtime/integrated_highcomplex_r53_v1/capacity.py'
CAPACITY_SPEC='tools/current_runtime/integrated_highcomplex_r53_v1/CAPACITY_SPEC.json.gz'
BASE_PATCH='tools/current_runtime/integrated_highcomplex_r53_v1/BASE_PATCH_SPEC.json.xz'
PREFIX='source82/tools/current_runtime/source/'
RUNTIME=PREFIX+'runtime.hepta'
MANIFEST=PREFIX+'manifest.json'
BUILDER='source82/tools/current_runtime/build.py'
COMPONENTS={COMMON,R50,USES,CAPACITY,CAPACITY_SPEC,BASE_PATCH}|{GUARDS+n for n in ('NATIVE_SSA_CAPACITY_GUARD.py',
    'SSA_DECLARATION_UNIQUENESS.py','SSA_CHECK.original.py','SSA_PROFILE.json')}

def require(ok,message):
    if not ok: raise ValueError(message)

def pin(raw):
    return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}

def module(name,path,raw):
    result=types.ModuleType(name); result.__file__=str(path)
    exec(compile(raw,str(path),'exec'),result.__dict__)
    return result

def record_bytes(record):
    raw=record['text'].encode('utf-8')
    require(pin(raw)=={k:record[k] for k in ('bytes','sha256')},'complete recipe body identity')
    return raw

def encoded(value):
    return (json.dumps(value,sort_keys=True,indent=2)+'\n').encode()

def gzrecord(path,value):
    raw=encoded(value); packed=gzip.compress(raw,mtime=0); path.write_bytes(packed)
    require(gzip.decompress(path.read_bytes())==raw,'compressed proof readback')
    return {'compressed':pin(packed),'decoded':pin(raw)}

def compose(builder,before,spec):
    parsed=builder.parse_source(before[RUNTIME]); old=parsed['definitions']
    definitions=dict(old); changes=spec['native_functions']
    for name,change in changes.items():
        require((change['before'] is None)==(name not in old),'complete native preimage membership')
        if change['before'] is not None:
            require(old[name]==record_bytes(change['before']),'complete native preimage: '+name)
        definitions[name]=record_bytes(change['after'])
    runtime=before[RUNTIME][:before[RUNTIME].index(b'fn ')]+b''.join(definitions.values())
    final=builder.parse_source(runtime)
    require(all(final['signatures'][n]==s for n,s in parsed['signatures'].items()),'all existing native ABIs preserved')
    require(sorted(n for n in old if old[n]==definitions[n])==spec['unchanged_joint_functions'],
            'complete unchanged function population')
    manifest=json.loads(before[MANIFEST]); owners={}; units={}; headers={}
    for name,body in definitions.items(): headers[name]=body.split(b' entry(',1)[0]+b' external()\n'
    for row in manifest['units']:
        raw=before[PREFIX+row['path']]; unit=builder.parse_source(raw,unit=True)
        units[row['name']]=(raw,unit)
        if row['name'] not in builder.SUPPORT:
            for name in unit['definitions']: owners[name]=row['name']
        for match in re.finditer(rb'^fn [^\n]+ external\(\)\n',raw,re.M):
            name=match[0].split(b'(')[0][3:].decode()
            headers.setdefault(name,match[0])
        for name,body in unit['definitions'].items():
            headers.setdefault(name,body.split(b' entry(',1)[0]+b' external()\n')
    for name,move in spec['owner_moves'].items():
        require(owners.get(name)==move['before'],'complete owner preimage')
        owners[name]=move['after']
    require(set(owners)==set(definitions),'all function owners')
    after=dict(before); after[RUNTIME]=runtime; physical=[]
    for row in manifest['units']:
        name=row['name']; raw,unit=units[name]
        if name in builder.SUPPORT: continue
        names=[n for n in unit['definitions'] if owners[n]==name]
        names.extend(n for n in definitions if owners[n]==name and n not in names)
        wanted=set().union(*(final['calls'][n] for n in names))-set(names)
        imports=[n for n in unit['imports'] if n in wanted]
        imports.extend(sorted(wanted-set(imports)))
        new=(raw.split(b'\n',1)[0]+b'\nexports('+','.join(names).encode()+b')\n'
             +b''.join(headers[n] for n in imports)+b''.join(definitions[n] for n in names))
        after[PREFIX+row['path']]=new
        checked=builder.parse_source(new,unit=True)
        physical.append({'name':name,'before':pin(raw),'after':pin(new),
            'signatures':len(checked['signatures']),'blocks':checked['blocks'],
            'instructions':checked['instructions'],'imports':imports,'exports':names})
    for name,change in spec['client_files'].items():
        require(before[name]==record_bytes(change['before']),'whole client preimage')
        after[name]=record_bytes(change['after'])
        compile(ast.parse(after[name]),name,'exec')
    successor=copy.deepcopy(manifest)
    require('expected_native_sha256' not in successor and
            all('expected_object_sha256' not in row for row in successor['units']),
            'no inherited native/object expectations')
    successor['name']='integrated_highcomplex_r53_v1'
    successor['runtime'].update(sha256=pin(runtime)['sha256'],
        **{k:final[k] for k in ('functions','blocks','instructions')})
    for row in successor['units']: row['sha256']=pin(after[PREFIX+row['path']])['sha256']
    after[MANIFEST]=builder.json_bytes(successor)
    require({n:pin(v) for n,v in after.items()}==spec['after_files'],'all110 exact planned postimages')
    return after,successor,parsed,final,units,physical

def inverse(before,after,old,final,old_units,spec):
    reversed_definitions=dict(final['definitions'])
    for name,change in reversed(list(spec['native_functions'].items())):
        require(reversed_definitions[name]==record_bytes(change['after']),'complete function inverse postimage')
        if change['before'] is None:
            del reversed_definitions[name]
        else:
            reversed_definitions[name]=record_bytes(change['before'])
    require(set(reversed_definitions)==set(old['definitions']),'inverse function membership')
    restored=dict(after)
    restored[RUNTIME]=(before[RUNTIME][:before[RUNTIME].index(b'fn ')]+
                       b''.join(reversed_definitions[n] for n in old['definitions']))
    manifest=json.loads(before[MANIFEST]); headers=[]
    for row in manifest['units']:
        name=row['name']; raw,parsed=old_units[name]
        if name in ('rng03','owners'):
            require(after[PREFIX+row['path']]==raw,'unchanged complete support unit')
            continue
        first=next(iter(parsed['definitions'].values()))
        offset=raw.index(first)
        old_prefix=raw[:offset]
        restored[PREFIX+row['path']]=old_prefix+b''.join(reversed_definitions[n] for n in parsed['definitions'])
        headers.append({'unit':name,'original_prefix':pin(old_prefix),
                        'original_definition_order':list(parsed['definitions'])})
    for name,change in spec['client_files'].items():
        require(after[name]==record_bytes(change['after']),'whole client inverse postimage')
        restored[name]=record_bytes(change['before'])
    restored[MANIFEST]=before[MANIFEST]
    require(restored==before,'complete110 inverse reconstruction')
    return {'all110_inverse_exact':True,'files':{n:pin(v) for n,v in restored.items()},
            'native_function_inverses':len(spec['native_functions']),'physical_headers':headers,
            'client_file_inverses':len(spec['client_files'])}

def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    parser.add_argument('--parent-source',type=Path,required=True)
    parser.add_argument('--parent-index-sha256',required=True)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args(argv); output=None
    report={'schema':'heptatorch.integrated-highcomplex.source.r53.v1','status':'PREPARING',
        'actual_cold':None,'actual_native':None,'compiler_executed':False,'native_executed':False,
        'inherited_native_qualification':False,'runtime_qualified':False,'full_pytorch_rewrite_complete':False}
    try:
        require(sys.version_info>=(3,12) and sys.flags.isolated and sys.flags.no_site
                and sys.flags.dont_write_bytecode and not sys.flags.optimize,
                'use unoptimized Python >=3.12 -I -S -B')
        common_raw=(REPOSITORY/COMMON).read_bytes()
        require(pin(common_raw)['sha256']==COMMON_SHA,'pinned complete common source')
        common=module('highcomplex_common',REPOSITORY/COMMON,common_raw)
        read=common.read
        inputs_raw=read(HERE/'PINNED_INPUTS.json')
        require(pin(inputs_raw)['sha256']==INPUTS_SHA,'complete fixed input index')
        inputs=json.loads(inputs_raw)
        component_raw=read(HERE/'COMPONENT_PINS.json')
        require(pin(component_raw)==inputs['components'],'complete component index')
        component_index=json.loads(component_raw)['files']
        require(set(component_index)==COMPONENTS,'exact original component population')
        components={n:read(REPOSITORY/n) for n in component_index}
        require(all(pin(v)==component_index[n] for n,v in components.items()),'all component pins')
        packed=read(HERE/'PATCH_SPEC.json.xz')
        require(pin(packed)==inputs['patch_compressed'],'complete compressed recipe')
        spec_raw=lzma.decompress(packed,memlimit=128*1024*1024)
        require(pin(spec_raw)==inputs['patch_decoded'],'complete decoded recipe')
        spec=json.loads(spec_raw)
        require(spec['schema']=='heptatorch.integrated-highcomplex.patch.r53.v1','recipe schema')
        entry=module('highcomplex_r50',REPOSITORY/R50,components[R50])
        require(entry.LIMITS==common.LIMITS==spec['limits'],'original fourteen limits')
        parent=entry.clean(args.parent_source); target=entry.clean(args.output); base=parent/'candidate'
        require(not target.exists() and parent not in target.parents and target not in parent.parents
                and parent!=target and REPOSITORY not in target.parents,'fresh separate output')
        index_path=parent/'SOURCE_INDEX.json'; index_raw=read(index_path)
        require(pin(index_raw)==inputs['parent_index']==spec['parent_index']
                and pin(index_raw)['sha256']==args.parent_index_sha256,'complete explicit parent index')
        index=json.loads(index_raw)
        require(index['schema']=='heptatorch.integrated-compat.source110.r53.v1'
                and index['status']=='PASS_INTEGRATED_SOURCE_ONLY' and index['unit_count']==64
                and index['limits']==entry.LIMITS,'complete typed parent source contract')
        package=REPOSITORY/'runtime/combined47_native_r47'
        donor_index,donor_index_raw,donor_archive,donor=entry.load_package(package)
        require(pin(donor_index_raw)==inputs['donor_index']==spec['donor_index'] and
                pin(donor_archive)==inputs['donor_archive']==spec['donor_archive'],'complete donor package')
        require(len(index['files'])==110 and set(index['files'])==set(donor)==set(spec['before_files']),
                'complete original82 plus both14 names')
        common.tree(base,index['files'])
        before={n:read(base/n) for n in index['files']}
        require({n:pin(v) for n,v in before.items()}==index['files']==spec['before_files'],'all110 parent pins')
        require(pin(before[BUILDER])['sha256']==entry.BUILDER_SHA256,'unchanged original builder')
        builder=module('highcomplex_builder',base/BUILDER,before[BUILDER])
        require(builder.LIMITS==entry.LIMITS,'builder original fourteen limits')
        manifest=entry.parse(before[MANIFEST])
        old_raw,old_checked,old_summary=builder.check_sources(manifest,base/PREFIX,builder.read_file)
        donor_root=target/'donor-input-check'
        def donor_read(path,expected):
            raw=donor[PREFIX+str(path.relative_to(donor_root))]
            require(pin(raw)['sha256']==expected,'whole donor source binding')
            return raw
        donor_raw,donor_units,donor_summary=builder.check_sources(
            entry.parse(donor[MANIFEST]),donor_root,donor_read)
        donor_functions=builder.parse_source(donor_raw)['definitions']
        base_patch_raw=lzma.decompress(components[BASE_PATCH],memlimit=128*1024*1024)
        base_spec=json.loads(base_patch_raw)
        require(all(base_spec[k]==spec[k] for k in ('parent_index','donor_index','donor_archive',
                'limits','before_files','owner_moves','client_files','resolutions','post_merge_repairs')),
                'exact complete pre-capacity composition origin')
        base_after,_,_,_,_,_=compose(builder,before,base_spec)
        capacity_recipe=json.loads(gzip.decompress(components[CAPACITY_SPEC]))
        require(pin(components[BASE_PATCH])==spec['capacity_increment']['base_patch']
                and pin(components[CAPACITY_SPEC])==spec['capacity_increment']['recipe'],
                'complete pre-capacity recipe identities')
        after,successor,old,final,old_units,physical=compose(builder,before,spec)
        require({k:final[k] for k in spec['source_counts']}==spec['source_counts'],'complete source counts')
        for name,change in spec['native_functions'].items():
            if change['before'] is None:
                require(final['definitions'][name]==donor_functions[name],'exact complete donor helper')
        reverse=inverse(before,after,old,final,old_units,spec)
        target.mkdir(parents=True); output=target; candidate=target/'candidate'
        report.update(parent_index=pin(index_raw),donor_index=pin(donor_index_raw),
            donor_archive=pin(donor_archive),component_index=pin(component_raw),
            implementation=pin(read(Path(__file__).resolve())),limits=entry.LIMITS)
        common.write_json(output/'REPORT.json',report)
        for name,raw in after.items():
            path=candidate/name; path.parent.mkdir(parents=True,exist_ok=True); path.write_bytes(raw)
        common.tree(candidate,after)
        runtime,units,summary=builder.check_sources(successor,candidate/PREFIX,builder.read_file)
        require(runtime==after[RUNTIME] and len(units)==64,'whole written aggregate and units')
        capacity=module('highcomplex_capacity',REPOSITORY/GUARDS/'NATIVE_SSA_CAPACITY_GUARD.py',
                        components[GUARDS+'NATIVE_SSA_CAPACITY_GUARD.py'])
        uniqueness=module('highcomplex_unique',REPOSITORY/GUARDS/'SSA_DECLARATION_UNIQUENESS.py',
                          components[GUARDS+'SSA_DECLARATION_UNIQUENESS.py'])
        ssa=capacity.verify(builder,runtime,units,components[GUARDS+'SSA_CHECK.original.py'],
                            components[GUARDS+'SSA_PROFILE.json'])
        unique=uniqueness.scan(builder,runtime,units)
        uses_checker=module('highcomplex_operand_binding',REPOSITORY/USES,components[USES])
        equivalence=module('highcomplex_alpha_equivalence',REPOSITORY/CAPACITY,components[CAPACITY])
        capacity_proof=equivalence.verify(builder,uses_checker,base_after,after,capacity_recipe)
        capacity_record=gzrecord(output/'CAPACITY_PROOF.json.gz',capacity_proof)
        binding_controls=uses_checker.controls()
        uses=uses_checker.scan(builder,runtime,units)
        binding_proof=gzrecord(output/'OPERAND_BINDING.json.gz',uses)
        common.write_json(output/'OPERAND_BINDING_CONTROLS.json',binding_controls)
        require(uses['status']=='PASS_COMPLETE_OPERAND_BINDING',
                'complete block-local operands and CFG/call signatures')
        require(ssa['status']=='PASS_ORIGINAL_NATIVE_SSA_CAPACITY' and
                ssa['limit_highest_slot']==2047 and ssa['maximum_highest_slot']<=2047,
                'complete original native SSA bound')
        require(unique['status']=='PASS_COMPLETE_DECLARATION_UNIQUENESS','complete declaration uniqueness')
        ssa_proof=gzrecord(output/'NATIVE_SSA.json.gz',ssa)
        uniqueness_proof=gzrecord(output/'DECLARATIONS.json.gz',unique)
        common.write_json(output/'INVERSE.json',reverse)
        whole_functions={n:{'before':None if x['before'] is None else pin(record_bytes(x['before'])),
            'after':pin(final['definitions'][n]),'donor':pin(donor_functions[n]),
            'whole_after_equals_donor':final['definitions'][n]==donor_functions[n]}
            for n,x in spec['native_functions'].items()}
        proof={'functions':whole_functions,'owners':spec['owner_moves'],'physical_units':physical,
            'unchanged_functions':spec['unchanged_joint_functions'],'resolutions':spec['resolutions'],
            'post_merge_repairs':spec.get('post_merge_repairs',[])}
        composition_proof=gzrecord(output/'COMPOSITION_PROOF.json.gz',proof)
        require(all(read(base/n)==v for n,v in before.items()),'all110 original input final reads')
        require(all(read(candidate/n)==v for n,v in after.items()),'all110 output final reads')
        require(read(index_path)==index_raw,'original parent index final read')
        require(all(read(REPOSITORY/n)==v for n,v in components.items()),'all component final reads')
        require(read(HERE/'PATCH_SPEC.json.xz')==packed and read(HERE/'PINNED_INPUTS.json')==inputs_raw
                and read(HERE/'COMPONENT_PINS.json')==component_raw,'complete recipe final reads')
        reread_index,reread_index_raw,reread_archive,reread_donor=entry.load_package(package)
        require(reread_index_raw==donor_index_raw and reread_archive==donor_archive and reread_donor==donor,
                'all110 original donor and package final reads')
        file_index={n:pin(v) for n,v in after.items()}
        source_index={'schema':'heptatorch.integrated-compat.source110.r53.v1',
            'status':'PASS_INTEGRATED_SOURCE_ONLY','extension':'integrated_highcomplex_r53_v1',
            'files':file_index,'source':successor['runtime'],'unit_count':64,'limits':entry.LIMITS,
            'parent_index':pin(index_raw),'gradient_index':index.get('gradient_index'),
            'donor_index':pin(donor_index_raw),'dependency_index':pin(inputs_raw),
            'components':component_index,'actual_source':True,'actual_cold':None,'actual_native':None,
            'runtime_qualified':False,'full_pytorch_rewrite_complete':False}
        common.write_json(output/'SOURCE_INDEX.json',source_index)
        report.update(status='PASS_INTEGRATED_HIGHCOMPLEX_SOURCE_ONLY',source=summary,
            source_index=pin(read(output/'SOURCE_INDEX.json')),parent_source=old_summary,
            donor_source=donor_summary,native_functions_changed=sum(x['before'] is not None
                for x in spec['native_functions'].values()),native_functions_added=sum(x['before'] is None
                for x in spec['native_functions'].values()),owner_moves=len(spec['owner_moves']),
            changed_files=[n for n in after if before[n]!=after[n]],client_files=sorted(spec['client_files']),
            all_existing_native_ABIs_preserved=True,all110_inverse_exact=True,
            all110_parent_inputs_rechecked=True,all110_donor_inputs_rechecked=True,
            all110_outputs_rechecked=True,all_component_sources_rechecked=True,
            maximum_ssa_slot=ssa['maximum_highest_slot'],native_ssa=ssa_proof,
            declaration_uniqueness=uniqueness_proof,operand_binding=binding_proof,
            capacity_equivalence=capacity_record,capacity_forwarders=18,
            capacity_source_instructions_saved=317,capacity_source_blocks_saved=94,
            operand_binding_controls=pin(read(output/'OPERAND_BINDING_CONTROLS.json')),
            composition_proof=composition_proof)
        common.write_json(output/'REPORT.json',report)
        print(json.dumps({'status':report['status'],'source_index':report['source_index'],
            'functions':summary['functions'],'blocks':summary['blocks'],
            'instructions':summary['instructions'],'maximum_ssa_slot':report['maximum_ssa_slot']},sort_keys=True))
        return 0
    except Exception as error:
        report.update(status='FAIL_INTEGRATED_HIGHCOMPLEX_SOURCE',error=repr(error))
        if output is not None:
            (output/'REPORT.json').write_bytes(encoded(report))
            (output/'FAILURE.txt').write_text(traceback.format_exc())
        print(json.dumps({'status':report['status'],'error':repr(error)}),file=sys.stderr)
        return 1

if __name__=='__main__':
    raise SystemExit(main())
