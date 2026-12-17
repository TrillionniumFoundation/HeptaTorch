"""Archive the entire actual original76 common2662 native/strict records and saved full Owner payloads."""
import base64, hashlib, importlib.util, json, lzma, os, shutil, stat, subprocess, sys, tarfile, time
from pathlib import Path

ROOT=Path('/data/heptatorch-26f138-unified-sqrt-l9-2662-original76-physical-publication-v1')
IMAGE_ROOT=Path('/data/heptatorch-26f138-unified-sqrt-l9-2662-candidate01')
NATIVE=Path('/data/heptatorch-26f138-unified-sqrt-l9-2662-original76-qualification-v1')
SOURCE='7297311e3b25100760c316b68fc5a7d5d0247bb0157f2239eac9ab0885165853'
IMAGE='631187656ed6e9cc1e592199cb1d3bfbb1020912a57a74de3919b4b92809d5de'
PREFIX='reports/unified_sqrt_l9_2662_v1/complete-original76-physical-v1'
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
for gate in ('source_preflight','native_and_strict'):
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
strict=json.loads((NATIVE/'strict/report.json').read_bytes());actual=json.loads((NATIVE/'native/report.json').read_bytes())
assert report['schema']=='heptatorch.unified2662.original76.supervised.v1'
assert report['status']=='PASS_SUPERVISED_ORIGINAL76_EXPLICIT_GRADFN_AND_FULL_RETAINED_RAW_CUSTODY'
assert report['source_sha256']==SOURCE and report['native_sha256']==IMAGE
assert report['cases']==76 and report['frames']==82503 and report['assertions']==481580
assert report['failures']==[] and report['changed_inputs']==[] and report['full_pytorch_rewrite_complete'] is False
for name in ('native','strict'):
 p=report['executions'][name]
 assert p['started'] and p['exit_code']==0 and p['stdout_EOF'] and p['stderr_EOF'] and p['stderr_bytes']==0
 assert p['argv'][1:4]==['-I','-S','-B']
 assert not p['forced_cleanup'] and not p.get('error') and not p.get('execution_error') and not p.get('timed_out')
 assert not p['cleanup_errors'] and not p['running_descendants_after_cleanup'] and not p['terminated_process_groups']
 for channel in ('stdout','stderr'):
  raw=(NATIVE/(name+'-execution')/('runner.'+channel)).read_bytes()
  assert len(raw)==p[channel+'_bytes'] and pin(raw)['sha256']==p[channel+'_sha256']
expected=dict(assertions=481580,cases=76,exact_words=66165,frame_refusals=3067,frames=82503,
 full_rng_bytes=11295104,input_copies=449,native_sessions=76,owner_blob_bytes=1779888720,
 owner_blobs=2589,owner_records=5193,partial_backward_responses=4,reference_events=987,
 request_bytes=9643992,response_bytes=19762700,response_records=79436,rollback_bytes=2143906608)
assert strict['status']=='PASS_COMPLETE_ORIGINAL76_EXPLICIT_GRADFN_RESULT_AND_RAW_CUSTODY' and strict['changed_inputs']==[]
assert strict['counts']==expected and strict['source_sha256']==SOURCE and strict['native_sha256']==IMAGE
assert strict['original_numeric_and_Owner_predicates_executed_unchanged'] is True
assert strict['full_raw_frame_parser_executed'] is True and strict['all_retained_Owner_bytes_read'] is True
assert strict['independent_full_Owner_semantic_replay'] is False and strict['live_reference_executed_here'] is False
assert actual['status']=='PASS' and actual['cases']==actual['passed_cases']==76 and actual['failed_cases']==0
assert actual['source_sha256']==SOURCE and actual['native_sha256']==IMAGE and actual['functions']==2662 and actual['native_units']==51
assert actual['native_executed'] is True and actual['torch_executed'] is False and actual['all_inputs_unchanged'] is True
assert [(x['name'],x['expected_cases']) for x in actual['native_suites']]==[('view26',26),('scalar32',32),('view14',14),('input4',4)]
assert all(x['status']=='PASS' and x['qualified'] and x['exit_code']==0 and x['stdout_EOF'] and x['stderr_EOF'] for x in actual['native_suites'])
qualification=dict(original76=dict(status=report['status'],counts=expected,
 complete_original_native_predicates_executed=True,all_retained_Owner_payload_bytes_read=True,
 independent_full_Owner_semantic_replay=False,fresh_Torch_executed=False,
 historical_actual_references_byte_identical=True,report=identity(NATIVE/'report.json'),
 original_native_report=identity(NATIVE/'native/report.json'),strict_report=identity(NATIVE/'strict/report.json')))
