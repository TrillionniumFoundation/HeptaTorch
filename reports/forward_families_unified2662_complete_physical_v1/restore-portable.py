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
    output={}
    for alias,base in sorted(roots.items()):
        root=Path(base).resolve(strict=True)
        need(root.is_dir() and str(root).startswith('/data/heptatorch-26f138-'),'explicit existing task root')
        directories=[]
        for path in sorted(root.iterdir()):
            if path.suffix=='.whl':continue
            if path.is_file():
                need(not path.is_symlink(),'ordinary selected top-level record')
                output[alias+'/'+path.relative_to(root).as_posix()]=path
        for relative in ('preflight','source','prepare-source-profiles','prepare-process','repository/tests','repository/tools','repository/compatibility'):
            path=root/relative
            if path.is_dir():directories.append(path)
        for directory in directories:
            for path in sorted(directory.rglob('*')):
                mode=path.lstat().st_mode
                need(not stat.S_ISLNK(mode),'no symlink in archived execution corpus')
                if stat.S_ISDIR(mode):continue
                need(stat.S_ISREG(mode),'ordinary complete execution corpus')
                output[alias+'/'+path.relative_to(root).as_posix()]=path
        install=root/'repository/build'
        if install.is_dir():
            for path in sorted(install.glob('*.json')):
                output[alias+'/'+path.relative_to(root).as_posix()]=path
    need(output,'nonempty complete execution selection')
    return dict(sorted(output.items()))
def verify(config,read,inventory):
    rows=[];original_to_name={row['original_path']:name for name,row in inventory.items()}
    for group in config['groups']:
        prefix=group['prefix'];suite=json.loads(read(prefix+'/report.json'))
        native_raw=read(prefix+'/native/report.json');native=json.loads(native_raw)
        pure_raw=read(prefix+'/pure/report.json');pure=json.loads(pure_raw)
        need(suite['source_sha256']==SOURCE and suite['native_sha256']==IMAGE and suite['all_inputs_unchanged'],'exact common image suite')
        need(native['source_sha256']==SOURCE and native['native_sha256']==IMAGE and native['all_inputs_unchanged'] and not native['failures'],'whole successful common native observation')
        need(pure['native_executed'] is False and pure['Torch_executed'] is False,'pure replay did not execute tensors')
        need(suite['cases']==native['cases']==group['cases'],'all fixed cases')
        if group['family']=='f64_view':
            need(suite['status']=='PASS_COMPLETE_UNIFIED2662_F64_VIEW1124' and native['status']=='PASS_NATIVE_F64_VIEW' and pure['status']=='PASS_COMPLETE_F64_VIEW1124_RAW_REPLAY' and pure['numerical_qualified'] is True,'whole view1124 native and pure results')
            need(suite['native']==ident(native_raw) and suite['pure']==ident(pure_raw) and pure['native_report']==ident(native_raw),'full native/pure report joins')
            need(native['native_sessions']==len(native['results'])==suite['sessions']==1175 and suite['frames']==55557 and suite['owner_reads']==30188 and suite['checks']==391902,'whole view observation census')
            need(pure['complete_files_rechecked']==len(pure['inputs'])==34123,'complete original view replay inputs')
            counts=dict(cases=1124,sessions=1175,frames=55557,owner_reads=30188,checks=391902,complete_replay_inputs=34123)
            pure_flag='numerical_qualified'
        else:
            need(suite['status']=='PASS_COMPLETE_FAMILY_AND_INDEPENDENT_REPLAY' and native['status']=='PASS' and pure['status']=='PASS_COMPLETE_FAMILY_AND_PHYSICAL_REPLAY','whole forward native and pure results')
            need(suite['native_report']==ident(native_raw) and suite['pure_report']==ident(pure_raw) and pure['original_report']==ident(native_raw),'full forward report joins')
            need(suite['numerical_qualification'] is True and pure['numerical_qualification'] is True and not pure['original_failures'] and not pure['process_launch_attempts'],'original replay result')
            counts=suite['counts']
            need(counts['cases']==group['cases'] and counts['native_sessions']==group['sessions'],'complete case and session population')
            for field in ('frames','assertions','owner_snapshots','mapping_snapshots','complete_files_read','complete_Owner_archives','complete_Owner_logical_bytes'):
                need(counts[field]==pure[field],'exact pure census '+field)
            actual={name[len(prefix+'/native/'):]:{k:pin[k] for k in ('bytes','sha256','mode')} for name,pin in inventory.items() if name.startswith(prefix+'/native/')}
            need(actual==pure['complete_file_inventory'],'entire native physical file census preserved')
            pure_flag='numerical_qualification'
        bound=0;native_names={name for name in inventory if name.startswith(prefix+'/native/')};bound_native=set()
        for path,pin in pure['inputs'].items():
            name=original_to_name.get(path)
            if name is None:continue
            need({k:inventory[name][k] for k in ('bytes','sha256','mode')}=={k:pin[k] for k in ('bytes','sha256','mode')},'every archived original bound by full pure report')
            bound+=1
            if name in native_names:bound_native.add(name)
        need(bound_native==native_names,'all native evidence files covered by original complete replay')
        for phase in ('native','pure' if group['family']=='f64_view' else 'independent-pure'):
            root=prefix+'/processes/'+phase;receipt=json.loads(read(root+'/process.json'))
            need(json.loads(read(root+'/runner.json'))==receipt,'whole original process receipt equality')
            need(receipt['started'] and receipt['exit_code']==0 and receipt['stdout_EOF'] and receipt['stderr_EOF'] and not receipt['forced_cleanup'] and not receipt.get('timed_out') and not receipt.get('error') and not receipt.get('execution_error') and not receipt['cleanup_errors'] and not receipt['running_descendants_after_cleanup'] and not receipt['terminated_process_groups'],'actual successful process terminal')
            for stream in ('stdout','stderr'):
                need(ident(read(root+'/runner.'+stream))==dict(bytes=receipt[stream+'_bytes'],sha256=receipt[stream+'_sha256']),'entire original process stream')
        rows.append(dict(family=group['family'],native_report=ident(native_raw),pure_report=ident(pure_raw),counts=counts,archived_pure_bound_files=bound,all_native_raw_files=len(native_names)))
    return dict(status='PASS_COMPLETE_COMMON2662_EXECUTION_ORIGINALS',groups=rows,source_sha256=SOURCE,native_sha256=IMAGE,
        all_selected_source_and_native_and_reference_files_archived=True,external_installed_wheels_and_build_lineage_embedded=False,
        native_executed_by_archiver=False,Torch_executed_by_archiver=False,all35_qualified=False,full_pytorch_rewrite_complete=False)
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
    result=dict(status=('PASS_ALL_COMPLETE_EXECUTION_FILES_RESTORED_AND_ORIGINALS_EQUAL' if compare_current_originals else 'PASS_COMPLETE_PORTABLE_EXECUTION_FILE_RESTORATION'),current_original_files_compared=compare_current_originals,files=manifest['files'],original_bytes=manifest['original_bytes'],unique_files=manifest['unique_files'],archive=manifest['archive'],qualification=q)
    (output/'report.json').write_bytes(encoded(result));print(json.dumps({k:v for k,v in result.items() if k!='qualification'}),flush=True)
    return result

if __name__=='__main__':
 import argparse
 p=argparse.ArgumentParser();p.add_argument('--package',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--compare-current-originals',action='store_true');a=p.parse_args();restore(a.package,a.output,a.compare_current_originals)
