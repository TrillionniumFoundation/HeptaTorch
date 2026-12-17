"""Archive the entire actual sum17 common2662 native/strict records and saved full Owner payloads."""
import base64, hashlib, importlib.util, json, lzma, os, shutil, stat, subprocess, sys, tarfile, time
from pathlib import Path

ROOT=Path('/data/heptatorch-26f138-unified-sqrt-l9-2662-sum17-physical-publication-v1')
IMAGE_ROOT=Path('/data/heptatorch-26f138-unified-sqrt-l9-2662-candidate01')
NATIVE=Path('/data/heptatorch-26f138-unified-sqrt-l9-2662-sum17-qualification-v1')
SOURCE='7297311e3b25100760c316b68fc5a7d5d0247bb0157f2239eac9ab0885165853'
IMAGE='631187656ed6e9cc1e592199cb1d3bfbb1020912a57a74de3919b4b92809d5de'
PREFIX='reports/unified_sqrt_l9_2662_v1/complete-sum17-physical-v1'
REPO='TrillionniumFoundation/HeptaTorch'
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def js(value):return (json.dumps(value,sort_keys=True,indent=2)+'\n').encode()
def save(path,raw):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb') as stream:stream.write(raw)
def identity(path):
    h=hashlib.sha256();size=0
    before=path.stat();assert stat.S_ISREG(before.st_mode) and not path.is_symlink()
    with path.open('rb') as stream:
        while True:
            raw=stream.read(1024*1024)
            if not raw:break
            size+=len(raw);h.update(raw)
    after=path.stat()
    check=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
    assert check(before)==check(after) and size==before.st_size
    return dict(bytes=size,sha256=h.hexdigest(),mode=stat.S_IMODE(before.st_mode))


payload=json.load(sys.stdin)
ROOT.mkdir(parents=True,exist_ok=False)
package=ROOT/'package';package.mkdir()
observed_root=ROOT/'authority';observed_root.mkdir()
assert set(payload['outer'])=={'source_preflight','native_and_pure'}
for gate in sorted(payload['outer']):
    value=payload['outer'][gate];terminal=value['status']
    assert terminal['state']=='succeeded'
    assert terminal['exit_code']==0
    assert terminal['output_complete'] and terminal['output_durable'] and terminal['terminal_publication_confirmed']
    assert not terminal['cancelled'] and not terminal['timed_out']
    buffers={name:b'' for name in ('stdout','stderr')}
    for read in value['reads']:
        assert read['job_id']==terminal['job_id'] and read['audit_recorded']
        for name in buffers:
            row=read[name];raw=bytes.fromhex(row['bytes_hex'])
            assert raw==row['text'].encode() and row['offset']==len(buffers[name])
            assert row['next_offset']==row['offset']+len(raw)
            buffers[name]+=raw
    for name,raw in buffers.items():
        assert value['reads'][-1][name]['eof']
        assert len(raw)==terminal['log_bytes'][name]['stored']==terminal['log_bytes'][name]['seen']
        if name=='stderr':assert raw==b''
        save(observed_root/(gate+'-'+name+'.bin'),raw)
    save(observed_root/(gate+'-terminal.json'),js(terminal))
    save(observed_root/(gate+'-h-reads.json'),js(value['reads']))


report=json.loads((NATIVE/'report.json').read_bytes())
assert report['source_sha256']==SOURCE and report['native_sha256']==IMAGE
assert report['Torch_executed'] is False and report['full_pytorch_rewrite_complete'] is False
assert report['all_inputs_unchanged'] is True and not report.get('error') and not report.get('input_error')
assert report['real_isolated_native_and_pure_CLI_started'] is True
for stage in report['stages']:
 name,receipt=stage['name'],stage['process'];directory=NATIVE/'processes'/name
 request=json.loads((directory/'request.json').read_bytes())
 assert receipt['argv']==request['argv'] and receipt['argv'][1:4]==['-I','-S','-B']
 assert receipt['started'] and receipt['exit_code']==0 and receipt['stdout_EOF'] and receipt['stderr_EOF'] and receipt['stderr_bytes']==0
 assert not receipt['forced_cleanup'] and not receipt['cleanup_errors'] and not receipt['running_descendants_after_cleanup']
 assert not any(receipt.get(k) for k in ('error','execution_error','timed_out','terminated_process_groups'))
 assert json.loads((directory/'runner.json').read_bytes())==receipt==json.loads((directory/'process.json').read_bytes())
 for channel in ('stdout','stderr'):
  assert pin((directory/('runner.'+channel)).read_bytes())==dict(bytes=receipt[channel+'_bytes'],sha256=receipt[channel+'_sha256'])
