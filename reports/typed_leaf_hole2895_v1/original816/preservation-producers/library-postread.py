#!/usr/bin/env python3
import hashlib,json,os,sys,zipfile
from pathlib import Path
root=Path('/tmp/heptatorch-hole2895-original816-checkpoints-v2')
name=sys.argv[1];receipt=json.loads((root/(name+'-library-receipt.json')).read_bytes())
p=root/receipt['file_name'];before=json.loads((root/(p.stem+'.readback.json')).read_bytes())
attrs={x['name']:x['value']for x in receipt['xattrs']};attrs['user.library-file-id']=receipt['library_file_id']
for key,value in attrs.items():
 if key in os.listxattr(p):assert os.getxattr(p,key).decode()==value
 else:os.setxattr(p,key,value.encode())
 assert os.getxattr(p,key).decode()==value
with p.open('rb')as h:sha=hashlib.file_digest(h,'sha256').hexdigest()
assert p.stat().st_size==before['bytes']==receipt['file_size_bytes'] and sha==before['sha256']
with zipfile.ZipFile(p)as z:
 assert z.testzip()is None and len(z.infolist())==3
 for item in z.infolist():
  with z.open(item)as h:actual=hashlib.file_digest(h,'sha256').hexdigest()
  with (root/item.filename).open('rb')as h:expected=hashlib.file_digest(h,'sha256').hexdigest()
  assert actual==expected
proof=dict(status='PASS_LIBRARY_CREATE_AND_WHOLE_ORIGINAL_ZIP_READBACK',library_receipt=receipt,bytes=p.stat().st_size,
 sha256=sha,xattrs={k:os.getxattr(p,k).decode()for k in attrs},all_ZIP_members_full_SHA_CRC_and_EOF_read=True,
 original_full_tar_verification=before['verification'])
with (root/(name+'-library-readback.json')).open('x')as h:json.dump(proof,h,indent=2,sort_keys=True);h.write('\n')
print(json.dumps(dict(status=proof['status'],population=name,library_file_id=receipt['library_file_id'],sha256=sha)),flush=True)
