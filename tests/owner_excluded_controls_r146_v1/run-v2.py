from pathlib import Path
import hashlib, importlib.util, json, sys
R=Path('/dev/shm/heptatorch-owner-control-r146-v2-preparation')
S=Path('/dev/shm/heptatorch-native-gap-r5-r138-source-recovery-r142-v1/repository/tools/current_runtime/canonical3335_r137_v1/process.py')
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
assert sha(R/'probe.py')=='a896bddd46e244873e1a7ca65fa24b54bb3a896fb56652057d2f039e4895c281'
assert sha(R/'config.json')=='ece3a5f2cf1de8319cad9a7ad423104f555f1f4b2698e8ed5406c0d46eb04ea6'
assert sha(S)=='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'
sp=importlib.util.spec_from_file_location('complete_original_control_process',S);P=importlib.util.module_from_spec(sp);sp.loader.exec_module(P)
C=json.loads((R/'config.json').read_bytes());proof=C['new_test_expectation_derivation']
old=Path('/dev/shm/heptatorch-owner-control-r146-preparation/probe.py').read_text()
assert hashlib.sha256(old.encode()).hexdigest()=='5f0c7faaaa3e73acd7ec6f5cf1264e3f052db24181df221e3df2d705f945267b'
current=(R/'probe.py').read_text()
for edit in reversed(proof['edits']):
 at=edit['offset'];assert current[at:at+len(edit['after'])]==edit['after']
 current=current[:at]+edit['before']+current[at+len(edit['after']):]
assert current==old
first=proof['first_run_report'];raw=Path(first['path']).read_bytes()
assert len(raw)==first['pin']['bytes'] and hashlib.sha256(raw).hexdigest()==first['pin']['sha256']
assert all(x['mode']=='mixed_freed_then_retain' for x in C['cases']) and len(C['cases'])==4
logs=R/'outer-v2';logs.mkdir(exist_ok=False)
argv=[sys.executable,'-I','-S','-B',str(R/'probe.py'),str(R/'config.json')]
(logs/'request.json').write_text(json.dumps(dict(argv=argv,cwd=str(R),timeout_seconds=1800),indent=2)+'\n')
t=P.execute(argv,logs,1800,cwd=R,mirror_stderr=True)
(logs/'terminal.json').write_text(json.dumps(t,sort_keys=True,indent=2)+'\n')
for ch in ('stdout','stderr'):
 raw=(logs/('runner.'+ch)).read_bytes()
 assert len(raw)==t[ch+'_bytes'] and hashlib.sha256(raw).hexdigest()==t[ch+'_sha256']
print(json.dumps(t,sort_keys=True),flush=True)
assert t['stdout_EOF'] and t['stderr_EOF'] and not any(t.get(k) for k in ('timed_out','execution_error','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup'))
raise SystemExit(t['exit_code'])
