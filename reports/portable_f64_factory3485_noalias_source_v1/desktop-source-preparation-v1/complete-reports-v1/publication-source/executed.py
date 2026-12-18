import base64,gzip,hashlib,io,json,lzma,shutil,stat,subprocess,sys,time,traceback,zipfile
from pathlib import Path
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
payload_raw=Path(sys.argv[1]).read_bytes();payload=json.loads(payload_raw)
assert Path(__file__).read_bytes()==payload['program'].encode()
O=Path('/tmp/heptatorch-noalias3485-complete-source-reports-git-c10d-v1')
R='reports/portable_f64_factory3485_noalias_source_v1/desktop-source-preparation-v1/complete-reports-v1/'
REPO='TrillionniumFoundation/HeptaTorch'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def git(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def parse_git_tree(raw):
 result={}
 for item in raw.split(b'\0'):
  if not item:continue
  metadata,name=item.split(b'\t',1);mode,kind,sha=metadata.decode().split();name=name.decode()
  assert name not in result and len(sha)==40 and all(c in '0123456789abcdef'for c in sha)
  result[name]=(mode,kind,sha)
 return result
def verify_local_blobs(raw,entries,uploads):
 at=0
 for row in entries:
  end=raw.index(b'\n',at);header=raw[at:end]
  data=uploads[row['path']]
  assert header==('%s blob %d'%(row['sha'],len(data))).encode(),'complete owned blob header'
  start=end+1;finish=start+len(data)
  assert raw[start:finish]==data and raw[finish:finish+1]==b'\n','every complete owned blob payload'
  at=finish+1
 assert at==len(raw),'complete owned blob EOF'
 return True
snapshots={}
def read(path):
 path=Path(path);a=path.lstat();assert stat.S_ISREG(a.st_mode)and a.st_nlink==1 and not path.is_symlink()
 b=path.read_bytes();z=path.lstat();fields=('st_dev','st_ino','st_size','st_mode','st_mtime_ns','st_ctime_ns','st_nlink')
 assert all(getattr(a,k)==getattr(z,k)for k in fields)
 snapshots[str(path)]=(b,tuple(getattr(a,k)for k in fields));return b
def put(path,b):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open('xb')as f:f.write(b)
 path.chmod(0o644)
def dump(path,j):put(path,(json.dumps(j,sort_keys=True,indent=2)+'\n').encode())
def reverse(b,edits):
 for e in reversed(edits):
  a=e['old'].encode();n=e['new'].encode();at=e['offset'];assert b[at:at+len(n)]==n;b=b[:at]+a+b[at+len(n):]
 return b
"""Two full immutable source reports; streaming raw/gzip equality before publication."""
CHUNK=1<<20
def safe_name(name):
 assert isinstance(name,str) and name and not name.startswith('/')
 assert not any(c in name for c in ('\\','\x00','\n','\r','\t'))
 assert all(p not in ('','.','..')for p in name.split('/'))
 return name
def complete_parts(data,prefix):
 safe_name(prefix);parts=[];files={}
 for index,at in enumerate(range(0,len(data),CHUNK)):
  name=prefix+'/part-%03d.bin'%index;block=data[at:at+CHUNK]
  files[name]=block;parts.append(dict(path=name,offset=at,**pin(block)))
 assert b''.join(files[r['path']]for r in parts)==data
 return parts,files
def full_report(row):
 path=Path(row['source_path']);before=path.lstat()
 fields=('st_dev','st_ino','st_size','st_mode','st_mtime_ns','st_ctime_ns','st_nlink')
 metadata={k:getattr(before,k)for k in fields}
 assert stat.S_ISREG(before.st_mode)and before.st_nlink==1 and not path.is_symlink()
 assert metadata==row['before']==row['after'],'original report physical identity unchanged'
 compressed=read(row['gzip']['path'])
 assert pin(compressed)=={k:row['gzip'][k]for k in('bytes','sha256')}
 h=hashlib.sha256();n=0
 with path.open('rb')as original,gzip.GzipFile(fileobj=io.BytesIO(compressed))as decoded:
  while True:
   b=decoded.read(CHUNK);actual=original.read(len(b)) if b else original.read(1)
   assert actual==b,'every original byte equals decoded report'
   if not b:break
   h.update(b);n+=len(b);assert n<=row['raw']['bytes']
 assert dict(bytes=n,sha256=h.hexdigest())==row['raw'],'full gzip CRC EOF raw SHA256'
 after=path.lstat();assert {k:getattr(after,k)for k in fields}==metadata
 return compressed
assert read(Path(__file__))==payload['program'].encode()
assert read(Path(sys.argv[1]))==payload_raw
O.mkdir(exist_ok=False);put(O/'executed.py',payload['program'].encode());put(O/'payload.json',payload_raw)
result=dict(schema='heptatorch.noalias3485.source-reports.evidence-publication.v1',status='FAIL',entries=[],native_executed=False,Torch_executed=False,ref_changed=False,main_ref_changed=False)
uploads={};calls=0
try:
 assert payload['schema']=='heptatorch.noalias3485.source-reports.complete-publication.inputs.v1'
 assert shutil.disk_usage(O).free>=20*(1<<30),'original retained20GiB publication floor'
 specification=payload['preservation']
 assert specification['source']=='/tmp/heptatorch-final3485-noalias-source-reports-preservation-c10d-v1/report.json'
 assert specification['pin']==dict(bytes=3038,sha256='d27fcdd7a7c8c76fbb3f3e895330bcf97c13cf09e50f2670842b070f2c897ece')
 preservation_raw=read(specification['source']);assert pin(preservation_raw)==specification['pin']
 preservation=json.loads(preservation_raw)
 assert preservation['status']=='PASS_TWO_COMPLETE_ACTUAL_SOURCE_REPORTS_PRESERVATION_ONLY'
 assert preservation['all_gzip_full_CRC_EOF_SHA_verified']is True
 assert preservation['all_original_bytes_and_physical_metadata_unchanged']is True
 assert preservation['source_gates_reexecuted']is False
 assert preservation['native_or_compiler_or_Torch_executed']is False
 assert preservation['cold_or_numerical_qualification_transferred']is False
 assert preservation['source_tree_archived']is False
 assert len(preservation['reports'])==2
 expected=[
  ('complete-source-report',105196887,'3e4a46ededd9b43ceab2f25e400983d6e336a7e6ba7dd0208240f775f0992533',4812551,'683bb9b9336bfd39729eeb1a200106a9150e1ff5973dbca01a38cecf70493c73'),
  ('independent-source-replay',136588656,'4218e3969fb5dd299990167719ec6a3f2fa8c567ae7a1da102b5680277f2756f',6354357,'cd3b3648f6fcc250e0b0ca99199e15fef37778e34e4b690d05b256503e5c02ed')]
 reports=[]
 for row,(name,n,h,cn,ch)in zip(preservation['reports'],expected,strict=True):
  assert row['name']==name and row['raw']==dict(bytes=n,sha256=h)
  assert {k:row['gzip'][k]for k in('bytes','sha256')}==dict(bytes=cn,sha256=ch)
  compressed=full_report(row);parts,partfiles=complete_parts(compressed,R+'reports/'+name)
  assert not(set(partfiles)&set(uploads));uploads.update(partfiles)
  reports.append(dict(name=name,gzip=pin(compressed),raw=row['raw'],parts=parts,original_path=row['source_path'],physical=row['before']))
 index=dict(schema='heptatorch.noalias3485.complete-source-reports-index.v1',
  preservation_report=pin(preservation_raw),reports=reports,original_raw_bytes=241785543,
  all_original_bytes_and_physical_metadata_unchanged=True,
  all_gzip_CRC_EOF_SHA_and_original_raw_equality_verified=True,
  original_source_job='1a28a1a8ad3-774e-5e94',original_independent_verify_job='1a28a220ea5-774e-5ed6',
  original_preservation_job='1a28a30c5d8-774e-5f55',source_tree_archived=False,
  source_gates_reexecuted=False,native_reexecuted=False,Torch_reexecuted=False,
  cold_or_numeric_qualification_transferred=False)
 assert sum(r['raw']['bytes']for r in reports)==index['original_raw_bytes']
 uploads[R+'index.json']=(json.dumps(index,sort_keys=True,indent=2)+'\n').encode()
 uploads[R+'preservation-report.json']=preservation_raw
 for name,row in payload['members'].items():
  safe_name(name);assert name.startswith(R)and row['encoding']=='utf-8'
  b=row['content'].encode();assert pin(b)=={k:row[k]for k in('bytes','sha256')}and git(b)==row['git_sha']
  assert name not in uploads;uploads[name]=b
 for name,content in payload['source_proof'].items():
  safe_name(name);assert R+'publication-source/'+name not in uploads
  uploads[R+'publication-source/'+name]=content.encode()
 uploads[R+'publication-source/executed.py']=payload['program'].encode()
 uploads[R+'publication-source/inputs.json']=payload_raw
 dump(O/'complete-input-admission.json',index)
 uploads[R+'complete-input-admission.json']=read(O/'complete-input-admission.json')
 uploads[R+'README.md']=payload['readme'].encode()
 for name in uploads:safe_name(name);assert name.startswith(R)
 import os,signal
 git_program=shutil.which('git');gh=shutil.which('gh');assert git_program and gh
 environment=os.environ.copy()
 for key in list(environment):
  if key.startswith('GIT_TRACE')or key=='GIT_CURL_VERBOSE':environment.pop(key)
 environment['GIT_TERMINAL_PROMPT']='0'
 environment.update(GIT_AUTHOR_NAME='HeptaTorch Automation',GIT_AUTHOR_EMAIL='heptatorch-automation@users.noreply.github.com',GIT_COMMITTER_NAME='HeptaTorch Automation',GIT_COMMITTER_EMAIL='heptatorch-automation@users.noreply.github.com')
 common=[git_program,'-c','credential.helper=','-c','credential.helper=!'+gh+' auth git-credential','-c','core.autocrlf=false']
 def command(label,args,body=None,limit=120,permit_failure=False):
  global calls
  argv=[*common,*args];started=time.monotonic()
  child=subprocess.Popen(argv,stdin=subprocess.DEVNULL if body is None else subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=environment,process_group=0)
  timed_out=False
  try:stdout,stderr=child.communicate(body,timeout=limit)
  except subprocess.TimeoutExpired:
   timed_out=True
   try:os.killpg(child.pid,signal.SIGKILL)
   except ProcessLookupError:pass
   stdout,stderr=child.communicate()
  put(O/(label+'.stdout'),stdout);put(O/(label+'.stderr'),stderr)
  terminal=dict(argv=argv,pid=child.pid,exit_code=child.returncode,timed_out=timed_out,stdout=pin(stdout),stderr=pin(stderr),stdout_EOF=True,stderr_EOF=True,elapsed_seconds=time.monotonic()-started)
  dump(O/(label+'.terminal.json'),terminal);calls+=1
  if not permit_failure:assert child.returncode==0 and not timed_out,(label,child.returncode,timed_out)
  return stdout,stderr,terminal
 repository=O/'git';url='https://github.com/'+REPO+'.git'
 command('git-init',['init','--bare','--template=',str(repository)])
 command('git-remote',['--git-dir='+str(repository),'remote','add','origin',url])
 command('git-promisor',['--git-dir='+str(repository),'config','remote.origin.promisor','true'])
 command('git-filter',['--git-dir='+str(repository),'config','remote.origin.partialclonefilter','blob:none'])
 entries=[]
 for index,(name,b)in enumerate(sorted(uploads.items())):
  expected=git(b)
  made,unused,terminal=command('blob-%03d'%index,['--git-dir='+str(repository),'hash-object','-w','--stdin'],b)
  assert made.decode().strip()==expected
  entries.append(dict(path=name,sha=expected,mode='100644',type='blob',**pin(b),whole_local_object_equal=True,whole_remote_post_read_equal=False))
 result.update(entries=entries,files=len(entries),total_bytes=sum(map(len,uploads.values())),transport='standard Git smart HTTP with the existing gh credential helper',REST_calls=0,ref_changed=False,ref_change_status='not_requested',force_used=False)
 local_blobs,unused,local_terminal=command('verify-all-owned-blob-bytes',['--git-dir='+str(repository),'cat-file','--batch'],('\n'.join(row['sha']for row in entries)+'\n').encode())
 assert verify_local_blobs(local_blobs,entries,uploads)
 result['whole_owned_local_object_readback_complete']=True
 evidence_ref='refs/heads/evidence/noalias3485-complete-source-reports-c10d-v1'
 result['target_ref']=evidence_ref
 observed,stderr,terminal=command('evidence-ref-admission',['--git-dir='+str(repository),'ls-remote','--exit-code','origin',evidence_ref],limit=120,permit_failure=True)
 assert not terminal['timed_out'] and terminal['exit_code']==2 and observed==b'','new exact evidence ref must be absent'
 command('evidence-empty-index',['--git-dir='+str(repository),'read-tree','--empty'])
 index_body=b''.join(('%s %s\t%s\n'%(row['mode'],row['sha'],row['path'])).encode()for row in entries)
 command('evidence-index',['--git-dir='+str(repository),'update-index','--index-info'],index_body)
 stdout,unused,terminal=command('evidence-write-tree',['--git-dir='+str(repository),'write-tree'])
 tree=stdout.decode().strip();assert len(tree)==40
 listing,unused,terminal=command('evidence-complete-tree',['--git-dir='+str(repository),'ls-tree','-r','-z','--full-tree',tree])
 assert parse_git_tree(listing)=={row['path']:(row['mode'],row['type'],row['sha'])for row in entries},'all and only the exact frozen evidence blobs'
 result['complete_owned_evidence_tree_verified']=True
 message=b'Preserve two complete noalias3485 source reports and immutable original receipts on isolated evidence ref\n\nThis is transport only; main is unchanged. All fixed archive members and whole local blobs were read. Independent main CAS and complete remote readback remain required.\n'
 stdout,unused,terminal=command('evidence-commit',['--git-dir='+str(repository),'commit-tree',tree],message)
 commit=stdout.decode().strip();assert len(commit)==40
 result.update(prepared_commit=commit,tree=tree,ref_change_status='evidence_publication_requested')
 dump(O/'evidence-publication-intent.json',result)
 stdout,stderr,terminal=command('evidence-push',['--git-dir='+str(repository),'push','--porcelain','origin',commit+':'+evidence_ref],limit=300,permit_failure=True)
 if terminal['exit_code']!=0 or terminal['timed_out']:
  result['ref_change_status']='unknown_or_failed_requires_original_evidence_intent_reconciliation'
  raise AssertionError(('ordinary Git evidence push requires original-intent reconciliation',terminal))
 result.update(ref_changed=True,ref_change_status='confirmed_evidence_success',commit=commit,push_terminal=terminal,main_ref_changed=False)
 for path,(b,meta)in list(snapshots.items()):
  assert read(path)==b and snapshots[path][1]==meta
 for row in preservation['reports']:full_report(row)
 result.update(status='PASS_STANDARD_GIT_EVIDENCE_PUSH_COMPLETE_SOURCE_REPORTS_PENDING_MAIN_CAS_AND_INDEPENDENT_REMOTE_READBACK',complete_source_reports=2,complete_original_raw_bytes=241785543,whole_gzip_CRC_EOF_SHA_and_original_raw_equality_verified=True,all_original_inputs_physically_unchanged=True,independent_remote_post_read_complete=False)
except BaseException:result['error']=traceback.format_exc()
result['git_calls']=calls;result['api_calls']=0;dump(O/'report.json',result)
print(json.dumps({k:result.get(k)for k in('status','files','total_bytes','api_calls','error')},sort_keys=True),flush=True)
raise SystemExit(0 if result['status'].startswith('PASS_')else 1)
