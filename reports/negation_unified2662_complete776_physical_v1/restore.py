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
        need(root.is_dir() and str(root).startswith('/data/heptatorch-26f138-'),'exact task-owned whole evidence tree')
        need(alias and PurePosixPath(alias).name==alias,'one bounded archive root alias')
        for p in sorted(root.rglob('*')):
            st=p.lstat();need(not stat.S_ISLNK(st.st_mode),'no evidence symlink')
            if stat.S_ISDIR(st.st_mode):continue
            need(stat.S_ISREG(st.st_mode),'every whole original is ordinary')
            result[alias+'/'+p.relative_to(root).as_posix()]=p
    need(result,'nonempty whole negation and shared-reference corpus')
    return dict(sorted(result.items()))
def verify(config,read,inventory):
    rows=[];original_to_name={r['original_path']:n for n,r in inventory.items()}
    shared=config['shared_references']
    for kind in ('relu','unary'):
        raw=read(shared[kind]['report'])
        need(ident(raw)==shared[kind]['identity'],'the entire exact already shared actual reference')
    for group in config['groups']:
        prefix=group['prefix'];execution=prefix+'/execution-v1'
        suite=json.loads(read(execution+'/suite-report.json'))
        nr=read(execution+'/native/report.json');native=json.loads(nr)
        pr=read(prefix+'/pure-v1/report.json');pure=json.loads(pr)
        need(suite['status']=='PASS_COMPLETE_NEGATION_UNIFIED2662_NATIVE_AND_PURE'
             and native['status']=='PASS' and not native['failures']
             and pure['status']=='PASS_COMPLETE_NEGATION_UNIFIED2662_PHYSICAL_REPLAY'
             and suite['numerical_qualification'] is True and pure['numerical_qualification'] is True,
             'whole native and independent pure negation gates')
        for doc in (suite,native,pure):
            need(doc['source_sha256']==SOURCE and doc['native_sha256']==IMAGE
                 and doc['cases']==group['cases'],'same complete current2662 image and all original cases')
        need(native['all_inputs_unchanged'] and pure['all_inputs_unchanged']
             and pure['native_executed'] is False and pure['Torch_executed'] is False
             and not pure['process_launch_attempts'],'entire original native inputs and zero-process replay')
        need(suite['native_report']==ident(nr)==pure['original_report'] and suite['pure_report']==ident(pr),
             'complete actual suite/native/pure report joins')
        qualification=pure['original_qualifier'];controls=pure['explicit_successor_qualifier']
        need(qualification==suite['counts']==json.loads(read(execution+'/native/physical-qualification.json')),
             'same complete original replay qualification')
        need(controls==suite['explicit_successors']==json.loads(read(execution+'/native/explicit-successor-qualification.json')),
             'all explicit current unary slots and original negation predicates')
        need(qualification['cases']==qualification['native_sessions']==group['cases']
             and qualification['actual_allocation_refusals']==qualification['identical_request_recoveries']==2
             and qualification['protocol_controls']==46 and qualification['physical_replay'] is True
             and qualification['native_executed_by_qualifier'] is False
             and qualification['Torch_executed_by_qualifier'] is False,'entire original protocol and real allocation/refusal/recovery census')
        for native_key,pure_key in (('frames','frames'),('owner_reads','owner_snapshots'),('checks','assertions'),('mapping_reads','mapping_reads')):
            need(native[native_key]==qualification[pure_key],'whole native physical census')
        need(controls['explicit_unary_slots']==group['unary_slots']
             and controls['bitwise_unary_elements']==2*group['unary_slots']
             and controls['native_F64_leaf_structure_slots']==int(group['family']=='wide_neg')
             and controls['original_control_slots']==46 and controls['original_failures_reclassified'] is False
             and controls['F64_leaf_Torch_numerical_compatibility_claimed'] is False,
             'only the exact declared unary slots and one native-only leaf structural control')
        need(controls['actual_shared_ReLU_report_sha256']==shared['relu']['identity']['sha256']
             and controls['actual_shared_unary_report_sha256']==shared['unary']['identity']['sha256']
             and native['typed_relu_reference_sha256']==shared['relu']['identity']['sha256'],
             'same full actual776 and actual15 reports')
        ref=read(execution+'/reference/report.json')
        need(ident(ref)==group['reference_identity'] and native['reference_sha256']==group['reference_identity']['sha256']
             and qualification['reference_sha256']==group['reference_identity']['sha256'],
             'full actual fresh371 or405 reference identity')
        need(json.loads(read(execution+'/complete-private-before.json'))==json.loads(read(execution+'/complete-private-after.json'))
             and suite['actual_private_before_after_equal'] and suite['fresh_original_negation_Torch_reference']
             and suite['shared_actual_ReLU776_and_unary15_unchanged'],'entire actual private installation before and after')
        names={n for n in inventory if n.startswith(execution+'/native/')}
        actual={n[len(execution+'/native/'):]:{k:inventory[n][k] for k in ('bytes','sha256','mode')} for n in names}
        need(actual==pure['complete_file_inventory'] and len(actual)==pure['complete_files']==suite['complete_files'],
             'all native raw original file bytes/modes, without omitted files')
        bound=set()
        for path,p in pure['inputs'].items():
            name=original_to_name.get(path)
            if name is None:continue
            need({k:inventory[name][k] for k in ('bytes','sha256','mode')}=={k:p[k] for k in ('bytes','sha256','mode')},
                 'every archived input still equals its complete pure-reader binding')
            if name in names:bound.add(name)
        need(bound==names,'every actual native capture included in the original pure replay')
        archives=pure['complete_Owner_archives'];logical=0
        need(len(archives)==pure['complete_Owner_archive_count']==suite['complete_Owner_archive_count'],
             'complete retained Owner archive count')
        owner_names={execution+'/native/'+r['path'] for r in archives}
        need(len(owner_names)==len(archives) and owner_names=={n for n in names if n.endswith('.owner.xz')},
             'all and only whole original Owner archives')
        for row in archives:
            packed=read(execution+'/native/'+row['path']);decoder=lzma.LZMADecompressor()
            body=decoder.decompress(packed,max_length=row['bytes']+1)
            need(decoder.eof and not decoder.unused_data and ident(body)=={k:row[k] for k in ('bytes','sha256')},
                 'each complete original Owner and exact XZ EOF')
            logical+=len(body)
        need(logical==pure['complete_Owner_logical_bytes']==suite['complete_Owner_logical_bytes'],'every recorded logical Owner byte')
        for phase in ('actual-negation-reference','native','independent-pure'):
            folder=execution+'/processes/'+phase
            receipt=json.loads(read(folder+'/process.json'))
            need(receipt==json.loads(read(folder+'/runner.json')) and receipt['started'] and receipt['exit_code']==0
                 and receipt['stdout_EOF'] and receipt['stderr_EOF'] and not receipt['forced_cleanup']
                 and not receipt.get('timed_out') and not receipt.get('error') and not receipt.get('execution_error')
                 and not receipt['cleanup_errors'] and not receipt['running_descendants_after_cleanup']
                 and not receipt['terminated_process_groups'],'full actual successful child and cleanup')
            for stream in ('stdout','stderr'):
                raw=read(folder+'/runner.'+stream)
                need(ident(raw)==dict(bytes=receipt[stream+'_bytes'],sha256=receipt[stream+'_sha256']),'all actual child stream bytes')
            need(receipt['stderr_bytes']==0,'no child stderr')
        rows.append(dict(family=group['family'],cases=group['cases'],native_report=ident(nr),pure_report=ident(pr),
            native_census={k:native[k] for k in ('frames','checks','owner_reads','mapping_reads')},
            complete_native_files=len(names),complete_Owner_archives=len(archives),complete_Owner_logical_bytes=logical,
            original_qualification=qualification,explicit_successors=controls))
    return dict(status='PASS_COMPLETE_COMMON2662_NEGATION776_AND_EXACT_SHARED_REFERENCES',
        groups=rows,source_sha256=SOURCE,native_sha256=IMAGE,complete_cases=sum(x['cases'] for x in rows),
        same_complete_actual_ReLU776_and_unary15=True,all_selected_original_files_archived=True,
        external_installed_wheels_and_build_lineage_embedded=False,native_executed_by_archiver=False,
        Torch_executed_by_archiver=False,all35_qualified=False,full_pytorch_rewrite_complete=False)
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
    result=dict(status='PASS_ALL_COMPLETE_NEGATION_EXECUTION_FILES_RESTORED',current_originals_compared=compare_current_originals,files=manifest['files'],original_bytes=manifest['original_bytes'],unique_files=manifest['unique_files'],archive=manifest['archive'],qualification=q)
    (output/'report.json').write_bytes(encoded(result));print(json.dumps({k:v for k,v in result.items() if k!='qualification'}),flush=True)
    return result

if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(description='Restore and verify every original common2662 negation execution byte from Git archive parts.')
    parser.add_argument('--package',type=Path,default=Path(__file__).resolve().parent)
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--compare-current-originals',action='store_true',help='Additionally compare the separately available original execution trees.')
    args=parser.parse_args()
    restore(args.package,args.output,compare_current_originals=args.compare_current_originals)
