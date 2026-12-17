"""Archive the entire actual half276 common2662 native/strict records and saved full Owner payloads."""
import base64, hashlib, importlib.util, json, lzma, os, shutil, stat, subprocess, sys, tarfile, time
from pathlib import Path

ROOT=Path('/data/heptatorch-26f138-unified-sqrt-l9-2662-half276-physical-publication-v1')
IMAGE_ROOT=Path('/data/heptatorch-26f138-unified-sqrt-l9-2662-candidate01')
NATIVE=Path('/data/heptatorch-26f138-unified-sqrt-l9-2662-half276-qualification-v1')
SOURCE='7297311e3b25100760c316b68fc5a7d5d0247bb0157f2239eac9ab0885165853'
IMAGE='631187656ed6e9cc1e592199cb1d3bfbb1020912a57a74de3919b4b92809d5de'
PREFIX='reports/unified_sqrt_l9_2662_v1/complete-half276-physical-v1'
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
assert report['native_executed'] is True and report['Torch_executed'] is False
assert report['full_pytorch_rewrite_complete'] is False and report['all_inputs_unchanged'] is True
assert not report.get('error') and not report.get('failures')
for stage in report['stages']:
 label,receipt=stage['stage'],stage['receipt'];directory=NATIVE/'processes'/label
 request=json.loads((directory/'request.json').read_bytes())
 assert receipt['argv']==request['argv'] and receipt['argv'][1:4]==['-I','-S','-B']
 assert receipt['started'] and receipt['exit_code']==0 and receipt['stdout_EOF'] and receipt['stderr_EOF']
 assert receipt['stderr_bytes']==0 and not receipt['forced_cleanup']
 assert not receipt.get('timed_out') and not receipt.get('execution_error') and not receipt.get('error')
 assert not receipt['cleanup_errors'] and not receipt['running_descendants_after_cleanup'] and not receipt['terminated_process_groups']
 assert json.loads((directory/'runner.json').read_bytes())==receipt==json.loads((directory/'process.json').read_bytes())
 for channel in ('stdout','stderr'):
  assert pin((directory/('runner.'+channel)).read_bytes())==dict(bytes=receipt[channel+'_bytes'],sha256=receipt[channel+'_sha256'])
assert (NATIVE/'complete-build-before.json').read_bytes()==(NATIVE/'complete-build-after.json').read_bytes()
def full_native_population(directory,pure):
 expected=pure['complete_native_file_inventory'];actual={p.relative_to(directory).as_posix():p for p in directory.rglob('*') if p.is_file()}
 assert set(actual)==set(expected)
 for relative,path in actual.items():assert identity(path)==expected[relative]
 assert pure['native_executed'] is False and pure['Torch_executed'] is False and pure['compiler_executed'] is False
 assert pure['all_inputs_unchanged'] is True and pure['all_original_files_and_modes_unchanged'] is True
 assert pure['process_launch_attempts']==[] and pure['every_native_frame_has_both_Owner_endpoints'] is False
 assert len(pure['complete_captured_Owner_inventory'])==pure['complete_captured_Owner_archives']
 assert sum(x['bytes'] for x in pure['complete_captured_Owner_inventory'])==pure['complete_captured_Owner_logical_bytes']
 for row in pure['complete_captured_Owner_inventory']:assert (directory/row['path']).is_file()
 return dict(original_qualifier_result=pure['original_qualifier_result'],native_report=identity(directory/'report.json'),
  complete_native_files=len(expected),complete_native_bytes=sum(x['bytes'] for x in expected.values()),
  complete_captured_Owner_archives=pure['complete_captured_Owner_archives'],
  complete_captured_Owner_logical_bytes=pure['complete_captured_Owner_logical_bytes'],
  every_native_frame_has_both_Owner_endpoints=False,pure_scope=pure['pure_scope'])
assert report['schema']=='heptatorch.exact2662.original-half-logical.actual-suite.v1'
assert report['status']=='PASS_FULL_ORIGINAL_HALF_LOGICAL264_AND_TRANSACTIONS12_WITH_COMPLETE_RAW_REPLAY_ON_EXACT2662'
assert report['cases']==276 and report['native_sessions']==284 and report['whole_build_proofs_before_and_after_equal'] is True
assert report['historical_refusal12_rewritten'] is False and len(report['stages'])==6
groups={'half_logical264':264,'half_transactions12':12};results={}
assert set(report['groups'])==set(groups)
for group,cases in groups.items():
 directory=NATIVE/group;pure_path=NATIVE/(group+'-pure')/'report.json'
 native=json.loads((directory/'report.json').read_bytes());pure=json.loads(pure_path.read_bytes());row=report['groups'][group]
 assert native['status']=='PASS' and native['cases']==cases and native['group']==group and not native['failures']
 assert pure['status']=='PASS_COMPLETE_ORIGINAL_HALF_LOGICAL_RAW_NUMERICAL_OWNER_REPLAY_ON_EXACT2662'
 assert pure['group']==group and pure['source_sha256']==SOURCE and pure['native_sha256']==IMAGE
 assert row['status']=='PASS' and row['original_status']=='PASS' and row['native_executed'] is True
 assert row['pure_report']==pin(pure_path.read_bytes()) and row['original_qualifier_result']==pure['original_qualifier_result']
 assert pure['original_qualifier_result']['cases']==cases
 assert pure['original_qualifier_result']['native_sessions']==(272 if group=='half_logical264' else 12)
 assert pure['original_qualifier_result']['historical_refusal12_rewritten'] is False
 results[group]=dict(pure_report=identity(pure_path),**full_native_population(directory,pure))
 reference=Path(native['reference_directory']);rows=pure['complete_reference_file_inventory']
 actual={p.relative_to(reference).as_posix():p for p in reference.rglob('*') if p.is_file()}
 assert set(actual)==set(rows)
 for relative,path in actual.items():assert identity(path)==rows[relative]
 assert reference.is_relative_to(NATIVE/'reference')
