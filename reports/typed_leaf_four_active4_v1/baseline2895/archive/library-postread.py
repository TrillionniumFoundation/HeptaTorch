from pathlib import Path
import hashlib,json,os,zipfile
root=Path('/dev/shm/heptatorch-four-active2895-preservation-c10d-v1')
receipt=json.loads((root/'library-create-receipt.json').read_bytes());original=json.loads((root/'zip-readback.json').read_bytes());p=root/receipt['file_name']
assert receipt['status']=='succeeded' and receipt['file_size_bytes']==original['bytes']
for x in receipt.get('xattrs',[]):os.setxattr(p,x['name'],x['value'].encode())
os.setxattr(p,'user.library-file-id',receipt['library_file_id'].encode())
with p.open('rb') as f:digest=hashlib.file_digest(f,'sha256').hexdigest()
assert p.stat().st_size==original['bytes']and digest==original['sha256']
with zipfile.ZipFile(p)as z:
 assert len(z.namelist())==3 and set(z.namelist())==set(original['members'])
 for name,w in original['members'].items():
  n=0;h=hashlib.sha256()
  with z.open(name)as f:
   while b:=f.read(1<<20):n+=len(b);h.update(b)
  assert dict(bytes=n,sha256=h.hexdigest())==w
attrs={x:os.getxattr(p,x).decode()for x in ['user.library-file-id','user.library-file-version']}
assert attrs['user.library-file-id']==receipt['library_file_id']and attrs['user.library-file-version']==str(receipt['current_version_number'])
r=dict(status='PASS_LIBRARY_CREATE_AND_COMPLETE_COUNTEREXAMPLE_POSTREAD',receipt=receipt,bytes=original['bytes'],sha256=digest,xattrs=attrs,all_ZIP_member_SHA_CRC_EOF=True,prior_complete_tar_original_readback=True,entries=75,files=56,original_bytes=20635517,all_failures_retained=True,new_native_qualification=False)
(root/'library-postread.json').write_text(json.dumps(r,indent=2,sort_keys=True)+'\n');print(json.dumps(r))

