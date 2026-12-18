import gzip,hashlib,io,json,stat,sys,tarfile
from pathlib import Path
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
 a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),"ordinary full original evidence")
 b=p.read_bytes();z=p.lstat();keys=("st_dev","st_ino","st_size","st_nlink","st_mode","st_mtime_ns","st_ctime_ns")
 need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in keys),"stable full original evidence")
 return b,stat.S_IMODE(a.st_mode),[getattr(a,k) for k in keys]
cfg=json.loads(sys.stdin.buffer.read());root=Path(cfg["root"]);out=Path(cfg["output"])
need(root.is_absolute() and out.is_absolute() and len(cfg["paths"])==len(set(cfg["paths"]))==48,"whole48 declared evidence")
out.mkdir(parents=True,exist_ok=False)
entries=[];memory=io.BytesIO()
with tarfile.open(fileobj=memory,mode="w",format=tarfile.USTAR_FORMAT) as tar:
 for name in cfg["paths"]:
  q=Path(name);need(not q.is_absolute() and ".." not in q.parts,"ordinary member")
  raw,mode,physical=read(root/name);row=dict(path=name,mode=mode,physical_identity=physical,**pin(raw));entries.append(row)
  item=tarfile.TarInfo(name);item.size=len(raw);item.mode=mode;item.mtime=0;item.uid=0;item.gid=0;item.uname="";item.gname="";tar.addfile(item,io.BytesIO(raw))
archive=memory.getvalue();packed=gzip.compress(archive,compresslevel=9,mtime=0)
need(gzip.decompress(packed)==archive,"whole original transport roundtrip")
for row in entries:
 raw,mode,physical=read(root/row["path"]);need(pin(raw)=={k:row[k] for k in ("bytes","sha256")} and mode==row["mode"] and physical==row["physical_identity"],"every original full file and physical identity reread")
for name,want in (("actual/report.json",cfg["outer"]),("actual/actual-provenance/spatial-class-index-report.json",cfg["reference"]),("source/source-index.json",cfg["source_manifest"])):need(pin(read(root/name)[0])==want,"fixed observed report identity")
with (out/"complete-reference.tar.gz").open("xb") as f:f.write(packed)
report=dict(schema="heptatorch.class-index-spatial.complete-reference-evidence.v1",status="PASS_COMPLETE_ORIGINAL_REFERENCE_EVIDENCE_ARCHIVE",source_root=str(root),files=entries,archive=pin(archive),gzip=pin(packed),outer=cfg["outer"],reference=cfg["reference"],all_original_files_and_modes_reread=True,all_original_physical_identities_reread=True,Torch_executed=False,native_executed=False)
with (out/"report.json").open("x") as f:f.write(json.dumps(report,sort_keys=True,indent=2)+"\n")
print(json.dumps(dict(status=report["status"],files=len(entries),archive=report["archive"],gzip=report["gzip"],report=pin((out/"report.json").read_bytes())),sort_keys=True),flush=True)
