"""Recover the complete listed transport packet; its explicit scope remains partial."""
import argparse,hashlib,io,json,stat,tarfile
from pathlib import Path
HERE=Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def stable(path):
 a=path.lstat();assert path.resolve(strict=True)==path and stat.S_ISREG(a.st_mode)and a.st_nlink==1
 b=path.read_bytes();z=path.lstat();assert all(getattr(a,k)==getattr(z,k)for k in('st_dev','st_ino','st_size','st_mode','st_nlink','st_mtime_ns','st_ctime_ns'));return b
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 index_raw=stable(HERE/'index.json');assert pin(index_raw)==dict(bytes=99427,sha256='8e4923f97d3d22d97068b7c89c19f98e47530627395360b2dd9874caa140aa02')
 index=json.loads(index_raw);parts=json.loads(stable(HERE/'parts.json'));assert parts['index']==pin(index_raw)
 scope_raw=stable(HERE/'scope.json');assert pin(scope_raw)==parts['scope']and json.loads(scope_raw)['original35_or_F64_qualification_granted']is False
 chunks=[]
 for row in parts['parts']:
  path=Path(row['path']);assert not path.is_absolute()and '..'not in path.parts
  b=stable(HERE/path);assert pin(b)=={k:row[k]for k in('bytes','sha256')}and hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==row['git_blob'];chunks.append(b)
 archive=b''.join(chunks);assert pin(archive)==dict(bytes=1851508,sha256='970a3e80b0fdee9d388b070736aa68b9c242705c079a4d55c107c81cbe0c08e5')and pin(archive)==parts['archive']
 output=a.output.absolute();output.mkdir(parents=True,exist_ok=False);seen=set()
 with tarfile.open(fileobj=io.BytesIO(archive),mode='r:gz')as tar:
  for member in tar:
   name=Path(member.name);assert member.isfile()and not name.is_absolute()and '..'not in name.parts and name.as_posix()==member.name and member.name in index['files']and member.name not in seen
   row=index['files'][member.name];b=tar.extractfile(member).read();assert pin(b)=={k:row[k]for k in('bytes','sha256')}and member.mode==row['mode'];target=output/name;target.parent.mkdir(parents=True,exist_ok=True)
   with target.open('xb')as f:f.write(b)
   target.chmod(member.mode);assert stable(target)==b and stat.S_IMODE(target.stat().st_mode)==row['mode'];seen.add(member.name)
 assert seen==set(index['files'])and len(seen)==259 and sum(r['bytes']for r in index['files'].values())==8106531
 for name,row in index['files'].items():assert pin(stable(output/name))=={k:row[k]for k in('bytes','sha256')}
 print(json.dumps(dict(status='PASS_EXACT_LISTED_TRANSPORT_BYTES_AND_MODES_RESTORED',files=259,payload_bytes=8106531,scope=json.loads(scope_raw)),sort_keys=True))
if __name__=='__main__':main()
