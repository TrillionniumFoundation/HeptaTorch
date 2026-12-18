import base64,gzip,hashlib,io,json,lzma,shutil,stat,subprocess,sys,time,traceback,zipfile
from pathlib import Path
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
payload_raw=sys.stdin.buffer.read();payload=json.loads(payload_raw)
assert Path(__file__).read_bytes()==payload['program'].encode()
M=Path('/tmp/heptatorch-bound2962-all324-plus84-source-c10d-v1')
O=Path('/tmp/heptatorch-bound2962-full408-source-publication-c10d-v3')
R='reports/typed_leaf_overlap2962_v1/native-populations408-v1/source/'
OLD=Path('/tmp/heptatorch-viewbounds216-original2954-failure-custody-c10d-v1')
RO='reports/typed_leaf_overlap2954_v1/native216-v1/complete-originals-v1/'
REPO='TrillionniumFoundation/HeptaTorch'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def git(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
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
 gh=shutil.which('gh');assert gh
 def api(label,args,body=None):
  global calls
  q=subprocess.run([gh,'api',*args],input=body,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=120,check=False)
  put(O/(label+'.stdout'),q.stdout);put(O/(label+'.stderr'),q.stderr);dump(O/(label+'.terminal.json'),dict(argv=[gh,'api',*args],exit_code=q.returncode,stdout=pin(q.stdout),stderr=pin(q.stderr),stdout_EOF=True,stderr_EOF=True));calls+=1
  assert q.returncode==0,(label,q.returncode)
  return json.loads(q.stdout)
 rate=api('00-natural-rate',['rate_limit'])['resources']['core'];assert rate['remaining']>=2*len(uploads)+6,('natural existing quota before all writes',rate)
 result['natural_core_quota']=rate
 for i,(name,b)in enumerate(sorted(uploads.items())):
  expected=git(b);made=api('%03d-create'%i,['--method','POST','repos/'+REPO+'/git/blobs','--input','-'],json.dumps(dict(content=base64.b64encode(b).decode(),encoding='base64')).encode());assert made['sha']==expected
  row=dict(path=name,sha=expected,mode='100644',type='blob',**pin(b),whole_post_read_equal=False);result['entries'].append(row)
  observed=api('%03d-read'%i,['repos/'+REPO+'/git/blobs/'+expected]);assert observed['sha']==expected and observed['size']==len(b)and observed['encoding']=='base64'and base64.b64decode(observed['content'])==b;row['whole_post_read_equal']=True
 for path,(b,meta)in list(snapshots.items()):
  assert read(path)==b and snapshots[path][1]==meta
 result.update(status='PASS_FULL408_SOURCE_AND_COMPLETE_ORIGINAL2954_FAILURE_BLOBS',files=len(uploads),total_bytes=sum(map(len,uploads.values())),complete_original2954_failure_members=311,complete_source_populations=[108,216,84],whole_source_inverses_and_gzip_reports_verified=True,all_original_inputs_physically_unchanged=True)
except BaseException:result['error']=traceback.format_exc()
result['api_calls']=calls;dump(O/'report.json',result)
print(json.dumps({k:result.get(k)for k in('status','files','total_bytes','api_calls','error')},sort_keys=True),flush=True)
raise SystemExit(0 if result['status'].startswith('PASS_')else 1)
