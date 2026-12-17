#!/usr/bin/env python3
"""Preserve the full new image and every failed and successful native scope."""
import hashlib,importlib.util,json
from pathlib import Path
W=Path('/workspace/scratch/26f138161a0c/heptatorch-native-mixed3130-r121-v1')
T=Path('/tmp/heptatorch-native-r4-tanh3136-r122-v2')
M=Path('/dev/shm/heptatorch-native-r4-tanh3136-mixed48-r122-v1')
SUP=W/'project/tests/current_runtime_process.py'
assert hashlib.sha256(SUP.read_bytes()).hexdigest()=='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'
spec=importlib.util.spec_from_file_location('original_capture_supervisor',SUP);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
out=W/'tanh3136-archive-process';out.mkdir(exist_ok=False)
archive=W/'HeptaTorch_Tanh_AVX2_HA3136_Cold_And_Actual168_48_r122_v2.zip'
cmd=['/usr/bin/python3','-I','-S','-B',str(W/'observer/archive.py'),'--root',str(T),'--output',str(archive)]
includes=[M,W/'repository',W/'observer',W/'project',W/'source',W/'reference-pins.json',W/'public3131-source/aggregate.hepta',W/'tanh3136-fixed168-native.py',W/'tanh3136-fixed168-native-v2.py',W/'tanh3136-fixed168-adapter-inverse.json',W/'tanh3136-actual-supervisor.py',W/'tanh3136-source-publication-map.json',Path(__file__),Path('/tmp/heptatorch-native-r4-tanh3132-isolated-r122-v1'),W/'tanh3132-controller',Path('/workspace/scratch/26f138161a0c/r122-tanh-target-profile/actual-normalized-reference.json'),Path('/workspace/scratch/26f138161a0c/r122-tanh-target-profile/repository/tests/f64_tanh_target_profile_r122_v1/cases.json')]
for p in includes:cmd+=['--include',str(p)]
receipt=m.execute(cmd,out,900,cwd=W)
(W/'tanh3136-archive-terminal.json').write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n')
assert receipt['exit_code']==0 and receipt['stdout_EOF'] and receipt['stderr_EOF'] and receipt['stderr_bytes']==0 and not receipt['forced_cleanup'] and not receipt['cleanup_errors']
print(json.dumps(dict(status='PASS_COMPLETE_CAPTURE_SUPERVISOR',receipt=receipt)),flush=True)
