import base64,gzip,hashlib,io,json,lzma,shutil,stat,subprocess,sys,time,traceback,zipfile
from pathlib import Path
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
payload_raw=Path(sys.argv[1]).read_bytes();payload=json.loads(payload_raw)
assert Path(__file__).read_bytes()==payload['program'].encode()
O=Path('/tmp/heptatorch-native2962-complete-corpora-git-c10d-v1')
R='reports/typed_leaf_overlap2962_v1/complete-original-corpora-v1/'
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
"""Whole immutable archive admission; no execution or extraction of members."""
import hashlib, io, json, lzma, stat, zipfile

CHUNK = 1 << 20

def identity(data):
    return {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}

def safe_name(name):
    assert isinstance(name, str) and name and not name.startswith("/")
    assert not any(c in name for c in ("\\", "\x00", "\n", "\r", "\t"))
    assert all(part not in ("", ".", "..") for part in name.split("/"))
    return name

def strict_xz_stream(source, destination, expected):
    """Decode exactly one XZ stream with bounded output and require full EOF."""
    decoder = lzma.LZMADecompressor()
    total = 0
    digest = hashlib.sha256()
    at = 0
    while at < len(source):
        assert not decoder.eof, "trailing XZ data"
        block = source[at:at + CHUNK]
        at += len(block)
        while True:
            decoded = decoder.decompress(block, max_length=CHUNK)
            block = b""
            destination.write(decoded)
            total += len(decoded)
            digest.update(decoded)
            assert total <= expected["bytes"], "bounded complete ZIP length"
            if decoder.eof:
                assert not decoder.unused_data and at == len(source), "one complete XZ stream"
                break
            if decoder.needs_input:
                break
    assert decoder.eof and not decoder.unused_data, "complete XZ CRC and EOF"
    observed = {"bytes": total, "sha256": digest.hexdigest()}
    assert observed == expected, "entire decompressed ZIP identity"
    destination.flush()
    destination.seek(0)
    return observed

def verify_zip_members(source, manifest, expected_count, expected_bytes):
    """Read every full member, including CRC; check all original modes and names."""
    assert isinstance(manifest, dict) and len(manifest) == expected_count
    assert sum(record["bytes"] for record in manifest.values()) == expected_bytes
    for name in manifest:
        safe_name(name)
    total = 0
    with zipfile.ZipFile(source) as archive:
        infos = archive.infolist()
        assert len(infos) == expected_count and len({i.filename for i in infos}) == expected_count
        assert set(archive.namelist()) == set(manifest), "entire fixed member population"
        for info in infos:
            assert not info.is_dir()
            record = manifest[info.filename]
            assert info.file_size == record["bytes"]
            assert stat.S_IMODE(info.external_attr >> 16) == record["mode"], "original member mode"
            digest = hashlib.sha256()
            size = 0
            with archive.open(info) as member:
                while True:
                    block = member.read(CHUNK)
                    if not block:
                        break
                    size += len(block)
                    digest.update(block)
                    assert size <= record["bytes"]
            assert {"bytes": size, "sha256": digest.hexdigest()} == {k: record[k] for k in ("bytes", "sha256")}
            total += size
    assert total == expected_bytes
    return {"files": expected_count, "member_bytes": total,
            "all_names_modes_SHA256_ZIP_CRC_EOF_verified": True}

def complete_parts(data, prefix):
    safe_name(prefix)
    parts, files = [], {}
    for index, at in enumerate(range(0, len(data), CHUNK)):
        name = prefix + "/part-%03d.bin" % index
        block = data[at:at + CHUNK]
        files[name] = block
        parts.append({"path": name, "offset": at, **identity(block)})
    assert b"".join(files[row["path"]] for row in parts) == data
    return parts, files

