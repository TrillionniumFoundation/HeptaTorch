import base64,gzip,hashlib,io,json,os,pathlib,stat,tarfile
P=pathlib.Path("/tmp/HeptaTorch-unary57-complete-evidence-v1");W=pathlib.Path("/tmp/HeptaTorch-unary57-complete-evidence-working-v1");Q=P/"records/Primary";Q.mkdir()
def sha(b):return hashlib.sha256(b).hexdigest()
def enc(v):return(json.dumps(v,sort_keys=True,indent=2)+"\n").encode()
def phys(s):return[str(x)for x in(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)]
items=[]
def add(path,name):items.append((path,name))
for name in ["run_primary_full_entry.py","supplement-controllers.json.gz","head-prepared-rows.json"] :add(W/name,name)
for name in ["restore-report.json","restored-identities.json","verification-request.json","verification-stdout.bin","verification-stderr.bin","verification-terminal.json"]:add(W/"primary-restoration-v2"/name,"primary-restoration-v2/"+name)
for directory in ["primary-full-entry-control-v1","primary-restoration-v2/verified","assertion-mode-controls-v1"]:
 for p in(W/directory).rglob("*"):
  if p.is_file():add(p,str(p.relative_to(W)))
for name in ["restore.py","replay_boundary.py","verify_products.py","verify_all.py"]:add(P/name,"executed-readers/"+name)
T=pathlib.Path("/tmp/HeptaTorch-unary57-evidence-tail-root-v1")
for name in ["tail-prepared-rows.json","range-ledger.json"]:add(T/name,"ROOT-tail-upload/"+name)
assert len(items)==len({name for p,name in items});items=sorted(items,key=lambda x:x[1]);rows=[]
for p,name in items:
 s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1;b=p.read_bytes();assert phys(s)==phys(p.lstat());rows.append({"path":name,"bytes":len(b),"sha256":sha(b),"mode":stat.S_IMODE(s.st_mode),"physical":phys(s),"original_path":str(p)})
manifest={"schema":"heptatorch.unary57.primary-verification-records.v1","files":rows,"logical_files":len(rows),"logical_bytes":sum(r["bytes"]for r in rows),"physical_qualification_transferred":False};mraw=enc(manifest)
A=W/"primary-verification-records.tar.gz"
with A.open("wb")as out,gzip.GzipFile(filename="",mode="wb",fileobj=out,mtime=0,compresslevel=6)as gz,tarfile.open(mode="w|",fileobj=gz,format=tarfile.USTAR_FORMAT)as tar:
 for name,raw,mode in [("manifest.json",mraw,420)]+[(r["path"],pathlib.Path(r["original_path"]).read_bytes(),r["mode"])for r in rows]:
  t=tarfile.TarInfo(name);t.size=len(raw);t.mode=mode;t.uid=t.gid=t.mtime=0;tar.addfile(t,io.BytesIO(raw))
seen=[]
with tarfile.open(A,"r:gz")as tar:
 for t in tar:
  assert t.isfile();b=tar.extractfile(t).read();seen.append(t.name)
  if t.name=="manifest.json":assert b==mraw
  else:
   r=next(r for r in rows if r["path"]==t.name);assert len(b)==r["bytes"]and sha(b)==r["sha256"]and t.mode==r["mode"]and b==pathlib.Path(r["original_path"]).read_bytes()
assert seen==["manifest.json"]+[r["path"]for r in rows]
for r in rows:assert phys(pathlib.Path(r["original_path"]).lstat())==r["physical"]
archive=A.read_bytes();rawtar=gzip.decompress(archive);parts=[];(Q/"transport").mkdir()
for i,off in enumerate(range(0,len(archive),48000)):
 b=archive[off:off+48000];text=base64.b64encode(b)+b"\n";name="transport/part-"+str(i).zfill(4)+".b64";(Q/name).write_bytes(text);parts.append({"path":name,"bytes":len(b),"sha256":sha(b),"text_bytes":len(text),"text_sha256":sha(text)})
index={"schema":"heptatorch.unary57.verification-records.transport.v1","archive":{"bytes":len(archive),"sha256":sha(archive),"manifest_bytes":len(mraw),"manifest_sha256":sha(mraw),"raw_tar_bytes":len(rawtar),"raw_tar_sha256":sha(rawtar),"logical_files":len(rows),"logical_bytes":manifest["logical_bytes"],"all_logical_bytes_and_modes_verified":True,"all_physical_inputs_unchanged":True,"gzip_crc_and_eof_verified":True},"parts":parts};(Q/"transport-manifest.json").write_bytes(enc(index));(W/"primary-records-manifest.json").write_bytes(mraw);print(json.dumps(index["archive"],sort_keys=True));print(json.dumps({"parts":len(parts),"index_bytes":len(enc(index)),"index_sha256":sha(enc(index))},sort_keys=True))
