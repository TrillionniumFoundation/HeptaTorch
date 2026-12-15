"""Read-only complete original compact audit. No product or network execution."""
import ast,hashlib,io,json,os,stat,tarfile,textwrap,zipfile
from decimal import Decimal
from pathlib import Path,PurePosixPath
LEDGER={};STATES={}
def need(ok,message):
 if not ok:raise AssertionError(message)
def fact(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())
def pair(raw):return {k:v for k,v in fact(raw).items()if k!='git_blob_sha1'}
def physical(s):return(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
def read(path):
 path=Path(path).absolute();s=path.lstat()
 need(path.resolve(strict=True)==path and stat.S_ISREG(s.st_mode)and s.st_nlink==1,'ordinary local input '+str(path))
 with path.open('rb')as f:
  need(physical(os.fstat(f.fileno()))==physical(s),'same fd');raw=f.read();need(physical(os.fstat(f.fileno()))==physical(s),'stable entire fd')
 need(physical(path.lstat())==physical(s)and len(raw)==s.st_size,'whole stable input')
 r=dict(**fact(raw),mode=stat.S_IMODE(s.st_mode));need(LEDGER.setdefault(str(path),r)==r and STATES.setdefault(str(path),physical(s))==physical(s),'same local read')
 return raw
def unique(pairs):
 out={}
 for k,v in pairs:need(k not in out,'duplicate JSON key');out[k]=v
 return out
def doc(raw):return json.loads(raw,object_pairs_hook=unique,parse_constant=lambda x:(_ for _ in()).throw(ValueError('nonfinite JSON')))
def encoded(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def save(p,v):
 raw=encoded(v)
 with p.open('xb')as f:f.write(raw);f.flush();os.fsync(f.fileno())
 return fact(raw)
def match(raw,e,msg):
 a=fact(raw);keys=[k for k in a if k in e];need(keys and all(a[k]==e[k]for k in keys),msg)
def relative(name):
 p=PurePosixPath(name);need(name and '\\'not in name and not p.is_absolute()and str(p)==name and '..'not in p.parts,'ordinary contained path')
def body(root,m,name,expected=None):
 need(name in m and 'identity'in m[name],'whole member '+name);raw=read(root/'members'/name);match(raw,m[name]['identity'],'same original member')
 if expected is not None:match(raw,expected,'complete original bound bytes '+name)
 return raw
EXPECTED={
 'select':dict(run=49628711243,job=152843545466,head='036393f09d9ecf11d1233bcfd807a9da11aca60f',artifact=16927031931,bytes=1644042,sha256='9c21ebdbbff64f35451598a8b5c03ae158213722cb044be6d6db26c9baaa8e70',full_artifact=16927735882,full_bytes=229083491,full_sha256='400aaef6f58607c90bcb3d056816f2a8ed554d1fff8a1419e93bd524ef9df70c',tar='compact.tar.gz',members=212,files=212,member_bytes=10966031),
 'slice':dict(run=49638264349,job=152877784701,head='18ebea9519c0bf3edbdf0044c76f16265f9cbb85',artifact=16928264929,bytes=40498322,sha256='d281f0e143cebdaf705bc1c2c316cdc19f69c3a0436beca447d083177b59a750',full_artifact=16928289719,full_bytes=1034823177,full_sha256='348fe5a70628619d49bb6e25528583d4bdea633da0d8e7cc6915bcfb142e8aea',tar='compact-reference.tar.gz',members=211,files=156,member_bytes=79331043),
 'diagonal-cold':dict(run=49634023742,job=152862640389,head='09d2a764f0cc2b161d58bf3df21c0bc167964199',artifact=16927218109,bytes=95126,sha256='757d95ca8c48de44b610d440a499e514cf8ae01845b0fa2e2671d4b1f6e2e18e',full_artifact=16926388902,full_bytes=114516756,full_sha256='93e1a028bf20df813bb942cb7541f81ba4042582d1e3aecc856c00b6c7f1e080',tar='native-evidence.tar',members=31,files=24,member_bytes=530140)}
def api_bind(api,label):
 e=EXPECTED[label];ops=[x for x in api['operations']if x['request']['run_id']==e['run']];need(len(ops)==2,'two original API reads')
 jobs=next(x['response']['structuredContent']['jobs']for x in ops if x['tool'].endswith('_jobs'))
 artifacts=next(x['response']['structuredContent']['artifacts']for x in ops if x['tool'].endswith('_artifacts'))
 need(len(jobs)==1 and jobs[0]['id']==e['job']and jobs[0]['run_id']==e['run']and jobs[0]['status']=='completed'and jobs[0]['conclusion']=='success','exact original successful job')
 need(all(s['status']=='completed'and s['conclusion']=='success'for s in jobs[0]['steps']),'all original steps')
 found={}
 for kind,ik,bk,sk in [('compact','artifact','bytes','sha256'),('full','full_artifact','full_bytes','full_sha256')]:
  rs=[r for r in artifacts if r['id']==e[ik]];need(len(rs)==1,'one exact artifact');r=rs[0]
  need(r['size_in_bytes']==e[bk]and r['digest']=='sha256:'+e[sk]and r['workflow_run']['id']==e['run']and r['workflow_run']['head_sha']==e['head'],'artifact/run/head binding')
  found[kind]=dict(id=r['id'],bytes=r['size_in_bytes'],sha256=r['digest'][7:],name=r['name'],body_read=kind=='compact')
 return dict(run=e['run'],job=e['job'],head=e['head'],status='completed',conclusion='success',steps=jobs[0]['steps'],artifacts=found)
def audit_zip(label,ziproot,localroot,retrieval):
 e=EXPECTED[label];raw=read(ziproot/(label+'.zip'));match(raw,e,'exact original whole ZIP')
 old=next(x for x in retrieval['results']if x['label']==label)
 need(old['artifact_id']==e['artifact']and old['bytes']==len(raw)and old['sha256']==fact(raw)['sha256'],'original ROOT download binding')
 parts={};zi=[]
 with zipfile.ZipFile(io.BytesIO(raw))as z:
  need(z.testzip()is None,'every ZIP CRC')
  for inf in z.infolist():
   relative(inf.filename);need(not inf.is_dir()and inf.filename not in parts and not inf.flag_bits&1,'unique unencrypted ZIP member')
   b=z.read(inf);need(len(b)==inf.file_size,'full ZIP member');parts[inf.filename]=b
   zi.append(dict(name=inf.filename,bytes=len(b),compressed=inf.compress_size,CRC=inf.CRC,external_attr=inf.external_attr,identity=fact(b)))
 need([{k:r[k]for k in ('CRC','bytes','compressed','external_attr','name')}for r in zi]==old['members'],'all original ZIP metadata')
 need(set(parts)==({'native-evidence.tar','manifest.json','SHA256SUMS'}if label=='diagonal-cold'else{e['tar'],'archive-report.json'}),'complete ZIP population')
 members={};count=total=0
 with tarfile.open(fileobj=io.BytesIO(parts[e['tar']]),mode='r:*')as t:
  for inf in t:
   relative(inf.name);need(inf.name not in members and(inf.isfile()or inf.isdir()or inf.issym()),'unique ordinary TAR kind')
   row=dict(type=inf.type.decode('ascii'),mode=inf.mode,uid=inf.uid,gid=inf.gid,size=inf.size,mtime=inf.mtime,linkname=inf.linkname,pax_headers=dict(inf.pax_headers))
   if inf.isfile():
    f=t.extractfile(inf);need(f is not None,'readable member');b=f.read();need(len(b)==inf.size and not f.read(1),'full TAR EOF')
    row['identity']=fact(b);count+=1;total+=len(b);p=localroot/label/'members'/inf.name
    need(read(p)==b and stat.S_IMODE(p.lstat().st_mode)==inf.mode,'retained local bytes/mode')
   elif inf.issym():
    p=localroot/label/'members'/inf.name;need(not p.exists()and not p.is_symlink(),'link not recreated or followed')
   members[inf.name]=row
 need((len(members),count,total)==(e['members'],e['files'],e['member_bytes']),'all fixed TAR totals')
 prior=doc(read(localroot/label/'complete-member-index.json'))
 need(prior['members']==members and prior['historical_metadata_restored']is False and prior['symlinks_created']is False,'independent reread equals first collection')
 return dict(zip=fact(raw),zip_members=zi,tar=fact(parts[e['tar']]),members=members,tar_member_count=len(members),regular_files=count,member_bytes=total,symlinks=sum(r['type']=='2'for r in members.values())),parts
def process_receipts(root,m):
 out={}
 for name in sorted(m):
  if not name.endswith('/runner.json')or 'identity'not in m[name]:continue
  r=doc(body(root,m,name));base=name[:-len('runner.json')];streams={s:body(root,m,base+'runner.'+s)for s in ('stdout','stderr')}
  need(r['started']is True and r['exit_code']==0 and r['stdout_EOF']is True and r['stderr_EOF']is True and isinstance(r['argv'],list)and r['argv'],'original complete process terminal')
  need(not any(r.get(k)for k in ('timed_out','forced_cleanup','execution_error','cleanup_errors','running_descendants_after_cleanup')),'original cleanup complete')
  for s,b in streams.items():need(r[s+'_bytes']==len(b)and r[s+'_sha256']==fact(b)['sha256'],'complete original stream '+name)
  out[name]=dict(receipt=fact(body(root,m,name)),stdout=fact(streams['stdout']),stderr=fact(streams['stderr']),exit_code=0,pid=r['pid'],timeout_seconds=r['timeout_seconds'],argv=r['argv'],both_EOF=True,original_cleanup_pass=True)
 return out
