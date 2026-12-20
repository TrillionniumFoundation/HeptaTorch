"""Compose exact leaf and scan deltas and retain the original 31-unit limits."""
from pathlib import Path
import argparse, ast, hashlib, importlib.util, json, re, stat, sys

PARSER_SHA = 'ce3a497d236630c1d819158bba6bf8831afe14c84460ae5b31382018cbc0d21a'
SOURCE_SHA = 'c5f1ce5c1cc325f8e6731d042d0ee6644759f0655be3d7f04730aa6476b3ab72'
FULL_SHA = '64f3cdb5d211eb9e3f3b4fe9ebb543a0d2fdc05e50e674fdc906985bf37f75d5'
CONTRACT_SHA = '9ecd0ab8b26dd5d7f7910bf1bd9bf5a470f7974eed946eb118f9e3b0a11c0b95'
INPUTS = {}

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def read(path, wanted=None):
    path=Path(path).resolve(strict=True)
    before=path.stat(); assert stat.S_ISREG(before.st_mode)
    raw=path.read_bytes(); after=path.stat()
    assert (before.st_dev,before.st_ino,before.st_size,before.st_mtime_ns,before.st_ctime_ns)==(after.st_dev,after.st_ino,after.st_size,after.st_mtime_ns,after.st_ctime_ns)
    if isinstance(wanted,str):assert pin(raw)['sha256']==wanted, str(path)
    elif wanted is not None:assert pin(raw)==wanted, str(path)
    assert path not in INPUTS or INPUTS[path]==raw
    INPUTS[path]=raw
    return raw

def write(path, raw):
    if not isinstance(raw,bytes):raw=(json.dumps(raw,sort_keys=True,indent=2)+'\n').encode()
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb')as out:out.write(raw)
    assert path.read_bytes()==raw

def load(path, wanted, name):
    raw=read(path,wanted)
    module=importlib.util.module_from_spec(importlib.util.spec_from_file_location(name,path))
    exec(compile(raw,str(path),'exec'),module.__dict__)
    return module

