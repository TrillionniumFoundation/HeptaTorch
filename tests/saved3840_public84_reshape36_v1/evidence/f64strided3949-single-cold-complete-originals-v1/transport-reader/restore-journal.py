"""Restore one complete journal from all fixed raw-base64 Git transport parts."""
from pathlib import Path,PurePosixPath
import argparse,base64,hashlib,json,os,stat
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def whole(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode)and not p.is_symlink()and s.st_nlink==1
 b=p.read_bytes();t=p.lstat();assert(s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns)==(t.st_dev,t.st_ino,t.st_mode,t.st_size,t.st_mtime_ns,t.st_ctime_ns);return b
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--index',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();os.umask(0o022)
 raw=whole(a.index);index=json.loads(raw);assert enc(index)==raw and index['schema']=='f64strided3949.original84-36.complete-journal-transport.v1'and index['chunk_bytes']==49152
 rows=index['parts'];assert len(rows)==index['parts_count']and len({r['path']for r in rows})==len(rows)
 assert {q.relative_to(a.index.parent/'parts').as_posix()for q in(a.index.parent/'parts').rglob('*')if q.is_file()}=={r['path'][6:]for r in rows}
 at=0;digest=hashlib.sha256();a.output.parent.mkdir(parents=True,exist_ok=True)
 with a.output.open('xb')as out:
  for n,row in enumerate(rows):
   name=PurePosixPath(row['path']);assert name.as_posix()==row['path']and not name.is_absolute()and '..'not in name.parts and row['path']=='parts/part-%06d.json'%n
   stored=whole(a.index.parent/name);assert pin(stored)==row['stored'];part=json.loads(stored);assert enc(part)==stored and part['offset']==at and part['index']==n and part['schema']=='f64strided3949.original84-36.journal-part.v1'
   data=base64.b64decode(part['data_base64'],validate=True);assert base64.b64encode(data).decode()==part['data_base64']and pin(data)==row['raw']==part['raw']and row['offset']==at and 0<len(data)<=49152
   if n+1<len(rows):assert len(data)==49152
   out.write(data);digest.update(data);at+=len(data)
  out.flush();os.fsync(out.fileno())
 assert dict(bytes=at,sha256=digest.hexdigest())==index['journal']and pin(whole(a.output))==index['journal']
 print(json.dumps(dict(status='PASS_WHOLE_JOURNAL_RESTORED',journal=index['journal'],parts=len(rows),index=pin(raw),native_executed=False,Torch_executed=False),sort_keys=True))
if __name__=='__main__':main()
