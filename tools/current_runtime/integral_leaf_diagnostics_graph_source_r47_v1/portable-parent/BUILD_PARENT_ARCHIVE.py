import base64,hashlib,json,os,pathlib,resource,signal,stat,sys,time,zlib
P=pathlib.Path;resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));resource.setrlimit(resource.RLIMIT_CPU,(60,60));signal.alarm(60)
q=json.loads(sys.argv[1]);root=P(q["root"]);out=root/"portable-parent-v1";assert not out.exists();out.mkdir();start=time.monotonic()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,e):
 p=P(p);assert p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents))
 with p.open("rb")as f:
  a=os.fstat(f.fileno());assert stat.S_ISREG(a.st_mode)and a.st_nlink==1;b=f.read();z=os.fstat(f.fileno())
 assert all(getattr(a,k)==getattr(z,k)==getattr(p.stat(),k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns"))
 assert pin(b)=={k:e[k]for k in("bytes","sha256")};return b
def put(n,b):
 if not isinstance(b,bytes):b=enc(b)
 p=out/n;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert read(p,pin(b))==b;return dict(path=str(p),**pin(b))
put("BUILD_PARENT_ARCHIVE.py",sys.orig_argv[5].encode());put("INPUTS.raw.json",sys.argv[1].encode())
raw_index=read(root/"controls-v1/PARENT_SOURCE_INDEX.json",q["index"]);I=json.loads(raw_index);groups={};count=total=0
for g,d,n in(("source82","source82",82),("client14","client14",14),("canonical_client14","canonical-client14",14)):
 base=root/"parent110"/d;assert {p.relative_to(base).as_posix()for p in base.rglob("*")if p.is_file()}==set(I[g])and len(I[g])==n;groups[g]={}
 for name,e in I[g].items():
  p=P(name);assert str(p)==name and not p.is_absolute()and ".."not in p.parts;b=read(base/p,e)
  groups[g][name]=dict(**pin(b),whole_utf8=b.decode());count+=1;total+=len(b)
assert count==110
value=dict(schema="r47.integral-source.original-parent110.lossless.v1",source_index=dict(**pin(raw_index),whole_utf8=raw_index.decode()),groups=groups,member_count=count,original_member_bytes=total,original_source_index_bytes_preserved=True)
raw=enc(value);packed=zlib.compress(raw,9);assert zlib.decompress(packed)==raw;transport=base64.b64encode(packed)+b"\n"
archive=put("PARENT110.json.zlib",packed);parts=[]
for i,k in enumerate(range(0,len(transport),850000)):
 parts.append(dict(index=i,member="data/parent110-"+str(i).zfill(3)+".b64",**put("data/parent110-"+str(i).zfill(3)+".b64",transport[k:k+850000])))
assert b"".join(P(e["path"]).read_bytes()for e in parts)==transport
manifest=dict(schema="r47.integral-source.original-parent110.transport.v1",codec="json-utf8/zlib/base64",index=q["index"],archive=archive,decoded=pin(raw),transport=pin(transport),parts=parts,member_count=count,original_member_bytes=total)
m=put("MANIFEST.json",manifest)
R=dict(schema="r47.integral-source.original-parent110.archive-build.v1",status="PASS_LOSSLESS_COMPLETE_ORIGINAL_PARENT110",manifest=m,elapsed_seconds=time.monotonic()-start,member_count=count,original_member_bytes=total,compiler_executed=False,native_executed=False,source_reexecuted=False,all110_original_bytes_bound=True)
r=put("REPORT.json",R);print(json.dumps(dict(status=R["status"],report=r,manifest=m,elapsed_seconds=R["elapsed_seconds"],parts=len(parts),archive_bytes=len(packed)),sort_keys=True),flush=True)