assert report['schema']=='heptatorch.common2662.original-sum17-plus2-supervised.v1'
assert report['status']=='PASS_ORIGINAL_SUM17_PLUS_BOOL2_NATIVE_AND_COMPLETE_ZERO_PROCESS_PURE'
assert report['native_executed'] is True and report['original_two_dtype_FAIL_records_retained'] is True
assert report['original_full_transition_recomputed_claim_changed'] is False and len(report['stages'])==4
native_path=NATIVE/'native/report.json';pure_path=NATIVE/'pure/report.json'
native=json.loads(native_path.read_bytes());pure=json.loads(pure_path.read_bytes())
assert native['status']=='PASS_CURRENT2662_ORIGINAL_SUM17_AND_BOOL2' and native['native_executed'] is True
assert pure['status']=='PASS_ORIGINAL_F32_QUALIFIER_AND_ALL_RAW_TRANSPORTS' and pure['inputs_unchanged'] is True
assert pure['native_executed'] is False and pure['Torch_executed'] is False and pure['process_launch_attempts']==[]
assert pure['original_full_transition_recomputed_claim_changed'] is False
assert pure['original_two_dtype_FAIL_records_retained'] is True and native['original_two_dtype_FAIL_records_retained'] is True
assert pure['counts']==native['counts']==report['counts'] and pure['counts']['cases']==17 and pure['counts']['native_sessions']==33
assert pure['counts']['axis_controls']==4 and pure['counts']['dtype_controls']==7
assert pure['counts']['entry_controls']==10 and pure['counts']['allocation_controls']==2
assert pure['counts']['original_dtype_failures_retained'] is True and pure['counts']['independently_observed_Bool_extensions']==2
assert pure['build_before']==pure['build_after']
assert pin(native_path.read_bytes())==report['native_report'] and pin(pure_path.read_bytes())==report['pure_report']
root=NATIVE/'native/fusion';actual={p.relative_to(root).as_posix():p for p in root.rglob('*') if p.is_file()}
assert set(actual)==set(pure['complete_raw_files'])
for rel,path in actual.items():assert pin(path.read_bytes())==pure['complete_raw_files'][rel]
assert len(list(root.glob('*/*/complete-owner/*.bin.xz')))==pure['complete_unique_Owner_blobs_redecoded']
qualification=dict(status=report['status'],report=identity(NATIVE/'report.json'),native_report=identity(native_path),pure_report=identity(pure_path),
 counts=report['counts'],complete_unique_Owner_blobs_redecoded=pure['complete_unique_Owner_blobs_redecoded'],
 current_source_observations=pure['current_source_observations'],complete_raw_files=len(actual),
 original_two_dtype_FAIL_records_retained=True,original_full_transition_recomputed_claim_changed=False,
 fresh_Torch_executed=False,historical_observed_reference_used=True)
roots={'whole-qualified-native-and-pure':NATIVE,
 'whole-current-source11':IMAGE_ROOT/'source/tests/unified_sqrt_l9_sum17_v1',
 'whole-source-preflight':IMAGE_ROOT/'sum17-source-preflight-v1',
 'whole-shared-historical-source-and-actual-references':IMAGE_ROOT/'historical51-source-preflight-v4',
 'whole-original-source-and-copy-proof':Path('/data/heptatorch-26f138-historical51-original-source-v4'),
 'whole-actual-controller-source':Path('/data/heptatorch-26f138-sum17-actual-controller-v1'),
 'whole-historical2019-source-restoration':Path('/data/heptatorch-26f138-sum17-historical2019-source-v1'),
 'authoritative-outer-process':observed_root}
p=IMAGE_ROOT/'sum17-source-publication-map-v1.json';row=identity(p)
save(observed_root/p.name,p.read_bytes());os.chmod(observed_root/p.name,row['mode'])
entries={};locations={};inventories={}
for label,directory in roots.items():
    assert directory.is_dir() and not directory.is_symlink()
    paths=sorted(directory.rglob('*'));assert not any(p.is_symlink() for p in paths)
    files=[p for p in paths if p.is_file()];inventories[str(directory)]=[str(p) for p in files]
    for path in files:
        name=label+'/'+path.relative_to(directory).as_posix()
        assert name not in entries
        entries[name]=dict(original_path=str(path),**identity(path));locations[name]=path
