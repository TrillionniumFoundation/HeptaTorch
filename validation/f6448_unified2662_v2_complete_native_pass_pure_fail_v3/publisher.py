"""Retain every actual native PASS / pure FAIL byte, without changing any Git ref."""
import base64,hashlib,io,json,lzma,shutil,stat,subprocess,sys,tarfile
from pathlib import Path
ROOT=Path('/data/heptatorch-26f138-f6448-unified2662-v2')
OUT=Path('/data/heptatorch-26f138-f6448-unified2662-v2-complete-failure-publication-v3')
PREFIX='validation/f6448_unified2662_v2_complete_native_pass_pure_fail_v3'
REPO='TrillionniumFoundation/HeptaTorch'
COUNT=1206
TOTAL=311188250
def need(v,m):
    if not v:raise ValueError(m)
def identity(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def encoded(v):return (json.dumps(v,sort_keys=True,indent=2)+'\n').encode()
def save(p,raw,mode=0o644):
    with p.open('xb') as f:f.write(raw)
    p.chmod(mode)
def stable(p):
    a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),'ordinary unique complete original evidence')
    raw=p.read_bytes();b=p.lstat();fields=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
    need(fields(a)==fields(b) and len(raw)==a.st_size,'all stable original bytes');return raw,dict(**identity(raw),mode=stat.S_IMODE(a.st_mode))
def publish(p):
    raw,pin=stable(p);need(len(raw)<95_000_000,'whole immutable blob under object limit');blob=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest();gh=shutil.which('gh');need(gh,'existing authenticated Git CLI')
    r=subprocess.run([gh,'api','--method','POST','repos/'+REPO+'/git/blobs','--input','-'],input=encoded(dict(encoding='base64',content=base64.b64encode(raw).decode())),capture_output=True,timeout=300)
    need(r.returncode==0 and json.loads(r.stdout)['sha']==blob,'whole immutable Git creation')
    r=subprocess.run([gh,'api','repos/'+REPO+'/git/blobs/'+blob],capture_output=True,timeout=300)
    if r.returncode!=0:
        save(OUT/(p.name+'.failed-get.stdout.bin'),r.stdout);save(OUT/(p.name+'.failed-get.stderr.bin'),r.stderr)
        save(OUT/(p.name+'.failed-get.json'),encoded(dict(returncode=r.returncode,blob_sha=blob,stdout=identity(r.stdout),stderr=identity(r.stderr),complete_successful_GET_claimed=False)))
    need(r.returncode==0,'whole immutable Git retrieval; exact failed response retained')
    result=json.loads(r.stdout);need(result['encoding']=='base64' and result['size']==len(raw),'complete returned Git extent');got=base64.b64decode(result['content'])
    need(got==raw and identity(got)==identity(raw),'every entire Git byte equal');save(OUT/'git-readback'/p.name,got,pin['mode'])
    row=dict(path=PREFIX+'/'+p.name,blob_sha=blob,git_sha=blob,**pin,desktop_path=str(p),encoding='base64' if p.name.startswith('complete.tar.xz.part-') else 'utf-8',complete_git_readback_equal=True)
    print(json.dumps(dict(event='COMPLETE_GIT_BLOB_FULL_GET',path=row['path'],blob_sha=blob,bytes=len(raw))),flush=True);return row
