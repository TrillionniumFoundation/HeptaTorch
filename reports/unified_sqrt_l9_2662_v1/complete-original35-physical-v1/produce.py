"""Archive every actual original35 record and preserve the earlier complete failed run."""
import base64, hashlib, importlib.util, json, lzma, os, shutil, stat, subprocess, sys, tarfile, time
from pathlib import Path

ROOT=Path('/data/heptatorch-26f138-unified-sqrt-l9-2662-original35-physical-publication-v1')
IMAGE_ROOT=Path('/data/heptatorch-26f138-unified-sqrt-l9-2662-candidate01')
FAILED=Path('/data/heptatorch-26f138-unified-sqrt-l9-2662-original35-qualification-v1')
NATIVE=Path('/data/heptatorch-26f138-unified-sqrt-l9-2662-original35-qualification-v2')
PURE=Path('/data/heptatorch-26f138-unified-sqrt-l9-2662-original35-pure-v2')
NEGATIVE=Path('/data/heptatorch-26f138-unified-sqrt-l9-2662-original35-negative-v2')
SOURCE='7297311e3b25100760c316b68fc5a7d5d0247bb0157f2239eac9ab0885165853'
IMAGE='631187656ed6e9cc1e592199cb1d3bfbb1020912a57a74de3919b4b92809d5de'
PREFIX='reports/unified_sqrt_l9_2662_v1/complete-original35-physical-v1'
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
for gate in ('failed_native_v2','native_v3','pure_v2','negative_v2'):
    value=payload['outer'][gate];terminal=value['status']
    assert terminal['state']==('failed' if gate=='failed_native_v2' else 'succeeded')
    assert terminal['exit_code']==(1 if gate=='failed_native_v2' else 0)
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
        if name=='stderr' and gate!='failed_native_v2':assert raw==b''
        save(observed_root/(gate+'-'+name+'.bin'),raw)
    save(observed_root/(gate+'-terminal.json'),js(terminal))
    save(observed_root/(gate+'-h-reads.json'),js(value['reads']))

old=json.loads((FAILED/'report.json').read_bytes())
assert old['status']=='FAIL' and old['cases']==old['frames']==0 and old['failures']
oldstage=json.loads((FAILED/'native-stage.json').read_bytes())
assert oldstage['status']=='FAIL' and oldstage['error']['message']=='isolated complete readback with every original assertion'
assert not (FAILED/'observer').exists() and not (FAILED/'original-report.json').exists()
native=json.loads((NATIVE/'report.json').read_bytes())
assert native['schema']=='heptatorch.current-runtime.original35.v1' and native['status']=='PASS'
assert native['source_sha256']==SOURCE and native['native_sha256']==IMAGE
assert native['cases']==35 and native['frames']==6344 and native['compared_values']==2590274
assert native['oracle_provenance_checks']==11 and native['preserved_explicit_state_version_differences']==283
assert native['positive_controls']==4 and native['negative_controls']==18
assert native['native_executed'] is True and native['Torch_executed'] is True and native['all_inputs_unchanged'] is True
assert native['failures']==[] and native['full_pytorch_rewrite_complete'] is False
pure=json.loads((PURE/'report.json').read_bytes())
assert pure['schema']=='heptatorch.unified2662.current35.complete-recorded-journal-replay.v2'
assert pure['status']=='PASS_COMPLETE_UNIFIED2662_CURRENT35_RECORDED_OWNER_AND_WIRE_REPLAY'
assert pure['cases']==35 and pure['counts']['frames']==6344 and pure['counts']['endpoint_checks']==12688
assert pure['source_sha256']==SOURCE and pure['native_sha256']==IMAGE and pure['failures']==[]
assert pure['native_executed'] is False and pure['Torch_executed'] is False and pure['process_launch_attempts']==[]
assert pure['all_complete_inputs_unchanged'] is True and pure['all_original_records_unchanged'] is True
assert pure['complete_original_snapshot_and_transition_predicates_executed'] is True
assert pure['every_original_wire_byte_reserialized_and_hash_joined'] is True
assert pure['complete_recorded_84_word_structures_replayed'] is True
assert pure['whole_unrecorded_heap_bytes_reconstructed'] is False
assert pure['actual_isolated_child_qualification']['status']=='PASS_ACTUAL_ISOLATED_CHILD_AND_LIVE_NATIVE_INPUT_JOIN'
assert pure['actual_isolated_child_qualification']['actual_flags']==dict(isolated=1,no_site=1,dont_write_bytecode=1,optimize=0)
assert pure['complete_build_before']==pure['complete_build_after']
assert pure['replay_source_derivation']['complete_native_gate_files']==17
negative=json.loads((NEGATIVE/'report.json').read_bytes())
assert negative['schema']=='heptatorch.unified2662.current35.journal-integrity-controls.v2'
assert negative['status']=='PASS_CHANGED_CURRENT35_RECORDED_OWNER_AND_FRAME_CENSUS_REJECTED' and negative['failures']==[]
assert negative['source_sha256']==SOURCE and negative['native_sha256']==IMAGE
assert negative['whole_private_copies']==2 and negative['all_complete_inputs_unchanged'] is True
assert negative['native_executed'] is False and negative['Torch_executed'] is False
assert negative['original_Owner_predicates_modified'] is False
assert negative['complete_original_census']==pure['original_census']
assert [r['control'] for r in negative['controls']]==['changed-live-node-reference','removed-final-frame']
for row in negative['controls']:
    assert row['exit_code']==1 and row['expected_error'] in row['actual_error']['message']
    assert row['original_untouched'] is True and row['private_unchanged_during_rejection'] is True
    assert row['stderr']['bytes']==0
