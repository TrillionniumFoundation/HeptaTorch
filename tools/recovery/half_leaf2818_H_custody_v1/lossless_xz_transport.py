"""Lossless XZ transport of the already-verified complete PAX bytes, without replaying native."""
import gzip,hashlib,importlib.util,json,lzma,os,resource,shutil,sys,time,traceback,types
from pathlib import Path
OLD=Path("/tmp/HeptaTorch-HalfLeaf2818-H-checkpoint-v1")
NAME="HeptaTorch_HalfLeaf2818_H_ColdSource_FreshTwelve_AllInputs_20261216"
ARCHIVE=OLD/(NAME+".tar.gz")
MANIFEST=OLD/(NAME+".manifest.json")
ORIGINAL_VERIFY=OLD/(NAME+".verification.json")
PRODUCER=Path("/tmp/HeptaTorch-half2818-H-custody-producer-v1.py")
OUT=Path("/tmp/HeptaTorch-HalfLeaf2818-H-xz-transport-v1")
TARGET=OUT/(NAME+".tar.xz")
def need(value,message):
 if not value:raise ValueError(message)
def sha(path):
 h=hashlib.sha256()
 with Path(path).open("rb") as stream:
  for block in iter(lambda:stream.read(1<<20),b""):h.update(block)
 return h.hexdigest()
def pin(path):
 st=Path(path).stat();return dict(bytes=st.st_size,sha256=sha(path),mode=st.st_mode&0o7777,device=st.st_dev,inode=st.st_ino,mtime_ns=st.st_mtime_ns,ctime_ns=st.st_ctime_ns)
def save(path,value):
 with Path(path).open("x") as stream:json.dump(value,stream,sort_keys=True,indent=2);stream.write("\n")
def guard():
 available=int(next(row.split()[1] for row in Path("/proc/meminfo").read_text().splitlines() if row.startswith("MemAvailable:")))*1024
 need(available>=512<<20 and shutil.disk_usage(OUT.parent).free>=2<<30,"unchanged independent custody reserves")
 need(not TARGET.exists() or TARGET.stat().st_size<=64<<20,"64MiB transport budget")
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated pure transport")
resource.setrlimit(resource.RLIMIT_AS,(128<<20,128<<20))
need(not OUT.exists(),"new transport namespace");OUT.mkdir()
try:
 guard();before={str(path):pin(path) for path in (ARCHIVE,MANIFEST,ORIGINAL_VERIFY,PRODUCER)}
 need(before[str(ARCHIVE)]["bytes"]==19985015 and before[str(ARCHIVE)]["sha256"]=="246dd0af3f2bc9710491f7b38d23f748e3184c4cb9f879f77868616b3e26ca09","whole original actual gzip bytes")
 need(before[str(MANIFEST)]["bytes"]==1032415 and before[str(MANIFEST)]["sha256"]=="5a05c3b528018f82e0588d6a479126a65aed8d86c1796f6dc847247aedc289e6","entire original1430-member manifest")
 need(before[str(ORIGINAL_VERIFY)]["bytes"]==377008 and before[str(ORIGINAL_VERIFY)]["sha256"]=="aa564ebf53ff435e62964f49ab84db52a0aa72820b6d0a9ee00ac44d48090b33","entire original PAX readback")
 raw=PRODUCER.read_bytes()
 need(hashlib.sha256(raw).hexdigest()=="9553b1934003ffb4987f2138e367a32d6d09c2ade92bbf2a6251b4a4cbf6a89d","entire original verified PAX reader")
 original=json.loads(ORIGINAL_VERIFY.read_bytes());h=hashlib.sha256();count=0
 with gzip.open(ARCHIVE,"rb") as inp,lzma.open(TARGET,"xb",format=lzma.FORMAT_XZ,check=lzma.CHECK_CRC64,preset=3) as output:
  while True:
   block=inp.read(1<<20)
   if not block:break
   h.update(block);count+=len(block);output.write(block);guard()
 need(count==original["uncompressed_tar_bytes"] and h.hexdigest()==original["uncompressed_tar_sha256"],"every original PAX byte including padding is preserved")
 edits=[
 ('import base64,decimal,gzip,hashlib,io,json,os,resource,shutil,stat,sys,tarfile,time,traceback','import base64,decimal,gzip,hashlib,io,json,lzma,os,resource,shutil,stat,sys,tarfile,time,traceback'),
 ('with Path(archive).open("rb") as source,gzip.GzipFile(fileobj=source,mode="rb") as gz:','with Path(archive).open("rb") as source,lzma.LZMAFile(source,mode="rb") as gz:'),
 ('PASS_EVERY_MEMBER_SHA_MODE_XATTR_AND_COMPLETE_GZIP_CRC_EOF','PASS_EVERY_MEMBER_SHA_MODE_XATTR_AND_COMPLETE_XZ_CHECKSUM_EOF')]
 effective=raw.decode()
 for a,b in edits:
  need(effective.count(a)==1 and b not in effective,"exact explicit codec change");effective=effective.replace(a,b,1)
 inverse=effective
 for a,b in reversed(edits):
  need(inverse.count(b)==1,"exact codec inverse");inverse=inverse.replace(b,a,1)
 need(inverse.encode()==raw,"entire original PAX verifier restored")
 module=types.ModuleType("half_H_complete_PAX_XZ_reader");module.__file__=str(PRODUCER)
 exec(compile(effective,str(PRODUCER)+":explicit-XZ-only", "exec",dont_inherit=True,optimize=0),module.__dict__)
 result=module.verify(TARGET,MANIFEST,OUT/"complete-xz-readback.json")
 need(result["uncompressed_tar_bytes"]==count and result["uncompressed_tar_sha256"]==h.hexdigest()
  and result["every_member"]==original["every_member"] and result["complete_members"]==1430,"complete original PAX identities and all1430 member results")
 need({str(path):pin(path) for path in (ARCHIVE,MANIFEST,ORIGINAL_VERIFY,PRODUCER)}==before,"all original archives and evidence unchanged")
 guard()
 summary=dict(schema="heptatorch.half-leaf2818.lossless-PAX-xz-transport.v1",status="PASS_ORIGINAL_PAX_BYTES_AND_ALL1430_MEMBERS_XZ_TRANSPORT_ONLY",
  original_inputs=before,new_archive=dict(path=str(TARGET),**pin(TARGET)),complete_readback=dict(path=str(OUT/"complete-xz-readback.json"),**pin(OUT/"complete-xz-readback.json")),
  complete_original_verifier_inverse=True,edits=edits,all_original_PAX_bytes_equal=True,original_archive_retained=True,
  original_native_Torch_guards_modified=False,new_native_Torch_execution=False,Library_saved=False,
  original_Primary_raw_recovered=False,peak_RSS_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
 save(OUT/"report.json",summary);print(json.dumps(summary,sort_keys=True),flush=True)
except BaseException:
 save(OUT/"failure.json",dict(status="FAIL_TRANSPORT_RETAINED",traceback=traceback.format_exc(),original_archive_deleted=False));raise
