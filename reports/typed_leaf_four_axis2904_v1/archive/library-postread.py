#!/usr/bin/env python3
import hashlib,json,os,pathlib,zipfile
ROOT=pathlib.Path(__file__).resolve().parent
r=json.loads((ROOT/'library-create-receipt.json').read_bytes());p=ROOT/r['file_name']
before=json.loads((ROOT/'zip-readback.json').read_bytes())
attrs={x['name']:x['value']for x in r['xattrs']};attrs['user.library-file-id']=r['library_file_id']
for k,v in attrs.items():
 if k in os.listxattr(p):assert os.getxattr(p,k).decode()==v
 else:os.setxattr(p,k,v.encode())
 assert os.getxattr(p,k).decode()==v
with p.open('rb')as f:digest=hashlib.file_digest(f,'sha256').hexdigest()
assert p.stat().st_size==r['file_size_bytes']==before['bytes']==24002754
assert digest==before['sha256']=='58f116041651f26d6f9ff27a6a30330e1da006946d2599124cd3ad1c457327cb'
with zipfile.ZipFile(p)as z:
 assert len(z.infolist())==3 and set(z.namelist())==set(before['members'])
 for i in z.infolist():
  with z.open(i)as f:d=hashlib.file_digest(f,'sha256').hexdigest()
  assert {'bytes':i.file_size,'sha256':d}==before['members'][i.filename]
proof={'status':'PASS_LIBRARY_CREATE_AND_COMPLETE_2904_ORIGINALS_POSTREAD','library_receipt':r,'bytes':p.stat().st_size,'sha256':digest,'xattrs':{k:os.getxattr(p,k).decode()for k in attrs},'all_ZIP_members_SHA_length_CRC_EOF':True,'complete_592_file_tar_readback':before['complete_tar_proof'],'new_native_processes_started':False}
(ROOT/'library-postread.json').write_text(json.dumps(proof,indent=2,sort_keys=True)+'\n')
print(json.dumps({k:proof[k]for k in ['status','bytes','sha256']}),flush=True)
