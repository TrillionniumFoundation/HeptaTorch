"""Materialize the immutable public input closure and run the unchanged 3837 entry."""
import hashlib,json,os,platform,shutil,stat,subprocess,sys,time,traceback
from pathlib import Path
R=Path('/tmp/HeptaTorch-joint3837-public-entry-H-v3')
G=Path('/tmp/HeptaTorch-joint3836-retain800-public-Make-v1/repository')
COMMIT='b1f001a71e5ba345d717e1fa87307d7005130ba8'
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def dump(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def save(n,b):
 p=R/n;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb') as f:f.write(b)
 p.chmod(0o644);need(p.read_bytes()==b,'whole saved record')
payload=sys.stdin.buffer.read()
need(pin(payload)==dict(bytes=73369,sha256='048024677da984d50b09994a643a1a83e481eb5030fa1a416ff64d4b349d37bc'),'whole fixed public closure')
catalogue=json.loads(payload)
need(catalogue['commit']==COMMIT and len(catalogue['files'])==232,'fixed public closure identity')
need(sys.version_info[:2]==(3,12) and platform.machine()=='x86_64' and sys.platform=='linux','actual required runtime')
R.mkdir(exist_ok=False);save('repository-inputs.json',payload)
env=dict(os.environ,GIT_TERMINAL_PROMPT='0')
try:
 previous=Path('/tmp/HeptaTorch-joint3837-public-entry-H-v2')
 for name in ('repository-inputs.json','resources-before.json','git-fetch.stdout','git-fetch.stderr','git-fetch.json','entry.stdout','entry.stderr','entry-terminal.json','failure.json','actual/failure.json'):
  save('predecessor-failure-v2/'+name,(previous/name).read_bytes())
 job=Path('/home/qian-qi/.local/state/hepta-runtime-mac-worker/jobs/1a28eddc2c7-774e-8ef7')
 for name in ('request.json','started.json','exit.json','exit.witness.json','stdout.log','stderr.log'):
  save('predecessor-authority-v2/'+name,(job/name).read_bytes())
 disk=shutil.disk_usage('/tmp');need(disk.free>3*1024**3,'three GiB free for independent physical build')
 save('resources-before.json',dump(dict(python=sys.version,executable=sys.executable,platform=platform.platform(),disk=dict(total=disk.total,used=disk.used,free=disk.free),meminfo=Path('/proc/meminfo').read_text())))
 t=time.monotonic()
 p=subprocess.run(['git','fetch','--filter=blob:none','--no-tags','--depth=1','origin',COMMIT],cwd=G,env=env,capture_output=True,timeout=1200)
 save('git-fetch.stdout',p.stdout);save('git-fetch.stderr',p.stderr);save('git-fetch.json',dump(dict(exit_code=p.returncode,elapsed_seconds=time.monotonic()-t,timeout_seconds=1200,stdout=pin(p.stdout),stderr=pin(p.stderr))))
 need(p.returncode==0,'fixed public Git fetch')
 got=subprocess.run(['git','rev-parse','FETCH_HEAD'],cwd=G,env=env,capture_output=True,timeout=1200)
 need(got.returncode==0 and got.stdout.decode().strip()==COMMIT,'exact immutable public commit')
 repository=R/'repository';repository.mkdir()
 rows=[];seen=set()
 for row in catalogue['files']:
  rel=Path(row['path']);need(not rel.is_absolute() and '..' not in rel.parts and row['path'] not in seen,'closed unique public path');seen.add(row['path'])
  p=subprocess.run(['git','cat-file','blob',COMMIT+':'+row['path']],cwd=G,env=env,capture_output=True,timeout=1200)
  if p.returncode:
   save('git-read-failure.json',dump(dict(path=row['path'],exit_code=p.returncode,stdout=pin(p.stdout),stderr=pin(p.stderr))));save('git-read-failure.stderr',p.stderr)
  need(p.returncode==0,'immutable Git member '+row['path'])
  raw=p.stdout;need(pin(raw)==dict(bytes=row['bytes'],sha256=row['sha256']),'whole public bytes '+row['path'])
  need(hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==row['git_blob'],'whole Git blob identity')
  q=repository/rel;q.parent.mkdir(parents=True,exist_ok=True)
  with q.open('xb') as f:f.write(raw)
  q.chmod(row['mode']);s=q.lstat();need(stat.S_ISREG(s.st_mode) and s.st_nlink==1 and not q.is_symlink() and q.read_bytes()==raw,'new ordinary whole public file')
  rows.append(dict(path=row['path'],**pin(raw),mode=stat.S_IMODE(s.st_mode),git_blob=row['git_blob']))
 save('materialization.json',dump(dict(status='PASS_ALL_PUBLIC_INPUTS_MATERIALIZED_FROM_IMMUTABLE_GIT',commit=COMMIT,files=rows,total_bytes=sum(x['bytes'] for x in rows),worktree_modified=False)))
 print(json.dumps(dict(phase='public-inputs-ready',files=len(rows),bytes=sum(x['bytes'] for x in rows),commit=COMMIT)),flush=True)
 entry=repository/'tools/current_runtime/joint3837_fill_reshape_v1/portable-retain800/build.py'
 argv=[sys.executable,'-I','-S','-B',str(entry),'--repository',str(repository),'--output',str(R/'actual')]
 save('entry-request.json',dump(dict(argv=argv,timeout_seconds=14400,public_entry_unchanged=True,original_inner_budgets_unchanged=True)))
 t=time.monotonic();p=subprocess.run(argv,capture_output=True,timeout=14400);elapsed=time.monotonic()-t
 save('entry.stdout',p.stdout);save('entry.stderr',p.stderr)
 save('entry-terminal.json',dump(dict(exit_code=p.returncode,elapsed_seconds=elapsed,timeout_seconds=14400,stdout=pin(p.stdout),stderr=pin(p.stderr),stdout_EOF=True,stderr_EOF=True)))
 need(p.returncode==0,'unchanged public entry failed; complete actual records retained')
 actual_raw=(R/'actual/report.json').read_bytes();actual=json.loads(actual_raw)
 save('actual-report-copy.json',actual_raw)
 report=dict(status='PASS_UNCHANGED_PUBLIC3837_ENTRY_FROM_IMMUTABLE_GIT',commit=COMMIT,repository_input_files=len(rows),repository_input_bytes=sum(x['bytes'] for x in rows),entry_terminal=dict(exit_code=p.returncode,elapsed_seconds=elapsed,stdout=pin(p.stdout),stderr=pin(p.stderr)),actual_report=pin(actual_raw),public_entry_unchanged=True,original_inner_budgets_unchanged=True,numerical_qualification_granted=False)
 save('report.json',dump(report));print(json.dumps(report,sort_keys=True),flush=True)
except BaseException:
 save('failure.json',dump(dict(status='FAIL_ACTUAL_PUBLIC3837_ENTRY',error=traceback.format_exc())))
 raise
