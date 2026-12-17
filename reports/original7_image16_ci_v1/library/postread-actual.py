import gzip,hashlib,json,lzma,os,pathlib,tarfile,zipfile,io,stat
root=pathlib.Path('/dev/shm/heptatorch-resource7-ci-originals-checkpoint-v1')
receipt=json.loads((root/'library-create-receipt.json').read_bytes())['structuredContent']
path=root/receipt['file_name']
for row in receipt['xattrs']:os.setxattr(path,row['name'],row['value'].encode())
os.setxattr(path,'user.library-file-id',receipt['library_file_id'].encode())
raw=path.read_bytes()
assert len(raw)==35399424 and hashlib.sha256(raw).hexdigest()=='add2e5233c587d392d186ba0c0a5b85859a84ee2b1042d092b32e2594e5e928a'
members={}
with zipfile.ZipFile(io.BytesIO(raw)) as z:
 assert z.testzip() is None and len(z.infolist())==3
 for info in z.infolist():
  b=z.read(info);members[info.filename]=dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),mode=stat.S_IMODE(info.external_attr>>16))
  assert b==(root/info.filename).read_bytes()
 manifest=json.loads(gzip.decompress(z.read('manifest.json.gz')))
 packed=z.read('complete-originals.tar.xz')
 d=lzma.LZMADecompressor(format=lzma.FORMAT_XZ);content=d.decompress(packed)
 assert d.eof and not d.unused_data and d.check==lzma.CHECK_CRC64
 actual={}
 with tarfile.open(fileobj=io.BytesIO(content),mode='r:') as t:
  for member in t:
   assert member.name not in actual
   if member.isdir():row=dict(kind='directory',mode=member.mode)
   else:
    assert member.isfile();b=t.extractfile(member).read()
    row=dict(kind='file',mode=member.mode,bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
   actual[member.name]=row
 assert actual==manifest and len(actual)==3100 and sum(r['kind']=='file' for r in actual.values())==2525
attrs={a['name']:os.getxattr(path,a['name']).decode() for a in receipt['xattrs']}
assert os.getxattr(path,'user.library-file-id').decode()==receipt['library_file_id']
report=dict(status='PASS_LIBRARY_CREATE_AND_COMPLETE_LOCAL_POST_UPLOAD_READBACK',library_file_id=receipt['library_file_id'],file_id=receipt['file_id'],file_name=receipt['file_name'],library_version=receipt['current_version_number'],bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),xattrs=attrs,members=members,full_inner_entries=3100,full_inner_files=2525,full_original_bytes=134921167,complete_ZIP_and_XZ_CRC_EOF_and_all_members_SHA_mode_replayed=True,remote_materialization_performed=False,numerical_qualification_transferred=False)
(root/'library-postupload-readback.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
print(json.dumps(report,sort_keys=True))
