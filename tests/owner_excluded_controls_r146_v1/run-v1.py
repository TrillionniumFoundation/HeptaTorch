from pathlib import Path
import hashlib, importlib.util, json, sys
R=Path('/dev/shm/heptatorch-owner-control-r146-preparation')
S=Path('/dev/shm/heptatorch-native-gap-r5-r138-source-recovery-r142-v1/repository/tools/current_runtime/canonical3335_r137_v1/process.py')
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
assert sha(R/'probe.py')=='5f0c7faaaa3e73acd7ec6f5cf1264e3f052db24181df221e3df2d705f945267b'
assert sha(R/'config.json')=='baea710036ac57d95235286b9babdce97987b57215c88f1c68d9ac1405e4e6b0'
assert sha(S)=='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'
sp=importlib.util.spec_from_file_location('complete_original_control_process',S);P=importlib.util.module_from_spec(sp);sp.loader.exec_module(P)
logs=R/'outer-v1';logs.mkdir(exist_ok=False)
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
