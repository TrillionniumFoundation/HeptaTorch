#!/usr/bin/env python3
"""Preserve all declared CP151 Mac owner/trace bodies without executing any HIA model."""
import hashlib,io,json,lzma,os,resource,signal,stat,tarfile,time,zlib
from pathlib import Path,PurePosixPath
ROOT=Path("/private/tmp/heptatorch-root-empty-zero-strides-cp151-v1")
OUT=ROOT/"complete-evidence-v1"
GROUPS=[("six","actual-zero-strides-v1/REPORT.json",46288,"68418314ec0c2d5d2fec031d1cadeb295a2190a1be32554445710891b083773f"),("all149","actual-zero-stride-controls-v1/REPORT.json",681614,"bf6c3878ff030b9e81b175e994b97e59bbfe1cb7d293f26db09bf19ed2c7f7db")]
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def stable(p,want=None):
 need(not any(x.is_symlink()for x in(p,*p.parents)),"no symlink")
 a=p.stat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"ordinary unique file")
 b=p.read_bytes();c=p.stat()
 need((a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(c.st_dev,c.st_ino,c.st_size,c.st_mtime_ns,c.st_ctime_ns)and len(b)==a.st_size,"stable whole read")
 if want:need(pin(b)==want,"whole fixed pin "+str(p))
 return b
def alarm(*_):raise TimeoutError("evidence-only packaging wall180")
signal.signal(signal.SIGALRM,alarm);signal.alarm(180)
resource.setrlimit(resource.RLIMIT_CPU,(120,120))
try:resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));as_ok=True
except (ValueError,OSError):as_ok=False
OUT.mkdir(mode=0o700)
start=time.monotonic();cpu=time.process_time();members=[];seen=set();gzip_count=0;decoded_total=0
archive=OUT/"COMPLETE_EVIDENCE.tar.xz"
with tarfile.open(archive,"x:xz",preset=3)as tf:
 def add(name,raw):
  need(name not in seen and not PurePosixPath(name).is_absolute()and ".."not in PurePosixPath(name).parts,"unique safe archive name")
  seen.add(name);info=tarfile.TarInfo(name);info.size=len(raw);info.mode=0o600;info.mtime=0
  tf.addfile(info,io.BytesIO(raw));members.append({"name":name,**pin(raw)})
 for group,relative,n,h in GROUPS:
  reportpath=ROOT/relative;reportbody=stable(reportpath,dict(bytes=n,sha256=h));r=json.loads(reportbody)
  add(group+"/REPORT.json",reportbody)
  need(len(r["files"])==(67 if group=="six" else 344),"complete source-file population")
  for row in r["files"]:
   rp=PurePosixPath(row["path"]);need(not rp.is_absolute()and ".."not in rp.parts,"relative declared file")
   body=stable(reportpath.parent/row["path"],{"bytes":row["bytes"],"sha256":row["sha256"]})
   expected=row["decoded"];d=zlib.decompressobj(31);decoded=d.decompress(body,expected["bytes"]+1)+d.flush()
   need(d.eof and not d.unused_data and not d.unconsumed_tail and pin(decoded)==expected,"one complete gzip CRC/ISIZE/EOF + decoded SHA")
   gzip_count+=1;decoded_total+=len(decoded);del decoded
   add(group+"/"+row["path"],body)
 for name in ["CHECK_ZERO_STRIDES.py","CHECK_ZERO_CALLER_CONTROLS.py","APPLY_ZERO_CANDIDATE.py","ORIGINAL_SOURCE_VM.py","ORIGINAL_BUILDER.py","te_empty_contiguous.before.hepta","te_empty_contiguous.after.hepta","BASELINE_MANIFEST.json"]:
  add("controls/"+name,stable(ROOT/name))
 add("full64/APPLICATION_REPORT.json",stable(ROOT/"actual-apply-full64-v1/APPLICATION_REPORT.json",dict(bytes=55060,sha256="c262bcad589708ce5b2d22634d58f1854a17ba00d8902a1a09a8d6a07f18db3b")))
archivebody=stable(archive);got=[]
with tarfile.open(archive,"r:xz")as tf:
 for member in tf:
  need(member.isfile(),"ordinary archived member")
  body=tf.extractfile(member).read();got.append({"name":member.name,**pin(body)})
need(got==members,"complete tar member readback")
decoder=lzma.LZMADecompressor()
for offset in range(0,len(archivebody),65536):
 data=archivebody[offset:offset+65536]
 while data or not decoder.needs_input:
  decoder.decompress(data,max_length=1048576);data=b""
  if decoder.eof:break
need(decoder.eof and not decoder.unused_data,"single full XZ EOF")
index={"schema":"heptatorch.cp151.complete_actual_mac_zero_evidence.v1","archive":pin(archivebody),"members":members,"member_count":len(members),"original_gzip_files":gzip_count,"decoded_gzip_bytes":decoded_total,"all_original_gzip_CRC_SHA_EOF":True,"all_tar_member_readback_equal":True,"one_XZ_EOF":True,"model_executed":False,"native_executed":False,"full_SOURCE_admission":False,"AS_enforced":as_ok,"elapsed_seconds":time.monotonic()-start,"CPU_seconds":time.process_time()-cpu}
raw=(json.dumps(index,sort_keys=True,indent=2)+"\n").encode()
with(OUT/"INDEX.json").open("xb")as f:f.write(raw)
need(stable(OUT/"INDEX.json")==raw,"index readback")
print(json.dumps({k:v for k,v in index.items()if k!="members"},sort_keys=True))
print(json.dumps({"index":pin(raw),"path":str(OUT/"INDEX.json")},sort_keys=True))
