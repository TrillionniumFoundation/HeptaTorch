#!/usr/bin/env python3
import hashlib,importlib.util,inspect,json,os,stat,sys,zipfile
from pathlib import Path,PurePosixPath
R=Path('/tmp/heptatorch-build-r53-recovery-v1')
Z=R/'library/HeptaTorch-combined2851-complete-445-files.zip'
D=R/'cold445-package'
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def dump(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n')
raw=Z.read_bytes();need(pin(raw)==dict(bytes=16507060,sha256='a5d21b7c7e94b2d6e752475302efb236ae9c31e34e814451cc811ac89e910426'),'whole saved original Library ZIP')
need(os.getxattr(Z,'user.library-file-id').decode()=='libfile_fde3_f-b3a33ab831bc8191996c82bbcf66ebcc_8da960a3c0b48191a74898256d846263','same Library identity')
D.mkdir(exist_ok=False);rows=[]
with zipfile.ZipFile(Z) as z:
 need(len(z.infolist())==59 and len(set(z.namelist()))==59,'whole original ZIP member census')
 for i in z.infolist():
  n=PurePosixPath(i.filename);need(not n.is_absolute() and '..' not in n.parts and str(n)==i.filename and not i.is_dir() and stat.S_ISREG(i.external_attr>>16),'ordinary contained unique original member')
  b=z.read(i);p=D/i.filename;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b);p.chmod(stat.S_IMODE(i.external_attr>>16))
  need(p.read_bytes()==b and stat.S_IMODE(p.stat().st_mode)==stat.S_IMODE(i.external_attr>>16),'whole bytes and original ZIP modes')
  rows.append(dict(path=i.filename,mode=stat.S_IMODE(i.external_attr>>16),**pin(b)))
dump(R/'whole-library-zip-extraction.json',dict(status='PASS_ALL59_COMPLETE_LIBRARY_ZIP_MEMBERS',zip=pin(raw),members=rows))
PTH=D/'source/process.py';need(pin(PTH.read_bytes())==dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'),'whole original supervisor9586')
s=importlib.util.spec_from_file_location('new_host_restore445_process',PTH);P=importlib.util.module_from_spec(s);sys.modules[s.name]=P;s.loader.exec_module(P)
packet=(D/'package/packet.json').read_bytes();need(pin(packet)==dict(bytes=17718,sha256='e5cbb1e3dd728c269c775b81b7d1cd526e4449b354006b6e7816a84a72160d77'),'same complete original packet')
A=R/'restore445-authority';A.mkdir();out=R/'cold445-restored'
argv=[sys.executable,'-I','-S','-B',str(D/'source/restore.py'),'--package',str(D/'package'),'--packet-sha256',pin(packet)['sha256'],'--output',str(out)]
dump(A/'request.json',dict(argv=argv,cwd='/tmp',timeout_seconds=600))
inspect.signature(P.execute).bind(argv,A,600,cwd='/tmp',mirror_stderr=True)
receipt=P.execute(argv,A,600,cwd='/tmp',mirror_stderr=True)
need(receipt['argv']==argv and receipt['exit_code']==0 and receipt['stdout_EOF'] and receipt['stderr_EOF'] and not receipt['forced_cleanup'] and not receipt.get('timed_out') and not receipt.get('execution_error') and not receipt.get('cleanup_errors'),'actual isolated complete restoration')
result=json.loads((R/'cold445-restored-restore-report.json').read_bytes())
need(result['files']==445 and result['logical_bytes']==157752322 and result['audit']==dict(process_attempts=0,original_path_read_attempts=0),'whole original445 byte/mode qualification only')
dump(R/'restore445-summary.json',dict(status='PASS_RESTORED_OLD_COMPLETE445_FROM_LIBRARY',files=445,bytes=157752322,receipt=pin((A/'runner.json').read_bytes()),report=pin((R/'cold445-restored-restore-report.json').read_bytes()),old_cold_build_qualification_not_reexecuted=True,old_numerical_raw_not_in_this_packet=True,new_numerical_execution=False))
print(json.dumps(dict(status='PASS_RESTORED_OLD_COMPLETE445_FROM_LIBRARY',root=str(out),files=445,bytes=157752322)),flush=True)
