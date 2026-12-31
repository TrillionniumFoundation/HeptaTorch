from pathlib import Path
import base64,hashlib,json,os,zipfile
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'custody'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(j):return(json.dumps(j,sort_keys=True,indent=2)+'\n').encode()
def phys(s):return dict(dev=s.st_dev,ino=s.st_ino,size=s.st_size,mtime_ns=s.st_mtime_ns,ctime_ns=s.st_ctime_ns,nlink=s.st_nlink)
def main():
 OUT.mkdir(exist_ok=False)
 paths=sorted(p for p in ROOT.rglob('*')if p.is_file()and OUT not in p.parents)
 frozen={};census=[]
 for path in paths:
  if path.is_symlink():raise RuntimeError('unexpected input symlink')
  before=path.stat();b=path.read_bytes();after=path.stat()
  if phys(before)!=phys(after):raise RuntimeError('unstable entire capture source')
  name=path.relative_to(ROOT).as_posix();frozen[name]=b
  census.append(dict(path=name,physical=phys(before),**pin(b)))
 archive=OUT/'COMPLETE_NATIVE_TEXT_DIAGNOSTICS.zip'
 with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=9)as z:
  for name,b in frozen.items():
   item=zipfile.ZipInfo(name,(2026,12,16,0,0,0));item.external_attr=0o100644<<16;item.compress_type=zipfile.ZIP_DEFLATED;z.writestr(item,b)
 with zipfile.ZipFile(archive)as z:
  if set(z.namelist())!=set(frozen)or len(z.namelist())!=len(frozen):raise RuntimeError('complete archive census')
  for row in census:
   info=z.getinfo(row['path']);b=z.read(row['path'])
   if b!=frozen[row['path']]:raise RuntimeError('full archive readback bytes')
   row['zip_crc32']=info.CRC;row['zip_compressed_bytes']=info.compress_size
 if any((ROOT/name).read_bytes()!=b for name,b in frozen.items()):raise RuntimeError('source changed during whole capture')
 raw=archive.read_bytes();parts=[]
 for i,start in enumerate(range(0,len(raw),196608)):
  b=raw[start:start+196608];name='part'+str(i).zfill(3)+'.json'
  item=dict(schema='heptatorch.exact-binary-part.v1',index=i,offset=start,decoded=pin(b),base64=base64.b64encode(b).decode())
  transport=enc(item);(OUT/name).write_bytes(transport)
  parts.append(dict(name=name,index=i,offset=start,decoded=pin(b),transport=pin(transport)))
 if b''.join(base64.b64decode(json.loads((OUT/p['name']).read_bytes())['base64'],validate=True)for p in parts)!=raw:raise RuntimeError('all transport decoded bytes')
 report=dict(schema='heptatorch.scalar-compact-native-text.complete-custody.v1',status='PASS',archive=pin(raw),members=len(census),decoded_bytes=sum(x['bytes']for x in census),all_crc_full_sha_git_and_eof=True,all_actual_sources_and_streams_retained=True,compiler_executed=True,linker_executed=False,image_executed=False,aggregate_resource_admission=False,qualification_changed=False)
 (OUT/'CENSUS.json').write_bytes(enc(census));(OUT/'PARTS.json').write_bytes(enc(dict(archive=pin(raw),parts=parts)));(OUT/'REPORT.json').write_bytes(enc(report))
 print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
