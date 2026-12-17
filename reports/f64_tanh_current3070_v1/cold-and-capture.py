from pathlib import Path
import hashlib,importlib.util,json,stat,sys,zipfile
R=Path(__file__).resolve().parent
repo=R/'repository'
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def save(p,v):
 with p.open('x') as f:f.write(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n')
def read(p):
 a=p.lstat();assert stat.S_ISREG(a.st_mode) and not p.is_symlink() and a.st_nlink==1
 raw=p.read_bytes();b=p.lstat();assert all(getattr(a,k)==getattr(b,k) for k in ('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns'))
 return raw
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
process=R/'original-process.py';assert pin(read(process))==dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523')
spec=importlib.util.spec_from_file_location('root_tanh_original_process',process);P=importlib.util.module_from_spec(spec);spec.loader.exec_module(P)
tools=Path('/workspace/library-files/HeptaTorch_work_6bd16b57/builds/training2971-unified-v1/native/toolchain')
argv=[sys.executable,'-I','-S','-B',str(repo/'tools/current_runtime/f64_tanh_current3070_v1/build.py'),'--project',str(repo),'--parent',str(R/'parent3070.hepta'),'--compiler',str(tools/'stack-module-compiler'),'--linker-image16',str(tools/'stack-linker-session'),'--output',str(R/'paired'),'--timeout','900']
save(R/'cold-request.json',dict(argv=argv,original_process=pin(read(process)),current_source=dict(bytes=10039892,sha256='38e93342621dd71cdfda15a943949c749358c0fd2b814665b660833e60e7f4f5')))
logs=R/'cold-process';logs.mkdir();receipt=P.execute(argv,logs,1800,cwd=repo,mirror_stderr=True);save(R/'cold-terminal.json',receipt)
assert receipt['started'] and receipt['exit_code']==0 and receipt['stdout_EOF'] and receipt['stderr_EOF'] and receipt['stderr_bytes']==0 and not receipt['forced_cleanup'] and not any(receipt.get(k) for k in ('timed_out','execution_error','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup'))
pair=json.loads(read(R/'paired/report.json'));assert pair['complete_products_identical'] and pair['functions']==3070 and pair['source']==dict(bytes=10039892,sha256='38e93342621dd71cdfda15a943949c749358c0fd2b814665b660833e60e7f4f5')
for n in ['native-first','native-second']:
 b=json.loads(read(R/'paired'/n/'build.json'));assert b['status']=='PASS_NATIVE_BUILD_ONLY' and b['source_sha256']==pair['source']['sha256'] and b['native_sha256']==pin(read(R/'paired'/n/'heptatorch'))['sha256']
summary=dict(status='PASS_ACTUAL_DUAL_COLD_ONLY',source=pair['source'],native=pin(read(R/'paired/native-first/heptatorch')),pair_report=pin(read(R/'paired/report.json')),units=b['units_planned'],complete_products_identical=True,process_exit_code=receipt['exit_code'],native_numerical_executed=False,Torch_executed=False)
save(R/'cold-summary.json',summary)
paths=sorted(R.rglob('*'));members=[];archive=R.with_name('HeptaTorch_Current3070_Tanh_CompleteCold_v1.zip');assert not archive.exists()
with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=9,allowZip64=True) as z:
 for p in paths:
  assert not p.is_symlink()
  if p.is_file():
   raw=read(p);name=p.relative_to(R).as_posix();mode=stat.S_IMODE(p.stat().st_mode);info=zipfile.ZipInfo(name);info.create_system=3;info.external_attr=(stat.S_IFREG|mode)<<16;info.compress_type=zipfile.ZIP_DEFLATED;z.writestr(info,raw,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9);members.append(dict(path=name,mode=mode,**pin(raw)))
with zipfile.ZipFile(archive) as z:
 assert z.testzip() is None and len(z.infolist())==len(members) and set(z.namelist())=={x['path'] for x in members}
 for row in members:
  assert pin(z.read(row['path']))=={k:row[k] for k in ('bytes','sha256')} and stat.S_IMODE(z.getinfo(row['path']).external_attr>>16)==row['mode']
manifest=dict(schema='heptatorch.complete-cold-archive.v1',status='PASS_COMPLETE_ARCHIVE_READBACK',files=len(members),original_bytes=sum(r['bytes'] for r in members),archive=dict(path=str(archive),**pin(read(archive))),all_CRC_SHA256_modes_verified=True,members=members)
save(R.with_name('HeptaTorch_Current3070_Tanh_CompleteCold_v1.members.json'),manifest)
print(json.dumps(dict(cold=summary,archive={k:v for k,v in manifest.items() if k!='members'}),sort_keys=True),flush=True)