p=IMAGE_ROOT/'original76-source-publication-map-v1.json';row=identity(p)
save(observed_root/p.name,p.read_bytes());os.chmod(observed_root/p.name,row['mode'])
roots={'whole-qualified-native-and-strict':NATIVE,
 'whole-current-source16':IMAGE_ROOT/'source/tests/unified_sqrt_l9_original76_v1',
 'whole-source-preflight-and-original-inputs':IMAGE_ROOT/'original76-source-preflight-v1',
 'authoritative-outer-process':observed_root}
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
assert 0<len(parts)<=64


manifest=dict(schema='heptatorch.unified-l9.complete-physical-original76-archive.v1',
 source_sha256=SOURCE,native_sha256=IMAGE,profile='explicit Intel L9; no CPU auto-dispatch',
 complete_files=len(entries),complete_bytes=sum(x['bytes'] for x in entries.values()),files=entries,
 archive=archive_pin,parts=parts,qualification=qualification,
 all_actual_native_strict_and_saved_Owner_payload_files_included=True,
 independent_full_Owner_semantic_replay=False,fresh_Torch_executed=False,
 all_original_source_and_reference_files_in_each_enumerated_root_included=True,
 all_source_and_reference_path_dependencies_in_reports_unchanged=True,portable_reexecution_claimed=False,
 all35_group_qualification_claimed=False,full_pytorch_rewrite_complete=False)
manifest_raw=js(manifest);save(package/'manifest.json',manifest_raw)
restore=payload['restore_template'].replace('__MANIFEST_SHA__',pin(manifest_raw)['sha256'])
compile(restore,'restore.py','exec');save(package/'restore.py',restore.encode())
save(package/'produce.py',payload['producer_source'].encode())
readme="""# Complete actual original76 common2662 evidence

Every physical file in the actual native76 and strict readback tree is archived,
including all wire streams, every saved full Owner payload, all case outputs,
historical reference/probe inputs, frozen recipes, copied source/ELF/51 units,
complete full20 proofs and process streams. Full16-source successor, original10
source basis, all preflight files and authoritative outer terminals are retained.
Every file keeps its original bytes and mode; no enumerated member is omitted.

All view26/scalar32/view14/input4 cases passed:76 native sessions,82503 frames
and481580 original assertions. Strict readback checks9643992 request bytes,
19762700 response bytes and5193 Owner records. The2589 physically saved full
Owner blobs decompress to1779888720 bytes. These are actual saved payloads,
not inferred endpoint lengths. Exact-word,RNG and rollback counters retain
their original definitions and do not imply additional distinct payloads.

Original numerical and Owner predicates ran in the native cases. Strict
readback parses all saved frames and reads all retained Owner bytes. Its
independent_full_Owner_semantic_replay field remains false. Historical actual
Torch references are used without a fresh collector or an older native PASS.
The existing explicit grad_fn mode1 adapter and its full source inverse remain.

Use python3 -I -S -B restore.py --package . --output /fresh/path to restore and
reread all bytes and modes. Restoration executes no native/Torch code and does
not repeat numerical qualification. External absolute build-lineage paths stay
unchanged. Portable replay,all35,default,registry,other-CPU and full PyTorch
completion are not claimed.
"""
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
verification=dict(schema='heptatorch.unified-l9.complete-physical-original76-git-restore-verification.v1',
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
mapping=dict(schema='heptatorch.unified-l9.complete-physical-original76-publication.v1',
    status=verification['status'],files=rows,verification=verification,
    complete_transient_git_api_failures=api_failures,
    source_sha256=SOURCE,native_sha256=IMAGE,git_ref_modified=False)
map_raw=js(mapping);save(ROOT/'publication-map.json',map_raw)
map_row=publish(ROOT/'publication-map.json',downloaded/'publication-map.json')
print(json.dumps(dict(event='COMPLETE_PUBLICATION_MAP',status=mapping['status'],map=map_row,
    git_files=len(rows),complete_original_files=len(entries),complete_original_bytes=manifest['complete_bytes'])),flush=True)
