"""Exact original76 complete sealer; selection-only diagnostics wrapper."""
from pathlib import Path, PurePosixPath
import hashlib, io, json, lzma, os, stat, sys, tarfile
ROOT=None
INPUTS={}

def need(value, message):
 if not value: raise ValueError(message)

def pin(raw): return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())

def enc(value): return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()

def physical(s): return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]

def read(path, expected=None):
 path=Path(path); need(path.is_absolute() and path.resolve(strict=True)==path,'canonical input '+str(path))
 a=path.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1,'ordinary single-link file')
 raw=path.read_bytes();b=path.lstat();need(physical(a)==physical(b),'complete stable read')
 record=dict(**pin(raw),mode=stat.S_IMODE(b.st_mode),physical=physical(b))
 if expected is not None:
  need(record['sha256']==(expected if isinstance(expected,str)else expected['sha256']),'complete SHA '+str(path))
  if isinstance(expected,dict) and 'bytes'in expected:need(record['bytes']==expected['bytes'],'complete bytes '+str(path))
 if str(path) in INPUTS:need(INPUTS[str(path)]==record,'unchanged bound input '+str(path))
 INPUTS[str(path)]=record;return raw

def save(path,raw,mode=0o644):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open('xb')as f:f.write(raw);f.flush();os.fsync(f.fileno())
 path.chmod(mode);need(path.read_bytes()==raw and stat.S_IMODE(path.stat().st_mode)==mode,'whole saved bytes/mode')

def rel(name):
 p=PurePosixPath(name)
 need(isinstance(name,str) and name and not p.is_absolute() and '..'not in p.parts and p.as_posix()==name,'relative closed name')
 return p

class HashWriter:
 def __init__(self, target):self.target=target;self.sha=hashlib.sha256();self.count=0
 def write(self,b):self.sha.update(b);self.count+=len(b);return self.target.write(b)
 def flush(self):self.target.flush()

def seal():
 target=ROOT/'archive';target.mkdir()
 paths={}
 for name in ('source','candidate','preparation','control','native'):
  base=ROOT/name
  if base.exists():
   for p in sorted(base.rglob('*')):
    if p.is_dir() and not p.is_symlink():continue
    need(not p.is_symlink() and p.is_file(),'ordinary archived original')
    paths[p.relative_to(ROOT).as_posix()]=p
 actual=ROOT/'native/report.json'
 if actual.is_file():
  value=json.loads(read(actual))
  for spelling,want in value.get('inputs',{}).items():read(Path(spelling),want)
 for spelling in list(INPUTS):read(Path(spelling),INPUTS[spelling])
 external=[]
 for spelling in sorted(INPUTS):
  p=Path(spelling)
  if p.is_relative_to(ROOT):continue
  name='external/%04d/%s'%(len(external),p.name);paths[name]=p
  external.append(dict(path=name,original_path=spelling,**INPUTS[spelling]))
 rows=[];cas={}
 for name,p in sorted(paths.items()):
  raw=read(p);entry=INPUTS[str(p)];rows.append(dict(path=name,original_path=str(p),**entry))
  previous=cas.setdefault(entry['sha256'],p);need(read(previous)==raw,'whole duplicate equality')
 manifest=dict(schema='heptatorch.original76.NG3951.complete-originals.v1',files=rows,logical_files=len(rows),
  logical_bytes=sum(x['bytes']for x in rows),unique_blobs=len(cas),external_inputs=external,
  assertions_changed=False,old_pass_transferred=False,source33_complete=False,full_rewrite_complete=False)
 mraw=enc(manifest);save(target/'manifest.json',mraw)
 archive=target/'complete-originals.tar.xz'
 with archive.open('xb')as out:
  with lzma.LZMAFile(out,'w',format=lzma.FORMAT_XZ,check=lzma.CHECK_CRC64,preset=1)as xz:
   writer=HashWriter(xz)
   with tarfile.open(mode='w|',fileobj=writer,format=tarfile.USTAR_FORMAT)as tar:
    ti=tarfile.TarInfo('manifest.json');ti.size=len(mraw);ti.mode=0o644;tar.addfile(ti,io.BytesIO(mraw))
    for digest,p in sorted(cas.items()):
     raw=read(p,digest);ti=tarfile.TarInfo('blobs/'+digest);ti.size=len(raw);ti.mode=0o644;tar.addfile(ti,io.BytesIO(raw))
   raw_tar=dict(bytes=writer.count,sha256=writer.sha.hexdigest())
  out.flush();os.fsync(out.fileno())
 decoder=lzma.LZMADecompressor();rh=hashlib.sha256();count=0
 with archive.open('rb')as f:
  for block in iter(lambda:f.read(65536),b''):
   raw=decoder.decompress(block);rh.update(raw);count+=len(raw)
   if decoder.eof:need(not decoder.unused_data and not f.read(1),'single entire XZ stream');break
 need(decoder.eof and decoder.check==lzma.CHECK_CRC64 and dict(bytes=count,sha256=rh.hexdigest())==raw_tar,'entire raw tar and XZ CRC EOF')
 with tarfile.open(archive,'r:xz')as t:
  members=t.getmembers();expected={'manifest.json'}|{'blobs/'+d for d in cas}
  need(len(members)==len(expected) and {m.name for m in members}==expected,'closed original member set')
  for m in members:
   need(m.isfile() and m.mode==0o644,'ordinary full member');b=t.extractfile(m).read()
   need(b==(mraw if m.name=='manifest.json'else read(cas[m.name[6:]],m.name[6:])),'entire archived original bytes')
 result=dict(status='PASS_COMPLETE_ORIGINALS_ARCHIVE',archive=pin(archive.read_bytes()),raw_tar=raw_tar,
  manifest=pin(mraw),logical_files=len(rows),logical_bytes=manifest['logical_bytes'],unique_blobs=len(cas),
  every_original_byte_and_mode_retained=True,full_crc_and_single_eof=True,assertions_changed=False)
 save(target/'verification.json',enc(result));return result

def main():
 global ROOT
 selection_path=Path(sys.argv[1]).resolve(strict=True)
 ROOT=Path(sys.argv[2]).absolute()
 need(ROOT.resolve()==ROOT and not ROOT.exists(),'fresh diagnostics archive')
 ROOT.mkdir(parents=True)
 selection=json.loads(read(selection_path))
 read(Path(__file__).resolve())
 for item in selection['files']:read(Path(item['path']),item['sha256'])
 result=seal()
 save(ROOT/'diagnostic-archive.json',enc(dict(schema='heptatorch.original76.NG.diagnostics-archive.v1',status=result['status'],source33_complete=False,original76_qualified=False,diagnostic_sessions=8,failed_predecessor_sessions=8,archive=result)))
 print(json.dumps(result,sort_keys=True),flush=True)

if __name__=='__main__':main()
