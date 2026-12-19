"""Observe one unchanged1200-second read-only worker with the original runner."""
from pathlib import Path
import argparse,hashlib,importlib.util,json,os,resource,sys
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def save(path,value):
 raw=(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
 with path.open('xb')as stream:stream.write(raw)
 path.chmod(0o644);assert path.read_bytes()==raw
def snapshot():
 result={}
 for name in ('memory.max','memory.current','memory.peak','memory.events','memory.events.local'):
  try:result[name]=(Path('/sys/fs/cgroup')/name).read_text()
  except OSError as error:result[name]=dict(error=type(error).__name__,message=str(error))
 result['meminfo']={line.split(':')[0]:line.split(':',1)[1].strip()for line in Path('/proc/meminfo').read_text().splitlines()if line.split(':')[0]in ('MemTotal','MemAvailable','SwapTotal','SwapFree')}
 return result
def main():
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
 os.umask(0o022);p=argparse.ArgumentParser(allow_abbrev=False)
 p.add_argument('--supervisor',type=Path,required=True);p.add_argument('--control',type=Path,required=True);p.add_argument('--cwd',type=Path,required=True);p.add_argument('argv',nargs=argparse.REMAINDER);a=p.parse_args();argv=a.argv[1:]if a.argv[:1]==['--']else a.argv
 raw=a.supervisor.read_bytes();assert pin(raw)==dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523')
 s=importlib.util.spec_from_file_location('unchanged_original_process_supervisor',a.supervisor);P=importlib.util.module_from_spec(s);sys.modules[s.name]=P;s.loader.exec_module(P)
 a.control.mkdir(parents=True,exist_ok=False);save(a.control/'request-intent.json',dict(argv=argv,cwd=str(a.cwd),timeout_seconds=1200,original_supervisor=pin(raw)));save(a.control/'resource-before.json',snapshot())
 terminal=P.execute(argv,a.control,1200,cwd=a.cwd,mirror_stderr=False);save(a.control/'terminal.json',terminal)
 usage=resource.getrusage(resource.RUSAGE_CHILDREN);observed=dict(snapshot=snapshot(),child_peak_resident_kib=usage.ru_maxrss,child_user_seconds=usage.ru_utime,child_system_seconds=usage.ru_stime,resource_limits_changed=False,unavailable_cgroup_counters_do_not_establish_an_OOM_cause=True);save(a.control/'resource-after.json',observed)
 assert a.supervisor.read_bytes()==raw
 print(json.dumps(dict(status='ORIGINAL_READONLY_TERMINAL',terminal=terminal,resource=observed),sort_keys=True),flush=True)
 assert terminal['started']and terminal['exit_code']==0 and terminal['stdout_EOF']and terminal['stderr_EOF']and terminal['stderr_bytes']==0 and not any(terminal.get(k)for k in ('timed_out','execution_error','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup'))
if __name__=='__main__':main()
