from pathlib import Path
import hashlib,importlib.util,json,os,shutil,stat,sys
CFG=json.loads(sys.stdin.read())
os.umask(0o022)
R=Path(CFG['root']);R.mkdir(exist_ok=False)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(p,x):
 with p.open('x') as f:f.write(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def read(p):
 p=Path(p);a=p.lstat()
 assert stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink()
 raw=p.read_bytes();b=p.lstat()
 assert all(getattr(a,k)==getattr(b,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns'))
 return raw
(R/'controller.py').write_text(CFG.pop('controller_code'))
save(R/'request.json',CFG)
script=Path(CFG['controller']);fixtures=Path(CFG['fixture_root'])
assert pin(read(script))==CFG['runner']
assert pin(read(script.parent/'fixture-lock.json'))==CFG['lock']
paired=read(CFG['paired_identity_path']);assert pin(paired)==CFG['paired_identity']
(R/'paired-build-identity.json').write_bytes(paired)
q=json.loads(paired)
assert q['status']=='PASS_COMPLETE_PAIRED_COLD_BUILD_ONLY' and q['actual_terminal']['exit_code']==0
assert q['source']['sha256']==CFG['identity']['source_sha256'] and q['native']['sha256']==CFG['identity']['native_sha256']
assert q['functions']==CFG['identity']['functions'] and q['math_profile']==CFG['identity']['math_profile']
save(R/'identity.json',CFG['identity'])
process=fixtures/'process.py';raw=read(process)
assert pin(raw)==dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523')
s=importlib.util.spec_from_file_location('original_process',process);P=importlib.util.module_from_spec(s);s.loader.exec_module(P)
save(R/'resource-before.json',dict(disk_free=shutil.disk_usage(R).free,meminfo=Path('/proc/meminfo').read_text()))
assert shutil.disk_usage(R).free>=2*1024**3
argv=[sys.executable,'-I','-S','-B',str(script),'--source-root',str(fixtures),'--reference-root',CFG['reference_root'],'--build',CFG['build'],'--identity',str(R/'identity.json'),'--output',str(R/'native257')]
logs=R/'process';logs.mkdir()
save(R/'original257-argv.json',dict(argv=argv,cwd=str(fixtures),timeout_seconds=21600))
t=P.execute(argv,logs,21600,cwd=fixtures,mirror_stderr=True)
save(R/'terminal.json',t)
for ch in ('stdout','stderr'):
 assert pin(read(logs/('runner.'+ch)))==dict(bytes=t[ch+'_bytes'],sha256=t[ch+'_sha256'])
assert read(process)==raw and pin(read(script))==CFG['runner'] and read(CFG['paired_identity_path'])==paired
complete=t['started'] and t['stdout_EOF'] and t['stderr_EOF'] and not any(t.get(k) for k in ('timed_out','execution_error','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup'))
assert complete
report=R/'native257'/'summary.json'
summary=dict(status='PASS_COMPLETE_CURRENT_IMAGE_ORIGINAL257' if t['exit_code']==0 and t['stderr_bytes']==0 else 'FAIL_CURRENT_IMAGE_ORIGINAL257',identity=CFG['identity'],actual_terminal=t,report=pin(read(report)) if report.exists() else None,prior_image_qualification_transferred=False,full_pytorch_rewrite_complete=False)
save(R/'report.json',summary)
print(json.dumps({k:summary[k] for k in ('status','identity','report')},sort_keys=True),flush=True)
raise SystemExit(t['exit_code'] if t['exit_code'] else int(t['stderr_bytes']!=0))
