from pathlib import Path
import gzip,hashlib,json,lzma,os,shutil,stat,sys,tarfile,zipfile,time
def need(x,label):
 if not x:raise ValueError(label)
def pin(p):
 a=p.stat();h=hashlib.sha256();n=0
 with p.open("rb") as f:
  while b:=f.read(1048576):h.update(b);n+=len(b)
 z=p.stat();need(n==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns")),"stable complete source")
 return dict(bytes=n,sha256=h.hexdigest())
def census(roots):
 rows=[]
 for label,root in roots.items():
  for p in (root,*sorted(root.rglob("*"))):
   s=p.lstat();r=dict(path=label+"/"+str(p.relative_to(root)),original_path=str(p),mode=stat.S_IMODE(s.st_mode),mtime_ns=s.st_mtime_ns)
   if stat.S_ISREG(s.st_mode):need(s.st_nlink==1,"single-link source");r.update(type="file",**pin(p))
   elif stat.S_ISDIR(s.st_mode):r["type"]="directory"
   elif stat.S_ISLNK(s.st_mode):r.update(type="symlink",target=os.readlink(p))
   else:raise ValueError("unsupported original type")
   rows.append(r)
 return rows
payload=json.load(sys.stdin)
root=Path("/data/heptatorch-original816-actual2849-preservation-c10d-v1")
need(not root.exists(),"fresh preservation directory")
need(shutil.disk_usage("/data").free >= 25*1024**3,"retain25GiB disk floor")
meta=root/"metadata";meta.mkdir(parents=True)
for n,t in payload["records"].items():
 (meta/n).write_text(t)
(meta/"preserve-original816.py").write_text(payload["source"])
streams=[]
for n,t in payload["records"].items():
 d=json.loads(t)
 if "stdout" in d and "offset" in d["stdout"]:streams.append(d)
streams.sort(key=lambda d:d["stdout"]["offset"])
out=bytearray()
for d in streams:
 s=d["stdout"];need(s["offset"]==len(out),"contiguous complete original stdout ranges")
 b=bytes.fromhex(s["bytes_hex"]);need(b.decode()==s["text"] and s["next_offset"]==len(out)+len(b),"raw exact process stream")
 out.extend(b);need(not d["stderr"]["bytes_hex"] and not d["stderr"]["size"],"original stderr empty")
need(len(out)==44650 and streams[-1]["stdout"]["eof"] and streams[-1]["stderr"]["eof"],"complete original dual EOF")
(meta/"original-native-job.stdout").write_bytes(out);(meta/"original-native-job.stderr").write_bytes(b"")
summary=Path("/data/heptatorch-typed-leaf-capacity2849-c10d-v1/root-original816-actual-v1/summary.json")
need(pin(summary)==dict(bytes=10603,sha256="ae94587ba36e05dabf88d806c1fde8c927d784652b3ba9de5be8945e62eae718"),"entire actual816 summary")
roots={
"actual816":summary.parent,
"actual816-inputs":Path("/data/heptatorch-typed-leaf-capacity2849-c10d-v1/root-original816-inputs-v3"),
"original816-inputs":Path("/data/heptatorch-zero-positive-overlap2848-c10d-v1/original816-restored-v2/tree"),
"actual2849-cold":Path("/data/heptatorch-typed-leaf-capacity2849-c10d-v1/cold-v2"),
"actual2849-producer":Path("/data/heptatorch-typed-leaf-capacity2849-c10d-v1/repo"),
"authority":meta}
need(all(p.is_dir() for p in roots.values()),"all complete frozen inputs present")
rows=census(roots);mapping={r["path"]:r for r in rows};need(len(mapping)==len(rows),"unique original archive names")
archives=root/"archives";archives.mkdir()
stem="HeptaTorch_Native2849_Original816_CompleteSourcesColdAndRaw_v1"
manifest=archives/(stem+".manifest.jsonl.gz")
manifest_raw="".join(json.dumps(r,sort_keys=True)+"\n" for r in rows).encode()
manifest.write_bytes(gzip.compress(manifest_raw,mtime=0))
archive=archives/(stem+".tar.xz")
print(json.dumps(dict(stage="census_complete",entries=len(rows),files=sum(r["type"]=="file" for r in rows),original_bytes=sum(r.get("bytes",0) for r in rows))),flush=True)
with archive.open("xb") as raw,lzma.LZMAFile(raw,"wb",format=lzma.FORMAT_XZ,check=lzma.CHECK_CRC64,filters=[dict(id=lzma.FILTER_LZMA2,preset=6,dict_size=64*1024*1024)]) as compressed,tarfile.open(fileobj=compressed,mode="w|",format=tarfile.PAX_FORMAT) as tar:
 for r in rows:
  i=tarfile.TarInfo(r["path"]);i.mode=r["mode"];i.mtime=r["mtime_ns"]//1000000000;i.uid=i.gid=0
  i.pax_headers={"mtime":str(i.mtime)+"."+str(r["mtime_ns"]%1000000000).zfill(9)}
  if r["type"]=="directory":i.type=tarfile.DIRTYPE;tar.addfile(i)
  elif r["type"]=="symlink":i.type=tarfile.SYMTYPE;i.linkname=r["target"];tar.addfile(i)
  else:
   i.size=r["bytes"]
   with Path(r["original_path"]).open("rb") as f:tar.addfile(i,f)
need(census(roots)==rows,"all original source bytes/modes/mtime/paths remain unchanged")
seen=set();files=total=0
with tarfile.open(archive,"r:xz") as tar:
 for i in tar:
  need(i.name in mapping and i.name not in seen,"exact archive membership");seen.add(i.name);r=mapping[i.name]
  need(i.mode==r["mode"],"full original mode")
  if r["type"]=="directory":need(i.isdir(),"original directory")
  elif r["type"]=="symlink":need(i.issym() and i.linkname==r["target"],"original link")
  else:
   need(i.isfile() and i.size==r["bytes"],"whole original file")
   h=hashlib.sha256();n=0
   with tar.extractfile(i) as f:
    while b:=f.read(1048576):h.update(b);n+=len(b)
   need(dict(bytes=n,sha256=h.hexdigest())=={k:r[k] for k in ("bytes","sha256")},"every original member fully read")
   files+=1;total+=n
need(seen==set(mapping),"no omitted original")
pax_h=hashlib.sha256();pax_n=0
with lzma.open(archive,"rb") as f:
 while b:=f.read(1048576):pax_h.update(b);pax_n+=len(b)
need(gzip.decompress(manifest.read_bytes())==manifest_raw,"manifest GZIP CRC EOF")
report=dict(status="PASS_COMPLETE_ACTUAL816_ORIGINALS_ARCHIVE",entries=len(rows),files=files,original_bytes=total,roots={k:str(v) for k,v in roots.items()},archive=dict(path=str(archive),**pin(archive)),manifest=dict(path=str(manifest),**pin(manifest)),complete_PAX=dict(bytes=pax_n,sha256=pax_h.hexdigest()),all_original_files_SHA256_modes_links_and_full_XZ_CRC_EOF=True,original_inputs_unchanged=True,exclusions=[],native_or_Torch_executed_by_packaging=False,full_pytorch_rewrite_complete=False)
receipt=archives/(stem+".verification.json");receipt.write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
outer=archives/(stem+".zip");members=[archive,manifest,receipt]
with zipfile.ZipFile(outer,"x",zipfile.ZIP_STORED,allowZip64=True) as z:
 for p in members:z.write(p,p.name)
with zipfile.ZipFile(outer) as z:
 need(z.namelist()==[p.name for p in members],"exact outer members")
 for p in members:
  h=hashlib.sha256();n=0
  with z.open(p.name) as f:
   while b:=f.read(1048576):h.update(b);n+=len(b)
  need(dict(bytes=n,sha256=h.hexdigest())==pin(p),"whole outer ZIP CRC EOF")
report["zip"]=dict(path=str(outer),**pin(outer))
(archives/(stem+".identity.json")).write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
print(json.dumps(report,sort_keys=True),flush=True)