RESTORE='''"""Restore the complete actual failed suite and all639 retained Owner bodies."""
import argparse,hashlib,io,json,lzma,stat,tarfile,zlib
from pathlib import Path,PurePosixPath
MANIFEST_SHA=__MANIFEST_SHA__
def need(v,m):
    if not v:raise ValueError(m)
def identity(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def restore(source,output):
    source=Path(source);output=Path(output);output.mkdir(parents=True,exist_ok=False)
    raw=(source/'manifest.json').read_bytes();need(identity(raw)['sha256']==MANIFEST_SHA,'complete fixed manifest');manifest=json.loads(raw)
    need(manifest['files']==1206 and manifest['payload_bytes']==311188250,'complete actual original file and byte population')
    pieces=[]
    for index,row in enumerate(manifest['archive_parts']):
        need(row['path']=='complete.tar.xz.part-%03d.bin'%index,'all contiguous exact archive part names')
        piece=(source/row['path']).read_bytes();need(identity(piece)=={k:row[k] for k in ('bytes','sha256')} and 0<len(piece)<=10000000,'every complete original transport part')
        pieces.append(piece)
    packed=b''.join(pieces);need(identity(packed)==manifest['archive'],'entire original archive reassembled without any omitted byte')
    decoder=lzma.LZMADecompressor();tarraw=decoder.decompress(packed,max_length=manifest['payload_bytes']+(manifest['files']+2)*10240)
    need(decoder.eof and not decoder.unused_data,'one complete physical XZ stream');seen=set()
    with tarfile.open(fileobj=io.BytesIO(tarraw),mode='r:') as archive:
        for member in archive:
            name=PurePosixPath(member.name);need(member.isfile() and not name.is_absolute() and '..' not in name.parts and str(name)==member.name and member.name not in seen and member.name in manifest['inventory'],'only exact unique regular members')
            raw=archive.extractfile(member).read();pin=manifest['inventory'][member.name];need(dict(**identity(raw),mode=member.mode)==pin and member.size==len(raw),'complete original member bytes and mode')
            p=output.joinpath(*name.parts);p.parent.mkdir(parents=True,exist_ok=True)
            with p.open('xb') as f:f.write(raw)
            p.chmod(member.mode);need(p.read_bytes()==raw and stat.S_IMODE(p.stat().st_mode)==member.mode,'all restored bytes and modes');seen.add(member.name)
    need(seen==set(manifest['inventory']) and len(seen)==1206,'no missing or additional archived original')
    suite_raw=(output/'execution-v1/suite-report.json').read_bytes();native_raw=(output/'execution-v1/native/report.json').read_bytes();pure_raw=(output/'pure-v1/report.json').read_bytes()
    need(identity(suite_raw)==dict(bytes=12723,sha256='63e021e9a7db52e0b26e2ba6640a188f7a1d5c3cac7bb4540724a1401e1c77ee'),'entire original FAIL suite')
    need(identity(native_raw)==dict(bytes=25115723,sha256='9b0ec09b27930a562b479d0d6296c0a85b9de44943c5b086925df2e02c508b46'),'entire original native report')
    need(identity(pure_raw)==dict(bytes=4961657,sha256='f956d5c1c18e864856ec9183f24db0209685920b9f1b09a20be75a925eebe487'),'entire original pure failure')
    suite,native,pure=map(json.loads,(suite_raw,native_raw,pure_raw))
    need(suite['status']=='FAIL' and native['status']=='PASS' and pure['status']=='FAIL_PHYSICAL_F64_48','real native success and whole-suite/pure failures stay distinct')
    need(native['native_children']==48 and native['frames']==3495 and not native['failures'] and native['all_inputs_unchanged'] and len(native['inputs'])==38530,'all actual native population and complete bound inputs')
    for doc in (suite,native):need(doc['source_sha256']=='7297311e3b25100760c316b68fc5a7d5d0247bb0157f2239eac9ab0885165853' and doc['native_sha256']=='631187656ed6e9cc1e592199cb1d3bfbb1020912a57a74de3919b4b92809d5de','exact common2662 actual source and image')
    need(native['reference_sha256']=='fc5d56c2dc84ebd48b0a77c1a4f2fc72ea6b75fc7c1755b8eb38401e9605e10b' and suite['original_numeric_groups']==33 and suite['original_boundary_cases']==12 and suite['original_entry_requests']==87 and suite['original_OOM_controls']==2,'whole original numeric/entry/resource populations')
    need('unique ordinary physical evidence:' in pure['error'] and 'f64-view-unified2629-v1/repository/build/pytorch-reference-installed/functorch/__init__.py' in pure['error'],'exact unchanged pure alias failure')
    owners=[];logical=0;manifests=sorted((output/'execution-v1/native').rglob('owner-blob-manifest.json'))
    for path in manifests:
        rows=json.loads(path.read_bytes());need(rows,'whole original nonempty Owner manifest')
        for digest,row in rows.items():
            need(row['sha256']==digest and row['path']=='complete-owner/'+digest+'.bin.gz','canonical complete captured Owner')
            p=path.parent/row['path'];packed=p.read_bytes();need(identity(packed)==dict(bytes=row['compressed_bytes'],sha256=row['compressed_sha256']) and stat.S_IMODE(p.stat().st_mode)==row['mode'],'entire captured compressed Owner bytes and mode')
            decoder=zlib.decompressobj(31);body=decoder.decompress(packed)+decoder.flush()
            need(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail and identity(body)==dict(bytes=row['bytes'],sha256=digest),'each complete single gzip Owner body and EOF')
            owners.append(p.relative_to(output).as_posix());logical+=len(body)
    need(len(owners)==len(set(owners))==639 and set(owners)=={n for n in seen if n.endswith('.bin.gz')},'all639 complete actual captured Owner files restored')
    return dict(status='PASS_COMPLETE1206_FAILED_SUITE_FILES_AND639_OWNER_BODIES_RESTORED',files=1206,payload_bytes=311188250,owner_archives=639,owner_logical_bytes=logical,owner_manifests=len(manifests),native_frames=3495,native_children=48,native_status='PASS',pure_status='FAIL_PHYSICAL_F64_48',suite_status='FAIL',full_project_status='HOLD',all35_qualified=False,failure_reclassified=False,all_original_bytes_and_modes_restored=True)
def main():
    p=argparse.ArgumentParser();p.add_argument('--source',type=Path,default=Path(__file__).resolve().parent);p.add_argument('--output',type=Path,required=True);a=p.parse_args();print(json.dumps(restore(a.source,a.output),sort_keys=True))
if __name__=='__main__':main()
'''
def main():
    supplied=json.loads(sys.stdin.buffer.read());terminal=supplied['suite_terminal'];s=terminal['status'];streams=terminal['streams']
    need(s['job_id']=='1a280c1ce8c-10ced-226bd' and s['state']=='failed' and s['exit_code']==1 and s['output_complete'] and s['output_durable'] and s['terminal_publication_confirmed'] and not s['timed_out'],'authoritative whole failed terminal retained')
    for name in ('stdout','stderr'):
        r=streams[name];raw=bytes.fromhex(r['bytes_hex']);need(r['offset']==0 and r['eof'] and r['size']==r['next_offset']==len(raw)==s['log_bytes'][name]['seen']==s['log_bytes'][name]['stored'],'whole observed controller stream')
        need(s['log_synced'][name] and not s['log_truncated'][name] and s['log_errors'][name] is None,'untruncated durable stream')
    OUT.mkdir();files=OUT/'files';files.mkdir();(OUT/'git-readback').mkdir();inventory={};raws={}
    for p in sorted(ROOT.rglob('*')):
        if p.is_dir():continue
        raw,pin=stable(p);name=p.relative_to(ROOT).as_posix();inventory[name]=pin;raws[name]=raw
    need(len(inventory)==COUNT and sum(row['bytes'] for row in inventory.values())==TOTAL,'entire pre-observed physical original population')
    stream=io.BytesIO()
    with tarfile.open(fileobj=stream,mode='w',format=tarfile.PAX_FORMAT) as archive:
        for name in sorted(raws):
            item=tarfile.TarInfo(name);item.size=len(raws[name]);item.mode=inventory[name]['mode'];item.mtime=0;item.uid=item.gid=0;item.uname=item.gname='';archive.addfile(item,io.BytesIO(raws[name]))
    packed=lzma.compress(stream.getvalue(),format=lzma.FORMAT_XZ,preset=1);parts=[]
    for index,offset in enumerate(range(0,len(packed),10000000)):
        name='complete.tar.xz.part-%03d.bin'%index;piece=packed[offset:offset+10000000];save(files/name,piece);parts.append(dict(path=name,**identity(piece)))
    manifest=dict(schema='heptatorch.f6448.common2662.v2.complete-native-pass-pure-fail.v1',original_root=str(ROOT),files=COUNT,payload_bytes=TOTAL,archive=identity(packed),archive_parts=parts,inventory=inventory,native_status='PASS',pure_status='FAIL_PHYSICAL_F64_48',suite_status='FAIL',external_reference_installation_and_common_build_embedded=False,full_project_status='HOLD')
    raw=encoded(manifest);save(files/'manifest.json',raw);save(files/'restore.py',RESTORE.replace('__MANIFEST_SHA__',repr(identity(raw)['sha256'])).encode());save(files/'observed-controller-terminal.json',encoded(terminal));save(files/'publisher.py',Path(__file__).read_bytes());save(files/'suite-report.json',raws['execution-v1/suite-report.json'])
    original_publisher=Path('/data/heptatorch-26f138-f6448-unified2662-v2-complete-failure-publisher-v1.py').read_bytes()
    inverse=supplied['source_inverse'];need(identity(original_publisher)==inverse['original'] and identity(Path(__file__).read_bytes())==inverse['derived'],'entire original and versioned transport publisher source')
    recovery=original_publisher.decode()
    for edit in inverse['edits']:
        need(recovery.count(edit['before'])==edit['count'] and edit['after'] not in recovery,'counted complete transport-only edit');recovery=recovery.replace(edit['before'],edit['after'])
    need(recovery.encode()==Path(__file__).read_bytes(),'full new transport publisher source')
    for edit in reversed(inverse['edits']):
        need(recovery.count(edit['after'])==edit['count'],'complete inverse transport edit');recovery=recovery.replace(edit['after'],edit['before'])
    need(recovery.encode()==original_publisher,'every original publisher byte recovered')
    save(files/'publisher-v1.py',original_publisher);save(files/'publisher-v1-failure-terminal.json',encoded(supplied['publication_failure']));save(files/'publisher-source-inverse.json',encoded(inverse))
    previous_publisher=Path('/data/heptatorch-26f138-f6448-unified2662-v2-complete-failure-publisher-v2.py').read_bytes()
    need(identity(previous_publisher)==supplied['previous_publisher'],'entire failed second transport source')
    previous_terminal=supplied['previous_publication_failure'];need(previous_terminal['status']['job_id']=='1a280ec6540-10ced-229c6' and previous_terminal['status']['state']=='failed' and previous_terminal['status']['exit_code']==1 and previous_terminal['status']['output_complete'] and previous_terminal['status']['output_durable'],'actual second Git GET failure retained')
    for channel in ('stdout','stderr'):
        r=previous_terminal['streams'][channel];need(r['offset']==0 and r['eof'] and r['size']==r['next_offset']==len(bytes.fromhex(r['bytes_hex']))==previous_terminal['status']['log_bytes'][channel]['seen']==previous_terminal['status']['log_bytes'][channel]['stored'],'every failed second controller stream byte')
    save(files/'publisher-v2.py',previous_publisher);save(files/'publisher-v2-failure-terminal.json',encoded(previous_terminal))
    save(files/'README.md',b'''# Full F64_48 v2 native success and independent pure failure\n\nAll 1,206 actual original source/preflight/native/process/pure files and all 311,188,250 original bytes and modes are preserved. The actual common2662 native run passed its original33 numerical groups,12 boundary cases,87 ordered entry requests and2 actual OOM controls with48 native children and3495 frames. The original full physical pure reader then failed its single-link requirement on the shared immutable fresh2629 reference installation snapshot. The whole suite is FAIL, not PASS. No previous-image or native-only result is substituted for independent physical qualification.\n\nAll639 captured complete Owner gzip archives are restored and fully decompressed against their original manifest hashes, extents, modes and physical EOFs. This archival integrity proof does not rerun or repair the failed pure qualification. The exact original failure, all historical source inverses, full native and pure reports, real process streams and authoritative failed controller terminal remain unchanged. External bound reference installations and common build dependencies are separately retained and are not duplicated in this archive. Full PyTorch and all35 qualification remain HOLD.\n\nThe first archive publisher correctly rejected the complete XZ stream exceeding its single-Git-blob limit; its original source and failed terminal are retained. The second transport attempt returned a nonzero whole Git GET result and remained FAIL; its complete source and observed terminal are also retained. This successor reduces only the transport unit and splits that one immutable stream into contiguous parts of at most10000000 bytes. Every part is fully fetched and the exact complete original stream is reassembled before restoration. No original evidence is truncated. Restore all complete original files using python3 -I -S -B restore.py --output /absolute/fresh/path.\n''')
    rows=[publish(p) for p in sorted(files.iterdir())]
    namespace={'__name__':'f6448_failure_complete_git_restore','__file__':str(OUT/'git-readback/restore.py')};exec(compile((OUT/'git-readback/restore.py').read_bytes(),namespace['__file__'],'exec'),namespace)
    proof=namespace['restore'](OUT/'git-readback',OUT/'git-restored-originals')
    need({p.relative_to(ROOT).as_posix() for p in ROOT.rglob('*') if p.is_file()}==set(inventory),'all original file population unchanged')
    for name,pin in inventory.items():need(stable(ROOT/name)==(raws[name],pin) and (OUT/'git-restored-originals'/name).read_bytes()==raws[name],'every original and Git-restored byte unchanged')
    save(files/'git-complete-originals-proof.json',encoded(proof));rows.append(publish(files/'git-complete-originals-proof.json'))
    result=dict(schema='heptatorch.f6448.common2662.v2.complete-failure-publication-map.v1',status=proof['status'],files=rows,original_files=COUNT,original_bytes=TOTAL,archive=identity(packed),owner_archives=639,owner_logical_bytes=proof['owner_logical_bytes'],native_status='PASS',pure_status='FAIL_PHYSICAL_F64_48',suite_status='FAIL',failure_reclassified=False,git_ref_modified=False,full_project_status='HOLD')
    save(OUT/'publication-map.json',encoded(result));row=publish(OUT/'publication-map.json');print(json.dumps(dict(status=result['status'],map_git_blob=row['blob_sha'],map_sha256=row['sha256'],map_bytes=row['bytes'],original_files=COUNT,original_bytes=TOTAL,owner_logical_bytes=proof['owner_logical_bytes'],publication_map=str(OUT/'publication-map.json'))),flush=True)
if __name__=='__main__':main()
