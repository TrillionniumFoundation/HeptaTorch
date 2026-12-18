import base64,hashlib,json,os,stat,sys
from pathlib import Path
C=json.load(sys.stdin);src=Path(C["source"]);out=Path(C["output"])
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
before=src.lstat();assert stat.S_ISREG(before.st_mode) and before.st_nlink==1
raw=src.read_bytes();assert pin(raw)==C["xz"];out.mkdir(parents=True,exist_ok=False);os.umask(0o077)
rows=[]
for i,start in enumerate(range(0,len(raw),45000)):
 part=raw[start:start+45000];text=base64.b64encode(part);assert len(text)<=60000
 name="part-%03d.base64"%i;p=out/name
 with p.open("xb") as f:f.write(text)
 assert p.read_bytes()==text and base64.b64decode(text,validate=True)==part
 rows.append(dict(path=name,offset=start,raw=pin(part),text=pin(text)))
joined=b"".join(base64.b64decode((out/r["path"]).read_bytes(),validate=True) for r in rows);assert joined==raw
after=src.lstat();assert src.read_bytes()==raw and all(getattr(before,k)==getattr(after,k) for k in ("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns","st_nlink"))
report=dict(schema="heptatorch.weighted-rmsprop48.complete-xz-parts.v1",status="PASS_ALL_EXACT_XZ_TRANSPORT_PARTS",xz=C["xz"],parts=rows,complete_tar_members=66,all_original_bytes_unchanged=True,native_executed=False,Torch_executed=False)
(out/"parts.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n");print(json.dumps(dict(status=report["status"],parts=len(rows),xz=C["xz"])),flush=True)
