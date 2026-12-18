from pathlib import Path
import hashlib,importlib.util,json,os,shutil,stat,sys
CFG=json.loads(sys.stdin.read())
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import source_check
source_inputs_before=source_check.source_inputs()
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
source_check.validate_configuration(CFG)
assert CFG['controller_code']==read(Path(__file__)).decode('utf-8')
(R/'controller.py').write_text(CFG.pop('controller_code'))
save(R/'request.json',CFG)
script=Path(CFG['controller']);fixtures=Path(CFG['fixture_root'])
assert pin(read(script))==CFG['runner']
assert pin(read(script.parent/'fixture-lock.json'))==CFG['lock']
admission=source_check.admission_module()
profile_raw=read(CFG['profile_path'])
assert pin(profile_raw)['sha256']==CFG['profile_sha256']
cold_before=admission.admit(Path(CFG['paired']),Path(CFG['profile_path']),CFG['profile_sha256'])
save(R/'complete-cold-before.json',cold_before)
(R/'observed-execution-profile.json').write_bytes(profile_raw)
q=json.loads(profile_raw)
assert q['source']==cold_before['source'] and q['native']==cold_before['native']
assert q['functions']==3271 and q['math_profile']=='avx2_ha'
CFG['build']=str(Path(CFG['paired'])/'native-first')
CFG['identity']=dict(math_profile=q['math_profile'],functions=q['functions'],source_sha256=cold_before['source']['sha256'],native_sha256=cold_before['native']['sha256'])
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
assert read(process)==raw and pin(read(script))==CFG['runner'] and read(CFG['profile_path'])==profile_raw
cold_after=admission.admit(Path(CFG['paired']),Path(CFG['profile_path']),CFG['profile_sha256'])
save(R/'complete-cold-after.json',cold_after)
assert cold_after==cold_before
assert source_check.source_inputs()==source_inputs_before
save(R/'complete-source-inputs.json',source_inputs_before)
complete=t['started'] and t['stdout_EOF'] and t['stderr_EOF'] and not any(t.get(k) for k in ('timed_out','execution_error','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup'))
assert complete
report=R/'native257'/'summary.json'
summary=dict(status='PASS_COMPLETE_CURRENT_IMAGE_ORIGINAL257' if t['exit_code']==0 and t['stderr_bytes']==0 else 'FAIL_CURRENT_IMAGE_ORIGINAL257',identity=CFG['identity'],actual_terminal=t,report=pin(read(report)) if report.exists() else None,prior_image_qualification_transferred=False,full_pytorch_rewrite_complete=False)
summary.update(schema='heptatorch.training-rankn3271.original257.complete-native.v1',complete_original_generic_controller_unchanged=True,complete_original_fixture_and_reference_predicates_unchanged=True,complete_cold_before=pin(read(R/'complete-cold-before.json')),complete_cold_after=pin(read(R/'complete-cold-after.json')),complete_original_controller_inverse=True,all_complete_inputs_unchanged=True)
save(R/'report.json',summary)
print(json.dumps({k:summary[k] for k in ('status','identity','report')},sort_keys=True),flush=True)
raise SystemExit(t['exit_code'] if t['exit_code'] else int(t['stderr_bytes']!=0))
