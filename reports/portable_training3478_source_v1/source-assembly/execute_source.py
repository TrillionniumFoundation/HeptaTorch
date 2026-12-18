import argparse,hashlib,json,os,resource,shutil,subprocess,sys,time
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--name',required=True);p.add_argument('--output-parent',type=Path);a=p.parse_args()
r=Path(__file__).resolve().parent;package=r/'package-v3/tools/current_runtime/portable_training3478_source_v1';out=(a.output_parent or r)/('actual-materialization-'+a.name);logs=r/('actual-source-execution-'+a.name);logs.mkdir(exist_ok=False)
executed=logs/'executed-producers';executed.mkdir()
for name in ['materialize.py','common.py','admission.py','inputs.json']:shutil.copy2(package/name,executed/name)
argv=[sys.executable,'-I','-S','-B',str(package/'materialize.py'),'--output',str(out),'--expected-lock-sha256',hashlib.sha256((package/'inputs.json').read_bytes()).hexdigest()]
(logs/'request.json').write_text(json.dumps({'argv':argv,'cwd':'/tmp','timeout_seconds':1200,'scope':'SOURCE_ONLY'},indent=2)+'\n')
t=time.monotonic()
with (logs/'stdout').open('xb')as stdout,(logs/'stderr').open('xb')as stderr:
 proc=subprocess.Popen(argv,cwd='/tmp',stdout=stdout,stderr=stderr,env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1'})
 try:code=proc.wait(timeout=1200);timedout=False
 except subprocess.TimeoutExpired:proc.kill();code=proc.wait();timedout=True
result={'argv':argv,'pid':proc.pid,'exit_code':code,'timed_out':timedout,'seconds':time.monotonic()-t,'maximum_child_rss_kib':resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss,'stdout_EOF':True,'stderr_EOF':True,'stdout_bytes':(logs/'stdout').stat().st_size,'stderr_bytes':(logs/'stderr').stat().st_size,'scope':'SOURCE_ONLY'}
(logs/'terminal.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n');print(json.dumps(result),flush=True)
