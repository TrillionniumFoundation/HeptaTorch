import base64,hashlib,json,os,resource,signal,time
from pathlib import Path
resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));signal.alarm(60)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
q=json.loads(base64.b64decode('ewogICJwYXJ0cyI6IFsKICAgIHsKICAgICAgImJ5dGVzIjogNTI0Mjg5LAogICAgICAiZmlsZSI6ICJwYXJ0cy9vcmlnaW5hbHMuMDAwLnpsaWIuYjY0IiwKICAgICAgInNoYTI1NiI6ICIzM2I4ZjdiODk4ODg3N2M5ODFlNmZjMDVjZmMxNzFkODAyMDZiZWQ1ZGM0ZDE2NzM0OTI5OGI0MWY3MzkzMzc2IgogICAgfSwKICAgIHsKICAgICAgImJ5dGVzIjogNTI0Mjg5LAogICAgICAiZmlsZSI6ICJwYXJ0cy9vcmlnaW5hbHMuMDAxLnpsaWIuYjY0IiwKICAgICAgInNoYTI1NiI6ICJkMzRiMWY5OWY0M2I3YTQ1MGQzNmQxNTVhMjAwMTQzNTkwYjAyZWE2MmViZTYxYzAxOWM0MGQzN2RhODVjYzBjIgogICAgfSwKICAgIHsKICAgICAgImJ5dGVzIjogNTI0Mjg5LAogICAgICAiZmlsZSI6ICJwYXJ0cy9vcmlnaW5hbHMuMDAyLnpsaWIuYjY0IiwKICAgICAgInNoYTI1NiI6ICJhMDU5NGI5MmYxNGExYTBhZTQ2MDYzNmY3MjhmZDUxNTNlYzA2MjJiYmE2MDQ5YjUzYjZiNDE4ZWQ3MTExM2YyIgogICAgfSwKICAgIHsKICAgICAgImJ5dGVzIjogNTE3NjkzLAogICAgICAiZmlsZSI6ICJwYXJ0cy9vcmlnaW5hbHMuMDAzLnpsaWIuYjY0IiwKICAgICAgInNoYTI1NiI6ICJjYTRjYTUxNzM2M2M3MDA5YjcxMGE3YWFjMmNmNDBjODZhODAyNGNhNTNmZWIxZDE5NTc0MTgwYmIyMGUyY2I0IgogICAgfQogIF0sCiAgInJvb3QiOiAiL2hvbWUvcXEvSGVwdGFUb3JjaC13b3JrL3I0Ny1nZXR3MzItb3JpZ2luYWwxMjgtY3B1LWRpYWdub3N0aWMtbnVtZXJpYy12MS9tZXRhZGF0YS10cmFuc3BvcnQtdjEiLAogICJzb3VyY2UiOiAiL2hvbWUvcXEvSGVwdGFUb3JjaC13b3JrL3I0Ny1nZXR3MzItb3JpZ2luYWwxMjgtY3B1LWRpYWdub3N0aWMtbnVtZXJpYy12MS9tZXRhZGF0YS1hcmNoaXZlLXYxIgp9Cg==',validate=True));start=time.monotonic();out=Path(q["root"]);out.mkdir(parents=True,exist_ok=False);rows=[]
for i,e in enumerate(q["parts"]):
 p=Path(q["source"])/e["file"];a=p.stat();assert a.st_nlink==1;b=p.read_bytes();z=p.stat();assert(a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(z.st_ino,z.st_size,z.st_mtime_ns,z.st_ctime_ns);assert pin(b)=={k:e[k]for k in("bytes","sha256")};chunks=[]
 for j,at in enumerate(range(0,len(b),60000)):
  piece=b[at:at+60000];dest=out/("%02d-%03d.txt"%(i,j))
  with dest.open("xb")as f:f.write(piece);f.flush();os.fsync(f.fileno())
  assert dest.read_bytes()==piece;chunks.append(dict(path=str(dest),offset=at,**pin(piece)))
 rows.append(dict(original=dict(path=str(p),**pin(b)),chunks=chunks))
r=dict(schema="r47.original128.metadata-byte-transport.v1",status="PASS_EXACT_BYTE_SPLIT_ONLY",parts=rows,elapsed_seconds=time.monotonic()-start,native_executed=False);rb=(json.dumps(r,sort_keys=True,indent=2)+"\n").encode();dest=out/"REPORT.json"
with dest.open("xb")as f:f.write(rb);f.flush();os.fsync(f.fileno())
assert dest.read_bytes()==rb;print(json.dumps(dict(status=r["status"],report=dict(path=str(dest),**pin(rb))),sort_keys=True),flush=True)
