"""Run the complete published3838 entry from its immutable332-file Git closure."""
from pathlib import Path
import hashlib,json,os,platform,shutil,stat,subprocess,sys,time,traceback
R=Path('/tmp/HeptaTorch-joint3838-public-entry-H-v1')
G=Path('/tmp/HeptaTorch-joint3836-retain800-public-Make-v1/repository')
COMMIT='828a735a91efcd97759dd0009577735f1b377937'
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def encoded(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def save(name,value):
 b=value if isinstance(value,bytes)else encoded(value);p=R/name;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b)
 p.chmod(0o644);need(p.read_bytes()==b,'complete original record')
raw=sys.stdin.buffer.read();need(pin(raw)==dict(bytes=105624,sha256='b0fdf1dd7c350f769be6724f58b2aa532acb73322b3db31e7452e6864b44449a'),'entire immutable332 input envelope')
c=json.loads(raw);need(c['commit']==COMMIT and len(c['files'])==332 and c['output']==str(R),'complete closed public input catalogue')
need(sys.version_info[:2]==(3,12)and sys.platform=='linux'and platform.machine()=='x86_64','actual chosen Linux x64 CPython3.12')
R.mkdir(exist_ok=False);save('repository-inputs.json',raw)
env=dict(os.environ,GIT_TERMINAL_PROMPT='0')
try:
 disk=shutil.disk_usage('/tmp');need(disk.free>3*1024**3,'three GiB free for a fresh full public build')
 save('resources-before.json',dict(python=sys.version,executable=sys.executable,platform=platform.platform(),disk=dict(total=disk.total,used=disk.used,free=disk.free),meminfo=Path('/proc/meminfo').read_text()))
 t=time.monotonic();q=subprocess.run(['git','fetch','--filter=blob:none','--no-tags','--depth=1','origin',COMMIT],cwd=G,env=env,capture_output=True,timeout=1200)
 save('git-fetch.stdout',q.stdout);save('git-fetch.stderr',q.stderr);save('git-fetch.json',dict(exit_code=q.returncode,elapsed_seconds=time.monotonic()-t,timeout_seconds=1200,stdout=pin(q.stdout),stderr=pin(q.stderr)))
 need(q.returncode==0,'immutable public input fetch')
 q=subprocess.run(['git','cat-file','-t',COMMIT],cwd=G,env=env,capture_output=True,timeout=1200)
 save('git-commit-check.json',dict(argv=['git','cat-file','-t',COMMIT],exit_code=q.returncode,stdout=pin(q.stdout),stderr=pin(q.stderr)))
 need(q.returncode==0 and q.stdout==b'commit\n'and not q.stderr,'the exact immutable commit object exists')
 repository=R/'repository';repository.mkdir();seen=set();rows=[]
 for row in c['files']:
  rel=Path(row['path']);need(not rel.is_absolute()and '..'not in rel.parts and row['path']not in seen,'unique closed Git path');seen.add(row['path'])
  q=subprocess.run(['git','cat-file','blob',COMMIT+':'+row['path']],cwd=G,env=env,capture_output=True,timeout=1200)
  if q.returncode:
   save('git-read-failure.json',dict(path=row['path'],exit_code=q.returncode,stdout=pin(q.stdout),stderr=pin(q.stderr)));save('git-read-failure.stderr',q.stderr)
  need(q.returncode==0,'complete immutable Git member '+row['path']);b=q.stdout
  need(pin(b)=={k:row[k]for k in('bytes','sha256')}and hashlib.sha1(b'blob '+str(len(b)).encode()+bytes([0])+b).hexdigest()==row['git_blob'],'whole input byte and Git identities')
  p=repository/rel;p.parent.mkdir(parents=True,exist_ok=True)
  with p.open('xb')as f:f.write(b)
  p.chmod(row['mode']);s=p.lstat();need(stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not p.is_symlink()and stat.S_IMODE(s.st_mode)==row['mode']and p.read_bytes()==b,'complete new physical input')
  rows.append(dict(path=row['path'],**pin(b),git_blob=row['git_blob'],mode=row['mode']))
 save('materialization.json',dict(status='PASS_COMPLETE332_PUBLIC_INPUTS_FROM_IMMUTABLE_GIT',commit=COMMIT,files=rows,total_bytes=sum(r['bytes']for r in rows),worktree_modified=False))
 print(json.dumps(dict(phase='public332-inputs-ready',commit=COMMIT,files=len(rows),bytes=sum(r['bytes']for r in rows)),sort_keys=True),flush=True)
 entry=repository/'tools/current_runtime/f32_saved_fill_incoming3838_v1/portable-retain800/build.py'
 argv=[sys.executable,'-I','-S','-B',str(entry),'--repository',str(repository),'--output',str(R/'actual')]
 save('entry-request.json',dict(argv=argv,timeout_seconds=14400,published_public_entry_unchanged=True,original_inner_budgets_unchanged=True))
 t=time.monotonic();q=subprocess.run(argv,capture_output=True,timeout=14400);elapsed=time.monotonic()-t
 save('entry.stdout',q.stdout);save('entry.stderr',q.stderr);save('entry-terminal.json',dict(exit_code=q.returncode,elapsed_seconds=elapsed,timeout_seconds=14400,stdout=pin(q.stdout),stderr=pin(q.stderr),stdout_EOF=True,stderr_EOF=True))
 need(q.returncode==0 and not q.stderr,'complete public3838 entry failed; original streams retained')
 actual_raw=(R/'actual/report.json').read_bytes();actual=json.loads(actual_raw)
 need(actual['status']=='PASS_COMPLETE_FRESH_PORTABLE_SOURCE_NATIVE_AND_PHYSICAL_ADMISSION'and actual['functions']==3838 and actual['units']==31 and actual['paired_products']==66 and actual['compiler_linker_processes']==64 and actual['all_inputs_unchanged']and actual['all_original800_definitions_retained']and actual['native']==dict(bytes=13365248,sha256='616260077276cc99de3aaeb30ef8aad03a3f6e226805e7b738f7efee127fa7ff'),'complete actual public source/native/admission')
 save('actual-report-copy.json',actual_raw)
 report=dict(status='PASS_COMPLETE_PUBLIC3838_ENTRY_FROM_IMMUTABLE_GIT',commit=COMMIT,repository_input_files=len(rows),repository_input_bytes=sum(r['bytes']for r in rows),actual_report=pin(actual_raw),entry_terminal=dict(exit_code=q.returncode,elapsed_seconds=elapsed,stdout=pin(q.stdout),stderr=pin(q.stderr)),current_physical_admission=actual['current_admission_report'],published_public_entry_unchanged=True,original_inner_budgets_unchanged=True,numerical_qualification_granted=False,full_PyTorch_rewrite_complete=False)
 save('report.json',report);print(json.dumps(report,sort_keys=True),flush=True)
except BaseException:
 save('failure.json',dict(status='FAIL_COMPLETE_PUBLIC3838_ENTRY',error=traceback.format_exc()));raise
