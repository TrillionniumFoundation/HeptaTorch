"""Archive the entire actual base270 and Live32 common2662 gates and all historical physical input files."""
import base64, hashlib, importlib.util, json, lzma, os, shutil, stat, subprocess, sys, tarfile, time
from pathlib import Path

ROOT=Path('/data/heptatorch-26f138-unified-sqrt-l9-2662-base270-live32-physical-publication-v1')
IMAGE_ROOT=Path('/data/heptatorch-26f138-unified-sqrt-l9-2662-candidate01')
BASE=Path('/data/heptatorch-26f138-unified-sqrt-l9-2662-base270-qualification-v1')
LIVE=Path('/data/heptatorch-26f138-unified-sqrt-l9-2662-live32-qualification-v1')
HISTORY=Path('/data/heptatorch-26f138-live32-common2662-history-v1')
LIVE_REPO=Path('/data/heptatorch-26f138-live32-common2662-source-v1/repository')
SOURCE='7297311e3b25100760c316b68fc5a7d5d0247bb0157f2239eac9ab0885165853'
IMAGE='631187656ed6e9cc1e592199cb1d3bfbb1020912a57a74de3919b4b92809d5de'
PREFIX='reports/unified_sqrt_l9_2662_v1/complete-base270-live32-physical-v1'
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
for gate in ('base270_source','base270_native','live32_source','live32_native'):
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

base=json.loads((BASE/'report.json').read_bytes())
assert base['schema']=='heptatorch.unified2662.original270.supervised.v1'
assert base['status']=='PASS_SUPERVISED_ORIGINAL270_AND_COMPLETE_REFERENCE_CUSTODY'
assert base['source_sha256']==SOURCE and base['native_sha256']==IMAGE
assert base['cases']==270 and base['frames']==284 and base['native_sessions']==270
assert base['refusal_pairs']==14 and base['oracle_provenance_checks']==11
assert base['failures']==[] and base['changed_inputs']==[] and base['full_pytorch_rewrite_complete'] is False
assert base['reference_before']==base['reference_after']
assert base['reference_before']['installation_files']==17482 and base['reference_before']['wheel_members']==12567
assert base['reference_before']['all_other_private_files_single_link'] is True
assert base['reference_before']['exact_preserved_wheel_aliases']['alias_count']==4
strict=json.loads((BASE/'strict/report.json').read_bytes())
assert strict['status']=='PASS_COMPLETE_ORIGINAL270_REPORT_AND_TRANSPORT_READER' and strict['changed_inputs']==[]
for name in ('native','strict','reference-before','reference-after'):
 p=base['executions'][name]
 assert p['started'] and p['exit_code']==0 and p['stdout_EOF'] and p['stderr_EOF'] and p['stderr_bytes']==0
 assert not p['forced_cleanup'] and not p.get('error') and not p.get('execution_error') and not p.get('timed_out')
 assert not p['cleanup_errors'] and not p['running_descendants_after_cleanup'] and not p['terminated_process_groups']
native_original=json.loads((BASE/'native/report.before-current-binding.json').read_bytes())
assert native_original['status']=='PASS_CURRENT701_ORIGINAL270' and native_original['compared_values']==13076
live=json.loads((LIVE/'report.json').read_bytes())
assert live['schema']=='heptatorch.live32.unified2662-complete-historical-replay.v1'
assert live['status']=='PASS_FRESH_NATIVE2662_FULL_LIVE32_HISTORICAL_GOLDEN' and live['error'] is None
assert live['source_sha256']==SOURCE and live['native_sha256']==IMAGE
assert live['fresh_native_execution'] is True and live['fresh_Torch_execution'] is False
assert live['historical_Torch_compared_golden'] is True and live['historical_native_qualification_transferred'] is False
assert live['request_or_response_translation'] is False and live['full_pytorch_rewrite_complete'] is False
expected=dict(native_children=32,frames=2132,historical_full_owner_checks=4264,current_full_owner_checks=4264,
 exact_binary32_words_in_reproduced_historical_golden=17455,serialized_state_bytes_in_reproduced_historical_golden=1137600,
 absolute_version_comparisons_in_reproduced_historical_golden=238,gradient_presence_comparisons_in_reproduced_historical_golden=166,
 entire_relative_offset_owner_bytes_equal=2958269568,original_partial_backward_prefixes=4,original_uniform_refusals=1)
assert live['counts']==expected and len(live['children'])==32
assert live['complete_historical_input_before']==live['complete_historical_input_after']
assert (LIVE/'complete-build-before.json').read_bytes()==(LIVE/'complete-build-after.json').read_bytes()
assert live['complete_original_request_response_streams_reproduced'] is True
assert live['all_original84Q_and_eight_table_predicates_retained'] is True
assert live['all_current_relative_offset_owner_raw_bytes_identical_to_historical'] is True
assert live['old_absolute_build_and_Torch_binary_inputs_rechecked'] is False
qualification=dict(base270=dict(status=base['status'],cases=270,frames=284,native_sessions=270,compared_values=13076,
 refusal_pairs=14,oracle_provenance_checks=11,native_and_Torch_executed=True,
 complete_original_report_and_transport_reader=True,complete_private17482_and_officialZIP12567_before_after=True,
 exact_existing_wheel_aliases=4,whole_other_private_single_link_predicates_preserved=True,
 report=identity(BASE/'report.json'),strict=identity(BASE/'strict/report.json')),
 live32=dict(status=live['status'],counts=expected,actual_native_children=32,
 current_native_executed=True,fresh_Torch_executed=False,complete_historical_original_files=21806,
 historical_report_and_all_reference_files_restored_and_rechecked=True,all_original_Owner_raw_bytes_equal=True,
 native_report=identity(LIVE/'report.json'),all20_before_after_unchanged=True))
