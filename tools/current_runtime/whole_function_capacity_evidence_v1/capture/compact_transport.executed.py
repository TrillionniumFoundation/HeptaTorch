from pathlib import Path
import base64,hashlib,json,lzma,time
R=Path('/var/tmp/HeptaTorch-scan480-partition-capacity-v1');A=R/'full-evidence-v1/originals.tar.xz';O=R/'full-evidence-transport-v2';O.mkdir()
def sha(b):return hashlib.sha256(b).hexdigest()
def enc(x):return(json.dumps(x,sort_keys=True,indent=2)+'\n').encode()
def hashfile(p):
 h=hashlib.sha256();n=0
 with p.open('rb')as f:
  while b:=f.read(1048576):n+=len(b);h.update(b)
 return n,h.hexdigest()
assert hashfile(A)==(28863792,'d8a254c26541ed22218e94818842e52c2673d4895b4cc1a50f92b3fc27555e91')
start=time.monotonic();B=O/'originals.tar.xz';rawh=hashlib.sha256();rawn=0
with lzma.open(A,'rb')as src,lzma.open(B,'xb',format=lzma.FORMAT_XZ,check=lzma.CHECK_CRC64,preset=7)as dst:
 while b:=src.read(1048576):rawh.update(b);rawn+=len(b);dst.write(b)
checkh=hashlib.sha256();checkn=0;C=O/'recreated-original-preset1.tar.xz'
with lzma.open(B,'rb')as src,lzma.open(C,'xb',format=lzma.FORMAT_XZ,check=lzma.CHECK_CRC64,preset=1)as dst:
 while b:=src.read(1048576):checkh.update(b);checkn+=len(b);dst.write(b)
assert checkh.hexdigest()==rawh.hexdigest()and checkn==rawn
assert hashfile(C)==hashfile(A)
bn,bh=hashfile(B);index=json.loads((R/'full-evidence-v1/transport-index.json').read_bytes());parts=[];T=O/'transport';T.mkdir()
with B.open('rb')as src:
 offset=0;i=0
 while raw:=src.read(48000):
  b=base64.b64encode(raw)+b'\n';name='part-%05d.b64'%i;(T/name).write_bytes(b)
  parts.append(dict(path='transport/'+name,offset=offset,decoded_bytes=len(raw),decoded_sha256=sha(raw),bytes=len(b),sha256=sha(b),git_blob_oid=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest(),mode='100644'))
  offset+=len(raw);i+=1
assert offset==bn
index['archive']={'bytes':bn,'sha256':bh,'format':'tar.xz','xz_check':'CRC64','preset':7};index['parts']=parts;index['uncompressed_tar']={'bytes':rawn,'sha256':rawh.hexdigest()}
index['original_capture_archive']={'bytes':28863792,'sha256':'d8a254c26541ed22218e94818842e52c2673d4895b4cc1a50f92b3fc27555e91','preset':1,'full_byte_exact_recreated':True}
(O/'transport-index.json').write_bytes(enc(index))
report={'status':'PASS_LOSSLESS_TRANSPORT_RECOMPRESSION','archive':index['archive'],'uncompressed_tar':index['uncompressed_tar'],'original_capture_archive':index['original_capture_archive'],'original_manifest_unchanged':index['manifest'],'logical_files':index['logical_files'],'logical_bytes':index['logical_bytes'],'unique_blobs':index['unique_blobs'],'parts':len(parts),'all_original_tar_bytes_unchanged':True,'new_source_or_native_execution':False,'elapsed_seconds':time.monotonic()-start}
(O/'report.json').write_bytes(enc(report));print(json.dumps(report,sort_keys=True))
