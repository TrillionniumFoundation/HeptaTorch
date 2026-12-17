from pathlib import Path
import subprocess,sys,time,json,hashlib
root=Path(__file__).resolve().parent
argv=[sys.executable,'-I','-S','-B',str(root/'model.py')]
start=time.monotonic()
with (root/'stdout').open('xb') as out,(root/'stderr').open('xb') as err:
 p=subprocess.run(argv,stdout=out,stderr=err,timeout=180)
record={'schema':'heptatorch.independent-integer-model.process.v1','argv':argv,'exit_code':p.returncode,'timed_out':False,'stdout_eof':True,'stderr_eof':True,'elapsed_seconds':time.monotonic()-start,'native_HIA_executed':False,'Torch_executed':False}
for name in ('stdout','stderr'):
 raw=(root/name).read_bytes();record[name]={'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
(root/'terminal.json').write_text(json.dumps(record,indent=2,sort_keys=True)+'\n')
print(json.dumps(record,sort_keys=True))
sys.exit(p.returncode)
