"""Complete stable file identities shared by the independent record readers."""
import hashlib,stat
from pathlib import Path
import support
FIELDS=("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns","st_nlink")
def record(path):
    p=Path(path);before=p.lstat()
    support.need(stat.S_ISREG(before.st_mode)and before.st_nlink==1 and not p.is_symlink(),"ordinary whole single-link input")
    digest=hashlib.sha256();count=0
    with p.open("rb")as stream:
        while True:
            raw=stream.read(1<<20)
            if not raw:break
            count+=len(raw);digest.update(raw)
    after=p.lstat();values=[getattr(before,k)for k in FIELDS]
    support.need(count==before.st_size and values==[getattr(after,k)for k in FIELDS],"whole input unchanged during read")
    return dict(bytes=count,sha256=digest.hexdigest(),mode=stat.S_IMODE(before.st_mode),physical=values)
def identity(path):
    value=record(path);return{k:value[k]for k in("bytes","sha256")}
def builder_record(path):
    value=record(path);fields=dict(zip(FIELDS,value["physical"]));fields.pop("st_nlink")
    return dict(bytes=value["bytes"],sha256=value["sha256"],mode=value["mode"],physical=fields)
def census(root):
    root=Path(root);result={}
    for p in sorted(root.rglob("*")):
        support.need(not p.is_symlink(),"no unexplained symlink")
        if p.is_file():result[str(p.relative_to(root))]=record(p)
        else:support.need(p.is_dir(),"ordinary evidence directory")
    return result
