#!/usr/bin/env python3
import hashlib,json,os,zipfile
from pathlib import Path
root=Path(__file__).resolve().parent
receipt=json.loads((root/'library-create-receipt.json').read_bytes())
p=root/receipt['file_name'];prior=json.loads((root/'complete-artifact-readback.json').read_bytes())
attrs={x['name']:x['value']for x in receipt['xattrs']};attrs['user.library-file-id']=receipt['library_file_id']
for k,v in attrs.items():
 if k in os.listxattr(p):assert os.getxattr(p,k).decode()==v
 else:os.setxattr(p,k,v.encode())
 assert os.getxattr(p,k).decode()==v
with p.open('rb')as h:sha=hashlib.file_digest(h,'sha256').hexdigest()
assert p.stat().st_size==receipt['file_size_bytes']==prior['bytes']and sha==prior['sha256']
with zipfile.ZipFile(p)as z:
 assert len(z.infolist())==len(prior['complete_ZIP_members'])==3
 for i in z.infolist():
  with z.open(i)as h:s=hashlib.file_digest(h,'sha256').hexdigest()
  assert dict(bytes=i.file_size,sha256=s)==prior['complete_ZIP_members'][i.filename]
proof=dict(status='PASS_LIBRARY_CREATE_AND_FULL_HOSTED_ORIGINAL_ZIP_POSTREAD',library_receipt=receipt,bytes=p.stat().st_size,sha256=sha,
 xattrs={k:os.getxattr(p,k).decode()for k in attrs},complete_ZIP_members_after_create=True,all_ZIP_CRC_SHA_EOF=True,
 original_complete3277_file_readback=prior,new_native_processes_started=False)
with(root/'library-postread.json').open('x')as h:json.dump(proof,h,indent=2,sort_keys=True);h.write('\n')
print(json.dumps(dict(status=proof['status'],library_file_id=receipt['library_file_id'],bytes=proof['bytes'],sha256=sha)),flush=True)
