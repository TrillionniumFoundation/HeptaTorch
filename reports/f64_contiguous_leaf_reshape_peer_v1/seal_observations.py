"""Archive complete sealing/readback records separately from the original review."""
import argparse,hashlib,io,json,os,tarfile,time
from pathlib import Path
import importlib.util
_spec=importlib.util.spec_from_file_location('complete_review_sealer',Path(__file__).with_name('seal_archive.py'));_module=importlib.util.module_from_spec(_spec);_spec.loader.exec_module(_module)
row,save,Sink,CheckedReader,physical,digest=(_module.row,_module.save,_module.Sink,_module.CheckedReader,_module.physical,_module.digest)

def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--publication',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args();a.output.mkdir(parents=True,exist_ok=False);start=time.monotonic();roots=['sealing-process-v2','reading-process-v2','readback-records-v2'];rows=[]
 for name in roots:
  root=a.publication/name;assert root.is_dir()
  for p in sorted(root.rglob('*')):
   if p.is_file():rows.append(row(p,name+'/'+p.relative_to(root).as_posix()))
 for name in ['preupload-sdk.json']:
  p=a.publication/name;rows.append(row(p,name))
 for name in ['index.json','sources-after.json','archive-report.json']:
  p=a.publication/'sealed-v2'/name;rows.append(row(p,'sealed-v2/'+name))
 unique={}
 for r in rows:unique.setdefault(r['sha256'],r)
 idx=dict(schema='heptatorch-independent-numeric-review-archive-observations-v1',members=len(rows),logical_bytes=sum(r['bytes'] for r in rows),unique_objects=len(unique),files=rows,source33_qualified=False,original35_qualified=False);ip=save(a.output/'index.json',idx);raw=(a.output/'index.json').read_bytes();arc=a.output/'complete-review.tar.xz'
 with arc.open('xb') as target:
  sink=Sink(target)
  with tarfile.open(fileobj=sink,mode='w|',format=tarfile.USTAR_FORMAT) as tf:
   info=tarfile.TarInfo('index.json');info.size=len(raw);info.mode=0o444;tf.addfile(info,io.BytesIO(raw))
   for h,r in sorted(unique.items()):
    p=Path(r['original_path']);assert physical(p)==r['physical'];info=tarfile.TarInfo('objects/'+h);info.size=r['bytes'];info.mode=0o444
    with p.open('rb') as f:
     reader=CheckedReader(f);tf.addfile(info,reader);assert reader.bytes==r['bytes'] and reader.h.hexdigest()==h
    assert physical(p)==r['physical']
  sink.finish()
 for r in rows:
  p=Path(r['original_path']);assert physical(p)==r['physical'] and digest(p)==r['sha256'] and physical(p)==r['physical']
 result=dict(schema='heptatorch-independent-numeric-review-observation-container-v1',status='PASS_COMPLETE_ARCHIVE_OBSERVATIONS_SEAL',members=len(rows),logical_bytes=idx['logical_bytes'],unique_objects=len(unique),index=ip,archive=dict(bytes=arc.stat().st_size,sha256=digest(arc)),raw_tar=dict(bytes=sink.bytes,sha256=sink.h.hexdigest()),all_source_bytes_modes_physical_unchanged=True,xz_preset=0,xz_check='CRC64',elapsed_seconds=time.monotonic()-start,native_executed=False,source33_qualified=False,original35_qualified=False)
 save(a.output/'archive-report.json',result);print(json.dumps(result,sort_keys=True))
if __name__=='__main__':main()
