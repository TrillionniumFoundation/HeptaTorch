import argparse,hashlib,json,lzma,stat,tarfile
from pathlib import Path,PurePosixPath

ARCHIVE_BYTES=10721204
ARCHIVE_SHA256='fff6e083015e5a0aee9ec491e2e98a974ea46c6670c80c781eccb24ba9e54f0b'
MANIFEST_BYTES=253644
MANIFEST_SHA256='320fd46c5fe4125954bf19d3978a6fe0c16a1d7e6c15159fd9642accc61db31b'
def file_identity(path):
 s=path.stat();h=hashlib.sha256();n=0
 assert stat.S_ISREG(s.st_mode)
 with path.open('rb') as f:
  while b:=f.read(1024*1024):h.update(b);n+=len(b)
 after=path.stat()
 assert (s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)==(after.st_dev,after.st_ino,after.st_size,after.st_mtime_ns,after.st_ctime_ns)
 return {'bytes':n,'sha256':h.hexdigest()}
def verify(archive,manifest):
 archive_binding=file_identity(archive);manifest_binding=file_identity(manifest)
 assert archive_binding=={'bytes':ARCHIVE_BYTES,'sha256':ARCHIVE_SHA256}
 assert manifest_binding=={'bytes':MANIFEST_BYTES,'sha256':MANIFEST_SHA256}
 m=json.loads(manifest.read_bytes())
 assert m['member_count']==len(m['members'])==399 and m['original_bytes']==138411454
 assert m['status']=='PASS_COMPLETE_CURRENT31_AND_SOURCE_ADMISSION_PRESERVATION'
 assert m['archive']['bytes']==ARCHIVE_BYTES and m['archive']['sha256']==ARCHIVE_SHA256
 expected={r['path']:r for r in m['members']};assert len(expected)==399
 for name,row in expected.items():
  p=PurePosixPath(name);assert not p.is_absolute() and '..' not in p.parts and name==p.as_posix()
  assert row['mode']==stat.S_IMODE(row['physical']['st_mode']) and row['bytes']==row['physical']['st_size']
 seen=set();total=0
 with tarfile.open(archive,'r|xz') as tar:
  for item in tar:
   assert item.name in expected and item.name not in seen and item.isfile()
   row=expected[item.name];assert item.size==row['bytes'] and item.mode==row['mode']
   f=tar.extractfile(item);assert f is not None
   h=hashlib.sha256();n=0
   with f:
    while b:=f.read(1024*1024):h.update(b);n+=len(b)
   assert n==row['bytes'] and h.hexdigest()==row['sha256']
   seen.add(item.name);total+=n
 assert seen==set(expected) and total==m['original_bytes']
 expanded=0
 with lzma.open(archive,'rb') as f:
  while b:=f.read(1024*1024):expanded+=len(b)
 assert file_identity(archive)==archive_binding and file_identity(manifest)==manifest_binding
 return {'schema':'heptatorch.generator131.current31-and-admission.independent-complete-archive-readback.v1','status':'PASS_ALL399_COMPLETE_ORIGINAL_BYTES_MODES_AND_XZ_EOF','archive':archive_binding,'manifest':manifest_binding,'original_members':len(seen),'original_bytes':total,'full_xz_uncompressed_bytes':expanded,'all_original_modes_matched':True,'all_original_payload_sha256_matched':True,'complete_forward_archive_EOF':True,'complete_xz_footer_read':True,'original_jobs':m['jobs'],'native_or_Torch_executed':False,'classification_pending':True,'whole35_qualified':False,'full_pytorch_rewrite_complete':False,'unchanged_candidate_population_referenced_not_duplicated':m['external_unchanged_candidate_files_referenced_not_duplicated']}
def main():
 p=argparse.ArgumentParser();p.add_argument('archive',type=Path);p.add_argument('manifest',type=Path);p.add_argument('--report',type=Path);a=p.parse_args();result=verify(a.archive,a.manifest);text=json.dumps(result,sort_keys=True,indent=2)+'\n'
 if a.report:a.report.write_text(text)
 print(text,end='')
if __name__=='__main__':main()