assert read(Path(__file__))==payload['program'].encode()
assert read(Path(sys.argv[1]))==payload_raw
O.mkdir(exist_ok=False);put(O/'executed.py',payload['program'].encode());put(O/'payload.json',payload_raw)
result=dict(schema='heptatorch.native2962.complete-corpora-publication.v1',status='FAIL',entries=[],native_executed=False,Torch_executed=False,ref_changed=False)
uploads={};calls=0
try:
 import tempfile
 assert payload['schema']=='heptatorch.complete-original-corpora-publication.inputs.v1'
 assert [(r['label'],r['cases'],r['files'],r['member_bytes'])for r in payload['archives']]==[('full168',168,7037,128617102),('full408',408,16932,300167959),('original876',876,35294,468251239)]
 assert shutil.disk_usage(O).free>=20*(1<<30),'original retained20GiB publication floor'
 admitted=[]
 for specification in payload['archives']:
  label=specification['label'];scope=R+label+'/'
  xz=read(specification['source']);assert pin(xz)==specification['xz']
  original_manifest=read(specification['manifest_source']);assert pin(original_manifest)==specification['manifest_input']
  raw_manifest=gzip.decompress(original_manifest)if specification['manifest_compressed']else original_manifest
  if 'manifest_raw'in specification:assert pin(raw_manifest)==specification['manifest_raw']
  parsed=json.loads(raw_manifest);manifest=parsed['files']if isinstance(parsed.get('files'),dict)else parsed
  with tempfile.TemporaryFile(dir=O,prefix=label+'-zip-')as zip_file:
   strict_xz_stream(xz,zip_file,specification['zip'])
   verification=verify_zip_members(zip_file,manifest,specification['files'],specification['member_bytes'])
  manifest_gz=original_manifest if specification['manifest_compressed']else gzip.compress(raw_manifest,mtime=0)
  assert gzip.decompress(manifest_gz)==raw_manifest
  archive_parts,archive_files=complete_parts(xz,scope+'archive-xz')
  manifest_parts,manifest_files=complete_parts(manifest_gz,scope+'manifest-gzip')
  for name,data in {**archive_files,**manifest_files}.items():
   assert name not in uploads;uploads[name]=data
  index=dict(schema='heptatorch.native2962.complete-original-corpus-index.v1',label=label,cases=specification['cases'],original_xz=pin(xz),original_zip=specification['zip'],original_manifest=pin(raw_manifest),manifest_gzip=pin(manifest_gz),archive_parts=archive_parts,manifest_parts=manifest_parts,**verification,source_path=specification['source'],manifest_source_path=specification['manifest_source'],native_reexecuted=False,Torch_reexecuted=False,full_PyTorch_rewrite_complete=False,full_cold_parent_object_corpus_included=False,fixed_Torch_environment_included=False)
  uploads[scope+'index.json']=(json.dumps(index,sort_keys=True,indent=2)+'\n').encode()
  admitted.append(index)
 assert len(payload['members'])==47 and len(payload['extra_artifacts'])==8
 for name,row in payload['members'].items():
  safe_name(name);assert row['encoding']=='utf-8';data=row['content'].encode()
  assert pin(data)=={k:row[k]for k in('bytes','sha256')}and git(data)==row['git_sha']
  assert name not in uploads;uploads[name]=data
 for row in payload['extra_artifacts']:
  safe_name(row['path']);data=read(row['source']);assert pin(data)=={k:row[k]for k in('bytes','sha256')}
  if row['path'].endswith('.gz'):gzip.decompress(data)
  assert row['path']not in uploads;uploads[row['path']]=data
 for name,original_sdk in payload['raw_evidence'].items():
  safe_name(name);uploads[R+'original-runtime/'+name]=(json.dumps(original_sdk,sort_keys=True,indent=2)+'\n').encode()
 for name,content in payload['source_proof'].items():
  safe_name(name);uploads[R+'publication-source/'+name]=content.encode()
 uploads[R+'publication-source/executed.py']=payload['program'].encode()
 uploads[R+'publication-source/inputs.json']=payload_raw
 admission=dict(schema='heptatorch.native2962.complete-corpora-admission.v1',archives=admitted,total_members=sum(row['files']for row in admitted),total_member_bytes=sum(row['member_bytes']for row in admitted),total_xz_bytes=sum(row['original_xz']['bytes']for row in admitted),unchanged_original_metadata_members=47,whole_original_extra_artifacts=8,native_executed=False,Torch_executed=False,full_PyTorch_rewrite_complete=False)
 assert admission['total_members']==59263 and admission['total_member_bytes']==897036300 and admission['total_xz_bytes']==63685968
 dump(O/'complete-input-admission.json',admission)
 uploads[R+'complete-input-admission.json']=read(O/'complete-input-admission.json')
 uploads[R+'README.md']=payload['readme'].encode()
 for name in uploads:safe_name(name)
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
  message=b'Preserve complete2962 original168 408 and876 source and numerical corpora\n\nRead every frozen archive member and retain complete manifests, original metadata and runtime receipts. Publish bounded Git parts without numerical reruns or broadened qualification.\n'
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
 result.update(status='PASS_STANDARD_GIT_PUSH_COMPLETE_ORIGINAL_CORPORA_PENDING_INDEPENDENT_REMOTE_READBACK',complete_frozen_archive_members=59263,complete_case_populations=[168,408,876],whole_frozen_archives_and_manifest_gzip_verified=True,all_original_inputs_physically_unchanged=True,independent_remote_post_read_complete=False)
except BaseException:result['error']=traceback.format_exc()
result['git_calls']=calls;result['api_calls']=0;dump(O/'report.json',result)
print(json.dumps({k:result.get(k)for k in('status','files','total_bytes','api_calls','error')},sort_keys=True),flush=True)
raise SystemExit(0 if result['status'].startswith('PASS_')else 1)
