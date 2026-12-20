"""Restore all preserved member bytes and modes into a fresh output directory."""
from pathlib import Path
import argparse,base64,hashlib,io,json,os,tarfile,tempfile

def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def safe(name):
 p=Path(name);assert not p.is_absolute()and '..'not in p.parts and p.parts
 return p
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 p.add_argument('--package',type=Path,default=Path(__file__).resolve().parent)
 p.add_argument('--output',type=Path,required=True)
 a=p.parse_args();package=a.package.resolve(strict=True)
 transfer=json.loads((package/'transfer-index.json').read_bytes())
 chunks=[]
 for r in transfer['parts']:
  b=(package/safe(r['path'])).read_bytes()
  assert pin(b)==r['encoded']
  decoded=base64.b64decode(b,validate=True);assert pin(decoded)==r['decoded'];chunks.append(decoded)
 raw=b''.join(chunks);assert pin(raw)==transfer['archive']
 a.output.mkdir(parents=True,exist_ok=False)
 with tempfile.TemporaryDirectory(prefix='heptatorch-custody-decode-',dir=a.output.parent)as tmp:
  tmp=Path(tmp);index=None;blobs=set()
  with tarfile.open(fileobj=io.BytesIO(raw),mode='r:xz')as tar:
   for m in tar:
    assert m.isfile()and m.mode==0o644
    b=tar.extractfile(m).read()
    if m.name=='index.json':
     assert index is None and pin(b)==transfer['index'];index=json.loads(b);continue
    name=safe(m.name);assert len(name.parts)==2 and name.parts[0]=='blobs'
    sha=name.parts[1];assert len(sha)==64 and all(c in'0123456789abcdef'for c in sha)
    assert sha not in blobs and hashlib.sha256(b).hexdigest()==sha
    with(tmp/sha).open('xb')as f:f.write(b)
    blobs.add(sha)
  assert index is not None and blobs==set(index['contents'])
  names=set()
  for r in index['members']:
   assert r['path']not in names;names.add(r['path']);name=safe(r['path'])
   b=(tmp/r['sha256']).read_bytes();assert pin(b)=={k:r[k]for k in('bytes','sha256')}
   target=a.output/name;target.parent.mkdir(parents=True,exist_ok=True)
   with target.open('xb')as f:f.write(b)
   os.chmod(target,r['mode'])
   assert target.read_bytes()==b and target.stat().st_mode&0o7777==r['mode']
  assert len(names)==index['member_count']
 report=dict(status='PASS_COMPLETE_MEMBER_BYTE_AND_MODE_RESTORATION',members=len(names),
             archive=transfer['archive'],index=transfer['index'],
             original_physical_identities_restored=False,
             old_or_diagnostic_qualification_transferred=False,
             missing_historical_originals_restored=False,native_executed=False)
 with(a.output/'restoration-report.json').open('x')as f:f.write(json.dumps(report,sort_keys=True,indent=2)+'\n')
 print(json.dumps(report,sort_keys=True))

if __name__=='__main__':main()