def main():
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument('--basis',required=True,type=Path)
    p.add_argument('--full-source',required=True,type=Path)
    p.add_argument('--leaf-repository',required=True,type=Path)
    p.add_argument('--scan-package',required=True,type=Path)
    p.add_argument('--scan-source',required=True,type=Path)
    p.add_argument('--scan-report-sha256',required=True)
    p.add_argument('--alias-repository',required=True,type=Path)
    p.add_argument('--sum-repository',required=True,type=Path)
    p.add_argument('--lifecycle-recovery',required=True,type=Path)
    p.add_argument('--successor-package',required=True,type=Path)
    p.add_argument('--successor-spec-sha256',required=True)
    p.add_argument('--output',required=True,type=Path)
    a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False)
    P=load(a.leaf_repository/'tools/current_runtime/linker_input32_v1/portable.py',PARSER_SHA,'original_source_parser')
    write(a.output/'sources/prepare.executed.py',read(Path(__file__)))
    write(a.output/'sources/original-parser.py',read(a.leaf_repository/'tools/current_runtime/linker_input32_v1/portable.py',PARSER_SHA))
    contract=json.loads(read(a.leaf_repository/'tools/current_runtime/f64_detach_owner_v1/baseline-contract.json',CONTRACT_SHA))
    old_manifest_raw=read(a.basis/'manifest.json',contract['manifest'])
    old_manifest=json.loads(old_manifest_raw)
    baseline_report=json.loads(read(a.basis/'build.json'))
    assert baseline_report['source_sha256']==SOURCE_SHA
    assert baseline_report['native_sha256']=='c0d3543464a91c785d41c74d490796b789fc6febff9830335733d319ef7971bf'
    assert baseline_report['limits']==contract['limits']
    limits=contract['limits']
    legacy_parser=read(a.leaf_repository/'tools/current_runtime/linker_input32_v1/portable.py',PARSER_SHA)
    legacy_owner=b'eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e'
    current_owner=b'7270186475f7cabcf7ebd35d70b7a17f47e1d7335cc50fb9e5d72da04ece3806'
    owner_record=next(row for row in contract['units']if row['name']=='owners')
    assert owner_record['source']['sha256']==current_owner.decode()
    read(a.basis/'owners.hepta',owner_record['source'])
    assert legacy_parser.count(legacy_owner)==1 and current_owner not in legacy_parser
    current_parser=legacy_parser.replace(legacy_owner,current_owner,1)
    assert current_parser.replace(current_owner,legacy_owner,1)==legacy_parser
    old_functions={n.name:ast.dump(n,include_attributes=False)for n in ast.parse(legacy_parser).body if isinstance(n,ast.FunctionDef)}
    new_functions={n.name:ast.dump(n,include_attributes=False)for n in ast.parse(current_parser).body if isinstance(n,ast.FunctionDef)}
    assert old_functions==new_functions
    parser_derivation=dict(before=pin(legacy_parser),after=pin(current_parser),
                           old_owner_sha256=legacy_owner.decode(),current_owner_sha256=current_owner.decode(),
                           unchanged_current_owner_source=owner_record['source'],whole_source_inverse=True,
                           all_parser_function_bodies_unchanged=True,original_limits_unchanged=True)
    write(a.output/'sources/current-support-parser.py',current_parser)
    write(a.output/'sources/current-support-parser-inverse.json',parser_derivation)
    previous_limits=P.LIMITS.copy()
    P=load(a.output/'sources/current-support-parser.py',pin(current_parser),'current_support_source_parser')
    assert P.LIMITS==previous_limits and P.SUPPORT['owners']==current_owner.decode()
    original=read(a.basis/'runtime.hepta',SOURCE_SHA)
    full_original=read(a.full_source,FULL_SHA)
    before=P.parse_source(original); full_before=P.parse_source(full_original)
    assert before['functions']==3720 and full_before['functions']==3924
    assert all(full_before['definitions'][n]==b for n,b in before['definitions'].items())
    for name,want in contract['toolchain'].items():read(a.basis/'toolchain'/name,want)
    read(a.basis/'heptatorch',contract['native'])

    leaf_dir=a.leaf_repository/'tools/current_runtime/rank5_leaf_dispatch_v1'
    leaf_spec=json.loads(read(leaf_dir/'source-change-v3.json'))
    assert leaf_spec['original_projected_runtime_sha256']==SOURCE_SHA
    changes={}; inverses=[]
    for row in leaf_spec['edits']:
        name=row['function']; old=read(leaf_dir/row['original_file'],row['original_sha256']);new=read(leaf_dir/row['replacement_file'],row['replacement_sha256'])
        assert name not in changes and before['definitions'][name]==old and old!=new
        changes[name]=new;inverses.append((name,old,new))
    assert len(changes)==4
    leaf_runtime=original
    for name,old,new in inverses:
        assert leaf_runtime.count(old)==1;leaf_runtime=leaf_runtime.replace(old,new,1)
    assert pin(leaf_runtime)['sha256']==leaf_spec['replacement_projected_runtime_sha256']

    scan_report_raw=read(a.scan_source/'source-report.json',a.scan_report_sha256)
    scan_report=json.loads(scan_report_raw)
    assert scan_report['status']=='PASS_SOURCE_GENERATION_AND_COMPLETE_INVERSE'
    assert scan_report['new_functions_count']==16 and scan_report['whole_source_inverse']
    assert scan_report['source_input']['sha256']==SOURCE_SHA
    lock=json.loads(read(a.scan_package/'source-lock.json',scan_report['source_lock']))
    for name,wanted in lock['functions'].items():
        body=read(a.scan_package/'original-functions'/(name+'.hepta'),wanted)
        assert before['definitions'][name]==full_before['definitions'][name]==body
    members={r['path']:r for r in scan_report['members']}
    for name in ('partial_apply_node','incoming_describe'):
        old_name='inverses/'+name+'.old.hepta';new_name='inverses/'+name+'.new.hepta'
        old=read(a.scan_source/old_name,{k:members[old_name][k]for k in('bytes','sha256')})
        new=read(a.scan_source/new_name,{k:members[new_name][k]for k in('bytes','sha256')})
        assert name not in changes and before['definitions'][name]==old and old!=new
        changes[name]=new;inverses.append((name,old,new))
    helpers={}
    for name in scan_report['new_functions']:
        rel='helpers/'+name+'.hepta';wanted=members[rel]
        body=read(a.scan_source/rel,{k:wanted[k]for k in('bytes','sha256')})
        assert body.startswith(('fn '+name+'(').encode())and body.endswith(b'\nend\n')
        helpers[name]=body
    assert len(helpers)==16 and not helpers.keys()&full_before['definitions'].keys()
    # The original store helper's ABI returns success, independently of the word written.
    raw_store=helpers['scanpartial_v1_raw_store']
    assert b'"function":"put4"'in raw_store
    assert re.search(rb'const\(\) \{"value":1\}\n  ret\([A-Za-z0-9_]+\)',raw_store), 'require the corrected raw-store ABI'

    # Preserve the concurrently published rank-N F32 alias-mutation repair.
    alias_dir=a.alias_repository/'tools/current_runtime/alias_mutation_dispatch_v1'
    alias_raw=read(alias_dir/'source-change.json','9c8963a9bf67fd2e63f7aba61cc14d3c659ac645944505b5dd92ca28291bc228')
    alias_spec=json.loads(alias_raw)
    assert alias_spec['original_projected_runtime_sha256']==SOURCE_SHA
    assert len(alias_spec['edits'])==5
    alias_reviewed=original
    for row in alias_spec['edits']:
        name=row['function']
        if name in changes:
            matches=[(old,new)for key,old,new in inverses if key==name]
            assert len(matches)==1
            old,new=matches[0]
            assert pin(old)['sha256']==row['original_sha256'] and pin(new)['sha256']==row['replacement_sha256']
        else:
            assert name=='f64elementaryfill3132_previous_u1524_rankn_fill_admit'
            old=read(alias_dir/row['original_file'],row['original_sha256'])
            new=read(alias_dir/row['replacement_file'],row['replacement_sha256'])
            assert before['definitions'][name]==old and old!=new
            changes[name]=new;inverses.append((name,old,new))
        assert alias_reviewed.count(old)==1;alias_reviewed=alias_reviewed.replace(old,new,1)
    assert pin(alias_reviewed)['sha256']==alias_spec['replacement_projected_runtime_sha256']
    assert len(changes)==7 and len(inverses)==7 and len(helpers)==16
    write(a.output/'sources/alias-source-change.json',alias_raw)

    # Join all five published F64 all-element-sum replacements.
    sum_dir=a.sum_repository/'tools/current_runtime/f64_sum_ad_v1/source'
    sum_raw=read(sum_dir/'source-change.json','48a399e1a2484f5dd672fa2ac6cae1030a60abaa862f0d8c9c026f1df4e1e6ff')
    sum_spec=json.loads(sum_raw)
    assert not sum_spec['added_functions']and not sum_spec['added_exports']
    assert len(sum_spec['edits'])==5 and len(sum_spec['added_imports'])==1
    assert pin(leaf_runtime)['sha256']==sum_spec['original_projected_runtime_sha256']
    sum_reviewed=leaf_runtime
    for row in sum_spec['edits']:
        name=row['function']
        old=read(sum_dir/row['original_file'],row['original_sha256'])
        new=read(sum_dir/row['replacement_file'],row['replacement_sha256'])
        assert name not in changes and before['definitions'][name]==old and old!=new
        assert sum_reviewed.count(old)==1;sum_reviewed=sum_reviewed.replace(old,new,1)
        changes[name]=new;inverses.append((name,old,new))
    assert pin(sum_reviewed)['sha256']==sum_spec['replacement_projected_runtime_sha256']
    assert len(changes)==12 and len(inverses)==12 and len(helpers)==16
    write(a.output/'sources/f64-sum-source-change.json',sum_raw)

    # Validate the one-body epoch adaptation against the exact 3940 VJP/leaf source.
    reviewed=original
    for name,old,new in inverses:
        if name in ('f64elementaryfill3132_previous_u1524_rankn_fill_admit','reduce','f64ad_node_valid','f64ad_backward','typedclone2711_previous_tensor_row_release','unifiedhalf2876_previous_command_argument'):
            continue
        assert reviewed.count(old)==1;reviewed=reviewed.replace(old,new,1)
    reviewed+=b''.join(helpers.values())
    assert pin(reviewed)['sha256']=='5d20dc25564dd08ccd9dd12d3e05d5ebc98b8c9bf93abbe16e991fbb483c79c8'
    # Recovered complete bodies are inputs; missing historical receipts remain missing.
    epoch_dir=a.lifecycle_recovery/'source/epoch'
    spec_raw=read(epoch_dir/'source-change.json','c17809251aee8dda3e62945bea0bb4a8916b5d3821079cb168e68c805faa7c69')
    spec=json.loads(spec_raw);name=spec['function']
    assert name=='scanad3845_basic'and spec['whole_body_inverse']and len(spec['edits'])==1
    old=read(epoch_dir/spec['old']['path'],{k:spec['old'][k]for k in('bytes','sha256')})
    new=read(epoch_dir/spec['new']['path'],{k:spec['new'][k]for k in('bytes','sha256')})
    assert name not in changes and before['definitions'][name]==full_before['definitions'][name]==old
    assert pin(old)['sha256']=='7ba9d654bde32f780a679e962ca6752eca6b42f25248c2e5de2f9d43b9e71f83'
    assert pin(new)['sha256']=='c949c400520e2865286781aaa4f4ccee44cbf888d44c32e3985925eb925b6f7b'
    edit=spec['edits'][0];before_text=edit['before'].encode();after_text=edit['after'].encode()
    assert edit['count']==old.count(before_text)==new.count(after_text)==1
    assert old.replace(before_text,after_text,1)==new and new.replace(after_text,before_text,1)==old
    assert reviewed.count(old)==1
    assert pin(reviewed.replace(old,new,1))['sha256']=='0c30a18d2199dcd9575ba596776bc38a20db6c013c557e2b761415abed0469d7'
    changes[name]=new;inverses.append((name,old,new))
    assert len(changes)==13 and len(inverses)==13 and len(helpers)==16
    assert not any(n.startswith('scangrad_v1_')for n in helpers)
    assert 'scanad3845_binding'not in changes and 'gradient_get_public'not in changes
    write(a.output/'sources/epoch-source-change.json',spec_raw)
    recovery_raw=read(a.lifecycle_recovery/'recovery-report.json','c99eb8d7c55a3b6a6d4da50cf0fe4caf4b325699206600844765db880ffa6e32')
    recovery=json.loads(recovery_raw)
    assert recovery['source_recovery_only']and not recovery['historical_native_qualification_transferred']
    assert recovery['missing_originals']
    write(a.output/'sources/recovered-lifecycle-source.json',recovery_raw)

    def compose(raw):
        result=raw
        for name,old,new in inverses:
            assert result.count(old)==1;result=result.replace(old,new,1)
        tail=b''.join(helpers.values());result+=tail
        inverse=result[:-len(tail)]
        for name,old,new in reversed(inverses):
            assert inverse.count(new)==1;inverse=inverse.replace(new,old,1)
        assert inverse==raw
        return result
    # Apply complete reviewed successors to the independently checked epoch baseline.
    successor_raw=read(a.successor_package/'source-change.json',a.successor_spec_sha256)
    successor=json.loads(successor_raw)
    assert successor['schema']=='heptatorch.lifecycle-successor.whole-source-bundle.v1'
    assert successor['whole_source_inverses']and successor['published_f64_whole_inverse']
    assert not successor['added_functions']and len(successor['changes'])==8
    predecessor=compose(original);full_predecessor=compose(full_original)
    assert pin(predecessor)==successor['input_projected']
    assert pin(full_predecessor)==successor['input_full']
    seen_successors=set()
    for row in successor['changes']:
        name=row['function']
        assert name in before['definitions']and name not in seen_successors
        seen_successors.add(name)
        for field in ('old','new'):
            path=Path(row[field]['path'])
            assert not path.is_absolute()and '..'not in path.parts
        old=read(a.successor_package/row['old']['path'],{k:row['old'][k]for k in('bytes','sha256')})
        new=read(a.successor_package/row['new']['path'],{k:row['new'][k]for k in('bytes','sha256')})
        assert old!=new and old==changes.get(name,before['definitions'][name])
        assert predecessor.count(old)==full_predecessor.count(old)==1
        assert old.startswith(('fn '+name+'(').encode())and new.startswith(('fn '+name+'(').encode())
        if name in changes:
            matches=[i for i,(key,base,previous)in enumerate(inverses)if key==name]
            assert len(matches)==1
            i=matches[0];key,base,previous=inverses[i]
            assert previous==old
            inverses[i]=(name,base,new)
        else:
            assert before['definitions'][name]==old
            inverses.append((name,old,new))
        changes[name]=new
        write(a.output/'successor-inverses'/(name+'.old.hepta'),old)
        write(a.output/'successor-inverses'/(name+'.new.hepta'),new)
    assert len(changes)==len(inverses)==19 and len(helpers)==16
    current=compose(original);full_current=compose(full_original)
    assert pin(current)==successor['output_projected']
    assert pin(full_current)==successor['output_full']
    write(a.output/'sources/lifecycle-successor-source-change.json',successor_raw)
    parsed=P.parse_source(current);full_parsed=P.parse_source(full_current)
    assert parsed['functions']==3736 and full_parsed['functions']==3940
    assert set(parsed['definitions'])-set(before['definitions'])==set(helpers)
    assert set(full_parsed['definitions'])-set(full_before['definitions'])==set(helpers)
    for original_parsed,new_parsed in ((before,parsed),(full_before,full_parsed)):
        assert {n for n,b in original_parsed['definitions'].items()if new_parsed['definitions'][n]!=b}==set(changes)
        assert all(original_parsed['signatures'][n]==new_parsed['signatures'][n]for n in original_parsed['definitions'])
    assert all(full_parsed['definitions'][n]==b for n,b in parsed['definitions'].items())
    write(a.output/'runtime.hepta',current);write(a.output/'full-aggregate.hepta',full_current)
    write(a.output/'sources/scan-source-report.json',scan_report_raw)
    for name,old,new in inverses:
        write(a.output/'inverses'/(name+'.old.hepta'),old);write(a.output/'inverses'/(name+'.new.hepta'),new)
    for name,body in helpers.items():write(a.output/'helpers'/(name+'.hepta'),body)

    names=[r['name']for r in old_manifest['units']]; assert len(names)==31 and names[0]=='rng03'and names[-1]=='owners'
    core_names=names[1:-1];original_units={};old_raw={};where={};original_position={};providers={}
    for i,row in enumerate(old_manifest['units']):
        name=row['name'];raw=read(a.basis/(name+'.hepta'),row['sha256']);unit=P.parse_source(raw,unit=True)
        wanted=next(r for r in contract['units']if r['name']==name)
        assert pin(raw)==wanted['source'];read(a.basis/(name+'.o'),wanted['object'])
        old_raw[name]=raw;original_units[name]=unit
        for fn in unit['exports']:
            assert fn not in providers;providers[fn]=unit['definitions'][fn]
        if name in core_names:
            where.update({fn:i-1 for fn in unit['definitions']})
            for j,fn in enumerate(unit['definitions']):original_position[fn]=(i-1,j)
    assert set(where)==set(before['definitions'])
    baseline_where=where.copy()
    where.update({n:(17 if n=='scanpartial_v1_previous_partial_apply_node'else 14)for n in helpers})
    # Hoist whole callees only when needed to preserve the original module DAG.
    moved=True
    while moved:
        moved=False
        for fn,targets in parsed['calls'].items():
            for callee in targets&where.keys():
                if where[callee]>where[fn]:where[callee]=where[fn];moved=True
    locations={name:[fn for fn in parsed['definitions']if where[fn]==i]for i,name in enumerate(core_names)}
    for name in core_names:
        locations[name].sort(key=lambda fn:original_position.get(fn,(29,list(helpers).index(fn)if fn in helpers else 0)))
    provider_bodies=dict(providers,**parsed['definitions'])
    manifest=dict(schema='heptatorch.complete-runtime-source.v1',name='scan3940_leaf_and_mixed_view',runtime=dict(path='runtime.hepta',sha256=pin(current)['sha256'],**{k:parsed[k]for k in('functions','blocks','instructions')}),units=[])
    measurements=[];external_calls=0;overruns=[];changes_units=[]
    for name in names:
        if name not in core_names:
            raw=old_raw[name];unit=original_units[name]
        else:
            functions=locations[name];local=set(functions)
            needed=set().union(*(parsed['calls'][fn]for fn in functions))-local
            original_unit=original_units[name]
            ordered_imports=[n for n in original_unit['imports']if n not in local]
            ordered_imports+=sorted(needed-set(ordered_imports))
            headers=[]
            for target in ordered_imports:
                header=provider_bodies[target].splitlines(keepends=True)[0]
                header=re.sub(rb'entry\([A-Za-z0-9_]+\)\n$',b'external()\n',header)
                assert header.endswith(b'external()\n');headers.append(header)
            raw=old_raw[name].splitlines(keepends=True)[0]+('exports('+','.join(functions)+')\n').encode()+b''.join(headers)+b''.join(parsed['definitions'][fn]for fn in functions)
            if functions==list(original_unit['definitions'])and all(parsed['definitions'][fn]==body for fn,body in original_unit['definitions'].items())and needed<=set(original_unit['imports']):
                raw=old_raw[name]
            # Measure without relaxing the parser's original hard limits.
            signatures=len(P.HEADER.findall(raw));blocks=len(re.findall(rb'^block ',raw,re.M));instructions=raw.count(b' = ')
            measured=dict(source_bytes=len(raw),functions=signatures,blocks=blocks,instructions=instructions)
            bad={k:v for k,v in measured.items()if v>limits[k]}
            if bad:overruns.append(dict(unit=name,overruns=bad))
            measurements.append(dict(unit=name,**measured))
            write(a.output/'units'/(name+'.hepta'),raw)
            if raw!=old_raw[name]:
                changes_units.append(name);write(a.output/'unit-inverses'/(name+'.original.hepta'),old_raw[name])
            if bad:continue
            unit=P.parse_source(raw,unit=True)
        if name not in core_names:write(a.output/'units'/(name+'.hepta'),raw)
        external_calls+=sum(t.decode()in unit['imports']for t in P.CALL.findall(raw))
        manifest['units'].append(dict(name=name,path='units/'+name+'.hepta',sha256=pin(raw)['sha256']))
    relocation=[dict(function=n,before=core_names[baseline_where[n]],after=core_names[where[n]])for n in baseline_where if baseline_where[n]!=where[n]]
    preliminary=dict(overruns=overruns,measurements=measurements,relocations=relocation,new_helpers={n:core_names[where[n]]for n in helpers},external_calls=external_calls)
    write(a.output/'partition-measurements.json',preliminary)
    assert not overruns,overruns
    assert len(manifest['units'])==31 and external_calls<=32768
    write(a.output/'manifest.json',manifest)
    def bind(path,wanted):return read(path,wanted)
    checked_runtime,units,checked=P.check_sources(manifest,a.output,bind)
    assert checked_runtime==current and len(units)==31
    for fn,old in before['definitions'].items():
        assert parsed['definitions'][fn]==changes.get(fn,old)
    for path,raw in INPUTS.items():assert path.read_bytes()==raw, 'input changed during source preparation'
    report=dict(schema='heptatorch.scan3940.integration-source.v1',status='PASS_COMPLETE_SOURCE_INVERSES_AND_31_UNIT_ADMISSION',
                previous_source=pin(original),source=pin(current),full_previous=pin(full_original),full_source=pin(full_current),
                projected_functions=3736,full_functions=3940,new_functions=list(helpers),changed_functions=list(changes),
                original_functions_removed=[],complete_source_inverses=True,all_unchanged_bodies_preserved=True,
                original_unit_count=31,current_unit_count=31,changed_units=changes_units,whole_function_relocations=relocation,
                external_calls=external_calls,limits=limits,source_admission=checked,parser_derivation=parser_derivation,
                inputs={str(p):pin(b)for p,b in INPUTS.items()},
                native_executed=False,numerical_qualification=False,old_physical_qualification_transferred=False)
    write(a.output/'source-report.json',report)
    print(json.dumps({k:v for k,v in report.items()if k not in('inputs','source_admission')},sort_keys=True),flush=True)

if __name__=='__main__':main()