qualification=dict(current35=dict(status='PASS_ACTUAL_NATIVE_ORIGINAL35_COMPLETE_PURE_AND_TWO_PRIVATE_CONTROLS',
    cases=35,frames=6344,compared_values=2590274,oracle_provenance_checks=11,
    original_positive_controls=4,original_negative_controls=18,explicit_absolute_Version_differences=283,
    pure_counts=pure['counts'],additional_whole_private_integrity_controls=2,
    actual_isolated_build_child=pure['actual_isolated_child_qualification'],
    native_report=identity(NATIVE/'report.json'),pure_report=identity(PURE/'report.json'),
    negative_report=identity(NEGATIVE/'report.json'),prior_failed_native_report=identity(FAILED/'report.json'),
    original_recorded_Owner_endpoints_are_not_full_heap_payload_bytes=True))
del old,oldstage,native,pure,negative
for name in ('original35-successor-v1-failed-source-preservation.json.gz',
             'original35-native-v2-isolation-failure-preservation-v3.json.gz'):
    path=IMAGE_ROOT/name;row=identity(path);raw=path.read_bytes()
    assert pin(raw)=={key:row[key] for key in ('bytes','sha256')}
    save(observed_root/name,raw);os.chmod(observed_root/name,row['mode'])
roots={'failed-live-native-v2':FAILED,'qualified-native-v3':NATIVE,'qualified-pure-v2':PURE,
    'qualified-integrity-controls-v2':NEGATIVE,'authoritative-outer-process':observed_root,
    'complete-current-native-source17':IMAGE_ROOT/'source/tests/unified_sqrt_l9_original35_successor_v3',
    'complete-current-pure-source7':IMAGE_ROOT/'source/tests/unified_sqrt_l9_original35_replay_v2',
    'preserved-failed-native-source16':IMAGE_ROOT/'source/tests/unified_sqrt_l9_original35_successor_v2',
    'preserved-unexecuted-pure-source7':IMAGE_ROOT/'source/tests/unified_sqrt_l9_original35_replay_v1'}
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

