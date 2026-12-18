import base64,gzip,hashlib,io,json,lzma,shutil,stat,subprocess,sys,time,traceback,zipfile
from pathlib import Path
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
payload_raw=Path(sys.argv[1]).read_bytes();payload=json.loads(payload_raw)
assert Path(__file__).read_bytes()==payload['program'].encode()
O=Path('/tmp/heptatorch-final3485-ordered-source-reports-git-c10d-v2')
R='reports/portable_f64_factory3485_final_source_v2/complete-reports-v1/'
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
result=dict(schema='heptatorch.final3485.two-complete-source-reports.evidence-publication.v1',status='FAIL',entries=[],native_executed=False,Torch_executed=False,ref_changed=False,main_ref_changed=False)
uploads={};calls=0
try:
 assert payload['schema']=='heptatorch.final3485.two-complete-source-reports.inputs.v1'
 assert shutil.disk_usage(O).free>=20*(1<<30),'original retained20GiB publication floor'
 scope=R
 manifest_raw=read(payload['manifest_source']);assert pin(manifest_raw)==payload['manifest']
 original_manifest=json.loads(manifest_raw)
 assert original_manifest['status']=='PASS_TWO_COMPLETE_ORIGINAL_REPORT_GZIP_READBACK'
 assert original_manifest['all_original_files_unchanged'] is True
 assert original_manifest['original_bytes']==204944113
 assert original_manifest['numeric_or_cold_qualification'] is False and original_manifest['source_gates_reexecuted'] is False
 expected={
  'source-prepare-report.json':{'gzip':{'bytes':4322055,'sha256':'3a25b72ca9dafb84a24fbfe097cc818acda8c3e61d00d094fb65eabe50eca5b5'},'raw':{'bytes':87528321,'sha256':'706414c8943aa5f7bef909df93ed304ca79894699a3491efcbad873d3aaedf3a'}},
  'source-independent-verify.json':{'gzip':{'bytes':5831535,'sha256':'aa3386954aa11b586f00dcd07880576bc8f57190fa1955635475d421a0fc8a4d'},'raw':{'bytes':117415792,'sha256':'7ba49b25552884952fdd60eeeefd691b48de9e18831519435afd8872077b4352'}}}
 assert set(row['name'] for row in payload['reports'])==set(expected) and len(payload['reports'])==2
 assert set(row['name'] for row in original_manifest['files'])==set(expected) and len(original_manifest['files'])==2
 delivered=[]
 for row in payload['reports']:
  safe_name(row['name']);wanted=expected[row['name']]
  assert row['gzip']==wanted['gzip'] and row['raw']==wanted['raw']
  old=next(v for v in original_manifest['files'] if v['name']==row['name'])
  assert row['source']==old['compressed']['path']=='/tmp/heptatorch-final3485-ordered-source-reports-archive-c10d-v2/'+row['name']+'.gz'
  assert {k:old['compressed'][k] for k in ('bytes','sha256')}==wanted['gzip']
  assert old['decompressed_bytes']==wanted['raw']['bytes'] and old['decompressed_sha256']==wanted['raw']['sha256']
  data=read(row['source']);assert pin(data)==wanted['gzip']
  length=0;digest=hashlib.sha256()
  with gzip.GzipFile(fileobj=io.BytesIO(data)) as stream:
   while True:
    block=stream.read(CHUNK)
    if not block:break
    length+=len(block);digest.update(block);assert length<=wanted['raw']['bytes']
  assert dict(bytes=length,sha256=digest.hexdigest())==wanted['raw']
  parts,part_files=complete_parts(data,scope+'reports/'+row['name'])
  assert not(set(part_files)&set(uploads));uploads.update(part_files)
  delivered.append(dict(name=row['name'],gzip=pin(data),raw=wanted['raw'],parts=parts))
 index=dict(schema='heptatorch.final3485.two-complete-source-reports.index.v1',reports=delivered,original_report_count=2,original_bytes=204944113,whole_fixed_gzip_and_decoded_SHA_CRC_EOF_verified=True,source_prepare_job='1a289793d13-774e-58a3',independent_source_verify_job='1a2897eb20a-774e-58d0',native_reexecuted=False,Torch_reexecuted=False,numerical_qualification=False,full_PyTorch_rewrite_complete=False)
 uploads[R+'index.json']=(json.dumps(index,sort_keys=True,indent=2)+'\n').encode()
 uploads[R+'original-archive-readback.json']=manifest_raw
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
 evidence_ref='refs/heads/evidence/final3485-ordered-source-reports-c10d-v2'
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
 message=b'Preserve two complete final3485 source reports on isolated evidence ref\n\nThis is transport only; main is unchanged. All fixed archive members and whole local blobs were read. Independent main CAS and complete remote readback remain required.\n'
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
 result.update(status='PASS_STANDARD_GIT_EVIDENCE_PUSH_TWO_SOURCE_REPORTS_PENDING_MAIN_CAS_AND_INDEPENDENT_REMOTE_READBACK',complete_original_reports=2,complete_original_report_bytes=204944113,complete_case_populations=[],whole_fixed_gzip_and_decoded_SHA_CRC_EOF_verified=True,all_original_inputs_physically_unchanged=True,independent_remote_post_read_complete=False)
except BaseException:result['error']=traceback.format_exc()
result['git_calls']=calls;result['api_calls']=0;dump(O/'report.json',result)
print(json.dumps({k:result.get(k)for k in('status','files','total_bytes','api_calls','error')},sort_keys=True),flush=True)
raise SystemExit(0 if result['status'].startswith('PASS_')else 1)
