#!/usr/bin/env python3
"""Record a bounded local source-only preparation; not an aggregate-cgroup claim."""
import argparse, hashlib, json, os, resource, signal, subprocess, sys, time
from pathlib import Path

def enc(x):return (json.dumps(x,sort_keys=True,indent=2)+'\n').encode()
def pin(p):
 b=p.read_bytes();return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def main():
 p=argparse.ArgumentParser();p.add_argument('--output',required=True,type=Path);p.add_argument('argv',nargs=argparse.REMAINDER);a=p.parse_args()
 argv=a.argv[1:] if a.argv and a.argv[0]=='--' else a.argv
 if not argv or a.output.exists() or a.output.is_symlink():raise ValueError('fresh process evidence and exact child argv')
 a.output.mkdir();stdout=a.output/'stdout.log';stderr=a.output/'stderr.log'
 def limits():
  resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(2*1024**3,2*1024**3));signal.alarm(90);os.nice(19)
 before=resource.getrusage(resource.RUSAGE_CHILDREN);start=time.monotonic();timed=False
 with stdout.open('xb') as out,stderr.open('xb') as err:
  child=subprocess.Popen(argv,cwd='/tmp',stdin=subprocess.DEVNULL,stdout=out,stderr=err,start_new_session=True,preexec_fn=limits)
  try:rc=child.wait(timeout=95)
  except subprocess.TimeoutExpired:
   timed=True;os.killpg(child.pid,signal.SIGKILL);rc=child.wait()
 elapsed=time.monotonic()-start;after=resource.getrusage(resource.RUSAGE_CHILDREN)
 record=dict(schema='heptatorch.local.source-preparation-process.v1',argv=argv,cwd='/tmp',pid=child.pid,exit_code=rc,timeout=timed,elapsed_seconds=elapsed,
  local_pure_preparation_limits=dict(cpu_seconds=60,wall_seconds=90,outer_allowance_seconds=95,address_space_bytes=2*1024**3,nice=19,aggregate_cgroup_verified=False),
  cpu_user_seconds=after.ru_utime-before.ru_utime,cpu_system_seconds=after.ru_stime-before.ru_stime,maxrss_kib=after.ru_maxrss,
  stdout=dict(**pin(stdout),EOF=True),stderr=dict(**pin(stderr),EOF=True),native_executed=False)
 (a.output/'PROCESS.json').write_bytes(enc(record));print(json.dumps(record,sort_keys=True));raise SystemExit(0 if rc==0 and not timed else 1)
if __name__=='__main__':main()
