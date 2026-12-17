from pathlib import Path
import hashlib,io,json,lzma,os,stat,tarfile
base=Path("/workspace/library-files/HeptaTorch_work_6bd16b57/builds/training2962-unified-v1")
payload=json.loads(Path("/tmp/heptatorch-root-r70-current2962-payload.json").read_bytes())
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
files={}
for key,relative,name,mode in (("source","native/runtime.hepta","build/runtime.hepta",0o644),("native","native/heptatorch","build/heptatorch",0o755),("build","native/build.json","build/build.json",0o644)):
 p=base/relative;a=p.stat();b=p.read_bytes();z=p.stat()
 assert (a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(z.st_ino,z.st_size,z.st_mtime_ns,z.st_ctime_ns)
 assert pin(b)==payload["original_build"][key]
 files[name]=(b,mode)
for r in payload["files"]:
 b=r["text"].encode();assert pin(b)=={"bytes":r["bytes"],"sha256":r["sha256"]}
 files["observer/"+r["name"]]=(b,0o644)
p=payload["process"].encode();assert pin(p)==dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523")
files["process.py"]=(p,0o644)
files["compare.py"]=(Path("/tmp/heptatorch-root-r70-compare216.py").read_bytes(),0o644)
manifest={"schema":"heptatorch.existing2962-exact-product-transport.v1","files":[{"path":n,**pin(b),"mode":m} for n,(b,m) in sorted(files.items())],"copied_original_runtime_bytes":True,"fresh_cold_build_claimed":False,"source_sha256":payload["original_build"]["source"]["sha256"],"native_sha256":payload["original_build"]["native"]["sha256"]}
mb=(json.dumps(manifest,sort_keys=True,indent=2)+"\n").encode();files["manifest.json"]=(mb,0o644)
for n,(b,m) in files.items():
 if n.endswith(".py"):compile(b,n,"exec")
archive=Path("/tmp/heptatorch-root-current2962-unary216-input-v1.tar.xz")
with archive.open("xb") as f:
 with lzma.LZMAFile(f,"w",preset=3) as x:
  with tarfile.open(fileobj=x,mode="w|",format=tarfile.USTAR_FORMAT) as t:
   for name,(raw,mode) in sorted(files.items()):
    info=tarfile.TarInfo(name);info.size=len(raw);info.mode=mode;info.uid=info.gid=0;info.mtime=0;t.addfile(info,io.BytesIO(raw))
with tarfile.open(archive,"r:xz") as t:
 assert len(t.getmembers())==len(files)
 for m in t:
  b,mode=files[m.name];assert m.mode==mode and t.extractfile(m).read()==b
record=dict(status="PASS_ALL_TRANSPORT_FILES_FULL_BYTES",archive={"path":str(archive),**pin(archive.read_bytes())},manifest=pin(mb),files=len(files),source=payload["original_build"])
Path("/tmp/heptatorch-root-r70-transport2962-manifest.json").write_bytes(mb)
Path("/tmp/heptatorch-root-r70-transport2962-report.json").write_text(json.dumps(record,sort_keys=True,indent=2)+"\n")
print(json.dumps(record))
