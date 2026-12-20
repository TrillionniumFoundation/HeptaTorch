"""Restore the complete independent review. No native commands are started."""
import argparse,base64,hashlib,json,lzma,os,shutil,stat,tarfile,time
from pathlib import Path,PurePosixPath

def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(65536),b''):h.update(b)
 return h.hexdigest()
def physical(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode)
 return dict(device=s.st_dev,inode=s.st_ino,mode=stat.S_IMODE(s.st_mode),bytes=s.st_size,links=s.st_nlink,mtime_ns=s.st_mtime_ns,ctime_ns=s.st_ctime_ns)
def save(p,v):
 b=(json.dumps(v,sort_keys=True,indent=2)+'\n').encode()
 with p.open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())
 return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def safe(name):
 p=PurePosixPath(name);assert not p.is_absolute() and '..' not in p.parts and p.parts and p.as_posix()==name
 return p
class XZReader:
 def __init__(self,f):self.f=f;self.d=lzma.LZMADecompressor(format=lzma.FORMAT_XZ,memlimit=16*1024*1024);self.buf=b'';self.end=False;self.h=hashlib.sha256();self.bytes=0
 def read(self,n=-1):
  assert n>=0,'stream consumers must bound each read'
  while len(self.buf)<n and not self.end:
   if self.d.needs_input:
    chunk=self.f.read(65536);assert chunk,'truncated XZ'
   else:chunk=b''
   raw=self.d.decompress(chunk,max_length=65536);self.h.update(raw);self.bytes+=len(raw);self.buf+=raw
   if self.d.eof:
    assert self.d.check==lzma.CHECK_CRC64 and not self.d.unused_data and self.f.read(1)==b'','trailing/concatenated XZ bytes';self.end=True
  out=self.buf[:n];self.buf=self.buf[n:];return out

def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--package',type=Path,default=Path(__file__).resolve().parent);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args();a.output.mkdir(parents=True,exist_ok=False);start=time.monotonic();meta=json.loads((a.package/'container.json').read_bytes());arc=a.output/'complete-review.tar.xz';h=hashlib.sha256();count=0
 before={}
 with arc.open('xb') as out:
  for row in meta['parts']:
   p=a.package.joinpath(*safe(row['path']).parts);old=physical(p);raw=p.read_bytes();assert old==physical(p);assert len(raw)==row['encoded']['bytes'] and hashlib.sha256(raw).hexdigest()==row['encoded']['sha256'];b=base64.b64decode(raw,validate=True);assert len(b)==row['decoded']['bytes'] and hashlib.sha256(b).hexdigest()==row['decoded']['sha256'];out.write(b);h.update(b);count+=len(b);before[row['path']]=old
 assert count==meta['archive']['bytes'] and h.hexdigest()==meta['archive']['sha256']
 targets={};seen=set();restored=a.output/'originals';restored.mkdir()
 with arc.open('rb') as f:
  stream=XZReader(f)
  with tarfile.open(fileobj=stream,mode='r|') as tf:
   first=tf.next();assert first.name=='index.json' and first.isfile() and first.size==meta['index']['bytes'];raw=tf.extractfile(first).read();assert hashlib.sha256(raw).hexdigest()==meta['index']['sha256'];(a.output/'index.json').write_bytes(raw);idx=json.loads(raw)
   assert idx['members']==meta['members'] and idx['logical_bytes']==meta['logical_bytes']
   paths=set()
   for row in idx['files']:
    name=safe(row['path']).as_posix();assert name not in paths and row['mode'] in range(0o1000);paths.add(name);assert row['bytes']>=0 and len(row['sha256'])==64;targets.setdefault(row['sha256'],[]).append(row)
   assert len(paths)==idx['members'] and len(targets)==idx['unique_objects']==meta['unique_objects']
   for member in iter(tf.next,None):
    assert member.isfile() and member.name.startswith('objects/') and member.mode==0o444;digest=member.name[len('objects/'):];assert digest in targets and digest not in seen;seen.add(digest);rows=targets[digest];assert all(r['bytes']==member.size for r in rows)
    first_path=restored.joinpath(*safe(rows[0]['path']).parts);first_path.parent.mkdir(parents=True,exist_ok=True);x=hashlib.sha256();size=0
    with tf.extractfile(member) as source,first_path.open('xb') as dst:
     for b in iter(lambda:source.read(65536),b''):dst.write(b);x.update(b);size+=len(b)
    assert size==member.size and x.hexdigest()==digest;first_path.chmod(rows[0]['mode'])
    for row in rows[1:]:
     p=restored.joinpath(*safe(row['path']).parts);p.parent.mkdir(parents=True,exist_ok=True)
     with first_path.open('rb') as src,p.open('xb') as dst:shutil.copyfileobj(src,dst,65536)
     p.chmod(row['mode'])
  while stream.read(65536):pass
  assert stream.end and stream.bytes==meta['raw_tar']['bytes'] and stream.h.hexdigest()==meta['raw_tar']['sha256']
 assert set(targets)==seen
 ledger=[]
 for row in idx['files']:
  p=restored.joinpath(*safe(row['path']).parts);old=physical(p);assert old['bytes']==row['bytes'] and old['mode']==row['mode'] and old['links']==1;assert sha(p)==row['sha256'];assert old==physical(p);ledger.append(dict(path=row['path'],bytes=row['bytes'],sha256=row['sha256'],physical=old))
 assert sum(x['bytes'] for x in ledger)==meta['logical_bytes']
 for name,old in before.items():assert physical(a.package.joinpath(*safe(name).parts))==old
 lp=save(a.output/'restored-physical-ledger.json',ledger)
 result=dict(status='PASS_COMPLETE_INDEPENDENT_NUMERIC_REVIEW_CUSTODY',members=len(ledger),logical_bytes=sum(x['bytes'] for x in ledger),unique_objects=len(seen),archive=meta['archive'],raw_tar=meta['raw_tar'],index=meta['index'],physical_ledger=lp,all_complete_bytes_modes_checked=True,all_restored_members_stable_during_full_read=True,single_complete_crc64_xz=True,original_physical_qualification_transferred=False,native_executed=False,source33_qualified=False,original35_qualified=False,elapsed_seconds=time.monotonic()-start)
 save(a.output/'report.json',result);print(json.dumps(result,sort_keys=True))
if __name__=='__main__':main()
