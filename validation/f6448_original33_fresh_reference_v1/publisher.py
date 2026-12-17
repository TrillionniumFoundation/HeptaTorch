"""Archive every complete new original33 reference file; publish immutable Git blobs only."""
import base64,hashlib,importlib.util,io,json,lzma,shutil,stat,subprocess,sys,tarfile
from pathlib import Path
ROOT=Path('/data/heptatorch-26f138-f6448-original33-fresh-reference-v1')
OUTPUT=Path('/data/heptatorch-26f138-f6448-original33-fresh-publication-v1')
PREFIX='validation/f6448_original33_fresh_reference_v1'
REPOSITORY='TrillionniumFoundation/HeptaTorch'
def need(ok,message):
    if not ok:raise ValueError(message)
def identity(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def encoded(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def save(path,raw):
    with path.open('xb') as f:f.write(raw)
def stable(path):
    a=path.lstat();need(stat.S_ISREG(a.st_mode) and not path.is_symlink() and a.st_nlink==1,'ordinary uniquely owned complete evidence')
    b=path.read_bytes();z=path.stat();fields=('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns')
    need(all(getattr(a,k)==getattr(z,k) for k in fields) and len(b)==a.st_size,'stable whole evidence file')
    return b,dict(**identity(b),mode=stat.S_IMODE(a.st_mode))
def publish(path,readback):
    raw=path.read_bytes();blob=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest();gh=shutil.which('gh');need(gh,'existing authenticated Git CLI')
    proc=subprocess.run([gh,'api','--method','POST','repos/'+REPOSITORY+'/git/blobs','--input','-'],input=encoded(dict(encoding='base64',content=base64.b64encode(raw).decode())),capture_output=True,timeout=180)
    need(proc.returncode==0,'complete Git blob creation: '+path.name);need(json.loads(proc.stdout)['sha']==blob,'created full Git blob identity')
    got=subprocess.run([gh,'api','repos/'+REPOSITORY+'/git/blobs/'+blob],capture_output=True,timeout=180);need(got.returncode==0,'complete Git blob retrieval: '+path.name)
    doc=json.loads(got.stdout);need(doc['encoding']=='base64' and doc['size']==len(raw),'complete returned Git blob extent')
    restored=base64.b64decode(doc['content']);need(restored==raw and identity(restored)==identity(raw),'all Git bytes equal original file')
    save(readback/path.name,restored)
    row=dict(path=PREFIX+'/'+path.name,blob_sha=blob,git_sha=blob,**identity(raw),desktop_path=str(path),encoding='base64' if path.suffix=='.xz' else 'utf-8',complete_git_readback_equal=True)
    print(json.dumps(dict(event='COMPLETE_GIT_BLOB_FULL_READBACK',path=row['path'],blob_sha=blob,bytes=len(raw))),flush=True)
    return row
RESTORE='''"""Restore all whole fresh original33 reference evidence and verify its scope."""
import argparse,hashlib,io,json,lzma,stat,tarfile
from pathlib import Path,PurePosixPath
MANIFEST_SHA=__MANIFEST_SHA__
def need(v,m):
    if not v:raise ValueError(m)
def identity(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def restore(source,output):
    source=Path(source).resolve(strict=True);output=Path(output);output.mkdir(parents=True,exist_ok=False)
    raw=(source/'manifest.json').read_bytes();need(identity(raw)['sha256']==MANIFEST_SHA,'complete immutable manifest');manifest=json.loads(raw)
    need(manifest['schema']=='heptatorch.original33.fresh-reference.complete-archive.v1' and manifest['files']==197,'entire new reference file population')
    packed=(source/'complete.tar.xz').read_bytes();need(identity(packed)==manifest['archive'],'whole compressed archive identity')
    decoder=lzma.LZMADecompressor();tarraw=decoder.decompress(packed,max_length=manifest['payload_bytes']+(manifest['files']+2)*10240)
    need(decoder.eof and not decoder.unused_data,'one complete XZ stream and physical EOF');seen=set()
    with tarfile.open(fileobj=io.BytesIO(tarraw),mode='r:') as archive:
        for member in archive:
            name=PurePosixPath(member.name);need(member.isfile() and not name.is_absolute() and '..' not in name.parts and str(name)==member.name and member.name not in seen and member.name in manifest['inventory'],'every ordinary unique named archive member')
            raw=archive.extractfile(member).read();pin=manifest['inventory'][member.name]
            need(dict(**identity(raw),mode=member.mode)==pin and member.size==len(raw),'all original member bytes and modes')
            path=output.joinpath(*name.parts);path.parent.mkdir(parents=True,exist_ok=True)
            with path.open('xb') as f:f.write(raw)
            path.chmod(member.mode);need(path.read_bytes()==raw and stat.S_IMODE(path.stat().st_mode)==member.mode,'whole actual restored bytes and mode');seen.add(member.name)
    need(seen==set(manifest['inventory']) and len(seen)==197,'no omitted or extra fresh reference files')
    collector=json.loads((output/'actual-v1/report.json').read_bytes());reference=json.loads((output/'actual-v1/reference/report.json').read_bytes());pure=json.loads((output/'pure-v1/report.json').read_bytes())
    need(collector['status']=='PASS_FRESH_ORIGINAL33_REFERENCE_AND_COMPLETE_EXTERNAL_PROCESS_CUSTODY' and pure['status']=='PASS_COMPLETE_FRESH_ORIGINAL33_REFERENCE_RAW_READBACK','actual collection and independent complete pure readback')
    need(reference['status']=='OBSERVED' and reference['torch_executed'] and not reference['native_executed'] and len(reference['groups'])==33 and len(reference['boundary_cases'])==12 and not reference['failures'],'all actual original33+12 observations')
    need(pure['numerical_groups']==33 and pure['boundary_cases']==12 and pure['input_values']==1798174 and pure['complete_evidence_files']==194 and pure['complete_bound_inputs']==17809,'whole original pure scope')
    need(not collector['historical_reference_modified'] and not collector['historical_argv_or_Python_entity_inferred'] and not pure['historical_missing_argv_or_Python_reconstructed'],'historical evidence gap not rewritten')
    need(pure['new_reference_external_actual_process_custody'] and not pure['new_reference_report_has_embedded_PID_or_argv'] and not pure['original_Reference_code_modified'],'explicit new external custody with unchanged original Reference code')
    return dict(status='PASS_ALL197_COMPLETE_FRESH_REFERENCE_FILES_RESTORED',files=197,payload_bytes=manifest['payload_bytes'],archive=manifest['archive'],reference_report=identity((output/'actual-v1/reference/report.json').read_bytes()),pure_report=identity((output/'pure-v1/report.json').read_bytes()),original_groups=33,original_boundary_cases=12,original_values=1798174,all_modes_and_bytes_restored=True,native_qualification_claimed=False,historical_gap_reconstructed=False,full_project_status='HOLD')
def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--source',type=Path,default=Path(__file__).resolve().parent);p.add_argument('--output',type=Path,required=True);a=p.parse_args();r=restore(a.source,a.output);print(json.dumps(r,sort_keys=True))
if __name__=='__main__':main()
'''
def main():
    terminals=json.loads(sys.stdin.buffer.read());need(set(terminals)=={'1a2807ed7bd-10ced-2234f','1a28088d3cf-10ced-223a4'},'both exact actual collector and pure controller jobs')
    for job,record in terminals.items():
        status,streams=record['status'],record['streams'];need(status['job_id']==job and status['state']=='succeeded' and status['exit_code']==0 and not status['timed_out'] and status['output_complete'] and status['output_durable'] and status['terminal_publication_confirmed'],'authoritative complete observed controller terminal')
        for name in ('stdout','stderr'):
            s=streams[name];raw=bytes.fromhex(s['bytes_hex']);need(s['eof'] and s['offset']==0 and s['next_offset']==len(raw)==s['size']==status['log_bytes'][name]['stored']==status['log_bytes'][name]['seen'],'complete tool-observed physical streams')
            need(not status['log_truncated'][name] and status['log_synced'][name] and status['log_errors'][name] is None,'whole durable untruncated stream')
    OUTPUT.mkdir(exist_ok=False);files=OUTPUT/'files';files.mkdir();git=OUTPUT/'git-readback';git.mkdir()
    rows={};raws={}
    for path in sorted(ROOT.rglob('*')):
        if path.is_dir():continue
        raw,pin=stable(path);name=path.relative_to(ROOT).as_posix();rows[name]=pin;raws[name]=raw
    need(len(rows)==197,'entire actual source, raw reference and pure output file census')
    original=json.loads(raws['actual-v1/report.json']);pure=json.loads(raws['pure-v1/report.json'])
    need(original['status']=='PASS_FRESH_ORIGINAL33_REFERENCE_AND_COMPLETE_EXTERNAL_PROCESS_CUSTODY' and pure['status']=='PASS_COMPLETE_FRESH_ORIGINAL33_REFERENCE_RAW_READBACK','both full actual reference stages passed')
    need(pure['full_reference_evidence_inventory']=={n[len('actual-v1/'):]:p for n,p in rows.items() if n.startswith('actual-v1/')},'every pure-recorded actual file included at original bytes/modes')
    stream=io.BytesIO()
    with tarfile.open(fileobj=stream,mode='w',format=tarfile.PAX_FORMAT) as archive:
        for name in sorted(raws):
            info=tarfile.TarInfo(name);info.size=len(raws[name]);info.mode=rows[name]['mode'];info.mtime=0;info.uid=info.gid=0;info.uname=info.gname='';archive.addfile(info,io.BytesIO(raws[name]))
    packed=lzma.compress(stream.getvalue(),format=lzma.FORMAT_XZ,preset=1);save(files/'complete.tar.xz',packed)
    manifest=dict(schema='heptatorch.original33.fresh-reference.complete-archive.v1',original_root=str(ROOT),files=len(rows),payload_bytes=sum(r['bytes'] for r in rows.values()),archive=identity(packed),inventory=rows,all_original_files_and_modes_retained=True,external_private_installation_embedded=False,native_qualification_claimed=False,historical_gap_reconstructed=False)
    mraw=encoded(manifest);save(files/'manifest.json',mraw);save(files/'restore.py',RESTORE.replace('__MANIFEST_SHA__',repr(identity(mraw)['sha256'])).encode())
    save(files/'observed-controller-terminals.json',encoded(terminals));save(files/'publisher.py',Path(__file__).read_bytes())
    for name in ('fresh_reference.py','read_fresh.py'):save(files/name,raws[name])
    readme=f'''# Complete new original33 F64 reference\n\nAll {len(rows)} source, reference, process, private-environment comparison and independent pure files are retained, byte for byte and with original modes: {manifest['payload_bytes']} bytes before compression. The actual original719 producer observed all 33 numerical groups, 12 boundary groups, and the original OOM recovery values using 1,798,174 original numerical inputs. The unchanged original Reference reader accepted the new report.\n\nThe original reference report remains in its original719 namespace. Its new SHA256 is `{original['reference_report']['sha256']}`. This is a new actual execution with external process custody. The original producer does not embed PID or argv; the archive retains the real supervisor receipt, complete streams, and exact interpreter, env wrapper, producer, supervisor and coordinator snapshots. All 17,481 private installation files and 12,567 official immutable wheel members were read before/after and independently rechecked by pure reading. The external installation and original source dependencies are fully bound in the reports and are not duplicated inside this archive.\n\nThe historical `b1dafeed270b4dd226c349dece9d7f6213c2dabd34681685d97ec13c068e9b11` reference and its missing historical argv/interpreter evidence are untouched. Neither old native qualification nor a newly executed native F64_48 gate is claimed here. Full PyTorch coverage remains HOLD.\n\nBoth actual collector and independent pure controller jobs report succeeded, exit zero, complete durable output and both physical EOFs. The pure reader covers 194 complete actual reference files and 17,809 bound inputs; it executes no native binary or Torch. The original source, all reports and actual raw blobs can be restored with `python3 -I -S -B restore.py --output /absolute/fresh/path`.\n'''
    save(files/'README.md',readme.encode());published=[]
    for path in sorted(files.iterdir()):published.append(publish(path,git))
    spec=importlib.util.spec_from_file_location('fresh33_full_git_restore',git/'restore.py');reader=importlib.util.module_from_spec(spec);exec(compile((git/'restore.py').read_bytes(),str(git/'restore.py'),'exec'),reader.__dict__)
    restored=OUTPUT/'git-restored-originals';proof=reader.restore(git,restored)
    for name,pin in rows.items():
        raw,now=stable(ROOT/name);need(now==pin and raw==raws[name]==(restored/name).read_bytes(),'all complete original and Git-restored evidence still equal')
    save(files/'git-complete-originals-proof.json',encoded(proof));published.append(publish(files/'git-complete-originals-proof.json',git))
    result=dict(schema='heptatorch.original33.fresh-reference.full-publication-map.v1',status='PASS_COMPLETE_GIT_BYTES_AND_ALL197_RESTORED',git_ref_modified=False,files=published,original_files=197,original_bytes=manifest['payload_bytes'],archive=identity(packed),reference_report=original['reference_report'],complete_pure_bound_inputs=17809,native_qualification_claimed=False,historical_gap_reconstructed=False,full_project_status='HOLD')
    save(OUTPUT/'publication-map.json',encoded(result));maprow=publish(OUTPUT/'publication-map.json',git)
    print(json.dumps(dict(status=result['status'],files=len(published),original_files=197,original_bytes=result['original_bytes'],publication_map=str(OUTPUT/'publication-map.json'),map_git_blob=maprow['blob_sha'],map_sha256=maprow['sha256'])),flush=True)
if __name__=='__main__':main()
