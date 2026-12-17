#!/usr/bin/env python3
"""Preserve every selected source and complete native execution file in a deduplicated archive."""
import hashlib,io,json,lzma,os,shutil,stat,tarfile
from pathlib import Path,PurePosixPath
SOURCE='7297311e3b25100760c316b68fc5a7d5d0247bb0157f2239eac9ab0885165853'
IMAGE='631187656ed6e9cc1e592199cb1d3bfbb1020912a57a74de3919b4b92809d5de'
def need(v,m):
    if not v:raise ValueError(m)
def ident(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def encoded(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def whole(path):
    path=Path(path);a=path.lstat();need(stat.S_ISREG(a.st_mode) and not path.is_symlink(),'ordinary selected original: '+str(path))
    raw=path.read_bytes();b=path.lstat();key=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
    need(key(a)==key(b) and len(raw)==a.st_size,'stable full file')
    return raw,stat.S_IMODE(a.st_mode)
def selected(roots):
    result={}
    for alias,base in sorted(roots.items()):
        root=Path(base).resolve(strict=True)
        need((root.is_dir() or root.is_file()) and str(root).startswith('/data/heptatorch-26f138-'),'exact task-owned complete evidence tree or file')
        need(alias and PurePosixPath(alias).name==alias,'one bounded archive root alias')
        if root.is_file():
            result[alias]=root
            continue
        for p in sorted(root.rglob('*')):
            st=p.lstat();need(not stat.S_ISLNK(st.st_mode),'no evidence symlink')
            if stat.S_ISDIR(st.st_mode):continue
            need(stat.S_ISREG(st.st_mode),'every whole original is ordinary')
            result[alias+'/'+p.relative_to(root).as_posix()]=p
    need(result,'nonempty complete arithmetic and actual-reference corpus')
    return dict(sorted(result.items()))
def verify(config,read,inventory):
    rows=[];original_to_name={r['original_path']:n for n,r in inventory.items()}
    def census(prefix):
        return {n[len(prefix)+1:]:{k:r[k] for k in ('bytes','sha256','mode')} for n,r in inventory.items() if n.startswith(prefix+'/')}
    for group in config['groups']:
        prefix=group['prefix'];execution=prefix+'/execution-v1';family=group['family']
        suite_raw=read(execution+'/report.json');suite=json.loads(suite_raw)
        native_raw=read(execution+'/native/report.json');native=json.loads(native_raw)
        pure_raw=read(execution+'/pure/report.json');pure=json.loads(pure_raw)
        label='PUBLIC2541' if family=='public_f64_arithmetic' else 'SAME5088'
        need(suite['status']=='PASS_COMPLETE_EXACT2662_ARITHMETIC_AND_INDEPENDENT_REPLAY'
             and suite['numerical_qualification'] and native['status']=='PASS' and not native['failures']
             and pure['status']=='PASS_COMPLETE_NEW_'+label+'_U64MAX_ON_EXACT2662'
             and pure['numerical_qualification_PASS'],'whole actual arithmetic/native/pure acceptance')
        for report in (suite,native,pure):
            need(report['source_sha256']==SOURCE and report['native_sha256']==IMAGE and report['all_inputs_unchanged'],
                 'same complete current2662 source and ELF with unchanged inputs')
        need(suite['cases']==native['cases']==native['expected_cases']==len(native['results'])==group['cases']
             and native['group']==pure['group']==family,'every exact original numerical case')
        need(suite['native_report']==pure['original_report']==ident(native_raw) and suite['pure_report']==ident(pure_raw),
             'complete actual suite/native/pure report identities')
        need(suite['previous_PASS_transferred'] is False and pure['previous_PASS_transferred'] is False
             and suite['original_nine_failures_reclassified'] is False
             and suite['all_arithmetic_expected_bits_and_metadata_unchanged']
             and pure['original_cases_expected_values_Owner_and_error_predicates_modified'] is False
             and pure['original_arithmetic_control_predicates_unchanged'] and pure['only_unknown_opcode_operand_changed'],
             'unchanged original arithmetic and Owner predicates')
        need(suite['old_unknown_suffix_opcode']==pure['old_unknown_opcode']==125
             and suite['new_unknown_suffix_opcode']==pure['new_unknown_opcode']==(1<<64)-1
             and suite['expected_unknown_status']==4 and pure['unknown_opcode_substitution_performed'],
             'exact separately declared unknown-operand successor')
        need(pure['native_executed'] is False and pure['Torch_executed'] is False and pure['compiler_executed'] is False
             and not pure['process_launch_attempts'] and pure['original_files_modified'] is False
             and pure['all_original_files_and_modes_unchanged'] and pure['every_original_observed_case_replayed']
             and pure['original_native_status']=='PASS' and pure['original_native_failures']==[]
             and pure['original_qualifier_rejection'] is None,'complete zero-process pure replay, unchanged originals')
        counts=pure['counts'];qualification=pure['original_qualifier_result']
        need(counts==suite['counts'] and qualification==suite['original_qualifier_result']
             and counts['cases']==counts['native_sessions']==counts['passed_cases']==group['cases']
             and counts['failed_cases']==0 and qualification['cases']==qualification['native_sessions']==group['cases']
             and qualification['physical_replay'] is True and qualification['native_executed_by_qualifier'] is False
             and qualification['Torch_executed_by_qualifier'] is False,'whole unchanged original qualifier')
        need(qualification['actual_allocation_refusals']==qualification['identical_request_recoveries']==group['allocation_pairs']
             and qualification['protocol_controls']==group['protocol_controls'],'exact original controls and real allocation pairs')
        for nk,pk,qk in (('frames','frames','frames'),('checks','assertions','assertions'),
                         ('owner_reads','owner_snapshots','owner_snapshots'),('mapping_reads','mapping_reads','mapping_reads')):
            need(native[nk]==counts[pk]==qualification[qk],'entire original physical census')
        outcomes=pure['complete_original_case_outcomes']
        need(len(outcomes)==len(native['results'])==group['cases'],'every original case outcome retained')
        for saved,outcome in zip(native['results'],outcomes):
            need(saved['name']==outcome['name'] and saved['status']==outcome['original_status']=='PASS'
                 and saved['checks']==outcome['original_checks'] and outcome['reproduced_error'] is None
                 and outcome['full_original_finish_equal'] and 'finish' in saved and 'finish_error' not in saved,
                 'every unchanged original case and complete child finish')
        config_doc=json.loads(read(prefix+'/admission-config.json'))
        reference=read(group['reference_prefix']+'/report.json')
        ref_pin={k:config_doc['retained_actual_reference_report'][k] for k in ('bytes','sha256')}
        need(ident(reference)==ref_pin==group['reference_identity']
             and qualification['reference_sha256']==native['reference_sha256']==suite['reference_report']==ref_pin['sha256'],
             'entire same previously executed actual Torch reference')
        need(suite['fresh_actual_Torch_reference'] is False and suite['prior_actual_Torch_reference_fully_rechecked']
             and suite['private_before_after_equal']
             and json.loads(read(execution+'/private-before.json'))==json.loads(read(execution+'/private-after.json')),
             'complete private installation before and after retained-reference verification')
        need(native['reference_directory']==config_doc['reference_directory']==config['roots'][group['reference_prefix']]
             and native['reference_process_directory']==config_doc['reference_execution']==config['roots'][group['reference_process_prefix']],
             'unchanged original actual reference and process paths')
        actual=census(execution+'/native');references=census(group['reference_prefix'])
        need(actual==pure['complete_native_file_inventory'] and references==pure['complete_reference_file_inventory']
             and len(actual)==pure['complete_files_read']==suite['complete_files_read']
             and sum(r['bytes'] for r in actual.values())==pure['complete_file_bytes']
             and len(references)==pure['nested_reference_files_rechecked']
             and sum(r['bytes'] for r in references.values())==pure['nested_reference_bytes_rechecked'],
             'every complete native/reference file, mode and whole population')
        native_names={execution+'/native/'+name for name in actual};bound=set()
        for path,pin in pure['inputs'].items():
            name=original_to_name.get(path)
            if name is None:continue
            need({k:inventory[name][k] for k in ('bytes','sha256','mode')}=={k:pin[k] for k in ('bytes','sha256','mode')},
                 'each archived input equals complete original pure binding')
            if name in native_names:bound.add(name)
        need(bound==native_names,'all native originals were read by the actual independent replay')
        owners=pure['complete_captured_Owner_inventory'];logical=0
        need(len(owners)==pure['complete_captured_Owner_archives']==suite['complete_owner_archives']
             and {r['path'] for r in owners}=={n for n in actual if n.endswith('.owner.xz')}
             and len({r['path'] for r in owners})==len(owners),'all and only complete retained Owner archives')
        for row in owners:
            packed=read(execution+'/native/'+row['path']);decoder=lzma.LZMADecompressor()
            body=decoder.decompress(packed,max_length=row['bytes']+1)
            need(decoder.eof and not decoder.unused_data and ident(body)=={k:row[k] for k in ('bytes','sha256')},
                 'each complete logical Owner body and exact XZ extent')
            logical+=len(body)
        need(logical==pure['complete_captured_Owner_logical_bytes']==suite['complete_owner_logical_bytes'],'all logical Owner bytes')
        stages={r['stage']:r['receipt'] for r in suite['stages']}
        need(set(stages)=={'private-before','private-after','native','independent-pure'},'exact original stage population')
        for phase,receipt in stages.items():
            folder=execution+'/processes/'+phase
            need(receipt==json.loads(read(folder+'/process.json'))==json.loads(read(folder+'/runner.json'))
                 and receipt['started'] and receipt['exit_code']==0 and receipt['stdout_EOF'] and receipt['stderr_EOF']
                 and not receipt['forced_cleanup'] and not receipt.get('timed_out') and not receipt.get('error')
                 and not receipt.get('execution_error') and not receipt['cleanup_errors']
                 and not receipt['running_descendants_after_cleanup'] and not receipt['terminated_process_groups'],
                 'whole successful actual child and original cleanup')
            for stream in ('stdout','stderr'):
                raw=read(folder+'/runner.'+stream)
                need(ident(raw)==dict(bytes=receipt[stream+'_bytes'],sha256=receipt[stream+'_sha256']),'every complete original child stream')
            need(receipt['stderr_bytes']==0,'zero child stderr')
        rows.append(dict(family=family,cases=group['cases'],suite_report=ident(suite_raw),native_report=ident(native_raw),
            pure_report=ident(pure_raw),counts=counts,original_qualification=qualification,
            complete_native_files=len(actual),complete_actual_reference_files=len(references),
            complete_Owner_archives=len(owners),complete_Owner_logical_bytes=logical,
            retained_actual_reference=ref_pin,fresh_Torch_execution_claimed=False))
    return dict(status='PASS_COMPLETE_COMMON2662_ARITHMETIC_EXECUTION_ARCHIVE',groups=rows,
        source_sha256=SOURCE,native_sha256=IMAGE,complete_cases=sum(r['cases'] for r in rows),
        all_selected_original_files_archived=True,external_installed_wheels_and_build_lineage_embedded=False,
        native_executed_by_archiver=False,Torch_executed_by_archiver=False,
        all35_qualified=False,full_pytorch_rewrite_complete=False)

def capture(config):
    out=Path(config['output']);out.mkdir(parents=True,exist_ok=False)
    paths=selected(config['roots']);inventory={};unique={}
    for name,path in paths.items():
        raw,mode=whole(path);pin=ident(raw);inventory[name]=dict(**pin,mode=mode,original_path=str(path))
        unique.setdefault(pin['sha256'],path)
    qualification=verify(config,lambda name:whole(paths[name])[0],inventory)
    save=lambda name,value:(out/name).write_bytes(encoded(value))
    save('selection.json',config)
    archive=out/'complete-cas.tar.xz'
    with tarfile.open(archive,'w:xz',format=tarfile.PAX_FORMAT,preset=4) as tar:
        for digest,path in sorted(unique.items()):
            raw,_=whole(path);need(ident(raw)['sha256']==digest,'original unchanged before archiving')
            info=tarfile.TarInfo('cas/'+digest);info.size=len(raw);info.mode=0o600;info.mtime=info.uid=info.gid=0
            tar.addfile(info,io.BytesIO(raw))
    need(selected(config['roots'])==paths,'complete selected original census unchanged')
    for name,path in paths.items():
        raw,mode=whole(path);need(ident(raw)=={k:inventory[name][k] for k in ('bytes','sha256')} and mode==inventory[name]['mode'],'all complete originals unchanged after capture')
    packed,_=whole(archive);parts=[]
    for offset in range(0,len(packed),8*1024**2):
        data=packed[offset:offset+8*1024**2];name='complete-cas.tar.xz.part-%03d'%(len(parts));(out/name).write_bytes(data);parts.append(dict(path=name,**ident(data)))
    manifest=dict(schema='heptatorch.complete-native-execution-cas.v1',files=len(inventory),original_bytes=sum(r['bytes'] for r in inventory.values()),
        unique_files=len(unique),unique_file_bytes=sum(whole(p)[0].__len__() for p in unique.values()),inventory=inventory,
        archive=ident(packed),parts=parts,configuration=config,qualification=qualification,
        scope='Every file under the explicitly selected source, preflight, native, actual reference, pure and process directories. All per-case Owner/request/response bytes are included. External installed wheels and parent build lineages remain separately bound by their unchanged full inventories.')
    save('manifest.json',manifest);save('qualification.json',qualification)
    print(json.dumps(dict(stage='capture',files=len(inventory),original_bytes=manifest['original_bytes'],unique_files=len(unique),archive=manifest['archive'])),flush=True)
    return manifest
def restore(package,output,compare_current_originals=False):
    package=Path(package);output=Path(output);manifest=json.loads((package/'manifest.json').read_bytes());output.mkdir(parents=True,exist_ok=False)
    packed=bytearray()
    for row in manifest['parts']:
        raw,_=whole(package/row['path']);need(ident(raw)=={k:row[k] for k in ('bytes','sha256')},'whole immutable archive part');packed.extend(raw)
    need(ident(packed)==manifest['archive'],'whole archive digest')
    decoder=lzma.LZMADecompressor();tar_path=output/'complete-cas.tar';maximum=manifest['unique_file_bytes']+(manifest['unique_files']+2)*2048+10240;written=0
    with tar_path.open('xb') as f:
        for offset in range(0,len(packed),1024**2):
            block=decoder.decompress(packed[offset:offset+1024**2],max_length=16*1024**2)
            while True:
                written+=len(block);need(written<=maximum,'bounded complete tar output');f.write(block)
                if decoder.needs_input or decoder.eof:break
                block=decoder.decompress(b'',max_length=16*1024**2)
    need(decoder.eof and not decoder.unused_data,'one complete XZ stream')
    unique={row['sha256']:row['bytes'] for row in manifest['inventory'].values()};cas=output/'cas';cas.mkdir()
    with tarfile.open(tar_path,'r:') as tar:
        members=tar.getmembers();need([m.name for m in members]==['cas/'+h for h in sorted(unique)],'exact full unique member census')
        for member in members:
            need(member.isfile() and member.name.count('/')==1,'bounded ordinary CAS member')
            digest=member.name.split('/')[1];raw=tar.extractfile(member).read()
            need(ident(raw)==dict(bytes=unique[digest],sha256=digest),'every full CAS body')
            with (cas/digest).open('xb') as f:f.write(raw)
    restored=output/'originals'
    for name,row in manifest['inventory'].items():
        rel=PurePosixPath(name);need(not rel.is_absolute() and '..' not in rel.parts,'bounded original path')
        target=restored/name;target.parent.mkdir(parents=True,exist_ok=True)
        with (cas/row['sha256']).open('rb') as source,target.open('xb') as dest:shutil.copyfileobj(source,dest)
        target.chmod(row['mode']);raw,mode=whole(target)
        need(ident(raw)=={k:row[k] for k in ('bytes','sha256')} and mode==row['mode'],'every restored original byte and mode')
        if compare_current_originals:
            actual,original_mode=whole(row['original_path']);need(actual==raw and original_mode==mode,'complete unchanged original still equals restored file')
    q=verify(manifest['configuration'],lambda name:whole(restored/name)[0],manifest['inventory'])
    need(q==manifest['qualification'],'complete original report joins recovered from restored bytes')
    result=dict(status='PASS_ALL_COMPLETE_ARITHMETIC_EXECUTION_FILES_RESTORED',current_originals_compared=compare_current_originals,files=manifest['files'],original_bytes=manifest['original_bytes'],unique_files=manifest['unique_files'],archive=manifest['archive'],qualification=q)
    (output/'report.json').write_bytes(encoded(result));print(json.dumps({k:v for k,v in result.items() if k!='qualification'}),flush=True)
    return result

if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(description='Restore every original exact2662 arithmetic execution byte and retained Owner body.')
    parser.add_argument('--package',type=Path,default=Path(__file__).resolve().parent)
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--compare-current-originals',action='store_true')
    args=parser.parse_args();restore(args.package,args.output,compare_current_originals=args.compare_current_originals)
