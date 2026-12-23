import argparse,hashlib,json,os,pathlib,stat
p=argparse.ArgumentParser();p.add_argument('--records-sha256',required=True);p.add_argument('--output',required=True);a=p.parse_args()
root=pathlib.Path(__file__).resolve().parent;index=root/'RECORDS.json';raw=index.read_bytes();assert hashlib.sha256(raw).hexdigest()==a.records_sha256
m=json.loads(raw);out=pathlib.Path(a.output);assert out.is_absolute() and not out.exists();assert not any(x.is_symlink() for x in out.parents)
fields=('st_dev','st_ino','st_mode','st_nlink','st_uid','st_gid','st_size','st_mtime_ns','st_ctime_ns');watch={};ready=[];seen=set();partnames=set()
def safe(name):
 q=pathlib.PurePosixPath(name);assert not q.is_absolute() and '..' not in q.parts and str(q)==name;return q
for row in m['records']:
 name=safe(row['path']);assert str(name) not in seen;seen.add(str(name));pieces=[]
 for item in row['parts']:
  part=safe(item['path']);assert str(part) not in partnames;partnames.add(str(part));f=root/part;assert not any(x.is_symlink() for x in (f,*f.parents));s=f.stat();assert stat.S_ISREG(s.st_mode) and s.st_nlink==1;b=f.read_bytes();assert len(b)==item['bytes'] and hashlib.sha256(b).hexdigest()==item['sha256'];v=tuple(getattr(s,k) for k in fields);assert v==tuple(getattr(f.stat(),k) for k in fields);watch[f]=v;pieces.append(b)
 b=b''.join(pieces);assert len(b)==row['bytes'] and hashlib.sha256(b).hexdigest()==row['sha256'];ready.append((name,b))
assert len(ready)==m['logical_files'] and sum(len(b) for _,b in ready)==m['logical_bytes']
assert sorted(str(x.relative_to(root)) for x in (root/'records').rglob('*') if x.is_file())==sorted(partnames)
os.umask(0o077);out.mkdir(parents=True,exist_ok=False)
for name,b in ready:
 f=out/name;f.parent.mkdir(parents=True,exist_ok=True)
 with f.open('xb') as h:assert h.write(b)==len(b);h.flush();os.fsync(h.fileno())
 assert f.read_bytes()==b
for f,v in watch.items():assert tuple(getattr(f.stat(),k) for k in fields)==v
print(json.dumps({'status':'PASS_BYTE_EXACT_CHECKPOINT_RECORD_RESTORE','files':len(ready),'bytes':m['logical_bytes'],'records_sha256':a.records_sha256,'output':str(out)},sort_keys=True))
