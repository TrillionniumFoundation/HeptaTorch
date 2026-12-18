import base64,gzip,hashlib,io,json,os,stat,sys,tarfile,zlib
from pathlib import Path
C=json.load(sys.stdin)
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
    a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),"ordinary complete original reference file")
    b=p.read_bytes();z=p.lstat()
    need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_size","st_nlink","st_mode","st_mtime_ns","st_ctime_ns")),"whole stable original reference file")
    return b,stat.S_IMODE(a.st_mode),[getattr(a,k) for k in ("st_dev","st_ino","st_size","st_nlink","st_mode","st_mtime_ns","st_ctime_ns")]
def write(p,b):
    with p.open("xb") as f:f.write(b);f.flush();os.fsync(f.fileno())
    need(read(p)[0]==b,"complete create-only transport")
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated complete readback")
os.umask(0o077);root=Path(C["root"]);out=Path(C["output"]);out.mkdir(parents=True,exist_ok=False)
paths=C["paths"];need(len(paths)==len(set(paths))==39,"exact complete weighted reference evidence population")
values={};rows=[]
for name in paths:
    r=Path(name);need(not r.is_absolute() and ".." not in r.parts,"contained source evidence path")
    raw,mode,physical=read(root/r);values[name]=raw;rows.append(dict(path=name,mode=mode,physical_identity=physical,**pin(raw)))
outer=json.loads(values["actual/report.json"])
need(pin(values["actual/report.json"])==C["outer"] and outer["status"]=="PASS_FIXED_TORCH_WEIGHTED_CLASS_INDEX_CE_NLL_AND_FULL_CUSTODY" and outer["cases"]==96 and outer["cycles"]==192 and outer["snapshots"]==1602 and outer["entire_before_after_custody_equal"] is True and outer["lock_released_before_native_join"] is True,"complete actual weighted reference scope")
need(pin(values["actual/actual-provenance/weighted-class-index-report.json"])==C["reference"]==outer["actual_class_index_report"],"entire actual normal96 observed reference")
need(values["actual/complete-private-before.json"]==values["actual/complete-private-after.json"],"all original before and after custody bytes")
index=json.loads(values["source/source-index.json"])
need(set(index["files"])|{"source-index.json"}=={x[len("source/"):] for x in paths if x.startswith("source/")} and len(index["files"])==22,"all23 complete fixed sources")
for name,wanted in index["files"].items():need(pin(values["source/"+name])==wanted,"whole original source pin")
data=json.loads(values["actual/actual-provenance/weighted-class-index-report.json"])
need(data["cases"]==len(data["rows"])==96 and data["cycles"]==192 and data["snapshots"]==sum(r["snapshot_count"] for r in data["rows"])==1602,"complete actual unsliced observations")
buf=io.BytesIO()
with tarfile.open(fileobj=buf,mode="w",format=tarfile.USTAR_FORMAT) as archive:
    for row in rows:
        name=row["path"];raw=values[name];entry=tarfile.TarInfo(name);entry.size=len(raw);entry.mode=row["mode"];entry.mtime=0;entry.uid=entry.gid=0;entry.uname=entry.gname=""
        archive.addfile(entry,io.BytesIO(raw))
tar=buf.getvalue();packed=gzip.compress(tar,compresslevel=9,mtime=0)
d=zlib.decompressobj(31);plain=d.decompress(packed)+d.flush();need(d.eof and not d.unused_data and not d.unconsumed_tail and plain==tar,"whole single gzip member CRC/EOF")
with tarfile.open(fileobj=io.BytesIO(plain),mode="r:") as archive:
    members=archive.getmembers();need([m.name for m in members]==paths,"all complete archive members and exact order")
    for member,row in zip(members,rows,strict=True):
        need(member.isfile() and member.mode==row["mode"] and member.uid==member.gid==member.mtime==0 and archive.extractfile(member).read()==values[member.name],"all original full member bytes and modes")
for row in rows:
    raw,mode,physical=read(root/row["path"])
    need(raw==values[row["path"]] and mode==row["mode"] and physical==row["physical_identity"],"all original files and physical identities reread")
write(out/"complete-reference-evidence.tar.gz",packed)
manifest=dict(schema="heptatorch.class-index-weighted3483.complete-reference-evidence.v1",status="PASS_COMPLETE_ORIGINAL_REFERENCE_EVIDENCE_ARCHIVE",source_root=str(root),files=rows,outer=C["outer"],reference=C["reference"],archive=pin(tar),gzip=pin(packed),all_original_files_and_modes_reread=True,all_original_physical_identities_reread=True,Torch_executed=False,native_executed=False)
raw=(json.dumps(manifest,sort_keys=True,indent=2)+"\n").encode();write(out/"reference-lock.json",raw)
report=dict(status="PASS_COMPLETE_WEIGHTED_REFERENCE_TRANSFER",files=39,raw=pin(tar),gzip=pin(packed),reference_lock=pin(raw),outer=C["outer"],reference=C["reference"],Torch_executed=False,native_executed=False)
write(out/"report.json",(json.dumps(report,sort_keys=True,indent=2)+"\n").encode());print(json.dumps(report,sort_keys=True),flush=True)
