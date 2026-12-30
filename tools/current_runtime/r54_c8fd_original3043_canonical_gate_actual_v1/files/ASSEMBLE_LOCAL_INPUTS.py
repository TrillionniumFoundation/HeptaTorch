import hashlib,json,os,pathlib,sys
root=pathlib.Path(__file__).resolve().parent
rows=json.loads((root/"LOCAL_FILES.json").read_bytes())
receipt=[]
for r in rows:
 p=root/r["name"]
 if "chunks" in r:
  b=b"".join((root/"chunks"/(r["sha"]+"."+str(i).zfill(4))).read_bytes()for i in range(r["chunks"]))
  if p.exists():
   assert p.is_file()and not p.is_symlink()and p.read_bytes()==b
  else:
   p.parent.mkdir(parents=True,exist_ok=True)
   with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 b=p.read_bytes()
 pin=dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
 assert all(pin[k]==r[k]for k in pin)
 receipt.append(dict(name=r["name"],**pin))
raw=(json.dumps(dict(schema="r54.c8fd.original3043.prefix-gate.local-reconstruction.v1",status="PASS_COMPLETE_GIT_SOURCE_AND_ALL_LOCAL_BYTES",files=receipt,H_processes_started=0,H_files_written=0),sort_keys=True,indent=2)+"\n").encode()
out=root/"LOCAL_RECONSTRUCTION_REPORT.json"
if out.exists():assert out.read_bytes()==raw
else:
 with out.open("xb")as f:f.write(raw);f.flush();os.fsync(f.fileno())
print(json.dumps(dict(status="PASS",files=len(rows),report=dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())),sort_keys=True))
