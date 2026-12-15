import hashlib,importlib.util,json,sys
from pathlib import Path
R=Path('/tmp/heptatorch_combined_scatter2393_source_cold_ci_v1')
repo=R/'repository'
p=repo/'tests/current_runtime_process.py'
assert hashlib.sha256(p.read_bytes()).hexdigest()=='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'
spec=importlib.util.spec_from_file_location('combined2393_new_SOURCE_original_supervisor',p)
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
out=R/'source-only-supervision-v1';out.mkdir()
command=[sys.executable,'-I','-S','-B',str(repo/'tools/ci/combined_scatter2393_source_cold_v1/run.py'),
 '--repository',str(repo),'--output',str(R/'source-only-preflight-v1'),
 '--node','/opt/codex/runtimes/codex-primary-runtime/dependencies/node/bin/node',
 '--source-lock-sha256','0ddd77a21d040ba0ec7a3d80ea3a49c86873c2bc998c3a01779d912afb20a2fd','--source-only']
receipt=m.execute(command,out,300,cwd=repo)
print(json.dumps(receipt,sort_keys=True))
assert receipt.get('exit_code')==0 and receipt['stdout_EOF'] and receipt['stderr_EOF'] and receipt['stderr_bytes']==0
assert not any(receipt.get(k) for k in ('forced_cleanup','execution_error','cleanup_errors','running_descendants_after_cleanup'))
