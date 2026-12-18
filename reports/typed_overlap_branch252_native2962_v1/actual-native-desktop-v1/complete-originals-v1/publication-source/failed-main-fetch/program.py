import base64,gzip,hashlib,io,json,lzma,shutil,stat,subprocess,sys,time,traceback,zipfile
from pathlib import Path
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
payload_raw=Path(sys.argv[1]).read_bytes();payload=json.loads(payload_raw)
assert Path(__file__).read_bytes()==payload['program'].encode()
O=Path('/tmp/heptatorch-branch252-native2962-complete-git-c10d-v1')
R='reports/typed_overlap_branch252_native2962_v1/actual-native-desktop-v1/complete-originals-v1/'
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
"""Exact immutable native252 ZIP admission; ordinary file reads only."""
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

def verify_zip_members(source, raw_manifest, expected_counts):
    manifest = json.loads(raw_manifest)
    records = manifest["files"]
    assert isinstance(records, dict) and records
    assert all(row["kind"] in ("file", "directory") for row in records.values())
    files = sum(row["kind"] == "file" for row in records.values())
    directories = sum(row["kind"] == "directory" for row in records.values())
    member_bytes = sum(row["bytes"] for row in records.values())
    assert (files, directories, member_bytes) == tuple(expected_counts)
    assert (manifest["file_count"], manifest["directory_count"], manifest["regular_bytes"]) == tuple(expected_counts)
    expected = {}
    for name, row in records.items():
        safe_name(name)
        assert name != "complete-file-manifest.json"
        assert isinstance(row["bytes"], int) and row["bytes"] >= 0
        assert isinstance(row["mode"], int) and 0 <= row["mode"] <= 0o7777
        assert len(row["sha256"]) == 64 and all(c in "0123456789abcdef" for c in row["sha256"])
        directory = row["kind"] == "directory"
        if directory:
            assert {k: row[k] for k in ("bytes", "sha256")} == identity(b"")
        member = name + "/" if directory else name
        assert member not in expected
        expected[member] = (row, (stat.S_IFDIR if directory else stat.S_IFREG) | row["mode"])
    expected["complete-file-manifest.json"] = (identity(raw_manifest), stat.S_IFREG | 0o644)
    source.seek(0, 2)
    size = source.tell()
    assert size >= 22
    source.seek(-22, 2)
    ending = source.read()
    assert ending[:4] == b"PK\x05\x06" and ending[-2:] == b"\x00\x00", "exact physical ZIP EOF"
    source.seek(0)
    total = 0
    with zipfile.ZipFile(source) as archive:
        infos = archive.infolist()
        assert not archive.comment
        assert len(infos) == len(expected) == len({i.filename for i in infos})
        assert set(archive.namelist()) == set(expected), "entire fixed member population"
        for info in infos:
            assert info.create_system == 3 and not (info.flag_bits & 1), "original Unix, unencrypted member"
            row, mode = expected[info.filename]
            assert (info.external_attr >> 16) == mode, "exact regular/directory type and original mode"
            assert info.is_dir() == stat.S_ISDIR(mode)
            assert info.file_size == row["bytes"]
            digest = hashlib.sha256()
            observed_size = 0
            with archive.open(info) as member:
                while True:
                    block = member.read(CHUNK)
                    if not block:
                        break
                    observed_size += len(block)
                    digest.update(block)
                    assert observed_size <= row["bytes"]
            assert {"bytes": observed_size, "sha256": digest.hexdigest()} == {k: row[k] for k in ("bytes", "sha256")}
            total += observed_size
    assert total == member_bytes + len(raw_manifest)
    return {"files": files, "directories": directories, "entries": len(expected),
            "original_member_bytes": member_bytes, "including_manifest_bytes": total,
            "all_names_types_modes_SHA256_ZIP_CRC_EOF_verified": True}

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
result=dict(schema='heptatorch.branch252-native2962.complete-publication.v1',status='FAIL',entries=[],native_executed=False,Torch_executed=False,ref_changed=False)
uploads={};calls=0
try:
 import tempfile
 assert payload['schema']=='heptatorch.branch252-native2962.complete-publication.inputs.v1'
 assert shutil.disk_usage(O).free>=20*(1<<30),'original retained20GiB publication floor'
 specification=payload['archive'];scope=R
 assert specification['source']=='/tmp/heptatorch-branch252-native2962-preservation-c10d-v1/HeptaTorch_Branch252_Native2962_CompleteOriginals_v1.zip.xz'
 assert specification['xz']==dict(bytes=46748424,sha256='d74e5490513592d783ef468d657d4c96324ada0776d7778a3012991a384e7a6e')
 assert specification['zip']==dict(bytes=56844079,sha256='3710c9df659b68556681036d97877c0dc877d23464ddc9a8c7215f400d799ba0')
 assert specification['manifest']==dict(bytes=9297089,sha256='aaba036f059d2dc03846b33de5257a815acf0a4d8676c57aca70c8c881196113')
 assert specification['preservation_report']==dict(bytes=2406,sha256='24e554c2b4a5be388364e4f6acfaebd20d079ac2ed88f2c6b32ea32d9f3ddb4d')
 preservation_raw=read(specification['report_source']);assert pin(preservation_raw)==specification['preservation_report']
 preservation=json.loads(preservation_raw)
 assert preservation['status']=='PASS_COMPLETE_NATIVE252_ORIGINALS_CUSTODY'
 assert preservation['qualification']['native252_qualified_by_original_gate'] is True
 assert preservation['qualification']['cases_completed']==preservation['qualification']['planned_cases']==252
 assert preservation['qualification']['frames']==18396
 assert preservation['qualification']['original_actual_report']==dict(bytes=113181763,sha256='fba31df2f2f3770b6e195734062144ca34bddec6dd8f4a3afbe290fcbd37691f')
 assert preservation['owner']['original_report_present'] is True and preservation['owner']['full_owner_population_joined'] is True
 assert preservation['owner']['owner_observations']==57708 and preservation['owner']['unique_owner_files']==12315
 assert preservation['all_original_files_and_modes_reread'] is True and preservation['all_original_physical_identities_unchanged'] is True
 xz=read(specification['source']);assert pin(xz)==specification['xz']
 raw_manifest=read(specification['manifest_source']);assert pin(raw_manifest)==specification['manifest']
 manifest=json.loads(raw_manifest)
 assert manifest['native_job_id']=='1a288b57abd-774e-4fac'
 assert manifest['root_paths']=={
  'run':'/tmp/heptatorch-branch252-native2962-c10d-v1',
  'cold':'/tmp/heptatorch-typed-overlap2962-cold-c10d-v1',
  'original-receipts':'/tmp/heptatorch-branch252-native2962-preservation-c10d-v1/original-receipts',
  'source-capsule':'/tmp/heptatorch-branch252-native2962-fixed-sources-c10d-v1.tar.gz'}
 with tempfile.TemporaryFile(dir=O,prefix='complete-zip-') as zip_file:
  strict_xz_stream(xz,zip_file,specification['zip'])
  verification=verify_zip_members(zip_file,raw_manifest,(13946,544,449843845))
 manifest_gzip=gzip.compress(raw_manifest,mtime=0)
 assert gzip.decompress(manifest_gzip)==raw_manifest
 archive_parts,archive_files=complete_parts(xz,scope+'archive-xz')
 manifest_parts,manifest_files=complete_parts(manifest_gzip,scope+'manifest-gzip')
 uploads.update(archive_files);uploads.update(manifest_files)
 delivered_reports=[]
 assert len(payload['reports'])==2
 for row in payload['reports']:
  safe_name(row['name']);assert row['name'] in preservation['reports']
  report=read(row['source']);assert pin(report)==preservation['reports'][row['name']]==row['gzip']
  h=hashlib.sha256();length=0
  with gzip.GzipFile(fileobj=io.BytesIO(report)) as stream:
   while True:
    block=stream.read(1<<20)
    if not block:break
    h.update(block);length+=len(block)
  assert dict(bytes=length,sha256=h.hexdigest())==row['raw']
  parts,part_files=complete_parts(report,scope+'reports/'+row['name'])
  assert not(set(part_files)&set(uploads));uploads.update(part_files)
  delivered_reports.append(dict(name=row['name'],gzip=pin(report),raw=row['raw'],parts=parts))
 index=dict(schema='heptatorch.branch252-native2962.complete-original-index.v1',
  original_xz=pin(xz),original_zip=specification['zip'],original_manifest=pin(raw_manifest),manifest_gzip=pin(manifest_gzip),
  archive_parts=archive_parts,manifest_parts=manifest_parts,reports=delivered_reports,**verification,
  original_native_job_id='1a288b57abd-774e-4fac',native_cases=252,backward_calls=756,frames=18396,
  owner_observations=57708,unique_owner_files=12315,current_cold_tree_included=True,
  all_ancestor_cold_roots_self_contained=False,fixed_Torch_environment_included=False,
  native_reexecuted=False,Torch_reexecuted=False,full_PyTorch_rewrite_complete=False)
 uploads[R+'index.json']=(json.dumps(index,sort_keys=True,indent=2)+'\n').encode()
 uploads[R+'preservation-report.json']=preservation_raw
 for name,row in payload['members'].items():
  safe_name(name);assert name.startswith(R) and row['encoding']=='utf-8'
  b=row['content'].encode();assert pin(b)=={k:row[k] for k in ('bytes','sha256')} and git(b)==row['git_sha']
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
  message=b'Preserve complete native252 original sources cold and Owner corpus\n\nRead every frozen ZIP member and retain all original manifests, process receipts and reports. Publish bounded Git parts without numerical reruns or broadened qualification.\n'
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
 result.update(status='PASS_STANDARD_GIT_PUSH_COMPLETE_NATIVE252_ORIGINALS_PENDING_INDEPENDENT_REMOTE_READBACK',complete_frozen_archive_members=14491,complete_case_populations=[252],whole_frozen_archives_and_manifest_gzip_verified=True,all_original_inputs_physically_unchanged=True,independent_remote_post_read_complete=False)
except BaseException:result['error']=traceback.format_exc()
result['git_calls']=calls;result['api_calls']=0;dump(O/'report.json',result)
print(json.dumps({k:result.get(k)for k in('status','files','total_bytes','api_calls','error')},sort_keys=True),flush=True)
raise SystemExit(0 if result['status'].startswith('PASS_')else 1)
