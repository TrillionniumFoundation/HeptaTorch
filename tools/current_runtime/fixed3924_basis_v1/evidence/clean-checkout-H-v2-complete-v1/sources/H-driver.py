"""Run the published checkout entry once and seal all actual originals before exit."""
from pathlib import Path, PurePosixPath
import gzip, hashlib, importlib.util, io, json, os, platform, shutil, signal, stat, subprocess, sys, tarfile, time, traceback

R = Path('/var/tmp/HeptaTorch-fixed3924-wrapper-H-v2')
REPO = R / 'repository'
COMMIT = 'fdd6b11a809a2d3ce9505c4045cc6d9f3537f8ae'
WRAPPER = 'tools/current_runtime/fixed3924_basis_v1'
OLD_ARCHIVE = 'tools/current_runtime/scan3924_portable_entry_v1/evidence/entry86359-complete-extant-failure-v1/archive'
PROFILES = {
 'f64-strided': ('tools/current_runtime/f64_strided_public_v1', 41269, '7d27fa49fe81b94f2dd80a749ff820cdf28106ae3834d2ea10ea636b67634ef3', 168),
 'f64-matmul': ('tools/current_runtime/f64_matmul_public_v1', 45130, 'd55e8b99aea577147b86c7bb20ae6c805d00770bd0ae85ec4257ff0cf812cbef', 182),
}
WRAPPER_PINS = {
 'Makefile.inc': (1928, '6e9a2cb3dbbbe95632be35960027388100cffcd237f5ae0f4d6a473360fb46a5'),
 'README.md': (3760, '050c471c47253705f542bbd1caaacd8cdcba32cdb68a7ba8c4123340cfe94a82'),
 'basis-lock.json': (19556, '02452752ed56eb9550cb2cb31acd173b5a59da46f66e288869239f13d716ab79'),
 'entry-lock.json': (2559, '3b726e494a2dc3279d69d727e54f04fc9ff95984bcb4364ed8f2316d1dda4377'),
 'frozen-Makefile': (108300, '67034782273edb1d2238f52b2ac044a38978aff916b9812b16586398afc3434c'),
 'restore.py': (12006, 'd3b2a3b2fad6fcda1eae3dfd23209c2ac1f529b95fb58af35e36eca02841f822'),
 'run.py': (7521, '40e54942c9cf115620d1111b539d8d8bb4090cf4b309fb84055ef992be25dd7b'),
}
IMAGE = dict(bytes=13774848, sha256='393661764a92a71e63155589a9f5f357e4146744fdcd0b459afd79daa09cde91')

def need(condition, message):
 if not condition: raise ValueError(message)
def enc(value):
 return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()
def pin(raw):
 return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())
def identity(s):
 return [s.st_dev, s.st_ino, s.st_mode, s.st_nlink, s.st_size, s.st_mtime_ns, s.st_ctime_ns]
def read(path):
 s = path.lstat()
 need(stat.S_ISREG(s.st_mode) and s.st_nlink == 1 and not path.is_symlink(), 'regular unique original: ' + str(path))
 raw = path.read_bytes()
 need(identity(s) == identity(path.lstat()), 'unchanged complete read: ' + str(path))
 return raw, dict(**pin(raw), mode=stat.S_IMODE(s.st_mode), physical=identity(s))
def save(path, raw, mode=0o644):
 path.parent.mkdir(parents=True, exist_ok=True)
 with path.open('xb') as out:
  out.write(raw); out.flush(); os.fsync(out.fileno())
 path.chmod(mode)
 need(read(path)[0] == raw, 'whole saved readback')
def relative(name):
 p = PurePosixPath(name)
 need(type(name) is str and name and not p.is_absolute() and '..' not in p.parts and '.' not in p.parts and p.as_posix() == name, 'closed relative path')
 return p

