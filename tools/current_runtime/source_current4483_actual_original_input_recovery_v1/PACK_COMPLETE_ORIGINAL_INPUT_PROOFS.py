#!/usr/bin/env python3
import base64,gzip,hashlib,io,json,os,resource,signal,stat,tarfile,time,zlib
from pathlib import Path
ROOT=Path("/tmp/heptatorch-source-original-input-recovery-proof-capsule-v1")
FILES=[
("copy1215/COMPLETE_PROOF.json","/tmp/heptatorch-source-original1215-controlled-copy-v1/COMPLETE2564_READS_AND1215_CONTROLLED_COPIES.json",5963324,"29e7fd8d19a84601945a1cb42c11308f5ee3889f72e6b10a00b998507960f015"),
("copy1215/REPORT.json","/tmp/heptatorch-source-original1215-controlled-copy-v1/REPORT.json",852,"ebdf09b37482403358c456ce8d790a3475a9eb1e4c33c1801cab449df4dc98bd"),
("census/COMPLETE2564.json","/tmp/heptatorch-source-original-physical-map-census-v1/COMPLETE2564_PHYSICAL_PATH_CENSUS.json",1632384,"893bb970102d7553e732a0ddeea7d0dcf6d8ea0d9280310d3a5889132a224f65"),
("census/REPORT.json","/tmp/heptatorch-source-original-physical-map-census-v1/REPORT.json",61626,"5398a9948e560b05f7ebdd27e7c4463dd0d9a3f1cc9e370d88de4f89de033502"),
("census/READ_ALIASES.original.json","/tmp/heptatorch-source-original-physical-map-census-v1/READ_ALIASES.original.json",871023,"1d995af43b0759dbb6076d3fad60298de203acee5670d8e4d71439508ee61442"),
("census/DIRECTORY_ALIASES.original.json","/tmp/heptatorch-source-original-physical-map-census-v1/DIRECTORY_ALIASES.original.json",189465,"3e807535114af9462dc6d5d943c6c4d8de29bdcfae8b4e2573084778376e3764"),
("donors490/COMPLETE_ENTITIES.json","/tmp/heptatorch-source-original648-fixed-donors-v1/COMPLETE490_DONOR_ENTITIES.json",273816,"c2e6113e0e85ea811bc11e5ed73273cb029b12bc01c022a62b6bbb3529d51dd7"),
("donors490/REPORT.json","/tmp/heptatorch-source-original648-fixed-donors-v1/REPORT.json",2003,"4d6d442ecf9acff079b1e43f8a56bd898f5f0a25ecac4127e8303cbff0531617"),
("replay648/REPORT.json","/tmp/heptatorch-source-original648-replay-v1/REPORT.json",867511,"e06c8ec41dd74416599b42d09206ec94e706fbbc8633ad13e6d8ba28abde7f50"),
("replay648/OBSERVER_REPORT.json","/tmp/heptatorch-source-original648-replay-observer-v1/REPORT.json",2349,"b937f5266276a2e78fbde9b27e969643c8ab6822ab628e9af447d60dec88afe7")]
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def gid(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def fields(s):return[getattr(s,k)for k in FIELDS]
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
resource.setrlimit(resource.RLIMIT_CPU,(15,15));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(30)
started=time.monotonic();cpu=time.process_time();need(not ROOT.exists(),"new proof capsule only");ROOT.mkdir(mode=0o700);(ROOT/"parts").mkdir()
rows=[];buf=io.BytesIO()
with tarfile.open(fileobj=buf,mode="w:",format=tarfile.USTAR_FORMAT)as tar:
 for name,value,n,h in FILES:
  p=Path(value);need(p.is_file()and not p.is_symlink(),"ordinary fixed actual proof")
  with p.open("rb")as f:a=os.fstat(f.fileno());b=f.read();z=os.fstat(f.fileno())
  need(pin(b)==dict(bytes=n,sha256=h)and fields(a)==fields(z)==fields(p.stat())and stat.S_ISREG(a.st_mode),"entire fixed proof identity/EOF")
  info=tarfile.TarInfo(name);info.size=n;info.mode=0o600;info.uid=info.gid=0;info.mtime=0;tar.addfile(info,io.BytesIO(b))
  rows.append(dict(name=name,path=value,**pin(b),git_blob_sha=gid(b),nine_fields=fields(z),complete_EOF=True))
archive=buf.getvalue();compressed=gzip.compress(archive,compresslevel=9,mtime=0)
d=zlib.decompressobj(31);restored=d.decompress(compressed,len(archive)+1);need(d.eof and not d.unused_data and not d.unconsumed_tail and restored==archive,"complete exact gzip CRC/ISIZE/EOF and decoded inverse")
with tarfile.open(fileobj=io.BytesIO(restored),mode="r:")as tar:
 members=tar.getmembers();need([x.name for x in members]==[r["name"]for r in rows],"all10 exact ordered tar members")
 for m,r in zip(members,rows):
  b=tar.extractfile(m).read();need(m.isfile()and m.size==len(b)==r["bytes"]and pin(b)=={k:r[k]for k in("bytes","sha256")},"whole member hash/EOF")
def emit(name,b):
 p=ROOT/name
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"complete saved original capsule transport");return dict(path=str(p),**pin(b),git_blob_sha=gid(b))
parts=[]
for i,offset in enumerate(range(0,len(compressed),32768)):
 chunk=compressed[offset:offset+32768];raw=enc(dict(schema="heptatorch.complete-original-input-proof-part.v1",index=i,offset=offset,raw=pin(chunk),data_base64=base64.b64encode(chunk).decode()))
 need(len(raw)<=65536,"bounded full-file readable transport part");parts.append(dict(index=i,offset=offset,raw=pin(chunk),**emit("parts/PART%03d.json"%i,raw)))
for r in rows:need(fields(Path(r["path"]).stat())==r["nine_fields"],"all proof originals unchanged")
manifest=dict(schema="heptatorch.complete-original-input-proof-capsule.v1",status="PASS_ALL10_ACTUAL_PROOFS_COMPLETE_TRANSPORT_INVERSE",members=rows,total_member_bytes=sum(r["bytes"]for r in rows),archive=pin(archive),compressed=pin(compressed),parts=parts,one_complete_gzip_CRC_ISIZE_EOF=True,whole_tar_population_and_member_hashes=True,elapsed_seconds=time.monotonic()-started,CPU_seconds=time.process_time()-cpu,SOURCE_executed=False,models_executed=False,native_executed=False,full_SOURCE_admission=None)
mp=emit("MANIFEST.json",enc(manifest));print(json.dumps(dict(status=manifest["status"],manifest=mp,parts=len(parts),compressed=manifest["compressed"]),sort_keys=True))
