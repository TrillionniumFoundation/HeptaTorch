from pathlib import Path
import base64,fcntl,hashlib,importlib.util,json,os,shutil,stat,sys,traceback
ROOT=Path('/data/heptatorch-26f138-forward-families-unified2662-v2')
OLD=Path('/data/heptatorch-26f138-original35-remaining-source-v1/repository')
PRIVATE=Path('/data/heptatorch-1b03-f64-reference-official-numpy-v1/private')
def need(v,m):
    if not v:raise ValueError(m)
def ident(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def save(p,v):
    with Path(p).open('xb') as f:f.write((json.dumps(v,sort_keys=True,indent=2)+'\n').encode())
ROOT.mkdir(parents=True,exist_ok=False)
repo=ROOT/'repository';repo.mkdir();source_manifest=[];omitted=[]
for original in sorted(OLD.rglob('*')):
    rel=original.relative_to(OLD);info=original.lstat()
    need(not stat.S_ISLNK(info.st_mode),'ordinary fixed source tree')
    if original.is_dir():continue
    need(stat.S_ISREG(info.st_mode),'ordinary original source file')
    raw=original.read_bytes()
    if rel.as_posix()=='tests/qualify_current_runtime.py':
        omitted.append(dict(path=rel.as_posix(),reason='unused coordinator from previously failed extra-newline staging; not used or qualified',**ident(raw)))
        continue
    target=repo/rel;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(original,target)
    need(target.read_bytes()==raw and original.read_bytes()==raw and stat.S_IMODE(target.stat().st_mode)==stat.S_IMODE(info.st_mode),'complete original bytes and modes copied')
    source_manifest.append(dict(path=rel.as_posix(),mode=stat.S_IMODE(info.st_mode),**ident(raw)))
package=repo/'tests/forward_families_unified2662_v2';package.mkdir()
for row in PAYLOAD['files']:
    path=package/row['name'];raw=base64.b64decode(row['content_base64'])
    need(ident(raw)=={k:row[k] for k in ('bytes','sha256')} and not Path(row['name']).is_absolute() and '..' not in Path(row['name']).parts,'complete bounded source payload')
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb') as f:f.write(raw)
    path.chmod(0o644)
requirements=(package/'fixed-reference-requirements.txt').read_bytes()
need(ident(requirements)==dict(bytes=447,sha256='cd49cdce73d64b096d08b346f171d13c29fd1c40b40e3845383b05c9ac4a0b89'),'whole fixed transitive original requirements')
requirements_path=repo/'compatibility/pytorch-reference-requirements.txt'
need(not requirements_path.exists(),'new missing transitive source destination')
requirements_path.write_bytes(requirements);requirements_path.chmod(0o644)

numpy_original=Path('/data/heptatorch-1b03-f64-reference-official-numpy-target-v3/official-numpy-install.json')
numpy_copies=[numpy_original,Path('/data/heptatorch-1b03-f64-view-common2019-official-numpy-src-v2/build/pytorch-reference-support-install.json'),Path('/data/heptatorch-1b03-originalf64view-run-v3/original/reference/reference-custody/reference-inputs/numpy-pip-install.json')]
numpy_raw=numpy_original.read_bytes()
need(ident(numpy_raw)==dict(bytes=56699,sha256='32b74c2a7c93f254cff9d252eaefbcfc96466b63691f6b08a843101efe39e742'),'entire actual original NumPy install report')
need(all(p.is_file() and not p.is_symlink() and p.read_bytes()==numpy_raw for p in numpy_copies),'all three independent prior original report copies equal')
numpy_report=json.loads(numpy_raw);numpy_rows=numpy_report['install']
need(len(numpy_rows)==1 and numpy_rows[0]['metadata']['name']=='numpy' and numpy_rows[0]['metadata']['version']=='2.3.5'
    and numpy_rows[0]['requested'] is True and numpy_rows[0]['download_info']['archive_info']['hashes']['sha256']=='0d8163f43acde9a73c2a33605353a4f1bc4798745a8b1d73183b28e5b435ae28','original requested fixed NumPy wheel')
numpy_target=repo/'build/pytorch-reference-support-install.json';need(not numpy_target.exists(),'fresh original NumPy report destination')
shutil.copy2(numpy_original,numpy_target);need(numpy_target.read_bytes()==numpy_raw,'literal original NumPy report copy')
save(ROOT/'numpy-original-record-copy.json',dict(originals=[dict(path=str(p),**ident(p.read_bytes())) for p in numpy_copies],destination=dict(path=str(numpy_target),**ident(numpy_target.read_bytes())),shared_environment_modified=False,original_report_reconstructed=False))

save(ROOT/'source-copy.json',dict(source_manifest=source_manifest,omitted_unused_files=omitted,added_original_requirements=ident(requirements),
    prior_failed_staging_reclassified=False,source_payload=[{k:v for k,v in row.items() if k!='content_base64'} for row in PAYLOAD['files']]))
process_path=repo/'tests/current_runtime_process.py';raw=process_path.read_bytes()
need(ident(raw)['sha256']=='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523','fixed full original process supervisor')
spec=importlib.util.spec_from_file_location('signbit2504_stage_supervisor',process_path);process=importlib.util.module_from_spec(spec);spec.loader.exec_module(process)
rows=[]
def run(name,argv,timeout):
    folder=ROOT/name;folder.mkdir();argv=[str(v) for v in argv]
    save(folder/'request.json',dict(argv=argv,cwd=str(repo),timeout_seconds=timeout))
    r=process.execute(argv,folder,timeout,cwd=repo);save(folder/'process.json',r);rows.append(dict(stage=name,receipt=r))
    need(r['started'] and r['exit_code']==0 and r['stdout_EOF'] and r['stderr_EOF'] and r['stderr_bytes']==0
        and not r['forced_cleanup'] and not r.get('timed_out') and not r.get('execution_error') and not r.get('error')
        and not r['cleanup_errors'] and not r['terminated_process_groups'] and not r['running_descendants_after_cleanup'],'complete clean stage '+name)
    print(json.dumps(dict(stage=name,exit_code=r['exit_code'],stdout_bytes=r['stdout_bytes'])),flush=True)
    return r
with (PRIVATE/'strict-oracle.lock').open('rb') as lock:
    fcntl.flock(lock,fcntl.LOCK_EX)
    spec=importlib.util.spec_from_file_location('actual_original_numpy_private_verifier',package/'reference_environment.py')
    private_check=importlib.util.module_from_spec(spec);spec.loader.exec_module(private_check)
    private=private_check.verify(PRIVATE);save(ROOT/'private-installation-preflight.json',private)
    print(json.dumps(dict(stage='actual-original-private-installation',status=private['status'],files=private['files'],complete_file_bytes=private['complete_file_bytes'])),flush=True)
    wheel=PRIVATE/'pytorch-reference-wheel.whl';detached=ROOT/'detached-pytorch-reference-wheel.whl'
    with wheel.open('rb') as source,detached.open('xb') as destination:shutil.copyfileobj(source,destination,1024*1024)
    detached.chmod(stat.S_IMODE(wheel.stat().st_mode))
    wheel_pin=private['inventory']['pytorch-reference-wheel.whl'];h=hashlib.sha256();size=0
    with detached.open('rb') as stream:
        while True:
            chunk=stream.read(1024*1024)
            if not chunk:break
            h.update(chunk);size+=len(chunk)
    need(dict(bytes=size,mode=stat.S_IMODE(detached.stat().st_mode),sha256=h.hexdigest())==wheel_pin
        and detached.stat().st_nlink==1 and (detached.stat().st_dev,detached.stat().st_ino)!=(wheel.stat().st_dev,wheel.stat().st_ino),
        'complete detached original wheel with separate inode')
    save(ROOT/'detached-wheel-copy.json',dict(original=dict(path=str(wheel),**wheel_pin),
        detached=dict(path=str(detached),**wheel_pin),different_inode=True,private_original_modified=False))
    run('prepare-original-installed',[PRIVATE/'bin/python3.12','-I','-B',repo/'tests/pinned_reference_custody.py',
        '--prepare-installed','--repository',repo,'--wheel',detached,
        '--snapshot-pool','/data/heptatorch-26f138-signbit97-unknown2504-v1/repository/build/pytorch-reference-installed'],1200)
    alias=repo/'build/pytorch-reference-wheel.whl'
    need(detached.stat().st_nlink==2 and (detached.stat().st_dev,detached.stat().st_ino)==(alias.stat().st_dev,alias.stat().st_ino)
        and (alias.stat().st_dev,alias.stat().st_ino)!=(wheel.stat().st_dev,wheel.stat().st_ino),
        'unchanged preparer links only the detached wheel')
    after=private_check.verify(PRIVATE);save(ROOT/'private-installation-after-preparation.json',after)
    need(private==after,'whole original private installation and exact two-link alias unchanged by staging')
run('prepare-source-profiles',[sys.executable,'-I','-S','-B',package/'prepare.py','--repository',repo,
    '--output',ROOT/'preflight','--private-prefix',PRIVATE],1200)
result=dict(status='PASS_FIVE_ORIGINAL_FORWARD_FAMILY_SOURCES_AND_UNIFIED2662_PREFLIGHTS_ONLY',stages=rows,
    source_copy=ident((ROOT/'source-copy.json').read_bytes()),preflight=ident((ROOT/'preflight/report.json').read_bytes()),
    native_executed=False,Torch_executed=False,numerical_qualification=False)
save(ROOT/'stage-report.json',result);print(json.dumps({k:v for k,v in result.items() if k!='stages'}),flush=True)
