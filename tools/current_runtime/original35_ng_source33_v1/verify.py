"""Restore every selected byte; grant no runtime qualification."""
from pathlib import Path,PurePosixPath
import argparse,base64,hashlib,io,json,lzma,stat,tarfile
HERE=Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--output',type=Path,required=True);a=p.parse_args();index=json.loads((HERE/'archive-index.json').read_bytes());chunks=[]
 for row in index['parts']:
  raw=(HERE/row['path']).read_bytes();assert pin(raw)=={k:row[k]for k in('bytes','sha256')};chunks.append(base64.b64decode(raw,validate=True))
 packed=b''.join(chunks);assert pin(packed)==index['container'];raw=lzma.decompress(packed);assert pin(raw)==index['tar'];expected={r['path']:r for r in index['members']};assert len(expected)==len(index['members']);a.output.mkdir(parents=True,exist_ok=False)
 with tarfile.open(fileobj=io.BytesIO(raw),mode='r:')as tf:
  members=tf.getmembers();assert len(members)==len(expected)and set(x.name for x in members)==set(expected)
  for m in members:
   path=PurePosixPath(m.name);assert m.isfile()and not path.is_absolute()and'..'not in path.parts
   r=expected[m.name];b=tf.extractfile(m).read();assert pin(b)=={k:r[k]for k in('bytes','sha256')}and m.mode==r['mode'];target=a.output/m.name;target.parent.mkdir(parents=True,exist_ok=True)
   with target.open('xb')as f:f.write(b)
   target.chmod(m.mode);assert target.read_bytes()==b and stat.S_IMODE(target.stat().st_mode)==r['mode']
 print(json.dumps(dict(status='PASS_ALL_SELECTED_ORIGINAL_BYTES_RESTORED',members=len(expected),bytes=sum(r['bytes']for r in expected.values()),whole_source33_qualification=False,native_executed=False,Torch_executed=False)))
if __name__=='__main__':main()
