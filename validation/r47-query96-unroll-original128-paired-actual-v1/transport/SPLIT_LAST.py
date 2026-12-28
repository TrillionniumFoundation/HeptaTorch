import hashlib,json,os,resource,signal,stat,time
from pathlib import Path
resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));resource.setrlimit(resource.RLIMIT_CPU,(30,30));signal.alarm(60)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
p=Path("/home/qq/HeptaTorch-work/r47-query96-unroll-original128-paired-numeric-v1/metadata-archive-v1/parts/originals.004.zlib.b64");a=p.stat();b=p.read_bytes();assert stat.S_ISREG(a.st_mode)and a.st_nlink==1 and pin(b)=={"bytes":441449,"sha256":"511f094aa7172965e56b235c2d3c0883bc6e4f8422425386c44bccad13f13afd"}
d=Path("/home/qq/HeptaTorch-work/r47-query96-unroll-original128-paired-numeric-v1/metadata-transport-last-v1");d.mkdir();rows=[]
for i,at in enumerate(range(0,len(b),49152)):
 raw=b[at:at+49152];q=d/("%03d.txt"%i)
 with q.open("xb")as f:f.write(raw);f.flush();os.fsync(f.fileno())
 assert q.read_bytes()==raw;rows.append(dict(path=str(q),offset=at,**pin(raw)))
assert b"".join(Path(x["path"]).read_bytes()for x in rows)==b and all(getattr(a,k)==getattr(p.stat(),k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns"))
r=dict(schema="r47.query96.unroll.metadata-last-part-transport.v1",source=dict(path=str(p),**pin(b)),parts=rows,all_bytes_read_and_rejoined=True,native_executed=False);rb=(json.dumps(r,sort_keys=True,indent=2)+"\n").encode();q=d/"REPORT.json"
with q.open("xb")as f:f.write(rb);f.flush();os.fsync(f.fileno())
print("UNROLL128_LAST_TRANSPORT="+json.dumps(dict(report=dict(path=str(q),**pin(rb)),parts=len(rows)),sort_keys=True),flush=True)
