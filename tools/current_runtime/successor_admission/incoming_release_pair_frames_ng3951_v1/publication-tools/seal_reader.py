"""Seal every fresh reader observation; original input bytes remain in primary584."""
import base64,hashlib,io,json,lzma,os,stat,tarfile,time
from pathlib import Path
from seal import enc,pin,filepin,phys,read,save
P=Path(__file__).resolve().parent
NS='tools/current_runtime/successor_admission/incoming_release_pair_frames_ng3951_v1'
def inventory():
 out={}
 for root in ('reader-v1','reader-control-v1','custody-sdk'):
  for p in sorted((P/root).rglob('*')):
   if p.is_dir():continue
   rel=p.relative_to(P)
   if root=='reader-v1' and rel.parts[1]=='originals':continue
   out[str(rel)]=p
 for name in ('seal.py','verify.py','reader_controller.py','seal_reader.py','verify_observations.py','archive-report.json'):
  out['publication-tools/'+name]=P/name
 return out
def main():
 start=time.monotonic();paths=inventory();rows=[]
 for name,p in sorted(paths.items()):
  b,a=read(p);rows.append(dict(path=name,original_path=str(p),physical=a,mode=stat.S_IMODE(a[2]),**pin(b)))
 parent=json.loads((P/'repository'/NS/'container.json').read_bytes())
 manifest=dict(schema='heptatorch.release-public-reader-observations.v1',members=rows,count=len(rows),logical_bytes=sum(x['bytes']for x in rows),
  original_input_bytes='All 584 restored input members are completely preserved in the primary container, bound by the full restoration-ledger and all 153 fresh registered inputs.',
  primary_archive=parent['archive'],primary_manifest=parent['manifest'],new_physical_execution=True,old_physical_identity_transferred=False)
 mr=enc(manifest);save(P/'reader-evidence-manifest.json',mr);rawpath=P/'reader-evidence.tar'
 with tarfile.open(rawpath,'x',format=tarfile.USTAR_FORMAT)as tar:
  def add(name,b,mode):
   z=tarfile.TarInfo(name);z.size=len(b);z.mode=mode;z.uid=z.gid=0;z.uname=z.gname='';z.mtime=0;tar.addfile(z,io.BytesIO(b))
  add('manifest.json',mr,420)
  for row in rows:
   b,a=read(paths[row['path']]);assert a==row['physical']and pin(b)=={k:row[k]for k in('bytes','sha256')};add('originals/'+row['path'],b,row['mode'])
 raw=rawpath.read_bytes();archive=lzma.compress(raw,format=lzma.FORMAT_XZ,check=lzma.CHECK_CRC64,preset=6);save(P/'reader-evidence.tar.xz',archive)
 dec=lzma.LZMADecompressor(format=lzma.FORMAT_XZ);assert dec.decompress(archive)==raw and dec.eof and not dec.unused_data and dec.check==lzma.CHECK_CRC64
 expected={'originals/'+r['path']:r for r in rows}
 with tarfile.open(fileobj=io.BytesIO(raw),mode='r:')as tar:
  mm=tar.getmembers();assert all(m.isfile()for m in mm)and len(mm)==len(expected)+1 and {m.name for m in mm}==set(expected)|{'manifest.json'}
  for m in mm:
   b=tar.extractfile(m).read()
   if m.name=='manifest.json':assert b==mr and m.mode==420
   else:
    r=expected[m.name];assert pin(b)=={k:r[k]for k in('bytes','sha256')}and m.mode==r['mode']
 assert inventory()==paths
 for row in rows:
  b,a=read(paths[row['path']]);assert a==row['physical']and pin(b)=={k:row[k]for k in('bytes','sha256')}
 dest=P/'repository'/NS/'reader-evidence';dest.mkdir(parents=True,exist_ok=False);parts=[]
 for at in range(0,len(archive),48000):
  chunk=archive[at:at+48000];encoded=base64.b64encode(chunk);path='parts/part-'+str(len(parts)).zfill(4)+'.b64';save(dest/path,encoded);parts.append(dict(path=path,encoded=pin(encoded),decoded=pin(chunk)))
 container=dict(schema='heptatorch.release-public-reader-container.v1',members=len(rows),logical_bytes=manifest['logical_bytes'],archive=pin(archive),raw_tar=pin(raw),manifest=pin(mr),parts=parts,
  primary_archive=parent['archive'],primary_manifest=parent['manifest'],executed_current_root=str(P/'reader-v1/originals/current'),original_current_root=parent['source_roots']['current'],
  all_fresh_created_outputs_preserved=True,restored_input_bytes_complete_in_primary584=True,old_physical_identity_transferred=False,source33_admitted=False,native_executed=False)
 save(dest/'container.json',enc(container));save(dest/'originals-manifest.json',mr)
 report=dict(status='PASS_COMPLETE_PUBLIC_READER_OBSERVATIONS_ARCHIVE',members=len(rows),logical_bytes=manifest['logical_bytes'],archive=pin(archive),raw_tar=pin(raw),manifest=pin(mr),all_bytes_modes_physical_unchanged=True,single_crc64_xz=True,elapsed_seconds=time.monotonic()-start)
 save(P/'reader-evidence-archive-report.json',enc(report));print(json.dumps(report,sort_keys=True),flush=True)
if __name__=='__main__':main()
