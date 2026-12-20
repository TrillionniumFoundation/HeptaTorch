"""Freeze the exact portable source/native-template/reference input inventory, with no build."""
from pathlib import Path
import base64,hashlib,io,json,lzma,stat,tarfile,time
ROOT=Path('/run/heptatorch-scan3924-audit-tail-portable-v1')
INVENTORY=ROOT/'input-inventory-v2.json'
OUT=ROOT/'immutable-input-capsule-v1'
OUT.mkdir(exist_ok=False)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,indent=2,sort_keys=True)+'\n').encode()
inventory_raw=INVENTORY.read_bytes();index=json.loads(inventory_raw)
assert index['records']==177 and not index['missing']
objects={};transports={}
for row in index['inputs']:
 origin=row['origin']
 if origin['kind']=='FROZEN_SOURCE_TRANSPORT':
  path=origin['path']
  if path not in transports:transports[path]=json.loads(Path(path).read_bytes())
  b=transports[path]['files'][origin['member']].encode()
 elif origin['kind']=='ACTUAL_PRIMARY_READ':
  p=Path(origin['path']);s=p.lstat()
  assert stat.S_ISREG(s.st_mode) and not p.is_symlink() and s.st_nlink==1
  b=p.read_bytes();t=p.lstat()
  identity=lambda q:(q.st_dev,q.st_ino,q.st_mode,q.st_nlink,q.st_size,q.st_mtime_ns,q.st_ctime_ns)
  assert identity(s)==identity(t) and stat.S_IMODE(s.st_mode)==row['mode']
 else:raise ValueError(origin['kind'])
 assert pin(b)=={k:row[k]for k in ('bytes','sha256')}
 if row['sha256'] in objects:assert objects[row['sha256']]==b
 else:objects[row['sha256']]=b
assert len(objects)==167 and sum(map(len,objects.values()))==102347572
rawfile=OUT/'objects.tar'
with tarfile.open(rawfile,'x',format=tarfile.PAX_FORMAT)as tf:
 for name,b in sorted(objects.items()):
  info=tarfile.TarInfo('objects/'+name);info.size=len(b);info.mode=0o644;info.uid=info.gid=0;info.mtime=0
  tf.addfile(info,io.BytesIO(b))
objects.clear()
h=hashlib.sha256();rawbytes=0
compressor=lzma.LZMACompressor(format=lzma.FORMAT_XZ,check=lzma.CHECK_CRC64,preset=6)
compressed=OUT/'objects.tar.xz'
with rawfile.open('rb')as source,compressed.open('xb')as out:
 while True:
  b=source.read(1048576)
  if not b:break
  h.update(b);rawbytes+=len(b);out.write(compressor.compress(b))
 out.write(compressor.flush())
wire=compressed.read_bytes();parts=[]
for n,at in enumerate(range(0,len(wire),49152)):
 b=wire[at:at+49152];name='parts/%04d.b64'%n
 p=OUT/name;p.parent.mkdir(exist_ok=True);v=base64.b64encode(b)+b'\n';p.write_bytes(v);p.chmod(0o644)
 parts.append(dict(path=name,offset=at,decoded=pin(b),encoded=pin(v)))
report=dict(schema='scan3924.portable-immutable-input-capsule.v1',scope='FIXED_INPUTS_ONLY_NEW_BUILD_AND_PHYSICAL_ADMISSION_REQUIRED',inventory=pin(inventory_raw),records=177,objects=167,original_bytes=index['original_bytes'],unique_bytes=102347572,archive=dict(xz=pin(wire),tar=dict(bytes=rawbytes,sha256=h.hexdigest()),check='CRC64',parts=parts),whole_inputs=index['inputs'],current_paired_report_not_yet_bound=True,old_physical_qualification_transferred=False,native_executed=False,reference_reexecuted=False)
(OUT/'capsule-index.json').write_bytes(enc(report))
print(json.dumps({k:v for k,v in report.items()if k not in ['whole_inputs','archive']},sort_keys=True))
print(json.dumps(dict(xz=report['archive']['xz'],tar=report['archive']['tar'],parts=len(parts)),sort_keys=True))
