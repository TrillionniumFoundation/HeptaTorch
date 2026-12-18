import base64,gzip,hashlib,io,json,lzma,shutil,stat,subprocess,sys,time,traceback,zipfile
from pathlib import Path
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
payload_raw=Path(sys.argv[1]).read_bytes();payload=json.loads(payload_raw)
assert Path(__file__).read_bytes()==payload['program'].encode()
O=Path('/tmp/heptatorch-entry3485-failed-cold-complete-git-c10d-v1')
R='reports/portable_f64_factory3485_entry_cold_v1/desktop-cold-A-failure-v1/complete-originals-v1/'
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
"""Complete immutable failed-cold ZIP admission; ordinary file reads only."""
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
assert read(Path(__file__))==payload['program'].encode()
assert read(Path(sys.argv[1]))==payload_raw
O.mkdir(exist_ok=False);put(O/'executed.py',payload['program'].encode());put(O/'payload.json',payload_raw)
result=dict(schema='heptatorch.entry3485.failed-cold.evidence-publication.v1',status='FAIL',entries=[],native_executed=False,Torch_executed=False,ref_changed=False,main_ref_changed=False)
uploads={};calls=0
try:
 assert payload['schema']=='heptatorch.entry3485.failed-cold.complete-publication.inputs.v1'
 assert shutil.disk_usage(O).free>=20*(1<<30),'original retained20GiB publication floor'
 specification=payload['archive']
 assert specification['source']=='/tmp/heptatorch-final3485-entry-coldA-complete-preservation-c10d-v1/complete-originals.zip'
 assert specification['zip']==dict(bytes=55666417,sha256='183f28b9e782f0e2464832563eeefa9478000666ffaab830660138efb90c938c')
 assert specification['report_source']=='/tmp/heptatorch-final3485-entry-coldA-complete-preservation-c10d-v1/report.json'
 assert specification['report']==dict(bytes=139441,sha256='15922da1ca94b2436878d7e2b13da886b50af39206c84e018a1d956b01ea5c9d')
 preservation_raw=read(specification['report_source']);assert pin(preservation_raw)==specification['report']
 preservation=json.loads(preservation_raw)
 assert preservation['status']=='PASS_COMPLETE_FAILED_COLD_AND_FINITE_DIAGNOSTIC_ORIGINALS_READBACK_ONLY'
 assert preservation['archive']==dict(path=specification['source'],**specification['zip'])
 assert preservation['files']==222 and preservation['directories']==26 and preservation['raw_file_bytes']==865596739
 assert preservation['all_original_bytes_and_physical_metadata_unchanged'] is True
 assert preservation['all_members_whole_crc_eof_and_sha_verified'] is True
 assert preservation['historical_cold_failure_remains_failure'] is True
 assert preservation['native_compiler_or_application_executed_by_archiver'] is False
 assert preservation['cold_or_numeric_qualification_transferred'] is False
 assert preservation['full_external_source_input_tree_archived'] is False
 archive_raw=read(specification['source']);assert pin(archive_raw)==specification['zip']
 assert archive_raw[-22:-18]==b'PK\x05\x06' and archive_raw[-2:]==b'\0\0','exact whole physical ZIP EOF'
 manifest=preservation['members'];expected={}
 for name,row in manifest.items():
  safe_name(name);assert row['type'] in ('file','directory')
  directory=row['type']=='directory';member=name+('/'if directory else '')
  assert member not in expected and isinstance(row['mode'],int) and 0<=row['mode']<=0o7777
  expected[member]=(row,(stat.S_IFDIR if directory else stat.S_IFREG)|row['mode'])
 assert len(expected)==248 and sum(r['type']=='file'for r in manifest.values())==222
 total=0
 with zipfile.ZipFile(io.BytesIO(archive_raw))as z:
  infos=z.infolist();assert not z.comment and len(infos)==len(expected)==len({i.filename for i in infos})
  assert set(z.namelist())==set(expected),'every original complete member'
  for info in infos:
   row,mode=expected[info.filename]
   assert info.create_system==3 and not(info.flag_bits&1) and (info.external_attr>>16)==mode
   assert info.is_dir()==stat.S_ISDIR(mode)
   want=dict(bytes=0,sha256=hashlib.sha256(b'').hexdigest())if row['type']=='directory'else{k:row[k]for k in('bytes','sha256')}
   assert info.file_size==want['bytes'];h=hashlib.sha256();n=0
   with z.open(info)as f:
    while True:
     b=f.read(CHUNK)
     if not b:break
     h.update(b);n+=len(b);assert n<=want['bytes']
   assert dict(bytes=n,sha256=h.hexdigest())==want,'whole original member CRC EOF SHA256'
   total+=n
 assert total==865596739
 parts,partfiles=complete_parts(archive_raw,R+'archive-zip');uploads.update(partfiles)
 index=dict(schema='heptatorch.entry3485.failed-cold.complete-original-index.v1',
  original_zip=pin(archive_raw),original_preservation_report=pin(preservation_raw),archive_parts=parts,
  files=222,directories=26,entries=248,original_member_bytes=865596739,
  all_names_types_modes_SHA256_ZIP_CRC_EOF_verified=True,original_cold_job='1a289de3227-774e-5c53',
  original_archive_job='1a289fd2b36-774e-5d7e',historical_cold_failure_remains_failure=True,
  original_complete_source_report_included=True,original_complete_independent_source_replay_included=True,
  full_external_source_input_tree_archived=False,native_reexecuted=False,Torch_reexecuted=False,
  cold_or_numeric_qualification_transferred=False)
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
 evidence_ref='refs/heads/evidence/entry3485-failed-cold-complete-originals-c10d-v1'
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
 message=b'Preserve complete entry3485 failed cold and finite diagnostic originals on isolated evidence ref\n\nThis is transport only; main is unchanged. All fixed archive members and whole local blobs were read. Independent main CAS and complete remote readback remain required.\n'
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
 result.update(status='PASS_STANDARD_GIT_EVIDENCE_PUSH_COMPLETE_FAILED_COLD_PENDING_MAIN_CAS_AND_INDEPENDENT_REMOTE_READBACK',complete_frozen_archive_members=248,historical_cold_failure_remains_failure=True,whole_frozen_archive_and_manifest_verified=True,all_original_inputs_physically_unchanged=True,independent_remote_post_read_complete=False)
except BaseException:result['error']=traceback.format_exc()
result['git_calls']=calls;result['api_calls']=0;dump(O/'report.json',result)
print(json.dumps({k:result.get(k)for k in('status','files','total_bytes','api_calls','error')},sort_keys=True),flush=True)
raise SystemExit(0 if result['status'].startswith('PASS_')else 1)
