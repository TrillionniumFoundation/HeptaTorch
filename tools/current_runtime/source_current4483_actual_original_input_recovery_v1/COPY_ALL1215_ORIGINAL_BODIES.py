#!/usr/bin/env python3
"""Hash every original2564 input and perform new controlled copies of all1215 bodies."""
import collections,hashlib,json,os,resource,signal,stat,time
from pathlib import Path
ROOT=Path("/tmp/heptatorch-source-original1215-controlled-copy-v1")
META=Path("/tmp/heptatorch-source-original-physical-map-census-v1")
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def fields(s):return[getattr(s,k)for k in FIELDS]
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(1073741824,1073741824));signal.alarm(120)
start=time.monotonic();cpu=time.process_time();need(not ROOT.exists(),"new create-only original byte destination");ROOT.mkdir(mode=0o700);(ROOT/"bodies").mkdir()
inputs=[]
def read(p,want):
 need(p.is_file()and not p.is_symlink(),"ordinary complete fixed metadata")
 with p.open("rb")as f:
  a=os.fstat(f.fileno());b=f.read();z=os.fstat(f.fileno())
 need(pin(b)==want and fields(a)==fields(z)==fields(p.stat())and stat.S_ISREG(a.st_mode),"whole metadata identity/EOF")
 inputs.append(dict(path=str(p),**pin(b),nine_fields=fields(z),complete_EOF=True));return b
def emit(name,b):
 p=ROOT/name
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"entire emitted proof");return dict(path=str(p),**pin(b))
spec=json.loads(read(META/"INSTALL_SPEC.original.json",dict(bytes=1175961,sha256="44308695b7ba6954c036043c22b1c82b60306f133d4f1a8f76f82c9dac86b356")))
census=json.loads(read(META/"COMPLETE2564_PHYSICAL_PATH_CENSUS.json",dict(bytes=1632384,sha256="893bb970102d7553e732a0ddeea7d0dcf6d8ea0d9280310d3a5889132a224f65")))
need([x["expected"]for x in census["rows"]]==spec["fixed_inputs"],"one complete ordered original fixed-role census")
fixed=spec["fixed_inputs"];unique={(r["bytes"],r["sha256"])for r in fixed}
need(len(fixed)==2564 and sum(r["bytes"]for r in fixed)==632795795 and len(unique)==1215 and sum(n for n,h in unique)==429365878,"all original fixed input counts/bytes")
rows=[];copies={};total=0
for original,observed in zip(fixed,census["rows"]):
 p=Path(original["path"]);need(p.is_absolute()and str(p)==original["path"]and".."not in p.parts,"exact normalized original path")
 need(observed["present"]and observed["ordinary"]and observed["size_equal"],"previous actual presence only")
 destination=ROOT/"bodies"/original["sha256"];key=(original["bytes"],original["sha256"]);is_new=key not in copies
 fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
 with os.fdopen(fd,"rb")as source:
  before=os.fstat(source.fileno());need(fields(before)==observed["nine_fields"]and stat.S_ISREG(before.st_mode),"same actual observed source entity")
  if is_new:
   target=open(destination,"xb");os.chmod(destination,0o600)
  else:target=open(destination,"rb")
  with target:
   copied_before=os.fstat(target.fileno());hasher=hashlib.sha256();n=0
   while True:
    part=source.read(1048576)
    if not part:break
    n+=len(part);need(n<=original["bytes"],"bounded entire original input")
    hasher.update(part)
    if is_new:need(target.write(part)==len(part),"complete actual copy write")
    else:need(target.read(len(part))==part,"complete repeated role byte comparison with original controlled copy")
   need(n==original["bytes"]and hasher.hexdigest()==original["sha256"],"entire original file length/SHA256/EOF")
   if is_new:target.flush();os.fsync(target.fileno())
   else:need(target.read(1)==b"","complete existing destination EOF")
   copied_after=os.fstat(target.fileno())
   if not is_new:need(fields(copied_before)==fields(copied_after)==copies[key]["nine_fields"],"unchanged repeated destination")
  after=os.fstat(source.fileno());need(fields(before)==fields(after)==fields(p.stat()),"source stable through entire read")
  if is_new:
   source.seek(0)
   with destination.open("rb")as target:
    d0=os.fstat(target.fileno());repeat=hashlib.sha256();read_bytes=0
    while True:
     a=source.read(1048576);b=target.read(1048576);need(a==b,"entire new controlled copy byte-for-byte equality")
     if not a:break
     repeat.update(b);read_bytes+=len(b)
    d1=os.fstat(target.fileno())
   need(read_bytes==original["bytes"]and repeat.hexdigest()==original["sha256"]and fields(d0)==fields(d1)==fields(destination.stat()),"whole copied body stable/full pin/EOF")
   need(fields(os.fstat(source.fileno()))==fields(before)==fields(p.stat()),"source unchanged through complete copy readback")
   need((d1.st_dev,d1.st_ino)!=(before.st_dev,before.st_ino)and d1.st_nlink==1,"genuine independently created copied entity")
   copies[key]=dict(path=str(destination),bytes=original["bytes"],sha256=original["sha256"],nine_fields=fields(d1),complete_EOF=True,first_source=dict(path=str(p),nine_fields=fields(before)),actual_new_controlled_copy=True,whole_byte_comparison=True)
  total+=n
 rows.append(dict(original=original,source_entity=fields(before),whole_original_bytes_verified=True,complete_EOF=True,controlled_copy=copies[key],copy_created_for_this_role=is_new,complete_bytes_equal=True))
need(len(copies)==1215 and len(rows)==2564 and total==632795795,"all full original roles and independent bodies")
for r in rows:need(fields(Path(r["original"]["path"]).stat())==r["source_entity"],"every original source still unchanged")
for r in copies.values():need(fields(Path(r["path"]).stat())==r["nine_fields"],"every newly copied entity still unchanged")
for r in inputs:need(fields(Path(r["path"]).stat())==r["nine_fields"],"all fixed metadata unchanged")
proof=emit("COMPLETE2564_READS_AND1215_CONTROLLED_COPIES.json",enc(dict(schema="heptatorch.source147.complete-original-controlled-copy.v1",fields=list(FIELDS),fixed_metadata=inputs,whole_original_roles=rows,complete_unique_copies=sorted(copies.values(),key=lambda r:r["sha256"]),original_path_count=2564,original_path_bytes=632795795,unique_bodies=1215,unique_bytes=429365878,observed_copy_now=True,historical_copy_event_inferred=False,historical_entities_inherited=False,full_SOURCE_admission=None)))
elapsed=time.monotonic()-start;CPU=time.process_time()-cpu;need(elapsed<=120 and CPU<=90,"actual byte recovery duration within original recovery budget")
report=dict(status="PASS_ALL2564_ORIGINAL_FILE_HASHES_AND1215_ACTUAL_NEW_CONTROLLED_COPIES",source_roles=len(rows),source_bytes=total,unique_bodies=len(copies),copied_bytes=sum(r["bytes"]for r in copies.values()),missing_unique_bodies=0,complete_proof=proof,elapsed_seconds=elapsed,CPU_seconds=CPU,resource=dict(CPU_seconds=90,alarm_seconds=120,address_space_bytes=1073741824),SOURCE_executed=False,models_executed=False,native_executed=False,source_IO_aliases_rebound=False,physical_directory_gate_passed=False,full_SOURCE_admission=None)
rp=emit("REPORT.json",enc(report));print(json.dumps(dict(status=report["status"],report=rp,missing_unique_bodies=0),sort_keys=True))
