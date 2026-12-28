import hashlib,json,pathlib,os,time,resource,signal
P=pathlib.Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
p=P("/home/qq/HeptaTorch-work/r47-latest7f-compiler-correction-original64-numeric-v1/original-cold-v1/REPORT.json");raw=p.read_bytes();assert pin(raw)==dict(bytes=1028744,sha256="ff9a92953d1ac45464fdb3fb7814564077e6e92916012f5323308fb8eea6cbba")
resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(60);start=time.monotonic();R=json.loads(raw);missing=[];present=[]
for name,e in R["watched_inputs"].items():
 assert name==e["path"];f=P(name)
 try:
  st=f.lstat();assert not f.is_symlink()
  present.append(dict(file=e,physical={k:getattr(st,k)for k in("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")},size_matches=st.st_size==e["bytes"]))
 except FileNotFoundError:missing.append(e)
r=dict(status="COMPLETE_PATH_EXISTENCE_CENSUS_ONLY",source_report=dict(path=str(p),**pin(raw)),declared_count=len(R["watched_inputs"]),present=present,missing=missing,full_byte_revalidation_not_claimed=True,native_executed=False,compiler_executed=False,elapsed_seconds=time.monotonic()-start)
q=P("/home/qq/HeptaTorch-work/r47-cfg-repair-original344-graph-sync-numeric-v1/COMPLETE2359_COLD_WATCHED_EXISTENCE_CENSUS_V2.json");b=(json.dumps(r,sort_keys=True,indent=2)+"\n").encode()
with q.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
print(json.dumps(dict(report=dict(path=str(q),**pin(b)),present=len(present),missing=missing,elapsed_seconds=r["elapsed_seconds"]),sort_keys=True),flush=True)
