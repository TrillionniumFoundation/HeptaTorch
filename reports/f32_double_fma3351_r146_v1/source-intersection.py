#!/usr/bin/env python3
"""Read complete named function bodies and compare independent admitted sources."""
import hashlib,json,re,stat,sys
from pathlib import Path
def read(p):
 p=Path(p);a=p.lstat();assert stat.S_ISREG(a.st_mode)
 b=p.read_bytes();z=p.lstat();assert (a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(z.st_dev,z.st_ino,z.st_size,z.st_mtime_ns,z.st_ctime_ns)
 m=list(re.finditer(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n",b,re.M))
 f={x[1].decode():x[0] for x in m};assert len(f)==len(m)==len(re.findall(rb"^fn ",b,re.M))
 return {"path":str(p),"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"functions":len(f)},f
p,b=read(sys.argv[1]);q,n=read(sys.argv[2]);r,l=read(sys.argv[3])
dc=sorted(k for k in b if n[k]!=b[k]);lc=sorted(k for k in b if l[k]!=b[k])
ns=set(n)-set(b);ls=set(l)-set(b);shared=ns&ls
out=dict(base=p,native=q,legacy=r,native_changed=dc,legacy_changed=lc,changed_intersection=sorted(set(dc)&set(lc)),native_added=sorted(ns),legacy_added=sorted(ls),shared_added_identical={k:n[k]==l[k] for k in sorted(shared)},conflicts=[k for k in set(dc)&set(lc) if n[k]!=l[k]],union_count=len(set(n)|set(l)))
print(json.dumps(out,sort_keys=True,indent=2))
