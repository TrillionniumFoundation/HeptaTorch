"""Verify the exact gzip container and every original lifecycle member."""
from pathlib import Path,PurePosixPath
import argparse,base64,hashlib,io,json,os,tarfile
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--restore',type=Path);a=p.parse_args()
 root=Path(__file__).resolve().parent;t=json.loads((root/'archive-transfer.json').read_bytes())
 pieces=[]
 for row in t['parts']:
  encoded=(root/row['path']).read_bytes();assert pin(encoded)==row['encoded']
  raw=base64.b64decode(encoded,validate=True);assert pin(raw)==row['decoded'];pieces.append(raw)
 raw=b''.join(pieces);assert pin(raw)==t['archive']
 idx=json.loads((root/'complete-originals-index.json').read_bytes());assert pin(raw)==idx['archive']
 expected={r['path']:r for r in idx['members']};assert len(expected)==idx['member_count']==228
 if a.restore:a.restore.mkdir(parents=True,exist_ok=False)
 seen=set()
 with tarfile.open(fileobj=io.BytesIO(raw),mode='r:gz')as tar:
  for m in tar:
   q=PurePosixPath(m.name);assert m.isfile()and not q.is_absolute()and '..'not in q.parts
   assert m.name in expected and m.name not in seen;r=expected[m.name]
   b=tar.extractfile(m).read();assert pin(b)=={k:r[k]for k in('bytes','sha256')}and m.mode==r['mode']
   if a.restore:
    target=a.restore.joinpath(*q.parts);target.parent.mkdir(parents=True,exist_ok=True)
    with target.open('xb')as f:f.write(b)
    os.chmod(target,m.mode);assert target.read_bytes()==b
   seen.add(m.name)
 assert seen==set(expected)
 print(json.dumps(dict(status='PASS_COMPLETE_ORIGINAL_CUSTODY',members=len(seen),original_bytes=idx['original_bytes'],archive=t['archive'],native_replayed=False),sort_keys=True))
if __name__=='__main__':main()
