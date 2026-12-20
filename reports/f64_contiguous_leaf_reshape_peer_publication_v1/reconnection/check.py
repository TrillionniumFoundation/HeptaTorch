from pathlib import Path
import hashlib,json,os,stat,time
P=Path('/workspace/scratch/d5c0a953b5f8/HeptaTorch-compatibility776-numeric-review-publication-v2');D=P/'reconnection-checkpoint-v1';start=time.monotonic()
def phy(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode);return dict(device=s.st_dev,inode=s.st_ino,mode=stat.S_IMODE(s.st_mode),bytes=s.st_size,links=s.st_nlink,mtime_ns=s.st_mtime_ns,ctime_ns=s.st_ctime_ns)
def check(p,n,h,mode=None,old=None):
 before=phy(p);assert before['bytes']==n
 if mode is not None:assert before['mode']==mode
 if old is not None:assert before==old,(str(p),before,old)
 x=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(65536),b''):x.update(b)
 assert x.hexdigest()==h and phy(p)==before;return dict(path=str(p),bytes=n,sha256=h,physical_before=before,physical_after=phy(p))
records=[]
for name in ['sealed-v2','observations-sealed-v1']:
 r=json.loads((P/name/'archive-report.json').read_bytes());records.append(check(P/name/'complete-review.tar.xz',r['archive']['bytes'],r['archive']['sha256']));records.append(check(P/name/'index.json',r['index']['bytes'],r['index']['sha256']))
idx=json.loads((P/'sealed-v2/index.json').read_bytes());originals=[check(Path(r['original_path']),r['bytes'],r['sha256'],r['mode'],r['physical']) for r in idx['files']]
public=json.loads((P/'prepared-rows.json').read_bytes());pub=[check(Path(r['source']),r['bytes'],r['sha256'],0o644) for r in public]
p=P/'git-sdk/batch-00294.json';before=phy(p);raw=p.read_bytes();assert before==phy(p);captured=D/'git-sdk-batch-00294-full.json'
with captured.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
recovered=[]
for record in json.loads(raw):
 assert record['ok'];r=record['row'];b=record['fetched']['structuredContent']['content'].encode();assert len(b)==r['bytes'] and hashlib.sha256(b).hexdigest()==r['sha256'] and hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==r['git_blob'] and record['created']['structuredContent']['sha']==r['git_blob'];recovered.append(dict(r,whole_git_readback=True,sdk=str(captured)))
ledger=dict(archives=records,originals=originals,public=pub,recovered_prior_readbacks=recovered)
b=(json.dumps(ledger,sort_keys=True,indent=2)+'\n').encode();(D/'complete-ledger.json').write_bytes(b)
report=dict(status='PASS_COMPLETE_PERSISTENT_CUSTODY_AFTER_RECONNECTION',original_members=len(originals),original_bytes=sum(x['bytes'] for x in originals),public_files=len(pub),public_bytes=sum(x['bytes'] for x in pub),all_original_source_physical_identities_unchanged=True,archives=records,ledger=dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest()),recovered_git_readbacks=len(recovered),prior_publisher_local_io_terminal='UNKNOWN_AFTER_TRANSPORT_DISCONNECT',unknown_local_process_not_replayed=True,native_reexecuted=False,source33_qualified=False,original35_qualified=False,elapsed_seconds=time.monotonic()-start)
(D/'report.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');(D/'recovered-readbacks.json').write_text(json.dumps(recovered,sort_keys=True,indent=2)+'\n');print(json.dumps(report,sort_keys=True))
