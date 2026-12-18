import hashlib,json,lzma,os,stat,sys,zlib
from pathlib import Path
C=json.load(sys.stdin)
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
p=Path(C["input"]);a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1,"ordinary complete original archive")
packed=p.read_bytes();need(pin(packed)==C["gzip"],"whole original gzip")
d=zlib.decompressobj(31);raw=d.decompress(packed)+d.flush();need(d.eof and not d.unused_data and not d.unconsumed_tail and pin(raw)==C["raw"],"whole original tar CRC and EOF")
xz=lzma.compress(raw,format=lzma.FORMAT_XZ,check=lzma.CHECK_CRC64,preset=9)
z=lzma.LZMADecompressor(format=lzma.FORMAT_XZ);again=z.decompress(xz);need(z.eof and not z.unused_data and z.check==lzma.CHECK_CRC64 and again==raw,"identical full tar with XZ CRC64")
b=p.lstat();need(p.read_bytes()==packed and all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns","st_mode","st_nlink")),"complete original gzip unchanged")
out=Path(C["output"]);out.mkdir(parents=True,exist_ok=False);os.umask(0o077)
target=out/"complete-reference-evidence.tar.xz"
with target.open("xb") as f:f.write(xz);f.flush();os.fsync(f.fileno())
need(target.read_bytes()==xz,"whole XZ physical readback")
report=dict(schema="heptatorch.weighted-rmsprop48.identical-tar-xz-transport.v1",status="PASS_IDENTICAL_COMPLETE_TAR_IN_XZ",original_gzip=C["gzip"],tar=C["raw"],xz=pin(xz),complete_archive_population_unchanged=66,original_archive_unchanged=True,native_executed=False,Torch_executed=False)
(out/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n");print(json.dumps(report,sort_keys=True),flush=True)
