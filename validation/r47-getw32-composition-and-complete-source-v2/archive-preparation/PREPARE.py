import sys,json,os,stat,pathlib,hashlib,time,zlib,base64,resource,signal
resource.setrlimit(resource.RLIMIT_CPU,(20,20));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));signal.alarm(60)
P=pathlib.Path;qraw="".join(sys.argv[1:-1]).encode();q=json.loads(qraw);root=P(q["root"]);root.mkdir(exist_ok=False);start=time.monotonic();seen={}
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def ident(e):return {k:e[k]for k in("bytes","sha256")}
def obj(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(e):
 p=P(e["path"]);assert p.is_absolute()and not any(v.is_symlink()for v in(p,*p.parents))
 with p.open("rb")as f:
  a=os.fstat(f.fileno());assert stat.S_ISREG(a.st_mode)and a.st_nlink==1;raw=f.read();z=os.fstat(f.fileno())
 keys=("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns");assert all(getattr(a,k)==getattr(z,k)==getattr(p.stat(),k)for k in keys)
 if"bytes"in e:assert pin(raw)==ident(e)
 seen[str(p)]={**pin(raw),"physical":{k:getattr(z,k)for k in keys}}
 return raw
def put(name,raw):
 p=root/name;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(raw);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==raw;return dict(path=str(p),**pin(raw))
put("PREPARE.py",sys.argv[-1].encode());put("INPUTS.json",qraw)
files={}
for name,e in q["files"].items():
 raw=read(e);files[name]=dict(source_path=e["path"],**pin(raw),whole_utf8=raw.decode("utf-8"))
for name,e in q["inline"].items():
 raw=e["whole_utf8"].encode();assert pin(raw)==ident(e);put(name,raw);files[name]=dict(**pin(raw),whole_utf8=raw.decode())
proof=read(q["external_proof"]);assert pin(proof)==ident(q["external_proof"])
packed_proof=base64.b64decode(proof[:-1],validate=True);assert proof.endswith(b"\n")and base64.b64encode(packed_proof)+b"\n"==proof and pin(packed_proof)==q["external_proof"]["compressed"]
dd=zlib.decompressobj();decoded_proof=dd.decompress(packed_proof)+dd.flush();assert dd.eof and not dd.unused_data and not dd.unconsumed_tail and pin(decoded_proof)==q["external_proof"]["decoded"]
entry=put("COMPLETE_OWNER_INVERSE.json.zlib.b64",proof)
raw=obj(dict(schema="r47.getw32.complete-source-and-record-archive.v1",files=files,original_files_preserved=True))
packed=zlib.compress(raw,6);dd=zlib.decompressobj();assert dd.decompress(packed)+dd.flush()==raw and dd.eof and not dd.unused_data and not dd.unconsumed_tail
encoded=base64.b64encode(packed)+b"\n";parts=[]
for i in range(0,len(encoded),60000):parts.append(put("archive/part-%03d.b64"%(i//60000),encoded[i:i+60000]))
manifest=dict(schema="r47.getw32.complete-source-and-record-manifest.v1",files={n:{k:e[k]for k in e if k!="whole_utf8"}for n,e in files.items()},members=len(files),archive=dict(decoded=pin(raw),compressed=pin(packed),transport=pin(encoded),parts=parts),whole_seven_owner_inverse=dict(file=entry,compressed=pin(packed_proof),decoded=pin(decoded_proof),published_git_blob=q["external_proof"]["git_blob_sha1"]))
mp=put("ARCHIVE_MANIFEST.json",obj(manifest))
for path,e in list(seen.items()):read(dict(path=path,**ident(e)))
report=dict(schema="r47.getw32.complete-source-and-record-preparation-actual.v1",status="PASS_LOSSLESS_SOURCE_AND_ORIGINAL_RECORD_ARCHIVE",members=len(files),manifest=mp,archive=manifest["archive"],proof=manifest["whole_seven_owner_inverse"],original_inputs=seen,original_files_modified=False,original_execution_repeated=False,compiler_executed=False,native_executed=False,full_SOURCE_admission=None,elapsed_seconds=time.monotonic()-start,pid=os.getpid(),limits=dict(cpu_seconds=20,address_space_bytes=536870912,alarm_seconds=60))
rp=put("REPORT.json",obj(report));print(json.dumps(dict(report=rp,manifest=mp,members=len(files),parts=len(parts),archive=pin(encoded),elapsed_seconds=report["elapsed_seconds"]),sort_keys=True),flush=True)
