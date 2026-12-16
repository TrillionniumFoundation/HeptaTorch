"""Archive complete frozen shared2662 math physical records, preserving every FAIL."""
import base64, hashlib, importlib.util, json, lzma, os, shutil, stat, subprocess, sys, tarfile
from pathlib import Path

ROOT=Path('/data/heptatorch-26f138-unified-sqrt-l9-2662-math-successors-physical-publication-v2')
Q1=Path('/data/heptatorch-26f138-unified-sqrt-l9-2662-qualification-v1')
Q2=Path('/data/heptatorch-26f138-unified-sqrt-l9-2662-qualification-v2')
Q3=Path('/data/heptatorch-26f138-unified-sqrt-l9-2662-rounding-successor-qualification-v3')
DIRECTORIES={'ad597':Q2/'ad597','noad285_rounding':Q3/'noad285'}
SOURCE='7297311e3b25100760c316b68fc5a7d5d0247bb0157f2239eac9ab0885165853'
IMAGE='631187656ed6e9cc1e592199cb1d3bfbb1020912a57a74de3919b4b92809d5de'
PREFIX='reports/unified_sqrt_l9_2662_v1/complete-math-successors-physical-v2'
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
qualification={}
for gate in ('ad597','noad285_rounding'):
    value=payload['outer'][gate];terminal=value['status']
    assert terminal['state']=='succeeded'
    assert terminal['exit_code']==0
    assert terminal['output_complete'] and terminal['output_durable'] and terminal['terminal_publication_confirmed']
    assert not terminal['cancelled'] and not terminal['timed_out']
    stdout=b'';stderr=b'';stdout_offset=stderr_offset=0
    for read in value['reads']:
        assert read['job_id']==terminal['job_id'] and read['audit_recorded']
        for channel in ('stdout','stderr'):
            row=read[channel]
            assert bytes.fromhex(row['bytes_hex'])==row['text'].encode()
            assert row['next_offset']-row['offset']==len(row['text'].encode())
            if channel=='stdout':
                assert row['offset']==stdout_offset;stdout+=row['text'].encode();stdout_offset=row['next_offset']
            else:
                assert row['offset']==stderr_offset;stderr+=row['text'].encode();stderr_offset=row['next_offset']
    assert value['reads'][-1]['stdout']['eof'] and value['reads'][-1]['stderr']['eof']
    assert len(stdout)==stdout_offset==terminal['log_bytes']['stdout']['seen']==terminal['log_bytes']['stdout']['stored']
    assert len(stderr)==stderr_offset==terminal['log_bytes']['stderr']['seen']==terminal['log_bytes']['stderr']['stored']==0
    save(observed_root/(gate+'-terminal.json'),js(terminal))
    save(observed_root/(gate+'-h-reads.json'),js(value['reads']))
    save(observed_root/(gate+'-stdout.bin'),stdout);save(observed_root/(gate+'-stderr.bin'),stderr)
    outer=json.loads((DIRECTORIES[gate]/'observed.json').read_bytes())
    native=json.loads((DIRECTORIES[gate]/'native-v1/report.json').read_bytes())
    pure=json.loads((DIRECTORIES[gate]/'pure-v1/report.json').read_bytes())
    assert outer['source_sha256']==SOURCE and outer['native_sha256']==IMAGE
    assert outer['numerical_qualified'] is True
    if gate=='ad597':
        assert native['status']=='PASS_COMPLETE_ACTUAL_F64_AD597' and pure['status']=='PASS_COMPLETE_F64_AD597_RAW_REPLAY'
        assert native['cases']==pure['cases']==597 and native['summary']==pure['summary']
        assert pure['numerical_qualified'] is True
        assert native['frames']==83634 and native['owner_reads']==189252 and native['checks']==375111
        assert pure['counts']==dict(frames=83634,owner_reads=189252,mapping_reads=0,checks=375111)
        assert all(row['mismatch_elements']==0 for row in native['summary'].values())
    else:
        assert native['status']=='PASS_COMPLETE_RANKN_F64_MATH285_ROUNDING_SUCCESSOR'
        assert pure['status']=='PASS_COMPLETE_RANKN_F64_MATH285_ROUNDING_SUCCESSOR_FULL_DOMAIN_PHYSICAL_REPLAY'
        assert pure['admitted_numerical_qualified'] is True
        assert native['cases']==pure['cases']==285 and native['operations']==pure['operations']==2850
        assert native['rounding_calls']==pure['rounding_calls']==855
        assert native['baseline_refusals']==pure['baseline_refusals']==455
        assert native['original_math_baseline_refusals']==pure['original_math_baseline_refusals']==260
        assert native['rounding_baseline_refusals']==pure['rounding_baseline_refusals']==195
        assert len(native['results'])==285 and all(row['status']=='PASS' for row in native['results'])
        assert len(native['baseline_results'])==65 and all(row['status']=='PASS_ORIGINAL2448_REFUSAL_OBSERVED' for row in native['baseline_results'])
        assert native['controls']['status']=='PASS' and native['controls']['result']['refusals']==33
        assert native['counts']==dict(frames=4961,owner_observations=15086,rollback_bytes=341123712,readonly_bytes=0)
        assert pure['counts']==native['counts']
    qualification[gate]=dict(overall_status=outer['status'],native_status=native['status'],pure_status=pure['status'],
        qualified=outer['numerical_qualified'],whole_native_report=identity(DIRECTORIES[gate]/'native-v1/report.json'),
        whole_pure_report=identity(DIRECTORIES[gate]/'pure-v1/report.json'),terminal_job=terminal['job_id'])
    del native,pure,outer
for gate in ('strict51','ad597','noad285','route5'):
    old=json.loads((Q1/gate/'observed.json').read_bytes())
    assert old['status']=='FAIL_ORIGINAL_NATIVE_OR_RAW_REPLAY' and old['numerical_qualified'] is False

