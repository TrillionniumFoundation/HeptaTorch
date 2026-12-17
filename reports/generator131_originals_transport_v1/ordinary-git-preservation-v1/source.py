"""Preserve exact original and additional TAR transports by ordinary Git push."""
import hashlib,json,os,shutil,stat,subprocess,sys,time
from pathlib import Path
ROOT=Path('/tmp/heptatorch-original131-git-preserve-c10d-v1')
SOURCE=Path('/tmp/heptatorch-original131-recompress9-c10d-v1')
REMOTE='https://github.com/TrillionniumFoundation/HeptaTorch.git'
BRANCH='evidence/prior-state-original131-complete-v1'
DEST='validation/original131-desktop-complete-v1'
def need(v,m):
    if not v:raise ValueError(m)
def digest(p):
    h=hashlib.sha256();n=0
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1<<20),b''):h.update(b);n+=len(b)
    return n,h.hexdigest()
def version(p):
    s=p.lstat();need(p.resolve()==p and stat.S_ISREG(s.st_mode) and s.st_nlink==1,'canonical unique file')
    return ':'.join(map(str,(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)))
def save(p,b):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())
def dump(p,v):save(p,(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode())
records=[];commands=[]
def git(args):
    i=len(commands);start=time.monotonic();env=os.environ.copy()
    env['GIT_TERMINAL_PROMPT']='0';env['LC_ALL']='C'
    p=subprocess.Popen(['/usr/bin/git',*args],cwd=CHECKOUT,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=env)
    birth=(Path('/proc')/str(p.pid)/'stat').read_text().rsplit(')',1)[1].split()[19]
    try:out,err=p.communicate(timeout=600)
    except BaseException:
        p.kill();out,err=p.communicate()
        save(ROOT/'commands'/('%02d.stdout'%i),out);save(ROOT/'commands'/('%02d.stderr'%i),err)
        raise
    save(ROOT/'commands'/('%02d.stdout'%i),out);save(ROOT/'commands'/('%02d.stderr'%i),err)
    row=dict(argv=['/usr/bin/git',*args],pid=p.pid,start_ticks=int(birth),exit_code=p.returncode,
      stdout_bytes=len(out),stdout_sha256=hashlib.sha256(out).hexdigest(),stderr_bytes=len(err),
      stderr_sha256=hashlib.sha256(err).hexdigest(),stdout_EOF=True,stderr_EOF=True,elapsed_seconds=time.monotonic()-start)
    commands.append(row);dump(ROOT/'commands'/('%02d.json'%i),row)
    need(p.returncode==0,'ordinary git failed; complete retained command '+str(i))
    return out.decode()
def copy(p,q,expected=None,expected_version=None):
    before=version(p);n,h=digest(p)
    need(expected is None or (n,h)==expected,'whole fixed archive bytes/SHA')
    need(expected_version is None or expected_version==before,'fixed immutable input version')
    need(not q.exists(),'new independent target');q.parent.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(p,q);os.chmod(q,stat.S_IMODE(p.stat().st_mode))
    need(digest(q)==(n,h) and version(p)==before and digest(p)==(n,h),'complete copy and original unchanged')
    records.append(dict(source=str(p),destination=str(q.relative_to(CHECKOUT)),bytes=n,sha256=h,
       mode=stat.S_IMODE(p.stat().st_mode),source_version=before))
payload=json.load(sys.stdin);ROOT.mkdir(exist_ok=False);(ROOT/'commands').mkdir()
CHECKOUT=ROOT/'checkout';CHECKOUT.mkdir()
try:
    need(shutil.disk_usage(ROOT).free>=20*1024**3,'20GiB floor')
    report=json.loads((SOURCE/'report.json').read_bytes())
    need(report['status']=='PASS_BOTH_ORIGINAL_TAR_STREAMS_AND_ALL_MEMBERS_UNCHANGED' and len(report['results'])==2,'complete original transport proof')
    need(report['native_executed'] is False and report['Torch_executed'] is False,'transport only')
    git(['init']);git(['remote','add','origin',REMOTE])
    need(not git(['ls-remote','--heads','origin','refs/heads/'+BRANCH]).strip(),'new nonexisting branch')
    git(['-c','protocol.version=2','fetch','--depth=1','--filter=blob:none','origin','main'])
    parent=git(['rev-parse','FETCH_HEAD']).strip()
    git(['sparse-checkout','init','--cone']);git(['sparse-checkout','set',DEST])
    git(['checkout','-b',BRANCH,'--no-track',parent])
    target=CHECKOUT/DEST;target.mkdir(parents=True,exist_ok=False)
    for row in report['results']:
        old=row['source'];tag=row['tag']
        copy(Path(old['path']),target/(tag+'.original.tar.xz'),(old['bytes'],old['sha256']),old['version'])
        copy(Path(row['destination']),target/(tag+'.same-tar-preset9.xz'),(row['bytes'],row['sha256']),row['version'])
    for p in sorted(SOURCE.iterdir()):
        if p.is_file() and (p.name.endswith('.json') or p.name.endswith('.jsonl.gz')):
            copy(p,target/'recompression-evidence'/p.name)
    for name,value in payload.items():
        need(Path(name).name==name and isinstance(value,str),'fixed small evidence name')
        save(target/'execution'/name,value.encode())
    dump(target/'preservation-manifest.json',dict(status='COMPLETE_LOCAL_ARCHIVES_VERIFIED_BEFORE_ORDINARY_PUSH',
      branch=BRANCH,parent=parent,records=records,original_archives_unchanged=True,
      original_partial_transport_prefixes_untouched=True,numerical_qualification_transferred=False,
      native_executed=False,Torch_executed=False))
    save(target/'README.md',b'# Complete original Generator131 archives\n\nExact original 96 and remaining 35 archives, plus additional identical-TAR transports. Original compressed files and partial transport receipts remain unchanged. This operation executes no numerical cases. Recompression reads every original member, mode, entire TAR and XZ CRC/EOF.\n')
    git(['add','--',DEST])
    need(all(not p or p.startswith(DEST+'/') for p in git(['diff','--cached','--name-only','-z']).split('\0')),'only preservation scope')
    git(['-c','user.name=HeptaTorch Evidence','-c','user.email=heptatorch-evidence@users.noreply.github.com',
         'commit','-m','Preserve complete original Generator131 96 and 35 archives'])
    commit=git(['rev-parse','HEAD']).strip()
    for row in records:
        need(digest(CHECKOUT/row['destination'])==(row['bytes'],row['sha256']),'all committed whole bytes')
        need(version(Path(row['source']))==row['source_version'],'all original versions unchanged')
    git(['push','--porcelain','origin','HEAD:refs/heads/'+BRANCH])
    need(git(['ls-remote','--heads','origin','refs/heads/'+BRANCH]).split()==[commit,'refs/heads/'+BRANCH],'actual post-push ref')
    need(shutil.disk_usage(ROOT).free>=20*1024**3,'20GiB floor after push')
    dump(ROOT/'report.json',dict(status='PASS_COMPLETE_ARCHIVES_NORMAL_GIT_PUSH',commit=commit,parent=parent,
      branch=BRANCH,records=records,commands=commands,native_executed=False,Torch_executed=False,
      force_used=False,credentials_read_or_changed=False))
    print(json.dumps(dict(status='PASS_COMPLETE_ARCHIVES_NORMAL_GIT_PUSH',commit=commit,branch=BRANCH),sort_keys=True))
except BaseException as e:
    dump(ROOT/'failure.json',dict(status='FAIL',error=type(e).__name__,message=str(e),records=records,
      commands=commands,native_executed=False,Torch_executed=False))
    raise
