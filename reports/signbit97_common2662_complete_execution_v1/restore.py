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
    rows=[];original_to_name={row['original_path']:name for name,row in inventory.items()}
    def census(prefix):
        return {name[len(prefix)+1:]:{k:row[k] for k in ('bytes','sha256','mode')}
                for name,row in inventory.items() if name.startswith(prefix+'/')}
    def bound(path,expected):
        need(path in original_to_name,'whole selected original: '+path)
        row=inventory[original_to_name[path]]
        need({k:row[k] for k in ('bytes','sha256')}=={k:expected[k] for k in ('bytes','sha256')},'entire original bound identity')
        if 'mode' in expected:need(row['mode']==expected['mode'],'entire original bound mode')
    authority=json.loads(read('authority/actual-outer-authority.json'))
    def unpack(raw):
        return raw.get('structuredContent') or json.loads(raw['content'][0]['text'])
    for group in config['groups']:
        variant=group['variant'];prefix='signbit/preflight/'+variant;execution=prefix+'/execution-v1'
        qualified=variant=='u64max-successor';failed=[] if qualified else ['packet-controls']
        need(variant in ('u64max-successor','original-opcodes'),'two explicit unchanged input contracts')
        cfg_raw=read(prefix+'/admission-config.json');cfg=json.loads(cfg_raw)
        suite_raw=read(execution+'/report.json');suite=json.loads(suite_raw)
        native_raw=read(execution+'/native/report.json');native=json.loads(native_raw)
        pure_raw=read(execution+'/pure/report.json');pure=json.loads(pure_raw)
        for raw,key in [(cfg_raw,'config'),(suite_raw,'suite'),(native_raw,'native'),(pure_raw,'pure')]:
            need(ident(raw)==group[key],'entire actual frozen report identity: '+key)
        need(cfg['variant']==suite['variant']==pure['variant']==variant,'one original variant')
        need(suite['status']==('PASS_COMPLETE_SIGNBIT97_AND_INDEPENDENT_REPLAY' if qualified else 'OPEN_WITH_ORIGINAL_FAILURES_AND_COMPLETE_REPLAY')
             and suite['numerical_qualification'] is qualified and suite['native_failures']==failed,
             'original successful and failed suite outcomes preserved')
        need(native['status']==pure['original_status']==('PASS' if qualified else 'FAIL')
             and native['failures']==pure['original_failures']==failed and native['group']=='signbit'
             and native['cases']==native['expected_cases']==pure['cases']==suite['cases']==97,
             'all97 original cases and the real failed packet control retained')
        need(native['case_sha256']=='2ff2864d65dbbf2d2b1e14640ba194e952ea607849813ccfc2488431164fc57c'
             and len(native['results'])==pure['native_sessions']==len(pure['complete_outcomes'])==106,
             'whole unchanged97 recipes and all106 original sessions')
        for report in (suite,native,pure):
            need(report['source_sha256']==SOURCE and report['native_sha256']==IMAGE and report['all_inputs_unchanged'],
                 'same complete common2662 source and ELF and unchanged actual inputs')
        need(native['native_executed'] and native['Torch_executed'] and not native['compiler_executed']
             and not native['host_expected_values_computed'] and not native['local_observed_oracle']
             and native['full_installation_provenance_verified'] and not native['original_reference_modified']
             and not native['runtime_qualification_transferred'],'actual independent native and Torch reference scope')
        need(suite['complete_current_build_unchanged'] and not suite['original_failed_staging_reclassified']
             and not suite['original_failures_reclassified'] and not cfg['original_failures_reclassified']
             and pure['original_failure_reclassified'] is False,'original failures remain unchanged')
        need(pure['status']==suite['pure_status']==('PASS_COMPLETE_SIGNBIT97_AND_PHYSICAL_REPLAY' if qualified else 'PASS_COMPLETE_PHYSICAL_REPLAY_WITH_ORIGINAL_FAILURES')
             and pure['numerical_qualification'] is qualified and pure['native_executed'] is False
             and pure['Torch_executed'] is False and not pure['process_launch_attempts']
             and pure['unexecuted_controls_inferred'] is False,'complete zero-process independent replay retains actual outcomes')
        need(suite['native_report']==pure['report_identity']==ident(native_raw) and suite['pure_report']==ident(pure_raw),
             'entire suite native and independent replay join')
        need(suite['counts']==group['counts'] and all(pure[k]==v for k,v in group['counts'].items()),
             'every exact observed denominator')
        for nk,pk in [('frames','frames'),('checks','assertions'),('owner_reads','owner_snapshots'),('mapping_reads','mapping_snapshots')]:
            need(native[nk]==pure[pk],'complete native replay comparison count')
        if qualified:
            q=pure['original_qualifier']
            need(q['cases']==97 and q['physical_replay'] and not q['native_executed_by_qualifier']
                 and not q['Torch_executed_by_qualifier'] and pure['original_qualifier_rejection'] is None,
                 'unchanged original all-pass qualifier completed')
        else:
            need(pure['original_qualifier'] is None and pure['original_qualifier_rejection']==dict(
                type='ValueError',message='complete actual native observation identity and scope'),
                'unchanged original all-pass qualifier still rejects original failure')
        for saved,outcome in zip(native['results'],pure['complete_outcomes']):
            need(saved['name']==outcome['name'] and saved['status']==outcome['original_status']
                 and saved['checks']==outcome['checks'] and 'finish' in saved and 'finish_error' not in saved,
                 'every whole original child outcome and completed finish')
            error=None if saved['status']=='PASS' else {k:saved['error'][k] for k in ('type','message')}
            need(outcome['reproduced_error']==error,'same exact original exception or original success')
        actual=census(execution+'/native')
        need(actual==pure['complete_file_inventory'] and len(actual)==pure['complete_files_read']
             and sum(x['bytes'] for x in actual.values())==pure['complete_file_bytes'],
             'entire native actual reference and physical file population with modes')
        native_names={execution+'/native/'+name for name in actual};observed=set()
        for path,expected in pure['inputs'].items():
            if path in original_to_name:
                bound(path,expected)
                if original_to_name[path] in native_names:observed.add(original_to_name[path])
        need(observed==native_names,'every archived native file was consumed by the actual complete pure replay')
        for relative,expected in cfg['repository_source_pins'].items():bound(str(Path(cfg['repository'])/relative),expected)
        for path,expected in cfg['producers'].items():bound(path,expected)
        for report in (suite,native):
            for path,expected in report['inputs'].items():
                if path in original_to_name:bound(path,expected)
        before=read(execution+'/native/complete-private-installation-before.json')
        after=read(execution+'/native/complete-private-installation-after.json')
        need(json.loads(before)==json.loads(after),'whole installed private environment unchanged around actual Torch reference')
        ref=read(execution+'/native/reference/report.json')
        need(ident(ref)['sha256']==native['reference_sha256'],'one whole actual original Torch reference')
        root=config['roots']['signbit']+'/preflight/'+variant+'/execution-v1/native'
        need(native['reference_directory']==root+'/reference' and native['reference_process_directory']==root+'/reference-execution',
             'entire actual reference and reference process retained at original paths')
        owners=pure['complete_Owner_inventory'];logical=0
        need(len(owners)==pure['complete_Owner_archives'] and len({v['path'] for v in owners})==len(owners)
             and {v['path'] for v in owners}=={name for name in actual if name.endswith('.owner.xz')},
             'every retained complete Owner once and no omitted archive')
        for row in owners:
            packed=read(execution+'/native/'+row['path']);decoder=lzma.LZMADecompressor()
            raw=decoder.decompress(packed,max_length=row['bytes']+1)
            need(decoder.eof and not decoder.unused_data and ident(raw)=={k:row[k] for k in ('bytes','sha256')},
                 'every whole logical Owner byte and exact XZ extent')
            logical+=len(raw)
        need(logical==pure['complete_Owner_logical_bytes'],'whole retained Owner population')
        receipts={x['stage']:x['receipt'] for x in suite['stages']}
        need(set(receipts)=={'native','independent-pure'},'complete two original stages')
        for name,receipt in receipts.items():
            folder=execution+'/processes/'+name;exit_code=0 if qualified or name=='independent-pure' else 1
            need(receipt==json.loads(read(folder+'/process.json'))==json.loads(read(folder+'/runner.json'))
                 and receipt['started'] and receipt['exit_code']==exit_code and receipt['stdout_EOF'] and receipt['stderr_EOF']
                 and receipt['stderr_bytes']==0 and not receipt['forced_cleanup'] and not receipt.get('timed_out')
                 and not receipt.get('execution_error') and not receipt.get('error') and not receipt['cleanup_errors']
                 and not receipt['running_descendants_after_cleanup'] and not receipt['terminated_process_groups'],
                 'complete actual original stage terminal and cleanup')
            for stream in ('stdout','stderr'):
                need(ident(read(folder+'/runner.'+stream))==dict(bytes=receipt[stream+'_bytes'],sha256=receipt[stream+'_sha256']),
                     'every original process stream byte')
        outer=authority['successor' if qualified else 'original'];status=unpack(outer['status']);terminal=unpack(outer['terminal'])
        need(status['exit_code']==(0 if qualified else 1) and status['output_complete'] and status['output_durable'],
             'authoritative original outer exit code')
        for channel in ('stdout','stderr'):
            data=terminal[channel]
            need(data['offset']==0 and data['eof'] and data['next_offset']==status['log_bytes'][channel]['stored']
                 and len(bytes.fromhex(data['bytes_hex']))==data['next_offset'], 'entire original outer byte cursor to EOF')
        rows.append(dict(variant=variant,numerical_qualification=qualified,original_native_failures=failed,
            complete_cases=97,counts=group['counts'],native_report=ident(native_raw),pure_report=ident(pure_raw),suite_report=ident(suite_raw),
            actual_Torch_reference=ident(ref),actual_private_before_after_equal=True,original_qualifier=pure['original_qualifier'],
            original_qualifier_rejection=pure['original_qualifier_rejection'],original_failed_outcomes_reclassified=False))
    need({row['variant'] for row in rows}=={'u64max-successor','original-opcodes'},'both actual contracts retained')
    return dict(status='PASS_COMPLETE_SIGNBIT97_SUCCESSOR_AND_ALL_ORIGINAL_FAILURE_BYTES',groups=rows,
        source_sha256=SOURCE,native_sha256=IMAGE,successful_cases=97,preserved_failed_original_scope_cases=97,
        all_original_captured_files_and_modes_archived=True,external_installed_wheels_and_build_lineage_embedded=False,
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
    result=dict(status='PASS_ALL_COMPLETE_SIGNBIT_EXECUTION_FILES_RESTORED',current_originals_compared=compare_current_originals,files=manifest['files'],original_bytes=manifest['original_bytes'],unique_files=manifest['unique_files'],archive=manifest['archive'],qualification=q)
    (output/'report.json').write_bytes(encoded(result));print(json.dumps({k:v for k,v in result.items() if k!='qualification'}),flush=True)
    return result

if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(description='Restore every original exact2662 signbit execution byte and retained Owner body.')
    parser.add_argument('--package',type=Path,default=Path(__file__).resolve().parent)
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--compare-current-originals',action='store_true')
    args=parser.parse_args();restore(args.package,args.output,compare_current_originals=args.compare_current_originals)
