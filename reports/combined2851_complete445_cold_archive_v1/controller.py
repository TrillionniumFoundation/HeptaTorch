#!/usr/bin/env python3
"""Capture the completed 2851 cold-build originals; execute no numerical workload."""
import hashlib,importlib.util,inspect,json,os,stat,sys,zipfile
from pathlib import Path

ORIGINAL=Path('/tmp/heptatorch-combined2851-r52-v1')
OUT=Path('/dev/shm/heptatorch-combined2851-complete445-r52-v2')
HELPERS=Path('/tmp/heptatorch-combined2806-full4648-recovered-r52-v1/source')
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):
    return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),blob=hashlib.sha1(('blob '+str(len(b))+'\0').encode()+b).hexdigest())
def dump(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n')
def read(p):
    a=p.lstat();need(stat.S_ISREG(a.st_mode) and not p.is_symlink(),'ordinary complete file')
    b=p.read_bytes();z=p.lstat();keys=('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns')
    need(all(getattr(a,k)==getattr(z,k) for k in keys),'stable full file');return b
OUT.mkdir(parents=True,exist_ok=False)
(OUT/'source').mkdir()
for n in ('capture.py','restore.py','process.py'):
    src=(Path('/tmp/heptatorch-combined2806-profile-r52-v1/repository/tools/current_runtime/combined_matmul2806_v1/leaf/process.py') if n=='process.py' else HELPERS/n);dst=OUT/'source'/n;dst.write_bytes(read(src));dst.chmod(stat.S_IMODE(src.stat().st_mode))
    need(read(dst)==read(src),'whole unchanged helper copy')
(OUT/'controller.py').write_bytes(read(Path(__file__)))
process_source=OUT/'source/process.py'
need(pin(read(process_source))['sha256']=='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523','fixed original supervisor')
s=importlib.util.spec_from_file_location('completed2851_capture_supervisor',process_source);P=importlib.util.module_from_spec(s);sys.modules[s.name]=P;s.loader.exec_module(P)
names=[p.relative_to(ORIGINAL).as_posix() for p in sorted(ORIGINAL.rglob('*')) if p.is_file()]
need(len(names)==445 and sum((ORIGINAL/n).stat().st_size for n in names)==157752322,'complete fixed original445 census')
dump(OUT/'cutoff.json',dict(original_root=str(ORIGINAL),files=names,physical_files=445,logical_bytes=157752322,new_numerical_execution=False))
def execute(label,args,seconds):
    folder=OUT/label;folder.mkdir()
    command=[sys.executable,'-I','-S','-B',*args]
    dump(folder/'request.json',dict(argv=command,cwd='/tmp',timeout_seconds=seconds))
    inspect.signature(P.execute).bind(command,folder,seconds,cwd='/tmp',mirror_stderr=True)
    r=P.execute(command,folder,seconds,cwd='/tmp',mirror_stderr=True)
    need(r['argv']==command and r['exit_code']==0 and r['stdout_EOF'] and r['stderr_EOF'] and not r['forced_cleanup'] and not r.get('timed_out') and not r.get('execution_error') and not r.get('cleanup_errors'),'actual complete capture/restore process')
    return r
capture=execute('capture-authority',[str(OUT/'source/capture.py'),'--root',str(ORIGINAL),'--output',str(OUT/'package')],600)
packet_raw=read(OUT/'package/packet.json');packet=json.loads(packet_raw)
need(packet['file_count']==445 and packet['logical_bytes']==157752322,'complete captured census')
restore=execute('restore-authority',[str(OUT/'source/restore.py'),'--package',str(OUT/'package'),'--packet-sha256',pin(packet_raw)['sha256'],'--output',str(OUT/'restored')],600)
recovered=json.loads(read(OUT/'restored-restore-report.json'))
need(recovered['files']==445 and recovered['logical_bytes']==157752322 and recovered['audit']==dict(original_path_read_attempts=0,process_attempts=0),'complete isolated independent restoration')
manifest=json.loads(read(OUT/'package/files.json'))
need(names==[p.relative_to(ORIGINAL).as_posix() for p in sorted(ORIGINAL.rglob('*')) if p.is_file()],'complete original census unchanged')
for row in manifest['files']:
    original=ORIGINAL/row['path'];restored=OUT/'restored'/row['path']
    need(pin(read(original))==pin(read(restored))=={k:row[k] for k in ('bytes','sha256','blob')},'every original byte restored')
    need(stat.S_IMODE(original.stat().st_mode)==stat.S_IMODE(restored.stat().st_mode)==row['mode'],'every original mode restored')
report=dict(status='PASS_COMPLETE445_ORIGINAL_CAPTURE_AND_ZERO_ORIGINAL_READ_RESTORE',original_physical_files=445,original_bytes=157752322,packet=pin(packet_raw),archive=packet['archive'],manifest=packet['files'],capture_exit_code=capture['exit_code'],restore_exit_code=restore['exit_code'],audit=recovered['audit'],all_original_bytes_and_modes_equal=True,new_numerical_execution=False,qualification_scope='completed exact2851 composition and two native cold builds only; numerical cohorts are separate',full_pytorch_rewrite_complete=False)
dump(OUT/'report.json',report)
zip_path=OUT/'HeptaTorch-combined2851-complete-445-files.zip'
pairs=[('package/'+p.relative_to(OUT/'package').as_posix(),p) for p in sorted((OUT/'package').rglob('*')) if p.is_file() and p.name!='complete.tar.xz']
pairs += [('source/'+p.name,p) for p in sorted((OUT/'source').iterdir())]
pairs += [(d+'/'+p.name,p) for d in ('capture-authority','restore-authority') for p in sorted((OUT/d).iterdir()) if p.is_file()]
pairs += [(n,OUT/n) for n in ('controller.py','cutoff.json','report.json','restored-restore-report.json')]
with zipfile.ZipFile(zip_path,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
    for name,p in pairs:
        i=zipfile.ZipInfo(name,date_time=(2026,12,17,0,0,0));i.create_system=3;i.external_attr=(stat.S_IFREG|stat.S_IMODE(p.stat().st_mode))<<16;i.compress_type=zipfile.ZIP_DEFLATED;z.writestr(i,read(p))
with zipfile.ZipFile(zip_path) as z:
    need(z.namelist()==[name for name,p in pairs],'complete ZIP census')
    for name,p in pairs:need(z.read(name)==read(p) and stat.S_IMODE(z.getinfo(name).external_attr>>16)==stat.S_IMODE(p.stat().st_mode),'every ZIP byte and mode')
proof=dict(status='PASS_COMPLETE445_LIBRARY_ZIP',file=str(zip_path),**pin(read(zip_path)),members=len(pairs),packet=pin(packet_raw),original_files=445,original_bytes=157752322)
dump(OUT/'library-proof.json',proof);print(json.dumps(dict(report=report,library=proof),sort_keys=True),flush=True)
