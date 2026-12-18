import importlib.util
import json
from pathlib import Path
import sys

R = Path('/dev/shm/heptatorch-portable3478-int64-c10d-v1')
P = R / 'repository/tools/current_runtime/portable_training3478_int64_source_v1'
OLD = Path('/workspace/scratch/c10d27f434b9/portable3478-cold-c10d-v2')
spec = importlib.util.spec_from_file_location('e891_controls_capture_common', P / 'common.py')
C = importlib.util.module_from_spec(spec)
exec(compile((P/'common.py').read_bytes(), str(P/'common.py'), 'exec'), C.__dict__)
K, _ = C.bootstrap(OLD/'repository/tools/current_runtime/portable_training3478_cold_v1', 'bd9ee65324e2e175c111776d123984c9a84c6cd4d9b34ff55a80ffc827fda6fe')
argv = [sys.executable,'-I','-S','-B',str(R/'source-controls.py'),'--consumer',str(P),'--parent-consumer',str(OLD/'repository/tools/current_runtime/portable_training3478_cold_v1'),'--producer',str(R/'fixed-successor-module'),'--parent-prepared',str(OLD/'fresh-source-v6'),'--expected-lock','bd9ee65324e2e175c111776d123984c9a84c6cd4d9b34ff55a80ffc827fda6fe','--output',str(R/'source-controls-v2')]
result=C.stage(K,argv,Path('/tmp'),R/'source-controls-v2-supervisor')
print(json.dumps({'exit_code':result['exit_code'],'stdout_EOF':result['stdout_EOF'],'stderr_EOF':result['stderr_EOF'],'elapsed_seconds':result['elapsed_seconds'],'scope':'Python-only source/synthetic controls; zero HIA/Torch'},sort_keys=True),flush=True)
