"""Lossless compact transport of the already verified full diagnostic archive."""
from pathlib import Path
import base64,hashlib,json,lzma,zlib
SRC=Path('/dev/shm/heptatorch-getw-fixed8-actual-archive-v1')
OUT=Path('/dev/shm/heptatorch-getw-fixed8-actual-xz-v1')
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
assert not OUT.exists();OUT.mkdir()
gzip_raw=(SRC/'COMPLETE_ACTUAL_CONTENTS.tar.gz').read_bytes();assert pin(gzip_raw)=={'bytes':10950837,'sha256':'2326e9044ccd05d5100b380882bc3689ee5a7a408909db29e294d72b69b424ab'}
d=zlib.decompressobj(16+zlib.MAX_WBITS);whole=d.decompress(gzip_raw)+d.flush();assert d.eof and not d.unused_data and not d.unconsumed_tail
assert pin(whole)=={'bytes':62259200,'sha256':'bb63280c8d250874f7965b13d6ae6a5d2024abeb5210ecb23dd284d293eff8b1'}
packed=lzma.compress(whole,format=lzma.FORMAT_XZ,check=lzma.CHECK_CRC64,preset=6)
d=lzma.LZMADecompressor();decoded=d.decompress(packed);assert d.eof and not d.unused_data and decoded==whole
(OUT/'COMPLETE_ACTUAL_CONTENTS.tar.xz').write_bytes(packed)
parts=[];rows=[]
for n,start in enumerate(range(0,len(packed),480000)):
 b=packed[start:start+480000];name='actual-archive/part-%03d.json'%n;p=OUT/name;p.parent.mkdir(exist_ok=True)
 raw=enc({'schema':'heptatorch.lossless-fixed-binary-part.v1','index':n,'offset':start,'encoding':'base64','raw':pin(b),'data_base64':base64.b64encode(b).decode()});p.write_bytes(raw)
 row={'name':name,**pin(raw),'git_blob_sha':hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()};rows.append(row);parts.append({**row,'offset':start,'raw':pin(b)})
manifest=(SRC/'COMPLETE_ACTUAL_FILES.json').read_bytes();m=json.loads(manifest)
e={'schema':'heptatorch.getw-fixed8.actual-archive-xz-parts.v1','compressed':pin(packed),'decoded_tar':pin(whole),'original_local_gzip':pin(gzip_raw),'manifest':pin(manifest),'physical_files':m['physical_files'],'physical_bytes':m['physical_bytes'],'unique_content_files':m['unique_contents'],'parts':parts,'gzip_crc_and_single_xz_crc64_extent_complete_equal':True,'native_executed_by_this_transport':False}
for name,raw in [('COMPLETE_ACTUAL_CONTENTS.envelope.json',enc(e)),('COMPLETE_ACTUAL_FILES.json',manifest)]:
 (OUT/name).write_bytes(raw);rows.append({'name':name,**pin(raw),'git_blob_sha':hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()})
(OUT/'FILES.json').write_bytes(enc(rows));print(json.dumps({'rows':len(rows),'compressed':pin(packed),'decoded':pin(whole)},sort_keys=True))
