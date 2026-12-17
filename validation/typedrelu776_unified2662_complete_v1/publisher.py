"""Publish every original byte of the actual unified2662 typed776 suite, without changing a Git ref."""
import base64,hashlib,importlib.util,io,json,lzma,shutil,stat,subprocess,sys,tarfile
from pathlib import Path
ROOT=Path('/data/heptatorch-26f138-typedrelu776-unified2662-v2')
OUTPUT=Path('/data/heptatorch-26f138-typedrelu776-unified2662-complete-publication-v1')
PREFIX='validation/typedrelu776_unified2662_complete_v1'
REPOSITORY='TrillionniumFoundation/HeptaTorch'
SOURCE='7297311e3b25100760c316b68fc5a7d5d0247bb0157f2239eac9ab0885165853'
IMAGE='631187656ed6e9cc1e592199cb1d3bfbb1020912a57a74de3919b4b92809d5de'
EXPECTED_FILES=10669
EXPECTED_BYTES=95122312
def need(v,m):
    if not v:raise ValueError(m)
def identity(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def encoded(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def save(path,raw):
    with path.open('xb') as f:f.write(raw)
def stable(path):
    a=path.lstat();need(stat.S_ISREG(a.st_mode) and not path.is_symlink() and a.st_nlink==1,'ordinary unique complete evidence')
    raw=path.read_bytes();z=path.stat()
    need(all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns')) and len(raw)==a.st_size,'whole stable evidence bytes')
    return raw,dict(**identity(raw),mode=stat.S_IMODE(a.st_mode))
def publish(path,readback):
    raw=path.read_bytes();blob=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest();gh=shutil.which('gh');need(gh,'existing authenticated Git CLI')
    need(len(raw)<95_000_000,'one complete Git blob below repository object limit')
    r=subprocess.run([gh,'api','--method','POST','repos/'+REPOSITORY+'/git/blobs','--input','-'],input=encoded(dict(encoding='base64',content=base64.b64encode(raw).decode())),capture_output=True,timeout=240)
    need(r.returncode==0,'complete Git creation: '+path.name);need(json.loads(r.stdout)['sha']==blob,'complete created Git object identity')
    r=subprocess.run([gh,'api','repos/'+REPOSITORY+'/git/blobs/'+blob],capture_output=True,timeout=240);need(r.returncode==0,'complete Git retrieval: '+path.name)
    doc=json.loads(r.stdout);need(doc['encoding']=='base64' and doc['size']==len(raw),'complete returned Git extent');got=base64.b64decode(doc['content'])
    need(got==raw and identity(got)==identity(raw),'every original Git byte returned unchanged');save(readback/path.name,got)
    row=dict(path=PREFIX+'/'+path.name,blob_sha=blob,git_sha=blob,**identity(raw),desktop_path=str(path),encoding='base64' if path.suffix=='.xz' else 'utf-8',complete_git_readback_equal=True)
    print(json.dumps(dict(event='COMPLETE_GIT_BLOB_FULL_READBACK',path=row['path'],blob_sha=blob,bytes=len(raw))),flush=True);return row
RESTORE='''"""Restore every complete actual typed776/unary15 file and verify all captured Owner bodies."""
import argparse,hashlib,io,json,lzma,stat,tarfile
from pathlib import Path,PurePosixPath
MANIFEST_SHA=__MANIFEST_SHA__
SOURCE='7297311e3b25100760c316b68fc5a7d5d0247bb0157f2239eac9ab0885165853'
IMAGE='631187656ed6e9cc1e592199cb1d3bfbb1020912a57a74de3919b4b92809d5de'
def need(v,m):
    if not v:raise ValueError(m)
def identity(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def restore(source,output):
    source=Path(source).resolve(strict=True);output=Path(output);output.mkdir(parents=True,exist_ok=False)
    raw=(source/'manifest.json').read_bytes();need(identity(raw)['sha256']==MANIFEST_SHA,'complete immutable manifest');manifest=json.loads(raw)
    need(manifest['schema']=='heptatorch.typed776.unified2662.complete-archive.v1' and manifest['files']==10669 and manifest['payload_bytes']==95122312,'every original suite file and byte')
    packed=(source/'complete.tar.xz').read_bytes();need(identity(packed)==manifest['archive'],'whole compressed archive identity')
    decoder=lzma.LZMADecompressor();tarraw=decoder.decompress(packed,max_length=manifest['payload_bytes']+(manifest['files']+2)*10240)
    need(decoder.eof and not decoder.unused_data,'one complete archive XZ stream and physical EOF');seen=set()
    with tarfile.open(fileobj=io.BytesIO(tarraw),mode='r:') as archive:
        for member in archive:
            name=PurePosixPath(member.name);need(member.isfile() and not name.is_absolute() and '..' not in name.parts and str(name)==member.name and member.name not in seen and member.name in manifest['inventory'],'every unique ordinary member')
            raw=archive.extractfile(member).read();pin=manifest['inventory'][member.name];need(dict(**identity(raw),mode=member.mode)==pin and member.size==len(raw),'whole member bytes and original mode')
            path=output.joinpath(*name.parts);path.parent.mkdir(parents=True,exist_ok=True)
            with path.open('xb') as f:f.write(raw)
            path.chmod(member.mode);need(path.read_bytes()==raw and stat.S_IMODE(path.stat().st_mode)==member.mode,'whole actual restored bytes and mode');seen.add(member.name)
    need(seen==set(manifest['inventory']) and len(seen)==10669,'no extra or omitted evidence')
    def doc(name):return json.loads((output/name).read_bytes())
    suite=doc('execution-v1/suite-report.json');native=doc('execution-v1/native/report.json');qualifier=doc('execution-v1/native/physical-qualification.json');pure=doc('pure-v1/report.json')
    need(suite['status']=='PASS_COMPLETE_TYPEDRELU776_UNARY15_NATIVE_AND_PURE_ON_UNIFIED2662' and native['status']=='PASS' and pure['status']=='PASS_COMPLETE_TYPEDRELU776_UNARY15_SUCCESSOR_RAW_REPLAY_ON_UNIFIED2662','all actual original numerical and physical stages passed')
    need(suite['counts']==qualifier==pure['original_qualifier_result'],'complete original qualifier equals independent pure result')
    for document in (suite,native,pure):need(document['source_sha256']==SOURCE and document['native_sha256']==IMAGE and document['all_inputs_unchanged'],'one exact actual common2662 source and image')
    need(suite['complete_pure_report']==identity((output/'pure-v1/report.json').read_bytes()) and pure['original_report']==identity((output/'execution-v1/native/report.json').read_bytes()),'original whole reports bound across stages')
    need((output/'preflight/complete-build-before.json').read_bytes()==(output/'execution-v1/complete-build-after.json').read_bytes() and suite['complete_build_files']==1891,'all1891 complete paired build inputs unchanged')
    expected=dict(cases=776,native_sessions=776,frames=22167,assertions=76484,owner_snapshots=5768,bitwise_elements=559749,protocol_controls=90,actual_allocation_refusals=4,identical_request_recoveries=4,unknown_suffix_controls=8,native_AD_structure_controls=1)
    need(all(qualifier[k]==v for k,v in expected.items()),'whole actual original ReLU population and explicit control successors')
    need(qualifier['unary_control_successors']['explicit_numerical_successors']==15 and qualifier['AD_factory_control_Torch_compatibility_claimed'] is False and not qualifier['host_expected_values_computed'],'fifteen actual Torch unary observations and one native-only AD leaf')
    need(native['cases']==776 and native['expected_cases']==776 and len(native['results'])==776 and not native['failures'],'all776 original native case results')
    need(pure['complete_files_read']==10586 and pure['complete_captured_Owner_archives']==3177 and pure['complete_captured_Owner_logical_bytes']==2257499408 and not pure['process_launch_attempts'],'all complete independent pure records and no process launch')
    mapping={'complete_native_file_inventory':'execution-v1/native/','complete_reference_file_inventory':'execution-v1/relu-reference/','complete_original_reference_process_inventory':'execution-v1/processes/relu-reference/','complete_unary_reference_file_inventory':'execution-v1/unary-reference/','complete_unary_reference_process_inventory':'execution-v1/processes/unary-reference/'}
    for key,prefix in mapping.items():need(pure[key]=={n[len(prefix):]:p for n,p in manifest['inventory'].items() if n.startswith(prefix)},'every pure-recorded complete file retained at original bytes and mode: '+key)
    owners=[]
    for row in pure['complete_captured_Owner_inventory']:
        path=output/'execution-v1/native'/row['path'];compressed=path.read_bytes();decoder=lzma.LZMADecompressor();body=decoder.decompress(compressed,max_length=(64<<20)+1)
        need(decoder.eof and not decoder.unused_data and len(body)<=64<<20 and identity(body)=={k:row[k] for k in ('bytes','sha256')} and path.name==row['sha256']+'.owner.xz','every complete captured Owner body and physical EOF');owners.append(row['path'])
    need(len(owners)==3177 and len(set(owners))==3177,'all3177 distinct full captured Owner archives restored')
    need(not suite['original_failure_reclassified'] and not suite['previous_image_qualification_transferred'] and not suite['AD_factory_Torch_compatibility_claimed'] and suite['full_project_status']=='HOLD' and not suite['full_pytorch_rewrite_complete'],'historical failures, exact native-only control scope and full project gap retained')
    return dict(status='PASS_ALL10669_COMPLETE_TYPED776_FILES_AND3177_OWNER_BODIES_RESTORED',files=10669,payload_bytes=95122312,archive=manifest['archive'],source_sha256=SOURCE,native_sha256=IMAGE,counts=expected,explicit_unary_cases=15,complete_pure_files=10586,Owner_archives=3177,Owner_logical_bytes=2257499408,all_modes_and_bytes_restored=True,previous_image_qualification_transferred=False,AD_factory_Torch_compatibility_claimed=False,all35_qualified=False,full_project_status='HOLD')
def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--source',type=Path,default=Path(__file__).resolve().parent);p.add_argument('--output',type=Path,required=True);a=p.parse_args();print(json.dumps(restore(a.source,a.output),sort_keys=True))
if __name__=='__main__':main()
'''
def main():
    terminals=json.loads(sys.stdin.buffer.read());need(set(terminals)=={'1a2807f6315-10ced-22352'},'exact actual suite controller job')
    for job,record in terminals.items():
        status,streams=record['status'],record['streams'];need(status['job_id']==job and status['state']=='succeeded' and status['exit_code']==0 and not status['timed_out'] and status['output_complete'] and status['output_durable'] and status['terminal_publication_confirmed'],'authoritative complete observed controller terminal')
        for name in ('stdout','stderr'):
            s=streams[name];raw=bytes.fromhex(s['bytes_hex']);need(s['eof'] and s['offset']==0 and s['next_offset']==len(raw)==s['size']==status['log_bytes'][name]['stored']==status['log_bytes'][name]['seen'],'complete tool-observed durable stream')
            need(not status['log_truncated'][name] and status['log_synced'][name] and status['log_errors'][name] is None,'whole untruncated stream')
    OUTPUT.mkdir(exist_ok=False);files=OUTPUT/'files';files.mkdir();git=OUTPUT/'git-readback';git.mkdir();rows={};raws={}
    for path in sorted(ROOT.rglob('*')):
        if path.is_dir():continue
        raw,pin=stable(path);name=path.relative_to(ROOT).as_posix();rows[name]=pin;raws[name]=raw
    need(len(rows)==EXPECTED_FILES and sum(r['bytes'] for r in rows.values())==EXPECTED_BYTES,'whole prior-observed source and actual evidence census')
    suite=json.loads(raws['execution-v1/suite-report.json']);pure=json.loads(raws['pure-v1/report.json']);need(suite['status']=='PASS_COMPLETE_TYPEDRELU776_UNARY15_NATIVE_AND_PURE_ON_UNIFIED2662' and pure['status']=='PASS_COMPLETE_TYPEDRELU776_UNARY15_SUCCESSOR_RAW_REPLAY_ON_UNIFIED2662','whole actual suite and independent pure completed')
    stream=io.BytesIO()
    with tarfile.open(fileobj=stream,mode='w',format=tarfile.PAX_FORMAT) as archive:
        for name in sorted(raws):
            info=tarfile.TarInfo(name);info.size=len(raws[name]);info.mode=rows[name]['mode'];info.mtime=0;info.uid=info.gid=0;info.uname=info.gname='';archive.addfile(info,io.BytesIO(raws[name]))
    packed=lzma.compress(stream.getvalue(),format=lzma.FORMAT_XZ,preset=1);save(files/'complete.tar.xz',packed)
    manifest=dict(schema='heptatorch.typed776.unified2662.complete-archive.v1',original_root=str(ROOT),files=len(rows),payload_bytes=EXPECTED_BYTES,archive=identity(packed),inventory=rows,source_sha256=SOURCE,native_sha256=IMAGE,all_original_files_and_modes_retained=True,external_private_installation_and_common_build_embedded=False,previous_image_qualification_transferred=False,full_project_status='HOLD')
    mraw=encoded(manifest);save(files/'manifest.json',mraw);save(files/'restore.py',RESTORE.replace('__MANIFEST_SHA__',repr(identity(mraw)['sha256'])).encode());save(files/'observed-controller-terminals.json',encoded(terminals));save(files/'publisher.py',Path(__file__).read_bytes())
    for name,original in [('suite-report.json','execution-v1/suite-report.json'),('physical-qualification.json','execution-v1/native/physical-qualification.json')]:save(files/name,raws[original])
    readme=f'''# Complete actual typed ReLU 776 on unified2662\n\nAll {len(rows)} original source, preflight, reference, native, process, full physical qualification, private-environment comparison, and independent pure files are retained: {EXPECTED_BYTES:,} original bytes with original file modes. This is a new actual execution against source `{SOURCE}` and ELF `{IMAGE}`. The full 20-layer source proof and all 1,891 paired-build input files were read before and after; their records are byte-identical.\n\nThe original 776 cases pass with 22,167 frames, 76,484 assertions, 5,768 Owner snapshots, and 559,749 bitwise ReLU elements. The unchanged original ReLU observation and numerical predicates are reused. Four actual allocation refusals and four identical-request recoveries, all 90 protocol controls, and eight explicitly versioned unknown-u64max rollback suffix controls are retained. Fifteen separately observed Torch unary controls on the original F64/Half/BF16 input words are included. One two-word F64 AD factory control checks native raw bits and leaf structure only; it is not an additional Torch numerical claim.\n\nBoth actual reference executions are fresh and retain complete original supervisor records and streams. Their reports have SHA256 `3a275f87b0e4c50df2599153aa4e0d9b02e35242db79ab22dd1342c1e86582d3` and `57c5219bdce46fad05ce0120f042798f39baf926c89b496d3833bc1745687781`. The fixed private installation and official immutable wheel members were read before and after. External installation and common build files are fully bound in the reports and remain separately retained; this archive does not duplicate those shared dependencies.\n\nThe independent pure reader launches no native or Torch process and reads all 10,586 original native/reference/process files. All 3,177 captured Owner archives are fully decompressed, totalling 2,257,499,408 logical bytes. Not every protocol frame has both Owner endpoints; missing observations are not inferred. The restore reader independently checks every archived file, every complete captured Owner body, and the exact scoped report relationships.\n\nThe observed durable suite job is `1a2807f6315-10ced-22352`: authoritative succeeded, exit zero, complete durable untruncated 39,791-byte stdout, empty stderr, and both physical EOFs. Original failed and unobserved runs remain unchanged. No prior-image PASS is transferred, no default runtime promotion or all35 qualification is claimed, and full PyTorch coverage remains HOLD.\n\nRestore every complete original with `python3 -I -S -B restore.py --output /absolute/fresh/path`.\n'''
    save(files/'README.md',readme.encode());published=[]
    for path in sorted(files.iterdir()):published.append(publish(path,git))
    spec=importlib.util.spec_from_file_location('typed776_complete_git_restore',git/'restore.py');reader=importlib.util.module_from_spec(spec);exec(compile((git/'restore.py').read_bytes(),str(git/'restore.py'),'exec'),reader.__dict__)
    restored=OUTPUT/'git-restored-originals';proof=reader.restore(git,restored)
    need({p.relative_to(ROOT).as_posix() for p in ROOT.rglob('*') if p.is_file()}==set(rows),'original complete file population unchanged')
    for name,pin in rows.items():
        raw,now=stable(ROOT/name);need(now==pin and raw==raws[name]==(restored/name).read_bytes(),'every whole original and Git-restored file still equal')
    save(files/'git-complete-originals-proof.json',encoded(proof));published.append(publish(files/'git-complete-originals-proof.json',git))
    result=dict(schema='heptatorch.typed776.unified2662.full-publication-map.v1',status='PASS_COMPLETE_GIT_BYTES_ALL10669_FILES_AND3177_OWNER_BODIES_RESTORED',git_ref_modified=False,files=published,original_files=EXPECTED_FILES,original_bytes=EXPECTED_BYTES,archive=identity(packed),source_sha256=SOURCE,native_sha256=IMAGE,complete_pure_files=10586,Owner_archives=3177,Owner_logical_bytes=2257499408,previous_image_qualification_transferred=False,AD_factory_Torch_compatibility_claimed=False,all35_qualified=False,full_project_status='HOLD')
    save(OUTPUT/'publication-map.json',encoded(result));row=publish(OUTPUT/'publication-map.json',git)
    print(json.dumps(dict(status=result['status'],files=len(published),original_files=EXPECTED_FILES,original_bytes=EXPECTED_BYTES,publication_map=str(OUTPUT/'publication-map.json'),map_git_blob=row['blob_sha'],map_sha256=row['sha256'])),flush=True)
if __name__=='__main__':main()