STEP = 0
def setup(argv, stdin=None, timeout=900):
 global STEP
 STEP += 1
 d = R / 'setup' / ('step-%03d' % STEP)
 d.mkdir()
 save(d / 'request.json', enc(dict(argv=argv, cwd=str(R), timeout_seconds=timeout, stdin=pin(stdin) if stdin is not None else None)))
 if stdin is not None: save(d / 'stdin', stdin)
 started = time.monotonic(); timed_out = False
 print('setup %03d: %s' % (STEP, argv[0]), flush=True)
 with (d / 'stdout').open('xb') as stdout, (d / 'stderr').open('xb') as stderr:
  p = subprocess.Popen(argv, cwd=R, stdin=subprocess.PIPE if stdin is not None else subprocess.DEVNULL, stdout=stdout, stderr=stderr, start_new_session=True)
  try:
   p.communicate(stdin, timeout=timeout)
  except subprocess.TimeoutExpired:
   timed_out = True
   try: os.killpg(p.pid, signal.SIGTERM)
   except ProcessLookupError: pass
   try: p.communicate(timeout=15)
   except subprocess.TimeoutExpired:
    try: os.killpg(p.pid, signal.SIGKILL)
    except ProcessLookupError: pass
    p.communicate()
  stdout.flush(); stderr.flush(); os.fsync(stdout.fileno()); os.fsync(stderr.fileno())
 stdout_raw = read(d / 'stdout')[0]; stderr_raw = read(d / 'stderr')[0]
 terminal = dict(argv=argv, pid=p.pid, exit_code=p.returncode, timed_out=timed_out, elapsed_seconds=time.monotonic()-started, stdout=pin(stdout_raw), stderr=pin(stderr_raw), stdout_EOF=True, stderr_EOF=True)
 save(d / 'terminal.json', enc(terminal))
 need(p.returncode == 0 and not timed_out, 'setup terminal: ' + json.dumps(terminal))
 return stdout_raw

class HashWriter:
 def __init__(self, output):
  self.output=output; self.sha=hashlib.sha256(); self.count=0
 def write(self, data):
  self.sha.update(data); self.count += len(data)
  return self.output.write(data)
 def flush(self): self.output.flush()

def archive():
 started = time.monotonic()
 target = R / 'archive'; target.mkdir()
 rows=[]; unique={}
 for prefix in ('actual', 'control', 'setup', 'source'):
  base=R/prefix
  if not base.exists(): continue
  for p in sorted(base.rglob('*')):
   if p.is_dir() and not p.is_symlink(): continue
   raw, row = read(p); row['path']=p.relative_to(R).as_posix(); relative(row['path'])
   rows.append(row)
   old=unique.setdefault(row['sha256'], p)
   need(read(old)[0] == raw, 'CAS duplicate complete bytes')
 need(rows, 'nonempty complete originals')
 manifest=dict(schema='heptatorch.fixed3924.checkout-H.complete-originals.v1', selected_roots=['actual','control','setup','source'], excluded_repository_git=True, repository_commit=COMMIT, upstream_archive_already_published=True, logical_files=len(rows), logical_bytes=sum(r['bytes'] for r in rows), unique_blobs=len(unique), files=rows)
 mraw=enc(manifest); save(target/'manifest.json',mraw)
 ap=target/'complete-originals.tar.gz'
 with ap.open('xb') as out:
  with gzip.GzipFile(filename='',mode='wb',compresslevel=6,fileobj=out,mtime=0) as gz:
   hw=HashWriter(gz)
   with tarfile.open(mode='w|',fileobj=hw,format=tarfile.USTAR_FORMAT) as tar:
    for name, raw in [('manifest.json',mraw)]:
     ti=tarfile.TarInfo(name); ti.size=len(raw); ti.mode=0o644; ti.mtime=0; tar.addfile(ti,io.BytesIO(raw))
    for digest,p in sorted(unique.items()):
     raw,_=read(p); need(hashlib.sha256(raw).hexdigest()==digest, 'full CAS before archive')
     ti=tarfile.TarInfo('blobs/'+digest); ti.size=len(raw); ti.mode=0o644; ti.mtime=0; tar.addfile(ti,io.BytesIO(raw))
   raw_tar=dict(bytes=hw.count,sha256=hw.sha.hexdigest())
  out.flush();os.fsync(out.fileno())
 # Independent full decompression reaches gzip CRC and EOF, including all tar padding.
 raw_hash=hashlib.sha256(); raw_count=0
 with gzip.open(ap,'rb') as gz:
  while True:
   chunk=gz.read(1024*1024)
   if not chunk: break
   raw_hash.update(chunk);raw_count+=len(chunk)
 need(dict(bytes=raw_count,sha256=raw_hash.hexdigest())==raw_tar,'whole raw tar CRC/EOF hash')
 bysha={}
 expected={'manifest.json'}|{'blobs/'+k for k in unique}
 with tarfile.open(ap,'r:gz') as tar:
  members=tar.getmembers()
  need(len(members)==len(expected) and {m.name for m in members}==expected,'closed complete CAS membership')
  for member in members:
   need(member.isfile() and member.mode==0o644 and member.mtime==0,'ordinary CAS member')
   raw=tar.extractfile(member).read()
   need(len(raw)==member.size,'whole member length')
   if member.name=='manifest.json':need(raw==mraw,'whole archived manifest')
   else:
    digest=member.name.split('/')[1]
    need(hashlib.sha256(raw).hexdigest()==digest and read(unique[digest])[0]==raw,'whole archived CAS original')
    bysha[digest]=pin(raw)
 for row in rows:
  p=R/row['path']; raw, now=read(p)
  need(now=={k:row[k] for k in ('bytes','sha256','mode','physical')},'all original byte/mode/identity unchanged')
  need(bysha[row['sha256']]==pin(raw),'every logical original joins archived bytes')
 aread=read(ap)[1]
 report=dict(schema='heptatorch.fixed3924.checkout-H.complete-archive-readback.v1',status='PASS_COMPLETE_ORIGINAL_BYTES_MODES_AND_CAS_READBACK',archive={k:aread[k] for k in ('bytes','sha256','mode','physical')},raw_tar=raw_tar,manifest=pin(mraw),logical_files=len(rows),logical_bytes=manifest['logical_bytes'],unique_blobs=len(unique),complete_member_readback=True,gzip_crc_and_eof=True,every_original_unchanged=True,elapsed_seconds=time.monotonic()-started)
 save(target/'readback.json',enc(report))
 return report