preserved=json.loads((Q2/'noad285/native-v1/report.json').read_bytes())
assert preserved['status']=='FAIL' and preserved['failures']==['controls'] and len(preserved['results'])==285
assert all(row['status']=='PASS' for row in preserved['results'])
assert pin((Q2/'noad285/native-v1/report.json').read_bytes())==dict(bytes=10355771,sha256='1a581b0b4497f5135d5d5f805b72ea3f6a991e1c55f881654c27adf0dad2a38e')
del preserved
roots={**{'failed-enospc-v1/'+gate:Q1/gate for gate in ('strict51','ad597','noad285','route5')},
    'preserved-original-noad285-control-fail-v2':Q2/'noad285',
    **{'qualified-successors/'+gate:directory for gate,directory in DIRECTORIES.items()},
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
manifest=dict(schema='heptatorch.unified-l9.complete-physical-math-archive.v2',
    source_sha256=SOURCE,native_sha256=IMAGE,profile='explicit Intel L9; no CPU auto-dispatch',
    complete_files=len(entries),complete_bytes=sum(x['bytes'] for x in entries.values()),files=entries,
    archive=archive_pin,parts=parts,qualification=qualification,
    complete_native_Owner_and_wire_records_included=True,complete_failed_predecessor_trees_included=True,
    all_failed_attempts_preserved=True,all_source_and_reference_path_dependencies_in_reports_unchanged=True,
    private_Torch_install_not_included=True,portable_reexecution_claimed=False,
    ad597_recovery_included=True,rounding_successor_included=True,
    previous_complete_strict51_route5_archive_map_git='fd442dbe98f2c8ec2459d3f28da115055b9145b3',full_pytorch_rewrite_complete=False)
manifest_raw=js(manifest);save(package/'manifest.json',manifest_raw)
restore=payload['restore_template'].replace('__MANIFEST_SHA__',pin(manifest_raw)['sha256'])
compile(restore,'restore.py','exec');save(package/'restore.py',restore.encode())
save(package/'produce.py',payload['producer_source'].encode())
readme='''# Complete shared2662 AD597 and noAD285 rounding physical evidence

This second physical archive retains every ordinary file from the complete
AD597 native execution and independent raw replay, and from the fresh actual
Torch reference, native execution and independent physical replay of the
noAD285 rounding successor. Complete case, Owner, wire and raw-block files are
included beside all original reports and process streams. It also retains all
four earlier ENOSPC attempts and the complete earlier noAD285 control FAIL.
No failed result is changed or replaced.

The fixed image is source7297311e3b25100760c316b68fc5a7d5d0247bb0157f2239eac9ab0885165853
and ELF631187656ed6e9cc1e592199cb1d3bfbb1020912a57a74de3919b4b92809d5de.
It uses the explicit Intel L9 profile without CPU auto-dispatch.

AD597 retains all597 cases,83634 frames,189252 Owner observations and375111
checks. Its full original numerical predicates are unchanged; actual NaN-sign
or payload differences and finite ULP histograms remain visible in the reports.

The noAD285 successor retains all285 input recipes and their1995 original
operations, and adds855 actual-reference/native trunc, floor and ceil operations
for2850 total. All new rounding output words match exactly. It executes33
rollback controls and455 old-image rank-boundary refusals, with4961 frames,
15086 Owner observations and341123712 rollback bytes. The earlier285-case
numeric success and overall invalid-action-control FAIL remain separate facts.

The previous complete strict51/route5 physical archive has publication-map Git
blob fd442dbe98f2c8ec2459d3f28da115055b9145b3. Its qualified results are not
reclassified or counted as new executions by this increment.

Use `python3 -I -S -B restore.py --package . --output /fresh/path` to restore
every pinned original byte and mode. Restoration rereads all files twice and
does not execute native code, Torch, or a numerical reader. Original absolute
source/reference paths remain in reports; the private Torch installation and
external dependencies are not bundled. No portable reexecution, original35,
independent numeric CI, default, registry, AMD or full PyTorch claim is made.
''' 
save(package/'README.md',readme.encode())
gh=shutil.which('gh');assert gh
downloaded=ROOT/'downloaded';downloaded.mkdir();rows=[]
def publish(path,download):
    raw=path.read_bytes();made=subprocess.run([gh,'api','--method','POST','repos/'+REPO+'/git/blobs','--input','-'],
        input=js(dict(encoding='base64',content=base64.b64encode(raw).decode())),capture_output=True,timeout=180)
    assert made.returncode==0,made.stderr.decode(errors='replace')
    sha=json.loads(made.stdout)['sha'];got=subprocess.run([gh,'api','repos/'+REPO+'/git/blobs/'+sha],capture_output=True,timeout=180)
    assert got.returncode==0,got.stderr.decode(errors='replace')
    data=json.loads(got.stdout);assert data['encoding']=='base64' and data['size']==len(raw)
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
verification=dict(schema='heptatorch.unified-l9.complete-physical-git-restore-verification.v2',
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
mapping=dict(schema='heptatorch.unified-l9.complete-physical-math-publication.v2',
    status=verification['status'],files=rows,verification=verification,
    source_sha256=SOURCE,native_sha256=IMAGE,git_ref_modified=False)
map_raw=js(mapping);save(ROOT/'publication-map.json',map_raw)
map_row=publish(ROOT/'publication-map.json',downloaded/'publication-map.json')
print(json.dumps(dict(event='COMPLETE_PUBLICATION_MAP',status=mapping['status'],map=map_row,
    git_files=len(rows),complete_original_files=len(entries),complete_original_bytes=manifest['complete_bytes'])),flush=True)
