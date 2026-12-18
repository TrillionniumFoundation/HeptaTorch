import gzip,hashlib,io,json,os,stat,sys,tarfile,zlib
from pathlib import Path
C=json.load(sys.stdin);root=Path(C["root"]);out=Path(C["output"])
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
 a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),"ordinary original file")
 b=p.read_bytes();z=p.lstat();fields=("st_dev","st_ino","st_size","st_nlink","st_mode","st_mtime_ns","st_ctime_ns")
 need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in fields),"whole stable original file")
 return b,stat.S_IMODE(a.st_mode),[getattr(a,k) for k in fields]
def write(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb") as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(read(p)[0]==b,"whole create-only archive output")
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated archive")
os.umask(0o077);out.mkdir(parents=True,exist_ok=False)
values={};rows=[];origins={}
def add(name,path,want=None):
 need(name not in values,"unique archive member");b,mode,physical=read(path)
 if want is not None:need(pin(b)==want,"whole frozen original input "+name)
 values[name]=b;rows.append(dict(path=name,origin=str(path),mode=mode,physical_identity=physical,**pin(b)));origins[name]=path
for p in sorted(root.rglob("*")):
 need(not p.is_symlink(),"no links in original evidence")
 if p.is_file():add(p.relative_to(root).as_posix(),p)
outer=json.loads(values["reference-observed-v1/report.json"])
need(pin(values["reference-observed-v1/report.json"])==C["outer"],"exact supervised reference")
need(outer["status"]=="PASS_FIXED_TORCH_WEIGHTED_CE_RMSPROP_E2E_AND_FULL_CUSTODY" and
 outer["cases"]==48 and outer["cycles"]==384 and outer["snapshots"]==3936 and
 outer["private_files"]==17467 and outer["official_members"]==12567 and
 outer["entire_before_after_custody_equal"] and outer["lock_released_before_native_join"],"original complete reference qualification")
need(values["reference-observed-v1/complete-private-before.json"]==values["reference-observed-v1/complete-private-after.json"],"all exact before-after custody bytes")
data_raw=values["reference-observed-v1/actual-provenance/weighted-rmsprop-report.json"]
need(pin(data_raw)==C["reference"]==outer["actual_ce_optimizer_report"],"entire original reference output")
data=json.loads(data_raw);need(data["cases"]==len(data["rows"])==48 and data["cycles"]==384 and
 data["snapshots"]==sum(r["snapshot_count"] for r in data["rows"])==3936,"all original complete trajectories")
source_raw=values["source/source-manifest.json"];need(pin(source_raw)==C["source_manifest"],"all source manifest bytes")
source=json.loads(source_raw);source_names={n[7:] for n in values if n.startswith("source/")}
need(source_names==set(source["files"])|{"source-manifest.json"} and len(source_names)==30,"complete physical source population")
for n,w in source["files"].items():need(pin(values["source/"+n])==w,"each frozen producer source")
external={**outer["inputs"],**outer["fixed_sources"]}
for path,w in sorted(external.items()):
 name="original-external-inputs/"+hashlib.sha256(path.encode()).hexdigest()+"/"+Path(path).name
 add(name,Path(path),{k:w[k] for k in ("bytes","sha256")})
buf=io.BytesIO()
with tarfile.open(fileobj=buf,mode="w",format=tarfile.USTAR_FORMAT) as t:
 for r in rows:
  b=values[r["path"]];m=tarfile.TarInfo(r["path"]);m.size=len(b);m.mode=r["mode"];m.mtime=m.uid=m.gid=0;m.uname=m.gname="";t.addfile(m,io.BytesIO(b))
raw=buf.getvalue();packed=gzip.compress(raw,compresslevel=9,mtime=0);d=zlib.decompressobj(31);plain=d.decompress(packed)+d.flush()
need(d.eof and not d.unused_data and not d.unconsumed_tail and plain==raw,"complete single gzip CRC and EOF")
with tarfile.open(fileobj=io.BytesIO(plain),mode="r:") as t:
 ms=t.getmembers();need([m.name for m in ms]==[r["path"] for r in rows],"entire exact archive population")
 for m,r in zip(ms,rows,strict=True):
  need(m.isfile() and m.mode==r["mode"] and m.uid==m.gid==m.mtime==0 and t.extractfile(m).read()==values[m.name],"whole original member and mode")
for r in rows:
 b,mode,physical=read(origins[r["path"]]);need(b==values[r["path"]] and mode==r["mode"] and physical==r["physical_identity"],"all physical inputs and complete bytes unchanged")
write(out/"complete-reference-evidence.tar.gz",packed)
manifest=dict(schema="heptatorch.weighted-rmsprop48.complete-fixed-reference.v1",status="PASS_COMPLETE_ORIGINAL_REFERENCE_EVIDENCE_ARCHIVE",source_root=str(root),files=rows,outer=C["outer"],reference=C["reference"],source_manifest=C["source_manifest"],archive=pin(raw),gzip=pin(packed),all_original_files_and_modes_reread=True,all_original_physical_identities_reread=True,Torch_executed=False,native_executed=False)
index=(json.dumps(manifest,sort_keys=True,indent=2)+"\n").encode();write(out/"reference-lock.json",index)
report=dict(status="PASS_COMPLETE_WEIGHTED_RMSPROP48_REFERENCE_TRANSFER",files=len(rows),external_input_files=len(external),raw=pin(raw),gzip=pin(packed),reference_lock=pin(index),outer=C["outer"],reference=C["reference"],Torch_executed=False,native_executed=False)
write(out/"report.json",(json.dumps(report,sort_keys=True,indent=2)+"\n").encode());print(json.dumps(report,sort_keys=True),flush=True)
