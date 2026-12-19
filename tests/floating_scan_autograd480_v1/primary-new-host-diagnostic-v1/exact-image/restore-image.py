#!/usr/bin/env python3
"""Restore the complete exact transported ELF without running it."""
import base64,hashlib,json,os,stat,zlib
from pathlib import Path
ROOT=Path(__file__).resolve().parent
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def encode(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def identity(s):return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
os.umask(0o022)
indexraw=(ROOT/'image-transport/index.json').read_bytes()
need(pin(indexraw)==dict(bytes=8644,sha256='239ac9535bc26969e689d8f1886c830c36fe6a2c4cf3a7bb8748059c92bbdfd8'),'whole original index')
index=json.loads(indexraw);need(index['status']=='PASS'and index['source_unchanged']and not index['native_executed']and not index['reference_executed'],'read-only original export')
need(index['image']==dict(bytes=13639680,sha256='b47e9aac4c797c3f4a7218b25309127dba97b022166eb1dd83ddd6275ad73315')and index['mode']==0o500,'original exact image')
need(len(index['parts'])==51 and len({v['path']for v in index['parts']})==51,'complete parts')
blocks=[]
for i,row in enumerate(index['parts']):
 need(row['path']=='parts/part-%04d.b64'%i,'exact part sequence')
 p=ROOT/'image-transport'/row['path'];s=p.lstat();text=p.read_bytes()
 need(stat.S_ISREG(s.st_mode)and not p.is_symlink()and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==0o644,'ordinary part mode')
 need(pin(text)=={k:row[k]for k in('bytes','sha256')},'whole part SHA')
 raw=base64.b64decode(text,validate=True);need(base64.b64encode(raw)==text,'canonical part base64')
 if i<50:need(len(raw)==49152,'full part decoded length')
 blocks.append(raw)
packed=b''.join(blocks);need(pin(packed)==index['gzip'],'whole compressed image')
d=zlib.decompressobj(31);raw=d.decompress(packed,index['image']['bytes']+1)
need(d.eof and not d.unused_data and not d.unconsumed_tail and d.flush()==b'','complete one-member gzip CRC/EOF')
need(pin(raw)==index['image']and raw[:6]==b'\x7fELF\x02\x01','whole exact ELF64 image')
out=ROOT/'image';out.mkdir(parents=True,exist_ok=False)
with (out/'heptatorch').open('xb')as f:f.write(raw)
(out/'heptatorch').chmod(index['mode']);need((out/'heptatorch').read_bytes()==raw and stat.S_IMODE((out/'heptatorch').stat().st_mode)==index['mode'],'full image reread and mode')
with (ROOT/'image-transport/image.gz').open('xb')as f:f.write(packed)
report=dict(schema='scan3924.primary.exact-image-restoration.v1',scope='PRIMARY_NEW_HOST_DIAGNOSTIC',status='PASS',image=index['image'],gzip=index['gzip'],parts=51,index=pin(indexraw),mode=index['mode'],fresh_physical_identity=identity((out/'heptatorch').stat()),historical_source_identity=index['source_identity'],gzip_CRC_EOF_verified=True,all_parts_verified=True,whole_image_reread=True,native_executed=False,reference_reexecuted=False,old_desktop_job_restarted=False,historical_physical_custody_transferred=False)
(ROOT/'image-restoration-report.json').write_bytes(encode(report));print(json.dumps(report,sort_keys=True))
