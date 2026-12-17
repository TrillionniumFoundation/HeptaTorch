"""Preserve the complete actual Half47 v4 detach failure without reclassification."""
import base64, hashlib, importlib.util, json, lzma, os, shutil, stat, subprocess, sys, tarfile, time
from pathlib import Path

ROOT=Path('/data/heptatorch-26f138-unified-sqrt-l9-2662-half47-v4-preserved-failure-physical-publication-v1')
IMAGE_ROOT=Path('/data/heptatorch-26f138-unified-sqrt-l9-2662-candidate01')
NATIVE=Path('/data/heptatorch-26f138-unified-sqrt-l9-2662-half47-qualification-v4')
SOURCE='7297311e3b25100760c316b68fc5a7d5d0247bb0157f2239eac9ab0885165853'
IMAGE='631187656ed6e9cc1e592199cb1d3bfbb1020912a57a74de3919b4b92809d5de'
PREFIX='reports/unified_sqrt_l9_2662_v1/complete-half47-v4-preserved-failure-physical-v1'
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
for gate in sorted(payload['outer']):
    value=payload['outer'][gate];terminal=value['status']
    expected={'source_v4':('succeeded',0),'native_and_pure_v4':('failed',1)}
    assert (terminal['state'],terminal['exit_code'])==expected[gate]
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
actual=json.loads((NATIVE/'native/report.json').read_bytes());pure=json.loads((NATIVE/'pure/report.json').read_bytes())
assert report['status']=='OPEN_ORIGINAL_HALF47_WITH_UNCHANGED_ASSERTIONS'
assert report['source_sha256']==SOURCE and report['native_sha256']==IMAGE
assert report['full_original_population_attempted'] and not report['original_complete_pure_passed']
assert actual['status']=='FAIL' and actual['native_children']==47 and actual['frames']==2967
assert actual['source_sha256']==SOURCE and actual['native_sha256']==IMAGE and actual['native_executed'] is True
assert len(actual['failures'])==1 and actual['failures'][0]['group']=='entry_groups'
assert actual['failures'][0]['error']['type']=='AssertionError'
assert "unsupported-half5-detach/actual-frame-status" in actual['failures'][0]['error']['message']
assert "'actual': 0, 'expected': 7" in actual['failures'][0]['error']['message']
assert pin((NATIVE/'native/report.json').read_bytes())==dict(bytes=9521497,sha256='57af66df957dc4eff7212a1bd7a26be724b6261064b14c59f2de2ecfe00d8fa5')
assert pure['status']=='OPEN_UNCHANGED_ORIGINAL_HALF47_PURE_GATE' and not pure['original_complete_owner_and_numerical_replay_passed']
assert pure['complete_original_files']==954 and pure['complete_original_bytes']==63362439
assert pure['all_existing_original_raw_files_read_in_full'] and pure['all_complete_original_inputs_unchanged']
for label,directory,key in (('native',NATIVE/'execution','native_process'),('pure',NATIVE/'pure-execution','pure_process')):
 receipt=json.loads((directory/'runner.json').read_bytes())
 assert receipt==report[key] and receipt['exit_code']==1 and receipt['stdout_EOF'] and receipt['stderr_EOF']
 assert receipt['argv'][1:4]==['-I','-S','-B'] and receipt['stderr_bytes']==0
 assert not receipt['forced_cleanup'] and not receipt['cleanup_errors'] and not receipt['running_descendants_after_cleanup']
 assert not any(receipt.get(k) for k in ('terminated_process_groups','timed_out','error','execution_error'))
 for channel in ('stdout','stderr'):
  raw=(directory/('runner.'+channel)).read_bytes()
  assert pin(raw)==dict(bytes=receipt[channel+'_bytes'],sha256=receipt[channel+'_sha256'])
qualification=dict(status='PRESERVED_ACTUAL_V4_FAILURE_NOT_RUNTIME_PASS',
 native_status='FAIL',outer_exit_code=1,actual_native_children=47,actual_frames=2967,
 original_group_populations=report['complete_original_populations'],
 actual_entry_requests_before_failure=len(actual['entry_groups'][0]['operations']),
 all239_original_entry_requests_executed=False,failures=actual['failures'],
 original_native_report=identity(NATIVE/'native/report.json'),original_outer_report=identity(NATIVE/'report.json'),
 original_pure_report=identity(NATIVE/'pure/report.json'),pure_status=pure['status'],
 original_pure_complete_files_read=954,original_pure_complete_file_bytes=63362439,
 complete_numerical_Owner_pure_replay_passed=False,native_results_reclassified=False,
 historical_reference_receipt_limits_unchanged=True,independent_full_Owner_semantic_replay=False,
 earlier_v1_v2_v3_failures_preserved_in_separate_published_packets=True,
 new_detach_and_data_successors_not_inferred_from_this_failure=True)
