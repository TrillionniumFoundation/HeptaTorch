#!/usr/bin/env python3
"""Run one exact diagnostic with full streams, deadlines and child-group cleanup."""
import hashlib,json,os,pathlib,resource,signal,subprocess,sys,time,traceback
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def filepin(p):
 h=hashlib.sha256();n=0
 with open(p,'rb') as f:
  while b:=f.read(1048576):h.update(b);n+=len(b)
 return {'bytes':n,'sha256':h.hexdigest()}
root=pathlib.Path(__file__).resolve().parent
request=json.loads(pathlib.Path(sys.argv[1]).read_bytes());out=pathlib.Path(request['capture']);out.mkdir(exist_ok=False)
exe=pathlib.Path(request['argv'][0]).resolve(strict=True);exe_before=filepin(exe)
transport_names=('HTTPS_PROXY','HTTP_PROXY','ALL_PROXY','NO_PROXY','https_proxy','http_proxy','all_proxy','no_proxy','SSL_CERT_FILE','SSL_CERT_DIR','CODEX_PROXY_CERT')
child_env=dict(request['environment'])
transport={k:os.environ[k]for k in transport_names if k in os.environ}
child_env.update(transport)
record=dict(request,executable_realpath=str(exe),executable=exe_before,launcher=filepin(__file__),network_transport_environment_sha256={k:pin(v.encode())for k,v in transport.items()},network_transport_values_not_saved=True)
(out/'REQUEST.json').write_text(json.dumps(record,indent=2)+'\n')
def child_limits():
 os.nice(19);resource.setrlimit(resource.RLIMIT_CORE,(0,0));resource.setrlimit(resource.RLIMIT_CPU,(request['cpu_seconds'],request['cpu_seconds']))
 if request.get('address_space_bytes'):resource.setrlimit(resource.RLIMIT_AS,(request['address_space_bytes'],request['address_space_bytes']))
start=time.monotonic();p=subprocess.Popen(request['argv'],cwd=request['cwd'],env=child_env,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True,preexec_fn=child_limits);timed_out=False
try:stdout,stderr=p.communicate(timeout=request['outer_seconds'])
except subprocess.TimeoutExpired:
 timed_out=True;os.killpg(p.pid,signal.SIGKILL);stdout,stderr=p.communicate()
for name,b in [('stdout.bin',stdout),('stderr.bin',stderr)]:q=out/name;q.write_bytes(b);assert q.read_bytes()==b
try:os.killpg(p.pid,0);group_gone=False
except ProcessLookupError:group_gone=True
terminal={'pid':p.pid,'exit_code':p.returncode,'elapsed_seconds':time.monotonic()-start,'timed_out':timed_out,'process_reaped':p.poll() is not None,'process_group_gone':group_gone,'stdout_EOF':True,'stderr_EOF':True,'stdout':pin(stdout),'stderr':pin(stderr),'executable_before':exe_before,'executable_after':filepin(exe),'aggregate_resource_admission':False}
(out/'TERMINAL.json').write_text(json.dumps(terminal,indent=2)+'\n');print(json.dumps(terminal),flush=True)
sys.exit(0 if p.returncode==0 and not timed_out and group_gone and terminal['executable_after']==exe_before else 1)
