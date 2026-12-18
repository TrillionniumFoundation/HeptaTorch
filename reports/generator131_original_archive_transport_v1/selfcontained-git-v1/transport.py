import hashlib,json,os,shutil,signal,stat,subprocess,time,traceback
from pathlib import Path
ROOT=Path('/tmp/heptatorch-original131-git-selfcontained-c10d-v1')
SOURCE=Path('/tmp/heptatorch-original131-git-preserve-c10d-v1/checkout/validation/original131-desktop-complete-v1')
DEST='validation/original131-desktop-complete-v1'
BRANCH='evidence/prior-state-original131-complete-root-v1'
REMOTE='https://github.com/TrillionniumFoundation/HeptaTorch.git'
PINNED={
 'original96.original.tar.xz':(17228048,'47de50ee215b99696cff4a656bd5375e89cc7a8c4ed6836697f1b94973644e39'),
 'remaining35.original.tar.xz':(25427884,'283e8b53b47ed981f535dec95e21c496ddbcfecdf0d286b4a2920feb11b9892a'),
 'original96.same-tar-preset9.xz':(7859948,'4b0ac89d28fa6bbf36de26e87a20a34f5c9c318d72ad3275ea1733994b9c188a'),
 'remaining35.same-tar-preset9.xz':(22178276,'ec5ce912dad06975a03f17a216c5672f219c567c506bc474a2d6cd29b341a6c1')
}
def need(c,m):
 if not c:raise RuntimeError(m)
