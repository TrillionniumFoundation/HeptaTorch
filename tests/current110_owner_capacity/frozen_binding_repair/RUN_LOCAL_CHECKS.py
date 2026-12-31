#!/usr/bin/env python3
"""Record bounded local pure checks without making CI or cgroup claims."""
import argparse, hashlib, json, os, resource, signal, subprocess, sys, time
from pathlib import Path

def pin(raw):return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
def enc(obj):return (json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def write(path,raw):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb')as f:f.write(raw)
def limits():
    resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648))
    resource.setrlimit(resource.RLIMIT_CPU,(60,60))
    os.nice(19)
def main():
    parser=argparse.ArgumentParser(allow_abbrev=False);parser.add_argument('--repo',type=Path,required=True);parser.add_argument('--output',type=Path,required=True)
    a=parser.parse_args();assert not a.output.exists();a.output.mkdir()
    reports=[]
    for name,script in [('actual_failures','test_machine_origin.py'),('complete_original14','test_integration.py')]:
        out=a.output/name;out.mkdir();target=a.repo/'tests/current110_owner_capacity'/script
        argv=[sys.executable,'-I','-S','-B',str(target),'--repo',str(a.repo),'--output',str(out/'REPORT.json')]
        t=time.monotonic();usage=resource.getrusage(resource.RUSAGE_CHILDREN)
        child=subprocess.Popen(argv,cwd='/tmp',stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True,preexec_fn=limits)
        timed_out=False
        try:stdout,stderr=child.communicate(timeout=90)
        except subprocess.TimeoutExpired:
            timed_out=True;os.killpg(child.pid,signal.SIGKILL);stdout,stderr=child.communicate(timeout=5)
        current=resource.getrusage(resource.RUSAGE_CHILDREN)
        record={'schema':'heptatorch.owner-capacity.repair.local-pure-check-process.v1','argv':argv,'cwd':'/tmp','pid':child.pid,
          'exit_code':child.returncode,'timeout':timed_out,'elapsed_seconds':time.monotonic()-t,
          'cpu_user_seconds':current.ru_utime-usage.ru_utime,'cpu_system_seconds':current.ru_stime-usage.ru_stime,'maxrss_kib':current.ru_maxrss,
          'limits':{'cpu_seconds':60,'wall_seconds':90,'address_space_bytes':2147483648,'nice':19,'aggregate_cgroup_verified':False},
          'controller':pin(target.read_bytes()),'native_executed':False,'systemd_executed':False,
          'stdout':dict(pin(stdout),EOF=True),'stderr':dict(pin(stderr),EOF=True)}
        write(out/'stdout.log',stdout);write(out/'stderr.log',stderr);write(out/'PROCESS.json',enc(record));reports.append(record)
        print(json.dumps({'check':name,'exit_code':child.returncode,'timeout':timed_out,'elapsed_seconds':record['elapsed_seconds'],'stdout_bytes':len(stdout),'stderr_bytes':len(stderr)},sort_keys=True),flush=True)
        if child.returncode!=0 or timed_out:raise SystemExit(1)
    write(a.output/'RESULT.json',enc({'schema':'heptatorch.owner-capacity.repair.actual-local-checks.v1','status':'PASS','processes':reports,'native_executed':False,'actual_CI_qualification':None}))
if __name__=='__main__':main()
