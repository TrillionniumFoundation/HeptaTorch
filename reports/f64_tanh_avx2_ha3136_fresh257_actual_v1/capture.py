#!/usr/bin/env python3
import hashlib,importlib.util,json
from pathlib import Path
W=Path('/workspace/scratch/26f138161a0c/heptatorch-native-mixed3130-r121-v1')
R=Path('/tmp/heptatorch-native-r4-3136-fresh257-r123-v1')
C=Path('/tmp/heptatorch-native-r4-3136-fresh257-capture-r123-v1')
B=Path('/tmp/heptatorch-native-r4-tanh3136-r122-v2/paired/native-first')
D=Path('/workspace/scratch/26f138161a0c/r123-fixed257-reference')
S=R/'original-inputs/process.py'
assert hashlib.sha256(S.read_bytes()).hexdigest()=='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'
spec=importlib.util.spec_from_file_location('original_fresh257_capture_supervisor',S);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
C.mkdir(exist_ok=False);logs=C/'capture-process';logs.mkdir()
cmd=['/usr/bin/python3','-I','-S','-B',str(W/'observer/archive.py'),'--root',str(R),'--output',str(C/'HeptaTorch_Tanh_AVX2_HA3136_FreshDesktop257_Complete_r123_v1.zip')]
for p in [B/'runtime.hepta',B/'heptatorch',B/'build.json',Path(__file__),W/'observer/archive.py',D/'actual-summary.json',D/'actual-suite.json',D/'actual-eleven.json',D/'actual-terminal.json',D/'remote-publication-map.json',D/'repository']:
    cmd+=['--include',str(p)]
receipt=m.execute(cmd,logs,900,cwd=W)
(C/'capture-terminal.json').write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n')
assert receipt['exit_code']==0 and receipt['stdout_EOF'] and receipt['stderr_EOF'] and receipt['stderr_bytes']==0 and not receipt['forced_cleanup'] and not receipt['cleanup_errors']
print(json.dumps(dict(status='PASS',receipt=receipt)),flush=True)
