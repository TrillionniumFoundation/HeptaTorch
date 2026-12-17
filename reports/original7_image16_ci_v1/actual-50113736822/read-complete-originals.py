from pathlib import Path,PurePosixPath
import hashlib,json,lzma,os,tarfile,zipfile,io
root=Path('/dev/shm/heptatorch-original7-hosted-50113736822-c10d-v1')
archive=root/'HeptaTorch_Original7_50113736822_CompleteOriginals.zip'
target=root/'selected-originals'
assert not target.exists();target.mkdir()
class HashReader:
 def __init__(self,raw):self.raw=raw;self.h=hashlib.sha256();self.n=0
 def read(self,size=-1):
  b=self.raw.read(size);self.h.update(b);self.n+=len(b);return b
 def readable(self):return True
 def seekable(self):return False
 def close(self):pass
with zipfile.ZipFile(archive) as z:
 manifest_raw=z.read('manifest.json');manifest=json.loads(manifest_raw)
 verification_raw=z.read('verification.json');v=json.loads(verification_raw)
 assert len(manifest_raw)==v['manifest']['bytes'] and hashlib.sha256(manifest_raw).hexdigest()==v['manifest']['sha256']
 (root/'original-manifest.json').write_bytes(manifest_raw)
 (root/'original-verification.json').write_bytes(verification_raw)
 actual={};selected={}
 with z.open('complete-originals.tar.xz') as compressed:
  compressed_hash=HashReader(compressed)
  with lzma.LZMAFile(compressed_hash) as decoded:
   tar_hash=HashReader(decoded)
   with tarfile.open(fileobj=tar_hash,mode='r|') as stream:
    for m in stream:
     rel=PurePosixPath(m.name)
     assert str(rel)==m.name and not rel.is_absolute() and '..' not in rel.parts
     assert m.name in manifest and m.name not in actual and not m.issym() and not m.islnk()
     if m.isdir():row=dict(kind='directory',mode=m.mode)
     else:
      assert m.isfile()
      h=hashlib.sha256();n=0
      select=(m.name.startswith('actual-original7/') or m.name in ('report.json','stages.json','custody.json','complete-external-input-copies.json','two-cold-admission/admission.json','two-cold-admission/profile.json') or m.name.startswith('stages/'))
      out=None
      if select:
       path=target/m.name;path.parent.mkdir(parents=True,exist_ok=True);out=path.open('xb')
      with stream.extractfile(m) as f:
       while b:=f.read(1<<20):
        h.update(b);n+=len(b)
        if out is not None:out.write(b)
      if out is not None:
       out.close();os.chmod(path,m.mode);selected[m.name]=dict(bytes=n,sha256=h.hexdigest(),mode=m.mode)
      row=dict(kind='file',mode=m.mode,bytes=n,sha256=h.hexdigest())
     assert row==manifest[m.name],(m.name,row,manifest[m.name])
     actual[m.name]=row
   while tar_hash.read(1<<20):pass
  while compressed_hash.read(1<<20):pass
 assert actual==manifest
 assert compressed_hash.n==v['archive']['bytes'] and compressed_hash.h.hexdigest()==v['archive']['sha256']
 assert tar_hash.n==v['tar']['bytes'] and tar_hash.h.hexdigest()==v['tar']['sha256']
 files=sum(x['kind']=='file' for x in actual.values());size=sum(x.get('bytes',0) for x in actual.values())
 assert len(actual)==v['entries'] and files==v['files'] and size==v['original_bytes']
report=dict(status='PASS_ALL_COMPLETE_OFFICIAL_ORIGINAL7_ARCHIVE_BYTES',
 artifact_id=17146208498,run_id=50113736822,head_sha='14fa6bf57fdb8c91c5cd7968eb1d135ff7fa9677',
 archive_zip_bytes=archive.stat().st_size,archive_zip_sha256=hashlib.sha256(archive.read_bytes()).hexdigest(),
 archive_xz_bytes=compressed_hash.n,archive_xz_sha256=compressed_hash.h.hexdigest(),
 tar_bytes=tar_hash.n,tar_sha256=tar_hash.h.hexdigest(),entries=len(actual),files=files,original_bytes=size,
 all_member_bytes_modes_sha_and_complete_population_replayed=True,all_compression_CRC_EOF_replayed=True,
 selected_copies=selected,execution_identity_transferred=False,original35_qualified=False)
(root/'complete-archive-independent-readback.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
print(json.dumps({k:v for k,v in report.items() if k!='selected_copies'},sort_keys=True))
