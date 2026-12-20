"""Restore every original NG public-run member from an identical raw tar in XZ."""
from pathlib import Path
import argparse,base64,gzip,hashlib,io,json,lzma,os,tarfile,sys
E='evidence/actual-public-clone-dirty-v1'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def safe(name):
 p=Path(name);assert not p.is_absolute() and '..'not in p.parts and p.parts
 return p
def file_pin(path):
 h=hashlib.sha256();size=0
 with path.open('rb')as f:
  while True:
   b=f.read(1048576)
   if not b:break
   h.update(b);size+=len(b)
 return dict(bytes=size,sha256=h.hexdigest())
def main():
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
 p=argparse.ArgumentParser(allow_abbrev=False)
 p.add_argument('--package',type=Path,default=Path(__file__).resolve().parent)
 p.add_argument('--restore',type=Path);p.add_argument('--report',type=Path)
 p.add_argument('--original-gzip',type=Path)
 a=p.parse_args();package=a.package.resolve(strict=True)
 meta=json.loads((package/E/'archive-transfer.json').read_bytes())
 assert meta['schema']=='heptatorch.f64-clone-dirty-public.complete-originals-xz-transfer.v1'
 assert len(meta['archives'])==1
 if a.restore:a.restore.mkdir(parents=True,exist_ok=False)
 results=[]
 for item in meta['archives']:
  assert item['transport']=='xz-of-identical-original-raw-tar'
  chunks=[];offset=0
  for row in item['parts']:
   b=(package/safe(row['path'])).read_bytes();assert pin(b)==row['encoded']
   raw=base64.b64decode(b,validate=True)
   assert pin(raw)==row['decoded'] and row['offset']==offset
   offset+=len(raw);chunks.append(raw)
  raw=b''.join(chunks);assert pin(raw)==item['archive']
  ib=(package/safe(item['index_path'])).read_bytes();assert pin(ib)==item['index']
  idx=json.loads(ib);assert idx['archive']==item['original_gzip']
  expected={r['path']:r for r in idx['members']}
  assert len(expected)==len(idx['members'])==item['member_count']
  same_gzip=False;h=hashlib.sha256();raw_size=0
  if a.original_gzip:
   assert file_pin(a.original_gzip)==item['original_gzip']
   with gzip.open(a.original_gzip,'rb')as original,lzma.LZMAFile(io.BytesIO(raw),'rb')as transported:
    while True:
     left=original.read(1048576);right=transported.read(1048576)
     assert left==right
     if not left:break
     h.update(left);raw_size+=len(left)
   same_gzip=True
  else:
   with lzma.LZMAFile(io.BytesIO(raw),'rb')as stream:
    while True:
     b=stream.read(1048576)
     if not b:break
     h.update(b);raw_size+=len(b)
  raw_tar=dict(bytes=raw_size,sha256=h.hexdigest());assert raw_tar==item['raw_tar']
  seen=set();total=0
  with tarfile.open(fileobj=io.BytesIO(raw),mode='r:xz')as tar:
   for m in tar:
    assert m.isfile() and m.name in expected and m.name not in seen
    row=expected[m.name];b=tar.extractfile(m).read()
    assert pin(b)=={k:row[k]for k in('bytes','sha256')} and m.mode==row['mode']
    if a.restore:
     out=a.restore/item['name']/safe(m.name);out.parent.mkdir(parents=True,exist_ok=True)
     with out.open('xb')as f:f.write(b)
     out.chmod(m.mode);assert out.read_bytes()==b and out.stat().st_mode&0o7777==m.mode
    seen.add(m.name);total+=len(b)
  assert seen==set(expected) and total==idx['original_bytes']
  results.append(dict(name=item['name'],status='PASS',members=len(seen),original_bytes=total,
   archive=pin(raw),original_gzip=item['original_gzip'],raw_tar=raw_tar,
   original_gzip_independently_verified=same_gzip,complete_raw_tar_byte_equality_to_original_gzip=same_gzip))
 report=dict(schema='heptatorch.f64-clone-dirty-public.complete-xz-archive-verification.v1',status='PASS',
  archives=results,members=sum(r['members']for r in results),original_bytes=sum(r['original_bytes']for r in results),
  complete_member_readback=True,original_modes_verified=True,complete_raw_tar_preserved=True,
  original_gzip_bytes_in_payload=False,original_gzip_independently_verified=bool(a.original_gzip),
  restored=bool(a.restore),original_physical_identities_restored=False,native_executed=False,qualification_transferred=False)
 if a.report:
  a.report.parent.mkdir(parents=True,exist_ok=True)
  with a.report.open('x')as f:json.dump(report,f,sort_keys=True,indent=2);f.write('\n')
 print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()

