"""Restore the exact bounded DAG cold-build SDK capsule; never executes it."""
import argparse,base64,gzip,hashlib,io,json,os,tarfile
from pathlib import Path,PurePosixPath
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def check(p,w):
 b=p.read_bytes();assert pin(b)=={k:w[k]for k in('bytes','sha256')},str(p);return b
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--output',type=Path,required=True);a=p.parse_args();root=Path(__file__).resolve().parent;idx=json.loads((root/'sdk-index.json').read_bytes())
 assert not a.output.exists()
 encoded=b''.join(check(root/r['path'],r).strip()for r in idx['parts'])
 compressed=base64.b64decode(encoded,validate=True);assert pin(compressed)==idx['gzip']
 raw=gzip.decompress(compressed);assert pin(raw)==idx['tar']
 expected={r['path']:r for r in idx['files']};assert len(expected)==len(idx['files'])
 payload={}
 with tarfile.open(fileobj=io.BytesIO(raw),mode='r:')as archive:
  for member in archive.getmembers():
   rel=PurePosixPath(member.name);assert member.isfile()and not rel.is_absolute()and '..'not in rel.parts and str(rel)==member.name
   assert member.name in expected and member.name not in payload
   b=archive.extractfile(member).read();w=expected[member.name];assert pin(b)=={k:w[k]for k in('bytes','sha256')}and member.mode==w['mode']
   payload[member.name]=b
 assert set(payload)==set(expected)
 a.output.mkdir(parents=True,exist_ok=False)
 for name,b in payload.items():
  target=a.output/Path(name);target.parent.mkdir(parents=True,exist_ok=True)
  with target.open('xb')as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
  target.chmod(expected[name]['mode']);assert check(target,expected[name])==b
 print(json.dumps({'status':'PASS_EXACT_SDK_RESTORE','files':len(payload),'bytes':sum(len(b)for b in payload.values()),'native_executed':False,'Torch_executed':False},sort_keys=True))
if __name__=='__main__':main()
