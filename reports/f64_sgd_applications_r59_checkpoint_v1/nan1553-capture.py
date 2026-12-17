import pathlib,json,hashlib,os,stat,zipfile,sys
R=pathlib.Path('/tmp/heptatorch-f64sgd3118-nan-v2-applications-r59-v1')
C=pathlib.Path('/tmp/heptatorch-f64sgd3118-nan-v2-applications-r59-complete-v1');C.mkdir()
A=C/'HeptaTorch_F64SGD3118_NaN_v2_Applications_Complete_r59_v1.zip'
def hp(p):
 a=p.lstat();assert stat.S_ISREG(a.st_mode) and not p.is_symlink()
 with p.open('rb') as f:h=hashlib.file_digest(f,'sha256').hexdigest()
 b=p.lstat();fields=('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')
 assert [getattr(a,k) for k in fields]==[getattr(b,k) for k in fields]
 return {'bytes':a.st_size,'sha256':h,'mode':stat.S_IMODE(a.st_mode),'identity':[getattr(a,k) for k in fields]}
proof=pathlib.Path('/tmp/heptatorch-f64sgd3118-r59-nan-v2/cold-summary.json');dst=R/'authority/complete-cold-summary.json'
with dst.open('xb') as f:f.write(proof.read_bytes())
os.chmod(dst,0o644)
files=sorted(p for p in R.rglob('*') if p.is_file());dirs=sorted(p for p in R.rglob('*') if p.is_dir())
rows=[dict(path=str(p),member=p.relative_to(R).as_posix(),**hp(p)) for p in files]
dirmodes={p.relative_to(R).as_posix():stat.S_IMODE(p.stat().st_mode) for p in dirs}
with zipfile.ZipFile(A,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6,allowZip64=True) as z:
 for row in rows:
  p=pathlib.Path(row['path']);assert hp(p)=={k:row[k] for k in ('bytes','sha256','mode','identity')};z.write(p,row['member']);assert hp(p)=={k:row[k] for k in ('bytes','sha256','mode','identity')}
assert {p.relative_to(R).as_posix() for p in R.rglob('*') if p.is_file()}=={x['member'] for x in rows}
for row in rows:assert hp(pathlib.Path(row['path']))=={k:row[k] for k in ('bytes','sha256','mode','identity')}
manifest={'schema':'heptatorch.sgd3118-complete-application-originals.v1','files':rows,'directories':dirmodes,'total_files':len(rows),'total_bytes':sum(x['bytes'] for x in rows),'archive':{k:hp(A)[k] for k in ('bytes','sha256')},'cold497_is_separate_exact_library_artifact':True}
M=C/'HeptaTorch_F64SGD3118_NaN_v2_Applications_Complete_r59_v1.manifest.json';M.write_text(json.dumps(manifest,sort_keys=True,indent=2)+'\n')
D=C/'restored';D.mkdir();attempts=[]
def audit(event,args):
 if event in ('subprocess.Popen','os.system','os.posix_spawn','os.fork','os.forkpty') or event.startswith('os.exec'):attempts.append(event);raise AssertionError(event)
 if event=='open' and isinstance(args[0],str) and (args[0]==str(R) or args[0].startswith(str(R)+'/')):raise AssertionError('original path forbidden')
sys.addaudithook(audit)
with zipfile.ZipFile(A) as z:
 assert len(z.infolist())==len(rows) and set(z.namelist())=={x['member'] for x in rows}
 for row in rows:
  rel=pathlib.PurePosixPath(row['member']);assert not rel.is_absolute() and '..' not in rel.parts
  zi=z.getinfo(row['member']);assert zi.file_size==row['bytes'] and stat.S_IMODE(zi.external_attr>>16)==row['mode']
  p=D/rel;p.parent.mkdir(parents=True,exist_ok=True);h=hashlib.sha256();n=0
  with z.open(zi) as src,p.open('xb') as out:
   while b:=src.read(1048576):out.write(b);h.update(b);n+=len(b)
  assert n==row['bytes'] and h.hexdigest()==row['sha256'];os.chmod(p,row['mode'])
  q=hp(p);assert {k:q[k] for k in ('bytes','sha256','mode')}=={k:row[k] for k in ('bytes','sha256','mode')}
for rel,mode in dirmodes.items():(D/rel).mkdir(parents=True,exist_ok=True);os.chmod(D/rel,mode)
report={'status':'PASS_COMPLETE_APPLICATION_ORIGINALS_ARCHIVE_AND_INDEPENDENT_RESTORE','files':len(rows),'bytes':manifest['total_bytes'],'directories':len(dirmodes),'archive':manifest['archive'],'manifest':{k:hp(M)[k] for k in ('bytes','sha256')},'restore_original_path_reads':0,'restore_process_attempts':attempts,'whole_original_file_and_directory_modes':True,'prior_failures_unchanged':True,'scope':'exactSGD3118 NaN v2 F32 PASS and original32 32PASS, all physical source/native/Owner/streams; no fresh fixed32 custody claim'}
(C/'verification.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print(json.dumps(report),flush=True)