def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'Python -I -S -B with assertions')
 os.umask(0o022)
 (R/'setup').mkdir(exist_ok=False);(R/'control').mkdir(exist_ok=False)
 started=time.monotonic(); failure=None; public=None; terminal=None
 try:
  resources=dict(platform=platform.platform(),python=sys.version,python_executable=sys.executable,hostname=platform.node(),disk=shutil.disk_usage(R)._asdict(),meminfo=Path('/proc/meminfo').read_text(),boot_id=Path('/proc/sys/kernel/random/boot_id').read_text().strip())
  save(R/'setup'/'environment.json',enc(resources))
  setup(['git','clone','--no-checkout','--depth=1','--filter=blob:none','https://github.com/TrillionniumFoundation/HeptaTorch.git',str(REPO)])
  setup(['git','-C',str(REPO),'fetch','--depth=1','origin',COMMIT])
  profiles={}; wanted={}
  for kind,(directory,n,sha,count) in PROFILES.items():
   raw=setup(['git','-C',str(REPO),'show',COMMIT+':'+directory+'/profile.json'])
   need(pin(raw)==dict(bytes=n,sha256=sha),'fixed whole public profile '+kind)
   profile=json.loads(raw); need(len(profile['files'])==count,'entire frozen profile '+kind)
   profiles[kind]=profile
   wanted[directory+'/profile.json']=pin(raw)
   for row in profile['files']:
    relative(row['path'])
    if row['path'] in wanted:need(wanted[row['path']]=={k:row[k] for k in ('bytes','sha256')},'identical overlapping frozen input')
    wanted[row['path']]={k:row[k] for k in ('bytes','sha256')}
  patterns=['/'+name for name in sorted(wanted)]+['/'+WRAPPER+'/','/'+OLD_ARCHIVE+'/']
  setup(['git','-C',str(REPO),'sparse-checkout','init','--no-cone'])
  setup(['git','-C',str(REPO),'sparse-checkout','set','--no-cone','--stdin'],('\n'.join(patterns)+'\n').encode())
  setup(['git','-C',str(REPO),'checkout','--detach',COMMIT])
  head=setup(['git','-C',str(REPO),'rev-parse','HEAD']).decode().strip();need(head==COMMIT,'exact pinned Git checkout')
  clean=setup(['git','-C',str(REPO),'status','--porcelain=v1','--untracked-files=all']);need(clean==b'','clean checked out source')
  input_rows=[]
  for name,want in sorted(wanted.items()):
   raw,row=read(REPO/relative(name));need(pin(raw)==want,'entire frozen checkout input '+name);input_rows.append(dict(path=name,**row))
  for name,(n,sha) in sorted(WRAPPER_PINS.items()):
   raw,row=read(REPO/WRAPPER/name);need(pin(raw)==dict(bytes=n,sha256=sha),'exact published wrapper '+name);save(R/'source'/'entry'/name,raw,row['mode'])
  save(R/'setup'/'checkout.json',enc(dict(commit=COMMIT,repository=str(REPO),clean_porcelain=pin(clean),frozen_profile_inputs=input_rows,complete_old_archive_directory=OLD_ARCHIVE,source_checkout_is_new_physical_identity=True,qualification_transferred=False)))
  sp=REPO/'tools/current_runtime/scan_view_integration_v1/supervisor.py';sraw,_=read(sp)
  need(pin(sraw)==dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'),'whole original supervisor')
  save(R/'control'/'supervisor.py',sraw)
  argv=['make','-f',str(REPO/WRAPPER/'Makefile.inc'),'native-f64-matmul-checkout-reproduce','HT_FIXED3924_PYTHON='+sys.executable,'HT_F64_MATMUL_CHECKOUT_OUTPUT='+str(R/'actual')]
  save(R/'control'/'request.json',enc(dict(argv=argv,cwd=str(REPO),source_commit=COMMIT,supervisor=pin(sraw),timeout_seconds=24000,original_public_phases=14,original_native_phase_timeout_seconds=1200,original_per_tool_timeout_seconds=120,original_outer_native_cleanup_budget_seconds=60,additional_total1200_gate=False,collection_bound_exceeds_all_original_serial_phase_budgets=True)))
  module=importlib.util.module_from_spec(importlib.util.spec_from_file_location('fixed3924_H_original_supervisor',sp));exec(compile(sraw,str(sp),'exec'),module.__dict__)
  print('Running the unchanged public Make entry from the clean fixed Git checkout.',flush=True)
  terminal=module.execute(argv,R/'control',24000,cwd=REPO,mirror_stderr=False);save(R/'control'/'terminal.json',enc(terminal))
  need(terminal.get('exit_code')==0 and terminal.get('stdout_EOF') and terminal.get('stderr_EOF') and terminal.get('stderr_bytes')==0 and not terminal.get('forced_cleanup') and not terminal.get('cleanup_errors') and not terminal.get('running_descendants_after_cleanup'),'complete public process terminal')
  raw,_=read(R/'actual'/'build'/'report.json');public=json.loads(raw)
  need(public['status']=='PASS_SOURCE_NATIVE_COLD_PAIR_AND_363_CASES' and public['numerical_cases']==363 and public['tool_processes']==64 and public['units_per_build']==31 and public['compared_native_products']==34 and public['native']==IMAGE,'complete original public pair and 363 cases')
  need(public['all_inputs_unchanged'] and not public['old_physical_qualification_transferred'] and not public['default_runtime_promoted'] and not public['full_pytorch_rewrite_complete'],'finite actual qualification only')
  image=Path(public['binary']);need(pin(read(image)[0])==IMAGE and image==R/'actual'/'build'/'native-first'/'heptatorch','fresh exact physical native-first')
  save(R/'control'/'actual-result.json',enc(dict(status='PASS_ACTUAL_CHECKOUT_SOURCE_PAIR_AND_363',public_report=pin(raw),public_summary={k:public[k]for k in('status','numerical_cases','tool_processes','units_per_build','compared_native_products','native')},new_native=read(image)[1])))
 except BaseException:
  failure=traceback.format_exc()
  save(R/'control'/'failure.json',enc(dict(status='FAIL_ACTUAL_OR_SETUP',traceback=failure,qualification_transferred=False)))
 archive_report=None
 try:
  archive_report=archive()
 except BaseException:
  archive_failure=traceback.format_exc()
  save(R/'archive-failure.json',enc(dict(status='FAIL_COMPLETE_ARCHIVAL',traceback=archive_failure)))
  if failure is None:failure=archive_failure
 result=dict(schema='heptatorch.fixed3924.checkout-H.sealed-actual.v1',status='PASS_CLEAN_CHECKOUT_SOURCE_PAIR_363_AND_COMPLETE_ARCHIVE'if failure is None else'FAIL_WITH_PRESERVED_AVAILABLE_ORIGINALS',repository_commit=COMMIT,original_public_entry_unchanged=True,original_phase_limits_unchanged=True,qualification_transferred=False,default_runtime_promoted=False,full_pytorch_rewrite_complete=False,elapsed_seconds=time.monotonic()-started,public_status=public.get('status')if public else None,terminal_exit_code=terminal.get('exit_code')if terminal else None,archive=archive_report,failure=failure)
 save(R/'result.json',enc(result));print(json.dumps(result,sort_keys=True),flush=True)
 return int(failure is not None)
if __name__=='__main__':raise SystemExit(main())

