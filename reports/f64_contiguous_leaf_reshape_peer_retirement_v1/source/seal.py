import base64,gzip,hashlib,io,json,stat,tarfile,time,zlib
from pathlib import Path
R=Path(__file__).resolve().parent
O=R/'sealed-receipts-v1';O.mkdir()
N=R/'publication/repository/reports/f64_contiguous_leaf_reshape_peer_retirement_v1';N.mkdir(parents=True)
def h(b): return hashlib.sha256(b).hexdigest()
def phy(p):
 s=p.stat();return dict(device=s.st_dev,inode=s.st_ino,mode=stat.S_IMODE(s.st_mode),links=s.st_nlink,bytes=s.st_size,mtime_ns=s.st_mtime_ns,ctime_ns=s.st_ctime_ns)
files=[]
for p in sorted(R.rglob('*')):
 if not p.is_file() or O in p.parents or p.name=='seal.py': continue
 rel=p.relative_to(R)
 if rel.parts[0]=='publication': continue
 before=phy(p);b=p.read_bytes();assert phy(p)==before
 files.append(dict(path=str(rel),bytes=len(b),sha256=h(b),mode=before['mode'],physical=before))
assert len(files)==18
index=dict(schema='upstream-duplicate-retirement-complete-receipts-v1',members=len(files),logical_bytes=sum(x['bytes'] for x in files),files=files,native_executed=False,source33_qualified=False,original35_qualified=False)
ib=(json.dumps(index,indent=2,sort_keys=True)+'\n').encode();(O/'index.json').write_bytes(ib)
raw_hash=hashlib.sha256();raw_count=0;start=time.monotonic()
class Sink:
 def __init__(self,g):self.g=g
 def write(self,b):
  global raw_count
  raw_hash.update(b);raw_count+=len(b);self.g.write(b);return len(b)
 def flush(self):self.g.flush()
with (O/'complete-receipts.tar.gz').open('xb') as f:
 with gzip.GzipFile(filename='',mode='wb',fileobj=f,compresslevel=1,mtime=0) as gz:
  with tarfile.open(fileobj=Sink(gz),mode='w|',format=tarfile.USTAR_FORMAT) as t:
   q=tarfile.TarInfo('index.json');q.size=len(ib);q.mode=0o644;t.addfile(q,io.BytesIO(ib))
   for r in files:
    p=R/r['path'];assert phy(p)==r['physical']
    q=tarfile.TarInfo('originals/'+r['path']);q.size=r['bytes'];q.mode=r['mode']
    with p.open('rb') as f:t.addfile(q,f)
    assert phy(p)==r['physical']
blob=(O/'complete-receipts.tar.gz').read_bytes();d=zlib.decompressobj(31);raw=d.decompress(blob)+d.flush()
assert d.eof and not d.unused_data and not d.unconsumed_tail and len(raw)==raw_count and h(raw)==raw_hash.hexdigest()
with tarfile.open(fileobj=io.BytesIO(raw),mode='r:') as t:
 ms=t.getmembers();assert len(ms)==len(files)+1 and all(x.isfile() for x in ms) and len({x.name for x in ms})==len(ms)
 assert t.extractfile('index.json').read()==ib
 for r in files:
  m=t.getmember('originals/'+r['path']);b=t.extractfile(m).read();p=R/r['path']
  assert len(b)==r['bytes'] and h(b)==r['sha256'] and m.mode==r['mode'] and b==p.read_bytes() and phy(p)==r['physical']
parts=[];(N/'payload').mkdir()
for n,start_at in enumerate(range(0,len(blob),48000)):
 b=blob[start_at:start_at+48000];encoded=base64.b64encode(b)+b'\n';rel='payload/part-%04d.b64'%n;(N/rel).write_bytes(encoded)
 parts.append(dict(path=rel,bytes=len(b),sha256=h(b),encoded_bytes=len(encoded),encoded_sha256=h(encoded)))
container=dict(schema=index['schema'],members=len(files),logical_bytes=index['logical_bytes'],index_bytes=len(ib),index_sha256=h(ib),compressed_bytes=len(blob),compressed_sha256=h(blob),tar_bytes=len(raw),tar_sha256=h(raw),compression='single-gzip-level1',parts=parts)
(N/'container.json').write_text(json.dumps(container,indent=2,sort_keys=True)+'\n');(N/'index.json').write_bytes(ib);(N/'result.json').write_bytes((R/'result.json').read_bytes());(N/'source').mkdir()
for name in ['retire.py','controller.py','seal.py']:(N/'source'/name).write_bytes((R/name).read_bytes())
report=dict(status='PASS_COMPLETE_18_RECEIPT_SEAL_AND_WHOLE_READBACK',archive=container,all_original_bytes_modes_and_physical_identities_unchanged=True,elapsed_seconds=time.monotonic()-start,native_executed=False)
(N/'seal-report.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n');(O/'seal-report.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n');print(json.dumps(report))
