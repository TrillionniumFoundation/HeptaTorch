import ast,hashlib,json,os,resource,runpy,signal,stat,sys,time
from pathlib import Path
root=Path("/private/tmp/heptatorch-source-current4483-primitive-equivalence-v1")
payload=json.loads(sys.stdin.buffer.read())
def pin(b): return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def check(text,want):
 b=text.encode(); assert pin(b)==want; return b
controller=check(payload["controller"],payload["controller_pin"])
inputs=check(payload["input"],payload["input_pin"])
ast.parse(controller); compile(controller,"CHECK_CURRENT4483_WORD_PRIMITIVE_EQUIVALENCE.v1.py","exec")
root.mkdir(exist_ok=False)
for name,data in [("CHECK_CURRENT4483_WORD_PRIMITIVE_EQUIVALENCE.v1.py",controller),("FIXED_PRIMITIVE_SOURCE_INPUTS.json",inputs)]:
 with (root/name).open("xb") as f: f.write(data)
 assert (root/name).read_bytes()==data
limits={"requested_CPU_seconds":15,"requested_alarm_seconds":30,"outer_timeout_seconds":35,"requested_AS_bytes":2147483648,
        "initial_CPU":list(resource.getrlimit(resource.RLIMIT_CPU)),"initial_AS":list(resource.getrlimit(resource.RLIMIT_AS)),
        "platform":sys.platform,"Python":sys.version,"Linux_aggregate_cgroup_qualification":False,
        "original_SOURCE_budget_unchanged":{"inner_seconds":180,"outer_seconds":420,"memory_bytes":2147483648}}
resource.setrlimit(resource.RLIMIT_CPU,(15,15))
signal.signal(signal.SIGALRM,lambda signum,frame: (_ for _ in ()).throw(TimeoutError("primitive source diagnostic alarm")))
signal.alarm(30)
try:
 resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648)); limits["AS_request_enforced"]=True
except (OSError,ValueError) as exc:
 limits["AS_request_enforced"]=False;limits["AS_rejection"]={"type":type(exc).__name__,"message":str(exc)}
limits["actual_CPU"]=list(resource.getrlimit(resource.RLIMIT_CPU));limits["actual_AS"]=list(resource.getrlimit(resource.RLIMIT_AS))
(root/"OBSERVED_LIMITS.json").write_bytes((json.dumps(limits,sort_keys=True,separators=(",",":"))+"\n").encode())
start=time.monotonic();cpu=time.process_time();status="failed"
try:
 sys.argv=[str(root/"CHECK_CURRENT4483_WORD_PRIMITIVE_EQUIVALENCE.v1.py"),
 "--input",str(root/"FIXED_PRIMITIVE_SOURCE_INPUTS.json"),
 "--runtime","/private/tmp/heptatorch-source-current4483-core-integration-v1/inputs/runtime.hepta",
 "--semantic33","/private/tmp/heptatorch-source-current4483-core-integration-v1/source-construction-diagnostic-v2/CURRENT4483_SEMANTIC_VIEW.hepta",
 "--output",str(root/"actual")]
 runpy.run_path(sys.argv[0],run_name="__main__")
 status="passed"
finally:
 signal.alarm(0)
 result={"status":status,"elapsed_seconds":time.monotonic()-start,"CPU_seconds":time.process_time()-cpu,
 "rusage_maxrss_bytes":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,"observed_limits":limits,
 "native_executed":False,"original_Owner_model_executed":False,"Core_models_started":False,"SOURCE_qualification":None}
 (root/"WRAPPER_RESULT.json").write_bytes((json.dumps(result,sort_keys=True,separators=(",",":"))+"\n").encode())
 print(json.dumps({"wrapper_result":str(root/"WRAPPER_RESULT.json"),"status":status},sort_keys=True))
