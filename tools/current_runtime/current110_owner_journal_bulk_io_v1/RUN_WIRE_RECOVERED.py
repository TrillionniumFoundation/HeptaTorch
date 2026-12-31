import hashlib,json,subprocess,time
from pathlib import Path
root=Path("/workspace/heptatorch-root-owner-journal-bulk-io-recovered-v1")
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
script=root/'BENCHMARK_WIRE.py';native=root/'restored/native-build/heptatorch'
before={str(p):pin(p.read_bytes())for p in(script,native)}
command=['python3','-I','-S','-B',str(script),'--zip','/workspace/heptatorch-precision-capacity-repaired-run-52901716347/durable-recovery/complete.zip','--native',str(native),'--output',str(root/'wire-recovered-actual-v1'),'--rounds','2']
start=time.monotonic()
try:
 p=subprocess.run(command,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=420);code=p.returncode;out=p.stdout;err=p.stderr;timed_out=False
except subprocess.TimeoutExpired as ex:
 code=None;out=ex.stdout or b'';err=ex.stderr or b'';timed_out=True
(root/'wire-recovered.stdout.log').write_bytes(out);(root/'wire-recovered.stderr.log').write_bytes(err)
report={'command':command,'exit_code':code,'timed_out':timed_out,'elapsed_seconds':time.monotonic()-start,'stdout':pin(out),'stderr':pin(err),'inputs':before,'complete_final_inputs_unchanged':all(pin(Path(n).read_bytes())==v for n,v in before.items()),'outer_seconds':420,'new_native_execution':True,'diagnostic_only':True,'original3043_qualification':None,'recovered_after_executor_replacement':True,'prior_execution_state':'STARTED_RESULT_NOT_RETRIEVED_BEFORE_EXECUTOR_REPLACEMENT','prior_result_attribution':None}
(root/'WIRE_RECOVERED_PROCESS.json').write_bytes(enc(report));print(json.dumps(report,sort_keys=True))
raise SystemExit(0 if code==0 and not timed_out and not err and report['complete_final_inputs_unchanged']else 1)
