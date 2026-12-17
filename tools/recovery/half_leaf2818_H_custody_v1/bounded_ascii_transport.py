from pathlib import Path
import base64,gzip,hashlib,io,json,os,resource,shutil,stat,sys,tarfile,time,traceback
resource.setrlimit(resource.RLIMIT_AS,(128<<20,128<<20))
OUT=Path("/tmp/HeptaTorch-HalfLeaf2818-H-ascii-transport-v1")
XZ=Path("/tmp/HeptaTorch-HalfLeaf2818-H-xz-transport-v1/HeptaTorch_HalfLeaf2818_H_ColdSource_FreshTwelve_AllInputs_20261216.tar.xz")
PACK=Path("/tmp/HeptaTorch-HalfLeaf2818-H-checkpoint-v1")
XROOT=XZ.parent
BASE="HeptaTorch_HalfLeaf2818_H_ColdSource_FreshTwelve_AllInputs_20261216"
FIXED={
 str(XZ):(12177640,"883983e2b8d28f5214661fd09b84bfa22da29b15a8dccd11a64dde515f86b863"),
 str(PACK/(BASE+".manifest.json")):(1032415,"5a05c3b528018f82e0588d6a479126a65aed8d86c1796f6dc847247aedc289e6"),
 str(PACK/(BASE+".verification.json")):(377008,"aa564ebf53ff435e62964f49ab84db52a0aa72820b6d0a9ee00ac44d48090b33"),
 str(XROOT/"complete-xz-readback.json"):(377011,"41ccc18c3a2daf98dea60788944ec7a4b16a22d943a6a780691d782d2fb59c5a")}
def check(v,m):
 if not v:raise ValueError(m)
def sha(p):
 h=hashlib.sha256()
 with Path(p).open("rb") as f:
  while b:=f.read(1<<20):h.update(b)
 return h.hexdigest()
def identity(p):
 p=Path(p);a=p.lstat();check(stat.S_ISREG(a.st_mode),"regular input")
 digest=sha(p);b=p.lstat()
 check((a.st_dev,a.st_ino,a.st_size,a.st_mode,a.st_mtime_ns,a.st_ctime_ns)==(b.st_dev,b.st_ino,b.st_size,b.st_mode,b.st_mtime_ns,b.st_ctime_ns),"immutable full input")
 return dict(path=str(p),bytes=b.st_size,sha256=digest,mode=stat.S_IMODE(b.st_mode),device=b.st_dev,inode=b.st_ino,mtime_ns=b.st_mtime_ns,ctime_ns=b.st_ctime_ns)
def save(path,value):
 raw=(json.dumps(value,sort_keys=True,indent=2)+"\n").encode()
 with Path(path).open("xb") as f:f.write(raw);f.flush();os.fsync(f.fileno())
def guard():
 mem=int(next(x.split()[1] for x in Path("/proc/meminfo").read_text().splitlines() if x.startswith("MemAvailable:")))*1024
 check(mem>=512<<20 and shutil.disk_usage("/tmp").free>=2<<30,"pure transport reserve")
 check(sum(p.stat().st_size for p in OUT.rglob("*") if p.is_file())<=20<<20,"new ASCII auxiliary output cap")
check(not OUT.exists(),"fresh transport output")
OUT.mkdir()
try:
 guard();before={}
 for p,(size,digest) in FIXED.items():
  v=identity(p);check(v["bytes"]==size and v["sha256"]==digest,"complete fixed input "+p);before[p]=v
 for p in (PACK/"report.json",XROOT/"report.json"):
  v=identity(p);before[str(p)]=v
 check(json.loads((PACK/"report.json").read_bytes())["status"]=="PASS_COMPLETE_THREE_ORIGINAL_TREES_PAX_POSTCHECK_ONLY_LIBRARY_PENDING","original full PAX success")
 check(json.loads((XROOT/"report.json").read_bytes())["status"]=="PASS_ORIGINAL_PAX_BYTES_AND_ALL1430_MEMBERS_XZ_TRANSPORT_ONLY","original XZ full readback")
 meta=OUT/"complete-original-small-records.tar.gz"
 with tarfile.open(meta,"w:gz",format=tarfile.PAX_FORMAT,compresslevel=6) as t:
  for p in before:
   if p==str(XZ):continue
   name=("original-gzip/" if Path(p).parent==PACK else "original-xz/")+Path(p).name
   t.add(p,arcname=name,recursive=False)
 metadata_rows=[]
 with tarfile.open(meta,"r:gz") as t:
  seen=set()
  for member in t:
   check(member.isfile() and member.name not in seen,"metadata unique full regular member");seen.add(member.name)
   p=(PACK if member.name.startswith("original-gzip/") else XROOT)/Path(member.name).name
   expected=before[str(p)];f=t.extractfile(member);h=hashlib.sha256();n=0
   while b:=f.read(1<<20):n+=len(b);h.update(b)
   check(n==expected["bytes"] and h.hexdigest()==expected["sha256"] and member.mode==expected["mode"],"metadata complete bytes/mode")
   metadata_rows.append(dict(name=member.name,source=str(p),bytes=n,sha256=h.hexdigest(),mode=member.mode))
  check(len(seen)==len(before)-1,"every small original record")
 with gzip.open(meta,"rb") as f:
  while f.read(1<<20):pass
 objects=[]
 for label,p in (("archive",XZ),("metadata",meta)):
  pinned=identity(p);parts=[];offset=0
  with p.open("rb") as f:
   while raw:=f.read(46080):
    guard();text=base64.b64encode(raw);name=label+"-"+str(len(parts)).zfill(4)+".b64";q=OUT/name
    with q.open("xb") as out:out.write(text)
    check(base64.b64decode(q.read_bytes(),validate=True)==raw,"exact ASCII decode")
    parts.append(dict(name=name,offset=offset,bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),encoded_bytes=len(text),encoded_sha256=hashlib.sha256(text).hexdigest()))
    offset+=len(raw)
  h=hashlib.sha256();n=0
  for part in parts:
   raw=base64.b64decode((OUT/part["name"]).read_bytes(),validate=True);h.update(raw);n+=len(raw)
  check(n==pinned["bytes"] and h.hexdigest()==pinned["sha256"],"full independent ordered reconstruction")
  objects.append(dict(label=label,source=pinned,parts=parts))
 check(all(identity(p)==v for p,v in before.items()),"all physical originals unchanged")
 result=dict(schema="heptatorch.half-leaf2818.bounded-ascii-transfer.v1",status="PASS_EXACT_XZ_AND_ALL_ORIGINAL_SMALL_RECORDS_ASCII_ONLY",source_sha256=sys.argv[1],native_Torch_executed=False,Library_saved=False,original_inputs=before,metadata_members=metadata_rows,objects=objects)
 save(OUT/"manifest.json",result);guard()
 print(json.dumps(dict(status=result["status"],manifest=identity(OUT/"manifest.json"),objects=[dict(label=x["label"],source=x["source"],parts=len(x["parts"])) for x in objects])),flush=True)
except BaseException:
 save(OUT/"failure.json",dict(status="FAIL_ASCII_TRANSPORT_RETAINED",traceback=traceback.format_exc()));raise
