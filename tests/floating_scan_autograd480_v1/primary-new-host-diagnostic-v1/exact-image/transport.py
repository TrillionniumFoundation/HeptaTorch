#!/usr/bin/env python3
"""Read-only transport of one already-built image; execute no native code."""
import base64,gzip,hashlib,json,os,stat
from pathlib import Path
SRC=Path('/tmp/HeptaTorch-scan3924-native-H-v2/paired-native-v3/native-first/heptatorch')
OUT=Path('/tmp/HeptaTorch-scan3924-image-primary-transport-H-v1')
WANT={'bytes':13639680,'sha256':'b47e9aac4c797c3f4a7218b25309127dba97b022166eb1dd83ddd6275ad73315'}
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def encode(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def identity(s):return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
os.umask(0o022)
need(__debug__,'optimized execution refused')
s=SRC.lstat();need(stat.S_ISREG(s.st_mode)and not SRC.is_symlink()and s.st_nlink==1,'ordinary source')
raw=SRC.read_bytes();need(pin(raw)==WANT and identity(s)==identity(SRC.lstat()),'whole immutable image')
need(stat.S_IMODE(s.st_mode)==0o500 and raw[:4]==b'\x7fELF','exact image mode and ELF')
OUT.mkdir(parents=True,exist_ok=False);(OUT/'parts').mkdir()
packed=gzip.compress(raw,compresslevel=9,mtime=0)
with (OUT/'image.gz').open('xb') as f:f.write(packed)
need((OUT/'image.gz').read_bytes()==packed and gzip.decompress(packed)==raw,'complete gzip round trip')
rows=[]
for index,start in enumerate(range(0,len(packed),49152)):
 text=base64.b64encode(packed[start:start+49152])
 name='parts/part-%04d.b64'%index
 with (OUT/name).open('xb') as f:f.write(text)
 need((OUT/name).read_bytes()==text,'whole part reread')
 rows.append(dict(path=name,**pin(text)))
need(SRC.read_bytes()==raw and identity(s)==identity(SRC.lstat()),'source complete reread')
report=dict(schema='scan3924.exact-image-read-only-transport.v1',status='PASS',source_path=str(SRC),image=WANT,mode=stat.S_IMODE(s.st_mode),source_identity=identity(s),gzip=pin(packed),parts=rows,native_executed=False,compiler_executed=False,reference_executed=False,unknown_9e83_restarted=False,source_unchanged=True)
with (OUT/'index.json').open('xb') as f:f.write(encode(report))
need((OUT/'index.json').read_bytes()==encode(report),'whole index reread')
print(json.dumps(dict(status='PASS',output=str(OUT),image=WANT,gzip=pin(packed),parts=len(rows),index=pin(encode(report)),native_executed=False),sort_keys=True))
