import base64,hashlib,json,os,stat,sys,time
from pathlib import Path
p=json.loads(sys.stdin.read())
assert sys.orig_argv[-1]==p["code"],"executed source identity"
root=Path(p["output"]);root.mkdir(exist_ok=False)
(root/"encode.py").write_text(p["code"],encoding="utf-8");(root/"encode.py").chmod(0o400)
def ident(q):
 s=q.stat()
 assert stat.S_ISREG(s.st_mode) and s.st_nlink==1,"regular single-link input"
 return f"{s.st_dev}:{s.st_ino}:{s.st_size}:{s.st_mtime_ns}:{s.st_ctime_ns}"
source=Path(p["source"]);before=ident(source);assert before==p["expected_version"]
b=source.read_bytes();assert len(b)==p["bytes"]
assert hashlib.sha256(b).hexdigest()==p["sha256"]
assert hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==p["git_blob_sha1"]
rows=[];reconstructed=bytearray()
for i,start in enumerate(range(0,len(b),49152)):
 raw=b[start:start+49152];enc=base64.b64encode(raw)
 assert len(enc)<=65536 and base64.b64decode(enc,validate=True)==raw
 target=root/f"chunk-{i:06d}.b64";target.write_bytes(enc);target.chmod(0o400)
 assert target.read_bytes()==enc
 reconstructed.extend(base64.b64decode(enc,validate=True))
 rows.append(dict(index=i,path=str(target),offset=start,raw_bytes=len(raw),raw_sha256=hashlib.sha256(raw).hexdigest(),bytes=len(enc),sha256=hashlib.sha256(enc).hexdigest()))
assert bytes(reconstructed)==b
assert base64.b64decode(b"".join(Path(r["path"]).read_bytes() for r in rows),validate=True)==b
after=ident(source);assert before==after
r=dict(status="PASS_BOUNDED_BASE64_REPRESENTATION_EXACT_SOURCE_BYTES",source=str(source),source_identity=before,bytes=len(b),sha256=p["sha256"],git_blob_sha1=p["git_blob_sha1"],chunk_bytes=49152,chunks=rows,source_before_after_equal=True,all_chunks_full_decode_equal=True,complete_concatenation_full_bytes_equal=True,network_uploaded=False,branch_modified=False,created_unix_ns=time.time_ns())
q=root/"manifest.json";q.write_text(json.dumps(r,sort_keys=True,indent=2)+"\n",encoding="utf-8");q.chmod(0o400)
print(json.dumps(dict(status=r["status"],manifest=str(q),manifest_bytes=q.stat().st_size,manifest_sha256=hashlib.sha256(q.read_bytes()).hexdigest(),chunks=len(rows),bytes=len(b),sha256=p["sha256"],git_blob_sha1=p["git_blob_sha1"]),sort_keys=True))
