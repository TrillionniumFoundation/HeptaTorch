"""Complete immutable file inventories; physical identities are always observed anew."""
import concurrent.futures,hashlib,os,stat
from pathlib import Path
import common as c
def stable(path,want=None,keep=False):
 path=c.direct(path)
 with os.fdopen(os.open(path,os.O_RDONLY|os.O_NOFOLLOW),"rb")as f:
  s=os.fstat(f.fileno());c.need(stat.S_ISREG(s.st_mode)and s.st_nlink==1,"one ordinary independent file: "+str(path));ph=c.physical(s);h=hashlib.sha256();parts=[];size=0
  while True:
   b=f.read(1<<20)
   if not b:break
   h.update(b);size+=len(b)
   if keep:parts.append(b)
  c.need(ph==c.physical(os.fstat(f.fileno())),"complete stable descriptor")
 c.need(ph==c.physical(path.lstat()),"complete stable path")
 row=dict(bytes=size,sha256=h.hexdigest(),mode=stat.S_IMODE(s.st_mode),physical=ph)
 if want:c.need(all(row[k]==v for k,v in want.items()if k in row),"complete pinned immutable input: "+str(path))
 return b"".join(parts)if keep else None,row
def names(root):
 root=c.direct(root);c.need(root.is_dir(),"input directory");result=[]
 for d,ds,fs in os.walk(root,followlinks=False):
  c.need(not any((Path(d)/n).is_symlink()for n in ds),"no linked directories")
  result.extend((Path(d)/n).relative_to(root).as_posix()for n in fs)
 c.need(len(result)==len(set(result)),"unique complete membership");return sorted(result)
def inventory(root):
 def one(rel):return rel,stable(root/c.relative(rel))[1]
 with concurrent.futures.ThreadPoolExecutor(max_workers=4)as pool:return dict(pool.map(one,names(root)))
def content(rows):return{k:{x:v[x]for x in("bytes","sha256","mode")}for k,v in rows.items()}
def exact(rows,expected):
 c.need(content(rows)==expected,"entire file membership, every byte and every mode")
def pinned_paths(expected):
 def one(item):
  name,pin=item;return name,stable(Path(name),pin)[1]
 with concurrent.futures.ThreadPoolExecutor(max_workers=4)as pool:return dict(pool.map(one,sorted(expected.items())))
