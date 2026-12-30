from pathlib import Path
import hashlib,json,resource,signal,subprocess,time
N=Path(__file__).resolve().parent
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def main():
    d=N/'checks-local-v1';d.mkdir()
    def limits():
        resource.setrlimit(resource.RLIMIT_CPU,(180,180))
        resource.setrlimit(resource.RLIMIT_AS,(1536*1024*1024,1536*1024*1024))
        signal.alarm(210)
    start=time.perf_counter()
    with (d/'stdout.log').open('xb') as out,(d/'stderr.log').open('xb') as err:
        r=subprocess.run(['python','-B',str(N/'CHECK_LOGICAL_NOT.py')],stdout=out,stderr=err,preexec_fn=limits,timeout=220)
    u=resource.getrusage(resource.RUSAGE_CHILDREN)
    fact={'schema':'r54.logical-not.local-source-cut-process.v1','exit_code':r.returncode,'success':r.returncode==0,
          'elapsed_seconds':time.perf_counter()-start,'cpu_seconds':u.ru_utime+u.ru_stime,'maxrss_kib':u.ru_maxrss,
          'limits':{'cpu_seconds':180,'alarm_seconds':210,'outer_seconds':220,'as_bytes':1536*1024*1024},
          'checker':pin((N/'CHECK_LOGICAL_NOT.py').read_bytes()),'vm':pin((N/'HIA_VM.py').read_bytes()),
          'stdout':pin((d/'stdout.log').read_bytes()),'stderr':pin((d/'stderr.log').read_bytes()),
          'H_process':False,'native_execution':False,'Torch_execution':False}
    (d/'PROCESS.json').write_text(json.dumps(fact,sort_keys=True,indent=2)+'\n')
    print(json.dumps(fact,sort_keys=True));print((d/'stdout.log').read_text());print((d/'stderr.log').read_text())
if __name__=='__main__':main()
