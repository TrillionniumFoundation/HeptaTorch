"""Read-only capture of the completed ab343 native 22+4 executions."""
from pathlib import Path
import gzip,hashlib,io,json,os,stat,tarfile
R=Path('/workspace/scratch/d5c0a953b5f8');L=R/'compatibility776_lifecycle_revalidation_v1';O=L/'nativeab343-custody-v1'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode)
 return[s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns,stat.S_IMODE(s.st_mode)]
def write(p,v):
 b=v if isinstance(v,bytes)else(json.dumps(v,sort_keys=True,indent=2)+'\n').encode()
 with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
def main():
 assert not O.exists();O.mkdir();roots=[('original22',L/'nativeab343-original22-v1'),('f64controls4',L/'nativeab343-f64controls4-v3'),('frozen-bindings',L/'native588-inputs-v1'),('f64controls-source',L/'f64-controls-reconstructed-v3')]
 rows=[];population={}
 for prefix,root in roots:
  for p in sorted(root.rglob('*')):
   assert not p.is_symlink()
   if p.is_file():population[prefix+'/'+p.relative_to(root).as_posix()]=p
 population['capture.executed.py']=Path(__file__)
 population['run_once.py']=L/'run_once.py'
 for n in('run_native.py','cases.py','basis-shape-runner.py'):population['original22-source/'+n]=R/'compatibility776_scan_lifecycle_v1'/n
 receipts=[json.loads((root/'receipt.json').read_bytes())for prefix,root in roots[:2]]
 assert [(x['status'],x['passed'],x['total'])for x in receipts]==[('PASS',22,22),('PASS',4,4)]
 archive=O/'complete-originals.tar.gz'
 with archive.open('xb')as out:
  with gzip.GzipFile(fileobj=out,mode='wb',mtime=0,compresslevel=6)as z:
   with tarfile.open(fileobj=z,mode='w|',format=tarfile.PAX_FORMAT)as t:
    for name,p in sorted(population.items()):
     identity=ident(p);b=p.read_bytes();assert ident(p)==identity
     m=tarfile.TarInfo(name);m.size=len(b);m.mode=identity[-1];t.addfile(m,io.BytesIO(b))
     rows.append(dict(path=name,source=str(p),physical=identity,mode=identity[-1],**pin(b)))
  out.flush();os.fsync(out.fileno())
 expected={r['path']:r for r in rows};seen=set()
 with tarfile.open(archive,'r:gz')as t:
  for m in t:
   assert m.isfile()and m.name in expected and m.name not in seen;r=expected[m.name];b=t.extractfile(m).read()
   assert pin(b)=={k:r[k]for k in('bytes','sha256')}and m.mode==r['mode'];seen.add(m.name)
 assert seen==set(expected)
 for r in rows:assert ident(Path(r['source']))==r['physical']and pin(Path(r['source']).read_bytes())=={k:r[k]for k in('bytes','sha256')}
 idx=dict(schema='heptatorch.complete-stage-originals.v1',archive=pin(archive.read_bytes()),members=rows,member_count=len(rows),original_bytes=sum(r['bytes']for r in rows),process_success=True,complete_member_readback=True,complete_population_unchanged=True,native_replayed_by_archive=False,actual_receipts=receipts)
 write(O/'index.json',idx);result=dict(status='PASS',members=len(rows),archive=idx['archive'],actual_original22=22,actual_f64controls4=4,native_replayed=False);write(O/'result.json',result)
 print(json.dumps(result,sort_keys=True))
if __name__=='__main__':main()
