"""One separately identified HTTP/1.1 push after the original job is terminal."""
import hashlib,json,os,signal,stat,subprocess,time,traceback
from pathlib import Path
ROOT=Path('/tmp/heptatorch-original131-git-push-http1-c10d-v1')
CHECKOUT=Path('/tmp/heptatorch-original131-git-preserve-c10d-v1/checkout')
COMMIT='7eebe42150d64ecf67c05fbcdb2c988bc3461bed'
BRANCH='evidence/prior-state-original131-complete-v1'
DEST='validation/original131-desktop-complete-v1'
def need(v,m):
 if not v:raise ValueError(m)
def sha(p):
 h=hashlib.sha256();n=0
 with p.open('rb')as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b);n+=len(b)
 return n,h.hexdigest()
def version(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode)and s.st_nlink==1 and p.resolve()==p,'canonical unique original')
 return [s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns,stat.S_IMODE(s.st_mode)]
def write(p,b):
 with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
def save(p,v):write(p,(json.dumps(v,sort_keys=True,indent=2)+'\n').encode())
ROOT.mkdir(exist_ok=False);commands=[]
def git(args,seconds=30):
 i=len(commands);env=os.environ.copy();env['GIT_TERMINAL_PROMPT']='0';env['LC_ALL']='C'
 argv=['/usr/bin/git',*args];p=subprocess.Popen(argv,cwd=CHECKOUT,env=env,stdin=subprocess.DEVNULL,
   stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
 stat_raw=(Path('/proc')/str(p.pid)/'stat').read_text();tick=int(stat_raw.rsplit(')',1)[1].split()[19])
 before=time.monotonic();timeout=False
 try:out,err=p.communicate(timeout=seconds)
 except subprocess.TimeoutExpired:
  timeout=True;os.killpg(p.pid,signal.SIGKILL);out,err=p.communicate(timeout=15)
 write(ROOT/('%02d.stdout'%i),out);write(ROOT/('%02d.stderr'%i),err);write(ROOT/('%02d.birth'%i),stat_raw.encode())
 row=dict(argv=argv,pid=p.pid,start_ticks=tick,exit_code=p.returncode,timeout=timeout,
   elapsed_seconds=time.monotonic()-before,stdout_bytes=len(out),stderr_bytes=len(err),
   stdout_sha256=hashlib.sha256(out).hexdigest(),stderr_sha256=hashlib.sha256(err).hexdigest(),
   stdout_EOF=True,stderr_EOF=True,whole_owned_process_group_killed_on_timeout=timeout)
 commands.append(row);save(ROOT/('%02d.json'%i),row)
 need(not timeout and p.returncode==0,'ordinary git unsuccessful; complete original result retained')
 return out.decode()
report=dict(status='RUNNING',commit=COMMIT,branch=BRANCH,native_executed=False,Torch_executed=False,
   credentials_read_or_changed=False,TLS_verification_disabled=False,force_used=False,original_job_restarted=False)
try:
 need(git(['rev-parse','HEAD']).strip()==COMMIT,'complete existing local commit')
 need(git(['config','--get','remote.origin.url']).strip()=='https://github.com/TrillionniumFoundation/HeptaTorch.git','same authorized public Git target')
 manifest=json.loads((CHECKOUT/DEST/'preservation-manifest.json').read_bytes())
 before=[]
 for row in manifest['records']:
  p=CHECKOUT/row['destination'];need(sha(p)==(row['bytes'],row['sha256']),'whole original committed artifact')
  before.append(dict(path=str(p),identity=version(p),bytes=row['bytes'],sha256=row['sha256']))
 remote=git(['-c','http.version=HTTP/1.1','-c','http.lowSpeedLimit=1','-c','http.lowSpeedTime=60',
     'ls-remote','--heads','origin','refs/heads/'+BRANCH],90).strip()
 if remote:need(remote.split()==[COMMIT,'refs/heads/'+BRANCH],'no unrelated existing branch overwritten')
 else:git(['-c','http.version=HTTP/1.1','-c','http.lowSpeedLimit=1','-c','http.lowSpeedTime=60',
     'push','--porcelain','origin',COMMIT+':refs/heads/'+BRANCH],240)
 after=git(['-c','http.version=HTTP/1.1','-c','http.lowSpeedLimit=1','-c','http.lowSpeedTime=60',
     'ls-remote','--heads','origin','refs/heads/'+BRANCH],90).split()
 need(after==[COMMIT,'refs/heads/'+BRANCH],'actual complete remote ref')
 for row in before:
  p=Path(row['path']);need(version(p)==row['identity']and sha(p)==(row['bytes'],row['sha256']),'all artifacts unchanged')
 report.update(status='PASS_COMPLETE_ARCHIVES_NORMAL_GIT_HTTP1_PUSH',artifacts=before,remote=after,
   prior_ordinary_job_cancelled=True,commands=commands)
except BaseException:
 report.update(status='FAIL_ORDINARY_GIT_HTTP1_TRANSPORT_RETAINED',error=traceback.format_exc(),commands=commands)
 raise
finally:
 save(ROOT/'report.json',report)
 print(json.dumps({k:report[k]for k in ('status','commit','branch','native_executed','Torch_executed')},sort_keys=True))
