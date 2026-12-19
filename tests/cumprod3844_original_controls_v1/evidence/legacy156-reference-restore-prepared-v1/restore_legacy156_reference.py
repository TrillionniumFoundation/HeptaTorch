#!/usr/bin/env python3
"""Restore only the frozen legacy156 reference from its complete Git archive."""
import gzip,hashlib,io,json,os,stat,subprocess,sys,tarfile,time,traceback,urllib.request
from pathlib import Path
R=Path("/tmp/HeptaTorch-cumprod3844-legacy156-reference-restoration-H-v1")
REPO=Path("/tmp/HeptaTorch-primary-offline-recovery-v1/repository")
REF="5c9c4d5bc891bbe06b77b5f1050278b8ea84a672"
PREFIX="evidence/rankn-kernels1466-native-20261212/join-complete/"
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(p,b,mode=0o644):
 if not isinstance(b,bytes):b=(json.dumps(b,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b)
 p.chmod(mode);need(p.read_bytes()==b,"complete own write")
def ghblob(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,"checked isolated producer")
raw=sys.stdin.buffer.read(1048577);need(len(raw)<=1048576,"bounded source inputs")
cfg=json.loads(raw);os.umask(0o022);R.mkdir(exist_ok=False);save(R/"request-inputs.json",raw)
manifest_raw=cfg["manifest_content"].encode();need(pin(manifest_raw)==cfg["manifest_pin"],"entire fixed manifest");manifest=json.loads(manifest_raw);save(R/"archive/manifest.json",manifest_raw)
records=[];started=time.monotonic()
try:
 def obtain(name,p,blob):
  out=R/"archive"/name;argv=["git","-C",str(REPO),"cat-file","blob",blob]
  t=time.monotonic()
  proc=subprocess.run(argv,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=120)
  rec=dict(path=name,argv=argv,exit_code=proc.returncode,seconds=time.monotonic()-t,stderr_hex=proc.stderr.hex())
  if proc.returncode==0:b=proc.stdout;rec["source"]="existing_local_Git_blob"
  else:
   url="https://raw.githubusercontent.com/TrillionniumFoundation/HeptaTorch/"+REF+"/"+PREFIX+name
   rec["source"]="fixed_public_Git_raw";rec["url"]=url
   with urllib.request.urlopen(url,timeout=120)as f:b=f.read(p["bytes"]+1)
  need(pin(b)==p and ghblob(b)==blob,"all Git bytes and blob for "+name);save(out,b);rec["pin"]=p;records.append(rec);save(R/("read-%02d.json"%len(records)),rec);return b
 pieces=[]
 for row,blob in zip(manifest["archive_parts"],cfg["archive_blobs"]):
  need(row["offset"]==sum(map(len,pieces)),"contiguous complete archive")
  pieces.append(obtain(row["name"],{k:row[k]for k in("bytes","sha256")},blob))
 archive=b"".join(pieces);need(pin(archive)==dict(bytes=manifest["archive_bytes"],sha256=manifest["archive_sha256"]),"whole original outer gzip")
 index_raw=obtain("files.jsonl.gz",dict(bytes=2685455,sha256=manifest["files_index_sha256"]),cfg["index_blob"])
 rows=[json.loads(x)for x in gzip.decompress(index_raw).splitlines()];need(len(rows)==manifest["files"],"complete original index")
 # Preserve the exact index schema; no selected member may evade the whole archive check.
 by={}
 for item in rows:
  name=item.get("path",item.get("name"));need(isinstance(name,str)and name not in by,"unique original member");by[name]=item
 restored=[];seen=set();total=0;all_member_records=[]
 with tarfile.open(fileobj=io.BytesIO(archive),mode="r:gz")as tar:
  for member in tar:
   need(member.isfile(),"all original archive members regular")
   name=member.name;need(name in by and name not in seen,"exact indexed archive population")
   row=by[name];f=tar.extractfile(member);h=hashlib.sha256();size=0
   selected=name.startswith("reference/");data=[] if selected else None
   while True:
    chunk=f.read(1<<20)
    if not chunk:break
    h.update(chunk);size+=len(chunk)
    if selected:data.append(chunk)
   need(size==row["bytes"]==member.size and h.hexdigest()==row["sha256"],"entire original member "+name)
   need(type(row["mode"])is int and 0<=row["mode"]<=0o7777,"complete original indexed mode "+name)
   seen.add(name);total+=size
   if selected:
    rel=Path(name);need(not rel.is_absolute()and".."not in rel.parts,"ordinary selected path");b=b"".join(data)
    save(R/"restored"/rel,b,row["mode"]);restored.append(dict(path=name,bytes=size,sha256=h.hexdigest(),mode=row["mode"],archive_header_mode=stat.S_IMODE(member.mode)))
 need(seen==set(by),"all33019 original members fully read")
 # Fully drain the gzip, proving its original CRC/ISIZE and final EOF.
 with gzip.GzipFile(fileobj=io.BytesIO(archive))as f:
  while f.read(1<<20):pass
 observations=R/"restored/reference/observations.jsonl.gz"
 need(pin(observations.read_bytes())["sha256"]==manifest["main_reference_sha256"],"original complete3386 reference")
 output=dict(schema="heptatorch.legacy156-reference-selective-restoration.v1",status="PASS_COMPLETE_ARCHIVE_AND_ORIGINAL_REFERENCE",
  archive=pin(archive),index=pin(index_raw),complete_archive_files=len(seen),complete_archive_file_bytes=total,
  restored=restored,reads=records,elapsed_seconds=time.monotonic()-started,native_executed=False,Torch_executed=False,
  historical_physical_identities_transferred=False,legacy_Torch_full_installation_custody_claimed=False)
 save(R/"report.json",output);print(json.dumps({k:output[k]for k in("status","complete_archive_files","complete_archive_file_bytes","elapsed_seconds")},sort_keys=True),flush=True)
except BaseException:
 save(R/"failure.json",dict(status="FAIL",reads=records,traceback=traceback.format_exc(),native_executed=False,Torch_executed=False));raise