manifest=dict(schema='heptatorch.unified-l9.complete-physical-current35-archive.v1',
    source_sha256=SOURCE,native_sha256=IMAGE,profile='explicit Intel L9; no CPU auto-dispatch',
    complete_files=len(entries),complete_bytes=sum(x['bytes'] for x in entries.values()),files=entries,
    archive=archive_pin,parts=parts,qualification=qualification,
    complete_recorded_84_word_Owner_journals_and_all_wire_frames_included=True,
    whole_unrecorded_heap_payloads_reconstructed=False,
    both_whole_private_corruption_copies_included=True,
    all_failed_attempts_preserved=True,all_source_and_reference_path_dependencies_in_reports_unchanged=True,
    private_Torch_install_not_included=True,portable_reexecution_claimed=False,
    all35_group_qualification_claimed=False,full_pytorch_rewrite_complete=False)
manifest_raw=js(manifest);save(package/'manifest.json',manifest_raw)
restore=payload['restore_template'].replace('__MANIFEST_SHA__',pin(manifest_raw)['sha256'])
compile(restore,'restore.py','exec');save(package/'restore.py',restore.encode())
save(package/'produce.py',payload['producer_source'].encode())
readme="""# Complete recorded common2662 original35 evidence

This archive retains every physical file in the actual common2662 original35
native run, full independent recorded-journal replay, and both complete private
copies used for semantic integrity controls. Every raw wire frame, recorded
84-word Owner structure, source-only isolated-child stream and process receipt,
source file and original report is included without trimming. The earlier
native0-case isolation failure remains a separate complete failed tree. Both
earlier source/native failure-preservation archives are included unchanged.

Actual native35 retains6344 frames,2590274 comparisons,11 actual Torch provenance
checks,283 explicit absolute Version differences,4 positive and18 negative
original controls. The pure reader replays6344 frames and12688 recorded Owner
endpoints using unchanged original Owner/transition/wire bodies. It rechecks
the original strict report and the complete17-to-original11 native source
inverse and all20 build stages before and after. It also joins every actual
isolated build-admission child input, full argv, real flags, report and streams.

Two new whole private copies alter a live reference count with coherent digest
links, or remove the final journal frame while retaining every wire frame.
The actual full reader must reject each at its original named predicate. All
original recorded files remain byte and mode identical. Earlier FAIL results
are never rewritten or counted as new successful execution.

These journals contain recorded84-word node structures and whole-Owner digests;
they did not save every heap payload byte. Recorded endpoint lengths do not
mean that unrecorded heap payloads were reconstructed. The pure reader does
not repeat Torch arithmetic. Original graph-retention OPEN is preserved.

Use python3 -I -S -B restore.py --package . --output /fresh/path to restore
every original file and mode, rereading each twice. It executes no native or
Torch code and does not replay numerical qualification. Original absolute
dependency paths remain. The private Torch installation and external source
dependencies are not bundled. No portable replay, all35-group, default,
registry, AMD or full PyTorch claim is made. The fixed source/ELF identity and
actual finite qualification are recorded in the manifest and original reports.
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
verification=dict(schema='heptatorch.unified-l9.complete-physical-current35-git-restore-verification.v1',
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
mapping=dict(schema='heptatorch.unified-l9.complete-physical-current35-publication.v1',
    status=verification['status'],files=rows,verification=verification,
    complete_transient_git_api_failures=api_failures,
    source_sha256=SOURCE,native_sha256=IMAGE,git_ref_modified=False)
map_raw=js(mapping);save(ROOT/'publication-map.json',map_raw)
map_row=publish(ROOT/'publication-map.json',downloaded/'publication-map.json')
print(json.dumps(dict(event='COMPLETE_PUBLICATION_MAP',status=mapping['status'],map=map_row,
    git_files=len(rows),complete_original_files=len(entries),complete_original_bytes=manifest['complete_bytes'])),flush=True)
