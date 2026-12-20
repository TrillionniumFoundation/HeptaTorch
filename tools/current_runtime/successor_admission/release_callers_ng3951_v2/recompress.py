"""Losslessly recompress the identical complete original tar, using a bounded 32 MiB dictionary."""
import base64,hashlib,json,lzma,os,shutil,time
from pathlib import Path
Q=Path(__file__).resolve().parent;OLD=Q/'caller-source-publication-v2';P=Q/'caller-source-publication-v3'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2)+'\n').encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
P.mkdir(exist_ok=False);ix=json.loads((OLD/'transport-index.json').read_bytes());raw=(OLD/'originals.tar.xz').read_bytes();assert pin(raw)==ix['compressed'];t=time.monotonic();h=hashlib.sha256();count=0
filters=[dict(id=lzma.FILTER_LZMA2,preset=3,dict_size=32<<20)]
with lzma.open(OLD/'originals.tar.xz','rb')as inp,lzma.open(P/'originals.tar.xz','wb',filters=filters)as out:
 while True:
  b=inp.read(65536)
  if not b:break
  h.update(b);count+=len(b);out.write(b)
assert dict(bytes=count,sha256=h.hexdigest())==ix['tar'];h=hashlib.sha256();count=0
with lzma.open(P/'originals.tar.xz','rb')as inp:
 while True:
  b=inp.read(65536)
  if not b:break
  h.update(b);count+=len(b)
assert dict(bytes=count,sha256=h.hexdigest())==ix['tar'];c=(P/'originals.tar.xz').read_bytes();parts=[]
for i,start in enumerate(range(0,len(c),48000)):
 b=c[start:start+48000];e=base64.b64encode(b)+b'\n';name='transport/part-%04d.b64'%i;put(P/name,e);parts.append(dict(path=name,start=start,raw=pin(b),encoded=pin(e)))
for p in sorted((OLD/'source').rglob('*.py')):put(P/'source'/p.relative_to(OLD/'source'),p.read_bytes())
for name in ('originals-manifest.json','actual-source-v2.report.json','actual-controls-v1.report.json'):put(P/name,(OLD/name).read_bytes())
new=dict(ix,compressed=pin(c),chunks=parts);put(P/'transport-index.json',enc(new));receipt=dict(status='PASS_EXACT_RAW_TAR_RECOMPRESSION',old=ix['compressed'],new=pin(c),identical_tar=ix['tar'],dictionary_bytes=32<<20,elapsed_seconds=time.monotonic()-t,original_archive_retained=str(OLD/'originals.tar.xz'));put(P/'recompression.json',enc(receipt));put(P/'recompress.py',Path(__file__).read_bytes());print(json.dumps(dict(receipt,parts=len(parts)),sort_keys=True))