for name in ('base270-source-preflight-v1.json','base270-source-publication-map-v1.json',
             'live32-source-preflight-v1.json','live32-source-publication-map-v1.json'):
 path=IMAGE_ROOT/name;row=identity(path);save(observed_root/name,path.read_bytes());os.chmod(observed_root/name,row['mode'])
roots={'qualified-base270':BASE,'qualified-live32':LIVE,'whole-original-live32-history21806':HISTORY,
 'whole-live32-source-repository':LIVE_REPO,'authoritative-outer-process':observed_root,
 'complete-base270-source14':IMAGE_ROOT/'source/tests/unified_sqrt_l9_base270_v1',
 'complete-live32-source9':IMAGE_ROOT/'source/tests/unified_sqrt_l9_live32_v1'}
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

manifest=dict(schema='heptatorch.unified-l9.complete-physical-base270-live32-archive.v1',
 source_sha256=SOURCE,native_sha256=IMAGE,profile='explicit Intel L9; no CPU auto-dispatch',
 complete_files=len(entries),complete_bytes=sum(x['bytes'] for x in entries.values()),files=entries,
 archive=archive_pin,parts=parts,qualification=qualification,
 entire_current_live32_raw_Owner_and_wire_captures_included=True,
 whole_historical21806_files_and_all_actual_base270_native_reference_raw_streams_included=True,
 all_source_and_reference_path_dependencies_in_reports_unchanged=True,
 private_Torch_install_not_included=True,portable_reexecution_claimed=False,
 all35_group_qualification_claimed=False,full_pytorch_rewrite_complete=False)
manifest_raw=js(manifest);save(package/'manifest.json',manifest_raw)
restore=payload['restore_template'].replace('__MANIFEST_SHA__',pin(manifest_raw)['sha256'])
compile(restore,'restore.py','exec');save(package/'restore.py',restore.encode())
save(package/'produce.py',payload['producer_source'].encode())
readme='# Complete actual common2662 base270 and Live32 evidence\n\nEvery physical output of the actual base270 and Live32 gates is included with\nall original file bytes and modes, complete stdout/stderr, authoritative outer\nterminal receipts, whole executed sources, source inverses and build proofs.\nThe entire restored original21806-file Live32 reference tree and its complete\nsource repository/archive/manifest are included. The archive omits no physical\nmember from these explicitly enumerated roots.\n\nBase270 executes270 real native/Torch cases,284 frames,13076 value comparisons,\n14 same-process refusal pairs and11 original provenance checks. The unchanged\ncomplete original report/transport reader passes. Two actual -I -S -B children\neach perform the full20 build admission. Complete17482 private files and12567\nofficial ZIP members are checked before/after, with the exact four existing\nwheel aliases explicitly admitted and every other single-link predicate kept.\nThe original base270 README is retained byte for byte as historical source;\nits2019 labels are not current image identity. The new admission selects2662,\n51 cold units and160 products per build with all20 source inverses.\n\nLive32 starts32 new native children on the same2662 image, replays2132 exact\nframes, validates4264 historical and4264 current complete Owner snapshots,\nand compares2958269568 complete relative-offset Owner bytes exactly. It retains\n17455 original binary32 words,1137600 serialized state bytes,238 absolute\nVersions,166 gradient-presence checks,4 partial-backward prefixes and1 uniform\nrefusal. Every wire request/response is retained unmodified. All20 build proofs\nand all21806 historical input files are rechecked before/after the fresh run.\nThis gate uses complete retained historical actual Torch golden observations;\nit does not claim fresh Torch execution or a surviving old external binary.\n\nRun python3 -I -S -B restore.py --package . --output /fresh/path to restore and\nreread every archived file and original mode. Restoration executes no native\nor Torch code and does not repeat numerical qualification. The external fixed\nbuild lineage and private Torch installation remain original absolute paths;\nthey are not bundled or rewritten. No portable replay, all35-group, default,\nregistry, AMD or full PyTorch claim is made.\n'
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
verification=dict(schema='heptatorch.unified-l9.complete-physical-base270-live32-git-restore-verification.v1',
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
mapping=dict(schema='heptatorch.unified-l9.complete-physical-base270-live32-publication.v1',
    status=verification['status'],files=rows,verification=verification,
    complete_transient_git_api_failures=api_failures,
    source_sha256=SOURCE,native_sha256=IMAGE,git_ref_modified=False)
map_raw=js(mapping);save(ROOT/'publication-map.json',map_raw)
map_row=publish(ROOT/'publication-map.json',downloaded/'publication-map.json')
print(json.dumps(dict(event='COMPLETE_PUBLICATION_MAP',status=mapping['status'],map=map_row,
    git_files=len(rows),complete_original_files=len(entries),complete_original_bytes=manifest['complete_bytes'])),flush=True)