def write(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 os.chmod(p,0o644)
def save(p,v):write(p,(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode())
def identity(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode)and s.st_nlink==1,'regular single-link input')
 need(p.resolve()==p,'canonical input')
 return dict(device=s.st_dev,inode=s.st_ino,mode=stat.S_IMODE(s.st_mode),bytes=s.st_size,mtime_ns=s.st_mtime_ns,ctime_ns=s.st_ctime_ns,nlink=s.st_nlink)
def digest(p):
 h=hashlib.sha256();n=0
 with p.open('rb')as f:
  while True:
   b=f.read(1024*1024)
   if not b:break
   h.update(b);n+=len(b)
 return n,h.hexdigest()
def census(root):
 result={}
 for p in sorted(root.rglob('*')):
  need(not p.is_symlink(),'no symlink in preservation tree')
  if p.is_dir():continue
  ident=identity(p);n,h=digest(p);need(identity(p)==ident and n==ident['bytes'],'stable complete input')
  result[p.relative_to(root).as_posix()]=dict(identity=ident,bytes=n,sha256=h,mode=ident['mode'])
 return result
ROOT.mkdir(exist_ok=False);CHECKOUT=ROOT/'checkout';CHECKOUT.mkdir();commands=[]
def git(args,seconds=90):
 i=len(commands);env=os.environ.copy();env['GIT_TERMINAL_PROMPT']='0';env['LC_ALL']='C'
 argv=['/usr/bin/git',*args];start=time.monotonic()
 p=subprocess.Popen(argv,cwd=CHECKOUT,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=env,start_new_session=True)
 raw=Path('/proc/%d/stat'%p.pid).read_bytes();suffix=raw.rsplit(b') ',1)[1].split()
 need(int(raw.split(b' ',1)[0])==p.pid and len(suffix)>19,'live child identity')
 birth=int(suffix[19]);timeout=False
 try:out,err=p.communicate(timeout=seconds)
 except subprocess.TimeoutExpired:
  timeout=True
  try:os.killpg(p.pid,signal.SIGTERM)
  except ProcessLookupError:pass
  try:out,err=p.communicate(timeout=5)
  except subprocess.TimeoutExpired:
   try:os.killpg(p.pid,signal.SIGKILL)
   except ProcessLookupError:pass
   out,err=p.communicate(timeout=10)
 write(ROOT/('%02d.stdout'%i),out);write(ROOT/('%02d.stderr'%i),err);write(ROOT/('%02d.birth'%i),raw)
 row=dict(argv=argv,pid=p.pid,start_ticks=birth,exit_code=p.returncode,timed_out=timeout,wall_seconds=time.monotonic()-start,
  stdout=dict(bytes=len(out),sha256=hashlib.sha256(out).hexdigest(),eof=True),
  stderr=dict(bytes=len(err),sha256=hashlib.sha256(err).hexdigest(),eof=True))
 commands.append(row);save(ROOT/('%02d.json'%i),row)
 need(not timeout and p.returncode==0,'ordinary git failed; original command retained')
 return out.decode()
report=dict(status='RUNNING',branch=BRANCH,source=str(SOURCE),destination=DEST,
 no_parent_history=True,no_promisor_remote=True,source_archives_modified=False,native_executed=False,Torch_executed=False,library_created=False)
try:
 need(shutil.disk_usage(ROOT).free>=20*1024**3,'20 GiB floor')
 before=census(SOURCE)
 need(all(name in before and (before[name]['bytes'],before[name]['sha256'])==pin for name,pin in PINNED.items()),'all four exact archive pins')
 need(sum(r['bytes']for r in before.values())<100*1024**2,'bounded own preservation subtree')
 original_manifest=json.loads((SOURCE/'preservation-manifest.json').read_bytes())
 need(original_manifest['status']=='COMPLETE_LOCAL_ARCHIVES_VERIFIED_BEFORE_ORDINARY_PUSH','original complete local evidence')
 for row in original_manifest['records']:
  rel=Path(row['destination']).relative_to(DEST).as_posix()
  need(rel in before and (before[rel]['bytes'],before[rel]['sha256'])==(row['bytes'],row['sha256']),'all original manifest records')
 target=CHECKOUT/DEST;target.mkdir(parents=True)
 for rel,row in before.items():
  p=SOURCE/rel;q=target/rel;q.parent.mkdir(parents=True,exist_ok=True)
  shutil.copyfile(p,q);os.chmod(q,row['mode'])
  need(digest(q)==(row['bytes'],row['sha256'])and identity(p)==row['identity'],'complete copy')
 provenance=dict(status='COMPLETE_SELF_CONTAINED_GIT_TREE_BEFORE_PUSH',source_census=before,
  original_local_commit='7eebe42150d64ecf67c05fbcdb2c988bc3461bed',source_sha256s_unchanged=True,
  omitted_original_files=[],independent_root_commit_reason='Avoid failed partial-clone promisor ancestry fetch; no original file is removed.',
  native_executed=False,Torch_executed=False,library_created=False)
 save(target/'selfcontained-source-census.json',provenance)
 git(['init','--initial-branch='+BRANCH])
 git(['remote','add','origin',REMOTE])
 remote=git(['-c','http.version=HTTP/1.1','-c','http.lowSpeedLimit=1','-c','http.lowSpeedTime=60','ls-remote','--heads','origin','refs/heads/'+BRANCH])
 need(not remote.strip(),'fresh branch absent')
 git(['add','--',DEST])
 names=git(['diff','--cached','--name-only','-z']).split('\0')
 need(set(filter(None,names))=={DEST+'/'+r for r in before}|{DEST+'/selfcontained-source-census.json'},'exact new Git population')
 git(['-c','user.name=HeptaTorch Evidence','-c','user.email=heptatorch-evidence@users.noreply.github.com','commit','-m','Preserve complete original Generator131 evidence without partial-clone ancestry'])
 commit=git(['rev-parse','HEAD']).strip();report['commit']=commit
 ancestry=git(['rev-list','--parents','-n','1','HEAD']).split()
 need(ancestry==[commit],'actual root commit has no parent')
 git(['fsck','--full','--no-reflogs'])
 need(not (CHECKOUT/'.git/shallow').exists() and not list((CHECKOUT/'.git/objects').rglob('*.promisor')),'no partial or shallow dependency')
 need(census(SOURCE)==before,'original inputs unchanged before push')
 save(ROOT/'prepared.json',dict(report,status='PREPARED_ALL_WHOLE_BYTES',source_census=before,commands=commands))
 git(['-c','http.version=HTTP/1.1','-c','http.lowSpeedLimit=1','-c','http.lowSpeedTime=60','-c','pack.threads=1','-c','pack.window=0',
  'push','--porcelain','origin','HEAD:refs/heads/'+BRANCH],seconds=600)
 after=git(['-c','http.version=HTTP/1.1','ls-remote','--heads','origin','refs/heads/'+BRANCH])
 need(after.split()==[commit,'refs/heads/'+BRANCH],'complete remote ref equals root commit')
 need(census(SOURCE)==before,'original archive tree unchanged after push')
 for rel,row in before.items():need(digest(target/rel)==(row['bytes'],row['sha256']),'all committed copy bytes unchanged')
 need(shutil.disk_usage(ROOT).free>=20*1024**3,'20 GiB floor after push')
 report.update(status='PASS_COMPLETE_SELF_CONTAINED_ARCHIVE_GIT_PUSH',remote=after,source_census=before,commands=commands)
except BaseException:
 report.update(status='FAIL_COMPLETE_SELF_CONTAINED_TRANSPORT_RETAINED',error=traceback.format_exc(),commands=commands)
 raise
finally:
 save(ROOT/'report.json',report)
 print(json.dumps({k:report.get(k)for k in('status','commit','branch','native_executed','Torch_executed')},sort_keys=True))
