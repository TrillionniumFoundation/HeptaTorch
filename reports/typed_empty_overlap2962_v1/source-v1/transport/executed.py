import base64,gzip,hashlib,json,lzma,os,shutil,stat,subprocess,sys,time
from pathlib import Path
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
raw_payload=sys.stdin.buffer.read();p=json.loads(raw_payload)
S=Path('/tmp/heptatorch-typed-empty-overlap2962-source-c10d-v1')
O=Path('/tmp/heptatorch-empty-overlap2962-source-git-transport-c10d-v1')
ROOT='reports/typed_empty_overlap2962_v1/source-v1/'
REPO='TrillionniumFoundation/HeptaTorch'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def gitsha(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def read(path):
 a=path.lstat();assert stat.S_ISREG(a.st_mode)and a.st_nlink==1 and not path.is_symlink()
 b=path.read_bytes();z=path.lstat()
 assert all(getattr(a,k)==getattr(z,k)for k in('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns','st_nlink'))
 return b
def put(path,b):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open('xb')as f:f.write(b)
 path.chmod(0o644);assert read(path)==b
def dump(path,o):put(path,(json.dumps(o,sort_keys=True,indent=2)+'\n').encode())
O.mkdir(exist_ok=False);put(O/'executed.py',p['program'].encode());put(O/'payload.json',raw_payload)
receipt_raw=read(S/'receipt.json');assert pin(receipt_raw)==p['receipt']
receipt=json.loads(receipt_raw);assert receipt['status']=='PASS_COMPLETE_2960_BYTE_INVERSE_AND_ALL2962_SOURCE_ONLY'and receipt['runtime_qualified']is False
originals={};snapshots={}
for rel,record in receipt['files'].items():
 file=S/rel;b=read(file);assert pin(b)=={k:record[k]for k in('bytes','sha256')}and stat.S_IMODE(file.stat().st_mode)==record['mode']
 originals[rel]=b;snapshots[str(file)]=b
assert lzma.decompress(originals['aggregate.hepta.xz'])==originals['aggregate.hepta']
assert gzip.decompress(originals['source-admission.json.gz'])==originals['source-admission.json']
admission=json.loads(originals['source-admission.json']);assert admission['complete2960_byte_inverse']and admission['functions']==2962 and not admission['runtime_qualified']
uploads={ROOT+rel:raw for rel,raw in originals.items()if rel not in('aggregate.hepta','aggregate.hepta.xz','source-admission.json')}
uploads[ROOT+'receipt.json']=receipt_raw
xz=originals['aggregate.hepta.xz'];parts=[]
for i,at in enumerate(range(0,len(xz),196608)):
 rel='aggregate-xz/part-%02d.bin'%i;piece=xz[at:at+196608];uploads[ROOT+rel]=piece;parts.append(dict(path=ROOT+rel,offset=at,**pin(piece)))
uploads[ROOT+'aggregate-xz/manifest.json']=(json.dumps(dict(compressed=pin(xz),decoded=pin(originals['aggregate.hepta']),parts=parts),sort_keys=True,indent=2)+'\n').encode()
for rel,text in p['extras'].items():uploads[ROOT+'evidence/'+rel]=text.encode()
diag=Path('/tmp/heptatorch-native2960-full216-empty-original-owner-diagnostic-c10d-v1')
for rel in('report.json','executed.py'):
 b=read(diag/rel);uploads[ROOT+'evidence/diagnostic/'+rel]=b;snapshots[str(diag/rel)]=b
R=Path('/tmp/heptatorch-typed-overlap-viewbounds216-native2960-c10d-v1/full216/actual')
for rel in('case-0015/events.json','owners/1b8ac4253ee254f042446cc6bc0f8f26b904152cc9de2a0c2ec3d1f5d3c2a6c5.bin.gz'):
 b=read(R/rel);uploads[ROOT+'evidence/diagnostic/'+rel]=b;snapshots[str(R/rel)]=b
assert pin(snapshots[str(R/'case-0015/events.json')])==dict(bytes=9549,sha256='e383c320f5215af6dfa985f42ae5ca359d77fd5a8d2015ff6c89e5a95a14abd9')
owner_gz=snapshots[str(R/'owners/1b8ac4253ee254f042446cc6bc0f8f26b904152cc9de2a0c2ec3d1f5d3c2a6c5.bin.gz')]
assert pin(owner_gz)==dict(bytes=1404,sha256='d3ad4517b637d8850639ac3bfd41b1157887cba8dac7eca0439887a9d9e1e8b6')
assert pin(gzip.decompress(owner_gz))==dict(bytes=699024,sha256='1b8ac4253ee254f042446cc6bc0f8f26b904152cc9de2a0c2ec3d1f5d3c2a6c5')
gh=shutil.which('gh');assert gh
api_count=0
def api(label,args,input_raw=None):
 global api_count
 q=subprocess.run([gh,'api',*args],input=input_raw,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=60,check=False)
 put(O/(label+'.stdout'),q.stdout);put(O/(label+'.stderr'),q.stderr)
 dump(O/(label+'.terminal.json'),dict(argv=[gh,'api',*args],exit_code=q.returncode,stdout=pin(q.stdout),stderr=pin(q.stderr),stdout_EOF=True,stderr_EOF=True))
 api_count+=1
 assert q.returncode==0,(label,q.returncode)
 return q.stdout
rate=json.loads(api('00-natural-rate',['rate_limit']))
remaining=rate['resources']['core']['remaining'];assert remaining>=2*len(uploads)+6,('natural rate limit',remaining)
entries=[]
for i,(path,b)in enumerate(sorted(uploads.items())):
 expected=gitsha(b);body=json.dumps(dict(content=base64.b64encode(b).decode(),encoding='base64')).encode()
 created=json.loads(api('%03d-create'%i,['--method','POST','repos/'+REPO+'/git/blobs','--input','-'],body));assert created['sha']==expected
 observed=json.loads(api('%03d-read'%i,['repos/'+REPO+'/git/blobs/'+expected]));assert observed['sha']==expected and observed['encoding']=='base64'
 decoded=base64.b64decode(observed['content']);assert decoded==b and observed['size']==len(b)
 entries.append(dict(path=path,sha=expected,mode='100644',type='blob',**pin(b),whole_post_read_equal=True))
for path,b in snapshots.items():assert read(Path(path))==b
assert read(S/'receipt.json')==receipt_raw
report=dict(schema='heptatorch.empty-overlap2962.source-git-blobs.v1',status='PASS_ALL_EXACT_BLOBS_POSTED_AND_WHOLE_READ_BACK',repository=REPO,source=receipt['source'],functions=2962,entries=entries,total_bytes=sum(e['bytes']for e in entries),natural_quota_remaining_before=remaining,api_calls=api_count,all_source_inputs_unchanged=True,reference_or_native_execution=False,git_ref_changed=False)
dump(O/'report.json',report)
print(json.dumps({k:report[k]for k in('status','source','functions','total_bytes','api_calls','natural_quota_remaining_before','git_ref_changed')},sort_keys=True),flush=True)
