from pathlib import Path
import json,os,resource,runpy,signal,sys
ROOT=Path(__file__).resolve().parent
resource.setrlimit(resource.RLIMIT_CPU,(45,50))
resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456))
resource.setrlimit(resource.RLIMIT_FSIZE,(8388608,8388608))
os.nice(19)
signal.alarm(48)
observed=dict(schema='heptatorch.scalar-compact.local-resource-observation.v1',pid=os.getpid(),nice=os.getpriority(os.PRIO_PROCESS,0),cpu_seconds=resource.getrlimit(resource.RLIMIT_CPU),address_space_bytes=resource.getrlimit(resource.RLIMIT_AS),file_bytes=resource.getrlimit(resource.RLIMIT_FSIZE),alarm_seconds=48,aggregate_memory_max_claimed=False)
(ROOT/'diagnostic-control/RESOURCE_OBSERVATION.json').write_text(json.dumps(observed,sort_keys=True)+'\n')
runpy.run_path(str(ROOT/'CHECK_WITH_ORIGINAL_VM.py'),run_name='__main__')
