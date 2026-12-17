import hashlib,importlib.util,json,os,stat,sys,zipfile
from pathlib import Path
R=Path('/tmp/heptatorch-root-registered3112-r114-v1');REPO=R/'repository';P=REPO/'tools/current_runtime/combined_matmul2806_v1/leaf/process.py'
OUT=Path('/workspace/scratch/26f138161a0c/registered3112-r114-inputs/finished-archives');OUT.mkdir(exist_ok=False)
pin=lambda b:dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
assert pin(P.read_bytes())==dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523')
s=importlib.util.spec_from_file_location('r114_original_source_supervisor',P);m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
log=R/'entry-process';log.mkdir(exist_ok=False)
argv=[sys.executable,'-I','-S','-B',str(REPO/'tools/current_runtime/rankn_current/build.py'),'--repo-root',str(REPO),'--profile','unified3112','--check-only','--output',str(R/'entry-source-check')]
(log/'request.json').write_text(json.dumps(dict(argv=argv,cwd=str(REPO),timeout_seconds=1800),sort_keys=True,indent=2)+'\n')
receipt=m.execute(argv,log,1800,cwd=REPO)
(R/'entry-terminal.json').write_text(json.dumps(receipt,sort_keys=True,indent=2)+'\n')
for channel in ['stdout','stderr']:
 assert pin((log/('runner.'+channel)).read_bytes())==dict(bytes=receipt[channel+'_bytes'],sha256=receipt[channel+'_sha256'])
ok=receipt['started'] and receipt['exit_code']==0 and receipt['stdout_EOF'] and receipt['stderr_EOF'] and receipt['stderr_bytes']==0 and not receipt['forced_cleanup'] and not receipt['cleanup_errors']
summary=dict(schema='heptatorch.registered3112.actual-source-entry-r114.v1',status='PASS_REGISTERED_ENTRY' if ok else 'FAIL_REGISTERED_ENTRY',actual_original_supervisor=receipt,native_build_reexecuted=False,numerical_qualification_transferred=False,prior_r112_source_profile_reconstructed_byte_identically=True,prior_r112_complete_raw_lost_after_cloud_reset=True,full_pytorch_rewrite_complete=False)
if ok:
 src=R/'entry-source-check/composed/aggregate.hepta';report=R/'entry-source-check/composed/source-admission.json';manifest=R/'entry-source-check/source/manifest.json'
 assert pin(src.read_bytes())==dict(bytes=10173445,sha256='2ae27b3b1516be62b0a5383af6e26752917c11755bc51108cbc716b35fc08e17')
 assert pin(manifest.read_bytes())==dict(bytes=10759,sha256='72a87cd2fbc7a91cf247f7d89c5d19660b14e13e7e22211c15a2435f86156892')
 d=json.loads(report.read_bytes());assert d['functions']==3112 and d['all_original_source_stages_reexecuted'] and d['source_from_complete_checkout_only']
 summary.update(source=pin(src.read_bytes()),source_admission=pin(report.read_bytes()),manifest=pin(manifest.read_bytes()),complete_checkout_inputs=len(d['inputs']),stages=[dict(name=x['name'],exit_code=x['receipt']['exit_code']) for x in d['actual_source_processes']])
(R/'summary.json').write_text(json.dumps(summary,sort_keys=True,indent=2)+'\n')
archive=OUT/'HeptaTorch_Registered3112_CompleteSourceEntry_r114_v1.zip';members=OUT/'HeptaTorch_Registered3112_CompleteSourceEntry_r114_v1.members.json';rows=[]
with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6,allowZip64=True) as z:
 for p in sorted(R.rglob('*')):
  if p.is_dir():continue
  a=p.lstat();assert stat.S_ISREG(a.st_mode) and not p.is_symlink() and a.st_nlink==1
  b=p.read_bytes();c=p.lstat();assert len(b)==a.st_size and all(getattr(a,k)==getattr(c,k) for k in ['st_dev','st_ino','st_size','st_mode','st_mtime_ns','st_ctime_ns'])
  name=p.relative_to(R).as_posix();mode=stat.S_IMODE(a.st_mode);info=zipfile.ZipInfo(name,(2026,12,16,0,0,0));info.create_system=3;info.external_attr=(stat.S_IFREG|mode)<<16;info.compress_type=zipfile.ZIP_DEFLATED
  z.writestr(info,b,compress_type=zipfile.ZIP_DEFLATED,compresslevel=6);rows.append(dict(path=name,mode=mode,**pin(b)))
with zipfile.ZipFile(archive) as z:
 assert len(z.infolist())==len(rows) and z.testzip() is None
 for x in rows:
  assert pin(z.read(x['path']))=={k:x[k] for k in ['bytes','sha256']} and stat.S_IMODE(z.getinfo(x['path']).external_attr>>16)==x['mode']
  assert pin((R/x['path']).read_bytes())=={k:x[k] for k in ['bytes','sha256']}
capture=dict(schema='heptatorch.r114.complete-source-entry-originals.v1',root=str(R),archive=dict(path=str(archive),**pin(archive.read_bytes())),file_count=len(rows),uncompressed_bytes=sum(x['bytes'] for x in rows),all_original_bytes_crc_sha_modes_verified=True,members=rows,actual_entry_status=summary['status'])
members.write_text(json.dumps(capture,sort_keys=True,indent=2)+'\n')
small={k:v for k,v in capture.items() if k!='members'};small['manifest']=dict(path=str(members),**pin(members.read_bytes()));(OUT/'capture.json').write_text(json.dumps(small,sort_keys=True,indent=2)+'\n')
print(json.dumps({'entry':summary,'capture':small}),flush=True)
sys.exit(0 if ok else 1)
