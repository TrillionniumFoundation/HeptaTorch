from pathlib import Path
import hashlib,json,lzma,os,tarfile,zipfile
root=Path('/dev/shm/heptatorch-original7-hosted-50113736822-c10d-v1')
receipts=json.loads((root/'library-create-receipts.json').read_bytes())['results']
before=json.loads((root/'artifact-complete-zip-readback.json').read_bytes())
reports=[]
for receipt in receipts:
 path=root/receipt['file_name']
 for r in receipt['xattrs']:os.setxattr(path,r['name'],r['value'].encode())
 os.setxattr(path,'user.library-file-id',receipt['library_file_id'].encode())
 expected=next(r for r in before['artifacts'] if r['file_name']==path.name)
 h=hashlib.sha256()
 with path.open('rb') as f:
  while b:=f.read(1<<20):h.update(b)
 assert path.stat().st_size==receipt['file_size_bytes']==expected['bytes'] and h.hexdigest()==expected['sha256']
 actual=[]
 with zipfile.ZipFile(path) as z:
  for i in z.infolist():
   if i.is_dir():continue
   member_h=hashlib.sha256();n=0
   with z.open(i) as f:
    while b:=f.read(1<<20):member_h.update(b);n+=len(b)
   assert n==i.file_size
   actual.append(dict(name=i.filename,bytes=n,sha256=member_h.hexdigest(),mode=i.external_attr>>16,crc32=i.CRC))
 assert actual==expected['members']
 attrs={r['name']:os.getxattr(path,r['name']).decode() for r in receipt['xattrs']}
 assert attrs=={r['name']:r['value'] for r in receipt['xattrs']}
 assert os.getxattr(path,'user.library-file-id').decode()==receipt['library_file_id']
 reports.append(dict(file_name=path.name,file_id=receipt['file_id'],library_file_id=receipt['library_file_id'],
 bytes=path.stat().st_size,sha256=h.hexdigest(),whole_zip_member_CRC_EOF_SHA_readback=True,
 xattrs=attrs,member_count=len(actual),remote_materialization_performed=False))
class HashReader:
 def __init__(self,raw):self.raw=raw;self.h=hashlib.sha256();self.n=0
 def read(self,size=-1):
  b=self.raw.read(size);self.h.update(b);self.n+=len(b);return b
 def readable(self):return True
 def seekable(self):return False
 def close(self):pass
with zipfile.ZipFile(root/'HeptaTorch_Original7_50113736822_CompleteOriginals.zip') as z:
 manifest_raw=z.read('manifest.json');manifest=json.loads(manifest_raw);v=json.loads(z.read('verification.json'));seen={}
 assert len(manifest_raw)==v['manifest']['bytes'] and hashlib.sha256(manifest_raw).hexdigest()==v['manifest']['sha256']
 with z.open('complete-originals.tar.xz') as c:
  ch=HashReader(c)
  with lzma.LZMAFile(ch) as l:
   th=HashReader(l)
   with tarfile.open(fileobj=th,mode='r|') as t:
    for m in t:
     assert m.name not in seen and m.name in manifest and not m.issym() and not m.islnk()
     if m.isdir():row=dict(kind='directory',mode=m.mode)
     else:
      assert m.isfile();h=hashlib.sha256();n=0
      with t.extractfile(m) as f:
       while b:=f.read(1<<20):h.update(b);n+=len(b)
      row=dict(kind='file',mode=m.mode,bytes=n,sha256=h.hexdigest())
     assert row==manifest[m.name];seen[m.name]=row
   while th.read(1<<20):pass
  while ch.read(1<<20):pass
 assert seen==manifest and th.n==v['tar']['bytes'] and th.h.hexdigest()==v['tar']['sha256']
 assert ch.n==v['archive']['bytes'] and ch.h.hexdigest()==v['archive']['sha256']
report=dict(status='PASS_TWO_LIBRARY_CREATES_AND_COMPLETE_LOCAL_POST_UPLOAD_READBACK',
 files=reports,complete_original_entries=len(seen),complete_original_files=sum(x['kind']=='file' for x in seen.values()),
 complete_original_bytes=sum(x.get('bytes',0) for x in seen.values()),
 entire_tar_XZ_CRC64_EOF_and_every_member_SHA_bytes_mode_replayed_after_upload=True,
 original_execution_identities_transferred=False,original35_qualified=False)
(root/'library-postupload-readback.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
print(json.dumps(report,sort_keys=True))
