"""Archive the entire actual base270 and Live32 common2662 gates and all historical physical input files."""
import base64, hashlib, importlib.util, json, lzma, os, shutil, stat, subprocess, sys, tarfile, time
from pathlib import Path

ROOT=Path('/data/heptatorch-26f138-unified-sqrt-l9-2662-half-shared-reference-physical-publication-v1')
IMAGE_ROOT=Path('/data/heptatorch-26f138-unified-sqrt-l9-2662-candidate01')
COHORT=Path('/data/heptatorch-26f138-unified-sqrt-l9-2662-half-shared-reference-v2')
PARENT=Path('/data/heptatorch-26f138-typedrelu776-unified2662-v2')
NEG=Path('/data/heptatorch-26f138-negation-unified2662-v1/preflight/half_neg/execution-v1')
SOURCE='7297311e3b25100760c316b68fc5a7d5d0247bb0157f2239eac9ab0885165853'
IMAGE='631187656ed6e9cc1e592199cb1d3bfbb1020912a57a74de3919b4b92809d5de'
PREFIX='reports/unified_sqrt_l9_2662_v1/complete-half-shared-reference-physical-v1'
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
for gate in ('failed_cohort_v1','source_v1','source_v2','actual_cohort_v2'):
    value=payload['outer'][gate];terminal=value['status']
    assert terminal['state']==('failed' if gate=='failed_cohort_v1' else 'succeeded')
    assert terminal['exit_code']==(1 if gate=='failed_cohort_v1' else 0)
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
        if name=='stderr' and gate!='failed_cohort_v1':assert raw==b''
        save(observed_root/(gate+'-'+name+'.bin'),raw)
    save(observed_root/(gate+'-terminal.json'),js(terminal))
    save(observed_root/(gate+'-h-reads.json'),js(value['reads']))

assert not Path('/data/heptatorch-26f138-unified-sqrt-l9-2662-half-shared-reference-v1').exists()
report=json.loads((COHORT/'report.json').read_bytes())
assert report['status']=='PASS_ALL_FOUR_ACTUAL_REFERENCE_POPULATIONS_THREE_NEW_ONE_REUSED_AND_COMPLETE_CUSTODY'
assert report['complete_cases']==2885 and report['failures']==[] and report['native_executed'] is False
assert report['Torch_executed'] is True and report['reused_actual371_reexecuted'] is False
assert report['original_reference_producers_modified'] is False and report['original_reference_readers_modified'] is False
assert report['private_environment_whole_before_after_equal'] is True and report['sources_before']==report['sources_after']
counts=dict(half_mul=312,half_neg=371,half_addsub=1006,half_div=1196)
assert set(report['cohorts'])==set(counts)
origins={}
for family,count in counts.items():
 row=report['cohorts'][family];assert row['complete_cases']==count and row['status']=='PASS_COMPLETE_ACTUAL_REFERENCE_AND_UNCHANGED_READER'
 actual=json.loads((Path(row['reference'])/'report.json').read_bytes())
 reader=json.loads(Path(row['complete_original_reader_report']['path']).read_bytes())
 assert len(actual['rows'])==count and actual['actual_process']['pid']==row['process']['pid']
 assert row['process']==reader['original_process'] and reader['cases']==count and reader['original_reader_modified'] is False
 assert reader['actual_flags']==dict(isolated=1,no_site=1,dont_write_bytecode=1,optimize=0)
 assert reader['process_launch_attempts']==[] and reader['all_complete_inputs_unchanged'] is True
 assert row['reader_process']['exit_code']==0 and row['process']['exit_code']==0
 origins[family]=dict(cases=count,origin=row['origin'],repository=row['repository'],reference=row['reference'],
  execution=row['execution'],original_actual_pid=row['process']['pid'],reference_report=row['report'])
assert origins['half_neg']['reference']==str(NEG/'reference')
assert origins['half_neg']['reference_report']==dict(bytes=961522,sha256='1591886e5cff5b371fc7144350cfd8beab1b76d4b032afec6dc7462897b7094d')
assert origins['half_neg']['original_actual_pid']==4169293
assert (COHORT/'private-before.json').read_bytes()==(COHORT/'private-after.json').read_bytes()
private=json.loads((COHORT/'private-before.json').read_bytes())
assert private['status']=='PASS_COMPLETE_FIXED_PRIVATE17481_AND_OFFICIAL_WHEEL12567'
assert private['environment']['files']==17481 and private['official_member_count']==12567
parent_before=(PARENT/'execution-v1/complete-private-before.json').read_bytes()
parent_after=(PARENT/'execution-v1/complete-private-after.json').read_bytes()
assert parent_before==parent_after and json.loads(parent_before)==private
qualification=dict(status=report['status'],complete_actual_reference_cases=2885,
 new_actual_collector_cases=2514,new_actual_collector_groups=['half_mul','half_addsub','half_div'],
 reused_actual_cases=371,reused_actual_groups=['half_neg'],actual_origins=origins,
 all_four_original_reference_readers_executed_at_actual_producer_repositories=True,
 complete_private17481_and_independent_officialZIP12567_before_after_equal=True,
 complete_private_equal_to_actual_typedReLU776_and_unary15=True,
 native_executed=False,Torch_collectors_executed=True,native_or_all35_qualification_inferred=False,
 earlier_v1_isolated_bootstrap_failure_preserved=True,earlier_v1_native_and_Torch_executed=False,
 report=identity(COHORT/'report.json'))
