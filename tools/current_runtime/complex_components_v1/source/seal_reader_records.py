import base64,hashlib,io,itertools,json,lzma,os,stat,tarfile,time
from pathlib import Path
P=Path(__file__).resolve().parent
O=Path('/heptatorch-compatibility-work/complex-components-public-reader-v1')
A=('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')
def physical(p):return {k:getattr(p.lstat(),k) for k in A}
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def enc(x):return (json.dumps(x,indent=2,sort_keys=True)+'\n').encode()
rows=[]
for q in sorted(O.rglob('*')):
 if not q.is_file():continue
 rel=q.relative_to(O)
 if 'originals' in rel.parts or q.name in ('archive.tar','archive.tar.xz'):continue
 assert not q.is_symlink();ph=physical(q);b=q.read_bytes();assert physical(q)==ph
 rows.append({'path':rel.as_posix(),'source':str(q),'mode':stat.S_IMODE(q.stat().st_mode),**pin(b),'physical':ph})
for root,label in [(P/'public-reader-control-v1','operator/first-public-reader'),(P/'public-reader-generation-v1','public-generation-v1')]:
 for q in sorted(root.rglob('*')):
  if not q.is_file():continue
  ph=physical(q);b=q.read_bytes();assert physical(q)==ph
  rows.append({'path':label+'/'+q.relative_to(root).as_posix(),'source':str(q),'mode':stat.S_IMODE(q.stat().st_mode),**pin(b),'physical':ph})
index={'schema':'heptatorch.complex-components.public-replay-records.v1','files':rows,'count':len(rows),'bytes':sum(r['bytes'] for r in rows),'excluded_duplicates':['originals/','archive.tar','archive.tar.xz'],'exclusion_basis':'All 2815 restored inputs are already in complete-originals.tar.xz; the new restored-physical.json is included here. The exact original compressed and uncompressed container pins are in archive.json.'}
ib=enc(index);archive=P/'public-reader-records-v1.tar.xz'
with archive.open('xb') as out:
 with lzma.LZMAFile(out,'w',format=lzma.FORMAT_XZ,check=lzma.CHECK_CRC64,preset=1) as z:
  with tarfile.open(fileobj=z,mode='w|',format=tarfile.PAX_FORMAT) as tf:
   for name,data,mode in itertools.chain([('index.json',ib,0o644)],((r['path'],Path(r['source']).read_bytes(),r['mode']) for r in rows)):
    ti=tarfile.TarInfo(name);ti.size=len(data);ti.mode=mode;ti.mtime=0;tf.addfile(ti,io.BytesIO(data))
by={r['path']:r for r in rows};seen=set()
with tarfile.open(archive,'r:xz') as tf:
 for m in tf:
  b=tf.extractfile(m).read()
  if m.name=='index.json':assert b==ib;continue
  r=by[m.name];q=Path(r['source']);assert m.name not in seen and m.mode==r['mode'] and pin(b)=={k:r[k] for k in ('bytes','sha256')};assert q.read_bytes()==b and physical(q)==r['physical'];seen.add(m.name)
assert seen==set(by)
with (P/'public-reader-records-v1.index.json').open('xb') as f:f.write(ib)
report={'status':'PASS','files':len(rows),'original_bytes':index['bytes'],'archive':pin(archive.read_bytes()),'index':pin(ib),'complete_new_replay_outputs_preserved':True,'original_record_bytes_modes_physical_unchanged':True,'no_native_or_Torch_execution':True}
with (P/'public-reader-records-v1.report.json').open('xb') as f:f.write(enc(report))
print(json.dumps(report))

U=P/'repository/tools/current_runtime/complex_components_v1';parts=[]
with archive.open('rb')as f:
 for i in range(10000):
  raw=f.read(45000)
  if not raw:break
  b=base64.b64encode(raw)+b'\n';relative='reader-records/part-%04d.b64'%i;q=U/relative;q.parent.mkdir(parents=True,exist_ok=True)
  with q.open('xb')as out:assert out.write(b)==len(b)
  parts.append({'path':relative,**pin(b),'decoded':pin(raw)})
report.update(parts=parts,index=pin(ib),physical_records_are_historical=True,reader_generation_note='The first public replay read the included generation-v1 manifest. The final publication adds this passive complete replay custody and its restoration reader; original source, frozen fixtures, native image and replay policy remain unchanged.')
with (U/'reader-records.json').open('xb')as f:f.write(enc(report))
