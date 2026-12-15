import hashlib
import io
import json
import os
import stat
import sys
import tarfile
import traceback
import types
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SUPERVISOR = ROOT / 'inputs/current_runtime_process.py'
SUPERVISOR_SHA = '36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'
CONTROLLER_SHA = '6a2e2aa25b323988620faa3fa7f1723643d594bd4a6d3fe64cc8acb35ab20e04'

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
        git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())

def signature(s):
    return [s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink]

def read(path):
    before=path.lstat()
    assert stat.S_ISREG(before.st_mode) and before.st_nlink==1, str(path)
    with path.open('rb') as f:
        assert signature(os.fstat(f.fileno()))==signature(before)
        raw=f.read()
        assert signature(os.fstat(f.fileno()))==signature(before)
    assert signature(path.lstat())==signature(before) and len(raw)==before.st_size
    return raw,dict(**pin(raw),mode=stat.S_IMODE(before.st_mode),physical=signature(before))

def write_json(path,value):
    raw=(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
    fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
    with os.fdopen(fd,'wb') as f:
        f.write(raw);f.flush();os.fsync(f.fileno())
    assert read(path)[0]==raw
    return pin(raw)

def archive():
    selected=[ROOT/'build.py',ROOT/'run-and-archive.py',ROOT/'whole-inverse.json',ROOT/'supervisor-inverse.json',ROOT/'restore_inputs.py',ROOT/'execution-result.json',ROOT/'native',ROOT/'process',ROOT/'original26',ROOT/'reference23']
    selected.extend(ROOT/'inputs'/name for name in ('fixed6.json','cold-post-report.json','cold-archive-manifest.json','cold-restoration-report.json','current_runtime_process.py','complete-reference23.json','reference-verification.json'))
    directories={}; files={}
    for path in selected:
        if not path.exists():
            continue
        population=[path]+(list(path.rglob('*')) if path.is_dir() else [])
        for member in population:
            key=member.relative_to(ROOT).as_posix();s=member.lstat()
            if stat.S_ISDIR(s.st_mode):
                directories[key]=dict(mode=stat.S_IMODE(s.st_mode),physical=signature(s))
            else:
                assert stat.S_ISREG(s.st_mode) and s.st_nlink==1, key
                assert key not in files,key
                _,files[key]=read(member)
    name=ROOT/'complete.tar.xz'
    fd=os.open(name,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
    with os.fdopen(fd,'wb') as output:
        with tarfile.open(fileobj=output,mode='w:xz',format=tarfile.PAX_FORMAT,preset=6) as tar:
            for key in sorted(files):
                raw,current=read(ROOT/key);assert current==files[key]
                info=tarfile.TarInfo(key);info.size=len(raw);info.mode=current['mode'];info.mtime=0
                info.uid=info.gid=0;info.uname=info.gname=''
                tar.addfile(info,io.BytesIO(raw))
        output.flush();os.fsync(output.fileno())
    got=[]
    with tarfile.open(name,'r:xz') as tar:
        for entry in tar:
            assert entry.isfile() and entry.name in files and entry.name not in got
            record=files[entry.name];raw=tar.extractfile(entry).read()
            assert pin(raw)=={k:record[k] for k in ('bytes','sha256','git_blob_sha1')}
            assert entry.size==record['bytes'] and entry.mode==record['mode']
            got.append(entry.name)
    assert got==sorted(files)
    for key,record in files.items():
        assert read(ROOT/key)[1]==record
    body,ar=read(name)
    manifest=dict(schema='own2077-single-empty6-native-complete-archive-v1',source_root=str(ROOT),
        members=files,directories=directories,files=len(files),bytes=sum(x['bytes'] for x in files.values()),
        archive=ar,all_members_fully_read_and_verified=True,original_source_modified=False,
        native_executable_executed=True,archive_metadata_is_not_original_physical_identity=True)
    mp=write_json(ROOT/'archive-manifest.json',manifest)
    return dict(archive=ar,manifest=mp,files=len(files),bytes=manifest['bytes'])

def main():
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
    assert ROOT.resolve()==ROOT and not (ROOT/'process').exists() and not (ROOT/'native').exists()
    raw,_=read(SUPERVISOR);assert len(raw)==9586 and hashlib.sha256(raw).hexdigest()==SUPERVISOR_SHA
    ctl,_=read(ROOT/'build.py');assert hashlib.sha256(ctl).hexdigest()==CONTROLLER_SHA
    module=types.ModuleType('frozen_original_process_supervisor');module.__file__=str(SUPERVISOR)
    exec(compile(raw,str(SUPERVISOR),'exec'),module.__dict__)
    (ROOT/'process').mkdir(mode=0o700)
    result=None;error=None
    try:
        result=module.execute([sys.executable,'-I','-S','-B',str(ROOT/'build.py')],ROOT/'process',1200,cwd=ROOT)
        assert read(SUPERVISOR)[0]==raw and read(ROOT/'build.py')[0]==ctl
    except BaseException as exc:
        error=dict(type=type(exc).__name__,message=str(exc),traceback=traceback.format_exc())
    write_json(ROOT/'execution-result.json',dict(actual=result,supervisor_error=error,
        candidate_executed=True,no_retry=True,source_cold_original_failed_count_reader_retained=True))
    sealed=archive()
    print(json.dumps(dict(actual=result,supervisor_error=error,sealed=sealed),sort_keys=True),flush=True)
    return result['exit_code'] if error is None and result is not None and result['exit_code'] is not None else 125

if __name__=='__main__':
    raise SystemExit(main())
