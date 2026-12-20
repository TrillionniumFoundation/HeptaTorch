"""Execute the independent NG to_command source-domain proof and retain it whole."""
from pathlib import Path
import gzip,hashlib,json,os,sys,time,types,traceback
Q=Path(__file__).resolve().parent
S=Path('/run/heptatorch-original35-ng-adapters-v2/complete-frozen-sources-v1')
P=S/'helpers/tools/current_runtime/successor_admission/command_domains_v1'
N=Path('/run/heptatorch-original35-ng-adapters-v2/NG-complete-source-archive-v1/extracted/artifact-0/runtime.hepta')
O=Path('/run/heptatorch-ng3951-command-domain-v1/to-command-v1')
def sha(b):return hashlib.sha256(b).hexdigest()
def main():
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
 O.mkdir(parents=True,exist_ok=False);inputs={}
 def bind(p,pin=None):
  p=Path(p);s=p.stat();b=p.read_bytes();t=p.stat();fields=('st_dev','st_ino','st_size','st_mode','st_mtime_ns','st_ctime_ns')
  assert all(getattr(s,x)==getattr(t,x)for x in fields)and(pin is None or sha(b)==pin)
  r=dict(bytes=len(b),sha256=sha(b),mode=t.st_mode&0o7777)
  assert str(p)not in inputs or inputs[str(p)]==r
  inputs[str(p)]=r;return b
 def module(p,name):
  m=types.ModuleType(name);m.__file__=str(p);sys.modules[name]=m
  exec(compile(bind(p),str(p),'exec',dont_inherit=True,optimize=0),m.__dict__);return m
 at=time.monotonic();report=dict(schema='heptatorch.ng3951.to-command-proof-execution.v1',native_executed=False)
 try:
  bind(Path(__file__).resolve());api=module(P/'api.py','NG_to_command_original_api');M,C,G,contents=api.load(bind)
  proof=module(Q/'source/to_command_ng.py','NG_to_command_actual_body_checker').prove(bind(N),bind(S/'native-source/runtime.hepta'),bind(S/'native-source/canonical800.hepta'),C)
  report.update(status='PASS',proof=proof)
 except BaseException as error:report.update(status='FAIL',error=repr(error),traceback=traceback.format_exc())
 for path,row in list(inputs.items()):bind(Path(path),row['sha256'])
 report.update(elapsed_seconds=time.monotonic()-at,inputs=inputs,all_inputs_unchanged=True)
 data=(json.dumps(report,sort_keys=True,indent=2)+'\n').encode()
 with (O/'report.json').open('xb')as f:f.write(data)
 archive=Q/'to-command-v1-report.json.gz'
 with archive.open('xb')as f:
  with gzip.GzipFile(filename='',fileobj=f,mode='wb',mtime=0,compresslevel=6)as z:z.write(data)
  f.flush();os.fsync(f.fileno())
 assert gzip.decompress(archive.read_bytes())==data
 summary=dict(status=report['status'],elapsed_seconds=report['elapsed_seconds'],native_executed=False,report=dict(bytes=len(data),sha256=sha(data)),archive=dict(bytes=archive.stat().st_size,sha256=sha(archive.read_bytes())))
 if 'error'in report:summary['error']=report['error']
 else:summary['cases']=proof['cases']
 with (Q/'to-command-v1-summary.json').open('x')as f:json.dump(summary,f,sort_keys=True,indent=2);f.write('\n')
 print(json.dumps(summary,sort_keys=True));return int(report['status']!='PASS')
if __name__=='__main__':raise SystemExit(main())