source_copies=ROOT/'complete-reference-input-sources';source_copies.mkdir()
original_source_rows={}
for i,(name,row) in enumerate(sorted(report['sources_before'].items())):
 path=Path(name);observed=identity(path)
 assert observed==row
 destination=source_copies/('%04d-'%i+path.name)
 save(destination,path.read_bytes());os.chmod(destination,row['mode'])
 assert identity(destination)==row
 original_source_rows[str(destination.relative_to(source_copies))]=dict(original_path=name,**row)
save(source_copies/'original-path-map.json',js(original_source_rows))
for name in ('half-shared-reference-source-preflight-v1.json','half-shared-reference-source-publication-map-v1.json',
             'half-shared-reference-source-preflight-v2.json','half-shared-reference-source-publication-map-v2.json'):
 path=IMAGE_ROOT/name;row=identity(path);save(observed_root/name,path.read_bytes());os.chmod(observed_root/name,row['mode'])
save(observed_root/'actual-typed-parent-complete-private-before.json',parent_before)
save(observed_root/'actual-typed-parent-complete-private-after.json',parent_after)
roots={'actual-shared-cohort-v2':COHORT,'actual-shared-neg371-reference':NEG/'reference',
 'actual-shared-neg371-process':NEG/'processes/actual-negation-reference',
 'complete-reference-input-sources':source_copies,'authoritative-outer-process':observed_root,
 'complete-failed-bootstrap-source6':IMAGE_ROOT/'source/tests/unified_sqrt_l9_half_shared_reference_v1',
 'complete-current-cohort-source7':IMAGE_ROOT/'source/tests/unified_sqrt_l9_half_shared_reference_v2'}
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

manifest=dict(schema='heptatorch.unified-l9.complete-physical-half-shared-reference-archive.v1',
 source_sha256=SOURCE,native_sha256=IMAGE,reference_scope='actual3 new collectors plus immutable shared neg371; no native qualification',
 complete_files=len(entries),complete_bytes=sum(x['bytes'] for x in entries.values()),files=entries,
 archive=archive_pin,parts=parts,qualification=qualification,
 all_four_complete_reference_reports_rows_blobs_actual_process_streams_and_original_reader_outputs_included=True,
 all_complete_reference_input_sources_and_original_path_map_included=True,all_prior_v1_failed_source_and_authority_preserved=True,
 private_Torch_install_not_included=True,portable_reexecution_claimed=False,
 all35_group_qualification_claimed=False,full_pytorch_rewrite_complete=False)
manifest_raw=js(manifest);save(package/'manifest.json',manifest_raw)
restore=payload['restore_template'].replace('__MANIFEST_SHA__',pin(manifest_raw)['sha256'])
compile(restore,'restore.py','exec');save(package/'restore.py',restore.encode())
save(package/'produce.py',payload['producer_source'].encode())
readme="# Complete actual shared Half2885 reference evidence\n\nThis archive preserves all four complete actual reference populations: new\nmul312, addsub1006 and div1196 collectors, and the exact shared actual neg371\ncollector previously executed for the same current reference lineage. The\nactual neg371 is not rerun or relabeled as fresh. Its original repository,\nPID4169293, full report/rows/blobs, argv and complete process streams are retained.\n\nEvery unchanged original reference reader executed in a real isolated -I -S -B\nprocess at its own actual producer repository. The original complete source,\ninput census, process, row, blob, numerical and metadata predicates remain\nunchanged. The cohort uses the same physical private Python as actual typed776\nand unary15. All17481 installed bytes/modes and12567 independent official ZIP\nmember bytes/modes are verified before/after and equal those actual parents.\n\nAll physical cohort files, all original neg371 physical reference and process\nfiles, all immutable source versions, every complete source input and actual\nouter terminal stream are included. Original paths are mapped explicitly;\nreports are not rewritten. Version1's isolated bootstrap import failed before\nany native or Torch execution. Its complete source and authoritative failed\nterminal/stderr remain archived separately from successful version2.\n\nThe archive restores all original file bytes and modes and rereads them twice;\nit does not execute Torch or any native image, relocate provenance, or infer\nruntime qualification. The complete private installation and wheel are not\nbundled. Current native consumers still need their own full20 image admission,\nactual execution and complete replay. No all35-group, full PyTorch, default,\nregistry, other CPU profile or portable numerical replay claim is made.\n"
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
for item in original_source_rows.values():
    assert identity(Path(item['original_path']))=={k:item[k] for k in ('bytes','sha256','mode')}
for name,path in locations.items():
    assert identity(path)=={key:entries[name][key] for key in ('bytes','sha256','mode')}
for directory,expected in inventories.items():
    assert sorted(str(p) for p in Path(directory).rglob('*') if p.is_file())==sorted(expected)
verification=dict(schema='heptatorch.unified-l9.complete-physical-half-shared-reference-git-restore-verification.v1',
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
mapping=dict(schema='heptatorch.unified-l9.complete-physical-half-shared-reference-publication.v1',
    status=verification['status'],files=rows,verification=verification,
    complete_transient_git_api_failures=api_failures,
    source_sha256=SOURCE,native_sha256=IMAGE,git_ref_modified=False)
map_raw=js(mapping);save(ROOT/'publication-map.json',map_raw)
map_row=publish(ROOT/'publication-map.json',downloaded/'publication-map.json')
print(json.dumps(dict(event='COMPLETE_PUBLICATION_MAP',status=mapping['status'],map=map_row,
    git_files=len(rows),complete_original_files=len(entries),complete_original_bytes=manifest['complete_bytes'])),flush=True)