print(json.dumps(dict(event='COMPLETE_ORIGINAL_PHYSICAL_INVENTORY',files=len(entries),bytes=sum(x['bytes'] for x in entries.values()))),flush=True)
physical_bytes=sum(row['bytes'] for row in entries.values())
assert shutil.disk_usage(ROOT).free >= 5*physical_bytes+(512<<20), 'space for original tar, all parts/downloads, joined restore and every raw restored file'
archive=ROOT/'records.tar.xz'
with lzma.open(archive,'xb',preset=6) as compressed:
    with tarfile.open(fileobj=compressed,mode='w|',format=tarfile.PAX_FORMAT) as target:
        for name,row in sorted(entries.items()):
            path=locations[name];assert identity(path)=={key:row[key] for key in ('bytes','sha256','mode')}
            info=tarfile.TarInfo(name);info.size=row['bytes'];info.mode=row['mode'];info.mtime=0
            info.uid=info.gid=0;info.uname=info.gname=''
            with path.open('rb') as stream:target.addfile(info,stream)
            assert identity(path)=={key:row[key] for key in ('bytes','sha256','mode')}
archive_pin=identity(archive);archive_pin={key:archive_pin[key] for key in ('bytes','sha256')}
parts=[]
with archive.open('rb') as stream:
    index=0
    while True:
        raw=stream.read(7*1024*1024)
        if not raw:break
        name='records.tar.xz.part-%03d'%index;save(package/name,raw);parts.append(dict(name=name,**pin(raw)));index+=1
assert 0<len(parts)<=128


manifest=dict(schema='heptatorch.unified-l9.complete-physical-sum17-archive.v1',
 source_sha256=SOURCE,native_sha256=IMAGE,profile='explicit Intel L9; no CPU auto-dispatch',
 complete_files=len(entries),complete_bytes=sum(x['bytes'] for x in entries.values()),files=entries,
 archive=archive_pin,parts=parts,qualification=qualification,
 all_actual_native_pure_and_saved_physical_payload_files_included=True,
 independent_full_Owner_semantic_replay=False,fresh_Torch_executed=False,
 all_original_source_and_reference_files_in_each_enumerated_root_included=True,
 all_source_and_reference_path_dependencies_in_reports_unchanged=True,portable_reexecution_claimed=False,
 all35_group_qualification_claimed=False,full_pytorch_rewrite_complete=False)
manifest_raw=js(manifest);save(package/'manifest.json',manifest_raw)
restore=payload['restore_template'].replace('__MANIFEST_SHA__',pin(manifest_raw)['sha256'])
compile(restore,'restore.py','exec');save(package/'restore.py',restore.encode())
save(package/'produce.py',payload['producer_source'].encode())
readme='# Complete original Sum17 plus Bool2 common2662 records\n\nThe original17 F32 cases and both independently observed Bool extensions run\nin33 native sessions, retaining4 axis controls,7 dtype controls,10 entry\ncontrols and2 allocation controls. Both original dtype FAIL records remain.\nThe complete original F32 qualifier runs again in a separate isolated pure\nprocess with an audit active before any imports; all recorded raw transports\nare read and every physically saved Owner blob is fully decompressed and\nverified by the original snapshot verifier and explicit current-source domain.\nThe original full_transition_recomputed claim is unchanged. Recorded endpoint\nlengths are not counted as additional saved heap payloads.\n\nThe exact historical2019 source was restored and bound to the same800-source\nancestry as current2662. All68 numerical bodies retain complete equality;\nno old native PASS transfers to this run. The shared actual historical F32/Bool\nreference inputs are read without a new Torch collector or producer-path alias.\n\nAll actual outputs, worker requests/streams, source11, full source preflight,\nshared historical fixture files, whole708-file source copy and proof, actual\ncontroller and selected historical2019 restoration are archived. All physical\nfiles in each enumerated root retain their full original bytes and modes.\nUse python3 -I -S -B restore.py --package . --output /fresh/path for full\nrestoration and reread. Restoration is not numerical requalification. External\nabsolute input paths remain unchanged. Portable replay, all35, default,\nregistry, other CPU and full PyTorch completion are not claimed.\n'
save(package/'README.md',readme.encode())
gh=shutil.which('gh');assert gh
downloaded=ROOT/'downloaded';downloaded.mkdir();rows=[]
api_failures=[]
def api(argv,body=None):
    for attempt in range(4):
        result=subprocess.run([gh,'api',*argv],input=body,capture_output=True,timeout=240)
        if result.returncode==0:return result.stdout
        api_failures.append(dict(argv=argv,attempt=attempt,exit_code=result.returncode,
            stdout_base64=base64.b64encode(result.stdout).decode(),stderr_base64=base64.b64encode(result.stderr).decode()))
        failure_path=ROOT/'api-failures.json'
        failure_path.write_bytes(js(api_failures))
        if attempt==3 or not any(str(code).encode() in result.stderr for code in (429,500,502,503,504)):
            raise RuntimeError(result.stderr.decode(errors='replace'))
        time.sleep((1,3,9)[attempt])
