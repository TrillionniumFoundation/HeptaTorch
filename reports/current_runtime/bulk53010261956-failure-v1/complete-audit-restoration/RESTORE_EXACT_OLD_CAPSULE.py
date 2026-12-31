#!/usr/bin/env python3
import base64,gzip,hashlib,json,os,re,resource,signal,stat,zipfile,zlib,time
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CORE,(0,0));resource.setrlimit(resource.RLIMIT_CPU,(45,45));resource.setrlimit(resource.RLIMIT_AS,(1073741824,1073741824));signal.alarm(90);os.nice(19)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return (json.dumps(v,sort_keys=True,separators=(",",":"),allow_nan=False)+"\n").encode()
def need(v,m):
 if not v:raise AssertionError(m)
def put(p,b):
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"whole output")
 return dict(path=str(p),**pin(b))
def capture(n):
 return re.search(r"(^|/)original3043-(matching|canonical)/(?:result/(?:actual/)?)?(?:REPORT|CHILD|START|OBSERVED_LIMITS)\.json$",n) is not None or re.search(r"(^|/)original3043-(matching|canonical)/(?:child\.)?(?:stdout|stderr)(?:\.log)?$",n) is not None
base=Path("/tmp/heptatorch-numeric-bulk53010261956-local-v2/actual");out=Path("/tmp/heptatorch-numeric-bulk53010261956-audit-capsule-restored-v1");out.mkdir(exist_ok=False)
started=time.monotonic();headraw=Path("/tmp/heptatorch-numeric-bulk53010261956-H-header.json").read_bytes();doc=json.loads(headraw);doc["members"]=[];doc["captured_reports"]=[]
need(pin((base/"complete.zip").read_bytes())==doc["actual_zip"],"entire fixed archive")
with zipfile.ZipFile(base/"complete.zip")as z:
 for info in z.infolist():
  raw=z.read(info);need(len(raw)==info.file_size and zlib.crc32(raw)&0xffffffff==info.CRC,"whole original member CRC")
  g=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
  doc["members"].append([info.filename,len(raw),hashlib.sha256(raw).hexdigest(),g,info.CRC,info.compress_size,info.header_offset,info.flag_bits,info.external_attr])
  if capture(info.filename)and not info.is_dir():doc["captured_reports"].append(dict(name=info.filename,**pin(raw),base64=base64.b64encode(raw).decode()))
body=enc(doc);need(pin(body)=={"bytes":25156975,"sha256":"acc98f24e89e10cc5c23c3b4801e7b60cf0758f5129cf7aa7557ca39ca22e20d"},"entire prior H decoded capsule exact bytes")
packed=gzip.compress(body,compresslevel=6,mtime=0)
packed=bytes.fromhex("1f8b08000000000000ff")+packed[10:]
need(gzip.decompress(packed)==body,"whole compression")
same=pin(packed)=={"bytes":4213883,"sha256":"276b0ee078fda2e1074169052427e3866869e56dbbfe128bf37fc3756999631f"}
pp=put(out/"COMPLETE_AUDIT.json.gz",packed)
report={"schema":"heptatorch.bulk53010261956.exact-old-H-capsule-restoration.v1","status":"PASS_ORIGINAL_DECODED_BYTES_EXACT","source_header":pin(headraw),"original_header_source_git":"4766f381c0d46052d6d1252b1a01eddb29335aa1","source_zip":doc["actual_zip"],"members":len(doc["members"]),"captured_reports":len(doc["captured_reports"]),"decoded":pin(body),"packed":pp,"original_packed_bytes_exact":same,"original_reader_timings_preserved_as_original_not_new_measurements":True,"restoration_elapsed_seconds":time.monotonic()-started,"native_executed":False}
rp=put(out/"RESTORATION_REPORT.json",enc(report));print(json.dumps(dict(report=rp,**report),sort_keys=True),flush=True)