p=IMAGE_ROOT/'half47-source-publication-map-v4-sqrt2.json'
row=identity(p);save(observed_root/p.name,p.read_bytes());os.chmod(observed_root/p.name,row['mode'])
roots={'whole-v4-native-and-pure-failure':NATIVE,
 'whole-frozen-v4-source':IMAGE_ROOT/'source/tests/unified_sqrt_l9_half47_v4',
 'whole-source-preflight-v4':IMAGE_ROOT/'half47-source-preflight-v4',
 'whole-v4-actual-controller':Path('/data/heptatorch-26f138-half47-actual-controller-v4'),
 'whole-v4-controller-execution':Path('/data/heptatorch-26f138-half47-controller-execution-v4'),
 'whole-original146-source-and134-reference':Path('/data/heptatorch-26f138-half47-original-inputs-v1'),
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
assert shutil.disk_usage(ROOT).free > 5*sum(x['bytes'] for x in entries.values()) + 512*1024*1024, 'complete archive plus restore free space'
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


manifest=dict(schema='heptatorch.unified-l9.complete-physical-half47-v4-preserved-failure-archive.v1',
 source_sha256=SOURCE,native_sha256=IMAGE,profile='explicit Intel L9; no CPU auto-dispatch',
 complete_files=len(entries),complete_bytes=sum(x['bytes'] for x in entries.values()),files=entries,
 archive=archive_pin,parts=parts,qualification=qualification,
 all_actual_failure_records_raw_frames_and_retained_Owner_payload_files_included=True,
 independent_full_Owner_semantic_replay=False,fresh_Torch_executed=False,
 all_original_source_and_reference_files_in_each_enumerated_root_included=True,
 all_source_and_reference_path_dependencies_in_reports_unchanged=True,portable_reexecution_claimed=False,
 all35_group_qualification_claimed=False,full_pytorch_rewrite_complete=False)
manifest_raw=js(manifest);save(package/'manifest.json',manifest_raw)
restore=payload['restore_template'].replace('__MANIFEST_SHA__',pin(manifest_raw)['sha256'])
compile(restore,'restore.py','exec');save(package/'restore.py',restore.encode())
save(package/'produce.py',payload['producer_source'].encode())
readme="""# Complete actual Half47 v4 failure on common2662

This packet preserves every actual v4 native/pure file, both real isolated CLI
processes, the unchanged source/preflight, the full controller and its records,
all original146 source and134 historical reference members, and authoritative
source and whole-run terminals with their entire stdout/stderr streams.

All47 native children were attempted. The26 numerical groups,16 boundary cases
and4 resource cases completed. The original entry recipe stopped at the real
unsupported-half5-detach assertion: actual0 versus historical expected7.
The Half5 sqrt successor passed before that point; this is not evidence that
all239 controls or both sqrt slots completed. The2967 actual frames and every
retained complete Owner payload are preserved with original modes.

The independent pure attempt read954 original files/63362439 bytes, then
rejected the original FAIL status. Complete numerical/Owner replay remains
unpassed. The later explicit alias successor needs a separate actual fixed
Torch reference and separate native/pure execution. This packet changes no
expectation and reclassifies no failure. Historical reference terminal/argv
limits remain explicit; endpoint lengths are not full heap payload counts.

Git restore checks all bytes and modes without invoking native,Torch or a
numerical replay. It is preservation evidence, not a runtime qualification.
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
verification=dict(schema='heptatorch.unified-l9.complete-physical-half47-v4-preserved-failure-git-restore-verification.v1',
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
mapping=dict(schema='heptatorch.unified-l9.complete-physical-half47-v4-preserved-failure-publication.v1',
    status=verification['status'],files=rows,verification=verification,
    complete_transient_git_api_failures=api_failures,
    source_sha256=SOURCE,native_sha256=IMAGE,git_ref_modified=False)
map_raw=js(mapping);save(ROOT/'publication-map.json',map_raw)
map_row=publish(ROOT/'publication-map.json',downloaded/'publication-map.json')
print(json.dumps(dict(event='COMPLETE_PUBLICATION_MAP',status=mapping['status'],map=map_row,
    git_files=len(rows),complete_original_files=len(entries),complete_original_bytes=manifest['complete_bytes'])),flush=True)
