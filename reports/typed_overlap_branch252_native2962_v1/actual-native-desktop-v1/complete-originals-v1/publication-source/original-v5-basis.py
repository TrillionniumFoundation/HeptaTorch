import base64,gzip,hashlib,io,json,lzma,shutil,stat,subprocess,sys,time,traceback,zipfile
from pathlib import Path
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
payload_raw=Path(sys.argv[1]).read_bytes();payload=json.loads(payload_raw)
assert Path(__file__).read_bytes()==payload['program'].encode()
M=Path('/tmp/heptatorch-bound2962-all324-plus84-source-c10d-v1')
O=Path('/tmp/heptatorch-bound2962-full408-git-publication-c10d-v5')
R='reports/typed_leaf_overlap2962_v1/native-populations408-v1/source/'
OLD=Path('/tmp/heptatorch-viewbounds216-original2954-failure-custody-c10d-v1')
RO='reports/typed_leaf_overlap2954_v1/native216-v1/complete-originals-v1/'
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
assert read(Path(__file__))==payload['program'].encode()
assert read(Path(sys.argv[1]))==payload_raw
O.mkdir(exist_ok=False);put(O/'executed.py',payload['program'].encode());put(O/'payload.json',payload_raw)
result=dict(schema='heptatorch.bound2962.full408.source-publication.v1',status='FAIL',entries=[],native_executed=False,Torch_executed=False,ref_changed=False)
uploads={};calls=0
try:
 whole=read(M/'report.json');assert pin(whole)==dict(bytes=16990,sha256='7136c0e41db0c44b17d416d440bed083a1337ac35596b6fffe2f0cf321f11ac1')
 report=json.loads(whole);assert report['status']=='PASS_COMPLETE108_216_84_FIXED_INPUTS_FULL_INVERSES_AND_OWNER_SOURCE_ONLY'and report['total_cases']==408 and report['total_backwards']==1224 and not report['native_executed']and not report['Torch_executed']
 for name in('executed.py','request-payload.json','report.json'):uploads[R+name]=read(M/name)
 for proof in report['populations']:
  pop=proof['population'];source=Path(proof['source']);root=source.parent;stem={'full108':'overlap108','full216':'viewbounds216','full84':'prefix84'}[pop]
  assert proof['terminal']['exit_code']==0 and proof['terminal']['stdout_EOF']and proof['terminal']['stderr_EOF']and proof['terminal']['stdout']['bytes']==proof['terminal']['stderr']['bytes']==0
  fixture=read(source/'fixture'/(stem+'.py'));wrapper=read(source/'run_bound.py')
  assert pin(fixture)==proof['fixture']and pin(wrapper)==proof['wrapper']
  assert reverse(fixture,proof['fixture_edits'])==read(source/'basis-fixture.py')and reverse(wrapper,proof['wrapper_edits'])==read(source/'basis-run_bound.py')
  manifest=json.loads(read(root/'source-manifest.json'))
  actual={str(p.relative_to(source))for p in source.rglob('*')if p.is_file()};assert actual==set(manifest)
  for name,record in manifest.items():
   path=source/name;b=read(path);assert pin(b)=={k:record[k]for k in('bytes','sha256')}and stat.S_IMODE(path.stat().st_mode)==record['mode'];uploads[R+pop+'/source/'+name]=b
  check=read(root/'source-check/report.json');compressed=read(root/'source-check.json.gz')
  assert pin(check)==proof['source_check']and pin(compressed)==proof['source_check_gzip']and gzip.decompress(compressed)==check
  checked=json.loads(check);assert checked['planned_cases']==int(pop[4:])and checked['backward_calls']==3*int(pop[4:])and len(checked['plan'])==int(pop[4:])and not checked['native_executed']and not checked['Torch_executed']
  for name in('source-manifest.json','derivation.json','source-check-terminal.json','source-check.stdout','source-check.stderr','source-check.json.gz'):uploads[R+pop+'/'+name]=read(root/name)
 for name,text in payload['extras'].items():uploads[R+'evidence/'+name]=text.encode()
 old_xz=read(OLD/'complete-originals.zip.xz');old_manifest_raw=read(OLD/'complete-file-manifest.json')
 assert pin(old_xz)==dict(bytes=825808,sha256='60b04653c55c7048a1adb8ead7159bdf2989a891c97571da6ee7f09cee2cead6')and pin(old_manifest_raw)==dict(bytes=135483,sha256='2ba3c00d87569e691cb98b619f5bb43e8f261bb81753f090363f4d2ff64aec62')
 decoder=lzma.LZMADecompressor();old_zip=decoder.decompress(old_xz);assert decoder.eof and not decoder.unused_data and pin(old_zip)==dict(bytes=22042571,sha256='aec6aa586a94cd21a02a08cfb555aab23c9260f21d146fd1b4a4666e452d7dfc')
 manifest=json.loads(old_manifest_raw)
 with zipfile.ZipFile(io.BytesIO(old_zip))as archive:
  assert len(archive.infolist())==len(manifest)==311 and set(archive.namelist())==set(manifest)
  for info in archive.infolist():
   b=archive.read(info);record=manifest[info.filename];assert pin(b)=={k:record[k]for k in('bytes','sha256')}and stat.S_IMODE(info.external_attr>>16)==record['mode']
  assert archive.testzip()is None
 parts=[]
 for i,at in enumerate(range(0,len(old_xz),196608)):
  name=RO+'archive-xz/part-%02d.bin'%i;b=old_xz[at:at+196608];uploads[name]=b;parts.append(dict(path=name,offset=at,**pin(b)))
 uploads[RO+'archive-xz/manifest.json']=(json.dumps(dict(original_xz=pin(old_xz),original_zip=pin(old_zip),parts=parts,files=311,original_native_result='FAIL',numerical_rerun=False),sort_keys=True,indent=2)+'\n').encode()
 for name in('complete-file-manifest.json','summary.json','executed.py','actual-report.json.gz'):uploads[RO+name]=read(OLD/name)
 previous=Path('/tmp/heptatorch-viewbounds216-original2954-failure-git-transport-c10d-v1')
 for name in('report.json','00-natural-rate.stdout','00-natural-rate.stderr','00-natural-rate.terminal.json'):uploads[RO+'original-quota-failure/'+name]=read(previous/name)
 current=Path('/tmp/heptatorch-viewbounds216-original2954-failure-git-transport-c10d-v2')
 for name in('report.json','executed.py','00-natural-rate.stdout','00-natural-rate.stderr','00-natural-rate.terminal.json','02-post.stdout','02-post.stderr','02-post.terminal.json','03-get.terminal.json'):uploads[RO+'original-archive-transport-v2/'+name]=read(current/name)
 previous_v4=Path('/tmp/heptatorch-bound2962-full408-git-publication-c10d-v4')
 previous_report=read(previous_v4/'report.json')
 assert pin(previous_report)==dict(bytes=52296,sha256='7be2d7b87151cd0777531f090bf8416a93d0461b668b69f743e719cc065a03ff')
 previous_result=json.loads(previous_report)
 assert previous_result['status']=='FAIL'and previous_result['ref_changed']is False and previous_result['ref_change_status']=='not_requested'and previous_result['files']==119 and previous_result['total_bytes']==3103455
 failed_manifest={};failed_archive=io.BytesIO()
 with zipfile.ZipFile(failed_archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9)as archive:
  for path in sorted(previous_v4.iterdir()):
   if path.name=='git':continue
   b=read(path);mode=stat.S_IMODE(path.stat().st_mode)
   info=zipfile.ZipInfo(path.name,date_time=(1980,1,1,0,0,0));info.create_system=3;info.external_attr=(stat.S_IFREG|mode)<<16;info.compress_type=zipfile.ZIP_DEFLATED
   archive.writestr(info,b);failed_manifest[path.name]=dict(**pin(b),mode=mode)
 failed_zip=failed_archive.getvalue()
 with zipfile.ZipFile(io.BytesIO(failed_zip))as archive:
  assert len(archive.infolist())==len(failed_manifest)and set(archive.namelist())==set(failed_manifest)
  for info in archive.infolist():
   row=failed_manifest[info.filename];assert pin(archive.read(info))=={k:row[k]for k in('bytes','sha256')}and stat.S_IMODE(info.external_attr>>16)==row['mode']
  assert archive.testzip()is None
 uploads[R+'normal-git-v4-failure/complete-process-originals.zip']=failed_zip
 uploads[R+'normal-git-v4-failure/complete-process-manifest.json']=(json.dumps(dict(schema='heptatorch.normal-git-v4.complete-process-log-custody.v1',archive=pin(failed_zip),files=failed_manifest,excluded_subtree='git',scope='Every complete original top-level process log, script, payload and report; the bare Git object store is excluded.',original_result='FAIL',original_ref_change_requested=False,native_rerun=False),sort_keys=True,indent=2)+'\n').encode()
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
 succeeded=False
 for attempt in range(3):
  label='attempt-%02d-'%attempt
  command(label+'fetch',['--git-dir='+str(repository),'fetch','--no-tags','--depth=1','--filter=blob:none','origin','refs/heads/main'],limit=300)
  stdout,unused,terminal=command(label+'parent',['--git-dir='+str(repository),'rev-parse','FETCH_HEAD'])
  parent=stdout.decode().strip();assert len(parent)==40 and all(c in '0123456789abcdef'for c in parent)
  listing,unused,terminal=command(label+'tree-before',['--git-dir='+str(repository),'ls-tree','-r','-z','--full-tree',parent])
  existing=parse_git_tree(listing)
  for row in entries:
   assert row['path']not in existing or existing[row['path']]==(row['mode'],row['type'],row['sha']),('concurrent different bytes at owned publication path',row['path'])
  command(label+'read-tree',['--git-dir='+str(repository),'read-tree',parent])
  index_body=b''.join(('%s %s\t%s\n'%(row['mode'],row['sha'],row['path'])).encode()for row in entries)
  command(label+'update-index',['--git-dir='+str(repository),'update-index','--index-info'],index_body)
  stdout,unused,terminal=command(label+'write-tree',['--git-dir='+str(repository),'write-tree','--missing-ok'])
  tree=stdout.decode().strip();assert len(tree)==40
  after_listing,unused,after_terminal=command(label+'complete-tree-after',['--git-dir='+str(repository),'ls-tree','-r','-z','--full-tree',tree])
  wanted=dict(existing);wanted.update({row['path']:(row['mode'],row['type'],row['sha'])for row in entries})
  assert parse_git_tree(after_listing)==wanted,'entire base tree preserved with only the exact owned additions'
  result['entire_base_and_candidate_tree_exactly_verified']=True
  message=b'Preserve complete2962 408-case sources and native terminals; retain original2954 failure archive\n\nInclude whole source inverses, fixed reference inputs and original native terminal records. Keep failed and unknown transport attempts immutable. Complete numeric Owner archives are published separately.\n'
  stdout,unused,terminal=command(label+'commit',['--git-dir='+str(repository),'commit-tree',tree,'-p',parent],message)
  commit=stdout.decode().strip();assert len(commit)==40
  result.update(prepared_commit=commit,parent=parent,tree=tree,attempt=attempt,ref_change_status='publication_requested')
  dump(O/(label+'publication-intent.json'),result)
  stdout,stderr,terminal=command(label+'push',['--git-dir='+str(repository),'push','--porcelain','origin',commit+':refs/heads/main'],limit=300,permit_failure=True)
  if terminal['exit_code']==0 and not terminal['timed_out']:
   result.update(ref_changed=True,ref_change_status='confirmed_success',commit=commit,push_terminal=terminal,preserved_original_tree_entries=len(existing));succeeded=True;break
  response=stdout+stderr
  if not terminal['timed_out']and b'[rejected]'in response and (b'fetch first'in response or b'non-fast-forward'in response):
   result['ref_change_status']='rejected_non_fast_forward';continue
  result['ref_change_status']='unknown_or_transport_failed';raise AssertionError(('ordinary Git push requires original-intent reconciliation',terminal))
 assert succeeded,'three ordinary non-force pushes rejected by concurrent main changes'
 for path,(b,meta)in list(snapshots.items()):
  assert read(path)==b and snapshots[path][1]==meta
 result.update(status='PASS_STANDARD_GIT_PUSH_FULL408_SOURCE_AND_ORIGINAL2954_FAILURE_PENDING_INDEPENDENT_REMOTE_READBACK',complete_original2954_failure_members=311,complete_source_populations=[108,216,84],whole_source_inverses_and_gzip_reports_verified=True,all_original_inputs_physically_unchanged=True,independent_remote_post_read_complete=False)
except BaseException:result['error']=traceback.format_exc()
result['git_calls']=calls;result['api_calls']=0;dump(O/'report.json',result)
print(json.dumps({k:result.get(k)for k in('status','files','total_bytes','api_calls','error')},sort_keys=True),flush=True)
raise SystemExit(0 if result['status'].startswith('PASS_')else 1)
