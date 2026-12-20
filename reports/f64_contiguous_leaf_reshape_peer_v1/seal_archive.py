"""Stream a complete, deduplicated review archive with XZ preset 0 (small memory)."""
import argparse,hashlib,io,json,lzma,os,stat,tarfile,time
from pathlib import Path

def encode(v):return (json.dumps(v,sort_keys=True,indent=2)+'\n').encode()
def physical(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode),str(p)
 return dict(device=s.st_dev,inode=s.st_ino,mode=stat.S_IMODE(s.st_mode),bytes=s.st_size,links=s.st_nlink,mtime_ns=s.st_mtime_ns,ctime_ns=s.st_ctime_ns)
def digest(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for x in iter(lambda:f.read(65536),b''):h.update(x)
 return h.hexdigest()
def row(p,path):
 before=physical(p);h=digest(p);assert before==physical(p)
 return dict(path=path,bytes=before['bytes'],sha256=h,mode=before['mode'],original_path=str(p),physical=before)
def save(p,v):
 b=encode(v)
 with p.open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())
 return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
class Sink:
 def __init__(self,out):self.out=out;self.h=hashlib.sha256();self.bytes=0;self.z=lzma.LZMACompressor(format=lzma.FORMAT_XZ,check=lzma.CHECK_CRC64,preset=0)
 def write(self,b):self.h.update(b);self.bytes+=len(b);self.out.write(self.z.compress(b));return len(b)
 def finish(self):self.out.write(self.z.flush());self.out.flush();os.fsync(self.out.fileno())
class CheckedReader:
 def __init__(self,f):self.f=f;self.h=hashlib.sha256();self.bytes=0
 def read(self,n=-1):
  b=self.f.read(n);self.h.update(b);self.bytes+=len(b);return b

def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--work',type=Path,required=True);ap.add_argument('--sources',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args();a.output.mkdir(parents=True,exist_ok=False);start=time.monotonic()
 rows=[]
 for root,prefix in [(a.work,'work'),(a.sources,'publication-sources')]:
  for p in sorted(root.rglob('*')):
   if p.is_file():rows.append(row(p,prefix+'/'+p.relative_to(root).as_posix()))
 assert len({r['path'] for r in rows})==len(rows)
 previous=json.loads((a.work/'post-reset-custody-v1/complete-index.json').read_bytes());now={r['path']:r for r in rows}
 for r in previous['files']:
  q=now['work/'+r['path']];assert q['bytes']==r['bytes'] and q['sha256']==r['sha256'] and q['mode']==int(r['mode'],8)
  old=r['physical'];new=q['physical'];assert (new['device'],new['inode'],new['bytes'],new['mode'],new['links'],new['mtime_ns'],new['ctime_ns'])==(old['dev'],old['ino'],old['size'],old['mode'],old['nlink'],old['mtime_ns'],old['ctime_ns'])
 unique={}
 for r in rows:
  if r['sha256'] in unique:assert unique[r['sha256']]['bytes']==r['bytes']
  else:unique[r['sha256']]=r
 idx=dict(schema='heptatorch-independent-numeric-review-originals-v2',reviewed_commit='cd13f5fceff12887e1219ba73b24cd2e1eeb6d49',members=len(rows),logical_bytes=sum(r['bytes'] for r in rows),unique_objects=len(unique),files=rows,physical_qualification_transferred=False,source33_qualified=False,original35_qualified=False)
 ip=save(a.output/'index.json',idx);raw=(a.output/'index.json').read_bytes();archive=a.output/'complete-review.tar.xz'
 with archive.open('xb') as target:
  sink=Sink(target)
  with tarfile.open(fileobj=sink,mode='w|',format=tarfile.USTAR_FORMAT) as tf:
   info=tarfile.TarInfo('index.json');info.size=len(raw);info.mode=0o444;tf.addfile(info,io.BytesIO(raw))
   for h,r in sorted(unique.items()):
    p=Path(r['original_path']);assert physical(p)==r['physical'];info=tarfile.TarInfo('objects/'+h);info.size=r['bytes'];info.mode=0o444
    with p.open('rb') as f:
     reader=CheckedReader(f);tf.addfile(info,reader);assert reader.bytes==r['bytes'] and reader.h.hexdigest()==h
    assert physical(p)==r['physical']
  sink.finish()
 after=[]
 for r in rows:
  p=Path(r['original_path']);assert physical(p)==r['physical'];assert digest(p)==r['sha256'];assert physical(p)==r['physical'];after.append(dict(path=r['path'],physical=physical(p),sha256=r['sha256']))
 ledger=save(a.output/'sources-after.json',after)
 result=dict(schema='heptatorch-independent-numeric-review-container-v2',status='PASS_COMPLETE_STREAMING_SEAL',members=len(rows),logical_bytes=idx['logical_bytes'],unique_objects=len(unique),index=ip,archive=dict(bytes=archive.stat().st_size,sha256=digest(archive)),raw_tar=dict(bytes=sink.bytes,sha256=sink.h.hexdigest()),sources_after=ledger,all_source_bytes_modes_physical_unchanged=True,xz_preset=0,xz_check='CRC64',elapsed_seconds=time.monotonic()-start,native_executed=False,source33_qualified=False,original35_qualified=False)
 save(a.output/'archive-report.json',result);print(json.dumps(result,sort_keys=True))
if __name__=='__main__':main()