qualification=dict(status=report['status'],report=identity(NATIVE/'report.json'),cases=276,native_sessions=284,
 native_frames=report['native_frames'],original_assertions=report['original_assertions'],groups=results,
 historical_refusal12_rewritten=False,original_numerical_Owner_and_error_predicates_preserved=True,
 every_native_frame_has_both_Owner_endpoints=False,fresh_Torch_executed=False)
roots={'whole-qualified-native-and-pure':NATIVE,
 'whole-current-source9':IMAGE_ROOT/'source/tests/unified_sqrt_l9_half276_v1',
 'whole-source-preflight':IMAGE_ROOT/'half276-source-preflight-v1',
 'whole-original-source-and-copy-proof':Path('/data/heptatorch-26f138-half-logical276-original-source-v1'),
 'authoritative-outer-process':observed_root}
p=IMAGE_ROOT/'half276-source-publication-map-v1.json';row=identity(p)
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


manifest=dict(schema='heptatorch.unified-l9.complete-physical-half276-archive.v1',
 source_sha256=SOURCE,native_sha256=IMAGE,profile='explicit Intel L9; no CPU auto-dispatch',
 complete_files=len(entries),complete_bytes=sum(x['bytes'] for x in entries.values()),files=entries,
 archive=archive_pin,parts=parts,qualification=qualification,
 all_actual_native_pure_and_saved_Owner_payload_files_included=True,
 every_native_frame_has_both_Owner_endpoints=False,fresh_Torch_executed=False,
 all_original_source_and_reference_files_in_each_enumerated_root_included=True,
 all_source_and_reference_path_dependencies_in_reports_unchanged=True,portable_reexecution_claimed=False,
 all35_group_qualification_claimed=False,full_pytorch_rewrite_complete=False)
manifest_raw=js(manifest);save(package/'manifest.json',manifest_raw)
restore=payload['restore_template'].replace('__MANIFEST_SHA__',pin(manifest_raw)['sha256'])
compile(restore,'restore.py','exec');save(package/'restore.py',restore.encode())
save(package/'produce.py',payload['producer_source'].encode())
readme='# Complete actual Half264 and transactions12 common2662 evidence\n\nThe complete264 logical cases and12 transaction cases ran on the exact\ncommon2662 source/ELF. They retain272 plus12 native sessions, the original\n52 extra packet controls,6 allocation recoveries and12 mapping snapshots.\nSeparate isolated pure readers execute the complete original qualify, Replay,\nObserver and recipe definitions against every saved frame and physically\ncaptured complete Owner archive. Historical refusal12 semantics remain.\n\nAll native/pure outputs, process requests/receipts/streams,9 source files,\nsource preflight, full702-file original-source copy and its copy proof,\n375 historical reference members and authoritative h terminals are archived.\nEvery file in each enumerated root keeps full original bytes and mode.\nCaptured Owner archive/decompressed-byte counters count actual saved payloads.\nevery_native_frame_has_both_Owner_endpoints remains false; no missing Owner\nobservations, endpoint-derived payload bytes or fresh Torch collection is\ninferred. No numerical, Owner, original-error or case predicate is removed.\n\nUse python3 -I -S -B restore.py --package . --output /fresh/path to restore\nand reread all complete files and modes from the Git-downloaded parts.\nRestoration executes no native, Torch or numerical gate. External absolute\nsource and build-lineage paths remain unchanged. This archive does not claim\nportable replay, all35, default, registry, other CPU or full PyTorch completion.\n'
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
verification=dict(schema='heptatorch.unified-l9.complete-physical-half276-git-restore-verification.v1',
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
mapping=dict(schema='heptatorch.unified-l9.complete-physical-half276-publication.v1',
    status=verification['status'],files=rows,verification=verification,
    complete_transient_git_api_failures=api_failures,
    source_sha256=SOURCE,native_sha256=IMAGE,git_ref_modified=False)
map_raw=js(mapping);save(ROOT/'publication-map.json',map_raw)
map_row=publish(ROOT/'publication-map.json',downloaded/'publication-map.json')
print(json.dumps(dict(event='COMPLETE_PUBLICATION_MAP',status=mapping['status'],map=map_row,
    git_files=len(rows),complete_original_files=len(entries),complete_original_bytes=manifest['complete_bytes'])),flush=True)
