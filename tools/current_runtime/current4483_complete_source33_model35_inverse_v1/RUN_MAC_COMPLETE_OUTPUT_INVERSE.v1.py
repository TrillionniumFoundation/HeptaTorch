import ast,hashlib,json,resource,runpy,signal,sys,time
from pathlib import Path
root=Path("/private/tmp/heptatorch-source-current4483-complete-output-inverse-v1")
payload=json.loads(sys.stdin.buffer.read())
raw=payload["controller"].encode()
assert {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}==payload["pin"]
ast.parse(raw);compile(raw,"RESTORE_COMPLETE_SOURCE33_AND_MODEL35_OUTPUTS.v1.py","exec")
root.mkdir(exist_ok=False)
path=root/"RESTORE_COMPLETE_SOURCE33_AND_MODEL35_OUTPUTS.v1.py"
with path.open("xb") as stream: stream.write(raw)
assert path.read_bytes()==raw
limits={"requested_CPU_seconds":60,"requested_alarm_seconds":90,"outer_timeout_seconds":90,
 "requested_AS_bytes":2147483648,"platform":sys.platform,"Python":sys.version,
 "initial_CPU":list(resource.getrlimit(resource.RLIMIT_CPU)),"initial_AS":list(resource.getrlimit(resource.RLIMIT_AS)),
 "set_get_CPU_is_not_independent_enforcement_proof":True,
 "Linux_aggregate_cgroup_qualification":False,
 "original_SOURCE_budget_unchanged":{"inner_seconds":180,"outer_seconds":420,"memory_bytes":2147483648}}
resource.setrlimit(resource.RLIMIT_CPU,(60,60))
signal.signal(signal.SIGALRM,lambda signum,frame: (_ for _ in ()).throw(TimeoutError("source projection diagnostic alarm")))
signal.alarm(90)
try:
 resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));limits["AS_set_request_accepted"]=True
except (OSError,ValueError) as exc:
 limits["AS_set_request_accepted"]=False;limits["AS_rejection"]={"type":type(exc).__name__,"message":str(exc)}
limits["actual_CPU_readback"]=list(resource.getrlimit(resource.RLIMIT_CPU))
limits["actual_AS_readback"]=list(resource.getrlimit(resource.RLIMIT_AS))
(root/"OBSERVED_LIMITS.json").write_bytes((json.dumps(limits,sort_keys=True,separators=(",",":"))+"\n").encode())
start=time.monotonic();cpu=time.process_time();status="failed"
try:
 sys.argv=[str(path),
 "--runtime","/private/tmp/heptatorch-source-current4483-core-integration-v1/inputs/runtime.hepta",
 "--source33-proof","/private/tmp/heptatorch-source-current4483-core-integration-v1/source-construction-diagnostic-v2/COMPLETE_SOURCE_RELATION.json.zlib",
 "--model35-proof","/private/tmp/heptatorch-source-current4483-model35-v1/actual/COMPLETE_TWO_PRIMITIVE_SOURCE_PROJECTION.json.zlib",
 "--source33-report","/private/tmp/heptatorch-source-current4483-core-integration-v1/source-construction-diagnostic-v2/REPORT.json",
 "--model35-report","/private/tmp/heptatorch-source-current4483-model35-v1/actual/REPORT.json",
 "--parser","/private/tmp/heptatorch-source-current4483-core-integration-v1/inputs/ACTIVE_SOURCE_BUILDER.py",
 "--verify-original-entities","--output",str(root/"actual")]
 runpy.run_path(str(path),run_name="__main__")
 assert time.process_time()<=60 and time.monotonic()-start<90,"actual CPU or elapsed resource boundary exceeded"
 assert sys.platform=="darwin" and resource.getrusage(resource.RUSAGE_SELF).ru_maxrss<=2147483648,"actual Mac RSS exceeds2GiB"
 status="passed-source-diagnostic-only"
finally:
 signal.alarm(0)
 result={"status":status,"elapsed_seconds":time.monotonic()-start,
 "stage_CPU_seconds":time.process_time()-cpu,"total_process_CPU_seconds":time.process_time(),
 "rusage_maxrss_bytes":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,"observed_limits":limits,
 "original_VM_changed":False,"original_Owner_model_executed":False,"Core_models_started":False,
 "native_executed":False,"Core_grant":False,"SOURCE_qualification":None}
 (root/"WRAPPER_RESULT.json").write_bytes((json.dumps(result,sort_keys=True,separators=(",",":"))+"\n").encode())
 print(json.dumps({"wrapper_result":str(root/"WRAPPER_RESULT.json"),"status":status},sort_keys=True))
