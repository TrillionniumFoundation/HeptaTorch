"""Recover every frozen generated consumer without altering old expected results."""
import argparse,hashlib,json,os,stat,tarfile
from pathlib import Path
HERE=Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
raw=(HERE/'index.json').read_bytes();assert pin(raw)==dict(bytes=258623,sha256='5dc6844eeac6074dbc13d376a994c88a5b9d0ef08039594fc64f43060136e14e')
index=json.loads(raw);archive=HERE/'complete-prepared-consumers.tar.xz'
assert pin(archive.read_bytes())==dict(bytes=467704,sha256='a4eefbe32dd79302adb086324aaedb7a5a01501cfe1c080019454c5338c4445c')
assert index['file_count']==227 and index['file_bytes']==5088068
rows={r['path']:r for r in index['files']};assert len(rows)==227
out=a.output.absolute();out.mkdir(parents=True,exist_ok=False);os.umask(0o022);seen=set()
with tarfile.open(archive,'r:xz')as t:
 for info in t:
  q=Path(info.name);assert info.isfile()and not q.is_absolute()and '..'not in q.parts and info.name in rows and info.name not in seen
  row=rows[info.name];assert info.size==row['bytes']and info.mode==row['mode']
  b=t.extractfile(info).read();assert pin(b)=={k:row[k]for k in('bytes','sha256')}
  target=out/q;target.parent.mkdir(parents=True,exist_ok=True)
  with target.open('xb')as f:f.write(b)
  target.chmod(info.mode);seen.add(info.name)
assert seen==set(rows)
for name,row in rows.items():
 q=out/name;b=q.read_bytes();assert q.is_file()and not q.is_symlink()and q.stat().st_nlink==1 and stat.S_IMODE(q.stat().st_mode)==row['mode']
 assert pin(b)=={k:row[k]for k in('bytes','sha256')}and hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==row['git_blob']
print(json.dumps(dict(status='PASS_COMPLETE_GENERATED_CONSUMER_SOURCE_RESTORATION_ONLY',files=227,bytes=5088068,numerical_qualification_transferred=False),sort_keys=True))