def publish(path,download):
    raw=path.read_bytes();made=api(['--method','POST','repos/'+REPO+'/git/blobs','--input','-'],
        js(dict(encoding='base64',content=base64.b64encode(raw).decode())))
    sha=json.loads(made)['sha'];data=json.loads(api(['repos/'+REPO+'/git/blobs/'+sha]))
    assert data['encoding']=='base64' and data['size']==len(raw)
    actual=base64.b64decode(data['content']);assert actual==raw
    assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==sha
    save(download,actual)
    return dict(path=PREFIX+'/'+path.name,desktop_path=str(path),blob_sha=sha,git_sha=sha,
        encoding='base64' if '.part-' in path.name else 'utf-8',complete_git_readback_equal=True,**pin(raw))
for path in sorted(package.iterdir()):
    rows.append(publish(path,downloaded/path.name))
    print(json.dumps(dict(event='COMPLETE_GIT_FILE_READBACK',file=path.name,bytes=path.stat().st_size)),flush=True)
command=[sys.executable,'-I','-S','-B',str(downloaded/'restore.py'),'--package',str(downloaded),'--output',str(ROOT/'restored')]
restored=subprocess.run(command,capture_output=True,timeout=3600)
save(package/'restore.stdout',restored.stdout);save(package/'restore.stderr',restored.stderr)
assert restored.returncode==0 and restored.stderr==b'',restored.stderr.decode(errors='replace')
proof=json.loads((ROOT/'restored/restore-observed.json').read_bytes())
assert proof['status']=='PASS_ALL_COMPLETE_PHYSICAL_FILES_AND_MODES_RESTORED' and proof['complete_files']==len(entries)
save(package/'restore-observed.json',js(proof))
for name,path in locations.items():
    assert identity(path)=={key:entries[name][key] for key in ('bytes','sha256','mode')}
for directory,expected in inventories.items():
    assert sorted(str(p) for p in Path(directory).rglob('*') if p.is_file())==sorted(expected)
verification=dict(schema='heptatorch.unified-l9.complete-physical-sum17-git-restore-verification.v1',
    status='PASS_ALL_GIT_BYTES_AND_EVERY_COMPLETE_ORIGINAL_PHYSICAL_FILE',
    complete_files=len(entries),complete_bytes=manifest['complete_bytes'],archive=archive_pin,
    manifest=pin(manifest_raw),restore_command=command,restore_exit=restored.returncode,
    restore_stdout=pin(restored.stdout),restore_stderr=pin(restored.stderr),
    all_original_files_rechecked_after_restore=True,all_original_file_censuses_unchanged=True,
    all_original_failures_preserved=True,numerical_results=qualification,
    native_executed=False,Torch_executed=False,numeric_replay_executed=False,
    git_ref_modified=False,full_pytorch_rewrite_complete=False)
save(package/'verification.json',js(verification))
for name in ('restore.stdout','restore.stderr','restore-observed.json','verification.json'):
    rows.append(publish(package/name,downloaded/name))
mapping=dict(schema='heptatorch.unified-l9.complete-physical-sum17-publication.v1',
    status=verification['status'],files=rows,verification=verification,
    complete_transient_git_api_failures=api_failures,
    source_sha256=SOURCE,native_sha256=IMAGE,git_ref_modified=False)
map_raw=js(mapping);save(ROOT/'publication-map.json',map_raw)
map_row=publish(ROOT/'publication-map.json',downloaded/'publication-map.json')
print(json.dumps(dict(event='COMPLETE_PUBLICATION_MAP',status=mapping['status'],map=map_row,
    git_files=len(rows),complete_original_files=len(entries),complete_original_bytes=manifest['complete_bytes'])),flush=True)
